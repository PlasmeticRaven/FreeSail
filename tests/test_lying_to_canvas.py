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
from rig_fixtures import polacre_probe_doc, write_ship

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


def test_the_rule_reaches_the_polacre_alone():
    """No committed ship has a whole lateen forward of the yards she lays to the mast
    (`scripts.lateens_forward_of`) but the polacre's two files, her fore lateen before her square
    pole main, so that every other committed ship heaves to as before; the polacre probe's fore
    lateen is reached."""
    reached = {}
    for path in sorted((ROOT / "data" / "ships").glob("*.yaml")):
        ship = load_ship(str(path))
        lateens = scripts.lateens_forward_of(ship, scripts.yards_to_back(ship))
        if lateens:
            reached[path.name] = [sl.id for sl in lateens]
    # old: none, before her two files
    assert reached == {"polacre-of-war.yaml": ["fore.lateen"], "polacre.yaml": ["fore.lateen"]}
    probe = load_ship(str(ROOT / "data" / "ships" / "brig.yaml"))
    assert scripts.lateens_forward_of(probe, scripts.yards_to_back(probe)) == []


def test_the_wind_that_wants_her_canvas_is_a_moderate_breeze(probe_file):
    """`LYING_TO_CANVAS_KN`, read on the mean true wind (here the World's last wind for her, the
    ship having no readings of her own), from the moderate breeze up."""
    ship = load_ship(str(probe_file))
    yards = scripts.yards_to_back(ship)
    assert [sl.id for sl in scripts.lateens_forward_of(ship, yards)] == ["fore.lateen"]
    ship.extra["true_wind_kn"] = scripts.LYING_TO_CANVAS_KN - 0.1
    assert not scripts.lying_to_canvas_wanted(ship, yards)
    ship.extra["true_wind_kn"] = scripts.LYING_TO_CANVAS_KN
    assert scripts.lying_to_canvas_wanted(ship, yards)


def test_heave_to_alone_takes_her_canvas_in_and_lays_her_to_under_it(in_15):
    """In 15 kn `heave to` alone: one line at the order, telling what her hands are doing and that
    she is laid to when it is done; her reef is started with the hands its own order would have and
    says no line of its own as it begins; the heave-to waits behind it and lays her to under her
    canvas when it is in, and the line she is hove to with names it."""
    world = _from(in_15)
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
        "Set the main staysail, its sheet flat aft; eased the foresail sheet to lie to.",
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
    """Her canvas's reefs in before the order, `heave to` is the short evolution: begun at once,
    her staysail set and her fore lateen's sheet eased as she is laid to."""
    world = _from(in_15)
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
        "Set the main staysail, its sheet flat aft; eased the foresail sheet to lie to.",
    ) in said
    assert not any("lying-to canvas" in t for _, t in said)
    _until(world, "ship.hove_to", n1)
    assert ship.extra["hove_to"]["canvas"] == ["main.topsail", "fore.lateen", "main.staysail"]


def test_filled_away_her_line_says_the_canvas_left_on_her(in_15):
    """`fill away` puts back nothing the heave-to took in, as it sets no course it hauled up; its
    line says what she is under, so that her reefs are known to be in."""
    world = _from(in_15)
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


def test_lying_to_under_more_than_her_canvas_her_watch_names_heave_to_which_serves(in_15):
    """Hove to under her canvas in 15 kn and a reef shaken out of her main topsail, the wind raised
    to 20 kn: she forereaches, her watch says so once, her main topsail not close reefed, naming
    `heave to`, which is taken as she lies to and lays her to again under her canvas, the reef taken
    in again."""
    world = _from(in_15)
    ship = world.ship
    _hove_to(world)
    world.run(300)
    world.submit("shake out the reef in the main topsail")
    wind = world.wind
    wind.follow(wind.base_direction, 20.0 * 1852.0 / 3600.0)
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
    assert "hove_to" in ship.extra
    n1 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    _until(world, "ship.hove_to", n1)
    assert ship.sails["main.topsail"].reefs == ship.sails["main.topsail"].reef_bands
    assert ship.extra["hove_to"]["canvas"] == ["main.topsail", "fore.lateen", "main.staysail"]
    world.run(600)
    assert not [e for e in world.log.all()[n1:] if e.data.get("canvas_short")]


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


