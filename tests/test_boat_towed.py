"""Package 90, A4: the boat in tow.

A boat's `towed` (stage 0's key, which no committed file carries) is a boat towed astern on her
painter, not stowed on deck. She is not hoisted out: she is hauled up alongside by the painter
and manned at the gangway, with a little way on the ship (three knots, against a hoisting out's
two); manned, she lies astern on her painter, not off the lee quarter; and back alongside she
is veered astern on it again, not hoisted in. Her errands (`send the boat ashore`, the kedge),
her manning as a hull (`go to the boat`), the tow with her and her coming alongside say so, and
take a minute each way where the yard and stay tackles take five. While she is in tow her drag
is on the ship (`physics.integrate.step`, the trawl's road): her own resistance at the ship's
speed times `TOW_WAKE_FACTOR`; nothing while she is away, and nothing on a ship whose file tows
no boat. Every changed line stands behind `towed`; the figures are JUDGEMENT
(docs/dev/TuningNotes.md, "Package 90, A4"). Measured on the tartane probe (`cutter.yaml` rigged
as a tartane), her 15-ft boat on the 16-ft yawl's file.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from rig_fixtures import tartane_probe_doc, write_ship

from freesail.api import queries
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.evolutions.registry import load_directory
from freesail.physics import hull as hp
from freesail.physics.integrate import TOW_WAKE_FACTOR
from freesail.ship.loader import load_ship
from freesail.world import boats as B
from freesail.world.geo import bearing_and_distance
from freesail.world.ports import BoatState
from tests.test_ports import CARRICK_ROAD, OFF_THE_LIZARD, at_anchor_in, world_at
from tests.test_reckoning import at_rest

SHIP_FILES = sorted(Path("data/ships").glob("*.yaml"))


def _probe(tmp_path, towed: bool = True) -> str:
    """The tartane probe, her boat towed astern (or, `towed` false, as filed: on deck)."""
    doc = tartane_probe_doc()
    if towed:
        doc["boats"][0]["towed"] = True
    # written under a stem of its own: a probe named `tartane` binds the tartane's committed
    # people file by its stem (`data/people/tartane.yaml`, package 90), and the probe is as filed
    return str(write_ship(doc, tmp_path, "tartane-towed" if towed else "tartane-on-deck"))


def _phases(w, until_home: int = 7200) -> list[tuple[int, str]]:
    """The boat's phases as they change, by the seconds from now, until she is home."""
    t0, out = w.clock.tick, []
    for i in range(until_home):
        w.tick()
        phase = w.dealings.boat.phase
        if not out or out[-1][1] != phase:
            out.append((w.clock.tick - t0, phase))
        if i > 10 and not w.dealings.boat.away:
            break
    return out


@pytest.mark.parametrize("path", SHIP_FILES, ids=[p.stem for p in SHIP_FILES])
def test_no_committed_file_tows_a_boat_so_no_ship_is_given_her_drag(path):
    """The guard: no committed file starts with her boat in tow (the owner's B-1: every ship's
    boat starts aboard, the tartane's two files dropping `towed`), so none is given `boat_in_tow`,
    at home or with her boat away or lost, and nothing of the files moves by the tow's drag.
    Moved, old beside new: on the tartane's branch her two files towed their one boat on the
    16-ft yawl's file and were given its drag at home
    (`test_a_committed_file_is_given_her_boats_drag_only_where_it_tows_her`)."""
    ship = load_ship(path)
    assert not any(b.towed for b in ship.spec.boats)
    # her boat away or lost by her id, as the away state names her (old: the lost state named no
    # boat, which no towing file could tell from her at home)
    away, lost = BoatState(away=True, boat_id="boat"), BoatState(lost="stove", boat_id="boat")
    for state in (BoatState(), away, lost):
        ship.extra = {}
        B.keep_in_tow(ship, state)
        assert "boat_in_tow" not in ship.extra


def test_a_towed_boat_lies_astern_on_her_painter_and_her_drag_is_on_the_ship(tmp_path):
    """At anchor her boat is "towing astern on her painter", not "at the booms", and her hull
    (the yawl's file) is the ship's `boat_in_tow`; the probe as filed, her boat on deck, is as
    she was."""
    w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path))
    assert w.readings.words("boat") == "the boat towing astern on her painter"
    hull = load_ship("data/ships/boat-yawl-16.yaml").hull
    in_tow = w.ship.extra["boat_in_tow"]
    assert len(in_tow) == 1 and in_tow[0].wetted_area == hull.wetted_area
    filed = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=False))
    assert filed.readings.words("boat") == "the boat at the booms"
    assert "boat_in_tow" not in filed.ship.extra


def test_sent_ashore_she_is_hauled_alongside_and_veered_astern_on_her_painter_again(tmp_path):
    """Measured, seed 7, Carrick Road: hauled up alongside and away in 56 s where the probe's
    boat on deck is hoisted out in 283 s, and veered astern again in 58 s where she is hoisted
    in in 290 s; the errand 4,581 s against 5,040. Away, her drag is off the ship."""
    w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path))
    n0 = len(w.log.all())
    assert w.submit("send the boat ashore").kind == "order.accepted"
    phases = _phases(w)
    assert phases == [
        (1, "hauling alongside"),
        (57, "pulling for the shore"),
        (1390, "at the quay"),
        (3190, "pulling back to the ship"),
        (4523, "alongside, veering astern"),
        (4581, ""),
    ]
    lines = [(e.kind, e.text) for e in w.log.all()[n0:] if e.kind.startswith("boat")]
    assert lines[-2:] == [
        (
            "boat.alongside",
            "The boat alongside from the shore and veered astern on her painter again.",
        ),
        ("boat.in", "The boat veered astern on her painter again."),
    ]
    started = [e.text for e in w.log.all()[n0:] if e.kind == "evolution.started"]
    assert started == ["Away the boat's crew! Haul the boat up alongside."]
    assert "boat_in_tow" in w.ship.extra
    filed = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=False))
    filed.submit("send the boat ashore")
    assert [t for t, _ in _phases(filed)] == [1, 284, 1617, 3417, 4750, 5040]


def test_away_on_her_errand_she_puts_no_drag_on_the_ship(tmp_path):
    """The key is gone from the moment she is hauled alongside till she is veered astern
    again (`keep_in_tow`, each tick)."""
    w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path))
    w.submit("send the boat ashore")
    w.run(2)
    assert w.dealings.boat.phase == "hauling alongside" and "boat_in_tow" not in w.ship.extra
    w.run(1800)
    assert w.dealings.boat.away and "boat_in_tow" not in w.ship.extra


def test_the_kedge_is_laid_out_by_a_towed_boat_hauled_alongside_for_it(tmp_path):
    """Measured, seed 7, Carrick Road: hauled alongside in 82 s where the boat on deck is
    hoisted out in 412 s (her hands short), the kedge slung in her as before, and veered astern
    again in 83 s against 413; the kedge laid out in 739 s against 1,399."""
    w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path))
    n0 = len(w.log.all())
    assert w.submit("lay out a kedge to the NE").kind == "order.accepted"
    assert _phases(w) == [
        (1, "hauling alongside"),
        (83, "the kedge slinging"),
        (496, "pulling out with the kedge"),
        (576, "pulling back"),
        (656, "alongside, veering astern"),
        (739, ""),
    ]
    started = [e.text for e in w.log.all()[n0:] if e.kind == "evolution.started"]
    assert started == ["Haul the boat up alongside; the kedge and a hawser into her."]
    assert any(e.kind == "ship.kedged" for e in w.log.all()[n0:])
    filed = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=False))
    filed.submit("lay out a kedge to the NE")
    assert [t for t, _ in _phases(filed)] == [1, 413, 826, 906, 986, 1399]


