"""The anchor (spec M5 §18; package 34; decision 30): the ground tackle from the ship's
file by her size, the evolutions as Luce gives them, the cable's physics (the scope, the
holding, the drag, the part), the ship riding to the tide, and the orders and readings
of it. The truth for the anchor in spec M5 §19's manner: she brings up in the depth the
scope allows, rides to the tide, and drags in a gale on short scope."""

from __future__ import annotations

import io
import math
from datetime import datetime
from functools import cache

import pytest

from freesail import units
from freesail.api import readings as R
from freesail.api.session import make_world, ship_factory
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.evolutions.scripts import coming_to_anchor
from freesail.physics import anchor as A
from freesail.ship.parts import AnchorState, ground_tackle
from freesail.world.geo import Position, bearing_and_distance

FRIGATE = "data/ships/frigate-36.yaml"
SCHOONER = "data/ships/topsail-schooner.yaml"
CUTTER = "data/ships/cutter.yaml"
BRIG = "data/ships/brig.yaml"
REGION = "channel-west"
CARRICK_ROAD = {"lat_deg": 50.160, "lon_deg": -5.034}  # fourteen fathoms, good holding
OUTER_ROAD = {"lat_deg": 50.133, "lon_deg": -5.035}  # ten fathoms, good ground, room to drag
THE_BAY = {"lat_deg": 50.120, "lon_deg": -5.030}  # twelve fathoms, two miles of sea to leeward


def road_world(
    ship=FRIGATE, heading=335.0, knots=12.0, from_deg=225.0, speed_kn=0.0, where=None, **kw
):
    sc = Scenario(
        start_time=datetime(1805, 6, 10, 10, 0),
        wind_from_deg=from_deg,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading,
        ship_speed_kn=speed_kn,
        position=where or CARRICK_ROAD,
        region=REGION,
        **kw,
    )
    return make_world(7, ship, sc)


def events(world, kind):
    return [e for e in world.log if e.kind == kind]


# ---------------------------------------------------------------------------
# The tackle from the file
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("path", [FRIGATE, SCHOONER, CUTTER, BRIG])
def test_every_ship_carries_ground_tackle_by_her_size_from_the_generator(path):
    """`tools/gen_ships.py` gives each ship her anchors by her burthen (Luce 1866 ch.
    XIV: the bowers at five hundredweight a hundred tons) and her cables by her beam
    (Steel 1794 vol. II): two bowers at the least, a sheet and a stream over two
    hundred tons, a kedge always."""
    w = road_world(path)
    tackle = ground_tackle(w.ship)
    assert tackle is not None
    kinds = [a.kind for a in tackle.anchors]
    assert kinds.count("bower") == 2 and "kedge" in kinds
    bower = tackle.bowers()[0]
    assert bower.weight_kg > 0 and bower.cable_fathoms >= 120 and bower.cable_kn > 0
    for a in tackle.anchors:
        assert a.state is AnchorState.STOWED and not a.down
    burthen = w.ship.spec.hull.burthen_tons if hasattr(w.ship.spec.hull, "burthen_tons") else None
    if "frigate" in path:
        assert "sheet" in kinds and "stream" in kinds
        assert 2200 < bower.weight_kg < 2600  # some 47 hundredweight for 933 tons
    if "cutter" in path:
        assert "sheet" not in kinds  # under two hundred tons
    assert burthen is None or burthen > 0
    assert w.readings["ground_tackle"]["words"].startswith("The best bower")


def test_the_anchors_are_named_as_the_forecastle_names_them():
    w = road_world()
    tackle = ground_tackle(w.ship)
    assert tackle.by_words("the best bower").id == "best_bower"
    assert tackle.by_words("small bower").id == "small_bower"
    assert tackle.by_words("the sheet anchor").kind == "sheet"
    assert tackle.by_words("stream").kind == "stream"
    assert tackle.by_words("the kedge").kind == "kedge"
    assert tackle.by_words("the second anchor").id == "best_bower"  # none down: the first bower
    assert tackle.by_words("").id == "best_bower"
    assert tackle.by_words("the moon") is None


# ---------------------------------------------------------------------------
# The truth: brings up, rides, drags
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def brought_up():
    """The frigate under plain sail in Carrick Road, brought to an anchor by the one
    order, and left riding through a turn of the tide."""
    w = road_world(speed_kn=3.0)
    w.submit("set plain sail")
    w.run(240)
    e = w.submit("come to an anchor")
    assert e.kind == "order.accepted", e.text
    w.run(40 * 60)
    return w


def test_she_brings_up_in_the_depth_the_scope_allows(brought_up):
    """Luce 1866 ch. XXXIV: the sails in, head to the stronger of wind and tide, the
    anchor let go with the way off her, the cable veered to five times the depth (p. 568),
    the sails furled: brought up, the log says by which anchor, in what depth, with how
    much cable, and how she rides."""
    w = brought_up
    tackle = ground_tackle(w.ship)
    riding = tackle.riding_by()
    assert riding is not None and riding.id == "best_bower"
    let_go = events(w, "ship.anchored")
    up = events(w, "ship.brought_up")
    assert len(let_go) == 1 and len(up) == 1
    assert let_go[0].text.startswith("The best bower let go in ")
    assert up[0].text.startswith("Brought up by the best bower in ")
    assert "fathoms of cable; Riding by the best bower to the" in up[0].text
    # the depth the lead called and the scope the depth wants
    depth_fm = units.m_to_fathoms(riding.depth_m)
    assert 10.0 < depth_fm < 20.0
    wanted = A.scope_wanted_m(let_go[0].data["anchor"]["depth_m"])  # the depth at the let-go
    assert abs(riding.scope_m - wanted) < 2.0 and riding.scope_m <= units.fathoms_to_m(
        riding.cable_fathoms
    )
    assert riding.taut and not riding.dragging
    # every sail in, the helm amidships, her way over the ground gone
    assert not any(s.is_set for s in w.ship.sails.values())
    assert w.at_anchor and w.ship.dyn.speed < 0.6
    # the readings
    assert w.readings.words("anchor").startswith("down, riding by the best bower to the")
    # the helm has no say at anchor, nor a manoeuvre; the book's 'keep her full' is refused
    for text in ("steer N", "bear away a point", "trim sails", "tack ship", "heave to"):
        e = w.submit(text)
        assert e.kind == "order.rejected" and "She is at anchor" in e.text, e.text
    cable = w.readings["cable"]
    assert 0.0 <= float(cable) < 0.5 and "fathoms of the best bower's cable out" in cable.words
    assert "the strain" in w.readings.words("cable")
    assert any(ln.startswith("down, riding") for ln in w.summary_lines())


