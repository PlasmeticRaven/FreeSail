"""Carried fault 233, shown: before the wind a xebec is warned that her fore lateen lies on the mast
and told to shift it, hundreds of times an hour, and the shift may be refused.

She is brought to her last sail in the gale and given `scud`. In a steady wind she runs with it 165
degrees off and hears nothing of this. In some gusty runs she ends with it dead aft, crossing her
stern and back every few seconds, and the warning is said over and over. The script counts the
warnings, their gaps, how often the wind crossed her stern and the most strain; then from the first
warning gives the order it names, and four others, each to a copy, and counts again.

    python tools/measuring/scud_warning.py xebec --seed 2 --gusts 0.3 --knots 45   # shows it
    python tools/measuring/scud_warning.py xebec --seed 2 --gusts 0.3 --knots 40   # shows it
    python tools/measuring/scud_warning.py xebec --seed 7 --knots 45               # does not
"""

from __future__ import annotations

import math
from typing import Any

import roads

from freesail import units

THEN = (
    "shift the foresail",
    "scud",
    "steer two points to starboard",
    "steer two points to larboard",
    "take in the foresail",
)


def side_of_her_stern(world: Any) -> float:
    """Its sign changes as the wind crosses her stern."""
    return units.wrap_pi(world.ship.dyn.heading - world.wind.direction_from - math.pi)


def summary(told: list[Any], sides: list[float]) -> list[str]:
    """The warnings told and the wind's side of her stern each second, in lines: how many, how often
    it crossed, the median gap between two warnings, and the most strain with its own warning."""
    crossed = sum(a * b < 0 for a, b in zip(sides, sides[1:], strict=False))
    out = [f"warned {len(told)} times; the wind crossed her stern {crossed} times"]
    if not told:
        return out
    ticks = [e.tick for e in told]
    gaps = sorted(b - a for a, b in zip(ticks, ticks[1:], strict=False))
    if gaps:
        out.append(f"one every {gaps[len(gaps) // 2]} s (the median)")
    out.append(f"the first: {told[0].text}")

    def strain(e: Any) -> float:
        return float((e.data or {}).get("ratio", 0.0))

    worst = max(told, key=strain)
    if strain(worst):
        out.append(f"the most strain, {strain(worst):.2f} of its rating: {worst.text}")
    return out


def main(argv: list[str] | None = None) -> int:
    p = roads.parser(__doc__)
    p.add_argument("--words", default="lying on the mast", help="the warning's words to count")
    p.add_argument("--times", type=int, default=3, help="how often `reduce sail` is given first")
    p.add_argument("--every", type=int, default=400, help="seconds between")
    p.add_argument("--follow", type=int, default=3600, help="seconds before the wind")
    p.add_argument("--then", nargs="+", default=THEN, help="the orders tried at the first warning")
    args = p.parse_args(argv)

    def warnings(world: Any, since: int) -> list[Any]:
        return [e for e in world.log.all()[since:] if args.words in e.text]

    world = roads.by_the_wind(args.ship, args.seed, args.gusts, args.settle)
    roads.blow(world, args.knots)
    for _ in range(args.times):
        world.submit("reduce sail")
        world.run(args.every)
    since = len(world.log.all())
    roads.must(world, "scud")
    first, sides = None, []
    for second in range(1, args.follow + 1):
        world.tick()
        sides.append(side_of_her_stern(world))
        if first is None and warnings(world, since):
            first = (second, roads.copy(world))
    now = f"the wind {roads.wind_kn(world):.0f} knots at that second, {args.knots:.0f} asked for"
    print(f"{args.follow} s after `scud`, {now}: {roads.lies(world)}")
    for line in summary(warnings(world, since), sides):
        print(line)
    if first is None:
        return 0
    print(f"from the first, {first[0]} s after `scud`, each for {args.follow} s:")
    for order in args.then:
        tried = roads.copy(first[1])
        n = len(tried.log.all())
        why = roads.refused(tried.submit(order))
        tried.run(args.follow)
        answer = f"refused: {why}" if why else "taken"
        print(
            f"  '{order}': {answer} | warned {len(warnings(tried, n))} times | {roads.lies(tried)}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
