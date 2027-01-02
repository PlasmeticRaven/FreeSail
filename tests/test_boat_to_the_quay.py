"""A boat pulling for the quay at every port (package 151; carried fault 585; the owner's check
of 1 January 2027; the chart session's landings, 207827bfd, 2 January 2027).

The port's `shore` mark is the town, and at 116 of the 127 ports it stands on dry land: a
frigate's launch sent from the anchorage took the ground short of it at 90 ports and was a ship
aground. FIRST (1 January) she was made to come to the quay where the water reaches it, to
LAND ON THE BEACH before the town where the shore meets her first within a mile, and to be told
the landing LIES BEYOND where there is land between: 24 quays, 66 beaches, 26 beyond, 3 not
reached, 8 with no boat out. NOW each port's file has a `landing:`, a place at the water's edge
and the turnings a boat comes to it by from the anchorage, and THE COXSWAIN KEEPS THAT WAY, out
and home: she comes to the landing at 116 ports, is not there in two hours at 1, cannot leave
her ship at 2, and no boat is out at 8. Nothing is a beach or lies beyond by the way; the beach
and the shore that is not the town's are what she meets OFF a way still, and are tried below
with the landing taken out of the port.

By orders, at each port in turn: a frigate brought to an anchor in the port's anchorage, `go
to the boat`, `pull for the quay`; and from the landing, `come alongside`, `out oars`, `give
way`. What each port comes to is stated by its class, never by a position.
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
# Not built, one line each: at Arrecife and Djidjelli the anchorage itself lies on charted
# rocks and the boat strikes within a length of the ship.
NOT_REACHED = {"arrecife", "djidjelli"}
# Porto Farina's way is six miles and a quarter, by three turnings: she is on it, afloat and
# unhurt, and within a cable of the landing when the two hours of this test are out.
NOT_THERE_IN_TWO_HOURS = {"porto-farina"}
# ON THE WAY ITSELF she touches soft ground once and is shoved off by her people, and comes to
# the landing (a boat on mud takes no harm): the game's ground and the way's own reading of the
# chart differ there, which is the chart session's to look at, and is said to the lead.
TOUCHES_GOING = {"cartagena", "licata"}
TOUCHES_COMING = {"angra", "catania", "leghorn", "licata", "pantelleria"}
# The way home not tried here, one line each: Oristano's landing is eight miles from its
# anchorage, and the men are two hours at the oars going.
NO_WAY_HOME_TRIED = {"oristano"}
LANDINGS = 116

# THE OLDER CLASSES, kept beside the new (1 January 2027, before the ports' files had landings):
# 24 quays and 66 beaches, and the landing told to lie beyond at these 26; not reached at
# Arrecife, Djidjelli and Oristano; the way home not tried from Hyeres and Maddalena.
BEYOND_BEFORE = {
    "agadir", "bizerta", "bona", "boulogne", "cadiz", "cartagena", "collo", "genoa",
    "gulf-of-palmas", "la-rochelle", "leghorn", "marsaxlokk", "mogador", "morlaix", "oporto",
    "oran", "orotava", "palamos", "palermo", "palma", "porto-farina", "rochefort",
    "santa-cruz-de-tenerife", "stora", "tabarka", "trapani",
}  # fmt: skip
QUAYS_BEFORE, BEACHES_BEFORE = 24, 66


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


def _pulled_for_the_quay(pid: str, spot: tuple[float, float], by_the_way: bool = True):
    """(the world, her ship, the boat or None, what she came to, the port). `by_the_way` False:
    the port with no landing of its file's, as every port was on 1 January: she pulls for the
    town's mark, straight."""
    w = make_world(7, FRIGATE, _scenario(*spot))
    w.run(60)
    w.submit("let go the best bower")
    w.run(300)
    ship, port = w.own, w.dealings.ports[pid]
    if not by_the_way:
        port.landing = None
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


# A sample in the fast tier; every port in the slow tier (`tests/conftest.py`, `SLOW_TESTS`),
# where the whole sweep is some minutes: a landing straight from the anchorage, one by a turning,
# one by four with a touch on the way, a strike at the ship's side, and a road where no boat is
# hoisted out.
A_SAMPLE = ("falmouth", "plymouth", "cadiz", "marseille", "licata", "arrecife", "lisbon")


@pytest.mark.parametrize("pid", A_SAMPLE)
def test_a_boat_pulling_for_the_quay_at_one_port_of_each_class(pid):
    _the_boat_pulls_for_the_quay(pid)


