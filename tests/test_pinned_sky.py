"""Carried fault 568: a sky pinned by the scenario is the game's, whichever hull is followed.

It was read from the followed hull's own scenario, which pins none: the captain gone down into his
boat in a fog of a cable, the weather was fine, and every far captain saw to the horizon.
"""

from __future__ import annotations

import pytest

from freesail import units
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.geo import destination
from freesail.world.ships import vessel_from_spec
from tests.test_crews import world_at

FOG = {"sky": "thick", "weather": "fog", "visibility": "a cable"}


@pytest.fixture
def in_a_fog():
    """The frigate hove to in a pinned fog, a brig three miles off with a captain of her own."""
    w = world_at(49.5, -5.5, climatology=True)
    w.submit("set plain sail")
    w.submit("heave to")
    w.scenario.sky = dict(FOG)
    w.vessels.serial += 1
    spec = {
        "description": "merchant brig",
        "name": "Betsey",
        "nation": "britain",
        "position": destination(w.position, 90.0, 3.0 * units.NAUTICAL_MILE),
        "goal": "bound for Falmouth",
        "intent": "bound for Falmouth",
    }
    w.vessels.add(vessel_from_spec(w, spec, w.vessels.serial))
    w.run(60)
    return w


def _the_same_fog(w) -> None:
    now = w.conditions
    assert {"sky": now.sky, "weather": now.weather, "visibility": now.visibility} == FOG
    far = w.vessels.find("Betsey")
    assert w.vessels.strangers_of(w, far, set()) == []
    assert not [s for s in w.lookout.sightings if s.seen_as == "sail" and s.distance_m > 1852.0]


def test_a_pinned_fog_is_one_fog_from_the_ship_from_her_boat_and_for_a_far_captain(
    in_a_fog, tmp_path
):
    w = in_a_fog
    _the_same_fog(w)
    w.submit("go to the launch")
    w.run(60)
    assert w.own is not w.first_hull  # the boat is followed
    _the_same_fog(w)
    # a save made in the boat holds the pin, and is the same fog played on
    path = tmp_path / "in-the-boat.json"
    replay.save_to_file(w, path)
    again, how = replay.load(path, ship_factory)
    assert how == "checkpoint"
    again.run(60)
    _the_same_fog(again)
    w.submit("come alongside")
    w.run(600)
    assert w.own is w.first_hull
    _the_same_fog(w)


def test_a_pinned_fog_is_the_same_with_another_ship_followed(in_a_fog):
    w = in_a_fog
    w.follow("Betsey")
    w.run(60)
    now = w.conditions
    assert {"sky": now.sky, "weather": now.weather, "visibility": now.visibility} == FOG
    assert not [s for s in w.lookout.sightings if s.seen_as == "sail"]


def test_a_fog_come_down_while_the_captain_is_in_his_boat_is_come_down_for_his_ship(in_a_fog):
    """His ship, awake and not followed, has the weather of the hull that is: it stood as it was
    when he left her, and her lookout had the boat in sight half a mile off in a fog of a cable."""
    w = in_a_fog
    w.scenario.sky = None
    w.run(60)
    ship = w.own
    assert w.conditions.visibility != "a cable"
    w.submit("go to the launch")
    w.submit("give way")
    w.run(600)
    assert [s for s in ship.lookout.sightings if s.seen_as == "sail"]
    ship.scenario.sky = dict(FOG)
    w.run(120)
    assert w.own is not ship and ship.awake
    assert ship.conditions.visibility == w.conditions.visibility == "a cable"
    assert not [s for s in ship.lookout.sightings if s.seen_as == "sail"]
    assert [e for e in ship.log if e.kind == "lookout.sail_lost"]


def test_the_pin_outlives_the_ship_the_game_began_with(in_a_fog):
    """Her body gone from the sea, the first hull keeps the game's scenario still (package 60: she
    is never given up), and the sky it pins with it."""
    w = in_a_fog
    first = w.first_hull
    w.follow("Betsey")
    w.run(60)
    first.vessel.done = True
    w.run(600)
    assert w.first_hull is first and w.own is not first
    now = w.conditions
    assert {"sky": now.sky, "weather": now.weather, "visibility": now.visibility} == FOG
