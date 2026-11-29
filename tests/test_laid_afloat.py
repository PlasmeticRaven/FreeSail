"""A hull laid up or taken up at her anchor is laid where she floats (fault 38 of today's ships;
the lead's nudges 125, 128 and 129; `freesail/world/regimes.py`, the berth): the truth beside
`tests/test_take_up_at_anchor.py`, which stands as it is.

- She is moved only if, laid where she is laid today, she would take the ground at the lowest
  of the tide anywhere on her swinging circle (`regimes.floats_on_her_circle`). A hull that
  floats there is laid there as before, byte for byte.
- Moved, she is laid at the nearest berth within a mile of the anchorage's mark with a fathom
  under her keel over her whole circle (`regimes.berth_for`), and the take-up lays her there
  dropped back to her scope, head to the stream, no way over the ground.
- Where there is no such berth, the world order that would lay her up there is refused in words
  true of the place, the scenario's ship is refused as it loads, and the business draws none of
  her there.

By the chart alone (the lead's nudge 133), every hull at each port of the four regions where the
world lays ships up, where a player may lay one up by the world order: laid at the mark, moved to
her berth, or refused in the words, each port's moves and refusals pinned and their counts.

The truth (the lead's nudges 128 and 133): hulls laid in ordinary and at the anchorage of the
ports where the world itself lays ships up (`data/nations.yaml`, `in_ordinary`), taken up, and
followed minute by minute through a tide: never aground; one anchor down and brought up, bitten by
the half hour and never dragging after, by the game's own judgement (`Anchor.dragging`); her
hawse within her scope of it. How far the anchor comes home as it bites, and at a snub after it
(today's anchor, `physics/anchor.py`, which the lead's nudge 128 shuts), is the proof's to
record and not this truth's to judge, but for a loose band against a walk (`WALKS_NO_FURTHER_M`,
the lead's nudge 135): the old test's band and its fixed ground, read over a tide, fail at hulls
laid as the trunk lays them (`docs/dev/TuningNotes.md`, fault 38).
Pared by the lead's rule (nudge 133), its cases are `TRUTH_CASES`: every hull the rule moves at
those ports, at both places; and of those it leaves at the mark as before, the least and the
greatest draught at each port, in ordinary. The rest are the proof's (the engine's report).
"""

from __future__ import annotations

import math
from pathlib import Path
from types import SimpleNamespace

import pytest

from freesail import units
from freesail.physics.anchor import hawse_position
from freesail.ship.parts import AnchorState, ground_tackle
from freesail.world import command, knowledge, regimes
from freesail.world import crews as K
from freesail.world.chart import load_chart
from freesail.world.geo import bearing_and_distance
from freesail.world.ports import load_port, port_files
from freesail.world.ships import DESCRIPTIONS
from freesail.world.tide import load_tide
from tests.test_ordnance import at_anchor_in
from tests.test_ship_changed import _wo
from tests.test_take_up_at_anchor import PLACES, _take_up

# one description for each hull file (the first that names it), as the old test plays them
RIGS: dict[str, str] = {}
for _words, _spec in DESCRIPTIONS.items():
    RIGS.setdefault(str(_spec["file"]), _words)
