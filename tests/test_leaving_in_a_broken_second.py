"""Truth 7-998, carried fault 302: a model that leaves in a second that then breaks has left. The
second is taken out of the game's record, and the leaving went with it: every later save of the
stopped game had the station held again, and a model that had left for good was barred from
nothing. A leaving is the model's own word, and is kept as of the last whole second; what the game
itself did in the second (a station let go as her ship strikes) is undone with it."""

from __future__ import annotations

import json
import threading
from typing import Any

import pytest

from freesail.agents import OPT_OUT_TOKEN, Harness, Reply, SamplingPolicy
from freesail.agents.agent import officer
from freesail.agents.fake import Fake, call
from freesail.agents.harness import seating
from freesail.agents.remote import Desk, _save_in
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from tests.test_between_hulls import _brig_alongside
from tests.test_clock_fault import (
    ROADS,
    SAID,
    Broken,
    _goes_across,
    _held,
    frigate_world,
    tick_breaks,
)
from tests.test_crews import hove_to_world

BRIG = (
    'ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth, intent: '
    "bound for Falmouth"
)
OURS, HERS = "a model aboard us", "a model aboard the X"
ANOTHER = {"name": "another", "rules": "0000aaaa1111bbbb"}
FAILS = "the leaving would not be written"
NOTE = "Nothing in sight, and the glass steady."
WAYS = {
    "for good": Reply(calls=(call("opt_out", reason="Enough.", final=True),)),
    "by the token": Reply(text=OPT_OUT_TOKEN),
    "a stand-down with a note": Reply(calls=(call("stand_down", note=NOTE),)),
    "a stand-down and no note": Reply(calls=(call("stand_down"),)),
}


