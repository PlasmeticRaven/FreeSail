FAIL

The reading of step 2b-ii at 3b0bed66, 22 December 2026. The trunk beside it is 155cc207, step 4 is a0b83494, 2b-i is f0bb7e10.

**In short.** Every pin passes. The waters are joined, the later ground is water, and step 4's words are true but for one line.
It fails on two musts, both in the channel of Bas, which the owner will check by eye.
OBSERVED means I ran it and saw it. INFERRED means I read it from the code or the chart.

## MUSTS

**M1. What is said of the channel of Bas is not what the chart does.** OBSERVED.
The report says that a frigate wants 8.9 m of tide, "at the springs alone", that a 74 never passes, and that at low water nothing passes.
On this chart they do pass, by a way the report does not mention: south of the Pierre Blanche, 0.3 m under the datum at its shoalest.
It is the same way that the audit's own check (j) and truth 7-1011 measure ("the road of Bas from the eastward, 0.3 m").
All ran from the western entrance to open water in the east, wind W 12 knots, by helm orders alone, and touched nothing:

| ship | June 1805 | high water | least under her |
|---|---|---|---|
| frigate | 21st, forenoon, a neap | 6.9 m | 1.60 m |
| frigate | 6th, noon, the lowest neap | 6.9 m | 1.59 m |
| 74 | 9th, afternoon | 7.6 m | 0.35 m |
| 74 | 14th, evening | 8.2 m | 0.92 m |
| three-decker | 28th, evening, springs | 9.3 m | 0.56 m |
| cutter | 21st, **low water** of a neap, 3.3 m | | 0.33 m |

- The 74 did strike on the 6th, at 6.9 m.
- The port file's own eastern marks (`data/ports/roscoff.yaml`) also beat the table. A frigate on them passed at 6.9 m of tide with 1.5 m under her, and at 8.2 m with 2.5 m. The file itself says they dry 1.2 m, not 3.8.
- The sill of 3.8 m is real, but only on the middle line that truth 7-1016b steers.
- *Least mend:* correct the report's table and summary, the port file's `tide:` note ("waits for the top of the springs") and its comment ("where the chart's bed is lowest"), and 7-1016b's stated reason. Add a truth that sails the southern way. If a sheet shows that water foul, the ground is wrong and not the words: that is the lead's to decide. I did not see the sheet.

**M2. The Great English Castle can be sailed over.** OBSERVED.
The report puts it 13.8 m over the highest tide. The step adds it as the leading mark of the channel.
The chart has 0.6 m of water at the mark. The islet's highest ground beside it is 6.4 m over the datum, and the tide reaches 9.3 m.
- On 28 June at high water a cutter crossed that ground with 0.28 m under her, and a lugger with 0.78 m. Nobody hailed it. A brig struck there.
- The mark is new in this step. The ground under it is the same on step 4.
- INFERRED: the rule of the drowned hills opens the model by 45 m, and the islet is too narrow to survive that. So "no such ground is left under the tide in the three" is untrue. The report does not list the Castle among what is left.
- *Least mend:* a land patch over the islet in `overrides/channel-west/roscoff.yaml`, as the Isle Verte has, then rebuild. The features' key `grid_lacks` would not do alone: its reach is a cable at the least, and would close the eastern marks.

## SHOULDS

- **S1. Truths 7-1016 and 7-1016b sail with every sail furled.** OBSERVED. The ships drive under bare poles and the stream, about two knots by the log. The report says "sails" and "at four knots". Under sail it works too: I took the cutter through under plain sail, and the brig and the frigate under topsails. Set sail in the tests.
- **S2. "No other berth moves" is still not true.** OBSERVED. At Rochefort the 74 moves too, by 7 m, with the cut. The razee moves 11 m, where the report has 10.
- **S3. The prize's fault is told too narrowly.** OBSERVED. The report blames a leader who has anchored. At seed 42 the prize struck 28 minutes before the Amazon let go (point 6 below).
- **S4. Changed assertions the report's section does not name:**
  - truth 77's two ends (merchant and cruise);
  - the merchant's ticks for the pilot put off (119040) and the Iroise cast (90250);
  - in 7-1000, Drake's Island's old point, now dry land at Stonehouse where it was foreshore;
  - truth 7-1009, now over every depth tile, and the known list barred from holding a tile's damage. The report tells the tool's change and not the truth's.