# the ports where the world lays ships up (`data/nations.yaml`, each nation's `in_ordinary`)
LAYING_UP_PORTS = ("brest", "cadiz", "ferrol", "lorient", "rochefort")
# a whole tide and more: thirteen hours (the lead's nudge 125)
THROUGH_A_TIDE_MIN = 13 * 60
# the anchor bites as she first rides to it (`Anchor.drag_m`); after this it is never dragging
BITTEN_BY_MIN = 30
# A guard against a walk, not a pin of the anchor's physics (the lead's nudges 135 and 137): from
# the half hour to the end of the tide the anchor comes home less than this in all, so that a hull
# that walks her anchor across the road does not pass for one that holds. At a snub today's anchor
# comes home some metres (`physics/anchor.py`, `cable_forces`; fault 40). The truth's ceiling is
# the lead's (nudge 137): six times the greatest its 24 cases come home (3.9 m, Brest's 74), room
# for another machine's arithmetic, and the old test's own figure. The proof's own, over every
# port, is 250 m (`tools/fault38_proof.py`; `docs/dev/TuningNotes.md`, fault 38).
WALKS_NO_FURTHER_M = 25.0
# The four regions' ports where the world lays ships up (channel-west, biscay-north,
# biscay-south, portugal: the regions of the ports in `in_ordinary`), each with the hulls the
# rule moves from the mark and those it refuses, by their files (the engine's list of nudge 128,
# accepted in nudge 129); every other hull lies at the mark as before. The three-decker's are
# her rows (the *Concepción*, on her branch), read where her file is.
REGION_PORTS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "brest": ((), ()),
    "dartmouth": (
        (
            "bilander",
            "brig",
            "corvette-20",
            "frigate-36",
            "hermaphrodite-brig",
            "merchant-brig",
            "privateer-schooner",
            "razee-44",
            "seventy-four",
            "sixty-four",
            "topsail-schooner",
        ),
        ("three-decker",),
    ),
    "falmouth": (
        ("corvette-20", "frigate-36", "razee-44", "seventy-four", "sixty-four", "three-decker"),
        (),
    ),
    "morlaix": (
        (
            "bilander",
            "brig",
            "corvette-20",
            "frigate-36",
            "merchant-brig",
            "privateer-schooner",
            "razee-44",
            "seventy-four",
            "sixty-four",
            "topsail-schooner",
        ),
        ("three-decker",),
    ),
    "plymouth": ((), ()),
    "roscoff": (("three-decker",), ()),
    "st-marys": ((), ()),
    "torbay": ((), ()),
    "la-rochelle": (("seventy-four", "sixty-four", "three-decker"), ()),
    "le-palais": ((), ()),
    "lorient": (("frigate-36", "razee-44", "seventy-four", "sixty-four", "three-decker"), ()),
    "paimboeuf": (
        ("brig", "corvette-20", "frigate-36", "merchant-brig"),
        ("razee-44", "seventy-four", "sixty-four", "three-decker"),
    ),
    "rochefort": (("razee-44", "seventy-four", "sixty-four", "three-decker"), ()),
    "corunna": (("three-decker",), ()),
    "ferrol": ((), ()),
    "royan": ((), ()),
    "santander": (
        ("corvette-20", "frigate-36"),
        ("razee-44", "seventy-four", "sixty-four", "three-decker"),
    ),
    "vigo": ((), ()),
    "cadiz": ((), ()),
    "lagos": ((), ()),
    "lisbon": (
        (
            "bilander",
            "brig",
            "corvette-20",
            "cutter",
            "frigate-36",
            "hermaphrodite-brig",
            "lugger",
            "merchant-brig",
            "privateer-schooner",
            "razee-44",
            "seventy-four",
            "sixty-four",
            "smack",
            "three-decker",
            "topsail-schooner",
        ),
        (),
    ),
    "oporto": (
        (
            "bilander",
            "brig",
            "corvette-20",
            "cutter",
            "frigate-36",
            "hermaphrodite-brig",
            "merchant-brig",
            "privateer-schooner",
            "razee-44",
            "seventy-four",
            "sixty-four",
            "three-decker",
            "topsail-schooner",
        ),
        (),
    ),
    "setubal": ((), ()),
}
# Over the 23 ports: today's fourteen hulls at the mark, moved and refused; and the
# three-decker's, where her file is (the engine's list of nudge 128)
BERTH_COUNTS = {"at the mark": 249, "moved": 67, "refused": 6}
THREE_DECKER_COUNTS = {"at the mark": 11, "moved": 8, "refused": 4}
# The hull files by their draught, the least first (`test_the_truth_s_cases_are_the_rule_s` holds
# it to their files): the least and the greatest at a mark are the truth's
BY_DRAUGHT = (
    "smack",
    "lugger",
    "cutter",
    "hermaphrodite-brig",
    "privateer-schooner",
    "topsail-schooner",
    "brig",
    "merchant-brig",
    "bilander",
    "corvette-20",
    "frigate-36",
    "razee-44",
    "sixty-four",
    "seventy-four",
    "three-decker",
)
STEMS: dict[str, str] = {Path(f).stem: words for f, words in RIGS.items()}


