"""Carried fault 374: a captain who stops short of his port where his cable cannot reach.

At three places he stops before he is in: at the outer road for the tide, as far in as the
wind serves, and where the wind has failed him in pilot water. OLD: he ordered the anchor at
each without asking whether there was ground within his cable, was refused, and ordered it
again the next minute, his state "at anchor" all the while she sailed. At the anchorage itself
he ordered it once, was refused, and gave no order more. NEW: he asks first whether there is
ground for her where he is, at any port and at all four, by the water as he knows it: the chart
at his account and the lead, and never the world's truth. Where there is none he stands on for
the place itself, and anchors over the first ground that serves; come up with it and still
without ground, he lies to and looks again every glass. With the shore close ahead of her, over the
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
from freesail.ship.parts import ground_tackle
from freesail.world import crews
from freesail.world.captains import (
    AT_THE_ROAD_NM,
    LIES_TO_GLASS_S,
    Leg,
    Perception,
    Planner,
)
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.reckoning import Sounding
from freesail.world.regimes import BerthFigures
from tests.test_brains import put

FRIGATE = "data/ships/frigate-36.yaml"
SCHOONER = "data/ships/topsail-schooner.yaml"
BRIG = "data/ships/merchant-brig.yaml"
# the weather settled, that no glass falling sends him to sea
A_HIGH = [
    {
        "name": "the high",
        "kind": "high",
        "radius_km": 1500,
        "track": [{"at": "1805-06-12T00:00:00", "x_km": 600, "y_km": -600, "hpa": 1026}],
    }
]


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


def _no_anchoring(w) -> str | None:
    """What the forecastle would say of the water where she truly is, were the order given."""
    tackle = ground_tackle(w.ship)
    return scripts.cannot_anchor(w.ship, tackle.by_words(None), scripts._water_depth(w.ship))


def _minutes(w, count: int, till=None, found: bool = False):
    """What he said of himself at each minute, what she was about, whether an anchor held her,
    and why she could not have anchored there. `found`: her place found for him each minute, for
    the stream of the Strait sets his account a mile out in the hour."""
    out = []
    for _ in range(count):
        if found:
            w.navigation.reckoning.set_position(w.position, w.clock.tick, sigma_nm=0.1)
        w.run(60)
        doing = str(w.readings.value("manoeuvre_in_hand"))
        no = None if w.at_anchor else _no_anchoring(w)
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
    anchor there every other minute, and was refused. NEW: he stands on over the deep. At the
    edge of it his chart is a fathom or two out: he may be refused there once, and lays the chart
    right by what he is told."""
    w = _bound_in("tarifa", 35.985, -5.68, 90.0, start_time=datetime(1805, 6, 12, 21, 30))
    minutes = _minutes(w, 150, lambda w: w.at_anchor, found=True)
    assert w.at_anchor and not w.ship.extra.get("aground")
    refused = _orders(w.log, "come to an anchor", "order.rejected")
    assert len(refused) <= 1 and len(_orders(w.log, "come to an anchor")) == 1
    assert len(_orders(w.log, "heave to")) <= len(refused), "no need to lie to but for that"
    assert _off_the_road(w, "tarifa") < 1.5
    assert _never_falsely_at_anchor(minutes)


