"""Getting under way from a tideway (carried fault 613): a ship that lies to the stream with the
wind abeam is "paid off" before her anchor is up, and has no way on her when her yards are filled.

Her after yards were braced up with the head yards and her spanker set in the same minute: the two
topsails abaft and the spanker had the better of the fore, she came up into the wind with her helm
hard up, and drove ashore sternmost, at Dover with the wind at south and at Ceuta with it at north,
by her captain's own order (the chart session, 1 January 2027). Of thirteen departures there five
were lost. Now the after yards are braced in till their sails lift, and are braced up, and the
spanker set, when she goes ahead at two knots.
"""

from __future__ import annotations

import math
from datetime import datetime
from functools import cache

import pytest

from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.evolutions.scripts import head_and_after_yards
from freesail.world.chart import load_chart
from freesail.world.ports import load_port, port_files

KN = 1852.0 / 3600.0
STARBOARD = "get under way on the starboard tack and steer SE"
LARBOARD = "get under way on the larboard tack and steer NNE"
FILLED = "She has way on her; brace up the after yards, set the spanker."


@cache
def _road(port):
    return load_port(port_files()[port], load_chart("atlantic-east")).anchorage.position


def _at_anchor(port, ship, wind, knots=12.0, hour=9):
    """In the port's road on her best bower, lain six minutes to the stream."""
    at = _road(port)
    world = make_world(
        7,
        f"data/ships/{ship}.yaml",
        Scenario(
            start_time=datetime(1805, 6, 12, hour, 0),
            wind_from_deg=wind,
            wind_speed_kn=knots,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": at.lat_deg, "lon_deg": at.lon_deg},
            chart="atlantic-east",
            ports=[port],
        ),
    )
    world.run(60)
    world.submit("let go the best bower")
    world.run(300)
    return world


def _until(world, words, seconds):
    """The tick at which a line with these words is logged."""
    for _ in range(seconds):
        world.tick()
        if any(words in e.text for e in world.log if e.tick == world.clock.tick):
            return world.clock.tick
    raise AssertionError(f"{words!r} not said in {seconds} s")


@pytest.mark.parametrize(
    "port, ship, wind, order, hour",
    [
        ("dover", "frigate-36", 180.0, STARBOARD, 9),
        ("dover", "corvette-20", 180.0, STARBOARD, 9),
        ("ceuta", "frigate-36", 0.0, LARBOARD, 9),
        ("ceuta", "frigate-36", 0.0, LARBOARD, 12),
        ("ceuta", "seventy-four", 0.0, LARBOARD, 9),
    ],
)
def test_weighed_from_a_tideway_she_gathers_way_and_stands_out(port, ship, wind, order, hour):
    """The five that were lost, at 241 to 479 m from their berths."""
    world = _at_anchor(port, ship, wind, hour=hour)
    assert world.submit(order).kind == "order.accepted"
    _until(world, "is aweigh", 3600)
    x, y, astern = world.ship_x, world.ship_y, 0.0
    for _ in range(25 * 60):
        world.tick()
        astern = min(astern, world.ship.dyn.u / KN)
        assert not world.ground.aground, world.clock.tick
    assert not [e for e in world.log if e.kind == "ship.aback"]
    assert astern > -0.5 and world.ship.dyn.u / KN > 3.0
    assert math.hypot(world.ship_x - x, world.ship_y - y) > 500.0


def test_her_after_sails_are_filled_when_she_has_way_and_not_before():
    """Two knots, the head yards round: then the after yards are braced up and the spanker set, and
    it is said; and she is not "under way" till it is done."""
    world = _at_anchor("dover", "frigate-36", 180.0)
    world.submit(STARBOARD)
    cast = _until(world, "right the helm, brace round the head yards.", 3600)
    _head, after = head_and_after_yards(world.ship)
    world.run(80)
    assert after and all(abs(y.brace_angle) < math.radians(5.0) for y in after)  # lifting
    filled = _until(world, FILLED, 600)
    assert filled > cast + 80 and 2.0 <= world.ship.dyn.u / KN < 2.5
    assert world.ship.sails["mizzen.spanker"].is_set
    assert not [e for e in world.log if e.kind == "ship.under_way"]
    world.run(90)
    assert all(abs(abs(y.brace_angle) - y.brace_limit) < 1e-6 for y in after)
    _until(world, "Under way on the starboard tack", 600)


def test_in_a_light_air_they_are_filled_after_ten_minutes_all_the_same():
    world = _at_anchor("dover", "frigate-36", 180.0, knots=4.0)
    world.submit(STARBOARD)
    cast = _until(world, "right the helm", 3600)
    done = _until(world, "Brace up the after yards, set the spanker.", 900)
    assert done - cast in range(595, 606)
    _until(world, "Under way on the starboard tack", 120)