def _truth_cases() -> list[tuple[str, str, str]]:
    """(her words, the port, the place): the lead's rule of nudge 133."""
    cases = []
    for port_id in LAYING_UP_PORTS:
        moved, refused = REGION_PORTS[port_id]
        for stem in BY_DRAUGHT:
            if stem in moved and stem in STEMS:
                cases += [(STEMS[stem], port_id, place) for place in PLACES]
        at_mark = [s for s in BY_DRAUGHT if s in STEMS and s not in moved and s not in refused]
        for stem in dict.fromkeys((at_mark[0], at_mark[-1])):
            cases.append((STEMS[stem], port_id, "ordinary"))
    return cases


TRUTH_CASES = _truth_cases()


def _dm(pos) -> str:
    """A place in the world order's words, to a thousandth of a minute (two metres)."""

    def one(v: float, pos_word: str, neg_word: str) -> str:
        word = pos_word if v >= 0 else neg_word
        v = abs(v)
        d = int(v)
        return f"{d} {(v - d) * 60:06.3f} {word}"

    return f"{one(pos.lat_deg, 'N', 'S')} {one(pos.lon_deg, 'E', 'W')}"


def _port(port_id: str):
    return load_port(port_files()[port_id], load_chart("atlantic-east"))


def _at_the_port(port_id: str):
    """The player's cutter at anchor in the port's outer road, nobody woken but by the take-up."""
    road = _port(port_id).outer_road.position
    w = at_anchor_in(
        {"lat_deg": road.lat_deg, "lon_deg": road.lon_deg},
        chart="atlantic-east",
        ports=(port_id,),
    )
    w.crewed_settings = {"cap": 0}
    return w


def _put_on(w, words: str, port, at, name: str = "Lark"):
    """A ship of `words` put on the sea at `at`, bound for the port she lies in (her voyage
    ends there, as the old test's does), else for the place itself where the port's own track
    from there crosses the land (Lorient's from its mark)."""
    said = None
    for intent in (f"bound for {port.name}", f"bound for {_dm(at)}"):
        e = w.world_order(
            f'ship: a {words} "{name}" of Britain at {_dm(at)}, bound for {_dm(at)}, '
            f"intent: {intent} [reason: the test]",
            "the test",
        )
        if e.data.get("result") == "done":
            said = intent
            break
    assert said is not None, e.text
    return K.station_world(w, name)


def _asleep_at(port_id: str, words: str, place: str):
    """(the world, her vessel, her hull, the player's person, her port): a ship of `words`
    asleep at the port, given the player: in ordinary (laid up by the world order), or at the
    anchorage (put at its mark and brought to an anchor by the far order, her far captain taken
    off, as the old test lays her)."""
    w = _at_the_port(port_id)
    port = w.dealings.ports[port_id]
    mark = port.anchorage.position
    v, hull = _put_on(w, words, port, mark)
    if place == "ordinary":
        _wo(w, f'ship "Lark": in ordinary at {port.name}')
        assert v.brain is None
    else:
        e = hull.submit("come to an anchor", actor="the captain")
        assert e.kind == "ship.anchored", e.text
        v.brain = None
    w.run(60)
    assert not hull.awake and v.plan and v.plan[0][0] == "anchor"
    me = knowledge.players_person(w)
    command.give(w, v, me, by="the test")
    return w, v, hull, me, port


def _taken_up(w, hull, me, port):
    _take_up(w, hull, me)
    captain = getattr(hull, "captain", None)
    intent = getattr(captain, "intent", None)
    if intent is not None and intent.kind == "passage" and intent.destination != port.id:
        # bound for a place and not a port (Lorient: see `_put_on`), her voyage is ended where
        # she lies, as her captain ends one to a port's id on arriving (`captains.py`): a
        # passage to a place is sailed again when the tide serves, and nobody weighs her here
        intent.done = True


