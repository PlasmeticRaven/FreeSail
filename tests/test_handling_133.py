"""Package 133: the handling of today's ships (docs/design/Report-Package133.md), truths 7-810
to 7-829.

Each truth here reads the ship's state or the log by itself: none asks the function that chose
the answer what the answer should be. The bands have their measures beside them, old beside new
where the game moved (docs/dev/TuningNotes.md, "Package 133").
"""

from __future__ import annotations

import math
import re
from datetime import datetime

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario

FRIGATE = "data/ships/frigate-36.yaml"
SEVENTY_FOUR = "data/ships/seventy-four.yaml"
BRIG = "data/ships/brig.yaml"
BOATS = (
    "data/ships/boat-cutter-23.yaml",
    "data/ships/boat-cutter-28.yaml",
    "data/ships/boat-launch-25.yaml",
    "data/ships/boat-launch-31.yaml",
    "data/ships/boat-yawl-16.yaml",
)

# The thirty-two points by their short names, clockwise from north: the test's own table, so that
# a point said in a line is turned to a bearing without the game's naming of it.
POINTS = (
    "N", "N by E", "NNE", "NE by N", "NE", "NE by E", "ENE", "E by N",
    "E", "E by S", "ESE", "SE by E", "SE", "SE by S", "SSE", "S by E",
    "S", "S by W", "SSW", "SW by S", "SW", "SW by W", "WSW", "W by S",
    "W", "W by N", "WNW", "NW by W", "NW", "NW by N", "NNW", "N by W",
)  # fmt: skip


def _channel_world(ship: str = FRIGATE, **kw):
    """Open water south of the Lizard on the western Channel's chart, the wind north-west."""
    fields = {
        "start_time": datetime(1805, 6, 12, 10, 0),
        "wind_from_deg": 315.0,
        "wind_speed_kn": 14.0,
        "gustiness": 0.0,
        "variability": 0.0,
        "ship_heading_deg": 180.0,
        "region": "channel-west",
        "position": {"lat_deg": 49.60, "lon_deg": -5.40},
    }
    sc = Scenario(**(fields | kw))
    return make_world(7, ship, sc)


# -- 7-810: the land's refusal names the point the water lies on ------------------------------


@pytest.mark.parametrize(
    "lat_min, lon_min, point, cables",
    [
        # the two the carried list names: said "W" and "SE" before, the first word of the point
        (9.75, 1.25, "W by S", 3),
        (6.25, 6.00, "SE by E", 3),
        (9.00, 4.75, "N by E", 4),  # said "N"
        (6.00, 6.00, "SE", 1),  # a point of one word, as it was
    ],
)
def test_truth_7_810_a_place_on_the_land_is_refused_with_the_waters_point_whole(
    lat_min, lon_min, point, cables
):
    """A ship put on the land by the chart is refused with the nearest water she floats in: its
    point of the compass said whole, as typed here from the chart (before, the point's first word
    alone: "W" for W by S, "SE" for SE by E, "N" for N by E). Read by the chart alone: so many
    cables on that point from the place there are three metres of water and more. Measured on
    the western Channel's chart about Falmouth."""
    from freesail.world.geo import Position

    w = _channel_world(ports=["falmouth", "plymouth"])
    where = f"50 {lat_min:05.2f} N 5 {lon_min:05.2f} W"
    e = w.world_order(f'ship: a cutter "Salt Cat" of Britain at {where}, bound for Plymouth', "t")
    assert e.data["result"] == "refused", e.text
    m = re.search(r"the nearest water she floats in is (.+?) of it, (\d+) cables off, at ", e.text)
    assert m is not None, e.text
    assert (m.group(1), int(m.group(2))) == (point, cables), e.text

    place = Position(50.0 + lat_min / 60.0, -(5.0 + lon_min / 60.0))

    def depth_on(name: str) -> float:
        """The most water on that point at the cables said: the line's distance is rounded to a
        cable from a search by half cables, so half a cable either side is read with it."""
        a = math.radians(POINTS.index(name) * 11.25)
        found = []
        for c in (cables - 0.5, cables, cables + 0.5):
            r = c * units.CABLE
            d = w.chart.depth_at(place.advanced(r * math.sin(a), r * math.cos(a)))
            found.append(-1.0 if d is None else d)
        return max(found)

    assert depth_on(point) >= 3.0, (point, depth_on(point))


