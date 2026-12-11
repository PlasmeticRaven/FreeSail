"""Faults 79 to 81 and their words (the trunk's note at b37b133a, docs/dev/M7-WorkPackages.md):
each mended at its cause, and that cause looked for elsewhere.

- Fault 79: a lateen hull is a lateen hull by her rig and not by what she has set. The tartane
  from her anchor in Groix road, under her topsail and jib alone, is refused `heave to` and `lie
  a-try` in words that name the lateens to set first, as a square rig with nothing abaft her fore
  topsail is refused (package 133, fault 32); set, she lies to. Its cause elsewhere: every other
  hull's failed heave-to named no order, and names the one that serves.
- Fault 80: "Braced full ten minutes, she has gathered no headway and lies without way" named no
  order, on her and on today's ships; it names the one that gives her way.
- Fault 81: work given while she comes to her anchor and told it waits for hands is kept and done
  when she has brought up, if it is the boat's; and whatever her coming to belays is said.
- Words: a veer that finds the boat towing already is said done and not failed; a towed boat is
  not said to ship water she never takes; `trim.keeps_its_side` says which committed sails are
  whole lateens.

Each truth reads the ship and the log by themselves; the measures are in docs/dev/TuningNotes.md,
"Package 90, faults 79 to 81", old beside new.
"""

from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.evolutions import scripts
from freesail.evolutions.trim import keeps_its_side
from freesail.ship.loader import load_ship
from freesail.ship.parts import SailState
from freesail.world.boats import TOWED_TOO_FAST_WORDS, errands_boat

TARTANES = ("data/ships/tartane.yaml", "data/ships/coastguard-tartane.yaml")
COMMITTED = tuple(sorted(str(p) for p in Path("data/ships").glob("*.yaml")))


def _off_deg(world, wind_from_deg: float) -> float:
    rel = units.wrap_pi(units.deg_to_rad(wind_from_deg) - world.ship.dyn.heading)
    return abs(math.degrees(rel))


def _lines(world, n0: int, kind: str | None = None) -> list:
    return [e for e in world.log.all()[n0:] if kind is None or e.kind == kind]


# ---------------------------------------------------------------------------
# Fault 79: her rig, not what is set
# ---------------------------------------------------------------------------


def test_a_lateen_hull_is_one_by_her_rig_on_every_committed_file():
    """`all_lateen` reads her rig: the two tartanes, their lateens furled as each file loads
    them, are all-lateen hulls; no other committed file is (none carries a whole lateen). Before,
    a whole lateen set was asked first, and both loaded were not."""
    assert len(COMMITTED) == 22
    for path in COMMITTED:
        ship = load_ship(path)
        assert not scripts.whole_lateens(ship), path  # none set as she loads
        assert scripts.all_lateen(ship) is (path in TARTANES), path


def _under_way_from_groix(path: str, knots: float, hour: int):
    """Her anchor in Groix road (the wind 225), `get under way` till she is under way, and a
    minute more: under her topsail and jib alone, her lateens furled as she weighed."""
    from tests.test_ports import GROIX_ROAD, at_anchor_in

    world = at_anchor_in(
        GROIX_ROAD,
        ship=path,
        chart="atlantic-east",
        wind_kn=knots,
        start=datetime(1805, 6, 10, hour, 0),
    )
    n0 = len(world.log.all())
    assert world.submit("get under way").kind == "order.accepted"
    for _ in range(400):
        world.run(10)
        if _lines(world, n0, "ship.under_way"):
            break
    else:
        raise AssertionError("not under way in 4,000 s")
    world.run(60)
    return world


