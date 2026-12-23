"""Truth 7-998, carried fault 297: a save that fails as a model leaves is told to whoever runs the
game, tried again, and never raised at the model; and where two leave in one second the later
save, which has both leavings, is written over the earlier."""

from __future__ import annotations

import errno
import json
import threading
from typing import Any

import pytest

from freesail.agents import Harness, Reply
from freesail.agents.agent import officer
from freesail.agents.fake import Fake, call
from freesail.agents.harness import SAVES_OWED, save_owed, seating
from freesail.agents.remote import Desk
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from tests.test_agent_api import WEIGHTS, At, Game
from tests.test_crews import hove_to_world
from tests.test_ship_not_there import BRIG, EVERY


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
        assert h.agent.released and w not in SAVES_OWED
    (path,) = tmp_path.glob("*.json")
    assert held[0].last_save == held[1].last_save == str(path)
    assert not any("could not be saved" in s for s in said), said
    monkeypatch.undo()
    # (by the acts too, once carried fault 300's mend is with this: `test_consort_leaving_saved`)
    got = replay.replay(json.loads(path.read_text()), ship_factory)
    for who in ("ours", "the X's"):
        rule = seating(got, "captain", who)
        assert not rule.ok and "left this game for good" in rule.why, who


def test_a_leavings_save_is_put_over_no_other_game_of_the_same_name(tmp_path, monkeypatch):
    """The same seed and tick, and another game: the older stands, and it is said."""
    w, held, said = _two_stations(tmp_path, monkeypatch)
    held[0].door_act("leave", "Enough.", "the opt_out tool", final=True)
    (path,) = tmp_path.glob("*.json")
    other = json.loads(path.read_text())
    other["inputs"][0]["order"] = "another order"
    path.write_text(json.dumps(other))
    held[1].door_act("leave", "Enough.", "the opt_out tool", final=True)
    assert held[1].agent.released and w in SAVES_OWED and held[1].last_save is None
    assert json.loads(path.read_text()) == other
    assert "could not be saved" in said[-1] and "the older save stands" in said[-1]


def _no_room() -> Any:
    """The writing of a file made to fail, as on a full disk, until it is undone."""
    m = pytest.MonkeyPatch()

    def full(path: Any, held: bytes) -> Any:
        raise OSError(errno.ENOSPC, "No space left on device")

    m.setattr(replay, "_written", full)
    return m


