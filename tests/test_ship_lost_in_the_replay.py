"""Truth 7-998, carried fault 329: a ship lost in the replay of a save who lived on in play. The
owner's convoy, saved by another build, was another game when it was replayed, and in it the
consort went down; her captain in play was at his station for hours after, and the load ended at
the next thing he did with "No ship named ... is on the sea". The game goes on without her, as
without one the replay never had, says so, and offers the last moment at which she was there."""

from __future__ import annotations

import io
import json
import re
from typing import Any

import pytest

from freesail.agents import Harness, Reply, SamplingPolicy, repl
from freesail.agents.agent import captain, officer
from freesail.agents.fake import Fake, call
from freesail.agents.harness import harnesses_of, seating
from freesail.agents.remote import make_station
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.ui.console import Console
from freesail.world.knowledge import players_person
from freesail.world.water import WaterState
from tests.test_between_hulls import _brig_alongside
from tests.test_clock_fault import ROADS
from tests.test_crews import hove_to_world
from tests.test_observer import observed_world

ANOTHER = {"name": "another", "rules": "0000aaaa1111bbbb"}
BRIG = (
    'ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth, intent: '
    "bound for Falmouth"
)
CAPTAIN = "the X's captain"
SUNK, GONE, END = 150, 180, 420  # she goes down, is let go at the minute, and the save's end


def _sinks(m: Any, at: int = SUNK, name: str = "X") -> None:
    whole = World._second

    def goes_down(self: World) -> None:
        whole(self)
        if self.is_followed and self.clock.tick == at and (v := self.vessels.find(name)):
            v.done = True

    m.setattr(World, "_second", goes_down)


