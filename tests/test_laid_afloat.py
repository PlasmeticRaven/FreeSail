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
greatest draught at each port, in ordinary. A ship's joining takes no case from the hulls before
her (the lead's nudge 150): the least and the greatest are taken among them as well as among all
(`JOINED`). The rest are the proof's (the engine's report).
"""

from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from freesail import units
from freesail.physics.anchor import hawse_position
from freesail.ship.parts import AnchorState, ground_tackle
from freesail.world import command, knowledge, regimes
from freesail.world import crews as K
from freesail.world.chart import load_chart
from freesail.world.geo import Position, bearing_and_distance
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
# her rows (the *Concepción*, on her branch), read where her file is. The tartane's two files
# are her rows (package 90, the tartane's builder), read where her files are: moved at Lisbon
# and Oporto alone, the trader 105 m and 561 m from the mark, for her 18.47 m swings a wider
# circle than the cutter's 15.2 at a draught between the lugger's and the cutter's. The polacre's
# two files are her rows (package 90, her builder), read where her files are: one hull, the trader
# at 3.42 m and the polacre of war floating lighter at 3.14 m (the owner's P-6), each moved at
# Morlaix, Lisbon and Oporto and at the mark elsewhere: the trader 60, 115 and 621 m from the
# mark, the polacre of war 50, 115 and 613 m (old: at 3.42 m, the trader's; and at Dartmouth 654
# and 643 m, before package 147 put the Dart in its bed).
# The xebec's two files are her rows (package 90, the xebec's builder), read where her files are:
# one hull and one draught, 3.10 m, between the cutter's and the polacre of war's, both moved at
# Morlaix 61 m, Lisbon 125 m and Oporto 623 m from the mark (measured by the rule; and Dartmouth
# 667 m, before package 147), and refused nowhere.
REGION_PORTS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "brest": ((), ()),
    # package 147 (carried fault 266): the anchorage in the middle of the river and in ten fathoms.
    # Before, on the side of Kingswear's hill, fifteen of these were moved, the xebec 667 m, and the
    # three-decker refused
    "dartmouth": ((), ()),
    # package 147 (carried fault 305): Carrick Road's mark in the channel, in sixteen fathoms.
    # Before, in twelve on the St Mawes side (`SHOAL_MARK`), the corvette and the five greater
    # were moved; the three-decker alone is now, 265 m
    "falmouth": (("three-decker",), ()),
    "morlaix": (
        (
            "bilander",
            "brig",
            "corvette-20",
            "frigate-36",
            "hermaphrodite-brig",
            "merchant-brig",
            "merchant-xebec",
            "polacre",
            "polacre-of-war",
            "privateer-schooner",
            "razee-44",
            "seventy-four",
            "sixty-four",
            "topsail-schooner",
            "xebec",
        ),
        ("three-decker",),
    ),
    "plymouth": ((), ()),
    # package 147, step 4 (fault 130, the road's three brasses taken to the datum: 6.2 m there
    # before, 3.6 now): the frigate and the ships of the line are laid in the channel west of
    # the road, in 8.4 m; the three-decker alone was moved before
    "roscoff": (
        ("frigate-36", "razee-44", "seventy-four", "sixty-four", "three-decker"),
        (),
    ),
    "st-marys": ((), ()),
    "torbay": ((), ()),
    "la-rochelle": (("seventy-four", "sixty-four", "three-decker"), ()),
    "le-palais": ((), ()),
    "lorient": (("frigate-36", "razee-44", "seventy-four", "sixty-four", "three-decker"), ()),
    "paimboeuf": (
        ("bilander", "brig", "corvette-20", "frigate-36", "merchant-brig"),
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
    # package 147 (carried fault 352): the road at the castle of Belém, two cables and three
    # quarters off the shore. Before, 15 m off the north shore, all twenty-one were moved
    "lisbon": ((), ()),
    "oporto": (
        (
            "bilander",
            "brig",
            "coastguard-tartane",
            "corvette-20",
            "cutter",
            "frigate-36",
            "hermaphrodite-brig",
            "merchant-brig",
            "merchant-xebec",
            "polacre",
            "polacre-of-war",
            "privateer-schooner",
            "razee-44",
            "seventy-four",
            "sixty-four",
            "tartane",
            "three-decker",
            "topsail-schooner",
            "xebec",
        ),
        (),
    ),
    "setubal": ((), ()),
}
# Over the 23 ports: today's fourteen hulls at the mark, moved and refused; and the
# three-decker's, where her file is (the engine's list of nudge 128)
# package 147, step 4: Roscoff's frigate, razee, 64 and 74 (above), 247 and 69 before; and since
# the Dart is in its own bed Dartmouth's eleven at the mark, 243 and 73 before, and the
# three-decker, 11 and 4 refused before
# and since the road of Belém stands in its own water (carried fault 352), Lisbon's fourteen, 254
# and 62 before; the three-decker there, 12 and 8 before
# and since Carrick Road's mark stands in the channel (carried fault 305), Falmouth's fourteen, 268
# and 48 before
BERTH_COUNTS = {"at the mark": 273, "moved": 43, "refused": 6}
THREE_DECKER_COUNTS = {"at the mark": 13, "moved": 7, "refused": 3}
# and the tartane's two, where her files are: moved at Oporto, at the mark at the other 22 ports
# (package 90, the tartane's builder; measured by the rule; at Lisbon too before package 147's
# carried fault 352, 42 and 4)
TARTANE_COUNTS = {"at the mark": 44, "moved": 2, "refused": 0}
# and the xebec's two, where her files are: moved at Morlaix and Oporto, at the mark at
# the other 21 ports (package 90, the xebec's builder; measured by the rule; at Dartmouth and at
# Lisbon too before package 147, 38 and 8)
XEBEC_COUNTS = {"at the mark": 42, "moved": 4, "refused": 0}
# and the polacre's two, where her files are: moved at Morlaix and Oporto, at the mark
# at the other 21 ports (package 90, her builder; measured by the rule; at Dartmouth and at Lisbon
# too before package 147, 38 and 8)
POLACRE_COUNTS = {"at the mark": 42, "moved": 4, "refused": 0}
# The hull files by their draught, the least first (`test_the_truth_s_cases_are_the_rule_s` holds
# it to their files): the least and the greatest at a mark are the truth's
BY_DRAUGHT = (
    "smack",
    "lugger",
    "coastguard-tartane",
    "tartane",
    "cutter",
    "merchant-xebec",
    "xebec",
    "polacre-of-war",
    "hermaphrodite-brig",
    "privateer-schooner",
    "topsail-schooner",
    "polacre",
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
# The hull files joined since the rule (nudge 133), in the order they joined. A ship's joining
# takes no case from the hulls before her (the lead's nudge 150): at each port the least and the
# greatest draught at the mark are taken among the hulls before each joining, and among them all.
# The tartane's two files join together, after the three-decker: the trader, then the guarda-costa
# (package 90, the tartane's builder; old: the three-decker alone). One hull and one draught, they
# take no case, in either order, and none is lost (measured: docs/dev/TuningNotes.md). The
# polacre's two join after them, the trader, then the polacre of war (package 90, her builder;
# old: the three-decker's and the tartane's): at the mark at the five ports, each at a draught
# between, they take no case and none is lost (measured: docs/dev/TuningNotes.md). The xebec's
# two join together after hers, the King's, then the trader (package 90, the xebec's builder;
# old: the three-decker's, the tartane's two and the polacre's two): one hull and one draught, at
# the mark at the five ports at a draught between their least and their greatest, they take no
# case and none is lost (measured: docs/dev/TuningNotes.md)
JOINED = (
    "three-decker",
    "tartane",
    "coastguard-tartane",
    "polacre",
    "polacre-of-war",
    "xebec",
    "merchant-xebec",
)
# The cases a joining would have taken, kept by name (nudge 150): the *Concepción*'s, where she
# lies at the mark the deepest, would have taken the seventy-four's at three ports
KEPT_BY_NAME = (
    ("seventy-four", "brest", "ordinary"),
    ("seventy-four", "cadiz", "ordinary"),
    ("seventy-four", "ferrol", "ordinary"),
)


def _truth_cases() -> list[tuple[str, str, str]]:
    """(her words, the port, the place): the lead's rule of nudge 133, and of nudge 150 for the
    hulls joined since (`JOINED`)."""
    cases = []
    for port_id in LAYING_UP_PORTS:
        moved, refused = REGION_PORTS[port_id]
        for stem in BY_DRAUGHT:
            if stem in moved and stem in STEMS:
                cases += [(STEMS[stem], port_id, place) for place in PLACES]
        at_mark = [s for s in BY_DRAUGHT if s in STEMS and s not in moved and s not in refused]
        ends: list[str] = []
        for k in range(len(JOINED) + 1):
            before = [s for s in at_mark if s not in JOINED[k:]]
            ends += [before[0], before[-1]] if before else []
        for stem in dict.fromkeys(ends):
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


# Carrick Road's mark as it stood until package 147's carried fault 305, on the St Mawes side: the
# circles of the corvette and of every greater ship reach ground there shoaler than they draw. The
# road's mark is in the channel now and floats all but the three-decker (`REGION_PORTS`); the made
# cases of a mark where she would touch keep the old one
SHOAL_MARK = Position(50.16307, -5.03453)


def _at_the_port(port_id: str, mark: Position | None = None):
    """The player's cutter at anchor in the port's outer road, nobody woken but by the take-up;
    with `mark`, a made case: the anchorage's mark put there."""
    road = _port(port_id).outer_road.position
    w = at_anchor_in(
        {"lat_deg": road.lat_deg, "lon_deg": road.lon_deg},
        chart="atlantic-east",
        ports=(port_id,),
    )
    w.crewed_settings = {"cap": 0}
    if mark is not None:
        port = w.dealings.ports[port_id]
        port.anchorage = replace(port.anchorage, position=mark)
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