# -- 7-811: `fire the quarterdeck`, `fire the forecastle` -------------------------------------


def _at_quarters(path: str):
    """At quarters off the Lizard, her guns cast loose, a mark engaged to starboard."""
    w = _channel_world(path, wind_from_deg=270.0, ship_heading_deg=0.0)
    w.run(10)
    w.submit("beat to quarters")
    w.run(5)
    w.submit("cast loose the guns")
    w.run(200)
    w.submit("engage a mark four cables on the starboard beam")
    return w


@pytest.mark.parametrize(
    "path, order, deck, side, n",
    [
        (SEVENTY_FOUR, "fire the quarterdeck", "quarterdeck", "starboard", 7),
        (SEVENTY_FOUR, "fire the forecastle", "forecastle", "starboard", 3),
        (SEVENTY_FOUR, "fire the larboard forecastle", "forecastle", "larboard", 3),
        (SEVENTY_FOUR, "fire the quarterdeck to starboard", "quarterdeck", "starboard", 7),
        (FRIGATE, "fire the quarterdeck", "quarterdeck", "starboard", 5),
        (FRIGATE, "fire the forecastle", "forecastle", "starboard", 1),
    ],
)
def test_truth_7_811_fire_the_quarterdeck_is_its_guns(path, order, deck, side, n):
    """`fire the quarterdeck` and `fire the forecastle` are obeyed as `fire the quarterdeck guns`
    is: the guns told to fire are that deck's broadside guns of the side said (the engaged side
    where none is), read off the ship. Before, each was refused "'the quarterdeck' names no gun
    of hers". The counts are the files' own (the 74: fourteen quarterdeck guns and six on the
    forecastle; the frigate ten and two)."""
    w = _at_quarters(path)
    e = w.submit(order)
    assert e.kind == "guns.fire", e.text
    told = [w.ship.guns[g] for g in e.data["guns"]]
    assert len(told) == n, e.text
    assert {g.deck for g in told} == {deck} and {g.side for g in told} == {side}
    assert {g.place for g in told} == {"broadside"}


def test_truth_7_811_a_ship_with_no_quarterdeck_guns_is_refused_as_before():
    """The brig has no gun on a quarterdeck: the order is refused, in the words it had."""
    w = _at_quarters(BRIG)
    e = w.submit("fire the quarterdeck")
    assert e.kind == "order.rejected" and "names no gun of hers" in e.text, e.text


# -- 7-812: a far man-of-war with no captain yet answers the hail as what she is --------------


def test_truth_7_812_a_far_man_of_war_hailed_does_not_answer_in_ballast():
    """A ship of the line and a frigate put on the sea and given no intent (so no captain yet),
    hailed within trumpet range, answer as King's ships; before, each answered as a merchantman,
    "The Mars of Guernsey, from Guernsey, cruising off The lizard, in ballast." A merchant brig
    beside them answers with her cargo, as she did."""
    w = _channel_world(position={"lat_deg": 49.5, "lon_deg": -5.5}, nation="britain")
    for words in (
        'ship: a ship of the line "Mars" of Britain at 49 30.2 N 5 30 W, cruising off the Lizard',
        'ship: a frigate "Phoebe" of Britain at 49 30.2 N 5 30.2 W, bound for Falmouth',
        'ship: a merchant brig "Anna" of Britain at 49 29.8 N 5 30.2 W, bound for Falmouth',
    ):
        assert w.world_order(words, "t").data["result"] == "done"
    assert w.vessels.find("Mars").brain is None  # no captain yet: the case mended
    said = {}
    for name in ("Mars", "Phoebe", "Anna"):
        said[name] = w.submit(f"hail the {name}: what ship is that?").text
        w.run(3)
        said[name + " cargo"] = w.submit(f"hail the {name}: what cargo?").text
        w.run(3)
    for name in ("Mars", "Phoebe"):
        assert "ballast" not in said[name].lower(), said[name]
        assert f"His Majesty's ship {name}" in said[name], said[name]
        assert "ballast" not in said[name + " cargo"].lower(), said[name + " cargo"]
    assert "The Anna of " in said["Anna"] and "a cargo of" in said["Anna"], said["Anna"]