def _begun() -> tuple[World, Harness]:
    """The frigate and the X, whose captain writes a note and gives an order by turns."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    x = w.vessels.find("X").crew
    n = {"n": 0}

    def act(last: Any, turns: Any) -> Reply:
        if "tool_results" in last:
            return Reply()
        n["n"] += 1
        if n["n"] % 2:
            return Reply(calls=(call("journal", note=f"Note {n['n']}."),))
        return Reply(calls=(call("submit_order", text="say all well"),))

    every = SamplingPolicy.in_lockstep(30, "urgent")
    h = Harness(x, captain(every, world=x), Fake([act], loop=True))
    h.model_name, h.door, h.save_fn = CAPTAIN, "runner", lambda *_: None
    h.start()
    return w, h


def _held_by(hull: Any, station: str, name: str) -> Harness:
    """A station whose model says nothing."""
    made = make_station(hull, station, SamplingPolicy.in_lockstep(30, "urgent"))
    h = Harness(hull, made, Fake([Reply()], loop=True))
    h.model_name, h.door, h.save_fn = name, "runner", lambda *_: None
    h.start()
    return h


def _saved(w: World) -> dict[str, Any]:
    return json.loads(json.dumps(w.save()))


def _loaded(
    d: dict[str, Any], tmp_path: Any, road: str, to: int | None = None, anyway: bool = False
) -> Any:
    """As this build's own save is loaded, or as another's: by the acts, where the save has any
    station at its end to go by them."""
    build = dict(ANOTHER) if road == replay.BY_ACTS else d["build"]
    path = tmp_path / "game.json"
    path.write_text(json.dumps(d | {"build": build, "builds": [build]}))
    got, report = replay.load_report(path, ship_factory, anyway, until_tick=to)
    return got, report


def _said(report: Any) -> list[str]:
    return [ln for ln in report.words if "gone in the replay" in ln]


@pytest.fixture(scope="module")
def lived_on() -> dict[str, Any]:
    w, _h = _begun()
    w.run(END - w.clock.tick)
    return _saved(w)


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_a_ship_lost_in_the_replay_is_said_and_the_game_goes_on(
    road, lived_on, tmp_path, monkeypatch
):
    _sinks(monkeypatch)
    got, report = _loaded(lived_on, tmp_path, road)
    assert report.road == road
    assert got.clock.tick == END and got.vessels.find("X") is None
    (said,) = _said(report)
    assert f"tick {GONE}: the X was gone in the replay, who was there to the save's end" in said
    assert "4 orders among it" in said and "The captain's station aboard her is left empty" in said
    assert not any("never crewed her" in ln for ln in report.words)
    # the moment offered: she is there, and her captain at his station
    (offered,) = re.findall(r"load it with --until (\d+)", said)
    assert int(offered) < SUNK
    before, report = _loaded(lived_on, tmp_path, road, int(offered))
    assert not _said(report) and not before.vessels.find("X").done
    assert [h.model_name for _hull, h in harnesses_of(before)] == [CAPTAIN]
    # her part is in the next save, all her captain wrote with it, and either road of that has the
    # game that was played on, and nothing more to say
    got.run(30)
    saved = _saved(got)
    (part,) = saved["left_out"]
    notes = [e["text"] for e in part["agent_journals"]["captain"] if e["kind"] == "note"]
    wrote = lived_on["hulls"][0]["agent_journals"]["captain"]
    assert notes == [e["text"] for e in wrote if e["kind"] == "note"] and len(notes) > 5
    for by in ROADS:
        again, report = _loaded(saved, tmp_path, by)
        assert not _said(report) and again.log.digest() == got.log.digest(), by
        (kept,) = again.save()["left_out"]
        # (what it counts of the record is of that game's own; by the transcripts what a ship who
        # is gone had done before she went is in no record, whoever she is: carried fault 249, b)
        assert {**kept, "acts": 0} == {**part, "acts": 0}, by
        after = [
            [a for a in s["station_acts"] if a.get("ship") == "ship-1" and a["tick"] > GONE]
            for s in (saved, again.save())
        ]
        assert after[0] and json.loads(json.dumps(after[1])) == after[0], by


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_of_one_lost_after_the_moment_loaded_nothing_false_is_said(
    road, tmp_path, monkeypatch
):
    """The loader checks the log on past the moment asked, by a copy run on, here to the save's end;
    in the copy she is lost, and in the game handed over she is there."""
    w, _h = _begun()
    w.run(GONE + 20 - w.clock.tick)
    d = _saved(w)
    _sinks(monkeypatch)
    got, report = _loaded(d, tmp_path, road, GONE + 19 - 60)
    assert [h.model_name for _hull, h in harnesses_of(got)] == [CAPTAIN]
    assert not _said(report) and not any("never crewed" in ln for ln in report.words)


def test_truth_7_1127_a_log_that_was_never_marked_is_not_said_to_have_been_the_plays(
    lived_on, tmp_path, monkeypatch
):
    """The lead's reader of older saves: told first that the replay could not be checked, for the
    save was made before its log was marked, and a few lines on that the log was the play's until
    the X was gone. Nothing showed it."""
    _sinks(monkeypatch)
    note = {"tick": 30, "stamp": "", "kind": "note", "text": "All as it was.", "by": ""}
    d = lived_on | {"agent_journals": {"master": [note]}}
    unmarked = json.loads(json.dumps(d))
    for block in (unmarked, *unmarked["hulls"], *unmarked.get("hull_logs", [])):
        for key in ("log_marks", "log_ticks", "log_end"):
            block.pop(key, None)
    said = {}
    for save in (d, unmarked):
        _got, report = _loaded(save, tmp_path, replay.BY_TRANSCRIPT, GONE + 10)
        assert _said(report)
        (said[save is d],) = [ln for ln in report.words if "the log is not touched by it" in ln]
        assert (replay.UNMARKED_WORDS in report.words) == (save is unmarked)
        assert any("was the play's" in ln for ln in report.words) == (save is d)
    assert f"was the play's until Forenoon watch (10:03), tick {GONE}" in said[True]
    assert said[False].endswith("the log is not touched by it, and is as replayed.")


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_one_who_was_lost_in_play_too_and_later_is_said_with_when(
    road, tmp_path, monkeypatch
):
    w, _h = _begun()
    with monkeypatch.context() as m:
        _sinks(m, at=350)
        w.run(END - w.clock.tick)
    d = _saved(w)
    assert [g["gone"] for g in d["ships_gone"]] == [360]
    _sinks(monkeypatch)
    got, report = _loaded(d, tmp_path, road)
    (said,) = _said(report)
    assert "who was there till Forenoon watch (10:06), tick 360 in the game as it was" in said
    assert got.clock.tick == END


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_one_who_was_lost_in_play_as_in_the_replay_is_not_spoken_of(
    road, tmp_path, monkeypatch
):
    _sinks(monkeypatch)
    w, h = _begun()
    w.run(GONE + 20 - w.clock.tick)
    h.door_act("leave", "Enough.", "the opt_out tool", final=True)  # his ship gone from under him
    w.run(END - w.clock.tick)
    got, report = _loaded(_saved(w), tmp_path, road)
    assert not _said(report) and got.left_out is None
    assert not any("parted" in ln for ln in report.words), report.words
    assert not seating(got, "captain", CAPTAIN).ok


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_her_captains_leaving_for_good_after_she_was_lost_is_held_to(
    road, tmp_path, monkeypatch
):
    w, h = _begun()
    w.run(300 - w.clock.tick)
    h.door_act("leave", "Enough.", "the opt_out tool", final=True)
    w.run(END - w.clock.tick)
    _sinks(monkeypatch)
    got, report = _loaded(_saved(w), tmp_path, road)
    assert len(_said(report)) == 1 and not seating(got, "captain", CAPTAIN).ok


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_what_the_player_ordered_aboard_her_is_not_done_aboard_his_own(
    road, tmp_path, monkeypatch
):
    """He followed her: an order that names no ship was hers, and not the frigate's."""
    w, _h = _begun()
    w.follow("X")
    w.run(300 - w.clock.tick)
    w.submit("call all hands")
    w.run(END - w.clock.tick)
    d = _saved(w)
    _sinks(monkeypatch)
    got, report = _loaded(d, tmp_path, road)
    (said,) = _said(report)
    assert "You were following her, and are following the Amazon now" in said
    assert got.own is got.first_hull.own
    assert not any(e.tick >= 300 and "all hands" in e.text.lower() for e in got.log.all())
    # nor by the next save, whose own orders after it are given
    got.submit("say all is well")
    got.run(5)
    again, _report = _loaded(_saved(got), tmp_path, road)
    assert again.log.digest() == got.log.digest()


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_the_ship_the_player_is_in_is_no_ship_to_go_on_without(
    road, tmp_path, monkeypatch
):
    """His boat has put him aboard the X, and she goes down in the replay: the load stops, in
    words, and the moment offered has him there; asked for all the same, it goes on."""
    w, _vessel, brig = _brig_alongside()
    him = w.people.captain
    assert w.submit(f"send the boat to the X with {him.name}").kind != "order.rejected"
    for _ in range(3600):
        w.run(1)
        if him.hull == brig.id:
            break
    aboard = w.clock.tick
    assert players_person(w) is him and him.hull == brig.id
    w.run(300)
    d = _saved(w)
    _sinks(monkeypatch, at=aboard + 90)
    with pytest.raises(replay.ReplayRefused) as refused:
        _loaded(d, tmp_path, road)
    words = refused.value.report.words
    assert words[0].startswith("Not loaded: ") and words[-1] == replay.HIS_SHIP_GONE
    (said,) = [ln for ln in words if "gone in the replay" in ln]
    (offered,) = re.findall(r"load it with --until (\d+)", said)
    before, _report = _loaded(d, tmp_path, road, int(offered))
    assert players_person(before).hull == brig.id and not before.vessels.find("X").done
    got, report = _loaded(d, tmp_path, road, anyway=True)
    assert got.clock.tick == aboard + 300 and len(_said(report)) == 1
    assert d.pop("player_in") == brig.id and [m["ship"] for m in d.pop("his_moves")] == [brig.id]
    # he may have left her since, in play, and an older save cannot tell: he is not refused it
    got, report = _loaded(d, tmp_path, road)
    assert got.clock.tick == aboard + 300 and len(_said(report)) == 1
    lines = report.words
    (his,) = [
        ln for ln in lines if ln.startswith("You were aboard the X when the replay lost her.")
    ]
    assert "You are handed over aboard the Amazon. This save does not say when you left her." in his
    assert players_person(got).hull == got.followed == got.first_hull.id
    # and a save that says he was in another at its end, she being there in play, loads and is right
    got, report = _loaded(d | {"player_in": "the ship"}, tmp_path, road)
    assert got.clock.tick == aboard + 300 and players_person(got).hull == got.first_hull.id


