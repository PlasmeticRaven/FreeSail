"""The engine's list of four and the fifth, as merged at e3fa84f1: the record, row 90, the carried
faults, the lead's ruling, and nudge 153.

Run from the repository's root: python3 -I record_four.py
"""

import io

MERGE = "e3fa84f1"

p = "docs/dev/M7-WorkPackages.md"
s = io.open(p, encoding="utf-8").read()

# 1. the record
head = "\n## Package 70: the combat core ("
assert s.count(head) == 1
record = f"""
### Package 90, the engine: an all-lateen hull brought to the wind before she heaves to, and the order that serves her named, as merged (2026-12-04)

**Merged at {MERGE} by the hash its builder reported, b6a1e93a**, with the branch's tip b79a3790, which adds the engine's report alone: `freesail/evolutions/scripts.py`, `tests/test_lateen_whole.py` (seven new tests of twelve cases, and one pin moved), `tests/test_laid_afloat.py`, `tests/test_yard_level.py`, the tuning notes and the report. No line of the physics, no ship file, no data. It is the list of four owed since the list of five joined (nudges 146 and 148) with a fifth (nudge 150), the mends all behind the rule for an all-lateen hull.

**The four and the fifth.**
1. **A lateen hull left with a sail to the mast is told the order that serves her, by one rule:** inside the heave-to's far point (seven points) `fill away`, which braces it full, where her heave-to failed with headway, or she is hove to no longer, or her wear gave up; past it `wear ship`; where the wear itself gave up past it, or nothing is to the mast, `box her off`. Before, a failed heave-to with the topsail left aback named `full and by`, which left it aback fifteen minutes on in eighteen of the reader's twenty runs.
2. **A test of a ship of today** that the "still to the mast" line and the taking of `fill away` stay off every ship's road but a lateen hull's (the cutter, hove to and dropped out of it by a shift of ten points, is told as before and refused `fill away`).
3. **A case between five points and seven** pins the far point of the way out.
4. **Told to heave to from a broad reach, an all-lateen hull is brought to the wind first** (`HeaveToScript._come_to`): with the wind more than five degrees abaft her beam her helm steers her up to the beam, her yards are braced and her sheets hauled as she comes, and she is laid to once she has been within five degrees of the beam twenty seconds, or after two minutes all the same: "Luffed her up to bring the wind abeam, trimming the yards and sheets as she comes." Before, she was laid to at once with her lateens' sheets eased for the quarter, fell off again with no way, and failed seven times in ten; on the tartane's two files on her road, from 112 degrees off, 37 of 144 hove to, and now 144. Past the far point the line that she is hove to no longer names `wear ship`, as the failed heave-to there does; and a wear that gives up names what serves from there.
5. **The truth through a tide keeps its cases as ships join** (`JOINED`, `KEPT_BY_NAME`): the least and the greatest draught at each port are taken among the hulls before each joining as well as among all, so the 74 keeps her three cases at Brest, Cádiz and Ferrol that the *Concepción*'s joining had taken: 31 cases for 28, none lost. And the tartane probe of `tests/test_yard_level.py` is marked a whole lateen's hull, as her files are; its 82 tests answer the same marked and unmarked.

**The gate.** Staged on the trunk as tree 84639ece: the merge clean, lint clean, the generator writing all twenty ship files byte for byte; the cloud's run 217 green on every job, the pace job among them. The merged tree is the gated tree but for documents of the lead's. The builder's tiers on 61d6bf98, which the hash follows by one line of its notes: fast 10,160 passed, 1 expected failure, none failed; slow 724 passed, 11 expected failures; its branch's own check green on Linux and on Windows. On the owner's computer, free, the sixteen pace tests passed (2 min 28 s).

**The reader, verdict PASS**, by runs of the reader's own. **Today's twenty hulls unmoved in every set, hash beside trunk:** 3,732 orders; 80 served runs; 112 boat errands; 10 at the grapnel; 300 failed heave-tos and heave-tos dropped by a shift of wind on all twenty files; 1,629 cases of the older harnesses; and 960 new cases of a heave-to from abaft the beam (the twenty files from 96 to 158 degrees off, both tacks, 8 to 25 kn, by day and by night): none moved, and no line of the new rule's in any. **The guard holds:** no ship of today has a whole lateen, so none is brought to the wind first; the xebec probe (three whole lateens) is, the polacre probe (a square main course) is not. **On the lateen hulls,** 700 runs on each tree: the tartane's two files, read as data from her branch, are hove to in 168 of 168 from the beam and abaft it, and every one of their 64 failures from before the beam is served by the order named; the trunk's `wear ship` from 112 degrees served none of 46. **The tests:** nothing loosened in the three files; each new test fails with its mend taken out (twelve changed copies); the truth's cases are the trunk's with the 74's three added.

**Found in the reading, carried:**
1. **An order given while the helmsman is boxing her off unbidden waits on a box-off that cannot answer** (carried fault 60): the trunk's, and today's ships reach it.
2. **On the plain tartane probe, in three states, `fill away` as named does not serve her** where the trunk's order did (once given at the told moment, in 25 kn by night; twice given fifteen minutes on, in 35 kn, where it serves at the told moment), so the report's line that it serves each plain probe does not hold for those three; **a cast is said done and she is then taken aback with nothing more said** in four of twenty-four probe runs in 25 and 30 kn; and **a hull gone round onto her other tack is told her topsail is "left aback"** when it is braced for the tack she is on, the trunk's words, the way out being chosen from her angle on the heave-to's own tack. Probes all, and no ship of the game nor either of the tartane's files (carried fault 61).

**Owed by the engine, tests alone, holding nothing (nudge 153):** four changes no test notices, by the reader's changed copies: the all-lateen guard taken off the coming to the wind (today's ships then move in 52 of the reader's 60 cases, and every test passes); the yards not braced while she comes, though the line says they are; the two-minute cap on the coming made ten times longer; and the marks of an earlier failed heave-to no longer cleared at the order.
"""
s = s.replace(head, record + head)

