**PASS WITH FINDINGS**: all sixteen scenarios are marked where a player chooses them, and nothing about how any of them sails has changed; what is left is an out-of-date report in the tree, and a test that would not notice a new unmarked scenario.

*Read: 5e75b529 against its parent daf81e5d (the hash 4db8d559, "the demonstrations"). OBSERVED means I ran it and saw it; INFERRED means I read it and reasoned.*

## MUST

None.

## SHOULD

1. **The report in this tree says the opposite of the tree.** `docs/design/Report-Demonstrations.md` as staged says `falmouth-to-corunna` "is left unmarked", that fifteen are marked, and that two stay on the Passages shelf. The tree marks sixteen and leaves one. The builder has since corrected it: the branch's tip, 8a95274a, differs from 4db8d559 in this one file, 59 lines added (OBSERVED). *Least mend:* merge 8a95274a instead of 4db8d559.
2. **The new test does not notice a proving scenario with no mark at all.** It holds that head, shelf and line agree with each other. A new region's scenario put on Passages with no mark passes; so does one of the sixteen unmarked in all three places, and so does `naval-cruise` marked in all three (OBSERVED, table below). *Least mend, with no list of names:* also require that the marked scenarios are exactly the files whose head says "not a gate's". Today those are exactly the sixteen (OBSERVED), and `naval-cruise` does not say it. This would catch all three, provided a new file uses the phrase as the others do. It need not hold the merge.

## MAY

1. **The one sentence is harder on some than they deserve.** "Left to her own orders, she may not arrive" is a caution, so it is not untrue, but slow tests sail `spithead`, `mahon`, `tarragona`, `bona` and `the-faro` to their anchorages, and `canaries` and `morocco` to the end of their errands (neither ends at an anchor). All passed here (OBSERVED). One sentence for all is simple; leave it, or keep the last clause for those that ground.
2. **The owner is given a ruling that was the lead's.** The head of `falmouth-to-corunna.yaml`, the comment in `client/harbour-shelves.yaml` and the line in `Design-Harbour.md` all give the owner's word for marking it. The record (nudge 319, fault 190) says the lead ruled it, reading the owner's words as covering it, the owner's to overturn. *Least mend:* say so in `Design-Harbour.md`.
3. **The Passages shelf's own line no longer fits.** "A ship, a sea and a port to make; from the Channel outward" now stands over `naval-cruise` alone, which goes to a station off Ushant. The page uses a shelf's line only when a scenario has none, so no player sees it now (INFERRED, `client/harbour.js`, `scenarioSays`).
4. **The count of 87 slow tests not run leaves out a file.** Eight test files name the regatta, not seven: `tests/test_known_truths.py` does too, with 293 slow tests, and the report says only that truth 7-402 was run from it. The tests that sail these scenarios to their ends are there. I ran those; they pass (question 3).
5. **For the lead's record, not this change.** Fault 190 says "no test sails one to her anchorage". If that is meant of all the scenarios and not only the five, it is wrong: see MAY 1. Several of these files also say "not pinned" of a passage a test now holds.

## The eight questions

**1. Which are marked, and where.** All sixteen, in the file's head and in the line a player reads (OBSERVED in the page): agincourt-sound, azores, biscay-north, biscay-south, bona, canaries, channel-east, falmouth-to-corunna, madeira, mahon, morocco, portugal, spithead, strait, tarragona, the-faro. `naval-cruise` is the only one left on Passages (OBSERVED), and rightly: its file calls itself "the naval cruise", a two-day station with a chase and a letter by cutter, with its numbers pinned in the truths; it does not say it was made for a region, nor "not a gate's".

**2. Nothing changed but the mark.** OBSERVED, two ways.
- *By the diff:* every changed line under `data/` is an added comment, four at the head of each of the sixteen files. No `.orders` file is touched.
- *By loading:* I loaded all 49 scenarios of `data/scenarios/`, the sixteen among them, with the game's `load_scenario` on both trees, wrote out every field of what came back (nested ones too), and compared, with only the folder's own path made neutral. I also compared the plain YAML. No difference in any. The mark is a comment, so nothing had to be set aside.

**3. The ground for not running the 87.** It holds.
- *Sailed on both trees at the scenarios' own seeds with `tools/day_log.py`; each pair of files is the same byte for byte (OBSERVED):*