def _asleep_at(port_id: str, words: str, place: str, at_mark: Position | None = None):
    """(the world, her vessel, her hull, the player's person, her port): a ship of `words`
    asleep at the port, given the player: in ordinary (laid up by the world order), or at the
    anchorage (put at its mark and brought to an anchor by the far order, her far captain taken
    off, as the old test lays her). With `at_mark` the anchorage's mark is put there."""
    w = _at_the_port(port_id, at_mark)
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
    [("frigate", 172), ("corvette", 158), ("seventy-four", 194), ("razee", 187)],
)
def test_a_hull_that_would_touch_on_her_swing_is_laid_up_at_her_berth(words, metres):
    """A made case, Carrick Road's mark where it stood before (`SHOAL_MARK`): the frigate's and
    the corvette's circles there, and the ships of the line's, reach the St Mawes side shoaler
    than they draw at the lowest of the tide: each is laid up at her berth, the nearest place with
    a fathom under her keel over her whole circle, and the reply says where it lies."""
    w = _at_the_port("falmouth", SHOAL_MARK)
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
    """The 74 brought to an anchor by the far order at Carrick Road's mark where it stood before
    (`SHOAL_MARK`, a made case): taken up, she is laid at her berth, her anchor on the ground
    there, dropped back to her scope head to the stream, no way over the ground; her log says
    where."""
    from freesail.evolutions.scripts import _ground_speed
    from freesail.physics.integrate import water_velocity

    w, v, hull, me, port = _asleep_at("falmouth", "seventy-four", "an anchorage", SHOAL_MARK)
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


