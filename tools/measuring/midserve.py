"""Do the orders her refusals name serve her, given while a sail is still coming in? In the states
of `midwork.py`, each order that may be refused is given; each road the refusal names is given to a
copy, all at once, and again with the last order kept till the hands are done; and she is followed
for 25 minutes. A line a road: how she lay at the end, her way the mean of the last five minutes,
and whether it served. Last, what a refusal quoted that was not tried.

An order that is taken, and given up when its turn comes, is no refusal: what its line names then is
in what `midwork.py` prints and not here.

Served, by this script's own judgement: every order of the road taken, and after it `scud` she is
before the wind (135 degrees off or more), after any other she has half a knot of headway or more.

    python tools/measuring/midserve.py xebec --knots 45 --gusts 0.3 --seed 2
    python tools/measuring/midserve.py xebec --beside "wear ship"   # and an order not named
"""

from __future__ import annotations

from typing import Any

import roads

MAY_BE_REFUSED = ("heave to", "lie a-try", "box her off", "reduce sail", "tack ship")


def wait_for_the_hands(world: Any, most: int = 900) -> None:
    for _ in range(most):
        if not roads.hands_on(world):
            return
        world.tick()


def follow(
    world: Any, orders: tuple[str, ...], first_wait: bool, last_waits: bool, seconds: int
) -> tuple[bool, str]:
    """Whether the orders serve, given to a copy, and how she lies then in words."""
    tried = roads.copy(world)
    if first_wait:
        wait_for_the_hands(tried)
    for i, order in enumerate(orders):
        if last_waits and i and i == len(orders) - 1:
            wait_for_the_hands(tried)
        why = roads.refused(tried.submit(order))
        if why:
            return False, f"'{order}' is refused: {why}"
    last = max(1, seconds // 5)
    tried.run(seconds - last)
    ways = []
    for _ in range(last):
        tried.tick()
        ways.append(roads.off_and_way(tried)[1])
    way = sum(ways) / len(ways)
    off = roads.off_and_way(tried)[0]
    served = off >= 135.0 if orders[-1] == "scud" else way >= 0.5
    return served, f"{off:.0f} off, {way:+.1f} kn"


def main(argv: list[str] | None = None) -> int:
    p = roads.parser(__doc__)
    roads.add_work_in_hand(p)
    p.add_argument("--orders", nargs="+", default=MAY_BE_REFUSED, help="those that may be refused")
    p.add_argument(
        "--beside", nargs="+", default=[], help="orders to follow though none names them"
    )
    p.add_argument("--follow", type=int, default=1500, help="seconds after the last order")
    args = p.parse_args(argv)
    count, failed, left = 0, [], []
    for state, taking_in, wait, world in roads.with_work_in_hand(args):
        named: dict[tuple[tuple[str, ...], bool], list[str]] = {}
        for order in args.orders:
            why = roads.refused(roads.copy(world).submit(order))
            left += roads.not_tried(why, roads.orders_read(why))
            for road in roads.orders_named(why):
                named.setdefault(road, []).append(order)
        for order in args.beside:
            named.setdefault(((order,), False), []).append("not named")
        for (orders, first_wait), by in named.items():
            for last_waits in (False, True) if len(orders) > 1 else (False,):
                serves, how = follow(world, orders, first_wait, last_waits, args.follow)
                said = ", ".join(f"'{o}'" for o in orders) + (" in turn" if last_waits else "")
                line = f"{state} | {wait} s into '{taking_in}' | {', '.join(by)} | {said} | {how}"
                print(f"{line} | {'serves' if serves else 'DOES NOT SERVE'}", flush=True)
                if by != ["not named"]:
                    count += 1
                    failed += [] if serves else [line]
    print(f"{count} roads named, {count - len(failed)} served")
    for line in failed:
        print(f"  not: {line}")
    roads.print_not_tried(left)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
