"""Carried fault 504: a ship whose captain's station a model held is taken, and a model is sent
aboard her as prize master. His seat was entered over the one that was there: the taken model was
told nothing, its seat was in no list of the game and in no save, and a replay by the transcripts,
with nobody to seat in her, became another game from its first second."""

from __future__ import annotations

import json
from typing import Any

import pytest

from freesail.agents import consent, remote
from freesail.agents import director as D
from freesail.agents import harness as harness_mod
from freesail.agents.agent import OPT_OUT_TOKEN
from freesail.agents.director import log_of
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.world import crews, seats
from freesail.world import movement as M
from tests import test_replies_placed as scenes
from tests.test_between_hulls import _brig_alongside
from tests.test_claude_door import no_real_program, started  # noqa: F401
from tests.test_clock_fault import SAID, Broken, tick_breaks
from tests.test_director import seat_director
from tests.test_director_door import directed_harbour  # noqa: F401
from tests.test_mcp_server import WEIGHTS, Game
from tests.test_replies_placed import (
    EVERY,
    FOUGHT_AT_SEED,
    Fake,
    answer,
    call,
    first_action,
    lines,
    officer,
    seat,
    strike_scene,
)
from tests.test_ship_lost_in_the_replay import ANOTHER

KEPT = "captain, taken in the prize"
TOLD = (
    "The captain stood down by the handover: taken in the prize. The station is released and may "
    "be taken again. The game is saved."
)


def opened(world: Any, tmp_path: Any, road: str) -> Any:
    path = replay.save_to_file(world, tmp_path / "taken.json", checkpoint=road == "the checkpoint")
    if road == "the checkpoint":
        loaded, report = replay.load_report(path, ship_factory)
        assert report.how == "checkpoint", report.words
        return loaded
    return replay.replay(replay.load_file(path), ship_factory, road=road)