def _broken_as_they_leave(
    leavers: list[str], way: str, monkeypatch: Any, fails: str = "", saves: Any = None
) -> Any:
    """Our officer and the X's, each a model's, and the second in which the leavers have left broken
    at its end; the act of the one who `fails`, made again, made to raise; each leaving's own save
    by the desk in the folder `saves`, if one is given. The game and the two."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    goes: set[str] = set()

    def seated(hull: Any, name: str) -> Harness:
        def act(last: Any, turns: Any) -> Reply:
            if "tool_results" in last:
                return Reply()
            return WAYS[way] if name in goes else Reply(calls=(call("journal", note="Here."),))

        policy = SamplingPolicy.in_lockstep(60, "urgent")
        h = Harness(hull, officer(policy, world=hull), Fake([act], loop=True))
        h.model_name, h.door, h.save_fn = name, "mcp", lambda *_: None
        if saves is not None:
            h.save_fn = lambda world, why: _save_in(saves, h.__dict__["said"].append, world, why)
            h.__dict__["said"] = []
        h.start()
        return h

    held = {OURS: seated(w.first_hull, OURS), HERS: seated(w.vessels.find("X").crew, HERS)}
    w.run(70)
    goes.update(leavers)
    whole = World._second

    def breaks_as_they_leave(self: World) -> None:
        whole(self)
        if self.is_followed and all(held[n].agent.released for n in leavers):
            raise Broken(SAID)

    def cannot(*_a: Any, **_k: Any) -> Any:
        raise RuntimeError(FAILS)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", breaks_as_they_leave)
        if fails:
            m.setattr(held[fails], "door_act", cannot, raising=False)
        with pytest.raises(Broken, match=SAID):
            w.run(61)
    return w, held


@pytest.mark.parametrize("way", WAYS)
@pytest.mark.parametrize("who", [OURS, HERS])
def test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left(who, way, monkeypatch):
    w, held = _broken_as_they_leave([who], way, monkeypatch)
    gone = held[who].agent
    kept = w.fault.kept
    assert w.clock.tick == kept and gone.released
    (left,) = gone.leavings  # once, and of the last whole second
    assert left.tick == kept and left.final is (way == "for good")
    notes = [e.text for e in held[who].journal.entries if e.kind == "agent.handover"]
    assert [NOTE in n for n in notes] == ([True] if way == "a stand-down with a note" else [])

    saved = json.loads(json.dumps(w.save()))
    for road in ROADS:
        got = replay.replay(saved, ship_factory, road=road)
        assert got.clock.tick == kept
        on_watch = [
            h.model_name
            for hull in got.hulls.values()
            for h in hull.agents.values()
            if not h.agent.released
        ]
        assert on_watch == [name for name in held if name != who], road
        rule = seating(got, "captain", who)
        if way.startswith("a stand-down"):
            assert rule.ok and not rule.ask_again, road
        else:
            assert rule.ask_again if way == "by the token" else not rule.ok, road
        for hid, hull in w.hulls.items():
            assert got.hulls[hid].log.digest() == hull.log.digest(), (road, hid)
            for name, journal in hull.agent_journals.items():
                assert got.hulls[hid].agent_journals[name].save() == journal.save(), (road, hid)


def test_truth_7_998_with_the_deck_a_stand_down_and_a_leaving_after_it_are_both_kept(monkeypatch):
    """The lieutenant with the deck stands down with his note, and his model then leaves for good,
    all in the second that breaks: both are in the record, in their order, and the deck is back."""
    w = frigate_world()
    h = _held(w, "second officer", every=30)
    him = w.stations.holder("second officer").name
    w.submit(f"{him}, you have the deck")
    w.run(29)
    assert h.agent.deck
    h.model = Fake([Reply(calls=(call("stand_down", note=NOTE),))], loop=True)
    whole = World._second

    def leaves_twice(self: World) -> None:
        whole(self)
        assert h.agent.released
        last = Reply(calls=(call("opt_out", reason="And gone.", final=True),))
        assert h.heard_after_release(last, h.model_name)
        raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", leaves_twice)
        tick_breaks(w)
    saved = json.loads(json.dumps(w.save()))
    games = [replay.replay(saved, ship_factory, road=r) for r in ROADS]
    for game in (w, *games):
        a = game.agents["second officer"].agent
        assert [(x.how, x.tick, x.final) for x in a.leavings] == [
            ("stood down", 29, False),
            ("opted out", 29, True),
        ]
        assert a.released and not a.deck and game.log.digest() == w.log.digest()
        assert not seating(game, "captain", h.model_name).ok
        assert any(NOTE in e.text for e in game.log.all() if e.tick == 29)


@pytest.mark.parametrize("who", [OURS, HERS])
def test_truth_7_998_the_leavings_own_save_is_of_the_last_whole_second_and_has_it(
    who, monkeypatch, tmp_path
):
    """The save a door writes at the leaving is asked in the second that breaks, and written once
    that is out of the record: the breaking second is not in it to break again as it is loaded,
    nor the model held at the second before, who left for good."""
    w, held = _broken_as_they_leave([who], "for good", monkeypatch, saves=tmp_path)
    assert len(held[who].__dict__["said"]) == 1  # once, and not again as the leaving is made again
    (path,) = tmp_path.iterdir()  # and no checkpoint of a stopped game
    held[who].save_fn(w, "asked again")
    assert len(held[who].__dict__["said"]) == 2  # and its door's saver is its own still
    saved = replay.load_file(path)
    assert saved["end_tick"] == w.fault.kept and saved["log_end"]
    for road in ROADS:
        got = replay.replay(saved, ship_factory, road=road)
        assert got.clock.tick == w.fault.kept and not seating(got, "captain", who).ok, road
        there = [h for hull in got.hulls.values() for h in hull.agents.values()]
        assert [h.agent.released for h in there if h.model_name == who] == [True], road


@pytest.mark.parametrize("fails", [OURS, HERS])
def test_truth_7_998_no_models_leaving_is_lost_by_the_failure_of_anothers(fails, monkeypatch):
    """The journals' reader's: both leave for good in the second that breaks, and the one's leaving
    cannot be made again. The other's is, and it is barred by both roads. The one is not held
    again in the stopped game, and the fault's own account says what failed."""
    w, held = _broken_as_they_leave([OURS, HERS], "for good", monkeypatch, fails=fails)
    (other,) = {OURS, HERS} - {fails}
    assert [x.tick for x in held[other].agent.leavings] == [w.fault.kept]
    assert FAILS in w.fault.trace and fails in w.fault.trace and other not in w.fault.trace
    assert "its leaving is held to there and in every save of the game" in w.fault.trace
    for h in held.values():
        assert h.agent.released and not seating(w, "captain", h.model_name).ok
    saved = json.loads(json.dumps(w.save()))
    for road in ROADS:
        got = replay.replay(saved, ship_factory, road=road)
        assert not seating(got, "captain", other).ok, road
        on_watch = [h for x in got.hulls.values() for h in x.agents.values()]
        assert [h.agent.released for h in on_watch if h.model_name == other] == [True], road


