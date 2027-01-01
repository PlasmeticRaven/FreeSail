"""Standard case 7, into port and ashore and out again (`docs/dev/StandardCases.md`), played by a
player's own orders at Falmouth: in under the pilot, anchored, ashore and back, and OUT under the
pilot, given him at her anchor and given him under way.

Player B's game of 26 December 2026 lost the frigate at the last step: weighed with no sail set and
given to the pilot half an hour after, she went astern forty minutes under his courses and took
the mud. His way out is now the way he takes her in: his legs judged, the channel's marks, the
stream waited for at anchor, and her topsails set before she casts. What every other port's pilot
showed when all were tried is held here too, each at the port that showed it."""

from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from freesail import units
from freesail.world.chart import load_chart
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.ports import PILOT_ACTOR, PILOT_BOX_OFF_S, load_port, port_files
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from tests.test_ports import FRIGATE, SCHOONER, _pilot_aboard, at_anchor_in, events, world_at

CARRICK_ROAD = {"lat_deg": 50.1620, "lon_deg": -5.0370}  # the road's own mark
# on the slope of St Mawes bank, where the mark stood before: no room to fall to the eastward
BY_THE_BANK = Position(50.1631, -5.0345)
OUTER_ROAD = {"lat_deg": 50.1378, "lon_deg": -5.0333}
CLEAR_OF_THE_ROAD = 50.128  # the latitude half a mile south of the outer road's mark
EBB = datetime(1805, 6, 14, 10, 0)
FLOOD = datetime(1805, 6, 14, 14, 30)  # four hours of it to come
LAST_OF_THE_FLOOD = datetime(1805, 6, 14, 16, 30)


def _off_the_rock(w) -> float:
    rock = w.chart.feature("black-rock-falmouth").position
    return bearing_and_distance(w.position, rock)[1]


def _until_out(w, hours: float) -> tuple[float, bool]:
    """Run till she is clear of the road; how near she passed the Black Rock, and whether she
    passed to the eastward of it."""
    rock = w.chart.feature("black-rock-falmouth").position
    nearest, side = float("inf"), True
    for _ in range(int(hours * 60)):
        w.run(60)
        off = _off_the_rock(w)
        if off < nearest:
            nearest, side = off, w.position.lon_deg > rock.lon_deg
        if w.position.lat_deg < CLEAR_OF_THE_ROAD:
            return nearest, side
    raise AssertionError(f"not out in {hours} hours: {w.position}")


def _his_orders(w) -> list[str]:
    return [e.text for e in events(w, "order.accepted") if e.actor == PILOT_ACTOR]


def _he_waits(w) -> list[str]:
    """Why he lies, as he says it; but for his word that she is swinging to the tide yet."""
    return [e.text for e in events(w, "port.pilot_waits")]


def _till_he_has_looked(w) -> None:
    """He looks as soon as she rides."""
    for _ in range(25):
        w.run(60)
        if _his_orders(w) or _he_waits(w):
            return
    raise AssertionError("he neither weighs nor says what he waits for")


def test_given_her_at_anchor_in_carrick_road_he_takes_her_out_by_the_eastern_channel():
    """At anchor he took the conn and nothing came of it. He weighs her under her topsails and
    stands down the eastern channel, "the better" by his own words, a cable and more clear of the
    Black Rock, which lies on the straight line to the outer road."""
    w = at_anchor_in(CARRICK_ROAD, heading=270.0, wind=270.0, start=EBB)
    _pilot_aboard(w)
    assert w.submit("let the pilot take her out").kind == "port.conn"
    nearest, to_the_eastward = _until_out(w, 3.0)
    assert to_the_eastward and nearest > 1.5 * units.CABLE
    assert any("we weigh and take her out" in t for t in _his_orders(w))
    assert not events(w, "ship.aground")


def test_on_the_flood_he_lies_at_her_anchor_and_says_what_he_waits_for():
    """ "A ship takes the Road on the flood and leaves on the ebb", the port's file has it; and a
    frigate bound out was told that the flood was making and served. The wind south-westerly: with
    it free for the sea he does not wait."""
    w = at_anchor_in(OUTER_ROAD, heading=240.0, wind=240.0, start=FLOOD)
    _pilot_aboard(w)
    w.submit("let the pilot take her out")
    assert "; the ebb will serve from about " in w.dealings.pilot_reading()["words"]
    _till_he_has_looked(w)
    said = _he_waits(w)
    assert len(said) == 1 and said[0].startswith(
        "The pilot: the flood would set her in again before she has way on her; we lie here and "
        "wait for the flood to slacken, about "
    )
    assert w.at_anchor and not _his_orders(w)
    # asked, he says it again; and no longer that the ebb serves her
    waits = "he flood would set her in again before she has way on her; we lie here and wait for "
    assert waits in w.dealings.answer("why we wait") and waits in w.dealings.pilot_words()
    _until_out(w, 5.0)
    assert len(set(_he_waits(w))) == len(_he_waits(w))  # each thing said once
    assert not events(w, "ship.aground")


def _adrift_on_the_flood(wind: float):
    """The game that was lost, its last hour alone: the anchor weighed under bare poles, twenty
    minutes adrift on the flood, plain sail ordered and the pilot given her in one breath."""
    start = LAST_OF_THE_FLOOD
    w = at_anchor_in(OUTER_ROAD, heading=wind, wind=wind, start=start)
    w.submit("weigh anchor")
    for _ in range(60):
        w.run(30)
        if not w.at_anchor:
            break
    w.run(1200)
    assert not w.at_anchor and w.ship.dyn.u < 0.0  # she drives astern
    _pilot_aboard(w)
    w.submit("set plain sail")
    w.submit("let the pilot take her out")
    w.run(300)
    assert _his_orders(w)[0] == (
        "The pilot: she has no way on her; we bring her up, and weigh with her topsails set, sir."
    )
    assert w.at_anchor
    return w


def test_given_her_adrift_with_no_sail_set_he_brings_her_up_before_he_takes_her_out():
    w = _adrift_on_the_flood(290.0)
    _until_out(w, 6.0)
    assert not events(w, "ship.aground")


def test_given_her_with_no_sail_set_to_be_taken_in_his_way_is_what_it_was():
    """At Plymouth, before a fair wind. Brought up first and weighed with her topsails, as he does
    outward, she came by the Knap an hour later in the tide and struck on it, where the way in as
    it stood berths her (the chart's reader)."""
    w = world_at(
        {"lat_deg": 50.333, "lon_deg": -4.198},
        heading=74.2315,
        speed=0.0,
        wind=254.2315,
        chart="atlantic-east",
        ports=["plymouth"],
        start=datetime(1805, 6, 12, 9, 0),
    )
    _pilot_aboard(w, "plymouth")
    w.submit("let the pilot take her in")
    for _ in range(90):
        w.run(60)
        if events(w, "port.pilot_berth"):
            break
    assert events(w, "port.pilot_berth") and not events(w, "ship.aground")
    assert not any("we bring her up" in t for t in _his_orders(w))


def test_brought_up_close_to_a_lee_shore_he_does_not_weigh_her():
    """The same with the wind at W: she drove up under St Anthony's, and lies a hundred metres from
    the rocks under her lee, with no room to pay off. He lies there, and says so."""
    w = _adrift_on_the_flood(270.0)
    _till_he_has_looked(w)
    w.run(1200)
    assert w.at_anchor and not events(w, "ship.aground")
    assert "she has no room here to cast and come round for " in _he_waits(w)[0]