| Scenario | Hours | Log lines | Digest, both trees |
|---|---|---|---|
| strait | 9 | 474 | 38c4b3ff1bf4c637 |
| falmouth-to-corunna | 5 | 306 | d45bb9901f6fd09c |
| channel-east | 5 | 294 | ec74fd76e6d30660 |
| madeira | 5 | 200 | 1e07ec216acd5ba2 |

  `strait` takes the ground at tick 29,823 on both, as fault 190 says.
- *All 87 slow tests run on this tree: 87 passed* (12 and 75). The long passage and the anchoring in a tideway, which start from `falmouth-to-corunna`, are among them.
- *Beyond the 87:* the truths that sail spithead, mahon, tarragona, bona, the-faro, canaries and morocco, and 7-402: 13 passed.

**4. The shelf.** The harbour page builds both its lists, the game tab's and the scenario maker's, from `client/harbour-shelves.yaml`. A player now sees "Demonstrations" (16) last of the shelves shown, and Passages with one. In both lists exactly sixteen moved, all from Passages; no other scenario changed shelf or line, and no name or file changed (OBSERVED, both trees' pages in Chromium, no page errors). I found no terminal listing: the console and the server take a scenario by its path (INFERRED). A save made on the old tree from `strait` loads on the new one from its checkpoint with the same log digest, and says it was written by another build, as after any change under `data/` (OBSERVED). The save holds no shelf, and the page reads none from its address (INFERRED), so nothing can be lost by the old shelf's name.

**5. The words.** Every line opens "Demonstrations." and gives the scenario's old sentence unchanged. Fifteen then say:

> Made to show the region, not a finished scenario: left to her own orders, she may not arrive.

`falmouth-to-corunna` reads whole:

> Demonstrations. An American schooner from Falmouth round Ushant and across the Bay for Corunna, by your own courses. Made to show a passage across the regions, not a finished scenario: left to her own orders, she may not arrive.

True and plain. For fairness see MAY 1. The maker's list shows only the shelf's name over the scenario's name, so there the shelf is the whole mark.

**6. The test.** See the table. There is no list of the sixteen in the test to drift. The sixteen are written in the heads and in the shelves' file, and the test holds those two together.

**7. What the report does not say.** Nothing else is touched: the shelves' file, the sixteen files, one line in `Design-Harbour.md`, the report and the test. The staged report is itself out of date (SHOULD 1).

**8. Tests run.** `test_harbour`, `test_page_keys` and `test_page_credits` whole, with `--slow` and Chromium: 82 passed, none skipped. Truth 7-402 passed.

## The plants

One at a time, in a scratch copy (all OBSERVED). "The new test" is `test_a_region_s_demonstration_says_so_where_a_player_picks_and_no_other_scenario_does`.

| Plant | Result |
|---|---|
| `strait` unmarked in its head only | Caught by the new test |
| `strait` unmarked in head, shelf and line | **Not caught** |
| `naval-cruise` marked in its head only | Caught by the new test |
| `naval-cruise` marked in head, shelf and line | **Not caught** |
| `strait`'s mark in the file but not in its line | Caught by the new test |
| `strait` marked, but back on Passages | Caught by the new test |
| New region's scenario, no mark, on no shelf | Caught, but by the older `test_the_scenarios_stand_on_their_shelves_and_the_boats_are_no_ship_to_start_in`, and only for having no shelf |
| New region's scenario, no mark, put on Passages | **Not caught** |

For "not caught" I ran the list, shelf and catalogue tests of `test_harbour`, the fast tests of `test_scenarios`, and truth 7-402, not the whole suite. For the caught plants I ran only the shelf and list tests, so others may fail too.

## Not checked

- The whole suite, Windows, or the builder's cloud run; I ran on Linux with Python 3.13.18, not the project's 3.11.
- The other twelve scenarios sailed on both trees (they load the same; seven of them were sailed on this tree by the truths). The four sailed were compared for the hours given, not to their ends.
- Four of fault 190's five groundings; I saw only `strait`'s.
- Whether the new-scenario plants would trip the range or chart audits.
- One thing seen and not followed: with its checkpoint removed, my save replays with the words "parted ... tick 0" on **both** trees, to the same digest. It is therefore not this change's, and may come of how my script made the save.
