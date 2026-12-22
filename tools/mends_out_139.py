"""Each scene fails with its mend taken out (package 139's gate): a changed copy for each.

For every mend of the package this takes the mend out of a copy of the tree (a git
worktree of the hash, never the tree it is run from), runs the scene's own tests there,
and puts the copy back. A scene that still passes with its mend out is not protected by
its test, and the table says so. No model is seated and nothing reaches the network.

    python3.11 tools/mends_out_139.py [--only NAME ...]

It prints a table for the report: the mend, what was changed in the copy, the tests run,
and how many of them failed (every one should).
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCENES = "tests/test_floor_of_waking.py"
CLOCK = "tests/test_clock_given_back.py"

# (name, the file, the text taken out, what stands in its place, the tests file, -k)
MENDS: list[tuple[str, str, str, str, str, str]] = [
    (
        "the floor (scenes 1, 6, 9, 11)",
        "freesail/agents/harness.py",
        'if judged is not None and not getattr(sb, "lowered", False) and not asleep:',
        "if False:",
        SCENES,
        "scene_1_a_captain or scene_6 or scene_9_the_floor or scene_11_the_sleeper",
    ),
    (
        "guns fired in sight written on third ships' logs (scenes 1, 8)",
        "freesail/world/firing.py",
        "    firer = _vessel(world, str(firer_id))\n    target = _vessel(world, str(target_id))",
        "    return\n    firer = _vessel(world, str(firer_id))\n"
        "    target = _vessel(world, str(target_id))",
        SCENES,
        "scene_1_ or scene_8",
    ),
    (
        "land inside the close-aboard mile notable (scene 2)",
        "freesail/world/lookout.py",
        '            close = (\n                s.seen_as == "land"',
        '            close = False and (\n                s.seen_as == "land"',
        SCENES,
        "scene_2_the_land",
    ),
    (
        "the visitor's word a word to the captain (scene 3)",
        "freesail/orders/stations.py",
        'if getattr(getattr(h, "station", None), "name", "") == CAPTAIN and hasattr(',
        "if False and hasattr(",
        SCENES,
        "scene_3",
    ),
    (
        "a far hull's sleeper wakes rested (scene 4)",
        "freesail/world/crews.py",
        "            needs.far_minute()",
        "            pass",
        SCENES,
        "scene_4_a_captain",
    ),
    (
        "sent for, and told when he has come (scene 5)",
        "freesail/agents/harness.py",
        '        if not any(e.kind in ("person.sent_for", "person.came") for e in lines):',
        "        if True:",
        SCENES,
        "scene_5",
    ),
    (
        "a hoist seen and not read notable (scene 6)",
        "freesail/world/lookout.py",
        'Severity.ROUTINE if unread and item.data.get("ours") else Severity.NOTABLE',
        "Severity.ROUTINE if unread else Severity.NOTABLE",
        SCENES,
        "scene_6_a_signal_seen",
    ),
    (
        "a thing that goes on gathered (scenes 8, 13)",
        "freesail/agents/floor.py",
        "    found = thing_of(e)\n    if found is None:\n        return None if",
        "    found = None\n    if found is None:\n        return None if",
        SCENES,
        "scene_8_said_nothing or scene_13_aground or told_a_thing_while_awake",
    ),
    (
        "the clauses that ask for more (scene 8)",
        "freesail/agents/harness.py",
        '        told = getattr(sb, "told", None) if sb is not None else None',
        "        told = None",
        SCENES,
        "scene_8_having_asked",
    ),
    (
        "the floor lowered for one stand-by (scene 9)",
        "freesail/agents/harness.py",
        "                sb, lowered=clauses.lowered, told=clauses.told, "
        "clock_kept=clauses.clock_kept",
        "                sb, lowered=False, told=clauses.told, clock_kept=clauses.clock_kept",
        SCENES,
        "scene_9_the_floor or scene_9_an_urgent",
    ),
    (
        "the director under no floor (scene 10)",
        "freesail/agents/harness.py",
        "        return not (self._is_directors or self.conversation)",
        "        return not self.conversation",
        SCENES,
        "scene_10",
    ),
    (
        "firing beyond the mile is the deck's, and reaches no sleeper (scene 11)",
        "freesail/world/knowledge.py",
        '    "lookout.firing_close": "wakes",',
        '    "lookout.firing_close": "wakes",\n    "lookout.firing": "wakes",',
        SCENES,
        "scene_11_the_sleeper",
    ),
    (
        "firing inside the close-aboard mile wakes a sleeper (scene 11)",
        "freesail/world/knowledge.py",
        '    "lookout.firing_close": "wakes",',
        '    "lookout.firing_close": "deck",',
        SCENES,
        "scene_11_firing_inside",
    ),
    (
        "the setting given back when the sample closes (scene 12)",
        "freesail/ui/server.py",
        "        self.eased = None\n        self._set_compression(was)\n",
        "        self.eased = None\n",
        CLOCK,
        "brought_to_1x_and_given_back or last_closes",
    ),
    (
        "held for the player where the station spoke to the player (scene 12)",
        "freesail/ui/server.py",
        '        if held.get("spoke"):',
        "        if False:",
        CLOCK,
        "word_to_the_player",
    ),
    (
        "the player's own hand wins (scene 12)",
        "freesail/ui/server.py",
        "            self._held = None  # the player's own hand wins: nothing is given back "
        "(rule 2)",
        "            pass",
        CLOCK,
        "player_moved",
    ),
    (
        "an urgent line's slowing stays (scene 12)",
        "freesail/ui/server.py",
        "            and (self.compression > ALARM_SPEED or self._held is not None)",
        "            and self.compression > ALARM_SPEED",
        CLOCK,
        "urgent_lines_slowing_stays",
    ),
    (
        "an urgent line on any stationed ship eases the clock (scene 12)",
        "freesail/agents/harness.py",
        "            if e.severity is Severity.URGENT and not for_the_record(e):\n"
        "                found = True",
        "            if e.severity is Severity.URGENT and not for_the_record(e):\n"
        "                found = False",
        CLOCK,
        "another_stationed_ship",
    ),
    (
        "the grounding's repeats gathered though urgent (scene 13)",
        "freesail/agents/floor.py",
        'lambda e: "the ship touching the ground", urgent=True',
        'lambda e: "the ship touching the ground", urgent=False',
        SCENES,
        "scene_13_aground",
    ),
    (
        "the wake names the one condition that came (item 5)",
        "freesail/agents/harness.py",
        '            own = sb.own_words(i) if hasattr(sb, "own_words") else part.words\n'
        "            if part.until_tick is not None",
        "            own = part.words\n            if part.until_tick is not None",
        SCENES,
        "wake_names_the_one",
    ),
    (
        "every event wait has a bound (item 4 f)",
        "freesail/agents/harness.py",
        "        if (a.has_deck or self._under_the_floor()) and all(",
        "        if a.has_deck and all(",
        SCENES,
        "every_event_wait",
    ),
    (
        "a wait that can never come refused (item 5)",
        "freesail/agents/harness.py",
        "                never = self._never_comes(p)",
        "                never = None",
        SCENES,
        "a_wait_for",
    ),
]


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", nargs="*", help="run the mends whose names hold any of these")
    args = ap.parse_args()
    head = run(["git", "rev-parse", "HEAD"], ROOT).stdout.strip()
    with tempfile.TemporaryDirectory(prefix="mends139-") as tmp:
        copy = Path(tmp) / "copy"
        made = run(["git", "worktree", "add", "--detach", str(copy), head], ROOT)
        if made.returncode:
            print(made.stderr, file=sys.stderr)
            return 1
        try:
            print(f"Measured on a copy of {head[:8]}, each mend taken out alone.\n")
            print("| The mend taken out | Tests run | Failed | Protected |")
            print("|---|---|---|---|")
            for name, file, old, new, tests, k in MENDS:
                if args.only and not any(o in name for o in args.only):
                    continue
                path = copy / file
                text = path.read_text()
                if text.count(old) != 1:
                    n = text.count(old)
                    print(f"| {name} | (the text to change was found {n} times) | | no |")
                    continue
                path.write_text(text.replace(old, new))
                r = run(
                    [
                        sys.executable,
                        "-m",
                        "pytest",
                        tests,
                        "-k",
                        k,
                        "-q",
                        "-p",
                        "no:cacheprovider",
                        "-o",
                        "addopts=",
                    ],
                    copy,
                )
                path.write_text(text)
                tail = (r.stdout.strip().splitlines() or [""])[-1]
                failed = sum(1 for line in r.stdout.splitlines() if line.startswith("FAILED"))
                ran = tail.replace("=", "").strip()
                ok = "yes" if failed and " passed" not in tail else ("partly" if failed else "NO")
                print(f"| {name} | {ran} | {failed} | {ok} |", flush=True)
        finally:
            run(["git", "worktree", "remove", "--force", str(copy)], ROOT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
