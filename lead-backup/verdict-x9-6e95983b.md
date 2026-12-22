FAIL as it stands, on one narrow must: X-9 cures the owner's fault and changes no physics, but the new line to a ship going astern promises "fills her" for orders that do not fill her in two states I sailed.

OBSERVED = I ran it and saw it. READ = read in the code. INFERRED = reasoned from what I read.

## In plain words
- The owner's fault is cured. Told `full and by`, or the two orders together, both xebecs came round every time (94 of 94). On the old code none did.
- No equation of wind, sail or hull is changed. Only the hands' work and what they aim for is changed.
- The new line to a ship drifting astern names a good order nearly everywhere: never one refused, never one that left her drifting where silence would have saved her.
- In two states the order named does not do what the line says: a polacre with both her lateens in, in light winds, and a schooner in 6 to 10 knots with the wind drawn far ahead. The mend is small.
- The later commit, which tells a lateen ship refused a tack in light airs to wear, does what was ruled.

## MUST
**M1. "fills her" is said where the order named does not fill her.** `freesail/evolutions/scripts.py` 10829 to 10877 (`_serves_her_astern`). OBSERVED. In every case the order was accepted, and it never left her astern where doing nothing would have saved her; the fault is that the words are untrue.

(a) *The polacres with both lateens in* (line 10853). `whole_lateens` counts only lateens that are set, so she falls into the square-rigged branch and is told `box her off`. Every order was tried from the second she was told, for twenty minutes:

| 37 roads told, 8 to 22 kn | made 1.5 kn | under way at the end |
|---|---|---|
| `box her off` (named) | 23 | 27 |
| `wear ship` | **36** | **34** |
| nothing | 8 | 8 |

Under main topsail and jib in 8 knots, `box her off` got way on her 0 times of 6 and `wear ship` 6 of 6. Mend: for a polacre, go by her rig and not by the lateens set, and name `wear ship`, as is done when one lateen stands.

(b) *The two schooners in 6 to 10 kn, the wind drawn 6 or 7 points ahead, no work in hand* (line 10864). The two sail alike, so I count one of them: 8 roads, and `trim for close hauled` then `full and by` never made more than 0.4 kn; at the end 6 of the 8 were still going astern. With the wind 5 points ahead the pair served 3 of 3. No order I tried is sure there: at the end `box her off` had way on her on all 8, but at 0.1 to 0.8 kn. The least mend is in the words: do not promise it.

## SHOULD
- **S1. Older than X-9, for the gate's list.** A game saved while a ship of whole lateens is shifting them, in a tack, a wear or a box-off, has a checkpoint that cannot be read: `LateenChange` is missing from `freesail/core/checkpoint_names.py` (beside line 121). OBSERVED on the trunk, on d10c969b and on the stage: about 6 to 8 minutes of each tack or wear of the tartane and the polacre. The game falls back on replaying its orders, which on the same build gives the same game; on a later build it would not. X-9 makes it likelier to be met, because the xebecs now tack.
- **S2.** `trim for close hauled` ALONE off a broad reach, then `tack ship`: refused 47 times of 47, "She is not close-hauled; bring her by the wind before going about." True, for a trim does not turn her, but it names no order (`data/evolutions/tack.yaml` 38). Before, 24 of 32 were let through and missed stays. `full and by` is the order wanted. OBSERVED.
- **S3.** `put her about` in light airs says "Put about: tacking, her sail is whole and the wind moderate" and is then refused for want of way (`freesail/orders/navigation.py` 1664): 6 of 8 with the tartanes in 7 and 8 kn. The choice does not read her way. Older than X-9, met oftener by it; the new commit's phrase follows it. OBSERVED.
- **S4.** A course given across the wind to a ship with whole lateens, the wind a point abaft her beam (`scripts.py` 2269): the xebecs in 20 kn missed stays before and tack now. OBSERVED good. But no test holds it: taken out, `test_lateen_trim.py`'s own cases, `test_tack_reading.py` and `test_handling_133.py` all pass.