def _riding(ship):
    down = [a for a in ground_tackle(ship).anchors if a.state is AnchorState.DOWN]
    assert len(down) == 1, [(a.id, a.state.value) for a in ground_tackle(ship).anchors]
    a = down[0]
    hx, hy = hawse_position(ship)
    return a, math.hypot(hx - a.ground_x, hy - a.ground_y)


def _figures(words: str) -> regimes.BerthFigures:
    return regimes.figures_of_file(str(DESCRIPTIONS[words]["file"]))


# ---------------------------------------------------------------------------
# The rule
# ---------------------------------------------------------------------------


def test_a_hull_that_floats_at_the_mark_is_laid_up_at_it_as_before():
    """The cutter in ordinary at Falmouth: Carrick Road's mark floats her on her circle, so
    she lies at the mark itself and the order's reply is as it was."""
    w = _at_the_port("falmouth")
    port = w.dealings.ports["falmouth"]
    v, hull = _put_on(w, "cutter", port, port.outer_road.position)
    e = _wo(w, 'ship "Lark": in ordinary at Falmouth')
    assert v.position == port.anchorage.position
    assert e.text.endswith(
        "Lark laid up in ordinary at Falmouth: a hull at the anchorage, no company and no intent."
    ), e.text


@pytest.mark.parametrize(
    ("words", "metres"),
    [("frigate", 171), ("corvette", 154), ("seventy-four", 195), ("razee", 186)],
)
def test_a_hull_that_would_touch_on_her_swing_is_laid_up_at_her_berth(words, metres):
    """At Carrick Road's mark the frigate's and the corvette's circles, and the ships of the
    line's, reach the St Mawes side shoaler than they draw at the lowest of the tide: each is
    laid up at her berth, the nearest place with a fathom under her keel over her whole circle,
    and the reply says where it lies."""
    w = _at_the_port("falmouth")
    port = w.dealings.ports["falmouth"]
    mark = port.anchorage.position
    fig = _figures(words)
    assert not regimes.floats_on_her_circle(w.chart, w.tide, mark, fig)
    v, hull = _put_on(w, words, port, port.outer_road.position)
    e = _wo(w, 'ship "Lark": in ordinary at Falmouth')
    _, off = bearing_and_distance(mark, v.position)
    assert abs(off - metres) < 8.0, off
    assert regimes.floats_on_her_circle(
        w.chart, w.tide, v.position, fig, regimes.BERTH_UNDER_KEEL_M
    )
    assert "a hull at the anchorage, in her berth " in e.text, e.text
    assert "of its mark, no company and no intent" in e.text, e.text


def test_no_berth_within_a_mile_refuses_the_lay_up_in_words_and_changes_nothing():
    """At Paimboeuf no water within a mile of the anchorage's mark floats the 74 at low water
    with a fathom under her keel over her swing: the world order is refused saying so, and she
    is as she was."""
    w = _at_the_port("paimboeuf")
    port = w.dealings.ports["paimboeuf"]
    v, hull = _put_on(w, "seventy-four", port, port.outer_road.position)
    before = (v.position, v.regime, v.goal)
    e = w.world_order('ship "Lark": in ordinary at Paimboeuf [reason: the test]', "the test")
    assert e.data.get("result") != "done"
    feet = int(round(units.m_to_feet(_figures("seventy-four").draught_m)))
    assert e.text.endswith(
        f"Lark is not laid up at Paimboeuf: no water floats a ship of her draught, {feet} feet, "
        "at low water with a fathom under her keel over her swing within a mile of the mark of "
        f"{port.anchorage.name}."
    ), e.text
    assert (v.position, v.regime, v.goal) == before