- **S5. The Castle does not answer to its English name.** OBSERVED. `the bearing of the English Castle` says "not in sight" while `the bearing of the Grand Chateau aux Anglois` gives E. The report and the feature's own words call it the English Castle. Give it the alias.
- **S6. Older than this chart:** `shape a course for the road of the Isle of Bas`, from north of the island, crosses 19 m of land and the reply does not say so. By latitude and longitude the reply does say so. OBSERVED, the same on step 4.
- **S7. Older too:** other islets stand under the tide in the same way, the Château du Taureau among them (3.6 m at most within 150 m of its mark). INFERRED, from the chart's ground.

## 1. THE PINS

I sailed each day myself on step 4's tree and on this one, and compared the logs line by line. Each old figure came out on the old tree.

| pin | old | new | why | |
|---|---|---|---|---|
| 7-810, 50 09.00 N 5 04.75 W | NNE, 5 | NE by N, 5 | the town's hill held, the Penryn river cut; my own search finds the nearest three metres 5.1 cables off, to the north-east | PASSED |
| 7-810, 50 09.25 N 5 05.50 W | N by E, 5 | NNE, 5 | the same; mine: NNE, 5.1 cables. The third place added still gives N by E | PASSED |
| gate 5b | 42f28f02, 753 lines | 76a5c595, 756 | parts at 50400, the fix by Lowland Point and Pendennis Castle; never aground | PASSED |
| the schooner's passage | 12b707c5, 791 | f94c8d0c, 791 | one sighting's figures; her end the same to the bit | PASSED |
| gate 5c, the merchant | eb835123, 3,152 | 97224d7b, 3,155 | parts at 18000, the fix by the Black Rock; anchors at Bertheaume and in the Bay, tin sold, never aground | PASSED |
| gate 5c, the cruise, with its save at 31 h | ad0a9f1d, 2,274 | 77f9249d, 2,190 | parts at 10800, the fix by Penlee Point and the Mewstone; the Palinure is spoken at 108093, after the old save at 108000, so the later save is needed | PASSED |
| truth 77's two ends | step 4's | as recorded | the same two days | PASSED |
| gate 6a | 094193e8, 2,102 | 944a9289, 2,102 | one line, "Pendennis castle NNW" for "NW by N"; her end the same | PASSED |
| truth 78 | 980527cb, 3,164 | 927502dd, 3,167 | as the merchant | PASSED |
| the merchant's trial of a day | 0b1dc586, 1,354 | 19b89421, 1,354 | one line, the Mewstone at 46080 for 47400 | PASSED |
| 7-923 `anchor-tideway-fake` | aground 1 | aground 0 | hailed at 2340, lets go at 3245 in 16 fathoms for 3361 in seven and a half; before, she struck at 41804. She still comes in, lies, weighs and brings up, so the trial holds what it held | PASSED |

"The marks moved, not the ground" is right for the days. It is not right for `anchor-tideway-fake`, where the ground moved, and the report says so.

**Other assertions changed since a0b83494:** S4's; the Falmouth docks' flat and its edge; 226 features for 222; Roscoff's six patches for five; 7-1006 with Roscoff's two passages; the coast's line counts; the heights' figures and the ground's cells; the region build's stand-in tiles. I ran those in the files of point 7. `tests/test_heights.py` and `tests/test_chart_audit.py` I read and did **not** run: their new figures are NOT passed by me.

