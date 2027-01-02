"""The xebecs played roughly (package 90, step A8): the wind wandering from 12 to 42 knots and
orders given at random, and for each game whether she was ever left without a sail, went astern, or
had two sails bent in one place.

    py -3.11 tools/rough_play.py                     the 72 games of the report, four at a time
    py -3.11 tools/rough_play.py --seeds 0-23        some of them (`0-23,100-123,200-223`)
    py -3.11 tools/rough_play.py --seeds 114 --story one, with every order and what she was about
    py -3.11 tools/rough_play.py --jobs 2            two at a time

A game is its seed's alone and the same at every run: three hours from full and by under plain sail
in 20 knots, in gusts of three tenths. Four games in ten are steered a course 70 to 135 degrees off
the wind, and the rest kept full and by. Every five minutes the wind rises or falls by up to six or
seven knots. Every one to twenty-five minutes an order is given, drawn from `ORDERS`. A seed that
three divides is the merchant xebec's, and any other the King's.

One line a game: the longest she was without a sail, and with sternway, in seconds; the least way
she had, in knots; and the sails she ended under. A game is counted CLEAN where neither was more
than a minute, she never had two sails bent in one place, and no line was said more than twelve
times over in five minutes. `reduce sail` is thrice in the list, to be drawn three times as often.
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from collections import Counter
from multiprocessing import get_context
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

KINGS, TRADER = "xebec", "merchant-xebec"
SEEDS = "0-23,100-123,200-223"
HOURS = 3
A_WHILE_S = 60  # without a sail or with sternway for longer, a game is not clean
SAID_OFTEN = 12  # the same words logged oftener in five minutes are a line gone round and round
ORDERS = (
    "reduce sail",
    "reduce sail",
    "reduce sail",
    "set plain sail",
    "take in the mizen",
    "take in the mainsail",
    "shift the lateens for the small lateens",
    "set the storm canvas",
    "shift the foresail for the small foresail",
)


def _begun(ship: str) -> Any:
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=20.0,
        gustiness=0.3,
        ship_heading_deg=90.0,
        ship_speed_kn=4.0,
    )
    world = make_world(7, str(REPO_ROOT / "data" / "ships" / f"{ship}.yaml"), scenario)
    world.submit("set plain sail")
    world.run(900)
    world.submit("steer full and by")
    world.run(300)
    return world


def _about(world: Any, at: int, knots: float, what: str) -> str:
    """Where she lies and what the hands are at, for the story."""
    from freesail import units

    dyn = world.ship.dyn
    off = abs(units.wrap_pi(dyn.heading - world.wind.direction_from))
    sheets = ", ".join(
        f"{sl.id} {math.degrees(sl.sheet_angle):.0f}"
        for sl in world.ship.sails.values()
        if sl.is_set
    )
    work = ", ".join(
        f"{i.evo.id} {i.subject_id}{' (waits)' if i.waiting else ''}"
        for i in world.ship.extra["evolutions"].instances
    )
    return (
        f"    {at:5d} s  {knots:.0f} kn  {what}: {units.ms_to_knots(dyn.u):+.1f} kn, "
        f"{math.degrees(off):.0f} off the wind; under {sheets or 'no sail'}; {work or 'no work'}"
    )


def play(seed: int) -> dict[str, Any]:
    """The seed's game: its figures and its story."""
    from freesail import units
    from freesail.ship.parts import SailState

    draw = random.Random(seed)
    world = _begun(KINGS if seed % 3 else TRADER)
    ship, runner = world.ship, world.ship.extra["evolutions"]
    story: list[str] = []
    if draw.random() < 0.4:
        course = draw.choice((70, 90, 110, 135))
        world.submit(f"steer {course}")
        story.append(f"    steered {course}")
    knots, due = 20.0, draw.randint(60, 600)
    bare = astern = longest_bare = longest_astern = 0
    least, doubled = 99.0, False
    logged = len(world.log.all())
    often = ("", 0)
    for at in range(HOURS * 3600):
        if at % 300 == 0:
            knots = min(42, max(12, knots + draw.uniform(-6, 7)))
            world.wind.base_speed = units.knots_to_ms(knots)
        if at == due:
            order = draw.choice(ORDERS)
            refused = world.submit(order).kind == "order.rejected"
            story.append(f"    {at:5d} s  {knots:.0f} kn  '{order}'{' (refused)' * refused}")
            due = at + draw.randint(60, 1500)
        world.tick()
        way = units.ms_to_knots(ship.dyn.u)
        bare = 0 if any(sl.is_set for sl in ship.sails.values()) else bare + 1
        astern = astern + 1 if way < 0.0 else 0
        for spell, what in ((bare, "no sail on her"), (astern, "going astern")):
            if spell == A_WHILE_S + 1:
                story.append(_about(world, at, knots, what))
        longest_bare, longest_astern = max(longest_bare, bare), max(longest_astern, astern)
        least = min(least, way)
        bent = [
            mast
            for mast in ("fore", "main", "mizzen")
            if all(
                ship.sails[f"{mast}.{kind}"].state is not SailState.UNBENT
                for kind in ("lateen", "small_lateen")
            )
        ]
        shifted = [i.subject_id for i in runner.instances if i.evo.id == "shift_sail"]
        if (bent or len(shifted) != len(set(shifted))) and not doubled:
            doubled = True
            story.append(_about(world, at, knots, "TWO SAILS IN ONE PLACE, or one shifted twice"))
    said = Counter((e.text, e.tick // 300) for e in world.log.all()[logged:])
    (words, _when), times = said.most_common(1)[0]
    if times > SAID_OFTEN:
        often = (words, times)
        story.append(f"    SAID {times} TIMES in five minutes: {words}")
    return {
        "seed": seed,
        "ship": KINGS if seed % 3 else TRADER,
        "bare": longest_bare,
        "astern": longest_astern,
        "least": least,
        "doubled": doubled,
        "often": often[1],
        "ends": [sl.id for sl in ship.sails.values() if sl.is_set],
        "story": story,
    }


def _seeds(words: str) -> list[int]:
    out: list[int] = []
    for part in words.split(","):
        first, _, last = part.partition("-")
        out += range(int(first), int(last or first) + 1)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--seeds", default=SEEDS, help=f"the games ({SEEDS})")
    parser.add_argument("--jobs", type=int, default=4, help="games at a time (4)")
    parser.add_argument("--story", action="store_true", help="every order, and what she was about")
    args = parser.parse_args(argv)
    seeds = _seeds(args.seeds)
    clean = 0
    with get_context("spawn").Pool(min(args.jobs, len(seeds))) as pool:
        for game in pool.imap(play, seeds):
            ok = not game["doubled"] and not game["often"]
            ok = ok and max(game["bare"], game["astern"]) <= A_WHILE_S
            clean += ok
            print(
                f"{game['seed']:4d}  {game['ship']:14s}  {'CLEAN' if ok else '     '}  "
                f"no sail {game['bare']:4d} s  astern {game['astern']:4d} s  "
                f"least way {game['least']:+.1f} kn  ends under {', '.join(game['ends']) or 'none'}"
                f"{'  TWO SAILS IN ONE PLACE' * game['doubled']}"
                f"{'  ONE LINE SAID OVER AND OVER' * bool(game['often'])}",
                flush=True,
            )
            if args.story:
                print("\n".join(game["story"]), flush=True)
    print(f"{clean} of {len(seeds)} clean")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