@pytest.mark.parametrize("knots", [2.5, 3.5])
def test_she_is_manned_from_alongside_with_a_little_way_on_her(tmp_path, knots):
    """With 2.5 knots of way a boat on deck is not hoisted out; a towed boat is hauled
    alongside and manned, and lies astern on her painter. With 3.5 knots neither is."""
    w = world_at(OFF_THE_LIZARD, ship=_probe(tmp_path), heading=0.0, speed=knots, wind_kn=0.0)
    w.run(2)
    e = w.submit("go to the boat")
    if knots < 3.0:
        assert e.kind == "person.aboard"
        assert e.text.startswith(
            "The boat hauled alongside and manned: her coxswain and 4 oarsmen in her, lying "
            "astern on her painter by "
        )
    else:
        assert e.kind == "order.rejected"
        assert e.text.endswith(
            "She has 3.4 knots of way on her; heave to or shorten sail before the boat is "
            "hauled alongside and manned."
        )
    filed = world_at(
        OFF_THE_LIZARD, ship=_probe(tmp_path, towed=False), heading=0.0, speed=knots, wind_kn=0.0
    )
    filed.run(2)
    e = filed.submit("go to the boat")
    assert e.kind == "order.rejected" and "before the boat is hoisted out." in e.text


def test_manned_she_lies_astern_and_comes_alongside_to_be_veered_astern_again(tmp_path):
    """Manned at rest she lies 12 m astern of the ship (the probe's head north: she bears
    south), where the boat on deck is put off the lee quarter; alongside again she is veered
    astern on her painter, her people aboard, and her drag on the ship once more."""
    w = at_rest(49.6, -5.2, ship=_probe(tmp_path))
    ship = w.players
    e = w.submit("go to the boat")
    assert "lying astern on her painter" in e.text
    brg, dist = bearing_and_distance(ship.position, w.own.position)
    assert round(dist, 1) == B.TOWED_ASTERN_M and round(brg) % 360 == 180
    w.run(60)
    assert "boat_in_tow" not in ship.ship.extra
    e = w.submit("come alongside")
    assert e.text == "The Sherbourne's boat veered astern on her painter again; her people aboard."
    lines = [x.text for x in ship.log.all() if x.kind == "boat.hoisted_in"]
    assert lines[-1].startswith(
        "The Sherbourne's boat alongside and veered astern on her painter again, "
    )
    w.run(1)
    assert "boat_in_tow" in ship.ship.extra


def test_the_tow_with_her_hauls_her_alongside_and_she_is_off_the_ship_ahead(tmp_path):
    """`tow her with the boat`: hauled alongside and manned for the tow, ahead on the line and
    no drag astern while she tows; `the boat alongside` veers her astern again."""
    w = at_rest(49.6, -5.2, ship=_probe(tmp_path))
    e = w.submit("tow her with the boat to the NE")
    assert e.kind == "boat.towing"
    assert e.text.startswith("The boat hauled alongside and manned for the tow, ")
    w.run(600)
    assert "boat_in_tow" not in w.ship.extra
    e = w.submit("the boat alongside")
    assert e.text == "The Sherbourne's boat veered astern on her painter again; her people aboard."
    w.run(60)
    assert "boat_in_tow" in w.ship.extra


def _reach(path: str, knots: float) -> tuple[float, object]:
    """The probe on a beam reach (the wind from 0, her head 270), plain sail trimmed every two
    minutes after five, seed 7: her mean way over the last 600 s of 2,400, in knots."""
    w = make_world(
        7,
        path,
        Scenario(
            wind_from_deg=0.0,
            wind_speed_kn=knots,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=270.0,
            ship_speed_kn=5.0,
        ),
    )
    w.submit("set plain sail")
    w.run(120)
    way = []
    for i in range(2400):
        if i % 120 == 0 and i > 300:
            w.submit("trim sails")
        w.tick()
        if i >= 1800:
            way.append(w.ship.dyn.u)
    return sum(way) / len(way) / 0.514444, w


def test_her_boat_in_tow_takes_its_own_resistance_in_the_wake_off_her_way(tmp_path):
    """Measured, seed 7, the probe on a beam reach in 15 kn: 7.23 kn with her boat on deck and
    7.00 with it in tow; the boat's drag there 905 N, the yawl's resistance at her speed times
    0.6, beside the probe's own 8,855 N (TuningNotes has 8 and 25 kn and the other points)."""
    filed, _ = _reach(_probe(tmp_path, towed=False), 15.0)
    towing, w = _reach(_probe(tmp_path), 15.0)
    assert (round(filed, 2), round(towing, 2)) == (7.23, 7.0)
    yawl = w.ship.extra["boat_in_tow"][0]
    u = towing * 0.514444
    assert round(-hp.resistance(yawl, u) * TOW_WAKE_FACTOR) == pytest.approx(905, abs=5)


def test_a_checkpoint_of_her_with_her_boat_in_tow_sails_on_the_same(tmp_path):
    """Her boat's hull is pickled with the ship's `extra` (a class the checkpoint admits
    already, `ship.parts.Hull`), and the copy sails on as she does."""
    _, w = _reach(_probe(tmp_path), 8.0)
    copy = replay.trial_copy(w, raising=True)
    assert "boat_in_tow" in copy.ship.extra
    w.run(120)
    copy.run(120)
    assert copy.ship.dyn.u == w.ship.dyn.u and copy.ship.dyn.heading == w.ship.dyn.heading


def test_the_boats_evolutions_tell_the_player_of_a_towed_boat_in_the_games_own_words():
    """The library serves the files' notes: the towed boat's paragraph names no package, step
    or design document."""
    from freesail.agents import tools

    evolutions = load_directory()
    for eid in ("send_boat", "lay_out_kedge"):
        text = tools._evolution_text(evolutions[eid])
        para = next(p for p in text.split("\n\n") if p.startswith("A boat towed astern"))
        assert "hauled up alongside" in para and "veered astern" in para
        for word in ("package", "Package", "A4", "Design", "docs/", "JUDGEMENT"):
            assert word not in para, (eid, word)


def _glossed(text: str) -> dict[bool, dict[str, str]]:
    """The served notes' gloss of the boat's marks: {towed: {mark: words}}, of a boat on deck
    (False) and of one towed astern (True), in the marks' order."""
    import re

    gloss = next(p for p in text.split("\n\n") if p.startswith("In its words the game fills"))
    on_deck, towed = re.fullmatch(
        r"In its words the game fills (.*); for a boat towed astern, with (.*)\.", gloss
    ).groups()
    marks = dict(re.findall(r'\{(boat_[a-z]+)\} with "([^"]*)"', on_deck))
    words = re.findall(r'"([^"]*)"', towed)
    assert len(words) == len(marks), gloss
    return {False: marks, True: dict(zip(marks, words, strict=True))}


@pytest.mark.parametrize(
    ("eid", "order"), [("send_boat", "send the boat ashore"), ("lay_out_kedge", "lay out a kedge")]
)
def test_the_boats_evolutions_marks_are_glossed_in_the_words_the_game_fills_them_with(
    tmp_path, eid, order
):
    """The lead's nudge 60: `send_boat` and `lay_out_kedge` serve {boat_out} (and `send_boat`
    {boat_back}) where they served the words, and their served notes gloss each mark in the
    words the game fills it with, of a boat on deck and of one towed astern. Every mark of the
    logged lines but the boat's name is glossed; on the probe with her boat on deck and towed,
    the running script's own words are the gloss's, and the line logged at the start is the
    entry's filled with them. A word changed in the one place and not the other fails here."""
    import re

    from freesail.agents import tools

    evo = load_directory()[eid]
    text = tools._evolution_text(evo)
    logged = next(p for p in text.split("\n\n") if p.startswith("Logged at the start"))
    # {boat} and {boat_cap}, the boat's name, were served before; every other mark is glossed
    marks = [m for m in dict.fromkeys(re.findall(r"\{(boat_[a-z]+)\}", logged)) if m != "boat_cap"]
    glossed = _glossed(text)
    assert marks and list(glossed[False]) == marks and list(glossed[True]) == marks, (eid, marks)
    for towed in (False, True):
        w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=towed))
        n0 = len(w.log.all())
        assert w.submit(order).kind == "order.accepted"
        w.run(2)
        (inst,) = [i for i in w.ship.extra["evolutions"].instances if i.evo.id == eid]
        words = inst.script.words()
        expected = {m: glossed[towed][m].replace("{boat}", words["boat"]) for m in marks}
        assert {m: words[m] for m in marks} == expected, (eid, towed)
        started = [e.text for e in w.log.all()[n0:] if e.kind == "evolution.started"]
        assert started == [evo.on_start.log.format_map({**words, **expected})], (eid, towed)