def test_the_laid_up_berth_of_the_regions_frigates():
    """The business's frigates in ordinary (`data/nations.yaml`): at Brest, Rochefort, Ferrol
    and Cadiz the mark floats her; at Lorient her circle reaches four metres at low water, and
    she is laid ninety-odd metres off it."""
    w = _at_the_port("falmouth")
    frigate = str(DESCRIPTIONS["frigate"]["file"])
    for port_id in ("brest", "rochefort", "ferrol", "cadiz", "lorient"):
        port = _port(port_id)
        place, why = regimes.laid_up_berth(w, frigate, port)
        assert why == "" and place is not None
        _, off = bearing_and_distance(port.anchorage.position, place)
        if port_id == "lorient":
            assert 85.0 < off < 105.0, off
        else:
            assert place is port.anchorage.position, (port_id, off)


def test_the_business_draws_no_hull_in_ordinary_where_no_berth_floats_her(monkeypatch):
    """A nation's ship in ordinary at a port whose anchorage has no berth for her is not drawn
    there (the lead's nudge 128); one that has is drawn at her berth."""
    from freesail.world.business import Business

    w = _at_the_port("paimboeuf")
    entries = [
        {"port": "paimboeuf", "description": "seventy-four"},
        {"port": "paimboeuf", "description": "frigate"},
    ]
    monkeypatch.setattr(
        Business,
        "_naval",
        lambda self, nation: {"in_ordinary": entries if nation == "france" else []},
    )
    business = w.business if getattr(w, "business", None) is not None else Business(w, 1.0)
    monkeypatch.setattr(business, "inside", lambda pos: True)
    before = {v.id for v in w.sea_vessels.vessels}
    business._in_ordinary()
    drawn = [v for v in w.sea_vessels.vessels if v.id not in before]
    assert [v.description for v in drawn] == ["frigate"], [v.description for v in drawn]
    place, _ = regimes.laid_up_berth(
        w, str(DESCRIPTIONS["frigate"]["file"]), w.dealings.ports["paimboeuf"]
    )
    assert drawn[0].position == place


def test_the_scenario_s_ship_in_ordinary_with_no_berth_is_refused_as_it_loads():
    from freesail.world.ships import vessel_from_spec

    w = _at_the_port("paimboeuf")
    port = w.dealings.ports["paimboeuf"]
    spec = {
        "id": "x",
        "description": "seventy-four",
        "name": "Lark",
        "nation": "france",
        "position": _dm(port.anchorage.position),
        "regime": "in ordinary",
    }
    with pytest.raises(ValueError) as refused:
        vessel_from_spec(w, spec, w.vessels.serial)
    assert str(refused.value) == (
        "'Lark' in ordinary at Paimboeuf: no water floats a ship of her draught, 21 feet, at low "
        "water with a fathom under her keel over her swing within a mile of the mark of "
        f"{port.anchorage.name}"
    ), str(refused.value)


def test_a_hull_at_the_mark_that_would_touch_is_taken_up_at_her_berth_riding():
    """The 74 brought to an anchor at Carrick Road's mark by the far order: taken up, she is
    laid at her berth, her anchor on the ground there, dropped back to her scope head to the
    stream, no way over the ground; her log says where."""
    from freesail.evolutions.scripts import _ground_speed
    from freesail.physics.integrate import water_velocity

    w, v, hull, me, port = _asleep_at("falmouth", "seventy-four", "an anchorage")
    mark = port.anchorage.position
    assert bearing_and_distance(mark, v.position)[1] < 2.0
    n = len(list(hull.log))
    _taken_up(w, hull, me, port)
    ship = hull.ship
    a, off = _riding(ship)
    berth = regimes.berth_for(w.chart, w.tide, mark, regimes.figures_of_ship(ship, a))
    assert berth is not None and berth is not mark
    ground = hull.place_of_plane(a.ground_x, a.ground_y)
    assert bearing_and_distance(berth, ground)[1] < 1.0
    depth = a.depth_m
    assert abs(off - math.sqrt(a.scope_m**2 - depth**2)) < 0.5 and a.brought_up
    wx, wy = water_velocity(ship)
    if math.hypot(wx, wy) >= command.RIDES_TO_THE_STREAM_MS:
        # her head to the stream
        toward = math.degrees(math.atan2(-wx, -wy)) % 360.0
        head = math.degrees(ship.dyn.heading) % 360.0
        assert abs((head - toward + 180.0) % 360.0 - 180.0) < 1.0, (head, toward)
    assert _ground_speed(ship) < 1e-6
    said = [x.text for x in list(hull.log)[n:] if x.kind == "ship.berth"]
    assert len(said) == 1, said
    assert said[0].startswith(
        "She is laid at her berth, where she floats at low water as she swings: "
    ), said
    assert said[0].endswith(" of the mark of Carrick Road."), said