def test_where_there_is_no_water_to_bring_her_up_he_gets_sail_on_her():
    """The let-go refused her for too little water at low tide, he waited for an anchor that was
    not coming, and she drove two miles up the Road with nobody giving an order."""
    w = world_at({"lat_deg": 50.1651, "lon_deg": -5.0342}, heading=180.0, wind=180.0, start=FLOOD)
    _pilot_aboard(w)
    w.submit("let the pilot take her out")
    w.run(120)
    assert _his_orders(w) == ["The pilot: she has no way on her; get the topsails on her, sir."]
    w.run(300)
    assert any(s.is_set for s in w.ship.sails.values())
    # and in water she can lie in he brings her up there, the wind foul for the channel
    w.run(3600)
    assert w.at_anchor and not events(w, "ship.aground")


def test_an_anchor_refused_her_is_not_waited_for():
    """Ordered an anchor where the cable would not hold her, he waited for it, and she drove two
    miles up the Road with nobody's orders."""
    w = _given("falmouth", (50.05, -5.0), wind=270.0, heading=200.0, speed=3.0, sail=False)
    d = w.dealings
    d._wait_from(w.clock.tick)
    w.run(50)
    assert d.conn_wait is not None  # coming to her anchor still, for all he knows
    w.run(15)
    assert d.conn_wait is None
    assert any("we cannot bring her up here" in t for t in _his_orders(w))


def test_the_boat_he_asked_for_at_her_anchor_goes_home_when_he_is_given_her_again():
    """Brought up in Carrick Road he asks for his boat; given her again he has a ship to take out,
    and he does not leave her in the middle of the Road."""
    w = at_anchor_in(CARRICK_ROAD, heading=0.0, wind=0.0, start=EBB)
    w.run(1200)
    _pilot_aboard(w)
    w.run(120)
    assert events(w, "port.pilot_boat") and w.dealings.cutter_errand == "fetch"
    w.submit("let the pilot take her out")
    assert w.dealings.cutter_errand is None and not w.dealings.pilot_boat_asked
    _until_out(w, 3.0)
    left = events(w, "port.pilot_left")
    assert not left or "clear of the outer road" in left[0].text


def _given(port: str, where, wind: float, heading: float, speed: float = 4.0, sail: bool = True):
    """The pilot of any port given her under way, her topsails set; and his orders."""
    at = where if isinstance(where, dict) else {"lat_deg": where[0], "lon_deg": where[1]}
    w = world_at(
        at, heading=heading, speed=speed, wind=wind, chart="atlantic-east", ports=[port], start=EBB
    )
    if sail:
        w.submit("set the topsails")
        w.run(240)
    _pilot_aboard(w, port)
    w.submit("let the pilot take her out")
    return w


def test_a_mark_is_not_left_while_the_way_on_is_foul_and_is_when_it_is_open():
    """Two cables short of his mark east of the Black Rock it was passed, by his reach of it, and
    she was steered for the outer road across the rock. A mark is left for the water between."""
    w = _given("falmouth", (50.1443, -5.0295), wind=270.0, heading=120.0, sail=False)
    assert " for 50 08.54 N 5 01.50 W" in _his_orders(w)[0] and w.dealings.conn_shut
    w = _given("falmouth", (50.14366, -5.0286), wind=270.0, heading=120.0, sail=False)
    assert bearing_and_distance(w.position, Position(50.14233, -5.0250))[1] < 2 * units.CABLE
    assert " for 50 08.54 N 5 01.50 W" in _his_orders(w)[0]  # within his reach of a mark, and shut
    w = _given("falmouth", (50.1423, -5.0250), wind=270.0, heading=200.0, sail=False)
    assert "50 08.54 N" not in _his_orders(w)[0] and not w.dealings.conn_shut
    # and nearer the next than it is, by an open way, one she could fetch is left all the same
    w = _given("portsmouth", (50.7124, -1.0459), wind=0.0, heading=200.0, sail=False)
    assert " for 50 40 N 0 58 W" in _his_orders(w)[0]


def test_leaving_a_mark_behind_her_he_joins_his_own_line_where_the_straight_way_is_foul(
    monkeypatch,
):
    """The next mark is steered for along the line from the one behind, and not across what lies
    between it and her."""
    w = _given("falmouth", (50.1400, -5.0195), wind=270.0, heading=160.0, sail=False)
    d = w.dealings
    mark = d.conn_track[0][1]
    monkeypatch.setattr(d, "_way_open", lambda a, b: False)
    monkeypatch.setattr(d, "_inside_her", lambda pos, here: here is mark)
    for clear, line in ((False, mark), (True, w.position)):
        monkeypatch.setattr(d, "_line_clear", lambda a, b, clear=clear: clear)
        d.conn_i, d.conn_looked, d.conn_leg_from = 0, None, None
        d._marks_behind(w.position, w.clock.tick)
        assert d.conn_i == 1 and d.conn_leg_from == line


def test_his_marks_are_left_one_at_a_time():
    """A cable out of Civita Vecchia he left the mark in the harbour and the one at its mouth in
    one breath, and steered for the offing across the mole."""
    port = load_port(port_files()["civita-vecchia"], load_chart("atlantic-east"))
    at = destination(port.anchorage.position, 218.0, 115.0)
    w = world_at(
        {"lat_deg": at.lat_deg, "lon_deg": at.lon_deg},
        heading=170.0,
        speed=2.6,
        wind=90.0,
        chart="atlantic-east",
        ports=["civita-vecchia"],
        ship="data/ships/topsail-schooner.yaml",
    )
    w.submit("set the topsail")
    _pilot_aboard(w, "civita-vecchia")
    w.submit("let the pilot take her out")
    assert " for 42 05.38 N 11 47.00 E" in _his_orders(w)[0]


def test_a_mark_she_cannot_fetch_is_left_when_the_next_is_open_to_her():
    """Three quarters of a mile to leeward of St Helens road, the sea open before her, she was
    brought up three hours for the ebb to slacken and let her beat back to it. With the wind
    northerly she fetches the road, and he goes by it."""
    there = (50.7147, -1.0534)
    w = _given("portsmouth", there, wind=235.0, heading=150.0, sail=False)
    assert " for 50 40 N 0 58 W" in _his_orders(w)[0]
    w = _given("portsmouth", there, wind=0.0, heading=200.0, sail=False)
    assert " for St Helens road" in _his_orders(w)[0]


def test_his_marks_are_kept_where_the_land_lies_between_her_and_the_last():
    """Porto de Cabras: the last mark is off Tenerife, and the first two lie farther from it than
    the road does, round the north of Fuerteventura. He steered her west, across the island."""
    w = _given("cabras", (28.4925, -13.8480), wind=180.0, heading=90.0, sail=False)
    assert " for 28 29.7 N 13 49.2 W" in _his_orders(w)[0]


def test_a_mark_whose_way_on_is_foul_for_her_is_left_for_one_open_to_her():
    """Hyères: his second mark stands on a ridge of three metres, and from the road the Great Pass,
    "twenty fathoms and more" by his own words, lies open before a frigate to his third."""
    w = _given("hyeres", (43.0950, 6.2150), wind=6.0, heading=180.0, sail=False)
    assert " for 43 00.00 N 6 18.60 E" in _his_orders(w)[0]