def test_fault_374_come_up_with_a_road_that_has_no_ground_he_lies_to_and_looks_again():
    """The mouth of Gibraltar Bay, a hundred and fifty-one fathoms: come to it over the deep
    water he lies to there, is told once why, and keeps the road under his lee till ground
    serves."""
    w = _bound_in("gibraltar", 36.090, -5.395, 45.0, wind_from_deg=250.0)
    lies = "hove to"
    first = _minutes(w, 60, lambda w: w.readings.value("manoeuvre_in_hand") == lies, found=True)
    hove = _orders(w.log, "heave to")
    assert len(hove) == 1 and "no anchoring ground here" in hove[0].text, "told once, and why"
    assert first[-1][4] and _off_the_road(w, "gibraltar") <= AT_THE_ROAD_NM + 0.05
    b = w.captain._business
    assert 0 < b["lies_to_till"] - w.clock.tick <= LIES_TO_GLASS_S
    # the glass out, and by his account she is at the road yet: he lies to for another
    b["lies_to_till"] = w.clock.tick
    road = w.dealings.ports["gibraltar"].outer_road.position
    w.navigation.reckoning.set_position(road, w.clock.tick, sigma_nm=0.1)
    w.run(60)
    glass = b["lies_to_till"]
    assert glass > w.clock.tick and not _orders(w.log, "fill away")
    looks = []

    def looked(w):
        """The end of his glass, and why he holds that there is no ground."""
        no = w.captain._no_ground(Perception.read(w))
        looks.append((w.clock.tick, w.captain._business.get("lies_to_till"), no))
        return w.at_anchor

    then = _minutes(w, 120, looked, found=True)
    assert w.at_anchor and not w.ship.extra.get("aground")
    refused = _orders(w.log, "come to an anchor", "order.rejected")
    assert len(refused) <= 1, "at the edge of the deep, by a fathom or two, and once"
    assert not _orders(w.log, "heave to", "order.rejected")
    assert len(_orders(w.log, "heave to")) == 1 and not _orders(w.log, "fill away")
    let = _orders(w.log, "come to an anchor")
    assert len(let) == 1, "from where she lies"
    lay = [look for look in looks if look[0] < let[0].tick]
    assert all(no for _, _, no in lay), "as soon as ground serves, not a minute of it let go by"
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
    minutes = _minutes(w, 240, lambda w: w.at_anchor, found=True)
    assert w.at_anchor and not w.ship.extra.get("aground")
    hove = _orders(w.log, "heave to")
    assert hove and all("the wind does not serve" in e.text for e in hove)
    back = _orders(w.log, "fill away")
    assert back and all("to look again" in e.text for e in back)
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
        if _off_the_road(hull, "tarifa") < 1.4 and _no_anchoring(hull):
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
            systems=A_HIGH,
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


def _from_la_palma(bearing: float, miles: float) -> tuple[float, float]:
    road = Position(28.6820, -17.7610)
    at = destination(road, bearing, miles * units.NAUTICAL_MILE)
    return at.lat_deg, at.lon_deg


