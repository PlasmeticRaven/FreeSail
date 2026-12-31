"""Truth 7-998, carried fault 302, the owner's ruling of 24 December: "leaving for good should hold
in a saved game". A save that has a model's leaving for good, loaded to a tick before it, had the
model at its station again and barred from nothing. It is barred at every moment of that save, and
the station it held at the moment loaded to is empty. A leaving that was not for good is still to
come at a moment before it, as it was."""

from __future__ import annotations

import json
from typing import Any

import pytest

from freesail.agents import OPT_OUT_TOKEN, Harness, Reply, SamplingPolicy
from freesail.agents.agent import officer
from freesail.agents.fake import Fake, call
from freesail.agents.harness import record_final_at_consent, seating
from freesail.agents.remote import make_station
from freesail.api.session import ship_factory
from freesail.core import left_out, replay
from freesail.core.world import World
from tests.test_clock_fault import ROADS, SAID, Broken, frigate_world, tick_breaks
from tests.test_crews import hove_to_world

ANOTHER = {"name": "another", "rules": "0000aaaa1111bbbb"}
BRIG = (
    'ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth, intent: '
    "bound for Falmouth"
)
GONE, STAYS = "the model that left", "a model that stays"
FOR_GOOD = Reply(calls=(call("opt_out", reason="Enough.", final=True),))
WATCH = "officer of the watch"


def _held(hull: Any, station: str, name: str) -> Harness:
    """A station whose model writes a note at each half minute."""

    def act(last: Any, turns: Any) -> Reply:
        return Reply() if "tool_results" in last else Reply(calls=(call("journal", note=name),))

    every = SamplingPolicy.in_lockstep(30, "urgent")
    made = officer(every, world=hull) if station == WATCH else make_station(hull, station, every)
    h = Harness(hull, made, Fake([act], loop=True))
    h.model_name, h.door, h.save_fn = name, "runner", lambda *_: None
    h.start()
    return h


def _leaves(w: World, h: Harness, reply: Reply = FOR_GOOD) -> int:
    """By its own reply, at its next turn: the tick."""
    h.model = Fake([reply], loop=True)
    for _ in range(61):
        w.run(1)
        if h.agent.released:
            return w.clock.tick
    raise AssertionError("it did not leave")


def _loaded(d: dict[str, Any], tmp_path: Any, road: str, to: int | None) -> Any:
    """By the loader, by either road: by the transcripts, as a save of this build's own is loaded,
    and by the acts, as another's."""
    build = dict(ANOTHER) if road == replay.BY_ACTS else d["build"]
    d = d | {"build": build, "builds": [build]}
    path = tmp_path / "game.json"
    path.write_text(json.dumps(d))
    got, report = replay.load_report(path, ship_factory, until_tick=to)
    assert report.road == road
    return got, report


def _on_watch(w: World) -> list[tuple[str, str]]:
    return [
        (h.station.name, h.model_name)
        for hull in w.hulls.values()
        for h in hull.agents.values()
        if h.started and not h.agent.released
    ]


def _barred(w: World, name: str = GONE) -> bool:
    return not seating(w, "captain", name).ok


def _held_to(report: Any) -> list[str]:
    return [ln for ln in report.words if "left this game for good" in ln]