def test_she_rides_to_the_tide_and_swings_at_the_turn(brought_up):
    """Lever 1808, 'Single Anchor'; Luce 1884 App. K: a ship at single anchor lies to
    the stream, and at the turn of the tide the cable slackens and she swings; the log
    says so, and the readings say which tide she rides to."""
    w = brought_up
    before = w.readings["anchor"]["words"]
    first_flood = w.tide_state.flood
    pos0 = w.position
    heading0 = w.ship.dyn.heading
    swung = None
    for _ in range(9 * 60):
        w.run(60)
        turned = events(w, "ship.swung")
        if turned:
            swung = turned[0]
            break
    assert swung is not None and "The cable slack at the turn; she swings to the" in swung.text
    assert swung.data["flood"] != first_flood
    w.run(2 * 3600)  # she comes round slowly on the young ebb, the wind against it
    after = w.readings["anchor"]["words"]
    assert before != after and ("to the ebb" in after or "to the flood" in after)
    # she swung at the turn: six points and more from where she lay before it (she lies
    # between the wind and the tide, Lever's 'windward tide', and never head to the
    # stream alone in a breeze against it)
    swing = abs(units.wrap_pi(w.ship.dyn.heading - heading0))
    assert swing > units.points_to_rad(6.0), units.rad_to_deg(swing)
    # she has not gone anywhere: within her scope of where she brought up
    assert (
        bearing_and_distance(pos0, w.position)[1] < 2.5 * ground_tackle(w.ship).riding_by().scope_m
    )
    # the account kept still: the master runs no distance at anchor
    acc0 = w.navigation.account_now()
    w.run(3600)
    assert bearing_and_distance(acc0, w.navigation.account_now())[1] < 50.0


def test_she_drags_in_a_gale_on_short_scope_and_a_standing_order_sees_it():
    """Lever 1808 p. 97: with a short scope the cable's pull lifts the anchor; Luce 1866
    ch. XXXIV p. 568: ride by five times the depth. The best bower let go in fourteen
    fathoms with twenty of cable in a gale of forty knots drags; the log says so with
    Luce's answers, and the dialect's `when the anchor is dragging` fires."""
    w = road_world(heading=225.0, knots=40.0, where=OUTER_ROAD)
    w.submit('standing order "dragging": when the anchor is dragging then veer cable')
    w.run(60)
    pos0 = w.position
    e = w.submit("let go the best bower in twenty fathoms")
    assert e.kind == "order.accepted"
    w.run(900)
    dragging = events(w, "anchor.dragging")
    assert dragging and dragging[0].text.startswith("The best bower is dragging: veer more cable")
    assert "let go the small bower, or back her with the stream" in dragging[0].text
    fired = [x for x in w.log if x.actor == "standing order 'dragging'"]
    assert fired, "the standing order on the anchor's reading did not fire"
    anchor = ground_tackle(w.ship).get("best_bower")
    assert anchor.scope_fathoms > 20.0  # the book veered
    assert "dragging" in w.readings["anchor"]["words"] or anchor.scope_fathoms >= 20.0
    # she went to leeward over the ground, anchor and all, more than her scope
    assert bearing_and_distance(pos0, w.position)[1] > units.fathoms_to_m(40.0)
    assert anchor.ground_x is not None and anchor.cable_load_kn >= 0.0


def test_the_cable_parts_when_worn_out_and_the_anchor_is_lost():
    """Spec §7.5's rule on the cable: worn above the rating, parted when worn out, the
    anchor lost and the ship adrift (an urgent line); `the anchor` reads lost."""
    w = road_world(heading=225.0, knots=40.0, where=OUTER_ROAD)
    w.run(60)
    w.submit("let go the best bower in twenty fathoms")
    w.run(120)
    anchor = ground_tackle(w.ship).get("best_bower")
    assert anchor.down
    anchor.cable_condition = 0.5
    anchor.cable_load_kn = anchor.cable_kn * 1.3
    A.judge_cables(w.ship, 60.0)
    assert anchor.state is AnchorState.LOST
    parted = (
        [x for x in w.ship.log_lines() if x.kind == "cable.parted"]
        if hasattr(w.ship, "log_lines")
        else []
    )
    w.run(1)
    parted = events(w, "cable.parted")
    assert parted and parted[0].text.endswith("parted; the anchor is lost, and she is adrift.")
    assert parted[0].severity.value == "urgent"
    assert w.readings["anchor"]["words"] == "lost" or "lost" in w.readings.words("ground_tackle")
    assert not w.at_anchor


# ---------------------------------------------------------------------------
# The evolutions and the orders
# ---------------------------------------------------------------------------


def test_weighing_heaves_short_breaks_out_cats_and_fishes_in_order():
    w = road_world(heading=225.0, knots=10.0, where=THE_BAY)
    w.run(60)
    w.submit("let go the best bower")
    w.run(600)
    anchor = ground_tackle(w.ship).get("best_bower")
    scope0 = anchor.scope_m
    assert anchor.down and scope0 > 3.0 * anchor.depth_m
    e = w.submit("heave short")
    assert e.kind == "order.accepted"
    w.run(2400)
    short = events(w, "cable.hove_short")
    assert short and anchor.scope_m < scope0 and anchor.scope_m <= 1.5 * anchor.depth_m + 1.0
    assert not anchor.heaving
    again = w.submit("heave short")
    assert again.kind == "order.rejected" and "hove short already" in again.text
    e = w.submit("weigh")
    assert e.kind == "order.accepted"
    for _ in range(60):  # under way within the hour; no sail is set, and she drifts after
        w.run(60)
        if events(w, "ship.weighed"):
            break
    kinds = [x.kind for x in w.log if x.kind in ("ship.aweigh", "anchor.catted", "ship.weighed")]
    assert kinds[:1] == ["ship.aweigh"] and kinds[-1] == "ship.weighed"
    assert anchor.state is AnchorState.STOWED and anchor.ground_x is None
    weighed = events(w, "ship.weighed")[0]
    assert weighed.text == "The best bower catted and fished; she is under way."
    assert w.readings["anchor"]["words"] == "at the bows"
    assert w.readings.words("cable") == R.NO_ANCHOR_DOWN_WORDS


def test_veering_and_the_second_anchor_and_backing_with_the_stream():
    w = road_world(heading=225.0, knots=10.0, where=OUTER_ROAD)
    w.run(60)
    w.submit("let go the best bower in thirty fathoms")
    w.run(300)
    tackle = ground_tackle(w.ship)
    best = tackle.get("best_bower")
    assert abs(best.scope_fathoms - 30.0) < 0.5
    w.submit("veer to sixty fathoms")
    w.run(600)
    assert abs(best.scope_fathoms - 60.0) < 0.5 and events(w, "cable.veered")
    w.submit("veer twenty fathoms")
    w.run(600)
    assert abs(best.scope_fathoms - 80.0) < 0.5
    e = w.submit("let go the second anchor")
    assert e.kind == "order.accepted"
    w.run(600)
    assert tackle.get("small_bower").down and len(tackle.down()) == 2
    e = w.submit("back the anchor")
    assert e.kind == "order.accepted"
    w.run(900)
    assert events(w, "anchor.backed")
    assert tackle.get("stream").state is AnchorState.DOWN


