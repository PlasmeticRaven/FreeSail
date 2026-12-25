"""Carried fault 395: a far ship out of her set is not lost from the sea. Her plan at far detail is
one leg, her station (`squadrons._lay_station_leg`). Struck, it left her with none, and a far ship
with no plan is done with the sea at her body's next move: within the minute, or a second after
near the player's ship. It was so by every road out of a set. She sails on now by her own captain's
intent, by the goal she was given where she has no captain's brain, or lies to where she has
neither. A trader with her whole company asleep is in tests/test_prize_home.py."""

from __future__ import annotations

import math
from types import SimpleNamespace

import pytest

from freesail import units
from freesail.world import signals as S
from freesail.world import squadrons as Q
from freesail.world.geo import bearing_and_distance
from tests.test_prize_home import _ordered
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