ROADS = ["the checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS]


@pytest.fixture(scope="module")
def taken() -> tuple[Any, Any]:
    """Past possession: our officer, a model's, is her prize master."""
    world, renard, _ = strike_scene(1930)
    return world, renard


def test_the_taken_captains_seat_is_let_go_and_is_in_the_games_list(taken):
    world, renard = taken
    gone, master = renard.agents[KEPT], renard.agents["captain"]
    assert gone.model_name == "the fake captain of the Renard" and gone.agent.released
    assert gone.agent.released_reason == "stood down by the handover: taken in the prize"
    assert master.model_name == "the fake officer" and not master.agent.released
    assert [e.text for e in renard.log if e.kind == "agent.stopped"] == [TOLD]


@pytest.mark.parametrize("road", ROADS)
def test_a_save_made_after_possession_is_the_play_by_every_road(taken, tmp_path, road):
    world, renard = taken
    loaded = opened(world, tmp_path, road)
    hers = loaded.hulls[renard.id]
    assert lines(loaded) == lines(world) and lines(hers) == lines(renard)
    assert loaded.state() == world.state() and hers.state() == renard.state()
    assert list(hers.agents) == [KEPT, "captain"]
    assert hers.agents[KEPT]._kept_at == renard.agents[KEPT]._kept_at > 0
    assert hers.agents[KEPT].agent.released and not hers.agents["captain"].agent.released
    for name, h in renard.agents.items():
        if road != replay.BY_ACTS:  # (whose stations keep no transcript)
            assert hers.agents[name].transcript == h.transcript


@pytest.mark.parametrize("road", ROADS)
def test_a_taken_officers_leaving_stands_where_it_was_said(tmp_path, road):
    """Her officer of the watch, whom the World stands down as it works the tick: a replay by the
    acts said it after the tick, two lines of her log the other way about."""
    world = first_action()
    _, renard = crews.station_world(world, "Renard")
    h = seat(renard, officer(EVERY, world=renard), "the fake officer of the Renard")
    stand_by = Fake([call("stand_by", until="a notable event")], loop=True)
    while not h.agent.released:
        world.tick()
        assert world.clock.tick < 2400
        if world.clock.tick == 900:
            renard.submit("strike the colours")
        if world.clock.tick % 11 == 0 and not h.agent.released:
            answer([(h, stand_by)])
    world.run(5)
    assert "taken in the prize" in h.agent.released_reason
    loaded = opened(world, tmp_path, road)
    assert lines(loaded.hulls[renard.id]) == lines(renard) and lines(loaded) == lines(world)


LEAVES = {
    "the token": Reply(text=OPT_OUT_TOKEN),
    "opt_out": Reply(calls=(call("opt_out", reason="Enough."),)),
    "opt_out for good": Reply(calls=(call("opt_out", reason="Enough.", final=True),)),
}


@pytest.mark.parametrize("how", LEAVES)
def test_the_taken_model_leaves_after_it_is_told_and_every_road_has_it(tmp_path, how):
    """The officer's reader (VERDICT-79): stood down, it says that it leaves. By the acts the line
    and the note of it were gone, and two seconds on her rules' captain sailed her over the prize
    master's model. So too as another build's save, which the loader takes by that road itself."""
    world, renard, _ = strike_scene(1930)
    gone, master = renard.agents[KEPT], renard.agents["captain"]
    assert gone.heard_after_release(LEAVES[how], gone.model_name)
    notes = [e.text for e in gone.journal.entries]
    world.run(60)
    assert renard.captain.seated and not master.agent.released  # she is the prize master's still
    left = [e.text for e in renard.log if e.kind == "agent.opted_out"]
    assert len(left) == 1 and "its station already released" in left[0]

    def the_play(loaded: Any) -> None:
        hers = loaded.hulls[renard.id]
        assert lines(hers) == lines(renard) and lines(loaded) == lines(world)
        assert hers.state() == renard.state() and hers.captain.seated
        kept = hers.agents[KEPT]
        assert kept.agent.leavings == gone.agent.leavings
        assert [e.text for e in kept.journal.entries][-len(notes) :] == notes
        rule = harness_mod.seating(loaded, "officer of the watch", gone.model_name)
        assert rule.ok is (how != "opt_out for good") and rule.ask_again is rule.ok

    for road in ROADS:
        the_play(opened(world, tmp_path, road))
    path = replay.save_to_file(world, tmp_path / "theirs.json", checkpoint=False)
    data = replay.load_file(path) | {"build": ANOTHER, "builds": [ANOTHER]}
    path.write_text(json.dumps(data), encoding="utf-8")
    loaded, report = replay.load_report(path, ship_factory)
    assert report.road == replay.BY_ACTS and not any("parted" in w for w in report.words)
    the_play(loaded)


def test_a_second_that_breaks_after_possession_loses_neither_seat(tmp_path, monkeypatch):
    """Each seat is put back where it was before that second: both have one station's name."""
    world, renard, _ = strike_scene(1930)
    before = dict(renard.agents)
    whole = World._second

    def breaks(self: World) -> None:
        whole(self)
        raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", breaks)
        tick_breaks(world)
    assert renard.agents == before and list(before) == [KEPT, "captain"]
    data = json.loads(json.dumps(world.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        hers = replay.replay(data, ship_factory, road=road).hulls[renard.id]
        assert lines(hers) == lines(renard) and list(hers.agents) == list(before), road


def test_a_game_saved_before_this_lets_the_seat_go_and_says_no_more_than_it_did(taken):
    """Its acts have the taken seat and no release of it: the log is as it was played."""
    world, renard = taken
    data = json.loads(json.dumps(world.save()))
    gone = [
        a
        for a in data["station_acts"]
        if "taken in the prize" in json.dumps([a.get(k) for k in ("line", "note", "state")])
    ]
    assert len(gone) == 3  # the note, the line and the release
    data["station_acts"] = [a for a in data["station_acts"] if a not in gone]
    loaded = replay.replay(data, ship_factory, road=replay.BY_ACTS)
    hers = loaded.hulls[renard.id]
    assert lines(hers) == [x for x in lines(renard) if x[2] != TOLD]
    assert hers.agents[KEPT].agent.released and not hers.agents["captain"].agent.released


def test_the_taken_model_is_told_through_its_door(tmp_path):
    """Two models through the agents' door: hers at her captain's station, ours our officer."""
    consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        tmp_path / "consent"
    )
    g = Game(tmp_path, first_action(FOUGHT_AT_SEED))  # (at the scenario's own, 7, no broadside)
    hers = GameClient("http://localhost:8000", "captain", http=g.http, ship="Renard")
    ours = GameClient("http://localhost:8000", "officer", http=g.http)
    for client in (hers, ours):
        assert client.station(WEIGHTS, "api")["phase"] == remote.STATION
    renard = next(h for h in g.world.hulls.values() if getattr(h.ship, "name", "") == "Renard")
    her_seat = renard.agents["captain"]
    our_seat = g.world.agents["officer of the watch"]
    idle = call("stand_by", until="a notable event")
    lends = call("hand_over", note="Fight her by the book, Mr Webster.")
    strikes = call("submit_order", text="strike the colours")
    fired, struck = 0, False
    # as `strike_scene`, each answering through its door: she fights by her book, and her captain
    # strikes at our sixth broadside
    while not her_seat.agent.released:
        assert renard.agents["captain"] is her_seat  # in the game's list until then
        g.world.tick()
        t = g.world.clock.tick
        assert t < 2400
        now = any(e.kind == "action.fired" and e.tick == t for e in g.world.log.tail(12))
        fired += now
        if her_seat.open_sample is not None and not her_seat.agent.released:
            if now and fired >= 6 and not struck:
                hers.reply(Reply(calls=(strikes,)))
                struck = True
            elif t % 7 == 0:
                hers.reply(Reply(calls=(idle if lends is None else lends,)))
                lends = None
        if t % 11 == 0 and our_seat.open_sample is not None:
            ours.reply(Reply(calls=(idle,)))
    assert renard.agents[KEPT] is her_seat and renard.agents["captain"].visiting
    told = hers.turns()
    assert told["released"] and "taken in the prize" in json.dumps(told)
    assert not ours.turns()["released"]


def _under_the_directors_seat(
    tmp_path: Any, monkeypatch: Any, budget: str, comes: bool, ticks: int = 1675
) -> Any:
    """`strike_scene` to just before she is taken, at 1680 (1920 at seed 7), with a seat of the
    director's at her captain's station for the model that has our officer's: whose door `comes`,
    one model in both ships; or does not, and another model has that station by the owner's hand."""
    one = "one model"
    yes = consent.Record(one, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
    yes.write(tmp_path / "consent")
    first, sits, game = scenes.first_action, scenes.seat, []

    def granted(seed: int | None = None) -> Any:
        w = first(seed)
        w.consent_records_dir = str(tmp_path / "consent")
        w.scenario.director = {"models": [one], "seats": 3, "seats_in_voyage": 9}
        e = w.world_order(f"seat: {one} as captain of Renard for {budget}", "the director")
        assert e.data.get("result") == "done", e.text
        game.append(w)
        return w

    def sat(hull: Any, station: Any, _name: str) -> Any:
        hers = station.name == "captain"
        h = sits(hull, station, one if comes or not hers else "another model")
        if hers and comes:
            seats.taken(game[0], seats.match(game[0], str(hull.id), "captain", one), 0)
        return h

    monkeypatch.setattr(scenes, "first_action", granted)
    monkeypatch.setattr(scenes, "seat", sat)
    world, renard, _ = strike_scene(ticks)
    return world, renard


@pytest.mark.parametrize("budget", ["28 samples", "1 hours"])
def test_the_directors_seat_is_the_taken_models_and_not_the_prize_masters(
    tmp_path, monkeypatch, budget
):
    """The door's reader (VERDICT-85). One model in both ships, hers under a seat of the director's:
    the seat was found by her station's name, so our own officer was counted on under it as her
    prize master, and stood down for a budget that was not his, and nobody had her."""
    world, renard = _under_the_directors_seat(tmp_path, monkeypatch, budget, comes=True)
    assert len(world.director_seats) == 1
    world.run(3600)  # past the hour, and past the samples, had they been counted on
    master = renard.agents["captain"]
    assert master.model_name == "one model" and not master.agent.released
    assert renard.agents[KEPT].agent.released and not world.director_seats
    said = [e.text for e in log_of(world).entries if "one model" in e.text]
    assert said[-1] == "The seat ends: one model as captain of Renard; its station was released."
    for road in ROADS:
        loaded = opened(world, tmp_path, road)
        assert lines(loaded) == lines(world)
        assert lines(loaded.hulls[renard.id]) == lines(renard) and not loaded.director_seats


@pytest.mark.parametrize("budget", ["28 samples", "1 hours"])
def test_a_seat_whose_door_has_not_come_is_not_the_prize_masters(tmp_path, monkeypatch, budget):
    """The officer's reader (VERDICT-85): nobody was ever admitted under it, and our prize master,
    of the model it waits for, was stood down for its samples; and by the director's giving it up.
    The seat waits on, he keeps her, and giving it up is no matter of his."""
    world, renard = _under_the_directors_seat(tmp_path, monkeypatch, budget, comes=False)
    assert len(world.director_seats) == 1
    world.run(3600)
    master = renard.agents["captain"]
    (key, held), *_ = world.director_seats.items()
    assert master.model_name == "one model" and not master.agent.released
    assert held.get("admitted") is None and not seats.spent(world, key)
    e = world.world_order("unseat: Renard", "the director")
    assert e.data.get("result") == "done" and "stood down" not in e.text, e.text
    world.run(61)
    assert not master.agent.released and not world.director_seats
    for road in ROADS:
        loaded = opened(world, tmp_path, road)
        assert lines(loaded) == lines(world) and lines(loaded.hulls[renard.id]) == lines(renard)
        assert not loaded.hulls[renard.id].agents["captain"].agent.released


AGAIN = "seat again: Renard"
KEY = "own/officer of the watch"
ONE = "one model"


def _dropped_and_taken(tmp_path: Any, budget: str, order: str) -> tuple[Any, ...]:
    """Two doors of one model: hers under a seat of the director's at the Renard's captain's
    station, ours our officer's. She strikes, her captain's door closes, and she is taken, our
    officer her prize master, whose door closes too. The director's `seat again:` is given
    `order` "before" she is taken or "after" it, and its answer is returned."""
    yes = consent.Record(ONE, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
    yes.write(tmp_path / "consent")
    g = Game(tmp_path, first_action(FOUGHT_AT_SEED))  # (at the scenario's own, 7, no broadside)
    w = g.world
    w.consent_records_dir = str(tmp_path / "consent")
    w.scenario.director = {"models": [ONE], "seats": 3, "seats_in_voyage": 9}
    e = w.world_order(f"seat: {ONE} as captain of Renard for {budget}", "the director")
    assert e.data.get("result") == "done", e.text
    hers = GameClient("http://localhost:8000", "captain", http=g.http, ship="Renard")
    ours = GameClient("http://localhost:8000", "officer", http=g.http)
    for client in (hers, ours):
        assert client.station(ONE, "api")["phase"] == remote.STATION
    renard = next(h for h in w.hulls.values() if getattr(h.ship, "name", "") == "Renard")
    her_seat, our_seat = renard.agents["captain"], w.agents["officer of the watch"]
    idle = Reply(calls=(call("stand_by", until="a notable event"),))
    fired, lent, answered = 0, False, None
    while KEPT not in renard.agents:
        g.world.tick()
        t = w.clock.tick
        assert t < 2400
        fired += any(e.kind == "action.fired" and e.tick == t for e in w.log.tail(12))
        if not her_seat.agent.released and her_seat.open_sample is not None:
            if fired >= 6:
                hers.reply(Reply(calls=(call("submit_order", text="strike the colours"),)))
                hers.release("the door closed")
                assert her_seat.agent.released
                struck = t
            elif not lent:
                hers.reply(Reply(calls=(call("hand_over", note="By the book."),)))
                lent = True
        elif order == "before" and answered is None and her_seat.agent.released:
            if t > struck + 61:  # (past the look that puts the seat in the director's book)
                answered = w.world_order(AGAIN, "the director")
        if t % 11 == 0 and our_seat.open_sample is not None:
            ours.reply(idle)
    assert renard.agents["captain"] is our_seat
    w.run(5)
    ours.release("the door closed")
    assert our_seat.agent.released
    return g, renard, her_seat, answered


@pytest.mark.parametrize("budget", ["20 samples", "1 hours"])
@pytest.mark.parametrize("order", ["after", "before"])
def test_a_seat_whose_ship_is_taken_is_not_the_directors_to_start_again(tmp_path, budget, order):
    """The door's reader (VERDICT-88). Her captain's session had dropped when she was taken, and
    the director's `seat again:` was carried out, given before the taking or after it: the model
    was told that it was taken again under the seat, and nothing counted it from there, two hours
    on and more, for the seat went on finding the station she was taken from."""
    g, renard, her_seat, answered = _dropped_and_taken(tmp_path, budget, order)
    w = g.world
    if order == "before":  # carried out, rightly: she was hers still, and the seat waited
        assert answered.data.get("result") == "done", answered.text
        (key, held), *_ = w.director_seats.items()
        assert held["waits"] == 1 and seats.match(w, key, "captain", ONE) is None
    for seconds in (0, 61):  # at once, before the minute's look, and past it
        w.run(seconds)
        e = w.world_order(AGAIN, "the director")
        assert e.data.get("result") == "refused", e.text
    assert not w.director_seats and not seats.ended_seats(w)
    came = GameClient("http://localhost:8000", "captain", http=g.http, ship="Renard")
    assert "under the director's seat" not in came.station(ONE, "api")["words"]
    assert renard.agents["captain"] is not her_seat and renard.agents[KEPT] is her_seat
    w.run(5)
    for road in ROADS:
        loaded = opened(w, tmp_path, road)
        assert lines(loaded) == lines(w) and lines(loaded.hulls[renard.id]) == lines(renard)
        assert not loaded.director_seats and not seats.ended_seats(loaded)


def _our_officer_goes(tmp_path: Any, monkeypatch: Any, budget: str, ticks: int = 1695) -> Any:
    """`strike_scene` past possession, our officer under a seat of the director's: her prize
    master from 1680 (1920 at seed 7). His model stands by at each turn from there on
    (`_he_stands_by`)."""
    yes = consent.Record(ONE, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
    yes.write(tmp_path / "consent")
    first, sits, game = scenes.first_action, scenes.seat, []

    def granted(seed: int | None = None) -> Any:
        w = first(seed)
        w.consent_records_dir = str(tmp_path / "consent")
        w.scenario.director = {"models": [ONE], "seats": 3, "seats_in_voyage": 9}
        e = w.world_order(f"seat: {ONE} as officer for {budget}", "the director")
        assert e.data.get("result") == "done", e.text
        game.append(w)
        return w

    def sat(hull: Any, station: Any, name: str) -> Any:
        hers = station.name == "captain"
        h = sits(hull, station, name if hers else ONE)
        if not hers:
            seats.taken(game[0], seats.match(game[0], "", station.name, ONE), 0)
        return h

    monkeypatch.setattr(scenes, "first_action", granted)
    monkeypatch.setattr(scenes, "seat", sat)
    world, renard, _ = strike_scene(ticks)
    his = renard.agents["captain"]
    assert his.model_name == ONE and his.visiting and his.agent.samples == 31
    return world, renard, his


def _he_stands_by(world: Any, h: Any, until: int) -> None:
    stand_by = Fake([call("stand_by", until="a notable event")], loop=True)
    while world.clock.tick < until and not h.agent.released:
        world.tick()
        if world.clock.tick % 11 == 0:
            answer([(h, stand_by)])


def _every_road_is_the_play(world: Any, renard: Any, tmp_path: Any) -> None:
    for road in ROADS:
        loaded = opened(world, tmp_path, road)
        hers = loaded.hulls[renard.id]
        assert lines(loaded) == lines(world) and lines(hers) == lines(renard), road
        assert log_of(loaded).entries == log_of(world).entries, road
        assert loaded.director_seats == world.director_seats, road
        assert hers.agents["captain"].agent.state == renard.agents["captain"].agent.state, road


@pytest.mark.parametrize("budget", ["32 samples", "1 hours"])
def test_fault_667_our_officers_seat_goes_with_him_into_the_prize(tmp_path, monkeypatch, budget):
    """It ended at the minute after he went, "its station was released". A door started by hand
    was asked on with no budget over it: eight hours played and twenty-five samples more, and
    the director could not end it."""
    world, renard, his = _our_officer_goes(tmp_path, monkeypatch, budget)
    _he_stands_by(world, his, 1760)  # past the look
    (held,) = world.director_seats.values()
    assert seats.holder_of_seat(world, KEY, held) is his and not his.agent.released
    assert seats.match(world, "", "officer of the watch", ONE) is None  # nobody else's
    _every_road_is_the_play(world, renard, tmp_path)
    _he_stands_by(world, his, 7200)
    spent = f"the director's budget of {budget} is spent"
    assert his.agent.released_reason == f"stood down by the director: {spent}"
    assert his.agent.samples <= 33 and not world.director_seats
    assert [e.text for e in log_of(world).entries][-1].endswith(spent + ".")
    world.run(5)
    _every_road_is_the_play(world, renard, tmp_path)


@pytest.mark.parametrize("how", ["unseat", "the door closed"])
def test_fault_667_the_director_gives_him_up_there_and_a_closed_door_ends_the_seat(
    tmp_path, monkeypatch, how
):
    """Gone from his own post for good, he has none to be started again at: a session that came
    there would be another's, and would begin the budget anew."""
    world, renard, his = _our_officer_goes(tmp_path, monkeypatch, "40 samples")
    if how == "unseat":
        e = world.world_order("unseat: officer", "the director")
        assert e.data.get("result") == "done" and f"{ONE} stood down" in e.text, e.text
    else:
        his.door_act("stand_down", "the door closed", "the MCP bridge")
        e = world.world_order("seat again: officer", "the director")
        assert e.data.get("result") == "refused", e.text
    assert his.agent.released
    world.run(61)
    assert not world.director_seats and not seats.ended_seats(world)
    _every_road_is_the_play(world, renard, tmp_path)


def test_fault_667_a_game_played_before_it_is_replayed_as_it_was_played(tmp_path, monkeypatch):
    """Its admission has no mark, and its seat ended a minute after he went."""
    admit = seats.admit

    def before(world: Any, key: str, samples_at: int) -> Any:
        seat_ = admit(world, key, samples_at)
        del seat_["follows"], world.inputs[-1]["follows"]
        return seat_

    monkeypatch.setattr(seats, "admit", before)
    world, renard, his = _our_officer_goes(tmp_path, monkeypatch, "1 hours")
    _he_stands_by(world, his, 3700)
    assert not world.director_seats and not his.agent.released  # past the hour: as it was
    assert log_of(world).entries[-1].text.endswith("; its station was released.")
    _every_road_is_the_play(world, renard, tmp_path)


def _granted(w: Any, tmp_path: Any, order: str) -> str:
    """One model granted to the director, and the director's seat given: its key."""
    yes = consent.Record(ONE, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
    yes.write(tmp_path / "consent")
    w.consent_records_dir = str(tmp_path / "consent")
    w.scenario.director = {"models": [ONE], "seats": 3, "seats_in_voyage": 9}
    e = w.world_order(order, "the director")
    assert e.data.get("result") == "done", e.text
    (key,) = w.director_seats
    return key


@pytest.mark.parametrize("source", ["an input", "the director's own tool"])
def test_fault_667_a_visitor_given_up_is_stood_down_before_the_orders_line_by_every_road(
    tmp_path, source
):
    """The officer's reader (VERDICT-93). He has his journal's note under his own post and his
    line under the name he has aboard us: by the acts the order's line came first."""
    w, _brig, hull = _brig_alongside()
    key = _granted(w, tmp_path, f"seat: {ONE} as captain of X for 99 samples")
    his = scenes.seat(hull, scenes.captain(EVERY, world=hull), ONE)
    seats.taken(w, key, 0)
    comes = call("submit_order", text="send the boat to the frigate with the captain")
    while not his.visiting:
        w.tick()
        assert w.clock.tick < 2400
        if his.open_sample is not None and w.clock.tick % 11 == 0:
            his.deliver(Reply(calls=(comes, call("stand_by", until="ten minutes"))))
    w.run(61)  # past the look
    assert his.visiting and his.world is w.own and list(w.director_seats) == [key]
    if source == "an input":
        w.world_order("unseat: X, she wants him", "the director")
    else:
        D.set_brief(w, "quiet-passage", source="the test")
        order = call("world_order", text="unseat: X, she wants him")
        seat_director(w, Fake([Reply(calls=(order,))], when_done=Reply()))
        for _ in range(600):
            if his.agent.released:
                break
            w.tick()
    assert his.agent.released and not w.director_seats
    said = [e.kind for e in w.log if e.tick == his.agent.released_tick]
    assert said.index("agent.stopped") < len(said) - 1 - said[::-1].index("world.order")
    w.run(61)
    for road in ROADS:
        loaded = opened(w, tmp_path, road)
        assert lines(loaded) == lines(w) and lines(loaded.hulls[hull.id]) == lines(hull), road
        assert log_of(loaded).entries == log_of(w).entries and not loaded.director_seats, road


def test_fault_667_an_officer_in_our_own_launch_has_his_post_and_his_seat_still(tmp_path):
    """The officer's reader (VERDICT-93). He commands her, and she was taken for a prize: his door
    dropped and his seat was over for good, and come back it had his old post, under no seat and
    with no budget over it. Nobody else has his post the while."""
    g = Game(tmp_path, _brig_alongside()[0])
    w = g.world
    key = _granted(w, tmp_path, f"seat: {ONE} as officer for 1 hours")
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    client.station(ONE, "api")
    his, began = w.agents["officer of the watch"], w.clock.tick
    for text in ("go to the boat", "out oars"):
        while his.open_sample is None:
            w.tick()
            if w.clock.tick % 60 == 0:
                his.add_word("your turn", "a word from the test")
        client.reply(Reply(calls=(call("submit_order", text=text),)))
    w.run(130)
    assert his.visiting and his.world.ship.name.endswith("launch")
    client.release("the door closed")
    w.run(61)
    assert his.agent.released and list(seats.ended_seats(w)) == [key]
    e = w.world_order("seat again: officer", "the director")
    assert e.data.get("result") == "done", e.text
    again = GameClient("http://localhost:8000", "officer", http=g.http)
    assert "Taken again under the director's seat" in again.station(ONE, "api")["words"]
    assert "officer of the watch" not in w.agents and not his.agent.released
    w.run(3600)
    assert his.agent.released_reason.endswith("the director's budget of 1 hours is spent")
    assert his.agent.released_tick - began <= 3600 + 180  # (and the time his door was gone)
    for road in ROADS:
        loaded = opened(w, tmp_path, road)
        assert lines(loaded) == lines(w) and not loaded.director_seats, road
        assert log_of(loaded).entries == log_of(w).entries, road


class _Started:
    """A door of the harbour's, running: a stand-in that says whether it was stopped."""

    id, running, harbour_mcp, seat_number, stopped = "d9", True, "", None, False
    station, ship = "officer of the watch", "X"

    def stop(self) -> None:
        self.running, self.stopped = False, True


@pytest.mark.parametrize("ends", ["unseat: X", "its samples"])
def test_fault_667_an_officers_seat_goes_with_him_on_a_visit(tmp_path, monkeypatch, request, ends):
    """The commoner case: the brig X's officer, a model under a seat of the director's, comes
    aboard the frigate. His seat ended at the next minute, and the harbour stopped the door that
    it had started for him, in the middle of his visit."""
    w, brig, hull = _brig_alongside()
    yes = consent.Record(ONE, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
    yes.write(tmp_path / "consent")
    w.consent_records_dir = str(tmp_path / "consent")
    w.scenario.director = {"models": [ONE], "seats": 3, "seats_in_voyage": 9}
    e = w.world_order(f"seat: {ONE} as officer of the watch of X for 9 samples", "the director")
    assert e.data.get("result") == "done", e.text
    (key,) = w.director_seats
    his = scenes.seat(hull, officer(EVERY, world=hull), ONE)
    seats.taken(w, key, 0)
    if ends == "its samples":  # an older save's seat, its session come back after the load
        del w.director_seats[key]["follows"]
        assert seats.taken(w, key, 0)[1]
        assert w.inputs[-1] == {"tick": w.clock.tick, "seat_attended": key, "follows": True}
    harbour, door = request.getfixturevalue("directed_harbour")().harbour, _Started()
    monkeypatch.setattr(harbour.driver, "world", w)
    harbour._seat_world, harbour.doors["d9"] = w, door
    harbour.seat_doors = {key: ("d9", None)}
    M.put_aboard(w, hull.stations.holder("officer of the watch"), w.own, by="the boat")
    assert his.visiting and his.world is w.own
    for _ in range(3):
        w.run(61)
        harbour.tend_seats()
    assert list(w.director_seats) == [key] and not door.stopped
    assert seats.holder_of_seat(w, key, w.director_seats[key]) is his
    # (and his own door, come back, is admitted under it)
    assert seats.match(w, str(brig.id), "officer of the watch", ONE) == key
    if ends == "its samples":
        his.agent.samples = 9
        w.run(61)
        assert his.agent.released_reason.endswith("the director's budget of 9 samples is spent")
    else:
        e = w.world_order(ends, "the director")
        assert e.data.get("result") == "done" and f"{ONE} stood down" in e.text, e.text
    assert his.agent.released and not w.director_seats


def test_a_far_captains_seat_spent_by_the_sample_of_the_looks_own_second(tmp_path, monkeypatch):
    """Found with fault 667, and so before it: a ship's stations but the player's are sampled
    before the minute's look in one tick. By the acts that sample came after the tick, so the
    look found one too few, and the seat ended a minute later with other words."""
    world, renard = _under_the_directors_seat(tmp_path, monkeypatch, "15 samples", True, 1263)
    assert renard.agents["captain"].agent.released and not world.director_seats
    assert log_of(world).entries[-1].tick == 1260  # a look's second, and her fifteenth sample's
    _every_road_is_the_play(world, renard, tmp_path)


@pytest.mark.parametrize("ship", ["hers", "ours"])
def test_fault_672_two_models_in_a_ship_are_replayed_in_the_order_they_were_seated(
    tmp_path, monkeypatch, ship
):
    """The door's reader, beside VERDICT-90. The taken captain's seat is kept last in her list,
    and our officer's leaves ours for the prize: the save had the other model of the ship before
    it, and by the transcript the two were sampled the other way about from the first minute."""
    sits, others = scenes.seat, []

    def sat(hull: Any, station: Any, name: str) -> Any:
        h = sits(hull, station, name)
        if (station.name == "captain") is (ship == "hers"):
            second = officer if ship == "hers" else scenes.lookout
            others.append(sits(hull, second(EVERY, world=hull), f"the second model of {ship}"))
        return h

    stand_by, answers = Fake([call("stand_by", until="a notable event")], loop=True), answer

    def both(stations: Any) -> None:
        answers([*stations, *((h, stand_by) for h in others)])

    monkeypatch.setattr(scenes, "seat", sat)
    monkeypatch.setattr(scenes, "answer", both)
    world, renard, _ = strike_scene(1935)
    assert renard.agents["captain"].visiting and len(others) == 1
    for road in ROADS:
        loaded = opened(world, tmp_path, road)
        assert lines(loaded) == lines(world), road
        assert lines(loaded.hulls[renard.id]) == lines(renard), road
