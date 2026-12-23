"""The owner's word of 14:24 UTC, 4 December: the three helm rules of package 133 stay; good enough.

Run from the repository's root: python3 -I owner_keep.py
"""

import io

WORDS = (
    '"Agreed on keeping them, generally. What we should seek, as far as rules-based captain '
    "behavior goes, is 'good enough', perfection or all edge cases not necessarily needing to be "
    "covered, at least not painstakingly. The ships don't need to sail themselves, and the orders "
    "don't need to automatically perform the perfect sailing maneuver for every situation, the way "
    'they are utilized must be corrected if anything."'
)

p = "docs/dev/M7-WorkPackages.md"
s = io.open(p, encoding="utf-8").read()
old = "after a tack of her captain's missed stays; never the player's own `tack ship` |"
assert s.count(old) == 1
new = (
    "after a tack of her captain's missed stays; never the player's own `tack ship`; that carrying "
    "failed the condition by measure and is not built. **The three helm rules kept by the owner on "
    "4 December** (the bracing for a course across the wind, the hold while sail is making, the "
    "recovery from the helm's own missed tack: one piece, by its builder's measure), the builder's "
    "fourteen seed-days of the two gale trials before the owner: " + WORDS + " So the builder "
    "lists and does not mend what else the captain or the helm could do better, and no wider "
    "seeds are asked of it |"
)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)

p = "docs/dev/CarriedForward-M7.md"
s = io.open(p, encoding="utf-8").read()

a = "\n\n## 5. Booked by the owner or the lead, not launched"
assert s.count(a) == 1
fault = (
    "\n59. A ship with no head sail set will not heave to with way on her (found by package 133's builder, 4 December; not physics): the merchant brig under her two topsails, told `heave to` at 3.2 kn, has her helm put a-lee at the order with nothing forward to check her, passes head to wind in two and a half minutes with sternway and falls off on the other tack with her fore topsail aback (\"she would not lie to\"). By orders she is served: `back the main topsail` with the helm as she goes takes her way off in five minutes, and `heave to` then answers. Not built, by the owner's measure of the same day (section 8): it is the use of the order that wants correcting, in the manual or in the line she is told, not the order made to do it all."
)
s = s.replace(a, fault + a)

old = "Twenty more seeds of both trials are being measured on the trunk and on the build so that chance can be told from harm; the owner may rule at once or wait for them."
assert s.count(old) == 1
new = (
    "**Kept by the owner the same day,** with a measure that stands for all such work: " + WORDS
    + " The wider seeds are not asked of the package; they are for package 128's third step and the captains' own work (fault 56). The lead reads the owner's measure so: the rules-based captain and the helm are mended where a pinned gate shows a ship left worse or a line untrue, and otherwise what they could do better is listed and carried, not perfected; where an order fails a ship that other orders serve, the first mend looked for is in what the player is told."
)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
print("written")
