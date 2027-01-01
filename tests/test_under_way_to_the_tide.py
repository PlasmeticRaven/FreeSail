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

from freesail import units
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
            start_time=datetime(1805, 6, 12, int(hour), round(hour % 1 * 60)),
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


# -- a tack the tide has not cast her on (carried fault 617) -----------------------------

OTHER = "get under way on the starboard tack and steer NNE"
LIES = "he lies to the tide with the wind six points on the larboard bow"


def _said(world, words):
    return [e for e in world.log if words in e.text]


def _has_water(world, minutes=40):
    world.run(minutes * 60)
    assert not world.ground.aground, world.log[-1].text
    return True


def test_a_tack_she_does_not_lie_to_is_told_and_she_is_held_at_a_short_stay():
    """Ceuta, the wind at north and the stream holding her head to the east: weighed for the
    starboard tack she made a stern-board of five minutes and struck 350 metres off, having paid
    off on the larboard after all."""
    world = _at_anchor("ceuta", "frigate-36", 0.0)
    world.submit(OTHER)
    _until(world, LIES, 2000)
    (held,) = [e for e in world.log if e.kind == "evolution.failed"]
    assert "she is held at a short stay" in held.text
    assert "'Get under way on the larboard tack' casts her as she lies" in held.text
    assert "the same order given again casts her for the starboard all the same" in held.text
    # left there she neither drags nor swings ashore, and no anchor is aweigh
    assert _has_water(world) and not _said(world, "is aweigh") and not _said(world, "drag")
    # and the order the line names takes her out
    world.submit("get under way on the larboard tack and steer NNE")
    assert _has_water(world) and _said(world, "Under way on the larboard tack")


def test_the_same_order_given_again_is_carried_out():
    world = _at_anchor("ceuta", "frigate-36", 0.0)
    world.submit(OTHER)
    _until(world, LIES, 2000)
    world.submit(OTHER)
    _until(world, "is aweigh", 1200)
    assert len([e for e in world.log if e.kind == "evolution.failed"]) == 1
    _until(world, "She would not cast on the starboard tack", 900)  # as she was told


@pytest.mark.parametrize(
    "order, actor",
    [
        (OTHER, "standing order 'weigh'"),
        (OTHER, "standing order 'the pilot'"),
        (OTHER, "captain's rule 'in port'"),
        ("get under way and steer NNE", "captain"),
    ],
)
def test_a_book_a_pilot_a_rule_and_no_tack_are_cast_as_she_lies(order, actor):
    """None of them has a second word to give, and a ship held for one would lie there for good."""
    world = _at_anchor("ceuta", "frigate-36", 0.0)
    world.submit(order, actor=actor)
    _until(world, f"{LIES}, and is cast on that tack.", 2000)
    assert _has_water(world) and _said(world, "Under way on the larboard tack")
    assert not [e for e in world.log if e.kind == "evolution.failed"]


def test_she_is_not_held_where_she_lies_to_the_tack_ordered_nor_head_to_wind():
    """The tack she lies to; and at slack water, the wind ahead: as they were."""
    for port, wind, order, hour in (
        ("ceuta", 0.0, LARBOARD, 9),
        ("falmouth", 225.0, STARBOARD, 14),
    ):
        world = _at_anchor(port, "frigate-36", wind, hour=hour)
        world.submit(order)
        _until(world, "is aweigh", 3000)
        assert not _said(world, "he lies to the tide")


PLAIN = "get under way"
SERVES = "is to be cast on the"


@pytest.mark.parametrize(
    "port, wind, order, hour, tack",
    [
        ("dover", 225.0, PLAIN, 9, "starboard"),  # both ashore in eleven minutes by 617 as it was
        ("dover", 225.0, "get under way and steer S", 9, "starboard"),
        ("dover", 225.0, PLAIN, 9.5, "starboard"),  # the wind abeam on the larboard by her sheer
        ("dover", 240.0, "get under way and steer S", 8, "starboard"),
        ("ceuta", 270.0, PLAIN, 9, "larboard"),  # ashore on the starboard, which was always taken
        ("ceuta", 315.0, PLAIN, 9, "larboard"),
        ("gibraltar", 180.0, PLAIN, 9, "larboard"),  # the wind nearly ahead
    ],
)
def test_where_either_tack_is_open_to_her_she_takes_the_one_that_serves(
    port, wind, order, hour, tack
):
    """The chart's reader on 639601535: with the wind near aft she sheers over the tide, and the
    bow it is on is chance; told off by it, a frigate that came clean away from Dover was put
    ashore. Nobody having named a tack she takes the one her course is on, or the one with the more
    water before her by the chart. It was the starboard always, whatever land lay there."""
    world = _at_anchor(port, "frigate-36", wind, hour=hour)
    world.submit(order)
    _until(world, "is aweigh", 2500)
    world.run(1500)
    assert not [e for e in world.log if e.kind == "ship.aground"]
    assert [e.text for e in world.log if e.kind == "ship.under_way"][0].startswith(
        f"Under way on the {tack} tack"
    )


