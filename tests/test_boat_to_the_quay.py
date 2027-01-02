"""A boat pulling for the quay at every port (package 151; carried fault 585; the owner's check
of 1 January 2027).

The port's `shore` mark is the town, and at 116 of the 127 ports it stands on dry land: a
frigate's launch sent from the anchorage took the ground short of it at 90 ports and was a ship
aground, 213 m to 11.9 km from the mark. Now she comes to the quay where the water reaches it,
LANDS ON THE BEACH before the town where the shore meets her first within a mile, and is told
the landing LIES BEYOND where there is land between; landed, she is held where she came in,
takes no harm from the ebb, and comes off under oars and home to her ship.

By orders, at each port in turn: a frigate brought to an anchor in the port's anchorage, `go
to the boat`, `pull for the quay`; and from a landing, `come alongside`, `out oars`, `give way`.
What each port comes to is stated by its class, never by a position.
"""

from __future__ import annotations

import functools
from datetime import datetime
from pathlib import Path

import pytest

from freesail.core.world import Scenario
from freesail.world import boats as B
from freesail.world.geo import bearing_and_distance
from tests.test_ports import FRIGATE, make_world

PORTS = sorted(p.stem for p in (Path(__file__).resolve().parents[1] / "data/ports").glob("*.yaml"))

# The frigate will not lie at the anchorage the file gives (a tide through it: she has two to
# four knots of way on her at her anchor), and no boat is hoisted out. Not a boat's matter.
NO_BOAT = {"ceuta", "lisbon", "messina", "reggio", "scilla", "st-peter-port", "tangier", "tarifa"}
# Land between the anchorage and the town (a point, a mole, an island): she is told the landing
# lies beyond, and where, and lies on her oars afloat.
BEYOND = {
    "agadir", "bizerta", "bona", "boulogne", "cadiz", "cartagena", "collo", "genoa",
    "gulf-of-palmas", "la-rochelle", "leghorn", "marsaxlokk", "mogador", "morlaix", "oporto",
    "oran", "orotava", "palamos", "palermo", "palma", "porto-farina", "rochefort",
    "santa-cruz-de-tenerife", "stora", "tabarka", "trapani",
}  # fmt: skip
# Not built, one line each: at Arrecife and Djidjelli the anchorage itself lies on charted
# rocks and the boat strikes within a length of the ship; Oristano's town is eight miles from
# its anchorage and more than two hours' pull.
NOT_REACHED = {"arrecife", "djidjelli", "oristano"}
# The way home not tried here, one line each: from Hyeres it is a five-mile pull; from Maddalena
# the charted rocks in Agincourt Sound lie on the straight course for the ship, and the coxswain
# holds water short of them (carried fault 608, its own test below).
NO_WAY_HOME_TRIED = {"hyeres", "maddalena"}
QUAYS = 24
BEACHES = 66


def _scenario(lat: float, lon: float) -> Scenario:
    return Scenario(
        start_time=datetime(1805, 6, 10, 10, 0),
        wind_from_deg=225.0,
        wind_speed_kn=8.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=20.0,
        ship_speed_kn=0.0,
        position={"lat_deg": lat, "lon_deg": lon},
        region="channel-west",
    )


@functools.cache
def _anchorages() -> dict[str, tuple[float, float]]:
    """Each port's anchorage, read once in each worker (no fixture of the module's, which
    would keep all 127 on one worker: ten minutes of one, two and a half of four)."""
    w = make_world(7, FRIGATE, _scenario(50.16, -5.034))
    spots = {pid: p.anchorage.position for pid, p in w.dealings.ports.items()}
    return {pid: (s.lat_deg, s.lon_deg) for pid, s in spots.items()}


def _said(boat, kind: str) -> list[str]:
    return [e.text for e in boat.log if e.kind == kind]


def _pulled_for_the_quay(pid: str, spot: tuple[float, float]):
    """(the world, her ship, the boat or None, what she came to, the port)."""
    w = make_world(7, FRIGATE, _scenario(*spot))
    w.run(60)
    w.submit("let go the best bower")
    w.run(300)
    ship, port = w.own, w.dealings.ports[pid]
    w.submit("go to the boat")
    if not B.is_boat(w.own):
        return w, ship, None, "no boat", port
    boat = w.own
    begun = w.submit("pull for the quay")
    assert begun.kind != "order.rejected" and port.name in begun.text, begun.text
    for _ in range(125):
        w.run(60)
        landed = _said(boat, "boat.at_quay")
        if landed:
            return w, ship, boat, "beach" if "On the beach" in landed[-1] else "quay", port
        if any("lies beyond" in t for t in _said(boat, "boat.mark")):
            return w, ship, boat, "beyond", port
    return w, ship, boat, "not reached", port


# One port of each class in the fast tier; every port in the slow tier (`tests/conftest.py`,
# `SLOW_TESTS`), where the whole sweep is some minutes: a quay, a beach, a landing that lies
# beyond, an anchorage never left, and a road where no boat is hoisted out.
ONE_OF_EACH = ("falmouth", "plymouth", "cadiz", "arrecife", "lisbon")


@pytest.mark.parametrize("pid", ONE_OF_EACH)
def test_a_boat_pulling_for_the_quay_at_one_port_of_each_class(pid):
    _the_boat_pulls_for_the_quay(pid)