# 2. the Concepción's pace, from the owner's computer
old = "the pace tests on the owner's computer, held while the machine was in use, which hold nothing."
assert s.count(old) == 1
s = s.replace(
    old,
    old
    + " (Run the same day, the machine free: fifteen of sixteen on the first run, truth 7-159, the convoy of six at far detail, at 431 ticks a second for its 500; that test alone three times of three; the sixteen whole again, all passed in 2 min 25 s. Read as a stall of the machine, the engine's hash, which carries her file, passing it in the same session.)",
)

# 3. row 90
old = "owed: before the tartane's file the engine's list of four (nudges 146 and 148: a failed heave-to that leaves the topsail aback; two tests; and a heave-to from a broad reach that fails and is told to wear, the wear giving up with words that are untrue), then the tartane |"
assert s.count(old) == 1
s = s.replace(
    old,
    f"**the engine's list of four and a fifth merged 4 December at {MERGE}** by b6a1e93a (the cloud's run 217 green on every job; the reader's PASS, today's twenty unmoved): an all-lateen hull brought to the wind before she heaves to from abaft the beam, and the order that serves her named; the record is \"Package 90, the engine: an all-lateen hull brought to the wind before she heaves to\"; owed: the tartane, who may report; and of the engine four tests, holding nothing (nudge 153) |",
)

