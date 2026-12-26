"""Truth 7-998, carried fault 297: a save that fails as a model leaves is told to whoever runs the
game, tried again, and never raised at the model; and where two leave in one second the later
save, which has both leavings, is written over the earlier."""

from __future__ import annotations

import errno
import io
import json
import threading
from types import SimpleNamespace
from typing import Any

import pytest

from freesail.agents import Harness, Reply
from freesail.agents.agent import officer, watcher
from freesail.agents.fake import Fake, call
from freesail.agents.harness import seating
from freesail.agents.remote import Desk
from freesail.api.session import ship_factory
from freesail.core import owed, replay
from freesail.core.world import World
from tests.test_agent_api import WEIGHTS, At, Game
from tests.test_crews import hove_to_world
from tests.test_ship_not_there import BRIG, EVERY

# the owner's, 26 December 2026
OWED_WORDS = (
    "The game could not be saved just now. Your leaving stands in the game as it runs, whoever "
    "runs it has been told, and the save is being tried again. Nothing more is asked of you here."
)
SAVED_WORDS = "The game is saved; nothing more is asked of you here."


def _break_a_second(w: World, monkeypatch: Any) -> None:
    with monkeypatch.context() as m:

        def breaks(self: World) -> None:
            raise ValueError("a fault of the test's")

        m.setattr(World, "_second", breaks)
        with pytest.raises(ValueError):
            w.run(1)
    assert w.fault is not None


def _named(hull: Any, who: str) -> Harness:
    """A model at a ship's watch, who writes in the journal each minute."""

    def notes(last: Any, turns: Any) -> Reply:
        return Reply(calls=() if "tool_results" in last else (call("journal", note="Here."),))

    h = Harness(hull, officer(EVERY, world=hull), Fake([notes], loop=True))
    h.model_name, h.door = who, "mcp"
    h.start()
    return h


def _two_stations(tmp_path: Any, monkeypatch: Any) -> tuple[Any, list[Any], list[str]]:
    """An officer of ours and one of the X's in a game stopped by a fault, which this build would
    not replay unasked: a save of it has no checkpoint, and is not to be put over an older one."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    said: list[str] = []
    desk = Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=said.append)
    desk.world()
    hull = w.vessels.find("X").crew
    held = [_named(w, "ours"), _named(hull, "the X's")]
    w.run(5)
    _break_a_second(w, monkeypatch)
    monkeypatch.setattr(replay, "replays_unasked", lambda data: False)
    return w, held, said


def test_truth_7_998_two_who_leave_in_one_second_are_both_in_the_save(tmp_path, monkeypatch):
    w, held, said = _two_stations(tmp_path, monkeypatch)
    for h in held:
        h.door_act("leave", "Enough.", "the opt_out tool", final=True)
        assert h.agent.released and not owed.is_owed(w)
    path = max(tmp_path.glob("*.json"), key=lambda p: len(p.read_bytes()))
    assert held[0].last_save == str(tmp_path / f"freesail-seed{w.seed}-tick{w.clock.tick}.json")
    assert not any("could not be saved" in s for s in said), said
    monkeypatch.undo()
    # (by the acts too, once carried fault 300's mend is with this: `test_consort_leaving_saved`)
    got = replay.replay(json.loads(path.read_text()), ship_factory)
    for who in ("ours", "the X's"):
        rule = seating(got, "captain", who)
        assert not rule.ok and "left this game for good" in rule.why, who


def test_a_leavings_save_goes_beside_an_older_one_that_is_to_be_kept(tmp_path, monkeypatch):
    """The first leaves, and the game is stopped by a fault in the next second, and the second
    leaves of the same tick: the first's save has the one checkpoint, without which this build
    would not load it unasked."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    said: list[str] = []
    Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=said.append).world()
    held = [_named(w, "ours"), _named(w.vessels.find("X").crew, "the X's")]
    w.run(5)
    monkeypatch.setattr(replay, "replays_unasked", lambda data: False)
    held[0].door_act("leave", "Enough.", "the opt_out tool", final=True)
    was = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    assert len(was) == 2
    with monkeypatch.context() as m:
        _break_a_second(w, m)
    held[1].door_act("leave", "Enough.", "the opt_out tool", final=True)
    assert {n: (tmp_path / n).read_bytes() for n in was} == was
    assert not owed.unsaved(held[1]) and not any("could not be saved" in s for s in said), said
    (beside,) = tmp_path.glob("*-2.json")
    monkeypatch.undo()
    got = replay.replay(json.loads(beside.read_text()), ship_factory)
    for who in ("ours", "the X's"):
        assert not seating(got, "captain", who).ok, who