def _founders(m: Any, at: int = SUNK, odd: int = 0) -> None:
    """The frigate goes down, by her own keeper of the water; with a line of no game but this one
    in her log at the tick `odd`."""
    whole = World._second

    def goes_down(self: World) -> None:
        whole(self)
        if self.is_followed and self.clock.tick in (at, odd):
            with self.as_hull(self.first_hull):
                if self.clock.tick == at:
                    self.water._founder(WaterState(), at)
                else:
                    self.record("routine", "agent.spoke", "A word that was never said.")

    m.setattr(World, "_second", goes_down)


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_the_players_own_ship_lost_in_the_replay_stops_the_load(
    road, tmp_path, monkeypatch
):
    w, _h = _begun()
    for at in (100, 300):  # so that her log has a line on either side of it
        w.run(at - w.clock.tick)
        w.submit("say all is well")
    w.run(END - w.clock.tick)
    d = _saved(w)
    d["system"] = {"kind": "No such system", "python": "0.0"}
    with monkeypatch.context() as m:
        _founders(m)
        with pytest.raises(replay.ReplayRefused) as refused:
            _loaded(d, tmp_path, road)
        words = refused.value.report.words
        assert f"tick {SUNK}, the Amazon, your own ship, went down in the replay" in words[-1]
        assert any(ln.startswith("It was made on another system (No such system") for ln in words)
        (offered,) = re.findall(r"load it with --until (\d+)", words[-1])
        assert int(offered) < SUNK
        assert "In the game as it was played she was not lost. You are in her" in words[-1]
        assert not any("known to be one" in ln for ln in words)
        before, _report = _loaded(d, tmp_path, road, int(offered))
        assert not before.ship_lost and before.clock.tick == int(offered)
        got, report = _loaded(d, tmp_path, road, anyway=True)
        assert got.ship_lost and got.clock.tick == END
        (said,) = [ln for ln in report.words if "went down in the replay" in ln]
        assert "she was not lost" in said and "no game to go on" not in said
        # a save from before it said so cannot tell, and nobody is refused his game for that
        del d["first_ship_foundered"]
        got, report = _loaded(d, tmp_path, road)
        assert got.ship_lost and got.clock.tick == END
        (said,) = [ln for ln in report.words if "went down in the replay" in ln]
        assert "this save cannot tell" in said and f"--until {offered}" in said


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_the_players_own_ship_lost_in_play_as_well_loads_as_it_did(
    road, tmp_path, monkeypatch
):
    _founders(monkeypatch)
    w, _h = _begun()
    w.run(END - w.clock.tick)
    got, report = _loaded(_saved(w), tmp_path, road)
    assert got.ship_lost and got.log.digest() == w.log.digest()
    assert not any("went down in the replay" in ln for ln in report.words)


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_the_players_own_ship_lost_at_another_time_in_play_is_told_by_the_save(
    road, tmp_path, monkeypatch
):
    """Play lost her too, and later: loaded to the end there is nothing to stop for, and to a moment
    at which play had her still it stops, and says when play lost her."""
    then = SUNK + 100
    with monkeypatch.context() as m:
        _founders(m, at=then)
        w, _h = _begun()
        for at in (100, then - 20):
            w.run(at - w.clock.tick)
            w.submit("say all is well")
        assert w.save()["first_ship_foundered"] is None
        w.run(END - w.clock.tick)
    d = _saved(w)
    assert d["first_ship_foundered"] == then
    _founders(monkeypatch)
    got, report = _loaded(d, tmp_path, road)
    (said,) = [ln for ln in report.words if "your own ship, went down" in ln]
    at = f"{replay.stamp_at(d, then)}, tick {then}"
    assert got.ship_lost and f"she was lost too, at {at}." in said
    # the next save has it of the game played on, which is the replay's
    assert got.save()["first_ship_foundered"] == SUNK
    with pytest.raises(replay.ReplayRefused) as refused:
        _loaded(d, tmp_path, road, to=then - 10)
    assert f"she was not lost until {at}. You are in her" in refused.value.report.words[-1]


@pytest.fixture(scope="module")
def lost_her_and_went_on() -> tuple[dict[str, Any], int]:
    """The owner's case: the player goes aboard the X, his own ship founders after, and he plays on
    for an hour and more. The save, and when she was lost."""
    w, _vessel, brig = _brig_alongside()
    him = w.people.captain
    assert w.submit(f"send the boat to the X with {him.name}").kind != "order.rejected"
    for _ in range(3600):
        w.run(1)
        if him.hull == brig.id:
            break
    lost = w.clock.tick + 700
    with pytest.MonkeyPatch.context() as m:
        _founders(m, at=lost)
        w.run(700 + 4000)
    assert players_person(w) is him and him.hull == brig.id
    return _saved(w), lost


@pytest.mark.parametrize("told", [True, False], ids=["the save says", "by her log"])
@pytest.mark.parametrize("later", [400, -300], ids=["later", "sooner"])
def test_truth_7_998_his_own_ship_lost_in_both_and_he_aboard_another_goes_on(
    told, later, lost_her_and_went_on, tmp_path, monkeypatch
):
    """Both games lost her, at two times, and had parted before either: the game he saved is the
    one he went on with, and it opens, with every line true."""
    d, lost = lost_her_and_went_on
    d = dict(d)
    if not told:
        del d["first_ship_foundered"]
    end, down = d["end_tick"], lost + later
    _founders(monkeypatch, at=down, odd=lost - 650)
    got, report = _loaded(d, tmp_path, replay.BY_TRANSCRIPT)
    assert got.clock.tick == end and got.first_hull.ship_lost
    assert players_person(got).hull == "ship-1"
    assert any(ln.startswith("Its replay parted from the game") for ln in report.words)
    (said,) = [ln for ln in report.words if "went down in the replay" in ln]
    assert said.startswith(f"At {replay.stamp_at(d, down)}, tick {down}, the Amazon, your own ship")
    if told:
        assert f"she was lost too, at {replay.stamp_at(d, lost)}, tick {lost}." in said
    else:
        (about,) = re.findall(r"she was lost too, by about .*, tick (\d+): her log", said)
        assert lost <= int(about) < lost + 600
    assert "there is no game" not in said
    (offered,) = re.findall(r"load it with --until (\d+)", said)
    before, report = _loaded(d, tmp_path, replay.BY_TRANSCRIPT, int(offered))
    assert not before.first_hull.ship_lost
    assert not any("went down" in ln for ln in report.words)


def _with_a_watcher() -> tuple[World, Harness]:
    """`_begun`, and a watcher at his station on the player's ship to the end of it, as the owner's
    game had: so another build's next save goes by the acts too."""
    w, h = _begun()
    for hull in (w.first_hull, h.world):
        _held_by(hull, "watcher", "a watcher")
    return w, h


def test_truth_7_998_what_was_done_aboard_her_before_she_was_lost_is_done_again_by_the_next_save(
    tmp_path, monkeypatch
):
    w, _h = _with_a_watcher()
    w.run(END - w.clock.tick)
    d, xid = _saved(w), w.vessels.find("X").id
    _sinks(monkeypatch)
    got, report = _loaded(d, tmp_path, replay.BY_ACTS)
    (said,) = _said(report)
    assert "The stations aboard her are left empty (captain and watcher)" in said
    again = _saved(got)
    (block,) = again["left_out"]
    assert block["since"] == GONE
    there, _report = _loaded(d, tmp_path, replay.BY_ACTS, SUNK - 10)
    twice, report = _loaded(again, tmp_path, replay.BY_ACTS, SUNK - 10)
    assert not _said(report)
    hers = twice.hulls[xid]
    assert {n for n, h in hers.agents.items() if not h.agent.released} == {"captain", "watcher"}
    assert hers.log.digest() == there.hulls[xid].log.digest()


