# Package 134, the planner: a way named is kept, and the headland search does not go to and fro (report)

The lead's lists of 21 December, 21:26 to 21:59 UTC. This is a small hash on the planner, after the mend of carried fault 135 (`Report-Package134-InPort.md`, merged at 3d52a4d3). Every run is on Python 3.11 and on the trunk's own chart.

## 1. A way named is kept by a ship that has arrived

**The fault.** The arrived branch of `Planner.legs_for` never read `intent.via`. A schooner lying in Carrick Road "bound for Falmouth via the Lizard" was planned Carrick Road alone, and the mark her orders named was dropped without a word. The far order did the same, while its answer said "via the Lizard".

**The mend.** The arrived branch is not taken where the intent names a way. The plan is then the one she always had.

| Test | Without the mend |
|---|---|
| `test_captains.py::test_fault_135_a_way_named_is_kept_by_a_ship_that_has_arrived` | fails |
| `test_crews.py::test_fault_135_a_far_course_by_a_way_named_is_sailed_from_the_port_she_lies_in` | fails |

**Said, not mended.** The planner does not remember a named mark once she has passed it. A ship that has rounded the Lizard and come in is sent round it again if her plan is laid afresh in the road, for example when the player gives the ship back to the captain ("carry on"). It was so before fault 135's mend. This is read from the code: the plan is cleared in four places in `Captain`, and `legs_for` is given only the intent.

## 2. One list of failures for her figures

`Captain._berth_figures` did not catch `OSError` or `KeyError`, and `brains.berth_figures_of` did. Both now read `regimes.FIGURES_UNREAD`. The test tries each of the five failures on both askers. With the old list, the cases for `OSError` and `KeyError` fail.

## 3. Carried fault 168: the search goes to and fro between two marks

**Seen by reading.** `Planner._round_headland` compared a new mark only with the one just before it. Any cycle of two marks or more ran until its six rounds were spent, and every mark was kept.

**Shown on the trunk's own chart.** I tried 3,600 lines between points at sea in each of four regions (channel-west, channel-east, biscay-north, strait). The shore or a danger stood across 4,216 of the 14,400.
- **42 of them cycle**, some in every region.
- **8 of the 42 pass the land's guard**, so a ship would sail to and fro. Off Portland Bill, from 50 30 N 0 02 E to 50 31 N 2 24 W, she was laid two marks a mile apart, three times each.
- **The chart session's two marks off Béniguet alternate on the trunk's chart too**, on the way from 48 00 N 5 36 W to Morlaix. It is one of the seventeen passages of carried fault 170.
- At the chart session's own start and goal (49 48 N 5 18 W to 48 20 N 4 50 W) the trunk's chart does not show it, as the chart session said.

**The mend.** A mark already tried in the same search ends it. She is then given the fewest of the marks laid, from the first, by which no leg crosses the land or a charted danger, and the straight line to the goal only if no mark serves. Where nothing serves, each mark is laid once and the refusal stands in the words it had.
- *Why the fewest:* the chart session noted that the search kept every mark "though the first alone would have served". Marks after the first gain nothing once the search has turned back on itself.

**Old beside new, over the same 4,216 lines:**

| | Old | New |
|---|---|---|
| Lines that do not cycle, plan changed | | 0 of 4,174 |
| Lines that cycle, plan off the land | 8 of 42 | 17 of 42 |
| Off the land before and crossing it now | | none |

The other 25 are still refused. A great headland stands between, or the leg to the first mark crosses the land. That is carried fault 170.

**What else could cycle.** Nothing else in the planner stops by a repeated mark. The tracks' search (`sea_route`) keeps a set of the marks it has been to. The pilot's joining leg uses the same headland search and then tries every leg itself, so it can be given nothing worse.

**The tests** (`tests/test_captains.py`, `test_fault_168_*`), all on the trunk's chart:

| Case | On the trunk |
|---|---|
| Off Portland Bill, sailed to and fro: one mark now | fails |
| Off the Penmarks, refused though the first mark serves: one mark now, not refused | fails |
| Cornwall in the way: each mark once, the refusal stands | fails |
| Béniguet, bound for Morlaix: each mark once, the refusal stands | fails |
| The frigate's old goal among the rocks of Béniguet, kept on purpose: no mark twice, and a way off the land | passes; by the chart session's account it fails on step 4's chart |

