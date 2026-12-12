"""The tack read by her build, and two ends of the tack and the wear (the lead's nudges 177 and
178; docs/design/Report-Package90-Engine.md, "the tack-reading hash").

- **The reading** (nudge 177, Pol-D §5.4's text, for the tack alone): where a lower mast with no
  braced yard stands before the mast her head yards are on, those yards swing with her after yards
  at "mainsail haul" (`head_yards_abaft_a_bare_mast`), and her head sheets and her fore lateen box
  her off. Read by her build, never by her centre of lateral resistance; the classing
  (`head_and_after_yards`) is untouched. Shown on a probe that needs none of her files: the
  polacre probe with a square mizen topsail over her lateen mizen
  (`rig_fixtures.polacre_with_mizen_topsail_doc`), tacked both ways in 15 kn.
- **The guard:** the committed ship files the reading touches, named. None on the trunk.
- **Fault 85:** a tack that falls back, goes round before the wind and reaches the new tack by
  the stern is logged "Missed stays and wore round", not "Tacked".
- **The wear's limit** (nudge 178, item 1): not counted while a lateen change the wear itself
  ordered is under way; at the limit, a ship steady on her new course has worn and is told so.
- **A manoeuvre given up with a lateen change in hand** (nudge 181; the xebec's report §19): the
  yards whose change is begun are handed on and finished, as a belay hands them on, and the line
  that gives it up names how they are left (`Runner._lateens_handed_on`). Shown on a wear given up
  by its limit on the xebec probe and on the tartane, and on the tartane's box-haul by its own.
"""

from __future__ import annotations

import io
from pathlib import Path

import pytest
from rig_fixtures import polacre_with_mizen_topsail_doc, write_ship, xebec_probe_doc

from freesail import units
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario, World
from freesail.evolutions import scripts
from freesail.ship.loader import load_ship
from freesail.ship.parts import SailState

SHIP_FILES = sorted(Path("data/ships").glob("*.yaml"))
ENDS = ("ship.tacked", "ship.wore", "ship.fell_off", "evolution.failed")


def _dipping(doc: dict) -> dict:
    for sl in doc["sails"]:
        if sl.get("class") == "lateen" and not sl.get("cut_at_mast"):
            sl["dipping"] = True
    return doc


def _settle(path: Path | str, heading: float, kn: float) -> bytes:
    """Under plain sail by the wind from 5 knots, her sails trimmed: 900 s (seed 7, a steady
    wind from the north)."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=kn,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading,
        ship_speed_kn=5.0,
    )
    world = make_world(7, path, scenario)
    world.submit("set plain sail")
    for i in range(900):
        if i % 120 == 0 and i > 300:
            world.submit("trim sails")
        world.tick()
    return replay.checkpoint_bytes(world)


def _restore(blob: bytes) -> World:
    world = replay._Unpickler(io.BytesIO(blob)).load()
    replay._rebind(world)
    return world


def _until_the_end(world: World, n0: int, most: int) -> tuple[int, list]:
    for s in range(most):
        world.tick()
        ends = [e for e in world.log.all()[n0:] if e.kind in ENDS]
        if ends:
            return s + 1, ends
    return most, []


def _off(world: World) -> float:
    return units.rad_to_deg(units.wrap_pi(world.wind.direction_from - world.ship.dyn.heading))


@pytest.fixture(scope="module")
def mizen_topsail_settled(tmp_path_factory) -> dict[str, bytes]:
    """The probe with a mizen topsail, settled by the wind in 15 kn on each tack."""
    folder = tmp_path_factory.mktemp("mizen_topsail")
    path = write_ship(_dipping(polacre_with_mizen_topsail_doc()), folder, "polacre_mts")
    return {"starboard": _settle(path, 292.5, 15.0), "larboard": _settle(path, 67.5, 15.0)}


@pytest.mark.parametrize("old", ["starboard", "larboard"])
def test_the_probe_with_a_mizen_topsail_tacks_by_the_head_with_her_lateens_shifted_or_left(
    mizen_topsail_settled, old
):
    """Nudge 177, item 2: her main's yards, her head yards behind her bare lateen fore, swing with
    her mizen topsail at "mainsail haul", and she tacks by the head both ways, lateens shifted or
    left: no missed stays, not round by the stern, and full and by 300 s on. Measured (15 kn,
    seed 7), shifted: 279 s, 68 degrees off at the end; left: 163 s. Old (the trunk, f7de1d8d),
    shifted: by the stern at 449 s, "Tacked; ... but she has fallen off: she lies 127° off the
    wind" (each way); left: 435 s (docs/dev/TuningNotes.md, "the tack-reading hash")."""
    new = "larboard" if old == "starboard" else "starboard"
    for order, most in (("tack ship", 300), ("tack ship and leave the lateens", 180)):
        world = _restore(mizen_topsail_settled[old])
        n0 = len(world.log.all())
        assert world.submit(order).kind == "order.accepted"
        took, ends = _until_the_end(world, n0, 900)
        kinds = [e.kind for e in world.log.all()[n0:]]
        assert [e.kind for e in ends] == ["ship.tacked"], (order, [e.text for e in ends])
        assert ends[0].text.startswith(f"Tacked; braced up on the {new} tack"), ends[0].text
        assert "fallen off" not in ends[0].text and "by_the_stern" not in ends[0].data
        assert "ship.missed_stays" not in kinds and took <= most, (order, took)
        assert world.ship.dyn.tack == new
        world.run(300)
        assert 55.0 <= abs(_off(world)) <= 80.0 and world.ship.dyn.u > 0.0, (order, _off(world))