@pytest.fixture
def no_room() -> Any:
    """The writing of a file made to fail, as on a full disk, from the call until it is undone."""
    m = pytest.MonkeyPatch()

    def full(path: Any, held: bytes) -> Any:
        raise OSError(errno.ENOSPC, "No space left on device")

    def begin() -> Any:
        m.setattr(replay, "_written", full)
        return m

    yield begin
    m.undo()


@pytest.mark.parametrize("turn", ["in its turn", "while the game has the floor"])
@pytest.mark.parametrize("way", ["opt_out", "stand_down"])
def test_truth_7_998_a_save_that_fails_at_a_leaving_is_not_the_models_to_meet(
    way, turn, tmp_path, monkeypatch, no_room
):
    """By the game's own door. The model is answered as one whose save was written, and is
    released; whoever runs the game is told, and once; the save is tried again as the clock's
    period comes round, running or not, and has the leaving when it is written."""
    g = Game(tmp_path, world=hove_to_world())
    w = g.world
    w.run(30)
    at = At(g, "officer of the watch")
    assert at.yes_and_the_drill()["phase"] == "station"
    h = w.agents["officer of the watch"]
    if turn != "in its turn":
        at.reply("", ("stand_by", {"until": "eight bells"}))
        w.run(5)
    args = {"reason": "Enough.", "final": True} if way == "opt_out" else {"note": "All well."}
    m = no_room()
    answer = at.reply("", (way, args))  # (answered 200)
    assert "No space" not in json.dumps(answer) and h.agent.released
    gone = "left the game: Enough, for good." if way == "opt_out" else "stood down by "
    assert answer["words"].startswith(f"The station is released: {gone}")
    assert answer["words"].endswith(OWED_WORDS) and "is saved" not in json.dumps(answer["words"])
    if way == "stand_down" and turn != "in its turn":
        (done,) = answer["results"]
        assert done["result"].startswith("You have stood down (")
        assert (
            "): the game could not be saved just now and is being tried again, your note is "
            "journaled and said in the log for whoever sits here next, and the station"
        ) in done["result"]
    assert at.reply("Is anyone there?")["words"] == answer["words"]  # asked again: the same
    if way == "opt_out":
        assert not seating(w, "captain", WEIGHTS).ok
    told = [s for s in g.said if "could not be saved" in s]
    assert len(told) == 1 and told[0].startswith("FreeSail: the game could not be saved to ")
    assert "(the officer of the watch " in told[0]
    assert "No space left on device. The leaving stands in the game" in told[0]
    due = owed._OWED[w].due
    owed.tried_again(w, due - 0.1)
    owed.tried_again(w, due)  # tried, and no room yet: not said again
    assert [s for s in g.said if "could not be saved" in s] == told
    m.undo()
    saves = tmp_path / "saves"
    assert not list(saves.glob("*.json"))
    owed.tried_again(w, due + 1.0)
    assert not list(saves.glob("*.json")), "tried before it was due"
    owed.tried_again(w, due + 11.0)
    (path,) = saves.glob("*.json")
    asked = at.reply("Is anyone there?")["words"]  # and once it is written, today's words
    assert asked == answer["words"].replace(OWED_WORDS, SAVED_WORDS)
    assert not owed.is_owed(w) and g.said[-1].startswith(f"FreeSail: saved to {path}")
    got, _report = replay.load_report(path, ship_factory)
    assert got.agents["officer of the watch"].agent.released
    assert seating(got, "captain", WEIGHTS).ok is (way != "opt_out")
    assert not list(saves.glob(".freesail-*"))


def test_truth_7_998_a_stand_down_ordered_at_the_prompt_meets_no_failed_save_either(
    tmp_path, no_room
):
    """`stand down the officer of the watch`, typed at the server's driver: the order is carried
    out and answered, where the failed write came out of it."""
    g = Game(tmp_path, world=hove_to_world())
    w = g.world
    g.desk.world()
    h = _named(w, "ours")
    m = no_room()
    try:
        g.driver.submit("stand down the officer of the watch")
        w.run(1)
    finally:
        m.undo()
    assert h.agent.released and owed.is_owed(w) and w.fault is None
    assert len([s for s in g.said if "could not be saved" in s]) == 1