def test_the_orders_are_refused_in_words_when_they_cannot_be_done():
    w = road_world(heading=225.0, knots=10.0)
    w.run(60)

    def refused(world, text, words):
        e = world.submit(text)
        assert e.kind == "order.rejected" and words in e.text, e.text

    refused(w, "veer cable", "no anchor is down")
    refused(w, "weigh", "no anchor is down")
    refused(w, "veer to the moon", "Veer how much")
    cutter = road_world(CUTTER, heading=225.0, knots=10.0)
    cutter.run(60)
    # package 37k: refused at the order, with the anchors she has
    refused(cutter, "let go the sheet anchor", "she carries no sheet anchor; her anchors are")
    # no anchoring ground: the small bower's one cable of a hundred and twenty fathoms
    # in sixty of water (the best bower has two bent, and would be let go here)
    deep = make_world(
        7,
        FRIGATE,
        Scenario(
            start_time=datetime(1805, 6, 10, 10, 0),
            wind_from_deg=225.0,
            wind_speed_kn=10.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": 49.3, "lon_deg": -5.5},
            region=REGION,
        ),
    )
    deep.run(60)
    refused(deep, "let go the small bower", "no anchoring ground here")
    # the plane: no chart, no bottom
    plane = make_world(7, FRIGATE, Scenario(wind_speed_kn=10.0, gustiness=0.0, variability=0.0))
    refused(plane, "let go the anchor", "no bottom here")


@pytest.mark.parametrize("path", [SCHOONER, CUTTER, BRIG])
def test_the_small_vessels_let_go_and_weigh_through_the_same_orders(path):
    w = road_world(path, heading=225.0, knots=10.0, where=OUTER_ROAD)
    w.run(60)
    assert w.submit("let go the anchor").kind == "order.accepted"
    w.run(600)
    assert w.at_anchor and events(w, "ship.anchored")
    assert w.submit("weigh").kind == "order.accepted"
    w.run(3600)
    assert not w.at_anchor and events(w, "ship.weighed")


def test_the_readings_and_events_are_in_the_registry_by_kind():
    """Parity (spec M5 §33 item 3): the anchor's readings are rows of the registry with
    kinds the standing dialect reads, and its events named there."""
    for rid, kind in (
        ("anchor", "ground"),
        ("cable", "strain"),
        ("ground_tackle", "ground"),
        ("tide_by_almanac", "position"),
    ):
        assert R.REGISTRY.get(rid).kind == kind
    assert "the anchor" in R.REGISTRY.words() and "the cable" in R.REGISTRY.words()
    for words, kind in (
        ("the anchor let go", "ship.anchored"),
        ("brought up", "ship.brought_up"),
        ("the anchor aweigh", "ship.aweigh"),
        ("the anchor weighed", "ship.weighed"),
        ("the anchor dragging", "anchor.dragging"),
        ("the cable parted", "cable.parted"),
        ("aground", "ship.aground"),
        ("afloat", "ship.afloat"),
        ("the turn of the tide", "ship.swung"),
    ):
        assert R.EVENTS[words].kind == kind
    w = road_world()
    assert w.readings.words("cable") == R.NO_ANCHOR_DOWN_WORDS
    assert w.readings.words("anchor") == "at the bows"
    plane = make_world(7, FRIGATE, Scenario())
    assert (
        plane.readings["anchor"]["state"] == "at the bows"
    )  # the tackle is the ship's, chart or none


# ---------------------------------------------------------------------------
# Package 37d: a dragging anchor is urgent, and the anchor's depth is read where it lies
# (the review of gate 5c's playtests, 5.8 under "Anchoring", and 8.2 item 13)
# ---------------------------------------------------------------------------


def test_a_dragging_anchor_is_an_urgent_line_and_holding_again_a_routine_one():
    from freesail.core.events import Severity

    w = road_world(heading=225.0, knots=40.0, where=OUTER_ROAD)
    w.run(60)
    assert w.submit("let go the best bower in twenty fathoms").kind == "order.accepted"
    w.run(900)
    dragging = events(w, "anchor.dragging")
    assert dragging and all(e.severity is Severity.URGENT for e in dragging)
    assert all(e.severity is Severity.ROUTINE for e in events(w, "anchor.holding"))


def test_an_anchor_let_go_after_a_run_of_sixty_miles_lies_in_the_depth_the_lead_found():
    """Item 13: the anchor's depth was read at a point found by one jump from the
    scenario's origin by the whole voyage's displacement, which drifts from the ship's
    own place with the miles run: "let go in twelve fathoms and a half" and then "Brought
    up ... in six fathoms and a half"; the Harpy "Brought up ... in no water", her
    anchor's point having fallen on the land. After sixty miles made good to Carrick Road
    the anchor lies in the water the ship is in, to the fathom."""
    from freesail.world.geo import Position

    road = Position(CARRICK_ROAD["lat_deg"], CARRICK_ROAD["lon_deg"])
    w = road_world(heading=0.0, knots=6.0, from_deg=180.0)
    # sixty miles of run in her plane, east and north, as a long passage leaves her: the
    # ship's own place carried to the road, her plane's point sixty miles from its start
    east, north = 45 * units.NAUTICAL_MILE, 40 * units.NAUTICAL_MILE
    w.ship.dyn.x, w.ship.dyn.y = east, north
    w._geo_last = (east, north)
    w._position = road
    by_one_jump = w.origin.advanced(east, north)
    assert bearing_and_distance(by_one_jump, road)[1] > 60 * units.NAUTICAL_MILE
    w.run(60)
    at_ship = w.ship.extra["water_depth_m"]
    assert 8.0 < units.m_to_fathoms(at_ship) < 20.0
    assert w.submit("let go the best bower").kind == "order.accepted"
    w.run(120)
    anchor = ground_tackle(w.ship).get("best_bower")
    assert anchor.down and anchor.ground_x is not None
    # where it lies by the world's one frame, and the water over it by the chart there
    lies = w.place_of_plane(anchor.ground_x, anchor.ground_y)
    assert bearing_and_distance(lies, w.position)[1] < 200.0
    over_it = w.chart.depth_at(lies) + w.tide_height_m
    assert anchor.depth_m == pytest.approx(over_it, abs=0.2)
    assert abs(anchor.depth_m - w.ship.extra["water_depth_m"]) < units.fathoms_to_m(1.5)
    # the old arithmetic put it sixty miles off, in another depth altogether
    elsewhere = w.chart.depth_at(w.origin.advanced(anchor.ground_x, anchor.ground_y))
    assert elsewhere is None or abs(elsewhere + w.tide_height_m - anchor.depth_m) > 1.0