@pytest.mark.parametrize("path", TARTANES)
@pytest.mark.parametrize("knots", [8.0, 25.0])
def test_fault_79_from_her_anchor_she_is_told_to_set_her_lateens_and_then_lies_to(path, knots):
    """Under way from her anchor under her topsail and jib alone, `heave to` and `lie a-try` are
    refused naming the mainsail and the mizen, and she sails on with nothing aback; with both set
    she is hove to, her head between four and seven points off with under a knot and a half of
    way. On the trunk the heave-to was begun, laid her topsail aback with nothing abaft it, and
    failed ten minutes on, naming no order, her head 177 degrees off at three to five knots; `fill
    away` was refused, and `lie a-try` said her lying a-try running 110 to 132 degrees off."""
    world = _under_way_from_groix(path, knots, 14)
    ship = world.ship
    assert {sid for sid, sl in ship.sails.items() if sl.is_set} == {"jib", "main.topsail"}
    heave = world.submit("heave to")
    assert heave.kind == "order.rejected"
    assert heave.text.endswith(
        "She has no lateen set to lie to under: set the mainsail and the mizen first."
    )
    a_try = world.submit("lie a-try")
    assert a_try.kind == "order.rejected"
    assert a_try.text.endswith(
        "She lies to under her lateens, and none is set: set the mainsail and the mizen, then "
        "'heave to'."
    )
    world.run(300)
    assert "hove_to" not in ship.extra
    assert not [sl.id for sl in ship.sails.values() if sl.is_set and sl.backed]
    assert _off_deg(world, 225.0) < 90.0
    for order in ("set the mainsail", "set the mizen"):
        assert world.submit(order).kind == "order.accepted"
        world.run(120)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.run(900)
    assert _lines(world, n0, "ship.hove_to")
    assert not _lines(world, n0, "evolution.failed")
    assert "hove_to" in ship.extra
    assert 4 * 11.25 <= _off_deg(world, 225.0) <= 7 * 11.25
    assert abs(units.ms_to_knots(ship.dyn.u)) < 1.5


def test_fault_79_heave_to_given_with_her_lateens_going_up_waits_for_them():
    """`set plain sail` and `heave to` given together: the heave-to is not refused, waits for her
    lateens by its own rule and says so, and she is hove to. On the trunk, in this watch, it
    waited too, but for hands only ("Not hands enough on deck to heave to; the watch is setting
    the mainsail."), and was hove to at the same second."""
    world = _under_way_from_groix(TARTANES[0], 25.0, 2)
    assert world.submit("set plain sail").kind == "order.accepted"
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.run(900)
    waited = [e.text for e in _lines(world, n0, "evolution.waiting") if "eave to" in e.text]
    assert waited == ["'Heave to' will follow 'set the mainsail', which the hands are still at."]
    hove = _lines(world, n0, "ship.hove_to")
    assert hove and not _lines(world, n0, "evolution.failed")
    set_now = {sid for sid, sl in world.ship.sails.items() if sl.is_set}
    assert {"main.lateen", "mizzen.lateen"} <= set_now


def _settled(path: str, knots: float, hour: int):
    """Today's ships' harness (docs/dev/TuningNotes.md, nudge 164): seed 7, the wind from the
    north at `knots`, steady; her head 292.5 at 5 kn, `set plain sail`, trimmed every two minutes
    after five, 900 s."""
    scenario = Scenario(
        start_time=datetime(1805, 6, 12, hour, 0),
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, path, scenario)
    world.submit("set plain sail")
    for i in range(900):
        if i % 120 == 0 and i > 300:
            world.submit("trim sails")
        world.tick()
    return world


@pytest.mark.parametrize("path", ["data/ships/cutter.yaml", "data/ships/hermaphrodite-brig.yaml"])
def test_fault_79_elsewhere_a_failed_heave_to_names_the_wear_that_fills_her(path):
    """Two of the harness's six failed heave-tos (in 25 kn by day, forereaching five or six
    knots 55 degrees off with a sail aback): the line names `wear ship`, and worn she is
    close-hauled on the other tack with way on her. On the trunk the line ended at "the helm
    amidships", and `fill away` was refused ("She is not hove to.")."""
    world = _settled(path, 25.0, 12)
    n0 = len(world.log.all())
    world.submit("heave to")
    for _ in range(1200):
        world.tick()
        if _lines(world, n0, "evolution.failed"):
            break
    failed = _lines(world, n0, "evolution.failed")
    assert [e.text for e in failed][:1] and failed[0].text.startswith("Could not heave to:")
    assert failed[0].text.endswith(f". {scripts.HEAVE_TO_WAY_OUT}.")
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(600)
    assert world.ship.dyn.tack == "larboard"
    assert 60.0 <= _off_deg(world, 0.0) <= 75.0
    assert units.ms_to_knots(world.ship.dyn.u) >= 5.0


