"""The sea drawn aboard any ship followed, not the game's first alone (carried fault 260, from the
owner's first play: aboard the captor "the sea was not held as it was for my ship").

The World keeps a sea and a motion for its first hull only. For any other ship the snapshot's
`seaway` is served from the first hull's sea and a motion of her own, both kept beside the World
(`freesail/api/viewer_sea.py`, `_lent`). What is held here:

- **It is served, by her own build:** the first hull's trains, with the roll of the ship followed
  by her file, whatever water is in her.
- **Nothing of the game is changed by it:** her World keeps no sea, her ship no motion, and a world
  asked for the sea at every step sails to the same log, the same places and the same first sea as
  one never asked.
- **The sea goes on when the first ship is lost,** and hers stands as it stopped.
- **One water:** when the view goes to another ship, the sea about the two is the same sea.
- **No sea, none served:** where the first hull keeps none.

That the page carries it from snapshot to snapshot with no jump is `test_seaway.py`'s.
"""

from __future__ import annotations

import math
from datetime import timedelta
from pathlib import Path

import pytest

from freesail.api import queries, viewer_sea
from freesail.physics.motion import Motion, Particulars
from freesail.world.geo import bearing_and_distance
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from tests.test_crews import hove_to_world, put

POSE_1 = Path(__file__).resolve().parent / "fixtures" / "pose1-cartagena.yaml"


def _pose(ticks: int = 121):
    """The frigate off Cartagena in a moderate sea, with two brigs awake near her."""
    sf = load_scenario(str(POSE_1))
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(ticks)
    return w


def _served(w):
    return queries.snapshot(w)["seaway"]


def _heights(sea: dict, north: float, east: float) -> list[float]:
    """The drawn sea's height on a grid 100 m square about a place `north` and `east` of the ship
    it is served about, as the page draws it: each wave by its phase at her middle."""
    out = []
    for n in range(-50, 51, 20):
        for e in range(-50, 51, 20):
            high = 0.0
            for wave in sea["waves"]:
                train = sea["trains"][wave["train"]]
                k = (wave["c"] * 2 * math.pi / train["period_s"]) ** 2 / 9.81
                to = train["from"] + math.pi + wave["d"]
                run = math.cos(to) * (north + n) + math.sin(to) * (east + e)
                high += wave["a1"] * train["m"] * math.cos(wave["ph"] + k * run)
            out.append(high)
    return out


def test_aboard_another_ship_the_first_ships_sea_is_served_with_her_own_roll():
    w = _pose()
    first = w.own
    own = _served(w)
    w.follow("Two Brothers")
    brig = w.own
    assert brig is not first and w.sea is None and w.motion is None, "her World keeps no sea"
    sea = _served(w)
    assert sea is not None and set(sea) == set(own)
    assert sea["trains"] == own["trains"] and sea["trains"]["sea"]["m"] > 0.8
    assert [{**v, "ph": 0} for v in sea["waves"]] == [{**v, "ph": 0} for v in own["waves"]]
    # her own build: a brig's length and roll in that sea on her heading, whole from the first
    built = Motion(Particulars.of(brig.ship))
    built.tick(math.inf, first.sea, brig.ship.heading)
    assert sea["length_m"] == brig.ship.hull.spec.length_waterline_m != own["length_m"]
    for name in ("roll_deg", "heave_m", "roll_period_s"):
        assert sea["motion"][name] == pytest.approx(getattr(built, name), abs=1e-5), name
    assert sea["motion"]["roll_period_s"] < own["motion"]["roll_period_s"] - 0.5
    # the water in her makes no false roll of it, had she never been followed until now
    brig.water.state.tons = 0.8 * brig.water.founder_t()
    w.run(1)
    assert Particulars.of(brig.ship).roll_period_s > built.roll_period_s + 0.5, "she is waterlogged"
    viewer_sea._LENT.pop(w)
    assert _served(w)["motion"]["roll_period_s_to"] == pytest.approx(built.roll_period_s, abs=1e-5)