# -- 7-813: `trim sails` at a game's first tick ------------------------------------------------


def _open_sea(ship: str, heading_deg: float, knots: float, speed_kn: float = 0.0, seed: int = 7):
    """The truths' open sea: the wind north and steady, so a heading is her angle off it."""
    sc = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading_deg,
        ship_speed_kn=speed_kn,
    )
    return make_world(seed, ship, sc)


@pytest.mark.parametrize("path", [SEVENTY_FOUR, FRIGATE, BRIG])
def test_truth_7_813_trim_sails_is_taken_at_a_games_first_tick(path):
    """`trim sails` given before the first tick, the wind north at 12 kn and her head east, is
    obeyed: her yards are braced for a wind on the larboard beam, each lower yard's larboard arm
    forward of square by a point and more after the minute's work (before: "There is no wind to
    trim to", the deck having no reading until her first step). In a flat calm it is refused in
    those words still."""
    w = _open_sea(path, 90.0, 12.0)
    e = w.submit("trim sails")
    assert e.kind == "sail.trimmed", e.text
    assert "on the larboard beam" in e.text, e.text
    w.run(120)
    lower = [w.ship.parts[pid] for pid in ("fore.yard", "main.yard")]
    assert len(lower) == 2
    for y in lower:
        # the wind on the larboard beam: both braced round the same way, well off square (a
        # point is 11.25 degrees; measured 40 degrees on the frigate)
        assert abs(math.degrees(y.brace_angle)) > 11.25, (y.id, math.degrees(y.brace_angle))
    assert len({math.copysign(1.0, y.brace_angle) for y in lower}) == 1

    calm = _open_sea(path, 90.0, 0.0)
    e = calm.submit("trim sails")
    assert e.kind == "order.rejected" and "There is no wind to trim to." in e.text, e.text


# -- 7-814: `run out the lower deck guns` is refused as an order of the gun deck ---------------


@pytest.mark.parametrize(
    "order, way",
    [
        ("run out the lower deck guns", "out"),
        ("run out the main deck guns", "out"),
        ("run in the quarterdeck guns", "in"),
    ],
)
def test_truth_7_814_a_decks_guns_run_out_are_refused_in_the_gun_decks_words(order, way):
    """The 74 at quarters: a deck's guns told to run out or in by themselves are refused as the
    gun deck would refuse them, naming the order that is taken, and nothing of the rig is spoken
    of (before: "There is no such part as the lower deck guns in this ship; did you mean the
    lower yards? ('rig out' was understood.)"). The order named is then obeyed; no gun has
    moved for the refusal."""
    w = _at_quarters(SEVENTY_FOUR)
    out_before = sorted(g.id for g in w.ship.guns.values() if g.run_out)
    e = w.submit(order)
    assert e.kind == "order.rejected", e.text
    assert f"say 'run {way} the guns'" in e.text, e.text
    for stray in ("yards", "rig out", "rig in", "no such part"):
        assert stray not in e.text, e.text
    assert sorted(g.id for g in w.ship.guns.values() if g.run_out) == out_before
    assert w.submit(f"run {way} the guns").kind == "guns.run_out"


def test_truth_7_814_a_running_bowsprit_is_run_out_and_in_as_it_was():
    """The bare `run in` and `run out` are still the cutter's running bowsprit's."""
    w = _open_sea("data/ships/cutter.yaml", 90.0, 12.0)
    e = w.submit("run in the bowsprit")
    assert e.kind != "order.rejected", e.text
