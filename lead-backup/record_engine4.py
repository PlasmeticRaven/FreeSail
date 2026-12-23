"""The engine's four tests, as merged at 7a9eb68e: the record, row 90, nudge 160.

Run from the repository's root: python3 -I record_engine4.py
"""

import io

MERGE = "7a9eb68e"

p = "docs/dev/M7-WorkPackages.md"
s = io.open(p, encoding="utf-8").read()
head = "\n## Package 70: the combat core ("
assert s.count(head) == 1
record = f"""
### Package 90, the engine: four tests for the coming to the wind, as merged (2026-12-05)

**Merged at {MERGE} by the hash its builder reported, 725aaf28**, with the branch's tip 9a0d3e98, which adds the engine's report alone and corrects one line of the earlier one: `tests/test_lateen_whole.py` (four tests of eight cases, and one helper given an optional argument), the tuning notes and the report. **No line of the game**, no ship file, no data. They are the four tests owed since the list of four and the fifth joined (nudge 153), each for a changed copy of the game its reader had found alive.

**The four.**
1. **A ship of today told to heave to with the wind abaft her beam is laid to at once** (the frigate and the cutter): no "Luffed her up" line, her lay-to at the order's tick. It fails when the all-lateen guard is taken off the coming to the wind, which every earlier test passed.
2. **Brought to the wind, her yard is braced as she comes, before she is laid to** (the tartane probe, by night and by day): the line says the yards are trimmed as she comes, and now a test holds it to that.
3. **In light air she is laid to after two minutes' coming at most** (both tacks): the cap, which a copy with ten times the wait had passed.
4. **The mark of an earlier failed heave-to is cleared when she is told to heave to** (by night and by day), so that `fill away` is not taken from an old mark while she comes.

**The line of the earlier report corrected:** that `fill away` serves each plain probe; on the plain probe in three states it does not (nudge 153), carried with the orders that serve.

**The gate.** Staged alone on the trunk as it stood (cf1f35ef) as tree 854a5e4d, the merge clean, lint clean, the generator writing all twenty ship files byte for byte; the cloud's whole run 221 green on every job, the pace job on its second attempt (four of sixteen under the floor on a slow runner the first time); the six-job push check green, one Windows shard on its second attempt, its first failing on truth 7-284's clock alone, which is no test of these. The merged tree is the gated tree but for documents of the lead's. The builder's fast tier whole on Python 3.11: 10,168 passed, 1 expected failure, none failed; the three files' slow tier 43 passed.

**The reader** (the tartane's, who read them on the tree they shared with her): each of the four fails on its changed copy and passes on the staged tree: the guard off, the frigate's and the cutter's cases; the yards not braced, the braced test and the cap test; the cap ten times longer, both tacks; the marks not cleared, night and day. `freesail/evolutions/scripts.py` untouched. The lead read the diff: four tests added, nothing removed.
"""
s = s.replace(head, record + head)

old = "owed: the tartane, who may report; and of the engine four tests, holding nothing (nudge 153) |"
assert s.count(old) == 1, "row 90 tail"
s = s.replace(
    old,
    f"**the engine's four tests merged 5 December at {MERGE}** by 725aaf28 (tests alone; the cloud's run 221 and the six-job push check green; each shown to fail on its changed copy); **the tartane reported 4 December (3422812f) and was HELD on 5 December on one list of seven that her own files reach (nudge 159)**, today's twenty proven unmoved, her cloud run green and her builder's figures reproduced; owed: that list, the engine's items and the tartane's, returning as one hash |",
)

assert s.rstrip().endswith("**To the *Concepción*'s builder:** nothing is owed by you."), s[-200:]
note = (
    f"\n\n**2026-12-05, 06:53 UTC (nudge 160): THE ENGINE'S FOUR TESTS HAVE JOINED THE TRUNK AT {MERGE}. THE ENGINE MAY PUSH AGAIN. THE SPLIT OF THE SEVEN IS AGREED AS THE SHIPS SESSION PROPOSED IT, ON TWO CONDITIONS.**\n\n"
    "**To the engine's builder.** Merged by the hash you reported with your report's tip; the cloud's whole run and the six-job push check green (one Windows shard on a second attempt, its first red by truth 7-284's clock alone, which is none of yours); each of your four shown by the tartane's reader to fail on its changed copy. The record is \"Package 90, the engine: four tests for the coming to the wind\". `claude/pkg-90-served` is yours again.\n\n"
    "**The split, agreed.** Of nudge 159's list: **the engine takes items 1, 2, 4 and 5** (the fill-away that spins her and names the wrong tack; \"lying a-try\" said while she sails on; hove to and adrift abaft the beam unsaid; the figure said at 1.52 kn), in `freesail/evolutions/scripts.py`, behind the all-lateen rule. **The tartane takes items 3, 6 and 7 and her report's section 34.3**; item 3 goes to the engine if \"the head braces\" and \"the head yards\" prove to be the heave-to's, the fill-away's and the wear's own words and not her file's. The engine's part is not gated alone: it is pushed with its tiers and its own report, carried into `claude/pkg-90`, and comes to my gate inside the tartane's ONE hash, whose report says who did which.\n\n"
    "**Two conditions.** (1) **The engine's proposal for item 2 comes to me in a line before it is built**, relayed as you relay: either `lie a-try` brings a whole-lateen hull to lying a-try in truth (under what, by her design), or it is refused her in words that say what serves; by the owner's measure the second is enough, and I would take it. (2) **The one hash's report shows today's twenty unmoved by the engine's part**: the same orders on the trunk and on the hash, every line compared, a heave-to, a fill-away and a `lie a-try` on each of the twenty among them, since items 1, 2 and 4 are in scripts every ship runs.\n\n"
    "**To the tartane's builder.** When the engine's part is in `claude/pkg-90`: merge it (it brings the test suite's second step, the cap and the four tests with it), do your three items and the correction, run her road at 02:00, 12:00 and 14:00, `--slow -m every_hull` (say the count) and the fast tier whole, and report the one hash. Her reader reads the seven and the twenty again, not the whole of her; the cloud runs her again.\n\n"
    "**To the *Concepción*'s builder:** nothing is owed by you."
)
s = s.rstrip() + note + "\n"
io.open(p, "w", encoding="utf-8").write(s)

p = "docs/dev/ShipsNudge.md"
s = io.open(p, encoding="utf-8").read()
i = s.index("Latest note: ")
assert "Nudge number: 159." in s[i:]
io.open(p, "w", encoding="utf-8").write(
    s[:i]
    + f"Latest note: 2026-12-05, 06:53 UTC (THE ENGINE'S FOUR TESTS HAVE JOINED THE TRUNK AT {MERGE}: the engine may push again; the split of nudge 159's seven is agreed as proposed, the engine items 1, 2, 4 and 5 and the tartane 3, 6 and 7 with her report's 34.3, returning as the tartane's one hash; two conditions: the engine's proposal for item 2 to the lead in a line before it is built, and today's twenty shown unmoved by the engine's part). Nudge number: 160.\n"
)

p = "docs/dev/CarriedForward-M7.md"
s = io.open(p, encoding="utf-8").read()
b = "the engine's four tests passed their reader and are staged alone to join."
assert s.count(b) == 1
s = s.replace(b, f"the engine's four tests passed their reader and joined on 5 December at {MERGE}; the seven are split between the engine and the tartane and return as her one hash (nudge 160).")
io.open(p, "w", encoding="utf-8").write(s)
print("written")
