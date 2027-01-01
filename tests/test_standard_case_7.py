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
from freesail.world.geo import Position, bearing_and_distance
from freesail.world.ports import PILOT_ACTOR, PILOT_BOX_OFF_S
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from tests.test_ports import _pilot_aboard, at_anchor_in, events, world_at

CARRICK_ROAD = {"lat_deg": 50.1631, "lon_deg": -5.0345}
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
    w.run(300)
    said = [e.text for e in events(w, "port.pilot_waits")]
    assert len(said) == 1 and said[0].startswith(
        "The pilot: the flood would set her in again before she has way on her; we lie here and "
        "wait for the flood to slacken, about "
    )
    assert w.at_anchor and not _his_orders(w)
    _until_out(w, 5.0)
    assert len(events(w, "port.pilot_waits")) == 1  # said once
    assert not events(w, "ship.aground")


def test_given_her_adrift_with_no_sail_set_he_brings_her_up_before_he_takes_her_out():
    """The game that was lost, its last hour alone: the anchor weighed under bare poles, twenty
    minutes adrift on the flood, plain sail ordered and the pilot given her in one breath."""
    w = at_anchor_in(OUTER_ROAD, heading=270.0, wind=270.0, start=LAST_OF_THE_FLOOD)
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
    _until_out(w, 6.0)
    assert not events(w, "ship.aground")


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
    w = at_anchor_in(CARRICK_ROAD, heading=270.0, wind=270.0, start=EBB)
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
    for port, first in (("ferrol", "43 27.61 N 8 17.24 W"), ("setubal", "38 28.45 N 8 56.60 W")):
        w = world_at({"lat_deg": 43.40, "lon_deg": -8.60}, chart="atlantic-east", ports=[port])
        assert w.dealings._outward_marks(w.dealings.ports[port])[0][0] == first


def test_a_leg_she_sags_off_is_foul_where_the_way_on_from_there_is():
    """Brest with the wind a little west of north: she cannot fetch the mark that opens the
    Goulet, and he stood past it and ashore on the north side. He waits for the wind."""
    w = _given("brest", (48.3352, -4.4900), wind=355.0, heading=285.0, sail=False)
    assert "she will not lie up for 48 21 N 4 31.5 W" in _his_orders(w)[0]


def test_he_looks_at_the_water_she_casts_toward_and_the_course_she_will_lie():
    """Close to windward of the Black Rock he cast her on the tack that stood her at it; and to
    windward for the outer road he stood her into it, as near as she would lie."""
    w = _given("falmouth", (50.1456, -5.0291), wind=276.0, heading=276.0, sail=False)
    d, from_ = w.dealings, math.radians(276.0)
    assert not d._room_to_cast(w.position, "starboard", from_)
    assert d._room_to_cast(w.position, "larboard", from_)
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
    w.run(120)
    assert any("we weigh and take her out" in t for t in _his_orders(w))
    assert not events(w, "port.pilot_waits")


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
    trims = [e for e in w.log if e.actor == PILOT_ACTOR and e.text.endswith("trim to it.")]
    assert len(trims) >= 2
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
    # weighed under bare poles and given him half an hour after: the game that was lost
    "adrift": "weigh anchor\ntick 1800\nset plain sail\nlet the pilot take her out",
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
    assert events(w, "port.pilot_aboard") and not events(w, "ship.aground")
    assert w.people.captain.aboard
    for line in GIVEN[given].split("\n"):
        if line.startswith("tick "):
            w.run(int(line.split()[1]))
        else:
            assert w.submit(line).kind != "order.rejected", line
    for _ in range(9 * 60):
        w.run(60)
        if events(w, "port.pilot_left"):
            break
    assert "clear of the outer road" in events(w, "port.pilot_left")[0].text
    assert not events(w, "ship.aground")
    assert bearing_and_distance(w.position, Position(50.1338, -5.0333))[1] > units.NAUTICAL_MILE


def test_the_rules_captains_do_not_read_his_mark():
    """`out` is the pilot's alone: the captain's track to sea is as it was (carried fault 344 has
    his marks; the lead's ruling of 24 December)."""
    from freesail.world.captains import Planner

    w = world_at(CARRICK_ROAD)
    port = w.dealings.ports["falmouth"]
    assert port.tracks["out"] and port.tracks["to_sea"][0] == "falmouth-outer-road"
    legs = Planner(w)._port_track(port, "to_sea")
    assert len(legs) == len(port.tracks["to_sea"])
