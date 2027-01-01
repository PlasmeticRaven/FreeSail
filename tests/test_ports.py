"""The ports (spec M5 §23; package 35): Falmouth, Plymouth and Brest as files on one
machinery; the pilot coming off in his cutter, boarding and leaving; the anchorage, the
moor and the kedge; the boat's errands; the market and its rules table; the yard and the
crew pool; the stance of a port to a ship by the nations table. Everything inward is
reached by an order or a reading, everything outward comes through something the ship
models."""

from __future__ import annotations

import math
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.ship.parts import booms
from freesail.world import ports as PT

FRIGATE = "data/ships/frigate-36.yaml"
SCHOONER = "data/ships/topsail-schooner.yaml"
OFF_THE_LIZARD = {"lat_deg": 49.80, "lon_deg": -5.20}
SOUTH_OF_FALMOUTH = {"lat_deg": 50.05, "lon_deg": -5.03}  # five miles south of the outer road
FALMOUTH_OUTER = {"lat_deg": 50.133, "lon_deg": -5.035}
CARRICK_ROAD = {"lat_deg": 50.160, "lon_deg": -5.034}
THE_RADE_INNER = {"lat_deg": 48.345, "lon_deg": -4.470}  # the Bay of Brest, within the Goulet
BERTHEAUME = {"lat_deg": 48.3418, "lon_deg": -4.6900}  # the pilots of Brest's station
BASQUE_ROAD = {"lat_deg": 46.045, "lon_deg": -1.26}
OFF_AIX = {"lat_deg": 46.020, "lon_deg": -1.145}  # the owner's schooner, north-east of Aix
THE_SOUND = {"lat_deg": 50.345, "lon_deg": -4.150}  # Plymouth Sound, within the anchorage
START = datetime(1805, 6, 10, 10, 0)


def world_at(
    where,
    ship=FRIGATE,
    heading=20.0,
    speed=0.0,
    start=START,
    wind=225.0,
    wind_kn=12.0,
    chart="channel-west",
    **kw,
):
    # `chart="channel-west"` is the Channel's region alone, as these tests were pinned
    # (package 45: a scenario's `region:` now means the whole chart; a test says `chart:`)
    sc = Scenario(
        start_time=start,
        wind_from_deg=wind,
        wind_speed_kn=wind_kn,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading,
        ship_speed_kn=speed,
        position=where,
        chart=chart,
        **kw,
    )
    return make_world(7, ship, sc)


def at_anchor_in(where, ship=FRIGATE, heading=200.0, **kw):
    w = world_at(where, ship=ship, heading=heading, **kw)
    w.run(60)
    w.submit("let go the best bower")
    w.run(300)
    assert w.at_anchor
    return w


def events(world, kind):
    return [e for e in world.log if e.kind == kind]


# Package 37h: the pilot boards only when he is taken at his hail; the book's line for it,
# as the gate's own books have it
TAKE_THE_PILOT = 'standing order "the pilot": at the pilot\'s hail then take the pilot'


def run_until(world, kind, minutes=240):
    for _ in range(minutes):
        world.run(60)
        if events(world, kind):
            return events(world, kind)[-1]
    raise AssertionError(f"no {kind} in {minutes} minutes")


# ---------------------------------------------------------------------------
# The port as data
# ---------------------------------------------------------------------------


# the port files: the Channel's five, the Channel east's eight (package 39a) and Biscay
# north's five (package 39b), Biscay south and Galicia's five (package 39c)
ALL_PORTS = [
    "alderney",
    "brest",
    "corunna",
    "dartmouth",
    "falmouth",
    "ferrol",
    "la-rochelle",
    "le-palais",
    "lorient",
    "morlaix",
    "paimboeuf",
    "plymouth",
    "rochefort",
    "roscoff",
    "royan",
    "santander",
    "st-helier",
    "st-malo",
    "st-marys",
    "st-peter-port",
    "torbay",
    "vigo",
    "weymouth",
]
# package 39d, Portugal and Cadiz: the block's five, the list kept in the files' order
PORTUGAL_PORTS = ["cadiz", "lagos", "lisbon", "oporto", "setubal"]
# Madeira and the Western Islands' five (package 39e), Portuguese: neutral to a King's
# ship and to an American, open to their own; in the files' order with the rest
ISLANDS_PORTS = ["angra", "funchal", "horta", "ponta-delgada", "porto-santo"]
# package 39f: the Strait's five, in their own list (the blocks' lists merge as lines)
STRAIT_PORTS = ["algeciras", "ceuta", "gibraltar", "tangier", "tarifa"]
# package 79b: the Channel's east block's eight, in their own list
CHANNEL_EAST_PORTS = [
    "boulogne",
    "calais",
    "dover",
    "downs",
    "dunkirk",
    "le-havre",
    "poole",
    "portsmouth",
]
# package 79c: the Mediterranean west's eight (two regions), in their own list
MED_WEST_PORTS = [
    "algiers",
    "almeria",
    "cartagena",
    "ivica",
    "malaga",
    "oran",
    "palma",
    "port-mahon",
]
# package 79d: the Gulf of Lion's block's four, the Ligurian sea's seven and the
# Tyrrhenian's five, in their lists
GULF_PORTS = ["hyeres", "marseille", "toulon", "villefranche"]
LIGURIAN_PORTS = [
    "ajaccio",
    "bastia",
    "genoa",
    "leghorn",
    "maddalena",
    "porto-ferrajo",
    "san-fiorenzo",
]
TYRRHENIAN_PORTS = ["alghero", "cagliari", "civita-vecchia", "gaeta", "naples"]
# package 101: the Catalan coast's three and the four beside it (Rosas and Palamos in the
# Gulf of Lion's region, Valencia and Alicante in the Mediterranean west's)
CATALAN_PORTS = ["alfaques", "alicante", "barcelona", "palamos", "rosas", "tarragona", "valencia"]
# package 104: the Sardinian sea's five and the coast of Tunis's five, and the three beside
# them on Sardinia (in the Tyrrhenian's region)
BARBARY_PORTS = [
    "bizerta",
    "bona",
    "bougie",
    "collo",
    "djidjelli",
    "la-calle",
    "la-goletta",
    "porto-farina",
    "stora",
    "tabarka",
]
SARDINIA_WEST_PORTS = ["carloforte", "gulf-of-palmas", "oristano"]
# package 105, step 2: Malta's four, eastern Sicily's five and Calabria's two
SICILY_PORTS = [
    "augusta",
    "catania",
    "marsaxlokk",
    "messina",
    "mgarr",
    "milazzo",
    "reggio",
    "scilla",
    "st-pauls-bay",
    "syracuse",
    "valletta",
]
# package 105, step 3: western Sicily, the south coast, the islands and Ustica
SICILY_WEST_PORTS = [
    "favignana",
    "girgenti",
    "lampedusa",
    "licata",
    "lipari",
    "marsala",
    "palermo",
    "pantelleria",
    "porto-palo",
    "sciacca",
    "terranova",
    "trapani",
    "ustica",
]
# package 106a: the Canaries' seven (Hierro has no road in the sources)
CANARIES_PORTS = [
    "arrecife",
    "cabras",
    "las-palmas",
    "orotava",
    "san-sebastian-de-la-gomera",
    "santa-cruz-de-la-palma",
    "santa-cruz-de-tenerife",
]
# package 106b: Morocco's Atlantic coast, the six the sources give a road and a trade (Mamora,
# Fedala, Dar el Beida, Arzila and Azamor marks only, by the same sources)
MOROCCO_PORTS = ["agadir", "larache", "mazagan", "mogador", "rabat", "safi"]
ALL_PORTS = sorted(
    ALL_PORTS
    + PORTUGAL_PORTS
    + ISLANDS_PORTS
    + STRAIT_PORTS
    + CHANNEL_EAST_PORTS
    + MED_WEST_PORTS
    + GULF_PORTS
    + LIGURIAN_PORTS
    + TYRRHENIAN_PORTS
    + CATALAN_PORTS
    + BARBARY_PORTS
    + SARDINIA_WEST_PORTS
    + SICILY_PORTS
    + SICILY_WEST_PORTS
    + CANARIES_PORTS
    + MOROCCO_PORTS
)


def test_the_five_ports_are_files_on_one_machinery_placed_from_the_chart():
    files = PT.port_files()
    # package 39a added the Channel east's eight (their spots name channel-mid's features
    # and repeat their positions, so a world on channel-west's chart alone loads them too),
    # package 39b Biscay north's five
    assert list(files) == ALL_PORTS
    w = world_at(OFF_THE_LIZARD)
    assert list(w.dealings.ports) == ALL_PORTS
    falmouth = w.dealings.ports["falmouth"]
    assert falmouth.nation == "britain" and "White 1835" in falmouth.source
    # the roads and the anchorage are the chart's features, not figures of their own
    outer = w.chart.feature("falmouth-outer-road")
    assert falmouth.outer_road.feature_id == "falmouth-outer-road"
    assert falmouth.outer_road.position.lat_deg == pytest.approx(outer.position.lat_deg)
    assert falmouth.anchorage.feature_id == "carrick-road" and falmouth.anchorage.depth_m
    assert falmouth.anchorage.depth_words.endswith("fathoms")
    # the mooring is the port's own figure where the chart has no feature, with the
    # draught that sends a ship to the anchorage instead: what the inner harbour holds with
    # half a metre at low water of springs (package 147, step 4; old: 15 ft, White p. 26)
    assert falmouth.mooring.feature_id == "" and falmouth.mooring.deep_draught_ft == 11
    assert falmouth.mooring_for(units.feet_to_m(12.0)) is falmouth.anchorage
    assert falmouth.mooring_for(units.feet_to_m(9.0)) is falmouth.mooring
    assert falmouth.shore.name == "the quay at Falmouth"
    for port in w.dealings.ports.values():
        assert port.pilot.names and 0.0 < port.pilot.skill <= 1.0 and port.pilot.fee_pounds > 0
        assert port.pilot.cast in ("starboard", "larboard")
        assert set(port.pilot.words) >= {"channel", "marks", "anchorage", "tide"}
        assert port.tide["enter_on"] == "flood" and port.tide["leave_on"] == "ebb"
        assert len(port.market.goods) >= 10 and port.market.currency == "pounds"
        assert port.dockyard.kind in ("yard", "chandlers") and "water" in port.dockyard.items
        # every port has its spars but St Mary's, which had no yard in 1805 (package 35b)
        assert ("topmast" in port.dockyard.items) == (port.id != "st-marys")
        assert set(port.crew_pool) == {"able", "ordinary", "landsman"}
        for good in port.market.goods.values():
            assert good.price > 0 and all(isinstance(m, int) for m in good.season)
    assert w.dealings.ports["plymouth"].dockyard.kind == "yard"
    assert w.dealings.ports["plymouth"].mooring.feature_id == "the-hamoaze"
    assert w.dealings.ports["brest"].nation == "france"
    # the summary names the port she lies nearest
    assert any(ln.startswith("Port: ") for ln in w.summary_lines())


def test_a_fourth_port_costs_a_file_and_nothing_else(tmp_path):
    """A port is a file of data/ports/ and the scenario's `ports:` list; a name without a
    file is refused naming the ones there are."""
    files = PT.port_files()
    fourth = tmp_path / "ports"
    fourth.mkdir()
    for p in files.values():
        shutil.copy(p, fourth / p.name)
    text = (fourth / "falmouth.yaml").read_text(encoding="utf-8")
    text = text.replace("id: falmouth\n", "id: penzance\n").replace(
        "name: Falmouth\n", "name: Penzance\n"
    )
    text = text.replace("  feature: falmouth-outer-road\n", "  feature: st-michaels-mount\n", 1)
    (fourth / "penzance.yaml").write_text(text, encoding="utf-8")
    assert list(PT.port_files(fourth)) == sorted([*ALL_PORTS, "penzance"])
    w = world_at(OFF_THE_LIZARD)
    port = PT.load_port(fourth / "penzance.yaml", w.chart)
    assert port.id == "penzance" and port.name == "Penzance"
    assert port.outer_road.feature_id == "st-michaels-mount"
    assert port.outer_road.position.lon_deg == pytest.approx(
        w.chart.feature("st-michaels-mount").position.lon_deg
    )
    assert port.market.goods["tin"].price == 120 and port.pilot.cruising_nm == 6
    # the scenario picks the ports by name, and a name without a file is refused
    only = world_at(OFF_THE_LIZARD, ports=["falmouth"])
    assert list(only.ports.ports) == ["falmouth"]
    with pytest.raises(ValueError, match="no port file for 'penzance'"):
        world_at(OFF_THE_LIZARD, ports=["penzance"])
    # a world without a chart has no ports and the orders say so
    from freesail.core.world import World

    bare = World(seed=1)
    assert bare.ports.ports == {}
    assert bare.submit("send the boat ashore").kind == "order.rejected"
    assert bare.dealings.port_words() is None and bare.dealings.nearest() is None


# ---------------------------------------------------------------------------
# The market's rules table
# ---------------------------------------------------------------------------


class _Nations:
    def __init__(self, wars):
        self.wars = {frozenset(w) for w in wars}

    def at_war(self, a, b):
        return frozenset((a, b)) in self.wars


def test_the_market_moves_a_price_by_the_season_the_war_and_the_supply_and_no_more():
    good = PT.Good("pilchards", 14.0, "britain", {3: 1.3, 9: 0.8})
    market = PT.Market("pounds", {"pilchards": good, "hemp": PT.Good("hemp", 70.0, None, {})})
    peace, war = _Nations([]), _Nations([("britain", "france")])
    june, march = datetime(1805, 6, 1), datetime(1805, 3, 1)
    assert market.factors(good, june, peace, "britain") == {
        "season": 1.0,
        "war": 1.0,
        "supply": 1.0,
    }
    assert market.factors(good, march, peace, "britain")["season"] == 1.3
    assert market.price("pilchards", march, peace, "britain") == 18.0  # 18.2 to the half pound
    # the war rule: the good's origin at war with the port's nation, by the table given
    assert market.factors(good, june, war, "france")["war"] == PT.WAR_FACTOR
    assert market.factors(good, june, war, "britain")["war"] == 1.0  # her own goods at home
    assert market.factors(market.goods["hemp"], june, war, "france")["war"] == 1.0  # no origin
    assert market.price("pilchards", june, war, "france") == 21.0
    # the supply: a ton sold to the port takes a hundredth off, floored and capped
    market.sold_to_port("pilchards", 40.0)
    assert market.factors(good, june, peace, "britain")["supply"] == pytest.approx(0.6)
    market.sold_to_port("pilchards", 100.0)
    assert market.factors(good, june, peace, "britain")["supply"] == PT.SUPPLY_FLOOR
    market.net_sold["pilchards"] = -200.0  # bought from the port: scarce
    assert market.factors(good, june, peace, "britain")["supply"] == PT.SUPPLY_CAP
    # the glut clears by a seventh a day, whole days only, and the small rest is forgotten
    market.net_sold["pilchards"] = 70.0
    market.recover(86400 - 1)
    assert market.net_sold["pilchards"] == 70.0
    market.recover(86400)
    assert market.net_sold["pilchards"] == pytest.approx(60.0)
    market.recover(86400 * 8)
    assert market.net_sold["pilchards"] == pytest.approx(70.0 * (6.0 / 7.0) ** 8)
    market.net_sold["pilchards"] = 0.005
    market.recover(86400 * 9)
    assert "pilchards" not in market.net_sold
    # a price never rounds to nothing
    assert (
        PT.Market("pounds", {"dust": PT.Good("dust", 0.1, None, {})}).price(
            "dust", june, peace, "britain"
        )
        == PT.PRICE_ROUND
    )
    assert market.find("pilchard") is good and market.find("Hemp") is not None
    assert market.find("tea") is None


# ---------------------------------------------------------------------------
# The stance
# ---------------------------------------------------------------------------


def test_the_ships_nation_is_her_companys_names_or_the_scenarios_word_and_the_stance_the_tables():
    frigate = world_at(OFF_THE_LIZARD)
    assert frigate.dealings.ship_nation == "britain"
    french_ports = {"brest", "roscoff", "st-malo", "morlaix"}
    # Biscay north's five (package 39b): hostile throughout to a King's ship
    french_ports |= {"la-rochelle", "le-palais", "lorient", "paimboeuf", "rochefort"}
    # Biscay south and Galicia's (package 39c): the Gironde's French, the rest Spain's,
    # at war with Britain since December 1804
    french_ports |= {"royan", "santander", "ferrol", "corunna", "vigo"}
    # package 39d: Cadiz Spain's, hostile; the Portuguese ports neutral (Portugal at peace
    # with Britain, not her own)
    french_ports |= {"cadiz"}
    neutral_ports = set(PORTUGAL_PORTS) - {"cadiz"}
    neutral_ports |= set(ISLANDS_PORTS)  # package 39e: the islands Portuguese, neutral
    # the Strait's (package 39f): the Spanish shore and Ceuta hostile, Gibraltar the King's,
    # Tangier the Emperor of Morocco's, at peace with all and neutral to her
    french_ports |= {"algeciras", "ceuta", "tarifa"}
    neutral_ports |= {"tangier"}
    # the Channel's east block (package 79b): the French ports of the invasion coast hostile,
    # the English ones the King's
    french_ports |= {"le-havre", "boulogne", "calais", "dunkirk"}
    # the Mediterranean west (package 79c): the Spanish ports hostile, the regency of
    # Algiers' at peace with Britain and neutral to her
    french_ports |= {"malaga", "almeria", "cartagena", "palma", "port-mahon", "ivica"}
    neutral_ports |= {"oran", "algiers"}
    # the Gulf of Lion's block (package 79d): the French coast hostile; the Ligurian sea's
    # Corsica and Elba hostile, and Genoa too, France's from the annexation of 4 June 1805
    # (its file's dated nation; this world's day is after it); Leghorn (Etruria's) and the
    # Maddalena (the King of Sardinia's) neutral
    french_ports |= set(GULF_PORTS) | set(LIGURIAN_PORTS) - {"leghorn", "maddalena"}
    neutral_ports |= {"leghorn", "maddalena"}
    # the Tyrrhenian's: the King of Sardinia's, the Pope's and the King of Naples', neutral
    neutral_ports |= set(TYRRHENIAN_PORTS)
    # the Catalan coast's and the four beside it (package 101): Spain's in this world's
    # year, hostile
    french_ports |= set(CATALAN_PORTS)
    # package 104: the regencies' ports and the King of Sardinia's three, neutral
    neutral_ports |= set(BARBARY_PORTS) | set(SARDINIA_WEST_PORTS)
    # package 105: Malta's four the King's in this world's year, open; Sicily's five and
    # Calabria's two the King of Naples', neutral
    neutral_ports |= set(SICILY_PORTS) - {"valletta", "marsaxlokk", "st-pauls-bay", "mgarr"}
    neutral_ports |= set(SICILY_WEST_PORTS)

    # package 106a: the Canaries Spain's in this world's year, hostile
    french_ports |= set(CANARIES_PORTS)
    # package 106b: Morocco's six the Emperor's, at peace with all and neutral to her, but
    # Larache and Santa Cruz closed to the Europeans' trade (since 1780 and 1773: their files'
    # dated rows)
    neutral_ports |= set(MOROCCO_PORTS) - {"larache", "agadir"}
    closed_ports = {"larache", "agadir"}
    assert {p.id: frigate.dealings.stance(p) for p in frigate.ports.ports.values()} == {
        pid: (
            "hostile"
            if pid in french_ports
            else "neutral"
            if pid in neutral_ports
            else "closed"
            if pid in closed_ports
            else "open"
        )
        for pid in ALL_PORTS
    }
    schooner = world_at(OFF_THE_LIZARD, ship=SCHOONER)
    assert schooner.dealings.ship_nation == "united-states"
    # package 106b: Larache and Santa Cruz closed to the Americans too (their files' rows)
    assert {p.id: schooner.dealings.stance(p) for p in schooner.ports.ports.values()} == {
        pid: "closed" if pid in closed_ports else "neutral" for pid in ALL_PORTS
    }
    french = world_at(OFF_THE_LIZARD, ship=SCHOONER, nation="france")
    assert french.dealings.ship_nation == "france"
    assert french.dealings.stance(french.ports.ports["brest"]) == "open"
    assert french.dealings.stance(french.ports.ports["roscoff"]) == "open"
    assert french.dealings.stance(french.ports.ports["st-marys"]) == "hostile"
    assert french.dealings.stance(french.ports.ports["falmouth"]) == "hostile"
    closed = world_at(
        OFF_THE_LIZARD, ship=SCHOONER, ports={"falmouth": {"closed_to": ["united-states"]}}
    )
    assert closed.dealings.stance(closed.ports.ports["falmouth"]) == "closed"
    # the reading at sea: the nearest port and its stance, no pilot within reach
    said = frigate.readings.words("port")
    # package 37j: by the captain's means, the account and its doubt
    assert said.startswith(
        "no port within the pilot's cruising ground by account; the nearest is Falmouth, "
    )
    assert " by account, " in said and said.endswith(", the account good to a mile")
    assert frigate.readings["port"]["stance"] == "open"
    e = frigate.submit("the pilot")
    assert e.kind == "query.reading" and "no pilot aboard" in e.text