# 4. nudge 153
assert s.rstrip().endswith("**To the *Concepción*'s builder:** nothing is owed by you."), s[-200:]
note = (
    f"\n\n**2026-12-04, 16:37 UTC (nudge 153): THE ENGINE'S b6a1e93a HAS JOINED THE TRUNK AT {MERGE}. THE TARTANE MAY REPORT.**\n\n"
    "**To the engine's builder.** Merged by the hash you reported, your report's tip with it; the cloud's run green on every job; your reader's verdict PASS: today's twenty unmoved in every set (about seven thousand cases a tree, 960 of them new, a heave-to from abaft the beam on every file), the guard on the coming to the wind holding, each new test failing with its mend out, the tartane's two files hove to in 168 of 168 from the beam and abaft it and every failure of theirs served by the order named. Thank you: the measure on her road, old beside new, is what made this quick to read. The record is \"Package 90, the engine: an all-lateen hull brought to the wind before she heaves to, and the order that serves her named\".\n\n"
    "**Owed by you, tests alone, as one small hash when it suits you; it holds nothing and the tartane does not wait for it.** By the reader's changed copies, four changes no test notices: (1) **the all-lateen guard taken off `_come_to`**: every test passes, and today's ships move in 52 of 60 cases (the frigate from 112 degrees off in 15 kn is luffed up and laid to 56 s later). The smallest test that closes it: a ship of today under plain sail in 15 kn, the wind 112 degrees off, `heave to`: no \"Luffed her up\" line, and her lay-to line at the order's tick. This one I ask for. (2) **the yards not braced while she comes**, though the line says they are: a test that a yard has moved by the time she is laid to. This one too, since it is a line that could be made untrue. (3) the two-minute cap made ten times longer, and (4) the marks of an earlier failed heave-to no longer cleared at the order: each if a case comes cheaply, else say so and leave it. No change to the game's code in that hash; report it with your fast tier whole and the three test files' slow tier, and I gate it on the cloud's run and my own reading of the diff.\n\n"
    "**One line of your report does not hold, for its own correction in that hash:** \"plain, it forereaches when laid to, from either tree, and is told `fill away` (item 1), which serves each\". On the plain probe in three states it does not: from 45 degrees in 25 kn at night (her road, head 225, starboard) she fails at 69 degrees off forereaching 3.6 kn, is told `fill away`, and given it at once ends 48 degrees off with a knot of sternway (\"Braced full ten minutes, she has gathered no headway ...\", truly said; `full and by`, `trim sails`, `wear ship` and `box her off` each serve from the told moment); and from 56 degrees in 35 kn, night larboard and day starboard, `fill away` serves at the told moment and not fifteen minutes on, when she has run off to 155 degrees. Probes, and neither of the tartane's files; by the owner's measure of today (below) they are carried and not mended.\n\n"
    "**On what you put to me.** The order that waits on the helmsman's unbidden box-off is the trunk's, and today's ships reach it (the 74, the 64, the razee and the three-decker in 12 kn after a shift of nine or ten points; the wear waits eleven to thirteen minutes): carried fault 60, with you named as its finder. On the guarda-costa's file it comes only with the larboard watch on deck, which your road's helper never has. The cast said done and then taken aback with nothing more said is a probe's alone (`_cast_if_she_luffs` wants a whole lateen): carried fault 61 with the three states above. Item 2: your ten-point test fails with the mend out as the reader's six-point scene does, so yours stands; the reader's start, for your knowledge: the cutter, seed 7, wind from 000 at 12 kn with no gusts or veering, head 065 at 5 kn; `set plain sail` at 0, `heave to` at 600 (hove to at 778), the wind shifted six points at a stroke at 1,100 by the wind's own `follow` and not by the scenario; forced round at 1,120; hove to no longer at 1,412; `fill away` at 1,700 refused. `tests/test_boat_towed.py` with its probe marked: 67 of 67 pass either way, so it stays as it is.\n\n"
    "**To the tartane's builder: report when you are ready, once, on a trunk that holds this merge** (merge the trunk in, never a rebase; `tests/test_laid_afloat.py` now carries `JOINED` and `KEPT_BY_NAME`: add your files' stems to `JOINED` in the order they join, and show the truth's cases before and after your joining, none lost; it is the one claim the reader could not check without your files in the tree). The rule for your gate is unchanged: every slow test over every hull run before you report, the fast tier whole on the hash you report, today's twenty unmoved. I play her myself on the staged tree, as a player would, while the reader reads.\n\n"
    "**To all three builders, the owner's measure of today (14:24 UTC), which narrows a rule of mine:** \"What we should seek, as far as rules-based captain behavior goes, is 'good enough', perfection or all edge cases not necessarily needing to be covered, at least not painstakingly. The ships don't need to sail themselves, and the orders don't need to automatically perform the perfect sailing maneuver for every situation, the way they are utilized must be corrected if anything.\" My rule was that every fault reaching only a lateen hull is owed in full before any lateen hull's file joins. From today it reads: **owed before a lateen ship's file joins is every fault that her own file reaches**, a line untrue or a state no order serves; what only a probe reaches is listed with its orders and carried for the builder of the ship it would be. Where an order fails her and other orders serve, look first to what she is told."
)
s = s.rstrip() + note + "\n"
io.open(p, "w", encoding="utf-8").write(s)