# ---------------------------------------------------------------------------
# Fault 80: the line of no way names what gives her way
# ---------------------------------------------------------------------------


def test_fault_80_the_no_way_order_is_read_from_her_plain_sail_and_her_yards():
    """Her plain sail not all set: `set plain sail`; all set, `trim sails` on an all-lateen hull,
    `box her off` on another where she has head yards to brace abox. Read on every committed file
    as it loads (plain sail furled), and with its plain sail set by hand."""
    for path in COMMITTED:
        ship = load_ship(path)
        if not ship.groups.get("plain sail"):
            continue
        assert scripts.no_way_out(ship) == scripts.NO_WAY_SET_PLAIN_SAIL, path
        for sid in ship.groups["plain sail"]:
            sail = ship.sails[sid]
            if sail.state is not SailState.UNBENT and not sail.wrecked:
                sail.state = SailState.SET
        if scripts.all_lateen(ship):
            want = scripts.NO_WAY_TRIM
        elif scripts.head_and_after_yards(ship)[0]:
            want = scripts.LATEEN_BOX_OFF
        else:
            want = scripts.HEAVE_TO_WAY_OUT
        assert scripts.no_way_out(ship) == want, path


def test_fault_80_on_her_road_braced_full_with_no_way_she_is_told_to_trim_sails():
    """The fault's own case: on her road in 35 kn by day, `heave to`, and `fill away` 900 s on;
    ten minutes braced full she lies 46 degrees off without way, and the line names `trim sails`,
    which has her full and by on her tack with way on her."""
    from tests.test_lateen_whole import _on_her_road

    world = _on_her_road(TARTANES[0], 35.0, 14, 202.0, watch="larboard")
    world.submit("heave to")
    world.run(900)
    n0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    for _ in range(30):
        world.run(60)
        if _lines(world, n0, "ship.way"):
            break
    said = [e.text for e in _lines(world, n0, "ship.way")]
    assert said == [
        "Braced full ten minutes, she has gathered no headway and lies without way, the wind 46° "
        f"on the starboard bow. {scripts.NO_WAY_TRIM}."
    ]
    assert world.submit("trim sails").kind == "sail.trimmed"
    world.run(600)
    assert world.ship.dyn.tack == "starboard"
    assert 60.0 <= _off_deg(world, 270.0) <= 75.0
    assert units.ms_to_knots(world.ship.dyn.u) >= 5.0


def test_fault_80_on_todays_64_after_lying_a_try_she_is_told_to_set_plain_sail():
    """The 64 in 15 kn by day, the harness's orders: `heave to`, `fill away`, `lie a-try`, `fill
    away`; filled away under her lying a-try's canvas she loses her way, and the line names `set
    plain sail`, which has her full and by with way on her."""
    world = _settled("data/ships/sixty-four.yaml", 15.0, 12)
    for order, secs in (("heave to", 900), ("fill away", 600), ("lie a-try", 900)):
        world.submit(order)
        world.run(secs)
    n0 = len(world.log.all())
    world.submit("fill away")
    for _ in range(600):
        world.tick()
        if _lines(world, n0, "ship.way"):
            break
    said = [e.text for e in _lines(world, n0, "ship.way")]
    assert len(said) == 1 and said[0].startswith("Filled away, she has lost her way")
    assert said[0].endswith(f"bow. {scripts.NO_WAY_SET_PLAIN_SAIL}.")
    assert world.submit("set plain sail").kind == "order.accepted"
    world.run(600)
    assert 60.0 <= _off_deg(world, 0.0) <= 75.0
    assert units.ms_to_knots(world.ship.dyn.u) >= 4.0


# ---------------------------------------------------------------------------
# Fault 81: nothing her coming to anchor drops goes unsaid
# ---------------------------------------------------------------------------


