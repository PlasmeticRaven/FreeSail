"""One of the situations sailed by the rules captain as on machines whose arithmetic differs in
the last place, and how she ends on each: whether her end hangs on the last digit of a sine.

    py -3.11 tools/last_place.py                          the long passage: as this machine has it,
                                                          and twice with a last place moved
    py -3.11 tools/last_place.py lee-shore --salts 0 1 2 3 4
    py -3.11 tools/last_place.py --one-in 1000

Two systems' maths libraries answer a sine otherwise in the last place, for some arguments, and a
week of sailing parts by it (carried faults 74 and 77). The track may part by a yard: whether she
arrives may not hang on it, and where it does the fault is in how she is sailed there (carried
fault 549: the schooner lost at the Tagus on one machine, and at anchor off the bar on another
that differed from it in the last digit alone).

Each run is a process of its own. In it one answer in `--one-in` of the C library's functions is
the next number up; which ones is settled by the argument's own bits and the salt, so that a run
with one salt is the same run every time. Salt 0 moves nothing. It reads and prints only: no file
is written and no pin is read.
"""

from __future__ import annotations

import argparse
import math
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
FUNCTIONS = (
    *("sin", "cos", "tan", "asin", "acos", "atan", "atan2"),
    *("sinh", "cosh", "tanh", "exp", "log", "pow"),
)


def moved(f: Any, salt: int, one_in: int) -> Any:
    """`f`, one answer in `one_in` of it the next number up."""

    def g(*a: float) -> float:
        r = f(*a)
        if r and math.isfinite(r):
            bits = struct.unpack("<q", struct.pack("<d", float(a[0])))[0]
            if ((bits * 2654435761 ^ (bits >> 21)) + salt * 7919) % one_in == 0:
                return math.nextafter(r, math.inf)
        return r

    return g


def sail(situation: str, salt: int, one_in: int) -> str:
    """The situation sailed to its end, and one line of how she ended."""
    if salt:  # before the game is read, for a module may take a function by its name
        for name in FUNCTIONS:
            setattr(math, name, moved(getattr(math, name), salt, one_in))
    for p in (str(REPO_ROOT), str(REPO_ROOT / "tools")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import regatta

    course = regatta.load_course(REPO_ROOT / "data/regatta/situations" / f"{situation}.yaml")
    world, judge = regatta.run_rules(course, say=lambda line: None)
    row = regatta.score(course, world, judge, "rules")
    end = regatta.truth_row(world)
    lies = next((w for w in ("aground", "anchored") if end.get(w)), "under way")
    at = [g["tick"] for g in row["groundings"]]
    struck = f"first at {at[0]}, {len(at)} in all" if at else "never"
    return (
        f"salt {salt}: {'finished' if row['finished'] else 'not finished'}, {lies} in "
        f"{end['lat']:.4f} N {-end['lon']:.4f} W at {end['tick']}; aground: {struck}; "
        f"{row.get('miles_to_go')} miles to go; {row['lines']} lines, {row['digest']}"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").partition("\n\n")[0])
    ap.add_argument("situation", nargs="?", default="long-passage")
    ap.add_argument("--salts", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--one-in", type=int, default=50)
    args = ap.parse_args(argv)
    with ProcessPoolExecutor(
        len(args.salts), mp_context=get_context("spawn"), max_tasks_per_child=1
    ) as pool:
        runs = [pool.submit(sail, args.situation, salt, args.one_in) for salt in args.salts]
        for run in runs:
            print(run.result(), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
