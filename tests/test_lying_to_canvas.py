"""The lying-to canvas of a ship with a whole lateen forward of the yards she lays to the mast (the
polacre; the lead's nudge 188; `scripts.LYING_TO_CANVAS_KN`): `heave to` alone takes her canvas in,
said in one line at the order, and lays her to under it when it is in; in a gentle breeze she
heaves to as before; reefed beforehand it is the short evolution; `fill away` says what she is left
under; lying to under more than her canvas in a wind that wants it, her watch says so and names
`heave to`, which lays her to again under it.

On the polacre probe (`rig_fixtures.polacre_probe_doc`, her fore lateen dipping), the one ship of
this rig on the trunk. Her fore lateen has no reef band, so that her canvas is her main topsail
close reefed, her fore lateen's sheet held at a kept driver's trim and her main staysail set. These
tests read what the evolution does and says. The band her own two files lie in (truth 12) is her
builder's truth, measured in docs/dev/TuningNotes.md, "The polacre's lying-to canvas": the probe, a
brig rigged as a polacre for classing, never lay in it (75 to 83 degrees off in 8 kn as she lay
before, and 52 to 61 degrees off at 1.4 to 3.4 kn under the canvas)."""

from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path

import pytest
from rig_fixtures import _remove, polacre_probe_doc, write_ship

from freesail import units
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.evolutions import scripts
from freesail.orders.errors import OrderError
from freesail.ship.loader import load_ship
from freesail.ship.parts import SailState

ROOT = Path(__file__).resolve().parents[1]


def _dipping(doc: dict) -> dict:
    """The document with `dipping: true` on each of its whole lateens (`test_lateen_whole`'s)."""
    for s in doc["sails"]:
        if s.get("class") == "lateen" and not s.get("cut_at_mast"):
            s["dipping"] = True
    return doc


