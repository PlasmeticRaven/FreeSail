"""Write package 125's record, row, carried list and nudge after its merge commit.
usage (from /home/user/FreeSail): python3 -I apply125.py <merge short hash> <run number> "<YYYY-MM-DD, HH:MM UTC>" <nudge number>"""
import sys
M, RUN, WHEN, N = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
p = 'docs/dev/M7-WorkPackages.md'
s = open(p).read()
rec = f"""### Package 125: the moment of the haul, a failed tack's words, and the jib she cannot be held without, as merged (2026-11-28)

**Merged at {M} by the hash its builder reported, 742ac517, its fifth.** Booked from the *Diana*'s measuring, placed by the owner in milestone 8's mending step and launched at his word of 24 November. Five passes: the first hash was not passed on four findings; the second answered three and left rule A for the lead; the third brought A as a habit of the ship and was not passed on the kept jib of a player's ship; the fourth answered that and was not passed on the words of a take-in that waits; the fifth is this.

**What it does.**
- **A, the moment of the haul, a habit of the ship said in her file** (`ship.slack_in_stays`, default false; the lead's ruling of 27 November, built for every ship first and found to move today's ships in gusts): a ship whose file says she is slack in stays hauls her after yards with the wind ahead once her way is under two fifths of what she had at "helm's a-lee" (Luce 1884, p. 417, gives both moments in one sentence); every other ship hauls at the point as before. **No ship file of today's sets it, so it moves no ship**; her reading says it of a ship that has it. The *Diana*'s builder sets it for her through her generator and measures her again.
- **C, a failed tack's words:** a tack that ends by its timeout with her lying on her old tack is "Missed stays: she came through the wind and fell back on her old tack." (or "she lies in irons, her head in the wind."), urgent, with a missed stay's recovery, where the trunk said "Tacked; braced up on" whatever tack she lay on.
- **D, the jib she cannot be held without:** `shorten sail` leaves a jib on her when her helm would not hold her without it, and says so ("The jib is left on her: she gripes, and her helm will not hold her without it. It is carried at its limit: the next 'shorten sail' takes it in, or 'take in the jib'."); its strain line names the order. The game's own captain takes a kept jib in at its first strain. **On a ship whose captain does not command (a player's, or a model at his station) the order sees its kept jib through** (the lead's ruling of 28 November): the hands take it in at its first dire line, "Taking in the jib before it goes: she will gripe without it.", or "The jib is to be taken in before it goes" while the work waits for hands, and it is watched until it is in or is the player's again (`set the jib` makes it his).
- **E, the captain and a straining topgallant yard, was built, measured and taken out** (unsafe in the lee-shore trial; kept on the builder's branch at 28375be).
- B, the merchant brig and the bilander who "never tack": closed with nothing built: with their sail set and one trim they come round 12 and 14 times of 15; under the truths' settle their tack waits behind their small watch still setting sail.

**What moves on today's ships, measured by the reader on all nineteen files old beside new:** in gusts 28 of 1,596 tack cells (C 12: the brig 8 and the merchant brig 4 in 20 knots, each truly lying on her old tack; D 16: the brig, the corvette, the frigate in 25 knots, the hermaphrodite brig, the razee), she comes round 838 times against 829, **nine tacks gained and none lost**; steady 16 of 684 (C 7, D 9), 360 against 354; A in no cell. In a rising wind as a player's ship, 171 cells: blown-out jibs cell by cell the trunk's, no kept jib lost. **The *Diana*:** shortened in 25 knots she keeps her jib and stays three times of three where she stayed once; three of her pins moved for it, old beside new, read by the reader as fair. **Package 126's truth 7-779-b**, re-measured in all its cells: the brig in twenty rising to thirty-eight on seed 3 leaves its declared exceptions (against the captain before package 126 she is better on every count; **against the trunk's own tree before this package she makes 3.0 nm less way and is taken aback once more, and is brought to 867 s sooner: a trade the lead accepted and told the owner of**); the frigate's seed 3 stays, its words true; the truth's "trunk" is said to be the captain before package 126 on today's tree, rule D in it, with a new slow truth pinning that.

**The gate.** The fifth hash staged again on the trunk after package 90's fourth pass joined (the two share four engine files; they merged without conflict in code; the tuning notes kept both sections): the cloud's run {RUN} green on lint, the browser plans and all six slow shards on the combined tree 38507bce, which is the merged tree but for the lead's documents. The reader's last read, verdict PASS for the hash alone in full and for the combined tree on a sample (seven ships' gusty matrix, the hour cells, the cases where the two changes meet): the waiting case and a take-in belayed second for second, three mutants killed, `tests/test_mends_126.py` whole with its slow cases, 46 passed. The physics changed in words alone (`physics/strain.py`, a kept jib's line).

**Left, small, carried as fault 31:** lying a-try with `box her off` given and a jib kept, the hands' take-in waits behind `lie a-try` (the jib past its dire line some twelve minutes, not lost, the words true); the strain line still says "take in the jib" when that order is already given; and a leftover "The jib is in the gear; there is nothing to take in." once she lies a-try. **Also left, the builder's own findings:** the runner queues an all-hands tack behind the watch's work of setting sail; the cutter's and the schooners' "Tacked" after a box-off is true and the false line is the box-off's (fault 23).

"""
a = "## Package 70: the combat core ("
assert s.count(a) == 1
s = s.replace(a, rec + a)
L = s.split('\n')
i = [k for k, x in enumerate(L) if x.startswith('| 125 |')]
assert len(i) == 1
r = L[i[0]].rstrip(); assert r.endswith('|')
L[i[0]] = r[:-1].rstrip() + f"; **MERGED 2026-11-28 at {M}** by the hash 742ac517, its fifth (the cloud's run {RUN} green on the tree that also holds package 90's fourth pass; its reader's pass); the record is \"Package 125\" |"
s = '\n'.join(L).rstrip('\n')
note = f"""

**{WHEN} (nudge {N}): PACKAGE 125 IS ON THE TRUNK at {M}: THE *DIANA*'S KEY IS `slack_in_stays`.** In a ship file, `ship: slack_in_stays: true` (a boolean; default false; refused if not true or false; left out of the pickle while false): her people haul the after yards with the wind ahead once her way is under two fifths of what she had at "helm's a-lee" (`TackScript._time_to_haul`, `HAUL_WAY_FRACTION`), and her ship reading says "She is slack in stays: ...". No file of today's sets it. **Yours, through her generator:** set it for her if her measure wants it, and measure again what you hold owed: her helm and `clr_x_m`, truth D to its first band if she holds it, truth E's counts, her topgallant yards in a rising wind. **What package 125 already moved of hers, for you to read:** rule D (a jib left on her by `shorten sail` when her helm will not hold her without it) leaves her jib on her at 25 knots, and she stays three times of three where she stayed once; three pins in `tests/test_diana.py` moved for it, old beside new in the tuning notes under package 125's heading (`_gripes_without_her_jib` now takes the jib in by the player's order; `_with_her_jib_set_again_she_stays` takes it in first; new `_her_jib_is_left_on_her_and_she_stays`); at 292.5 with the jib taken in she lies 62 degrees off at 4.9 kn and misses stays. **Also noted of her by my readers:** she will not heave to in 30 knots under plain sail. **Merge the trunk before any hash of yours that touches `evolutions/scripts.py`, `evolutions/runner.py`, `orders/storm.py` or `physics/strain.py`:** the served step among them."""
s = s + note + '\n'
open(p, 'w').write(s)
q = 'docs/dev/ShipsNudge.md'
t = open(q).read()
i = t.index('Latest note:')
t = t[:i] + f"Latest note: {WHEN} (PACKAGE 125 IS ON THE TRUNK at {M}: the Diana's key is `slack_in_stays`, yours to set through her generator and measure; what rule D already moved of hers; merge the trunk before the served step's hash). Nudge number: {N}.\n"
open(q, 'w').write(t)
p = 'docs/dev/CarriedForward-M7.md'
s = open(p).read()
a = "package 125 takes 2 and 11;"
assert s.count(a) == 1
s = s.replace(a, f"package 125 (**merged 28 November at {M}**) mended 2 and closed 11 with nothing built (with their sail set and one trim the merchant brig and the bilander come round 12 and 14 times of 15; under the truths' settle their tack waits behind a small watch still setting sail);")
a = "30. A tack's time does not grow with a ship's size and mass as it should"
i = s.index(a); j = s.index("\n", i)
add = "\n31. Three small lines where a kept jib meets `lie a-try` with `box her off` given (package 125's last read, 28 November): the hands' take-in of the kept jib waits behind `lie a-try`, the jib standing past its dire line some twelve minutes (not lost; the words true); the strain line still says \"take in the jib\" when that order is already given; and once she lies a-try the queued take-in says \"The jib is in the gear; there is nothing to take in.\" With them, package 125's own finding that the runner queues an all-hands tack behind the watch's work of setting sail. For the later package of handling."
s = s[:j] + add + s[j:]
a = "## 8. Waiting on a decision of the owner's"
assert s.count(a) == 1
add = f"""- Package 125 (merged at {M}): the moment of the haul is a habit of the ship said in her file (`slack_in_stays`, default false), no file of today's setting it. On a ship whose captain does not command, the order `shorten sail` sees the jib it left on her through: the hands take it in at its first dire line and say so, and it is watched until it is in. In package 126's spar trial the brig on one seed makes 3.0 nm less way and is taken aback once more than on the trunk's own tree, and is brought to some fourteen minutes sooner: accepted as a trade and told to the owner on 28 November.

"""
s = s.replace(a, add + a)
open(p, 'w').write(s)
print("applied")