# The tests' own reading of a circle (the lead's nudge 139, item 2), made another way than the
# rule's (`regimes.least_over_circle`, every row and column of the chart's cells and the rim in
# chords): by bearing and distance from its centre, rings every `OWN_STEP_M` out to the radius and
# the radius itself, and on each a depth every `OWN_STEP_M` of arc, each by `Chart.depth_at`
OWN_STEP_M = 3.0


def _own_least(chart, centre, radius_m: float) -> float:
    """The least depth at the datum the tests' own reading finds over the disc (inf where the
    chart has none there)."""
    least = math.inf
    rings = [k * OWN_STEP_M for k in range(int(radius_m // OWN_STEP_M) + 1)] + [radius_m]
    for rho in rings:
        n = max(1, int(math.ceil(2.0 * math.pi * rho / OWN_STEP_M)))
        for i in range(n):
            a = 2.0 * math.pi * i / n
            d = chart.depth_at(centre.advanced(rho * math.sin(a), rho * math.cos(a)))
            if d is not None:
                least = min(least, float(d))
    return least


def _own_radius(chart, tide, centre, fig) -> tuple[float, float, float]:
    """(her circle's radius, the lowest of the tide, the highest) about `centre`."""
    low, high = regimes.tide_span(tide, centre)
    return regimes.swinging_circle_m(float(chart.depth_at(centre)), low, high, fig), low, high


def _own_dangers(chart, centre, radius_m: float, low: float, need: float) -> list:
    """The charted dangers the tests read within reach of the circle whose head leaves under
    `need` over it at the lowest of the tide."""
    out = []
    for f in chart.dangers_about(centre, radius_m + 2000.0):
        head = f.head_above_datum_m()
        if head is None or low - head >= need:
            continue
        _, off = bearing_and_distance(centre, f.position)
        if off <= radius_m + max(float(f.extent_m), units.CABLE):
            out.append(f)
    return out


def _floats_by_own_reading(chart, tide, centre, fig, margin_m: float) -> bool:
    r, low, _ = _own_radius(chart, tide, centre, fig)
    need = fig.draught_m + margin_m
    return _own_least(chart, centre, r) + low >= need and not _own_dangers(
        chart, centre, r, low, need
    )


def _touches_by_own_reading(chart, tide, mark, fig) -> bool:
    """The rule's place where she would touch on her circle at the mark, read by the tests: within
    her circle by their own distance, and her draught short there by their own depth, or under a
    danger's head."""
    water, where = regimes.on_her_circle(chart, tide, mark, fig)
    r, low, _ = _own_radius(chart, tide, mark, fig)
    _, off = bearing_and_distance(mark, where)
    under = _own_dangers(chart, mark, r, low, fig.draught_m)
    d = chart.depth_at(where)
    return water < 0.0 and (
        any(f.position == where for f in under)
        or (off <= r + 1.0 and d is not None and float(d) + low < fig.draught_m)
    )


def _anchorable(chart, tide, place, fig) -> bool:
    from freesail.physics.anchor import SHORT_SCOPE_PER_DEPTH

    _, high = regimes.tide_span(tide, place)
    return fig.cable_m <= 0.0 or fig.cable_m >= SHORT_SCOPE_PER_DEPTH * (
        float(chart.depth_at(place)) + high
    )


@pytest.mark.xdist_group("fault_38_berths")
@pytest.mark.parametrize("port_id", sorted(REGION_PORTS))
def test_the_berth_by_the_chart_alone_at_each_port_of_the_four_regions(port_id):
    """Each hull laid up at the port by the world order (`regimes.laid_up_berth`, no tick), each
    circle read by the tests' own reading, by bearing and distance (the lead's nudges 133 and 139):
    at the mark where her circle there floats her draught; else at her berth within a mile, her
    circle there keeping a fathom under her keel at the lowest of the tide and her cable reaching
    it, the rule's place of touching at the mark read short by the tests; else refused in the
    words. The port's moves and refusals are `REGION_PORTS`'."""
    world = SimpleNamespace(chart=load_chart("atlantic-east"), tide=load_tide())
    chart, tide = world.chart, world.tide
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
            assert _touches_by_own_reading(chart, tide, mark, fig), stem
            continue
        assert why == "", (stem, why)
        if stem in moved:
            assert place is not mark, stem
            assert _touches_by_own_reading(chart, tide, mark, fig), stem
            assert bearing_and_distance(mark, place)[1] <= regimes.BERTH_SEARCH_M, stem
            assert _floats_by_own_reading(chart, tide, place, fig, regimes.BERTH_UNDER_KEEL_M), stem
            assert _anchorable(chart, tide, place, fig), stem
        else:
            assert place is mark, (stem, bearing_and_distance(mark, place)[1])
            assert _floats_by_own_reading(chart, tide, mark, fig, 0.0), stem


@pytest.mark.xdist_group("fault_38_berths")
def test_the_berth_counts_over_the_four_regions():
    """So many hulls at the mark, so many moved and so many refused over the 23 ports, counted by
    calling the rule (`regimes.laid_up_berth`; the lead's nudge 139), and its moves and refusals
    `REGION_PORTS`' by name."""
    world = SimpleNamespace(chart=load_chart("atlantic-east"), tide=load_tide())
    counts = {"at the mark": 0, "moved": 0, "refused": 0}
    for port_id, (moved, refused) in REGION_PORTS.items():
        port = _port(port_id)
        got_moved, got_refused = set(), set()
        for ship_file in RIGS:
            place, _ = regimes.laid_up_berth(world, ship_file, port)
            stem = Path(ship_file).stem
            if place is None:
                counts["refused"] += 1
                got_refused.add(stem)
            elif place is port.anchorage.position:
                counts["at the mark"] += 1
            else:
                counts["moved"] += 1
                got_moved.add(stem)
        assert got_moved == set(moved) & set(STEMS), port_id
        assert got_refused == set(refused) & set(STEMS), port_id
    want = dict(BERTH_COUNTS)
    if "three-decker" in STEMS:
        want = {k: v + THREE_DECKER_COUNTS[k] for k, v in want.items()}
    if "tartane" in STEMS:
        want = {k: v + TARTANE_COUNTS[k] for k, v in want.items()}
    if "xebec" in STEMS:
        want = {k: v + XEBEC_COUNTS[k] for k, v in want.items()}
    if "polacre" in STEMS:
        want = {k: v + POLACRE_COUNTS[k] for k, v in want.items()}
    assert counts == want, counts
    assert sum(counts.values()) == len(REGION_PORTS) * len(STEMS)


# The tests' own search for a nearer berth (the lead's nudge 139, item 2): places by bearing and
# distance from the mark, rings every `OWN_SEARCH_M` and on each a place every `OWN_SEARCH_M` of
# arc. The rule's berth is the nearest within `NEARER_BY_M` of any the search finds: the search's
# own step and the rule's second grid's half diagonal (`regimes.BERTH_FINE_M`), the most either can
# miss a place by (JUDGEMENT; the measure, the nearest the search finds beside the rule's, is in
# `docs/dev/TuningNotes.md`, fault 38)
OWN_SEARCH_M = 7.5
NEARER_BY_M = OWN_SEARCH_M + regimes.BERTH_FINE_M / math.sqrt(2.0)
# The search counts a place her berth only where the tests' own reading keeps the fathom with this
# to spare: their reading reads a circle's least at most so much above the rule's whole reading,
# for the chart's surface falls between two of its readings 3 m apart (JUDGEMENT: measured over the
# 391 circles of every hull at the 23 ports' marks and berths, 0 to 5.9 cm above and never below;
# Paimboeuf's corvette 450 m from the mark, 1.2 mm short of the fathom read whole and 2.7 mm over
# it by the tests' reading, is the case that asks it)
OWN_GRAIN_M = 0.1


def _own_samples(chart, mark, reach_m: float):
    """The chart's depth at each of the search's places out to `reach_m`: their offsets east and
    north of the mark, their distance and their depth (NaN where the chart has none)."""
    import numpy as np

    east, north, depth = [0.0], [0.0], [chart.depth_at(mark)]
    for k in range(1, int(reach_m // OWN_SEARCH_M) + 1):
        rho = k * OWN_SEARCH_M
        n = max(1, int(math.ceil(2.0 * math.pi * rho / OWN_SEARCH_M)))
        for i in range(n):
            a = 2.0 * math.pi * i / n
            x, y = rho * math.sin(a), rho * math.cos(a)
            east.append(x)
            north.append(y)
            depth.append(chart.depth_at(mark.advanced(x, y)))
    d = np.array([np.nan if v is None else float(v) for v in depth])
    x, y = np.array(east), np.array(north)
    return x, y, np.hypot(x, y), d


def _own_nearest_berth(chart, tide, mark, fig, within_m: float, samples):
    """The nearest of the search's places within `within_m` of the mark that is her berth by the
    tests' own reading (`_floats_by_own_reading`, a fathom and `OWN_GRAIN_M`, and her cable
    reaching it), and the circles read; None where none is. A place whose circle holds another of
    the search's places too shoal for her is passed over before her circle is read: that place is
    the chart's own."""
    import numpy as np

    x, y, off, d = samples
    need = fig.draught_m + regimes.BERTH_UNDER_KEEL_M
    read = 0
    for k in np.argsort(off, kind="stable"):
        if off[k] > within_m:
            break
        if math.isnan(d[k]):
            continue
        place = mark.advanced(float(x[k]), float(y[k]))
        r, low, _ = _own_radius(chart, tide, place, fig)
        if d[k] + low < need or not _anchorable(chart, tide, place, fig):
            continue
        box = (np.abs(x - x[k]) <= r) & (np.abs(y - y[k]) <= r) & (d + low < need)
        if np.any(np.hypot(x[box] - x[k], y[box] - y[k]) <= r):
            continue
        read += 1
        if _floats_by_own_reading(
            chart, tide, place, fig, regimes.BERTH_UNDER_KEEL_M + OWN_GRAIN_M
        ):
            return place, read
    return None, read


@pytest.mark.parametrize("port_id", sorted(p for p, (m, r) in REGION_PORTS.items() if m or r))
def test_no_berth_is_nearer_than_the_rule_s_by_the_tests_own_search(port_id):
    """Each hull the rule moves at the port, and each it refuses: the tests' own search, by bearing
    and distance from the mark out to her berth (a mile where she is refused), finds no berth of
    hers nearer than the rule's by more than `NEARER_BY_M` (the lead's nudge 139, item 2). A
    search on the first grid alone (every 15 m, as 48f52093's) fails it at Morlaix (and at
    Dartmouth, before package 147 put the Dart in its bed).
    At Corunna the rule moves the three-decker alone, searched where her file is."""
    chart, tide = load_chart("atlantic-east"), load_tide()
    mark = _port(port_id).anchorage.position
    moved, refused = REGION_PORTS[port_id]
    hulls = [f for f in RIGS if Path(f).stem in set(moved) | set(refused)]
    if not hulls:
        assert set(moved) | set(refused) == {"three-decker"} and "three-decker" not in STEMS
        return
    figs = {f: regimes.figures_of_file(f) for f in hulls}
    reach = regimes.BERTH_SEARCH_M + max(g.cable_m + g.length_m for g in figs.values())
    samples = _own_samples(chart, mark, reach)
    for ship_file, fig in figs.items():
        berth = regimes.berth_for(chart, tide, mark, fig)
        far = regimes.BERTH_SEARCH_M if berth is None else bearing_and_distance(mark, berth)[1]
        found, _ = _own_nearest_berth(chart, tide, mark, fig, far - NEARER_BY_M, samples)
        assert found is None, (
            Path(ship_file).stem,
            round(far, 1),
            round(bearing_and_distance(mark, found)[1], 1),
        )


@pytest.mark.parametrize("words", ["razee", "sixty-four", "seventy-four"])
def test_the_charted_dangers_keep_a_berth_off_them(words, monkeypatch):
    """The lead's nudge 139, item 5: at Oporto the razee's, the 64's and the 74's berths are
    where they are for the charted dangers (of every hull the rule moves there, theirs alone).
    Their circles there reach none whose head leaves less than a fathom under the keel; and with
    the dangers taken from the chart, the rule lays each nearer (2.3, 2.4 and 5.3 m nearer, and
    11, 27 and 34 m off her berth), where her circle reaches one. A rule that left the dangers
    out passes none of them."""
    chart, tide = load_chart("atlantic-east"), load_tide()
    mark = _port("oporto").anchorage.position
    fig = _figures(words)
    berth = regimes.berth_for(chart, tide, mark, fig)
    r, low, _ = _own_radius(chart, tide, berth, fig)
    assert not _own_dangers(chart, berth, r, low, fig.draught_m + regimes.BERTH_UNDER_KEEL_M)
    dangers = chart.dangers_about
    monkeypatch.setattr(regimes, "_BERTHS", {})
    monkeypatch.setattr(regimes, "_CIRCLES", {})
    monkeypatch.setattr(chart, "dangers_about", lambda centre, reach_m: [])
    blind = regimes.berth_for(chart, tide, mark, fig)
    monkeypatch.setattr(chart, "dangers_about", dangers)
    assert blind is not None and bearing_and_distance(blind, berth)[1] > 1.0
    assert bearing_and_distance(mark, blind)[1] < bearing_and_distance(mark, berth)[1]
    r, low, _ = _own_radius(chart, tide, blind, fig)
    assert _own_dangers(chart, blind, r, low, fig.draught_m + regimes.BERTH_UNDER_KEEL_M)


def test_a_berth_too_deep_for_her_cable_is_passed_over(monkeypatch):
    """The lead's nudge 139, item 6, a made case: the razee at Falmouth with a cable of 90 m, the
    road's mark where it stood before (`SHOAL_MARK`). Her berth with her own cable lies in 29 m at
    the datum, more than a third of 90 m at the highest of the tide; the search passes over it to
    the nearest place her cable reaches, where her circle keeps the fathom, and with a cable of
    10 m it finds none."""
    chart, tide = load_chart("atlantic-east"), load_tide()
    mark = SHOAL_MARK
    fig = _figures("razee")
    deep = regimes.berth_for(chart, tide, mark, fig)
    short = replace(fig, cable_m=90.0)
    assert not _anchorable(chart, tide, deep, short)
    berth = regimes.berth_for(chart, tide, mark, short)
    assert berth is not None and bearing_and_distance(berth, deep)[1] > 1.0
    assert _anchorable(chart, tide, berth, short)
    assert _floats_by_own_reading(chart, tide, berth, short, regimes.BERTH_UNDER_KEEL_M)
    assert regimes.berth_for(chart, tide, mark, replace(fig, cable_m=10.0)) is None


def test_taken_up_with_no_berth_her_cable_reaches_she_is_laid_where_she_lies_and_told(
    monkeypatch,
):
    """Item 6 at the take-up, a made case: the razee asleep at Carrick Road's mark where it stood
    before (`SHOAL_MARK`), where she would touch, and every place the search tries made too deep
    for her cable (her own place she anchors in, as the take-up asks it). The search passes over
    every berth, and she is laid where she lies with the take-up's line that no berth floats her
    (old: a berth found too deep for her cable, and she laid where she lay with nothing said)."""
    w, v, hull, me, port = _asleep_at("falmouth", "razee", "an anchorage", SHOAL_MARK)
    assert not regimes.floats_on_her_circle(
        w.chart, w.tide, port.anchorage.position, _figures("razee")
    )
    monkeypatch.setattr(regimes, "_too_deep_for_her_cable", lambda fig, depth_m: True)
    monkeypatch.setattr(regimes, "_BERTHS", {})
    n0 = len(list(hull.log))
    _taken_up(w, hull, me, port)
    said = [x.text for x in list(hull.log)[n0:] if x.kind in ("ship.berth", "ship.no_berth")]
    assert said == [
        "She is laid where she lies, and will take the ground as the tide falls: no berth floats "
        f"her at low water as she swings within a mile of the mark of {port.anchorage.name}."
    ], said


def test_the_truth_s_cases_are_the_rule_s():
    """The truth's cases are the lead's rule (nudge 133): `BY_DRAUGHT` holds the files in the
    order of their draughts, and `REGION_PORTS` at the five ports is the chart's. A joining takes
    no case (nudge 150): `KEPT_BY_NAME` are among them, and every hull joined is in the files."""
    assert set(KEPT_BY_NAME) <= set(TRUTH_CASES)
    assert set(JOINED) <= set(STEMS) and set(JOINED) <= set(BY_DRAUGHT)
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