@pytest.mark.parametrize("pid", PORTS)
def test_a_boat_pulling_for_the_quay_at_every_port(pid):
    _the_boat_pulls_for_the_quay(pid)


def _touches(boat) -> int:
    return len(_said(boat, "ship.aground"))


def _the_boat_pulls_for_the_quay(pid):
    w, ship, boat, came_to, port = _pulled_for_the_quay(pid, _anchorages()[pid])
    if pid in NO_BOAT:
        assert came_to == "no boat"
        return
    if pid in NOT_REACHED:
        assert came_to == "not reached"
        return
    off = bearing_and_distance(boat.position, port.landing.position)[1]
    if pid in NOT_THERE_IN_TWO_HOURS:
        assert came_to == "not reached" and off <= 185.0, (came_to, off)
        assert B._oars(boat).pulling_for.get("quay") == pid and not _touches(boat)
        assert not _said(boat, "ship.leak") and not _said(ship, "boat.lost")
        return
    # every other port: she has come to the landing, by its way
    assert came_to == "quay", came_to
    assert off <= B.AHEAD_ON_THE_LEG_M + B.QUAY_M / 2.0, off
    assert _said(boat, "boat.at_quay") == [
        f"Alongside the quay at {port.name}; the oars tossed and laid in."
    ]
    assert not [t for t in _said(boat, "boat.mark") if "lies beyond" in t]
    assert _touches(boat) <= (1 if pid in TOUCHES_GOING else 0), _said(boat, "ship.aground")
    here = boat.position
    w.run(600)  # ten minutes of wind and tide: she lies where she came in, and is not aground
    moved = bearing_and_distance(here, boat.position)[1]
    assert moved < 1.0 and float(boat.ship.dyn.speed) == 0.0, (moved, boat.ship.dyn.speed)
    assert "aground" not in boat.ship.extra and not _said(boat, "ship.leak")
    if pid in NO_WAY_HOME_TRIED:
        return
    going = _touches(boat)
    assert w.submit("come alongside").kind != "order.rejected"
    if str(boat.id) in w.hulls:  # (at Civita Vecchia the landing is alongside her: hoisted in)
        for words in ("out oars", "give way"):
            assert w.submit(words).kind != "order.rejected", words
    for _ in range(130):
        if str(boat.id) not in w.hulls:
            break
        w.run(60)
    assert str(boat.id) not in w.hulls and w.own is ship, "she never came home to her ship"
    assert not _said(ship, "boat.lost") and not _said(boat, "ship.leak")
    coming = _touches(boat) - going
    # (by the tide of the hour she leaves at: at Catania and Pantelleria she touched leaving at
    # once and not ten minutes later; nowhere else at all, and nowhere more than twice)
    assert coming <= (2 if pid in TOUCHES_COMING else 0), (pid, coming)


def test_the_ports_are_all_tried_and_their_classes_counted():
    """Every port of the files is in one class and no other: 116 landings by the way where 24
    quays and 66 beaches were come to before and 26 were told the landing lies beyond; 1 not
    there in two hours, 2 not reached, 8 with no boat out."""
    named = NO_BOAT | NOT_REACHED | NOT_THERE_IN_TWO_HOURS
    assert len(NO_BOAT) + len(NOT_REACHED) + len(NOT_THERE_IN_TWO_HOURS) == len(named) == 11
    assert named <= set(PORTS) and NO_WAY_HOME_TRIED <= set(PORTS) - named
    assert (TOUCHES_GOING | TOUCHES_COMING) <= set(PORTS) - named
    assert len(PORTS) - len(named) == LANDINGS == 116
    # old beside new: the 90 that came to a quay or a beach, and the 26 told it lies beyond
    assert QUAYS_BEFORE + BEACHES_BEFORE + len(BEYOND_BEFORE) == 116
    assert BEYOND_BEFORE <= set(PORTS) - NO_BOAT - NOT_REACHED


@pytest.mark.parametrize("pid", sorted(p for p in PORTS if p not in NO_BOAT))
def test_every_landing_of_the_files_is_the_way_the_coxswain_keeps(pid):
    """Read, not pulled: the way he keeps is the file's own (the anchorage, each turning of `by`
    in its order, the landing), joined at the leg nearest her."""
    w = make_world(7, FRIGATE, _scenario(50.16, -5.034))
    port = w.dealings.ports[pid]
    assert port.landing is not None
    way = [port.anchorage.position, *port.landing.by, port.landing.position]
    assert B._joins_the_way(port.anchorage.position, way) == 0
    assert B._joins_the_way(port.landing.position, way) == len(way) - 2
    for i, turning in enumerate(port.landing.by):
        assert B._joins_the_way(turning, way) in (i, i + 1)