# ---------------------------------------------------------------------------
# The pilot
# ---------------------------------------------------------------------------


def test_the_pilot_comes_off_in_his_cutter_hails_boards_and_is_a_person_aboard():
    """The frigate standing in for Falmouth from five miles south under plain sail: the
    cutter is a sail the lookout hails, then the hail, then (taken at the hail by the
    book's line, package 37h) the pilot aboard from the cutter within two cables at six
    knots or under; he is a person with a name from the port's list, the readings have
    him, and he answers from his port's words."""
    w = world_at(SOUTH_OF_FALMOUTH, heading=0.0, speed=4.0)
    w.submit(TAKE_THE_PILOT)
    w.submit("set plain sail")
    aboard = run_until(w, "port.pilot_aboard", 150)
    sails = [e for e in events(w, "lookout.sighting") if e.data.get("seen_as") == "sail"]
    hail = events(w, "port.pilot_hail")[0]
    assert sails and sails[0].text.startswith("Sail ho!")
    assert sails[0].tick < hail.tick < aboard.tick
    # under six knots at the hail: she is asked nothing but whether she will take him
    assert hail.text == "The cutter hailed: a pilot for Falmouth, if you will take him."
    taken = [e for e in events(w, "port.pilot_answered") if e.data["answer"] == "take"]
    assert taken and hail.tick <= taken[0].tick <= hail.tick + 1
    assert taken[0].text == "Answered the cutter: we will take the pilot for Falmouth."
    assert hail.tick - sails[0].tick >= 60 and (aboard.tick - hail.tick) % 60 == 0
    pilot = w.dealings.pilot
    assert pilot is not None and pilot.role == "pilot" and pilot.port == "falmouth"
    surname = pilot.name.removeprefix("Mr ")
    assert surname in w.dealings.ports["falmouth"].pilot.names
    assert aboard.text == (
        f"The pilot, {pilot.name} of Falmouth, came aboard from the cutter to pilot her in."
    )
    assert aboard.data["pilot"]["name"] == pilot.name
    # he is one of the people, and the readings have him
    assert w.people.find("the pilot") is pilot
    assert f"{pilot.name}: on the quarterdeck" in w.readings.words(
        "people"
    ) or "pilot" in w.readings.words("people")
    e = w.submit("where is the pilot")
    assert e.kind == "query.reading" and pilot.name in e.text
    said = w.readings.words("pilot")
    assert said.startswith(f"{pilot.name} of Falmouth aboard; ")
    assert "high water" in said.lower()
    assert (
        w.readings["pilot"]["cast"] == "starboard" and w.readings["pilot"]["course_out_deg"] == 169
    )
    assert w.readings["port"]["pilot"]["name"] == pilot.name
    # his words are the port file's, by the question
    e = w.submit("ask the pilot about the channel")
    assert e.kind == "pilot.answered" and "Keep the fair way and the lead going" in e.text
    assert "Killiganoon" in w.submit("ask the pilot for the marks").text
    assert "Carrick Road" in w.submit("ask the pilot about the anchorage").text
    tide = w.submit("ask the pilot when the tide serves").text
    assert "flood" in tide and "high water" in tide.lower()
    assert "at war with" in w.submit("ask the pilot for the news").text
    # the news came with him, once, as a line
    assert (
        len(events(w, "port.news")) == 1 and "Britain at war with" in events(w, "port.news")[0].text
    )
    assert len(events(w, "port.pilot_words")) == 1
    # the cutter lies to a while and goes home once he is aboard; nothing was refused
    cutter = w.dealings._cutter()
    assert cutter is not None and not cutter.alongside and cutter.plan[0][0] == "lie_to"
    w.run(2 * 3600)
    assert w.dealings._cutter() is None and not w.vessels.active()  # no sail but her own
    assert not events(w, "port.pilot_refused")


def test_no_pilot_comes_off_by_night_to_a_ship_at_anchor_or_to_one_without_way():
    night = world_at(SOUTH_OF_FALMOUTH, heading=0.0, speed=4.0, start=datetime(1805, 6, 10, 1, 0))
    night.submit("set plain sail")
    night.run(1800)
    assert not night.vessels.active() and not events(night, "port.pilot_hail")
    still = world_at(FALMOUTH_OUTER, heading=0.0, speed=0.0)
    still.run(1800)  # no way on her: nothing comes off
    assert not still.vessels.active()
    riding = at_anchor_in(FALMOUTH_OUTER)
    riding.run(1800)
    assert not riding.vessels.active() and riding.dealings.pilot is None
    assert riding.dealings.in_port() is riding.ports.ports["falmouth"]
    assert riding.readings.words("port").startswith("at anchor in Falmouth, the outer road")


def test_the_pilot_leaves_outward_bound_in_the_cutter_and_takes_his_fee_from_the_purse():
    """From the outer road with the pilot aboard, `get under way`: he gives her the cast
    and the course out; standing out beyond the road and a mile, the cutter comes off
    for him, he leaves her, and the pilotage is paid from the purse and written in it."""
    from freesail.world.people import Person

    w = at_anchor_in(FALMOUTH_OUTER, cargo={"purse_pounds": 100.0})
    pilot = w.people.add(Person("pilot-falmouth-1", "Mr Pascoe", "pilot", 0.9, port="falmouth"))
    w.dealings.pilot, w.dealings.pilot_port, w.dealings.pilot_since = (
        pilot,
        "falmouth",
        w.clock.tick,
    )
    e = w.submit("get under way")
    assert e.kind == "order.accepted"
    under_way = run_until(w, "ship.under_way", 90)
    assert under_way.data["tack"] == "starboard"  # the port's cast
    # the pilot's course out is S by E; with the wind at SW it lies too near the wind to
    # be laid, and she is kept full and by, the log saying why
    assert under_way.text.endswith(
        "full and by (S by E (169°) lying too near the wind to be laid)."
    )
    assert under_way.data["course_deg"] is None and not under_way.data["pilot_course"]
    left = run_until(w, "port.pilot_left", 150)
    hail = [e for e in events(w, "port.pilot_hail") if "come off for the pilot" in e.text]
    assert hail and hail[0].tick < left.tick
    assert left.text.startswith("Mr Pascoe left her in the cutter")
    assert "the pilotage, £5, paid and his certificate signed" in left.text
    assert w.purse.pounds == 95.0 and w.purse.entries[-1][1:] == (
        -5.0,
        "pilotage, Falmouth",
    )
    assert w.dealings.pilot is None and w.people.find("the pilot") is None
    assert w.readings.words("pilot").startswith(
        "no pilot aboard"
    ) or "no pilot" in w.readings.words("pilot")


# ---------------------------------------------------------------------------
# Getting under way, mooring, the kedge
# ---------------------------------------------------------------------------


def test_weigh_alone_is_the_anchor_up_and_no_sail_and_get_under_way_is_luces_whole_sequence():
    """The owner's ruling (2026-10-02): `weigh` is heave short, break out, cat and fish and
    nothing more; `get under way` is Luce's ch. XXI whole: heave short, loose the
    topsails, weigh, cast on the tack wanted, fill and set the jib and the spanker."""
    plain = at_anchor_in(FALMOUTH_OUTER)
    plain.submit("weigh")
    run_until(plain, "ship.aweigh", 40)
    plain.run(600)
    assert not plain.at_anchor and not [s.id for s in plain.ship.sails.values() if s.is_set]
    assert not events(plain, "ship.under_way")
    luce = at_anchor_in(FALMOUTH_OUTER)
    e = luce.submit("get under way on the larboard tack and steer SW by S")
    assert e.kind == "order.accepted"
    luce.run(1)
    started = events(luce, "evolution.started")[-1]
    assert started.text.startswith("All hands up anchor! Pass the messenger, ship the bars")
    assert events(luce, "crew.all_hands")[-1].text == "All hands! (to get under way)"
    done = run_until(luce, "ship.under_way", 90)
    steps = [x.text for x in luce.log if x.kind == "evolution.step"]
    assert any("Heave round" in s or "heave" in s.lower() for s in steps)
    assert any("Let fall" in s or "sheet home" in s.lower() for s in steps)
    assert events(luce, "ship.aweigh") and events(luce, "ship.aweigh")[0].tick < done.tick
    assert done.text.startswith("Under way on the larboard tack, under topsails and the jib")
    assert "catted and fished" in done.text
    assert done.data["tack"] == "larboard"
    set_now = {s.id for s in luce.ship.sails.values() if s.is_set}
    assert {"fore.topsail", "main.topsail", "mizzen.topsail", "jib"} <= set_now
    assert "fore.course" not in set_now
    luce.run(600)
    assert units.ms_to_knots(luce.ship.dyn.speed) > 2.0
    assert luce.readings.value("anchor")["state"] in ("catted", "at the bows", "stowed", "ready")
    # the refusals in words
    e = luce.submit("get under way")
    assert e.kind == "order.rejected" and "no anchor is down" in e.text
    e = at_anchor_in(FALMOUTH_OUTER).submit("get under way on the moon")
    assert e.kind == "order.rejected" and "was not understood after 'get under way'" in e.text
    # the aliases: 'weigh and make sail' is the whole, 'up anchor' the anchor alone
    whole = at_anchor_in(FALMOUTH_OUTER)
    assert whole.submit("weigh and make sail").kind == "order.accepted"
    whole.run(1)
    assert events(whole, "evolution.started")[-1].text.startswith(
        "All hands up anchor! Pass the messenger"
    )
    alone = at_anchor_in(FALMOUTH_OUTER)
    assert alone.submit("up anchor").kind == "order.accepted"
    alone.run(1)
    assert not events(alone, "evolution.started")[-1].text.startswith(
        "All hands up anchor! Pass the messenger"
    )


def test_moor_lays_a_second_anchor_with_the_hawse_open_and_unmoor_brings_her_to_single_anchor():
    w = at_anchor_in(THE_RADE_INNER, heading=250.0)
    first = w.readings.value("anchor")
    assert first["name"] == "the best bower"
    e = w.submit("moor")
    assert e.kind == "order.accepted"
    w.run(1)
    assert events(w, "evolution.started")[-1].text.startswith(
        "Moor ship! Veer away on the best bower cable; clear away the small bower."
    )
    moored = run_until(w, "ship.moored", 60)
    assert moored.text.startswith("Moored with the best bower to the ")
    assert "the small bower to the" in moored.text and "the hawse open to the" in moored.text
    tackle = w.readings.value("ground_tackle")
    down = [a for a in tackle["anchors"] if a["state"] == "down"]
    assert {a["name"] for a in down} == {"the best bower", "the small bower"}
    for a in down:
        assert a["scope_fathoms"] == pytest.approx(down[0]["scope_fathoms"], rel=0.2)
    assert len(events(w, "ship.anchored")) == 2  # the second let go is a line of its own
    assert w.readings.words("anchor").startswith("moored with two anchors; down, riding by")
    assert w.readings["anchor"]["moored"] is True
    # moored, she will not get under way nor moor again
    e = w.submit("get under way")
    assert e.kind == "order.rejected" and "unmoor first" in e.text
    e = w.submit("moor")
    assert e.kind == "order.rejected" and "moored already" in e.text
    w.run(3600)
    assert w.at_anchor and not events(w, "anchor.dragging")
    e = w.submit("unmoor")
    assert e.kind == "order.accepted"
    w.run(1)
    assert events(w, "evolution.started")[-1].text.startswith("Unmoor ship! Bring to on the ")
    unmoored = run_until(w, "ship.unmoored", 60)
    assert (
        unmoored.text.startswith("Unmoored: the ") and "riding at single anchor by" in unmoored.text
    )
    down = [a for a in w.readings.value("ground_tackle")["anchors"] if a["state"] == "down"]
    assert len(down) == 1 and w.at_anchor and w.readings["anchor"]["moored"] is False
    e = w.submit("unmoor")
    assert e.kind == "order.rejected"
    # at sea, in words
    e = world_at(OFF_THE_LIZARD).submit("moor")
    assert e.kind == "order.rejected" and "come to an anchor first" in e.text


def test_a_kedge_is_laid_out_by_the_boat_to_the_bearing_given():
    w = at_anchor_in(CARRICK_ROAD)
    e = w.submit("lay out a kedge to the NE")
    assert e.kind == "order.accepted"
    w.run(1)
    assert events(w, "evolution.started")[-1].text == (
        "Hoist out the launch; the kedge and a hawser into her."
    )
    assert w.readings["boat"]["away"] and "kedge" in w.readings.words("boat")
    e2 = w.submit("send the boat ashore")
    assert e2.kind == "order.rejected" and "away" in e2.text
    kedged = run_until(w, "ship.kedged", 60)
    assert (
        kedged.text.startswith("The kedge laid out ") and "to the NE by the launch" in kedged.text
    )
    kedge = next(
        a for a in w.readings.value("ground_tackle")["anchors"] if a["name"] == "the kedge"
    )
    assert kedge["state"] == "down"
    assert not w.readings["boat"]["away"]
    # the kedge lies to the north-east of her
    tackle = w.ship.extra["ground_tackle"]
    anchor = next(a for a in tackle.anchors if a.kind == "kedge")
    dx, dy = anchor.ground_x - w.ship.dyn.x, anchor.ground_y - w.ship.dyn.y
    bearing = math.degrees(math.atan2(dx, dy)) % 360.0
    assert 20.0 < bearing < 70.0, bearing
    assert "fathoms" in kedged.text
    # the time is the boat's: hoist out, sling, pull out at four knots, back, hoist in
    assert kedged.tick - e.tick >= 900
    e = w.submit("lay out a kedge")
    assert e.kind == "order.rejected" and "the kedge is down" in e.text


# ---------------------------------------------------------------------------
# The boat, the market, the yard and the crew pool
# ---------------------------------------------------------------------------


def test_a_boat_order_that_comes_to_nothing_leaves_her_at_the_booms_and_one_away_is_not_belayed():
    """Package 45c, item 6 (the owner's note 3 of gate m6a-2, "the ghosted boat"): the boat
    ordered ashore as the ship came to, her work belayed before she left the side (or
    refused or failed when its turn came), was left "hoisting out" for ever, every boat order
    after it refused as "away already". The boat's state now goes with her work: she is at
    the booms again, said in words, and may be sent again; and a boat already away is no
    work of the deck's to belay, so that she cannot vanish from the water."""
    w = at_anchor_in(CARRICK_ROAD)
    e = w.submit("send the boat ashore")
    assert e.kind == "order.accepted" and w.dealings.boat.away
    w.run(30)
    e = w.submit("belay all work")
    assert e.kind == "work.belayed"
    w.run(60)
    stood = events(w, "boat.stood_down")
    assert not w.dealings.boat.away and len(stood) == 1
    assert "was not sent away for the prices and what news there is" in stood[0].text
    assert stood[0].text.endswith("she is at the booms. Send her again when you please.")
    e = w.submit("send the boat ashore")
    assert e.kind == "order.accepted"
    run_until(w, "boat.away", 20)
    e = w.submit("belay all work")
    assert e.kind == "order.rejected" and "The boat is away from the ship on her errand" in e.text
    assert w.dealings.boat.away
    run_until(w, "boat.alongside", 240)
    assert not w.dealings.boat.away and len(events(w, "boat.stood_down")) == 1


def test_the_boat_sent_while_all_hands_bring_her_to_waits_for_them_and_goes():
    """Package 45c, item 6, the owner's own case (`m6a-real-voyage-guernsey.json`, replayed
    to 212700 on the tree before: 'Send the boat ashore with the purser' at 209444 waited
    for hands while all hands brought her to an anchor, was belayed with no line when the
    anchoring ended, as the sail work held then is, and the launch stood "hoisting out" to
    the end of the game). The boat's errand waits on through the anchoring and goes. Its waiting
    line names the work by the one road for its name (the lead's last list of 2026-11-14, 9): "Not
    hands enough on deck to send the boat; ...", where 20a8e2e3 said "to send boat", the id."""
    w = world_at(CARRICK_ROAD, heading=200.0, speed=2.0)
    w.run(30)
    e = w.submit("bring her to an anchor")
    assert e.kind == "order.accepted"
    run_until(w, "ship.anchored", 20)
    e = w.submit("send the boat ashore")
    assert e.kind == "order.accepted" and w.dealings.boat.away
    w.run(5)
    waits = [x.text for x in events(w, "evolution.waiting") if "send the boat" in x.text]
    assert waits == ["Not hands enough on deck to send the boat; the hands are coming to anchor."]
    away = run_until(w, "boat.away", 90)
    assert away.text.startswith("The launch away for ")
    assert not events(w, "boat.stood_down")


def test_the_boats_errand_ashore_brings_the_prices_off_and_the_orders_refuse_in_words_otherwise():
    at_sea = world_at(OFF_THE_LIZARD)
    for order in (
        "send the boat ashore",
        "buy ten tons of tin",
        "sell ten tons of tin",
        "take in water",
    ):
        e = at_sea.submit(order)
        assert e.kind == "order.rejected" and "not in port" in e.text, order
    assert "The prices: no prices are known" in at_sea.submit("the prices").text
    under_way = world_at(FALMOUTH_OUTER, heading=0.0, speed=3.0)
    e = under_way.submit("send the boat ashore")
    assert e.kind == "order.rejected" and "bring her to an anchor in Falmouth's roads" in e.text
    w = at_anchor_in(CARRICK_ROAD, ship=SCHOONER, heading=250.0, cargo={"purse_pounds": 500.0})
    assert w.readings.words("boat") == "the long-boat at the booms"
    e = w.submit("buy ten tons of tin")
    assert e.kind == "order.rejected" and "send the boat ashore first" in e.text
    e = w.submit("send the boat ashore with the mate")
    assert e.kind == "order.accepted" and w.dealings.boat.errand == "person"
    w.run(1)
    assert events(w, "evolution.started")[-1].text == (
        "Away the long-boat's crew! Hoist out the long-boat."
    )
    mate = w.people.find("the mate")
    assert mate is not None and not mate.aboard and mate.where == "boat"
    assert w.people.state_words(mate) == "in the boat"
    e = w.submit("send for the mate")
    assert e.kind == "order.rejected"
    away = run_until(w, "boat.away", 10)
    assert (
        away.text
        == f"The long-boat away for the quay at Falmouth with {mate.name}, for the prices and "
        "what news there is."
    )
    assert w.readings["boat"]["away"]
    assert (
        w.readings.words("boat")
        == "the long-boat away for the prices and what news there is, pulling for the shore"
    )
    run_until(w, "boat.ashore", 60)
    assert mate.where == "shore" and w.people.state_words(mate) == "ashore"
    back = run_until(w, "boat.alongside", 120)
    pull_m = w.dealings.to_shore_m(w.dealings.ports["falmouth"])
    pull_s = pull_m / units.knots_to_ms(PT.BOAT_PACE_KN)
    assert back.tick - away.tick == pytest.approx(
        2 * pull_s + PT.BOAT_ASHORE_S["person"] + PT.BOAT_HOIST_IN_S, abs=120
    )
    assert mate.aboard and mate.where == "deck"
    assert events(w, "person.came")[-1].text == f"{mate.name} came aboard from the boat."
    prices = events(w, "market.prices")[0]
    assert prices.text.startswith("The mate's list of the prices at Falmouth is aboard: tin £")
    assert prices.tick == back.tick
    listed = w.readings["prices"]
    assert listed["port"] == "falmouth" and listed["prices"]["tin"] == 120.0
    assert listed["prices"]["brandy"] == 300.0  # French brandy at war, 200 by the half
    assert w.submit("the prices").text.startswith("The prices: at Falmouth (10 June")
    assert w.papers.page("the price list").lines[0].startswith("Prices at Falmouth, 10 June")
    assert not w.readings["boat"]["away"] and not w.people.find("the pilot")
    # the hold and the purse bound the bargain
    e = w.submit("buy two hundred tons of tin")
    assert e.kind == "order.rejected" and "room in the hold for 112 tons" in e.text
    e = w.submit("buy ten tons of tin")
    assert e.kind == "order.rejected" and "the purse holds £500" in e.text
    e = w.submit("buy ten tons of tea")
    assert e.kind == "order.rejected" and "market has no tea" in e.text
    e = w.submit("sell ten tons of tin")
    assert e.kind == "order.rejected" and "The hold has 0 tons of tin" in e.text
    e = w.submit("buy three tons of coal")
    assert e.kind == "market.bargain" and e.data["sum_pounds"] == 6.0
    assert w.purse.pounds == 494.0
    e = w.submit("sell ten tons of tin")
    assert e.kind == "order.rejected" and "is away" in e.text
    assert w.readings.words("boat").startswith("the long-boat away for the goods bought")
    bought = run_until(w, "market.bought", 180)
    assert bought.text.startswith("3 tons of coal hoisted in and struck down into the hold")
    assert w.hold.goods == {"coal": 3.0}
    assert w.readings.words("manifest").startswith("3 tons of coal; room for 109 tons")
    assert w.readings.words("purse").startswith("£494")
    e = w.submit("sell three tons of coal")
    assert e.kind == "market.bargain" and w.hold.goods == {} and w.purse.pounds == 500.0


