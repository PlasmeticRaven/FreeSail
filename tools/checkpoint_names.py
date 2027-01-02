"""The names the game's own checkpoints hold (package 115, part B; the cold review's 5.4).

    python tools/checkpoint_names.py            # the census, compared with the list
    python tools/checkpoint_names.py --write    # the list written again from the census
    python tools/checkpoint_names.py --write --jobs 4   # the same, on four processes
    python tools/checkpoint_names.py --rulings --write  # the list with `HELD` added, no census

A checkpoint (`freesail/core/replay.py`) is a pickle, and a pickle names the classes and
functions its loading calls. The loader admits an exact list of those names
(`freesail/core/checkpoint_names.py`, `ADMITTED`) and nothing else. This tool makes the
list from what the game's own checkpoints hold: every scenario under `data/scenarios/`
begun as the harbour begins it (the server's `prepare_game`), run and checkpointed; the
kept saves under `tests/fixtures/saves/`, and each played on with a station left in it
taken again; a fight; a port, a ship in it and her business; the far world; the wardroom
(`wardroom_world`: the stations seated as play seats them, the watcher, the player at a
seat, a captain and an officer at work); a practice at the great guns (`practice_world`:
a cask heaved over and engaged); a boat away as a hull (`boat_world`: under oars, then
under her lug); a shot hole plugged (`plugs_world`: the carpenter's store of plugs
opened, package 138's carried fault 123); a boarding (`boarding_world`: a French
frigate grappled and her deck boarded, the fight on, carried fault 142); and the everyday
orders (`orders_world`: the well sounded, cleared for action, hove to and filled away,
the colours struck, carried fault 142's guard); and a lateen ship kept full and by
(`lateens_world`: her sheets hauled in for the helm, package 90, X-9), and one taken
aback on a course and told so (`astern_world`, carried fault 188); and a ship pulled
under her own sweeps in a calm (`sweeps_world`, package 90, A7). The list is
written from a long census (`LIST_RUN_S`, two hours of each scenario, where the
fishermen's gear is out and the people's needs have come due) and the kin of every class
it meets (`kin`); truth 7-606 (`tests/test_known_truths.py`) takes the short one
(`RUN_S`, ten minutes) and fails when any checkpoint of the game's own holds a name the
list lacks, so that a new class in a checkpoint is added to the list on purpose and seen
in the diff.

The census reads the game's own pickles with a recording loader; it never reads a
checkpoint from elsewhere.

**Every class the game defines is ruled on** (carried fault 204). A census finds what the
games it plays happened to hold, and `kin` spreads only from the modules it met: a book
drafted, a watch called and the upper masts being sent down were each in no game of it, and
a checkpoint of such a game was refused. So the check begins from the other end.
`game_classes` reads every class out of the game's source files, and each is on the list,
or in `LEFT_OFF` by its name with the reason it is in no checkpoint, or left off by its kind
(`by_kind`: an error). A class that is none of these fails
`tests/test_checkpoint_rulings.py` the day it is written, whatever is played. A class a
world does hold and no game of the census has shown is put in `HELD`, with where it is
held, and the tool writes it with the rest.
"""

from __future__ import annotations

import argparse
import ast
import gzip
import pickle
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

SCENARIOS = ROOT / "data" / "scenarios"
FIXTURES = ROOT / "tests" / "fixtures" / "saves"
LIST_FILE = ROOT / "freesail" / "core" / "checkpoint_names.py"
RUN_S = 600  # ten minutes of each scenario: its routine, its runner and its book under way
LIST_RUN_S = 7200  # the list's census: two hours of each (JUDGEMENT: past the first watch)

# The game's own worlds beyond the scenarios' openings (name, scenario, seconds run, orders
# given first): a fight with the guns cast loose and fired, a port with the ship's business
# done in it, and the far world.
WORLDS: tuple[tuple[str, str, int, tuple[str, ...]], ...] = (
    (
        "a fight",
        "first-action.yaml",
        1800,
        ("beat to quarters", "cast loose the guns", "fire as they bear"),
    ),
    ("a port", "merchant-passage.yaml", 3600, ()),
    ("the far world", "madeira.yaml", 3600, ()),
)


class _Census(pickle.Unpickler):
    """The game's own pickle read with every name it calls recorded."""

    def __init__(self, f, seen: set[tuple[str, str]]):
        super().__init__(f)
        self.seen = seen

    def find_class(self, module: str, name: str):  # type: ignore[no-untyped-def]
        self.seen.add((module, name))
        return super().find_class(module, name)


def names_of_bytes(body: bytes) -> set[tuple[str, str]]:
    import io

    seen: set[tuple[str, str]] = set()
    _Census(io.BytesIO(body), seen).load()
    return seen


def names_of_file(path: Path) -> set[tuple[str, str]]:
    seen: set[tuple[str, str]] = set()
    with gzip.open(path, "rb") as f:
        f.readline()  # the header, JSON
        _Census(f, seen).load()
    return seen