# ---------------------------------------------------------------------------
# Package 37k: the ground, amended (the review's G8 and part K)
# ---------------------------------------------------------------------------


def getting_under_way(path=CUTTER, until="ship.aweigh", extra_s=0):
    """A vessel brought up in the outer road, then `get under way`, run until the first
    line of `until`'s kind or with `until` in its words (and `extra_s` more): the world."""
    w = road_world(path, heading=225.0, knots=10.0, where=OUTER_ROAD)
    w.run(60)
    assert w.submit("let go the best bower").kind == "order.accepted"
    w.run(900)
    n0 = len(w.log.all())
    assert w.submit("get under way").kind == "order.accepted"
    hit: list = []
    for _ in range(3600):
        w.run(1)
        hit = [e for e in w.log.all()[n0:] if e.kind == until or until in e.text]
        if hit:
            break
    assert hit, until
    w.run(extra_s)
    return w


# The conditions of game 10's anchor that could not be let go (the review's G8: at 03:53 on
# the 14th "The best bower is aweigh", the owner belayed getting under way, and at 04:09
# `let go the best bower`, `come to an anchor` and `drop anchor` were each refused "the
# best bower is aweigh", `weigh the best bower` "no anchor is down"; the audit's one trial
# belayed before the anchor was aweigh and found her simply at anchor). Pinned here: the
# anchor is left aweigh by a belay of getting under way (or of weighing) given after its
# break-out ("is aweigh", `break_out_s` after the cable is up and down) and before it is
# catted and fished (`cat_and_fish_s` after it is up to the bows): some six minutes in the
# cutter in nine fathoms. Before the break-out the belay leaves her at anchor; after the
# catting the anchor is at the bows. In that window the anchor's state was "aweigh", which
# neither `let go` (at the bows or a-cockbill only) nor `weigh` (down only) would take.
LEFT_AWEIGH = {
    # the moment of the belay: (the line it follows, seconds after, what she is at, where
    # the anchor is left)
    "as the anchor breaks out": (
        "ship.aweigh",
        0,
        "casting",
        "the best bower aweigh and hanging off the ground under the bows, to be let go "
        "again or catted and fished",
    ),
    "up to the bows (game 10)": (
        "up to the bows",
        60,
        "under way",
        "the best bower aweigh and hanging at the bows, to be let go again or catted and fished",
    ),
}


@pytest.mark.parametrize("moment", list(LEFT_AWEIGH))
def test_an_anchor_left_aweigh_by_a_belay_of_getting_under_way_is_let_go_at_once(moment):
    """Item 1: an anchor at the bows can be let go, and the belay says where it left it."""
    until, after, doing, words = LEFT_AWEIGH[moment]
    w = getting_under_way(until=until, extra_s=after)
    anchor = ground_tackle(w.ship).get("best_bower")
    assert anchor.state is AnchorState.AWEIGH  # the conditions: aweigh, not yet catted
    # game 10's own words for the belay, which were refused there as naming no work
    belayed = w.submit("belay get under way")
    assert belayed.kind == "work.belayed", belayed.text
    assert belayed.text == (
        f"Belayed getting under way; the helm and the yards left as they stand, {doing}; {words}."
    )
    assert anchor.state is AnchorState.AWEIGH and not anchor.heaving
    # `weigh` says where the anchor is, where it said only "no anchor is down"
    no = w.submit("weigh the best bower")
    assert no.kind == "order.rejected" and f"no anchor is down: {words}" in no.text
    # and it is let go at once, from where it hangs
    t0 = w.clock.tick
    assert w.submit("let go the best bower").kind == "order.accepted"
    w.run(120)
    anchored = [e for e in events(w, "ship.anchored") if e.tick > t0]
    assert anchored and anchor.down and anchor.ground_x is not None


def test_a_belay_before_the_anchor_is_aweigh_leaves_her_riding_and_the_capstan_let_go():
    """The audit's trial: belayed before the break-out she is simply at anchor; and the
    cable is no longer marked as being hove in, so that her riding and her dragging are
    the physics' again (the capstan's mark held them off for good before)."""
    w = getting_under_way(until="The messenger passed", extra_s=60)
    anchor = ground_tackle(w.ship).get("best_bower")
    assert anchor.down and anchor.heaving
    belayed = w.submit("belay getting under way")
    assert belayed.kind == "work.belayed"
    assert belayed.text.startswith(
        "Belayed getting under way; the helm and the yards left as they stand, heaving short; "
        "the best bower on the bottom with "
    )
    assert belayed.text.endswith(" fathoms of cable out.")
    assert anchor.down and not anchor.heaving and w.at_anchor


def test_a_belay_of_weighing_says_where_it_left_the_anchor_and_it_can_be_let_go():
    w = road_world(heading=225.0, knots=10.0, where=OUTER_ROAD)
    w.run(60)
    w.submit("let go the best bower in twenty fathoms")
    w.run(300)
    assert w.submit("weigh").kind == "order.accepted"
    for _ in range(3600):
        w.run(1)
        if events(w, "ship.aweigh"):
            break
    belayed = w.submit("belay weighing")
    assert belayed.kind == "work.belayed"
    assert belayed.text == (
        "Belayed weighing anchor; the best bower aweigh and hanging off the ground under the "
        "bows, to be let go again or catted and fished."
    )
    assert w.submit("come to an anchor").kind == "order.accepted"


def test_an_anchor_catted_and_not_fished_is_let_go_from_the_cathead():
    """At the cat-head, "ready to be sunk from the bow at a moment's warning" (Falconer
    1780, ANCHOR a cock-bill): an anchor catted and not yet fished is let go."""
    w = road_world(CUTTER, heading=225.0, knots=10.0, where=OUTER_ROAD)
    w.run(60)
    anchor = ground_tackle(w.ship).get("best_bower")
    anchor.state = AnchorState.CATTED
    assert w.submit("let go the best bower").kind == "order.accepted"
    w.run(120)
    assert anchor.down


def test_an_anchor_she_does_not_carry_is_refused_at_the_order_whatever_the_hands_are_at():
    """Item 2: game 10's `let go the sheet anchor` was taken while the cutter was getting
    under way and failed four minutes later; with nothing in hand it was refused at once
    (the audit's narrowing). Refused at the order now, in words that name her anchors."""
    w = getting_under_way(until="The messenger passed")
    assert w.ship.extra["evolutions"].work()  # the hands are at the capstan
    for text in (
        "let go the sheet anchor",
        "come to an anchor with the sheet anchor",
        "weigh the sheet anchor",
        "veer the sheet anchor to thirty fathoms",
        "cat and fish the sheet anchor",
    ):
        e = w.submit(text)
        assert e.kind == "order.rejected", (text, e.text)
        assert e.text.endswith(
            "she carries no sheet anchor; her anchors are the best bower, the small bower and "
            "the kedge"
        ), e.text
    # an anchor she carries waits its turn, as before
    assert w.submit("let go the small bower").kind == "order.accepted"