def test_a_hull_that_floats_where_she_lies_is_taken_up_there_as_before():
    """The cutter at Carrick Road's mark: laid at her anchor under her, as the take-up laid
    her before (no berth line, her place unchanged)."""
    w, v, hull, me, port = _asleep_at("falmouth", "cutter", "an anchorage")
    before = v.position
    n = len(list(hull.log))
    _taken_up(w, hull, me, port)
    assert hull.position == before
    assert not [x for x in list(hull.log)[n:] if x.kind in ("ship.berth", "ship.no_berth")]


def test_a_hull_with_no_berth_within_a_mile_is_taken_up_where_she_lies_with_her_line():
    """The 74 brought to an anchor at Paimboeuf's mark (no lay-up can put her there, but the
    far order anchors where she is): no berth within a mile floats her, so she is laid where
    she lies, and her log says she will take the ground as the tide falls."""
    w, v, hull, me, port = _asleep_at("paimboeuf", "seventy-four", "an anchorage")
    before = v.position
    n = len(list(hull.log))
    _taken_up(w, hull, me, port)
    assert hull.position == before
    said = [x.text for x in list(hull.log)[n:] if x.kind == "ship.no_berth"]
    assert said == [
        "She is laid where she lies, and will take the ground as the tide falls: no berth floats "
        f"her at low water as she swings within a mile of the mark of {port.anchorage.name}."
    ], said


def test_the_berth_s_words():
    from freesail.world.geo import Position

    mark = Position(50.0, -5.0)
    assert regimes.berth_words(mark, mark.advanced(0.0, 185.2)) == "a cable N of its mark"
    assert (
        regimes.berth_words(mark, mark.advanced(-280.0, 0.0)) == "a cable and a half W of its mark"
    )
    assert (
        regimes.berth_words(mark, mark.advanced(0.0, -470.0))
        == "two cables and a half S of its mark"
    )
    assert (
        regimes.berth_words(mark, mark.advanced(40.0, 0.0), "the mark")
        == "half a cable E of the mark"
    )
    # a point by its own name, "W by S" whole (not its first word)
    toward = math.radians(255.0)
    assert (
        regimes.berth_words(mark, mark.advanced(171.0 * math.sin(toward), 171.0 * math.cos(toward)))
        == "a cable W by S of its mark"
    )


# ---------------------------------------------------------------------------
# By the chart alone: every hull at every port of the four regions
# ---------------------------------------------------------------------------


def _refusal(fig: regimes.BerthFigures, port) -> str:
    feet = int(round(units.m_to_feet(fig.draught_m)))
    return (
        f"no water floats a ship of her draught, {feet} feet, at low water with a fathom under "
        f"her keel over her swing within a mile of the mark of {port.anchorage.name}"
    )


