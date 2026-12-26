"""Does an order to lie to put her on record as hove to, and what is she told by it when the wind
comes on? Found for the words "she lies to by ...", said from the record while a ship went astern.

On the gale's road, `reduce sail` is given nine times. Each order its refusals name is given to a
copy and followed. In each new state of her canvas every order to lie to is given to a copy, the
wind comes on, and `reduce sail` is given three times more. It prints a digest of every line said,
by which two trees' runs can be compared; how often she was on record and was told how she lies;
the head and way each named order left her with; and every order quoted and not tried, which is all
that the copies were told: `midserve.py` is the script that follows those.

A ship that no order lays to shows nothing of those words: the xebecs. Run the brig or the lugger
beside her as the control, or "the same on both trees" says nothing.

    python tools/measuring/astray.py xebec --knots 40
    python tools/measuring/astray.py brig --knots 35     # the control
    python tools/measuring/astray.py brig --knots 35 --lines     # which lines, for `two_trees.py`
"""

from __future__ import annotations

import hashlib
from collections.abc import Collection
from typing import Any

import roads

LIE_TO = (
    "heave to",
    "heave to on the starboard tack",
    "heave to on the larboard tack",
    "lie a-try",
    "back and fill",
)
TOLD = ("lies to by", "out of her lie")


def main(argv: list[str] | None = None) -> int:
    p = roads.parser(__doc__)
    p.add_argument("--orders", nargs="+", default=LIE_TO, help="the orders to lie to")
    p.add_argument("--times", type=int, default=9, help="how often `reduce sail` is given")
    p.add_argument("--every", type=int, default=400, help="seconds between")
    p.add_argument("--follow", type=int, default=1200, help="seconds after each order tried")
    p.add_argument("--lines", action="store_true", help="print every line said, before the digest")
    args = p.parse_args(argv)
    digest = hashlib.sha256()
    tally = {"to lie to": 0, "on record": 0, "refused": 0, "told how she lies": 0}
    named: dict[str, list[str]] = {}
    left: list[tuple[str, str]] = []
    winds: list[int] = []

    def heard(world: Any, since: int, tried: Collection[str] = ()) -> None:
        """Every line said since: into the digest, and what the refusals quote that is not among
        the orders tried. In a copy none is: what it is told there is counted and not followed."""
        for e in world.log.all()[since:]:
            if e.kind in ("order.rejected", "evolution.failed"):
                left.extend(roads.not_tried(roads.reason(e.text), tried))
            digest.update(f"{e.tick}|{e.kind}|{e.text}\n".encode())
            if args.lines:
                print(f"{e.tick} {e.kind} {e.text}")
        d = world.ship.dyn
        digest.update(f"{d.heading!r}{d.u!r}{d.v!r}".encode())

    def reduce_sail(world: Any) -> str:
        winds.append(round(roads.wind_kn(world)))
        why = roads.refused(world.submit("reduce sail"))
        tally["refused"] += bool(why)
        tally["told how she lies"] += any(words in why for words in TOLD)
        return why

    def lie_to(world: Any) -> None:
        for order in args.orders:
            tried = roads.copy(world)
            since = len(tried.log.all())
            taken = not roads.refused(tried.submit(order))
            tally["to lie to"] += 1
            on_record = False
            for _ in range(args.follow if taken else 0):
                tried.tick()
                on_record = on_record or bool(tried.ship.extra.get("hove_to"))
            roads.blow(tried, args.knots, 300)
            for _ in range(3):
                on_record = on_record or bool(tried.ship.extra.get("hove_to"))
                reduce_sail(tried)
                tried.run(args.every)
            tally["on record"] += on_record or bool(tried.ship.extra.get("hove_to"))
            heard(tried, since)

    world = roads.by_the_wind(args.ship, args.seed, args.gusts, args.settle)
    lie_to(world)
    roads.blow(world, args.knots)
    seen = set()
    for _ in range(args.times):
        since = len(world.log.all())
        why = reduce_sail(world)
        for orders, _once in roads.orders_named(why):
            tried = roads.copy(world)
            n = len(tried.log.all())
            refusals = [w for w in (roads.refused(tried.submit(o)) for o in orders) if w]
            tried.run(args.follow)
            how = f"REFUSED: {refusals[0]}" if refusals else roads.lies(tried)
            named.setdefault(", ".join(orders), []).append(how)
            heard(tried, n)
        state = tuple(roads.set_sails(world))
        if state not in seen:
            seen.add(state)
            lie_to(world)
        world.run(args.every)
        heard(world, since, roads.orders_read(why))
    print(f"every line said: {digest.hexdigest()[:16]}")
    print("; ".join(f"{k} {v}" for k, v in tally.items()))
    print(f"`reduce sail` given in {min(winds)} to {max(winds)} knots")
    for orders, ends in named.items():
        print(f"'{orders}', named {len(ends)} times:")
        for how in dict.fromkeys(ends):
            print(f"  {how} (x{ends.count(how)})")
    roads.print_not_tried(left)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
