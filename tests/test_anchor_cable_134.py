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


def _let_go_at(
    ship: str,
    where=LARK_AT,
    knots: float = 12.0,
    wind_from: float = 225.0,
    chart: str = "channel-west",
    start: datetime = datetime(1805, 6, 10, 10, 0),
):
    sc = Scenario(
        start_time=start,
        wind_from_deg=wind_from,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=180.0,
        ship_speed_kn=0.0,
        position=where,
        chart=chart,
        ports=["plymouth", "falmouth"] if chart == "channel-west" else ["lisbon"],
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


# -- 7-832: a let-go leaves the helm amidships once her cable is veered -----------------------

# the road of Belém, a cable south of the port's mark, 10 kn from the north-west: the cutter's
# best bower let go with no way on. The trunk (136f292) kept the course she had: her rudder
# stood hard over at 35 degrees, her anchor was judged dragging at minute 3 and came home 993 m
# in the first half hour. With the mend: 0 degrees from the veer's end, the anchor home 64.1 m,
# all of it in the first five minutes while the cable ran out, and none after.
BELEM_ROAD = {"lat_deg": 38.6915, "lon_deg": -9.2044}
BELEM_HOME_M = 200.0  # mend 64.1 m, trunk 993.4 m at thirty minutes


def test_a_let_go_in_a_tideway_leaves_the_helm_amidships_and_her_anchor_holds():
    """Carried fault 40 (the lead's ruling on step 0): the helm amidships whenever an anchor
    brings her up, by any road. Read from her rudder and her anchor alone."""
    w = _let_go_at("cutter", where=BELEM_ROAD, knots=10.0, wind_from=315.0, chart="atlantic-east")
    w.run(600)
    anchor = next(a for a in ground_tackle(w.ship).anchors if a.state is AnchorState.DOWN)
    most = 0.0
    for _ in range(20):
        w.run(60)
        most = max(most, abs(w.ship.dyn.rudder))
    assert most < HELM_OVER_RAD, math.degrees(most)
    assert anchor.drag_m < BELEM_HOME_M, anchor.drag_m


# -- 7-833: `right the helm` is taken at anchor -----------------------------------------------


def test_right_the_helm_is_taken_at_anchor_and_puts_the_rudder_amidships():
    """The lead's ruling on step 0: a helm left over at anchor is rightable by an order. Before,
    "She is at anchor; 'right the helm' must wait till she weighs." The other helm words are
    still refused at anchor."""
    w = _let_go_at("cutter")
    w.run(600)
    assert ground_tackle(w.ship).at_anchor()
    w.ship.dyn.target_rudder = math.radians(20.0)  # a helm left over (a save of the old rule)
    said = w.submit("right the helm")
    assert said.kind != "order.rejected", said.text
    w.run(60)
    assert abs(w.ship.dyn.rudder) < HELM_OVER_RAD, math.degrees(w.ship.dyn.rudder)
    refused = w.submit("helm a-lee")
    assert refused.kind == "order.rejected" and "must wait till she weighs" in refused.text


# -- 7-834: a ship at her own anchor is not hove off by a kedge she has not laid ---------------

# Carrick Road (tools/riding_proof.py's carrick-three-decker): the three-decker let go in 10 kn
# from the south-west swings onto the shoal aft at tick 1173 and was "hove off by the kedge"
# at 1174, with no kedge laid out (the trunk said it every two or three minutes for an hour)
CARRICK_ROAD = {"lat_deg": 50.160, "lon_deg": -5.034}


def test_a_ship_drawn_off_the_ground_by_her_riding_cable_is_not_said_hove_off_by_a_kedge():
    """The lead's ruling on step 0: `world.ground` read her own riding cable as a kedge. Read
    from the log alone: the afloat lines name no kedge while her kedge is stowed, and the one
    that her cable's pull gave names the anchor she rides by. At 12 kn (at 10 kn on the
    straight cable, where she took the ground within the 1,500 s; on the catenary she does
    not there till the evening's ebb, and at 12 kn at 1,084 s)."""
    w = _let_go_at("three-decker", where=CARRICK_ROAD, knots=12.0)
    n0 = len(w.log.all())
    w.run(1500)
    kedge = next(a for a in ground_tackle(w.ship).anchors if a.kind == "kedge")
    assert kedge.state is not AnchorState.DOWN
    lines = w.log.all()[n0:]
    afloat = [e for e in lines if e.kind == "ship.afloat"]
    assert [e for e in lines if e.kind == "ship.aground"], "she no longer takes the ground here"
    assert afloat, [e.text for e in lines[-6:]]
    assert not [e for e in afloat if "kedge" in e.text], [e.text for e in afloat]
    drawn = [e for e in afloat if e.data.get("riding")]
    assert drawn and "the best bower" in drawn[0].text, [e.text for e in afloat]


# -- 7-835: a ship ranging about her anchor in a weather tide is told so, seldom -------------

# Carrick Road, the cutter, 10 kn from the south-west (tools/riding_proof.py's carrick-cutter,
# begun at 15:00 so that the ebb comes within the hour): on the trunk the log said the swing to
# the ebb, "a windward tide", and then nothing for four hours while she ranged about her anchor
# (86 minutes over a tenth of a metre a second, five whole circles). With the mend, at 10:00:
# the line 54 minutes after the swing, again each hour four times, "lies quieter" 18 minutes
# before the flood.
RANGING_SAID_WITHIN_S = 90 * 60


def test_a_ship_ranging_about_her_anchor_in_a_weather_tide_is_told_so_and_seldom():
    """Scope item 4 (carried fault 52): the log's words for a ship ranging in a weather tide,
    said seldom, naming what serves her (the tide's turn; no order steadies her, carried fault
    92). Read from the log alone."""
    w = _let_go_at("cutter", where=CARRICK_ROAD, knots=10.0, start=datetime(1805, 6, 10, 15, 0))
    n0 = len(w.log.all())
    w.run(5 * 3600)
    lines = w.log.all()[n0:]
    ebb = [e for e in lines if e.kind == "ship.swung" and "windward tide" in e.text]
    assert ebb, "she no longer swings to a windward tide here"
    ranging = [e for e in lines if e.kind == "ship.ranging"]
    assert ranging, [e.text for e in lines if e.kind.startswith("ship.")][-8:]
    first = ranging[0]
    assert 0 <= first.tick - ebb[0].tick <= RANGING_SAID_WITHIN_S
    assert "sheers about her anchor" in first.text and "when the tide turns" in first.text
    ticks = [e.tick for e in ranging]
    assert all(b - a >= 3600 for a, b in zip(ticks, ticks[1:], strict=False)), ticks
    assert len(ranging) <= 2 + (ticks[-1] - ticks[0]) // 3600


# -- 7-836: the cable is a catenary, its pull and slope running on across its three regimes ----

# three cables from the ship files (`tools/gen_ships.py`'s): the cutter's kedge hawser, as a boat
# lays it out (5 in), the frigate's best bower (19 in) and the three-decker's (24 in), each at the
# deck's scope of five times a depth
CABLES = (
    ("cutter", "kedge", 8.0),
    ("frigate-36", "best_bower", 31.0),
    ("three-decker", "best_bower", 20.0),
)


def _cable(ship: str, anchor_id: str):
    from freesail.ship.loader import load_ship

    tackle = ground_tackle(load_ship(f"data/ships/{ship}.yaml"))
    return next(a for a in tackle.anchors if a.id == anchor_id)


@pytest.mark.parametrize(("ship", "anchor_id", "depth"), CABLES)
def test_the_cables_pull_and_its_slope_run_on_across_slack_touchdown_and_lifted(
    ship, anchor_id, depth
):
    """The owner's word of 11 December (the cable as a catenary), the lead's first want: a sweep
    of the span from the bight to the cable wholly lifted. The pull is nought within the bight,
    rises without a step and never falls, and its slope is the same on either side of the
    lift-off (the touchdown form and the lifted form meet there). Read from the solution alone,
    each point solved afresh."""
    from freesail.physics import anchor as A

    a = _cable(ship, anchor_id)
    w, ea, scope = A.cable_weight_n_per_m(a), A.cable_ea_n(a), 5.0 * depth
    x0 = A.span_m(0.0, w, depth, scope, ea)[0]
    # the lift-off: the pull at which the hanging part is the whole scope
    lo, hi = 1.0, 1e9
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        lo, hi = (mid, hi) if A.span_m(mid, w, depth, scope, ea)[1] <= 0.0 else (lo, mid)
    h_lift = hi
    x_lift = A.span_m(h_lift, w, depth, scope, ea)[0]
    assert x0 < x_lift < scope  # the bight, then the lift, inside the scope
    assert A.catenary(x0 - 1.0, w, depth, scope, ea)[0] == 0.0
    # the sweep: from the bight to a metre past the lift-off and its stretch beyond
    xs = [x0 + (x_lift + 1.0 - x0) * i / 4000.0 for i in range(1, 4001)]
    pulls = [A.catenary(x, w, depth, scope, ea)[0] for x in xs]
    step = xs[1] - xs[0]
    assert all(b >= a for a, b in zip(pulls, pulls[1:], strict=False))
    slopes = [(b - a) / step for a, b in zip(pulls, pulls[1:], strict=False)]
    # no step in the pull: each rise within twice its neighbours' (the curve is smooth)
    for i in range(1, len(slopes) - 1):
        assert slopes[i] <= 2.0 * max(slopes[i - 1], slopes[i + 1]) + 1e-6, (xs[i], slopes[i])
    # the slope either side of the lift-off, by the same small step
    e = 1e-3
    left = (
        A.catenary(x_lift, w, depth, scope, ea)[0] - A.catenary(x_lift - e, w, depth, scope, ea)[0]
    ) / e
    right = (
        A.catenary(x_lift + e, w, depth, scope, ea)[0] - A.catenary(x_lift, w, depth, scope, ea)[0]
    ) / e
    assert right == pytest.approx(left, rel=0.01), (left, right)
    assert A.catenary(x_lift - 0.5, w, depth, scope, ea)[1] == 0.0  # flat at the anchor
    assert A.catenary(x_lift + 0.5, w, depth, scope, ea)[1] > 0.0  # lifting it


def test_the_catenary_is_its_own_limits_and_never_returns_a_pull_it_has_not_found():
    """The lead's fourth want: the equations stated as derived, checked by their limits. The
    lifted form at no pull up at the anchor is the touchdown form with the whole scope hanging;
    as the stiffness grows the touchdown span is the inelastic L - sqrt(h^2 + 2ah) +
    a acosh(1 + h/a); and over a wide field of spans, depths and scopes, a scope short of the
    depth among them, every pull is found and spans back to its span."""
    from freesail.physics import anchor as A

    w, h, scope = 38.3, 31.0, 155.0
    ea = 1e15
    for H in (50.0, 500.0, 5000.0):
        a = H / w
        want = scope - math.sqrt(h * h + 2.0 * h * a) + a * math.acosh(1.0 + h / a)
        assert A.span_m(H, w, h, scope, ea)[0] == pytest.approx(want, abs=1e-6)
    # at the lift-off the two forms meet: the touchdown span with s -> L is the lifted with va 0
    ea = 1.5 * 559.3e3 / A.CABLE_STRETCH_FRACTION
    hp = h - w * scope * scope / (2.0 * ea)  # the depth less the hanging part's own stretch
    h_lift = w * (scope * scope - hp * hp) / (2.0 * hp)
    below = A.span_m(h_lift * (1 - 1e-9), w, h, scope, ea)
    above = A.span_m(h_lift * (1 + 1e-9), w, h, scope, ea)
    assert below[0] == pytest.approx(above[0], abs=1e-5)
    assert below[2] == pytest.approx(scope, abs=1e-3) and above[1] == pytest.approx(0.0, abs=1.0)
    for depth in (2.0, 10.0, 31.0, 60.0):
        for scope in (0.8 * depth, 1.5 * depth, 3.0 * depth, 5.0 * depth, 10.0 * depth):
            for frac in (0.01, 0.5, 0.9, 0.99, 1.0, 1.01, 1.05):
                x = frac * scope
                H, va, s = A.catenary(x, w, depth, scope, ea)
                if H > 0.0:
                    assert A.span_m(H, w, depth, scope, ea)[0] == pytest.approx(x, abs=1e-6)


# -- 7-837: an anchor that has bitten is dragging once it has come home past a fathom ----------


def test_an_anchor_bitten_is_dragging_once_it_comes_home_a_fathom_however_slowly():
    """The owner's word of 11 December (Falconer 1780, BITE, HOME, DRAGGING): the coming home
    judged by distance, not time. Paimboeuf's frigate at the take-up came home 113 m in 23
    one-minute snubs and was never "dragging" (trunk 136f292): each snub moved it under the
    minute's run asked before. Here an anchor brought up is moved half a metre a tick for one
    tick in each minute, and held between: dragging on the fourth such (two metres, past the
    fathom), not before; and holding again only after five minutes held."""
    from freesail.physics import anchor as A

    w = _let_go_at("frigate-36")
    w.run(600)
    tackle = ground_tackle(w.ship)
    anchor = tackle.riding_by()
    assert anchor is not None and anchor.brought_up and not anchor.dragging
    anchor.came_home = False
    anchor.drag_s = anchor.hold_s = anchor.drag_m = anchor.moved_m = 0.0
    said = []
    for _snub in range(1, 6):
        anchor.came_home, anchor.moved_m = True, 0.5
        A.judge_cables(w.ship, 1.0)
        said.append(anchor.dragging)
        for _ in range(59):
            A.judge_cables(w.ship, 1.0)
    assert said == [False, False, False, True, True]
    for _ in range(int(A.DRAG_SETTLE_S) - 1):
        A.judge_cables(w.ship, 1.0)
    assert not anchor.dragging