# ---------------------------------------------------------------------------
# The lateen hulls' list as it stands (the lead's nudge 60), item 8: the boat in tow
# ---------------------------------------------------------------------------


def test_a_boat_towed_faster_than_her_hull_speed_is_said_to_sheer_about(tmp_path):
    """Nudge 60, item 8: an hour running at up to 11.75 kn, the yawl's hull speed 5.4, and no
    word; still "towing astern on her painter". Her drag past her hull speed is the wave term
    carried on beyond its ground (`physics.integrate.TOW_WAKE_FACTOR`'s note), not changed; the
    words say what a boat so towed does, once as she passes it (`boats.TOWED_TOO_FAST`), and the
    reading with them. Measured, seed 7, the probe running in 45 kn under her mainsail: said at
    6 s, once in the hour (her way at most 11.28 kn); the probe as filed, her boat on deck,
    never. The words say she sheers about and not that she ships water: she takes none and never
    swamps for it (fault 81's words, the trunk's note at b37b133a)."""
    sc = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=45.0,
        gustiness=0.3,
        variability=0.3,
        ship_heading_deg=180.0,
        ship_speed_kn=5.0,
    )
    said = {}
    for towed in (True, False):
        w = make_world(7, _probe(tmp_path, towed=towed), sc)
        n0 = len(w.log.all())
        w.submit("set the mainsail")
        w.run(3600)
        said[towed] = [e for e in w.log.all()[n0:] if e.kind == "boat.towed_too_fast"]
        if towed:
            assert w.readings.words("boat") == (
                "the boat towing astern on her painter, sheering about"
            )
    assert [e.text for e in said[True]] == [
        "The boat towing too fast for her, sheering about astern on her painter; shorten sail to "
        "ease her."
    ]
    hull = load_ship("data/ships/boat-yawl-16.yaml").hull
    assert said[True][0].data["knots"] > said[True][0].data["hull_speed_kn"]
    assert said[True][0].data["hull_speed_kn"] == pytest.approx(
        hull.hull_speed / 0.514444, abs=0.01
    )
    assert said[False] == []


@pytest.mark.parametrize("u", [-1.5, 1.5])
def test_making_sternway_her_boat_in_tow_drags_nothing(tmp_path, u):
    """Nudge 60, item 8: no case held that she drags nothing making sternway (her painter slack:
    `physics.integrate`, the way ahead alone). In a calm with no sail set and the same way put on
    her, astern her way falls off tick for tick as the probe's with her boat on deck; ahead it
    falls off faster, by the boat's drag."""
    ways = {}
    for towed in (True, False):
        w = at_rest(50.0, -4.0, ship=_probe(tmp_path, towed=towed))
        w.run(2)
        assert ("boat_in_tow" in w.ship.extra) is towed
        w.ship.dyn.u = u
        seen = []
        for _ in range(30):
            w.tick()
            seen.append(w.ship.dyn.u)
        ways[towed] = seen
    if u < 0:
        assert ways[True] == ways[False]
    else:
        assert all(a < b for a, b in zip(ways[True], ways[False], strict=True))


@pytest.mark.parametrize("eid", ["send_boat", "lay_out_kedge"])
def test_a_towed_boats_two_timings_are_the_ports_figures(eid):
    """Nudge 60, item 8: no case held `ports.BOAT_HAUL_ALONGSIDE_S` (nor its pair) against the
    evolutions' timing, which the scripts read first (`scripts._boat_out_s`, `_boat_in_s`)."""
    from freesail.world import ports

    timing = load_directory()[eid].timing
    assert timing["haul_alongside_s"] == ports.BOAT_HAUL_ALONGSIDE_S
    assert timing["veer_astern_s"] == ports.BOAT_VEER_ASTERN_S


def test_a_boat_towed_too_fast_is_said_at_her_hull_speed_and_again_only_under_nine_tenths():
    """Nudge 76, item 4: the towed boat's threshold and re-arming at their figures
    (`boats.TOWED_TOO_FAST_REARM`): said as the ship's way passes the boat's hull speed, not
    again while it stays over nine tenths of it, and again once it has fallen under that and
    risen past her hull speed once more; nothing at her hull speed itself."""
    from types import SimpleNamespace

    hull = load_ship("data/ships/boat-yawl-16.yaml").hull
    v = hull.hull_speed
    boat = SimpleNamespace(id="boat")
    notes = []
    ship = SimpleNamespace(dyn=SimpleNamespace(u=0.0), note=lambda *a: notes.append(a), extra={})
    state = SimpleNamespace(boat_name="the boat")
    said = []
    for u in (v, 1.01 * v, 1.2 * v, 0.95 * v, 1.05 * v, 0.89 * v, 0.95 * v, 1.01 * v):
        ship.dyn.u = u
        B._towed_too_fast(ship, ship.extra, [(boat, hull)], state)
        said.append(len(notes))
    assert B.TOWED_TOO_FAST_REARM == 0.9
    assert said == [0, 1, 1, 1, 1, 1, 1, 2]
    assert notes[0][1] == "boat.towed_too_fast"


def _stove(w) -> None:
    """A shot amidships on her deck, the boats' share drawn (`combat.hits._deck_hit`)."""
    from types import SimpleNamespace

    from freesail.combat import hits

    class _Draw:
        def random(self):
            return 0.0

    keeper = SimpleNamespace(minute=[])
    hits._deck_hit(
        w.ship, keeper, None, None, None, 0.0, "starboard", 1.0, False, _Draw(), w.clock.tick
    )


def test_a_boat_towed_astern_stove_by_a_shot_is_cut_adrift_not_on_the_booms(tmp_path):
    """Nudges 76 and 77, item 3 and item 1: a boat towed astern was "stove on the booms by a
    shot" and stayed in tow; then, cut adrift, she was still sent ashore, laid out the kedge and
    was gone to. Stove where she tows (`combat.hits._deck_hit`, its draw the boats' as before),
    she fills and her painter is cut, and she is lost by the road a boat swamped or cut adrift
    takes (`boats.stove_in_tow`, `lose_boat`): in tow no longer, used by nobody, and said so.
    The hit's data carries `towed`. The probe as filed, her boat on deck, is stove on the booms
    as before, and not lost. Moved, old beside new (carried fault 682): old, she was lost and with
    her the use of the punt, `send the boat ashore`, `lay out a kedge` and `go to the boat` refused;
    new, the punt goes in her stead, and she is used by nobody as before."""
    said, data = {}, {}
    for towed in (True, False):
        w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=towed))
        assert ("boat_in_tow" in w.ship.extra) is towed
        n0 = len(w.log.all())
        _stove(w)
        w.run(2)
        stove = [e for e in w.log.all()[n0:] if e.kind == "boat.stove"]
        said[towed] = [e.text for e in stove]
        data[towed] = stove[0].data
        assert "boat_in_tow" not in w.ship.extra
        assert bool(w.dealings.boat.lost) is towed
        if towed:
            lost = [e.text for e in w.log.all()[n0:] if e.kind == "boat.lost"]
            assert lost == [
                "The boat stove by a shot as she towed astern, and cut adrift. A new one is the "
                "yard's."
            ]
            assert w.readings.words("boat").startswith("the boat lost: stove on the ")
            assert [b.id for b in B.boats_she_has(w.ship)] == ["punt"]
            assert w.submit("send the boat ashore").kind != "order.rejected"
            w.run(2)
            assert w.dealings.boat.away and w.dealings.boat.boat_id == "punt"
    assert said == {
        True: [
            "The boat is stove by a shot as she tows astern; she fills, and her painter is cut."
        ],
        False: ["The boat is stove on the booms by a shot."],
    }
    assert data == {True: {"boat": "boat", "towed": True}, False: {"boat": "boat"}}