def _visiting(home: bool) -> tuple[World, int, int]:
    """Our officer of the watch goes aboard the X, and home again or not: the game, and a tick at
    which he is aboard her."""
    w, _vessel, brig = _brig_alongside()
    every = SamplingPolicy.in_lockstep(30, "urgent")

    def notes(last: Any, turns: Any) -> Reply:
        if "tool_results" in last:
            return Reply()
        return Reply(calls=(call("journal", note="All as it was."),))

    h = Harness(w, officer(every, world=w), Fake([notes], loop=True))
    h.model_name, h.door, h.save_fn = "our officer", "runner", lambda *_: None
    h.start()
    him = w.stations.holder("officer of the watch")
    assert w.submit(f"send the boat to the X with {him.name}").kind != "order.rejected"
    while h not in brig.agents.values():
        w.run(1)
        assert w.clock.tick < 4000
    aboard = w.clock.tick
    w.run(200)
    if home:
        h.model = Fake(
            [Reply(calls=(call("submit_order", text="come aboard"),)), Reply()], loop=False
        )
        while h in brig.agents.values():
            w.run(1)
            assert w.clock.tick < 8000
        h.model = Fake([notes], loop=True)
    w.run(200)
    return w, aboard, w.clock.tick


AT_HOME = ("set the royals", "say all is well", "take in the royals", "go below")


@pytest.fixture(scope="module")
def visited_her() -> tuple[dict[str, Any], int, int]:
    """The player goes aboard the X by his boat, sends for his own and is home, and gives four
    orders there: the save, and when he was aboard her and home."""
    w, _vessel, brig = _brig_alongside()
    him = w.people.captain
    assert w.submit(f"send the boat to the X with {him.name}").kind != "order.rejected"
    ticks = []
    for there in (brig.id, w.first_hull.id):
        while w.followed != there or him.hull != there:
            w.run(1)
            assert w.clock.tick < 6000
        ticks.append(w.clock.tick)
        w.run(100)
        if there == brig.id:
            w.submit("say she is a fine brig")
            assert w.submit("come aboard").kind != "order.rejected"
    for order in AT_HOME:
        assert w.submit(order).kind != "order.rejected"
        w.run(20)
    return _saved(w), ticks[0], ticks[1]


def _done_at_home(w: World, since: int) -> list[str]:
    said = [e.text.lower() for e in w.first_hull.log.all() if e.tick >= since]
    return [o for o in AT_HOME if any(o.removeprefix("say ") in t for t in said)]


@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize("age", ["now", "older"])
def test_truth_7_998_what_he_ordered_at_home_after_a_visit_to_her_is_done(
    age, road, visited_her, tmp_path, monkeypatch
):
    """The second reader's: his coming home is no input, and every order he gave after a ship was
    lost under him was thrown away, those given in his own ship too, without a word."""
    d, aboard, home = visited_her
    if age == "older":
        new = ("his_moves", "player_in", "first_ship_foundered")
        d = {k: v for k, v in d.items() if k not in new}
    else:
        assert [(m["tick"], m["ship"]) for m in d["his_moves"]] == [
            (aboard, "ship-1"),
            (home, "the ship"),
        ]
    _sinks(monkeypatch, at=aboard + 50)
    got, report = _loaded(d, tmp_path, road)
    log = got.first_hull.log
    assert _done_at_home(got, home) == [*AT_HOME]
    assert not any("a fine brig" in e.text for e in log.all())
    assert players_person(got).hull == got.followed == "the ship"
    (his,) = [ln for ln in report.words if ln.startswith("You were aboard the X when")]
    assert "2 orders you gave from then on, aboard her or in a boat, are left out." in his
    if age == "older":  # and of a moment before he gave any, nothing is said of the first of them
        _got, early = _loaded(d, tmp_path, road, home)
        (said,) = [ln for ln in early.words if ln.startswith("You were aboard the X when")]
        assert "is given there. This save does not say when you were home." in said
        assert "0 orders" not in said and "the first of those" not in said
    if age == "now":
        at = f"{replay.stamp_at(d, home)}, tick {home}"
        assert f"From {at}, you are aboard the Amazon, as you were in the game as it was" in his
    else:
        called = next(e["tick"] for e in d["inputs"] if e.get("order") == "come aboard")
        at = f"{replay.stamp_at(d, called)}, tick {called}"
        assert f"From {at}, when you called your boat, you are aboard the Amazon" in his
        assert "This save does not say when you were home" in his
    assert f"is given there: {len(AT_HOME)} orders." in his


@pytest.mark.parametrize("age", ["now", "older"])
def test_truth_7_998_the_save_after_that_visit_is_the_same_game_at_its_next_loads(
    age, visited_her, tmp_path, monkeypatch
):
    """By either road, and at the load after that; and it has him where he is."""
    d, aboard, _home = visited_her
    if age == "older":
        new = ("his_moves", "player_in", "first_ship_foundered")
        d = {k: v for k, v in d.items() if k not in new}
    _sinks(monkeypatch, at=aboard + 50)
    got, _report = _loaded(d, tmp_path, replay.BY_TRANSCRIPT)
    got.submit("say all is well")
    got.run(5)
    saved = _saved(got)
    assert saved["player_in"] == "the ship" and saved["his_moves"][-1]["ship"] == "the ship"
    for by in ROADS:
        again, report = _loaded(saved, tmp_path, by)
        assert again.first_hull.log.digest() == got.first_hull.log.digest(), by
        assert players_person(again).hull == again.followed == "the ship"
        assert not any("You were aboard" in ln or "parted" in ln for ln in report.words)
    third, report = _loaded(_saved(again), tmp_path, ROADS[0])
    assert third.first_hull.log.digest() == got.first_hull.log.digest()
    assert not any("parted" in ln for ln in report.words)


@pytest.mark.parametrize("part", ["this build's", "played in part under another"])
def test_truth_7_998_with_no_station_left_in_it_the_next_save_goes_by_the_acts_too(
    part, tmp_path, monkeypatch
):
    """The second reader's: her captain's the only station, and gone with her, the next save went by
    the transcripts, which had nothing of what he did before, and was another game."""
    w, _h = _begun()
    w.run(END - w.clock.tick)
    _sinks(monkeypatch)
    got, _report = _loaded(_saved(w), tmp_path, replay.BY_TRANSCRIPT)
    saved = _saved(got)
    assert not replay.agent_records(saved)
    if part != "this build's":
        saved["builds"] = [dict(ANOTHER), saved["build"]]
    path = tmp_path / "again.json"
    path.write_text(json.dumps(saved))
    again, report = replay.load_report(path, ship_factory)
    assert report.road == replay.BY_ACTS
    assert not any("parted" in ln for ln in report.words)
    assert again.log.digest() == got.log.digest()
    hers = [a for a in saved["station_acts"] if a.get("ship") == "ship-1" and a["tick"] < SUNK]
    kept = [a for a in _saved(again)["station_acts"] if a.get("ship") == "ship-1"]
    assert hers and [a for a in kept if a["tick"] < SUNK] == hers