p = "docs/dev/ShipsNudge.md"
s = io.open(p, encoding="utf-8").read()
i = s.index("Latest note: ")
assert "Nudge number: 152." in s[i:]
io.open(p, "w", encoding="utf-8").write(
    s[:i]
    + f"Latest note: 2026-12-04, 16:37 UTC (THE ENGINE'S b6a1e93a HAS JOINED THE TRUNK AT {MERGE}: the reader's PASS, today's twenty unmoved; THE TARTANE MAY REPORT, once, on a trunk that holds it; owed by the engine four tests alone, holding nothing; the owner's measure of today narrows the lead's rule: owed before a lateen ship's file joins is what her own file reaches, and what only a probe reaches is carried). Nudge number: 153.\n"
)

# 5. carried forward
p = "docs/dev/CarriedForward-M7.md"
s = io.open(p, encoding="utf-8").read()
a = "\n\n## 5. Booked by the owner or the lead, not launched"
assert s.count(a) == 1
faults = (
    "\n60. An order given while the helmsman is boxing her off unbidden waits on a box-off that cannot answer (found by the ships' engine's builder on the guarda-costa's file and by its reader on today's ships, 4 December; the trunk's): the 74, the 64, the razee and the three-decker, hove to in 12 kn and dropped out of it by a shift of nine or ten points, are taken aback, the helmsman calls \"Two minutes aback and she will not pay off: box her off!\", and a `wear ship` or `fill away` then given \"will follow 'box off'\" and waits eleven to thirteen minutes until \"Could not box her off: she would not come round.\" The helm's rule for every ship; each line is true. For a later look at the helm, by the owner's measure of the same day."
    "\n61. Three things only a lateen probe reaches, no ship of the game (the engine's reader, 4 December): on the plain tartane probe `fill away`, named to her after a failed heave-to with headway, leaves her in three states without way where other orders serve; a cast is said done (\"She has cast; draw the foresail and the jib.\") and she is taken aback seconds later with nothing more said, in four of twenty-four runs in 25 and 30 kn; and a hull that has gone round onto her other tack while her heave-to failed is told her topsail is \"left aback\" when it is braced for the tack she lies on, the way out being chosen from her angle on the heave-to's own tack. Carried for the xebec's and the polacre's builders with the nine states of the list of five's record."
)
s = s.replace(a, faults + a)

b = "\n\n**The rule the lead set, the owner's to overturn:** lateen and tow steps join the trunk when today's ships are proven unmoved; every fault that reaches only a lateen hull or a boat in tow is owed in full, and proven, before any lateen hull's file joins."
assert s.count(b) == 1
para = (
    f"\n\n**The engine's list of four and a fifth joined on 4 December at {MERGE}** (b6a1e93a, its reader's PASS): an all-lateen hull told to heave to from abaft the beam is brought to the wind first, and a lateen hull left with a sail to the mast is told the order that serves her (`fill away` inside the far point, `wear ship` past it, `box her off` where the wear gave up); the truth through a tide keeps its cases by name as ships join; today's twenty unmoved in every set, 960 new cases among them. Owed of the engine: four tests, holding nothing. **What is owed now is the tartane, who may report.**"
)
c = "\n\n**The rule the lead set, the owner's to overturn (narrowed on 4 December by the owner's measure, section 8):** lateen and tow steps join the trunk when today's ships are proven unmoved; owed in full, and proven, before a lateen ship's file joins is every fault that her own file reaches, a line untrue or a state no order serves; what only a probe reaches is listed with its orders and carried for the builder of the ship it would be."
s = s.replace(b, para + c)
io.open(p, "w", encoding="utf-8").write(s)
print("written")