def test_she_is_not_put_about_for_a_mark_behind_her():
    """Palamós: standing out a cable and a half clear of its rock she was put about to go back to
    the road, hung in stays, and drove on the rock."""
    w = _given("palamos", (41.8397, 3.1225), wind=290.0, heading=223.0, sail=False)
    assert " for the offing" in _his_orders(w)[0]


def test_he_does_not_go_back_to_the_road_she_has_weighed_from():
    """Marseilles: three cables to leeward of the road, the wind fair for the sea, she was put
    about to beat back to it, and brought up for the wind to serve."""
    w = _given("marseille", (43.3017, 5.3437), wind=45.0, heading=200.0, sail=False)
    assert " for 43 16 N 5 18 E" in _his_orders(w)[0]


def test_he_brings_her_up_only_where_she_has_room_to_swing():
    """Off Tangier he brought her up with the shoal under her quarter, and she swung on to it."""
    w = _given("tangier", (35.7885, -5.7952), wind=91.0, heading=25.0, sail=False)
    assert not w.dealings._room_to_swing(w.position)
    assert "no room here to bring her up" in events(w, "port.pilot_waits")[0].text
    assert w.dealings._room_to_swing(Position(50.1714, -5.0348))
    # off Belém, her head across the Tagus, she ran on to the south bank while she came to
    w = _given("lisbon", (38.6822, -9.2080), wind=91.0, heading=175.0, sail=False)
    assert w.dealings._room_to_swing(w.position)
    assert "and I take her on" in events(w, "port.pilot_waits")[0].text
    assert " for 38 40.54 N 9 17.30 W" in _his_orders(w)[0]


def test_he_lies_for_the_tide_where_his_channel_wants_it():
    """Setúbal's bar holds a fathom and a quarter: he took the frigate down to it at half tide and
    put her ashore. He lies for the water, and goes round what no tide covers (the isles before
    Marseilles)."""
    w = _given("setubal", (38.5043, -8.9165), wind=336.0, heading=225.0, sail=False)
    assert "there is not water for her yet to 38 27.97 N 8 57.94 W; " in _his_orders(w)[0]
    assert "wait for water, about " in events(w, "port.pilot_waits")[0].text
    d, bar = w.dealings, (Position(38.47417, -8.94333), Position(38.46617, -8.96567))
    assert d._wants_the_tide(*bar, datetime(1805, 6, 14, 10, 0))
    assert not d._wants_the_tide(*bar, datetime(1805, 6, 14, 15, 0))
    w = _given("marseille", (43.3017, 5.3437), wind=45.0, heading=200.0, sail=False)
    here, isles = w.position, Position(43.26667, 5.3)
    assert not w.dealings._wants_the_tide(here, isles, datetime(1805, 6, 14, 10, 0))


def test_in_the_winds_eye_she_is_given_no_course():
    """A course given her there asks for a wear, which waited behind the boxing off and took her
    round again when she had fallen off: into St Anthony's shore, and the reef off Ricasoli."""
    w = world_at({"lat_deg": 50.05, "lon_deg": -5.0}, heading=200.0, speed=3.0, wind=270.0)
    w.submit("set the topsails")
    w.run(420)
    _pilot_aboard(w)
    w.ship.dyn.heading, w.ship.dyn.u = math.radians(285.0), -0.1
    w.submit("let the pilot take her out")
    for _ in range(150):
        w.ship.dyn.heading, w.ship.dyn.u = math.radians(285.0), -0.1
        w.run(1)
    assert any("box her off" in t for t in _his_orders(w))
    assert not any("; steer " in t for t in _his_orders(w))


def test_where_his_track_to_sea_begins_across_the_land_he_goes_by_the_marks_he_comes_in_by():
    """From Ferrol road to the first mark of his track to sea the straight line crosses the land,
    and from Setúbal's; the marks inside it are his inward track's."""
    for port, first in (("ferrol", "43 27.92 N 8 15.78 W"), ("setubal", "38 28.45 N 8 56.60 W")):
        w = world_at({"lat_deg": 43.40, "lon_deg": -8.60}, chart="atlantic-east", ports=[port])
        assert w.dealings._outward_marks(w.dealings.ports[port])[0][0] == first


def test_a_leg_she_sags_off_is_foul_where_the_way_on_from_there_is():
    """Brest with the wind a little west of north: she cannot fetch the mark that opens the
    Goulet, and he stood past it and ashore on the north side. He waits for the wind."""
    w = _given("brest", (48.3352, -4.4900), wind=355.0, heading=285.0, sail=False)
    assert "she will not lie up for 48 21 N 4 31.5 W" in _his_orders(w)[0]


def _riding(port: str, wind: float, hour: int, berth: Position | None = None):
    """The frigate at single anchor in the port's anchorage, as a player lies there, or at `berth`,
    the wind and the hour of 12 June named; the pilot aboard and given her."""
    chart = load_chart("atlantic-east")
    berth = berth or load_port(port_files()[port], chart).anchorage.position
    w = world_at(
        {"lat_deg": berth.lat_deg, "lon_deg": berth.lon_deg},
        heading=wind,
        wind=wind,
        chart="atlantic-east",
        ports=[port],
        start=datetime(1805, 6, 12, hour, 0),
    )
    w.run(60)
    w.submit("let go the best bower")
    w.run(300)
    _pilot_aboard(w, port)
    w.submit("let the pilot take her out")
    _till_he_has_looked(w)
    return w


@pytest.mark.parametrize(
    ("wind", "hour", "tack"),
    [
        (60.0, 9, "larboard"),
        (30.0, 6, "larboard"),
        (270.0, 3, "starboard"),
        (270.0, 6, "starboard"),
    ],
)
def test_he_casts_her_on_the_tack_of_his_course_or_as_the_stream_has_her_lying(wind, hour, tack):
    """Nine in the morning at Falmouth, the wind north-easterly: for a shoal four cables off by the
    wind, which she never stands to, she was cast away from her course and worn for it, aback, on to
    the mud. At six with the wind at W the ebb will have her lying with it on the larboard bow, and
    she may pay off so whatever is ordered: there is room for her either way, and he names the
    tack of his course."""
    w = _riding("falmouth", wind, hour)
    assert "we weigh and take her out" in _his_orders(w)[0]
    under_way = [i for i in w.ship.extra["evolutions"].instances if i.evo.id == "get_under_way"]
    assert under_way[0].params["tack"] == tack


CANTED = "the ebb will have her lying with the wind on the larboard bow, and she has no "


