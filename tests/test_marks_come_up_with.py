"""Carried fault 500: a mark of a port's track is struck off early only where that is safe.

A mark of a port's track counts as reached two miles off (the pilot's own, four cables), so that
a ship cuts the corner at it and does not turn upon it. OLD: whatever lay between her and the
next. Where two marks lie nearer together than that, the second was struck off as she came up
with the first, and she was steered over the very ground the track was laid to clear: the shoal
under Point Bertheaume, where the Didon went ashore, and the rocks under São Julião. NEW: it is
struck off when the line from where she is to the next mark has the water the track's own leg
has, or when it is abeam; till then he makes for the mark itself.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from types import SimpleNamespace

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import captains as C
from freesail.world.geo import Position, bearing_and_distance, destination

FRIGATE = "data/ships/frigate-36.yaml"
SCHOONER = "data/ships/topsail-schooner.yaml"
BREST_SECOND, BREST_THIRD = "48 18.3 N 4 43.5 W", "48 19.8 N 4 41.4 W"


def _coming_up_with(
    port: str, ship: str, region: str, words: str, short_nm: float, off_nm=0.0, speed_kn=0.0
):
    """Her captain on the leg to the mark `words` of the port's track in, `short_nm` miles short
    of it (past it, less than nothing) on the line from the mark before, and `off_nm` miles to
    the right of that line; her place known. Returns him and the orders he gives, which are
    written down and not carried out."""
    any_sea = Scenario(region=region, ports=[port], position={"lat_deg": 48.0, "lon_deg": -6.0})
    at_sea = make_world(7, ship, any_sea)
    the_port = at_sea.dealings.ports[port]
    planner = C.Planner(at_sea)
    legs = [*planner._port_track(the_port, "from_sea"), *planner._port_track(the_port, "in")]
    i = next(i for i, leg in enumerate(legs) if leg.words == words)
    mark = legs[i].position
    along = bearing_and_distance(legs[i - 1].position, mark)[0]
    back = along + (180.0 if short_nm >= 0 else 0.0)
    at = destination(mark, back, abs(short_nm) * units.NAUTICAL_MILE)
    at = destination(at, along + 90.0, off_nm * units.NAUTICAL_MILE)
    w = make_world(
        7,
        ship,
        Scenario(
            start_time=datetime(1805, 6, 14, 10, 0),
            wind_from_deg=along + 180.0,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": at.lat_deg, "lon_deg": at.lon_deg},
            region=region,
            ports=[port],
            ship_heading_deg=along % 360.0,
            ship_speed_kn=speed_kn,
        ),
    )
    cap = w.captain
    cap.set_intent(f"bound for {the_port.name}")
    cap.state, cap.legs, cap.leg_i = "on passage", legs, i
    w.navigation.reckoning.set_position(w.position, w.clock.tick, sigma_nm=0.1)
    given: list[str] = []

    def give(text: str, why: str = ""):
        given.append(text)
        return SimpleNamespace(kind="order.accepted", data={})

    cap.give = give
    return cap, given


def _a_minute(cap) -> None:
    cap._passage(C.Perception.read(cap.world), [], set())


def test_brests_last_mark_is_not_struck_off_as_she_comes_up_with_the_one_before():
    """The two lie 2.05 miles apart. From 1.9 miles short of the last the line to the road
    crosses the edge of the shoal under Point Bertheaume, in less water than she draws; she makes
    for the mark, and is not turned for the road till the line from her clears it."""
    cap, given = _coming_up_with("brest", FRIGATE, "channel-west", BREST_THIRD, 1.9)
    i = cap.leg_i
    beyond = cap.legs[i + 1].position
    here = cap.world.navigation.account_now()
    draws = cap._berth_figures().draught_m
    assert cap.world.chart.least_depth_along(here, beyond)[0] < draws < 9.0
    assert cap.world.chart.least_depth_along(cap.legs[i].position, beyond)[0] > 9.0
    _a_minute(cap)
    assert cap.leg_i == i and given == [f"shape a course for {BREST_THIRD}"]
    assert f"over {C.MARK_COME_UP_WITH_NM} miles" in cap.world.standing.book.get("the leg").text
    _a_minute(cap)
    assert cap.leg_i == i and len(given) == 1, "told once"


def test_a_mark_is_struck_off_early_where_the_line_on_has_the_water():
    """Off Brest's first inner mark but one there are forty metres all round: at two miles he
    steers for the next, as he always did."""
    cap, given = _coming_up_with("brest", FRIGATE, "channel-west", BREST_SECOND, 1.9)
    i = cap.leg_i
    _a_minute(cap)
    assert cap.leg_i == i + 1 and given == [f"shape a course for {BREST_THIRD}"]


def _line_on(cap):
    """The water of the line on from her and of the track's own leg, metres, and the dangers
    that each passes within a cable, by name."""
    chart, here = cap.world.chart, cap.world.navigation.account_now()
    mark, beyond = (leg.position for leg in cap.legs[cap.leg_i : cap.leg_i + 2])
    return [
        (
            chart.least_depth_along(a, beyond)[0],
            {f.id for f, _, _ in chart.line_passes(a, beyond, units.CABLE)},
        )
        for a in (here, mark)
    ]


def test_a_mark_is_not_struck_off_over_a_danger_that_the_tracks_own_leg_does_not_pass():
    """Into Port Mahon the track's leg passes the Lazaretto and the reef off Philipet; from a
    cable to the left of it the line on passes St Philip's ledge as well. OLD: any danger on the
    track's own leg let her by every other."""
    cap, given = _coming_up_with(
        "port-mahon", FRIGATE, "atlantic-east", "39 52.33 N 4 18.39 E", 0.38, -0.1
    )
    i = cap.leg_i
    (water, foul), (_, its_foul) = _line_on(cap)
    assert water > cap._berth_figures().draught_m + units.FATHOM
    assert its_foul and foul - its_foul, (foul, its_foul)
    _a_minute(cap)
    assert cap.leg_i == i and given == []