def test_clearing_for_action_her_boat_lost_says_no_boat_out(tmp_path):
    """Nudge 77, item 1: `clear for action` said "The boats are out and towing astern" of a ship
    whose boat was stove and cut adrift. Her boat lost, the line says so (the tartane probe
    carries two, the other on the booms), in package 127's words of where her boats are."""
    sc = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=12.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=270.0,
        ship_speed_kn=5.0,
    )
    said = {}
    for stove in (True, False):
        w = make_world(7, _probe(tmp_path), sc)
        w.submit("set plain sail")
        w.run(600)
        if stove:
            _stove(w)
            w.run(2)
        n0 = len(w.log.all())
        assert w.submit("clear for action").kind == "order.accepted"
        w.run(900)
        said[stove] = [e.text for e in w.log.all()[n0:] if "the ship is clear" in e.text.lower()]
    assert said == {
        # old, "The punt griped fast on the booms; ...": the clearing hoists out the boat of her
        # heavy work, and that is the punt now (carried fault 682)
        True: [
            "The punt hoisted out and towing astern on her painter; the boat lost; the ship is "
            "clear."
        ],
        False: [
            "The punt griped fast on the booms; the boat towing astern on her painter; the ship "
            "is clear."
        ],
    }  # in package 127's words (the boats where they are); before it, "The rest of her boats
    # are out and towing astern, the boat lost; ..." and "The boats are out and towing astern;
    # ..." (nudge 83)


def test_of_two_boats_towed_each_is_in_tow_and_one_stove_leaves_the_other(tmp_path):
    """Nudge 77, item 4: two boats towed astern, each her own hull's drag on the ship; the one
    that is not the errands' boat stove by a shot leaves the tow, and the other stays in it, the
    ship's boat not lost."""
    import copy

    doc = tartane_probe_doc()
    doc["boats"][0]["towed"] = True
    second = copy.deepcopy(doc["boats"][0])
    second["id"] = "boat2"
    second["name"] = "the jolly boat"
    doc["boats"].append(second)
    w = at_anchor_in(CARRICK_ROAD, ship=str(write_ship(doc, tmp_path, "tartane-two")))
    assert len(w.ship.extra["boat_in_tow"]) == 2
    w.ship.extra.setdefault("boats_stove", []).append("boat2")
    w.run(2)
    assert len(w.ship.extra["boat_in_tow"]) == 1
    assert not w.dealings.boat.lost
    assert w.readings.words("boat") == "the boat towing astern on her painter"


# ---------------------------------------------------------------------------
# The third pass's changes on ships in the game (the lead's nudge 79): declared and pinned
# ---------------------------------------------------------------------------


def test_on_a_committed_ship_a_lost_boat_lays_out_no_kedge(tmp_path):
    """Nudge 79, the declaration: on every committed ship with a boat, `lay out a kedge` with her
    boat lost was taken, and the boat cut adrift hoisted out and laid it out (the frigate's launch:
    "Hoist out the launch; the kedge and a hawser into her.", the kedge let go 775 s on). Now it
    is refused at the order, as a lost boat is sent on no errand, in the errands' words: "...: the
    launch is lost: cut adrift on the 10th; a new one is the yard's" (the lead's reader at nudge
    86; the third pass's ended "cut adrift on the 10th"). Moved, old beside new (carried fault
    682): old, refused so with five boats on her booms; new, the largest of them lays it out, and
    the refusal is of a ship with no boat left."""
    w = at_anchor_in(CARRICK_ROAD)
    assert w.submit("cut the boat adrift").kind != "order.rejected"
    w.run(1)
    assert w.submit("lay out a kedge").kind != "order.rejected"
    w.run(2)
    assert w.dealings.boat.boat_id == "barge" and w.dealings.boat.errand == "laying out the kedge"
    w = at_anchor_in(CARRICK_ROAD)
    while B.boats_she_has(w.ship):
        B.lose_boat(w, w.own, "cut adrift")
    r = w.submit("lay out a kedge")
    assert r.kind == "order.rejected"
    assert r.text.startswith("Order not carried out ('lay out a kedge'): the launch is lost: ")
    assert r.text.endswith("; a new one is the yard's"), r.text


def test_on_a_committed_ship_clearing_for_action_with_her_boat_lost(tmp_path):
    """Nudge 79, the declaration: `clear for action` said "The boats are out and towing astern;
    the ship is clear." with her boat cut adrift. Now the boat lost is said, by her name, beside
    package 127's "griped fast on the booms" of the rest."""
    sc = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=270.0,
        ship_speed_kn=5.0,
    )
    w = make_world(7, "data/ships/brig.yaml", sc)
    w.submit("set plain sail")
    w.run(600)
    w.submit("cut the boat adrift")
    w.run(1)
    n0 = len(w.log.all())
    w.submit("clear for action")
    w.run(1200)
    said = [e.text for e in w.log.all()[n0:] if "the ship is clear" in e.text.lower()]
    # old, "The boats griped fast on the booms; the launch lost; ...": with the launch lost the
    # cutter is the boat hoisted out (carried fault 682)
    assert said == [
        "The cutter hoisted out and towing astern on her painter; the jolly boat griped fast on "
        "the booms; the launch lost; the ship is clear."
    ]
    # in package 127's words; before it, "The rest of her boats are out and towing astern, the
    # launch lost; the ship is clear." (nudge 83)


def _at_sea(path: str):
    return make_world(
        7,
        path,
        Scenario(
            wind_from_deg=0.0,
            wind_speed_kn=15.0,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=270.0,
            ship_speed_kn=5.0,
        ),
    )


def test_her_towed_boat_is_served_with_her_length_and_whether_she_is_in_tow_now(tmp_path):
    """What the client is served (the lead's nudge 88, item 1): the ship graph gives each boat
    her file tows astern, her id, name, `towed` key and length (her file's 15 ft, in metres as
    the graph is), and the snapshot whether she is in tow now, by `keep_in_tow`'s rule: in tow
    at sea, and not once stove by a shot or lost, as her drag leaves the ship then. Old: neither
    served a boat; she was in `ship.extra["boat_in_tow"]` alone.

    Moved, old beside new (the owner's T-h of 2026-12-05; Design-Package90-Boat.md §2.5, item 1:
    every ship's boat served, and her place): each snapshot entry carries her `place`, "in_tow",
    then "lost" once stove (cut adrift) or cut adrift by order, where it carried `id` and
    `in_tow` alone. Her boat on deck was served nothing, neither on the graph nor the snapshot;
    now she is served as every ship's boat is, `towed` false and her place "aboard".

    Moved again (carried fault 682): the boat cut adrift, the punt is the boat of her heavy work and
    is served beside the one lost, where the one lost was served alone."""
    w = _at_sea(_probe(tmp_path))
    boat = {"id": "boat", "name": "the boat", "towed": True, "length_m": 4.572}
    assert queries.ship_graph(w.ship)["boats"] == [boat]
    assert queries.snapshot(w)["boats"] == [{"id": "boat", "in_tow": True, "place": "in_tow"}]
    w.submit("set plain sail")
    w.run(60)
    assert "boat_in_tow" in w.ship.extra
    assert queries.snapshot(w)["boats"] == [{"id": "boat", "in_tow": True, "place": "in_tow"}]
    w.ship.extra["boats_stove"] = ("boat",)
    assert queries.snapshot(w)["boats"] == [{"id": "boat", "in_tow": False, "place": "lost"}]
    w.run(1)
    assert "boat_in_tow" not in w.ship.extra
    lost = _at_sea(_probe(tmp_path))
    assert lost.submit("cut the boat adrift").text.startswith("The boat cut adrift by order.")
    assert queries.snapshot(lost)["boats"] == [
        {"id": "boat", "in_tow": False, "place": "lost"},
        {"id": "punt", "in_tow": False, "place": "aboard"},
    ]
    graph = queries.ship_graph(lost.ship)["boats"]
    assert graph[0] == boat and [b["id"] for b in graph] == ["boat", "punt"]
    on_deck = _at_sea(_probe(tmp_path, towed=False))
    assert queries.ship_graph(on_deck.ship)["boats"] == [{**boat, "towed": False}]
    assert queries.snapshot(on_deck)["boats"] == [
        {"id": "boat", "in_tow": False, "place": "aboard"}
    ]  # old: "boats" in neither


