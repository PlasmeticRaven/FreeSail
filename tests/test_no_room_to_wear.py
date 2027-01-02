"""Carried fault 599: a course she has no room to wear for is held for her, and not let go.

With the land or a danger within two miles under her lee the helm does not wear her for a course
(`navigation.no_room_to_wear`; truth 7-341). It kept her full and by on the tack she was on, and let
the course go: a schooner weighing from Carrick Road with the wind north, given one course down the
harbour, stood on to the west and took the ground. Now the course is held till she has the way to
stay, and she is put about for it by the head."""

from __future__ import annotations

import io
import math
from datetime import datetime
from typing import Any

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.evolutions import scripts
from freesail.orders import navigation as N
from tests.test_ports import world_at

LAND = "the land a mile under her lee"
BY_THE_STERN = "shape a course for 48 05 n 6 20 w"  # she heads NNW, the wind west: this lies SE


@pytest.fixture(scope="module")
def under_sail() -> bytes:
    """A frigate under plain sail in the open sea, close-hauled on the larboard tack."""
    w = make_world(
        7,
        "data/ships/frigate-36.yaml",
        Scenario(
            start_time=datetime(1805, 6, 14, 8, 0),
            wind_from_deg=270.0,
            wind_speed_kn=15.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": 48.3, "lon_deg": -6.7},
            ship_heading_deg=340.0,
        ),
    )
    w.submit("set plain sail")
    w.submit("keep her full and by")
    w.run(1200)
    return replay.checkpoint_bytes(w)


def kept(under_sail: bytes, knots: float) -> Any:
    w = replay._Unpickler(io.BytesIO(under_sail)).load()
    replay._rebind(w)
    w.ship.dyn.u = w.ship.dyn.speed = units.knots_to_ms(knots)
    return w


def shaped(under_sail: bytes, knots: float) -> tuple[Any, Any]:
    """She is given a course that lies by the stern, at `knots`: the world, and the reply."""
    w = kept(under_sail, knots)
    return w, w.submit(BY_THE_STERN)


def doing(w: Any) -> list[str]:
    return [i.evo.id for i in w.ship.extra["evolutions"].instances]


def test_a_course_she_has_no_room_to_wear_for_is_held_and_given_by_the_head(
    under_sail, monkeypatch
):
    monkeypatch.setattr(N, "no_room_to_wear", lambda _ship: LAND)
    w, reply = shaped(under_sail, 2.0)
    assert f"there is no room to wear with {LAND}" in reply.text, reply.text
    assert "to claw off until she has, then put about" in reply.text, reply.text
    assert w.ship.extra[N.COURSE_PENDING][N.HELD_NO_ROOM]
    began = w.clock.tick
    while not doing(w) and w.clock.tick < began + 900:
        w.run(1)
    given = [e for e in w.log.all() if e.kind == "helm.course_given"]
    assert doing(w) == ["tack"] and len(given) == 1, (doing(w), given)
    w.run(900)
    course = given[0].data["course_deg"]
    assert abs(units.wrap_pi(w.ship.dyn.heading - math.radians(course))) < math.radians(6.0)


def test_with_the_way_to_stay_she_is_put_about_for_it_at_once(under_sail, monkeypatch):
    monkeypatch.setattr(N, "no_room_to_wear", lambda _ship: LAND)
    w, reply = shaped(under_sail, 5.0)
    assert f"{LAND}: she is put about by the head for it" in reply.text, reply.text
    assert doing(w) == ["tack"]


def test_when_the_land_is_dropped_she_is_worn_for_it(under_sail, monkeypatch):
    """Held for want of room, she has neither the way to stay nor, for three minutes, the room."""
    land = [LAND]
    monkeypatch.setattr(N, "no_room_to_wear", lambda _ship: land[0])
    w, _ = shaped(under_sail, 2.0)
    for second in range(2 * int(N.STAY_WAIT_S) + 5):
        if second == int(N.STAY_WAIT_S) + 10:
            assert not doing(w) and N.COURSE_PENDING in w.ship.extra
            land[0] = ""
        w.ship.dyn.u = w.ship.dyn.speed = units.knots_to_ms(2.0)
        w.run(1)
    assert doing(w) == ["wear"]


def test_where_a_tack_is_no_way_round_for_her_she_claws_off_as_before(under_sail, monkeypatch):
    """A hull like to miss stays (carried fault 217), and a tack already missed."""
    monkeypatch.setattr(N, "no_room_to_wear", lambda _ship: LAND)
    w = kept(under_sail, 5.0)
    course = math.radians(135.0)
    assert N.judge_course(w.ship, course, helm_order=False).branch == "tack"
    assert N.judge_course(w.ship, course, helm_order=False, stay_kn=math.inf).branch == (
        "full_and_by"
    )
    monkeypatch.setattr(scripts, "like_to_miss_stays", lambda _ship: True)
    assert N.judge_course(w.ship, course, helm_order=False).branch == "full_and_by"