def test_truth_7_998_the_trying_again_is_in_no_record_of_the_game(tmp_path, no_room):
    """Two games alike to the order, one whose leaving's save fails and is tried again as the ship
    sails on, and one whose save was written at once: the same log, journals, inputs, acts and
    save; and the first replays as it was played."""
    games = []
    for fails in (True, False):
        w = hove_to_world()
        folder = tmp_path / str(fails)
        Desk(threading.RLock(), lambda w=w: w, saves_dir=folder, say=lambda words: None).world()
        h = _named(w, "ours")
        w.run(65)
        m = no_room() if fails else pytest.MonkeyPatch()
        h.door_act("leave", "Enough.", "the opt_out tool", final=True)
        for n in range(1, 13):
            w.run(10)
            if n == 9:
                m.undo()  # there is room again
            if fails and owed.is_owed(w):
                owed.tried_again(w, owed._OWED[w].due)
        assert not owed.is_owed(w) and len(list(folder.glob("*.json"))) == 1
        games.append(w)
    first, second = ({k: v for k, v in w.save().items() if k != "sail_salt"} for w in games)
    assert first == second and games[0].log.digest() == games[1].log.digest()
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        got = replay.replay(json.loads(json.dumps(games[0].save())), ship_factory, road=road)
        assert got.log.digest() == games[0].log.digest()


def test_a_save_owed_is_paid_by_any_save_of_the_game_that_is_written(
    tmp_path, monkeypatch, no_room
):
    w = hove_to_world()
    said: list[str] = []
    Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=said.append).world()
    desk = _named(w, "ours")
    m = no_room()
    desk.door_act("leave", "Enough.", "the opt_out tool", final=True)
    m.undo()
    assert owed.is_owed(w)
    path = replay.save_to_file(w, tmp_path / "the player's.json")
    assert not owed.is_owed(w)
    got, _report = replay.load_report(path, ship_factory)
    assert not seating(got, "captain", "ours").ok


@pytest.mark.parametrize("room", [True, False], ids=["written then", "never written"])
def test_truth_7_998_a_save_owed_is_tried_once_more_as_the_game_ends(
    room, tmp_path, monkeypatch, no_room
):
    """The server's driver stopped with the save still owed."""
    g = Game(tmp_path, world=hove_to_world())
    g.desk.world()
    h = _named(g.world, "ours")
    m = no_room()
    try:
        h.door_act("leave", "Enough.", "the opt_out tool", final=True)
        if room:
            m.undo()
        g.driver.stop()
    finally:
        m.undo()
    assert owed.is_owed(g.world) is not room
    assert len(list((tmp_path / "saves").glob("*.json"))) == int(room)
    if not room:
        assert g.said[-1].startswith("FreeSail: the game ends, and could not be saved to ")
        assert g.said[-1].endswith(
            "(the officer of the watch opted out): [Errno 28] No space left on device. What is "
            "said there of a leaving is in no save."
        )


def test_the_drivers_clock_tries_the_save_again(tmp_path, monkeypatch, no_room):
    from freesail.ui.console import check_agents_unattended

    w = hove_to_world()
    Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=lambda words: None).world()
    h = _named(w, "ours")
    m = no_room()
    h.door_act("leave", "Enough.", "the opt_out tool")
    m.undo()
    monkeypatch.setattr(
        owed.time, "monotonic", lambda: owed._OWED[w].due if owed.is_owed(w) else 0.0
    )
    check_agents_unattended(w)
    assert not owed.is_owed(w) and len(list(tmp_path.glob("*.json"))) == 1


def test_truth_7_998_a_save_refused_at_the_seconds_end_is_owed_as_well(tmp_path, no_room):
    """A model that leaves by its own reply, in the middle of a second: the save is asked then and
    written at the second's end, and there refused."""
    w = hove_to_world()
    said: list[str] = []
    Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=said.append).world()
    h = _named(w, "ours")
    m = no_room()
    down = Reply(calls=(call("opt_out", reason="Enough.", final=True),))
    h.model = Fake([lambda last, turns: down], loop=True)
    w.run(120)
    assert h.agent.released and w.fault is None and w.clock.tick == 120
    assert owed.is_owed(w) and len(said) == 1 and "could not be saved" in said[0]
    m.undo()
    owed.tried_again(w, owed._OWED[w].due)
    (path,) = tmp_path.glob("*.json")
    assert not owed.is_owed(w) and path.name.endswith("-tick120.json")
    got, _report = replay.load_report(path, ship_factory)
    assert not seating(got, "captain", "ours").ok


