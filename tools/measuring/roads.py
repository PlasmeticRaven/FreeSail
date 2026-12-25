"""What the scripts beside this one share: a ship by the wind under plain sail, the wind come on, a
copy of a world to try an order on, how she lies, and the orders a refusal names. It writes nothing.

The ships are those of the folder a script is run in, and the game must be that folder's too:
`its_own_game` refuses any other."""

from __future__ import annotations

import argparse
import re
from collections import Counter
from collections.abc import Collection, Iterator
from datetime import datetime
from pathlib import Path
from typing import Any

import freesail
from freesail import units
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario

# an order in a line's quotes, and not the letters after an apostrophe ("its large one's place")
QUOTED = r"(?<![A-Za-z])'([A-Za-z][^']*)'"
# what the game says an order does, where it names one that serves
NAMES_IT = "runs|shifts|takes|sets|reefs|lets|brings|braces|trims|gives|serves"


def its_own_game() -> None:
    """The install points at one checkout. Run from another without PYTHONPATH, a script would
    sail that one's ships in the installed one's game, and say nothing of it."""
    game = Path(freesail.__file__).resolve().parents[1]
    if game != Path.cwd().resolve():
        raise SystemExit(
            f"the game Python finds is {game}'s and not this folder's: run from a checkout's root "
            "with PYTHONPATH set to it"
        )


def parser(doc: str) -> argparse.ArgumentParser:
    """The arguments of a gale's road: the ship, her seed and gusts, and the wind that comes on."""
    p = argparse.ArgumentParser(
        description=doc, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("ship", help="a file of data/ships by its name, or a path to one")
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--gusts", type=float, default=0.0, help="0 a steady wind; 0.3 a scenario's own")
    p.add_argument("--knots", type=float, default=35.0, help="the wind that comes on")
    p.add_argument(
        "--settle", type=int, default=2400, help="seconds by the wind in 15 knots before it"
    )
    return p


def by_the_wind(ship: str, seed: int, gusts: float, settle: int) -> Any:
    """Her plain sail by the wind on the starboard tack in 15 knots, trimmed over the last ten
    minutes of `settle`."""
    its_own_game()
    path = ship if ship.endswith(".yaml") else f"data/ships/{ship}.yaml"
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=gusts,
        variability=gusts,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
        start_time=datetime(1805, 6, 1, 10, 0),
    )
    world = make_world(seed, path, scenario)
    for order in ("call all hands", "set plain sail", "brace sharp up on the starboard tack"):
        world.submit(order)
    world.run(max(0, settle - 600))
    for second in range(min(600, settle)):
        if second % 120 == 0:
            world.submit("trim sails")
        world.tick()
    return world


def blow(world: Any, knots: float, seconds: int = 60) -> None:
    """The wind comes on to so many knots, from where it was, and she sails so long in it."""
    world.wind.follow(world.wind.base_direction, units.knots_to_ms(knots))
    world.scenario.wind_speed_kn = knots
    world.run(seconds)


def copy(world: Any) -> Any:
    """A copy to try an order on; the world is left as it was."""
    return replay.trial_copy(world, raising=True)


def off_and_way(world: Any) -> tuple[float, float]:
    """How far her head lies off the wind, degrees, and her way, knots, astern less than 0."""
    d = world.ship.dyn
    off = units.wrap_pi(d.heading - world.wind.direction_from)
    return abs(units.rad_to_deg(off)), units.ms_to_knots(d.u)


def wind_kn(world: Any) -> float:
    return units.ms_to_knots(world.wind.speed)


def called(world: Any, sail_id: str) -> str:
    from freesail.evolutions.runner import part_name

    return part_name(world.ship, sail_id)


def set_sails(world: Any) -> list[str]:
    return [sid for sid, sail in world.ship.sails.items() if sail.is_set]


def lies(world: Any) -> str:
    """ "165 off, +7.1 kn, under the foresail"."""
    off, way = off_and_way(world)
    under = " and ".join(called(world, sid) for sid in set_sails(world)) or "bare poles"
    return f"{off:.0f} off, {way:+.1f} kn, under {under}"


def hands_on(world: Any, sail_id: str | None = None) -> bool:
    """Whether work is in hand or waiting on this sail, or on any."""
    ids = world.ship.sails if sail_id is None else (sail_id,)
    return any(i.subject_id in ids for i in world.ship.extra["evolutions"].instances)


def refused(result: Any) -> str:
    """Why an order was refused, in the game's words; "" where it was taken."""
    return reason(result.text) if "reject" in result.kind else ""