@pytest.mark.parametrize(
    ("port", "berth", "wind", "hour", "why"),
    [
        ("falmouth", BY_THE_BANK, 0.0, 12, "she has no room here to cast and come round for "),
        ("falmouth", None, 255.0, 9, CANTED),
        ("falmouth", None, 240.0, 9, CANTED),
        ("falmouth", None, 240.0, 3, "she will not lie up for 50 08.54 N 5 01.50 W with "),
        ("calais", None, 0.0, 9, "she has no room here to cast and come round for "),
    ],
)
def test_where_she_has_not_the_room_he_leaves_her_at_her_anchor_and_says_why(
    port, berth, wind, hour, why
):
    """At low water there is a fathom and a half a cable to the eastward of the old mark; canted
    the wrong way by the ebb she pays off so whatever is ordered (twenty minutes before the slack
    too), and has four cables to run before she is round; seven points from the wind she sags
    eleven degrees to leeward of the channel, on to the Lugo rock; and at Calais there is water for
    her where he reckons she will fall, and none half a cable inside it. In each she was lost."""
    w = _riding(port, wind, hour, berth)
    said = _he_waits(w)
    assert len(said) == 1 and said[0].startswith("The pilot: " + why)
    assert "; we lie here and wait for " in said[0]
    # and asked for the tide he does not say that it serves, though at nine the ebb is making
    assert "and serves" not in w.dealings.pilot_words()
    w.run(600)
    assert w.at_anchor and not _his_orders(w)


def test_at_six_with_the_wind_at_west_she_goes_out():
    """The reader's game: weighed, worn twelve points round toward the mud with no room for it."""
    w = _riding("falmouth", 270.0, 6)
    _until_out(w, 2.0)
    assert not events(w, "ship.aground")


def _work(w, evolution: str) -> list:
    return [i for i in w.ship.extra["evolutions"].instances if i.evo.id == evolution]


@pytest.mark.parametrize(
    ("moment", "told"),
    [
        ("heaving short", ": getting under way. She rides to her anchor still."),
        ("casting", "The anchor is aweigh, and she is casting on the larboard tack. She "),
        ("his wear waiting", " is belayed: wearing ship. The anchor is aweigh, and the hands are "),
        ("being worn", "The hands are still wearing ship. She goes ahead at "),
    ],
)
def test_the_captain_takes_her_back_and_brings_her_up_at_any_moment(moment, told):
    """Player B took her back ten minutes before she struck, ten ways, and none saved her: the wear
    the pilot had queued began seven minutes after, the anchor waited behind it, and nobody said
    either thing. What he had ordered ends with his conn, and his captain's anchor does not wait."""
    w = _riding("falmouth", 0.0, 9)
    if moment != "heaving short":
        while w.at_anchor:
            w.run(1)
    if moment in ("his wear waiting", "being worn"):
        w.run(120)
        w.dealings._submit("wear ship", said="The pilot: wear ship")
        assert _work(w, "wear")[0].waiting
    while moment == "being worn" and _work(w, "wear")[0].waiting:
        w.run(1)
    w.run(60)
    said = w.submit("I have the conn").text
    assert said.startswith("I have the conn; Mr ") and told in said
    assert not [i for i in _work(w, "wear") if i.waiting]
    if not w.at_anchor:
        assert w.submit("come to an anchor").kind != "order.rejected"
    w.run(30 * 60)
    assert w.at_anchor and not events(w, "ship.aground") and not _work(w, "wear")


def test_her_captain_weighs_her_himself_and_has_her():
    """He weighed while the pilot lay for the wind, and the pilot conned her with no sail set."""
    w = _riding("falmouth", 180.0, 9)
    assert w.dealings.conn and not _his_orders(w)
    w.submit("weigh anchor")
    w.run(61)
    assert not w.dealings.conn
    assert "you have her, sir" in events(w, "port.pilot_conn")[-1].text


def test_he_says_again_what_he_waits_for_when_it_is_another_thing():
    """The stream turns, and it is the water or the wind he waits for: his captain is told."""
    w = _riding("falmouth", 255.0, 9)
    d, pos = w.dealings, w.position
    said = lambda: _he_waits(w)  # noqa: E731
    assert len(said()) == 1 and "wait for the stream to slacken" in said()[0]
    port = d.ports["falmouth"]
    d._say_what_he_waits_for(port, pos, EBB)
    w.run(1)
    assert len(said()) == 1
    w.wind.direction_from = math.radians(180.0)
    d._say_what_he_waits_for(port, pos, EBB)
    w.run(1)
    assert len(said()) == 1  # the hour and the wind by turns he says once in an hour
    d.conn_wait["said_tick"] -= 3600
    d._say_what_he_waits_for(port, pos, EBB)
    w.run(1)
    assert len(said()) == 2 and "she will not lie up for" in said()[1]


def test_he_brings_her_up_clear_of_a_rock_she_would_swing_to():
    """A cable from the Black Rock in five fathoms he brought her up for the wind to serve, and she
    swung on to it: he looked at the water round her and not at the rock."""
    w = _given("falmouth", (50.1456, -5.0291), wind=276.0, heading=276.0, sail=False)
    rock = w.chart.feature("black-rock-falmouth").position
    for cables, room in ((1.5, False), (2.0, True)):
        berth = destination(rock, 90.0, cables * units.CABLE)
        about = [destination(berth, 45.0 * k, 0.5 * units.CABLE) for k in range(8)]
        assert all(w.chart.depth_at(p) > 9.0 for p in about)
        assert w.dealings._room_to_swing(berth) is room


def test_he_looks_at_the_course_she_will_lie():
    """To windward for the outer road he stood her into the Black Rock, as near as she would lie."""
    w = _given("falmouth", (50.1398, -5.0269), wind=225.0, heading=300.0, sail=False)
    course = w.dealings._on_the_clear_tack(w.position, math.radians(300.0))
    assert 135.0 < math.degrees(course) < 160.0  # the other tack, south-eastward


def test_with_a_fair_wind_he_weighs_against_a_knot_of_stream():
    """Almería has a foot of tide and a set along the bay that does not turn: at anchor there with
    a fair wind she lay all day, "wait for the wind to serve"."""
    w = world_at(
        {"lat_deg": 36.8170, "lon_deg": -2.4640},
        heading=26.0,
        wind=26.0,
        chart="atlantic-east",
        ports=["almeria"],
    )
    w.run(60)
    w.submit("let go the best bower")
    w.run(300)
    _pilot_aboard(w, "almeria")
    w.submit("let the pilot take her out")
    _till_he_has_looked(w)
    assert any("we weigh and take her out" in t for t in _his_orders(w))
    assert not _he_waits(w)


def test_her_yards_are_trimmed_as_the_wind_draws_and_not_for_one_great_turn_alone():
    """Off Porquerolles he brought her from S to E by half points in a northerly wind, no one of
    them two points, and her yards stood square till she lost her way."""
    w = _given("falmouth", (50.05, -5.0), wind=0.0, heading=180.0, speed=5.0)
    port, d = w.dealings.ports["falmouth"], w.dealings
    d.conn = False  # his courses given here
    for k in range(1, 9):
        before = len(w.log)
        d._conn_order(port, math.radians(180.0 - 11.25 * k), "the pass", w.clock.tick)
        assert not any(" 2 points" in e.text for e in list(w.log)[before:])
        w.run(120)
        d._sees_to_her_trim(w.clock.tick)
    trims = [e for e in w.log if e.actor == PILOT_ACTOR and e.text.endswith("trim to it.")]
    # at every two points drawn since the last, and not at each of the eight courses
    assert 2 <= len(trims) <= 5
    w.run(300)
    assert units.ms_to_knots(w.ship.dyn.u) > 3.0