## 2. STEP 4's WORDS

- **(a) True now.** OBSERVED. I sailed the merchant on 2b-i and on step 4: 13 lines out, 13 in. Three out and two in are the look-out's. The rest are the pilot's warning at 100260 for 100560 and the letting go that hangs on it.
- **(b) True but for S2.** OBSERVED at ten ports with 19 hulls, 190 cases. St Malo, Roscoff and Dartmouth are as the report has them.
- **No berth moves by 2b-ii.** OBSERVED: none of my 190, of which 152 are at the report's eight ports.

## 3. IN PLAY

**The waters.** The audit's least depths come out as the report has them for all 24, and 13 were shut on step 4. OBSERVED. I took ships into seven of the thirteen, by helm orders:

| water | what I did |
|---|---|
| Penryn river, to the 2.1 m reach | a lugger in and out |
| Sutton Pool, short of its drying head | a lugger in and out |
| the Lynher, to its 2.9 m reach | a lugger in and out |
| the Penfeld | a cutter in; a frigate out |
| the Truro river from Malpas | a cutter out, 5.4 m under her at the least |
| the Percuil | a cutter out, 0.9 m |
| the Cattewater | a cutter out |

- **I brought no ship to an anchor in them.** In the Penryn, Sutton Pool, the Lynher and the Penfeld the master refused: too little water at low water for her draught. That is the let-go rule and not the chart.
- Coming in, my ships took the banks at the bends of the Truro river, the Percuil and the Cattewater, and a frigate did in the Penfeld. It was off the cut channel each time. I put it down to my steering.
- The port's pilot takes a ship to the road or the anchorage and not up a river.

**Later ground, water again.** OBSERVED, a cutter on 14 June.
- **Bloscon:** on step 4 she took the ground at once. Now she crosses the port's whole length, 1.9 m at the datum.
- **Brest's commercial port:** the bank that dried 2.9 m is a shoal of 0.6 m of water. She crossed on both trees at 6.5 m of tide.
- Falmouth docks are now Collins's flat, which dries 1.5 m, where step 4 had 2.1 m of water on my line. She crossed it at 4.8 m of tide.

**Drowned heights, land again.** OBSERVED.

| place | look-out | pilot | a course shaped across it |
|---|---|---|---|
| St Mawes shore, Falmouth | hails at four cables and at two | warns of the Lugo rock and the shore, six cables; the same on both trees | "crosses the land about St Anthony's Head", on both trees |
| the Mewstone, Plymouth | now hails it at four cables and at two; on step 4 a cutter struck there unhailed | warns at two cables, on both trees | now "crosses the land about the Mewstone"; on step 4 "passes the shore ... within a cable" |
| the Isle of Bas, north-west side | hails at four cables and at one; the same on both trees | not tried there | "crosses the land about the Isle of Bas", on both trees |

The master warns and steers the line all the same: a shaped course does not go round. I did not try the rules captain's own planner round these shores.

## 4. THE CHANNEL OF BAS

- There is no `docs/gates/gate-m8a.md` in this tree and no gate scenario for the region. I used the region's chart and the game's tide for June 1805, at the times I name.
- **The road keeps Bellin's depth.** OBSERVED: 3.6 m at the mark, which is his three brasses less 1.3 m. The patch reads 3.0 to 3.9 m, its edges running into the grid.

**When can they pass?** Half a metre under her, by the southern way. The tide wanted and the share of June are reckoned from the tide's heights, not sailed:

| ship | tide wanted | share of June 1805 | the report |
|---|---|---|---|
| lugger | 2.3 m | 91 in 100 | not given |
| cutter | 2.8 m | 84 | 5.1 m |
| brig | 3.7 m | 68 | 7.8 m |
| frigate | 4.8 m | 54 | 8.9 m |
| 74 | 6.6 m | 31 | never |

