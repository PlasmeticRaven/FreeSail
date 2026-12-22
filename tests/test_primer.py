"""The Sailing Master's Primer (docs/primer/) shows only orders the ship carries out.

Every fenced code block in the primer whose info string begins with
``orders`` is a list of orders, one per line, given here to the ship the
fence names as the game makes her: her people aboard, the real evolutions,
a steady wind, and each order worked to its end before the next is given.
The info string is::

    ```orders <ship> [<preset>] [<tack>] [<place>]

- ``<ship>`` is ``frigate`` (data/ships/frigate-36.yaml), ``schooner``
  (data/ships/topsail-schooner.yaml), ``cutter`` (data/ships/cutter.yaml) or
  ``brig`` (data/ships/brig.yaml).
- ``<preset>`` is the state the ship starts the block in: ``furled`` (the
  default: nothing set, yards square), ``plain-sail`` (the ship file's
  ``plain sail`` group set, the yards braced sharp up and the fore-and-aft
  sheets trimmed to the wind at 40° apparent, as setting them does), ``all-sail``
  (the ``all sail`` group set, studding sails and all: their booms rigged out, the
  yards square and the wind two points on her quarter) or ``reefed``
  (plain sail with one reef in every sail that has reef bands).
- ``<tack>`` is ``starboard`` (the default) or ``larboard``: which side the
  wind is on, which is what ``weather`` and ``lee`` resolve against.
- ``<place>`` is ``road``, off Falmouth in some twelve fathoms, for the
  anchor's orders; without it she is ten miles south of the Lizard. Or it is the name
  of a scenario of data/scenarios/, ``squadron`` or ``convoy-six``, for orders that
  want other ships in company: the ship, the wind and the sail are then the
  scenario's, and the fence says no more than the ship and the scenario.

Inside a block:

- a blank line, or a line beginning ``#`` that is not one of the forms
  below, is a comment and is ignored;
- a line beginning ``# or`` begins the block again: the lines under it are
  given to a ship made afresh, instead of those above it;
- a line beginning ``# rejected:`` is an order the chapter says the ship
  refuses; the test asserts that she does, and that no work begins by it, and that
  it is an order at all: its verb known, and its part one that some ship has (what
  a chapter shows to teach the words themselves is in ``TAUGHT_AS_NO_ORDER``);
- a line beginning ``world:`` is the owner's order to the world, given as the
  console gives it, and the test asserts that the world takes it;
- a line whose first word is a console driver command (``tick``,
  ``state``, ``muster``, ``hold``, ``go``, ``time``, ``log``, ``save``, ``replay``,
  ``help``, ``quit``) is skipped: it goes to the console, not the ship;
- any other line is an order the chapter says the ship accepts; the test
  asserts that she does, that the work of it does not fail, and that it is done.

A block tagged ``orders-pending`` (same syntax) shows an order that a
package still in flight will add, such as ``trim`` (package 13). It is
run the same way, but if any accepted line is refused because its verb is
unknown, the block is skipped instead of failed; once the verb exists the
block is checked in full, and the fence should then be retagged ``orders``.

The tables of forms are another matter: each form is asked only whether it
is understood, by a ship whose evolutions are stood in for by
``InstantRunner``, which records each start and applies the evolution's end
state at once. The blocks were run on it too until carried fault 227: it
takes every order, and nineteen lines that the ship refuses were printed as
taken.
"""

from __future__ import annotations

import math
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest

from freesail import orders
from freesail.core.clock import Clock
from freesail.core.rng import Rng
from freesail.core.world import Scenario, World
from freesail.crew import muster
from freesail.crew.routine import Routine
from freesail.evolutions.trim import set_sheet_angle, wanted_sheet_angle
from freesail.orders.errors import OrderError
from freesail.ship.graph import Ship
from freesail.ship.loader import load_spec
from freesail.ship.parts import SailState
from freesail.world.orders import CHANNELS as WORLD_CHANNELS

ROOT = Path(__file__).resolve().parents[1]
PRIMER = ROOT / "docs" / "primer"
SHIP_FILES = {
    "frigate": ROOT / "data" / "ships" / "frigate-36.yaml",
    "schooner": ROOT / "data" / "ships" / "topsail-schooner.yaml",
    "cutter": ROOT / "data" / "ships" / "cutter.yaml",
    "brig": ROOT / "data" / "ships" / "brig.yaml",
    "lugger": ROOT / "data" / "ships" / "lugger.yaml",  # package 43b: chapter 2's lug
    # package 75, Phase 5: chapter 28's ships
    "sixty-four": ROOT / "data" / "ships" / "sixty-four.yaml",
    "seventy-four": ROOT / "data" / "ships" / "seventy-four.yaml",
    "razee": ROOT / "data" / "ships" / "razee-44.yaml",
    "neufchatel": ROOT / "data" / "ships" / "hermaphrodite-brig.yaml",
    "bilander": ROOT / "data" / "ships" / "bilander.yaml",
}
SPECS = {name: load_spec(path) for name, path in SHIP_FILES.items()}