def test_the_old_game_is_asked_for_its_save_as_another_takes_its_place(tmp_path, no_room):
    g = Game(tmp_path, world=hove_to_world())
    g.desk.world()
    old, h = g.world, _named(g.world, "ours")
    m = no_room()
    h.door_act("leave", "Enough.", "the opt_out tool")
    m.undo()
    g.driver.replace_world(hove_to_world())
    assert not owed.is_owed(old) and len(list((tmp_path / "saves").glob("*.json"))) == 1


def test_the_scripted_watchers_saver_tells_the_terminal_and_raises_nothing(
    tmp_path, monkeypatch, no_room
):
    from freesail.ui import console

    w, out = hove_to_world(), io.StringIO()
    monkeypatch.chdir(tmp_path)
    h = console.station_watcher(w, "fake", out=out)
    m = no_room()
    h.door_act("stand_down", "to rest", "the captain")
    m.undo()
    assert h.agent.released and owed.is_owed(w) and "could not be saved to" in out.getvalue()
    console.Console(w).close()
    assert not owed.is_owed(w) and "Saved to" in out.getvalue()
    assert len(list(tmp_path.glob("*.json"))) == 1


@pytest.mark.parametrize("room", [True, False], ids=["room by the end", "no room at all"])
def test_a_model_that_leaves_at_the_terminals_door_is_answered(room, tmp_path, monkeypatch, capsys):
    """That door ends as its model leaves, and tries the save once more then."""
    from freesail.agents import repl

    asked: list[int] = []
    written = replay._written

    def full(path: Any, held: bytes) -> Any:
        asked.append(1)
        if room and len(asked) > 1:
            return written(path, held)
        raise OSError(errno.ENOSPC, "No space left on device")

    monkeypatch.setattr(replay, "_written", full)
    monkeypatch.setattr("sys.stdin", io.StringIO("> opt_out reason=Enough.\n\n"))
    path = tmp_path / "game.json"
    code = repl.main(["--seed", "7", "--every", "60", "--human", "--save", str(path)])
    shown = capsys.readouterr()
    assert code == 3 and "The station is released: left the game: Enough" in shown.out
    assert "No space" not in shown.out and "could not be saved to" in shown.err
    assert ("is in no save." in shown.err) is not room
    assert path.exists() is room


def test_a_model_that_leaves_in_turn_mode_is_answered(tmp_path, monkeypatch, capsys):
    """A process a call: the leaving's save fails, and the call's own at its end. One that has
    left has its answer all the same; one that has not is left as it was, the call refused."""
    from freesail.agents import repl

    path, sample, reply = (tmp_path / n for n in ("game.json", "next.txt", "reply.txt"))
    call_ = ["--seed", "7", "--every", "60", "--turn", "--human"]
    call_ += ["--save", str(path), "--sample", str(sample)]
    assert repl.main(call_) == 0
    was = path.read_bytes()
    call_ += ["--load", str(path), "--reply", str(reply)]

    def full(path: Any, held: bytes) -> Any:
        raise OSError(errno.ENOSPC, "No space left on device")

    monkeypatch.setattr(replay, "_written", full)
    reply.write_text("The wind is fair.", encoding="utf-8")
    with pytest.raises(OSError):
        repl.main(call_)
    capsys.readouterr()
    reply.write_text("> opt_out reason=Enough.", encoding="utf-8")
    assert repl.main(call_) == 3
    said = sample.read_text(encoding="utf-8")
    assert "The station is released: left the game: Enough" in said and "No space" not in said
    assert "What is in no earlier save is lost." in capsys.readouterr().err
    assert path.read_bytes() == was


def test_a_model_that_leaves_at_the_terminal_in_a_second_that_breaks_is_answered(
    tmp_path, monkeypatch, capsys, no_room
):
    from freesail.agents import repl

    whole = World._second

    def breaks(self: World) -> None:
        whole(self)
        if any(h.agent.released for h in self.agents.values()):
            raise ValueError("a fault of the test's")

    monkeypatch.setattr(World, "_second", breaks)
    monkeypatch.setattr("sys.stdin", io.StringIO("Fair wind.\n\n> opt_out reason=Enough.\n\n"))
    no_room()
    path = tmp_path / "game.json"
    args = ["--seed", "7", "--every", "60", "--human", "--save", str(path)]
    assert repl.main(args) == repl.EXIT_STOPPED
    shown = capsys.readouterr()
    assert "No space" not in shown.out and "as this door ends" in shown.err
    assert shown.out.endswith("== The station is released: left the game: Enough.. ==\n")


