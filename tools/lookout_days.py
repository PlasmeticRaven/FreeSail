"""The pinned days the lookouts' heights move (carried fault 356), sailed twice: with each lookout
where her file has him, and at the topmast head as before; and every line of the two logs that
differs, by its kind.

    py -3.11 tools/lookout_days.py --out DIR            all six
    py -3.11 tools/lookout_days.py --out DIR octant     one (`--list` names them)

The days are the tests' own (`tests/test_known_truths.py`, `tests/test_captain_trials.py`), sailed
by the tests' own functions; the seventh pin, the merchant passage at seed 7, is truth 77's day.
A differing line is one of three kinds:

- **the height**: the same moment, kind, actor and words, and in its data the lookout's height of
  eye differs and nothing else;
- **a sighting**: a line of the lookout's in one log and not in the other, or at another moment;
- **other**: anything else.

Each day's file in DIR has the two digests, the count of each kind and every differing line.
"""

from __future__ import annotations

import argparse
import difflib
import sys
from multiprocessing import get_context
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
for p in (str(REPO_ROOT), str(REPO_ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

DAYS = ("truth-77", "truth-78", "intent-alone", "octant", "privateer", "thick-weather")
HEIGHT = "height_of_eye_m"


def sailed(name: str):
    """The day's world at its end, by the test's own road."""
    import test_captain_trials as C
    import test_known_truths as T

    if name == "truth-77":
        return T.the_scenario_whole(
            T.GATE_5C_MERCHANT, T.GATE_5C_MERCHANT_HOURS, T.GATE_5C_MERCHANT_SAVE_TICK
        )[0]
    if name == "truth-78":
        return T.the_passage_under_the_fake_captain(
            T.GATE_5C_MERCHANT, T.GATE_5C_MERCHANT_HOURS, T.GATE_6A_FAKE_CAPTAIN_ORDERS
        )[0]
    if name == "intent-alone":
        return T.the_scenario_whole(
            T.GATE_6A_INTENT, T.GATE_6A_INTENT_HOURS, T.GATE_6A_INTENT_SAVE_TICK
        )[0]
    if name == "octant":
        return T.the_passage(T.GATE_5B_PASSAGE_SCHOONER, T.GATE_5B_SCHOONER_HOURS)[0]
    return C.trial(
        {"privateer": "trial-trade-stranger", "thick-weather": "trial-trade-thick"}[name]
    )


def log_of(name: str, old: bool) -> tuple[str, list[tuple]]:
    """The day's digest and its lines; `old`, every lookout at the topmast head."""
    if old:
        from freesail.world import lookout, ships

        lookout.masthead = lookout.rig_head
        ships.eye_height_m = ships.rig_height_m
    world = sailed(name)
    lines = [(e.tick, e.kind, str(e.actor), e.text, dict(e.data or {})) for e in world.log]
    return world.log.digest(), lines


def kinds(old: list[tuple], new: list[tuple]) -> dict[str, list[str]]:
    """Every differing line of the two logs, by its kind."""
    out: dict[str, list[str]] = {"the height": [], "a sighting": [], "other": []}

    def key(line: tuple) -> tuple:
        return line[:4] + (repr(sorted((k, repr(v)) for k, v in line[4].items() if k != HEIGHT)),)

    match = difflib.SequenceMatcher(None, [key(x) for x in old], [key(x) for x in new], False)
    for tag, a0, a1, b0, b1 in match.get_opcodes():
        if tag == "equal":
            for a, b in zip(old[a0:a1], new[b0:b1], strict=True):
                if a[4] != b[4]:
                    was, now = a[4].get(HEIGHT), b[4].get(HEIGHT)
                    out["the height"].append(f"{a[0]}\t{a[1]}\t{was} -> {now}\t{a[3]}")
            continue
        for sign, part in (("-", old[a0:a1]), ("+", new[b0:b1])):
            for x in part:
                kind = "a sighting" if x[1].startswith("lookout.") else "other"
                out[kind].append(f"{sign} {x[0]}\t{x[1]}\t{x[2]}\t{x[3]}\t{x[4]}")
    return out


def compared(name: str, folder: Path) -> str:
    with get_context("spawn").Pool(2) as pool:
        (was, old), (now, new) = pool.starmap(log_of, [(name, True), (name, False)])
    found = kinds(old, new)
    said = (
        f"{name}: {len(old)} lines, {len(new)} now; digest {was[:16]} -> {now[:16]}; "
        + ", ".join(f"{kind} {len(lines)}" for kind, lines in found.items())
    )
    body = [said, ""] + [f"[{k}] {line}" for k, lines in found.items() for line in lines]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.txt").write_text("\n".join(body) + "\n", encoding="utf-8", newline="\n")
    return said


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument(
        "days", nargs="*", choices=[*DAYS, []], help="the days, all where none is named"
    )
    ap.add_argument("--out", type=Path, default=Path("lookout-days"))
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    if args.list:
        print("\n".join(DAYS))
        return
    for name in args.days or DAYS:
        print(compared(name, args.out), flush=True)


if __name__ == "__main__":
    main()