CHAPTERS = [
    "README.md",
    "01-the-ship.md",
    "02-the-wind-and-the-points-of-sail.md",
    "03-making-and-shortening-sail.md",
    "04-trimming.md",
    "05-going-about.md",
    "06-the-watch-and-the-log.md",
    "07-a-first-passage.md",
    "08-where-to-read-more.md",
    "09-the-glass-and-the-sky.md",
    "10-the-reckoning.md",
    "11-the-starting-book.md",
    "12-the-longitude.md",  # package 33b
    "13-the-tide-and-the-anchor.md",  # carried fault 227: sailed, its cables can be worked
    "14-the-port.md",  # package 35
    "15-other-sail.md",  # package 36
    "16-the-officer-of-the-watch.md",  # package 37
    "17-the-captain.md",  # package 40b: its block was never read
    "18-lessons.md",  # package 40b
    "19-the-wardroom.md",  # carried fault 227
    "20-the-director.md",  # package 50: the world orders refused at the prompt
    "23-colours-and-signals.md",  # package 71: the colours, the signals, the lights
    "24-the-squadron.md",  # carried fault 227: sailed in two scenarios, with ships in company
    "26-the-boat.md",  # package 82: the boat as a hull, the person aboard another ship
    "28-the-ships.md",  # package 75, Phase 5: the ships, the new hulls and the sub-types
]

DRIVER_COMMANDS = frozenset(
    {"hold", "go", "time", "tick", "state", "muster", "log", "save", "replay", "help"}
    | {"quit", "exit"}
)
# The blocks' ships keep the forenoon watch: the idlers are up (package 20).
PRIMER_TIME = datetime(1805, 6, 1, 10, 0)
PRESETS = ("furled", "plain-sail", "all-sail", "reefed")
TACKS = ("starboard", "larboard")
PLACES = {
    # ten miles south of the Lizard on the chart of the western Channel, so that chapter
    # 10's navigation orders have a reckoning to keep and a mark in sight (package 33a)
    "": {"lat_deg": 49.80, "lon_deg": -5.20},
    # off Falmouth, eleven fathoms at the chart's datum and shoaling ahead of her
    "road": {"lat_deg": 50.11, "lon_deg": -5.04},
}
# the scenarios a fence may name, for the orders that want other ships in company
SCENARIOS = ("squadron", "convoy-six")
# where the wind is, in degrees off her bow, for a preset that is not on a wind
WIND_OFF_DEG = {"all-sail": 157.5}
# what a chapter prints as refused to teach the words themselves: no ship knows the verb, or
# has the part. Every other refusal is of an order she knows, for her state or her rig.
TAUGHT_AS_NO_ORDER = {
    "by and large",
    "club haul",
    "as you were",
    "set the mizzen topgallant studdingsail",
    'standing order "x": at sunset then set the royls',
}

FENCE = re.compile(r"^```(orders(?:-pending)?)\b([^\n]*)\n(.*?)^```", re.M | re.S)


# ---------------------------------------------------------------------------
# A runner that finishes every evolution the moment it starts
# ---------------------------------------------------------------------------


