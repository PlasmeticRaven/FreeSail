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
  Nudge 240: worn there only with headway and no closer to the wind than her course by it, her
  yards braced on to their marks before the line (A1, A1b); otherwise the line says how she lies
  and names the order that serves (A1, B6).
- **The eased mizen** (nudge 178, item 2; nudge 240, A2): the guarda-costa's tack with her jibs
  in, her lateens left.
- **Fault 85's stern watch and the wind at "ready about"** (nudge 240, B3): the wind crossing
  back, and the knots said rounded.
- **A manoeuvre given up with a lateen change in hand** (nudge 181; the xebec's report §19): the
  yards whose change is begun are handed on and finished, as a belay hands them on, and the line
  that gives it up names how they are left (`Runner._lateens_handed_on`). Shown on a wear given up
  by its limit on the xebec probe and on the tartane, and on the tartane's box-haul by its own.
"""

from __future__ import annotations

import io
from datetime import datetime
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
DEG = units.deg_to_rad(1.0)


def _dipping(doc: dict) -> dict:
    for sl in doc["sails"]:
        if sl.get("class") == "lateen" and not sl.get("cut_at_mast"):
            sl["dipping"] = True
    return doc


def _settle(path: Path | str, heading: float, kn: float, jibs_in: bool = False) -> bytes:
    """Under plain sail by the wind from 5 knots, her sails trimmed: 900 s (seed 7, a steady
    wind from the north); `jibs_in`, her jibs taken in after 200 s."""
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
        if i == 200 and jibs_in:
            world.submit("take in the jibs")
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
    at 472 s. With her limit reached in that time, she has worn and is told so; with it reached
    before she has come to, she would not come round, as before. (The merchant xebec's was given
    up at 901 s, steady on ENE since 894 s: her report §8, question 1.)

    Moved (the lead's nudge 240, A1b): told so at that second, 450 s, she was said "braced sharp
    up" with her fore royal yard at 63.0 degrees of its 66 and her main royal at 62.0 of its 68,
    and they lay so. On `a4d3bed1` her yards were braced on to their marks and she was told so
    when they were there, at 472 s. Moved again (A1b's other road, the lead's nudge 249): told at
    450 s, her yards left as they are and the line true of them, seven short of sharp up by up to
    6 degrees, naming `brace sharp up`, which has every one at its mark 120 s on, at 4.44 kn (4.16
    with no order)."""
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
    yards = wear.after + wear.head
    marks = [y.brace_limit for y in yards]  # sharp up for the starboard tack
    fore_royal = world.ship.spars["fore.royal.yard"]
    assert units.rad_to_deg(fore_royal.brace_angle) == pytest.approx(63.0, abs=0.5)
    assert units.rad_to_deg(fore_royal.brace_limit) == pytest.approx(66.0)
    wear.timing = {**wear.timing, "wear_timeout_s": wear.t}
    took, ends = _until_the_end(world, n0, 120)
    assert [e.text for e in ends] == [
        "Wore ship; come to on the starboard tack, heading WNW (292°); seven of her yards short "
        "of sharp up, by up to 6°. 'Brace sharp up' braces them."
    ]
    assert wear.t == pytest.approx(450.0, abs=2)
    assert units.rad_to_deg(fore_royal.brace_angle) == pytest.approx(63.0, abs=0.5)
    short = [y for y, m in zip(yards, marks, strict=True) if abs(y.brace_angle - m) > 0.5 * DEG]
    assert len(short) == 7
    assert world.submit("brace sharp up").kind == "order.accepted"
    world.run(120)
    assert [y.brace_angle for y in yards] == pytest.approx(marks)
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(4.44, abs=0.05)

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
    full and by).

    Kept true (the lead's nudge 240, A1): she has headway and lies no closer to the wind than her
    course by it. Moved (A1b): told at 912 s where it was 901 s, her topsail and treou yards
    braced on to their marks first, short of them at 901 s. Moved again (A1b's other road, the
    lead's nudge 249): told at 901 s, her yards left as they are and the line true of them, 4
    degrees short of sharp up at most, naming `brace sharp up`, which has them at their marks
    120 s on; 600 s on she makes 1.36 kn against 1.29 with no order."""
    world = _under_way_off_groix_in_6_kn(path)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(300)
    assert world.ship.dyn.tack == "larboard"
    took, ends = _until_the_end(world, n0, 1000)
    assert [e.text for e in ends] == [
        "Wore ship; come to on the larboard tack, heading NW by W (299°); her yards short of sharp "
        "up, by up to 4°. 'Brace sharp up' braces them."
    ]
    assert 300 + took == pytest.approx(901, abs=2)  # her limit, 900 s from the order
    assert 70.0 <= -_off(world) <= 80.0  # the wind on her larboard bow
    assert units.ms_to_knots(world.ship.dyn.u) >= 1.0
    yards = [world.ship.spars[i] for i in ("main.topsail.yard", "main.treou.yard")]
    marks = [-y.brace_limit for y in yards]
    short = [units.rad_to_deg(y.brace_angle - m) for y, m in zip(yards, marks, strict=True)]
    assert short == pytest.approx([3.9, 3.6], abs=0.2)
    assert world.submit("brace sharp up").kind == "order.accepted"
    world.run(120)
    assert [y.brace_angle for y in yards] == pytest.approx(marks)
    world.run(480)
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(1.36, abs=0.02)


@pytest.mark.parametrize(
    "limit, lies",
    [
        (150.0, "and lies before the wind, the wind 159° on her larboard quarter"),
        (200.0, "the wind 125° on the larboard quarter"),
        (250.0, "the wind 95° abaft the larboard beam"),
    ],
)
def test_a_wear_come_round_and_not_come_to_at_her_limit_says_so_from_her_heading(limit, lies):
    """Nudge 186, item 3, the other half: the tartane's wear of the case above, with her limit
    made 200 s. She has come round (the wind on her larboard side, coming to) and has the wind
    125 degrees on her larboard quarter there, abaft her new beam: she came round but would not
    come to, and her heading says so. Old: "Could not wear: she would not come round." at 201 s.

    Moved (the lead's nudge 240, B6): the order that serves is named, `box her off`, and it
    serves: each case here is full and by on the larboard tack 600 s after it, 75 degrees off at
    1.3 kn, "Boxed her off; braced sharp up on the larboard tack, full and by." (it was named
    nowhere before). The bands: "on the quarter" from ten points to fourteen, "abaft the beam"
    short of it (with her limit made 250 s, 95 degrees off; told "on the larboard quarter"
    before), and from 150 degrees she lies before the wind (150 s, 159 degrees off).

    Moved again (the lead's nudge 255, item 2): her yards short of sharp up for the larboard tack,
    `brace sharp up` is named for `box her off` ("'Box her off' brings her to the wind ..."
    before), and it serves as `box her off` did: 74.4 degrees off at 1.35 kn 600 s on in each
    case (`box her off` 75.4 to 75.5 at 1.34 to 1.35; left alone 80 to 92 degrees off at 0.5 to
    0.6 kn)."""
    world = _under_way_off_groix_in_6_kn("data/ships/tartane.yaml")
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.tick()
    wear = _wear_of(world)
    wear.timing = {**wear.timing, "wear_timeout_s": limit}
    took, ends = _until_the_end(world, n0, 1000)
    assert [e.text for e in ends] == [
        f"Could not wear: she came round but would not come to, {lies}. 'Brace sharp up' brings "
        "her to the wind on this tack and fills her."
    ]
    assert 1 + took == pytest.approx(limit + 1, abs=2)
    assert wear.phase == "come_to" and world.ship.dyn.tack == "larboard"
    n1 = len(world.log.all())
    assert world.submit("brace sharp up").kind == "order.accepted"
    world.run(600)
    said = [e.text for e in world.log.all()[n1:]]
    assert "Braced the main topsail yard; 64° from square." in said, said
    assert world.ship.dyn.tack == "larboard" and -_off(world) == pytest.approx(74.4, abs=0.5)
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(1.35, abs=0.05)


def test_a_wear_in_irons_at_her_limit_is_not_worn_and_names_the_order_that_gives_her_way():
    """The lead's nudge 240, A1, case (i): the topsail-schooner off Groix road in 14 kn (seed 7,
    the wind steady), `get under way`, and `wear ship` at tick 2199. She comes round onto the
    larboard tack and lies there in irons, 43 degrees off the wind with 0.29 kn of sternway, till
    her limit: she has not worn, and the line says how she lies and names the order that serves,
    which does (full and by at six knots 300 s on). Old: "Wore ship; braced sharp up on the
    larboard tack, heading W (268°)." at 3100 (`box her off` serves her too, full and by in 114
    s). Her jib set and her yards at their marks, `set plain sail` is named (`come_round_way_out`,
    by `no_way_out`'s rule). Moved (the lead's nudges 250, item 3, and 251, item 4): her way to
    the quarter knot, 0.29 kn "a quarter knot" where it was "half a knot", and the order said for
    what it does there, "fills her and lets her pay off", where it was "gives her way"."""
    from datetime import datetime

    from tests.test_ports import GROIX_ROAD, at_anchor_in

    world = at_anchor_in(
        GROIX_ROAD,
        ship="data/ships/topsail-schooner.yaml",
        chart="atlantic-east",
        wind_kn=14.0,
        start=datetime(1805, 6, 10, 10, 0),
    )
    assert world.submit("get under way").kind == "order.accepted"
    while world.clock.tick < 2199:
        world.tick()
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    took, ends = _until_the_end(world, n0, 1000)
    assert [e.text for e in ends] == [
        "Could not wear: she came round and lies 43° off the wind in irons, with a quarter knot of "
        "sternway. 'Set plain sail' fills her and lets her pay off."
    ]
    assert world.clock.tick == pytest.approx(3100, abs=2)
    assert world.ship.dyn.tack == "larboard" and -45.0 <= _off(world) <= -40.0
    assert world.ship.dyn.u < 0.0
    assert world.submit("set plain sail").kind == "order.accepted"
    world.run(300)
    assert world.ship.dyn.tack == "larboard" and 60.0 <= -_off(world) <= 75.0
    assert units.ms_to_knots(world.ship.dyn.u) >= 4.0


def test_a_guarda_costas_wear_in_irons_at_her_limit_names_the_order_that_gives_her_way():
    """The lead's nudge 240, A1, case (ii), on a road rebuilt from the reader's words (their
    harness is not in the tree): the guarda-costa by the wind on the larboard tack in 10 kn (seed
    8), her jibs taken in, `tack ship and leave the lateens`, and `wear ship` a minute after the
    tack's end. She comes round and lies in irons on the larboard tack, 48 degrees off with 0.27
    kn of sternway, till her limit. Old: "Wore ship; braced sharp up on the larboard tack, heading
    NE (46°)." (the reader's, 46.5 degrees off with 0.58 kn of sternway). `box her off` does not
    serve her, with no head sail set (56 degrees off with sternway 900 s after it). Moved (the
    lead's nudges 250, item 2, and 251, item 4): her jibs all in, `set the jibs` is named, where
    `set plain sail` was (it sets her jib, and has her the same tick for tick); her way "a quarter
    knot" where it was "half a knot"."""
    scenario = Scenario(
        wind_from_deg=0.0, wind_speed_kn=10.0, ship_heading_deg=67.5, ship_speed_kn=5.0
    )
    world = make_world(8, "data/ships/coastguard-tartane.yaml", scenario)
    world.submit("set plain sail")
    for i in range(600):
        if i % 120 == 0 and i > 240:
            world.submit("trim sails")
        world.tick()
    world.submit("take in the jibs")
    world.run(300)
    n0 = len(world.log.all())
    assert world.submit("tack ship and leave the lateens").kind == "order.accepted"
    took, ends = _until_the_end(world, n0, 1200)
    assert [e.kind for e in ends] == ["ship.tacked"], [e.text for e in ends]
    world.run(60)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    took, ends = _until_the_end(world, n0, 1000)
    assert [e.text for e in ends] == [
        "Could not wear: she came round and lies 48° off the wind in irons, with a quarter knot of "
        "sternway. 'Set the jibs' pays her head off and fills her."
    ]
    assert took == pytest.approx(901, abs=2)
    assert world.ship.dyn.tack == "larboard" and world.ship.dyn.u < 0.0
    assert not any(sl.is_set for sl in scripts.head_sails(world.ship))
    assert world.submit("set the jibs").kind == "order.accepted"
    world.run(300)
    assert world.ship.dyn.tack == "larboard" and 60.0 <= -_off(world) <= 75.0
    assert units.ms_to_knots(world.ship.dyn.u) >= 2.0


@pytest.mark.parametrize(
    "kn, line, off, way, order_kn",
    [
        (
            20.0,
            "Could not wear: she came round and lies 49° off the wind, closer than her course by "
            "it, with a knot and three quarters of headway. 'Brace sharp up' fills her and lets "
            "her pay off.",
            -49.0,
            1.85,
            8.58,
        ),
        (
            14.0,
            "Could not wear: she came round and lies 76° off the wind, with a quarter knot of "
            "headway. 'Brace sharp up' fills her and gives her way.",
            -76.4,
            0.26,
            6.37,
        ),
    ],
    ids=["headway-closer-than-her-course", "by-the-wind-no-headway"],
)
def test_each_half_of_the_wears_limit_rule_holds_alone(kn, line, off, way, order_kn):
    """The lead's nudge 250, item 1: each half of A1's rule (`_worn_at_her_limit`: headway, and
    no closer to the wind than her course by it) shown alone on a real ship, the hermaphrodite
    brig off Groix road (`get under way`, `set plain sail` 60 s after she is under way, `wear
    ship` 300 s on, her limit made 400 s). In 20 kn she comes round with 1.85 kn of headway but
    49 degrees off, closer than her course by it (62.5); in 14 kn by the wind, 76 degrees off, with
    0.26 kn of it, under `WAY_ON_KN`. Neither has worn. Measured with the other half taken out,
    each is still not worn; with its own taken out each was told "Wore ship; come to on the
    larboard tack" (heading W (274°) in 20 kn, NW by W (301°) in 14). Her yards short of sharp up
    for that tack, `brace sharp up` is named and serves: 67.5 degrees off at 8.58 and 6.37 kn
    600 s on."""
    from tests.test_ports import GROIX_ROAD, at_anchor_in

    world = at_anchor_in(
        GROIX_ROAD, ship="data/ships/hermaphrodite-brig.yaml", chart="atlantic-east", wind_kn=kn
    )
    n0 = len(world.log.all())
    assert world.submit("get under way").kind == "order.accepted"
    while not [e for e in world.log.all()[n0:] if e.kind == "ship.under_way"]:
        world.tick()
        assert world.clock.tick < 4000
    world.run(60)
    world.submit("set plain sail")
    world.run(300)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.tick()
    wear = _wear_of(world)
    wear.timing = {**wear.timing, "wear_timeout_s": 400.0}
    took, ends = _until_the_end(world, n0, 1000)
    assert [e.text for e in ends] == [line]
    assert 1 + took == pytest.approx(401, abs=2)
    assert world.ship.dyn.tack == "larboard" and _off(world) == pytest.approx(off, abs=0.5)
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(way, abs=0.05)
    assert world.submit("brace sharp up").kind == "order.accepted"
    world.run(600)
    assert world.ship.dyn.tack == "larboard" and -_off(world) == pytest.approx(67.5, abs=0.5)
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(order_kn, abs=0.05)


@pytest.mark.parametrize(
    "kn, tick, line, order_kn",
    [
        (
            20.0,
            2623,
            "Could not wear: she came round and lies 45° off the wind in irons, with a knot and a "
            "half of sternway. 'Set the jibs' pays her head off and fills her.",
            6.85,
        ),
        (
            25.0,
            2183,
            "Could not wear: she came round and lies 42° off the wind in irons, with two knots of "
            "sternway. 'Set the jibs' pays her head off and fills her.",
            8.14,
        ),
    ],
)
def test_the_brig_in_irons_at_her_wears_limit_is_told_the_order_that_serves_her(
    kn, tick, line, order_kn
):
    """The lead's nudge 251, item 3: the brig in 20 to 25 kn was told she lay 40 degrees off in
    irons with two knots of sternway, no order named, and lay so 16 minutes on. Her road (seed 7,
    1805-06-12 at noon, the wind from the north steady, her head ENE at 5 kn): `set plain sail`
    and `trim sails` every 120 s after 300 s, to 900 s; `take in the jibs` and 300 s; `tack ship`
    (in 25 kn refused, too little way to stay) and `wear ship` 60 s after the tack's end, her limit
    made 900 s. Her jibs all in, `set the jibs` is named, and has her full and by 300 s on (68
    degrees off at 6.85 and 8.14 kn); left alone she lies as she was 960 s on, and `set plain
    sail` (her jib alone, her flying jib being in plain sail's furled list) served her in 20 kn
    and left her in irons in 25; `box her off` left her in irons, or had her round past the wind
    and back. `take in the spanker` serves her too (68 degrees off at 6.7 kn in 25 kn)."""
    from datetime import datetime

    scenario = Scenario(
        start_time=datetime(1805, 6, 12, 12, 0),
        wind_from_deg=0.0,
        wind_speed_kn=kn,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=67.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, "data/ships/brig.yaml", scenario)
    world.submit("set plain sail")
    for i in range(900):
        if i % 120 == 0 and i > 300:
            world.submit("trim sails")
        world.tick()
    world.submit("take in the jibs")
    world.run(300)
    n0 = len(world.log.all())
    if world.submit("tack ship").kind == "order.accepted":
        took, ends = _until_the_end(world, n0, 1500)
        assert [e.kind for e in ends] == ["ship.tacked"], [e.text for e in ends]
        world.run(60)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.tick()
    wear = _wear_of(world)
    wear.timing = {**wear.timing, "wear_timeout_s": 900.0}
    took, ends = _until_the_end(world, n0, 2500)
    assert [e.text for e in ends] == [line]
    assert world.clock.tick == tick and world.ship.dyn.u < 0.0
    left = _restore(replay.checkpoint_bytes(world))
    assert world.submit("set the jibs").kind == "order.accepted"
    world.run(300)
    assert abs(_off(world)) == pytest.approx(67.5, abs=1.0)
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(order_kn, abs=0.05)
    left.run(960)
    assert abs(_off(left)) < 50.0 and left.ship.dyn.u < 0.0


def test_the_bilander_in_irons_at_her_wears_limit_is_told_to_box_her_off_for_her_settee():
    """The order read from her settee (`come_round_way_out`: a settee set with head yards, `box her
    off`), pinned on the committed bilander (the lead's nudge 255: taken out, nothing failed). By
    the wind on the larboard tack in 20 kn (seed 7, the wind from the north steady, her head ENE
    at 5 kn), `set plain sail` and `trim sails` every 120 s after 240 s, to 600 s; `wear ship`,
    her limit made 400 s. She comes round and lies in irons on the starboard tack, 58 degrees off
    with 1.15 kn of sternway, her main settee set. `box her off` hauls it up with her after sails
    and braces her head yards abox, and has her 75.7 degrees off at 3.99 kn 600 s on. With the
    settee's rule taken out her jibs all in name `set the jibs`, which leaves her in irons, 55.6
    degrees off with 1.15 kn of sternway 600 s on; so the line is pinned with what each does."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=20.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=67.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, "data/ships/bilander.yaml", scenario)
    world.submit("set plain sail")
    for i in range(600):
        if i % 120 == 0 and i > 240:
            world.submit("trim sails")
        world.tick()
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.tick()
    wear = _wear_of(world)
    wear.timing = {**wear.timing, "wear_timeout_s": 400.0}
    took, ends = _until_the_end(world, n0, 1000)
    assert [e.text for e in ends] == [
        "Could not wear: she came round and lies 58° off the wind in irons, with a knot and a "
        "quarter of sternway. 'Box her off' pays her head off and fills her."
    ]
    assert world.clock.tick == 1355 and world.ship.dyn.tack == "starboard"
    assert [sl.id for sl in scripts.settees(world.ship)] == ["main.settee"]
    jibs = _restore(replay.checkpoint_bytes(world))
    assert world.submit("box her off").kind == "order.accepted"
    world.run(600)
    assert _off(world) == pytest.approx(75.7, abs=0.5)
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(3.99, abs=0.05)
    assert jibs.submit("set the jibs").kind == "order.accepted"
    jibs.run(600)
    assert _off(jibs) == pytest.approx(55.6, abs=0.5) and jibs.ship.dyn.u < 0.0


def _given_up_on_the_brig_road(
    name: str, kn: float, hour: int, jibs_in: bool, limit: float
) -> tuple[World, list]:
    """The brig test's road (seed 7, 1805-06-12 at `hour`, the wind from the north steady, her
    head ENE at 5 kn): `set plain sail` and `trim sails` every 120 s after 300 s, to 900 s;
    `take in the jibs` where `jibs_in`; 300 s; `tack ship` and `wear ship` 60 s after the tack's
    end, her limit made `limit`. The world at the wear's end, and its line."""
    from datetime import datetime

    scenario = Scenario(
        start_time=datetime(1805, 6, 12, hour, 0),
        wind_from_deg=0.0,
        wind_speed_kn=kn,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=67.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, f"data/ships/{name}.yaml", scenario)
    world.submit("set plain sail")
    for i in range(900):
        if i % 120 == 0 and i > 300:
            world.submit("trim sails")
        world.tick()
    if jibs_in:
        world.submit("take in the jibs")
    world.run(300)
    n0 = len(world.log.all())
    assert world.submit("tack ship").kind == "order.accepted"
    took, ends = _until_the_end(world, n0, 1500)
    assert [e.kind for e in ends] == ["ship.tacked"], [e.text for e in ends]
    world.run(60)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.tick()
    wear = _wear_of(world)
    wear.timing = {**wear.timing, "wear_timeout_s": limit}
    took, ends = _until_the_end(world, n0, 1500)
    return world, ends


def _lies(world: World) -> tuple[float, float, str]:
    """Her angle off the wind (degrees, on her larboard side less than nought), her way (knots)
    and her tack."""
    return _off(world), units.ms_to_knots(world.ship.dyn.u), world.ship.dyn.tack


def test_the_brig_in_irons_under_her_plain_sail_is_told_to_take_in_her_spanker():
    """The lead's nudge 255, item 1: the brig under her plain sail, in irons at her wear's limit,
    reached the chooser's last row and was told no order ("lies 40° off the wind in irons, with
    a knot and three quarters of sternway.", 20 kn by day at 1,812). With her spanker set and no
    other row, `take in the spanker` is named: by night in 15 kn, her limit 900 s, she lies 43
    degrees off at 2619 with 1.3 kn of sternway and so lies 960 s on left alone, and taking it in
    has her 67.5 degrees off at 4.2 kn 600 s on; `set the jibs`, `brace sharp up` and `box her
    off` each leave her in irons or off and on it."""
    world, ends = _given_up_on_the_brig_road("brig", 15.0, 2, False, 900.0)
    assert [e.text for e in ends] == [
        "Could not wear: she came round and lies 43° off the wind in irons, with a knot and a "
        "quarter of sternway. 'Take in the spanker' fills her and lets her pay off."
    ]
    assert world.clock.tick == 2619
    alone = _restore(replay.checkpoint_bytes(world))
    assert world.submit("take in the spanker").kind == "order.accepted"
    world.run(600)
    off, way, tack = _lies(world)
    assert tack == "larboard" and off == pytest.approx(-67.5, abs=0.5)
    assert way == pytest.approx(4.2, abs=0.05)
    alone.run(960)
    off, way, tack = _lies(alone)
    assert tack == "larboard" and off == pytest.approx(-43.4, abs=0.5) and way < 0.0


def test_a_wear_given_up_abaft_the_beam_is_told_to_brace_sharp_up_and_comes_to_on_her_tack():
    """The lead's nudge 255, item 2: "'Box her off' brings her to the wind on this tack" was
    untrue of the corvette in 25 kn, 113 degrees on her quarter, and of the sixty-four in 20 kn at
    162: each came to 67.5 degrees off on the tack she came from. Her yards short of sharp up for
    the tack she lies on, `brace sharp up` is named and does what its words say: the corvette by
    night in 20 kn, her jibs set and her limit 250 s, given up at 1746 with the wind 113 degrees on
    her larboard quarter, braced sharp up is 67.5 degrees off on the larboard tack at 6.63 kn 600
    s on; boxed off, she is 67.5 degrees off on the starboard tack."""
    world, ends = _given_up_on_the_brig_road("corvette-20", 20.0, 2, False, 250.0)
    assert [e.text for e in ends] == [
        "Could not wear: she came round but would not come to, the wind 113° on the larboard "
        "quarter. 'Brace sharp up' brings her to the wind on this tack and fills her."
    ]
    assert world.clock.tick == 1746
    boxed = _restore(replay.checkpoint_bytes(world))
    assert world.submit("brace sharp up").kind == "order.accepted"
    world.run(600)
    off, way, tack = _lies(world)
    assert tack == "larboard" and off == pytest.approx(-67.5, abs=0.5)
    assert way == pytest.approx(6.63, abs=0.05)
    assert boxed.submit("box her off").kind == "order.accepted"
    boxed.run(600)
    off, way, tack = _lies(boxed)
    assert tack == "starboard" and off == pytest.approx(67.5, abs=0.5)


@pytest.mark.parametrize(
    "kn, hour, limit, tick, line, named, other",
    [
        (
            25.0,
            12,
            250.0,
            1710,
            "Could not wear: she came round and lies 84° off the wind, with three quarters of a "
            "knot of sternway, eight of her yards still braced for the starboard tack. 'Brace "
            "sharp up' fills her and gives her way.",
            ("brace sharp up", 7.44),
            ("set the jibs", -159.9),
        ),
        (
            20.0,
            2,
            900.0,
            2634,
            "Could not wear: she came round and lies 31° off the wind in irons, with a knot and a "
            "quarter of sternway. 'Set the jibs' pays her head off and fills her.",
            ("set the jibs", 6.6),
            ("brace sharp up", -47.8),
        ),
    ],
    ids=["her-yards-braced-for-the-other-tack", "her-yards-short-of-it"],
)
def test_the_frigate_with_her_jibs_in_and_her_yards_short_is_told_the_row_that_serves(
    kn, hour, limit, tick, line, named, other
):
    """The lead's nudge 255, item 3: the chooser's rows `set the jibs` (her jibs all in) and
    `brace sharp up` (her yards short of sharp up) were in an order nothing pinned, and the
    frigate with her jibs in, in 25 kn at 1,710, was told to set them, fell off to 154 degrees, and
    only `brace sharp up` served. Pinned on that frigate, who has both: where any of her yards is
    `ABACK_FROM_MARK_DEG` or more from sharp up for the tack she lies on, braced for the other,
    `brace sharp up` comes first (25 kn by day: 67.5 degrees off at 7.44 kn 960 s on, and set
    the jibs leaves her 160 degrees off); short of it, `set the jibs` (20 kn by night: 67.5
    degrees off at 6.6 kn, and braced she lies in irons)."""
    world, ends = _given_up_on_the_brig_road("frigate-36", kn, hour, True, limit)
    assert [e.text for e in ends] == [line]
    assert world.clock.tick == tick
    tried = _restore(replay.checkpoint_bytes(world))
    assert world.submit(named[0]).kind == "order.accepted"
    world.run(960)
    off, way, tack = _lies(world)
    assert tack == "larboard" and off == pytest.approx(-67.5, abs=0.5)
    assert way == pytest.approx(named[1], abs=0.05)
    assert tried.submit(other[0]).kind == "order.accepted"
    tried.run(960)
    off, way, tack = _lies(tried)
    assert off == pytest.approx(other[1], abs=0.5)


def test_a_wear_beam_on_with_her_yards_braced_for_the_other_tack_is_not_worn():
    """The lead's nudge 255, item 5: the sixty-four lying beam-on at 1.6 kn, her yards 103 degrees
    from their marks, was told "Wore ship; come to on the larboard tack": true of her tack and
    heading, generous in "wore". With a yard `ABACK_FROM_MARK_DEG` or more from sharp up for the
    tack she lies on she has not worn (`_worn_at_her_limit`): in 25 kn by day, her jibs in and her
    limit 250 s, at 1700 she is 89 degrees off with 1.6 kn of headway and eight yards braced for
    the starboard tack; left alone she falls off to 149 degrees 960 s on, and `brace sharp up`
    has her 67.5 degrees off at 7.41 kn."""
    world, ends = _given_up_on_the_brig_road("sixty-four", 25.0, 12, True, 250.0)
    assert [e.text for e in ends] == [
        "Could not wear: she came round and lies 89° off the wind, with a knot and three quarters "
        "of headway, eight of her yards still braced for the starboard tack. 'Brace sharp up' "
        "fills her and gives her way."
    ]
    assert world.clock.tick == 1700
    alone = _restore(replay.checkpoint_bytes(world))
    assert world.submit("brace sharp up").kind == "order.accepted"
    world.run(960)
    off, way, tack = _lies(world)
    assert tack == "larboard" and off == pytest.approx(-67.5, abs=0.5)
    assert way == pytest.approx(7.41, abs=0.05)
    alone.run(960)
    off, way, tack = _lies(alone)
    assert tack == "larboard" and off == pytest.approx(-149.3, abs=0.5)


def test_a_boat_come_round_and_not_come_to_at_her_limit_is_told_to_set_her_lug():
    """The lead's nudge 251, item 4: the five boats of today's twenty-two in 15 and 25 kn were told
    at 4801 that "'Box her off' brings her to the wind on this tack and fills her", an order
    refused a boat ("She has no head yards to brace abox."). Her lug not set, `set the lug` is
    named (`to_the_wind_out`), and serves. The yawl on the twenty-two's road in 15 kn by day
    (seed 7, 1805-06-12 at noon, the wind from the north steady, her head WNW at 5 kn; the road's
    orders, each refused a boat but `wear ship` at 3900): 99 degrees abaft the larboard beam at
    0.6 kn at her limit, and 300 s after `set the lug` by the wind on that tack, 67.4 degrees off
    at 3.42 kn; left alone, as she was. The five so measured in 15 kn by day and 25 kn by night:
    67 to 68 degrees off at 3.4 to 5.7 kn 300 s on."""
    from datetime import datetime

    scenario = Scenario(
        start_time=datetime(1805, 6, 12, 12, 0),
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, "data/ships/boat-yawl-16.yaml", scenario)
    world.run(3900)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    took, ends = _until_the_end(world, n0, 1000)
    assert [e.text for e in ends] == [
        "Could not wear: she came round but would not come to, the wind 99° abaft the larboard "
        "beam. 'Set the lug' brings her to the wind on this tack and fills her."
    ]
    assert world.clock.tick == 4801 and not world.ship.sails["lug"].is_set
    assert world.submit("box her off").kind == "order.rejected"
    assert world.submit("set the lug").kind == "order.accepted"
    world.run(300)
    assert world.ship.dyn.tack == "larboard" and -_off(world) == pytest.approx(67.4, abs=0.5)
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(3.42, abs=0.05)


def test_a_wear_for_a_course_abaft_the_beam_steady_at_her_limit_is_worn_for_it(brig_settled):
    """The lead's nudge 240, B3: `_steady_on_her_new_course` is the one test that tells a wear for
    a course with the wind abaft her beam worn at her limit. The brig by the wind in 15 kn,
    `steer SW`, worn round for it: steady on it at 127 s, the wind 140 degrees on her starboard
    quarter, her yards still being trimmed for it. With her limit reached there she is worn;
    without the test, "she came round but would not come to, the wind 140° on the starboard
    quarter" (measured with it taken out). On `a4d3bed1` her yards were trimmed for the course
    before the line, at 320 s ("Wore ship; braced for the course ordered"). Moved (A1b's other
    road, the lead's nudge 249): told at 127 s, her yards left as they are and the line true of
    them, every one short of the course's trim by up to 55 degrees, naming `trim sails`, which
    has her at 5.46 kn 120 s on (3.48 kn with no order, 4.99 after `brace sharp up`)."""
    world = _restore(brig_settled)
    n0 = len(world.log.all())
    reply = world.submit("steer SW")
    assert "she is worn round for it" in reply.text, reply.text
    world.tick()
    wear = _wear_of(world)
    steady = units.deg_to_rad(5.0)
    while (
        wear.phase != "come_to"
        or abs(units.wrap_pi(world.ship.dyn.heading - wear.new_course)) > steady
    ):
        world.tick()
        assert not [e for e in world.log.all()[n0:] if e.kind in ENDS]
    assert wear.for_the_course and wear.t == pytest.approx(127.0, abs=5)
    assert 135.0 <= _off(world) <= 145.0  # abaft her beam, on the starboard quarter
    wear.timing = {**wear.timing, "wear_timeout_s": wear.t}
    took, ends = _until_the_end(world, n0, 300)
    assert [e.text for e in ends] == [
        "Wore ship; come to for the course ordered on the starboard tack, heading SW (225°); her "
        "yards short of their trim for it, by up to 55°. 'Trim sails' trims them."
    ]
    assert wear.t == pytest.approx(128.0, abs=5)
    assert world.submit("trim sails").kind == "sail.trimmed"
    world.run(120)
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(5.46, abs=0.05)


@pytest.fixture(scope="module")
def seventy_four_to_wear() -> bytes:
    """The seventy-four in 25 kn by night, today's twenty-two's road, the recipe whole (the lead's
    nudge 251, item 1): `data/ships/seventy-four.yaml`, seed 7, 1805-06-12 at 02:00, the wind
    from the north at 25 kn steady (no gusts, no shifts), her head WNW (292.5 degrees) at 5 kn
    on the starboard tack; `set plain sail`, and `trim sails` every 120 s after the first 300 s,
    to 900 s; `heave to` and 900 s; `fill away` and 600 s; `lie a-try` and 900 s; `fill away` and
    600 s: tick 3900, where the twenty-two gives her `wear ship` (`_the_seventy_fours_wear`:
    `set all sail` at 4500 and `make all sail` at 4800)."""
    from datetime import datetime

    scenario = Scenario(
        start_time=datetime(1805, 6, 12, 2, 0),
        wind_from_deg=0.0,
        wind_speed_kn=25.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, "data/ships/seventy-four.yaml", scenario)
    world.submit("set plain sail")
    for i in range(900):
        if i % 120 == 0 and i > 300:
            world.submit("trim sails")
        world.tick()
    world = _restore(replay.checkpoint_bytes(world))
    for order, seconds in (("heave to", 900), ("fill away", 600), ("lie a-try", 900)):
        world.submit(order)
        world.run(seconds)
    world.submit("fill away")
    world.run(600)
    return replay.checkpoint_bytes(world)


def _the_seventy_fours_wear(settled: bytes, limit: float | None) -> tuple[World, int, list]:
    """Her wear of the twenty-two: `wear ship`, `set all sail` 600 s on and `make all sail` 300 s
    after that, to the wear's end; `limit`, her limit made that many seconds."""
    world = _restore(settled)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.tick()
    if limit is not None:
        wear = _wear_of(world)
        wear.timing = {**wear.timing, "wear_timeout_s": limit}
    world.run(599)
    world.submit("set all sail")
    world.run(300)
    world.submit("make all sail")
    took, ends = _until_the_end(world, n0, 2500)
    return world, 900 + took, ends


def test_the_seventy_fours_wear_at_her_limit_leaves_her_yards_and_names_the_order_that_braces_them(
    seventy_four_to_wear,
):
    """A1b's other road (the lead's nudge 249): the seventy-four's wear in 25 kn by night, today's
    twenty-two's, comes steady on ENE and reaches her limit 70 degrees off at 1.7 kn, twelve of
    her yards short of sharp up by up to 43 degrees: the hands were setting her sail. She is told
    so, her yards left as they are, and `brace sharp up` named; given then, it has every yard at
    its mark in 90 s, her way down to 0.22 kn and never sternway, and 960 s on she is 67.5 degrees
    off at 9.75 kn (7.02 kn with no order). On `aad5a402`: "Wore ship; braced sharp up on the
    larboard tack, heading ENE (68°)." of the yards half-way. On `a4d3bed1`, her yards braced on
    to their marks before the line, she lost her way and at 5000 was told "Could not wear: she
    came round and lies 37° off the wind in irons, with a knot of sternway.", 1.3 kn 960 s on."""
    world, took, ends = _the_seventy_fours_wear(seventy_four_to_wear, None)
    assert [e.text for e in ends] == [
        "Wore ship; come to on the larboard tack, heading ENE (68°); twelve of her yards short of "
        "sharp up, by up to 43°. 'Brace sharp up' braces them."
    ]
    assert world.clock.tick == 4801 and took == 901
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(1.66, abs=0.05)
    assert world.submit("brace sharp up").kind == "order.accepted"
    head, after = scripts.head_and_after_yards(world.ship)
    least = 99.0
    for s in range(960):
        world.tick()
        least = min(least, units.ms_to_knots(world.ship.dyn.u))
        if s + 1 == 120:
            yards = after + head
            assert [y.brace_angle for y in yards] == pytest.approx([-y.brace_limit for y in yards])
    assert least == pytest.approx(0.22, abs=0.02)
    assert -_off(world) == pytest.approx(67.5, abs=0.5)
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(9.75, abs=0.05)


def test_the_seventy_fours_wear_ending_with_sternway_is_told_how_she_lies(seventy_four_to_wear):
    """The lead's nudges 249 and 251, item 2, the wear's own end short of her limit: the same wear
    with her limit made 3000 s comes to on ENE with her yards at their marks at 5053, 63 degrees
    off with 1.6 kn of sternway. She is worn, and sails on by herself from there: the line says
    what is true of her way at that second and no more, not "in irons". Before (`a4d3bed1` and
    the trunk) "Wore ship; braced sharp up on the larboard tack, heading ENE (68°)." there, her
    sternway unsaid; nudge 249's first answer read it as her limit and said "Could not wear: she
    came round and lies 63° off the wind, with a knot and a half of sternway.". The wear ends
    where it did and she is left as she was: 9.47 kn 67.4 degrees off at 5490."""
    world, took, ends = _the_seventy_fours_wear(seventy_four_to_wear, 3000.0)
    assert [e.text for e in ends] == [
        "Wore ship; braced sharp up on the larboard tack, heading ENE (68°); she has sternway yet."
    ]
    assert world.clock.tick == 5053
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(-1.6, abs=0.1)
    world.run(5490 - 5053)
    assert -_off(world) == pytest.approx(67.4, abs=0.5)
    assert units.ms_to_knots(world.ship.dyn.u) == pytest.approx(9.47, abs=0.05)


@pytest.mark.parametrize(
    "kn, said",
    [
        (0.13, "a quarter knot"),
        (0.29, "a quarter knot"),
        (0.6, "half a knot"),
        (0.8, "three quarters of a knot"),
        (1.0, "a knot"),
        (1.6, "a knot and a half"),
        (1.8, "a knot and three quarters"),
        (2.0, "two knots"),
        (5.84, "five knots and three quarters"),
    ],
)
def test_a_wear_given_up_says_her_way_to_the_nearest_quarter_knot(kn, said):
    """The lead's nudge 251, item 4: the wear's line at her limit said 0.29 kn of sternway "half a
    knot" (`_knots`, to the half knot, which the lying-to lines keep); it says her way to the
    nearest quarter knot (`quarter_knots`), the topsail-schooner's 0.29 kn "a quarter knot"."""
    assert scripts.quarter_knots(kn) == said


@pytest.mark.parametrize(
    "u_kn, said",
    [
        (-0.6, "; she has sternway yet"),
        (-0.13, "; she has sternway yet"),
        (-0.1, ""),
        (0.0, ""),
        (0.3, ""),
    ],
)
def test_a_wears_own_end_with_sternway_yet_says_so(u_kn, said):
    """The lead's nudges 249 and 251, item 2: the wear's own end, short of her limit, is said with
    sternway where she has an eighth of a knot of it or more ("Wore ship; braced sharp up on the
    larboard tack, heading ENE (68°); she has sternway yet."), and not "in irons": she sails on by
    herself from there (`way_yet_words`; the seventy-four's case below). Under it nothing is said,
    as before: `test_evolutions.py`'s harness, which turns her with no water under her, her way 0,
    keeps its lines."""
    assert scripts.way_yet_words(u_kn) == said


@pytest.mark.parametrize(
    "short, of, most, for_the_course, said",
    [
        (1, 1, 12, False, "; her yard short of sharp up, by 12°. 'Brace sharp up' braces it"),
        (1, 1, 30, True, "; her yard short of its trim for it, by 30°. 'Trim sails' trims it"),
        (
            1,
            11,
            1,
            False,
            "; one of her yards short of sharp up, by up to 1°. 'Brace sharp up' braces them",
        ),
        (
            7,
            7,
            6,
            False,
            "; her yards short of sharp up, by up to 6°. 'Brace sharp up' braces them",
        ),
        (
            7,
            12,
            6,
            True,
            "; seven of her yards short of their trim for it, by up to 6°. 'Trim sails' trims them",
        ),
    ],
)
def test_the_yards_left_short_at_her_limit_are_said_of_one_yard_and_of_many(
    short, of, most, for_the_course, said
):
    """The lead's nudge 255, item 5: of a ship whose one braced yard is short "one of her yards"
    was said (`yards_short_words`); it is "her yard", by how much, and the order "braces it"."""
    assert scripts.yards_short_words(short, of, most, for_the_course) == said


@pytest.mark.parametrize(
    "off, way_kn, braced_for_the_old_tack, worn",
    [
        (76.0, 1.85, False, True),
        (49.0, 1.85, False, False),
        (76.0, 0.26, False, False),
        (49.0, 0.26, False, False),
        (76.0, 1.85, True, False),
    ],
    ids=[
        "by-the-wind-with-headway",
        "closer-than-her-course",
        "no-headway",
        "neither",
        "her-yards-braced-for-the-old-tack",
    ],
)
def test_each_half_of_the_wears_limit_rule_on_its_own_reading(
    off, way_kn, braced_for_the_old_tack, worn
):
    """The lead's nudge 255, item 5: each half of A1's rule (`_worn_at_her_limit`) pinned in the
    fast tier, as `test_each_half_of_the_wears_limit_rule_holds_alone` pins it on her road in
    the slow: the hermaphrodite brig's wear come to on her new side, her heading off her new
    course, read at the figures that test measured (49 and 76 degrees off; 1.85 and 0.26 kn), her
    yards braced sharp up for the new tack. With headway and no closer than her course by the
    wind she has worn; closer than it, or with no headway, she has not, whichever half is taken
    out. Nor has she with her yards still braced for the tack she came from (item 5: the
    sixty-four beam-on at 1.6 kn, her yards 103 degrees from their marks, "Wore ship")."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=14.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=67.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, "data/ships/hermaphrodite-brig.yaml", scenario)
    assert world.submit("wear ship").kind == "order.accepted"
    world.tick()
    wear = _wear_of(world)
    ch = scripts.close_hauled_true_angle(world.ship)
    assert units.rad_to_deg(ch) - 5.0 == pytest.approx(62.5, abs=0.5)  # her course by the wind
    wear.phase = "come_to"
    wear.new_course = world.ship.dyn.heading + 30.0 * DEG  # her heading 30 degrees off it
    for yard in wear.after + wear.head:
        sharp_up = -wear.sign * yard.brace_limit  # for her new tack
        yard.brace_angle = -sharp_up if braced_for_the_old_tack else sharp_up
    world.ship.dyn.u = units.knots_to_ms(way_kn)
    rel = -wear.sign * off * DEG  # the wind on her new side
    assert not wear._steady_on_her_new_course()
    assert wear._worn_at_her_limit(rel, ch) is worn


def test_what_gives_her_way_is_joined_to_her_line_one_way():
    """The lead's nudge 250, item 3: the wear's line joined her watch's cast with a full stop
    ("... sternway. her watch is casting her head") where `_no_way_words` used a semicolon. One
    join for both (`with_the_way_out`): the cast, no order, after a semicolon; an order as a
    sentence of its own. On a built state (no wear on a road here ends so with her watch casting):
    the guarda-costa loaded, 0.29 kn of sternway, given up 45 degrees off on the larboard tack."""
    ship = load_ship("data/ships/coastguard-tartane.yaml")
    ship.dyn.u = -0.15  # m/s: 0.29 kn of sternway
    rel, least = -45.0 * DEG, 62.5 * DEG
    lies = "she came round and lies 45° off the wind in irons, with a quarter knot of sternway"
    ship.extra[scripts.LATEEN_CAST] = {}
    assert scripts.wear_come_round_words(ship, rel, least) == (f"{lies}; {scripts.NO_WAY_CASTING}")
    del ship.extra[scripts.LATEEN_CAST]
    assert scripts.wear_come_round_words(ship, rel, least) == (
        f"{lies}. 'Set the jibs' pays her head off and fills her"
    )
    said = "Filled away, she has lost her way"
    assert scripts.with_the_way_out(said, scripts.NO_WAY_CAST_COMING) == (
        f"{said}; {scripts.NO_WAY_CAST_COMING}"
    )
    assert scripts.with_the_way_out(said, scripts.NO_WAY_TRIM) == f"{said}. {scripts.NO_WAY_TRIM}"
    assert scripts.with_the_way_out(said, None) == said


@pytest.mark.parametrize(
    "heading, line",
    [
        (
            160.0,
            "Tacked; she lies before the wind, the wind on her larboard quarter, heading SSE "
            "(160°).",
        ),
        (
            200.0,
            "Tacked; she lies before the wind, the wind on her starboard quarter, heading SSW "
            "(200°).",
        ),
        (149.0, "Tacked; braced up on the starboard tack, heading "),
    ],
)
def test_a_tack_ending_before_the_wind_says_she_lies_before_it_braced_on_no_tack(
    brig_settled, heading, line
):
    """The lead's nudge 240, B4: a tack that ends 150 degrees or more off the wind says she lies
    before the wind, the wind on the quarter it is on, and not that she is braced up on a tack
    (`TackScript._before_the_wind_words`). The trading polacre (her file is not in this tree),
    tacked on the trial harness of nudge 195 from 17 kn, ended so in 7 tacks of 40 and from 20 kn
    in 2, 151 to 178 degrees off: "Missed stays and wore round; she lies before the wind, the wind
    on her larboard quarter, heading S by E (167°)." where it was "...; braced up on the larboard
    tack, heading S by E (167°), but she has fallen off: she lies 165° off the wind with three
    knots of way." (the reader's 4 of 19 and 3 of 40, 153 to 172 degrees off). No ship in this
    tree ends so on a harness here, so the line is read as her end reads it, from a tack in hand
    with her head put where the end would find it: the brig's, from the larboard tack in 15 kn;
    short of 150 degrees, as before."""
    world = _restore(brig_settled)
    assert world.submit("tack ship").kind == "order.accepted"
    world.tick()
    runner = world.ship.extra["evolutions"]
    (inst,) = [i for i in runner.instances if isinstance(i.script, scripts.TackScript)]
    assert world.wind.direction_from == 0.0  # her settle's steady wind from the north
    world.ship.dyn.heading = units.deg_to_rad(heading)
    said = runner._format(inst, inst.evo.on_complete.log)
    assert said.startswith(line) and "fallen off" not in said, said
    assert ("braced up" in said) is (heading == 149.0), said


def test_the_stern_watch_unsays_round_by_the_stern_when_the_wind_crosses_back():
    """The lead's nudge 240, B3, fault 85's watch (`TackScript._watch_the_stern`): the wind abaft
    her beam on her old tack's side and then on the new, she has gone round by the stern; crossed
    back to the old side, she has not, and the end's line is "Tacked" (only the crossing to the
    new side was tested). Forward of the beam the side is forgotten."""
    import math

    tack = scripts.TackScript.__new__(scripts.TackScript)
    tack.sign = 1.0  # from the starboard tack: the wind on her starboard side is the old side
    aft = math.radians(150.0)
    tack._watch_the_stern(aft)
    assert not tack.by_the_stern and tack.aft_side == 1.0
    tack._watch_the_stern(-aft)
    assert tack.by_the_stern and tack.aft_side == -1.0
    tack._watch_the_stern(aft)
    assert not tack.by_the_stern and tack.aft_side == 1.0
    tack._watch_the_stern(math.radians(-60.0))
    assert tack.aft_side == 0.0
    tack._watch_the_stern(-aft)
    assert not tack.by_the_stern  # the side forgotten: no crossing seen


@pytest.mark.parametrize("kn, said", [(18.6, "19 knots"), (17.4, "17 knots")])
def test_the_wind_at_ready_about_is_said_in_whole_knots_rounded(kn, said):
    """The lead's nudge 240, B3: the wind said at "ready about" from a fresh breeze
    (`TackScript._say_held_aback`) is rounded to the whole knot, not cut down: 18.6 kn is "19
    knots" (the knots cut down, it was "18 knots", and no test told it, the pins being at 19.4
    and 25 kn)."""
    tack = scripts.TackScript.__new__(scripts.TackScript)
    tack.ship = load_ship("data/ships/brig.yaml")
    tack.held_aback_kn = kn
    tack._say_held_aback()
    assert tack.ship.notes[-1][2] == (
        f"The wind {said}, a fresh breeze: {scripts.HELD_ABACK_WORDS}"
    ), tack.ship.notes[-1][2]


def test_the_guarda_costa_with_her_jibs_in_comes_to_the_new_tack_with_her_mizen_eased():
    """The lead's nudge 240, A2 (nudge 178, item 2, ruling (a)): at the tack's final trim the
    aftermost lateen eased as she pays off is left eased for the paid-off branch to draw
    (`TackScript._draw_on_new_tack`). The guarda-costa by the wind on the starboard tack in 10 kn,
    her jibs taken in after 200 s, `tack ship and leave the lateens`: tacked at 158 s on ENE (68°)
    (her lateens on their masts, as the order leaves them), and 300 s on 67 degrees off at 1.8
    kn. With the ease drawn at the final trim (the three lines
    taken out): 408 s, "heading NE (49°)", and 300 s on 48 degrees off with half a knot of
    sternway (docs/dev/TuningNotes.md, "The eased mizen")."""
    world = _restore(_settle("data/ships/coastguard-tartane.yaml", 292.5, 10.0, jibs_in=True))
    assert not any(sl.is_set for sl in scripts.head_sails(world.ship))
    n0 = len(world.log.all())
    assert world.submit("tack ship and leave the lateens").kind == "order.accepted"
    took, ends = _until_the_end(world, n0, 900)
    assert [e.text for e in ends] == [
        "Tacked; braced up on the larboard tack, heading ENE (68°), the lateens on their masts."
    ], [e.text for e in ends]
    assert took == pytest.approx(158, abs=5)
    world.run(300)
    assert world.ship.dyn.tack == "larboard" and 60.0 <= -_off(world) <= 75.0
    assert units.ms_to_knots(world.ship.dyn.u) >= 1.5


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


def _fresh_breeze_tack(order: str, tmp_path) -> list[str]:
    """The polacre probe with a mizen topsail, as her builder's polacre carries one, her lateens
    dipping: settled by the wind in 20 kn, steady (all hands, plain sail braced sharp up, half an
    hour and ten minutes trimmed), `order` given, fifteen minutes; the lines of her tack."""
    from test_lateen_whole import _dipping

    tmp_path.mkdir(parents=True, exist_ok=True)
    path = write_ship(_dipping(polacre_with_mizen_topsail_doc()), tmp_path, "polm")
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=20.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
        start_time=datetime(1805, 6, 1, 10, 0, 0),
    )
    world = make_world(7, str(path), scenario)
    for given in ("call all hands", "set plain sail", "brace sharp up on the starboard tack"):
        world.submit(given)
    world.run(1800)
    for i in range(600):
        if i % 120 == 0:
            world.submit("trim sails")
        world.tick()
    n0 = len(world.log.all())
    assert world.submit(order).kind == "order.accepted"
    world.run(900)
    return [e.text for e in world.log.all()[n0:]]


def test_nudge_263_in_a_fresh_breeze_she_is_told_to_leave_her_lateens_and_rises_her_main_tack(
    tmp_path,
):
    """The lead's nudge 263, two of its words on her tack in a fresh breeze, her main yards held
    aback as a ship's head yards are. At "ready about", `tack ship` shifting her lateens in stays,
    the warning names the order that leaves them (`scripts.LEAVE_LATEENS_SERVES`, her builder's
    measure: as often and sooner); given `tack ship and leave the lateens`, it does not. At "let
    go and haul" the course risen apart is her main course, on the head yards she hauls: "Rise
    main tack and sheet." (`TackScript._risen_course_mast`), where "Rise fore tack and sheet." was
    said of the polacre of war, who has no fore course."""
    said = _fresh_breeze_tack("tack ship", tmp_path / "shift")
    assert (
        "The wind 20 knots, a fresh breeze: she may miss stays in it, and missing them she most "
        f"often comes round by the stern; {scripts.LEAVE_LATEENS_SERVES}."
    ) in said, said
    # moved (the words' follow-up, its reader's finding 6): the practice order that leaves them in
    # the tack in hand; old, "...; 'tack ship and leave the lateens' brings her round as often and
    # sooner, her lateens left on the bad hand.", which given then was a second tack
    rise = [x for x in said if x.startswith("Rise ")]
    assert rise and rise[0].startswith("Rise main tack and sheet. Let go and haul."), rise
    assert not [x for x in said if "fore tack" in x], said
    left = _fresh_breeze_tack("tack ship and leave the lateens", tmp_path / "leave")
    assert (
        "The wind 20 knots, a fresh breeze: she may miss stays in it, and missing them she most "
        "often comes round by the stern."
    ) in left, left


# The xebec's findings 1 and 2 (the lead's nudges 286 and 287): the "ready about" warning restated
# by its cause, the tack that will be slow, and her canvas named as it is when her head comes
# through the wind with no head sail. Measured on her builder's branch (seed 7, her settle by the
# wind under plain sail, then each order): the trader xebec 998 s with her lateens shifted in 17 kn
# against 248 s left; in gusts and shifts of 0.3, seeds 1 to 10, in 17, 20 and 25 kn, every tack of
# both orders came round on both xebecs and both tartanes, and every one left was sooner than every
# one shifted on the same file and wind (docs/dev/TuningNotes.md, "the words' follow-up").
TARTANE_TACK_S = {
    # (file, wind): (her lateens shifted, left), seed 7 on `test_polacre._settled`'s road
    ("tartane", 17.0): (621, 92),
    ("coastguard-tartane", 17.0): (372, 92),
}
SLOW_SHIFT_SAID = f"{scripts.LATEENS_SHIFTED_WORDS}; {scripts.LEAVE_LATEENS_SERVES}."


@pytest.mark.parametrize("name", ["tartane", "coastguard-tartane"])
def test_xebec_1_the_tack_that_will_be_slow_is_told_at_ready_about_by_its_cause(name):
    """The xebec's finding 1: at "ready about" in a fresh breeze (`READING_TACK_KN`) a ship whose
    order shifts her whole lateens round their masts in stays, her head yards not held aback, is
    told the cause and the order that serves (`TackScript._read_the_shift`); the order that leaves
    them is told nothing, and under a fresh breeze nothing is said. The tartanes, whose shifted tack
    is six times the length of their tack with the lateens left: both come round, the one left
    sooner, as said. Before, the tartanes and the xebecs were told nothing in any wind, the rule
    reading only head yards held aback (the polacre's, whose words are as they were: truth
    7-724)."""
    from tests.test_polacre import _settled

    path = f"data/ships/{name}.yaml"
    for kn, order in ((17.0, "tack ship"), (17.0, "tack ship and leave the lateens")):
        world = _settled(path, kn)
        start = world.clock.tick
        assert world.submit(order).kind == "order.accepted"
        shifted, left = TARTANE_TACK_S[(name, kn)]
        measured = shifted if order == "tack ship" else left
        world.run(measured + measured // 6 + 1)
        lines = [e for e in world.log if e.tick > start]
        ends = [e for e in lines if e.kind in ENDS or e.kind == "ship.missed_stays"]
        assert [e.kind for e in ends] == ["ship.tacked"], [(e.kind, e.text) for e in ends]
        assert abs((ends[0].tick - start) - measured) <= measured / 6, ends[0].tick - start
        warned = [e.text for e in lines if e.kind == "ship.tack_warned"]
        if order == "tack ship":
            assert warned == [f"The wind 17 knots, a fresh breeze: {SLOW_SHIFT_SAID}"], warned
        else:
            assert warned == [], warned
    world = _settled(path, 15.0)
    start = world.clock.tick
    world.submit("tack ship")
    world.run(60)
    assert not [e for e in world.log if e.tick > start and e.kind == "ship.tack_warned"]


def test_xebec_2_her_head_through_the_wind_her_own_canvas_is_named(tmp_path):
    """The xebec's finding 2, her tack: as her head comes through the wind after she hung in stays,
    her head sails held to windward pay her off and are named so (`TackScript._through_words`):
    "the head sails" where she has jibs, as before (the brig); with none, her after sail hauled
    over to windward is let draw on the new tack, as the tack does there, and is said so. Before,
    the xebec, who has no head sail, was told "the head sails aback pay her off" (her tack in 22 kn
    on her builder's branch; on it now, "Her head is through the wind; the mizen is let draw on the
    new tack."). Read at the script's own words (`_through_words`), as no shape here hangs in stays;
    her own files say the line in her tack in 22 kn."""
    from tests.test_known_truths import make
    from tests.test_lateen_gale import xebec_shape_doc

    shape = write_ship(xebec_shape_doc(), tmp_path, "xebec-shape")
    for path, said in (
        (str(shape), "Her head is through the wind; the mizen is let draw on the new tack."),
        ("data/ships/brig.yaml", "Her head is through the wind; the head sails aback pay her off."),
    ):
        world = make(path, 292.5, 15.0, 5.0, seed=7)
        for order in ("call all hands", "set plain sail", "brace sharp up on the starboard tack"):
            world.submit(order)
        world.run(600)
        assert world.submit("tack ship").kind == "order.accepted"
        runner = world.ship.extra["evolutions"]
        for _ in range(300):
            world.tick()
            tacks = [i.script for i in runner.instances if isinstance(i.script, scripts.TackScript)]
            if tacks and tacks[0].phase not in ("by_the_wind", "in_studding_sails"):
                break
        (tack,) = tacks
        assert tack._through_words() == said, (path, tack.heads, tack.booms)


@pytest.mark.parametrize("name", ["tartane", "coastguard-tartane"])
def test_reader_2_6_the_order_the_warning_names_serves_the_tack_in_hand(name):
    """The follow-up's reader, its finding 6: the warning at "ready about" names the order that,
    given next, serves the tack in hand: her practice for stays (`leave the lateens in stays`),
    which a tack whose lateens have not begun their change reads. The tartane in 17 kn, the order
    given as she is told: tacked with her lateens on their masts in her measured tack with them
    left (92 s; 621 s shifted). Before, the line named `tack ship and leave the lateens`, which
    given then was a second tack: tacked at 621 s and then back onto her old tack at 712 s."""
    import re

    from tests.test_polacre import _settled

    world = _settled(f"data/ships/{name}.yaml", 17.0)
    start = world.clock.tick
    assert world.submit("tack ship").kind == "order.accepted"
    warned = None
    for _ in range(5):
        world.tick()
        said = [e.text for e in world.log if e.tick > start and e.kind == "ship.tack_warned"]
        if said:
            warned = said[0]
            break
    assert warned is not None
    (order,) = re.findall(r"'([^']+)', given now", warned)
    assert world.submit(order).kind == "ship.lateen_practice"
    world.run(200)
    ends = [e for e in world.log if e.tick > start and e.kind in ENDS]
    assert [e.kind for e in ends] == ["ship.tacked"], [(e.kind, e.text) for e in ends]
    assert ends[0].text.endswith("the lateens on their masts."), ends[0].text
    assert abs((ends[0].tick - start) - 92) <= 92 / 6, ends[0].tick - start