@pytest.mark.parametrize("by", ["the captain", "the ship"])
def test_truth_7_998_anothers_stand_down_is_undone_whatever_reason_it_gives(by, monkeypatch):
    """Whose word it was is told by who gave it, and not by the reason's words alone."""
    w = frigate_world()
    h = _held(w, "second officer", every=30)
    w.run(20)
    whole = World._second

    def stood_down(self: World) -> None:
        whole(self)
        h.stand_down("its own word", by=by)
        raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", stood_down)
        tick_breaks(w)
    saved = json.loads(json.dumps(w.save()))
    for road in ROADS:
        got = replay.replay(saved, ship_factory, road=road)
        assert not got.agents["second officer"].agent.released, road
        assert got.log.digest() == w.log.digest(), road


def test_truth_7_998_one_carried_to_another_ship_who_then_stands_down_has_left(monkeypatch):
    """A boat puts our officer aboard the brig in the second that breaks, and he stands down there,
    by another station's name: his own word still, kept at the station where he was."""
    w, _vessel, _brig = _brig_alongside()
    h, across = _goes_across(w)
    home, whole = h.station.name, World._second

    def lands_and_leaves(self: World) -> None:
        whole(self)
        if self.is_followed and across():
            assert h.station.name != home
            h.stand_down_by_word(NOTE)
            raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", lands_and_leaves)
        with pytest.raises(Broken, match=SAID):
            w.run(3600)
    assert h.station.name == home and [x.tick for x in h.agent.leavings] == [w.fault.kept]
    saved = json.loads(json.dumps(w.save()))
    for road in ROADS:
        got = replay.replay(saved, ship_factory, road=road)
        assert got.agents[home].agent.released, road
        assert got.log.digest() == w.log.digest(), road


@pytest.mark.parametrize("acts", [True, False], ids=["its acts in the record", "an older game"])
def test_truth_7_998_a_leaving_sent_after_an_earlier_release_leaves_that_as_it_was(
    acts, monkeypatch
):
    """The guard's reader's: a station stood down some seconds before, whose model sends its leaving
    for good in the second that breaks. It is not made to leave its station anew: when it was
    released, by whom and why are as they were, in a game taken up from a checkpoint of before the
    stations' acts were in the record too, and the log is the one a load writes."""
    w = frigate_world()
    if not acts:
        w.station_acts = w._acts_frames = None  # as such a checkpoint has them
    h = _held(w, "second officer", every=30)
    w.run(20)
    h.door_act("stand_down", "the driver stopped", "the door")
    w.run(5)

    def released() -> tuple[Any, ...]:
        a = h.agent
        return a.released, a.released_tick, a.released_reason

    was, whole = released(), World._second

    def leaves_for_good(self: World) -> None:
        whole(self)
        last = Reply(calls=(call("opt_out", reason="And gone.", final=True),))
        assert h.heard_after_release(last, h.model_name)
        raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", leaves_for_good)
        tick_breaks(w)
    assert was == (True, 20, "stood down by the door: the driver stopped") == released()
    assert [(x.how, x.tick) for x in h.agent.leavings] == [("stood down", 20), ("opted out", 25)]
    (line,) = [e.text for e in w.log.all() if e.tick == 25 and e.kind == "agent.opted_out"]
    assert "already released (stood down by the door" in line
    saved = json.loads(json.dumps(w.save()))
    for road in ROADS if acts else ROADS[:1]:
        got = replay.replay(saved, ship_factory, road=road)
        assert not seating(got, "captain", h.model_name).ok, road
        assert got.log.digest() == w.log.digest(), road