class InstantRunner:
    """Stands in for the evolution runner: records starts, applies end states."""

    def __init__(self) -> None:
        self.started: list[tuple[str, str, dict[str, Any]]] = []

    def start(self, ship: Ship, evolution_id: str, subject_id: str, params=None) -> str:
        p = dict(params or {})
        self.started.append((evolution_id, subject_id, p))
        self._apply(ship, evolution_id, subject_id, p)
        return f"Started {evolution_id} on {subject_id}."

    @staticmethod
    def _apply(ship: Ship, evo: str, subject: str, p: dict[str, Any]) -> None:
        if evo.startswith("set_"):
            ship.sails[subject].state = SailState.SET
        elif evo in ("take_in_studding", "take_in_flying"):
            # a flying sail is sent down whole (package 57): stowed, as a studding sail is
            ship.sails[subject].state = SailState.FURLED
        elif evo.startswith("take_in_"):
            ship.sails[subject].state = SailState.IN_THE_GEAR
        elif evo == "furl_all":
            for sail in ship.sails.values():
                if sail.state is not SailState.UNBENT:
                    sail.state = SailState.FURLED
        elif evo.startswith("furl_"):
            ship.sails[subject].state = SailState.FURLED
        elif evo in ("reef_bowsprit", "rig_out_bowsprit"):
            # the cutter's running bowsprit (package 32b): run in to its housed length
            # or out to its full one, as the evolutions' end states have it
            spar = ship.spars[subject]
            spar.rigged_out = evo == "rig_out_bowsprit"
            spar.length_m = spar.full_length_m if spar.rigged_out else spar.housed_length_m
        elif evo.startswith("reef_"):
            sail = ship.sails[subject]
            n = sail.reef_bands if p.get("close") else int(p.get("reefs", 1))
            sail.reefs = min(sail.reefs + n, sail.reef_bands)
        elif evo.startswith("shake_out_"):
            sail = ship.sails[subject]
            sail.reefs = max(sail.reefs - int(p.get("reefs", 1)), 0)
        elif evo == "brace":
            ship.spars[subject].brace_angle = float(p.get("target_angle", 0.0))
        elif evo in ("tack", "wear"):
            ship.dyn.apparent_wind_angle = -ship.dyn.apparent_wind_angle
            for yard in ship.spars.values():
                if yard.is_yard:
                    yard.brace_angle = -yard.brace_angle
        elif evo == "heave_to":
            # As the real script does: the courses hauled up and, on a ship
            # with yards on more than one mast, the driver brailed up.
            masts_with_yards = {
                ship.mast_of(y).id for y in ship.spars.values() if y.is_yard and ship.mast_of(y)
            }
            for sail in ship.sails.values():
                if not sail.is_set:
                    continue
                yard = ship.yard_of(sail)
                parent = ship.parent_of(yard) if yard is not None else None
                if sail.cls == "square" and parent is not None and parent.cls == "mast":
                    sail.state = SailState.IN_THE_GEAR
                elif sail.cls == "gaff" and len(masts_with_yards) > 1:
                    sail.state = SailState.IN_THE_GEAR
            ship.extra["hove_to"] = {"yards": [], "sign": 1.0}
        elif evo == "fill_away":
            ship.extra.pop("hove_to", None)


def make_ship(which: str, preset: str, tack: str) -> Ship:
    ship = Ship(SPECS[which])
    ship.extra["evolutions"] = InstantRunner()
    # a World around the ship, so that chapter 7's standing orders have a book to be
    # entered in (spec M4 §3: `standing order "x": ...` needs the runtime the World
    # attaches); the blocks never tick it
    # ...and on the sphere, ten miles south of the Lizard on the chart of the western
    # Channel, so that chapter 10's navigation orders have a reckoning to keep and a
    # mark in sight (package 33a; the reckoning refuses every order on the plane)
    world = World(
        seed=7,
        scenario=Scenario(
            start_time=PRIMER_TIME,
            position={"lat_deg": 49.80, "lon_deg": -5.20},
            region="channel-west",
        ),
        ship=ship,
    )
    if ship.spec.crew is not None:
        # the ship's company and the watch routine, as make_world attaches them, so that
        # chapter 6's crew orders have hands to call (package 20)
        ship.extra["crew"] = muster(ship.spec.crew, Rng(7).stream("muster"), ship_name=ship.name)
        ship.extra["routine"] = Routine(ship.extra["crew"], Clock(PRIMER_TIME))
    # a scripted officer of the watch at its station, silent and never sampled but at the
    # captain's word, so that chapter 16's deck sentences have an officer to give the deck
    # to (package 37); the watcher's station stays empty, as the chapters' blocks never
    # address it
    from freesail.agents import Fake, Harness, SamplingPolicy
    from freesail.agents.agent import officer

    Harness(
        world,
        officer(SamplingPolicy(lockstep=True), world=world),
        Fake([]),
        save=lambda w, why: None,
    ).start()
    sign = 1.0 if tack == "starboard" else -1.0
    ship.dyn.apparent_wind_angle = sign * math.radians(40.0)
    ship.dyn.apparent_wind_speed = 8.0
    if preset != "furled":
        under_sail(ship, preset, sign)
    return ship


def under_sail(ship: Ship, preset: str, sign: float) -> None:
    """The preset's sails set and trimmed to the wind she has, and her yards sharp up; under
    all sail, square, with the studding sails' booms rigged out, as they are to set them."""
    group = "all sail" if preset == "all-sail" else "plain sail"
    for sail_id in ship.groups[group]:
        sail = ship.sails[sail_id]
        sail.state = SailState.SET
        if sail.is_fore_and_aft:
            # as setting the sail does: the sheet worked to the trim for the apparent wind
            # (package 32e: the sheet holds the trim)
            set_sheet_angle(ship, sail, wanted_sheet_angle(sail.cls, ship.dyn.apparent_wind_angle))
    for yard in ship.spars.values():
        if yard.is_yard:
            yard.brace_angle = 0.0 if preset == "all-sail" else sign * yard.brace_limit
    if preset == "all-sail":
        for spar in ship.spars.values():
            if spar.cls == "studdingsail_boom" and spar.id != "ringtail_boom":
                spar.rigged_out = True
    if preset == "reefed":
        for sail in ship.sails.values():
            if sail.is_set and sail.reef_bands:
                sail.reefs = 1


# ---------------------------------------------------------------------------
# Extracting the blocks
# ---------------------------------------------------------------------------


