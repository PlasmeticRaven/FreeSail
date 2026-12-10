"""Package 134: the anchor's cable (docs/design/Report-Package134.md; carried faults 40, 48 and
52), truths 7-830 to 7-839.

Each truth here reads the ship's state or the log by itself: none asks the function that chose
the answer what the answer should be. The bands have their measures beside them, old beside new
where the game moved (docs/dev/TuningNotes.md, "Package 134").
"""

from __future__ import annotations

import math
from datetime import datetime

import pytest

from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.ship.parts import AnchorState, ground_tackle
from tests.test_take_up_at_anchor import RIGS, _asleep, _take_up

# the anchor test's own spot in Carrick Road (`tests/test_take_up_at_anchor.py`'s LARK_AT, 50
# 09.9 N 5 02.3 W), where carried fault 48 was found
LARK_AT = {"lat_deg": 50.0 + 9.9 / 60.0, "lon_deg": -(5.0 + 2.3 / 60.0)}


def _let_go_at(ship: str, where=LARK_AT, knots: float = 12.0, wind_from: float = 225.0):
    sc = Scenario(
        start_time=datetime(1805, 6, 10, 10, 0),
        wind_from_deg=wind_from,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=180.0,
        ship_speed_kn=0.0,
        position=where,
        chart="channel-west",
        ports=["plymouth", "falmouth"],
        nation="britain",
    )
    w = make_world(7, f"data/ships/{ship}.yaml", sc)
    w.run(60)
    assert w.submit("let go the best bower").kind == "order.accepted"
    return w


# -- 7-830: a ship the ground holds is never told she is under way ---------------------------


def test_a_ship_that_takes_the_ground_getting_under_way_is_not_told_she_is_under_way():
    """Carried fault 48 (the Concepción's reader, 4 December): at the anchor test's spot in
    Carrick Road, 12 kn from the south-west, the three-decker let go, ten minutes at her anchor,
    then `get under way`: she casts, takes the ground on the flood with her anchor up to the
    bows, and was told "Under way on the starboard tack ... full and by" sixteen seconds later
    (trunk 136f292: aground at tick 2351, the line at 2367). Read from her state and her log
    alone: no "Under way" line is said at a tick on which she lies aground, and the work's end
    names the ground and where her anchor is."""
    w = _let_go_at("three-decker")
    w.run(600)
    n0 = len(w.log.all())
    assert w.submit("get under way").kind == "order.accepted"
    aground_ticks = set()
    for _ in range(3600):
        w.run(1)
        if w.ship.extra.get("aground"):
            aground_ticks.add(w.clock.tick)
    lines = w.log.all()[n0:]
    assert aground_ticks, "the case no longer takes the ground: it reads nothing"
    under_way = [e for e in lines if e.kind == "ship.under_way"]
    assert not [e for e in under_way if e.tick in aground_ticks], [e.text for e in under_way]
    failed = [e for e in lines if e.kind == "evolution.failed" and "get under way" in e.text]
    assert failed and "taken the ground" in failed[0].text, [e.text for e in lines[-8:]]
    assert "best bower" in failed[0].text


# -- 7-831: the helm at a take-up of a ship at her anchor is left amidships --------------------

# a ship that swings to wind and tide at her anchor with the helm amidships keeps it there; the
# trunk's helm went on steering her waking's course, hard over each way (the brig at an
# anchorage in Carrick Road: 2,371 seconds of the first hour with more than 10 degrees of
# rudder, at most 20.7; with the mend none, at most 0)
HELM_OVER_RAD = math.radians(1.0)


@pytest.mark.parametrize("place", ("an anchorage", "ordinary"))
@pytest.mark.parametrize("words", sorted(RIGS.values()))
def test_the_helm_is_left_amidships_at_a_take_up_at_anchor_on_every_hull(words, place):
    w, v, hull, me = _asleep(place, words)
    _take_up(w, hull, me)
    ship = hull.ship
    assert [a for a in ground_tackle(ship).anchors if a.state is AnchorState.DOWN]
    most = 0.0
    for _ in range(60):
        w.run(30)
        most = max(most, abs(ship.dyn.rudder))
    assert most < HELM_OVER_RAD, math.degrees(most)