def reason(said: str) -> str:
    """A refusal's line without the order it repeats: "Order not carried out ('heave to'): "."""
    return said.partition("): ")[2] or said


def must(world: Any, order: str) -> None:
    """An order the road is built on. One refused would leave her as she was, and the road would
    measure something else and say nothing of it."""
    why = refused(world.submit(order))
    if why:
        raise SystemExit(f"the road is not built: '{order}' is refused: {why}")


# How she stands when a sail is taken in: under all her plain sail, and with some of it in already.
# The xebecs': their three lateens, the fore and the mizen, the fore alone, the mizen alone
STATES = (
    "",
    "take in the mainsail",
    "take in the mainsail; take in the mizen",
    "take in the mainsail; take in the foresail",
)


def with_work_in_hand(args: argparse.Namespace) -> Iterator[tuple[str, str, int, Any]]:
    """Each state, each sail set in it and each of `args.waits`: how she stood in words, the order
    that takes the sail in, how long ago it was given, and the world at that second, the hands
    still at it. Every state is sailed again brought head to wind and stopped there, unless
    `args.head_to_wind` is false."""
    plain = by_the_wind(args.ship, args.seed, args.gusts, args.settle)
    blow(plain, args.knots, 120)
    for state in args.state or STATES:
        world = copy(plain)
        for order in filter(None, (o.strip() for o in state.split(";"))):
            must(world, order)
            world.run(400)
        stood = [("", world)]
        if args.head_to_wind:
            irons = copy(world)
            d = irons.ship.dyn
            d.heading = irons.wind.direction_from + 0.05
            d.u = d.v = d.r = 0.0
            irons.run(30)
            stood.append(("brought head to wind, ", irons))
        for how, at in stood:
            for sid in set_sails(at):
                for wait in args.waits:
                    tried = copy(at)
                    order = f"take in the {called(at, sid)}"
                    must(tried, order)
                    tried.run(wait)
                    if not hands_on(tried, sid):
                        print(f"(not sailed: {wait} s after '{order}' the sail is in)")
                        continue
                    yield f"{how}{state or 'all plain sail'}", order, wait, tried


def add_work_in_hand(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--state",
        action="append",
        help="orders that bring her to a state first, parted by ';'; repeat it for more "
        "(the xebecs' four if none; '' is all her plain sail)",
    )
    p.add_argument("--waits", type=int, nargs="+", default=[3, 20, 60], help="seconds in")
    p.add_argument("--no-head-to-wind", dest="head_to_wind", action="store_false")


def _lower(order: str) -> str:
    return order[0].lower() + order[1:]


def orders_named(why: str) -> list[tuple[tuple[str, ...], bool]]:
    """The roads a refusal names, each the orders in turn and whether the last waits for the work
    in hand ("'scud' runs her before the wind once the mizzen lateen is in"):
    "'take in the mizen' lets her pay off, then 'scud'" is one road of two orders.

    A road is known by the verb after it, and the game's words will grow verbs that are not here:
    what is quoted and not tried is `not_tried`'s, and a script that follows roads prints it."""
    out = []
    chain = re.search(r"((?:'[^']+'(?:, | and )?)+) lets? her pay off, then '([^']+)'", why)
    if chain is None:
        chain = re.search(
            r"((?:'[^']+'(?:, | and then | and )?)+) (?:may fill|fills?|serves?) her", why
        )
    if chain is not None:
        orders = re.findall(QUOTED, chain[1]) + list(chain.groups()[1:])
        out.append((tuple(map(_lower, orders)), False))
        why = why.replace(chain[0], "")
    for m in re.finditer(QUOTED + rf" (?:{NAMES_IT})([^;.]*)", why):
        out.append(((_lower(m[1]),), " once " in m[2]))
    return out


def orders_read(why: str) -> set[str]:
    return {order for orders, _ in orders_named(why) for order in orders}


def not_tried(why: str, tried: Collection[str] = ()) -> list[tuple[str, str]]:
    """What a refusal quotes that is not among the orders tried, each with the clause it is in."""
    return [
        (_lower(order), clause.strip())
        for clause in re.split(r"[;:.] ", why)
        for order in re.findall(QUOTED, clause)
        if _lower(order) not in tried
    ]


def print_not_tried(left: list[tuple[str, str]]) -> None:
    """Each order once, with how often it was quoted and the first clause that quoted it."""
    first = dict(reversed(left))
    for order, times in Counter(order for order, _ in left).items():
        print(f"quoted and not tried: '{order}' (x{times}), as in: {first[order]}")