@pytest.mark.parametrize(
    ("knots", "then"), [(8.0, None), (15.0, "set the foresail"), (25.0, "set plain sail")]
)
def test_a_heave_to_given_as_she_weighs_waits_for_her_reefs_where_wanted_and_lies_to(
    probe_file, knots, then
):
    """The trunk's merge (the lead's nudge 221): fault 79's wait for an all-lateen hull's lateens
    and her lying-to canvas's wait for its reefs stand side by side, each where it applies
    (`HeaveToScript._awaited`). Fault 79's harness on the tartanes (`test_anchor_words.py`): from
    her anchor in Groix road by night, `get under way`, `heave to` 30 s after she is aweigh and her
    lateens set 5 s on. She is no all-lateen hull, so fault 79's wait and its words are not hers.
    In 8 kn the heave-to waits behind the weighing alone and lays her to under her main topsail. In
    15 and 25 kn its one line at the order says her canvas's reef is taken in turn, behind the
    weighing; the heave-to waits for it, and lays her to under her canvas, her fore lateen set in
    the meantime and its sheet eased. Each is said hove to under a knot and a half of way, nothing
    failed, and she lies to ten minutes on. Before the merge (`f645affc`) the same, line for line,
    in each. On the trunk (`39be160c`), with no canvas of hers, the same in 8 kn; in 15 and 25 kn
    the heave-to began as she came under way, her lateens going up beside it, and failed 600 s
    on, "she would not lie to on the starboard tack, the wind on the starboard beam"."""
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
    assert world.submit("heave to").kind == "order.accepted"
    world.run(5)
    if then is not None:
        assert world.submit(then).kind == "order.accepted"
    _until(world, "ship.hove_to", n0, most=3600)
    way_kn = abs(units.ms_to_knots(ship.dyn.u))
    said = _lines(world, n0)
    texts = [t for _, t in said]
    assert not [t for k, t in said if k in ("evolution.failed", "order.rejected")]
    assert not [t for t in texts if "she lies to under her lateens" in t]
    assert way_kn < 1.5
    record = ship.extra["hove_to"]
    weighed = texts.index(next(t for k, t in said if k == "ship.under_way"))
    begun = texts.index("Hands to the braces; heave to.")
    assert weighed <= begun
    if knots < scripts.LYING_TO_CANVAS_KN:
        waited = [t for k, t in said if k == "evolution.waiting" and "eave to" in t]
        assert waited == ["'Heave to' will follow 'get under way', which the hands are still at."]
        assert not [k for k, _ in said if k == "sail.reefed"]
        assert said[-1] == (
            "ship.hove_to",
            "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
        )
        assert "canvas" not in record
    else:
        assert (
            "evolution.started",
            "Hands to close-reef the main topsail in turn, to heave to under her lying-to canvas; "
            "she is laid to when they are done, her main staysail set.",
        ) in said
        assert not [t for t in texts if "'Heave to' will follow" in t]
        reefed = texts.index("Reefed the main topsail; now set, 3 reefs.")
        lateen = texts.index("Set the foresail.")
        assert weighed < reefed < begun and lateen < begun
        assert any(t.endswith("eased the foresail sheet to lie to.") for t in texts[begun - 2 :])
        assert said[-1] == (
            "ship.hove_to",
            "Hove to on the starboard tack, main topsail close reefed to the mast, main staysail "
            "set, helm a-lee.",
        )
        assert record["canvas"] == ["main.topsail", "fore.lateen", "main.staysail"]
    world.run(600)
    assert "hove_to" in ship.extra
    assert not [e for e in world.log.all()[n0:] if e.kind == "evolution.failed"]