def test_a_tack_round_by_the_stern_is_logged_as_missed_stays_and_worn(
    mizen_topsail_settled, monkeypatch
):
    """Fault 85 (carried from nudge 177): a ship that falls back, goes round before the wind and
    reaches the new tack by the stern was logged "Tacked". The tack now watches her stern: crossed
    from the old tack's side of the stern to the new, she missed stays and wore round, and the log
    and her officer (the line's words, known aboard) say so; the event's kind stays the tack's, so
    that `at tacked` holds as before. The case: the probe as the trunk read her (the reading taken
    away), from the starboard tack in 15 kn: round by the stern, 127 degrees off at 449 s."""
    monkeypatch.setattr(scripts, "head_yards_abaft_a_bare_mast", lambda ship, head: False)
    world = _restore(mizen_topsail_settled["starboard"])
    n0 = len(world.log.all())
    assert world.submit("tack ship").kind == "order.accepted"
    took, ends = _until_the_end(world, n0, 900)
    assert [e.kind for e in ends] == ["ship.tacked"] and took == pytest.approx(449, abs=10)
    assert ends[0].text.startswith(
        "Missed stays and wore round; braced up on the larboard tack, heading SE by E (127°), "
        "but she has fallen off"
    ), ends[0].text
    assert ends[0].data.get("by_the_stern") is True and world.ship.dyn.tack == "larboard"


def test_the_reading_holds_for_the_polacre_probes_and_for_the_committed_files_named():
    """The guard (nudge 177, item 2): the committed ship files whose tack the reading changes,
    named. None on the trunk before the polacre's two files (package 90): no ship before hers has
    a lower mast with no braced yard before the mast her head yards are on. Hers have, her lateen
    fore before her square pole main, and her builder names them here. A ship's builder whose
    file it reads adds her file here, by name. The two polacre probes read so; the tartane's and
    the xebec's head yards are their lateens'. Renamed (the lead's nudge 204), its body the same:
    its old name, "..._and_for_no_committed_ship_file", was untrue on her branch, which names her
    two files here."""
    read = []
    for path in SHIP_FILES:
        ship = load_ship(str(path))
        head, _after = scripts.head_and_after_yards(ship)
        if scripts.head_yards_abaft_a_bare_mast(ship, head):
            read.append(path.stem)
    assert read == ["polacre-of-war", "polacre"]  # old: [], before her two files
    from rig_fixtures import (
        polacre_probe,
        polacre_with_mizen_topsail,
        tartane_probe,
        xebec_probe,
    )

    for probe, reads in (
        (polacre_probe(), True),
        (polacre_with_mizen_topsail(), True),
        (tartane_probe(), False),
        (xebec_probe(), False),
    ):
        head, _after = scripts.head_and_after_yards(probe)
        assert scripts.head_yards_abaft_a_bare_mast(probe, head) is reads, probe.name


