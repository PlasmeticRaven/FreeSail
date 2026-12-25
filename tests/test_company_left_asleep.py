"""Carried fault 395: a far ship out of her set is not lost from the sea. Her plan at far detail is
one leg, her station (`squadrons._lay_station_leg`). Struck, it left her with none, and a far ship
with no plan is done with the sea at her body's next move: within the minute, or a second after
near the player's ship. It was so by every road out of a set. She sails on now by her own captain's
intent, by the goal she was given where she has no captain's brain, or lies to where she has
neither. A trader with her whole company asleep is in tests/test_prize_home.py.

And carried fault 404: a set whose commander is done with the sea is let go, every ship of it."""

from __future__ import annotations

import math
from types import SimpleNamespace

import pytest

from freesail import units
from freesail.world import signals as S
from freesail.world import squadrons as Q
from freesail.world.crews import demote
from freesail.world.geo import Position, bearing_and_distance, destination
from tests.test_prize_home import _a_model_at_her_captains_station, _ordered
from tests.test_squadrons import convoy_world


def _convoy():
    """Three minutes under way: M0 with a captain's brain and M1 with a goal alone, both bound for
    the Start in company of the Harpy, their plan the station leg and nothing else."""
    w, sq, harpy = convoy_world()
    w.run(180)
    ships = [w.vessels.get(m) for m in sq.members[1:3]]
    assert [bool(v.brain) for v in ships] == [True, False]
    assert all(v.plan == [("station", "convoy")] and v.state == "in company" for v in ships)
    return w, sq, harpy, ships


def _at_sea(w, v):
    return v in w.vessels.vessels and not v.done


def _from_the_start_nm(v):
    lat, lon = 50.2217, -3.6417  # the light, near enough for a passage of an hour
    return bearing_and_distance(v.position, type(v.position)(lat, lon))[1] / units.NAUTICAL_MILE


@pytest.mark.parametrize("road", ["detached", "dissolved", "dispersed by signal", "lost, no goal"])
def test_fault_395_out_of_her_set_she_sails_on_for_where_she_is_bound(road):
    """Four roads out of a set, a ship with a brain and one without by each. OLD (6bc47193, and
    590287e1): both gone from the sea within the minute, but for the one with a brain detached by
    the order, which had her judged again before her body moved."""
    w, sq, harpy, ships = _convoy()
    if road == "detached":
        for v in ships:
            _ordered(w, f'squadron "the convoy": detach {v.name}')
    elif road == "dissolved":
        _ordered(w, 'squadron "the convoy": dissolve')
    elif road == "dispersed by signal":
        books = S.books_for_nation(w.nations, "britain")
        entry, q = books.find("the convoy to disperse", "convoy")
        S.make_hoist(S.vessel_locker(harpy), books, entry, q, harpy.id, int(w.clock.tick))
    else:
        sq.goal = ""  # no destination of the set's to send a lost ship to: her own is left her
        for v in ships:
            sq._lost(w, v.id)
    was = [(v.distance_run_m, _from_the_start_nm(v)) for v in ships]
    w.run(1800)
    for v, (run_m, off_nm) in zip(ships, was, strict=True):
        assert _at_sea(w, v) and v.squadron == "" and w.squadrons.of(v.id) is None
        assert v.state == "on passage" and v.plan[-1][0] == "to" and v.plan[-1][2] == "the Start"
        assert (v.distance_run_m - run_m) / units.NAUTICAL_MILE > 2.0
        assert _from_the_start_nm(v) < off_nm - 2.0


def test_fault_395_with_a_goal_alone_she_takes_the_board_that_points_nearer():
    """The view reader's should on 3a5f16c5. She has worked up to her station with the wind on one
    bow, and is let go with the place of her goal to windward, nearer by the other: she goes about
    for it, as a ship with a captain does. OLD: the goal was laid and the board left as it was, and
    in the reader's scene she was no nearer to it after four hours."""
    w, sq, harpy, (_, v) = _convoy()
    there = Position(49.0 + 40.0 / 60.0, -6.0 - 20.0 / 60.0)
    v.goal, v.tack = "bound for 49° 40' N 6° 20' W", -1.0
    _ordered(w, f'squadron "the convoy": detach {v.name}')
    w.run(60)
    assert v.brain is None and v.squadron == "" and v.plan[-1][0] == "to"
    bearing, off = bearing_and_distance(v.position, there)
    wind, wind_ms = v._wind_at(w)
    to_her_right = math.degrees(units.wrap_pi(math.radians(bearing - wind)))
    beat = v.polar.beat_deg(units.ms_to_knots(wind_ms))
    assert 0.0 < to_her_right < beat / 2.0  # she cannot lie it, and by herself holds her board
    assert v.tack == 1.0
    w.run(3600)
    assert off - bearing_and_distance(v.position, there)[1] > 3.0 * units.NAUTICAL_MILE