def _settled(path: Path, knots: float) -> bytes:
    """Truth 7-722's settle (seed 7, the wind from the north, steady; her head 292.5 at 5 kn, by
    day): all hands called, plain sail braced sharp up on the starboard tack, trimmed every two
    minutes after the half hour; as a checkpoint."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
        start_time=datetime(1805, 6, 1, 10, 0, 0),
    )
    world = make_world(7, str(path), scenario)
    for order in ("call all hands", "set plain sail", "brace sharp up on the starboard tack"):
        world.submit(order)
    world.run(1800)
    for i in range(600):
        if i % 120 == 0:
            world.submit("trim sails")
        world.tick()
    return replay.checkpoint_bytes(world)


def _from(settled: bytes):
    world = replay._Unpickler(io.BytesIO(settled)).load()
    replay._rebind(world)
    return world


@pytest.fixture(scope="module")
def probe_file(tmp_path_factory) -> Path:
    return write_ship(_dipping(polacre_probe_doc()), tmp_path_factory.mktemp("pol"), "pol")


@pytest.fixture(scope="module")
def in_15(probe_file) -> bytes:
    return _settled(probe_file, 15.0)


@pytest.fixture(scope="module")
def in_8(probe_file) -> bytes:
    return _settled(probe_file, 8.0)


# The air she lies to in, hove to (the lead's nudge 232, rule 1: "Hove to" is said of her rig only
# in her band, under 1.6 kn and 45 to 65 degrees off, held a minute): from her settle in 15 kn the
# wind eased to 12 kn a minute before the order, as `test_lateen_whole.POLACRE_LIES_TO_KN`. In the
# 15 kn she was settled in she forereaches at a knot and a half five points off, and is never said
# hove to; before nudge 232 she was, and these tests heaved her to there.
HER_AIR_KN = 12.0


def _in_her_air(world) -> None:
    """The wind eased to `HER_AIR_KN`, and a minute run."""
    wind = world.wind
    wind.follow(wind.base_direction, units.knots_to_ms(HER_AIR_KN))
    world.scenario.wind_speed_kn = HER_AIR_KN
    world.run(60)


def _lines(world, n0: int) -> list[tuple[str, str]]:
    return [
        (e.kind, e.text)
        for e in world.log.all()[n0:]
        if e.kind not in ("ship.leeway", "clock.bell")
    ]


def _until(world, kind: str, n0: int, most: int = 2400) -> int:
    """Ticks until a line of `kind` is said after `n0`, or fails the test."""
    for s in range(1, most + 1):
        world.tick()
        if any(e.kind == kind for e in world.log.all()[n0:]):
            return s
    raise AssertionError(f"no {kind} in {most} s: {_lines(world, n0)[-8:]}")


def _hove_to(world) -> int:
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    return _until(world, "ship.hove_to", n0)


def test_the_rule_reaches_the_polacre_alone(probe_file):
    """No committed ship has a whole lateen forward of the yards she lays to the mast
    (`scripts.lateens_forward_of`) but the polacre's two files, her fore lateen before her square
    pole main, so that every other committed ship heaves to as before; nor abaft them
    (`scripts.lateens_abaft_of`) but her mizen lateen in the same two. The polacre probe's fore
    lateen is reached, and her mizen lateen abaft them. The brig the probe is rigged from is not
    reached. Before, the body read the brig alone and never the probe its docstring named (the
    lead's nudge 233). Old, before her two files: no committed file reached by either (measured on
    her branch with the heave-to merged, 2026-12-18)."""
    forward, abaft = {}, {}
    for path in sorted((ROOT / "data" / "ships").glob("*.yaml")):
        ship = load_ship(str(path))
        yards = scripts.yards_to_back(ship)
        if ahead := scripts.lateens_forward_of(ship, yards):
            forward[path.name] = [sl.id for sl in ahead]
        if aft := scripts.lateens_abaft_of(ship, yards):
            abaft[path.name] = [sl.id for sl in aft]
    assert forward == {"polacre-of-war.yaml": ["fore.lateen"], "polacre.yaml": ["fore.lateen"]}
    assert abaft == {"polacre-of-war.yaml": ["mizzen.lateen"], "polacre.yaml": ["mizzen.lateen"]}
    brig = load_ship(str(ROOT / "data" / "ships" / "brig.yaml"))
    assert scripts.lateens_forward_of(brig, scripts.yards_to_back(brig)) == []
    probe = load_ship(str(probe_file))
    yards = scripts.yards_to_back(probe)
    assert [sl.id for sl in scripts.lateens_forward_of(probe, yards)] == ["fore.lateen"]
    assert [sl.id for sl in scripts.lateens_abaft_of(probe, yards)] == ["mizzen.lateen"]


def _her_rig(how: str) -> dict:
    """The probe as filed; renamed, her name and her file's name another's; or a second rig of her
    kind, the probe without her main course, her main topsail the one square sail she lays aback."""
    doc = _dipping(polacre_probe_doc())
    if how == "renamed":
        doc["ship"]["name"] = "Speedwell"
    elif how == "second rig":
        _remove(doc, {"main.course"})
    return doc


@pytest.mark.parametrize("how", ["as filed", "renamed", "second rig"])
def test_her_rigs_heave_to_is_reached_by_her_sails_and_never_by_her_name(tmp_path, how):
    """The lead's nudge 233, A6: her rig's road (said hove to by her way inside her band, her fore
    lateen eased and her mizen lateen's sheet hauled aft to `HOVE_TO_AFTER_LATEEN` as she is laid
    to) is chosen by the sails she files, never by her name. In 8 kn by night, plain sail set and
    five minutes run, `heave to`: the probe as filed, renamed (Speedwell, in `speedwell.yaml`) and
    a second rig of her kind each take it alike. A rule gated by a ship's name fails here. Her
    mizen is read five seconds after the line, as it swings to its sheet: on the second rig it
    lay at 25.4 degrees as the sheet was hauled, 25.55 a second on and 26 the second after."""
    path = write_ship(_her_rig(how), tmp_path, "speedwell" if how == "renamed" else "pol")
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=8.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=4.0,
        start_time=datetime(1805, 6, 1, 2, 0, 0),
    )
    world = make_world(7, str(path), scenario)
    ship = world.ship
    assert ship.name == ("Speedwell" if how == "renamed" else "Harpy")
    world.submit("set plain sail")
    world.run(300)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    for _ in range(600):
        world.tick()
        if any("mizen sheet to lie to" in t for _, t in _lines(world, n0)):
            break
    else:
        raise AssertionError(_lines(world, n0)[-6:])
    assert (
        "evolution.step",
        "Eased the foresail sheet and hauled aft the mizen sheet to lie to.",
    ) in _lines(world, n0)
    heave = next(i for i in ship.extra["evolutions"].instances if i.evo.id == "heave_to")
    assert heave.script.by_way
    world.run(5)
    mizen = ship.sails["mizzen.lateen"]
    assert mizen.sheet_angle == pytest.approx(scripts.HOVE_TO_AFTER_LATEEN, abs=1e-6)


def test_the_wind_that_wants_her_canvas_is_a_moderate_breeze(probe_file):
    """`LYING_TO_CANVAS_KN`, read on the mean true wind (here the World's last wind for her, the
    ship having no readings of her own), from the moderate breeze up: where the game's own words
    begin to say "a moderate breeze" (`units.describe_wind_strength`, read in tenths of a knot here
    and written nowhere in this test, the lead's nudge 233, A6). 12 kn takes her canvas, and 10 kn
    and a tenth under the line do not."""
    line = next(
        k / 10.0
        for k in range(600)
        if units.describe_wind_strength(units.knots_to_ms(k / 10.0)) == "a moderate breeze"
    )
    assert scripts.LYING_TO_CANVAS_KN == pytest.approx(line)
    assert units.describe_wind_strength(units.knots_to_ms(10.0)) == "a gentle breeze"
    ship = load_ship(str(probe_file))
    yards = scripts.yards_to_back(ship)
    assert [sl.id for sl in scripts.lateens_forward_of(ship, yards)] == ["fore.lateen"]
    for knots, wanted in ((10.0, False), (line - 0.1, False), (line, True), (12.0, True)):
        ship.extra["true_wind_kn"] = knots
        assert scripts.lying_to_canvas_wanted(ship, yards) is wanted, knots


def test_heave_to_alone_takes_her_canvas_in_and_lays_her_to_under_it(in_15):
    """In her air (`_in_her_air`, 12 kn) `heave to` alone: one line at the order, telling what her
    hands are doing and that she is laid to when it is done; her reef is started with the hands its
    own order would have and says no line of its own as it begins; the heave-to waits behind it and
    lays her to under her canvas when it is in, her mizen's sheet hauled aft with her fore lateen's
    eased (the lead's nudge 232, rule 2), and the line she is hove to with names it."""
    world = _from(in_15)
    _in_her_air(world)
    ship = world.ship
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.tick()
    said = _lines(world, n0)
    started = [t for k, t in said if k == "evolution.started"]
    assert started[0] == (
        "Hands to close-reef the main topsail, to heave to under her lying-to canvas; she is laid "
        "to when they are done, her main staysail set."
    )
    assert not any("reef the main topsail." in t for t in started[1:])
    assert not any("will follow" in t for _, t in said)
    runner = ship.extra["evolutions"]
    work = {i.evo.id: i for i in runner.instances}
    assert work["reef_square"].params.get(scripts.CANVAS_REEF)
    assert work["heave_to"].waiting
    assert work["heave_to"].params[scripts.LYING_CANVAS] is True
    _until(world, "ship.hove_to", n0)
    said = _lines(world, n0)
    reefed = said.index(("sail.reefed", "Reefed the main topsail; now set, 3 reefs."))
    begun = said.index(("evolution.started", "Hands to the braces; heave to."))
    assert reefed < begun
    assert (
        "evolution.step",
        "Set the main staysail, its sheet flat aft; eased the foresail sheet and hauled aft the "
        "mizen sheet to lie to.",
    ) in said
    assert said[-1] == (
        "ship.hove_to",
        "Hove to on the starboard tack, main topsail close reefed to the mast, main staysail set, "
        "helm a-lee.",
    )
    assert ship.sails["main.topsail"].reefs == ship.sails["main.topsail"].reef_bands
    assert ship.sails["main.staysail"].state is SailState.SET
    assert ship.extra["hove_to"]["canvas"] == ["main.topsail", "fore.lateen", "main.staysail"]


def test_in_a_gentle_breeze_she_heaves_to_as_before(in_8):
    """Under `LYING_TO_CANVAS_KN` she is not reefed: hove to as before, under her main topsail to
    the mast, her staysail not set, and no canvas in the record."""
    world = _from(in_8)
    ship = world.ship
    n0 = len(world.log.all())
    _hove_to(world)
    said = _lines(world, n0)
    assert ("evolution.started", "Hands to the braces; heave to.") in said
    assert said[-1] == (
        "ship.hove_to",
        "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
    )
    assert not any(k == "sail.reefed" for k, _ in said)
    assert ship.sails["main.topsail"].reefs == 0
    assert ship.sails["main.staysail"].state is not SailState.SET
    assert "canvas" not in ship.extra["hove_to"]


def test_reefed_beforehand_she_is_laid_to_at_once(in_15):
    """Her canvas's reefs in before the order, in her air (`_in_her_air`), `heave to` is the short
    evolution: begun at once, her staysail set, her fore lateen's sheet eased and her mizen's
    hauled aft as she is laid to."""
    world = _from(in_15)
    _in_her_air(world)
    ship = world.ship
    n0 = len(world.log.all())
    world.submit("close reef the main topsail")
    _until(world, "sail.reefed", n0)
    n1 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.tick()
    said = _lines(world, n1)
    assert ("evolution.started", "Hands to the braces; heave to.") in said
    assert (
        "evolution.step",
        "Set the main staysail, its sheet flat aft; eased the foresail sheet and hauled aft the "
        "mizen sheet to lie to.",
    ) in said
    assert not any("lying-to canvas" in t for _, t in said)
    _until(world, "ship.hove_to", n1)
    assert ship.extra["hove_to"]["canvas"] == ["main.topsail", "fore.lateen", "main.staysail"]


def test_filled_away_her_line_says_the_canvas_left_on_her(in_15):
    """`fill away` puts back nothing the heave-to took in, as it sets no course it hauled up; its
    line says what she is under, so that her reefs are known to be in. Hove to in her air
    (`_in_her_air`)."""
    world = _from(in_15)
    _in_her_air(world)
    ship = world.ship
    _hove_to(world)
    world.run(120)
    n0 = len(world.log.all())
    world.submit("fill away")
    _until(world, "ship.filled_away", n0)
    filled = [t for k, t in _lines(world, n0) if k == "ship.filled_away"]
    assert filled[-1].endswith(
        "; her lying-to canvas still on her, main topsail close reefed and main staysail set."
    ), filled
    assert ship.sails["main.topsail"].reefs == ship.sails["main.topsail"].reef_bands
    assert ship.sails["main.staysail"].state is SailState.SET


def test_fill_away_given_as_the_heave_to_waits_for_her_reefs_says_the_canvas_left_on_her(in_15):
    """The lead's nudge 233, A2: `fill away` given while the heave-to waits for her canvas's reefs
    read the heave-to's record when the order was queued, before the heave-to had written it, and
    its line said nothing of her reefs ("Filled away on the starboard tack; braced full and
    steering WNW (292°)."). It reads the record when its work begins, behind the heave-to. In her
    air (`_in_her_air`), `fill away` 5 s after `heave to`: it waits ("'Fill away' will follow
    'heave to', which waits its turn."), the heave-to reefs her main topsail and lays her to, said
    hove to 673 s from the order, and she is filled away 68 s after. The wait's words moved with
    the lead's nudge 259, item (b): "..., which the hands are still at." before, of a heave-to
    waiting behind her topsail's reef."""
    world = _from(in_15)
    _in_her_air(world)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.run(5)
    assert world.submit("fill away").kind == "order.accepted"
    _until(world, "ship.filled_away", n0)
    said = _lines(world, n0)
    assert (
        "evolution.waiting",
        "'Fill away' will follow 'heave to', which waits its turn.",
    ) in said
    kinds = [k for k, _ in said]
    assert kinds.index("ship.hove_to") < kinds.index("ship.filled_away")
    assert said[kinds.index("ship.filled_away")][1] == (
        "Filled away on the starboard tack; braced full and steering WNW (292°); her lying-to "
        "canvas still on her, main topsail close reefed and main staysail set."
    )


def test_lying_to_under_more_than_her_canvas_her_watch_names_heave_to_which_takes_her_reefs_in(
    in_15,
):
    """Hove to under her canvas in her air (`_in_her_air`, 12 kn; before nudge 232, in 15 kn) and
    a reef shaken out of her main topsail, the wind raised to 20 kn: she falls off and forereaches,
    and her watch says each once, that she is out of her lie (the lead's nudge 232, rule 1, naming
    `fill away`) and that she lies to under more than her canvas, her main topsail not close
    reefed, naming `heave to`; which is taken as she lies to, takes the reef in again and lays her
    to again under her canvas. In 20 kn the probe does not lie in her band (rule 1), and at the
    heave-to's limit its line says so truly and names `wear ship`. Before nudge 232 she was said
    hove to again, under a knot and a half of way, and no line said more for ten minutes. In her
    air with one reef or all of them shaken out she does not forereach enough for the canvas's
    line (under `way_off_kn`); with all out she comes up out of her lie and is told so."""
    world = _from(in_15)
    _in_her_air(world)
    ship = world.ship
    _hove_to(world)
    world.run(300)
    world.submit("shake out the reef in the main topsail")
    wind = world.wind
    wind.follow(wind.base_direction, units.knots_to_ms(20.0))
    world.scenario.wind_speed_kn = 20.0
    n0 = len(world.log.all())
    for _ in range(1800):
        world.tick()
        said = [e for e in world.log.all()[n0:] if e.data.get("canvas_short")]
        if said:
            break
    assert len(said) == 1, _lines(world, n0)[-6:]
    assert 0 < ship.sails["main.topsail"].reefs < ship.sails["main.topsail"].reef_bands
    assert said[0].text.endswith(
        "lying to under more sail than her lying-to canvas, her main topsail not close reefed. "
        "'Heave to' takes the reefs in and lays her to again under it."
    ), said[0].text
    told = [t for k, t in _lines(world, n0) if k == "ship.lying_to" and "out of her lie" in t]
    assert len(told) == 1 and told[0].endswith("'Fill away' fills her, and she stands on."), told
    assert "hove_to" in ship.extra
    n1 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    _until(world, "evolution.failed", n1)
    said = _lines(world, n1)
    assert ("sail.reefed", "Reefed the main topsail; now set, 3 reefs.") in said
    assert ship.sails["main.topsail"].reefs == ship.sails["main.topsail"].reef_bands
    assert not [k for k, _ in said if k == "ship.hove_to"]
    failed = said[-1][1]
    assert failed.startswith(
        "Could not heave to: she will not lie to on the starboard tack, and "
    ), failed
    assert failed.endswith("'Wear ship' fills her on the other tack, and she stands on."), failed
    assert "hove_to" not in ship.extra


def test_belay_that_belays_her_reef_and_the_heave_to_behind_it(in_15):
    """The reef and the heave-to are one order's work: `belay that` takes off both, and no
    heave-to is left waiting behind nothing."""
    world = _from(in_15)
    ship = world.ship
    world.submit("heave to")
    world.run(5)
    world.submit("belay that")
    world.run(2)
    runner = ship.extra["evolutions"]
    assert not [i for i in runner.instances if i.evo.id in ("heave_to", "reef_square")]
    assert "hove_to" not in ship.extra


def test_the_runners_refusal_reads_what_start_refuses_and_starts_nothing(in_15):
    """`Runner.refusal`, read before her canvas's reefs are started so that nothing is left started
    for a heave-to refused: None for a heave-to `start` takes, and for work `start` refuses, its
    very words; nothing is started, counted or said."""
    world = _from(in_15)
    ship = world.ship
    runner = ship.extra["evolutions"]
    count, n0 = runner._counter, len(world.log.all())
    assert runner.refusal(ship, "heave_to", "ship", {}) is None
    for evo, subject in (
        ("reef_square", "ship"),
        ("reef_square", "jib"),
        ("heave_to", "main.topsail"),
        ("no_such_work", "ship"),
    ):
        said = runner.refusal(ship, evo, subject, {"reefs": 1})
        with pytest.raises(OrderError) as refused:
            runner.start(ship, evo, subject, {"reefs": 1})
        assert said == str(refused.value)
    assert runner._counter == count and runner.instances == []
    assert len(world.log.all()) == n0


def test_her_canvas_work_the_runner_refuses_is_said_and_she_is_laid_to_under_what_she_has(
    in_15, monkeypatch
):
    """The lead's nudge 233, A5: a reef of her lying-to canvas that `Runner.start` refuses was
    dropped unsaid, her heave-to's params saying she took her canvas. Now said at the order, and
    she is laid to under what she has. Here the runner is made to refuse the main topsail's reef
    (no road of the game's was found to refuse it there, the precondition read before it, but the
    words are the road's whatever refuses it)."""
    world = _from(in_15)
    ship = world.ship
    runner = ship.extra["evolutions"]
    start = runner.start

    def refusing(at, evo, subject, params=None, **kw):
        if evo == "reef_square":
            raise OrderError("The hands cannot get at the main topsail.")
        return start(at, evo, subject, params, **kw)

    monkeypatch.setattr(runner, "start", refusing)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.run(3)
    said = _lines(world, n0)
    assert said[1] == (
        "evolution.failed",
        "The main topsail is not reefed (the hands cannot get at the main topsail): she is laid "
        "to under what she has.",
    )
    assert ("evolution.started", "Hands to the braces; heave to.") in said
    assert ship.sails["main.topsail"].reefs < ship.sails["main.topsail"].reef_bands


def test_her_canvas_reef_waiting_for_hands_after_the_order_is_said_and_waited_for_ten_minutes(
    in_15, monkeypatch
):
    """The lead's nudge 233, A5: a reef of her lying-to canvas that came to wait for hands after
    the order (behind her main topsail's setting, which the heave-to gave) was never said, and it
    and the heave-to behind it waited without end. Now its wait is said as any work's is, and past
    `CANVAS_WAIT_LIMIT_S` (the heave-to's own limit, ten minutes) it is belayed, said, and the
    heave-to lays her to under what she has. Her main topsail taken in beforehand, `heave to` sets
    it and reefs it behind; the reef is made to find too few hands (`hands.request`)."""
    from freesail.crew import hands
    from freesail.evolutions import runner as runner_module

    world = _from(in_15)
    ship = world.ship
    runner = ship.extra["evolutions"]
    world.submit("take in the main topsail")
    _until(world, "sail.taken_in", len(world.log.all()))
    world.run(5)
    request = hands.request

    def too_few(crew, pool, inst_id, want, *args, **kw):
        reefs = [i for i in runner.instances if i.params.get(scripts.CANVAS_REEF)]
        if any(i.inst_id == inst_id for i in reefs):
            return hands.Assignment(inst_id, wanted=want.hands or 0, outcome=hands.TOO_FEW)
        return request(crew, pool, inst_id, want, *args, **kw)

    monkeypatch.setattr(runner_module.hands, "request", too_few)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.tick()
    assert _lines(world, n0)[1] == (
        "evolution.started",
        "Hands to set and close-reef the main topsail in turn, to heave to under her lying-to "
        "canvas; she is laid to when they are done, her main staysail set.",
    )
    waited = _until(world, "evolution.waiting", n0)
    assert ("sail.set", "Set the main topsail.") in _lines(world, n0)
    assert _lines(world, n0)[-1] == (
        "evolution.waiting",
        "Not hands enough on deck to reef the main topsail; there are none to spare.",
    )
    belayed = _until(world, "evolution.belayed", n0)
    assert belayed == pytest.approx(scripts.CANVAS_WAIT_LIMIT_S, abs=2)
    assert _lines(world, n0)[-1] == (
        "evolution.belayed",
        "Belayed reefing the main topsail: no hands have come for it in ten minutes, and 'heave "
        "to' lays her to under what she has.",
    )
    _until(world, "evolution.started", len(world.log.all()) - 1, most=120)
    assert not [i for i in runner.instances if scripts.canvas_work(i.params)]
    assert waited < belayed


# What the polacre probe does as she weighs (the lead's nudge 232, rules 1 and 3), from her
# anchor in Groix road by night: the line the heave-to begins with, and the line it ends with.
# The probe, a brig rigged as a polacre for classing, does not lie in her band on this road in any
# of the three winds, and rule 1 says so. Her own two files lie in it on this road in every wind
# from 8 to 25 kn (docs/dev/TuningNotes.md, "Her canvas as she weighs and at sea").
AS_SHE_WEIGHS = {
    8.0: (
        "Hands to set the foresail and set the mizen in turn, to heave to; she is laid to when "
        "they are set.",
        (
            "evolution.failed",
            "Could not heave to: she will not lie to on the starboard tack, and has fallen off, "
            "her head seven points from the wind; the main topsail left aback and the helm "
            "amidships. 'Wear ship' fills her on the other tack, and she stands on.",
        ),
    ),
    15.0: (
        "Hands to set the foresail, set the mizen and close-reef the main topsail in turn, to "
        "heave to under her lying-to canvas; she is laid to when they are done, her main "
        "staysail set.",
        (
            "ship.lying_to",
            "She has fallen off, her head six points and a half from the wind: out of her lie. "
            "'Fill away' fills her, and she stands on.",
        ),
    ),
    25.0: (
        "Hands to set the foresail, set the mizen and close-reef the main topsail in turn, to "
        "heave to under her lying-to canvas; she is laid to when they are done, her main "
        "staysail set.",
        (
            "evolution.failed",
            "Could not heave to: she will not lie to on the starboard tack, and has come up, her "
            "head six points from the wind, forereaching at two knots and a half; the main topsail "
            "left aback and the helm amidships. 'Wear ship' fills her on the other tack, and she "
            "stands on.",
        ),
    ),
}


@pytest.mark.parametrize(
    ("knots", "then"), [(8.0, None), (15.0, "set the foresail"), (25.0, "set plain sail")]
)
def test_a_heave_to_given_as_she_weighs_sets_her_canvas_and_says_truly_how_she_lies(
    probe_file, knots, then
):
    """The lead's nudge 232, rules 3 and 1, on fault 79's harness (`test_anchor_words.py`): from
    her anchor in Groix road by night, `get under way`, `heave to` 30 s after she is aweigh and
    `then` 5 s on. Rule 3: the heave-to's one line at the order says what it sets of her furled
    foresail and mizen, and her canvas's reef above the canvas's line, all in turn behind the
    weighing; it begins when they are done, her fore lateen's sheet eased and her mizen's hauled
    aft, and an order to set what it sets waits behind it. Rule 1: "Hove to" is said of her only
    in her band at the tick of the line (under `HOVE_TO_BAND_KN` and 45 to 65 degrees off); where
    she is out of it, at the heave-to's limit or after, the line says truly how she lies and names
    the order that serves (`AS_SHE_WEIGHS`). Before nudge 232 she was said hove to in each, under
    a knot and a half of way, with no line for her head, and the orders `then` set her lateens
    beside the heave-to."""
    from tests.test_ports import GROIX_ROAD, at_anchor_in

    world = at_anchor_in(
        GROIX_ROAD,
        ship=str(probe_file),
        chart="atlantic-east",
        wind_kn=knots,
        start=datetime(1805, 6, 10, 2, 0),
    )
    ship = world.ship
    n0 = len(world.log.all())
    assert world.submit("get under way").kind == "order.accepted"
    for _ in range(4000):
        world.tick()
        if any(e.kind == "ship.aweigh" for e in world.log.all()[n0:]):
            break
    world.run(30)
    n1 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.run(5)
    if then is not None:
        assert world.submit(then).kind == "order.accepted"
    started, ending = AS_SHE_WEIGHS[knots]
    at_line = None
    for _ in range(3600):
        world.tick()
        events = world.log.all()[n1:]
        if at_line is None and any(e.kind == "ship.hove_to" for e in events):
            at_line = _way_and_head(world, float(ship.extra["hove_to"].get("sign", 1.0)))
        if any((e.kind, e.text) == ending for e in events):
            break
    else:
        raise AssertionError(_lines(world, n1)[-6:])
    said = _lines(world, n1)
    texts = [t for _, t in said]
    assert ("evolution.started", started) in said
    assert not [t for t in texts if "'Heave to' will follow" in t]
    weighed = texts.index(next(t for k, t in said if k == "ship.under_way"))
    begun = texts.index("Hands to the braces; heave to.")
    assert weighed < begun
    assert texts.index("Set the foresail.") < begun and texts.index("Set the mizen.") < begun
    assert any(t.endswith("hauled aft the mizen sheet to lie to.") for t in texts[begun - 2 :])
    if knots >= scripts.LYING_TO_CANVAS_KN:
        assert weighed < texts.index("Reefed the main topsail; now set, 3 reefs.") < begun
    if then == "set the foresail":
        # the heave-to's own setting of it waits for hands (the lead's nudge 259, item (b):
        # "..., which the hands are still at." before)
        waits = "'Set the foresail' will follow the same work, which waits for hands."
        assert waits in texts
    hove = [t for k, t in said if k == "ship.hove_to"]
    if ending[0] == "ship.lying_to":
        # said hove to in her band, then out of it, and told once
        assert hove == [
            "Hove to on the starboard tack, main topsail close reefed to the mast, main staysail "
            "set, helm a-lee."
        ]
        assert _in_band(*at_line), at_line
        assert [t for k, t in said if k == "ship.lying_to"] == [ending[1]]
    else:
        assert hove == [] and at_line is None
        assert "hove_to" not in ship.extra


def test_her_canvas_reef_given_as_she_weighs_counts_its_wait_from_its_own_turn(
    probe_file, monkeypatch
):
    """The lead's nudge 233, A5, with rule 3: a reef of her lying-to canvas given as she weighs
    waits behind the weighing as the heave-to does, and behind the order's other work done "in
    turn"; its ten minutes (`CANVAS_WAIT_LIMIT_S`) are counted from its own turn, once no hand is
    at either (`Runner._waits_its_turn`). Counted from the order, the trader's reef of her main
    topsail (her file at `e9ea7836`, sixteen hands) was belayed in 20 and 25 kn while her hands
    were still catting and fishing the anchor, and she lay to with it unreefed. The probe from her
    anchor in Groix road in 15 kn by night, `heave to` 30 s after she is aweigh, her reef made to
    find too few hands (`hands.request`) as in the ten minutes' test above. Her hands are at the
    weighing until 467 s from the order and at its settings of her foresail and mizen until 584 s,
    and the reef is belayed 600 s after that. Counted from the order, it was belayed 133 s after
    the weighing was done; counted from the weighing alone, 483 s after the settings."""
    from freesail.crew import hands
    from freesail.evolutions import runner as runner_module
    from tests.test_ports import GROIX_ROAD, at_anchor_in

    world = at_anchor_in(
        GROIX_ROAD,
        ship=str(probe_file),
        chart="atlantic-east",
        wind_kn=15.0,
        start=datetime(1805, 6, 10, 2, 0),
    )
    ship = world.ship
    runner = ship.extra["evolutions"]
    request = hands.request

    def too_few(crew, pool, inst_id, want, *args, **kw):
        reefs = [i for i in runner.instances if i.params.get(scripts.CANVAS_REEF)]
        if any(i.inst_id == inst_id for i in reefs):
            return hands.Assignment(inst_id, wanted=want.hands or 0, outcome=hands.TOO_FEW)
        return request(crew, pool, inst_id, want, *args, **kw)

    monkeypatch.setattr(runner_module.hands, "request", too_few)
    n0 = len(world.log.all())
    assert world.submit("get under way").kind == "order.accepted"
    for _ in range(4000):
        world.tick()
        if any(e.kind == "ship.aweigh" for e in world.log.all()[n0:]):
            break
    world.run(30)
    weighing = {i.inst_id for i in runner.instances}
    assert weighing
    n1 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    given = next(i.given for i in runner.instances if i.params.get(scripts.CANVAS_REEF))
    at_the_weighing = in_turn = 0
    for s in range(1, 3601):
        world.tick()
        beside = {
            i.inst_id
            for i in runner.instances
            if i.given == given and not i.params.get(scripts.CANVAS_REEF)
        }
        at = {sailor.at for sailor in runner._crew(ship).sailors}
        if at & weighing:
            at_the_weighing = s
        if at & beside:
            in_turn = s
        if any(e.kind == "evolution.belayed" for e in world.log.all()[n1:]):
            break
    else:
        raise AssertionError(_lines(world, n1)[-6:])
    assert at_the_weighing > 120, at_the_weighing
    turn = max(at_the_weighing, in_turn)
    assert s - turn == pytest.approx(scripts.CANVAS_WAIT_LIMIT_S, abs=2), (at_the_weighing, in_turn)
    said = _lines(world, n1)
    assert said[-1] == (
        "evolution.belayed",
        "Belayed reefing the main topsail: no hands have come for it in ten minutes, and 'heave "
        "to' lays her to under what she has.",
    )
    under_way = next(i for i, (k, _) in enumerate(said) if k == "ship.under_way")
    assert under_way < len(said) - 1


def _way_and_head(world, sign: float) -> tuple[float, float]:
    """Her way through the water in knots and her head's angle off the wind on the tack `sign`
    in degrees, as the watch reads them minding her band (`scripts._say_out_of_band`)."""
    ship = world.ship
    off = scripts.lying_off(ship, world.wind, sign)
    return units.ms_to_knots(ship.dyn.speed), units.rad_to_deg(off)


def _in_band(way: float, off: float) -> bool:
    return way < scripts.HOVE_TO_BAND_KN and 45.0 <= off <= 65.0


def test_said_hove_to_in_her_air_she_is_in_her_band_at_the_line_and_a_quarter_hour_on(in_15):
    """The lead's nudge 233, A3 (nudge 232, rule 1): "Hove to" is said of her only in her band
    (under `HOVE_TO_BAND_KN` and 45 to 65 degrees off). In her air (`_in_her_air`), her way and
    her head read at the tick of the line and over the minute before it (`HOVE_TO_BAND_HOLD_S`)
    are in her band, and so for fifteen minutes after it, no line telling her out of it. Measured
    (the probe from her settle in 15 kn, eased to 12): said 673 s after the order, 52 to 59
    degrees off, never over 1.41 kn. Before nudge 232 the line was said in 15 kn too, 986 s after
    the order, as she forereached at 1.6 kn, the limit's road calling her hove to whatever her
    way."""
    world = _from(in_15)
    _in_her_air(world)
    ship = world.ship
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    before: list[tuple[float, float]] = []
    for _ in range(2400):
        world.tick()
        before.append(_way_and_head(world, 1.0))
        if any(e.kind == "ship.hove_to" for e in world.log.all()[n0:]):
            break
    else:
        raise AssertionError(_lines(world, n0)[-6:])
    hold = int(scripts.HOVE_TO_BAND_HOLD_S)
    assert all(_in_band(w, o) for w, o in before[-hold:]), before[-hold:]
    assert ship.extra["hove_to"]["sign"] == 1.0
    n1 = len(world.log.all())
    after = []
    for _ in range(900):
        world.tick()
        after.append(_way_and_head(world, 1.0))
    assert all(_in_band(w, o) for w, o in after), (min(after), max(after))
    assert not [t for _, t in _lines(world, n1) if "out of her lie" in t]
    assert "hove_to" in ship.extra


def test_in_the_wind_she_was_settled_in_she_is_never_said_hove_to_and_the_limit_says_how(in_15):
    """The lead's nudge 233, A3 (nudge 232, rule 1): in the 15 kn she was settled in the probe
    forereaches out of her band, and is never said hove to; at the heave-to's limit the line says
    truly how she lies, read at its tick (five points off, a knot and a half to the half knot, and
    out of her band), and names `wear ship`, which is taken and fills her on the other tack, and
    she stands on. Measured: the line 986 s after the order, at 1.63 kn and 56.9 degrees off; in
    her band (under 1.6 kn) 160 s before it and never under her figure (`way_off_kn`, 1.5 kn);
    worn 287 s after `wear ship`, and standing on at 3.8 kn. Before nudge 232 she was said hove to
    at the limit, at 1.6 kn."""
    world = _from(in_15)
    ship = world.ship
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    for _ in range(2400):
        world.tick()
        if any(e.kind == "evolution.failed" for e in world.log.all()[n0:]):
            break
    else:
        raise AssertionError(_lines(world, n0)[-6:])
    way, off = _way_and_head(world, 1.0)
    said = _lines(world, n0)
    assert not [k for k, _ in said if k == "ship.hove_to"]
    assert said[-1] == (
        "evolution.failed",
        "Could not heave to: she will not lie to on the starboard tack, and lies with her head "
        "five points from the wind, forereaching at a knot and a half; the main topsail left "
        "aback and the helm amidships. 'Wear ship' fills her on the other tack, and she stands "
        "on.",
    )
    assert round(off / units.rad_to_deg(units.POINT)) == 5, off
    assert round(way * 2.0) / 2.0 == 1.5 and not _in_band(way, off), (way, off)
    assert "hove_to" not in ship.extra
    n1 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    _until(world, "ship.wore", n1, most=900)
    world.run(300)
    assert ship.dyn.tack == "larboard"
    assert units.ms_to_knots(ship.dyn.u) > 3.0


@pytest.fixture(scope="module")
def in_10_5(probe_file) -> bytes:
    return _settled(probe_file, 10.5)


def test_unreefed_under_her_line_she_is_said_hove_to_in_her_band_and_keeps_it(in_10_5):
    """The lead's nudge 233, A6: a row unreefed in 9.5 to 10.9 kn, in the fast tier. Settled in
    10.5 kn, under her canvas's line (`LYING_TO_CANVAS_KN`), `heave to` alone takes in no reef and
    lays her to under her plain canvas, her fore lateen's sheet eased and her mizen's hauled aft
    (rule 2). "Hove to" is said by her way under her figure (`way_off_kn`) with her luff for her
    way (the lead's nudge 202), and is read here at its tick: measured 169 s from the order, at
    1.00 kn and 52.7 degrees off, inside her band, and she keeps it for the quarter hour after.
    Settled in 9.5 and 10.9 kn she is said hove to at 163 s and 170 s, at 1.01 and 0.99 kn, 52.4
    and 52.8 degrees off, in her band the quarter hour after. Planted in scratch: the line said at
    2.0 kn fails here (said at 130 s). Her luff taken out passes here, unreefed she being under her
    figure before her way stops falling, and fails the six tests of her air in this file
    (`_in_her_air` and the 15 kn she was settled in), where she is luffed under her canvas."""
    world = _from(in_10_5)
    ship = world.ship
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    s = _until(world, "ship.hove_to", n0)
    way, off = _way_and_head(world, 1.0)
    assert s == 169
    assert _in_band(way, off) and way < scripts.HOVE_TO_BAND_KN - 0.5, (way, off)
    assert not any(sl.reefs for sl in ship.sails.values())
    assert _lines(world, n0) == [
        ("order.accepted", "Order: heave to."),
        ("evolution.step", "Hauled up the courses."),
        (
            "evolution.step",
            "The fore topmast staysail sheet to windward; braced the main topsail aback; helm "
            "a-lee.",
        ),
        ("evolution.step", "Eased the foresail sheet and hauled aft the mizen sheet to lie to."),
        ("evolution.started", "Hands to the braces; heave to."),
        ("ship.hove_to", "Hove to on the starboard tack, main topsail to the mast, helm a-lee."),
    ]
    n1 = len(world.log.all())
    after = []
    for _ in range(900):
        world.tick()
        after.append(_way_and_head(world, 1.0))
    assert all(_in_band(w, o) for w, o in after), (min(after), max(after))
    assert not [t for _, t in _lines(world, n1) if "out of her lie" in t]


def _settled_on(path: Path, knots: float, off_deg: float | None):
    """Her table's settle by night (the lead's nudge 232; `n232` harness): close-hauled, plain sail
    braced sharp up on the starboard tack (`off_deg` None), or steering `off_deg` from the wind
    on the starboard side, trimmed every two minutes, forty minutes."""
    heading = 292.5 if off_deg is None else (360.0 - off_deg) % 360.0
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading,
        ship_speed_kn=5.0,
        start_time=datetime(1805, 6, 1, 23, 0, 0),
    )
    world = make_world(7, str(path), scenario)
    orders = ["set plain sail"]
    orders += (
        ["brace sharp up on the starboard tack"]
        if off_deg is None
        else [f"steer {heading:g}", "trim sails"]
    )
    for order in orders:
        world.submit(order)
    for i in range(2400):
        if i % 120 == 0 and (off_deg is not None or i >= 1800):
            world.submit("trim sails")
        world.tick()
    return world


# What the probe does on each road of her table (the lead's nudge 232, rule 1), by night: said hove
# to and in her band for fifteen minutes on ("in"); said hove to, then out of it and told ("told");
# or never said hove to, and the heave-to's limit says how she lies ("limit"). Her own two files lie
# in her band on all sixteen by night (docs/dev/TuningNotes.md, "Her heave-to's table").
LIMIT = "Could not heave to: "
PROBE_TABLE = {
    (None, 8.0): "told",
    (None, 12.0): "in",
    (None, 15.0): "limit",
    (None, 25.0): "limit",
    (90.0, 8.0): "limit",
    (90.0, 12.0): "told",
    (90.0, 15.0): "told",
    (90.0, 25.0): "told",
    (135.0, 8.0): "limit",
    (135.0, 12.0): "told",
    (135.0, 15.0): "told",
    (135.0, 25.0): "told",
    (180.0, 8.0): "limit",
    (180.0, 12.0): "told",
    (180.0, 15.0): "told",
    (180.0, 25.0): "told",
}


@pytest.mark.parametrize(("off_deg", "knots"), sorted(PROBE_TABLE, key=lambda k: (k[0] or 0, k[1])))
def test_rule_1_on_every_road_of_her_table_hove_to_is_said_in_her_band_and_out_of_it_an_order(
    probe_file, off_deg, knots
):
    """The lead's nudge 232, rule 1, across the probe's table (close-hauled, abeam, on the quarter
    and dead aft, in 8, 12, 15 and 25 kn, by night): wherever "Hove to" is said, she is in her
    band at its tick; out of it a minute together afterwards (the watch's `fill_s`), she is told
    once, in a line naming the order that serves; never said hove to, the heave-to's limit says
    how she lies and names the order. No heave-to is left without a last line. What she does on
    each road is pinned as measured (`PROBE_TABLE`)."""
    world = _settled_on(probe_file, knots, off_deg)
    ship = world.ship
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    hove_at = None
    out_run = longest_out = 0
    for s in range(3600):
        world.tick()
        events = world.log.all()[n0:]
        if hove_at is None and any(e.kind == "ship.hove_to" for e in events):
            hove_at = s
            sign = float(ship.extra["hove_to"].get("sign", 1.0))
            assert _in_band(*_way_and_head(world, sign)), _way_and_head(world, sign)
        elif hove_at is not None and "hove_to" in ship.extra:
            out_run = 0 if _in_band(*_way_and_head(world, sign)) else out_run + 1
            longest_out = max(longest_out, out_run)
        if any(e.kind == "evolution.failed" and e.text.startswith(LIMIT) for e in events):
            break
        if hove_at is not None and s >= hove_at + 900:
            break
    said = _lines(world, n0)
    told = [t for k, t in said if k == "ship.lying_to" and ("out of her lie" in t or "canvas" in t)]
    failed = [t for k, t in said if k == "evolution.failed" and t.startswith(LIMIT)]
    orders = ("'Fill away'", "'Wear ship'", "'Heave to'")
    assert all(any(o in t for o in orders) for t in told + failed), told + failed
    if hove_at is None:
        assert len(failed) == 1, said[-4:]
        got = "limit"
    else:
        assert not failed, failed
        assert len(told) <= 1 or "canvas" in told[1], told
        if longest_out > 60:
            assert told, (longest_out, said[-4:])
        got = "told" if told else "in"
        if got == "in":
            assert longest_out == 0
    assert got == PROBE_TABLE[(off_deg, knots)], (got, said[-4:])


def test_nudge_259_a_hove_to_waits_while_her_head_swings_out_of_her_band(probe_file):
    """The lead's nudge 259, item (a) (`HeaveToScript._swinging_out`): "Hove to" waits while her
    head, at the rate it swings, would leave her band within `HOVE_TO_BAND_SWING_S`. The probe by
    night in 8 kn, the wind abeam on her larboard side under plain sail twenty minutes, `furl
    all`, ten minutes, `heave to`: said 940 s from the order at 0.98 kn and 57.7 degrees off, and
    in her band for the twenty seconds after (56.8 to 57.6 degrees off over the minute). Before,
    said at 854 s at 65.0 degrees off and falling off, out of her band (65.3) twenty seconds on.
    Her own files under bare poles in 8 kn were said hove to as her head came up past 46 degrees
    at a fifth of a degree a second, and told a minute later that she had come up out of her lie
    (the reader's case; docs/dev/TuningNotes.md, nudge 259)."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=8.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=90.0,
        ship_speed_kn=5.0,
        start_time=datetime(1805, 6, 1, 23, 0, 0),
    )
    world = make_world(7, str(probe_file), scenario)
    world.submit("set plain sail")
    world.run(1200)
    world.submit("furl all")
    world.run(600)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    hove = _until(world, "ship.hove_to", n0)
    sign = float(world.ship.extra["hove_to"]["sign"])
    at = [_way_and_head(world, sign)]
    for _ in range(int(scripts.HOVE_TO_BAND_SWING_S)):
        world.tick()
        at.append(_way_and_head(world, sign))
    assert all(_in_band(w, o) for w, o in at), at
    assert hove == 940, hove
    assert (
        "ship.hove_to",
        "Hove to on the larboard tack, main topsail to the mast, helm a-lee.",
    ) in _lines(world, n0)


def test_nudge_259_a_told_out_of_her_lie_the_watchs_line_says_so_and_not_lying_to(probe_file):
    """The lead's nudge 259, item (a): the watch's line, once a watch, says "Out of her lie" and
    how she lies, not "Lying to", of a ship told out of her lie and out of it still (`keep_lying_
    to`, `_in_her_band`). The probe on her table's road abeam by night in 12 kn
    (`_settled_on`): said hove to under her canvas, told 92 s later that she has come up out of
    her lie, and at midnight, the change of the watch, out of it still. Before, the watch's line
    said "Lying to on the starboard tack, her head three points and a half from the wind; the
    watch tending the helm and the sheets." of her. Back in her band by the change of the watch,
    dead aft on the same road, it says "Lying to" as before: told out of her lie, and at midnight
    "Lying to ..., her head five points from the wind". That case was claimed here and not
    asserted (the reader's minor finding on the words' hash); it is now."""
    world = _settled_on(probe_file, 12.0, 90.0)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    while world.clock.tick <= 3600:
        world.tick()
    said = [t for k, t in _lines(world, n0) if k == "ship.lying_to"]
    assert said == [
        "She has come up, her head three points and a half from the wind: out of her lie. "
        "'Fill away' fills her, and she stands on.",
        "Out of her lie on the starboard tack: she has come up, her head three points and a half "
        "from the wind; the watch tending the helm and the sheets. 'Fill away' fills her, and she "
        "stands on.",
    ], said
    # dead aft on the same road: told out of her lie, and back in her band by the change of the
    # watch, where the watch's line says "Lying to" as before
    world = _settled_on(probe_file, 12.0, 180.0)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    while world.clock.tick <= 3600:
        world.tick()
    said = [t for k, t in _lines(world, n0) if k == "ship.lying_to"]
    assert said == [
        "She has come up, her head three points and a half from the wind: out of her lie. "
        "'Fill away' fills her, and she stands on.",
        "Lying to on the starboard tack, her head five points from the wind; the watch tending "
        "the helm and the sheets.",
    ], said
