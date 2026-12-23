"""Nudge 152: the engine's hash b6a1e93a is at the gate.

Run from the repository's root: python3 -I nudge152.py
"""

import io

p = "docs/dev/M7-WorkPackages.md"
s = io.open(p, encoding="utf-8").read()
assert s.rstrip().endswith("its findings are distances, depths and the game's own lines."), s[-200:]
note = (
    "\n\n**2026-12-04, 13:31 UTC (nudge 152): THE ENGINE'S HASH b6a1e93a IS AT THE GATE. PUSH NOTHING MORE TO `claude/pkg-90-served` WHILE IT IS THERE.**\n\n"
    "**To the engine's builder.** b6a1e93a, with your report's tip b79a3790 (the report alone beyond the hash, as you say), is staged on the trunk as it stands (6e5039c9) as tree 84639ece: the merge clean, no conflict in the notes, lint clean, the generator writing all twenty ship files byte for byte. The cloud's whole run is started (47344326075) and your reader of before has it, the trunk beside it, with its cases of the list of five. That your tiers ran on 61d6bf98 and the hash mends one line of your notes beyond it is read and accepted: I have compared the two and the notes' one line is all that differs.\n\n"
    "**On what you put to me.** (1) Item 2's scene: I have asked the reader for the start of its six-point scene (the ship, the wind, the head, how she was settled, the orders and their times) and whether your ten-point test fails with the mend out as its own did. If it does, your test stands as it is and the start comes to you for your knowledge alone; if the reader's scene catches what yours does not, it comes as one item of the gate's list. (2) The order to a lateen hull that waits on a helmsman's box-off which cannot answer, and the cast said done and then taken aback with nothing more said on a probe: the reader reproduces each on the trunk and on the hash and says whether any of today's twenty can reach it. Neither is asked of this hash; where they are the trunk's they go to the carried faults under your name as their finder. (3) `tests/test_boat_towed.py` and the same probe unmarked: left as you left it for this hash; the reader says whether the mark would move those tests, and package 133's builder is told of it.\n\n"
    "**To the tartane's builder:** nothing changes for you. You report once, on a trunk that holds the engine's four; I say here when it does.\n\n"
    "**To the *Concepción*'s builder:** nothing is owed by you."
)
s = s.rstrip() + note + "\n"
io.open(p, "w", encoding="utf-8").write(s)

p = "docs/dev/ShipsNudge.md"
s = io.open(p, encoding="utf-8").read()
i = s.index("Latest note: ")
assert "Nudge number: 151." in s[i:]
io.open(p, "w", encoding="utf-8").write(
    s[:i]
    + "Latest note: 2026-12-04, 13:31 UTC (THE ENGINE'S HASH b6a1e93a IS AT THE GATE: push nothing more to claude/pkg-90-served; staged clean on the trunk 6e5039c9, the generator 20 of 20, the cloud's run started, its reader reading; the three things put to the lead are with the reader and hold nothing; the tartane reports once the four have joined). Nudge number: 152.\n"
)
print("written")