def test_fault_395_out_of_one_set_into_another_she_is_not_lost_between_them():
    """OLD: the one with a brain was gone before her next judgement laid her new station."""
    w, sq, _harpy, ships = _convoy()
    _ordered(w, 'squadron: "the second" of britain under M4 with M3, bound for the Start')
    for v in ships:
        _ordered(w, f'squadron "the second": join {v.name}')
    w.run(300)
    second = w.squadrons.of(ships[0].id)
    assert second is not sq and second.name == "the second"
    for v in ships:
        assert _at_sea(w, v) and v.state == "in company"
        assert v.plan == [("station", second.id)] and v.id in second.members


@pytest.mark.parametrize("which", [0, 1])
def test_fault_395_given_the_command_asleep_she_leads_by_her_own_plan(which):
    """A set's commander keeps station on nobody: the leg is struck from her plan when her
    body next moves. OLD: the new commander was gone from the sea in that move, and the set was
    under a ship that was nowhere."""
    w, sq, harpy, ships = _convoy()
    leader, other = ships[which], ships[1 - which]
    _ordered(w, f'squadron "the convoy": commander {leader.name}')
    w.run(1800)
    assert sq.commander == leader.id and _at_sea(w, leader) and leader.state == "on passage"
    assert leader.plan[-1][2] == "the Start" and leader.speed_kn > 3.0
    assert _at_sea(w, other) and other.plan == [("station", "convoy")]
    assert _at_sea(w, harpy)


def test_fault_395_with_no_captain_and_no_goal_she_lies_to_till_she_is_ordered():
    """Nothing says where she is bound: she lies to where she was let go, and an order moves her."""
    w, _sq, _harpy, ships = _convoy()
    v = ships[1]
    v.goal = ""
    _ordered(w, f'squadron "the convoy": detach {v.name}')
    assert v.plan == [("lie_to", math.inf)]
    where = v.position
    w.run(1800)
    assert _at_sea(w, v) and bearing_and_distance(where, v.position)[1] < units.NAUTICAL_MILE
    _ordered(w, f'ship "{v.name}": bound for the Start')
    w.run(900)
    assert _at_sea(w, v) and v.plan[-1][2] == "the Start" and v.speed_kn > 3.0


@pytest.mark.parametrize("who", ["with a way already", "done with the sea", "held", "awake"])
def test_fault_395_only_a_ship_asleep_with_no_way_of_her_own_is_given_one(who, monkeypatch):
    """The rule for her who is left with none touches no other: not one with a plan already, nor
    one whose voyage is over, nor one whose captain's station is held (she lies to by that rule),
    nor one awake, who is her captain's to sail."""
    w, _sq, _harpy, ships = _convoy()
    v = ships[0]
    way = [("lie_to", 600.0)] if who == "with a way already" else []
    v.plan = list(way)
    if who == "done with the sea":
        v.done = True
    elif who == "held":
        monkeypatch.setattr(type(v), "station_held", lambda self: True)
    elif who == "awake":
        monkeypatch.setattr(v, "crew", SimpleNamespace(awake=True), raising=False)
    Q._lay_her_own_way(w, v)
    assert v.plan == way
    monkeypatch.undo()
    v.plan, v.done = [], False
    Q._lay_her_own_way(w, v)
    assert v.plan[-1][2] == "the Start"


THE_START = Position(50.2217, -3.6417)


def test_fault_404_a_convoy_comes_in_after_her_commodore_and_none_sails_past():
    """Five merchantmen, with a brain and without one, all bound for the Start as their commodore
    is. He comes in first and is done with the sea; each is let go in that minute and comes in
    after him by her own plan. OLD (6bc47193): they stood on past the Start in company of nobody,
    and were nine to seventeen miles beyond it in three hours."""
    w, sq, harpy = convoy_world()
    ships = [w.vessels.get(m) for m in sq.others()]
    from_him = [bearing_and_distance(harpy.position, v.position) for v in ships]
    harpy.position = destination(THE_START, 200.0, 2.0 * units.NAUTICAL_MILE)
    for v, (bearing, off) in zip(ships, from_him, strict=True):
        v.position = destination(harpy.position, bearing, off)
    came_in, farthest = [], {}
    for _minute in range(150):
        w.run(60)
        for v in (harpy, *ships):
            if not _at_sea(w, v) and v.name not in came_in:
                came_in.append(v.name)
        if harpy.name in came_in:
            for v in ships:
                farthest.setdefault(v.name, []).append(_from_the_start_nm(v))
        if len(came_in) == 6:
            break
    assert came_in[0] == "Harpy" and len(came_in) == 6, came_in
    for name, off in farthest.items():
        assert off[-1] < 0.6 and max(off) < off[0] + 0.3, (name, off)
    assert w.squadrons.sets == []