def _coming_to(path: str):
    """Under plain sail in Carrick Road at 3 kn, `come to an anchor` (test_anchor's road)."""
    from tests.test_anchor import road_world

    world = road_world(path, speed_kn=3.0)
    world.submit("set plain sail")
    world.run(240)
    assert world.submit("come to an anchor").kind == "order.accepted"
    return world


def _belays_said(world, monkeypatch) -> list:
    """Every `Runner.belay` from now, with the tick it was made at: each is to be said."""
    runner = world.ship.extra["evolutions"]
    made: list = []
    belay = runner.belay

    def spied(ship, insts):
        out = belay(ship, insts)
        made.append((world.clock.tick, out))
        return out

    monkeypatch.setattr(runner, "belay", spied)
    return made


def _said_at(world, tick: int, entries: list) -> bool:
    return any(e.tick == tick and (e.data or {}).get("belayed") == entries for e in world.log.all())


@pytest.mark.parametrize(
    "path", ["data/ships/frigate-36.yaml", "data/ships/cutter.yaml", "data/ships/brig.yaml"]
)
def test_fault_81_the_boat_veered_as_she_comes_to_goes_when_she_has_brought_up(path, monkeypatch):
    """`veer the boat astern` given as she comes to waits for her to bring up, is said to, and
    is done then: the boat towing astern. Every belay her coming to makes is said in a line with
    the work it belays. On the trunk the veer was told it waited for hands and was gone when she
    brought up, no word said (the owner's ghosted boat)."""
    world = _coming_to(path)
    made = _belays_said(world, monkeypatch)
    world.run(30)
    n0 = len(world.log.all())
    assert world.submit("veer the boat astern").kind == "order.accepted"
    for _ in range(60):
        world.run(60)
        if _lines(world, n0, "ship.brought_up"):
            break
    else:
        raise AssertionError("not brought up in an hour")
    world.run(600)
    waited = [e.text for e in _lines(world, n0, "evolution.waiting")]
    assert waited == [
        "'Veer the boat astern' will follow 'come to anchor', which the hands are still at."
    ]
    assert not [e.text for e in _lines(world, n0, "evolution.failed") if "veer" in e.text]
    assert errands_boat(world.ship).towed
    assert [e for e in _lines(world, n0, "boat.in_tow")]
    assert made, "her coming to belays the sail work in hand"
    for tick, entries in made:
        assert _said_at(world, tick, entries), (tick, [b["doing"] for b in entries])
    anchor = [e.text for e in _lines(world, 0, "work.belayed") if "her anchor" in e.text]
    assert anchor and anchor[0].endswith(": she is coming to her anchor.")


@pytest.mark.parametrize(
    "path", ["data/ships/frigate-36.yaml", "data/ships/cutter.yaml", "data/ships/brig.yaml"]
)
def test_fault_81_the_boat_veered_before_she_comes_to_waits_till_she_has_brought_up(path):
    """`veer the boat astern` given before `come to an anchor`, as plain sail is set, and not
    yet done when she comes to, is done: begun then, it goes on as she comes to (the frigate,
    the brig); waiting yet for hands, it waits till she has brought up (the cutter: on the
    trunk it was belayed at the let-go with no word; kept, and tried as her hands came free to
    furl, it was refused for the sternway of her falling back on her cable, "wait until she
    has headway")."""
    from tests.test_anchor import road_world

    world = road_world(path, speed_kn=3.0)
    world.submit("set plain sail")
    assert world.submit("veer the boat astern").kind == "order.accepted"
    world.run(240)
    assert not errands_boat(world.ship).towed
    assert world.submit("come to an anchor").kind == "order.accepted"
    for _ in range(60):
        world.run(60)
        if _lines(world, 0, "ship.brought_up"):
            break
    else:
        raise AssertionError("not brought up in an hour")
    up = _lines(world, 0, "ship.brought_up")[0].tick
    world.run(600)
    assert errands_boat(world.ship).towed
    assert not [e.text for e in _lines(world, 0, "evolution.failed") if "veer" in e.text]
    started = [e.tick for e in _lines(world, 0, "evolution.started") if "astern" in e.text]
    assert len(started) == 1
    if path == "data/ships/cutter.yaml":
        assert started[0] == up


