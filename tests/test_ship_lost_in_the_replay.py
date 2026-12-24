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
from freesail.agents.agent import captain
from freesail.agents.fake import Fake, call
from freesail.agents.harness import harnesses_of, seating
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.ui.console import Console
from freesail.world.knowledge import players_person
from freesail.world.water import WaterState
from tests.test_between_hulls import _brig_alongside
from tests.test_clock_fault import ROADS
from tests.test_crews import hove_to_world

ANOTHER = {"name": "another", "rules": "0000aaaa1111bbbb"}
BRIG = (
    'ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth, intent: '
    "bound for Falmouth"
)
CAPTAIN = "the X's captain"
SUNK, GONE, END = 150, 180, 420  # she goes down, is let go at the minute, and the save's end


def _sinks(m: Any, at: int = SUNK) -> None:
    whole = World._second

    def goes_down(self: World) -> None:
        whole(self)
        if self.is_followed and self.clock.tick == at and (v := self.vessels.find("X")):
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


def _founders(m: Any, at: int = SUNK) -> None:
    """The frigate goes down, by her own keeper of the water."""
    whole = World._second

    def goes_down(self: World) -> None:
        whole(self)
        if self.is_followed and self.clock.tick == at:
            with self.as_hull(self.first_hull):
                self.water._founder(WaterState(), at)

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
        (offered,) = re.findall(r"Load it with --until (\d+)", words[-1])
        assert int(offered) < SUNK
        before, _report = _loaded(d, tmp_path, road, int(offered))
        assert not before.ship_lost and before.clock.tick == int(offered)
        got, _report = _loaded(d, tmp_path, road, anyway=True)
        assert got.ship_lost and got.clock.tick == END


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


def test_truth_7_998_the_consoles_own_replay_and_the_terminals_stop_so_too(monkeypatch, tmp_path):
    """The two doors that replay without the loader: at the prompt the game in hand is kept."""
    w, _h = _begun()
    w.run(300 - w.clock.tick)
    path = tmp_path / "game.json"
    path.write_text(json.dumps(_saved(w)))
    _founders(monkeypatch)
    c = Console(hove_to_world(), out=io.StringIO())
    in_hand = c.world
    c.handle_line(f"replay {path}")
    said = c.out.getvalue()
    assert c.world is in_hand and "your own ship, went down in the replay" in said
    assert said.rstrip().endswith("The game in hand is as it was.")
    with pytest.raises(SystemExit, match="your own ship, went down in the replay"):
        repl.replay_save(replay.load_file(path), str(path))