def test_the_reading_swings_her_main_yards_with_the_after_yards_and_leaves_the_classing():
    """The tack's own split, and the classing as it was: each probe's main yards are head yards to
    `head_and_after_yards` (read by the wear, the heave-to, getting under way, the box-haul, the
    runner and `physics/strain.py`), and after yards to her tack alone, swung at "mainsail haul"
    with the mizen topsail's yard where she has one.

    Moved (the lead's nudge 200): read at "ready about" (`TackScript._read_her_build`), with the
    wind, where it was read as the tack was ordered (`TackScript.__init__`); as ordered, the tack
    holds the classing's lists. These probes are built with no wind known, and her build alone
    decides."""
    from rig_fixtures import polacre_probe, polacre_with_mizen_topsail

    main = ["main.topsail.yard", "main.yard"]
    for ship, after in (
        (polacre_probe(), []),
        (polacre_with_mizen_topsail(), ["mizzen.topsail.yard"]),
    ):
        head, classed_after = scripts.head_and_after_yards(ship)
        assert sorted(y.id for y in head) == main and [y.id for y in classed_after] == after
        tack = scripts.TackScript(ship, {}, {})
        assert (tack.head, tack.after) == (head, classed_after)
        assert scripts.tack_wind_kn(ship) is None
        tack._read_her_build()
        assert tack.head == [] and sorted(y.id for y in tack.after) == sorted(main + after)
        assert tack.held_aback_kn is None
        assert scripts.head_and_after_yards(ship) == (head, classed_after)


@pytest.mark.parametrize("kn", [16.9, 17.0, 25.0])
def test_her_build_is_read_under_a_fresh_breeze_and_not_from_one(kn, monkeypatch):
    """The lead's nudge 204: the figure is the game's fresh breeze, `READING_TACK_KN` (17 kn, where
    `units.describe_wind_strength` says "a fresh breeze"), not a new number. Under it her main's
    yards are swung with her after yards at "mainsail haul"; from it, 17 kn itself included, they
    are held aback in stays as a ship's head yards are, the trunk's tack, and the wind is kept
    for her line (`held_aback_kn`). The wind is the mean her people feel (`tack_wind_kn`)."""
    from rig_fixtures import polacre_probe

    assert scripts.READING_TACK_KN == 17.0
    assert units.describe_wind_strength(units.knots_to_ms(17.0)) == "a fresh breeze"
    assert units.describe_wind_strength(units.knots_to_ms(16.99)) == "a moderate breeze"
    ship = polacre_probe()
    monkeypatch.setattr(scripts, "tack_wind_kn", lambda s: kn)
    tack = scripts.TackScript(ship, {}, {})
    head, after = list(tack.head), list(tack.after)
    tack._read_her_build()
    if kn < scripts.READING_TACK_KN:
        assert tack.head == [] and tack.after == head + after and tack.held_aback_kn is None
    else:
        assert (tack.head, tack.after, tack.held_aback_kn) == (head, after, kn)