@dataclass
class Block:
    chapter: str
    line: int
    pending: bool
    ship: str
    preset: str
    tack: str
    lines: list[str]
    place: str = ""

    @property
    def id(self) -> str:
        return f"{self.chapter}:{self.line}"

    def runs(self) -> list[list[tuple[int, str]]]:
        """The block's lines with their numbers in the chapter, parted at each `# or`."""
        out: list[list[tuple[int, str]]] = [[]]
        for n, raw in enumerate(self.lines, start=self.line + 1):
            if re.match(r"#\s*or\b", raw.strip(), re.I):
                out.append([])
            else:
                out[-1].append((n, raw))
        return out


def parse_info(info: str, where: str) -> tuple[str, str, str, str]:
    words = info.split()
    if not words or words[0] not in SHIP_FILES:
        raise ValueError(f"{where}: an orders fence must name the ship: ```orders frigate")
    ship = words[0]
    preset, tack, place = "furled", "starboard", ""
    for w in words[1:]:
        if w in PRESETS:
            preset = w
        elif w in TACKS:
            tack = w
        elif w and (w in PLACES or w in SCENARIOS):
            place = w
        else:
            raise ValueError(f"{where}: unknown word {w!r} in the fence (presets {PRESETS})")
    if place in SCENARIOS and len(words) > 2:
        raise ValueError(f"{where}: her sail and tack are the scenario's; say no more than {place}")
    return ship, preset, tack, place


def blocks_of(path: Path) -> list[Block]:
    text = path.read_text(encoding="utf-8")
    out: list[Block] = []
    for m in FENCE.finditer(text):
        line = text.count("\n", 0, m.start()) + 1
        ship, preset, tack, place = parse_info(m.group(2), f"{path.name}:{line}")
        out.append(
            Block(
                chapter=path.name,
                line=line,
                pending=m.group(1) == "orders-pending",
                ship=ship,
                preset=preset,
                tack=tack,
                lines=m.group(3).splitlines(),
                place=place,
            )
        )
    return out


def all_blocks() -> list[Block]:
    out: list[Block] = []
    for name in CHAPTERS:
        path = PRIMER / name
        if path.exists():
            out.extend(blocks_of(path))
    return out


BLOCKS = all_blocks()


def classify(line: str) -> tuple[str, str]:
    """('accept' | 'reject' | 'world' | 'skip', order text) for one line of a block."""
    s = line.strip()
    if not s:
        return "skip", ""
    if s.startswith("#"):
        body = s[1:].strip()
        if body.lower().startswith("rejected:"):
            return "reject", body[len("rejected:") :].strip()
        return "skip", ""
    if s.split()[0].lower() in DRIVER_COMMANDS:
        return "skip", ""
    if s.lower().startswith("world:"):
        return "world", s[len("world:") :].strip()
    return "accept", s


# ---------------------------------------------------------------------------
# The tests
# ---------------------------------------------------------------------------


def test_every_chapter_exists_and_is_listed_in_the_readme():
    readme = (PRIMER / "README.md").read_text(encoding="utf-8")
    for name in CHAPTERS:
        assert (PRIMER / name).exists(), f"missing chapter {name}"
        if name != "README.md":
            assert name in readme, f"README.md does not link {name}"


def test_the_lessons_name_their_scenarios_each_loads_at_seed_7_and_the_officers_words_stand():
    """Package 40b (spec M6 §6): chapter 18's lessons are quoted from runs of their own
    scenarios at seed 7, which the chapter names and a reader can sail; and the officer
    of the ninth game's two conditions are written down in its words."""
    from freesail.world.scenarios import load_scenario

    text = (PRIMER / "18-lessons.md").read_text(encoding="utf-8")
    named = set(re.findall(r"data/scenarios/(lesson-[a-z-]+\.yaml)", text))
    assert named == {
        "lesson-landfall.yaml",
        "lesson-reckoning.yaml",
        "lesson-falmouth.yaml",
        "lesson-lee-shore.yaml",
    }
    for name in sorted(named):
        sf = load_scenario(ROOT / "data" / "scenarios" / name)
        assert sf.seed == 7 and sf.scenario.region == "channel-west", name
        assert not sf.standing_orders, name  # the lesson's orders are the officer's alone
    assert (
        '"to have made a few more landfalls on my own reckoning, and taken her in and out of '
        'a road or two without your hand on the con"'
    ) in text
    assert "seed 7" in text


def test_the_primer_shows_enough_orders():
    accepted = sum(1 for b in BLOCKS for ln in b.lines if classify(ln)[0] == "accept")
    rejected = sum(1 for b in BLOCKS for ln in b.lines if classify(ln)[0] == "reject")
    assert len(BLOCKS) >= 25
    assert accepted >= 100
    assert rejected >= 10
    assert any(b.ship == "schooner" for b in BLOCKS)
    refused = {t for b in BLOCKS for k, t in map(classify, b.lines) if k == "reject"}
    assert TAUGHT_AS_NO_ORDER <= refused, "a line is listed that no chapter prints"