@pytest.mark.parametrize("turn", ["in its turn", "while the game has the floor"])
@pytest.mark.parametrize("way", ["opt_out", "stand_down"])
def test_truth_7_998_a_save_that_fails_at_a_leaving_is_not_the_models_to_meet(
    way, turn, tmp_path, monkeypatch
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
    m = _no_room()
    answer = at.reply("", (way, args))  # (answered 200)
    assert "No space" not in json.dumps(answer) and h.agent.released
    if way == "opt_out":
        assert not seating(w, "captain", WEIGHTS).ok
    told = [s for s in g.said if "could not be saved" in s]
    assert len(told) == 1 and told[0].startswith(
        "FreeSail: the game could not be saved (the officer of the watch "
    )
    assert "No space left on device. The leaving is kept in the game" in told[0]
    due = SAVES_OWED[w].due
    save_owed(w, due - 0.1)
    save_owed(w, due)  # tried, and no room yet: not said again
    assert [s for s in g.said if "could not be saved" in s] == told
    m.undo()
    saves = tmp_path / "saves"
    assert not list(saves.glob("*.json"))
    save_owed(w, due + 1.0)
    assert not list(saves.glob("*.json")), "tried before it was due"
    save_owed(w, due + 11.0)
    (path,) = saves.glob("*.json")
    assert w not in SAVES_OWED and g.said[-1].startswith(f"FreeSail: saved to {path}")
    got, _report = replay.load_report(path, ship_factory)
    assert got.agents["officer of the watch"].agent.released
    assert seating(got, "captain", WEIGHTS).ok is (way != "opt_out")
    assert not list(saves.glob(".freesail-*"))


def test_truth_7_998_a_stand_down_ordered_at_the_prompt_meets_no_failed_save_either(tmp_path):
    """`stand down the officer of the watch`, typed at the server's driver: the order is carried
    out and answered, where the failed write came out of it."""
    g = Game(tmp_path, world=hove_to_world())
    w = g.world
    g.desk.world()
    h = _named(w, "ours")
    m = _no_room()
    try:
        g.driver.submit("stand down the officer of the watch")
        w.run(1)
    finally:
        m.undo()
    assert h.agent.released and w in SAVES_OWED and w.fault is None
    assert len([s for s in g.said if "could not be saved" in s]) == 1


def test_truth_7_998_the_trying_again_is_in_no_record_of_the_game(tmp_path):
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
        m = _no_room() if fails else pytest.MonkeyPatch()
        h.door_act("leave", "Enough.", "the opt_out tool", final=True)
        for n in range(1, 13):
            w.run(10)
            if n == 9:
                m.undo()  # there is room again
            if fails and w in SAVES_OWED:
                save_owed(w, SAVES_OWED[w].due)
        assert w not in SAVES_OWED and len(list(folder.glob("*.json"))) == 1
        games.append(w)
    first, second = ({k: v for k, v in w.save().items() if k != "sail_salt"} for w in games)
    assert first == second and games[0].log.digest() == games[1].log.digest()
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        got = replay.replay(json.loads(json.dumps(games[0].save())), ship_factory, road=road)
        assert got.log.digest() == games[0].log.digest()


def test_a_save_owed_is_paid_by_any_save_of_the_game_that_is_written(tmp_path, monkeypatch):
    w = hove_to_world()
    said: list[str] = []
    Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=said.append).world()
    desk = _named(w, "ours")
    m = _no_room()
    desk.door_act("leave", "Enough.", "the opt_out tool", final=True)
    m.undo()
    assert w in SAVES_OWED
    path = replay.save_to_file(w, tmp_path / "the player's.json")
    assert w not in SAVES_OWED
    got, _report = replay.load_report(path, ship_factory)
    assert not seating(got, "captain", "ours").ok


@pytest.mark.parametrize("room", [True, False], ids=["written then", "never written"])
def test_truth_7_998_a_save_owed_is_tried_once_more_as_the_game_ends(room, tmp_path, monkeypatch):
    """The server's driver stopped with the save still owed."""
    g = Game(tmp_path, world=hove_to_world())
    g.desk.world()
    h = _named(g.world, "ours")
    m = _no_room()
    try:
        h.door_act("leave", "Enough.", "the opt_out tool", final=True)
        if room:
            m.undo()
        g.driver.stop()
    finally:
        m.undo()
    assert g.world not in SAVES_OWED
    assert len(list((tmp_path / "saves").glob("*.json"))) == int(room)
    if not room:
        assert g.said[-1] == (
            "FreeSail: the game ends, and could not be saved (the officer of the watch opted out): "
            "No space left on device. That leaving is in no save."
        )


def test_the_drivers_clock_tries_the_save_again(tmp_path, monkeypatch):
    from freesail.agents import harness
    from freesail.ui.console import check_agents_unattended

    w = hove_to_world()
    Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=lambda words: None).world()
    h = _named(w, "ours")
    m = _no_room()
    h.door_act("leave", "Enough.", "the opt_out tool")
    m.undo()
    monkeypatch.setattr(
        harness.time, "monotonic", lambda: SAVES_OWED[w].due if w in SAVES_OWED else 0.0
    )
    check_agents_unattended(w)
    assert w not in SAVES_OWED and len(list(tmp_path.glob("*.json"))) == 1


def test_a_saver_that_fails_and_tells_nobody_is_told_of_all_the_same(capsys):
    w = hove_to_world()
    h = _named(w, "ours")

    def full(world: Any, reason: str) -> str:
        raise OSError(errno.ENOSPC, "No space left on device")

    h.save_fn = full
    h.door_act("leave", "Enough.", "the opt_out tool")
    assert h.agent.released and w in SAVES_OWED
    assert "could not be saved (the officer of the watch opted out)" in capsys.readouterr().err