def scenario_world(path: Path, run_s: int, orders: tuple[str, ...] = ()):
    """A scenario begun as the harbour begins it, run, its orders given first."""
    from freesail.ui.server import prepare_game, server_parser

    args = server_parser().parse_args(["--scenario", str(path)])
    world = prepare_game(args, say=lambda _line: None)
    for order in orders:
        world.submit(order)
    world.run(run_s)
    return world


def wardroom_world(run_s: int = 3600):
    """The stations seated, as play seats them: a scenario begun as the harbour begins it
    with the scripted watcher and the player at the master's seat, the fake captain and
    the fake officer each through a harness of his own, the captain giving the officer the
    deck and his word, the officer at work and standing by; run an hour."""
    from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call
    from freesail.agents.agent import captain, officer
    from freesail.agents.fake import captain_of_the_ship
    from freesail.ui.server import prepare_game, server_parser

    args = server_parser().parse_args(
        ["--scenario", str(SCENARIOS / "merchant-cutter.yaml"), "--watcher", "fake"]
        + ["--seat", "master"]
    )
    world = prepare_game(args, say=lambda _line: None)
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    orders = ["trim sails", "heave the log"]

    def keep_her(last, turns):  # type: ignore[no-untyped-def]
        if "tool_results" in last:
            return Reply()
        if orders:
            return Reply(calls=(call("submit_order", text=orders.pop(0)),))
        # on a tripwire of the ship's own state as well, which the stand-by holds while it waits
        return Reply(calls=(call("stand_by", until="eight bells or the wind over 60 knots"),))

    oh = Harness(world, officer(policy, world=world), Fake([keep_her], loop=True), save=None)
    oh.start()
    words = ["you have the deck", "you may work the ship", "ask the master for a course"]
    ch = Harness(world, captain(policy, world=world), captain_of_the_ship(words), save=None)
    ch.start()
    world.run(run_s)
    return world


def scenario_files() -> list[Path]:
    return sorted(SCENARIOS.glob("*.yaml"))


def census_of_scenario(path: Path, run_s: int = RUN_S, orders: tuple[str, ...] = ()):
    from freesail.core import replay

    return names_of_bytes(replay.checkpoint_bytes(scenario_world(path, run_s, orders)))


def jobs(run_s: int = LIST_RUN_S) -> list[tuple]:
    """The census's checkpoints, each a job a worker can take."""
    out: list[tuple] = [("fixture", p.name) for p in sorted(FIXTURES.glob("*.checkpoint"))]
    out += [("kept", p.name) for p in sorted(FIXTURES.glob("*.json"))]
    for path in scenario_files():
        # ten minutes (an evolution under way) and the long run (what the hours bring)
        out += [("scenario", path.name, seconds) for seconds in sorted({RUN_S, run_s})]
    out += [("world", i) for i in range(len(WORLDS))]
    out += [("wardroom",), ("practice",), ("boat",), ("plugs",), ("boarding",), ("orders",)]
    out += [("lateens",), ("astern",), ("book",), ("spars",), ("sweeps",)]
    out += [("cleared",), ("put back",), ("boat lost",)]
    return out


def job_name(job: tuple) -> str:
    """A census job's name, as the extra stores' register names the world it plays:
    "scenario first-action.yaml 600", "world 0", "plugs", "kept a.json"."""
    return " ".join(str(x) for x in job)


def job_world(job: tuple):
    """The world a census job checkpoints (a kept checkpoint read back; a kept save taken
    up and played on; a scenario, a world or one of the made worlds played)."""
    from freesail.core import replay

    kind = job[0]
    if kind == "fixture":
        return replay.read_checkpoint(FIXTURES / job[1])[1]
    if kind == "kept":
        return kept_save_world(FIXTURES / job[1])
    if kind == "scenario":
        return scenario_world(SCENARIOS / job[1], job[2])
    if kind == "world":
        _what, name, run_s, orders = WORLDS[job[1]]
        return scenario_world(SCENARIOS / name, run_s, orders)
    return MADE[kind][1]()


def run_job(job: tuple) -> tuple[str, set[tuple[str, str]]]:
    from freesail.core import replay

    kind = job[0]
    if kind == "fixture":
        return f"the kept save {job[1]}", names_of_file(FIXTURES / job[1])
    names = names_of_bytes(replay.checkpoint_bytes(job_world(job)))
    if kind == "kept":
        return f"the kept save {job[1]}, played on", names
    if kind == "scenario":
        return f"the scenario {job[1]} at {job[2]} s", names
    if kind == "world":
        return WORLDS[job[1]][0], names
    return MADE[kind][0], names


def census(
    say=print, run_s: int = LIST_RUN_S, workers: int = 1
) -> Iterator[tuple[str, set[tuple[str, str]]]]:
    """(where, names) for every checkpoint of the game's own the census takes, on
    `workers` processes (each checkpoint its own world)."""
    todo = jobs(run_s)
    if workers <= 1:
        for job in todo:
            say(f"  {job}")
            yield run_job(job)
        return
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(workers) as pool:
        for where, names in pool.map(run_job, todo):
            say(f"  {where}")
            yield where, names