# The wind the blocks are sailed in.
WIND_KN = 15.0
# An order's work is run to its end, or for an hour and a half of the ship's time: a
# boarding or a chase has none in these waters.
WORK_S = 5400
# What the log calls work that was begun and let go: no work is in hand after it either.
GIVEN_UP = {"evolution.belayed", "work.belayed"}
# What it calls work that failed: an evolution's failure, and a tack that missed stays, the one
# evolution whose failure has a kind of its own (`data/evolutions/tack.yaml`).
FAILED = {"evolution.failed", "ship.fell_off"}


def crewed_world(block: Block) -> World:
    """The block's ship as the game makes her, with her people, her watches and the real
    evolutions, under way at four knots in fifteen of steady wind six points off her bow
    (on her quarter under all sail), and her sails as the fence's preset has them."""
    from freesail.agents import Fake, Harness, SamplingPolicy
    from freesail.agents.agent import officer
    from freesail.api.session import make_world

    if block.place in SCENARIOS:
        return scenario_world(block)
    sign = 1.0 if block.tack == "starboard" else -1.0
    off = WIND_OFF_DEG.get(block.preset, 67.5)
    # south from the Lizard, the sea all before her; in the road north, for the shoaler water
    heading = 0.0 if block.place else 180.0
    world = make_world(
        7,
        str(SHIP_FILES[block.ship]),
        Scenario(
            start_time=PRIMER_TIME,
            position=dict(PLACES[block.place]),
            region="channel-west",
            wind_from_deg=(heading + sign * off) % 360.0,
            wind_speed_kn=WIND_KN,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=heading,
            ship_speed_kn=4.0,
        ),
    )
    # the scripted officer of the watch, as `make_ship` has one (chapter 16)
    Harness(
        world,
        officer(SamplingPolicy(lockstep=True), world=world),
        Fake([]),
        save=lambda w, why: None,
    ).start()
    ship = world.ship
    if block.preset != "furled":
        ship.dyn.apparent_wind_angle = sign * math.radians(WIND_OFF_DEG.get(block.preset, 55.0))
        under_sail(ship, block.preset, sign)
    world.run(10)  # she feels the wind before the first order
    return world


def scenario_world(block: Block) -> World:
    """The scenario the fence names, begun as a driver begins it, her first orders done and
    her standing orders belayed: what she does then is by the block's own lines."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(ROOT / "data" / "scenarios" / f"{block.place}.yaml")
    assert sf.ship_file and (ROOT / sf.ship_file) == SHIP_FILES[block.ship], (
        f"{block.id}: the ship of {block.place}.yaml is {sf.ship_file}, not the {block.ship}"
    )
    world = make_scenario_world(sf)
    begin(world, sf)
    work_out(world)
    world.submit("belay all standing orders")
    return world


def work_out(world: World) -> int:
    """Run her on until no work is in hand, for `WORK_S` at most: the seconds it took."""
    world.run(2)
    worked = 2
    while world.ship.extra["evolutions"].work() and worked < WORK_S:
        world.run(2)
        worked += 2
    return worked


def no_order_at_all(text: str, answer: str) -> bool:
    """Whether a refusal is of the words and not of the ship: a verb no ship knows, or a part
    that none of the primer's ships has (the spanker is one, though the cutter has none).
    **What this doesn't see:** an order she knows, said wrongly after its verb."""
    if " is not an order" in answer:
        return True
    if "There is no such part as" not in answer:
        return False
    for name in SPECS:
        try:
            orders.handle(make_ship(name, "plain-sail", "starboard"), text)
        except OrderError as e:
            if "There is no such part as" in str(e):
                continue
        return False
    return True