DEEP_ROAD = {"lat_deg": 49.80, "lon_deg": -5.20}  # forty-six fathoms, south of the Lizard
OFF_THE_ENTRANCE = {"lat_deg": 50.082, "lon_deg": -5.000}  # thirty fathoms


def test_in_the_deep_road_an_anchor_goes_with_a_warning_and_a_short_cable_is_refused():
    """Item 5: game 10's cutter anchored twice in 45 to 48 fathoms with her best bower,
    and the small bower in the same water was refused; neither said why. The rule:
    refused where the anchor's whole cable gives under three times the depth (Luce's old
    rule, the least she rides by; Falconer's ground "too deep"), naming the anchor that
    would reach; past twenty fathoms, deeper than any road of the directions, a warning."""
    from freesail.core.events import Severity

    w = road_world(CUTTER, heading=225.0, knots=10.0, where=DEEP_ROAD)
    w.run(60)
    depth = units.m_to_fathoms(w.ship.extra["water_depth_m"])
    assert 40.0 < depth < 80.0
    no = w.submit("let go the small bower")
    assert no.kind == "order.rejected"
    assert "no anchoring ground here: 46 fathoms" in no.text
    assert no.text.endswith(
        ", and the small bower's a hundred and twenty fathoms of cable give less than three "
        "times the depth, the least she will ride by; the best bower has 240 fathoms"
    ), no.text
    assert w.submit("let go the best bower").kind == "order.accepted"
    w.run(5)
    (deep,) = [e for e in events(w, "anchor.depth_warning") if "deep water" in e.text]
    assert deep.severity is Severity.NOTABLE
    assert deep.text.startswith("46 fathoms")
    assert deep.text.endswith(
        " is deep water to anchor in: the roads lie in seventeen fathoms and less, and here "
        "she rides on a steep cable and will be long heaving it in."
    )
    # in thirty fathoms the small bower reaches, with the warning; in a road, no warning
    w = road_world(CUTTER, heading=225.0, knots=10.0, where=OFF_THE_ENTRANCE)
    w.run(60)
    assert w.submit("let go the small bower").kind == "order.accepted"
    w.run(5)
    assert [e for e in events(w, "anchor.depth_warning") if "deep water" in e.text]
    w = road_world(CUTTER, heading=225.0, knots=10.0, where=OUTER_ROAD)
    w.run(60)
    assert w.submit("let go the small bower").kind == "order.accepted"
    w.run(5)
    assert not [e for e in events(w, "anchor.depth_warning") if "deep water" in e.text]


def test_her_draught_is_a_reading():
    """Item 8: two officers looked for her draught; it was said only in the low-water
    warning as an anchor went."""
    w = road_world(CUTTER)
    feet = round(units.m_to_feet(w.ship.hull.spec.draught_m))
    assert feet > 0
    words = w.readings.words("draught")
    assert words.startswith("she draws ") and " feet of water, " in words
    assert R.REGISTRY.get("draught").kind == "depth"
    assert "her draught" in R.REGISTRY.words() and "what she draws" in R.REGISTRY.words()
    assert w.readings["draught"] == pytest.approx(w.ship.hull.spec.draught_m)


def test_the_cast_before_the_let_go_refuses_water_the_masters_tide_leaves_too_little_of():
    """Package 43b (the trade trial's grounding: she let go in four fathoms and a half on
    the top of the tide and lay aground at low water): the lead's cast at the let-go,
    less the fall the master reckons to low water by his own tide, must leave her a
    fathom under her keel (`UNDER_KEEL_AT_LOW_M`), or the anchor is belayed and she stands
    back for the water where the lead called the ground good (the script's own; the
    trade trial in tests/test_captain_trials.py sails it)."""
    from freesail.evolutions import scripts as S

    w = road_world(SCHOONER)
    fall = w.navigation.tide_height_by_master_m()
    draught = float(w.ship.hull.spec.draught_m)
    short = S.too_little_water(w.ship, draught + fall + 0.5 * S.UNDER_KEEL_AT_LOW_M)
    assert short is not None and short.startswith("the lead gives ")
    assert "at low water, and she draws " in short
    assert S.too_little_water(w.ship, draught + fall + 2.0 * S.UNDER_KEEL_AT_LOW_M) is None
    assert S.UNDER_KEEL_AT_LOW_M == units.FATHOM


def test_a_let_go_in_short_water_is_belayed_and_she_stands_back_and_lets_go_in_good():
    """Package 43b, the trade trial's grounding as it was: she decides for an anchor in
    six fathoms and a half off Carrick Road on the evening ebb of 14 June, and is carried,
    as the trial's schooner was by her way, onto the four and a half fathoms by the
    Castle's shore before the let-go. The cast at the let-go belays the anchor, she
    stands back for the water she decided in, and lets go where the lead gives enough."""
    import math

    from freesail.world.geo import Position

    sc = Scenario(
        start_time=datetime(1805, 6, 14, 19, 18, 0),
        wind_from_deg=259.0,
        wind_speed_kn=13.5,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=340.0,
        ship_speed_kn=4.0,
        position={"lat_deg": 50.1425, "lon_deg": -5.0395},
        region=REGION,
        ports=["falmouth"],
        epitome="moore",
        people=[{"role": "master", "skill": 0.8}],
        nation="britain",
    )
    w = make_world(7, SCHOONER, sc)
    w.submit("set the foresail")
    w.submit("set the mainsail")
    assert w.submit("come to an anchor").kind == "order.accepted"
    w.run(170)
    shoal = Position(50.14839, -5.04231)  # where the trial's bower went down in 4 1/2
    brg, dist = bearing_and_distance(w.position, shoal)
    w.ship.dyn.x += dist * math.sin(math.radians(brg))
    w.ship.dyn.y += dist * math.cos(math.radians(brg))
    w.run(1200)
    steps = [e.text for e in events(w, "evolution.step")]
    belay = [t for t in steps if t.startswith("Belay the anchor: the lead gives four fathoms")]
    assert belay and "stand back for six fathoms and a half" in belay[0]
    (anchored,) = events(w, "ship.anchored")
    assert anchored.tick > w.log[0].tick + 600
    from freesail.evolutions import scripts as S

    assert S.too_little_water(w.ship, float(w.ship.extra["water_depth_m"])) is None
    assert w.at_anchor and not events(w, "ship.aground")