def test_the_yard_supplies_by_demand_at_plymouth_and_the_chandlers_at_a_price_at_falmouth():
    plymouth = at_anchor_in(THE_SOUND, heading=180.0, cargo={"purse_pounds": 100.0})
    assert plymouth.dealings.in_port() is plymouth.ports.ports["plymouth"]
    before = booms(plymouth.ship).counts.get("topmast", 0)
    e = plymouth.submit("demand a topmast from the yard")
    assert e.kind == "yard.demanded" and e.data["cost_pounds"] == 0 and e.data["hours"] == 8
    assert e.text.startswith(
        "Demanded a spare topmast by demand on the King's yard, surveyed and vouched at Plymouth"
    )
    assert plymouth.purse.pounds == 100.0
    plymouth.run(8 * 3600 - 60)
    assert not events(plymouth, "yard.done")
    plymouth.run(60)
    done = events(plymouth, "yard.done")
    assert (
        len(done) == 1 and done[0].text == "A spare topmast came off and was got in on the booms."
    )
    assert booms(plymouth.ship).counts["topmast"] == before + 1
    written = events(plymouth, "paper.written")[-1]
    assert written.text.startswith("The booms' list written up by the boatswain")
    # water and provisions by the quantity, into the purser's books
    water0 = plymouth.stores.water_tons
    e = plymouth.submit("take in twenty tons of water")
    assert e.kind == "yard.demanded" and e.data["quantity"] == 20 and e.data["hours"] == 2.0
    plymouth.run(2 * 3600)
    assert plymouth.stores.water_tons == water0 + 20
    assert "20 tons of water came off" in events(plymouth, "yard.done")[-1].text
    assert "the purser's books" in events(plymouth, "paper.written")[-1].data["paper"]
    e = plymouth.submit("take in provisions for ten days")
    assert e.kind == "yard.demanded" and e.data["cost_pounds"] == 0
    e = plymouth.submit("demand a mainmast from the yard")
    assert e.kind == "order.rejected" and "has no mainmast; it supplies" in e.text
    falmouth = at_anchor_in(CARRICK_ROAD, cargo={"purse_pounds": 100.0})
    e = falmouth.submit("demand a topmast from the yard")
    assert e.kind == "yard.demanded" and e.data["cost_pounds"] == 40.0
    assert "from the chandlers for £40 at Falmouth" in e.text and falmouth.purse.pounds == 60.0
    e = falmouth.submit("buy a suit of sails from the chandlers")
    assert e.kind == "order.rejected" and "the purse holds £60" in e.text
    poor = at_anchor_in(CARRICK_ROAD, cargo={"purse_pounds": 10.0})
    e = poor.submit("demand a topmast from the yard")
    assert e.kind == "order.rejected" and "costs £40 and the purse holds £10" in e.text
    # at Brest, hostile to the English, the yard will not serve her
    brest = at_anchor_in(THE_RADE_INNER, heading=250.0)
    e = brest.submit("demand a topmast from the yard")
    assert e.kind == "order.rejected" and "Brest is hostile to her" in e.text


def test_hands_enter_from_the_pool_at_a_bounty_and_muster_into_the_crew_by_the_boat():
    w = at_anchor_in(CARRICK_ROAD, cargo={"purse_pounds": 100.0})
    crew = w.ship.extra["crew"]
    n0 = crew.complement
    e = w.submit("enter four able seamen")
    assert e.kind == "crew.entering"
    assert e.data["n"] == 4 and e.data["bounty_pounds"] == 12.0
    assert e.text == "Entered 4 able at Falmouth at £3 bounty each; they come off in 12 hours."
    assert w.purse.pounds == 88.0 and w.dealings.ports["falmouth"].crew_pool["able"]["hands"] == 0
    e = w.submit("enter two able seamen")
    assert e.kind == "order.rejected" and "No able hands are to be had at Falmouth" in e.text
    e = w.submit("enter ten landsmen")
    assert e.data["n"] == 10 and e.data["bounty_pounds"] == 10.0
    e = w.submit("enter six landsmen")
    assert e.data["n"] == 2 and "(6 asked; Falmouth has no more)" in e.text
    e = w.submit("enter three midshipmen")
    assert e.kind == "order.rejected" and "not a rating hands enter at" in e.text
    w.run(6 * 3600)
    entered = events(w, "crew.entered")
    assert len(entered) == 2 and all(
        "landsmen from Falmouth, come off in the boat" in x.text for x in entered
    )
    assert crew.complement == n0 + 12
    w.run(6 * 3600)
    entered = events(w, "crew.entered")
    assert len(entered) == 3 and entered[-1].text.startswith("Entered 4 able seamen from Falmouth")
    assert crew.complement == n0 + 16 and entered[-1].data["names"]
    names = entered[-1].data["names"]
    assert len(set(s.name for s in crew.sailors)) == len(crew.sailors)
    assert all(crew.by_id[s.id].rating.value == "able" for s in crew.sailors[-4:])
    # the same seed and the same orders, the same names: the recruits' stream is its own
    again = at_anchor_in(CARRICK_ROAD, cargo={"purse_pounds": 100.0})
    for order in ("enter four able seamen", "enter ten landsmen", "enter six landsmen"):
        again.submit(order)
    again.run(12 * 3600)
    assert events(again, "crew.entered")[-1].data["names"] == names


# ---------------------------------------------------------------------------
# Determinism and the checkpoint
# ---------------------------------------------------------------------------


def test_the_port_is_a_function_of_the_seed_and_a_checkpoint_mid_errand_resumes_it(tmp_path):
    from freesail.core import replay

    def voyage():
        w = at_anchor_in(CARRICK_ROAD, ship=SCHOONER, heading=250.0, cargo={"purse_pounds": 500.0})
        w.submit("send the boat ashore")
        w.run(600)
        return w

    a, b = voyage(), voyage()
    assert a.log.digest() == b.log.digest()
    assert a.readings["boat"] == b.readings["boat"]
    path = replay.write_checkpoint(a, tmp_path / "port.ckpt")
    _, c = replay.read_checkpoint(path)
    assert c.readings["boat"] == a.readings["boat"] and c.dealings.boat.away
    for w in (a, c):
        run_until(w, "boat.alongside", 120)
        w.submit("buy three tons of coal")
        run_until(w, "market.bought", 180)
    assert a.log.digest() == c.log.digest()
    assert a.readings["prices"] == c.readings["prices"] and c.hold.goods == {"coal": 3.0}
    # the pilot's name is the people's stream: the same at the same seed, and the
    # lookout's stream untouched by the cutter (the pinned passages' ticks stand)
    p1 = world_at(SOUTH_OF_FALMOUTH, heading=0.0, speed=4.0)
    p2 = world_at(SOUTH_OF_FALMOUTH, heading=0.0, speed=4.0)
    for w in (p1, p2):
        w.submit(TAKE_THE_PILOT)
        w.submit("set plain sail")
        run_until(w, "port.pilot_aboard", 150)
    assert p1.dealings.pilot.name == p2.dealings.pilot.name
    assert p1.log.digest() == p2.log.digest()


# ---------------------------------------------------------------------------
# Package 35b: St Mary's and Roscoff, two files and a patch on 35's machinery
# ---------------------------------------------------------------------------

CUTTER = "data/ships/cutter.yaml"
BRASSE_M = 1.624  # tools/build_charts.py BRASSE_M, the study's unverified brasse
ROSCOFF_DATUM_M = 1.3  # the Roscoff override's correction (SHOM's BMVE as T §1 quotes it)
# St Mary's Sound from the south-east with an easterly wind (Imray 1874 p. 105: the Road
# "an excellent roadstead in easterly gales"), and the western passage of the Isle of Bas
# from the west with the south-westerly of the other tests (Faden 1793: "the western
# passage is easier than the eastern")
ST_MARYS_IN = [(49.9025, -6.3335), (49.9240, -6.3335)]
BATZ_IN = [(48.7362, -4.0480), (48.7356, -4.0170)]


def _yaml(path):
    import yaml

    return yaml.safe_load(open(path, encoding="utf-8"))


def stand_in(world, waypoints, minutes=240, until="ship.anchored"):
    """Sail her by the waypoints, the helm ordered in degrees once a minute as the
    bearing moves, and come to an anchor at the last; the anchor's line is returned (or the
    line of the kind `until` names, as the let-go refused)."""
    from freesail.world.geo import Position, bearing_and_distance

    points = [Position(lat, lon) for lat, lon in waypoints]
    k, course = 0, None
    for _ in range(minutes):
        brg, d = bearing_and_distance(world.position, points[k])
        if k == len(points) - 1 and d < 200.0:
            assert world.submit("come to an anchor").kind == "order.accepted"
            return run_until(world, until, 30)
        if d < 150.0 and k < len(points) - 1:
            k += 1
            continue
        want = round(brg) % 360
        if course is None or abs((want - course + 180) % 360 - 180) >= 4:
            world.submit(f"steer {want}")
            course = want
        world.run(60)
    raise AssertionError(f"she did not reach the road in {minutes} minutes")


def test_st_marys_is_a_file_on_the_scilly_patch_with_the_isles_produce_and_no_yard():
    """St Mary's Road as the anchorage (the chart's feature, White's four and five fathoms
    on loose sand), the Pool off Hugh Town as the mooring for small craft, the mouth of
    St Mary's Sound as the outer road; the isles' produce for a market and no spars; the
    gig the file says comes off (which 35's machinery does not read: the fault reported)."""
    w = world_at(OFF_THE_LIZARD)
    port = w.dealings.ports["st-marys"]
    assert port.name == "St Mary's" and port.nation == "britain"
    assert "White 1835 pp. 13-17" in port.source and "Imray 1874 pp. 104-108" in port.source
    assert port.anchorage.feature_id == "st-marys-road" and port.anchorage.name == "St Mary's Road"
    assert port.anchorage.depth_words == "five fathoms" and "loose sand" in port.anchorage.bottom
    assert port.shore.feature_id == "hugh-town" and port.shore.name == "the quay at Hugh Town"
    assert port.mooring.name == "the Pool off Hugh Town" and port.mooring.deep_draught_ft == 9
    # the frigate and the schooner lie in the Road, the cutter in the Pool
    assert port.mooring_for(units.feet_to_m(15.0)) is port.anchorage
    assert port.mooring_for(units.feet_to_m(8.5)) is port.mooring
    # each place is the chart's water, the quay the island's land
    for spot in (port.outer_road, port.anchorage, port.mooring):
        assert w.chart.depth_at(spot.position) > 2.0, spot.name
    assert w.chart.depth_at(port.shore.position) < 0.0
    assert port.pilot.words["marks"].startswith("Bring the Great Minalto directly in one")
    assert port.pilot.cruising_nm == 8 and not port.pilot.by_night
    # the isles' produce, no spars, no sails; every price says where it comes from
    assert {"kelp", "salt fish", "potatoes", "barley"} <= set(port.market.goods)
    assert set(port.dockyard.items) == {"cordage", "water", "provisions"}
    raw = _yaml(PT.PORTS_DIR / "st-marys.yaml")
    for good in raw["market"]["goods"]:
        assert "memory" in good["note"] or "judgement" in good["note"], good["good"]
    assert raw["pilot"]["vessel"]["kind"] == "a gig"
    assert raw["pilot"]["cutter"] == CUTTER  # the stand-in while the machinery reads no vessel


def test_the_pilot_boards_from_seaward_and_the_frigate_anchors_in_st_marys_road():
    """Seed 7, the frigate standing in from the south-east of Peninnis for St Mary's Sound
    with the wind at ESE: the pilot's boat is sighted, hails, and the pilot boards with his
    port's words; she runs up the Sound and comes to an anchor in the Road, in port."""
    w = world_at({"lat_deg": 49.885, "lon_deg": -6.300}, heading=309.0, speed=4.0, wind=120.0)
    w.submit(TAKE_THE_PILOT)
    w.submit("set plain sail")
    anchored = stand_in(w, ST_MARYS_IN)
    sails = [e for e in events(w, "lookout.sighting") if e.data.get("seen_as") == "sail"]
    hail = events(w, "port.pilot_hail")[0]
    aboard = events(w, "port.pilot_aboard")[0]
    assert sails and sails[0].tick < hail.tick < aboard.tick < anchored.tick
    assert sails[0].text.startswith("Sail ho!")
    assert hail.text.startswith("The gig hailed: a pilot for St Mary's")
    pilot = w.dealings.pilot
    assert pilot is not None and pilot.port == "st-marys"
    assert pilot.name.removeprefix("Mr ") in w.dealings.ports["st-marys"].pilot.names
    # the port's file says a gig, which 36 reads (`pilot.vessel`)
    assert aboard.text == (
        f"The pilot, {pilot.name} of St Mary's, came aboard from the gig to pilot her in."
    )
    said = events(w, "port.pilot_words")[0].text
    assert said.startswith("The pilot says: Strangers do not attempt the harbours of Scilly")
    assert "Hangman Island its own breadth open north of the Nut Rock" in said
    assert "High water at St Mary's about" in said
    assert anchored.text.startswith("The best bower let go in ")
    w.run(900)
    assert w.at_anchor and w.dealings.in_port() is w.dealings.ports["st-marys"]
    assert w.readings.words("port").startswith("at anchor in St Mary's, St Mary's Road")
    assert not events(w, "ship.aground")


# The road of the Isle of Bas holds Bellin's three brasses at low water of springs, 3.6 m at
# the chart's datum since package 147's step 4 (6.2 m before, the sheet's low water added
# where it is taken off: fault 130), kept by the owner's word of 2026-12-19. Its master lets
# go with a fathom under her keel at low water by his own tide: the schooner (3.3 m) has it on
# the neaps and not at the springs. The test's day was 10 June 1805: she rounds to in the road's
# 3.6 m, the day's low water 2.3 m over the datum, 5.9 m under her at low water by the world's
# tide; her master reckons a fall of 3.85 m where it is 0.66 (his tide, not the place), so 1.5
# fathoms, 2.7 m, short of her eleven feet and a fathom: refused since step 4; before it, let go
# "in five fathoms" in 6.2 m. It is now the 21st, the neaps (low water 3.3 m), in the road's
# 3.6 m, let go "in five fathoms and a half" (the 7th rounds to east of the patch, in the modern
# grid's 6.4 m: not the road's water, not taken); and the springs of the 28th (low water 0.9 m,
# 4.0 m under her at low water by the world's tide) pin the refusal in the master's words.
BATZ_NEAPS = datetime(1805, 6, 21, 10, 0)
BATZ_SPRINGS = datetime(1805, 6, 28, 10, 0)


def test_the_pilot_boards_a_neutral_off_the_isle_of_bas_and_she_anchors_in_the_road():
    """Seed 7, the American schooner standing in from the west for the western passage of
    the Isle of Bas at the neaps: the Roscoff pilot boards (her colours no bar at a French
    port) and she comes to an anchor in the road under the island, in the patch's depth."""
    w = world_at(
        {"lat_deg": 48.736, "lon_deg": -4.17},
        ship=SCHOONER,
        heading=90.0,
        speed=4.0,
        start=BATZ_NEAPS,
    )
    w.submit(TAKE_THE_PILOT)
    w.submit("set plain sail")
    anchored = stand_in(w, BATZ_IN)
    aboard = events(w, "port.pilot_aboard")[0]
    pilot = w.dealings.pilot
    assert pilot is not None and pilot.port == "roscoff"
    assert aboard.text == (
        f"The pilot, {pilot.name} of Roscoff, came aboard from the boat to pilot her in "
        "(American colours being no bar at Roscoff)."
    )
    assert aboard.data["stance"] == "neutral" and aboard.tick < anchored.tick
    said = events(w, "port.pilot_words")[0].text
    assert said.startswith("The pilot says: The western passage is the easier.")
    assert "Lavandière" in said and "Couillon" in said
    assert "The Lavandière" in " ".join(e.text for e in events(w, "lookout.sighting"))
    # package 37f: the line says the scope it will veer as the anchor goes (on 10 June before
    # step 4: "in five fathoms; veering to twenty-six fathoms")
    assert anchored.text == (
        "The best bower let go in five fathoms and a half; veering to twenty-nine fathoms, "
        "five times the depth."
    )
    w.run(900)
    assert w.at_anchor and w.dealings.in_port() is w.dealings.ports["roscoff"]
    assert w.readings.words("port").startswith(
        "at anchor in Roscoff, the road of the Isle of Bas; the port neutral to the Americans"
    )
    assert not events(w, "ship.aground")


def test_at_the_springs_the_master_will_not_let_go_in_the_road_of_bas_for_the_schooner():
    """Package 147, step 4 (the owner's word of 2026-12-19, Bellin's depth kept): the same
    schooner at the springs of 28 June 1805. Her master casts the lead before the let-go and,
    by his own tide, finds less than a fathom under her eleven feet at low water: he refuses in
    his words, and no anchor goes."""
    w = world_at(
        {"lat_deg": 48.736, "lon_deg": -4.17},
        ship=SCHOONER,
        heading=90.0,
        speed=4.0,
        start=BATZ_SPRINGS,
    )
    w.submit(TAKE_THE_PILOT)
    w.submit("set plain sail")
    refused = stand_in(w, BATZ_IN, until="evolution.failed")
    assert events(w, "port.pilot_aboard") and not events(w, "ship.anchored")
    assert refused.text == (
        "Could not come to an anchor: the lead gives two fathoms and a half; by the master's "
        "tide two fathoms and a half at low water, and she draws 11 feet; too little water to "
        "let go in."
    )


def test_roscoff_is_hostile_to_british_colours_and_closed_in_the_pilots_words_by_an_order():
    """The nations table makes Roscoff hostile to a British ship in June 1805: the cutter
    standing in under British colours is met by no pilot, and at anchor in the road every
    port order is refused in words. A port's order closing it (truth 70's form) refuses
    the American in the pilot's words. The brief's 'closed to Britain' cannot be had while
    the table says war (a closure never outranks a war: tests/test_nations.py); reported."""
    cutter = world_at({"lat_deg": 48.736, "lon_deg": -4.10}, ship=CUTTER, heading=90.0, speed=4.0)
    assert cutter.dealings.ship_nation == "britain"
    assert cutter.dealings.stance(cutter.ports.ports["roscoff"]) == "hostile"
    cutter.submit("set plain sail")
    cutter.run(3600)
    assert not cutter.vessels.active() and not events(cutter, "port.pilot_hail")
    assert "the port hostile to the English" in cutter.readings.words("port")
    riding = at_anchor_in({"lat_deg": 48.7356, "lon_deg": -4.0170}, ship=CUTTER, heading=250.0)
    assert riding.dealings.in_port() is riding.ports.ports["roscoff"]
    for order, words in (
        ("send the boat ashore", "Roscoff is hostile to her; a boat sent in would be taken."),
        ("buy ten tons of brandy", "Roscoff is hostile to her; there is no trading there."),
        ("demand a topmast from the yard", "Roscoff is hostile to her; the yard will not serve"),
        ("enter two able seamen", "Roscoff is hostile to her; no hands will enter."),
    ):
        e = riding.submit(order)
        assert e.kind == "order.rejected" and words in e.text, order
    closed = world_at(
        {"lat_deg": 48.736, "lon_deg": -4.17},
        ship=SCHOONER,
        heading=90.0,
        speed=4.0,
        ports={"roscoff": {"closed_to": ["united-states"]}},
    )
    closed.submit("set plain sail")
    refused = run_until(closed, "port.pilot_refused", 120)
    assert refused.text.startswith(
        "The pilot hailed from the boat: Roscoff is closed to the Americans by the port's "
        "order; you will get no pilot here"
    )
    assert closed.dealings.pilot is None and refused.data["stance"] == "closed"