def test_truth_7_998_a_consort_just_lost_is_said_to_be(tmp_path, monkeypatch):
    """Loaded to a moment between her loss and her being let go, she is handed over sunk; and where
    the save cannot tell that she lived on, or she is lost in play as well, nothing is said."""
    w, _h = _begun()
    w.run(END - w.clock.tick)
    d = _saved(w)
    _sinks(monkeypatch)
    _got, report = _loaded(d, tmp_path, replay.BY_TRANSCRIPT, SUNK + 5)
    assert any("The X is lost in the replay at the moment loaded" in ln for ln in report.words)
    for to in (SUNK - 1, GONE):
        _got, report = _loaded(d, tmp_path, replay.BY_TRANSCRIPT, to)
        assert not any("at the moment loaded" in ln for ln in report.words)
    w, _h = _begun()
    w.run(SUNK + 5 - w.clock.tick)
    _got, report = _loaded(_saved(w), tmp_path, replay.BY_TRANSCRIPT)
    assert not any("lost in the replay" in ln for ln in report.words)


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_where_the_replay_has_him_in_another_ship_the_save_governs(
    road, visited_her, tmp_path, monkeypatch
):
    """The replay does not take him to the X: what he ordered aboard her is given to her all the
    same, the loader says that the two part there, and he is handed over where the save has him."""
    d, aboard, home = visited_her
    whole = World.follow_him

    def not_to_her(self: World, hid: str, **by_a_load: Any) -> None:
        if hid != "ship-1" or self.clock.tick != aboard or by_a_load:
            whole(self, hid, **by_a_load)

    with monkeypatch.context() as m:
        m.setattr(World, "follow_him", not_to_her)
        got, report = _loaded(d, tmp_path, road)
        there, said = _loaded(d, tmp_path, road, aboard + 50)
    x = got.vessels.find("X").crew
    assert any("a fine brig" in e.text for e in x.log.all())
    assert not any("a fine brig" in e.text for e in got.first_hull.log.all())
    assert _done_at_home(got, home) == [*AT_HOME]
    assert not any(e.kind == "order.rejected" for e in got.first_hull.log.all() if e.tick > home)
    for words in (report.words, said.words):
        assert any(
            f"tick {aboard}: in the game as it was played you were with the X, and in" in ln
            for ln in words
        )
    assert there.followed == players_person(there).hull == x.id
    # and the save of that game has him there too, the replay of it having him so
    saved = _saved(there)
    assert saved["player_in"] == saved["his_moves"][-1]["ship"] == x.id


@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize("where", ["at home in play", "away in play"])
def test_truth_7_998_a_game_played_on_after_the_save_governed_is_in_its_next_save(
    where, road, visited_her, tmp_path
):
    """The view's reader's, both ways round: the load had put him where the save has him, which was
    in no record that a replay made again, and the orders he gave after it were refused."""
    d, aboard, home = visited_her
    d = json.loads(json.dumps(d))
    if where == "at home in play":  # and in the replay he does not send for his boat
        (e,) = [e for e in d["inputs"] if e.get("order") == "come aboard"]
        e["order"], to = "say I stay", home + 30
    else:  # and in the replay he never went
        (e,) = [e for e in d["inputs"] if str(e.get("order")).startswith("send the boat to the X")]
        e["order"], to = "say I stay at home", aboard + 60
    got, report = _loaded(d, tmp_path, road, to)
    there = "the ship" if where == "at home in play" else "ship-1"
    assert got.followed == players_person(got).hull == there
    assert any("and in the replay you were not. You are kept" in ln for ln in report.words)
    n = len(got.hulls[there].log.all())
    first = got.submit("set the royals")
    assert (first.kind == "order.rejected") is (there == "ship-1")  # a visitor's there
    got.submit("say I am here")
    got.run(120)
    got.submit("say all is well")
    got.run(5)
    assert any("I am here" in e.text for e in got.hulls[there].log.all()[n:])
    saved = _saved(got)
    for by in ROADS:
        again, report = _loaded(saved, tmp_path, by)
        for hid, hull in got.hulls.items():
            assert [e.line() for e in again.hulls[hid].log.all()] == [
                e.line() for e in hull.log.all()
            ], (by, hid)
        assert again.followed == players_person(again).hull == there
        assert not any("you were with" in ln or "parted" in ln for ln in report.words), by
        assert _saved(again)["his_moves"] == saved["his_moves"]


FAR = BRIG.replace("49 30 N", "49 31 N")


def _never_gone() -> tuple[World, Any]:
    """The player orders the boat to the X, who is too far for her, and is refused."""
    w = hove_to_world()
    w.world_order(FAR)
    w.world_order('ship "X": order heave to for a watch')
    w.run(61)
    him = w.people.captain
    e = w.submit(f"send the boat to the X with {him.name}")
    assert e.kind == "order.rejected" and "beyond a boat's pull" in e.text
    return w, him