def test_truth_7_998_one_whose_leaving_is_saved_is_told_so_while_anothers_is_owed(
    tmp_path, no_room
):
    """And of two officers of the watch, of two ships, each has their own line."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    said: list[str] = []
    desk = Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=said.append)
    desk.world()
    first, second, third = (
        _named(w, "ours"),
        _named(w.vessels.find("X").crew, "the X's"),
        Harness(w, watcher(EVERY), Fake([Reply()], loop=True)),
    )
    third.start()

    def told(h: Harness) -> str:
        return desk.released_words(SimpleNamespace(phase="station", harness=h, words=""))

    third.stand_down("to rest")
    w.run(3)
    no_room()
    first.door_act("leave", "Enough.", "the opt_out tool")
    second.door_act("leave", "Enough.", "the opt_out tool")
    assert told(third).endswith(SAVED_WORDS)
    assert told(first).endswith(OWED_WORDS) and told(second).endswith(OWED_WORDS)
    assert len([s for s in said if "could not be saved" in s]) == 2, said


@pytest.mark.parametrize("window", ["gone", "there again"])
def test_a_window_that_takes_no_line_is_no_fault_of_the_save(window, tmp_path, no_room):
    """The server's window on the full disk too, or gone: nothing is raised at the model or into
    the clock's round, the save is owed, and is written once; and what could not be said is said
    when it can be."""
    w = hove_to_world()
    said: list[str] = []
    up = [False]

    def say(line: str) -> None:
        if not up[0]:
            raise BrokenPipeError(errno.EPIPE, "Broken pipe")
        said.append(line)

    Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=say).world()
    h = _named(w, "ours")
    m = no_room()
    h.door_act("leave", "Enough.", "the opt_out tool")
    assert h.agent.released and owed.unsaved(h) and not said
    up[0] = window == "there again"
    owed.tried_again(w, owed._OWED[w].due)
    owed.tried_again(w, owed._OWED[w].due)
    assert len(said) == int(up[0])
    m.undo()
    for _ in range(3):  # (the window as it was)
        w.run(1)
        owed.tried_again(w, owed._OWED[w].due if owed.is_owed(w) else None)
    assert not owed.is_owed(w) and len(list(tmp_path.glob("*.json"))) == 1


@pytest.mark.parametrize("where", ["own_save_path", "save_and_say"])
def test_a_fault_of_the_savers_own_is_no_leaving_models_to_meet(where, tmp_path, monkeypatch):
    w = hove_to_world()
    said: list[str] = []
    Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=said.append).world()
    h = _named(w, "ours")

    def breaks(*_a: Any, **_k: Any) -> Any:
        raise ValueError("a fault of the test's")

    with monkeypatch.context() as m:
        m.setattr(replay, where, breaks)
        h.door_act("leave", "Enough.", "the opt_out tool")
        due = owed._OWED[w].due
        owed.tried_again(w, due)
        assert owed._OWED[w].due > due
    assert owed.unsaved(h) and len(said) == 1 and "a fault of the test's" in said[0]


@pytest.mark.parametrize("end", ["stopped", "another in its place"])
@pytest.mark.parametrize("room", [True, False])
def test_one_who_leaves_after_the_game_has_ended_has_one_try(room, end, tmp_path, no_room):
    """The harbour's doors are stopped after the server's clock is, and after a new game is taken
    up: nothing is left to try the save again, and nobody is told that it will be."""
    g = Game(tmp_path, world=hove_to_world())
    g.desk.world()
    w, h = g.world, _named(g.world, "ours")
    if end == "stopped":
        g.driver.stop()
    else:
        g.driver.replace_world(hove_to_world())
    if not room:
        no_room()
    h.stand_down("its session ended", by="the door")
    assert len(list((tmp_path / "saves").glob("*.json"))) == int(room)
    lines = [s for s in g.said if "could not be saved" in s]
    assert owed.is_owed(w) is not room and len(lines) == int(not room)
    assert not any("tried again until" in s for s in lines)
    assert room or owed._OWED[w].ask is None  # and it holds nothing of the game


def test_a_game_taken_up_again_after_its_end_is_tried_as_any_other(tmp_path, no_room):
    g = Game(tmp_path, world=hove_to_world())
    g.desk.world()
    w = g.world
    h = _named(w, "ours")
    g.driver.stop()
    g.driver.replace_world(hove_to_world())
    g.driver.replace_world(w)
    m = no_room()
    h.door_act("leave", "Enough.", "the opt_out tool")
    assert "tried again until" in g.said[-1] and owed._OWED[w].ask is not None
    m.undo()


def test_the_consoles_end_is_the_games_and_each_leaving_is_named_in_the_last_words(
    tmp_path, no_room
):
    from freesail.ui import console

    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    said: list[str] = []
    Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=said.append).world()
    first, second = _named(w, "ours"), _named(w.vessels.find("X").crew, "the X's")
    no_room()
    first.stand_down("to rest", by="the first")
    second.stand_down("to eat", by="the second")
    console.Console(w).close()
    assert said[-1].startswith("FreeSail: the game ends") and "to rest; " in said[-1]
    assert "to eat): " in said[-1] and owed._OWED[w].ask is None
    # and at an end with nothing owed, one who leaves after it is promised nothing
    w = hove_to_world()
    Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=said.append).world()
    h = _named(w, "ours")
    console.Console(w).close()
    h.stand_down("its session ended", by="the door")
    assert said[-1].startswith("FreeSail: the game ends"), said[-1]


def test_a_long_save_refused_is_not_tried_back_to_back(tmp_path, monkeypatch):
    w = hove_to_world()
    Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=lambda _line: None).world()
    h = _named(w, "ours")
    clock = [100.0]
    monkeypatch.setattr(owed.time, "monotonic", lambda: clock[0])

    def slow(*_a: Any, **_k: Any) -> Any:
        clock[0] += 30.0
        raise OSError(errno.ENOSPC, "No space left on device")

    monkeypatch.setattr(replay, "save_and_say", slow)
    h.door_act("leave", "Enough.", "the opt_out tool")
    clock[0] = owed._OWED[w].due
    owed.tried_again(w)
    assert owed._OWED[w].due == clock[0] + owed.AGAIN_S


class _Gone(io.StringIO):
    """A terminal's window that takes no line."""

    def write(self, _words: str) -> int:
        raise BrokenPipeError(errno.EPIPE, "Broken pipe")