def test_no_course_is_given_her_over_a_wear_that_waits_its_turn(monkeypatch):
    """Off Valletta a second wear waited behind the first, began when she had come round, and took
    her round again on to the reef."""
    w = _given("falmouth", (50.05, -5.0), wind=270.0, heading=200.0, speed=3.0)
    w.run(300)
    d, port = w.dealings, w.dealings.ports["falmouth"]
    w.ship.dyn.u, d.conn_no_way = -0.1, w.clock.tick - 30
    given: list = []
    monkeypatch.setattr(w, "submit", lambda *a, **k: given.append(a))
    waits = SimpleNamespace(evo=SimpleNamespace(id="wear"), script=None, waiting=True)
    monkeypatch.setitem(w.ship.extra, "evolutions", SimpleNamespace(instances=[waits]))
    assert d._gathers_way(port, w.clock.tick) and not given


def test_going_astern_he_has_her_boxed_off_and_gives_no_order_over_it():
    """Caught aback off St Anthony's Head she lay forty minutes going astern at under half a knot,
    less than the helm's own care of her begins at, and drove ashore."""
    w = _given("falmouth", (50.05, -5.0), wind=270.0, heading=200.0, speed=3.0)
    his: list = []
    for _ in range(PILOT_BOX_OFF_S + 180):  # he looks once a minute
        w.ship.dyn.u = -0.1  # held there: what she does of herself is the engine's
        w.run(1)
        his = [e for e in events(w, "order.accepted") if e.actor == PILOT_ACTOR]
        if "box her off" in his[-1].text:
            break
    assert "box her off" in his[-1].text
    begun = his[-1].tick
    w.run(2)
    while any(i.evo.id == "box_off" for i in w.ship.extra["evolutions"].instances):
        assert w.clock.tick - begun < 600
        w.run(1)
    assert w.clock.tick - begun > 30
    later = [e for e in events(w, "order.accepted") if e.actor == PILOT_ACTOR and e.tick > begun]
    assert all(e.tick >= w.clock.tick - 1 for e in later)


def test_her_spanker_is_brailed_up_and_left_in():
    """The boxing off hauls it out, and it brings her head up to the wind before she has way: in
    Plymouth Sound she was boxed off seven times, and went ashore on the Knap. Hauled out again
    when she steered, it did the same off St Anthony's Head."""
    at = {"lat_deg": 50.05, "lon_deg": -5.0}
    w = world_at(
        at, heading=190.0, speed=3.0, wind=270.0, chart="atlantic-east", ports=["falmouth"]
    )
    for sail in ("topsails", "jib", "spanker"):
        w.submit(f"set the {sail}")
    w.run(420)
    _pilot_aboard(w)
    w.submit("let the pilot take her out")
    for _ in range(150):  # he sees to her canvas at his second look
        w.ship.dyn.u = -0.1
        w.run(1)
    assert any("brail up the spanker till she is clear" in t for t in _his_orders(w))
    w.run(1200)
    assert units.ms_to_knots(w.ship.dyn.u) > 2.0
    assert not w.ship.sails["mizzen.spanker"].is_set


@pytest.mark.parametrize(
    ("ship", "words"),
    [
        ("topsail-schooner", ["take in the mainsail"]),  # thirty times boxed off, and ashore
        ("xebec", ["take in the mizen"]),
        ("seventy-four", ["take in the mizzen course"]),
        ("cutter", []),  # her mainsail is most of her canvas
    ],
)
def test_any_after_sail_is_taken_in_as_a_spanker_is(ship, words):
    """The topsail schooner weighed in the Basque Roads on the flood, the wind NE by E, lay in the
    wind's eye with her mainsail standing for an hour and a half, and drove on to the mud."""
    at = {"lat_deg": 50.05, "lon_deg": -5.0}
    w = world_at(
        at,
        ship=f"data/ships/{ship}.yaml",
        heading=190.0,
        speed=3.0,
        wind=270.0,
        chart="atlantic-east",
        ports=["falmouth"],
    )
    w.submit("set plain sail")
    w.run(900)
    _pilot_aboard(w)
    w.submit("let the pilot take her out")
    for _ in range(150):
        w.ship.dyn.u = -0.1
        w.run(1)
    said = [t for t in _his_orders(w) if "till she is clear" in t]
    assert said == [f"The pilot: {each} till she is clear." for each in words]


def test_her_yards_are_left_braced_up_till_she_has_way_to_turn_to_a_freer_course(monkeypatch):
    """Boxed off in Tabarka road with the wind abeam, she was trimmed at once for a course eleven
    points from it: her sails shook, she came up into the wind, and went astern on to the sand."""
    w = world_at(
        {"lat_deg": 50.05, "lon_deg": -5.0},
        heading=90.0,
        speed=0.0,
        wind=180.0,
        chart="atlantic-east",
        ports=["falmouth"],
    )
    w.submit("set the topsails")
    w.run(300)
    his, now = w.dealings, w.clock.tick
    w.ship.dyn.heading, w.ship.dyn.u = math.radians(90.0), 0.05
    ordered: list[str] = []
    submit = his._submit
    monkeypatch.setattr(
        his, "_submit", lambda order, **kw: ordered.append(order) or submit(order, **kw)
    )
    his.conn_inward = False
    his.conn_no_way, his.conn_trim_off, his.conn_trim_tick = now, math.pi, -(10**9)
    his._conn_order(his.ports["falmouth"], math.radians(45.0), "his mark", now)
    assert ordered == ["steer NE"]
    his.conn_no_way, his.conn_trim_off = None, math.pi  # and with way on her she is trimmed
    his._conn_order(his.ports["falmouth"], math.radians(45.0), "his mark", now)
    assert ordered == ["steer NE", "steer NE", "trim sails"]


@pytest.mark.parametrize(
    ("east_m", "gives"),
    [
        (550.0, ["steer W", "trim for close hauled"]),
        (-420.0, ["steer SW"]),  # the shoal to the westward; freer, and her yards left braced up
    ],
)
def test_with_no_way_on_her_she_is_trimmed_close_hauled_and_steered_clear_of_a_shoal(
    monkeypatch, east_m, gives
):
    """Off Bona, the wind north, boxed off half a mile from the beach: steered for it with the wind
    abeam and trimmed as she lay, she made a knot and a half, never the two he wants to steer by,
    and he gave no other order till she was on it."""
    at = _from_the_anchorage("bona", east_m, -350.0)
    w = world_at(
        {"lat_deg": at.lat_deg, "lon_deg": at.lon_deg},
        heading=250.0,
        wind=0.0,
        chart="atlantic-east",
        ports=["bona"],
    )
    w.submit("set the topsails")
    w.submit("set the jib")
    w.run(420)
    his, port = w.dealings, w.dealings.ports["bona"]
    his.conn_inward, his.conn_track, his.conn_i = False, his._outward_marks(port), 1
    his.conn_no_way, his.conn_trim_off = w.clock.tick, math.pi
    w.ship.dyn.heading, w.ship.dyn.u = math.radians(250.0), 0.2
    monkeypatch.setattr(type(w), "position", property(lambda self: at))
    ordered: list[str] = []
    accepted = SimpleNamespace(kind="order.accepted", data={})
    monkeypatch.setattr(his, "_submit", lambda order, **kw: ordered.append(order) or accepted)
    assert his._gathers_way(port, w.clock.tick)
    assert ordered == gives