## MAY
- The haul's stop at anchor (`scripts.py` 11054) is held by no test in `test_lateen_trim.py`. The stop when hove to or aground is held neither there nor in the hove-to and anchor tests of `test_lateen_whole.py` and `test_anchor_words.py`. The hove-to half looks idle: hove to, the tartanes were never "full and by" in 6 roads.
- Two more faults were caught by nothing I ran: wrecked sails counted in `like_to_miss_stays`, and a larger spare named for a smaller. The second may be idle on today's files.
- The notes say every full square rig is refused off the wind. The frigate was let through at 94, 96 and 118 degrees in gusts, before and now.
- The line is said once an episode: a brig lay astern 50 minutes after it with no second word.
- The report says 13 figures moved. I count 10 asserted figures; the rest are in the tests' own words.

## 1. The owner's road
OBSERVED. 12, 15, 20 and 25 kn, steady and in gusts of 0.3, settled 124 degrees off; new code 47 starts (31 xebec, 16 trader), old code 32.

| Road, then `tack ship` | Old | New |
|---|---|---|
| `full and by` | 0 of 32 (27 refused, 5 missed) | **47 of 47** |
| `trim for close hauled`, then `full and by` | 0 of 32 (all missed) | **47 of 47** |
| `trim for close hauled` alone | 0 of 32 (24 missed, 8 refused) | 0 of 47 (all refused; S2) |

She lies 55 to 58 degrees off before the tack. I found nothing untrue said on that road. This agrees with the figures from the owner's machine.

**The trader's 15 to 19 minutes: true to her crew, and not X-9's.** OBSERVED: she is through the wind in about four minutes; the rest is three yards shifted one after another by eighteen men (368, 335 and 178 seconds). `wear ship` takes the same, 980 s against 961. `tack ship and leave the lateens` takes 294 s. Her test's figure (965 s) is the same before X-9 (READ).

**The tartanes in light airs.** It is a regression a player meets. OBSERVED, `trim for close hauled` and `full and by`, 5 to 9 kn, 20 roads a ship, two knots' limit as it is:

| Ship | Tacked, old | Tacked, new | Below two knots: tacked when the limit was lowered |
|---|---|---|---|
| tartane | 13 | **6** | 14 of 14 |
| coastguard tartane | 9 | **6** | 14 of 14 |
| polacre | 0 | 8 | 8 of 12 |
| polacre of war | 0 | 9 | 6 of 11 |
| each xebec | 0 | 14 | 0 of 4 |

On the old code the tartane did come round at 7 and 8 kn, 8 of 8, from 101 to 104 degrees off with 2.3 to 2.8 kn. So for the tartanes the refusal is stricter than they need, though it is the old rule and every ship's. For the xebecs it is true. She is left with an order that serves (`wear ship`), and a second: steered a point or two freer and trimmed, she tacked 32 times of 32 in 7 and 8 kn. I would let X-9 go in on this point as ruled.