def test_a_mark_is_struck_off_over_water_as_good_as_the_tracks_own_leg_has():
    """Off St Peter Port the track's own leg has four metres, and the line on from her has more,
    though it is not the fathom under her that he would have."""
    cap, _ = _coming_up_with("st-peter-port", SCHOONER, "channel-west", "49 29.82 N 2 29.22 W", 1.9)
    i = cap.leg_i
    (water, foul), (its, its_foul) = _line_on(cap)
    assert its <= water < cap._berth_figures().draught_m + units.FATHOM and foul <= its_foul
    _a_minute(cap)
    assert cap.leg_i > i


def test_the_line_on_is_to_have_a_fathom_under_her():
    """Into Toulon, a cable to the right of the track: the line on would float her, with two feet
    to spare, where the track's own leg has six fathoms."""
    cap, given = _coming_up_with(
        "toulon", FRIGATE, "atlantic-east", "43 05.91 N 5 54.81 E", 0.38, 0.1
    )
    i = cap.leg_i
    (water, foul), (its, its_foul) = _line_on(cap)
    draws = cap._berth_figures().draught_m
    assert draws < water < draws + units.FATHOM < its and foul <= its_foul
    _a_minute(cap)
    assert cap.leg_i == i and given == []


@pytest.mark.parametrize("off_nm", [-0.3, 0.3])
def test_a_mark_abeam_is_struck_off_whatever_the_water_of_the_line_on(off_nm):
    """He does not turn back for a mark that he has gone by."""
    cap, given = _coming_up_with("brest", FRIGATE, "channel-west", BREST_THIRD, -0.05, off_nm)
    i = cap.leg_i
    cap._line_on_serves = lambda mark, beyond: False
    _a_minute(cap)
    assert cap.leg_i == i + 1


def test_the_pilots_marks_are_come_up_with_by_the_same_rule():
    """Lisbon's first mark within the road of Cascais, "reached" four cables off: the line on
    from there crosses the rocks under São Julião, and the schooner struck on them 166 seconds
    after the mark was struck off (carried fault 549)."""
    words = "38 40.39 N 9 19.64 W"
    cap, given = _coming_up_with("lisbon", SCHOONER, "portugal", words, 0.38)
    i = cap.leg_i
    assert cap.legs[i].reached_nm == 0.4
    _a_minute(cap)
    assert cap.leg_i == i and given == []


def test_the_first_mark_of_a_plan_is_passed_by_the_line_from_where_it_was_laid():
    cap, _ = _coming_up_with("brest", FRIGATE, "channel-west", BREST_SECOND, -0.2)
    cap.legs, cap.leg_i = cap.legs[cap.leg_i :], 0
    cap._plan_from = Position(48.20, -4.95)
    assert cap._abeam(cap.legs[0])
    cap._plan_from = Position(48.40, -4.60)  # laid from beyond it: it lies before her
    assert not cap._abeam(cap.legs[0])


def test_she_is_not_put_about_from_the_land_beside_the_mark_she_makes_for():
    """The land under Point Bertheaume is a mile off on her larboard bow, and the mark is beyond
    it: the rule that puts her about from land ahead leaves her to come up with the mark, as it
    leaves her to come up with any that is nearer than the land's own distance."""
    cap, given = _coming_up_with("brest", FRIGATE, "channel-west", BREST_THIRD, 1.9, speed_kn=5.0)
    p = C.Perception.read(cap.world)
    assert p.headway and "larboard bow" in cap.world.readings.value("nearest_land")["words"]
    _a_minute(cap)
    assert cap.legs[cap.leg_i].reached_nm == C.MARK_COME_UP_WITH_NM
    assert not cap._danger_ahead_by_chart(p) and len(given) == 1
    # and for a mark of a plan at sea, as far off, she is put about from it as she was
    cap.legs[cap.leg_i] = replace(cap.legs[cap.leg_i], port="", reached_nm=2.0)
    assert cap._danger_ahead_by_chart(p) and len(given) == 2