def sail_block(block: Block) -> None:
    """Give a block's lines to its ship; an AssertionError where she and the book differ."""
    for run in block.runs():
        world = crewed_world(block)
        runner = world.ship.extra["evolutions"]
        for n, raw in run:
            kind, text = classify(raw)
            if kind == "skip":
                continue
            where = f"{block.chapter}:{n} ({block.ship}, {block.preset}, {block.tack} tack)"
            if kind == "world":
                told = world.world_order(text)
                assert told.data["result"] != "refused", (
                    f"{where}: {text!r} was refused: {told.text}"
                )
                continue
            in_hand = [i.inst_id for i in runner.work()]
            said = len(world.log.all())
            answer = world.submit(text)
            refused = answer.kind == "order.rejected"
            if kind == "reject":
                assert refused, f"{where}: {text!r} is printed as refused, and she takes it"
                begun = [i.inst_id for i in runner.work() if i.inst_id not in in_hand]
                assert not begun, f"{where}: a refused order started something"
                assert no_order_at_all(text, answer.text) == (text in TAUGHT_AS_NO_ORDER), (
                    f"{where}: {text!r} is printed as an order she refuses, and it is no "
                    f"order any ship knows (or is listed as none, and is one): {answer.text}"
                )
                continue
            if refused and block.pending and "is not an order this ship" in answer.text:
                pytest.skip(f"{where}: {text!r} waits on a verb not yet in the vocabulary")
            assert not refused, f"{where}: {text!r} was refused: {answer.text}"
            assert answer.text[0].isupper(), f"{where}: log line {answer.text!r}"
            worked = work_out(world)
            failed = [e.text for e in world.log.all()[said:] if e.kind in FAILED]
            assert not failed, f"{where}: {text!r} was taken, and failed: {failed}"
            given_up = [e.text for e in world.log.all()[said:] if e.kind in GIVEN_UP]
            assert not given_up or text.startswith("belay"), (
                f"{where}: {text!r} was taken, and its work given up: {given_up}"
            )
            waits = [e.text for e in world.log.all()[said:] if "ot hands enough" in e.text]
            assert not runner.work(), (
                f"{where}: {text!r} was taken, and is still in hand after {worked} s: {waits}"
            )


@pytest.mark.parametrize("block", BLOCKS, ids=[b.id for b in BLOCKS])
def test_orders_block(block: Block):
    """Each block of the primer, sailed as printed by a crewed ship (carried fault 227: a
    model at a station learns the orders from these blocks)."""
    sail_block(block)


TOPMEN = "send the fore topmen aloft to loose the fore topsail"
GIVES_UP = 'standing order "give up": every minute then belay all work'


@pytest.mark.parametrize(
    "ship,lines,words",
    [
        ("frigate", ["send down the topgallant masts", "strike the topmasts"], None),
        ("frigate", ["strike the topmasts"], "was refused: .*Send down the topgallant masts first"),
        ("frigate", ["# rejected: set the fore topsail"], "printed as refused, and she takes it"),
        ("frigate", ["loose sails to dry", "loose the sails to dry"], "refused: .*no furled sail"),
        ("frigate", ["loose sails to dry", "# or", "loose the sails to dry"], None),
        ("frigate", ["loose sails to dry", "# Or", "loose the sails to dry"], None),
        ("frigate", ["# rejected: frobnicate the binnacle"], "no order any ship knows"),
        ("frigate", ["# rejected: set the frobnicator"], "no order any ship knows"),
        ("cutter", ["# rejected: set the spanker", "# rejected: by and large"], None),
        ("schooner", [TOPMEN], "still in hand after .*three hands for it"),
        ("schooner", ["call all hands", TOPMEN], None),
        ("schooner", ["call all hands", GIVES_UP, TOPMEN], "its work given up"),
        ("frigate", ['world: squadron "the Channel squadron": join the Amazon'], "was refused"),
    ],
    ids=[
        "as she does it",
        "refused",
        "taken",
        "one after the other",
        "one or the other",
        "with a capital",
        "no verb",
        "no part",
        "another ship's part, and words taught",
        "never done",
        "done with all hands",
        "begun and given up",
        "no squadron to join",
    ],
)
def test_a_block_that_differs_from_the_ship_fails(ship: str, lines: list[str], words: str | None):
    """The blocks' test has teeth: a line the ship refuses, printed as taken, fails, and so
    does one she takes, printed as refused, or takes and never does or gives up, or a refusal
    of words that are no order; and `# or` gives the lines under it afresh."""
    block = Block("by hand", 0, False, ship, "furled", "starboard", lines)
    if words is None:
        sail_block(block)
        return
    with pytest.raises(AssertionError, match=words):
        sail_block(block)


@pytest.mark.parametrize("wind_kn,misses", [(15.0, False), (34.0, True)])
def test_a_tack_that_misses_stays_fails_its_block(monkeypatch, wind_kn: float, misses: bool):
    """Begun at four knots under plain sail, the frigate goes about in fifteen knots of wind and
    misses stays in thirty-four. The order is taken both times and its work comes to an end, and
    a missed tack is no `evolution.failed`: the block passed (the reader of 5d615747)."""
    monkeypatch.setattr(sys.modules[__name__], "WIND_KN", wind_kn)
    block = Block("by hand", 0, False, "frigate", "plain-sail", "starboard", ["tack ship"])
    if not misses:
        sail_block(block)
        return
    with pytest.raises(AssertionError, match="was taken, and failed: .*she fell off"):
        sail_block(block)


def test_a_rejected_line_that_parses_fails_the_test():
    """The convention has teeth: a '# rejected:' order that the ship accepts is an error."""
    ship = make_ship("frigate", "furled", "starboard")
    with pytest.raises(pytest.fail.Exception):
        with pytest.raises(OrderError):
            orders.handle(ship, "set the fore topsail")