def _off_the_castle(path: str, wind_from: float):
    """A ship standing in off Carrick Road on the evening ebb of 14 June, the lead and the
    master's tide to judge by, and a function that puts her at a place as her way might."""
    place = {"lat_deg": 50.14839, "lon_deg": -5.04231}
    sc = Scenario(
        start_time=datetime(1805, 6, 14, 19, 18, 0),
        wind_from_deg=wind_from,
        wind_speed_kn=13.5,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=340.0,
        ship_speed_kn=4.0,
        position=place,
        region=REGION,
        ports=["falmouth"],
        epitome="moore",
        people=[{"role": "master", "skill": 0.8}],
        nation="britain",
    )
    w = make_world(7, path, sc)

    def put(where: Position) -> None:
        brg, dist = bearing_and_distance(w.position, where)
        w.ship.dyn.x += dist * math.sin(math.radians(brg))
        w.ship.dyn.y += dist * math.cos(math.radians(brg))

    return w, put


def test_standing_back_for_better_water_her_yards_are_braced_to_the_wind_she_comes_to():
    """Carried fault 674. The schooner comes in close-hauled on the larboard tack, the wind WNW,
    is short of water at the let-go and stands back to the southward, which brings the wind on
    her other side. Her yards are braced round as she falls off, and six minutes after she
    stands ahead for the water she decided in. Before, they stood sharp up for the tack she
    came in on: her topsail lay aback and she went astern at more than a knot with the wind on
    her quarter (so three ships drove ashore in the bar of Lisbon)."""
    w, put = _off_the_castle(SCHOONER, wind_from=300.0)
    good, shoal = Position(50.1425, -5.0395), Position(50.14839, -5.04231)
    w.submit("set plain sail")
    w.run(600)
    w.submit("trim sails")
    w.run(240)
    put(good)
    w.run(1)
    assert w.submit("come to an anchor").kind == "order.accepted"
    w.run(170)
    topsail_yard = w.ship.spars["fore.topsail.yard"]
    came_in = topsail_yard.brace_angle
    put(shoal)
    for _ in range(60):
        w.run(10)
        if any("stand back for" in e.text for e in events(w, "evolution.step")):
            break
    else:
        pytest.fail("she did not stand back")
    w.run(360)
    assert topsail_yard.brace_angle * came_in < 0.0, "braced for the other tack"
    assert w.ship.dyn.u > units.knots_to_ms(0.5), "standing ahead"
    assert not events(w, "ship.aground")


@pytest.mark.parametrize("path", [SCHOONER, BRIG, FRIGATE, CUTTER, "data/ships/tartane.yaml"])
def test_an_anchoring_given_up_for_too_little_water_leaves_her_the_sail_to_be_worked_off(path):
    """Carried fault 670. Under the Castle's shore at the mouth of Falmouth, on the evening ebb
    of 14 June, the master will not let go in three fathoms, and there is no better sounding to
    stand back to. What was taken in as she rounded to is set again, and ten minutes after the
    course is given her she is on it with way on her. Before, her topsails and head sails hung
    in the gear: she lay head to wind under her after sail and drove astern (seven of eight
    ships lost in the bar of Lisbon were lost so). The tartane has her sails again too, but
    does not pay off in ten minutes, with them or without."""
    w, put = _off_the_castle(path, wind_from=259.0)
    shoal = Position(50.14839, -5.04231)
    w.submit("set plain sail")
    w.run(600)
    put(shoal)
    w.run(1)
    assert w.submit("come to an anchor").kind == "order.accepted"
    w.run(140)
    before = {sl.id for sl in w.ship.sails.values() if sl.is_set}
    w.run(30)
    put(shoal)
    for _ in range(60):
        w.run(10)
        if events(w, "evolution.failed"):
            break
    (refused,) = events(w, "evolution.failed")
    assert refused.text.endswith("too little water to let go in.")
    assert not events(w, "ship.anchored")
    assert {sl.id for sl in w.ship.sails.values() if sl.is_set} == before
    belayed = events(w, "evolution.step")[-1].text
    assert belayed.startswith("Belay the anchor; ") and belayed.endswith(" again.")
    if "tartane" in path:
        return
    w.submit("steer south-east")
    w.run(600)
    off = abs(units.wrap_pi(w.ship.dyn.heading - math.radians(135.0)))
    assert off < math.radians(10.0) and w.ship.dyn.speed > units.knots_to_ms(2.0)
    assert not events(w, "ship.aground")


# ---------------------------------------------------------------------------
# Truth 7-1023: what a dragging ship is told to do is done, and done at once (carried fault 185)
# ---------------------------------------------------------------------------


def _comes_to_in_groix_road(name: str, wind_kn: float, gusts: float = 0.0):
    """Groix road, full and by under plain sail, `come to an anchor` ordered: the World and the
    number of its lines before that order. The wind steady, or in gusts (0.3 is a scenario's
    own)."""
    from tests import test_ports

    scenario = Scenario(
        start_time=test_ports.START,
        wind_from_deg=225.0,
        wind_speed_kn=wind_kn,
        gustiness=gusts,
        variability=gusts,
        ship_heading_deg=292.5,
        ship_speed_kn=4.0,
        position=test_ports.GROIX_ROAD,
        chart="atlantic-east",
    )
    w = make_world(7, f"data/ships/{name}.yaml", scenario)
    for o in ("call all hands", "set plain sail"):
        w.submit(o)
    w.run(660)
    for o in ("full and by", "trim sails"):
        w.submit(o)
    w.run(420)
    n0 = len(w.log.all())
    assert w.submit("come to an anchor").kind != "order.rejected"
    return w, n0


def _told_she_drags(name: str, wind_kn: float = 30.0):
    """In 30 knots there, at the second she is told that her anchor drags: the World, and where
    the best bower was let go."""
    w, n0 = _comes_to_in_groix_road(name, wind_kn)
    bower = ground_tackle(w.ship).by_words("best bower")
    let_go = None
    for _ in range(1200):
        w.tick()
        if let_go is None and bower.down:
            let_go = (bower.ground_x, bower.ground_y)
        if any(e.kind == "anchor.dragging" for e in w.log.all()[n0:]):
            return w, let_go
    pytest.fail(f"the {name} was not told that she drags")


@cache
def _dragging(name: str) -> tuple[bytes, tuple[float, float]]:
    """`_told_she_drags`, kept as a checkpoint, for each order to begin from."""
    w, let_go = _told_she_drags(name)
    return replay.checkpoint_bytes(w), let_go


def _given_then(name: str, order: str | None, seconds: int):
    """`order` given at that second. The World `seconds` after, what the best bower has come home
    by then (metres from where it was let go), the tick of the order, and the lines since."""
    settled, let_go = _dragging(name)
    w = replay._Unpickler(io.BytesIO(settled)).load()
    replay._rebind(w)
    given, n0 = w.clock.tick, len(w.log.all())
    if order is not None:
        assert w.submit(order).kind == "order.accepted"
    w.run(seconds)
    bower = ground_tackle(w.ship).by_words("best bower")
    home = math.dist(let_go, (bower.ground_x, bower.ground_y))
    return w, home, given, w.log.all()[n0:]