def test_not_lying_his_leg_he_holds_the_board_he_judged():
    """Bona, the wind at N and his first mark NE by N: judged good on the larboard tack with water
    all along it, and he had her put about at twelve minutes for the line she had sagged from, and
    at every twelve after; at five hours she was five cables from her anchor."""
    w = _riding("bona", 0.0, 9)
    berth = w.position
    w.run(3000)
    assert not events(w, "ship.tacked") and not events(w, "ship.aground")
    assert bearing_and_distance(berth, w.position)[1] > units.NAUTICAL_MILE


def test_he_reckons_by_the_stream_and_the_wind_which_way_she_may_be_cast():
    """Catania, the wind SSE: 21 degrees on her larboard bow as she lay to a long cable, and 45 at
    a short stay, she was cast so against his word, with no hands to put her about, on to the
    town's rocks. By the wind there is not room all round for that, and he waits."""
    from freesail.world.sights import greenwich_time

    w = world_at(
        {"lat_deg": 37.495, "lon_deg": 15.105},
        heading=150.0,
        wind=150.0,
        chart="atlantic-east",
        ports=["catania"],
    )
    his, when = w.dealings, greenwich_time(w)
    his.conn_inward, his.conn_i = False, 0
    his.conn_track = his._outward_marks(his.ports["catania"])
    assert his._may_cast_on(w.position, when) == ("larboard",)
    assert his._tack_to_weigh(w.position, when, canted=False) == "starboard"
    assert his._tack_to_weigh(w.position, when) is None
    assert not his._room_all_round(w.position, "larboard", when)
    offing = destination(w.position, 110.0, 2.0 * units.NAUTICAL_MILE)
    assert his._room_all_round(offing, "larboard", when)
    w.wind.speed = units.knots_to_ms(25.0)  # the wind counts for more, and she casts as ordered
    assert his._may_cast_on(w.position, when) == ()
    # the stream from abaft, in a lee tide, asks more of her; and up in the eye, either way
    w.wind.speed = units.knots_to_ms(9.0)
    for wind, may in ((270.0, ()), (115.0, ("larboard", "starboard"))):
        w.wind.direction_from = math.radians(wind)
        assert his._may_cast_on(w.position, when) == may


def test_come_to_his_course_she_is_trimmed_to_it_again(monkeypatch):
    """His word to trim is carried out for the wind she has as she begins to turn. Out of the
    Grand Harbour, the wind WNW, she was braced for it on her quarter, and stood twenty minutes
    with it on her bow, aback, on to the Ricasoli side."""
    w = _given("falmouth", (50.05, -5.0), wind=300.0, heading=62.0)
    his, now = w.dealings, w.clock.tick
    his.conn_no_way, his.conn_trim_first, his.conn_trim_off = None, None, math.radians(-90.0)
    his.conn_trim_tick = -(10**9)
    w.ship.dyn.heading, w.ship.dyn.u = math.radians(62.0), 1.5
    his._conn_order(his.ports["falmouth"], math.radians(22.5), "his mark", now)
    assert math.degrees(his.conn_trim_off) == pytest.approx(122.0, abs=12.0)  # as she lay then
    ordered: list[str] = []
    monkeypatch.setattr(his, "_submit", lambda order, **kw: ordered.append(order))
    for head, more in ((55.0, 0), (24.0, 1), (24.0, 1)):  # turning yet; come to it; and once
        w.ship.dyn.heading = math.radians(head)
        his._sees_to_her_trim(now + 180)
        assert ordered == ["trim sails"] * more


def test_he_gives_her_up_with_open_water_before_her():
    """Off Vigo, out by his last mark, she was given up standing WSW for the islands, the shore
    five cables ahead, and was on it in five minutes. He takes her on till the way is open."""
    at = _from_the_anchorage("vigo", -12275.0, -4960.0)
    w = world_at(
        {"lat_deg": at.lat_deg, "lon_deg": at.lon_deg},
        heading=247.0,
        speed=4.0,
        wind=330.0,
        chart="atlantic-east",
        ports=["vigo"],
    )
    his = w.dealings
    his.conn_track, his.conn_i = his._outward_marks(his.ports["vigo"]), 0
    assert his._clears_the_land(w.position)
    words, mark = his.conn_track[-1]
    course, run = bearing_and_distance(w.position, mark)
    assert words == "the open sea" and run == pytest.approx(units.NAUTICAL_MILE, abs=2.0)
    assert 150.0 < course < 215.0  # down the ria's mouth, the islands to the westward
    assert not his._clears_the_land(w.position)  # one such mark, and no more
    his.conn_track = his._outward_marks(his.ports["vigo"])
    w.ship.dyn.heading = math.radians(course)
    assert not his._clears_the_land(w.position) and his.conn_track[-1][0] == "the offing"


def test_where_his_way_ends_in_a_road_he_brings_her_up_there():
    """The road of Verdon, before Royan, has the land beyond it and no open way on. Given up there
    under sail, she was on the shore in seven minutes."""
    w = world_at(
        {"lat_deg": 45.562, "lon_deg": -1.0475},
        heading=180.0,
        speed=4.0,
        wind=0.0,
        chart="atlantic-east",
        ports=["royan"],
    )
    w.submit("set the topsails")
    _pilot_aboard(w, "royan")
    w.submit("let the pilot take her out")
    for _ in range(40):
        w.run(60)
        if not w.dealings.conn:
            break
    assert w.at_anchor and not events(w, "ship.aground")
    assert "this is the road of Verdon, and my way ends in it; bring her up, sir." in " ".join(
        _his_orders(w)
    )
    gives_up = events(w, "port.pilot_conn")[-1].text
    assert gives_up.endswith("she is out in the road of Verdon, and yours at her anchor, sir.")


def test_under_her_topsails_alone_he_has_the_jib_set_to_give_her_way():
    """With no jib nothing holds her head off: boxed off, she came up and fell aback again each
    four minutes for as long as she was watched."""
    w = _given("falmouth", (50.05, -5.0), wind=270.0, heading=235.0, speed=0.0)
    w.run(1200)
    assert any("set the jib" in t for t in _his_orders(w))
    assert units.ms_to_knots(w.ship.dyn.u) > 1.0


def test_where_his_marks_end_at_the_road_he_takes_her_on_to_the_offing():
    """Thirty-four ports have no mark beyond their road. At Angra, three cables outside it, she was
    put about to go back to it, told "this is the berth, let go when you please", and left on a
    course for the shore."""
    w = _given("angra", (38.6370, -27.2160), wind=240.0, heading=150.0)
    assert " for the offing" in _his_orders(w)[0]
    w.submit("set plain sail")
    for _ in range(120):
        w.run(60)
        if events(w, "port.pilot_left"):
            break
    assert "clear of Angra Road" in events(w, "port.pilot_left")[0].text
    assert not events(w, "port.pilot_berth") and not events(w, "ship.aground")


def test_the_offing_lies_by_an_open_way_where_his_course_out_runs_on_the_land():
    """Corunna's course out meets San Antón from the road. He had no offing, weighed her and gave
    her up within a cable of her berth, and she stood on to the Pedrido. He takes the open way
    nearest it; and by the wind, where she cannot lie it, he does not weigh."""
    w = _riding("corunna", 90.0, 9)
    words, offing = w.dealings.conn_track[-1]
    road = w.dealings.ports["corunna"].outer_road.position
    assert words == "the offing" and w.dealings._way_open(road, offing)
    assert "she will not lie up for the offing " in _he_waits(w)[0]