@pytest.mark.parametrize(("water", "tacked"), [("by the wind too", 1), ("the chart's", 0)])
def test_a_schooner_weighs_from_carrick_road_and_is_not_carried_on_to_the_shore(
    water, tacked, monkeypatch
):
    """The wind north, one course given as her anchor comes home: S by E, down the harbour. She
    has paid off to the westward, with the shore half a mile under her lee. OLD: the course was
    let go, and she stood on to the west and took the ground at 1,987 seconds. Given again, as
    her captain gives it, while the tack for it waits for her people to have the anchor up, it is
    that tack's: a second would bring her back on to the land.

    Joined with carried fault 650 the chart is asked first: by the wind she would be on the shoal
    in half a mile, and she is given SSE, the nearest course to it with two miles of water, lays it
    by the helm when her anchor is up, and is out with no tack. So the scene is sailed twice: where
    there is water for her by the wind, as it was, and by the chart's own."""
    if water == "by the wind too":
        monkeypatch.setattr(N, "_water_for_her", lambda ship, by_the_wind, course: None)
    w = make_world(
        7,
        "data/ships/topsail-schooner.yaml",
        Scenario(
            start_time=datetime(1805, 6, 12, 11, 0),
            wind_from_deg=0.0,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": 50.1631, "lon_deg": -5.0345},
            region="channel-west",
            ports=["falmouth"],
            ship_heading_deg=0.0,
        ),
    )
    w.run(10)
    w.submit("let go the best bower")
    w.run(300)
    w.submit("get under way on the starboard tack and steer s by e")
    while w.at_anchor and w.clock.tick < 2400:
        w.run(10)
    w.run(60)
    w.submit("shape a course for 50 08.54 n 5 01.50 w")
    while N.tack_waiting(w.ship) is None and w.clock.tick < 1800:
        w.run(10)
    w.submit("shape a course for 50 08.54 n 5 01.50 w")
    while w.clock.tick < 4200 and not w.ship.extra.get("aground"):
        w.run(20)
    kinds = [e.kind for e in w.log.all()]
    assert kinds.count("ship.tacked") == tacked and "ship.aground" not in kinds
    assert w.position.lat_deg < 50.1424  # by the mark, and standing out


@pytest.mark.parametrize("asked", [True, False])
def test_she_is_not_put_about_by_the_head_on_to_the_land_she_had_no_room_to_wear_over(
    asked, monkeypatch
):
    """Truth 7-499's morning, built: standing out from Port Mahon on the larboard tack she is
    given the channel between the islands, W, and the Isle Ayre lies a mile under her lee across
    the line. There is no room to wear, and she was put about for it by the head, on to the island
    in half an hour. The course is asked for its water first, and she claws off as she did before
    carried fault 599. `asked` false is the judgement without that question."""
    if not asked:
        monkeypatch.setattr(N, "_leads_on_to", lambda *_: "")
    w = make_world(
        7,
        "data/ships/frigate-36.yaml",
        Scenario(
            start_time=datetime(1809, 5, 12, 5, 20),
            wind_from_deg=86.0,
            wind_speed_kn=14.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": 39.858, "lon_deg": 4.315},
            region="balearics",
            ship_heading_deg=151.0,
            ship_speed_kn=4.0,
        ),
    )
    w.submit("keep her full and by")
    w.submit("set plain sail")
    w.run(1200)
    told = w.submit("shape a course for 39 52 n 3 40 e").text
    assert "no room to wear" in told and "crosses the land about the Isle Ayre" in told, told
    w.run(2400)
    ashore = [e for e in w.log if e.kind == "ship.aground"]
    tacked = [e for e in w.log if e.kind == "ship.tacked"]
    if asked:
        assert "by the head for it she would be on the shoal in" in told, told
        assert not ashore and not tacked
    else:
        assert "put about by the head for it" in told and tacked and ashore, told


@pytest.mark.parametrize(
    ("ship", "sail", "knots"),
    [("merchant-brig", "set the topsails", 30.0), ("cutter", "set plain sail", 22.0)],
)
def test_a_course_she_gybes_for_by_the_helm_has_water_from_where_she_is(ship, sail, knots):
    """Off the Gull rock, the wind NW, by the wind with no square sail set yet: she would be on the
    shoal, and is given the nearest course with water. With none set she does not wear: she gybes
    by the helm from where she is, and the water was looked for from where a wear would have left
    her. OLD: S by W, "with 2 miles of water for her", and on the rock in 241 seconds."""
    w = world_at(
        {"lat_deg": 50.1999, "lon_deg": -4.9029},
        ship=f"data/ships/{ship}.yaml",
        heading=23.0,
        speed=4.0,
        wind=315.0,
        wind_kn=knots,
    )
    w.submit(sail)
    w.run(240)
    told = w.submit("shape a course for Falmouth").text
    assert "she would be on the shoal in" in told and "of water for her by the chart" in told, told
    assert not any(sl.is_set and sl.cls == "square" for sl in w.ship.sails.values())
    w.run(900)
    assert not [e for e in w.log if e.kind == "ship.aground"], told