def test_presets_put_the_ship_in_the_state_the_chapters_assume():
    plain = make_ship("frigate", "plain-sail", "starboard")
    assert plain.sails["fore.topsail"].is_set and not plain.sails["fore.royal"].is_set
    main_yard = plain.spars["main.yard"]
    assert main_yard.brace_angle == pytest.approx(main_yard.brace_limit)
    larboard = make_ship("frigate", "plain-sail", "larboard")
    assert larboard.dyn.tack == "larboard"
    assert larboard.spars["main.yard"].brace_angle < 0
    reefed = make_ship("schooner", "reefed", "starboard")
    assert reefed.sails["main.sail"].reefs == 1 and reefed.sails["fore.topsail"].reefs == 1
    # under all sail she is as a ship can be that has set it: the booms out, the yards square
    everything = make_ship("frigate", "all-sail", "starboard")
    assert everything.sails["fore.topmast.studdingsail.larboard"].is_set
    booms = {s.id: s.rigged_out for s in everything.spars.values() if s.cls == "studdingsail_boom"}
    # the ringtail is not set, and its boom is in
    assert len(booms) > 1 and booms.pop("ringtail_boom") is False and all(booms.values())
    assert everything.spars["fore.yard"].brace_angle == 0.0


def test_instant_runner_applies_end_states():
    ship = make_ship("frigate", "furled", "starboard")
    orders.handle(ship, "set the fore topsail")
    assert ship.sails["fore.topsail"].is_set
    orders.handle(ship, "reef the fore topsail, two reefs")
    assert ship.sails["fore.topsail"].reefs == 2
    orders.handle(ship, "shake out a reef in the fore topsail")
    assert ship.sails["fore.topsail"].reefs == 1
    orders.handle(ship, "take in the fore topsail")
    assert ship.sails["fore.topsail"].state is SailState.IN_THE_GEAR
    orders.handle(ship, "furl the fore topsail")
    assert ship.sails["fore.topsail"].state is SailState.FURLED
    orders.handle(ship, "brace the main yard sharp up on the larboard tack")
    main_yard = ship.spars["main.yard"]
    assert main_yard.brace_angle == pytest.approx(-main_yard.brace_limit)
    orders.handle(ship, "tack ship")
    assert ship.dyn.tack == "larboard"


# ---------------------------------------------------------------------------
# Package 33c: every form in the forms tables of chapters 10 and 11 parses
# ---------------------------------------------------------------------------

# The tables of forms, by chapter and the headings they stand under (every chapter that has
# one: the grammar whole, checked against the vocabulary from the primer's side).
FORM_TABLES = {
    "10-the-reckoning.md": ("## Every form, in a table",),
    "11-the-starting-book.md": ("## The dialect's forms, in a table", "## The events, whole"),
    "12-the-longitude.md": ("## Every form the longitude's orders take",),
    "13-the-tide-and-the-anchor.md": ("## The forms, in a table",),
    "14-the-port.md": ("## The forms, in a table",),
    "15-other-sail.md": ("## The forms, in a table",),
    "16-the-officer-of-the-watch.md": ("## The forms, in a table",),
    "17-the-captain.md": ("## The forms, in a table",),
    "19-the-wardroom.md": ("## The forms, in a table",),
    "20-the-director.md": ("## The forms, in a table",),
    "23-colours-and-signals.md": ("## The forms, in a table",),
    "24-the-squadron.md": ("## The forms, in a table",),
}
TICK = "`"