@pytest.mark.parametrize("pid", PORTS)
def test_a_boat_pulling_for_the_quay_at_every_port(pid):
    _the_boat_pulls_for_the_quay(pid)


def _the_boat_pulls_for_the_quay(pid):
    w, ship, boat, came_to, port = _pulled_for_the_quay(pid, _anchorages()[pid])
    if pid in NO_BOAT:
        assert came_to == "no boat"
        return
    if pid in NOT_REACHED:
        assert came_to == "not reached"
        return
    if pid in BEYOND:
        assert came_to == "beyond", came_to
        told = [t for t in _said(boat, "boat.mark") if "lies beyond" in t][-1]
        assert f"the landing at {port.name} lies beyond, bearing " in told, told
        assert B._oars(boat).stroke == 0.0 and not B._oars(boat).pulling_for
        return
    # every other port: she has landed, at the quay or on the beach before the town
    assert came_to in ("quay", "beach"), came_to
    off = bearing_and_distance(boat.position, port.shore.position)[1]
    assert off <= (B.QUAY_M + 1.0 if came_to == "quay" else B.BEACH_NM * 1852.0), off
    here = boat.position
    w.run(600)  # ten minutes of wind and tide: she lies where she came in, and is not aground
    moved = bearing_and_distance(here, boat.position)[1]
    assert moved < 1.0 and float(boat.ship.dyn.speed) == 0.0, (moved, boat.ship.dyn.speed)
    assert not _said(boat, "ship.aground") and "aground" not in boat.ship.extra
    assert not _said(boat, "ship.leak")
    if pid in NO_WAY_HOME_TRIED:
        return
    for words in ("come alongside", "out oars", "give way"):
        assert w.submit(words).kind != "order.rejected", words
    for _ in range(90):
        w.run(60)
        if str(boat.id) not in w.hulls:
            break
    assert str(boat.id) not in w.hulls and w.own is ship, "she never came home to her ship"
    assert not _said(ship, "boat.lost")


def test_the_ports_are_all_tried_and_their_classes_counted():
    """Every port of the files is in one class and no other: 24 quays and 66 beaches where 28
    were reached before, 26 where the landing lies beyond, 3 not reached, 8 with no boat out."""
    named = NO_BOAT | BEYOND | NOT_REACHED
    assert len(NO_BOAT) + len(BEYOND) + len(NOT_REACHED) == len(named) == 37
    assert named <= set(PORTS) and NO_WAY_HOME_TRIED <= set(PORTS) - named
    assert len(PORTS) - len(named) == QUAYS + BEACHES == 90


def test_a_boat_left_on_the_beach_through_a_tide_takes_no_harm():
    """On the beach at Calais for six hours, the tide falling under her: she is a boat on a
    beach, held by a hand, and no ship aground: nothing strained, no water made, no master's
    reckoning of her tide (she "took the ground on the ebb", strained and making water, and
    was lost to her ship)."""
    w, _ship, boat, came_to, _port = _pulled_for_the_quay("calais", _anchorages()["calais"])
    assert came_to == "beach"
    here, lowest = boat.position, float(w.tide_height_m)
    first = lowest
    for _ in range(36):
        w.run(600)
        lowest = min(lowest, float(w.tide_height_m))
    assert first - lowest > 0.5, (first, lowest)  # the water did fall under her
    assert bearing_and_distance(here, boat.position)[1] < 1.0
    for kind in ("ship.aground", "ship.leak", "ground.master"):
        assert not _said(boat, kind), _said(boat, kind)
    assert "aground" not in boat.ship.extra and not boat.ship.extra.get("leak_m_per_h")


def test_608_the_coxswain_holds_water_short_of_a_charted_danger_on_his_course():
    """Carried fault 608: from the beach at Maddalena `come alongside` laid the boat's course
    straight for the ship across the rocks in the centre of Agincourt Sound; the lookout warned
    of them at five cables and at two, and the coxswain ran her on, stove, and she filled and
    was lost. He holds water short of them, says so once, and she is afloat and unhurt."""
    w, ship, boat, came_to, _port = _pulled_for_the_quay("maddalena", _anchorages()["maddalena"])
    assert came_to == "beach"
    for words in ("come alongside", "out oars", "give way"):
        assert w.submit(words).kind != "order.rejected", words
    held: list[str] = []
    for _ in range(60):
        w.run(60)
        held = [t for t in _said(boat, "boat.mark") if t.startswith("Rocks close ahead")]
        if held:
            break
    assert len(held) == 1 and "on the way to the Amazon: the men hold water" in held[0], held
    warned = [e.text for e in boat.log if "rocks in the centre of Agincourt Sound" in e.text]
    assert warned, "the lookout had not warned of them"
    w.run(1800)
    assert str(boat.id) in w.hulls and w.own is boat
    assert B._oars(boat).stroke == 0.0 and not B._oars(boat).pulling_for
    assert not _said(boat, "ship.leak") and not _said(boat, "ship.foundered")
    assert not (boat.ship.extra.get("aground") or {}).get("rock")
    assert len([t for t in _said(boat, "boat.mark") if t.startswith("Rocks close ahead")]) == 1