def test_the_price_lists_are_the_files_and_the_rules_table_moves_them():
    """The two markets are the port files' figures moved by 35's rules: St Mary's brandy
    and Roscoff's English tin by the war, the kelp by the season; the boat brings St Mary's
    list off and the purser's paper says it; the yard has no spar to give there."""
    w = at_anchor_in({"lat_deg": 49.9250, "lon_deg": -6.3300}, cargo={"purse_pounds": 100.0})
    assert w.dealings.in_port() is w.dealings.ports["st-marys"]
    assert w.submit("send the boat ashore").kind == "order.accepted"
    prices = run_until(w, "market.prices", 120)
    assert prices.text.startswith(
        "The purser's list of the prices at St Mary's is aboard: kelp £4 10s, salt fish £20"
    )
    listed = w.readings["prices"]["prices"]
    raw = {g["good"]: g for g in _yaml(PT.PORTS_DIR / "st-marys.yaml")["market"]["goods"]}
    assert listed["kelp"] == raw["kelp"]["price"] * raw["kelp"]["season"][6]  # June's 0.9
    assert listed["brandy"] == raw["brandy"]["price"] * PT.WAR_FACTOR  # French, at war
    assert listed["potatoes"] == 5.0 and listed["barley"] == raw["barley"]["price"]
    assert w.papers.page("the price list").lines[0].startswith("Prices at St Mary's, 10 June")
    e = w.submit("demand a topmast from the yard")
    assert e.kind == "order.rejected" and "has no topmast; it supplies cordage, water" in e.text
    e = w.submit("take in twenty tons of water")
    assert e.kind == "yard.demanded" and "from the chandlers for £2 at St Mary's" in e.text
    e = w.submit("buy ten tons of turnips")
    assert e.kind == "order.rejected" and "St Mary's market has no turnips" in e.text
    # Roscoff's trade for the Cornish run, priced by judgement and saying so
    roscoff = w.dealings.ports["roscoff"]
    when = datetime(1805, 6, 10)
    for good in ("brandy", "geneva", "rum", "tea", "tobacco"):
        assert "judgement" in roscoff.market.goods[good].note, good
        assert roscoff.market.price(good, when, w.nations, "france") == (
            roscoff.market.goods[good].price
        )
    assert roscoff.market.price("tin", when, w.nations, "france") == 170 * PT.WAR_FACTOR
    assert "Faden" in roscoff.market.goods["rum"].note


def test_the_roscoff_patch_gives_the_sheets_depths_and_cites_its_sheet_in_the_manifest():
    """The override's depths where Bellin's sheet gives them (brasses at low water springs
    with Roscoff's datum correction), the harbour drying, the town and the Isle Verte land
    again, in a level-3 harbour group the tool rebuilt; the manifest names the sheet, the
    control points and the correction, and every source an allowed licence."""
    import importlib.util
    from pathlib import Path

    from freesail.world.chart import load_chart, load_manifest
    from freesail.world.geo import Position

    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("build_charts", root / "tools/build_charts.py")
    tool = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = tool  # the dataclasses look their module up here
    spec.loader.exec_module(tool)
    assert tool.BRASSE_M == BRASSE_M
    chart = load_chart("channel-west")
    road, channel = Position(48.7356, -4.0160), Position(48.7360, -4.0250)
    # a sounding at the sheet's low water, which stands ROSCOFF_DATUM_M over the chart's
    # datum, lies that much less deep at the datum (package 147, step 4: fault 130; old:
    # + ROSCOFF_DATUM_M, the road 6.2 m and the channel 11.0 m, now 3.6 and 8.4)
    assert chart.depth_at(road) == pytest.approx(3 * BRASSE_M - ROSCOFF_DATUM_M, abs=0.05)
    assert chart.depth_at(channel) == pytest.approx(6 * BRASSE_M - ROSCOFF_DATUM_M, abs=0.05)
    harbour = Position(48.7249, -3.9798)
    assert chart.depth_at(harbour) == pytest.approx(-(BRASSE_M + ROSCOFF_DATUM_M), abs=0.05)
    assert chart.depth_at(Position(48.7265, -3.9870)) == pytest.approx(-12.0, abs=0.05)
    assert chart.depth_at(Position(48.7309, -3.9867)) == pytest.approx(-10.0, abs=0.05)
    assert chart.levels[0].tile_at(road.lat_deg, road.lon_deg).level == 3
    # the road's feature says the water it holds at the datum (step 4; old: 3 fathoms,
    # Faden's and La Barre's words, not the sheet's)
    assert chart.feature("batz-road").depth_fathoms == 2
    for fid in ("roscoff-church", "ile-verte-roscoff", "la-lavandiere", "batz-western-entrance"):
        f = chart.feature(fid)
        assert f is not None and ("Bellin 1764" in f.source or "Faden 1793" in f.source), fid
    manifest = load_manifest()
    region = manifest["regions"]["channel-west"]
    assert region["harbours"]["roscoff"] == tool.REGIONS["channel-west"]["harbours"]["roscoff"]
    assert any(t.get("harbour") == "roscoff" for t in region["tiles"]["3"])
    record = next(r for r in region["overrides"] if r["file"].endswith("roscoff.yaml"))
    assert record["sheet"].startswith("Bellin 1764") and record["units"] == "brasses"
    assert record["datum_above_chart_datum_m"] == ROSCOFF_DATUM_M
    assert record["datum_above_sure"] == "AT SECOND HAND"
    # nine since the step after the gate laid the road to Bellin's second sounding; eight since
    # package 147's step 2b-ii gave Bloscon's port back to water, the castle of
    # the Taureau its rock and the Pierre Blanche its head, five before
    assert len(record["control_points"]) >= 5 and record["patches"] == 9
    for sid, s in manifest["sources"].items():
        assert s["licence"] in tool.ALLOWED_LICENCES, sid
    patches, _ = tool.load_overrides("channel-west")
    for p in (p for p in patches if p.override == "roscoff"):
        assert "Bellin 1764" in p.source, p.name


def test_a_yard_purchase_at_a_port_without_the_item_gets_the_yards_refusal_not_the_markets():
    """35b's finding: 'buy a suit of sails from the chandlers' at St Mary's, whose chandlers
    keep no sails, fell through to the market with the words garbled; it is the yard's
    refusal, naming what the yard supplies (the lead, 2026-10-02)."""
    w = at_anchor_in({"lat_deg": 49.925, "lon_deg": -6.325})  # St Mary's Road
    e = w.submit("buy a suit of sails from the chandlers")
    assert e.kind == "order.rejected"
    assert (
        "The yard at St Mary's has no suit of sails; it supplies cordage, water, provisions."
        in e.text
    )
    e = w.submit("buy a topmast")
    assert e.kind == "order.rejected" and "has no topmast" in e.text


def test_the_pilots_hails_are_notable_lines():
    """Package 37d (the review of gate 5c's playtests, 8.2 item 13): the boat's hail and
    the pilot's own asking for sail to be shortened are notable, where at routine
    severity they were rolled up and woke no station."""
    from freesail.core.events import Severity

    w = world_at(SOUTH_OF_FALMOUTH, heading=0.0, speed=4.0)
    w.submit(TAKE_THE_PILOT)
    w.submit("set plain sail")
    run_until(w, "port.pilot_aboard", 150)
    hails = events(w, "port.pilot_hail")
    assert hails and all(e.severity is Severity.NOTABLE for e in hails)


def test_two_bargains_in_one_order_are_struck_together_and_the_boat_goes_once():
    """Package 37l (game 10: `buy 20 tons of salt fish and 8 tons of pilchards` was read as
    one cargo named "salt fish and 8 pilchards"): several bargains in one order are each
    read, weighed together against the hold and the purse, and struck together, the boat
    sent once for them all; one that cannot be struck refuses the order and nothing is
    paid."""
    w = at_anchor_in(CARRICK_ROAD, ship=SCHOONER, heading=250.0, cargo={"purse_pounds": 500.0})
    w.submit("send the boat ashore")
    run_until(w, "market.prices", 240)
    run_until(w, "boat.alongside", 240)
    refused = w.submit("buy 3 tons of coal and 2 tons of tea")
    assert refused.kind == "order.rejected" and "market has no tea" in refused.text
    assert w.purse.pounds == 500.0 and not w.dealings.boat.away
    e = w.submit("buy 3 tons of coal and 2 tons of pilchards")
    assert e.kind == "market.bargain", e.text
    assert e.text.startswith("Bought at Falmouth: 3 tons of coal at ")
    assert "; 2 tons of pilchards at " in e.text and "paid in all; the boat goes for it" in e.text
    assert [b["good"] for b in e.data["bargains"]] == ["coal", "pilchards"]
    assert w.dealings.boat.away
    run_until(w, "market.bought", 240)
    assert w.hold.goods == {"coal": 3.0, "pilchards": 2.0}
    assert len(events(w, "market.bought")) == 2


def test_belay_get_under_way_belays_the_work_by_the_orders_own_words():
    """Package 37l (game 10: `belay get under way` was refused; the work is called "getting
    under way" in the log): the order that started it names it."""
    w = at_anchor_in(FALMOUTH_OUTER)
    assert w.submit("get under way").kind == "order.accepted"
    w.run(30)
    e = w.submit("belay get under way")
    assert e.kind == "work.belayed", e.text
    assert e.text.startswith("Belayed getting under way")


# ---------------------------------------------------------------------------
# Package 37h: the pilot taken or declined at his hail, his boat in company, his
# warnings, his leaving and his fee (the review of gate 5c, G10; decisions 35 and 36)
# ---------------------------------------------------------------------------


def _hailed(w, minutes=150):
    hail = run_until(w, "port.pilot_hail", minutes)
    return hail, w.dealings._cutter()


def _cables(w, vessel):
    from freesail.world.geo import bearing_and_distance

    return bearing_and_distance(w.position, vessel.position)[1] / units.CABLE


def test_the_pilot_unanswered_keeps_company_hails_once_more_and_bears_away():
    """The owner's ruling of 7 October 2026: "The pilot may keep company, hail once more,
    and bear away." Hove to at the hail and never answered, the frigate is hailed again
    ten minutes later, and ten minutes after that the cutter bears away for her station,
    the line saying so; the boat kept company the while, and no pilot boarded."""
    w = world_at(SOUTH_OF_FALMOUTH, heading=0.0, speed=4.0)
    w.submit("set plain sail")
    hail, cutter = _hailed(w)
    assert hail.text == "The cutter hailed: a pilot for Falmouth, if you will take him."
    w.submit("heave to")
    assert w.readings.words("pilot") == (
        "no pilot aboard; the Falmouth cutter has hailed and waits for an answer ('take the "
        "pilot' or 'decline the pilot')"
    )
    apart = []
    for _ in range(25):
        w.run(60)
        if w.dealings.cutter_errand == "bring":
            apart.append(_cables(w, cutter))
    hails = events(w, "port.pilot_hail")
    gone = events(w, "port.pilot_gone")
    assert [e.tick - hail.tick for e in hails] == [0, PT.PILOT_HAIL_AGAIN_S]
    assert hails[1].text == (
        "The cutter hailed again: a pilot for Falmouth, if you will take him. Unanswered, she "
        "will bear away for the outer road."
    )
    assert [e.tick - hail.tick for e in gone] == [2 * PT.PILOT_HAIL_AGAIN_S]
    assert gone[0].text == (
        "The cutter bore away for the outer road, her hail unanswered; no pilot will come off "
        "from Falmouth for six hours."
    )
    # in company until she bore away, once she had closed from her hail at four cables
    assert apart and max(apart[3:]) <= 2.0
    assert not events(w, "port.pilot_aboard") and w.dealings.pilot is None
    assert w.dealings.declined_until["falmouth"] == gone[0].tick + int(PT.PILOT_AGAIN_H * 3600)
    assert cutter.plan[0][0] == "home"


def test_the_pilot_declined_at_his_hail_is_sent_back_and_no_pilot_comes():
    """`decline the pilot` (`we need no pilot`, `wave him off`): the boat bears away for
    her station at once and none comes off for six hours; afterwards `take the pilot` is
    refused in words that say why, and `hail the pilot` is no longer read as 'haul'."""
    w = world_at(SOUTH_OF_FALMOUTH, heading=0.0, speed=4.0)
    e = w.submit("hail the pilot")
    assert e.kind == "order.rejected" and "haul" not in e.text
    assert "There is no pilot to hail: no pilot's boat is in sight." in e.text
    w.submit("set plain sail")
    _hailed(w)
    e = w.submit("we need no pilot")
    assert e.kind == "port.pilot_answered" and e.text == (
        "Waved off the pilot: we need no pilot for Falmouth; the cutter bore away for the "
        "outer road; no pilot will come off from Falmouth for six hours."
    )
    w.submit("heave to")
    w.run(3600)
    assert not events(w, "port.pilot_aboard") and len(events(w, "port.pilot_hail")) == 1
    e = w.submit("take the pilot")
    assert e.kind == "order.rejected"
    assert "the Falmouth cutter bore away, and none comes off before" in e.text


def test_a_fast_ship_is_hailed_to_shorten_sail_and_the_boat_keeps_company_until_she_does():
    """He boards a ship under six knots within two cables, as package 35 had it; the
    frigate standing in at eight is hailed to shorten sail, `take the pilot` shortens it as
    the hail asks, and the cutter keeps company at her pace, saying what she waits for,
    until she is slow enough, instead of being left astern."""
    w = world_at(SOUTH_OF_FALMOUTH, heading=0.0, speed=4.0, wind_kn=22.0)
    w.submit("set plain sail")
    hail, cutter = _hailed(w)
    assert w.dealings._ground_speed_kn() > PT.PILOT_BOARDS_UNDER_KN
    assert hail.text == (
        "The cutter hailed: a pilot for Falmouth; shorten sail and he will come aboard."
    )
    assert hail.data["wants"] == "shorten sail"
    e = w.submit("take the pilot")
    assert e.text == (
        "Answered the cutter: we will take the pilot for Falmouth; shorten sail, as she asks."
    )
    w.run(5)  # the hands go to the sail at the next second
    taking_in = [x for x in w.log if x.kind.startswith("evolution.") and 0 <= x.tick - e.tick <= 5]
    assert taking_in  # the hands at the sail
    apart, fast = [], []
    for _ in range(60):
        w.run(60)
        if w.dealings.pilot is not None:
            break
        apart.append(_cables(w, cutter))
        fast.append(w.dealings._ground_speed_kn())
    aboard = events(w, "port.pilot_aboard")
    waits = events(w, "port.pilot_waits")
    assert aboard and waits and waits[0].tick < aboard[0].tick
    assert waits[0].text.startswith("The cutter keeps company: she cannot put the pilot aboard at")
    assert waits[0].text.endswith("knots, and waits for her to shorten sail or heave to.")
    assert max(fast) > PT.PILOT_BOARDS_UNDER_KN  # she stood on fast a while ...
    assert max(apart[2:]) <= 2.0  # ... and the boat kept company with her
    assert aboard[0].text.endswith("came aboard from the cutter to pilot her in.")


def test_hail_the_pilot_hails_his_boat_in_sight_and_takes_him():
    """`hail the pilot` with the cutter in sight and not yet within hail: the ship hails
    her, the pilot is taken, the boat closes and keeps company and he boards, the boat
    hailing nothing of her own."""
    w = world_at(SOUTH_OF_FALMOUTH, heading=0.0, speed=4.0)
    w.submit("set plain sail")
    for _ in range(30):
        w.run(60)
        if [e for e in events(w, "lookout.sighting") if e.data.get("seen_as") == "sail"]:
            break
    e = w.submit("hail the pilot")
    assert e.kind == "port.pilot_answered"
    assert e.text == "Hailed the cutter: we will take the pilot for Falmouth."
    aboard = run_until(w, "port.pilot_aboard", 90)
    assert aboard.tick > e.tick and not events(w, "port.pilot_hail")


def _pilot_aboard(w, port="falmouth"):
    from freesail.world.people import Person

    pilot = w.people.add(Person(f"pilot-{port}-1", "Mr Pascoe", "pilot", 0.9, port=port))
    w.dealings.pilot, w.dealings.pilot_port, w.dealings.pilot_since = pilot, port, w.clock.tick
    return pilot


def _standing_for(feature_id, off_m=2000.0):
    """The frigate `off_m` south of a charted danger, standing north for it under plain
    sail with the wind at west, the Falmouth pilot aboard."""
    from freesail.world.geo import destination

    probe = world_at(SOUTH_OF_FALMOUTH)
    start = destination(probe.chart.feature(feature_id).position, 180.0, off_m)
    w = world_at(
        {"lat_deg": start.lat_deg, "lon_deg": start.lon_deg},
        heading=0.0,
        speed=5.0,
        wind=270.0,
    )
    _pilot_aboard(w)
    w.submit("set plain sail")
    w.submit("steer north")
    return w


def test_the_pilot_warns_of_a_danger_ahead_by_name_in_time_to_act():
    """With true knowledge of his own water (the owner's ruling) he names the Black Rock on
    her track as an urgent line, saying on which hand the deeper water lies, minutes
    before she strikes it; once, and never in a reading. He does not con: she stands on."""
    from freesail.api.readings import EVENTS, speaks_of_danger
    from freesail.core.events import Severity

    w = _standing_for("black-rock-falmouth")
    struck = run_until(w, "ship.aground", 40)
    warns = events(w, "port.pilot_warns")
    rock = [e for e in warns if e.data["danger"] == "black-rock-falmouth"]
    assert len(rock) == 1 and rock[0].severity is Severity.URGENT
    # package 45: the hand to leave it on, as a pilot would say it. Package 133 (carried fault
    # 27, 27a): her yards are braced for the course as her sails are set (212 s), so she stands
    # on at five knots and a half, warned at 420 s, seven cables off, and strikes at 841 s; on the
    # trunk, her yards square, warned at 720 s, five cables off, struck at 1,201 s at three knots.
    assert rock[0].text == (
        "The pilot warns: the Black Rock seven cables ahead, right ahead; leave it to larboard, "
        "the deeper water is to starboard."
    )
    assert struck.tick - rock[0].tick >= 300  # in time to act (421 s; 481 s on the trunk)
    assert speaks_of_danger(rock[0].kind, rock[0].data) == "the pilot's warning"
    assert EVENTS["the pilot's warning"].kind == "port.pilot_warns"
    for name in ("pilot", "port", "people"):
        assert "Black Rock" not in w.readings.words(name)


def test_in_thick_weather_he_cannot_see_his_marks_and_warns_by_the_lead():
    """Thick weather: he says once that he cannot see his marks, and warns of the Black Rock
    by the lead and the time run, nearer and without its bearing."""
    from types import SimpleNamespace

    w = _standing_for("black-rock-falmouth")
    # the weather's own words with the visibility: the sun is asked for by them every minute
    w.conditions = SimpleNamespace(visibility_nm=0.2, sky="thick", weather="fog")
    run_until(w, "ship.aground", 40)
    thick = events(w, "port.pilot_thick")
    assert len(thick) == 1 and thick[0].text == (
        "The pilot cannot see his marks in this weather; he will warn by the lead and the "
        "time run, and asks for the lead kept going and the anchor ready."
    )
    rock = [e for e in events(w, "port.pilot_warns") if e.data["danger"]]
    # Package 133 (carried fault 27, 27a): her yards braced for the course as her sails are set,
    # she stands on faster and is warned at 600 s, four cables off (struck at 841 s); on the
    # trunk at 960 s, three cables off (struck at 1,201 s).
    assert [e.text for e in rock] == [
        "The pilot, by the lead and the time run: the Black Rock four cables ahead; the "
        "deeper water is to starboard."
    ]
    assert rock[0].data["thick"] is True


def _the_rock_by_her_book(line=None, minutes=25):
    w = _standing_for("black-rock-falmouth")
    if line is not None:
        assert w.submit(line).kind == "standing.given"
    for _ in range(minutes):
        w.run(60)
    return w


def _by_book(w):
    return [(e.tick, e.text) for e in events(w, "order.accepted") if e.tick > 0]