@pytest.mark.parametrize("gone", ["in the minute's judging", "struck from the sea since"])
def test_fault_404_let_go_they_are_under_nobody_and_told_why(gone):
    """In the next minute of the set, whether her commander is seen to be done with the sea or has
    been struck from it already: no set, no leader and no station is left on any of them, and
    the set itself is off the sea. A commander still at sea lets nobody go."""
    w, sq, harpy, ships = _convoy()
    assert not sq.led_no_more(w) and len(sq.others()) == 5
    harpy.done = True
    if gone != "in the minute's judging":
        w.vessels.vessels.remove(harpy)
    everyone = [w.vessels.get(m) for m in sq.others()]
    said = w.squadrons.tick(w)
    assert [ln[1] for ln in said] == ["squadron.parted"] * 5
    assert {ln[2] for ln in said} == {
        f"{v.name} has parted company with the convoy." for v in everyone
    }
    assert w.squadrons.sets == [] and sq.others() == []
    for v in everyone:
        assert v.squadron == "" and v.under_orders_of == "" and not v.done
        assert v.plan and v.plan[0][0] != "station" and v.plan[-1][2] == "the Start"
    assert f"{ships[0].name} leaves the convoy: the ship that led it is gone" in str(sq.history)


@pytest.mark.parametrize("who", ["her own captain", "a model"])
def test_fault_404_awake_she_makes_her_own_way_or_her_holder_is_told(who):
    """Awake: her own captain strikes his book of the company and lays his passage. Her captain's
    station held by a model, nothing of hers is struck: she is told it, once, and stands on by
    the order she has till her captain ends it. OLD: both held on after nobody."""
    w, sq, harpy = convoy_world(cap=2)
    w.scenario.crewed = {"range_nm": 200.0}
    w.run(300)
    v = next(v for v in w.vessels.vessels if v.id in sq.others() and v.crew and v.crew.awake)
    hull = v.crew
    assert hull.captain.state == "in company" and "station" in hull.ship.extra
    if who == "a model":
        _a_model_at_her_captains_station(hull)
        w.run(3)
    n = len(hull.log)
    harpy.done = True
    w.run(180)
    told = [e.text for e in hull.log[n:] if e.kind == "ship.parted"]
    assert v.squadron == "" and v.under_orders_of == "" and w.squadrons.sets == []
    if who == "a model":
        assert told == [
            "We are of the company no more: the ship that led it is gone. The order to keep our "
            "station stands till our captain ends it."
        ]
        assert hull.captain.state == "in company"
    else:
        assert told == [] and hull.captain.state == "on passage"
        assert hull.captain.legs[-1].words == "the Start" and "station" not in hull.ship.extra


def test_fault_404_held_and_asleep_she_lies_to_and_sails_on_when_she_is_her_captains_again():
    """A model at her captain's station and she at far detail: let go, she is told of it and lies
    to, for her way is the model's to order. Her station given back while she sleeps, her own
    captain's intent is laid at his next judgement. OLD (3a5f16c5, let go by a rule and not by an
    order): he was "in company" of nobody still, and she lay to for ever."""
    w, sq, harpy = convoy_world(cap=2)
    w.scenario.crewed = {"range_nm": 200.0}
    w.run(300)
    v = next(v for v in w.vessels.vessels if v.id in sq.others() and v.crew and v.crew.awake)
    h = _a_model_at_her_captains_station(v.crew)
    w.run(3)
    w.scenario.crewed = {"range_nm": -2.0}
    demote(w, v)
    w.run(60)
    assert v.station_held() and v.plan == [("station", "convoy")]
    harpy.done = True
    w.run(180)
    assert v.squadron == "" and v.plan == [("lie_to", math.inf)] and v.speed_kn == 0.0
    assert [e.kind for e in v.crew.log if e.kind == "ship.parted"] == ["ship.parted"]
    h.leave("the test is done", how="the test", final=True)
    w.run(120)
    assert not v.station_held() and v.plan[-1][2] == "the Start" and v.speed_kn > 3.0