@pytest.fixture(scope="module", params=["ours", "the X's", "in the launch"])
def left_for_good(request) -> tuple[dict[str, Any], int, int, str]:
    """A game in which a model left for good, saved a minute after: the save, the ticks it was
    seated and left at, and its ship."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    hull = w.first_hull
    if request.param == "the X's":
        hull = w.vessels.find("X").crew
    if request.param == "in the launch":
        assert w.submit("go to the launch").kind != "order.rejected"
        hull = w.own
    h = _held(hull, WATCH, GONE)
    _held(w.first_hull, "second officer", STAYS)
    seated = w.clock.tick
    w.run(70)
    left = _leaves(w, h)
    w.run(60)
    return json.loads(json.dumps(w.save())), seated, left, hull.ship.name


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_a_leaving_for_good_holds_at_every_moment_of_the_save(
    road, left_for_good, tmp_path
):
    d, seated, left, ship = left_for_good
    refused = set()
    for to in (seated - 5, seated + 40, left - 1, left):
        got, report = _loaded(d, tmp_path, road, to)
        why = seating(got, "captain", GONE).why
        assert "Enough. It is not" in why
        refused.add(why.partition(", at ")[2].partition("'s station")[0])
        assert got.clock.tick == to and _barred(got), to
        on = [("second officer", STAYS)] if to >= seated else []
        assert _on_watch(got) == on, to
        assert not _barred(got, STAYS) and not _barred(got, "another model")
        words = _held_to(report)
        if to == left:  # the leaving is in the game loaded, and there is nothing to say
            assert not words
            continue
        (said,) = words
        assert said.startswith(f"{GONE} left this game for good at ") and "tick" not in said
        assert ("is empty" in said) is (seated < to), said
        if seated < to and ship != "Amazon":
            assert f"of the {ship.removeprefix('the ')}'s station" in said
        assert not any("parted" in ln or "differ" in ln for ln in report.words), report.words
    # one name for one station, wherever its leaving is kept
    of = "" if ship == "Amazon" else f" of the {ship.removeprefix('the ')}"
    assert refused == {f"the {WATCH}{of}"}


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_the_game_goes_on_from_there_and_its_own_save_has_the_leaving(
    road, left_for_good, tmp_path
):
    """The next save has an ordinary leaving, and nothing new in its form; and either road has the
    game that was played on, second for second, the next model at the station with it."""
    d, _seated, left, ship = left_for_good
    got, _report = _loaded(d, tmp_path, road, left - 20)
    hull = next(h for h in got.hulls.values() if h.ship.name == ship)
    assert not hull.agents[WATCH].agent.deck
    hull.agents[WATCH].reseat(Fake([Reply()], loop=True), identity="the next", door="runner")
    got.run(60)
    saved = json.loads(json.dumps(got.save()))
    assert set(saved) <= set(d) and "leavings_kept" not in saved
    for again_by in ROADS:
        again, report = _loaded(saved, tmp_path, again_by, None)
        assert _barred(again) and (WATCH, "the next") in _on_watch(again), again_by
        assert not _held_to(report)
        for hid, h in got.hulls.items():
            assert again.hulls[hid].log.digest() == h.log.digest(), (again_by, hid)


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_the_bare_replay_has_the_bar_and_not_the_empty_station(road, left_for_good):
    d, _seated, left, _ship = left_for_good
    got = replay.replay(d, ship_factory, until_tick=left - 1, road=road)
    assert _barred(got) and GONE in dict((n, s) for s, n in _on_watch(got))


@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize("given_up", [False, True], ids=["played on", "given up before"])
def test_truth_7_998_a_model_at_two_stations_keeps_the_one_it_played_on_at(
    given_up, road, tmp_path
):
    """It left for good from the one. At the other it played on, and is there still at the moment
    before, as in play; or it had stood down from it first, and no barred model is left sitting."""
    w = frigate_world()
    one, other = _held(w, WATCH, GONE), _held(w, "second officer", GONE)
    w.run(100)
    if given_up:
        other.door_act("stand_down", "the driver stopped", "the door")
        w.run(5)
    _leaves(w, one)
    w.run(40)
    d = json.loads(json.dumps(w.save()))
    got, report = _loaded(d, tmp_path, road, 95)
    assert _barred(got)
    assert _on_watch(got) == ([] if given_up else [("second officer", GONE)])
    (said,) = _held_to(report)
    assert said.count("is empty") == (2 if given_up else 1)


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_of_two_models_in_turn_the_one_that_left_for_good_is_barred(road, tmp_path):
    w = frigate_world()
    h = _held(w, WATCH, GONE)
    w.run(50)
    left = _leaves(w, h)
    h.reseat(Fake([Reply()], loop=True), identity="the second", door="runner")
    w.run(60)
    d = json.loads(json.dumps(w.save()))
    got, _report = _loaded(d, tmp_path, road, 45)
    assert _on_watch(got) == [] and _barred(got) and not _barred(got, "the second")
    got, report = _loaded(d, tmp_path, road, left + 10)
    assert _on_watch(got) == [(WATCH, "the second")] and _barred(got) and not _held_to(report)


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_one_that_left_for_good_at_the_consent_question_is_barred_too(road, tmp_path):
    w = frigate_world()
    _held(w, "second officer", STAYS)
    w.run(90)
    record_final_at_consent(w, WATCH, GONE, "the opt_out tool", "No.")
    refusal = seating(w, "captain", GONE).why
    w.run(30)
    d = json.loads(json.dumps(w.save()))
    got, report = _loaded(d, tmp_path, road, 45)
    assert seating(got, "captain", GONE).why == refusal  # the same words, and when it left
    assert _on_watch(got) == [("second officer", STAYS)]
    (said,) = _held_to(report)
    assert "is empty" not in said
    got.run(20)
    again, _report = _loaded(json.loads(json.dumps(got.save())), tmp_path, road, None)
    assert _barred(again) and again.log.digest() == got.log.digest()


NOT_FOR_GOOD = {
    "by the token": Reply(text=f"{OPT_OUT_TOKEN} Enough."),
    "opt_out, not final": Reply(calls=(call("opt_out", reason="Enough."),)),
    "a stand-down": Reply(calls=(call("stand_down", note="All well."),)),
}


@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize("how", [*NOT_FOR_GOOD, "nobody left"])
def test_truth_7_998_a_save_with_no_leaving_for_good_loads_as_it_did(
    how, road, tmp_path, monkeypatch
):
    """The same log, words and stations as with nothing done: a leaving that was not for good is
    still to come at the moment before it."""
    w = frigate_world()
    h = _held(w, WATCH, GONE)
    w.run(50)
    if how in NOT_FOR_GOOD:
        _leaves(w, h, NOT_FOR_GOOD[how])
    w.run(60)
    d = json.loads(json.dumps(w.save()))
    for to in (45, None):
        got, report = _loaded(d, tmp_path, road, to)
        with monkeypatch.context() as m:
            m.setattr(left_out, "held_to", lambda *_: [])
            was, before = _loaded(d, tmp_path, road, to)
        assert got.log.digest() == was.log.digest() and report.words == before.words
        assert _on_watch(got) == _on_watch(was) and got.leavings_kept == was.leavings_kept
        assert not _barred(got)
    got, _report = _loaded(d, tmp_path, road, 45)
    assert _on_watch(got) == [(WATCH, GONE)] and got.leavings_kept is None


def test_truth_7_998_a_save_whose_stations_acts_are_in_no_record_holds_it_too(tmp_path):
    """One of before package 42: the leaving is in the station's transcript alone."""
    w = frigate_world()
    w.station_acts = w._acts_frames = None  # as such a checkpoint has them
    h = _held(w, WATCH, GONE)
    w.run(50)
    left = _leaves(w, h)
    d = json.loads(json.dumps(w.save()))
    assert not d.get("station_acts")
    for to in (45, left - 1):
        got, report = _loaded(d, tmp_path, replay.BY_TRANSCRIPT, to)
        assert _barred(got) and _on_watch(got) == []
        assert len(_held_to(report)) == 1


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_a_save_of_half_a_second_that_breaks_again_holds_it(
    road, tmp_path, monkeypatch
):
    """A save written inside the second it left in, as every door's was once, the second breaking
    then and again as it is loaded: the load that is offered is to the second before."""
    w = frigate_world()
    h = _held(w, WATCH, GONE)
    w.run(29)
    path = tmp_path / "own.json"
    h.save_fn = lambda world, _why: replay.save_and_say(world, path)
    h.model = Fake([FOR_GOOD], loop=True)
    whole = World._second

    def breaks(self: World) -> None:
        whole(self)
        if self.is_followed and self.clock.tick == 30:
            raise Broken(SAID)

    monkeypatch.setattr(World, "_second", breaks)
    tick_breaks(w)
    d = replay.load_file(path)
    assert d["end_tick"] == 30 and "log_end" not in d
    with pytest.raises(replay.ReplayStopped):
        _loaded(d, tmp_path, road, None)
    got, report = _loaded(d, tmp_path, road, 29)
    assert _barred(got) and _on_watch(got) == [] and len(_held_to(report)) == 1