def _the_merchants_let_go_line() -> str:
    with open("data/scenarios/merchant-passage.orders", encoding="utf-8") as book:
        return next(
            line.strip()
            for line in book
            if line.startswith('standing order "let go at his warning"')
        )


def _warned_off(feature_id, bearing_from, heading, speed, off_m, sail=True):
    """The frigate `off_m` from a danger of Brest's pilot water, on `bearing_from` it,
    steering `heading` at `speed` with the wind at west, the Brest pilot aboard and the
    merchant passage's own let-go line in her book; run until the anchor is let go, or for
    twelve minutes."""
    from freesail.world.geo import destination

    probe = world_at(BERTHEAUME)
    start = destination(probe.chart.feature(feature_id).position, bearing_from, off_m)
    w = world_at(
        {"lat_deg": start.lat_deg, "lon_deg": start.lon_deg},
        heading=heading,
        speed=speed,
        wind=270.0,
    )
    _pilot_aboard(w, port="brest")
    assert w.submit(_the_merchants_let_go_line()).kind == "standing.given"
    if sail:
        w.submit("set plain sail")
    w.submit(f"steer {heading:g}")
    for _ in range(12):
        w.run(60)
        if events(w, "ship.anchored"):
            break
    return w


def _the_line(w):
    return [
        (e.tick, e.kind, e.text)
        for e in w.log
        if e.kind in ("order.accepted", "standing.held") and "'let go at his warning'" in e.text
    ]


def test_truth_7_838_the_merchants_let_go_fires_standing_in_and_holds_otherwise():
    """Package 134 (carried fault 96): the merchant passage's own line, read from her book
    ("at the pilot's warning, if the distance to the road of Bertheaume is under 3 miles and
    the heading is west of NE and the speed is over 2 knots then come to an anchor"), at a
    real warning of the Brest pilot in each of four ways. Standing in for the Buzec from the
    south at five knots under sail, a mile from the road: warned at 360 s, she comes to an
    anchor and lets go in twelve fathoms at 673 s. Stood toward it at a knot and a half: held
    by her way. That case is a state built for the test (no sail, a knot and a half, three
    hundred metres off the Buzec), not the casting off on the flood that the passage itself
    makes; the real one rests on the slow seed-7 pin of the merchant passage (its hold at
    109,980 s, in GATE_5C_MERCHANT_LINES). Standing in for the Mingan, four miles from
    the road: held by the distance. Standing east for the Buzec: held by her head. In each
    hold, no anchoring and no anchor down; the line's words say which guard held it."""
    w = _warned_off("buzec-rock", 180.0, 0.0, 5.0, 2000.0)
    warned = events(w, "port.pilot_warns")[0]
    assert warned.tick == 360 and "the Buzec seven cables ahead" in warned.text
    assert _the_line(w) == [
        (360, "order.accepted", "By standing order 'let go at his warning': coming to an anchor.")
    ]
    anchored = events(w, "ship.anchored")
    assert [e.tick for e in anchored] == [673] and w.at_anchor
    assert anchored[0].text.startswith("The best bower let go in twelve fathoms;")
    assert not events(w, "ship.aground")

    held = {
        "her way": (
            _warned_off("buzec-rock", 180.0, 0.0, 1.5, 300.0, sail=False),
            "the speed is 1 knots, not over 2 knots.",
        ),
        "the distance": (
            _warned_off("le-mengam", 180.0, 0.0, 5.0, 2000.0),
            "the distance to the road of bertheaume is 4 miles by account, not under 3 miles.",
        ),
        "her head": (
            _warned_off("buzec-rock", 270.0, 90.0, 5.0, 2000.0),
            "the heading is E (89°), not west of north-east.",
        ),
    }
    for which, (w, why) in held.items():
        warned = events(w, "port.pilot_warns")
        line = _the_line(w)
        assert warned and line, which
        assert line[0][0] == warned[0].tick and line[0][1] == "standing.held", which
        assert line[0][2].endswith("not carried out; " + why), (which, line[0][2])
        assert all(kind == "standing.held" for _, kind, _ in line), which
        assert not events(w, "ship.anchored") and not w.at_anchor, which


def test_truth_7_839_at_the_pilots_warning_she_comes_to_an_anchor_before_she_strikes():
    """Package 134 (carried fault 96): standing in, the pilot's warning is his "let go": a
    book that comes to an anchor at it lets go before the Rock (in nine fathoms at 743 s,
    warned at 420 s seven cables off) and never takes the ground, where without it she
    strikes at 841 s. This is the line's bare form; the merchant passage's own line carries
    three guards more (the distance to her road, her head and her way), and is truth 7-838."""
    w = _the_rock_by_her_book(
        'standing order "let go at his warning": at the pilot\'s warning then come to an anchor'
    )
    assert _by_book(w)[0] == (
        420,
        "By standing order 'let go at his warning': coming to an anchor.",
    )
    anchored = events(w, "ship.anchored")
    assert [e.tick for e in anchored] == [743]
    assert anchored[0].text.startswith("The best bower let go in nine fathoms;")
    assert not events(w, "ship.aground")


def test_the_pilot_is_put_off_at_the_anchor_and_the_pilotage_paid_once():
    """The Brest pilot of the review's game 1 never left and was never paid: brought up in
    Carrick Road, the Falmouth pilot asks for his boat once, waits for her at the gangway,
    and leaves in her from the quay; the pilotage is paid from the purse at his port's rate,
    once, and the log says so."""
    w = at_anchor_in(CARRICK_ROAD, cargo={"purse_pounds": 100.0})
    _pilot_aboard(w)
    asked = run_until(w, "port.pilot_boat", 5)
    assert asked.text == (
        "The pilot asks for his cutter: she is brought up in Carrick Road, and his charge is done."
    )
    assert "Mr Pascoe, pilot of Falmouth: at the gangway, waiting for his boat." in (
        w.readings.words("people")
    )
    left = run_until(w, "port.pilot_left", 120)
    assert left.text == (
        "Mr Pascoe left her in the cutter, at the anchor in Carrick Road; the pilotage, £5, "
        "paid and his certificate signed."
    )
    w.run(3 * 3600)
    assert len(events(w, "port.pilot_boat")) == 1 and len(events(w, "port.pilot_left")) == 1
    assert w.purse.pounds == 95.0
    paid = [x[1:] for x in w.purse.entries if "pilotage" in str(x[2])]
    assert paid == [(-5.0, "pilotage, Falmouth")]
    assert w.dealings.pilot is None and w.people.find("the pilot") is None


def test_the_pilot_given_the_conn_takes_her_in_by_his_marks_and_keeps_her_off_the_black_rock(
    monkeypatch,
):
    """Package 45 (Part B item 2c; the owner's wardroom game, aground on the Filletes with
    the pilot aboard warning): `let the pilot take her in` gives him the conn, and he
    conns her along his port's track from where she is to the berth under the rules
    actor, every course a helm order of his that the log shows; a danger on his line is
    kept off two points on the hand his own warning names (the Black Rock, which a first
    version ran her onto); his fix brings the account to the truth, said once; at the
    last mark he says where to let go and his conn is done. `I have the conn` or any
    helm order of the officer's takes her back, and he says so."""
    from freesail.world.ports import PILOT_ACTOR

    w = world_at(SOUTH_OF_FALMOUTH, heading=0.0, speed=5.0, wind=225.0)
    # the track as it was laid, from road to road over the rock (carried fault 566 has it round)
    monkeypatch.setitem(w.dealings.ports["falmouth"].tracks, "in", ["carrick-road"])
    _pilot_aboard(w)
    w.submit("set plain sail")
    w.submit("steer north")
    w.run(600)
    e = w.submit("let the pilot take her in")
    # package 45c: his conn is promised along his track from his station, the outer
    # road, which he cons her to first by a clear joining leg from five miles off
    assert e.kind == "port.conn" and e.text == (
        "The pilot, Mr Pascoe, has the conn to take her in: by 2 marks to Carrick Road; 'I "
        "have the conn', or a helm order, takes her back."
    )
    assert w.dealings.conn and [m[0] for m in w.dealings.conn_track] == [
        "Falmouth outer road",
        "Carrick Road",
    ]
    berth = run_until(w, "port.pilot_berth", 120)
    assert berth.text.startswith(
        "The pilot: this is the berth, Carrick Road; let go when you please. Carrick Road, "
    )
    assert not w.dealings.conn and not events(w, "ship.aground")
    fixes = events(w, "port.pilot_fix")
    assert len(fixes) == 1 and fixes[0].text.startswith("The pilot has her by his marks: ")
    conned = [x for x in events(w, "helm.order") if x.actor == PILOT_ACTOR]
    assert conned and conned[0].text == "Helm ordered: steer N (0°)."
    said = [x.text for x in events(w, "order.accepted") if x.actor == PILOT_ACTOR]
    assert said[0] == "The pilot: steady as she goes; steer N for Falmouth outer road."
    # package 43b: his routine corrections (under two points) are routine lines, a turn
    # of two points and more is notable, as an order of the officer's would be
    for x in events(w, "order.accepted"):
        if x.actor != PILOT_ACTOR or "; steer " not in x.text:
            continue
        count = x.text.split("; steer ")[0].split()[-2]
        if count == "2":
            continue  # a point and a half and more is said as two, and is either
        big = count.isdigit()
        assert x.severity.value == ("notable" if big else "routine"), x.text
    kept_off = [s for s in said if "leaving the Black Rock to starboard" in s]
    assert kept_off
    # the outer road passed abeam (45c: beyond his mark along the leg), the Black Rock is on
    # the leg to Carrick Road
    assert kept_off[0].endswith("for Carrick Road, leaving the Black Rock to starboard.")
    warned = [x.text for x in events(w, "port.pilot_warns")]
    assert any("the Black Rock" in t and "leave it to starboard" in t for t in warned)
    e = w.submit("come to an anchor")
    assert e.kind == "order.accepted"
    w.run(900)
    assert (
        w.at_anchor and w.dealings.in_port() is not None and w.dealings.in_port().id == "falmouth"
    )
    # the officer takes her back, by the words or by a helm order of his own
    w = world_at(SOUTH_OF_FALMOUTH, heading=0.0, speed=5.0, wind=225.0)
    _pilot_aboard(w)
    w.submit("set plain sail")
    w.submit("steer north")
    w.run(600)
    e = w.submit("I have the conn")
    assert e.kind == "order.rejected" and "The pilot has not the conn" in e.text
    assert w.submit("let the pilot take her in").kind == "port.conn"
    w.run(300)
    e = w.submit("I have the conn")
    # and is told how she is (standard case 7)
    assert e.text.startswith(
        "I have the conn; Mr Pascoe stands by and will still warn of his water. She goes ahead at "
    )
    assert not w.dealings.conn
    assert w.submit("let the pilot take her in").kind == "port.conn"
    w.run(300)
    assert w.submit("steer NNW").kind == "helm.order"
    w.run(60)
    assert not w.dealings.conn
    assert [x.text for x in events(w, "port.pilot_conn")] == [
        "The pilot gives her up: the conn taken back.",
        "The pilot gives her up: you have her, sir (the helm was given another course). She goes "
        "ahead at 5 knots, and the helm has NNW (338°).",
    ]


def _conn_from(where, port, region, start, heading, ship=SCHOONER):
    w = world_at(
        where,
        ship=ship,
        heading=heading,
        speed=4.0,
        wind=300.0,
        start=start,
        chart=None,
        region=region,
        nation="united-states",
    )
    _pilot_aboard(w, port)
    w.submit("set plain sail")
    w.run(60)
    return w


def test_the_pilot_of_brest_takes_her_through_the_goulet_on_the_truth_from_his_station():
    """Package 45c, item 4a: Brest's `in` track pricked again for the true channel from
    the chart's own soundings (it was the merchant book's points, pricked for an account
    that lags her on the flood, and conned on the truth she took the ground under Petit
    Minou): from the road of Bertheaume, his station, the pilot cons her through the
    Goulet north of the Mingan into the Bay of Brest, never in less than eight fathoms
    and never warning of the shore (the Mingan named, left to starboard), and says
    where to let go."""
    from freesail.world.ports import PILOT_ACTOR

    w = _conn_from(BERTHEAUME, "brest", "channel-west", datetime(1805, 6, 13, 9, 0), 110.0)
    e = w.submit("let the pilot take her in")
    assert e.kind == "port.conn" and "by 8 marks to the Bay of Brest" in e.text
    least = math.inf
    for _ in range(150):
        w.run(60)
        depth = w.chart.depth_at(w.position)
        least = min(least, depth + w.tide_height_m)
        if events(w, "port.pilot_berth") or events(w, "ship.aground"):
            break
    assert events(w, "port.pilot_berth") and not events(w, "ship.aground")
    assert least > units.fathoms_to_m(8.0)
    # the only warning his own: the Mingan, left to starboard as his track leaves it
    warned = [x.text for x in events(w, "port.pilot_warns")]
    assert all("the Mingan" in t and "leave it to starboard" in t for t in warned), warned
    said = [x.text for x in events(w, "order.accepted") if x.actor == PILOT_ACTOR]
    assert said[0].endswith("for 48 19.53 N 4 37.8 W.")


def test_the_pilot_joins_his_track_by_a_planned_leg_or_asks_for_the_station_first():
    """Package 45c, item 4b (the owner's refinement of 2026-10-15): boarding away from his
    station, the pilot first cons her to join his track, by a joining leg laid with the
    captain's planner round the land in his way (the Basque Road to the road of Aix by the
    south of the Isle of Aix), and where none is clear he says so and takes her only from
    the station."""
    w = _conn_from(BASQUE_ROAD, "rochefort", "biscay-north", datetime(1805, 9, 27, 6, 0), 120.0)
    e = w.submit("let the pilot take her in")
    assert e.kind == "port.conn" and "to the road of Aix" in e.text
    track = [m[1] for m in w.dealings.conn_track]
    assert len(track) >= 2 and all(p.lat_deg < 46.016 for p in track[1:])  # south of Aix
    for _ in range(90):
        w.run(60)
        if events(w, "port.pilot_berth") or events(w, "ship.aground"):
            break
    assert events(w, "port.pilot_berth") and not events(w, "ship.aground")
    # in the Pertuis Breton, north of the Isle of Re, no clear leg is found in his own
    # water within the planner's rounds: he asks for the station first
    north_of_re = {"lat_deg": 46.25, "lon_deg": -1.40}
    w = _conn_from(north_of_re, "rochefort", "biscay-north", datetime(1805, 9, 27, 6, 0), 90.0)
    e = w.submit("let the pilot take her in")
    assert e.kind == "order.rejected" and not w.dealings.conn
    assert "bring her to the station first, the road of Aix, and I will take her in" in e.text


def test_the_pilots_deeper_water_is_the_channels_named_from_the_ships_head():
    """Package 45c, item 4c (the owner's schooner off the Isle of Aix: "the deeper water is
    to larboard" where the entrance lay to starboard): the side of a shoal ahead is the
    channel's, read a mile either side of it and not two cables, and named from the
    ship's head as a pilot speaks. At the owner's place (the save's position as this build
    replays it) the deeper water is the road of Aix's, to starboard.

    The side is the water's at the height of the tide (package 89): the pilot reads the
    first sounding ahead that, with the tide over it, wants her 5.13 m. With 2.3 m over the
    datum (the save's height, low water at 02:00 on the eleven's tide; on Aix's own tide,
    the block's gauge, 01:00 on the young flood, low water at 23:49) the cable ahead (3.2 m
    at the datum) is covered and the first wanting water is two cables ahead (2.3 m), the
    flat's edge, the channel to starboard 6.4 m against the flat's 3.0 to larboard. Between
    1.9 and 2.6 m of tide it is so; at lower water the cable ahead shoals first and at
    higher the third, where the two sides read alike within the margin and the tie-break
    names larboard (at 02:00 on the true water, 3.1 m: "three cables ahead; larboard")."""
    w = _conn_from(OFF_AIX, "rochefort", "biscay-north", datetime(1805, 9, 27, 1, 0), 119.0)
    assert w.tide_height_m == pytest.approx(2.31, abs=0.1)  # the save's height of water
    w.submit("steer 119")
    for _ in range(4):
        w.run(60)
        if events(w, "port.pilot_warns"):
            break
    warned = events(w, "port.pilot_warns")
    assert warned and warned[0].text.endswith("the deeper water is to starboard."), warned
    assert "two cables ahead" in warned[0].text


def test_a_hail_never_asks_a_ship_at_anchor_to_shorten_sail():
    """The review of gate 5c (G8, G10): his hail asked an anchored ship to shorten sail. A
    boat that comes up with her at anchor asks only whether she will take him, and he
    boards her as she lies."""
    w = at_anchor_in(FALMOUTH_OUTER)
    w.dealings._launch_cutter(w.dealings.ports["falmouth"], "bring")
    hail, _ = _hailed(w, 10)
    assert hail.text == "The cutter hailed: a pilot for Falmouth, if you will take him."
    assert hail.data["wants"] == ""
    e = w.submit("take the pilot")
    assert e.text == "Answered the cutter: we will take the pilot for Falmouth."
    aboard = run_until(w, "port.pilot_aboard", 10)
    assert aboard.text.endswith("came aboard from the cutter to pilot her in.")


# ---------------------------------------------------------------------------
# Package 39b: Biscay north's ports (spec M6 §26)
# ---------------------------------------------------------------------------

BISCAY_NORTH = ["la-rochelle", "le-palais", "lorient", "paimboeuf", "rochefort"]
GROIX_ROAD = {"lat_deg": 47.656, "lon_deg": -3.435}


def test_biscay_norths_ports_stand_on_the_blocks_marks_and_on_their_own_positions_without_them():
    """The block's five ports on 35's machinery: on the whole chart their roads are the
    block's features; on the Channel's chart alone (the gate 5b passages load every port
    file, the block's features absent) each spot falls back to its own position, the
    same place; every port French, hostile to a King's ship and open to a neutral; the
    datum of each said, Rochefort's from Bellin's patch of the road of Aix, the rest
    unverified (no period sheet patched)."""
    import yaml

    whole = world_at(GROIX_ROAD, chart="atlantic-east")
    channel = world_at(OFF_THE_LIZARD)
    for pid in BISCAY_NORTH:
        port, alone = whole.ports.ports[pid], channel.ports.ports[pid]
        assert port.nation == "france" and "Faden 1793" in port.source
        for key in ("outer_road", "anchorage", "mooring", "shore"):
            a, b = getattr(port, key), getattr(alone, key)
            assert abs(a.position.lat_deg - b.position.lat_deg) < 1e-4, (pid, key)
            assert abs(a.position.lon_deg - b.position.lon_deg) < 1e-4, (pid, key)
            if a.feature_id:
                assert whole.chart.feature(a.feature_id) is not None, (pid, key)
                assert channel.chart.feature(a.feature_id) is None
        assert port.anchorage.depth_m is not None and alone.anchorage.depth_m is None
        doc = yaml.safe_load(open(f"data/ports/{pid}.yaml", encoding="utf-8"))
        if pid == "rochefort":
            assert "Bellin" in doc["datum"] or "1.00 m" in doc["datum"]
        else:
            assert doc["datum"] == "unverified"
    # the roads in the block's water, the pilot's station the outer road
    lorient = whole.ports.ports["lorient"]
    assert lorient.outer_road.feature_id == "groix-road" == lorient.pilot.station
    assert lorient.mooring.deep_draught_ft == 21  # Faden p. 69: Pennemané for 21 feet and less
    assert whole.chart.region_at(lorient.anchorage.position) == "biscay-north"
    assert whole.dealings.nearest()[0].id == "lorient"
    assert whole.dealings.stance(lorient) == "hostile"  # the frigate, British
    neutral = world_at(GROIX_ROAD, ship=SCHOONER, chart="atlantic-east")
    assert all(neutral.dealings.stance(neutral.ports.ports[p]) == "neutral" for p in BISCAY_NORTH)


# ---------------------------------------------------------------------------
# Package 39d: Portugal and Cadiz's ports, and a port's state (spec M6 §26)
# ---------------------------------------------------------------------------

OFF_CADIZ = {"lat_deg": 36.57, "lon_deg": -6.42}  # the blockaders' station, five miles west