@pytest.mark.parametrize("acts", [True, False], ids=["its acts in the record", "an older game"])
@pytest.mark.parametrize("way", ["for good", "by the token"])
@pytest.mark.parametrize(
    "at", ["before anything", "at its note", "at the log's line", "at the end"]
)
def test_truth_7_998_a_leaving_that_could_not_be_made_again_is_held_to_all_the_same(
    at, way, acts, monkeypatch, tmp_path
):
    """Wherever the making again fails: whoever left for good is barred in every save of the stopped
    game, and one that left by its own word is asked again, by each road; and the leaving is of
    the last whole second, and no moment that never came in this game."""
    w = frigate_world()
    if not acts:
        w.station_acts = w._acts_frames = None  # as a checkpoint of before package 42 has them
    h = _held(w, "second officer", every=30)
    w.run(29)
    h.model = Fake([WAYS[way]], loop=True)
    whole, fails = World._second, {"now": False}
    held_by, name = {
        "before anything": (h, "door_act"),
        "at its note": (h, "note"),
        "at the log's line": (w, "record"),
        "at the end": (h, "_save"),
    }[at]
    real = getattr(held_by, name)

    def cannot(*a: Any, **k: Any) -> Any:
        if fails["now"]:
            raise RuntimeError(FAILS)
        return real(*a, **k)

    def breaks(self: World) -> None:
        whole(self)
        fails["now"] = True
        raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", breaks)
        m.setattr(held_by, name, cannot)
        tick_breaks(w)
    assert FAILS in w.fault.trace and h.agent.released
    assert {x.tick for x in h.agent.leavings} == {29} and h.agent.released_tick == 29
    saved = json.loads(json.dumps(w.save()))
    games = [replay.replay(saved, ship_factory, road=r) for r in (ROADS if acts else ROADS[:1])]
    for game in (w, *games):
        rule = seating(game, "captain", h.model_name)
        assert rule.left is not None and rule.left.tick == 29
        assert not rule.ok if way == "for good" else rule.ask_again
    for game in games:
        again = game.agents["second officer"].agent
        # its record has nothing of the leaving where the act failed before it was begun
        assert again.released or at == "before anything"
        assert len(again.leavings) + len(game.leavings_kept or []) == 1  # one leaving, once
    if way != "for good":
        return
    # and whoever loads it, to its end by name or without, is shown no barred model at a station
    for road in ROADS if acts else ROADS[:1]:
        build = dict(ANOTHER) if road == replay.BY_ACTS else saved["build"]
        path = tmp_path / "game.json"
        path.write_text(json.dumps(saved | {"build": build, "builds": [build]}))
        for to in (None, 29):
            game, report = replay.load_report(path, ship_factory, until_tick=to)
            assert report.road == road
            desk = Desk(threading.RLock(), lambda g=game: g, saves_dir=tmp_path)
            (row,) = desk.stations()
            assert row["state"] == "released", (road, to)
            assert not seating(game, "captain", h.model_name).ok
            assert len(game.agents["second officer"].agent.leavings) == 1
            assert not game.leavings_kept
            said = [ln for ln in report.words if "left this game for good" in ln]
            emptied = road == replay.BY_TRANSCRIPT and at == "before anything"
            assert len(said) == emptied, (road, to)
            assert all("second officer's station" in ln and "is empty" in ln for ln in said)
            assert not any("after the moment loaded" in ln for ln in said)


LEAVES_BY = (
    "for good",
    "by the token",
    "a stand-down with a note",
    "a stand-down and no note",
    "for good, after a release",
)


def test_a_leaving_after_a_yes_in_a_second_that_breaks_is_kept_as_a_new_one(monkeypatch):
    """Carried fault 627: the station has one of its model's already, answered with a yes, and the
    word said after that is made again after the fault with the mark that it is new."""
    w = frigate_world()
    h = _held(w, "second officer", every=30)
    w.run(10)
    h.door_act("leave", "", "the token")
    h.door_act("asked", h.model_name, "yes")
    w.run(19)
    whole = World._second

    def leaving(self: World) -> None:
        whole(self)
        assert "now kept" in h.heard_after_release(WAYS["by the token"], h.model_name)
        raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", leaving)
        tick_breaks(w)
    assert "could not be made again" not in w.fault.trace
    saved = json.loads(json.dumps(w.save()))
    for game in (w, *(replay.replay(saved, ship_factory, road=r) for r in ROADS)):
        a = game.agents["second officer"].agent
        assert [(x.tick, x.asked) for x in a.leavings] == [(10, "yes"), (29, "")]
        assert seating(game, "captain", h.model_name).ask_again
        assert game.log.digest() == w.log.digest()


