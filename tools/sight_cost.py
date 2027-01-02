"""What it costs to ask whether land hides a ship (package 154, step 3).

    python tools/sight_cost.py                     the scene by the clock, and the lines it asks
    python tools/sight_cost.py --instructions      the same counted (needs valgrind)
    python tools/sight_cost.py --day data/scenarios/merchant-ship.yaml --hours 6
                                                   a scenario sailed with the land asked and not

The scene is two hundred ships on the water about the Lizard, each looking for every other once: a
ship's minute for each of them, by the game's own `Vessels.strangers_of`. It is taken with the land
asked and with no ground to ask, all else the same. "A line" is a sight that came as far as the
land: within the reach of eye, weather and light.
"""

from __future__ import annotations

import argparse
import gc
import random
import re
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

SHIPS = 200
SOUTH, NORTH, WEST, EAST = 49.8, 50.3, -5.8, -4.75
KINDS = ("frigate", "merchant brig", "cutter", "lugger", "smack", "seventy-four")


def scene(land: bool, ships: int = SHIPS) -> tuple[Any, list[Any]]:
    """(the world, its ships): two hundred afloat about the Lizard, by a stream of its own."""
    from freesail.world.chart import load_chart
    from freesail.world.geo import Position
    from freesail.world.ships import DESCRIPTIONS, Vessel, Vessels

    chart, rng = load_chart("channel-west"), random.Random(154)
    afloat: list[Any] = []
    while len(afloat) < ships:
        pos = Position(rng.uniform(SOUTH, NORTH), rng.uniform(WEST, EAST))
        depth = chart.elevation_at(pos)
        if depth is None or depth > -5.0:
            continue
        d = DESCRIPTIONS[rng.choice(KINDS)]
        afloat.append(
            Vessel(
                id=f"v{len(afloat)}",
                name="x",
                kind=d["rig"],
                ship_file=d["file"],
                nation="britain",
                position=pos,
                what=d["what"],
                heading_deg=rng.uniform(0.0, 360.0),
            )
        )
    sea = Vessels.__new__(Vessels)
    sea.vessels = afloat
    sea.player_shadow = lambda world: None
    sea.world = SimpleNamespace(
        conditions=SimpleNamespace(visibility_nm=15.0),
        daylight="day",
        vessels=sea,
        chart=chart if land else None,
    )
    return sea, afloat


def look(sea: Any, ships: list[Any]) -> int:
    return sum(len(sea.strangers_of(sea.world, v, set())) for v in ships)


def lines_asked(sea: Any, ships: list[Any]) -> int:
    """How many sights come as far as the land in one look of every ship."""
    from freesail.world import sight

    asked, hides = 0, sight.Ground.hides

    def counted(*args: Any) -> float:
        nonlocal asked
        asked += 1
        return hides(*args)

    sight.Ground.hides = counted
    try:
        look(sea, ships)
    finally:
        sight.Ground.hides = hides
    return asked


def by_the_clock(land: bool, looks: int = 7) -> float:
    """The middle time of a look of every ship, in milliseconds of the processor."""
    sea, ships = scene(land)
    look(sea, ships)  # the ground's levels made, once a game
    gc.collect()
    gc.disable()
    took = []
    for _ in range(looks):
        t = time.process_time()
        look(sea, ships)
        took.append((time.process_time() - t) * 1e3)
    gc.enable()
    return statistics.median(took)


def instructions(land: bool) -> float:
    """The instructions of one look, in millions: what three looks count over one, halved."""

    def counted(looks: int) -> int:
        run = subprocess.run(
            ["valgrind", "--tool=cachegrind", "--cache-sim=no", "--cachegrind-out-file=/dev/null"]
            + [sys.executable, str(Path(__file__)), "--looks", str(looks)]
            + (["--land"] if land else []),
            capture_output=True,
            text=True,
            cwd=ROOT,
            env={"PYTHONHASHSEED": "0", "PYTHONPATH": str(ROOT)},
        )
        found = re.search(r"I\s+refs:\s+([\d,]+)", run.stderr)
        if run.returncode or found is None:
            raise SystemExit(f"valgrind did not count it: {run.stderr[-400:]}")
        return int(found.group(1).replace(",", ""))

    with ThreadPoolExecutor(2) as both:  # each some minutes, most of it the start
        three, one = both.map(counted, (3, 1))
    return (three - one) / 2e6


def a_day(path: str, hours: float, land: bool) -> tuple[float, str]:
    """(seconds of the processor, the log's digest) for a scenario sailed so many hours."""
    from freesail.world import ships
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    asked = ships.ground_of
    if not land:
        ships.ground_of = lambda chart: None
    try:
        sf = load_scenario(path)
        w = make_scenario_world(sf)
        begin(w, sf)
        w.run(60)
        t = time.process_time()
        w.run(int(hours * 3600))
        return time.process_time() - t, w.log.digest()[:16]
    finally:
        ships.ground_of = asked


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--instructions", action="store_true")
    ap.add_argument("--day")
    ap.add_argument("--hours", type=float, default=6.0)
    ap.add_argument("--looks", type=int, help=argparse.SUPPRESS)
    ap.add_argument("--land", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.looks:
        sea, ships = scene(args.land)
        for _ in range(args.looks):
            look(sea, ships)
        return 0
    if args.day:
        for land in (False, True):
            took, digest = a_day(args.day, args.hours, land)
            print(f"{'land asked' if land else 'no land   '}: {took:7.1f} s, the log {digest}")
        return 0
    how = instructions if args.instructions else by_the_clock
    unit = "million instructions" if args.instructions else "ms"
    if args.instructions:
        with ThreadPoolExecutor(2) as both:
            without, with_land = both.map(how, (False, True))
    else:
        without, with_land = how(False), how(True)
    asked = lines_asked(*scene(True))
    each = (with_land - without) / asked * (1e6 if args.instructions else 1e3)
    print(f"{SHIPS} ships about the Lizard, a minute's look of every one:")
    print(f"  no land asked   {without:8.0f} {unit}")
    print(f"  the land asked  {with_land:8.0f} {unit}, {with_land / without:.2f} times")
    print(f"  {asked} lines, {asked / SHIPS:.0f} a ship's minute, each", end=" ")
    print(f"{each:,.0f} {'instructions' if args.instructions else 'millionths of a second'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