@pytest.mark.parametrize(
    "path", ["data/ships/frigate-36.yaml", "data/ships/cutter.yaml", "data/ships/brig.yaml"]
)
def test_fault_81_the_boat_hoisted_in_as_she_comes_to_goes_when_she_has_brought_up(path):
    """Her boat veered astern and then plain sail set: `hoist in the boat` given as she comes to,
    at two knots and more, is taken, said to wait for her coming to, and done when she has
    brought up: the boat griped on the booms. On the trunk it was refused for her way, "heave
    to or shorten sail before the launch is hauled alongside", which her coming to does, and a
    heave-to would cross."""
    from tests.test_anchor import road_world

    world = road_world(path, speed_kn=3.0)
    assert world.submit("veer the boat astern").kind == "order.accepted"
    for _ in range(40):
        world.run(30)
        if errands_boat(world.ship).towed:
            break
    world.submit("set plain sail")
    world.run(240)
    assert world.submit("come to an anchor").kind == "order.accepted"
    n0 = len(world.log.all())
    world.run(30)
    assert world.ship.dyn.u > units.knots_to_ms(2.0)
    assert world.submit("hoist in the boat").kind == "order.accepted"
    for _ in range(60):
        world.run(60)
        if _lines(world, n0, "ship.brought_up"):
            break
    else:
        raise AssertionError("not brought up in an hour")
    up = _lines(world, n0, "ship.brought_up")[0].tick
    world.run(900)
    waited = [e.text for e in _lines(world, n0, "evolution.waiting")]
    assert waited == [
        "'Hoist in the boat' will follow 'come to anchor', which the hands are still at."
    ]
    started = [e.tick for e in _lines(world, n0, "evolution.started") if "hoist her in" in e.text]
    assert started == [up]
    assert not errands_boat(world.ship).towed
    assert [e for e in _lines(world, n0, "boat.in")]
    assert not [e.text for e in _lines(world, n0, "evolution.failed") if "hoist" in e.text]


# ---------------------------------------------------------------------------
# Words
# ---------------------------------------------------------------------------


def test_a_veer_that_finds_the_boat_towing_already_is_said_done_and_not_failed():
    """`veer the boat astern` given as she clears for action waits for hands; clearing tows the
    boat; its turn come, it is said done, in the runner's routine words. On the trunk: "Could not
    veer the launch astern: the launch is towing astern on her painter already."."""
    from tests.test_anchor import road_world

    world = road_world("data/ships/frigate-36.yaml", speed_kn=3.0, knots=8.0)
    world.submit("set the topsails")
    world.run(240)
    assert world.submit("clear for action").kind == "order.accepted"
    world.run(30)
    n0 = len(world.log.all())
    assert world.submit("veer the boat astern").kind == "order.accepted"
    world.run(1200)
    done = [e.text for e in _lines(world, n0, "evolution.done_already")]
    assert done == ["The launch is towing astern on her painter already."]
    assert not [e.text for e in _lines(world, n0, "evolution.failed") if "veer" in e.text]
    assert errands_boat(world.ship).towed


def test_a_towed_boat_is_not_said_to_ship_water_she_never_takes():
    """No towed boat takes water or swamps for her speed, and her words do not say she ships
    it (before: "... sheering about astern on her painter and shipping water; ...")."""
    assert "water" not in TOWED_TOO_FAST_WORDS
    assert TOWED_TOO_FAST_WORDS == (
        "{boat} towing too fast for her, sheering about astern on her painter; shorten sail to "
        "ease her."
    )


def test_the_committed_sails_that_keep_their_side_are_the_two_tartanes_lateens():
    """`trim.keeps_its_side`'s docstring: the two tartanes' mainsail, mizen and bouffette are
    whole lateens; no other committed sail is."""
    found = {
        (path, sail.id)
        for path in COMMITTED
        for sail in load_ship(path).sails.values()
        if keeps_its_side(sail)
    }
    assert found == {
        (path, sid)
        for path in TARTANES
        for sid in ("main.lateen", "mizzen.lateen", "main.bouffette")
    }