@pytest.mark.parametrize("path", SHIP_FILES, ids=[p.stem for p in SHIP_FILES])
def test_no_committed_file_is_served_a_towed_boat_or_a_lateen_shifting(path):
    """The guard of the lead's nudge 88: no committed file starts with her boat in tow, so none is
    served a boat in tow on her graph or her snapshot; and none is served `shifting` on a sail at
    rest, the tartane's whole lateens set among them (the proof byte for byte, at rest and through
    a tack, a wear and a box off, is the report's).

    Moved, old beside new (the owner's B-1 of 2026-12-05: every ship starts with her boat aboard,
    the tartane's two files dropping `towed`): old, on the tartane's branch, her two files towed
    and were served her boat in tow (`SERVED_IN_TOW`, both ways); new, hers aboard as every ship's.

    Moved, old beside new (the owner's T-h of 2026-12-05; Design-Package90-Boat.md §2.5, item 1:
    every ship's boat served, and her place): old, none was served `boats` at all; new, every
    ship with a boat is served her one boat (the largest, which stands for all) on her graph,
    `towed` false, and on her snapshot, not in tow and "aboard". A boat's own file carries no
    boat and is served none, as before."""
    w = _at_sea(str(path))
    w.submit("set plain sail")
    w.run(30)
    snap = queries.snapshot(w)
    boat = B.errands_boat(w.ship)
    if boat is None:
        assert "boats" not in queries.ship_graph(w.ship) and "boats" not in snap
    else:
        (graph,) = queries.ship_graph(w.ship)["boats"]
        assert (graph["id"], graph["towed"]) == (boat.id, False)
        assert snap["boats"] == [{"id": boat.id, "in_tow": False, "place": "aboard"}]
    assert not any("shifting" in sl for sl in snap["sails"])


def test_cut_adrift_before_she_was_ever_sent_her_boat_is_in_tow_no_longer(tmp_path):
    """Found by the lead's nudge 88, item 1 (whether she is in tow now): her boat cut adrift (or
    swamped) at home, never sent on an errand, her `BoatState` names no boat, and `keep_in_tow`
    took none for gone. She was kept in tow, `boat_in_tow` kept and her drag on the ship, a boat
    lost towing astern. Now the state that names none stands for her errands' boat, as the
    dealings read it (`boats.errands_boat`): in tow no longer, her drag gone with her. Moved
    (carried fault 682): lost, she is named in her state, where it named none."""
    w = _at_sea(_probe(tmp_path))
    w.submit("set plain sail")
    w.run(60)
    assert "boat_in_tow" in w.ship.extra and w.dealings.boat.boat_id == ""
    w.submit("cut the boat adrift")
    w.run(1)
    assert w.dealings.boat.lost == "cut adrift" and w.dealings.boat.boat_id == "boat"
    assert "boat_in_tow" not in w.ship.extra


def test_a_towed_boat_belayed_as_she_is_hauled_alongside_is_said_in_the_tows_words(tmp_path):
    """The lead's nudge 104 (the tartane's report §18.8): `send the boat ashore` belayed as her
    towed boat is hauled up alongside said "the helm and the yards left as they stand at hoist
    out", of a boat never hoisted out, the runner naming the script's phase. Now in the tow's
    words (`SendBoatScript.left_words`), where the belay leaves her: veered astern again, in tow
    when her errand is stood down (nudge 107, item 5; "the boat hauling up alongside" before,
    true of the moment of the order). Her errand stood down on the tick after (the lead's nudge
    113, `Dealings._boat_kept`, kept each tick for a towed boat): in tow from that tick, and
    said "she is veered astern on her painter again", where it said "she is at the booms" 55 s
    on, served neither alongside nor in tow between. A boat on the booms belayed as she is
    hoisted out is said as before, at the booms, and so is every committed file's boat."""
    said = {}
    for towed in (True, False):
        where = tmp_path / ("towed" if towed else "on-deck")
        where.mkdir()
        w = at_anchor_in(CARRICK_ROAD, ship=_probe(where, towed=towed))
        assert w.submit("send the boat ashore").kind == "order.accepted"
        w.run(5)
        n0 = len(w.log.all())
        r = w.submit("belay that")
        assert r.kind == "work.belayed", r.text
        said[towed] = r.text
        w.tick()
        assert B.boats_in_tow_now(w) == ({"boat"} if towed else set())
        w.run(120)
        assert B.boats_in_tow_now(w) == ({"boat"} if towed else set())
        (down,) = [e for e in w.log.all()[n0:] if e.kind == "boat.stood_down"]
        where = "veered astern on her painter again" if towed else "at the booms"
        assert f"; she is {where}. Send her again when you please." in down.text, down.text
        assert (down.tick - w.log.all()[n0].tick == 1) is towed
    assert said == {
        True: "Belayed sending the boat; the helm and the yards left as they stand, the boat "
        "veered astern again on her painter.",
        False: "Belayed sending the boat; the helm and the yards left as they stand at hoist out.",
    }


# ---------------------------------------------------------------------------
# The boat between the booms and the tow, for every ship (the owner's T-h and B-1 to B-7 of
# 2026-12-05; docs/design/Design-Package90-Boat.md §2; the lead's nudge 170)
# ---------------------------------------------------------------------------

# Every committed ship with a boat: her errands' boat (one stands for all, the largest), the hull
# she is towed by (her own file: since 1 January 2027 every boat has one, and eleven of these rows
# were a stand-in's nearest her kind and length, B-2), and the most way she is hoisted out and
# towed with (that hull's hull speed, B-4), in knots
TOWED_BY = {
    "bilander": ("long_boat", "boat-launch-18", 5.7),
    "brig": ("launch", "boat-launch-25", 6.7),
    "coastguard-tartane": ("boat", "boat-yawl-16", 5.4),  # her own yawl's file (package 90)
    "corvette-20": ("launch", "boat-launch-28", 7.1),
    "cutter": ("boat", "boat-yawl-16", 5.4),
    "frigate-36": ("launch", "boat-launch-31", 7.5),
    "hermaphrodite-brig": ("long_boat", "boat-long-boat-22", 6.3),
    "lugger": ("boat", "boat-yawl-16", 5.4),
    "merchant-brig": ("long_boat", "boat-launch-20", 6.0),
    # package 90, the xebec's builder: her trader's yawl on its own file, as the tartane's
    "merchant-xebec": ("boat", "boat-launch-18", 5.7),
    "polacre": ("long_boat", "boat-launch-19", 5.8),  # her 19-ft launch (package 90)
    "polacre-of-war": ("long_boat", "boat-launch-24", 6.6),  # her 24-ft launch (package 90)
    "privateer-schooner": ("long_boat", "boat-long-boat-20", 6.0),
    "razee-44": ("launch", "boat-launch-33", 7.7),
    "seventy-four": ("launch", "boat-launch-31", 7.5),
    "sixty-four": ("launch", "boat-launch-33", 7.7),
    "smack": ("boat", "boat-yawl-11", 4.4),
    "tartane": ("boat", "boat-yawl-16", 5.4),  # her own yawl's file (package 90)
    "three-decker": ("launch", "boat-launch-31", 7.5),
    "topsail-schooner": ("long_boat", "boat-long-boat-20", 6.0),
    # package 90, the xebec's builder: the King's and the privateer's launch on its own file
    "xebec": ("launch", "boat-launch-25", 6.7),
}


@pytest.mark.parametrize("path", SHIP_FILES, ids=[p.stem for p in SHIP_FILES])
def test_every_ship_starts_with_her_boat_aboard_and_is_towed_by_her_own_hull_or_a_stand_in(path):
    """B-1: her boat starts griped on the booms (no committed file starts one in tow). B-2: she is
    towed by her own file, which every boat has (the owner, 1 January 2027; old: eleven had none,
    and were towed by the committed boat file nearest their kind and length, the shorter of two as
    near, the corvette's 28-ft launch on the 25-ft launch's file, as a boat of a game saved before
    it is still). B-4: she is hoisted out and towed with up to that hull's hull speed,
    the speed past which `_towed_too_fast` says she sheers: 6.7 knots for the brig's launch, 7.5
    for the frigate's, 5.4 for the cutter's and the lugger's yawl (and her two files' boat, on
    the same yawl's file). The polacre's two (package 90, her builder): her 19-ft and 24-ft
    launches, 5.8 and 6.6 knots (old: on the 25-ft launch's file, 6.7). The xebec's (package 90,
    her builder): her launch on the 25-ft launch's own file, 6.7 knots, and her trader's 18-ft
    long-boat, 5.7 (old: a 16-ft yawl, 5.4, which could not carry her kedge)."""
    ship = load_ship(path)
    boat = B.errands_boat(ship)
    if path.stem not in TOWED_BY:
        assert boat is None
        return
    assert not boat.towed
    hull = (boat.file or B.stand_in_file(boat)).removeprefix("data/ships/").removesuffix(".yaml")
    limit = round(B.tow_limit_ms(boat) / 0.514444, 1)
    assert (boat.id, hull, limit) == TOWED_BY[path.stem]