**At the wrong hour.** OBSERVED, a French frigate on 28 June near low water of springs:
- *With the pilot,* he warns "shoal water, two fathoms and a half, four cables ahead", then "a cable ahead; the deeper water is astern", then "two fathoms, a cable ahead". She struck just east of the road, in 3.8 m by the chart and 1.0 m of tide. His words on the channel say that the eastern passage is for high water only.
- *Without him,* she struck at the road's west edge. The look-out said nothing of the bed. The log gave the ground, the depth and her draught, and the master said when she would float. The lead, if hove, gives the depth.
- *She floats.* She came off with the flood 55 minutes later, at 1.3 m of tide.
- She takes the ground where the chart says she should: she draws 4.6 m, and the road held 4.5 at that hour.

## 5. THE PLANTS

Each in a throwaway worktree, against truths 7-1011, 7-1012, 7-1013 and 7-1016.

| plant | 7-1011 | 7-1012 (the count) | 7-1013 (the coast) |
|---|---|---|---|
| the Truro river dammed, 40 cells | caught, by the river's name | caught | caught |
| Bloscon's port left as land, 294 cells | passes | caught | caught |
| the shore by St Mawes castle left as water, 1,134 cells | passes | caught | caught |
| 300 cells drowned there and 300 raised in the Carrick Road, the count kept | passes | **passes** | caught |

Nothing in the four asks whether a mark stands on land, so none can catch M2.

## 6. PRIZE-HOME, FOR THE GATE

**The prize was lost every time I played it: three seeds on two trees, six games of six.** OBSERVED. The start is 10:00.

| tree | seed | she strikes by | where | the Amazon anchors | what the player is told |
|---|---|---|---|---|---|
| trunk | 7, as shipped | 18:54 | 50.1644 N 5.0499 W, up the harbour | 17:51 | nothing of the wreck; later "a straggler" and "out of sight" |
| this | 7, as shipped | 19:46 | 50.1404 N 5.0326 W, by the Black Rock | 17:53 | nothing at the strike; at 20:27 "A merchant brig has gone down; her people are in the water and her boats." |
| both | 11 | 19:24 | 50.1457 N 5.0583 W, the shore west of Pendennis | 17:27 | nothing |
| both | 42 | 17:16 | 50.1403 N 5.0336 W, by the Black Rock | 17:44 | nothing at the strike; at 17:33 "Deux Frères has regained her station", when she is a wreck; at 18:20 "A merchant brig has gone down" |

- The line that she has gone down never says that it is the prize.
- At seed 42 the Amazon was still under way, so the fault is wider than a leader at anchor (S3).
- **An owner who plays this scenario to Falmouth should expect to lose the prize and not be told why.** The fault is older than this chart. Mend it, or keep the scenario out of the gate's walk.

## 7. RUN

Linux, Python 3.13, `-p no:cacheprovider --slow`.

- The six files together: **363 passed**. By file: test_chart_waters 44, test_chart 80, test_ports 62, test_places 6, test_lee_ports 165, test_coast 6.
- The truths of point 1 by name: **66 passed**. They are 10 of test_known_truths (gate 5b, the schooner, the merchant and its cast at the Iroise, the cruise and the Palinure spoken, truth 77's two, gate 6a, truth 78), the merchant's trial, 7-923 `anchor-tideway-fake`, and 54 of test_handling_133 with the six cases of 7-810.

## NOT GOT TO

- Six of the thirteen waters: the river above Malpas to Truro, the Helford above its pool, the Laira, Stonehouse creek, Mill Bay, the Aulne. I tried all but the Helford, the Laira and Stonehouse, and my ships took the banks. Their depths I have by the audit's measure alone.
- `tests/test_heights.py`, `tests/test_chart_audit.py`, `tests/test_chart_tools.py`; the other 27 cases of truth 7-923, `errand-rules` among them.
- The period sheets themselves. I tested the chart against the report's figures from them.
- Windows, and the drawn view in the browser.