def _with_her_near(w: World) -> dict[str, Any]:
    """The save, with the X where the boat can pull to her: the game's own rule then takes the order
    that it refused in play."""
    return json.loads(json.dumps(w.save()).replace("49 31 N", "49 30 N"))


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_a_save_that_says_he_never_left_his_ship_governs_as_well(road, tmp_path):
    """The view's reader's: a record with no move in it governed nothing, and a replay that took him
    to the X gave her every order he had given at home."""
    w, him = _never_gone()
    w.run(1500)
    for order in AT_HOME:
        assert w.submit(order).kind != "order.rejected"
        w.run(20)
    d = _with_her_near(w)
    assert d["his_moves"] == [] and d["player_in"] == "the ship"
    got, report = _loaded(d, tmp_path, road)
    assert _done_at_home(got, 1500) == [*AT_HOME]
    assert not any(e.kind == "order.rejected" for e in got.first_hull.log.all() if e.tick > 1500)
    assert players_person(got).hull == got.followed == "the ship"
    (went,) = [m for m in got.his_moves if m["ship"] == "ship-1"]
    said = [ln for ln in report.words if "you were with the Amazon" in ln]
    assert len(said) == 1 and f"tick {went['tick']}" in said[0], report.words
    assert not any(ln.startswith("The log shown is") for ln in report.words)
    # the next save is that game, by either road, and has no parting of its own to tell
    saved = _saved(got)
    assert saved["player_in"] == "the ship"
    for by in ROADS:
        again, report = _loaded(saved, tmp_path, by)
        assert again.first_hull.log.digest() == got.first_hull.log.digest(), by
        assert players_person(again).hull == again.followed == "the ship"
        assert not any("you were with" in ln or "parted" in ln for ln in report.words), by


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_at_the_very_second_of_the_parting_he_is_where_the_save_has_him(road, tmp_path):
    """An order given in that second, and a load to it: he is not left in the wrong ship for one."""
    w, _him = _never_gone()
    w.run(1100)
    got, _report = _loaded(_with_her_near(w), tmp_path, road)
    then = got.his_moves[0]["tick"]  # as the replay's boat puts him aboard the X
    w, _him = _never_gone()
    w.run(then - w.clock.tick)
    for order in ("say I am at home", "set the royals"):
        assert w.submit(order).kind != "order.rejected"
    w.run(30)
    d = _with_her_near(w)
    without = d | {"inputs": [e for e in d["inputs"] if e["tick"] < then]}
    for save, orders in ((d, 2), (without, 0)):
        for to in (then, None):
            got, report = _loaded(save, tmp_path, road, to)
            assert players_person(got).hull == got.followed == "the ship", (orders, to)
            assert [m["tick"] for m in got.his_moves if m["ship"] == "ship-1"] == [then]
            log = [e for e in got.first_hull.log.all() if e.tick >= then]
            assert not any(e.kind == "order.rejected" for e in log), (orders, to)
            assert (
                sum("royals" in e.text and e.kind == "order.accepted" for e in log) == orders // 2
            )
            (said,) = [ln for ln in report.words if "you were with the Amazon" in ln]
            assert f"tick {then}" in said


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_a_ship_he_followed_by_choice_is_his_view_and_not_his_place(road, tmp_path):
    """He follows another ship by a driver's word and never leaves his own; the replay takes him to
    the X. He is at home, following whom he followed, and what he ordered there is hers."""
    w, _him = _never_gone()
    w.world_order(BRIG.replace('"X"', '"Y"').replace("5 29 W", "5 31 W"))
    w.run(61)
    w.follow("Y")
    w.run(1500)
    w.submit("say she is a fine brig")
    w.run(20)
    d = _with_her_near(w)
    assert d["his_moves"] == [] and w.followed == "ship-2"
    got, report = _loaded(d, tmp_path, road)
    assert got.followed == "ship-2" and players_person(got).hull == "the ship"
    y = got.vessels.find("Y").crew
    assert any("a fine brig" in e.text for e in y.log.all())
    assert any("The log shown is the Y's" in ln for ln in report.words)
    saved = _saved(got)
    again, report = _loaded(saved, tmp_path, road)
    assert again.followed == "ship-2" and players_person(again).hull == "the ship"
    assert not any("you were with" in ln for ln in report.words)


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_he_is_held_to_the_save_in_a_ship_he_already_followed(road, tmp_path):
    """The view's reader's: he watches the X from home, and the replay takes him to her. The ship
    followed is the same, and nothing showed that he was not where the save has him."""
    w, _him = _never_gone()
    w.follow("X")
    w.run(1200)
    w.follow("Amazon")
    w.run(20)
    for order in AT_HOME:
        assert w.submit(order).kind != "order.rejected"
        w.run(20)
    d = _with_her_near(w)
    assert d["his_moves"] == [] and d["player_in"] == "the ship"
    got, report = _loaded(d, tmp_path, road)
    assert [m["ship"] for m in got.his_moves] == ["ship-1", "the ship"]
    assert players_person(got).hull == got.followed == "the ship"
    assert _done_at_home(got, 1261) == [*AT_HOME]
    assert not any(e.kind == "order.rejected" for e in got.first_hull.log.all() if e.tick > 1261)
    (said,) = [ln for ln in report.words if "you were with the Amazon" in ln]
    assert f"tick {got.his_moves[0]['tick']}" in said
    for by in ROADS:
        again, report = _loaded(_saved(got), tmp_path, by)
        assert again.first_hull.log.digest() == got.first_hull.log.digest(), by
        assert not any("you were with" in ln for ln in report.words), by


@pytest.fixture(scope="module")
def watched_and_went() -> tuple[dict[str, Any], int, int]:
    """`visited_her`, but that he follows the X by a driver's word as his boat pulls to her."""
    w, _vessel, brig = _brig_alongside()
    him = w.people.captain
    assert w.submit(f"send the boat to the X with {him.name}").kind != "order.rejected"
    w.follow("X")
    ticks = []
    for there in (brig.id, w.first_hull.id):
        while him.hull != there or (there != brig.id and w.followed != there):
            w.run(1)
            assert w.clock.tick < 6000
        ticks.append(w.clock.tick)
        w.run(100)
        if there == brig.id:
            assert w.submit("come aboard").kind != "order.rejected"
    for order in AT_HOME:
        assert w.submit(order).kind != "order.rejected"
        w.run(20)
    return _saved(w), ticks[0], ticks[1]


@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize("age", ["now", "older"])
def test_truth_7_998_his_going_aboard_a_ship_he_already_followed_is_known(
    age, road, watched_and_went, tmp_path, monkeypatch
):
    """The view's reader's: nothing was written down as he went aboard, and with her lost under him
    in the replay what he ordered at home was left out, and he was handed over in her."""
    d, aboard, home = watched_and_went
    assert [(m["tick"], m["ship"]) for m in d["his_moves"]] == [
        (aboard, "ship-1"),
        (home, "the ship"),
    ]
    if age == "older":
        new = ("his_moves", "player_in", "first_ship_foundered")
        d = {k: v for k, v in d.items() if k not in new}
    true, report = _loaded(d, tmp_path, road)  # where the replay runs true it is the game played
    assert _done_at_home(true, home) == [*AT_HOME] and players_person(true).hull == "the ship"
    assert not any("parted" in ln or "you were with" in ln for ln in report.words)
    _sinks(monkeypatch, at=aboard + 50)
    got, report = _loaded(d, tmp_path, road)
    assert _done_at_home(got, home) == [*AT_HOME]
    assert players_person(got).hull == got.followed == "the ship"
    (his,) = [ln for ln in report.words if ln.startswith("You were aboard the X when")]
    assert "1 order you gave from then on" in his and f"{len(AT_HOME)} orders." in his
    assert not any("You were following her" in ln for ln in report.words)
    if age == "now":
        assert "1 order among it" in _said(report)[0]
    for by in ROADS:
        again, report = _loaded(_saved(got), tmp_path, by)
        assert again.first_hull.log.digest() == got.first_hull.log.digest(), by
        assert players_person(again).hull == again.followed == "the ship"