def census_of_kept_save(path: Path, run_s: int = 3600):
    from freesail.core import replay

    return names_of_bytes(replay.checkpoint_bytes(kept_save_world(path, run_s)))


def kept_save_world(path: Path, run_s: int = 3600):
    """A kept save taken up as a player takes one up (from its checkpoint), a station left
    in it taken again by a model, played on for an hour and checkpointed again: a station's
    sample open, a model's transcript under way."""
    from freesail.agents import Fake
    from freesail.core import replay

    world, _ = replay.load(path, replay_anyway=True)
    for h in list((getattr(world, "agents", None) or {}).values()):
        # a station left in the save taken again by a model, as a player's door takes it
        if getattr(h.agent, "released", False) and hasattr(h, "reseat"):
            h.reseat(Fake(["Aye."], loop=True), identity="the census", door="mcp", save=None)
    world.run(run_s)
    return world


def practice_world():
    """A forenoon's practice at the great guns, as the owner's scenario sails it
    (`exercising-the-great-guns`): quarters beaten, a battery exercised with the guns cast
    loose, a cask heaved overboard and engaged."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(SCENARIOS / "exercising-the-great-guns.yaml")
    world = make_scenario_world(sf)
    begin(world, sf)
    for order, then in (
        ("beat to quarters", 5),
        ("exercise the starboard battery", 0),
        ("cast loose the guns", 20 * 60),
        ("cease exercising", 60),
        ("heave a cask overboard from the starboard quarter", 120),
        ("engage the cask to starboard", 600),
    ):
        world.submit(order)
        world.run(then)
    return world


def boat_world():
    """A boat away as a hull of the one world (package 82), as the game sends her: the
    frigate of the naval cruise at anchor, `go to the launch` (her coxswain and oarsmen in
    her, the player with them), `give way` under oars, `step the mast`, `set the lug`, and
    sailed so a quarter of an hour."""
    from freesail.ui.server import prepare_game, server_parser

    args = server_parser().parse_args(["--scenario", str(SCENARIOS / "naval-cruise.yaml")])
    world = prepare_game(args, say=lambda _line: None)
    world.run(60)
    for order, then in (
        ("go to the launch", 30),
        ("give way", 600),
        ("step the mast", 300),
        ("set the lug", 900),
    ):
        world.submit(order)
        world.run(then)
    return world


def plugs_world():
    """A frigate holed below her wale as a round shot holes her (`combat.hits`: the hole in
    her damage keeper's list), and `plug the shot holes` given: the carpenter opens his
    store of plugs (`ShotPlugs`, kept in the ship's `extra`) and plugs it; twenty-five
    minutes in all (carried fault 123: the store was in no checkpoint of the census, and a
    checkpoint of a ship that had plugged a hole could not be read)."""
    from freesail.api.session import make_world
    from freesail.combat.hits import damage_of, shot_diameter_m
    from freesail.core.world import Scenario

    world = make_world(7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), Scenario())
    world.run(5)
    damage_of(world.ship).holes.append(
        {
            "tick": world.clock.tick,
            "side": "starboard",
            "x_m": 1.0,
            "z_m": -0.3,
            "diameter_m": round(shot_diameter_m(12.0), 3),
            "pounder": 12.0,
        }
    )
    world.submit("plug the shot holes")
    world.run(1500)
    return world


def boarding_world(rounds: int = 1):
    """The frigate at quarters, a French frigate crewed ten metres off her starboard beam,
    her company at quarters too (as `tests/test_fight.py` lays her alongside): grappled,
    the small arms served out, and the boarders away on to her deck, `rounds` minutes of the
    fight fought (one: the fight on, its `Fight` in both ships' `extra`; carried fault 142:
    a checkpoint after a boarding could not be read back)."""
    import math
    from datetime import datetime

    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    from freesail.world import crews
    from freesail.world.geo import destination
    from freesail.world.ships import vessel_from_spec

    world = make_world(
        7,
        str(ROOT / "data" / "ships" / "frigate-36.yaml"),
        Scenario(
            start_time=datetime(1805, 6, 12, 10, 0),
            wind_from_deg=270.0,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": 49.8, "lon_deg": -5.3},
            region="channel-west",
            ports=["falmouth", "plymouth", "brest"],
            nation="britain",
            ship_heading_deg=180.0,
            ship_speed_kn=0.0,
        ),
    )
    world.submit("beat to quarters")
    world.run(5)
    heading = math.degrees(float(world.ship.heading))
    world.vessels.serial += 1
    vessel = vessel_from_spec(
        world,
        {
            "description": "frigate",
            "name": "Medusa",
            "nation": "france",
            "position": destination(world.position, heading + 90.0, 10.0),
            "goal": "bound for 48 30 N 5 18 W",
            "intent": "bound for 48 30 N 5 18 W",
        },
        world.vessels.serial,
    )
    vessel.plan = [("lie_to", math.inf)]
    vessel.sail_state = "lying to"
    world.vessels.add(vessel)
    enemy = crews.promote(world, vessel)
    enemy.captain.state = "engaging"
    enemy.ship.dyn.heading = float(world.ship.heading)
    enemy.captain.aside = True
    enemy.submit("beat to quarters")
    world.submit("hold your fire")
    world.run(65)
    for order, then in (
        ("engage her to starboard", 0),
        ("grapple her", 0),
        ("serve out the small arms", 400),
        ("boarders away", 60 * rounds),
    ):
        world.submit(order)
        world.run(then)
    return world


def orders_world():
    """The frigate under her topsails in a working breeze, given the everyday orders whose
    stores no other world of the census holds (carried fault 142's guard,
    `freesail/core/extra_stores.py`): the well sounded, cleared for action, the watch
    called, hove to and filled away, kept full and by, and the colours struck; three
    quarters of an hour."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    world = make_world(
        7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), Scenario(wind_speed_kn=14.0)
    )
    for order, then in (
        ("set the topsails", 120),
        ("sound the well", 120),
        ("clear for action", 600),
        ("call the watch", 60),
        ("heave to", 600),
        ("fill away", 600),
        ("keep her full and by", 300),
        ("strike the colours", 60),
    ):
        world.submit(order)
        world.run(then)
    return world


