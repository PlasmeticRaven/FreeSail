# Package 134, the planner: a way named is kept by the far order and given up aloud by the game's captain, and the headland search does not go to and fro (report)

The lead's lists of 21 December, 21:26 to 21:59 UTC, and of 22 December, 03:57 UTC. This is a small hash on the planner, after the mend of carried fault 135 (`Report-Package134-InPort.md`, merged at 3d52a4d3). Every run is on Python 3.11 and on the trunk's own chart.

**First named at 2eb4cb06, and sent back:** for a ship at full detail, keeping the way put her ashore. Section 1 is as mended since. The headland search (section 3) is the one read there, unchanged.

## 1. A way named, by a ship that has arrived

**The fault.** The arrived branch of `Planner.legs_for` never read `intent.via`. A schooner lying in Carrick Road "bound for Falmouth via the Lizard" was planned Carrick Road alone, and the mark her orders named was dropped without a word. The far order did the same, while its answer said "via the Lizard".

**The mend, two ways:**
- **A far ship keeps the way.** Her plan goes round the mark and in, and she sails it: both of the lead's readers saw the held cutter round her mark and lie at anchor again within seven hours.
- **The game's captain of a ship at full detail gives it up, and says so once.** His plan is the road alone, as on the trunk, and she comes to an anchor. The line in the ship's log: "Mr Travers gives up the way by the Lizard: the ship is come to Falmouth already, and comes to an anchor where she is."