def test_truth_7_998_seated_as_an_officer_his_going_aboard_is_written_down_too(
    tmp_path, monkeypatch
):
    """His seat goes with him and the ship followed does not: the record has him in the one and his
    view in the other, and with her lost under him the load stops."""
    from freesail.agents.seat import seat_player

    w, _vessel, brig = _brig_alongside()
    seat_player(w, "second officer")
    him = w.stations.holder("second officer")
    assert w.submit(f"send the boat to the X with {him.name}").kind != "order.rejected"
    while him.hull != brig.id:
        w.run(1)
        assert w.clock.tick < 4000
    aboard = w.clock.tick
    w.run(90)
    d = _saved(w)
    at = {"tick": aboard, "after_inputs": len(w.inputs), "ship": brig.id, "view": "the ship"}
    assert d["his_moves"] == [at] and d["player_in"] == brig.id
    got, report = _loaded(d, tmp_path, replay.BY_ACTS)
    assert got.followed == "the ship" and _saved(got)["his_moves"] == [at]
    assert not any("you were with" in ln or "parted" in ln for ln in report.words)
    _sinks(monkeypatch, at=aboard + 30)
    with pytest.raises(replay.ReplayRefused):
        _loaded(d, tmp_path, replay.BY_ACTS)
    got, report = _loaded(d, tmp_path, replay.BY_ACTS, anyway=True)
    assert _saved(got)["player_in"] == got.followed == "the ship"
    assert any("You are handed over aboard the Amazon." in ln for ln in report.words)


@pytest.fixture(scope="module")
def came_home() -> tuple[dict[str, Any], int]:
    w, aboard, _end = _visiting(home=True)
    return _saved(w), aboard


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_a_visitor_lost_with_her_leaves_his_own_ships_station_empty_and_no_other(
    road, came_home, tmp_path, monkeypatch
):
    """The second reader's: a visitor's notes are written down under his station at home, and the X
    was said to have an officer of the watch; and that ours was empty was not said."""
    d, aboard = came_home
    _sinks(monkeypatch, at=aboard + 30)
    got, report = _loaded(d, tmp_path, road)
    assert not [h for _x, h in harnesses_of(got) if h.started and not h.agent.released]
    (said,) = _said(report)
    assert "left empty (" not in said and "officer of the watch's station aboard her" not in said
    assert (
        "The Amazon's officer of the watch's station is empty too, which was held to the save's "
        "end in the game as it was played. To take the game up"
    ) in said
    (offered,) = re.findall(r"load it with --until (\d+)", said)
    before, report = _loaded(d, tmp_path, road, int(offered))
    assert not _said(report)
    assert [h.model_name for _x, h in harnesses_of(before)] == ["our officer"]


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_a_ship_lost_with_anothers_number_is_not_said_to_be_her(
    road, tmp_path, monkeypatch
):
    """The replay does not make the X, and the Y, made after her, has her number and is lost: the X
    was never there to be lost, and no moment at which she was is offered."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.world_order(BRIG.replace('"X"', '"Y"').replace("49 30 N", "49 31 N"))
    w.run(300)  # nothing was done aboard her till after the Y is lost
    _held_by(w.vessels.find("X").crew, "captain", CAPTAIN)
    w.run(END - w.clock.tick)
    d = _saved(w)
    whole = World._apply_world_order

    def without_her(self: World, text: str, source: str, by: str = "") -> Any:
        return whole(self, text.replace(BRIG, "note: no brig"), source, by)

    monkeypatch.setattr(World, "_apply_world_order", without_her)
    _sinks(monkeypatch, name="Y")
    got, report = _loaded(d, tmp_path, road)
    assert not _said(report), report.words
    assert any("the X was not there in the replay" in ln for ln in report.words), report.words
    assert not any("since" in b for b in got.save().get("left_out") or [])


def test_truth_7_998_the_next_save_goes_by_the_acts_says_what_it_carries_and_is_the_same_game(
    tmp_path, monkeypatch
):
    """By the transcripts what a lost ship's people had done before she went was in nothing that was
    played back, and the next save was another game from its first minute."""
    w, _h = _with_a_watcher()
    w.run(END - w.clock.tick)
    d = _saved(w)
    _sinks(monkeypatch)
    got, _report = _loaded(d, tmp_path, replay.BY_TRANSCRIPT)
    again = _saved(got)
    assert replay.road_of(d) == replay.BY_TRANSCRIPT and replay.road_of(again) == replay.BY_ACTS
    path = tmp_path / "again.json"
    for _load in range(2):
        path.write_text(json.dumps(again))
        twice, report = replay.load_report(path, ship_factory)
        assert report.road == replay.BY_ACTS and twice.log.digest() == got.log.digest()
        (carried,) = [ln for ln in report.words if "earlier load" in ln]
        at = f"{replay.stamp_at(d, GONE)}, tick {GONE}"
        assert carried.startswith(f"The X was lost at {at}, as an earlier load")
        assert not _said(report) and not any("parted" in ln for ln in report.words)
        again = _saved(twice)
    there, report = replay.load_report(path, ship_factory, until_tick=SUNK - 10)
    x = there.vessels.find("X").crew
    assert not x.agents["captain"].agent.released
    assert not any("earlier load" in ln for ln in report.words)


def test_truth_7_998_orders_an_earlier_load_left_out_are_not_counted_again(tmp_path, monkeypatch):
    """A second save is replayed, and the X lost sooner in it: of her orders those are left out that
    were given till she went in the game it is a save of, and none that was never given in it."""
    w, _h = _with_a_watcher()
    w.run(END - w.clock.tick)
    _sinks(monkeypatch)
    got, _report = _loaded(_saved(w), tmp_path, replay.BY_ACTS)
    again = _saved(got)
    _sinks(monkeypatch, at=100)
    _sooner, report = _loaded(again, tmp_path, replay.BY_ACTS)
    (said,) = _said(report)
    hers = [e for e in again["station_acts"] if e.get("ship") == "ship-1" and "order" in e]
    orders = [e["tick"] for e in hers if 120 < e["tick"] <= GONE]
    assert len(orders) == 1 < len([e for e in hers if e["tick"] > 120])
    assert "1 order among it" in said and f"tick {GONE} in the game as it was played" in said


def test_truth_7_998_a_moment_just_after_his_own_ship_is_lost_is_no_moment_to_play_from(
    tmp_path, monkeypatch
):
    """No mark of her log lies between the loss and the moment: the save's own word is asked; and
    where it has none the loader says that it cannot tell."""
    w, _h = _begun()
    w.run(END - w.clock.tick)
    d = _saved(w)
    _founders(monkeypatch)
    for to in (SUNK, SUNK + 10):
        with pytest.raises(replay.ReplayRefused, match="she was not lost. You are in her") as stop:
            _loaded(d, tmp_path, replay.BY_TRANSCRIPT, to)
        assert not any("handed over" in ln for ln in stop.value.report.words)
        assert any("The moment asked is" in ln for ln in stop.value.report.words)
    del d["first_ship_foundered"]
    got, report = _loaded(d, tmp_path, replay.BY_TRANSCRIPT, SUNK + 10)
    assert got.ship_lost and any("this save cannot tell" in ln for ln in report.words)


def test_truth_7_998_the_first_ship_is_spoken_of_where_another_is_the_players():
    """He commands the X, and the first ship goes down in the replay alone: a line, and no stop."""
    w, _h = _begun()
    w.run(END - w.clock.tick)
    w.__dict__["_players"] = w.vessels.find("X").id
    d = _saved(w)
    with w.as_hull(w.first_hull):
        w.water._founder(WaterState(), END)
    ((down, said),), stop = replay._ships_foundered(d, w, None)
    assert down == END and stop is None
    assert "the Amazon went down in the replay. In the game as it was played she was not" in said


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_an_observer_who_followed_a_ship_was_never_aboard_her(road, tmp_path):
    """A world observed begins with nobody aboard a ship and none followed: a ship followed there
    by a driver's word, and the view given back, are no going aboard and no parting, in this load
    nor in the next save's, by either road; nor in a save from before his moves were written."""
    w, _sf = observed_world()
    w.run(5)
    w.follow("Two Brothers")
    hers = w.followed
    w.run(5)
    watching = _saved(w)
    w.follow("nobody")
    w.run(5)
    assert hers and watching["his_moves"] == []

    def quiet(save: dict[str, Any], followed: str | None, by: str) -> World:
        got, report = _loaded(save, tmp_path, by)
        assert got.followed == followed and not got.his_moves
        assert not [ln for ln in report.words if "parted" in ln or "aboard" in ln], report.words
        return got

    again = _saved(quiet(watching, hers, road))
    for by in ROADS:
        quiet(again, hers, by)
    quiet(_saved(w), None, road)
    quiet({k: v for k, v in watching.items() if k != "his_moves"}, hers, road)