def test_the_ground_between_two_sides_of_her_cast_is_looked_at():
    """At Calais the shoal lay between the line she falls to leeward on and the line she draws
    ahead on, and she did both at once."""
    w = _riding("calais", 30.0, 9)
    assert "she has no room here to cast and come round for " in _he_waits(w)[0]


def _from_the_anchorage(port: str, east_m: float, north_m: float) -> Position:
    berth = load_port(port_files()[port], load_chart("atlantic-east")).anchorage.position
    bearing = math.degrees(math.atan2(east_m, north_m)) % 360.0
    return destination(berth, bearing, math.hypot(east_m, north_m))


def test_the_way_open_to_his_mark_she_is_not_cast_away_from_it():
    """At Gaeta from where the cast to larboard leaves her the mark is open, and the line from her
    berth to it is not: a spit lies across. Cast away from his course she was worn for it in the
    bight behind the spit."""
    w = _riding("gaeta", 30.0, 9)
    under_way = [i for i in w.ship.extra["evolutions"].instances if i.evo.id == "get_under_way"]
    assert "we weigh and take her out" in _his_orders(w)[0]
    assert under_way[0].params["tack"] == "larboard"


def test_he_keeps_her_off_a_shoal_by_the_nearest_course_that_is_clear():
    """In the bight at Gaeta he steered her two points off, towards the deeper water, which lay on
    the far side of the spit, and put her on it."""
    w = _riding("gaeta", 30.0, 9)
    bight = _from_the_anchorage("gaeta", -200.0, -660.0)
    line, kept = math.radians(123.75), math.radians(146.25)
    course = math.degrees(w.dealings._clear_of_it(bight, line, kept))
    assert course == pytest.approx(101.25)  # E by S, and the spit to starboard


def test_the_side_he_has_taken_of_a_danger_he_keeps_to():
    """Off the Diamante at Cádiz he put her from NNW thirteen points round to S by W, the nearest to
    his line that minute, and back again six minutes after, and ashore."""
    w = _riding("cadiz", 90.0, 9)
    off_the_rock = _from_the_anchorage("cadiz", -286.0, 366.0)
    line, kept = math.radians(255.0), math.radians(277.5)
    w.dealings.conn_bearing = None
    assert math.degrees(w.dealings._clear_of_it(off_the_rock, line, kept)) < 180.0
    w.dealings.conn_bearing = math.radians(337.5)  # as he has her: the rock to starboard
    course = math.degrees(w.dealings._clear_of_it(off_the_rock, line, kept))
    assert course == pytest.approx(345.0, abs=1.0)
    # and two cables from it, by half a cable where no course on that side passes his whole berth
    passing, line = _from_the_anchorage("cadiz", -349.0, 498.0), math.radians(261.1)
    w.dealings.conn_bearing = math.radians(322.8)
    course = math.degrees(w.dealings._clear_of_it(passing, line, math.radians(238.6)))
    assert 283.0 < course < 352.0


def test_a_danger_beyond_the_end_of_her_cast_reaches_back_over_it_and_the_stream_is_allowed_for():
    """In the stream of the Faro at Messina the cast was to leave her two hundred metres short of
    the middle of the fort on the Braccio, which is a hundred and thirty across its half; and riding
    to four knots she has that way to lose before she falls off. She was set on to it."""
    w = _riding("messina", 270.0, 9)
    a, b = (_from_the_anchorage("messina", *m) for m in ((145.0, 168.0), (708.0, 619.0)))
    assert not w.dealings._ground_clear(a, b, 0.0)
    said = _he_waits(w)
    assert "she has no room here to cast" in said[0] and "for the stream to slacken" in said[0]
    w.run(30 * 60)
    assert w.at_anchor and len(_he_waits(w)) == 1  # said once, and not at every look


@pytest.mark.parametrize(("judged", "trims"), [(None, True), ("wear", False), ("tack", False)])
def test_worn_for_his_course_she_is_not_trimmed_for_the_tack_she_leaves(judged, trims, monkeypatch):
    """`trim sails` ordered with the wear waited behind it and braced her for the old tack: out of
    Gaeta it laid her aback."""
    w = _given("falmouth", (50.05, -5.0), wind=30.0, heading=300.0, speed=4.0)
    d, given = w.dealings, []

    def submit(order: str, said: str, routine: bool = False):
        given.append(order)
        return SimpleNamespace(kind="helm.order", data={"judged": judged} if judged else {})

    monkeypatch.setattr(d, "_submit", submit)
    d.conn_trim_tick = w.clock.tick - 3600
    d._conn_order(d.ports["falmouth"], math.radians(158.0), "the offing", w.clock.tick)
    assert given == ["steer SSE"] + (["trim sails"] if trims else [])


def test_from_the_eastward_he_goes_straight_for_the_eastern_channel():
    """To Falmouth from the eastward, the wind at S: taken to the outer road first she left the
    eastern channel's mark astern, past the Black Rock, and was steered for Carrick Road across it
    (eight games of the officer's reader's)."""
    w = world_at(
        {"lat_deg": 50.1334, "lon_deg": -5.0038},
        heading=270.0,
        speed=4.0,
        wind=180.0,
        start=datetime(1805, 6, 12, 14, 20),
    )
    _pilot_aboard(w)
    w.submit("set plain sail")
    assert w.submit("let the pilot take her in").kind == "port.conn"
    nearest = math.inf
    while not events(w, "port.pilot_berth"):
        w.run(60)
        nearest = min(nearest, _off_the_rock(w))
        assert not events(w, "ship.aground") and w.clock.tick < 3 * 3600
    assert nearest > 2.0 * units.CABLE


def test_carrick_roads_mark_lies_in_the_channel_and_not_on_the_bank():
    """Seven to seventeen fathoms, "between St Mawes and Falmouth banks" (Imray 1874, p. 90): the
    mark stood on the slope of St Mawes bank, 3.5 m of water a hundred metres to the eastward, and
    a frigate the pilot had brought to it was on the bank before her hands were at the anchor."""
    w = world_at(CARRICK_ROAD)
    mark = w.dealings.ports["falmouth"].anchorage.position
    depth = w.chart.depth_at
    assert units.fathoms_to_m(7.0) < depth(mark) < units.fathoms_to_m(17.0)
    around = [destination(mark, 22.5 * k, 100.0) for k in range(16)]
    assert min(depth(p) for p in around) > units.fathoms_to_m(7.0)


# the officer's reader's games on Falmouth's way in by the eastern channel (`reader/falmouth-71/`):
# from four miles to the eastward under the pilot, on the Black Rock in all eight
FROM_THE_EASTWARD = [
    ("frigate", 135.0, 10),
    ("frigate", 135.0, 11),
    ("frigate", 135.0, 12),
    ("frigate", 157.5, 12),
    ("frigate", 180.0, 12),
    ("frigate", 180.0, 13),
    ("schooner", 135.0, 12),
    ("schooner", 135.0, 13),
]


