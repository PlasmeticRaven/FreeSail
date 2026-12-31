"""Orders given while a sail is still coming in, and every line said: 3, 20 and 60 seconds after its
taking in is ordered, in four states of her canvas and from head to wind in each. A road that gives
each order when the hands are done never meets these states, and they are where a line counts on a
sail that will not stand.

It judges nothing. Its use is old beside new: the same road on two trees, by `two_trees.py`.

    python tools/measuring/midwork.py xebec --knots 35
    python tools/measuring/midwork.py polacre --state "" --state "take in the mizen"
"""

from __future__ import annotations

import roads

ORDERS = (
    "scud",
    "heave to",
    "wear ship",
    "tack ship",
    "reduce sail",
    "bear up",
    "box her off",
    "lie a-try",
    "fill away",
    "put her about",
)


def main(argv: list[str] | None = None) -> int:
    p = roads.parser(__doc__)
    roads.add_work_in_hand(p)
    p.add_argument("--orders", nargs="+", default=ORDERS)
    p.add_argument("--follow", type=int, default=240, help="seconds after each order")
    args = p.parse_args(argv)
    cases = 0
    for state, taking_in, wait, world in roads.with_work_in_hand(args):
        print(f"-- {state} | {wait} s into '{taking_in}' | {roads.lies(world)}")
        for order in args.orders:
            tried = roads.copy(world)
            since = len(tried.log.all())
            tried.submit(order)
            tried.run(args.follow)
            print(f"  {order}:")
            for e in tried.log.all()[since:]:
                print(f"    {e.tick} {e.kind} {e.text}")
            off, way = roads.off_and_way(tried)
            sails = {k: s.state.name for k, s in tried.ship.sails.items()}
            print(f"    {off:.2f} off, {way:+.3f} kn, {sails}")
            cases += 1
    print(f"{cases} orders given with a sail coming in")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