def test_serving_it_changes_nothing_of_the_game():
    """Two worlds sailed alike with a brig followed, one served the sea every ten seconds and one
    never: the same lines, the same places and ways, the same first sea; and no hull but the first
    has a sea or a motion, on the World or in her ship's own state."""
    asked, never = _pose(), _pose()
    for w in (asked, never):
        w.follow("Two Brothers")
    for _ in range(60):
        for w in (asked, never):
            w.run(10)
        assert viewer_sea.seaway(asked) is not None

    def state(w):
        out = []
        for hid, hull in sorted(w.hulls.items()):
            d = hull.ship.dyn
            out.append((hid, hull.log.digest(), hull.position.to_dict(), d.u, d.v, d.r, d.heading))
            # and every stream of chance drawn as far
            rng = hull.rng
            out.append({name: rng.stream(name).getstate() for name in rng.stream_names()})
        first = w.__dict__["_own"]
        return out, first.sea.reading(), first.sea.now, first.motion.reading()

    assert state(asked) == state(never)
    first = asked.__dict__["_own"]
    others = [h for h in asked.hulls.values() if h is not first]
    assert len(others) >= 2
    for hull in others:
        assert hull.sea is None and hull.motion is None and "motion" not in hull.ship.extra
    assert first.ship.extra["motion"] is first.motion
    lent = viewer_sea._LENT[asked]
    assert lent.sea is None and all(m is not first.motion for m, _ in lent.motions.values())


def test_the_sea_goes_on_when_the_first_ship_is_lost():
    w = _pose()
    first = w.own
    w.follow("Two Brothers")
    _served(w)
    first.water.state.tons = first.water.founder_t() + 1.0
    run = []
    for _ in range(90):
        w.run(20)
        run.append(_served(w))
    assert first.ship.extra.get("foundered"), "the first ship is lost"
    stood = first.sea.now
    assert w.clock.ship_time - stood > timedelta(minutes=25), "and her sea stands where it stopped"
    lent = viewer_sea._LENT[w].sea
    assert lent is not first.sea and w.clock.ship_time - lent.now < timedelta(minutes=1)
    # it goes on under the brig's own mean wind, with no step where the copy takes over
    high = [s["trains"]["sea"]["m"] for s in run]
    assert max(abs(b - a) for a, b in zip(high, high[1:], strict=False)) < 0.01
    assert abs(high[-1] - high[0]) > 0.02 and high[-1] > 0.8
    mean, mean_from = w.wind_record.mean_speed(), w.wind_record.mean_from()
    alone = first.sea.reading()
    assert lent.reading().sea_from_rad == pytest.approx(mean_from, abs=0.02) and mean > 5.0
    assert first.sea.reading() == alone and first.sea.now == stood
    # a game loaded at such an hour has the same sea to serve, carried on from where it stopped
    viewer_sea._LENT.pop(w)
    viewer_sea._CARRIES.pop(w)
    assert _served(w)["trains"]["sea"]["m"] == pytest.approx(high[-1], abs=0.05)


def test_the_sea_does_not_jump_when_the_view_goes_to_another_ship():
    """From the frigate to each brig and back, five minutes aboard each: at the moment of the change
    the water about the new ship is what it was from the old, to 2 mm in a sea of over a metre, and
    its heights, periods and bearings are where they had come to."""
    w = _pose()
    ship, before = w.own, _served(w)
    for name in ("Two Brothers", "Railleur", "the ship", "Two Brothers"):
        w.follow(name)
        bearing, dist = bearing_and_distance(ship.position, w.own.position)
        apart = dist * math.cos(math.radians(bearing)), dist * math.sin(math.radians(bearing))
        after = _served(w)
        assert dist > 100.0 and after["trains"] == before["trains"], name
        there, here = _heights(before, *apart), _heights(after, 0.0, 0.0)
        assert max(abs(a - b) for a, b in zip(there, here, strict=True)) < 0.002, name
        assert max(here) - min(here) > 0.4, "there is a sea to jump"
        for _ in range(30):
            w.run(10)
            before = _served(w)
        ship = w.own


def test_where_the_first_ship_keeps_no_sea_none_is_served():
    w = hove_to_world()
    put(w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth")
    w.run(61)
    brig = next(h for h in w.hulls.values() if h is not w.own)
    assert w.sea is None and _served(w) is None
    w.follow(brig.ship.name)
    assert w.own is brig and _served(w) is None