@pytest.mark.parametrize(
    "port, wind, tack",
    [
        ("dover", 225.0, "larboard"),
        ("ceuta", 315.0, "starboard"),
        ("ceuta", 270.0, "starboard"),
        ("toulon", 225.0, "larboard"),
        ("toulon", 270.0, "larboard"),
        ("toulon", 270.0, "starboard"),
    ],
)
def test_ordered_on_a_tack_with_her_head_paid_off_she_is_not_held_and_is_cast_on_it(
    port, wind, tack
):
    """Player B on 639601535: with the wind abaft her beam she was held because she "would drive
    astern before she cast", which she would not; and a captain who gave each time the order the
    hands named was sent from one tack to the other. She is cast on the tack he names, her helm
    bringing the wind across her stern where it is on the other side."""
    world = _at_anchor(port, "frigate-36", wind)
    world.submit(f"get under way on the {tack} tack")
    _until(world, "is aweigh", 2500)
    _until(world, "She has paid off", 900)
    sign, off = (1.0 if tack == "starboard" else -1.0), []
    for _ in range(40):  # and she comes by the wind on that tack, within ten minutes
        world.run(15)
        blows, heads = float(world.wind.direction_from), float(world.ship.dyn.heading)
        off.append(round(sign * math.degrees(units.wrap_pi(blows - heads))))
        if 0 < off[-1] < 100:
            break
    assert 0 < off[-1] < 100, off
    assert not [e for e in world.log if e.kind == "evolution.failed"]
    assert not _said(world, "She would not cast")


def test_he_is_told_which_tack_has_the_water_as_the_work_begins():
    """He is obeyed, and not in silence: larboard from Dover's road with the wind at south-west
    stands her into the land. With a course given, or on the other tack, there is nothing to say."""
    told = "On the larboard tack, by the wind, she has water for a cable and no more by the chart; "
    for order, said in (
        ("get under way on the larboard tack", True),
        ("get under way on the starboard tack", False),
        ("get under way on the larboard tack and steer SE", False),
    ):
        world = _at_anchor("dover", "frigate-36", 225.0)
        world.submit(order)
        world.run(5)
        lines = [e.text for e in world.log if "by the chart; on the" in e.text]
        assert lines == ([f"{told}on the starboard for three miles."] if said else []), lines


def _told_of_the_water(world):
    return [e.text for e in world.log if "she has water for" in e.text]


def test_the_water_is_asked_from_where_her_people_have_her():
    """Carried fault 663: it was asked from her true place whatever they knew, so that a ship
    anchored in thick weather off a shore she had not made out was told how it lay. Their account
    four miles out, the lights of the South Foreland put them right; with nothing in sight it is the
    account they go by, and there is open water all about that place."""
    from freesail.world.geo import destination

    order = "get under way on the larboard tack"
    for in_sight in (True, False):
        world = _at_anchor("dover", "frigate-36", 225.0, hour=1)
        out = destination(world.position, 150.0, 4.0 * units.NAUTICAL_MILE)
        world.navigation.account_now = lambda _out=out: _out
        if not in_sight:
            world.lookout.sightings.clear()
        world.submit(order)
        world.run(5)
        assert bool(_told_of_the_water(world)) == in_sight


def test_a_charted_rock_ends_the_water_she_counts():
    """The soundings alone gave three miles to the eastward from Messina's road, over the Braccio of
    San Raineri at two cables."""
    from freesail.evolutions.scripts import _clear_run_nm

    world = _at_anchor("messina", "frigate-36", 225.0)
    assert 0.1 <= _clear_run_nm(world, math.radians(90.0)) <= 0.3


def test_a_plain_order_in_a_narrow_road_is_told_where_the_water_lies_and_it_is_so():
    """Neither tack had a mile, and nothing was said of it. By the point they name she goes clear,
    where by the plain order she is ashore."""
    told = (
        "By the wind and the chart she has water for five cables on the starboard tack and seven "
        "cables on the larboard, and no more; to the SSE, for three miles. For that, 'belay that' "
        "and then 'get under way and steer SSE'."
    )
    for order, actor, said in (
        (PLAIN, "captain", [told]),
        ("get under way and steer SSE", "captain", []),
        (PLAIN, "captain's rule 'in port'", []),
    ):
        world = _at_anchor("falmouth", "frigate-36", 270.0)
        world.submit(order, actor=actor)
        world.run(5)
        assert _told_of_the_water(world) == said, order
    ashore = []
    for order in (PLAIN, "get under way and steer SSE"):
        world = _at_anchor("falmouth", "frigate-36", 315.0)
        world.submit(order)
        _until(world, "is aweigh", 2500)
        world.run(1500)
        ashore.append(any(e.kind == "ship.aground" for e in world.log))
    assert ashore == [True, False]


def test_with_nothing_in_sight_and_the_account_astray_they_say_that_they_cannot_say():
    """The chart's reader on b36042743: the lead over her side less the chart's sounding at a wrong
    account was a tide of 25 metres in Falmouth's road, and from an account on dry land she was told
    of three miles of water nearly all round her."""
    from freesail.world.geo import destination

    for bearing, miles in ((0.0, 2.0), (270.0, 3.0)):  # the town, and the fields behind Helford
        world = _at_anchor("falmouth", "frigate-36", 270.0)
        out = destination(world.position, bearing, miles * units.NAUTICAL_MILE)
        world.navigation.account_now = lambda _out=out: _out
        world.lookout.sightings.clear()
        world.submit(PLAIN)
        world.run(5)
        assert not _told_of_the_water(world)
        assert _said(world, "nobody can say how the water lies about her")


def test_a_point_she_has_hardly_the_room_to_come_to_is_told_with_its_doubt():
    """Messina in a wind at north: three miles of water to the eastward from where she lies, and the
    Braccio within two cables of her on the way round to it."""
    world = _at_anchor("messina", "frigate-36", 0.0)
    world.submit(PLAIN)
    world.run(5)
    (told,) = _told_of_the_water(world)
    assert "to the E, for three miles, if she can be brought to it in the room she has." in told