def test_veered_astern_she_is_in_tow_with_her_drag_and_hoisted_in_she_is_aboard_without_it(
    tmp_path,
):
    """The probe as filed, her boat on the booms, at anchor in Carrick Road, seed 7. Measured:
    `veer the boat astern` has her in tow 342 s on (hoisted out, then veered, the port's 300 s
    and 60 s by her hands), her hull the yawl's file and her drag on the ship, served in tow;
    `hoist in the boat` has her aboard 341 s on, her drag off at once and served aboard."""
    w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=False))
    assert w.readings.words("boat") == "the boat at the booms"
    t0, n0 = w.clock.tick, len(w.log.all())
    assert w.submit("veer the boat astern").kind == "order.accepted"
    w.run(400)
    lines = [(e.tick - t0, e.kind, e.text) for e in w.log.all()[n0:] if e.kind != "order.accepted"]
    assert [x for x in lines if x[1].startswith(("boat", "evolution"))] == [
        (1, "evolution.started", "Hoist out the boat and veer her astern on her painter."),
        (342, "boat.in_tow", "The boat veered astern on her painter."),
    ]
    (hull,) = w.ship.extra["boat_in_tow"]
    assert hull.wetted_area == load_ship("data/ships/boat-yawl-16.yaml").hull.wetted_area
    assert w.readings.words("boat") == "the boat towing astern on her painter"
    assert queries.snapshot(w)["boats"] == [{"id": "boat", "in_tow": True, "place": "in_tow"}]
    assert queries.ship_graph(w.ship)["boats"][0]["towed"] is True
    t0, n0 = w.clock.tick, len(w.log.all())
    assert w.submit("hoist in the boat").kind == "order.accepted"
    w.run(400)
    lines = [(e.tick - t0, e.kind, e.text) for e in w.log.all()[n0:] if e.kind != "order.accepted"]
    assert [x for x in lines if x[1].startswith(("boat", "evolution"))] == [
        (1, "evolution.started", "Haul the boat up alongside and hoist her in."),
        (341, "boat.in", "The boat hoisted in and griped on the booms."),
    ]
    assert "boat_in_tow" not in w.ship.extra
    assert w.readings.words("boat") == "the boat at the booms"
    assert queries.snapshot(w)["boats"] == [{"id": "boat", "in_tow": False, "place": "aboard"}]


def test_her_errands_start_from_where_she_is_and_bring_her_back_there(tmp_path):
    """`send the boat ashore` from the tow: hauled alongside (57 s), and veered astern on her
    painter again at the end, in tow; from the booms: hoisted out (291 s), and hoisted in at
    the end, aboard. Measured, seed 7, Carrick Road, the probe with her boat aboard: veered
    astern, sent ashore and home, hoisted in, and sent again."""
    w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=False))
    w.submit("veer the boat astern")
    w.run(400)
    w.submit("send the boat ashore")
    assert _phases(w)[:2] == [(1, "hauling alongside"), (57, "pulling for the shore")]
    assert B.errands_boat(w.ship).towed and "boat_in_tow" in w.ship.extra
    w.submit("hoist in the boat")
    w.run(400)
    w.submit("send the boat ashore")
    assert _phases(w)[:2] == [(1, "hoisting out"), (291, "pulling for the shore")]
    assert not B.errands_boat(w.ship).towed and "boat_in_tow" not in w.ship.extra


def test_the_two_orders_are_refused_in_words(tmp_path, monkeypatch):
    """Each refusal, at the order (the owner's B-4 to B-6): aboard already, towing already, the
    work in hand, more way than she is towed at (her yawl's 5.4 knots) or hauled alongside with
    (3 knots), a sea she would swamp in (a short sea, for a boat under twenty feet), away, lost
    with no other left her (carried fault 682; old, with the punt on the booms), and a ship with no
    boat."""
    from types import SimpleNamespace

    from freesail import units

    def said(w, order):
        r = w.submit(order)
        assert r.kind == "order.rejected", (order, r.text)
        return r.text.split("): ", 1)[1]

    short_sea = SimpleNamespace(reading=lambda: SimpleNamespace(state="short", words="a short sea"))
    w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=False))
    assert w.sea is None
    assert said(w, "hoist in the boat") == "The boat is aboard, griped on the booms."
    w.ship.dyn.u = units.knots_to_ms(6.0)
    assert said(w, "veer the boat astern") == (
        "She has 6.0 knots of way on her; the boat towed at more than 5.4 sheers about astern; "
        "shorten sail before she is hoisted out."
    )
    w.ship.dyn.u = 0.0
    monkeypatch.setattr(w, "sea", short_sea)  # Carrick Road keeps no sea of its own
    assert said(w, "veer the boat astern") == (
        "The boat would swamp astern in this sea (a short sea); wait for it to go down."
    )
    monkeypatch.setattr(w, "sea", None)
    assert w.submit("veer the boat astern").kind == "order.accepted"
    w.run(10)
    assert said(w, "veer the boat astern") == "The hands are veering the boat astern already."
    assert (
        said(w, "hoist in the boat") == "The hands are veering the boat astern; belay that first."
    )
    w.run(400)
    assert said(w, "hoist out the boat") == "The boat is towing astern on her painter already."
    w.ship.dyn.u = units.knots_to_ms(3.5)
    assert said(w, "hoist in the boat") == (
        "She has 3.5 knots of way on her; heave to or shorten sail before the boat is hauled "
        "alongside and hoisted in."
    )
    w.ship.dyn.u = 0.0
    monkeypatch.setattr(w, "sea", short_sea)
    assert said(w, "hoist in the boat") == (
        "Too much sea to hoist the boat in (a short sea); she would be stove against the side."
    )
    monkeypatch.setattr(w, "sea", None)
    w.submit("send the boat ashore")
    w.run(5)
    assert said(w, "hoist in the boat") == "The boat is away already."
    lost = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=False))
    lost.submit("cut the boat adrift")
    lost.run(1)
    B.lose_boat(lost, lost.own, "cut adrift")  # the punt
    text = said(lost, "veer the boat astern")
    assert text.startswith("The boat is lost: cut adrift on the ") and text.endswith(
        "; a new one is the yard's."
    )
    doc = tartane_probe_doc()
    doc["boats"] = []
    none = at_anchor_in(CARRICK_ROAD, ship=str(write_ship(doc, tmp_path, "tartane-no-boat")))
    for order in ("veer the boat astern", "hoist in the boat"):
        assert said(none, order) == "She carries no boat: the ship's file lists none."


def test_belayed_she_is_left_where_the_belay_finds_her(tmp_path):
    """`veer the boat astern` belayed while she is hoisted out leaves her on the booms; belayed
    as she is veered, in tow. `hoist in the boat` belayed leaves her veered astern again, in
    tow. Said in the boat's words."""
    said = {}
    for order, secs in (("veer the boat astern", 100), ("veer the boat astern", 300)):
        w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=False))
        w.submit(order)
        w.run(secs)
        r = w.submit("belay that")
        assert r.kind == "work.belayed", r.text
        w.run(2)
        said[secs] = (r.text, B.errands_boat(w.ship).towed, "boat_in_tow" in w.ship.extra)
    w.submit("hoist in the boat")
    w.run(100)
    r = w.submit("belay that")
    w.run(2)
    said["in"] = (r.text, B.errands_boat(w.ship).towed, "boat_in_tow" in w.ship.extra)
    assert said == {
        100: (
            "Belayed veering the boat astern; the helm and the yards left as they stand, the boat "
            "left on the booms.",
            False,
            False,
        ),
        300: (
            "Belayed veering the boat astern; the helm and the yards left as they stand, the boat "
            "veered astern on her painter.",
            True,
            True,
        ),
        "in": (
            "Belayed hoisting in the boat; the helm and the yards left as they stand, the boat "
            "veered astern on her painter again.",
            True,
            True,
        ),
    }