def test_her_build_is_read_once_at_ready_about_and_kept_in_stays(
    mizen_topsail_settled, monkeypatch
):
    """The lead's nudges 200 and 204: the choice is made once, at "ready about", and not changed
    while she is in stays. The probe with a mizen topsail in 15 kn, read at "ready about"; the
    wind her people feel made a strong breeze from the next second on: her main's yards stay with
    her after yards, she is told nothing, and she tacks by the head as in 15 kn."""
    world = _restore(mizen_topsail_settled["starboard"])
    n0 = len(world.log.all())
    assert world.submit("tack ship").kind == "order.accepted"
    world.tick()  # "ready about"
    (inst,) = [i for i in world.ship.extra["evolutions"].instances if i.evo.id == "tack"]
    tack = inst.script
    assert tack.phase == "helm_down" and tack.head == [] and tack.held_aback_kn is None
    after = list(tack.after)
    monkeypatch.setattr(scripts, "tack_wind_kn", lambda s: 25.0)
    took, ends = _until_the_end(world, n0, 900)
    assert (tack.head, tack.after, tack.held_aback_kn) == ([], after, None)
    assert not [e for e in world.log.all()[n0:] if e.kind == "ship.tack_warned"]
    assert [e.kind for e in ends] == ["ship.tacked"] and ends[0].text.startswith("Tacked; ")


@pytest.fixture(scope="module")
def guarda_settled() -> bytes:
    """The guarda-costa by the wind on the larboard tack in 20 kn."""
    return _settle("data/ships/coastguard-tartane.yaml", 67.5, 20.0)


def _wear_of(world: World) -> scripts.WearScript:
    runner = world.ship.extra["evolutions"]
    (wear,) = [i.script for i in runner.instances if isinstance(i.script, scripts.WearScript)]
    return wear


def test_the_wears_limit_is_not_counted_while_her_lateens_are_shifted(guarda_settled):
    """Nudge 178, item 1, ruling (a): the seconds a lateen change the wear ordered is under way
    are not counted against `wear_timeout_s`. The guarda-costa's wear in 20 kn shifts her lateens
    for 286 s and she is worn at 590 s, 304 s of it counted. With her limit made 400 s she is
    worn as before; old, the wear was given up at 401 s ("she would not come round")."""
    world = _restore(guarda_settled)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.tick()
    wear = _wear_of(world)
    wear.timing = {**wear.timing, "wear_timeout_s": 400.0}
    took, ends = _until_the_end(world, n0, 1200)
    assert [e.kind for e in ends] == ["ship.wore"], [e.text for e in ends]
    assert ends[0].text.startswith("Wore ship; braced sharp up on the starboard tack")
    assert took == pytest.approx(590, abs=5)
    assert wear.lateen_s == pytest.approx(286.0, abs=5) and wear.t - wear.lateen_s < 400.0


@pytest.fixture(scope="module")
def brig_settled() -> bytes:
    """The brig by the wind on the larboard tack in 15 kn."""
    return _settle("data/ships/brig.yaml", 67.5, 15.0)


def test_at_the_wears_limit_her_heading_tells_whether_she_has_worn(brig_settled):
    """Nudge 178, item 1, ruling (b): at the limit the words are told from her heading. The brig's
    wear in 15 kn comes steady on her new course at 449 s, her yards braced round till she is worn
    at 472 s. With her limit reached in that time, she has worn and is told so, at that second;
    with it reached before she has come to, she would not come round, as before. (The merchant
    xebec's was given up at 901 s, steady on ENE since 894 s: her report §8, question 1.)"""
    world = _restore(brig_settled)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.tick()
    wear = _wear_of(world)
    steady = units.deg_to_rad(5.0)
    while (
        wear.phase != "come_to"
        or abs(units.wrap_pi(world.ship.dyn.heading - wear.new_course)) > steady
    ):
        world.tick()
        assert not [e for e in world.log.all()[n0:] if e.kind in ENDS]
    assert wear.t == pytest.approx(449.0, abs=5) and wear.lateen_change is None
    wear.timing = {**wear.timing, "wear_timeout_s": wear.t}
    world.tick()
    ends = [e for e in world.log.all()[n0:] if e.kind in ENDS]
    assert [e.kind for e in ends] == ["ship.wore"], [e.text for e in ends]
    assert ends[0].text.startswith("Wore ship; braced sharp up on the starboard tack")
    assert wear.t < 472.0 - 10.0

    world = _restore(brig_settled)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.tick()
    wear = _wear_of(world)
    while wear.phase != "bear_away":
        world.tick()
    wear.timing = {**wear.timing, "wear_timeout_s": wear.t}
    world.tick()
    ends = [e for e in world.log.all()[n0:] if e.kind in ENDS]
    assert [e.kind for e in ends] == ["evolution.failed"]
    assert ends[0].text == "Could not wear: she would not come round.", ends[0].text