The last was not run on step 4's chart, which is not pushed.

## 4. Old beside new in the shipped runs

All 49 scenarios and all 17 regatta courses, six hours each or a course's limit, with the final code:
- 328 planner calls and 252 distinct plans, **the same calls and the same plans run for run as the measure of 18 December**.
- No search cycles in any of them, and no ship is judged arrived in any (asked 156 times).
- **No pinned day or passage moves.**

## 5. What the first report did not say

- **`data/scenarios/bona.orders`** was changed by that package at b7c95012, in its comments alone; no order changed. It was the first carried item of the road's gate (the lead's list of 18 December, 10:28). The comment said the cast the anchoring reads is "fresh". It now says it is never more than two minutes old (106 s at seed 7, 35 s at seed 11), and that a cast already in hand when the anchoring is ordered finishes first (14 s at seed 7).
- **`docs/dev/TuningNotes.md`** had two statements of the road's notes corrected in the same commit, each marked where it stands: the anchoring does wait behind a cast already in hand, and "no more than a minute old" holds of the built cases alone and not of the sailed passage.

## 6. For the lead's ruling: a ship lying on the anchorage's own mark

**The question:** would "fit for her" read as a berth of the port's own within the half mile cure it, and does it belong with the cable step?

**Measured** over all 127 ports, by each hull's figures from her file, at the lowest of the tide:

| | Merchant brig | Topsail schooner | Frigate of 36 |
|---|---|---|---|
| Mark without a fathom under her on her whole circle: not arrived there | 39 | 39 | 51 |
| of these, aground on her circle | 27 | 26 | 38 |
| The port has a berth for her within the half mile (`regimes.berth_for`) | **127** | **127** | 125 |
| Of the ports in the first row, her berth is the mark itself | 12 | 13 | 13 |
| the berth lies off the mark | 27 (half of them within 150 m) | 26 (150 m) | 38 (two beyond the half mile) |

- The two ports where a frigate's berth lies beyond the half mile are Genoa (0.56) and Paimboeuf (0.59).
- These agree with the chart session's counts of 21 December (39, 39, 51; aground 27, 26, 38).

**Dartmouth, where the two searches differed:** both are right, and they ask different things.
- `berth_for` tries places fifteen metres apart and finds the brig one at 0.355 miles (657 m) with 1.83 m under her, a fathom to the centimetre. The chart session has 647 m by the same rule; I have not traced the ten metres.
- My own coarser grid, a mark every 0.1 mile on twelve bearings, finds none of its 21 places of water fit: the berth is a pocket smaller than the grid. The lead's reader most likely missed it so. For the rule the finer search is the one to trust.

**My answer:**
- **Yes, it cures it:** at every port for the brig and the schooner, and at all but two for the frigate.
- **It belongs with the cable step, in the same hash as carried fault 150, and not before it.** "Arrived" would then mean that the port has a berth for her and she is within its ground. It would no longer mean that she lies where she can stay. At 27 of the 39 ports she would have to go to the berth, and today nothing at the let-go looks for one, so she would let go wherever she brought to. With fault 150's mend (the let-go reads the berth rule, and otherwise she stands on to the berth) the two are one rule.
- **The risk to measure first:** the move to the berth is a short leg in pilot water, which is what sank rule B by carried fault 147 (the order held in the queue). It should be sailed at those 27 ports before it is named.

## 7. The tests run

- **Lint and format:** clean.
- **With `--slow`, on the final code:** 423 passed, none failed.
  - the tests added: `test_captains.py`, `test_crews.py`;
  - the planner, its captains and the far brain: `test_captain.py`, `test_captain_rules.py`, `test_captain_trials.py`, `test_via.py`, `test_weigh_signals_checkpoint.py`, `test_brains.py`;
  - its users: `test_ports.py`, `test_lee_ports.py`, `test_ship_changed.py`, `test_business.py`, and `test_captive.py`, whose goal found fault 168.
- **Left out:** the scenarios' and the regatta's slow files, whose plans section 4 shows unmoved, and the slow tests that call the planner among much else. The planner is the shared core, and the cloud's whole run covers them.