def test_a_pull_by_the_way_saved_at_a_turning_comes_to_the_same_landing_by_every_road(tmp_path):
    """At Marseilles, saved between the turning and the landing with the leg in her mark: by the
    checkpoint, the transcript and the acts she is the same boat on the same leg, and played on
    from each she comes to the landing at the same second."""
    from freesail.api.session import ship_factory
    from freesail.core import replay
    from tests.test_clock_fault import ROADS

    w = make_world(7, FRIGATE, _scenario(*_anchorages()["marseille"]))
    w.run(60)
    w.submit("let go the best bower")
    w.run(300)
    assert w.submit("go to the boat").kind == "person.aboard"
    boat = w.own
    assert w.submit("pull for the quay").kind != "order.rejected"
    for _ in range(40):
        w.run(30)
        if B._oars(boat).pulling_for.get("leg") == 1:
            break
    w.run(60)
    mark = dict(B._oars(boat).pulling_for)
    assert mark.get("quay") == "marseille" and mark.get("leg") == 1
    path = replay.save_to_file(w, tmp_path / "pull.json")

    def landed(game) -> tuple[int, str]:
        hull = game.own
        for _ in range(1800):
            game.run(1)
            said = _said(hull, "boat.at_quay")
            if said:
                return int(game.clock.tick), said[0]
        raise AssertionError("she never landed")

    games = [replay.load_report(path, ship_factory)[0]]
    data = replay.load_file(path)
    games += [replay.replay(data, ship_factory, road=road) for road in ROADS]
    for game in games:
        assert dict(B._oars(game.own).pulling_for) == mark
        assert game.own.log.digest() == boat.log.digest()
    want = landed(w)
    assert want[1] == "Alongside the quay at Marseilles; the oars tossed and laid in."
    assert [landed(game) for game in games] == [want] * 3


def test_a_mark_of_before_the_landings_joins_the_way_where_she_is():
    """A boat pulling for the quay in a save of before this (her mark has no `leg`): she joins
    the way at the leg nearest her, and comes to the landing."""
    w = make_world(7, FRIGATE, _scenario(*_anchorages()["marseille"]))
    w.run(60)
    w.submit("let go the best bower")
    w.run(300)
    assert w.submit("go to the boat").kind == "person.aboard"
    boat = w.own
    assert w.submit("pull for the quay").kind != "order.rejected"
    for _ in range(40):
        w.run(30)
        if B._oars(boat).pulling_for.get("leg") == 1:
            break
    B._oars(boat).pulling_for = {"quay": "marseille"}  # as an older save kept it
    w.run(1)
    assert B._oars(boat).pulling_for.get("leg") == 1
    for _ in range(40):
        w.run(30)
        if _said(boat, "boat.at_quay"):
            break
    port = w.dealings.ports["marseille"]
    assert bearing_and_distance(boat.position, port.landing.position)[1] <= 35.0


# -- OFF A WAY, as every port was before its file had a landing: the beach before the town, the
# shore that is not the town's, and the rocks on a straight course for the ship. Tried with the
# landing taken out of the port (`by_the_way=False`), old beside new. ---------------------------


@pytest.mark.parametrize("pid", ["cadiz", "palma"])
def test_off_a_way_she_is_told_the_landing_lies_beyond_where_there_is_land_between(pid):
    assert pid in BEYOND_BEFORE
    spot = _anchorages()[pid]
    w, _ship, boat, came_to, port = _pulled_for_the_quay(pid, spot, by_the_way=False)
    assert came_to == "beyond", came_to
    told = [t for t in _said(boat, "boat.mark") if "lies beyond" in t][-1]
    assert f"the landing at {port.name} lies beyond, bearing " in told, told
    assert B._oars(boat).stroke == 0.0 and not B._oars(boat).pulling_for


def test_a_boat_left_on_the_beach_through_a_tide_takes_no_harm():
    """On the beach at Calais for six hours, the tide falling under her: she is a boat on a
    beach, held by a hand, and no ship aground: nothing strained, no water made, no master's
    reckoning of her tide (she "took the ground on the ebb", strained and making water, and
    was lost to her ship)."""
    spot = _anchorages()["calais"]
    w, _ship, boat, came_to, _port = _pulled_for_the_quay("calais", spot, by_the_way=False)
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
    spot = _anchorages()["maddalena"]
    w, ship, boat, came_to, _port = _pulled_for_the_quay("maddalena", spot, by_the_way=False)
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