def _on_from(d: dict[str, Any], tmp_path: Any, road: str, to: int) -> World:
    """The game loaded to a tick and run on past all that the save holds, nobody seating anyone."""
    got, report = _loaded(d, tmp_path, road, to)
    assert len(_held_to(report)) == 1
    got.run(int(d["end_tick"]) + 60 - to)
    return got


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_it_does_not_take_its_station_again_as_the_game_goes_on(
    road, left_for_good, tmp_path
):
    """The cloud reader's: loaded to before it was seated, it took its station by itself when the
    clock came to its old tick; and till then the station was held by it, for whoever asked."""
    d, seated, left, ship = left_for_good
    for to in (seated - 5, seated + 40, left - 1):
        got = _on_from(d, tmp_path, road, to)
        assert GONE not in [name for _station, name in _on_watch(got)] and _barred(got), to
        lines = [e.text for hull in got.hulls.values() for e in hull.log.all() if e.tick > to]
        assert not any(GONE in ln and "takes the station" in ln for ln in lines), to
    got, _report = _loaded(d, tmp_path, road, seated - 5)
    hull = next((h for h in got.hulls.values() if h.ship.name == ship), None)
    if hull is not None:  # (the X is a body of the plan's till she is crewed again)
        assert WATCH not in hull.agents  # another may have it, and is held by nobody
        _held(hull, WATCH, "another model")
        assert (WATCH, "another model") in _on_watch(got)