@pytest.mark.parametrize(("ship", "wind", "hour"), FROM_THE_EASTWARD)
def test_from_the_eastward_she_is_berthed_in_carrick_road(ship, wind, hour):
    w = world_at(
        {"lat_deg": 50.0 + 8.0 / 60.0, "lon_deg": -4.9},
        {"frigate": FRIGATE, "schooner": SCHOONER}[ship],
        heading=270.0,
        speed=3.0,
        wind=wind,
        start=datetime(1805, 6, 12, hour, 30),
        nation="britain",
    )
    _pilot_aboard(w)
    w.submit("set plain sail")
    w.submit("let the pilot take her in")
    nearest = math.inf
    while not events(w, "port.pilot_berth"):
        w.run(20)
        nearest = min(nearest, _off_the_rock(w))
        assert not events(w, "ship.aground") and w.clock.tick < 4 * 3600
    assert nearest > 2.0 * units.CABLE
    w.submit("come to an anchor")
    w.run(1800)
    assert w.at_anchor and events(w, "ship.brought_up") and not events(w, "ship.aground")
    berth = w.dealings.ports["falmouth"].anchorage.position
    assert bearing_and_distance(w.position, berth)[1] < 0.5 * units.NAUTICAL_MILE


def test_a_merchant_brig_from_the_south_is_anchored_by_her_captain_when_the_pilot_has_done():
    """The officer's reader's ninth: her captain's book brought her up in the mouth under the
    pilot's conn, and she was on the rock at 222 minutes."""
    w = world_at(
        {"lat_deg": 49.9, "lon_deg": -(5.0 + 4.0 / 60.0)},
        "data/ships/merchant-brig.yaml",
        heading=10.0,
        speed=3.0,
        wind=225.0,
        start=datetime(1805, 6, 12, 11, 30),
        nation="britain",
        intent="bound for Falmouth",
    )
    w.submit("set plain sail")
    berth = w.dealings.ports["falmouth"].anchorage.position
    while not (
        w.at_anchor and bearing_and_distance(w.position, berth)[1] < 0.8 * units.NAUTICAL_MILE
    ):
        w.run(60)
        assert not events(w, "ship.aground") and w.clock.tick < 6 * 3600
    w.run(1200)
    assert w.at_anchor and not events(w, "ship.aground")


def test_while_the_pilot_has_her_the_captains_book_does_not_anchor_her():
    """A merchant brig's book had her coming to an anchor in the mouth of Falmouth while the pilot
    conned her on: the way came off her, and she dropped on to the Black Rock."""
    w = world_at(
        {"lat_deg": 50.10, "lon_deg": -5.02},
        "data/ships/merchant-brig.yaml",
        heading=340.0,
        wind=225.0,
        speed=4.0,
        nation="britain",
        intent="bound for Falmouth",
    )
    w.run(120)

    def anchors() -> bool:
        lines = w.captain._book_lines("on passage")
        return any('standing order "the anchorage"' in line for line in lines)

    assert anchors()
    w.captain._business["conn_given"] = True
    assert not anchors()
    w.captain._business.pop("conn_given")
    assert anchors()


# Player B's games, line for line (`reader/play/case07.play` and `case07c.play` on
# the reader's branch for player B), the readings left out
IN_AND_ASHORE = """tick 1800
steer north
tick 3000
tick 1200
hail the pilot
tick 900
take the pilot
tick 900
let the pilot take her in
tick 1800
tick 1800
tick 900
come to an anchor
tick 900
go ashore
tick 3600
go to the market
tick 120"""
GIVEN = {
    # weighed under bare poles, adrift on the flood, and given him: the game that was lost. Half an
    # hour of it, as it was played, puts her on the mud of herself at this hour of the tide
    "adrift": "weigh anchor\ntick 900\nset plain sail\nlet the pilot take her out",
    # her topsails set, weighed, and given him with way on her
    "under way": "set the topsails\ntick 300\nweigh anchor\ntick 900\nlet the pilot take her out",
    "at anchor": "let the pilot take her out",
}


@pytest.mark.parametrize("given", sorted(GIVEN))
def test_standard_case_7_whole_by_a_players_orders(given):
    """In under the pilot, anchored, ashore to the market and back aboard, and out under the
    pilot, who is put off when she is clear: the frigate of `lesson-falmouth`."""
    sf = load_scenario(Path("data/scenarios/lesson-falmouth.yaml"))
    w = make_scenario_world(sf)
    begin(w, sf)
    for line in IN_AND_ASHORE.split("\n"):
        if line.startswith("tick "):
            w.run(int(line.split()[1]))
        else:
            w.submit(line)
    assert w.at_anchor and w.dealings.in_port().id == "falmouth"
    assert not w.people.captain.aboard
    for _ in range(8):  # the boat is an hour and a quarter gone and come
        w.submit("come aboard")
        w.run(1800)
        if w.people.captain.aboard:
            break
    assert not events(w, "ship.aground") and w.people.captain.aboard
    # the one who brought her in was paid and gone long since: another is signalled for
    assert w.dealings.pilot is None and len(events(w, "port.pilot_left")) == 1
    assert w.submit("hail the pilot").kind != "order.rejected"
    for _ in range(60):
        w.run(60)
        if w.dealings.pilot is not None:
            break
    w.run(1800)  # and he stays while she lies there
    assert w.dealings.pilot is not None and not w.dealings.pilot_boat_asked
    for line in GIVEN[given].split("\n"):
        if line.startswith("tick "):
            w.run(int(line.split()[1]))
        else:
            assert w.submit(line).kind != "order.rejected", line
    for _ in range(9 * 60):
        w.run(60)
        if len(events(w, "port.pilot_left")) == 2:
            break
    assert "clear of the outer road" in events(w, "port.pilot_left")[1].text
    assert not events(w, "ship.aground")
    assert bearing_and_distance(w.position, Position(50.1338, -5.0333))[1] > units.NAUTICAL_MILE


def test_a_pilot_is_had_at_her_anchor_and_told_to_go():
    """Carried fault 336. By day he comes off from the quay at her signal, and stays; told that he
    is not wanted he has his boat; by night, where he shows no light, none comes."""
    w = at_anchor_in(CARRICK_ROAD, heading=270.0, wind=270.0, start=EBB)
    said = w.submit("hail the pilot").text
    assert (
        "Made the signal for a pilot: the Falmouth cutter comes off with him from the quay" in said
    )
    w.run(2400)
    assert w.dealings.pilot is not None and not w.dealings.pilot_inward
    w.run(3600)
    assert w.dealings.pilot is not None and not events(w, "port.pilot_boat")
    assert "his cutter comes off for him" in w.submit("decline the pilot").text
    w.run(2400)
    assert w.dealings.pilot is None and "at the anchor in" in events(w, "port.pilot_left")[0].text
    w = at_anchor_in(CARRICK_ROAD, heading=270.0, wind=270.0, start=datetime(1805, 6, 14, 1, 0))
    assert "from the quay to one at anchor" in w.submit("hail the pilot").data["reason"]


def test_the_rules_captains_do_not_read_his_mark():
    """He goes out by the mark he comes in by; the captain's track to sea is as it was (carried
    fault 344 has his marks; the lead's rulings of 24 December and 1 January)."""
    from freesail.world.captains import Planner

    w = world_at(CARRICK_ROAD)
    port = w.dealings.ports["falmouth"]
    assert port.tracks["to_sea"][0] == "falmouth-outer-road"
    assert w.dealings._outward_marks(port)[0][0] == port.tracks["in"][0]
    legs = Planner(w)._port_track(port, "to_sea")
    assert len(legs) == len(port.tracks["to_sea"])
