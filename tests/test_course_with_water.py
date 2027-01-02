"""Carried fault 675: the answer to a course shaped names the course that has water, too.

It said what the line crosses and passes, and the lookout hailed it after; the way clear of it was
nowhere said. Nothing is turned for it: the helm has the course ordered, and the line's dangers are
the captain's business (milestone 5)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import pytest

from tests.test_ports import FRIGATE, at_anchor_in, events, world_at
from tests.test_queued_wear import CARRICK_ROAD

# the frigate weighed in Carrick Road with the wind at NNW, and five and a half minutes under way
TOLD = (
    "She has water on it for four cables; SSE (153°) is the nearest to it with 2 miles of water "
    "for her, by the chart."
)


def _weighed(wind: float = 337.5) -> Any:
    w = at_anchor_in(
        CARRICK_ROAD, ship=FRIGATE, heading=wind, wind=wind, start=datetime(1805, 6, 14, 10, 0)
    )
    w.submit("get under way")
    while w.at_anchor:
        w.run(10)
    w.run(330)
    return w


@pytest.mark.parametrize("heeded", [True, False])
def test_the_course_that_has_water_is_named_beside_one_that_has_not(heeded):
    """OLD: "the line crosses the Manacles and the line passes the Black Rock within a cable", and
    no more; she is on the rock in a quarter of an hour. The course named takes her out."""
    w = _weighed()
    told = w.submit("shape a course for Ushant")
    assert "the line passes the Black Rock within a cable" in told.text and TOLD in told.text
    assert told.text.endswith("Helm ordered: steer S (176°).")  # as ordered, and nothing turned
    assert told.data["water"] == {"for_m": 833, "course_deg": 153.2}
    if heeded:
        w.submit(f"steer {told.data['water']['course_deg']:.0f}")
    w.run(1500)
    struck = events(w, "ship.aground")
    assert bool(struck) is not heeded
    assert heeded or "Black Rock" in struck[0].text


@pytest.mark.parametrize("asked_again", [True, False])
def test_of_a_course_she_must_be_worn_for_the_answer_says_to_ask_again_when_she_is_round(
    asked_again,
):
    """The wind north and Plymouth shaped for, the nearest course with water lies across it by the
    stern, and her people are at the anchor still. She is worn six minutes after, four cables on,
    and the same course leads on to the shoal from there. OLD: "SSE is the nearest to it with 2
    miles of water for her, by the chart.", no more, and she was aground in sixteen minutes, as she
    is here if the captain does not ask again (the chart's reader, seven games of 48)."""
    from freesail import units
    from freesail.orders import navigation as N

    w = _weighed(0.0)
    told = w.submit("shape a course for Plymouth")
    assert (
        "with 2 miles of water for her, by the chart, if she comes round for it at once: shape "
        "the course again when she has." in told.text
    ), told.text
    began, course = w.clock.tick, told.data["water"]["course_deg"]
    w.submit(f"steer {course:.0f}")
    w.run(10)
    while (
        N.COURSE_PENDING in w.ship.extra
        or N.manoeuvre_in_hand(w.ship) is not None
        or abs(units.wrap_pi(w.ship.dyn.heading - units.deg_to_rad(course))) > 0.14
    ):
        w.run(10)
        assert w.clock.tick < began + 900
    assert w.clock.tick > began + 240  # minutes, and not at once
    if asked_again:
        again = w.submit("shape a course for Plymouth")
        other = again.data["water"]["course_deg"]
        assert abs(other - course) > 5.0 and "if she comes round" not in again.text, again.text
        w.submit(f"steer {other:.0f}")
    w.run(1500)
    assert bool(events(w, "ship.aground")) is not asked_again


def test_with_water_as_far_as_is_looked_for_or_as_the_place_nothing_is_said():
    """In the open sea; and off the harbour, for a mark that comes before the shore beyond it."""
    for where, place in (
        ({"lat_deg": 49.5, "lon_deg": -5.9}, "Ushant"),
        ({"lat_deg": 50.11, "lon_deg": -5.02}, "50 08 n 5 01.2 w"),
    ):
        w = world_at(where, ship=FRIGATE, heading=180.0, speed=5.0, wind=270.0)
        told = w.submit(f"shape a course for {place}")
        assert told.kind == "helm.set", told.text
        assert "water" not in told.data and "She has water on it" not in told.text, told.text


@pytest.mark.parametrize("miles, said", [(0.45, True), (1.4, True), (1.6, False), (2.5, False)])
def test_a_shoal_as_far_off_as_is_looked_for_is_not_told_as_if_it_were_near(
    miles, said, monkeypatch
):
    """Miles are said to the nearest whole one. With a mile and nine tenths of water the answer
    ran "She has water on it for 2 miles; NE is the nearest to it with 2 miles of water for her"."""
    from freesail import units
    from freesail.orders import navigation as N

    w = world_at(
        {"lat_deg": 49.5, "lon_deg": -5.9}, ship=FRIGATE, heading=180.0, speed=5.0, wind=270.0
    )
    off = miles * units.NAUTICAL_MILE

    def water(_pos: Any, heading: float) -> float:
        on_it = abs(units.wrap_pi(heading - units.parse_course("S"))) < 0.05
        return (off if off < 2.0 * units.NAUTICAL_MILE else float("inf")) if on_it else float("inf")

    here = w.navigation.account_now()
    monkeypatch.setattr(
        N, "_water_by_the_chart", lambda _ship: (water, here, 2.0 * units.NAUTICAL_MILE)
    )
    judged = N.Judgement("helm", units.parse_course("S"))
    told = N.water_on_the_course(w.ship, judged, units.parse_course("S"), float("inf"))
    assert (told is not None) is said, told