def test_portugals_ports_stand_on_the_blocks_marks_and_on_their_own_positions_without_them():
    """The block's five ports on 35's machinery: on the whole chart their roads are the
    block's features, on the Channel's chart alone (every port file loaded there) each
    spot falls back to its own position, the same place; Portugal's four neutral, open
    to all, and Cadiz Spain's; the datum of each said, Cadiz's from Tofiño's plan."""
    import yaml

    whole = world_at(OFF_CADIZ, chart="atlantic-east")
    channel = world_at(OFF_THE_LIZARD)
    for pid in PORTUGAL_PORTS:
        port, alone = whole.ports.ports[pid], channel.ports.ports[pid]
        assert "Tofiño 1789" in port.source
        assert port.nation == ("spain" if pid == "cadiz" else "portugal")
        for key in ("outer_road", "anchorage", "mooring", "shore"):
            a, b = getattr(port, key), getattr(alone, key)
            assert abs(a.position.lat_deg - b.position.lat_deg) < 1e-4, (pid, key)
            assert abs(a.position.lon_deg - b.position.lon_deg) < 1e-4, (pid, key)
            if a.feature_id:
                assert whole.chart.feature(a.feature_id) is not None, (pid, key)
                assert whole.chart.region_at(a.position) == "portugal", (pid, key)
        doc = yaml.safe_load(open(f"data/ports/{pid}.yaml", encoding="utf-8"))
        assert ("Tofiño" in doc["datum"]) if pid == "cadiz" else doc["datum"] == "unverified"
    assert whole.dealings.nearest()[0].id == "cadiz"
    lisbon = whole.ports.ports["lisbon"]
    assert lisbon.outer_road.feature_id == "cascais-road" == lisbon.pilot.station
    assert lisbon.anchorage.feature_id == "belem-road" and lisbon.anchorage.depth_m > 20.0
    # Oporto's river is not on the chart above the Foz: a deep ship lies in the road
    oporto = whole.ports.ports["oporto"]
    assert oporto.mooring_for(units.feet_to_m(16.0)) is oporto.anchorage
    for pid in ("oporto", "lisbon", "setubal", "lagos"):
        assert whole.dealings.stance(whole.ports.ports[pid]) == "neutral"  # the frigate, British


def test_cadiz_is_blockaded_closed_to_the_blockaders_enemies_and_watched_by_their_ships():
    """Package 39d (spec M6 §26): Cadiz's file says `state: blockaded` and who keeps the
    blockade and where; the port is closed to Spain's own ships and her ally's, whose
    pilot hails his refusal in the blockade's words; to the King's ship it is hostile, as
    Spain's ports are, and to a neutral the table's; `the port` says the blockade; the
    world lists it for the world's business to read; a scenario lifts it or lays one."""
    american = world_at(OFF_CADIZ, ship=SCHOONER, chart="atlantic-east")
    cadiz = american.ports.ports["cadiz"]
    assert cadiz.state == "blockaded" and cadiz.blockaded_by == "britain"
    [listed] = american.ports.blockades()
    assert listed["port"] == "cadiz" and listed["by"] == "britain"
    assert listed["station"] is not None and listed["station"].lat_deg == pytest.approx(36.55)
    assert american.ports.watched_by(cadiz) == "britain"
    assert american.dealings.stance(cadiz) == "neutral"
    assert "blockaded by the British" in american.readings.words("port")
    frigate = world_at(OFF_CADIZ, chart="atlantic-east")
    assert frigate.dealings.stance(frigate.ports.ports["cadiz"]) == "hostile"
    # a Spanish schooner standing in for the road: the pilot hails his refusal
    spaniard = world_at(
        OFF_CADIZ, ship=SCHOONER, heading=90.0, speed=4.0, chart="atlantic-east", nation="spain"
    )
    assert spaniard.dealings.stance(spaniard.ports.ports["cadiz"]) == "closed"
    spaniard.submit("set plain sail")
    refused = run_until(spaniard, "port.pilot_refused", 120)
    assert refused.text.startswith(
        "The pilot hailed from the boat: Cadiz is blockaded by the British squadron; no "
        "pilot will take the Spaniards in past their ships."
    )
    assert spaniard.dealings.pilot is None and refused.data["stance"] == "closed"
    # the scenario lifts the blockade, or lays one on another port
    lifted = world_at(
        OFF_CADIZ,
        ship=SCHOONER,
        chart="atlantic-east",
        nation="spain",
        ports={
            "cadiz": {"state": "open"},
            "lisbon": {"state": "blockaded", "blockade": {"by": "france"}},
        },
    )
    assert lifted.ports.ports["cadiz"].state == "open"
    assert [b["port"] for b in lifted.ports.blockades()] == ["lisbon"]
    assert lifted.dealings.stance(lifted.ports.ports["cadiz"]) == "open"
    assert (
        lifted.dealings.stance(lifted.ports.ports["lisbon"]) == "neutral"
    )  # Spain is France's ally
    with pytest.raises(ValueError, match="names its blockaders"):
        world_at(OFF_CADIZ, chart="atlantic-east", ports={"lisbon": {"state": "blockaded"}})
    with pytest.raises(ValueError, match="state 'besieged' is not one of open, blockaded"):
        world_at(OFF_CADIZ, chart="atlantic-east", ports={"lisbon": {"state": "besieged"}})


# ---------------------------------------------------------------------------
# Package 39c: Biscay south and Galicia's ports (spec M6 §26)
# ---------------------------------------------------------------------------

BISCAY_SOUTH = ["corunna", "ferrol", "royan", "santander", "vigo"]
VIGO_OUTER_ROAD = {"lat_deg": 42.224, "lon_deg": -8.892}


def test_biscay_souths_ports_stand_on_the_blocks_marks_and_on_their_own_positions_without_them():
    """The block's five ports on 35's machinery: on the whole chart their roads are the
    block's features, with the Derrotero's and Faden's depths; on the Channel's chart
    alone each spot falls back to its own position, the same place; the Spanish ports
    Spain's and the Gironde's France's, every one hostile to a King's ship and open to a
    neutral; every datum unverified (no period sheet patched); each port's hour of high
    water a place of the better epitome."""
    import yaml

    from freesail.world.tide import Epitome

    whole = world_at(VIGO_OUTER_ROAD, chart="atlantic-east")
    channel = world_at(OFF_THE_LIZARD)
    norie = Epitome.load("norie")
    for pid in BISCAY_SOUTH:
        port, alone = whole.ports.ports[pid], channel.ports.ports[pid]
        assert port.nation == ("france" if pid == "royan" else "spain"), pid
        assert ("Faden 1793" if pid == "royan" else "Tofiño 1789") in port.source
        for key in ("outer_road", "anchorage", "mooring", "shore"):
            a, b = getattr(port, key), getattr(alone, key)
            assert abs(a.position.lat_deg - b.position.lat_deg) < 1e-4, (pid, key)
            assert abs(a.position.lon_deg - b.position.lon_deg) < 1e-4, (pid, key)
            assert a.feature_id and whole.chart.feature(a.feature_id) is not None, (pid, key)
            assert whole.chart.region_of[a.feature_id] == "biscay-south"
            assert channel.chart.feature(a.feature_id) is None
        # the road's depth the pilot's; Faden gives none for the road of Royan
        assert (port.anchorage.depth_m is None) == (pid == "royan"), pid
        assert alone.anchorage.depth_m is None
        doc = yaml.safe_load(open(f"data/ports/{pid}.yaml", encoding="utf-8"))
        assert doc["datum"] == "unverified"
        assert norie.by_name(port.tide["establishment"]) is not None, pid
        assert whole.dealings.stance(port) == "hostile"  # the frigate, British
    vigo = whole.ports.ports["vigo"]
    assert vigo.outer_road.feature_id == "cies-road" == vigo.pilot.station
    assert whole.dealings.nearest()[0].id == "vigo"
    # the road of Vigo in the Derrotero's eight to fourteen brazas, on mud
    assert vigo.anchorage.bottom == "mud" and 14.0 < vigo.anchorage.depth_m < 20.0
    neutral = world_at(VIGO_OUTER_ROAD, ship=SCHOONER, chart="atlantic-east")
    assert all(neutral.dealings.stance(neutral.ports.ports[p]) == "neutral" for p in BISCAY_SOUTH)


# ---------------------------------------------------------------------------
# Package 39f: the Strait's ports (spec M6 §26, block 6)
# ---------------------------------------------------------------------------

OFF_EUROPA = {"lat_deg": 36.100, "lon_deg": -5.370}


def test_the_straits_ports_stand_on_the_blocks_marks_and_the_stances_of_three_nations():
    """The block's five ports on 35's machinery: on the whole chart their roads are the
    block's features; on the Channel's chart alone (the gate 5b passages load every port
    file) each spot falls back to its own position, the same place. Gibraltar the King's,
    open to a King's ship and hostile to a Spaniard; Algeciras, Tarifa and Ceuta Spain's,
    hostile to her and open to a neutral; Tangier the Emperor of Morocco's, at peace with
    all and neutral to every flag. The datums said: the bay's patch for Gibraltar and
    Algeciras, unverified for the rest."""
    import yaml

    whole = world_at(OFF_EUROPA, chart="atlantic-east")
    channel = world_at(OFF_THE_LIZARD)
    for pid in STRAIT_PORTS:
        port, alone = whole.ports.ports[pid], channel.ports.ports[pid]
        assert "Tofiño 1787" in port.source or "Purdy 1826" in port.source
        for key in ("outer_road", "anchorage", "mooring", "shore"):
            a, b = getattr(port, key), getattr(alone, key)
            assert abs(a.position.lat_deg - b.position.lat_deg) < 1e-4, (pid, key)
            assert abs(a.position.lon_deg - b.position.lon_deg) < 1e-4, (pid, key)
            if a.feature_id:
                assert whole.chart.feature(a.feature_id) is not None, (pid, key)
                assert channel.chart.feature(a.feature_id) is None
        assert whole.chart.region_at(port.anchorage.position) == "strait"
        doc = yaml.safe_load(open(f"data/ports/{pid}.yaml", encoding="utf-8"))
        if pid in ("gibraltar", "algeciras"):
            assert "Tofiño" in doc["datum"] and "JUDGEMENT" in doc["datum"]
        else:
            assert doc["datum"] == "unverified"
    gib = whole.ports.ports["gibraltar"]
    assert gib.nation == "britain" and gib.anchorage.feature_id == "gibraltar-road"
    assert whole.dealings.nearest()[0].id == "gibraltar"
    stances = {pid: whole.dealings.stance(whole.ports.ports[pid]) for pid in STRAIT_PORTS}
    assert stances == {
        "algeciras": "hostile",
        "ceuta": "hostile",
        "gibraltar": "open",
        "tangier": "neutral",
        "tarifa": "hostile",
    }
    neutral = world_at(OFF_EUROPA, ship=SCHOONER, chart="atlantic-east")
    assert {neutral.dealings.stance(neutral.ports.ports[p]) for p in STRAIT_PORTS} == {"neutral"}
    spaniard = world_at(OFF_EUROPA, ship=SCHOONER, chart="atlantic-east", nation="spain")
    assert spaniard.dealings.stance(spaniard.ports.ports["gibraltar"]) == "hostile"
    assert spaniard.dealings.stance(spaniard.ports.ports["ceuta"]) == "open"
    assert spaniard.dealings.stance(spaniard.ports.ports["tangier"]) == "neutral"


WARDROOM_SAVE = (
    "docs/playtests/2026-10-11-gate-m6a-owner-runs/saves/"
    "captain-and-officer-wardroom-test-initial-save.json"
)


# Package 68 (item 1 and item 19): riding means riding moved the replay's history before
# 113000, and the pilot reckoning how near she lies by the wind over the water found, rightly,
# that his NE legs inside Bertheaume will not be laid on this flood under this wind: from
# 113000 he pinched onto the Mingan at 115561, from 114000 he was aback at 114049 and beat back
# for a mark astern (expected failures, strict, from package 68 to 58b). Package 58b (item 6,
# the pilot's conn in a stream): he judges his legs ahead with the stream his water will have
# on each when she comes to it, and finding the leg past the Mingan will not be made on the
# flood he brings her up where she is and waits for the slack, saying so and the hour; he
# weighs when his legs will serve by the time she is under way, takes up his track from where
# she lies, and cons her in at the top of the tide; and he trims the yards before a turn of
# two points and more toward the wind. The xfail is lifted; the run is eight hours, the wait
# inside it (110 minutes before, when she was taken in on the flood or not at all).
@pytest.mark.parametrize("until", [113000, 114000])
def test_the_pilot_allows_for_the_set_before_his_turn_in_the_goulet_on_the_flood(until):
    """Package 43b, from the owner's wardroom save (data, loaded by the game's replay to
    the tick): the pilot given the conn off Bertheaume on the flood with the wind at
    north-west put her on the Mingan at a minute past one, his turn into the Goulet laid
    from where she was with nothing for the flood setting her up onto the rocks. He
    allows for the set before his turn (`Ports._turn_high`), and since package 58b judges
    his legs before he stands into them: the flood setting her across his leg past the
    Mingan, he brings her up and waits for the slack, says so, and takes her in at the top
    of the tide; she comes to his berth in the Bay of Brest with water under her, never
    aground."""
    from freesail.api.session import ship_factory
    from freesail.core import replay

    w, _report = replay.load_report(
        WARDROOM_SAVE, ship_factory, replay_anyway=True, until_tick=until
    )
    assert w.clock.tick == until
    assert w.submit("let the pilot take her in").kind == "port.conn"
    least = math.inf
    for _ in range(8 * 60):
        w.run(60)
        assert not w.ship.extra.get("aground"), w.clock.ship_time
        depth = w.ship.extra.get("water_depth_m")
        if depth is not None:
            least = min(least, depth)
        if events(w, "port.pilot_berth"):
            break
    waits = [e for e in events(w, "port.pilot_waits") if e.data.get("waits")]
    assert waits and "brings her up to wait: wait for the flood to slacken, about" in waits[0].text
    said = [e for e in w.log if e.text.startswith("The pilot: she will not lie up for")]
    assert said and "with the flood running" in said[0].text
    berth = events(w, "port.pilot_berth")
    assert berth and berth[-1].text.startswith("The pilot: this is the berth, the Bay of Brest")
    assert berth[-1].tick > waits[0].tick
    assert units.m_to_fathoms(least) >= 9.0


def test_the_pilot_reckons_how_near_she_lies_by_the_wind_over_the_water():
    """Package 68, item 19: the pilot's "as near as she will lie" is counted from the wind
    her sails feel, the true wind less the stream's set. In the Goulet's flood of four knots
    toward ENE, ten knots of wind from NW over the ground come from NNW and a little more
    over the water; with no stream the wind over the ground itself."""
    from types import SimpleNamespace

    from freesail.world.ports import _wind_from_over_the_water

    class _Wind:
        def __init__(self, from_deg: float, kn: float) -> None:
            self.direction_from = math.radians(from_deg)
            self.kn = kn

        def vector_at_height(self, _h: float) -> tuple[float, float]:
            return units.wind_vector(self.direction_from, units.knots_to_ms(self.kn))

    def world(water):
        extra = {"water": water} if water else {}
        return SimpleNamespace(ship=SimpleNamespace(extra=extra))

    wind = _Wind(315.0, 10.0)
    assert _wind_from_over_the_water(world(None), wind) == wind.direction_from
    to = math.radians(80.0)
    flood = units.knots_to_ms(4.0)
    water = (flood * math.sin(to), flood * math.cos(to))
    assert 335.0 < math.degrees(_wind_from_over_the_water(world(water), wind)) < 350.0


# ---------------------------------------------------------------------------
# Package 84, step 3: the ports the world's, the dealings a hull's
# (`docs/design/Design-OneWorld.md` §2.4 and the migration's third step)
# ---------------------------------------------------------------------------


def test_the_ports_are_the_worlds_and_a_hulls_dealings_are_hers():
    """`world.ports` is the world's `Ports`: the files, the markets, a stance toward a
    nation, the nearest port to a place; `world.dealings` is the hull's `Dealings`: her
    pilot, her boat, her price lists, her jobs, reading the world's half through her under
    the names the one class had. A dealing read on the world's ports is refused in words
    naming where it lives; the jobs of every hull are the world's view."""
    from freesail.world.dealings import Dealings
    from freesail.world.ports import Ports

    w = at_anchor_in(CARRICK_ROAD, ship=SCHOONER, heading=250.0, cargo={"purse_pounds": 500.0})
    assert isinstance(w.ports, Ports) and isinstance(w.dealings, Dealings)
    # the world's ports hold the World; her dealings her hull (package 97; was the World)
    assert w.ports.world is w and w.dealings.world is w.own and w.own.dealings is w.dealings
    assert w.own.ports is w.ports and w.dealings.ports is w.ports.ports
    falmouth = w.ports.find("Falmouth")
    assert w.dealings.find("Falmouth") is falmouth
    assert w.ports.stance(falmouth, w.dealings.ship_nation) == w.dealings.stance(falmouth)
    assert w.ports.stance(falmouth, "france") == "hostile"
    assert w.ports.in_port_at(w.position) is falmouth and w.dealings.in_port() is falmouth
    assert w.ports.nearest_to(w.position)[0] is falmouth and w.dealings.nearest()[0] is falmouth
    with pytest.raises(AttributeError, match="a hull's dealing: read it on `world.dealings`"):
        _ = w.ports.boat
    with pytest.raises(TypeError):
        w.ports.stance(falmouth)  # the nation is an argument of the world's
    assert w.ports.jobs == [] and w.dealings.jobs == []
    e = w.submit("send the boat ashore for the prices")
    assert e.kind == "order.accepted" and w.dealings.boat.away
    for _ in range(240):
        w.run(60)
        if not w.dealings.boat.away:
            break
    assert "falmouth" in w.dealings.price_lists and not w.dealings.boat.away
    e = w.submit("buy a suit of sails from the chandlers")
    assert e.kind != "order.rejected", e.text
    jobs = w.dealings.jobs
    assert jobs and all(j.hull == w.own.id for j in jobs) and w.ports.jobs == jobs


def test_a_crewed_stranger_in_carrick_road_deals_with_the_port_by_her_own_boat():
    """The design's test for step 3: a crewed stranger in Carrick Road sends her own boat for
    the prices and the player's boat is where it was; her captain goes ashore at full
    detail and is found at the quay among the port's people; no pilot cutter is sent after
    her unasked while her captain is a rules brain (step 4 gives him the port's acts)."""
    from tests.test_brains import put

    w = at_anchor_in(CARRICK_ROAD, ship=FRIGATE, cargo={"purse_pounds": 500.0})
    sails_before = len(w.vessels.vessels)
    b = put(
        w,
        "merchant brig",
        "britain",
        "50 09.5 N 5 02.5 W",
        "bound for Falmouth",
        "bound for Falmouth",
    )
    w.run(61)
    assert b.crew is not None and b.crew.shape == "full", "the brig in the road is crewed"
    crew = b.crew
    assert crew.ports is w.ports and crew.dealings is not w.dealings
    assert crew.dealings.hull_id == b.id and w.dealings.hull_id == w.own.id
    # her captain anchors her by his own grammar (the rules captain stands aside)
    e = crew.submit("let go the best bower")
    assert e.kind == "order.accepted", e.text
    w.run(300)
    assert crew.at_anchor and crew.dealings.in_port() is w.ports.find("Falmouth")
    assert b.crew is crew, "still crewed: her captain's state is not the anchor's"
    # her boat for the prices, hers alone
    e = crew.submit("send the boat ashore for the prices")
    assert e.kind == "order.accepted", e.text
    assert crew.dealings.boat.away and not w.dealings.boat.away
    for _ in range(240):  # her boat's pull is hers: from where she lies, some hour and a half
        w.run(60)
        if not crew.dealings.boat.away:
            break
    assert "falmouth" in crew.dealings.price_lists and "falmouth" not in w.dealings.price_lists
    assert not crew.dealings.boat.away and not w.dealings.boat.away
    assert w.readings.words("boat") == "the launch at the booms"
    # her captain ashore at full detail, found at the quay with the world's people there
    cap = crew.people.captain
    # fault 135: she now anchors where she lay, in Carrick Road, and her boat is back inside
    # the noon sight's window; before, her plan sailed her six minutes toward the sea and
    # she anchored nearer the quay. A WORK-ROUND of carried fault 138 (a captain at anchor
    # in port held by the noon sight), by the lead's ruling (a) of 18 December, 10:37 UTC:
    # `go ashore` is given once her captain is no longer at the sight, waiting up to an
    # hour. When fault 138 is mended (her captain at anchor in port is not at the sight),
    # this wait ends at once and is to be taken out with that mend
    for _ in range(60):
        if not cap.occupied:
            break
        w.run(60)
    e = crew.submit("go ashore")
    assert e.kind != "order.rejected", e.text
    for _ in range(240):
        w.run(60)
        if not cap.aboard and cap.where == "shore":
            break
    assert not cap.aboard and cap.where == "shore" and cap.port == "falmouth"
    lines = " ".join(w.ports.places_lines(w.ports.find("Falmouth")))
    assert cap.name in lines and lines == " ".join(
        crew.dealings.places_lines(crew.dealings.find("Falmouth"))
    )
    # no cutter was sent after her unasked, and the player's dealings are untouched
    assert crew.dealings.pilot is None and crew.dealings.cutter_id is None
    assert w.dealings.pilot is None and w.dealings.cutter_id is None
    assert len(w.vessels.vessels) == sails_before + 1
    assert [j.hull for j in w.ports.jobs] == [b.id] * len(crew.dealings.jobs)


