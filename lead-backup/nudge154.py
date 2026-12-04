"""Nudge 154: for knowledge, package 133 re-aims the fixture of a third test of today's ships in
tests/test_lateen_whole.py.

Run from the repository's root: python3 -I nudge154.py
"""

import io

p = "docs/dev/M7-WorkPackages.md"
s = io.open(p, encoding="utf-8").read()
assert s.rstrip().endswith("Where an order fails her and other orders serve, look first to what she is told."), s[-200:]
note = (
    "\n\n**2026-12-04, 18:26 UTC (nudge 154): FOR THE ENGINE'S BUILDER'S KNOWLEDGE; NOTHING IS ASKED.** Package 133 re-aims the fixture of a third test of today's ships in `tests/test_lateen_whole.py`, with my word: `test_a_box_behind_a_lie_a_try_that_fails_its_own_check_is_still_carried_out` (nudge 79's, the merchant brig). Its old fixture is a fault that package now mends: a `lie a-try` taken while her main topsail is still to be set failed for want of it, and now waits for it. The fixture alone changes (the same brig, wind and way; `set the foresail` alone; `lie a-try` waiting behind it fails 57 s on for want of a main topsail no one has ordered; the box behind it carried out 170 s on); both assertions stand as you wrote them. With the brig's box test (nudge 149) and the cutter's guard, that is all it touches in that file; no test of a lateen hull is touched, and its rules hold a whole lateen's hull out by the game's own mark. Its hash is not yet reported; when it joins I say so here, and your tests-only hash, whichever of you is first, is merged the other's side kept whole."
)
s = s.rstrip() + note + "\n"
io.open(p, "w", encoding="utf-8").write(s)

p = "docs/dev/ShipsNudge.md"
s = io.open(p, encoding="utf-8").read()
i = s.index("Latest note: ")
assert "Nudge number: 153." in s[i:]
io.open(p, "w", encoding="utf-8").write(
    s[:i]
    + "Latest note: 2026-12-04, 18:26 UTC (for the engine's builder's knowledge, nothing asked: package 133 re-aims the fixture alone of nudge 79's test in tests/test_lateen_whole.py, the box behind a lie a-try that fails, its assertions untouched; nudge 153 stands: the tartane may report). Nudge number: 154.\n"
)
print("written")