@pytest.mark.parametrize("fault", [None, "the disk's", "the game's own"])
def test_a_model_that_leaves_in_turn_mode_is_answered_whatever_the_window(
    fault, tmp_path, monkeypatch, capsys
):
    from freesail.agents import repl

    path, sample, reply = (tmp_path / n for n in ("game.json", "next.txt", "reply.txt"))
    line = ["--seed", "7", "--every", "60", "--turn", "--human"]
    line += ["--save", str(path), "--sample", str(sample)]
    assert repl.main(line) == 0
    reply.write_text("> opt_out reason=Enough.", encoding="utf-8")

    def breaks(*_a: Any, **_k: Any) -> Any:
        if fault == "the disk's":
            raise OSError(errno.ENOSPC, "No space left on device")
        raise ValueError("a fault of the test's")

    if fault is not None:
        monkeypatch.setattr(replay, "save_and_say", breaks)
    monkeypatch.setattr("sys.stderr", _Gone())
    assert repl.main([*line, "--load", str(path), "--reply", str(reply)]) == 3
    assert "The station is released: left the game: Enough" in sample.read_text(encoding="utf-8")


def test_the_terminals_door_names_the_file_its_leaving_is_in(tmp_path, monkeypatch, capsys):
    """Another game is under the name it was given, and is to be kept, and the clock is stopped in
    the second the model leaves in: the leaving's save goes beside it, and nothing is said lost."""
    from freesail.agents import repl

    whole = World._second

    def breaks(self: World) -> None:
        whole(self)
        if any(h.agent.released for h in self.agents.values()):
            raise ValueError("a fault of the test's")

    path = tmp_path / "game.json"
    replay.save_to_file(hove_to_world(), path)
    was = path.read_bytes()
    monkeypatch.setattr(World, "_second", breaks)
    monkeypatch.setattr(replay, "replays_unasked", lambda data: False)
    monkeypatch.setattr("sys.stdin", io.StringIO("Fair wind.\n\n> opt_out reason=Enough.\n\n"))
    args = ["--seed", "7", "--every", "60", "--human", "--save", str(path)]
    assert repl.main(args) == repl.EXIT_STOPPED
    err = capsys.readouterr().err
    beside = tmp_path / "game-2.json"
    assert path.read_bytes() == was and beside.exists()
    assert f"Saved to {beside}. " in err and f"Saved to {path}. " not in err
    assert "could not be saved" not in err and len(list(tmp_path.glob("*.json"))) == 2
