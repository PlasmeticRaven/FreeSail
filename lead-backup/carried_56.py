"""Carried faults 56 to 58, the rulings of 14:17 UTC 4 December on package 133, and the owner's point.

Run from the repository's root: python3 -I carried_56.py
"""

import io

p = "docs/dev/CarriedForward-M7.md"
s = io.open(p, encoding="utf-8").read()

a = "\n\n## 5. Booked by the owner or the lead, not launched"
assert s.count(a) == 1
faults = (
    "\n56. The game's captain puts the frigate ashore in the station's gale at four seeds of seven (found by package 133's builder, 4 December, on the trunk with nothing of the package's in it): the trial `test_in_a_gale_with_sea_room_she_heaves_to_and_claws_off_a_lee_shore_by_turns` is pinned at one seed, where she keeps off; with the seed alone changed she takes the ground at 10,598, 17,554, 54,526 and 58,187 s of the twenty hours, and in the lee-shore trial at one seed of seven. So each trial at its one seed measures chance as much as handling. The captains'; for the world that moves, as its first measure, and for package 128's third step, which is to pin over several seeds how many days she takes the ground, her least distance off the land, and that every tack ordered near the land stays or is recovered."
    "\n57. A privateer's stale chase is never given up while her chase comes within her engaging mile (the same builder, the trade's stranger trial): package 88's rule clears the chase's log whenever she is within `engage_nm`, so on package 133's build, where the convoy's ship sets her fore staysail a second sooner and the days part, the privateer closes to a mile four times and holds her fifty-five miles for the trunk's seventeen, nothing fired and nothing lost. The captains', with fault 55."
    "\n58. A course the helm held for want of way is given while a wreck is being cleared (the same builder, on the trunk): the helm's all-hands manoeuvre takes the hands from the clearing. Package 133 keeps its own hold from doing so; the trunk's older path is left as it is, declared."
)
s = s.replace(a, faults + a)

b = "\n\n## 8. Waiting on a decision of the owner's"
assert s.count(b) == 1
ruling = (
    "\n\n- Package 133, the lead's rulings of 4 December, 14:17 UTC, on its builder's measures of the narrowed order of work, each the owner's to overturn: the braces are manned before sail not begun only when a manoeuvre ordered after them waits on the same yards, every other brace-up or trim keeping its turn (measured: the readers' list of ships left worse goes back to the trunk's, and faults 29 and 31d keep their mends to the second); the helm's hold and its recovery from a missed tack are off a ship with no way on her (the two schooners go back to the trunk's helm; one passage worse than the trunk and eight better, for three and six without it); a truth's one-sided bound is re-measured in the proportion first used, old beside new, with the fault's own statement, never taken aback, pinned first; the heave-to of a ship with no head sail set is measured in its narrowest form before it is built, and is carried to the captains' if it moves a line of either gale trial; the trade's stranger held longer by the privateer is a declared difference (fault 57)."
)
s = s.replace(b, ruling + b)

c = "\n- The period's trim costing speed close-hauled (fault 45)"
assert s.count(c) == 1
point = (
    "\n- **Package 133, whether its three helm rules stay** (put to the owner on 4 December): a ship given a course across the wind while she is making sail is braced for it by the watch, held full and by until her sail is made, and worn if the tack then misses. Its builder shows the three stand or fall together. Kept, in a working breeze seven hulls that missed stays in a cruise's first ten minutes now tack cleanly and the privateer schooner and the 64 make their speed at the hour; taken out, those go back to the trunk's or worse. Against keeping them: in the two gale trials under the game's captain at seven seeds each, the frigate takes the ground on two days where the trunk keeps her off and on none the other way (the trunk's own captain loses her on five of the fourteen: fault 56). The lead's view and the builder's: keep them. Twenty more seeds of both trials are being measured on the trunk and on the build so that chance can be told from harm; the owner may rule at once or wait for them."
)
s = s.replace(c, point + c)
io.open(p, "w", encoding="utf-8").write(s)
print("written")