@pytest.mark.parametrize("port_id", sorted(REGION_PORTS))
def test_the_berth_by_the_chart_alone_at_each_port_of_the_four_regions(port_id):
    """Each hull laid up at the port by the world order (`regimes.laid_up_berth`, no tick): at
    the mark where she floats on her circle there; else at her berth within a mile of it, a
    fathom under her keel over her whole circle at the lowest of the tide; else refused in the
    words (the lead's nudge 133). The port's moves and refusals are `REGION_PORTS`'."""
    world = SimpleNamespace(chart=load_chart("atlantic-east"), tide=load_tide())
    port = _port(port_id)
    mark = port.anchorage.position
    moved, refused = REGION_PORTS[port_id]
    assert set(moved) | set(refused) <= set(STEMS) | {"three-decker"}
    for ship_file in RIGS:
        stem = Path(ship_file).stem
        fig = regimes.figures_of_file(ship_file)
        place, why = regimes.laid_up_berth(world, ship_file, port)
        if stem in refused:
            assert place is None and why == _refusal(fig, port), (stem, why)
            continue
        assert why == "", (stem, why)
        if stem in moved:
            assert not regimes.floats_on_her_circle(world.chart, world.tide, mark, fig), stem
            assert place is not mark, stem
            assert bearing_and_distance(mark, place)[1] <= regimes.BERTH_SEARCH_M, stem
            assert regimes.floats_on_her_circle(
                world.chart, world.tide, place, fig, regimes.BERTH_UNDER_KEEL_M
            ), stem
        else:
            assert place is mark, (stem, bearing_and_distance(mark, place)[1])


def test_the_berth_counts_over_the_four_regions():
    """So many hulls at the mark, so many moved and so many refused over the 23 ports (the
    engine's list of nudge 128), the refusals by name in `REGION_PORTS`."""
    counts = {"at the mark": 0, "moved": 0, "refused": 0}
    for moved, refused in REGION_PORTS.values():
        for stem in STEMS:
            key = "refused" if stem in refused else "moved" if stem in moved else "at the mark"
            counts[key] += 1
    want = dict(BERTH_COUNTS)
    if "three-decker" in STEMS:
        want = {k: v + THREE_DECKER_COUNTS[k] for k, v in want.items()}
    assert counts == want, counts
    assert sum(counts.values()) == len(REGION_PORTS) * len(STEMS)


def test_the_truth_s_cases_are_the_rule_s():
    """The truth's cases are the lead's rule (nudge 133): `BY_DRAUGHT` holds the files in the
    order of their draughts, and `REGION_PORTS` at the five ports is the chart's."""
    draughts = [regimes.figures_of_file(f).draught_m for f in RIGS]
    order = sorted(STEMS, key=BY_DRAUGHT.index)
    by_file = {Path(f).stem: regimes.figures_of_file(f).draught_m for f in RIGS}
    assert [by_file[s] for s in order] == sorted(draughts)
    world = SimpleNamespace(chart=load_chart("atlantic-east"), tide=load_tide())
    for port_id in LAYING_UP_PORTS:
        mark = _port(port_id).anchorage.position
        moved = {
            Path(f).stem
            for f in RIGS
            if not regimes.floats_on_her_circle(
                world.chart, world.tide, mark, regimes.figures_of_file(f)
            )
        }
        assert moved == set(REGION_PORTS[port_id][0]) & set(STEMS), (port_id, moved)
    assert len(TRUTH_CASES) == len(set(TRUTH_CASES))


# ---------------------------------------------------------------------------
# The truth: through a tide
# ---------------------------------------------------------------------------


@pytest.mark.slow
@pytest.mark.parametrize(("words", "port_id", "place"), TRUTH_CASES)
def test_truth_a_hull_laid_up_or_taken_up_at_her_anchor_rides_afloat_through_a_tide(
    words, port_id, place
):
    w, v, hull, me, port = _asleep_at(port_id, words, place)
    _taken_up(w, hull, me, port)
    ship = hull.ship
    a, _ = _riding(ship)
    came_home_m, last = 0.0, None
    for minute in range(1, THROUGH_A_TIDE_MIN + 1):
        w.run(60)
        assert not ship.extra.get("aground"), (minute, hull.position)
        b, off = _riding(ship)
        assert b is a and a.brought_up, minute
        assert off <= a.scope_m + 1.0, (minute, off, a.scope_m)
        if minute > BITTEN_BY_MIN:
            assert not a.dragging, (minute, a.drag_m)
            came_home_m += math.dist((a.ground_x, a.ground_y), last)
            assert came_home_m < WALKS_NO_FURTHER_M, (minute, came_home_m)
        if minute >= BITTEN_BY_MIN:
            last = (a.ground_x, a.ground_y)
