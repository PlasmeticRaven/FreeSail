"""Package 133: the 27 seeds, the tie and the lead's rulings of 18:05 UTC, 4 December; fault 62.

Run from the repository's root: python3 -I carried_tie.py
"""

import io

p = "docs/dev/CarriedForward-M7.md"
s = io.open(p, encoding="utf-8").read()

# fault 56: the wider seeds
old = "So each trial at its one seed measures chance as much as handling."
assert s.count(old) == 1
s = s.replace(
    old,
    old
    + " Measured again the same day at twenty-seven seeds, the trunk alone: aground on fifteen days of twenty-seven in the station's gale, eleven of them before her captain's helm has made any choice the package touches, and on nine of twenty-seven on the lee shore.",
)

a = "\n\n## 5. Booked by the owner or the lead, not launched"
assert s.count(a) == 1
fault = (
    "\n62. The helm wears a ship that has sternway on her (found by package 133's builder in the gale's seeds, 4 December; the trunk's): its test of the way to wear is her speed through the water, drift and sternway with it, so a frigate that has lost her way kept by the wind in thirty knots is put to wearing for fifteen minutes with all hands, her topsails' setting belayed, and ends \"Could not wear: she would not come round.\" The captains', with the gale's seeds (fault 56)."
)
s = s.replace(a, fault + a)

b = "\n\n## 8. Waiting on a decision of the owner's"
assert s.count(b) == 1
ruling = (
    "\n\n- Package 133, the lead's rulings of 4 December, 18:05 UTC, on the wider seeds, each the owner's to overturn (the owner was told the same hour). **The seeds went against the build as it stood:** at twenty-seven seeds the frigate took the ground on twenty days in the station's gale for the trunk's fifteen, five days where the trunk keeps her off and none the other way; on the lee shore ten for nine, four days against three. The cause, read line by line at two seeds: filling away from lying to with her topsails going up, she is given a course across the wind; held full and by under that sail in thirty knots she loses her way within the minute, and at her captain's next order the helm, being the trunk's again for a ship with no way, wears a ship that has sternway on her (fault 62), fifteen minutes with all hands. **The tie, taken:** the helm's hold acts only where the watch has braced her yards for the course in this making of sail, and the recovery from a missed tack only for a tack given by the release of such a hold; everywhere else the helm is the trunk's. In a gale the watch's bracing never acts, so with the tie both trials are the trunk's days at all twenty-seven seeds (the same fifteen and nine, no day ending otherwise), and in a working breeze the cruise keeps every figure the build gave it (one passage worse than the trunk and eight better; the 74, the 64 and the three-decker tacking where they missed stays). Its cost: a ship the watch has not braced is not held, and has the trunk's helm with the trunk's faults. **With it:** the watch's own bracing for the course goes with the sail whose setting ordered it, before sail not begun (so the brig is held with none of her sail belayed, and the merchant brig's yards are round in ten minutes where the narrowed order of work had left her main yard square for fifty-five); `lie a-try`, which this package made belay sail not begun, waits at its turn for the topsail it left to be set, where it had failed for want of it; the 74 replacing a topmast under the game's captain is nine minutes later with her spar's work for a tack that takes her onto her course where the trunk's left it astern, a named exception, the test's three hours moved by that measured shift and no more; the heave-to of a ship with no head sail is not built though measured to move nothing (fault 59)."
)
s = s.replace(b, ruling + b)

old = "**Kept by the owner the same day,** with a measure that stands for all such work:"
assert s.count(old) == 1
s = s.replace(
    old,
    "**Kept by the owner the same day** (and, the wider seeds having come in all the same and gone against the build, tied by the lead that evening so that the gale's days are the trunk's: section 7), with a measure that stands for all such work:",
)
io.open(p, "w", encoding="utf-8").write(s)
print("written")