## 2. Her own point
READ: nothing under `freesail/physics`, `freesail/ship`, or the ship files is in the change. NO EQUATION OF THE PHYSICS IS CHANGED. What changes is the wind the sheets are trimmed for and when the watch hauls them. OBSERVED: the nine square rigs lie where they did (the builder's test passed), and a frigate's game ran to the same log on old and new.

## 3. The tack from abaft the beam
OBSERVED: frigate, brig, cutter, topsail schooner, lugger and smack, 162 tacks old beside new, 67 to 124 degrees off, 10, 15 and 22 kn. No good tack is lost. 51 differ, all from abaft the beam: she is luffed up first. The frigate took 50 to 115 s longer, the brig 21 s less to 56 s more, the cutter 23 s less to 46 s more. The lugger's 4 missed stays became 4 tacks. From close hauled or 80 degrees every outcome is the same; where the log differs in the one case I opened, it is by the new line, said earlier while she made sail.

## 4. The line going astern
OBSERVED: 162 told roads of all kinds of ship in 6 to 34 kn, seeds and winds of my own, sails short on the lateen ships.
- Refused: 0.
- Made 1.5 kn: 149. Under way at the end: 147, against 13 left alone.
- Ended with less way than if left alone: 2, both xebecs told by the watch's older "aback" line, and both still sailing.
- Under bare poles she is told nothing, rightly.
- Told again when caught again: yes; the test fails when the mend is taken out.
- Exceptions: M1.

**The three questions on `wear ship` in the refusal.** (1) From half a knot of way it was taken and brought her round 83 of 83, all six lateen ships, 5 to 9 kn. BELOW half a knot it is itself refused, so it must not be named there; the commit has that right. (2) The sentence is true with it. (3) No other lateen ship loses a tack she made before; the polacres and xebecs gain them.

## 5. Parts 5, 6 and 7
OBSERVED by their tests and by faults planted in each. With no sail on her main she is worn and told why. The heave-to eases what the watch hauled; left hauled, it fails. A sail without reef bands names the shift that serves, on every ship file.

## 6. The saves
READ: newly stored on the hull are `astern_s`, `told_astern` and `hauled_for_helm`. OBSERVED:
- Seven games saved on the stage, among them sheets being hauled in, sheets eased by order, 60 s astern, and just told: from the checkpoint and by replay, the same game as the one that was never stopped, 7 of 7.
- Games from d10c969b (7) and from the trunk (5): all load from their checkpoints. A frigate's goes on alike by both roads. A lateen ship's replay parts, because her orders now do something else, and the loader says so plainly ("another game's from the same beginning"). That is the project's own rule for a replay on another build.
- S1 is the exception, and is older.

## 7. The pins: ALL PASSED BY ME
OBSERVED: the new tests fail on the old code with the old figures, and the old tests fail on the new code with the new.

| Truth | Old | New | Reason true? |
|---|---|---|---|
| `full and by` after a failed heave-to, 6 kn | 64.8, 1.86 kn | 60.56, 1.76 kn | yes: the watch's haul taken out, the old figure returns |
| after `box her off`, by night | 87.66, 3.47 | 66.46, 4.60 | yes, the same |
| the same by day | 90.13, 3.97 | 70.22, 5.13 | yes, the same |
| wind risen, hove to no longer | 53.97, 2.74 | 53.93, 2.95 | yes, the same |
| the tartane's own tack in 22 kn: great yard, topsail, mizen yard | 0.73, 0.55, 0.52 | 0.61, 0.55, 0.51 | yes: with both the haul and the new trim out, the old figures pass |
| gale: no head yards, not told to box off | log from its start | from `full and by` | yes: the line before it is the new one, and true |
| gale: her weighing | last line said | the under-way line | yes: "Man the mainsail sheet." follows it |

READ: no other pinned figure, count, band or digest moves in the change.

## 8. The tests
I planted 28 faults, some of them the builder's own kinds, one at a time. 21 were caught by `test_lateen_trim.py` and one more by `test_lateen_whole.py`. Six were caught by nothing I ran: S4, the four under MAY, and the two-minute limit on luffing up, which is older code. For all but the first fault I ran the tests of that part, not the whole file. The changed tests still hold what they held.

## 9. The words
OBSERVED: the primer's two lines are true for the ships they name (56, 61.5 and 62.4 degrees; ready about in about a minute). `back her with the stream` is understood and backs the best bower with the stream anchor, as a seaman means it. Nothing said to a player speaks of code.

## 10. The earlier reader's findings
Must (told once, never again): mended, OBSERVED. The cutter and schooners: mended as said, but see M1(b). The tartanes making sail, the sheet let out again, and the helm shot away: mended, by their tests. The tests that held nothing: mended for the line; S4 and MAY for the rest.

## 11. Faults 213 and 218
READ: nothing half-built is left in. The heave-to's only change is part 6. OBSERVED: the trader is refused `heave to`, as said.

## The commit 786660e1
PASS.
1. OBSERVED: said on 30 roads of the six lateen ships in 3 to 20 kn, many short of a sail; `wear ship` was taken 30 of 30. 28 were worn within 1,300 s; the other 2, the trader with her main lateen in, in 3 and 4 kn, were on the new tack with the work unfinished.
2. OBSERVED on every ship file at eight speeds: never said to a ship not of whole lateens, never going astern, never where `wear ship` would be refused.
3. OBSERVED: the refusal of every other ship is byte for byte the trunk's. READ: only the tack's refusal for want of way uses it. I did not sail the pinned days.
4. OBSERVED: with `_wear_serves` returning "" its test fails, and so does each of its three conditions when removed.

## What I ran
The nine files with their slow tests on a copy of the stage: **1,867 passed, none failed**, 1 h 07 min. Several hundred roads of my own beside them.

## Not checked
- The pinned days and passages, and the captains' trials.
- The merges in b93e4b04 other than 786660e1.
- The four uncaught faults against the whole test tree.
- Ships in tow, grappled or under sweeps, for the line going astern.
- A lee shore of my own: part 5 is by its tests.