def _off_la_palma(hour: int, minute: int, wind: float, bearing: float, miles: float):
    """Bound for Santa Cruz de la Palma: a road ninety metres from the shore, with a hundred
    fathoms and more half a mile off it."""
    w = _in_the_strait(
        "santa-cruz-de-la-palma",
        SCHOONER,
        *_from_la_palma(bearing, miles),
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
    assert captain.state == "on passage" and _no_anchoring(w)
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


def test_fault_374_refused_short_of_the_place_he_stands_on_for_it():
    """His chart had ground there, and the forecastle had not. OLD: he hove to where he was told
    so, though the place lay before him yet. NEW: he stands on for it. With the shore too close
    ahead for that he heaves to; and lying to already, he lies to for another glass."""
    captain, given, p = _over_the_deep_off_the_anchorage()
    captain.world.navigation.last_cast = None
    p = replace(p, chart_fathoms=60.0)
    deep = _no_anchoring(captain.world)

    def refused(order, why=""):
        given.append(order)
        return SimpleNamespace(kind="order.rejected", text=deep, tick=p.tick)

    captain.give = refused
    for state, dist, room, orders in (
        ("standing on", 2 * AT_THE_ROAD_NM, True, ["come to an anchor"]),
        ("the shore too close", 2 * AT_THE_ROAD_NM, False, ["come to an anchor", "heave to"]),
        ("come up with it", AT_THE_ROAD_NM - 0.05, True, ["come to an anchor", "heave to"]),
        ("lying to", 2 * AT_THE_ROAD_NM, True, ["come to an anchor"]),
    ):
        given.clear()
        captain._believes_the_chart()
        captain._business.pop("off_the_deep", None)  # over ground all the while by his chart
        captain._business.pop("lies_to_till", None)
        captain._distance_by_account = lambda leg, dist=dist: dist
        captain._room_ahead = lambda p, seconds, room=room: room
        lying = state == "lying to"
        if lying:
            captain._business["lies_to_till"] = p.tick + 60
        captain._passage(replace(p, manoeuvre="hove to") if lying else p, [], set())
        assert given == orders and not captain.intent.done, state
        till = captain._business.get("lies_to_till")
        assert till == (None if state == "standing on" else p.tick + LIES_TO_GLASS_S), state


def test_fault_374_refused_a_mile_short_of_the_road_the_brig_is_not_hove_to_there():
    """Ceuta, a brig with seven hands to a watch, no sail set and four knots of way. OLD: refused
    at a hundred and twelve fathoms a mile short of the road, he hove to; the hands were eighteen
    minutes getting to it, and she sailed ashore at five knots. NEW: he stands on, and anchors in
    the road."""
    w = _in_the_strait(
        "ceuta",
        BRIG,
        35.93,
        -5.29,
        region=None,
        chart="atlantic-east",
        ports=["ceuta", "gibraltar"],
        nation="denmark",
        start_time=datetime(1805, 6, 12, 16, 0),
        wind_from_deg=119.0,
        ship_heading_deg=211.28,  # for the road
        ship_speed_kn=4.0,
    )
    w.captain.set_intent("bound for Ceuta")
    minutes = _minutes(w, 60, lambda w: w.at_anchor or w.ship.extra.get("aground"))
    assert w.at_anchor and not w.ship.extra.get("aground")
    assert len(_orders(w.log, "come to an anchor", "order.rejected")) == 1
    assert not _orders(w.log, "heave to")
    assert _never_falsely_at_anchor(minutes)
    w.run(3600)
    assert w.at_anchor and not w.ship.extra.get("aground")


def _the_hands_all_at_the_sails():
    """A brig off Scilla, three hands or so to spare: a cast of the deep-sea lead waits."""
    w = _in_the_strait(
        "scilla",
        BRIG,
        38.2869,
        15.7470,
        region=None,
        chart="atlantic-east",
        nation="denmark",
        start_time=datetime(1805, 6, 12, 10, 0),
        wind_from_deg=233.0,
        ship_heading_deg=170.0,
        ship_speed_kn=3.0,
    )
    w.submit("set plain sail")
    w.captain.set_intent("bound for Scilla")
    w.run(60)
    return w


def _waits(w) -> list[str]:
    return [x for x in w.readings.value("work_in_hand")["waiting"] if "deep-sea lead" in x]


def test_fault_147_a_cast_of_his_that_waits_for_hands_does_not_keep_her_lying_to():
    """Lying to, he ordered the deep-sea lead to find ground. OLD: with three hands to spare it
    was never hove; his order to fill away waited behind it, and she drove ashore. NEW: he calls
    it off first; his own, and nobody else's."""
    w = _the_hands_all_at_the_sails()
    captain = w.captain
    sails = [x for x in w.readings.value("work_in_hand")["doing"] if "setting" in x]
    captain._heaves_the_deep_sea_lead("to find ground for the anchor")
    w.run(1)
    assert _waits(w) and sails
    before = len(w.log)
    captain._fills_away("to look again")
    said = [e.data.get("order") for e in w.log[before:] if e.kind.startswith("order.")]
    assert said == ["belay heaving the deep-sea lead", "fill away"]
    assert not _waits(w)
    assert [e for e in w.log[before:] if e.kind == "work.belayed"]
    assert sails == [x for x in w.readings.value("work_in_hand")["doing"] if "setting" in x]
    w.submit("heave the deep-sea lead")
    w.run(1)
    captain._fills_away("to look again")
    assert _waits(w)


@pytest.mark.parametrize("had", [True, False], ids=["the-cast-had", "no-hands-for-it"])
def test_fault_147_brought_to_for_a_cast_that_gets_no_hands_she_is_filled_away(had):
    """Hove to for the deep-sea lead on a long leg (package 58b), he fills away when he has the
    cast, or when a quarter of an hour is gone without one. OLD: that order waited behind the cast
    itself."""
    w = _the_hands_all_at_the_sails()
    captain = w.captain
    if not had:
        captain._heaves_the_deep_sea_lead("brought to for a cast")
    w.run(1)
    before = len(w.log)
    p = replace(Perception.read(w), manoeuvre="hove to")
    captain._business.update(cast_brought_to=p.tick - (60 if had else 900), cast_given=True)
    assert not captain._casts(p, {"sounding"} if had else set())
    said = [e for e in w.log[before:] if e.kind.startswith("order.")]
    given = [e.data.get("order") for e in said]
    assert given == ([] if had else ["belay heaving the deep-sea lead"]) + ["fill away"]
    assert had or ("no cast" in said[0].text and not _waits(w))


def test_fault_147_put_about_for_the_land_he_leaves_his_cast_that_waits_for_hands():
    """A captain orders the deep-sea lead on a long leg (package 58b), and it waits for hands.
    OLD: with land right ahead the next minute, his order to put her about waited behind the cast,
    and she struck. NEW: he calls off his own cast first."""
    w = _the_hands_all_at_the_sails()
    w.run(240)
    w.captain._heaves_the_deep_sea_lead("inside the hundred-fathom line")
    w.run(1)
    assert _waits(w)
    w.run(119)
    given = [e.data["order"] for e in w.log if e.kind == "order.accepted" and "the land," in e.text]
    assert given == ["belay heaving the deep-sea lead", "put her about"]
    assert not _waits(w) and [e for e in w.log if e.kind == "ship.put_about"]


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


def _cast(w, fathoms: float | None, words: str = "", deep: bool = False, cables: float = 0.0):
    """A cast of the lead come up so many cables from where he has her now."""
    at = destination(w.navigation.account_now(), 180.0, cables * units.CABLE)
    depth = None if fathoms is None else units.fathoms_to_m(fathoms)
    tick = w.clock.tick - 120
    w.navigation.last_cast = Sounding(tick, depth, "", words, at.lat_deg, at.lon_deg, deep)


def test_fault_374_he_knows_the_water_by_the_chart_and_the_lead_and_not_by_the_worlds_truth():
    """OLD: he was told the true depth under her every minute, with no cast hove."""
    captain, _, p = _over_the_deep_off_the_anchorage()
    w = captain.world
    w.navigation.last_cast = None
    said = captain._no_ground(p)
    assert said and "here by the chart" in said
    for truth in (5.0, None):  # the sea itself changed under her, and nobody has sounded it
        w.ship.extra["water_depth_m"] = truth
        assert captain._no_ground(p) == said
    # a cast tells him, while she is within a cable of it by account
    _cast(w, 30.0)
    assert captain._no_ground(p) is None
    _cast(w, 30.0, cables=2.0)
    assert captain._no_ground(p) == said
    _cast(w, 90.0, deep=True)
    assert "here by the lead" in captain._no_ground(p)
    _cast(w, None, "No bottom at a hundred and twenty fathoms.", deep=True)
    assert captain._no_ground(p) == scripts.NO_BOTTOM
    # her way kept the lead from the bottom: it tells him nothing
    _cast(w, None, "The deep-sea lead would not get bottom with the way she has on.", deep=True)
    assert captain._no_ground(p) == said
    # the hand lead finds none at twenty fathoms: there is that at least, whatever the chart has
    shoal = replace(p, chart_fathoms=5.0)
    _cast(w, None, "No bottom at twenty fathoms.")
    assert captain._no_ground(shoal) is None and captain._no_ground(p) == said
    # neither chart nor lead to tell him: he gives the order, and is answered
    w.navigation.last_cast = None
    assert captain._no_ground(replace(p, chart_fathoms=None)) is None


def test_fault_374_land_hailed_where_his_chart_has_none_and_the_deep_is_not_believed():
    """The frigate set a mile to the eastward by the tide of the Strait: her account kept her in
    a hundred and sixty fathoms while the lookout hailed the land three cables off."""
    captain, _, p = _over_the_deep_off_the_anchorage()
    captain.world.navigation.last_cast = None

    def hailed(bearing: str, cables: float, what: str = "land"):
        data = {"what": what, "bearing": bearing, "estimate_m": cables * units.CABLE}
        event = SimpleNamespace(
            kind="lookout.land_ahead", data=data, tick=p.tick, actor="", text="", severity=None
        )
        captain._passage(p, [event], set())

    lying = captain._lies_to = lambda leg, p: True  # and nothing else judged
    assert lying and captain._no_ground(p)
    hailed("W", 5.0)  # the island, which his chart has there
    hailed("E", 5.0, what="danger")
    assert captain._no_ground(p)
    hailed("E", 5.0)
    assert captain._no_ground(p) is None, "he gives the order, and has his answer"
    captain._passage(p, [SimpleNamespace(kind="bearing.taken", data={"moved_nm": 1.0})], set())
    assert captain._no_ground(p), "his account put right"


def test_fault_374_refused_where_his_chart_gives_ground_he_goes_by_the_lead():
    """In fog, his account four cables nearer the shore than she is. OLD: his anchor ordered
    twenty-nine times and refused twenty-five, his state "at anchor" for forty-four minutes as
    she sailed. NEW: refused once, he lies to and sounds, and the lead finds him ground."""
    w = _in_the_strait(
        "santa-cruz-de-la-palma",
        SCHOONER,
        *_from_la_palma(120.0, 4.0),
        region="canaries",
        start_time=datetime(1805, 6, 12, 20, 0),
        wind_from_deg=45.0,
        ship_heading_deg=300.0,
        sky={"visibility": "a cable", "weather": "fog"},
        weather=[{"at": "1805-06-12T00:00:00", "from_deg": 45.0, "knots": 12.0}],
        systems=A_HIGH,
    )
    w.submit("set plain sail")
    w.run(60)
    nav = w.navigation
    wrong = destination(nav.account_now(), 300.0, 4 * units.CABLE)
    nav.reckoning.set_position(wrong, w.clock.tick, sigma_nm=0.15)
    nav._moved()
    w.captain.set_intent("bound for Santa Cruz de la Palma")
    minutes = _minutes(w, 180, lambda w: w.at_anchor or w.ship.extra.get("aground"))
    assert w.at_anchor and not w.ship.extra.get("aground")
    refused = _orders(w.log, "come to an anchor", "order.rejected")
    given = _orders(w.log, "come to an anchor")
    assert len(refused) == 1 and "no anchoring ground here" in refused[0].text
    assert len(given) == 1
    casts = [e for e in w.log if e.kind == "sounding" and refused[0].tick < e.tick < given[0].tick]
    assert casts and casts[-1].data["fathoms"] is not None, "the lead found it"
    assert all(e.data["fathoms"] is None for e in casts[:-1])
    assert _never_falsely_at_anchor(minutes)


def test_fault_374_a_cast_come_up_before_the_refusal_tells_him_no_ground_after_it():
    """The lead gave him thirty fathoms and he ordered his anchor; the forecastle, a cable and
    more farther on by its own lead, refused it. What he was told last he goes by."""
    captain, _, p = _over_the_deep_off_the_anchorage()
    w = captain.world
    del captain.give  # the order really given
    charted = replace(p, chart_fathoms=60.0)
    _cast(w, 30.0)
    assert captain._no_ground(charted) is None
    assert not captain._to_anchor("at the anchorage", charted)
    assert captain._no_ground(charted) == _no_anchoring(w).replace("here", "here by the chart")


def _hove_to_off_the_anchorage(**changes):
    """And hove to there already, with ten minutes of his glass to run."""
    captain, given, p = _over_the_deep_off_the_anchorage()
    captain.world.navigation.last_cast = None
    captain._business["lies_to_till"] = p.tick + 600
    captain._distance_by_account = lambda leg: 1.0 + leg.reached_nm
    return captain, given, replace(p, manoeuvre="hove to", **changes)


def test_fault_374_hove_to_with_his_chart_proved_wrong_he_sounds_for_ground():
    captain, given, p = _hove_to_off_the_anchorage()
    captain._passage(p, [], set())
    assert given == []  # by his chart alone he waits his glass out
    captain._business["refused_for_the_ground"] = _no_anchoring(captain.world)
    captain._passage(p, [], set())
    assert given == [("heave the deep-sea lead", "to find ground for the anchor")]


def test_fault_374_hove_to_over_ground_with_the_wind_foul_for_the_way_in_he_lies_short():
    captain, given, p = _hove_to_off_the_anchorage(chart_fathoms=12.0)
    captain._leg_serves, short = lambda *_: False, []
    captain._lie_short = lambda why, p: short.append(why)
    captain._passage(p, [], set())
    assert len(short) == 1 and given == [] and "lies_to_till" not in captain._business


def test_fault_374_driven_off_the_road_with_the_wind_foul_beyond_it_he_makes_for_it_again():
    captain, given, p = _hove_to_off_the_anchorage()
    captain._leg_serves = lambda *_: False
    captain.legs.insert(captain.leg_i, replace(captain.legs[captain.leg_i], kind="road"))
    road, captain.leg_i = captain.leg_i, captain.leg_i + 1
    captain._passage(replace(p, tick=p.tick + 600), [], set())
    assert given == [("fill away", "to look again")] and captain.leg_i == road


def test_fault_374_what_the_forecastle_tells_him_he_lays_his_chart_right_by():
    """Refused, he was told the depth: from there he has the chart so much deeper, or shoaler,
    till an observation puts his account right."""
    captain, _, p = _over_the_deep_off_the_anchorage()
    captain.world.navigation.last_cast = None
    del captain.give  # the order really given
    charted = replace(p, chart_fathoms=60.0)
    assert captain._no_ground(charted) is None
    assert not captain._to_anchor("at the anchorage", charted)
    told = captain._business["refused_for_the_ground"]
    true = units.m_to_fathoms(scripts._water_depth(captain.world.ship))
    assert told == _no_anchoring(captain.world) and true > 80.0
    out = true - 60.0
    assert captain._no_ground(charted) and captain._no_ground(replace(p, chart_fathoms=82.0 - out))
    assert captain._no_ground(replace(p, chart_fathoms=77.0 - out)) is None
    captain._believes_the_chart()
    assert captain._no_ground(charted) is None
    # refused for another thing than the ground, he was told nothing of the water
    assert scripts.refused_for_the_ground("the best bower is down") is None
    assert scripts.refused_for_the_ground(f"she cannot: {scripts.NO_BOTTOM}.") == (
        scripts.NO_BOTTOM,
        None,
    )