# each order the game names to a ship that drags, the kind of the line it begins with, and that it
# is done with
TOLD_TO_DO = {
    "veer cable": ("evolution.started", "cable.veered"),
    "let go the small bower": ("evolution.started", "ship.anchored"),
    "back the anchor": ("evolution.started", "anchor.backed"),
}


@pytest.mark.parametrize("order", list(TOLD_TO_DO))
@pytest.mark.parametrize("name", ["frigate-36", "xebec"])
def test_what_a_dragging_ship_is_told_to_do_is_begun_at_once(name, order):
    """Carried fault 185, the fast guard of truth 7-1023: she comes to an anchor in 30 knots and is
    told "The best bower is dragging: veer more cable; let go the small bower, or back her with the
    stream." Each of the three, given then, is begun within two seconds and is done inside six
    minutes, she coming to her anchor all the while, whose own work goes on. Before, each was told
    "will follow 'come to anchor', which the hands are still at", and was dropped as it ended."""
    w, _, given, lines = _given_then(name, order, 400)
    begins, done = TOLD_TO_DO[order]
    begun = [e.tick - given for e in lines if e.kind == begins]
    assert begun and begun[0] <= 2, [e.text for e in lines]
    assert not [e.text for e in lines if "will follow" in e.text]
    finished = [e.tick - given for e in lines if e.kind == done]
    assert finished and finished[0] <= 370, [e.text for e in lines]
    assert [i for i in w.ship.extra["evolutions"].instances if i.evo.id == "come_to_anchor"]


@pytest.mark.parametrize("order", ["weigh", "heave in", "heave short", "lay out the kedge"])
def test_no_other_anchor_work_goes_before_a_dragging_ship_has_come_to(order):
    """Carried fault 185's edge (nudge 313): of the anchor's work, only what the game names to a
    ship that drags is done beside her coming to an anchor. Any other, given at that second, waits
    its turn behind it and says so, as before, and the hands at the anchor are left at it."""
    w, _, _, lines = _given_then("xebec", order, 60)
    waits = [e.text for e in lines if e.kind == "evolution.waiting"]
    behind = ("will follow 'come to anchor'", "waits for the anchor: she is coming to an anchor")
    assert len(waits) == 1 and any(b in waits[0] for b in behind), [e.text for e in lines]
    assert not [e.text for e in lines if e.kind == "evolution.started"]
    work = {i.evo.id: i for i in w.ship.extra["evolutions"].instances}
    assert len(work) == 2 and [i.waiting for i in work.values()].count(True) == 1
    at_it = [s for s in w.ship.extra["crew"].sailors if s.at == work["come_to_anchor"].inst_id]
    assert len(at_it) == work["come_to_anchor"].assignment.got > 100


def _belayed(lines) -> list[str]:
    return [e.text for e in lines if e.kind == "work.belayed"]


@pytest.mark.parametrize("name", ["frigate-36", "topsail-schooner", "xebec"])
def test_a_dragging_ship_that_gets_under_way_lets_no_anchor_go_after(name):
    """The lead's nudge 322, its must: come to in 30 knots and dragging still, she is ordered to get
    under way, and a minute later to let go the small bower, as she was told to while she lay
    there. It waits its turn, is belayed in words as she makes sail, and she gets under way and
    stays so. For one commit (209134a6) it was kept through getting under way, and the anchor was
    let go in the second she was under way, with three to five sails set."""
    settled, _ = _dragging(name)
    w = replay._Unpickler(io.BytesIO(settled)).load()
    replay._rebind(w)
    hands = w.ship.extra["evolutions"]
    while hands.instances:
        w.tick()
    assert any(a.dragging for a in ground_tackle(w.ship).down())
    n0 = len(w.log.all())
    assert w.submit("get under way").kind == "order.accepted"
    w.run(60)
    assert w.submit("let go the small bower").kind == "order.accepted"
    while [i for i in hands.instances if i.evo.id == "get_under_way"]:
        w.tick()
    w.run(300)
    lines = w.log.all()[n0:]
    assert _belayed(lines) == ["Belayed letting go the anchor: she is getting under way."]
    assert [e for e in lines if e.kind == "ship.under_way"]
    assert not [e.text for e in lines if e.kind == "ship.anchored"]
    assert not ground_tackle(w.ship).down() and any(sl.is_set for sl in w.ship.sails.values())


@pytest.mark.parametrize("name", ["frigate-36", "lugger", "xebec"])
def test_a_ship_that_does_not_drag_is_not_kept_the_orders_of_one_that_does(name):
    """Nudge 322: in 12 knots she does not drag, and the three orders are belayed in words, as all
    work that waits is: `let go the anchor`, given early, as she rounds to; the three, given while
    her cable runs out, as she has come to; and the three again, given a minute after `get under
    way`, as she makes sail. Kept to the end (209134a6), the first failed there, the best bower
    "down already", and the last let the small bower go with her sails set. The lugger, who makes
    sail by a road of her own, has no stream anchor to back with."""
    w, n0 = _comes_to_in_groix_road(name, 12.0)
    hands, tackle = w.ship.extra["evolutions"], ground_tackle(w.ship)
    orders, three = (
        list(TOLD_TO_DO),
        "veering the cable, letting go the anchor and backing the anchor",
    )
    if name == "lugger":
        orders, three = orders[:2], "veering the cable and letting go the anchor"
    assert w.submit("let go the anchor").kind == "order.accepted"
    while not tackle.down():
        w.tick()
    assert _belayed(w.log.all()[n0:]) == [
        "Belayed letting go the anchor: she is coming to her anchor."
    ]
    w.run(30)
    for order in orders:
        assert w.submit(order).kind == "order.accepted"
    while hands.instances:
        w.tick()
    assert _belayed(w.log.all()[n0:])[1:] == [f"Belayed {three}: she has come to her anchor."]
    n1 = len(w.log.all())
    assert w.submit("get under way").kind == "order.accepted"
    w.run(60)
    for order in orders:
        assert w.submit(order).kind == "order.accepted"
    while [i for i in hands.instances if i.evo.id == "get_under_way"]:
        w.tick()
    w.run(300)
    lines = w.log.all()
    assert _belayed(lines[n1:]) == [f"Belayed {three}: she is getting under way."]
    assert not [e for e in lines[n0:] if e.kind in ("anchor.dragging", "evolution.failed")]
    assert len([e for e in lines[n0:] if e.kind == "ship.anchored"]) == 1
    assert not tackle.down()