def test_a_ports_nation_may_be_dated_and_genoas_is_the_ligurian_republics_then_frances():
    """Package 79d (the lead's ruling on Genoa): a port's `nation:` is one word or a list of
    {nation, since, until} in 79a's dated form; the loader takes the entry in force on the
    scenario's first day, the first entry with no day (the nations' index's), and the
    stance reads the entry for the world's day. Genoa is the Ligurian Republic's until
    3 June 1805 and France's from the annexation of 4 June: neutral to a King's ship before
    and hostile after, open to a French ship after, neutral to an American throughout. The
    Catalan coast's four (package 101) are dated too, Spain's in every recorded passage's
    year, so no recorded passage reads anything new."""
    from datetime import date

    path = PT.port_files()["genoa"]
    assert PT.load_port(path).nation == "liguria"  # the index's, with no day
    assert PT.load_port(path, when=date(1805, 6, 3)).nation == "liguria"
    assert PT.load_port(path, when=date(1805, 6, 4)).nation == "france"
    genoa = PT.load_port(path)
    assert [(e["nation"], e["since"], e["until"]) for e in genoa.nations] == [
        ("liguria", None, date(1805, 6, 3)),
        ("france", date(1805, 6, 4), None),
    ]
    assert genoa.nation_on(datetime(1805, 5, 20, 12)) == "liguria"
    assert genoa.nation_on(datetime(1805, 7, 1, 12)) == "france"
    import yaml

    dated = [
        pid
        for pid, p in PT.port_files().items()
        if isinstance(yaml.safe_load(p.read_text(encoding="utf-8")).get("nation"), list)
    ]
    # package 101: Barcelona, Rosas, Tarragona and Valencia, Spain's and France's by date;
    # Spain's in every recorded passage's year, so none reads anything new
    # package 104: Tabarka the Bey's from 1738 and Carloforte the King of Sardinia's but for
    # the French holding of 1793, each the same nation in every recorded passage's year
    # package 105: Malta's four (the Order's, France's and the King's) and Calabria's two
    # (France's from 1806), none in a recorded passage's water; package 106a: the Canaries'
    # seven, Spain's through the range by one dated row each (decision 67: the holder as
    # dated rows even where one nation held it throughout)
    assert sorted(dated) == [
        "arrecife",
        "barcelona",
        "cabras",
        "carloforte",
        "genoa",
        "las-palmas",
        "marsaxlokk",
        "mazagan",  # package 106b: Portugal's until 1769, the Emperor's after
        "mgarr",
        "orotava",
        "reggio",
        "rosas",
        "san-sebastian-de-la-gomera",
        "santa-cruz-de-la-palma",
        "santa-cruz-de-tenerife",
        "scilla",
        "st-pauls-bay",
        "tabarka",
        "tarragona",
        "valencia",
        "valletta",
    ]
    for when, british, french in (
        (datetime(1805, 6, 3, 18), "neutral", "neutral"),
        (datetime(1805, 6, 4, 6), "hostile", "open"),
    ):
        w = world_at(OFF_THE_LIZARD, ports=("genoa",), start=when)
        assert w.dealings.stance(w.ports.ports["genoa"]) == british
        f = world_at(OFF_THE_LIZARD, ship=SCHOONER, nation="france", ports=("genoa",), start=when)
        assert f.dealings.stance(f.ports.ports["genoa"]) == french
        a = world_at(OFF_THE_LIZARD, ship=SCHOONER, ports=("genoa",), start=when)
        assert a.dealings.stance(a.ports.ports["genoa"]) == "neutral"
    # decision 69 (the lead's ruling of 2026-11-13, "the calendar and the world"), SUPERSEDING
    # BY DESIGN 79d's "the stance follows the world's day across the annexation": begun on 3
    # June and run into the 4th, the port is the world's as the record seeded it, Ligurian
    # and neutral (79d had it hostile on the 4th); only where the scenario follows the
    # historical course is the annexation the 4th's event, and hostile then, the port's own
    # holder France's
    w = world_at(OFF_THE_LIZARD, ports=("genoa",), start=datetime(1805, 6, 3, 22))
    assert w.dealings.stance(w.ports.ports["genoa"]) == "neutral"
    w.run(4 * 3600)
    assert w.clock.ship_time.date() == date(1805, 6, 4)
    assert w.ports.ports["genoa"].nation == "liguria"
    assert w.dealings.stance(w.ports.ports["genoa"]) == "neutral"
    h = world_at(
        OFF_THE_LIZARD, ports=("genoa",), start=datetime(1805, 6, 3, 22), follows_history=True
    )
    assert h.dealings.stance(h.ports.ports["genoa"]) == "neutral"
    h.run(4 * 3600)
    assert h.ports.ports["genoa"].nation == "france"
    assert h.dealings.stance(h.ports.ports["genoa"]) == "hostile"


# -- package 105, step 1: a port file's dated rows for more than its holder ----------------

_DATED_PORT = """
id: testport
name: Testport
nation:
  - {nation: malta, until: 1798-06-11, source: "a test"}
  - {nation: france, since: 1798-06-12, until: 1800-09-04, source: "a test"}
  - {nation: britain, since: 1800-09-05, source: "a test"}
outer_road: {lat_deg: 35.9, lon_deg: 14.52}
anchorage: {lat_deg: 35.9, lon_deg: 14.52}
mooring: {lat_deg: 35.89, lon_deg: 14.51}
shore: {lat_deg: 35.89, lon_deg: 14.51}
pilot:
  - {pilot: {station: the-road, names: [the Order's pilot]}, until: 1798-06-11, source: "a test"}
  - {pilot: {station: the-road, names: [the King's pilot]}, since: 1800-09-05, source: "a test"}
market: {currency: pounds, goods: [{good: wine, price: 20}]}
dockyard:
  - dockyard: {kind: chandlers}
    until: 1800-09-04
    source: "a test"
  - dockyard: {kind: yard, items: [{item: topmast, hours: 6, pounds: 40}]}
    since: 1800-09-05
    source: "a test"
crew_pool:
  - {crew_pool: {able: {count: 4}}, since: 1800-09-05, source: "a test"}
closed_to:
  - {closed_to: [britain], since: 1798-06-12, until: 1800-09-04, source: "a test"}
state:
  - state: blockaded
    blockade: {by: britain, since: "1798"}
    since: 1798-09-01
    until: 1800-09-04
    source: "a test"
  - {state: open, since: 1800-09-05, source: "a test"}
"""


def _dated_port(tmp_path, text=_DATED_PORT):
    path = tmp_path / "testport.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_dated_rows_give_each_key_the_row_in_force_on_the_day(tmp_path):
    """Package 105, step 1: `state`, `dockyard`, `closed_to`, `market`, `crew_pool` and
    `pilot` may be dated rows as `nation:` is; the row in force on the load's day goes into
    the field, and a day in no row reads the key as if the file gave none."""
    path = _dated_port(tmp_path)
    before = PT.load_port(path, when=datetime(1797, 1, 1))
    assert before.pilot.names == ("the Order's pilot",) and before.dockyard.kind == "chandlers"
    assert before.state == "open" and before.closed_to == [] and before.crew_pool == {}
    french = PT.load_port(path, when=datetime(1799, 6, 1))
    assert french.state == "blockaded" and french.blockaded_by == "britain"
    assert french.closed_to == ["britain"]
    assert french.pilot.names == ("the pilot",)  # no row in force: the default pilot
    after = PT.load_port(path, when=datetime(1805, 6, 1))
    assert after.dockyard.kind == "yard" and "topmast" in after.dockyard.items
    assert after.state == "open" and after.blockade is None and after.closed_to == []
    assert after.crew_pool == {"able": {"count": 4.0}}
    assert after.market.goods["wine"].price == 20.0  # one value: every day
    assert {k for k, _ in after.dated} == {"pilot", "dockyard", "crew_pool", "closed_to", "state"}
    # both ends counted in, as `_dated_nation` counts them
    assert PT.load_port(path, when=datetime(1800, 9, 4)).state == "blockaded"
    assert PT.load_port(path, when=datetime(1800, 9, 5)).state == "open"
    # no day: the first row, as the first nation
    assert PT.load_port(path).pilot.names == ("the Order's pilot",)


def _ports_of(port, when, follows_history):
    """A ports' table of one port in a world of a clock and a scenario, for the day's tick."""
    clock = type("Clock", (), {"ship_time": when})()
    scenario = type("Scenario", (), {"start_time": when, "follows_history": follows_history})()
    world = type("World", (), {"clock": clock, "scenario": scenario})()
    ports = PT.Ports.__new__(PT.Ports)
    ports.world, ports.ports = world, {"testport": port}
    return ports, clock


def test_dated_rows_seed_the_port_and_the_day_moves_nothing(tmp_path):
    """Decision 69 (the lead's ruling of 2026-11-13, "the calendar and the world"): the
    record's rows seed the port on the scenario's first day and the port is then the
    world's; the day's turn applies no row. SUPERSEDES BY DESIGN package 105's
    `test_dated_rows_turn_with_the_worlds_day`, which had the ports' tick put each dated
    key to the running day: there the port was open with a yard on 5 September 1800; here,
    begun on the 4th, it stays blockaded with the chandlers', the record's change being no
    longer the calendar's to make."""
    path = _dated_port(tmp_path)
    port = PT.load_port(path, when=datetime(1800, 9, 4, 12))
    ports, clock = _ports_of(port, datetime(1800, 9, 4, 12), follows_history=False)
    ports.tick()
    assert port.state == "blockaded" and port.dockyard.kind == "chandlers"
    clock.ship_time = datetime(1800, 9, 5, 0, 1)
    ports.tick()
    assert port.state == "blockaded" and port.dockyard.kind == "chandlers"
    assert port.pilot.names == ("the pilot",)


def test_dated_rows_are_the_days_events_where_the_scenario_follows_history(tmp_path):
    """Decision 69: with `follows_history: true` each row that begins or ends on a day is
    that day's event, and the old test's turn holds (open with a yard and the King's pilot
    on 5 September 1800); a day of no event changes nothing, and a clock that jumps over
    the event's day still takes it."""
    path = _dated_port(tmp_path)
    port = PT.load_port(path, when=datetime(1800, 9, 4, 12))
    ports, clock = _ports_of(port, datetime(1800, 9, 4, 12), follows_history=True)
    ports.tick()
    assert port.state == "blockaded" and port.dockyard.kind == "chandlers"
    clock.ship_time = datetime(1800, 9, 5, 0, 1)
    ports.tick()
    assert port.state == "open" and port.dockyard.kind == "yard"
    assert port.pilot.names == ("the King's pilot",)
    jumped = PT.load_port(path, when=datetime(1800, 9, 1, 12))
    ports, clock = _ports_of(jumped, datetime(1800, 9, 1, 12), follows_history=True)
    clock.ship_time = datetime(1800, 9, 9, 6)
    ports.tick()
    assert jumped.state == "open" and jumped.dockyard.kind == "yard"


def test_a_scenarios_entry_goes_over_every_dated_row(tmp_path):
    """A scenario's `state:` goes over the file's rows, and its closures are added to each
    row's, as they go over a file's one value."""
    path = _dated_port(tmp_path)
    port = PT.load_port(
        path, state={"state": "open", "closed_to": ["spain"]}, when=datetime(1799, 6, 1)
    )
    assert port.state == "open" and port.closed_to == ["britain", "spain"]
    port.on_day(datetime(1805, 1, 1))
    assert port.closed_to == ["spain"]


@pytest.mark.parametrize(
    ("old", "new", "words"),
    [
        (
            '{state: open, since: 1800-09-05, source: "a test"}',
            "{state: open, since: 1800-09-05}",
            "source",
        ),
        ("since: 1800-09-05\n    source", "since: 1800-09-01\n    source", "overlap"),
        ("since: 1800-09-05\n    source", "since: 5 September 1800\n    source", "not a day"),
        (
            "since: 1798-09-01\n    until: 1800-09-04",
            "since: 1798-09-01\n    until: 1700-01-01",
            "before it begins",
        ),
    ],
)
def test_dated_rows_are_refused_in_words(tmp_path, old, new, words):
    assert old in _DATED_PORT
    path = _dated_port(tmp_path, _DATED_PORT.replace(old, new, 1))
    with pytest.raises(ValueError, match=words):
        PT.load_port(path, when=datetime(1805, 6, 1))


def _track_legs(port, which):
    """A port's track as the planner sails it, leg by leg: `in` from the outer road,
    `to_sea` from the anchorage, `from_sea` from its first mark."""
    from freesail.world.captains import Planner

    w = _track_world()
    legs = [leg.position for leg in Planner(w)._port_track(port, which)]
    start = {"in": [port.outer_road.position], "to_sea": [port.anchorage.position]}.get(which, [])
    marks = start + legs
    return list(zip(marks, marks[1:], strict=False))


_TRACK_WORLD: dict[str, Any] = {}


def _track_world():
    """A world on the whole chart with every port (made once)."""
    if "w" not in _TRACK_WORLD:
        root = Path(__file__).resolve().parents[1]
        ports = sorted(p.stem for p in (root / "data" / "ports").glob("*.yaml"))
        sc = Scenario(
            start_time=datetime(1805, 6, 12, 5, 0),
            wind_from_deg=270.0,
            wind_speed_kn=14.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": 50.0, "lon_deg": -5.0},
            chart="atlantic-east",
            ports=ports,
            nation="britain",
        )
        _TRACK_WORLD["w"] = make_world(7, "data/ships/frigate-36.yaml", sc)
    return _TRACK_WORLD["w"]


def test_truth_7_1006_a_tracks_own_data_says_its_least_depth_and_its_tide_as_the_chart_gives():
    """Package 147, step 4 (the lead's ruling of 2026-12-18, 23:18): a port file's
    `track_notes` says, by the track, its least depth at the chart's datum and the tide it is
    sailed on; each least is the chart's own along the track as the planner sails it, within
    a tenth. Morlaix's river is a tide-port's (Faden p. 44), re-laid by one mark west of the
    Taureau; Brest's way from the Iroise to Bertheaume by one mark east of the fort, clear at
    every tide. A note for a track the file has not, or a key a note has not, is refused."""
    from freesail.world.ports import _track_notes

    w = _track_world()
    noted = {pid: p for pid, p in w.ports.ports.items() if p.track_notes}
    assert {"morlaix", "brest", "roscoff"} <= set(noted)
    for pid, port in sorted(noted.items()):
        for which, note in port.track_notes.items():
            if "least_m" in note:
                least = min(w.chart.least_depth_along(a, b)[0] for a, b in _track_legs(port, which))
                assert least == pytest.approx(note["least_m"], abs=0.1), (pid, which, least)
    morlaix = w.ports.ports["morlaix"]
    for which in ("in", "to_sea"):
        assert "tide-port" in morlaix.track_notes[which]["tide"]
        assert morlaix.track_notes[which]["least_m"] >= 2.6
    assert "48 40.62 N 3 53.49 W" in morlaix.tracks["in"]
    brest = w.ports.ports["brest"]
    for which in ("from_sea", "to_sea"):
        assert "48 19.8 N 4 41.4 W" in brest.tracks[which]
    # the channel of Bas's two passages (step 2b-ii): the western at every tide, the eastern
    # for the tide only, though a lane of it nowhere dries (Faden p. 45; old: below nothing, laid
    # over the bank north of the Roche Piguet); read, and planned by none
    roscoff = w.ports.ports["roscoff"]
    assert set(roscoff.tracks) == {"western", "eastern"}
    assert roscoff.track_notes["western"]["least_m"] >= 3.0
    assert 0.0 <= roscoff.track_notes["eastern"]["least_m"] < 1.0
    assert "for the tide only" in roscoff.track_notes["eastern"]["tide"]
    with pytest.raises(ValueError, match="a track the file has not"):
        _track_notes({"out": {"least_m": 1.0}}, {"in": ["x"]}, "f.yaml")
    with pytest.raises(ValueError, match="a note says least_m and tide"):
        _track_notes({"in": {"least": 1.0}}, {"in": ["x"]}, "f.yaml")


# the tracks laid through a charted danger's own size, each (port, track, danger): carried fault
# 566's, to be laid again by its tool. A row goes when its track is mended; none is added
_TRACKS_THROUGH_A_DANGER = {
    ("djidjelli", "to_sea", "djidjelli-reef"),
    ("djidjelli", "from_sea", "djidjelli-reef"),
    ("le-havre", "in", "l-eclat"),
    ("maddalena", "to_sea", "parau-rocks"),
    ("maddalena", "in", "parau-rocks"),
    ("rochefort", "to_sea", "boyart-bank"),
    ("rochefort", "in", "boyart-bank"),
    ("santander", "to_sea", "santander-bank"),
    ("santander", "in", "santander-bank"),
}


def test_no_ports_track_runs_through_a_charted_danger_but_the_carried_ones():
    """A track's water is read from the soundings, and a rock is a charted danger with a size:
    Falmouth's way in held 6.5 m all along and ran 87 m from the middle of the Black Rock, a
    hundred in extent, and a schooner with no pilot was lost on it. Every leg of every port's
    track, as the planner sails it, is asked of the dangers."""
    w = _track_world()
    through = {
        (pid, which, f.id)
        for pid, port in w.ports.ports.items()
        for which in port.tracks
        for a, b in _track_legs(port, which)
        for f, off, _ in w.chart.line_passes(a, b, 0.0)
        if off < f.extent_m
    }
    assert through == _TRACKS_THROUGH_A_DANGER


def test_falmouths_way_in_goes_by_the_eastern_channel():
    """Between the Black Rock and St Anthony's Head on White's leading line, two cables all but a
    few metres off the Lugo rock and more off the Black Rock, in ten metres at the datum."""
    w = _track_world()
    legs = _track_legs(w.ports.ports["falmouth"], "in")
    rock = w.chart.feature("black-rock-falmouth").position
    assert len(legs) == 2 and legs[0][1].lon_deg > rock.lon_deg
    for a, b in legs:
        assert w.chart.least_depth_along(a, b)[0] >= 10.0
        near = {f.id: off for f, off, _ in w.chart.line_passes(a, b, 2.0 * units.CABLE)}
        assert all(off >= 1.9 * units.CABLE for off in near.values()), near


def test_truth_7_1010_roscoffs_road_and_falmouths_mooring_say_the_water_they_hold():
    """Package 147, step 4 (the lead's rulings of 2026-12-18, 23:18; the owner's word of 17
    December: "a road should only hold the draught that it really could"): the road of Bas
    says Bellin's three brasses at low water of springs, two fathoms at the datum, as the
    chart has it, and its pilot tells a ship of more than ten feet she lies there at the neaps
    and not at the springs (a fathom under her keel at low water, the let-go rule's);
    Falmouth's mooring stands on the inner harbour's two fathoms, and sends a ship of
    more than eleven feet to Carrick Road: the schooner moors there and floats at 1805's
    lowest tide, the brig goes to the road."""
    w = _track_world()
    roscoff = w.ports.ports["roscoff"]
    road = roscoff.anchorage
    assert road.depth_m == pytest.approx(units.fathoms_to_m(2.0))
    assert road.depth_m == pytest.approx(w.chart.depth_at(road.position), abs=0.3)
    assert "above ten feet lies here at the neaps" in roscoff.pilot.words["anchorage"]
    assert "three brasses at low water of the springs" in w.chart.feature("batz-road").says
    falmouth = w.ports.ports["falmouth"]
    berth = falmouth.mooring
    assert berth.deep_draught_ft == 11
    two_fathoms_at_the_datum = units.fathoms_to_m(2.0) - 0.6  # the sheet's low water 0.6 m over it
    assert w.chart.depth_at(berth.position) == pytest.approx(two_fathoms_at_the_datum, abs=0.05)
    assert berth.depth_m == pytest.approx(w.chart.depth_at(berth.position), abs=0.1)
    assert falmouth.mooring_for(3.3) is berth  # the topsail schooner, 10.8 ft
    assert falmouth.mooring_for(3.5) is falmouth.anchorage  # the brig, 11.5 ft