@pytest.mark.parametrize("at", ["its journal", "the log"])
@pytest.mark.parametrize("way", LEAVES_BY)
def test_truth_7_998_one_fault_in_the_leaving_itself_does_not_lose_it(way, at, monkeypatch):
    """The code reader's: the note or the log's line of a leaving raised in the model's own turn,
    and that broke the second before the leaving was kept anywhere; the guard had nothing to make
    again, and the model was at its station, free to be seated, with not a word of it."""
    w = frigate_world()
    h = _held(w, "second officer", every=30)
    him = w.stations.holder("second officer").name
    if way != "a stand-down and no note":  # with the deck one is asked for
        w.submit(f"{him}, you have the deck")
    w.run(29)
    after = way == "for good, after a release"
    if after:
        h.door_act("stand_down", "the driver stopped", "the door")
    else:
        h.model = Fake([WAYS[way]], loop=True)
    whole, fails = World._second, {"left": 0}
    held_by, name = (h, "note") if at == "its journal" else (w, "record")
    real = getattr(held_by, name)

    def once(*a: Any, **k: Any) -> Any:
        kind = str(k.get("kind") or (a[1] if len(a) > 1 else ""))
        if fails["left"] and kind in ("agent.opted_out", "agent.stopped", "agent.handover"):
            fails["left"] = 0
            raise Broken(SAID)
        return real(*a, **k)

    def leaving(self: World) -> None:
        fails["left"] = 1
        whole(self)
        if after:
            h.heard_after_release(WAYS["for good"], h.model_name)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", leaving)
        m.setattr(held_by, name, once)
        tick_breaks(w)
    assert not fails["left"] and "could not be made again" not in w.fault.trace
    saved = json.loads(json.dumps(w.save()))
    for game in (w, *(replay.replay(saved, ship_factory, road=r) for r in ROADS)):
        a = game.agents["second officer"].agent
        assert a.released and a.leavings[-1].tick == 29 and not a.deck
        rule = seating(game, "captain", h.model_name)
        if way.startswith("for good"):
            assert not rule.ok
        else:
            assert rule.ok and rule.ask_again is (way == "by the token")
        assert game.log.digest() == w.log.digest()


@pytest.mark.parametrize("at", ["its journal", "the log"])
@pytest.mark.parametrize("way", ["for good", "a stand-down", "for good, after a release"])
def test_truth_7_998_a_leaving_by_a_door_is_saved_whatever_its_words_meet(
    way, at, monkeypatch, tmp_path
):
    """The view's reader's: made between two seconds, as a model's own leaving by its door is, one
    whose note failed was in no save till the game's next, and had no line in the log."""
    w = frigate_world()
    h = _held(w, "second officer", every=30)
    w.run(29)
    h.save_fn = lambda world, why: _save_in(tmp_path, lambda _said: None, world, why)
    act = ("leave", "Enough.", "the opt_out tool")
    if way == "a stand-down":
        act = ("stand_down", "Enough.", "the door")
    if way == "for good, after a release":
        h.door_act("stand_down", "the driver stopped", "the door")
        act = ("left_after", *act[1:])
    held_by, name = (h, "note") if at == "its journal" else (w, "record")
    for older in tmp_path.iterdir():
        older.unlink()

    def fails(*_a: Any, **_k: Any) -> Any:
        raise OSError(FAILS)

    lines = len(w.log.all())
    with monkeypatch.context() as m:
        m.setattr(held_by, name, fails)
        with pytest.raises(OSError, match=FAILS):
            h.door_act(*act, final=way != "a stand-down")
    assert h.agent.released and w.fault is None
    if at == "its journal":
        assert [e.kind.split(".")[0] for e in w.log.all()[lines:]] == ["agent"]
    (path,) = tmp_path.glob("*.json")
    for road in ROADS:
        game = replay.replay(replay.load_file(path), ship_factory, road=road)
        assert game.agents["second officer"].agent.released, road
        assert seating(game, "captain", h.model_name).ok is (way == "a stand-down"), road