def test_a_checkpoint_either_side_keeps_where_she_is(tmp_path):
    """Her place is her `towed`, pickled with her ship's file while true: a copy of the world in
    tow sails on in tow with her drag, and one aboard sails on aboard."""
    w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=False))
    w.submit("veer the boat astern")
    w.run(400)
    copy = replay.trial_copy(w, raising=True)
    assert B.errands_boat(copy.ship).towed and "boat_in_tow" in copy.ship.extra
    copy.run(60)
    assert "boat_in_tow" in copy.ship.extra
    w.submit("hoist in the boat")
    w.run(400)
    copy = replay.trial_copy(w, raising=True)
    assert not B.errands_boat(copy.ship).towed
    copy.run(60)
    assert "boat_in_tow" not in copy.ship.extra


@pytest.mark.parametrize(
    "has_file, hers", [(True, "boat-launch-18"), (False, "boat-launch-25")], ids=("now", "before")
)
def test_a_boat_astern_drags_by_her_own_hull_and_with_no_file_by_a_stand_ins(has_file, hers):
    """The bilander's 18-ft long-boat veered astern: her drag is her own hull's. In a game saved
    before every boat had a file (1 January 2027) she has none, and it is the 25-ft launch's, the
    nearest to her there was (B-2): a boat filed since is no stand-in for her."""
    w = at_anchor_in(CARRICK_ROAD, ship="data/ships/bilander.yaml")
    if not has_file:
        (boat,) = w.ship.spec.boats
        boat.file = None
    w.submit("veer the boat astern")
    w.run(700)
    (hull,) = w.ship.extra["boat_in_tow"]
    assert hull.wetted_area == load_ship(f"data/ships/{hers}.yaml").hull.wetted_area


def test_hoist_out_the_boat_is_understood_and_veer_the_boat_is_still_the_cables():
    """Carried fault 69 (B-6): "hoist out the boat" was read as `set` and refused "There is no
    such part as the out in this ship"; it is `veer the boat astern`. `veer the boat` alone is
    the cable's, as before ("Veer how much?")."""
    from freesail.orders import grammar

    ship = load_ship("data/ships/brig.yaml")
    for words in ("hoist out the boat", "hoist the boat out", "tow the boat astern"):
        assert grammar.parse(ship, words).verb == "veer the boat astern", words
    for words in ("hoist the boat in", "take the boat aboard", "get the boat in"):
        assert grammar.parse(ship, words).verb == "hoist in the boat", words
    assert grammar.parse(ship, "veer the boat").verb == "veer cable"


def _cleared(path: str, kn: float, hove_to: bool) -> tuple[list[str], object]:
    """Today's twenty's measure of the boat (the lead's nudge 170): settled as nudge 160's scenes
    are (seed 7, the wind from the north at `kn`, steady, her head 292.5 at 5 kn, plain sail
    trimmed every two minutes after five, 900 s), then `heave to` and 900 s where asked, then
    `clear for action`, 1200 s. Her boats' line, and the world."""
    from datetime import datetime

    sc = Scenario(
        start_time=datetime(1805, 6, 12, 12, 0),
        wind_from_deg=0.0,
        wind_speed_kn=kn,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    w = make_world(7, path, sc)
    w.submit("set plain sail")
    for i in range(900):
        if i % 120 == 0 and i > 300:
            w.submit("trim sails")
        w.tick()
    if hove_to:
        w.submit("heave to")
        w.run(900)
    n0 = len(w.log.all())
    w.submit("clear for action")
    w.run(1200)
    return [e.text for e in w.log.all()[n0:] if "the ship is clear" in e.text], w


def test_clearing_for_action_tows_her_astern_up_to_her_towing_speed():
    """B-3 and B-4, on the brig, measured: in 25 kn under plain sail she makes 7.3 knots as her
    boats are cleared, more than her launch's 6.7, and the launch is left on the booms, said so;
    hove to in the same wind, the launch is hoisted out and towed astern, in the boats share's
    own time, her drag on. The rest stay griped on the booms."""
    under_sail, w = _cleared("data/ships/brig.yaml", 25.0, hove_to=False)
    assert under_sail == [
        "The launch left griped on the booms, too much way on her to hoist her out; the cutter "
        "and the jolly boat griped fast on the booms; the ship is clear."
    ]
    assert "boat_in_tow" not in w.ship.extra
    hove_to, w = _cleared("data/ships/brig.yaml", 25.0, hove_to=True)
    assert hove_to == [
        "The launch hoisted out and towing astern on her painter; the cutter and the jolly boat "
        "griped fast on the booms; the ship is clear."
    ]
    assert "boat_in_tow" in w.ship.extra


def test_clearing_for_action_in_a_sea_that_would_swamp_her_leaves_her_on_the_booms():
    """B-3: in a sea she would swamp in astern (a heavy sea, for a launch), clearing leaves her
    griped on the booms and says so. The brig at rest under bare poles, the sea kept, 25 kn: a
    heavy sea from the first tick."""
    w = make_world(
        7,
        "data/ships/brig.yaml",
        Scenario(
            sea=True,
            wind_from_deg=0.0,
            wind_speed_kn=25.0,
            ship_heading_deg=90.0,
            ship_speed_kn=0.0,
        ),
    )
    assert w.sea.reading().state == "heavy"
    n0 = len(w.log.all())
    w.submit("clear for action")
    w.run(900)
    said = [e.text for e in w.log.all()[n0:] if "the ship is clear" in e.text]
    assert said == [
        "The launch left griped on the booms, too much sea to hoist her out; the cutter and the "
        "jolly boat griped fast on the booms; the ship is clear."
    ]
    assert not B.errands_boat(w.ship).towed


def test_a_boat_stove_on_the_booms_is_not_hoisted_out_by_the_order_or_by_clearing():
    """A boat stove on the booms by a shot (`combat.hits`, `boats_stove`) would fill astern: the
    order is refused in words, and clearing for action leaves her on the booms with the rest, in
    the words of before the boat's build. The brig at anchor in Carrick Road, her launch stove."""
    w = at_anchor_in(CARRICK_ROAD, ship="data/ships/brig.yaml")
    w.ship.extra.setdefault("boats_stove", []).append("launch")
    r = w.submit("veer the boat astern")
    assert r.kind == "order.rejected"
    assert r.text.split("): ", 1)[1] == "The launch is stove by a shot; she would fill."
    n0 = len(w.log.all())
    w.submit("clear for action")
    w.run(1200)
    said = [e.text for e in w.log.all()[n0:] if "the ship is clear" in e.text]
    assert said == ["The boats griped fast on the booms; the ship is clear."]
    assert not B.errands_boat(w.ship).towed and "boat_in_tow" not in w.ship.extra


@pytest.mark.parametrize(
    "order", ["veer the boat astern", "hoist out the boat", "tow the boat astern"]
)
def test_with_sternway_on_her_the_boat_is_not_hoisted_out_and_with_headway_she_is(tmp_path, order):
    """The owner's B-8: a boat on her painter with the ship going astern rides up under her
    counter, so with sternway on the ship the order is refused, in words. The bound is the half
    knot at which her readings say she is making sternway (`B.STERNWAY_HOIST_OUT_KN`, the
    readings' `READING_SPEED_FLOOR_KN`): with 1.5 knots astern she is refused; with 0.4, which
    they call no way on, and with headway, she is hoisted out. The probe at anchor in Carrick
    Road."""
    from freesail import units
    from freesail.api.readings import READING_SPEED_FLOOR_KN

    assert B.STERNWAY_HOIST_OUT_KN == READING_SPEED_FLOOR_KN == 0.5
    w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=False))
    w.ship.dyn.u = units.knots_to_ms(-1.5)
    r = w.submit(order)
    assert r.kind == "order.rejected"
    assert r.text.split("): ", 1)[1] == (
        "She is making 1.5 knots of sternway; the boat veered astern would ride up under her "
        "counter; wait until she has headway."
    )
    assert not B.errands_boat(w.ship).towed
    for knots in (-0.4, 1.0):
        w = at_anchor_in(CARRICK_ROAD, ship=_probe(tmp_path, towed=False))
        w.ship.dyn.u = units.knots_to_ms(knots)
        assert w.submit(order).kind == "order.accepted", knots