def test_truth_7_998_no_moment_is_offered_that_the_load_would_stop_at_too(tmp_path, monkeypatch):
    """The X is lost after the player's own ship, for whom the load stops: the X's own moment is
    not offered, with --replay-anyway or without."""
    w, _h = _begun()
    w.run(END - w.clock.tick)
    d = _saved(w)
    _founders(monkeypatch, at=70)
    _sinks(monkeypatch, at=200)
    with pytest.raises(replay.ReplayRefused) as refused:
        _loaded(d, tmp_path, replay.BY_TRANSCRIPT)
    words = refused.value.report.words
    (hers,) = [ln for ln in words if "gone in the replay" in ln]
    assert "--until" not in hers
    offered = re.findall(r"--until (\d+)", " ".join(words))
    assert offered and all(int(t) < 70 for t in offered)
    for t in offered:
        got, _report = _loaded(d, tmp_path, replay.BY_TRANSCRIPT, int(t))
        assert not got.ship_lost
    _got, report = _loaded(d, tmp_path, replay.BY_TRANSCRIPT, anyway=True)
    (hers,) = _said(report)
    assert "--until" not in hers
    downs = [ln for ln in report.words if " in the replay" in ln and ln.startswith("At ")]
    assert len(downs) == 2 and "went down" in downs[0]  # in the order they were lost


def test_truth_7_998_a_boat_done_with_in_the_replay_of_an_older_save_is_not_passed_over():
    """A save from before ships done with were written down cannot tell whether a boat of the first
    ship's lived on in play: the loader says what it does know."""
    w = hove_to_world()
    w.ships_gone = [{"id": "the ship:launch", "name": "the Amazon's launch", "gone": 90}]
    d = {"hulls": [{"id": "the ship:launch", "name": "the Amazon's launch"}]}
    (said,) = replay._missing_hulls(d, w, set())
    assert "a log of the Amazon's launch, crewed as a ship of her own" in said
    assert "crewed her too, and was done with her before the end" in said
    assert not replay._missing_hulls(d, w, {"the ship:launch"})


def test_a_ships_name_with_its_own_article_is_given_no_second():
    assert [replay._the(n) for n in ("La Reina", "the Amazon's launch", "Lark")] == [
        "La Reina",
        "the Amazon's launch",
        "the Lark",
    ]


def test_truth_7_998_the_consoles_own_replay_and_the_terminals_stop_so_too(monkeypatch, tmp_path):
    """The two doors that replay without the loader: at the prompt the game in hand is kept."""
    w, _h = _begun()
    w.run(300 - w.clock.tick)
    path = tmp_path / "game.json"
    path.write_text(json.dumps(_saved(w)))
    _founders(monkeypatch)  # (the save says that play did not lose her)
    c = Console(hove_to_world(), out=io.StringIO())
    in_hand = c.world
    c.handle_line(f"replay {path}")
    said = c.out.getvalue()
    assert c.world is in_hand and "your own ship, went down in the replay" in said
    assert said.rstrip().endswith("The game in hand is as it was.")
    with pytest.raises(SystemExit, match="your own ship, went down in the replay"):
        repl.replay_save(replay.load_file(path), str(path))


@pytest.mark.parametrize("road", ROADS)
def test_a_ship_he_visits_that_founders_in_the_replay_alone_is_said_to_have_gone_down(
    road, tmp_path, monkeypatch
):
    """The door's reader on d79acd3c0, a should (package 151): a ship that FOUNDERS with the
    player's person in her is kept, so the load of a save whose replay founders the ship he
    visits goes on; it said that her log was another game's and not that she went down under
    him. Said once, in the loader's own words for a ship gone down in the replay, and not
    stopped: he is handed over aboard her."""
    from freesail.world.water import WaterState

    w, _vessel, brig = _brig_alongside()
    him = w.people.captain
    assert w.submit(f"send the boat to the X with {him.name}").kind != "order.rejected"
    for _ in range(3600):
        w.run(1)
        if him.hull == brig.id:
            break
    aboard = w.clock.tick
    w.run(300)
    d = _saved(w)
    whole = World._second

    def goes_down(self: World) -> None:
        whole(self)
        if self.is_followed and self.clock.tick == aboard + 90:
            x = self.vessels.find("X")
            if x is not None and x.crew is not None:
                with self.as_hull(x.crew):
                    x.crew.water._founder(WaterState(), self.clock.tick)

    monkeypatch.setattr(World, "_second", goes_down)
    got, report = _loaded(d, tmp_path, road)
    assert got.clock.tick == aboard + 300 and players_person(got).hull == brig.id
    assert got.hulls[str(brig.id)].ship.extra.get("foundered") == aboard + 90
    said = [ln for ln in report.words if "went down in the replay" in ln]
    assert len(said) == 1 and f"tick {aboard + 90}, the X went down in the replay." in said[0]
    assert "your own ship" not in said[0] and "load it with --until" in said[0]