def table_forms(chapter: str, heading: str) -> list[str]:
    """Every form in the tables under `heading`: in a table of three columns the first two
    (the form, and the forms also taken), in one of two the first."""
    text = (PRIMER / chapter).read_text(encoding="utf-8")
    section = text.split(heading, 1)[1].split("\n## ", 1)[0]
    forms: list[str] = []
    for line in section.splitlines():
        if not line.startswith("|") or set(line) <= set("|- "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells[0].startswith(TICK):
            continue  # the header
        for cell in cells[: 2 if len(cells) == 3 else 1]:
            forms += [f for i, f in enumerate(cell.split(TICK)) if i % 2 == 1]
    return forms


# The forms of the tables that are not the ship's to take: the driver's and the doors'
# flags, a model's tool, the seat's own sentence, the scenario file's keys, a question to a
# person nobody holds (the director's, answered only with one seated). Each is a sentence
# of its chapter's prose, never a line the ship reads.
NOT_THE_SHIPS = frozenset(
    {
        "ask the cook what is for dinner",
        "brief",
        "budget",
        "models",
        "seats",
        "seats_in_voyage",
        "seats_on_the_players_ship",
        "stand by, asleep below until called",
        "stand by until noon, or a fix, or the true wind exceeds 30 knots",
        "stand_by",
        "the director's log",
        "the truth",
        "two stories",
        "two stories 40",
        "world_order",
    }
)


def is_the_ships(form: str) -> bool:
    """Whether a table's form is an order the ship reads: not a door's flag (`--seat`), a
    placeholder (`<words>`, `...`), a tool call (`chart(span)`), the director's own
    sentences (`director: brief`), a scenario file's line (`intent:`), or the list above."""
    if form.startswith("--") or "<" in form or "..." in form or "(" in form:
        return False
    if form.endswith(":"):
        return False  # a scenario file's key (`ships:`)
    if form.startswith(("director:", "intent:", "world:")):
        return False
    return form not in NOT_THE_SHIPS


STANDING_HEADS = ("when ", "at ", "every ", "if ")
EVERY_FORM = [
    (ch, f) for ch, headings in FORM_TABLES.items() for h in headings for f in table_forms(ch, h)
]
FORMS = [(ch, f) for ch, f in EVERY_FORM if is_the_ships(f)]
WORLD_FORMS = [(ch, f) for ch, f in FORMS if f.split(":")[0] in WORLD_CHANNELS]
FORMS = [(ch, f) for ch, f in FORMS if (ch, f) not in WORLD_FORMS]


def test_the_forms_tables_are_there_and_large_enough():
    by_chapter = {ch: [f for c, f in FORMS if c == ch] for ch in FORM_TABLES}
    assert len(by_chapter["10-the-reckoning.md"]) >= 90
    assert len(by_chapter["11-the-starting-book.md"]) >= 240  # the events whole among them
    assert sum(1 for _, f in FORMS if f.startswith(STANDING_HEADS)) >= 260
    assert len(WORLD_FORMS) >= 20
    # what the rule leaves out is a door's or the director's, never a form that looks like
    # the ship's; the list of the rest is exact, so a form added to a table is judged
    left_out = {f for ch, f in EVERY_FORM if not is_the_ships(f)}
    assert NOT_THE_SHIPS <= left_out, NOT_THE_SHIPS - left_out


def test_every_event_of_the_registry_is_in_the_events_table():
    """Chapter 11's table of events whole names every event the book's `at` takes, and
    nothing the registry has not got (the test that keeps the book and the game one)."""
    from freesail.api import readings as R

    forms = table_forms("11-the-starting-book.md", "## The events, whole")
    events = {f.removeprefix("at ") for f in forms}
    assert all(f.startswith("at ") for f in forms)
    taken = {w for w, s in R.EVENTS.items() if not s.absent}
    assert events == taken, events ^ taken
    # an absent event (registered with the sentence the book refuses it by, until the
    # world has it) is not a form the book takes, and the table is of those alone
    assert not events & {w for w, s in R.EVENTS.items() if s.absent}


@pytest.mark.parametrize("chapter,form", WORLD_FORMS, ids=[f"{c[:2]}: {f}" for c, f in WORLD_FORMS])
def test_every_world_order_form_in_the_tables_parses_to_its_channel(chapter: str, form: str):
    """A world order's form in a chapter's table (the director's, chapter 20's and 24's)
    parses to a channel the world knows; the ship refuses it at her prompt, in words."""
    from freesail.world import orders as WO

    parsed = WO.parse(form)
    assert parsed.channel in WO.CHANNELS, (chapter, form, parsed)
    ship = make_ship("frigate", "plain-sail", "starboard")
    with pytest.raises(OrderError, match="an order to the world"):
        orders.handle(ship, form)


@pytest.mark.parametrize("chapter,form", FORMS, ids=[f"{c[:2]}: {f}" for c, f in FORMS])
def test_every_form_in_the_forms_tables_is_taken(chapter: str, form: str):
    """Package 33c (the owner's note at gate 5b: the reckoning's terms unclear with the
    primer beside him, many orders refused): every form of the master's orders and the
    reckoning's readings in chapter 10's table, and every form of the dialect in chapter
    11's, is understood by the frigate off the Lizard. An order may be refused for the
    ship's state (the sun not on the meridian, a mark not in sight), never for its words;
    a condition or an event is given as a standing order and must be entered."""
    from freesail.orders.errors import UnknownNounError, UnknownVerbError

    ship = make_ship("frigate", "plain-sail", "starboard")
    if form.startswith(STANDING_HEADS):
        head = f"every glass, {form}" if form.startswith("if ") else form
        kind, log, _ = orders.handle(ship, f'standing order "form": {head} then trim sails')
        assert kind == "standing.given", log
        return
    try:
        kind, log, _ = orders.handle(ship, form)
    except (UnknownVerbError, UnknownNounError) as e:
        raise AssertionError(f"{chapter}: {form!r} was not understood: {e}") from None
    except OrderError as e:
        words = str(e)
        assert "was understood, but not" not in words, f"{form!r}: {words}"
        assert "takes nothing after it" not in words, f"{form!r}: {words}"
        return
    assert kind and log and log[0].isupper(), (form, log)