def _under_way_off_groix_in_6_kn(path: str) -> World:
    """Her topsail and jib alone, after `get under way` from Groix road (the wind 225) in 6 kn by
    day, and a minute more."""
    from datetime import datetime

    from tests.test_ports import GROIX_ROAD, at_anchor_in

    world = at_anchor_in(
        GROIX_ROAD,
        ship=path,
        chart="atlantic-east",
        wind_kn=6.0,
        start=datetime(1805, 6, 10, 14, 0),
    )
    n0 = len(world.log.all())
    assert world.submit("get under way").kind == "order.accepted"
    for _ in range(400):
        world.run(10)
        if [e for e in world.log.all()[n0:] if e.kind == "ship.under_way"]:
            break
    world.run(60)
    assert {sid for sid, sl in world.ship.sails.items() if sl.is_set} == {"jib", "main.topsail"}
    return world


@pytest.mark.parametrize("path", ["data/ships/tartane.yaml", "data/ships/coastguard-tartane.yaml"])
def test_a_wear_come_round_and_by_the_wind_at_her_limit_is_worn_on_the_heading_she_is_on(path):
    """Nudge 186, item 3: under her topsail and jib after `get under way` from Groix road in 6 kn
    by day, `wear ship` a minute after she is under way. She comes round, and by 300 s stands on
    by the wind on the larboard tack, 74 degrees off at a knot and more: seven degrees short of
    her course by the wind under the sail she has, so never steady on it. At her limit she has
    worn and is told so, on the heading she is on. Old: "Could not wear: she would not come
    round." at 901 s (with fault 79's mend on `claude/pkg-90-anchor-words`, ", nor pay off. 'Box
    her off' pays her head off and fills her" after it, an order that does nothing for a ship
    full and by)."""
    world = _under_way_off_groix_in_6_kn(path)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(300)
    assert world.ship.dyn.tack == "larboard"
    took, ends = _until_the_end(world, n0, 1000)
    assert [e.text for e in ends] == [
        "Wore ship; braced sharp up on the larboard tack, heading NW by W (299°)."
    ]
    assert 300 + took == pytest.approx(901, abs=2)  # her limit, 900 s from the order
    assert 70.0 <= -_off(world) <= 80.0  # the wind on her larboard bow
    assert units.ms_to_knots(world.ship.dyn.u) >= 1.0


def test_a_wear_come_round_and_not_come_to_at_her_limit_says_so_from_her_heading():
    """Nudge 186, item 3, the other half: the tartane's wear of the case above, with her limit
    made 200 s. She has come round (the wind on her larboard side, coming to) and has the wind
    125 degrees on her larboard quarter there, abaft her new beam: she came round but would not
    come to, and her heading says so. No order is named; none was measured to bring her to from
    there. Old: "Could not wear: she would not come round." at 201 s."""
    world = _under_way_off_groix_in_6_kn("data/ships/tartane.yaml")
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.tick()
    wear = _wear_of(world)
    wear.timing = {**wear.timing, "wear_timeout_s": 200.0}
    took, ends = _until_the_end(world, n0, 1000)
    assert [e.text for e in ends] == [
        "Could not wear: she came round but would not come to, the wind 125° on the larboard "
        "quarter."
    ]
    assert 1 + took == pytest.approx(201, abs=2)
    assert wear.phase == "come_to" and 120.0 <= -_off(world) <= 130.0


# ---------------------------------------------------------------------------
# A manoeuvre given up with a lateen change in hand (nudge 181)
# ---------------------------------------------------------------------------

