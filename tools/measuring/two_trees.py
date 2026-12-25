"""One script over the same roads on two trees of the game, and which roads differ: what tells one
build from another. Each tree is a checkout's root; the script is this folder's, run in both.

    git worktree add ../old 21d38e8c
    python tools/measuring/two_trees.py ../old . midwork.py --road "xebec --knots 35"
    python tools/measuring/two_trees.py ../old . astray.py --roads roads.txt --show 10

`--road` is a road's arguments and may be repeated; `--roads` a file with one a line. A road is "the
same", or DIFFERS, or is NOT WHOLE: a run that failed or ran out of time is never compared, for two
runs cut off differ by where each stopped. It ends in 0 where every road is the same, in 1 where one
differs and in 2 where one is not whole.

"The same" shows only that the script saw no change. Give it a road the change is meant for too, and
see that it differs there, before believing it of the others.
"""

from __future__ import annotations

import argparse
import difflib
import os
import re
import shlex
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def in_tree(tree: Path, arguments: list[str], limit: float) -> tuple[str, str]:
    """What Python prints, run at the tree's root with the tree's own game, and why it is not whole
    ("" where it is)."""
    env = dict(os.environ, PYTHONPATH=str(tree), PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    try:
        done = subprocess.run(
            [sys.executable, *arguments],
            cwd=tree,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=limit,
        )
    except subprocess.TimeoutExpired:
        return "", f"stopped after {limit:.0f} s"
    if done.returncode:
        last = (done.stderr.strip() or done.stdout.strip() or "nothing said").splitlines()[-1]
        return done.stdout, f"ended in {done.returncode}: {last}"
    return done.stdout, ""


def its_own_game(tree: Path) -> None:
    """Python must find the tree's `freesail` and no installed one, or a tree is measured against
    itself and every road is the same."""
    found, why = in_tree(tree, ["-c", "import freesail; print(freesail.__file__)"], 60)
    if why or Path(found.strip()).resolve().parent.parent != tree:
        raise SystemExit(f"{tree} does not answer with its own game: {why or found.strip()}")


def the_script(given: str) -> str:
    """Python looks for `freesail` beside the script before it looks in the tree: one that lies at
    a tree's root would sail that tree's game for both."""
    script = (HERE / given).resolve()  # a path given whole stands as it is
    if not script.is_file():
        raise SystemExit(f"there is no script {script}")
    if any((script.parent / name).exists() for name in ("freesail", "freesail.py")):
        raise SystemExit(f"{script} lies beside a game, and would run that game in both trees")
    return str(script)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("old", type=Path)
    p.add_argument("new", type=Path)
    p.add_argument("script", help="a script of this folder, or a path to one")
    p.add_argument("--road", action="append", default=[], help="a road's arguments")
    p.add_argument("--roads", type=Path, help="a file of roads, one a line")
    p.add_argument("--jobs", type=int, default=2, help="roads sailed at once")
    p.add_argument("--limit", type=float, default=1800.0, help="seconds a run may take")
    p.add_argument("--show", type=int, default=0, help="so many changed lines of each road")
    p.add_argument("--out", type=Path, help="a folder to keep both trees' outputs in")
    args = p.parse_args(argv)
    given = args.roads.read_text(encoding="utf-8").splitlines() if args.roads else []
    roads = [line.strip() for line in [*args.road, *given] if line.strip()]
    if not roads:
        p.error("no road is given: --road or --roads")
    for road in roads:
        try:
            shlex.split(road)
        except ValueError as e:
            p.error(f"a road that cannot be read: {road} ({e})")
    trees = {"old": args.old.resolve(), "new": args.new.resolve()}
    if trees["old"] == trees["new"]:
        p.error("the old tree and the new are one folder, and would be the same whatever they said")
    for tree in trees.values():
        its_own_game(tree)
    script = the_script(args.script)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)

    def sail(numbered: tuple[int, str]) -> tuple[int, str]:
        number, road = numbered
        said = {}
        for side, tree in trees.items():
            said[side], why = in_tree(tree, [script, *shlex.split(road)], args.limit)
            if args.out:
                # the number keeps two roads apart whose names come out alike
                name = re.sub(r"[^\w.-]+", "_", road).strip("_")[:80]
                whole = f"\nNOT WHOLE: {why}\n" if why else ""
                kept = args.out / f"{side}-{number:02d}-{name}.txt"
                kept.write_text(said[side] + whole, encoding="utf-8")
            if why:
                return 2, f"NOT WHOLE: {road} ({side}, {why})"
        if said["old"] == said["new"]:
            return 0, f"the same: {road} ({len(said['new'].splitlines())} lines)"
        old, new = (said[side].splitlines() for side in ("old", "new"))
        changed = [
            line
            for line in difflib.unified_diff(old, new, lineterm="", n=0)
            if line[:1] in "+-" and line[:3] not in ("+++", "---")
        ]
        less = sum(line.startswith("-") for line in changed)
        head = f"DIFFERS: {road} ({less} lines gone, {len(changed) - less} new)"
        return 1, "\n".join([head, *(f"  {line}" for line in changed[: args.show])])

    worst = 0
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        for ended, words in pool.map(sail, enumerate(roads, 1)):
            worst = max(worst, ended)
            print(words, flush=True)
    return worst


if __name__ == "__main__":
    raise SystemExit(main())