def test_clearing_for_action_with_sternway_on_her_leaves_her_boat_on_the_booms_said_so():
    """The owner's B-8, on the lugger hove to in 25 kn (today's twenty's scene, measured): she
    makes 3.23 knots of sternway as her boats are cleared, and her boat, hoisted out and veered
    astern at 20afc0a5, stays griped on the booms and the line says why. Her path is the one of
    before the boat's build. Hove to with headway, the brig's launch is towed
    (`test_clearing_for_action_tows_her_astern_up_to_her_towing_speed`)."""
    said, w = _cleared("data/ships/lugger.yaml", 25.0, hove_to=True)
    assert said == [
        "The boat left griped on the booms, the ship making sternway; the ship is clear."
    ]
    assert not B.errands_boat(w.ship).towed and "boat_in_tow" not in w.ship.extra


BOAT_SHIPS = [p for p in SHIP_FILES if load_ship(str(p)).spec.boats]


@pytest.mark.parametrize("path", BOAT_SHIPS, ids=[p.stem for p in BOAT_SHIPS])
def test_each_ships_boats_are_understood_by_their_own_names_in_both_orders(path):
    """The owner's B-9: every form "the boat" takes in the two orders takes each of her boats'
    own names as the game names them ("hoist out the launch", "hoist in the long-boat", "veer
    the first cutter astern"): read as the order, never as `set`. At anchor in Carrick Road, a
    minute more riding to her cable (brought up, the three-decker falls back on it with 1.3
    knots of sternway, and B-8 holds her boat till she has none), her own boat (the largest,
    `B.errands_boat`) by her name works as "the boat" does: hoisted in, she is aboard already;
    hoisted out, the work begins. Another of hers is refused, the one that goes named; a boat
    she does not carry is none of hers."""
    from freesail.orders import grammar
    from freesail.orders.vocabulary import load_vocabulary

    vocab = load_vocabulary()
    ship = load_ship(str(path))
    for verb in ("veer the boat astern", "hoist in the boat"):
        forms = [verb, *vocab.verbs[verb].synonyms]
        forms = [f for f in forms if "the boat" in f]
        assert len(forms) == {"veer the boat astern": 5, "hoist in the boat": 6}[verb]
        for boat in ship.spec.boats:
            for form in forms:
                said = form.replace("the boat", boat.name)
                assert grammar.parse(ship, said).verb == verb, said
    mine = B.errands_boat(ship)
    others = [b for b in ship.spec.boats if b is not mine]
    w = at_anchor_in(CARRICK_ROAD, ship=str(path))
    w.run(60)

    def said(order):
        r = w.submit(order)
        assert r.kind == "order.rejected", (order, r.text)
        return r.text.split("): ", 1)[1]

    name = mine.name
    assert (
        said(f"hoist in {name}") == f"{name[:1].upper()}{name[1:]} is aboard, griped on the booms."
    )
    for other in others:
        # (and since every boat has a hull of her own, how she is had: 1 January 2027)
        assert said(f"veer {other.name} astern") == (
            f"{other.name[:1].upper()}{other.name[1:]} stays griped on the booms; {name} stands "
            f"for all her boats here, and 'go to {other.name}' takes her out manned."
        )
    if "gig" not in {b.kind for b in ship.spec.boats} | {b.name for b in ship.spec.boats}:
        assert (
            said("hoist out the gig")
            == f"She carries no gig; {name} stands for all her boats here."
        )
    assert w.submit(f"hoist out {name}").kind == "order.accepted"


def test_cut_the_boat_adrift_by_her_name_cuts_her_and_no_other_boat():
    """The owner's B-10: `cut the boat adrift` carried "cut the launch adrift" and "cut the cutter
    adrift" among its forms and read no name, so the brig's "cut the cutter adrift" cut her launch
    adrift. Now every form takes each of her boats' names (B-9's), and the boat she names is the
    one cut adrift: the one her state stands for (`B.state_boat`: her errands' boat, the launch).
    The brig at anchor in Carrick Road a minute more: "cut the cutter adrift" is refused and her
    launch is not lost; a boat she does not carry is refused; "cut the launch adrift" cuts her."""
    from freesail.orders import grammar
    from freesail.orders.vocabulary import load_vocabulary

    verb = "cut the boat adrift"
    forms = [f for f in (verb, *load_vocabulary().verbs[verb].synonyms) if "the boat" in f]
    assert len(forms) == 4
    for path in BOAT_SHIPS:
        ship = load_ship(str(path))
        for boat in ship.spec.boats:
            for form in forms:
                said = form.replace("the boat", boat.name)
                assert grammar.parse(ship, said).verb == verb, (path.stem, said)
    w0 = at_anchor_in(CARRICK_ROAD, ship="data/ships/brig.yaml")
    w0.run(60)
    assert B.state_boat(w0.own).id == "launch"
    for order, said in (
        (
            "cut the cutter adrift",
            "The cutter stays griped on the booms; the launch stands for all her boats here.",
        ),
        ("cast the gig adrift", "She carries no gig; the launch stands for all her boats here."),
    ):
        w = replay.trial_copy(w0, raising=True)
        r = w.submit(order)
        w.run(2)
        assert r.kind == "order.rejected" and r.text.split("): ", 1)[1] == said, r.text
        assert not w.dealings.boat.lost and w.readings.words("boat") == "the launch at the booms"
    w = replay.trial_copy(w0, raising=True)
    assert w.submit("cut the launch adrift").kind == "boat.lost"
    w.run(2)
    assert w.dealings.boat.lost == "cut adrift"
    assert w.readings.words("boat").startswith("the launch lost: cut adrift on the ")


def _in_hand(world) -> set[str]:
    """The scripts of the evolutions in hand, by their classes' names."""
    runner = world.ship.extra["evolutions"]
    return {type(i.script).__name__ for i in runner.instances if i.script is not None}


@pytest.mark.parametrize("order", ["veer the boat astern", "hoist in the boat"])
def test_a_checkpoint_taken_while_her_boat_is_hoisted_out_or_in_is_read_and_goes_on(
    tmp_path, order
):
    """The checkpoint list (`freesail/core/checkpoint_names.py`, written by its tool) holds the
    boat's scripts: `VeerBoatAsternScript`, `HoistInBoatScript` and `_BoatPlaceScript`, their
    base. The frigate of the naval cruise at anchor in the Sound, her launch two minutes into
    being hoisted out (or hoisted in from the tow) when the game is saved: the save is taken up
    by `--load` from its checkpoint, the order still in hand, and runs on to the same log as the
    game that was not saved, the boat in tow (or in). Old: the three names lacking from the list
    (truth 7-606, its kin), the checkpoint was refused and the save replayed from its journal."""
    from freesail.ui.server import prepare_game, server_parser

    args = server_parser().parse_args(["--scenario", "data/scenarios/naval-cruise.yaml"])
    world = prepare_game(args, say=lambda _line: None)
    world.run(60)
    if order == "hoist in the boat":
        assert world.submit("veer the boat astern").kind == "order.accepted"
        world.run(600)  # her launch in tow 425 s on
        assert "boat_in_tow" in world.ship.extra
    assert world.submit(order).kind == "order.accepted"
    world.run(120)
    script = "VeerBoatAsternScript" if order.startswith("veer") else "HoistInBoatScript"
    assert script in _in_hand(world)
    save = tmp_path / "mine.json"
    replay.save_to_file(world, save)
    args = server_parser().parse_args(["--load", str(save)])
    loaded = prepare_game(args, say=lambda _line: None)
    assert loaded.load_report.how == "checkpoint", loaded.load_report.checkpoint
    assert script in _in_hand(loaded)
    world.run(400)
    loaded.run(400)
    assert loaded.log.digest() == world.log.digest()
    done = "boat.in_tow" if order.startswith("veer") else "boat.in"
    assert [e.text for e in loaded.log.all() if e.kind == done]
