# Package 134, the planner: the headland search does not go to and fro (report)

The lead's lists of 21 December, 21:26 to 21:59 UTC, and the rulings of 22 December, 03:57 and 07:38 UTC. This is a small hash on the planner, after the mend of carried fault 135 (`Report-Package134-InPort.md`, merged at 3d52a4d3). Every run is on Python 3.11 and on the trunk's own chart.

**What it holds:** the headland search of carried fault 168 (section 3) and one list of failures for a ship's figures (section 2). The search is the one read in 2eb4cb06 and again in bf77a515, unchanged: `_round_headland` and `_fewest_that_serve` are the same in all three to the letter (sha256 321b7018d0b8f184 and 9b8179feeab7bbb7, the first sixteen figures of each).

## 1. A way named, by a ship that has arrived: withdrawn

Both earlier hashes also changed what a ship does that lies arrived in her port and is told to come there by a named mark ("bound for Falmouth via the Lizard"). **It is taken out whole, by the lead's ruling of 22 December, 07:38 UTC. A way named behaves as it does on the trunk, for near ships and far ones, by order and by intent:** an arrived ship is planned the anchorage alone, and the mark is dropped without a word.

It was mended twice, and each mend uncovered one more case:

| Built | What it did |
|---|---|
| 2eb4cb06: the way kept for every ship | the player's schooner aground in Carrick Road in five southerly winds (carried fault 191) |
| bf77a515: kept for a far ship, given up aloud by the game's captain | a far schooner at anchor in Torbay, told to come by the Bolt Head, over the land for 154 minutes and 146 m up it; the like from Plymouth and Brest (carried fault 210) |

**The trunk is not free of the second.** A far schooner whose captain has Torbay down as the port she sails from, as when the director makes her there with a captain, or commissions her from ordinary, is planned as departing from it, and the arrived rule asks for a ship with no departure. (I wrote first that it was her lying a while at her anchor. The lead's reader showed that it is not: put there and told, with a captain or without, she stays. My own case was made by the director with a captain.) So told, she is sent out by the Bolt Head on the trunk too, and here the same to the minute: with the wind at 180, 98 minutes over the land and 141 m up it. Her line is clear of the land; it is her boards, beating down to the mark, that are not (carried fault 198).

It goes to the design of how a ship finds her way (`docs/design/PassageFinding.md`), with those cases as its tests. The faults the change was meant to cure stand as they were: the mark dropped in silence (191), and a ship sent round her mark again each time her plan is laid afresh (192).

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

**On this line a ship is no worse off than on the trunk,** by the lead's code reader's sailing, and unsafe on both: the far brig held to the exact line is over drying ground for 19, 20 and 43 minutes on the trunk against 0, 0 and 10 here, and the player's brig, given the goal in words, is aground with the wind at 0 and at 180 on both.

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

- **The tests added,** in `test_captains.py`: `test_fault_168_*` (section 3) and `test_fault_135_figures_that_cannot_be_read_are_unknown_to_both_who_ask` (section 2). With the straight line tried first, the test of the order of choice fails, and two of the others with it.
- **The outcomes** are in the message that names the hash.
- **`tests/conftest.py` and `tests/test_crews.py`** are the trunk's.