# Each case: its settle, the order, the limit that gives it up, and the line that does; the
# sails whose change is begun, and those left on their masts. Old, each line ended at "she would
# not come round." and the begun yards lay in their gear for the rest of the day.
GIVEN_UP = {
    "the xebec probe's wear": (
        "xebec_probe",
        "wear ship",
        "wear_timeout_s",
        "Could not wear: she would not come round; the mainsail and the foresail and the mizen, "
        "their change begun, still being shifted round to the larboard side.",
        ("main.lateen", "fore.lateen", "mizzen.lateen"),
        (),
    ),
    "the tartane's wear": (
        "tartane",
        "wear ship",
        "wear_timeout_s",
        "Could not wear: she would not come round; the mainsail, its change begun, still being "
        "shifted round to the larboard side; the mizen left on its mast, not yet shifted.",
        ("main.lateen",),
        ("mizzen.lateen",),
    ),
    "the tartane's box-haul": (
        "tartane",
        "box haul",
        "box_timeout_s",
        "Could not box-haul her: she would not come round; the mainsail, its change begun, still "
        "being shifted round to the larboard side; the mizen left on its mast, not yet shifted.",
        ("main.lateen",),
        ("mizzen.lateen",),
    ),
}


@pytest.fixture(scope="module")
def lateen_settled(tmp_path_factory) -> dict[str, bytes]:
    """The xebec probe by the wind in 15 kn and the tartane in 20 kn, on the larboard tack."""
    folder = tmp_path_factory.mktemp("xebec_probe")
    probe = write_ship(_dipping(xebec_probe_doc()), folder, "xebec_probe")
    return {
        "xebec_probe": _settle(probe, 67.5, 15.0),
        "tartane": _settle("data/ships/tartane.yaml", 67.5, 20.0),
    }


@pytest.mark.parametrize("case", sorted(GIVEN_UP))
def test_a_manoeuvre_given_up_with_her_lateens_in_hand_finishes_them_and_says_so(
    lateen_settled, case
):
    """Nudge 181: given up by its limit the moment its lateens' change is in hand, the manoeuvre's
    line names the yards begun and those left on their masts; the begun yards are handed on as
    one shift by itself and each finished in its time on the new lee and said so, the others left
    standing where they hang, and no sail is left in its gear."""
    settled, order, limit, said, begun, left = GIVEN_UP[case]
    world = _restore(lateen_settled[settled])
    n0 = len(world.log.all())
    assert world.submit(order).kind == "order.accepted"
    world.tick()
    runner = world.ship.extra["evolutions"]
    (inst,) = [i for i in runner.instances if i.evo.id in ("wear", "boxhaul")]
    script = inst.script
    for _ in range(900):
        change = script.lateen_change
        if change is not None and not change.done and change._begun():
            break
        world.tick()
    assert sorted(change._begun()) == sorted(begun)
    script.timing = {**script.timing, limit: 0.0}
    world.tick()
    ends = [e for e in world.log.all()[n0:] if e.kind in ENDS]
    assert [e.text for e in ends] == [said]
    assert ends[0].data["lateens_left"] == said.split("; ", 1)[1].rstrip(".")
    assert [(i.evo.id, i.subject_id) for i in runner.instances] == [("change_lateen", begun[0])]
    m0 = len(world.log.all())
    for _ in range(900):
        if not runner.instances:
            break
        world.tick()
    assert not runner.instances
    lines = [e.text for e in world.log.all()[m0:]]
    for sid in begun:
        sail = world.ship.sails[sid]
        assert sail.state is SailState.SET and sail.lug_side == "larboard", sid
        name = scripts.names_of_sails(world.ship, [sail])
        assert f"Shifted {name}; it stands to leeward of the mast." in lines
    for sid in left:
        assert world.ship.sails[sid].state is SailState.SET, sid
    assert not [s for s in world.ship.sails.values() if s.state is SailState.IN_THE_GEAR]
