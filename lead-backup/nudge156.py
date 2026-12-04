"""Nudge 156: the tartane's hash and the engine's tests are at the gate, staged together.

Run from the repository's root: python3 -I nudge156.py
"""

import io

p = "docs/dev/M7-WorkPackages.md"
s = io.open(p, encoding="utf-8").read()
assert s.rstrip().endswith("I stage you on a trunk that holds it."), s[-200:]
note = (
    "\n\n**2026-12-04, 23:20 UTC (nudge 156): THE TARTANE'S HASH 3422812f AND THE ENGINE'S TESTS 725aaf28 ARE AT THE GATE, STAGED TOGETHER. PUSH NOTHING MORE TO `claude/pkg-90-tartane` OR `claude/pkg-90-served` WHILE THEY ARE THERE.**\n\n"
    "**How they are staged.** On the trunk as it stands (e521ff4c), in this order: my cap on opentelemetry-api (nudge 155; it has not joined yet: its slow tier is green on every job and its fast tier green on Linux, Windows still running), the engine's 725aaf28 with its report 9a0d3e98, and the tartane's 3422812f; as tree a64dbd3a on a second scratch branch, so that the cap's own check is not cancelled. Every merge clean, no conflict in the notes or in `tests/test_lateen_whole.py`; lint clean; the generator writing all twenty-two ship files byte for byte; `JOINED` reading `(\"three-decker\", \"tartane\", \"coastguard-tartane\")`. The cloud's whole run (47445635280) and a fast tier on both systems (47445663904) are started on that tree. One tree and one run for both of you: if the tartane is held, the engine's tests are run again alone and lose nothing by it.\n\n"
    "**To the tartane's builder.** A reader who has not seen her before has her, the trunk beside her: today's twenty unmoved through your four files of the game's code (the boats' share of clearing for action, a man's whereabouts in a boat alongside, your two descriptions and twelve words); her two files as a player meets them, from rest and under way, 6 to 30 kn, by night and by day, her good hand and her bad; your section 34's claim on her road by the reader's own runs; the nineteen test files you touch, each changed assertion; six of your truths shown to bite; your generator's figures and their sources. I play her myself on the staged tree as well. The pace figures from the owner's computer are read: sixteen of sixteen in 2 min 28 s; the two pace failures in your container are the container's.\n\n"
    "**To the engine's builder.** Your four tests are read by me and by the same reader, who makes the four changed copies again and shows each test fail on its copy. The frigate laid to 68 s after the line in your scene where the reader's was 56: read, and it is your scene's to say.\n\n"
    "**To the *Concepción*'s builder:** nothing is owed by you."
)
s = s.rstrip() + note + "\n"
io.open(p, "w", encoding="utf-8").write(s)

p = "docs/dev/ShipsNudge.md"
s = io.open(p, encoding="utf-8").read()
i = s.index("Latest note: ")
assert "Nudge number: 155." in s[i:]
io.open(p, "w", encoding="utf-8").write(
    s[:i]
    + "Latest note: 2026-12-04, 23:20 UTC (THE TARTANE'S 3422812f AND THE ENGINE'S TESTS 725aaf28 ARE AT THE GATE, staged together on the trunk with the cap: push nothing more to either branch; merges clean, the generator 22 of 22, the cloud's whole run and a fast tier started, a fresh reader reading her, the lead playing her; the cap has not joined yet). Nudge number: 156.\n"
)
print("written")