def cleared_world(back_s: int = 0):
    """The frigate cleared for action with little way on her, so that the clearing hoists her boat
    out to tow astern (`cleared_boat`); and with `back_s`, that long into `secure from action`, the
    boat in and the bulkheads still down (`cleared_parts`, carried fault 680)."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    world = make_world(
        7,
        str(ROOT / "data" / "ships" / "frigate-36.yaml"),
        Scenario(wind_speed_kn=6.0, ship_speed_kn=1.0),
    )
    world.submit("clear for action")
    world.run(1000)
    if back_s:
        world.submit("secure from action")
        world.run(back_s)
    return world


def boat_lost_world():
    """The frigate's launch cut adrift, and her other five on the booms (carried fault 682)."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    world = make_world(
        7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), Scenario(wind_speed_kn=6.0)
    )
    world.run(10)
    world.submit("cut the boat adrift")
    world.run(60)
    return world


def book_world():
    """The frigate's captain at his book: a sheet drafted, shown and posted (the play reader of
    23 December: the World keeps its books from the first asking on, and no game of the census
    had asked, so that every later save of such a game was refused as a checkpoint); a quarter of
    an hour."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    world = make_world(
        7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), Scenario(wind_speed_kn=12.0)
    )
    for order in BOOK_ORDERS:
        world.submit(order)
        world.run(60)
    world.run(600)
    return world


BOOK_ORDERS = (
    'draft a book "night orders": standing order "well": every glass then sound the well',
    'draft a book "the passage": We made the Lizard at noon.',
    "the books",
    'show the book "night orders"',
    'post the book "night orders"',
)


def spars_world():
    """The frigate sending down her topgallant yards, the hands at it when the checkpoint is
    taken (the play reader of 23 December): the work holds the spars of the class it takes, which
    no other work of the census does; five minutes."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    world = make_world(
        7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), Scenario(wind_speed_kn=12.0)
    )
    world.submit("send down the topgallant yards")
    world.run(300)
    return world


def lateens_world():
    """The tartane under plain sail in a working breeze, trimmed and then kept full and by, her
    whole lateens' sheets hauled in for the helm by the watch (package 90, X-9): the memo of it
    is no other world's of the census (carried fault 142's guard); fifty minutes."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    world = make_world(
        7,
        str(ROOT / "data" / "ships" / "tartane.yaml"),
        Scenario(wind_speed_kn=12.0, ship_heading_deg=292.5, ship_speed_kn=5.0),
    )
    for order, then in (
        ("call all hands", 1),
        ("set plain sail", 1800),
        ("trim sails", 300),
        ("full and by", 900),
    ):
        world.submit(order)
        world.run(then)
    return world


def astern_world():
    """The tartane taken aback as her plain sail goes up on a course six points off, in a gusty
    working breeze, and told she lies going astern (package 90, X-9; carried fault 188): the memo
    of how long, and that she is told, is no other world's of the census; twelve minutes and a
    half."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    world = make_world(
        2,
        str(ROOT / "data" / "ships" / "tartane.yaml"),
        Scenario(
            wind_speed_kn=12.0,
            gustiness=0.3,
            variability=0.3,
            ship_heading_deg=292.5,
            ship_speed_kn=5.0,
        ),
    )
    for order in ("call all hands", "set plain sail"):
        world.submit(order)
    world.run(750)
    return world


