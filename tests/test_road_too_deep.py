"""Carried fault 374: a captain who stops short of his port where his cable cannot reach.

At three places he stops before he is in: at the outer road for the tide, as far in as the
wind serves, and where the wind has failed him in pilot water. OLD: he ordered the anchor at
each without asking whether there was ground within his cable, was refused, and ordered it
again the next minute, his state "at anchor" all the while she sailed. At the anchorage itself
he ordered it once, was refused, and gave no order more. NEW: he asks first what the forecastle
would say of the water where he is, at any port and at all four. Refused, he stands on for the
place itself, and anchors over the first ground that serves; come up with it and still without
ground, he lies to and looks again every glass. With the shore close ahead of her, over the
deep or come on ground from it, he lies to first, to take her way off. His state is "at
anchor" when the anchor holds her.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from types import SimpleNamespace

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.evolutions import scripts
from freesail.world import crews
from freesail.world.captains import (
    AT_THE_ROAD_NM,
    LIES_TO_GLASS_S,
    Leg,
    Perception,
    Planner,
)
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.regimes import BerthFigures
from tests.test_brains import put

FRIGATE = "data/ships/frigate-36.yaml"
SCHOONER = "data/ships/topsail-schooner.yaml"


def _in_the_strait(port: str, ship: str, lat: float, lon: float, **kw):
    """By night, twelve knots of wind and steady: the roads of Tarifa and Gibraltar, with over
    eighty fathoms round them, as deep as the best bower can be used in."""
    scene = {
        "start_time": datetime(1805, 6, 12, 21, 0),
        "wind_from_deg": 270.0,
        "wind_speed_kn": 12.0,
        "gustiness": 0.0,
        "variability": 0.0,
        "position": {"lat_deg": lat, "lon_deg": lon},
        "region": "strait",
        "ports": [port],
    }
    return make_world(7, ship, Scenario(**{**scene, **kw}))


def _bound_in(port: str, lat: float, lon: float, head: float, **kw):
    w = _in_the_strait(port, SCHOONER, lat, lon, ship_heading_deg=head, **kw)
    w.submit("set plain sail")
    w.run(60)
    w.captain.set_intent(f"bound for {w.dealings.ports[port].name}")
    return w


def _minutes(w, count: int, till=None):
    """What he said of himself at each minute, what she was about, whether an anchor held her,
    and why she could not have anchored there."""
    out = []
    for _ in range(count):
        w.run(60)
        doing = str(w.readings.value("manoeuvre_in_hand"))
        no = None if w.at_anchor else scripts.no_anchoring_here(w.ship)
        out.append((w.clock.tick, w.captain.state, doing, bool(w.at_anchor), no))
        if till is not None and till(w):
            break
    return out


def _orders(log, words: str, kind: str = "order.accepted"):
    return [e for e in log if e.kind == kind and (e.data or {}).get("order") == words]


def _off_the_road(w, port: str) -> float:
    road = w.dealings.ports[port].outer_road.position
    return bearing_and_distance(w.position, road)[1] / 1852.0


def _never_falsely_at_anchor(minutes) -> bool:
    return not [m for m in minutes if m[1] in ("at anchor", "in port") and not m[3]]


def test_fault_374_he_stands_on_over_deep_water_to_the_road_and_anchors_there():
    """Tarifa, whose road has sixty-seven fathoms, within the best bower's cable, and a hundred
    and more a mile and a half off, where he counts the road as reached. OLD: he ordered his
    anchor there every other minute, and was refused."""
    w = _bound_in("tarifa", 35.985, -5.68, 90.0, start_time=datetime(1805, 6, 12, 21, 30))
    minutes = _minutes(w, 150, lambda w: w.at_anchor)
    assert w.at_anchor and not w.ship.extra.get("aground")
    assert not _orders(w.log, "come to an anchor", "order.rejected")
    assert len(_orders(w.log, "come to an anchor")) == 1
    assert not _orders(w.log, "heave to"), "no need to lie to: he comes to ground first"
    assert _off_the_road(w, "tarifa") < 0.5
    assert _never_falsely_at_anchor(minutes)


def test_fault_374_come_up_with_a_road_that_has_no_ground_he_lies_to_and_looks_again():
    """The mouth of Gibraltar Bay, a hundred and fifty-one fathoms: come to it over the deep
    water he lies to there, is told once why, and keeps the road under his lee till ground
    serves."""
    w = _bound_in("gibraltar", 36.090, -5.395, 45.0, wind_from_deg=250.0)
    first = _minutes(w, 60, lambda w: str(w.readings.value("manoeuvre_in_hand")) == "hove to")
    hove = _orders(w.log, "heave to")
    assert len(hove) == 1 and "no anchoring ground here" in hove[0].text, "told once, and why"
    assert first[-1][4] and _off_the_road(w, "gibraltar") <= AT_THE_ROAD_NM
    b = w.captain._business
    assert 0 < b["lies_to_till"] - w.clock.tick <= LIES_TO_GLASS_S
    # the glass out, and she is at the road yet: he lies to for another
    b["lies_to_till"] = w.clock.tick
    w.run(60)
    glass = b["lies_to_till"]
    assert glass > w.clock.tick and not _orders(w.log, "fill away")
    glasses = []
    then = _minutes(
        w,
        120,
        lambda w: glasses.append(w.captain._business.get("lies_to_till")) or w.at_anchor,
    )
    assert w.at_anchor and not w.ship.extra.get("aground")
    assert not _orders(w.log, "come to an anchor", "order.rejected")
    assert not _orders(w.log, "heave to", "order.rejected")
    assert len(_orders(w.log, "heave to")) == 1 and not _orders(w.log, "fill away")
    let = _orders(w.log, "come to an anchor")
    assert len(let) == 1, "from where she lies"
    lay = [(m, till) for m, till in zip(then, glasses, strict=True) if m[0] < let[0].tick]
    assert all(m[4] for m, _ in lay), "as soon as ground serves, not a minute of it let go by"
    assert let[0].tick < lay[-1][1], "and not at the end of the glass"
    assert _never_falsely_at_anchor(first + then)


def test_fault_374_the_wind_foul_beyond_the_road_he_stands_off_and_on_at_it():
    """By day, the wind out of Gibraltar Bay: the way in from the road is foul. OLD: he ordered
    his anchor every other minute as she sailed across the deep. NEW: he lies to, and each glass
    stands back for the road, till she is over ground that serves."""
    w = _bound_in(
        "gibraltar",
        36.100,
        -5.42,
        80.0,
        wind_from_deg=335.0,
        start_time=datetime(1805, 6, 12, 8, 0),
    )
    minutes = _minutes(w, 240, lambda w: w.at_anchor)
    assert w.at_anchor and not w.ship.extra.get("aground")
    hove = _orders(w.log, "heave to")
    assert len(hove) >= 2 and all("the wind does not serve" in e.text for e in hove)
    assert not _orders(w.log, "come to an anchor", "order.rejected")
    assert _off_the_road(w, "gibraltar") < 1.0
    assert _never_falsely_at_anchor(minutes)


def test_fault_374_an_anchoring_that_comes_to_nothing_is_ordered_again():
    """Over ground that serves, his order given and the work put off: he looks again, and does
    not wait for an anchor that nobody is letting go."""
    w = _bound_in("ceuta", 35.9285, -5.3440, 120.0)
    _minutes(w, 30, lambda w: w.captain._waiting_at_road)
    assert w.captain._waiting_at_road
    runner = w.ship.extra["evolutions"]
    runner.belay(w.ship, [i for i in runner.instances if i.evo.id == "come_to_anchor"])
    _minutes(w, 3)
    assert len(_orders(w.log, "come to an anchor")) == 2


def test_fault_374_a_prize_is_not_brought_to_lie_in_a_road_without_ground():
    """A prize goes no farther than the road, with her few hands (carried fault 221); but the
    mouth of Gibraltar Bay is no road to lie in, and she is taken on to the anchorage."""
    w = _in_the_strait("gibraltar", SCHOONER, 36.05, -5.42)
    port = w.dealings.ports["gibraltar"]
    road = Leg("the road", port.outer_road.position, "road", 1.5, "gibraltar")
    berth = Leg("the anchorage", port.anchorage.position, "anchorage", 0.5, "gibraltar")
    planner = Planner(w)
    figures = w.captain._berth_figures()
    assert planner.no_farther_than_the_road([road, berth], figures) == [road, berth]
    long = BerthFigures(figures.draught_m, figures.length_m, 4.0 * figures.cable_m)
    for known in (long, None):  # a cable that would reach; her cable not known
        short = planner.no_farther_than_the_road([road, berth], known)
        assert [x.kind for x in short] == ["road"]


def test_fault_374_put_to_sleep_as_she_stands_on_she_is_not_laid_at_an_anchor_there():
    """OLD: her far body was laid at anchor where she was, in over a hundred fathoms."""
    w = _in_the_strait("tarifa", FRIGATE, 35.96, -5.66, nation="britain")
    w.submit("set plain sail")
    w.submit("heave to")
    trader = put(
        w,
        "topsail schooner",
        "britain",
        "35 59.1 N 5 40.8 W",
        "bound for Tarifa",
        "bound for Tarifa",
        name="Trader",
    )
    over_the_deep = 0
    for _ in range(120):
        w.run(60)
        hull = trader.crew
        if hull is None or hull.shape != "full":
            continue
        # by her account the road is reached, and she is over the deep of it
        if _off_the_road(hull, "tarifa") < 1.4 and scripts.no_anchoring_here(hull.ship):
            over_the_deep += 1
            # (OLD: "at anchor" by his state at every other minute of it)
            if hull.captain.state == "at anchor" or over_the_deep == 6:
                break
    assert over_the_deep and not hull.at_anchor
    crews.demote(w, trader)
    assert trader.brain.state != "at anchor"
    assert trader.plan[0][0] != "anchor" and trader.sail_state != "at anchor"


def test_fault_374_anchored_short_and_out_of_the_ports_reach_he_waits_for_the_flood():
    """Three miles off the road of Bertheaume, too far to be in the port of Brest: his state
    is "at anchor" from the minute it holds her, his book for the wait is read then, and at
    the turn to the flood by day he weighs and goes on."""
    w = make_world(
        7,
        SCHOONER,
        Scenario(
            start_time=datetime(1805, 6, 12, 5, 0),
            weather=[{"at": "1805-06-12T05:00:00", "from_deg": 270.0, "knots": 12.0}],
            systems=[
                {
                    "name": "the high",
                    "kind": "high",
                    "radius_km": 1500,
                    "track": [
                        {"at": "1805-06-12T00:00:00", "x_km": 600, "y_km": -600, "hpa": 1026}
                    ],
                }
            ],
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": 48.31, "lon_deg": -4.75},
            region="channel-west",
            ports=["brest"],
            ship_heading_deg=80.0,
        ),
    )
    w.submit("set plain sail")
    w.run(60)
    captain = w.captain
    captain.set_intent("bound for Brest")
    w.run(240)
    captain._lie_short("the wind does not serve to enter Brest", Perception.read(w))
    minutes = []
    while w.clock.tick < 8 * 3600 and not (
        minutes and captain.state != minutes[-1][0] == "at anchor"
    ):
        minutes.append((captain.state, bool(w.at_anchor)))
        w.run(60)
    said = [held for state, held in minutes if state == "at anchor"]
    assert len(said) > 300 and all(said), "at anchor while it holds her, and hours of it"
    assert [e for e in w.log if "the tide to go in" in e.text and e.kind == "order.accepted"]
    assert captain.state == "on passage" and not w.at_anchor


def _off_la_palma(hour: int, minute: int, wind: float, bearing: float, miles: float):
    """Bound for Santa Cruz de la Palma: a road ninety metres from the shore, with a hundred
    fathoms and more half a mile off it."""
    road = Position(28.6820, -17.7610)
    at = destination(road, bearing, miles * units.NAUTICAL_MILE)
    w = _in_the_strait(
        "santa-cruz-de-la-palma",
        SCHOONER,
        at.lat_deg,
        at.lon_deg,
        region="canaries",
        start_time=datetime(1805, 6, 12, hour, minute),
        wind_from_deg=wind,
        ship_heading_deg=(bearing + 180.0) % 360.0,
    )
    w.submit("set plain sail")
    w.run(60)
    w.captain.set_intent("bound for Santa Cruz de la Palma")
    return w


@pytest.mark.parametrize(
    ("wind", "bearing", "miles", "way_off_first"),
    [(90.0, 165.0, 1.2, False), (45.0, 120.0, 1.5, True)],
    ids=["ground-under-her-in-time", "her-way-off-first"],
)
def test_fault_374_at_the_anchorage_itself_he_asks_too(wind, bearing, miles, way_off_first):
    """By day on the flood he goes straight in to the anchorage. OLD: he ordered his anchor half
    a mile off it in the deep, was refused, gave no order more, and she struck at five knots.
    He stands on till she is over ground that serves; and where the shore is too near for that,
    he takes her way off first."""
    w = _off_la_palma(9, 40, wind, bearing, miles)
    minutes = _minutes(w, 60, lambda w: w.at_anchor or w.ship.extra.get("aground"))
    assert w.at_anchor and not w.ship.extra.get("aground")
    assert not _orders(w.log, "come to an anchor", "order.rejected")
    assert len(_orders(w.log, "come to an anchor")) == 1
    assert len(_orders(w.log, "heave to")) == int(way_off_first)
    assert w.captain.intent.done, "her voyage is done when the anchor is ordered, not before"
    assert _never_falsely_at_anchor(minutes)
    w.run(3600)
    assert w.at_anchor and not w.ship.extra.get("aground")


def test_fault_374_the_ship_that_came_off_before_comes_off_still():
    """From four miles off, the wind north, by day. OLD: her anchor ordered a dozen times and her
    course shaped as often, she let go forty yards from the shore and came off. Standing on under
    plain sail and asked each minute for ground, she had it half a mile off, ran on four minutes
    while the anchor was got ready, and struck at two knots and a half. NEW: he takes her way off
    first."""
    w = _off_la_palma(9, 0, 0.0, 90.0, 4.0)
    minutes = _minutes(w, 240, lambda w: w.at_anchor or w.ship.extra.get("aground"))
    assert w.at_anchor and not w.ship.extra.get("aground")
    assert _never_falsely_at_anchor(minutes)
    w.run(3600)
    assert w.at_anchor and not w.ship.extra.get("aground")


def _over_the_deep_off_the_anchorage():
    """Half a mile off La Palma, over the deep, his next leg the anchorage: what he orders is
    kept in the list and not carried out."""
    w = _off_la_palma(9, 40, 0.0, 90.0, 0.45)
    w.run(300)
    captain, given = w.captain, []
    assert captain.state == "on passage" and scripts.no_anchoring_here(w.ship)
    captain.leg_i = [leg.kind for leg in captain.legs].index("anchorage")
    captain.give = lambda order, why="": given.append((order, why))
    return captain, given, replace(Perception.read(w), pilot_conn=False)


def test_fault_374_come_up_with_the_anchorage_and_no_ground_he_lies_to():
    captain, given, p = _over_the_deep_off_the_anchorage()
    captain._distance_by_account = lambda leg: AT_THE_ROAD_NM - 0.05
    captain._passage(p, [], set())
    assert [order for order, _ in given] == ["heave to"] and "fathoms" in given[0][1]
    assert not captain.intent.done
    lying = replace(p, manoeuvre="hove to", tick=p.tick + LIES_TO_GLASS_S)
    captain._passage(lying, [], set())
    assert len(given) == 1, "there still, and no ground: another glass"
    captain._distance_by_account = lambda leg: 2 * AT_THE_ROAD_NM
    captain._passage(replace(lying, tick=lying.tick + LIES_TO_GLASS_S - 60), [], set())
    assert len(given) == 1
    captain._passage(replace(lying, tick=lying.tick + LIES_TO_GLASS_S), [], set())
    assert given[-1] == ("fill away", "to look again"), "driven off it: back to it"


def test_fault_374_hove_to_for_the_pilot_he_fills_away_to_stand_on():
    """The boat's second hail heaves her to, and in the deep off the road, the pilot aboard, no
    rule filled her away: she drove ashore in four hours. Hove to by another's order, she is let
    lie."""
    captain, given, p = _over_the_deep_off_the_anchorage()
    lying = replace(p, manoeuvre="hove to", pilot_aboard=True)

    def ordered(order):
        return SimpleNamespace(
            kind="order.accepted", data={"order": order}, tick=p.tick, actor="", text=""
        )

    captain._passage(lying, [ordered("take the pilot"), ordered("heave to")], {"order.accepted"})
    captain._passage(lying, [], set())
    assert not given
    captain._passage(lying, [ordered("take the pilot")], {"order.accepted"})
    assert [order for order, _ in given] == ["fill away"] and "the pilot aboard" in given[0][1]