def test_the_second_of_two_such_orders_is_kept_as_she_has_come_to_while_she_drags():
    """Carried fault 185's other half: half a minute before her coming to an anchor ends she is told
    to veer to 150 fathoms and to let go the small bower. The second waits behind the first, and she
    drags still: it is kept, and done when the cable is veered."""
    settled, _ = _dragging("xebec")
    ends = None
    for given in (False, True):
        w = replay._Unpickler(io.BytesIO(settled)).load()
        replay._rebind(w)
        hands, n0 = w.ship.extra["evolutions"], len(w.log.all())
        if given:
            w.run(ends - w.clock.tick - 30)
            for order in ("veer to 150 fathoms", "let go the small bower"):
                assert w.submit(order).kind == "order.accepted"
        while [i for i in hands.instances if i.evo.id == "come_to_anchor"]:
            w.tick()
        ends = w.clock.tick
    assert any(a.dragging for a in ground_tackle(w.ship).down())
    assert [(i.evo.id, i.waiting) for i in hands.instances] == [
        ("veer_cable", False),
        ("let_go_anchor", True),
    ]
    w.run(300)
    lines = w.log.all()[n0:]
    assert not _belayed(lines)
    assert [e.kind for e in lines if e.kind in ("cable.veered", "ship.anchored")] == [
        "cable.veered",
        "ship.anchored",
    ]


def test_an_order_she_was_told_to_give_is_begun_at_once_until_she_is_told_that_it_holds_again():
    """The lead's nudge 335: she drags until "holds again" is said, a quarter of an hour after the
    anchor last came home, and not until the physics' own mark goes down, at five minutes. The
    frigate in 26 knots of gusty wind is told that she drags, and has then held five minutes, her
    coming to an anchor still in hand: `veer cable`, as she was told, is begun at once (measured, in
    a second). By the physics' mark it waited behind her coming to an anchor nine minutes, and was
    then belayed."""
    w, n0 = _comes_to_in_groix_road("frigate-36", 26.0, gusts=0.3)
    bower = ground_tackle(w.ship).by_words("best bower")
    for _ in range(1200):
        w.tick()
        kinds = {e.kind for e in w.log.all()[n0:]}
        if "anchor.dragging" in kinds and not bower.dragging:
            break
    assert bower.hold_s == A.DRAG_SETTLE_S and "anchor.holding" not in kinds, (bower.hold_s, kinds)
    assert coming_to_anchor(w.ship)
    n1 = len(w.log.all())
    assert w.submit("veer cable").kind == "order.accepted"
    w.run(150)
    assert [e for e in w.log.all()[n1:] if e.kind == "cable.veered"]


@pytest.mark.parametrize("order", list(TOLD_TO_DO))
@pytest.mark.parametrize("name", ["frigate-36", "xebec"])
def test_a_save_with_such_an_order_in_hand_loads_and_finishes_the_same(name, order, tmp_path):
    """Carried fault 185 (nudge 309): saved twenty seconds after the order, the order in hand beside
    the coming to an anchor, she is loaded from the checkpoint and by the replay; each has both
    pieces of work in hand, with their hands, and comes to the same log as the game never saved,
    past the end of both."""

    def in_hand(world):
        crew = world.ship.extra["crew"]
        return sorted(
            (i.evo.id, i.waiting, i.script.phase, sum(s.at == i.inst_id for s in crew.sailors))
            for i in world.ship.extra["evolutions"].instances
        )

    w, _ = _told_she_drags(name)
    assert w.submit(order).kind == "order.accepted"
    w.run(20)
    path = tmp_path / "dragging.json"
    replay.save_to_file(w, path)
    before = in_hand(w)
    assert len(before) == 2 and not any(waiting or not n for _, waiting, _, n in before), before
    loaded, how = replay.load(path, ship_factory)
    assert how == "checkpoint"
    replayed = replay.replay(replay.load_file(path), ship_factory)
    for world in (w, loaded, replayed):
        assert in_hand(world) == before
        world.run(1500)
        assert not world.ship.extra["evolutions"].instances
    assert loaded.log.digest() == w.log.digest() and replayed.log.digest() == w.log.digest()


@pytest.mark.parametrize("name", ["frigate-36", "xebec"])
def test_truth_7_1023_a_dragging_ship_is_helped_by_what_she_is_told_to_do(name):
    """Truth 7-1023 (carried fault 185, the lead's nudges 309 and 313): each order the game names to
    a ship that drags, given when she is told, brings her home less than left alone. Held for a
    frigate and a lateen ship, coming to an anchor in Groix road in 30 knots, an hour and three
    quarters on: by a quarter at least with `veer cable` or `back the anchor`; by half with `let go
    the small bower`, which serves these two best (not every ship: the merchant xebec is served
    better by veering). Whatever was done, every sail is furled and nothing was belayed. Measured,
    alone, veered, backed, the second anchor: the frigate 1,665, 958, 1,084 and 327 m; the King's
    xebec 595, 215, 288 and 185. Before, the first figure whatever was ordered."""
    home = {}
    for order in (None, *TOLD_TO_DO):
        w, home[order], _, lines = _given_then(name, order, 6300)
        assert not [e.text for e in lines if e.kind == "work.belayed"], order
        left = {k: sl.state.name for k, sl in w.ship.sails.items()}
        assert set(left.values()) <= {"FURLED", "UNBENT"}, (order, left)
        assert w.at_anchor
    alone = home[None]
    assert home["veer cable"] <= 0.75 * alone and home["back the anchor"] <= 0.75 * alone, home
    assert home["let go the small bower"] <= min(0.5 * alone, home["veer cable"]), home


def test_cable_veered_while_her_coming_to_runs_it_out_is_reckoned_from_what_she_is_given():
    """Carried fault 196 (nudge 322): the frigate in 40 knots is told that she drags with sixty-six
    fathoms out of the eighty-seven her coming to an anchor is veering to. Told to veer cable then,
    she has a third more than the eighty-seven, as she has if she is told when they are out; before,
    a third more than the sixty-six, and so one fathom more than she was getting. A number of
    fathoms is so many more, reckoned the same; and a number to veer to is that number."""
    settled = replay.checkpoint_bytes(_told_she_drags("frigate-36", 40.0)[0])
    for order, fathoms in (
        ("veer cable", 116),
        ("veer 20 fathoms", 107),
        ("veer to 100 fathoms", 100),
    ):
        w = replay._Unpickler(io.BytesIO(settled)).load()
        replay._rebind(w)
        hands, bower = w.ship.extra["evolutions"], ground_tackle(w.ship).by_words("best bower")
        (work,) = [i for i in hands.instances if i.evo.id == "come_to_anchor"]
        assert work.script.phase == "veer" and bower.scope_fathoms < 70.0
        assert units.m_to_fathoms(work.script.target) == pytest.approx(87.0, abs=0.5)
        n0 = len(w.log.all())
        assert w.submit(order).kind == "order.accepted", order
        w.run(150)
        assert [e for e in w.log.all()[n0:] if e.kind == "cable.veered"], order
        assert bower.scope_fathoms == pytest.approx(fathoms, abs=1.0), order