def sweeps_world():
    """The brig in a flat calm with her own sweeps got out and pulled (package 90, A7): the
    sweeps are kept in her `extra` with the men at them, the boats' oars (`Oars`) under a key of
    the ship's own; ten minutes. Then the men lie on them till she has lost her way, and she is
    given a course too near the last of the wind, which is kept for her sweeps."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    world = make_world(7, str(ROOT / "data" / "ships" / "brig.yaml"), Scenario(wind_speed_kn=0.0))
    world.submit("sweep her")
    world.run(600)
    world.submit("lie on your sweeps")
    world.run(1200)
    world.submit("steer 270")
    world.run(60)
    return world


def census_of_orders():
    from freesail.core import replay

    return names_of_bytes(replay.checkpoint_bytes(orders_world()))


def census_of_boarding():
    from freesail.core import replay

    return names_of_bytes(replay.checkpoint_bytes(boarding_world()))


def census_of_plugs():
    from freesail.core import replay

    return names_of_bytes(replay.checkpoint_bytes(plugs_world()))


def census_of_boat():
    from freesail.core import replay

    return names_of_bytes(replay.checkpoint_bytes(boat_world()))


def census_of_practice():
    from freesail.core import replay

    return names_of_bytes(replay.checkpoint_bytes(practice_world()))


def census_of_wardroom():
    from freesail.core import replay

    return names_of_bytes(replay.checkpoint_bytes(wardroom_world()))


# The made worlds of the census by their job's kind: (what it is, the world)
MADE = {
    "wardroom": ("the wardroom", wardroom_world),
    "practice": ("a practice at the great guns", practice_world),
    "boat": ("a boat away", boat_world),
    "plugs": ("a shot hole plugged", plugs_world),
    "boarding": ("a boarding", boarding_world),
    "orders": ("the everyday orders", orders_world),
    "book": ("a book drafted", book_world),
    "spars": ("the topgallant yards coming down", spars_world),
    "lateens": ("a lateen ship kept full and by", lateens_world),
    "astern": ("a lateen ship taken aback on her course", astern_world),
    "sweeps": ("a ship under her own sweeps", sweeps_world),
    "cleared": ("cleared for action, her boat hoisted out for it", cleared_world),
    "put back": ("securing from action, some of it done", lambda: cleared_world(950)),
    "boat lost": ("a boat of hers cut adrift", boat_lost_world),
}


def kin(names: set[tuple[str, str]]) -> set[tuple[str, str]]:
    """The classes of the game's kin to the census's: for each class the census met, every
    class of the game that shares a class of the game with it (its subclasses, and its
    base's other subclasses: every evolution's script beside the scripts met, `CrewedWorld`
    beside `World`), and every record (a dataclass or an enum) of a module the census met a
    class of, by its exact name. JUDGEMENT: play reaches a script, a world or a record of a
    family by roads no census of scenarios walks whole (a boom shifted, a ship crewed close
    by, the captain's grant to his officer), and a class of the family, or a record of the
    same module, is the same kind of state; a function, a name of another library, and a
    class of a module no checkpoint holds are admitted only as met."""
    import importlib
    import pkgutil

    import freesail

    for m in pkgutil.walk_packages(freesail.__path__, "freesail."):
        if not m.name.endswith("__main__"):
            importlib.import_module(m.name)

    def below(c: type):  # type: ignore[no-untyped-def]
        for s in c.__subclasses__():
            yield s
            yield from below(s)

    import dataclasses
    import enum
    import inspect

    out: set[tuple[str, str]] = set()
    for module in {m for m, _ in names if m.startswith("freesail.")}:
        # the module's other records: its dataclasses and its enums, data made from their
        # fields alone (the captain's grant beside the stand-by, a fishing ground's lot)
        mod = importlib.import_module(module)
        for _, c in inspect.getmembers(mod, inspect.isclass):
            if c.__module__ == module and (dataclasses.is_dataclass(c) or issubclass(c, enum.Enum)):
                out.add((module, c.__qualname__))
    for module, name in names:
        if not module.startswith("freesail."):
            continue
        obj: object = importlib.import_module(module)
        for part in name.split("."):
            obj = getattr(obj, part, None)
        if not isinstance(obj, type):
            continue
        for family in obj.__mro__:
            if not family.__module__.startswith("freesail."):
                continue
            for s in below(family):
                if s.__module__.startswith("freesail.") and "<locals>" not in s.__qualname__:
                    out.add((s.__module__, s.__qualname__))
    return out


# What a world holds that no game of the census has shown: the class, and where it is held.
HELD: dict[str, str] = {
    "freesail.agents.tripwires.Tripwire": "a harness's stand-by watch, while it stands by for one",
    "freesail.world.books.Books": "World.books, once a book is drafted",
    "freesail.world.books.Book": "each book of World.books",
    "freesail.orders.crew.WatchCall": "the ship's watch calls, while the hands are coming up",
    "freesail.evolutions.scripts._Rig": "the script sending the upper masts down or up",
    "freesail.evolutions.scripts.StuddingSailsIn": (
        "a tack's or a wear's script, while the studding sails are taken in first"
    ),
    "freesail.evolutions.scripts.LateenChange": "a manoeuvre's script, while the lateens shift",
    "freesail.evolutions.scripts.SetteeChange": "a manoeuvre's script, while the settee is changed",
    "freesail.evolutions.sweep_scripts.OutSweepsScript": "a ship's sweeps, while they are got out",
    "freesail.evolutions.sweep_scripts.InSweepsScript": "a ship's sweeps, while they are laid in",
}

# The game's classes that are in no checkpoint, by name, under the reason. A class goes here
# when somebody has read where it is made and kept, and not to make the test pass: one left
# off that a world does hold makes that world's checkpoint unreadable, its game loaded by a
# replay from the start, and no trial copy of it can be made.
LEFT_OFF: dict[str, tuple[str, ...]] = {
    "a station's model: `Harness.model` is left out of the pickle, and the driver gives it again": (
        "freesail.agents.api.ApiModel",
        "freesail.agents.api.OpenRouterModel",
        "freesail.agents.api.Usage",
        "freesail.agents.fake.Fake",
        "freesail.agents.fake.Transcript",
        "freesail.agents.harness.Playback",
        "freesail.agents.local.LocalModel",
        "freesail.agents.model.Model",
        "freesail.agents.remote.RemoteModel",
        "freesail.agents.repl.Repl",
    ),
    "a door's or a server's own, about the world and in none": (
        "freesail.agents.claude_cli.Watch",
        "freesail.agents.consent.Conversation",
        "freesail.agents.consent.Record",
        "freesail.agents.holds.Cuts",
        "freesail.agents.holds.Hold",
        "freesail.agents.mcp_server.Bridge",
        "freesail.agents.mcp_server._Server",
        "freesail.agents.remote.Desk",
        "freesail.agents.remote.GameClient",
        "freesail.agents.remote.Seat",
        "freesail.agents.remote._Word",
        "freesail.ui.console.Console",
        "freesail.ui.console.Console.run_interactive.<locals>.OrdersCompleter",
        "freesail.ui.console.FaultKeeper",
        "freesail.ui.console.Pace",
        "freesail.ui.guard.Guard",
        "freesail.ui.guard.PageGuard",
        "freesail.ui.guard.Unframed",
        "freesail.ui.harbour.Door",
        "freesail.ui.harbour.Harbour",
        "freesail.ui.harbour._Job",
        "freesail.ui.harbour._Job.__init__.<locals>.Accounting",
        "freesail.ui.harbour._Job.__init__.<locals>.Basic",
        "freesail.ui.harbour._Job.__init__.<locals>.Extended",
        "freesail.ui.painter.Chromium",
        "freesail.ui.painter.Painter",
        "freesail.ui.places.Places",
        "freesail.ui.server.Driver",
    ),
    "a picture on its way to a station: the save keeps a note of it and not the thing": (
        "freesail.agents.pictures.Painter",
        "freesail.agents.pictures.Picture",
        "freesail.agents.pictures.Seat",
        "freesail.agents.pictures.SeatPainter",
    ),
    "a name asked of a picture, marked in the call's own copy of what was asked and let go with "
    "the call: the transcript has the words as asked, and the refusal is in plain words": (
        "freesail.agents.pictures.NotInSight",
    ),
    "the library's and the tools' tables, built from the code": (
        "freesail.agents.tools.Page",
        "freesail.agents.tools.Section",
        "freesail.agents.tools.Tool",
        "freesail.agents.tools.Topic",
    ),
    "the readings' registry, built from the code, and the view of a tick, left out of the pickle": (
        "freesail.api.readings.Angle",
        "freesail.api.readings.DangerLine",
        "freesail.api.readings.Depth",
        "freesail.api.readings.EventSpec",
        "freesail.api.readings.Reading",
        "freesail.api.readings.ReadingsView",
        "freesail.api.readings.Registry",
    ),
    "the page's figures, reckoned for the page and kept beside the World, never in it": (
        "freesail.api.viewer_coast.Ground",
        "freesail.api.viewer_guns.GunFigure",
        "freesail.api.viewer_guns.Placing",
        "freesail.api.viewer_guns.Port",
        "freesail.api.viewer_marks.Model",
        "freesail.api.viewer_marks.Sight",
        "freesail.api.viewer_marks._Drawn",
        "freesail.api.viewer_sea.Lent",
        "freesail.api.viewer_sea.SeaCarry",
        "freesail.api.viewer_ships._Copies",
        "freesail.world.stands.Stand",
    ),
    "what stopped a game's clock, on its World: a stopped game has no checkpoint": (
        "freesail.core.fault.Fault",
    ),
    "a replay's own, made for one replay and let go with it, and on no World at any time": (
        "freesail.core.note_books.OldNotes",
    ),
    "an error that carries more than its words: raised and caught, and kept by no world": (
        "freesail.agents.remote.DeskError",
        "freesail.agents.remote.GameError",
        "freesail.core.replay.CheckpointRefused",
        "freesail.core.replay.ReplayRefused",
        "freesail.core.replay.ReplayStopped",
        "freesail.orders.free.Several",
        "freesail.ui.harbour.HarbourError",
        "freesail.world.orders._JudgedOnly",
    ),
    "the save's and the replay's own machinery, taken off the World before the pickling": (
        "freesail.core.acts._Frame",
        "freesail.core.gained.Gained",
        "freesail.core.replay.Placing",
        "freesail.core.replay._CopyPickler",
        "freesail.core.replay._Pickler",
        "freesail.core.replay._Unpickler",
    ),
    "tables read from the data files, kept by their module": (
        "freesail.crew.victuals.Ration",
        "freesail.orders.vocabulary.VerbSpec",
        "freesail.orders.vocabulary.Vocabulary",
        "freesail.ship.form._Rule",
        "freesail.world.flags.ColoursFile",
        "freesail.world.flags.Day",
        "freesail.world.flags.Fashion",
        "freesail.world.flags.Flag",
        "freesail.world.flags.Occasion",
        "freesail.world.flags.SignalFlag",
        "freesail.world.flags.SignalFlagsFile",
        "freesail.world.orders.Form",
        "freesail.world.orders.Voice",
        "freesail.world.scenarios.ScenarioFile",
        "freesail.world.scenarios._Block",
    ),
    "the chart: `World.chart` and `Lookout.chart` are left out and loaded again by region": (
        "freesail.world.chart.Chart",
        "freesail.world.chart.HeightLayer",
        "freesail.world.sight.Ground",
        "freesail.world.chart.LandHeights",
        "freesail.world.chart.Level",
    ),
    "made, asked and let go inside one call": (
        "freesail.agents.harness._KeptLeaving",
        "freesail.combat.action._LazyStream",
        "freesail.combat.far.FarShip",
        "freesail.combat.far.Round",
        "freesail.combat.places.Place",
        "freesail.combat.shot.Ballistics",
        "freesail.core.moon.Moon",
        "freesail.evolutions.expr.Env",
        "freesail.evolutions.expr._Function",
        "freesail.evolutions.expr._Parser",
        "freesail.orders.grammar.Order",
        "freesail.orders.ground_tackle._Reading",
        "freesail.orders.gunnery._ShipAlone",
        "freesail.orders.navigation.Judgement",
        "freesail.physics.sails._FlowField",
        "freesail.ship.form._Built",
        "freesail.standing.grammar.BookCommand",
        "freesail.standing.grammar._Match",
        "freesail.world.captains.Planner",
        "freesail.world.crews._FarBody",
        "freesail.world.orders.HerCaptain",
        "freesail.world.orders.Judged",
        "freesail.world.orders.WorldOrder",
        "freesail.world.ordnance.Ask",
        "freesail.world.ordnance.Part",
        "freesail.world.regimes.BerthFigures",
        "freesail.world.relations._PlayersShip",
    ),
    "the captain's words as they are read: what stands is kept with the station as plain values "
    "(`AgentState.leaves`), and what is remembered of a reading is the module's": (
        "freesail.world.leave.Change",
        "freesail.world.leave.Heard",
        "freesail.world.leave.Leave",
        "freesail.world.leave._Clause",
        "freesail.world.leave._Remembered",
    ),
    "a family's base, of which nothing in a game is itself one": (
        "freesail.evolutions.scripts.Script",
        "freesail.world.captains.Judgement",
    ),
}


# Left off by its kind, with no row each. An error that a world does come to hold is refused at
# the load by its name, as any other class is, until it is in `HELD`. One that carries more than
# its words, by a field or a method of its own, is asked for by name. No place is ruled whole:
# `agents.tripwires` would have been, in one line, and its one class is held.
RAISED = "an error: raised and caught, never kept"


def game_classes() -> set[tuple[str, str]]:
    """Every class the game's code defines, (module, qualified name), read from the source of
    every file under `freesail/`: a class inside a class too, and one under an `if` or a
    `try`; one made inside a function has `<locals>` in its name, as the language names it. No
    pickle can name such a one, and a world that held it would have no checkpoint and no trial
    copy, with nothing said: it is ruled on like any other. One made by a call
    (`type(...)`, `namedtuple(...)`) is not read here: at a module's top the import test of
    truth 7-999 finds it, and inside a function nothing does. Write a class as a class."""
    out: set[tuple[str, str]] = set()

    def read(body: list[Any], module: str, within: str) -> None:
        for node in body:
            if isinstance(node, ast.ClassDef):
                out.add((module, within + node.name))
                read(node.body, module, f"{within}{node.name}.")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                read(node.body, module, f"{within}{node.name}.<locals>.")
            else:
                for part in ("body", "orelse", "finalbody", "handlers", "cases"):
                    read(getattr(node, part, None) or [], module, within)

    for path in sorted((ROOT / "freesail").rglob("*.py")):
        parts = path.relative_to(ROOT).with_suffix("").parts
        module = ".".join(parts[:-1] if parts[-1] == "__init__" else parts)
        read(ast.parse(path.read_text(encoding="utf-8")).body, module, "")
    return out


def named(dotted: str) -> tuple[str, str]:
    """`freesail.world.books.Book` as the list has it: the module, and the name in it (one
    made inside a function as `freesail.a.b.f.<locals>.C`)."""
    parts = dotted.split(".")
    for n in range(len(parts) - 1, 0, -1):
        path = ROOT.joinpath(*parts[:n])
        if path.with_suffix(".py").exists() or (path / "__init__.py").exists():
            return ".".join(parts[:n]), ".".join(parts[n:])
    return ".".join(parts[:-1]), parts[-1]


def _plain(error: type) -> bool:
    """Whether an error has nothing of its own beside its words, nor any it is a kind of."""
    said = {"__module__", "__qualname__", "__doc__", "__dict__", "__weakref__"}
    ours = [c for c in error.__mro__ if c.__module__.split(".")[0] == "freesail"]
    return not any(set(vars(c)) - said for c in ours)


def by_kind(classes: set[tuple[str, str]]) -> dict[tuple[str, str], str]:
    """Those of `classes` left off by their kind (an error), each with the reason."""
    import importlib

    out: dict[tuple[str, str], str] = {}
    for module, name in classes:
        if "<locals>" not in name and not module.endswith("__main__"):
            thing: Any = importlib.import_module(module)
            for part in name.split("."):
                thing = getattr(thing, part, None)
            if isinstance(thing, type) and issubclass(thing, BaseException) and _plain(thing):
                out[(module, name)] = RAISED
    return out


def unruled(listed: set[tuple[str, str]]) -> list[str]:
    """The game's classes nobody has ruled on, each as `HELD` and `LEFT_OFF` name them."""
    rest = game_classes() - listed - left_off()
    return sorted(f"{module}.{name}" for module, name in rest - set(by_kind(rest)))


def unruled_words(name: str) -> str:
    """What a builder is told of one."""
    return (
        f"{name} is ruled on by nobody. If a world can hold one, add it to HELD in "
        "tools/checkpoint_names.py and run: python tools/checkpoint_names.py --rulings --write. "
        "If none ever does, add it to LEFT_OFF there, under its reason."
    )


def held() -> set[tuple[str, str]]:
    return {named(x) for x in HELD}


def left_off() -> set[tuple[str, str]]:
    return {named(x) for names in LEFT_OFF.values() for x in names}


def write_list(names: set[tuple[str, str]]) -> str:
    lines = [
        '"""The names a checkpoint may hold, exactly (package 115, part B): written by',
        "`tools/checkpoint_names.py --write` from the census of the game's own checkpoints,",
        "and checked against it by `tests/test_known_truths.py` (truth 7-606). A name is added",
        "here on purpose, by the tool, and is seen in the diff; nothing is admitted by its module.",
        '"""',
        "",
        "ADMITTED: frozenset[tuple[str, str]] = frozenset(",
        "    {",
    ]
    lines += [f'        ("{m}", "{n}"),' for m, n in sorted(names)]
    lines += ["    }", ")", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--write", action="store_true", help="write the list from the census")
    ap.add_argument(
        "--rulings",
        action="store_true",
        help="no census: the list as it stands and `HELD`, and every class nobody has ruled on",
    )
    ap.add_argument("--jobs", type=int, default=1, help="the census on this many processes")
    args = ap.parse_args(argv)
    from freesail.core.checkpoint_names import ADMITTED
    from freesail.core.replay import BOUND_METHODS

    found: set[tuple[str, str]] = held() | (set(ADMITTED) if args.rulings else set())
    for where, names in () if args.rulings else census(workers=args.jobs):
        lacking = names - ADMITTED - {("builtins", "getattr")}
        if lacking:
            print(f"{where}: not in the list: {sorted(lacking)}")
        found |= names
    found.discard(("builtins", "getattr"))  # admitted by BOUND_METHODS alone, never by name
    while not kin(found) <= found:  # the kin of the kin, until nothing more comes
        found |= kin(found)
    print(f"{len(found)} names in the census; {len(ADMITTED)} in the list.")
    # every class of the game is on the list or left off by name, and none is both
    wanting = unruled(found)
    for name in wanting:
        print(unruled_words(name))
    both = found & left_off()
    if both:
        print(f"left off, and in a checkpoint or its kin: {sorted(both)}")
    if wanting or both:
        return 1
    print(f"bound methods admitted: {sorted(BOUND_METHODS)}")
    unused = ADMITTED - found
    if unused:
        print(f"in the list and in no checkpoint of the census: {sorted(unused)}")
    if args.write:
        LIST_FILE.write_text(write_list(found), encoding="utf-8")
        print(f"written: {LIST_FILE.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