@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize("aboard", ["ours", "the X's"])
def test_truth_7_998_nor_where_it_was_seated_again_or_relieved_another(aboard, road, tmp_path):
    """Stood down and seated again before it left for good; and at a station another had first."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    hull = w.first_hull if aboard == "ours" else w.vessels.find("X").crew
    h, first = _held(hull, WATCH, GONE), _held(hull, "watcher", "the first there")
    w.run(40)
    for each in (h, first):
        each.door_act("stand_down", "the driver stopped", "the door")
    between = w.clock.tick + 10
    w.run(40)
    h.reseat(Fake([Reply()], loop=True), identity=GONE, door="runner")
    first.reseat(Fake([Reply()], loop=True), identity=GONE, door="runner")
    w.run(30)
    _leaves(w, h)
    first.door_act("stand_down", "the driver stopped", "the door")
    w.run(30)
    d = json.loads(json.dumps(w.save()))
    got = _on_from(d, tmp_path, road, between)
    assert _on_watch(got) == [] and _barred(got)
    got = _on_from(d, tmp_path, road, between - 25)
    assert _on_watch(got) == [("watcher", "the first there")] and _barred(got)


@pytest.mark.parametrize("road", ROADS)
def test_truth_7_998_the_captain_who_left_for_good_gives_none_of_his_old_orders(road, tmp_path):
    w = frigate_world()
    w.run(30)
    h = _held(w, "captain", GONE)

    def orders(last: Any, turns: Any) -> Reply:
        if "tool_results" in last:
            return Reply()
        return Reply(calls=(call("submit_order", text="set the main topsail"),))

    h.model = Fake([orders], loop=True)
    w.run(60)
    _leaves(w, h)
    w.run(30)
    d = json.loads(json.dumps(w.save()))
    assert any("main topsail" in str(a.get("order") or "") for a in d["station_acts"])
    got = _on_from(d, tmp_path, road, 20)
    assert not any("main topsail" in e.text for e in got.log.all()) and not got.agents