# -- package 147, carried fault 184: St Malo, in and out ------------------------------------------


def _off_st_malo(hour: int, wind: float, at=(48.80, -2.20), **kw):
    """A trader of the topsail schooner's rig four hours' sail from St Malo, on the whole chart."""
    return make_world(
        7,
        str(Path(__file__).resolve().parents[1] / "data" / "ships" / "topsail-schooner.yaml"),
        Scenario(
            start_time=datetime(1805, 6, 12, hour, 0),
            wind_from_deg=wind,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": at[0], "lon_deg": at[1]},
            region="channel-west",
            ports=["falmouth", "plymouth", "brest", "weymouth", "poole", "st-malo"],
            nation="denmark",
            ship_heading_deg=160.0,
            ship_speed_kn=4.0,
            **kw,
        ),
    )


def test_truth_7_1107_ships_are_made_bound_for_st_malo_and_sail_in_by_the_bay():
    """No ship could be made bound for St Malo (the view's reader's tenth verdict). Made as the
    world's business makes them, under the far guard: from five places at sea, and out of Weymouth,
    Poole and Plymouth, for her; and out of her for Falmouth and Plymouth. The one off her coast
    sails in: by her outer road, the bay of La Fresnaye, to an anchor in the road of St Malo."""
    from freesail.world.geo import Position, bearing_and_distance
    from freesail.world.ships import vessel_from_spec

    # the player's ship is well out, so that this one stays a far body from first to last
    w = _off_st_malo(4, 315.0, at=(49.6, -3.2))
    ports = w.ports.ports

    def made(at, bound, departing=""):
        spec = {
            "id": f"try-{bound}-{departing}",
            "description": "merchant brig",
            "name": "Twee Gebroeders",
            "nation": "denmark",
            "position": {"lat_deg": at.lat_deg, "lon_deg": at.lon_deg},
            "goal": "bound for Falmouth",  # the intent's plan takes its place
            "intent": f"bound for {ports[bound].name}",
            "colours": "shown",
        }
        return vessel_from_spec(w, spec | ({"departing": departing} if departing else {}), 1)

    for lat, lon in ((50.05, -3.4), (49.6, -3.2), (50.35, -2.5), (49.4, -3.1), (49.1, -2.95)):
        made(Position(lat, lon), "st-malo")
    for pid in ("weymouth", "poole", "plymouth"):
        made(ports[pid].anchorage.position, "st-malo", pid)
    for pid in ("falmouth", "plymouth"):
        made(ports["st-malo"].anchorage.position, pid, "st-malo")
    # her last leg is the anchor's: the planner laid the bay after it while the file did not name it
    ship = made(Position(48 + 44.5 / 60, -2.25), "st-malo")
    assert [leg[0] for leg in ship.plan].index("anchor") == len(ship.plan) - 1
    w.vessels.add(ship)
    road, bay = ports["st-malo"].anchorage.position, ports["st-malo"].outer_road.position
    nearest = math.inf
    for _ in range(66):
        w.run(300)
        nearest = min(nearest, bearing_and_distance(ship.position, bay)[1])
        if ship.plan[0][0] == "anchor":
            break
    assert ship.plan == [("anchor", "st-malo")]
    assert bearing_and_distance(ship.position, road)[1] < 0.5 * units.NAUTICAL_MILE
    assert nearest < 1.5 * units.NAUTICAL_MILE


def test_truth_7_1109_the_road_of_st_malo_lies_in_six_fathoms_clear_of_the_strand():
    """Faden 1793, p. 40: "under the city, where you cast anchor in 6 or 7 fathoms water"; White
    1835, p. 86: "you will never have less water than 30 feet". The road has six fathoms at low
    water of springs. A merchant brig, a frigate and a 74 float there all round at the lowest of
    the tide, and a ship carried a quarter of a mile past it on the course she comes in by is in
    water still. (Old: 400 m to the east, where the brig's circle lay over the strand, and a
    captain who let go late took the ground there.)"""
    from freesail.world import regimes
    from freesail.world.geo import Position, bearing_and_distance, destination
    from freesail.world.ports import load_port, port_files

    w = _off_st_malo(4, 315.0)
    port = load_port(port_files()["st-malo"], w.chart)
    road = port.anchorage
    lowest = regimes.tide_span(w.tide, road.position)[0]
    springs = w.chart.depth_at(road.position) + 1.5  # the sheet's low water over the datum
    assert 6.0 <= springs / units.FATHOM <= 7.0
    assert springs == pytest.approx(road.depth_m, abs=0.5)
    for hull in ("merchant-brig", "frigate-36", "seventy-four"):
        figures = regimes.figures_of_file(f"data/ships/{hull}.yaml")
        water, where = regimes.on_her_circle(w.chart, w.tide, road.position, figures)
        assert water > 0.0, (hull, round(water, 2), where)
    last = Position(48 + 38.99 / 60, -(2 + 2.93 / 60))
    course = bearing_and_distance(last, road.position)[0]
    brig = regimes.figures_of_file("data/ships/merchant-brig.yaml").draught_m
    for past in range(0, 464, 25):
        here = w.chart.depth_at(destination(road.position, course, float(past)))
        assert here + lowest > brig, (past, here)


@pytest.mark.slow
@pytest.mark.parametrize(("hour", "goes_in"), [(5, True), (8, False)], ids=["flood", "ebb"])
def test_truth_7_1107b_a_captain_for_st_malo_takes_her_tide_and_her_pilot_in_the_bay(hour, goes_in):
    """Faden 1793, p. 41: a ship is bound to the bay of La Fresnaye "either to wait for the tide to
    go up to St. Malo, or to take a pilot". A schooner under her captain's intent, off Cape Fréhel
    at two hours of one tide. With the flood under her the pilot conns her in by the Grande Porte to
    an anchor in the road; on the ebb she comes to an anchor in the bay. She touches in neither.
    (The channel stood in the track from the sea: she went in on the ebb, the pilot would not take
    the conn, "bring her to the station first, the bay of La Fresnaye", and she lay aground.)"""
    from freesail.world.geo import bearing_and_distance

    w = _off_st_malo(hour, 315.0, intent="bound for St Malo")
    port = w.ports.ports["st-malo"]
    for _ in range(60):
        w.run(300)
        if any(e.kind == "ship.brought_up" for e in w.log):
            break
    kinds = {e.kind for e in w.log}
    assert "ship.brought_up" in kinds and "port.pilot_aboard" in kinds
    assert "ship.aground" not in kinds
    assert not [e for e in w.log if e.kind == "order.rejected" and "to the station first" in e.text]
    berth = port.anchorage if goes_in else port.outer_road
    off = bearing_and_distance(w.position, berth.position)[1] / units.NAUTICAL_MILE
    assert off < (0.5 if goes_in else 1.5), round(off, 2)


def test_every_port_is_found_by_its_own_name_and_by_its_id_and_an_intent_reads_it_so():
    """Carried fault 341: the article was struck off the words and not off the port's name,
    so that `the Goletta, the road of Tunis` was the name of no port, and `the Road of
    Hyeres` the chart's mark and not the port. Every port of the files, over the whole chart,
    by its name and its id, however they are written, is itself and no other; and a voyage
    written from its name, as the world's business writes one, is a voyage to the port."""
    from freesail.world.captains import read_intent

    w = make_world(
        7,
        SCHOONER,
        Scenario(
            start_time=datetime(1805, 6, 12, 10, 0),
            wind_from_deg=270.0,
            wind_speed_kn=14.0,
            position={"lat_deg": 49.5, "lon_deg": -5.5},
            region="atlantic-east",  # every region of the chart
            ports=sorted(PT.port_files()),
            nation="britain",
        ),
    )
    ports = list(w.ports.ports.values())
    assert len(ports) == len(PT.port_files())
    for port, other in zip(ports, [*ports[1:], ports[0]], strict=True):
        bare = port.name.removeprefix("the ")
        for words in (port.name, port.name.upper(), bare, port.id, port.id.replace("-", " ")):
            assert w.ports.find(words) is port, (port.id, words)
        for words in (bare, port.id):
            assert w.ports.find(f"  the {words}") is port, (port.id, words)
        for form in ("bound for {}", "run home to {}", "carry this letter to {}"):
            assert read_intent(w, form.format(port.name)).destination == port.id
        intent = read_intent(w, f"trade 40 tons of tin from {port.name} to {other.name}")
        assert (intent.origin, intent.destination) == (port.id, other.id)
    for name, pid in {
        "the Goletta, the road of Tunis": "la-goletta",
        "the Road of Hyeres": "hyeres",
        "the Mole of Girgenti": "girgenti",
        "the Havre": "le-havre",
        "the Gulf of Palmas": "gulf-of-palmas",
        "Le Havre": "le-havre",
        "Port-Mahon": "port-mahon",
    }.items():
        assert w.ports.find(name) is w.ports.ports[pid]
    for nobody in ("", "the", "...", "Nowhere, of no chart", "the road"):
        assert w.ports.find(nobody) is None


# The three outer roads of 127 that the chart has no mark for: places to wait under sail.
# Gibraltar's lies in 151 fathoms and Tarifa's in 67; Ceuta's in 30, with 151 a mile and a half off,
# where a captain counts it reached. With a mark there one who comes by night or on the wrong tide
# orders his anchor in no anchoring ground, over and over, and his state says "at anchor" while she
# sails on (carried fault 374, the engine's). The marks go in with that fault's mend, and this list
# goes out; the truths below ask that it be exact.
ROADS_THAT_WAIT_FOR_374 = {"ceuta", "gibraltar", "tarifa"}


def test_truth_7_1117_a_ports_anchorage_and_the_charts_mark_of_its_name_are_one_place():
    """A captain measures his distance to the anchorage by the chart's mark of its name, and lets go
    by the depth the port's file gives. St Malo's road was moved into the channel by the file alone,
    and the mark of the same name stayed 483 m to the east: he ordered his anchor two minutes late
    (carried fault 363). So each port's anchorage names a mark, the chart finds that mark and no
    other by the name, it lies within a cable, and the two give one depth; and where the file gives
    a place of its own beside the mark's, for a chart that has not the mark, that is the same place.
    Each outer road is held the same way (sixteen had no mark, carried fault 369; three still have
    none, `ROADS_THAT_WAIT_FOR_374`), and each mooring whose name the chart has: La Rochelle's stood
    524 m from the mark of its name and Lorient's 301, and the marks were wrong.

    What it passes over is counted and not silent: 57 moorings have a name the chart has not, a quay
    or a creek of the port's own; at 14 anchorages and outer roads the file or the mark gives no
    depth, so none is compared; and a mooring is held to its place and not to the mark's depth, for
    four give a berth's own (Algiers 20 fathoms for 23, Almeria, Cartagena, Malaga). Nor is any
    figure held to the water that the chart has there."""
    import yaml

    from freesail.world.chart import load_chart
    from freesail.world.geo import Position, bearing_and_distance
    from freesail.world.ports import load_port, port_files

    chart = load_chart("atlantic-east")
    ports = {k: load_port(path, chart) for k, path in port_files().items()}
    assert len(ports) > 120
    unmarked: list[str] = []
    without_depth: list[tuple[str, str]] = []
    for key, port in ports.items():
        written = yaml.safe_load(port_files()[key].read_text(encoding="utf-8"))
        for spot, word in (
            (port.anchorage, "anchorage"),
            (port.outer_road, "outer_road"),
            (port.mooring, "mooring"),
        ):
            named = chart.feature(spot.feature_id) if spot.feature_id else None
            by_file = written[word].get("feature")
            mark = chart.find_feature(named.name if named is not None else spot.name)
            if word == "outer_road" and key in ROADS_THAT_WAIT_FOR_374:
                assert by_file is None and mark is None, (key, "marked now: take it off the list")
                continue
            assert named is not None or (word == "mooring" and not by_file), (key, word, by_file)
            if mark is None:
                assert word == "mooring", (key, spot.name)
                unmarked.append(key)
                continue
            apart = bearing_and_distance(spot.position, mark.position)[1]
            assert apart < units.CABLE, (key, spot.name, mark.id, round(apart))
            own = written[word]
            if own.get("lat_deg") is not None:
                place = Position(float(own["lat_deg"]), float(own["lon_deg"]))
                apart = bearing_and_distance(place, mark.position)[1]
                assert apart < units.CABLE, (key, spot.name, "by the file", round(apart))
            if word == "mooring":
                continue
            if spot.depth_m is not None and mark.depth_fathoms is not None:
                there = float(mark.depth_fathoms) * units.FATHOM
                assert abs(spot.depth_m - there) < 0.5 * units.FATHOM, (key, spot.name)
            else:
                without_depth.append((key, word))
    assert (len(unmarked), len(without_depth)) == (57, 14), (
        "the counts are what is passed over: move them if a port or a mark changed by design",
        unmarked,
        without_depth,
    )


def test_truth_7_1121_every_outer_road_is_found_by_the_captains_own_reader_of_places():
    """A captain's book asks "the distance to" the port's outer road by its name: for the bearing
    of the land in pilot water, fourteen miles off. At sixteen ports of 127 the road was a place
    pricked in the port's file, with a name that the chart had not ("off the mole of Malaga"), so
    the question had no answer and the order was never carried out (carried fault 369). Asked here
    of the reader itself, by the words each captain's book is filled with. At three there is no
    answer still, and it is asked that there be none (`ROADS_THAT_WAIT_FOR_374`).

    The mark says no more of the place than is known. No pilot read names these roads, so none of
    their marks states a ground: the lead brings up the words of the nearest mark that states one,
    and St Mary's bare "sand", the port file's judgement, hid White's words for that ground from a
    ship in the Sound, and her cast agreed with no water about her."""
    from types import SimpleNamespace

    import yaml

    from freesail.world.captains import Captain
    from freesail.world.geo import bearing_and_distance

    world = _track_world()
    words = Captain._spot_words
    ports = world.dealings.ports
    assert len(ports) > 120
    for key, port in ports.items():
        for spot in (port.outer_road, port.anchorage):
            found = world.navigation.place_of(words(SimpleNamespace(world=world), spot))
            if spot is port.outer_road and key in ROADS_THAT_WAIT_FOR_374:
                assert found is None, (key, "found now: take it off the list")
                continue
            assert found is not None, (key, spot.name)
            apart = bearing_and_distance(found[0], spot.position)[1]
            assert apart < units.CABLE, (key, spot.name, found[1], round(apart))
    folder = Path(__file__).resolve().parents[1] / "data/charts/features"
    judged = [
        f
        for file in sorted(folder.glob("*.yaml"))
        for f in yaml.safe_load(file.read_text(encoding="utf-8"))["features"]
        if "named in no pilot read" in str(f.get("fix"))
    ]
    assert len(judged) == 13 and {f["kind"] for f in judged} == {"road"}
    assert not [f["id"] for f in judged if f.get("bottom")], "a ground that no pilot gives"


# The anchorages where a merchant brig does not float on her whole circle, each with the reason: a
# cove or a basin that the chart has not the shape of; modern works on the period's water (carried
# faults 99 and 339); rivers and harbours as shallow as that; a bank that the chart has not as its
# pilot has (carried fault 415); and a mark that waits (carried fault 418).
# Collo and San Sebastian de la Gomera came off with the depth sweep.
SWINGS_FOUL = {
    "arrecife": "a harbour within a ridge of rocks, where the chart has the modern port's land",
    "djidjelli": "the modern moles",
    "ustica": "a cove a tenth of a mile wide, which the chart has not",
    "genoa": "the modern port",
    "palermo": "the modern port",
    "palma": "the modern port",
    "oporto": "a river",
    "paimboeuf": "a river that has silted",
    "poole": "a shallow harbour",
    "morlaix": "the mark waits for how a captain comes to an anchor (carried fault 418)",
    "santa-cruz-de-tenerife": "a steep bank, whose ground is to be drawn (carried fault 415)",
}


def test_truth_7_1123_a_brig_at_anchor_swings_clear_at_every_port_but_those_named():
    """A mark for an anchorage was put, by an old rule, in the nearest water of half its pilot's
    depth: at sixteen ports within a ship's own swing of the shore, and at four (Bougie, Lisbon,
    Palermo, Arrecife) a captain who started from his anchorage was aground in five minutes
    (carried fault 352). So a merchant brig let go at the mark of each port's anchorage floats on
    her whole circle at the lowest of the tide, by the rule that lays up a hull
    (`regimes.floats_on_her_circle`); and the ports where she does not are named with the reason,
    and no other is let go. The list is exact: a port that is mended is taken off."""
    from freesail.world import regimes
    from freesail.world.chart import load_chart
    from freesail.world.ports import load_port, port_files
    from freesail.world.tide import load_tide

    chart, tide = load_chart("atlantic-east"), load_tide()
    brig = regimes.figures_of_file("data/ships/merchant-brig.yaml")
    foul = {
        key
        for key, path in port_files().items()
        if not regimes.floats_on_her_circle(
            chart, tide, load_port(path, chart).anchorage.position, brig
        )
    }
    assert foul == set(SWINGS_FOUL), (
        "foul and not named:",
        sorted(foul - set(SWINGS_FOUL)),
        "named and clear, take it off:",
        sorted(set(SWINGS_FOUL) - foul),
    )


# The anchorages whose mark has less water than its own figure, by more than a fathom and more than
# a quarter of the figure, each with the reason. Where the ground is wrong (modern works, a river
# or a bay that has silted, a harbour that the grid has too shoal) to move the mark would only hide
# it.
SHORT_OF_ITS_FIGURE = {
    "augusta": "the ground is to be drawn (carried fault 415)",
    "bona": "the ground is to be drawn (carried fault 415)",
    "cagliari": "the ground is to be drawn (carried fault 415)",
    "civita-vecchia": "the modern port",
    "djidjelli": "the modern moles",
    "genoa": "the modern port",
    "oran": "the modern port at Mers el Kebir",
    "palma": "the modern port",
    "paimboeuf": "a river that has silted",
    "santander": "a bay that has silted",
    "stora": "the grid has the cove shoaler than its pilot",
    "syracuse": "the grid has the harbour shoaler than its pilot",
    "terranova": "the grid has the gulf shoaler than its pilot",
    "poole": "the figure is the middle of the pilot's range",
    "calais": "the figure is by judgement, no pilot read giving one",
    "dover": "the figure is by judgement, no pilot read giving one",
    "downs": "the figure is by judgement, no pilot read giving one",
    "gibraltar": "the figure is by judgement, no pilot read giving one",
    "las-palmas": "the figure is by judgement, no pilot read giving one",
    "mgarr": "seven and a half fathoms for ten, the very edge: the figure is to come down",
    "morlaix": "the mark waits for how a captain comes to an anchor (carried fault 418)",
    "rochefort": "the mark waits for how a captain comes to an anchor (carried fault 418)",
    "la-rochelle": "the mark waits for how a captain comes to an anchor (carried fault 418)",
    "leghorn": "the mark waits for how a captain comes to an anchor (carried fault 418)",
}


def test_truth_7_1126_a_ports_anchorage_has_the_water_of_its_own_figure_but_those_named():
    """A mark for an anchorage bears a depth, its pilot's, which the player reads and by which a
    captain lets go. Many stood in half of it (package 147, the depth sweep), where a brig floated
    and nothing said so. So at the mark of each port's anchorage the chart's water is not less than
    its figure by both more than a fathom and more than a quarter of the figure; the ports where it
    is are named with the reason. The list is exact: a port that is mended is taken off."""
    from freesail.world.chart import load_chart
    from freesail.world.ports import load_port, port_files

    chart = load_chart("atlantic-east")
    read, short = 0, {}
    for key, path in port_files().items():
        spot = load_port(path, chart).anchorage
        figure = chart.feature(spot.feature_id).depth_fathoms if spot.feature_id else None
        if figure is None:
            continue
        read += 1
        water = chart.depth_at(spot.position) / units.FATHOM
        if figure - water > max(1.0, figure / 4):
            short[key] = (figure, round(water, 1))
    assert read == 124
    assert set(short) == set(SHORT_OF_ITS_FIGURE), (
        "short and not named:",
        {k: v for k, v in short.items() if k not in SHORT_OF_ITS_FIGURE},
        "named and not short, take it off:",
        sorted(set(SHORT_OF_ITS_FIGURE) - set(short)),
    )