**Why not keep it for her too.** As first built it was kept for both, and it put her ashore (carried fault 191, found by the lead's code reader). Her book brings her to an anchor in the road whatever leg is in hand, so the way was in the plan and she never sailed it. The topsail schooner at 50 09.9 N 5 02.3 W, "bound for Falmouth via the Lizard", 12 knots, plain sail set, four hours:

| Wind | The trunk (the reader's figures) | As first built, 2eb4cb06 (the reader's) | Now |
|---|---|---|---|
| 135 | anchored at 614 | aground at 823 | anchored at 614, brought up |
| 160 | 637 | aground at 969 | 637, brought up |
| 180 | 647 | aground at 1191 | 647, brought up |
| 200 | 645 | aground at 1400 | 645, brought up |
| 225 | 623 | aground at 1343 | 623, brought up |
| 0, 90, 270 | where she lay (270 not run) | anchored at 1282, 1069 and 1448 in four fathoms and a half | 475, 479 and 479, brought up |

She never takes the ground in any of the eight now.

| Test | Without the mend |
|---|---|
| `test_captains.py::test_fault_135_a_way_named_is_kept_in_the_plan_of_a_ship_that_has_arrived` (the plan alone) | fails |
| `test_crews.py::test_fault_135_a_far_course_by_a_way_named_is_sailed_from_the_port_she_lies_in` (a far ship) | fails |
| `test_captains.py::test_fault_191_a_schooner_come_to_falmouth_gives_up_the_way_named_and_is_brought_up`, sailed, the wind at 180 and at 135 | both fail: she is aground |

**Said, not mended:**
- **A way named, in her own road, at full detail, is still not sailed.** What it should mean goes to the design of how a ship finds her way (carried fault 191).
- **The planner does not remember a mark once she has passed it.** A ship that has rounded the Lizard and is still outside the anchorage's half mile is sent round it again whenever her plan is laid afresh. The lead's reader sailed one: a merchant brig bound in by the Lizard is sent back three times as she comes near the player and is crewed anew, and at thirty hours has not arrived (carried fault 192; the same on the trunk). Within the half mile the game's captain is no longer sent out, on the trunk since fault 135's mend and here.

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

**"Off the land" means that no leg crosses it, and not that she keeps an offing.** How near the chosen ways pass, over a second draw of the same kind (4,301 blocked lines, 36 that cycle, ten of them laid off the land): 0.13, 0.28, 0.88, 1.06, 1.55, 1.62, 1.93, 2.23, 2.44 and 2.76 miles. Of seven of the lead's reader's own lines, four pass within a mile, the nearest 0.04 (75 m).

**That nearest line, sailed** (biscay-north, 47.3790 N 2.6618 W to 47.3737 N 4.7261 W by 47 25.6 N 2 54.6 W, 12 knots). **It is not safe:**

| Ship | Wind | What becomes of her |
|---|---|---|
| A far brig, held to the line | north, south, west | the stream sets her off it, and she passes over drying ground for 5, 1 and 13 minutes, saying nothing |
| The player's brig under her captain, by way of the same mark | north | afloat at six hours, never nearer than a quarter of a mile |
| the same | south, east | **aground by Quiberon** in the fourth hour, on the marks her captain lays from there on; on the trunk she is aground in the same two winds, within a minute or two of the same time |

**Tried, and not taken: choosing the way that keeps an offing.**
- *Asking first for the planner's own offing of three miles* changes none of the 36. Where such a choice existed, the search had already ended on it.
- *Asking for the way that passes farthest off* betters three of the 36 and worsens none: 0.88 to 2.44 miles, 0.13 to 0.56, and 1.55 to 1.65, each of the three also shorter. It has nothing to offer the line above, whose only way is the one of 75 m.
- It would change a search two readers have passed, for three lines in 4,301. It goes to the design with this measure.

**What else could cycle.** Nothing else in the planner stops by a repeated mark. The tracks' search (`sea_route`) keeps a set of the marks it has been to. The pilot's joining leg uses the same headland search and then tries every leg itself, so it can be given nothing worse.

**The tests** (`tests/test_captains.py`, `test_fault_168_*`), all on the trunk's chart:

| Case | On the trunk |
|---|---|
| Off Portland Bill, sailed to and fro: one mark now | fails |
| Off the Penmarks, refused though the first mark serves: one mark now, not refused | fails |
| Cornwall in the way: each mark once, the refusal stands | fails |
| Béniguet, bound for Morlaix: each mark once, the refusal stands | fails |
| The frigate's old goal among the rocks of Béniguet, kept on purpose: no mark twice, and a way off the land | passes; by the chart session's account it fails on step 4's chart |
| The order of the choice: one mark before two, the straight line last | no such choice there; fails here with the line tried first |

The last was not run on step 4's chart, which is not pushed.

## 4. Old beside new in the shipped runs

All 49 scenarios and all 17 regatta courses, six hours each or a course's limit, with the final code:
- 328 planner calls and 252 distinct plans, **the same calls and the same plans run for run as the measure of 18 December**.
- No search cycles in any of them, and no ship is judged arrived in any (asked 156 times).
- **No pinned day or passage moves.**

The mend of 22 December (section 1) acts only where a ship is judged arrived with a way named, and no shipped run has one, so these stand.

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

On the final code, with `--slow`; the outcomes are in the message that names the hash.
- **The tests added:** `test_captains.py` (`test_fault_135_*`, `test_fault_168_*`, `test_fault_191_*`) and `test_crews.py`.
- **The planner, its captains and the far brain:** `test_captain.py`, `test_captain_rules.py`, `test_captain_trials.py`, `test_via.py`, `test_weigh_signals_checkpoint.py`, `test_brains.py`.
- **Its users:** `test_ports.py`, `test_lee_ports.py`, `test_ship_changed.py`, `test_business.py`, and `test_captive.py`, whose goal found fault 168.
- **Planted:** with the captain asking for the way kept, both sailed cases of `test_fault_191` fail; with the straight line tried first, the test of the order fails, and two of fault 168's with it.
- **Left out:** the scenarios' and the regatta's slow files, whose plans section 4 shows unmoved, and the slow tests that call the planner among much else. The planner is the shared core, and the cloud's whole run covers them.
- **`tests/conftest.py`** gains two slow tests, the two sailed cases.
