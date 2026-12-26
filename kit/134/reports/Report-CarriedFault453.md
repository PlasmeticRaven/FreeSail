# Carried fault 453: the helm keeps after the chase

Package 134, 26 December. Standard case 10 (a ship met), bin 1. A hash of its own, above 491. New: `freesail/orders/chase.py`. Changed: `freesail/orders/navigation.py`, `fight.py` and `freesail/core/world.py`.

## 1. The fault

`chase the brig` put the helm for her once. Nothing kept it there:

1. **A standing order took the course without a word.** Player B's frigate chased a brig to the south-south-east. Five minutes later the starting book's `keep her full` bore away a point in a squall, and she stood off to the northward for half an hour.
2. **The order given again steered wide of her.** The lead off her bearing was worked from her bearing at the last such order, however old: the brig right ahead, and "the course led 60 degrees to larboard of her".
3. **Found in the mending: a bearing that kept steady lost its lead.** The lead is what holds the bearing steady; the order put her for the bearing itself instead, and the next order had to find the lead again.

## 2. What she does now

The chase is held in the ship, as a station is, and the helm works it every two minutes from the lookout's bearing and his estimate of her distance, never from the truth:

- **a course that differs by half a point is laid afresh, and said:** "The helm keeps after the brig, bearing ESE, drawing forward 3 degrees since the last, the course led 22 degrees to larboard of her";
- **a standing order's point or two, and `keep her full`, do not end it:** the helmsman nurses her through the squall and goes back after the brig;
- **any other order at the helm ends it, whoever gives it, and that is said:** "The chase of the brig is given up for it." So do `keep station` and coming to an anchor;
- **lost to sight,** the helm stands as it is until she is seen again, and that is said once;
- **within a cable, or before the next minute at the rate she nears,** she is come up with, and the chase is done: the helm is laid for the course she steers, or to pass her if she lies to. `lay her aboard` stands on past the cable, as its own words always said;
- **the order given again** for the same sail changes nothing;
- **a bearing more than ten minutes old** gives no lead, and a steady bearing keeps the lead there is.

## 3. Four roads that followed a chase, and how many are left

| The road | Now |
|---|---|
| The player's order: one course, and left | the held chase |
| The books' order (`cruiser`, `kings-ship`, `revenue`), given again every glass and at each sail made out | the same held chase: given again it changes nothing |
| A rules' captain's order, given again every few minutes (`captains.py`) | the same held chase: given again it changes nothing. His renewals are left in his code, since the ships session is in that file; they can be taken out there |
| A far ship's leg after a ship (`ships.py`) | left: a far ship has no helm, no lookout and no order. She is moved by a plan |

**Two are left, one near and one far.**

## 4. Case 10, played

`encounter` as shipped, `chase the brig` given at 10:05 and nothing more said to the helm. The brig is two miles off and makes six knots.

| | The trunk's order | Now |
|---|---|---|
| Under plain sail | 5.4 miles off after half an hour, and not within four for two hours | never more than two and a half miles off; a mile off from 11:25. The brig is as fast as she is |
| `make all sail` given with it | not played | **come up with at 11:21, a cable off** |

## 5. The naval cruise's own test

@@CRUISE

## 6. The tests

New, `tests/test_chase.py`: the helm keeps after her with no other order; a book's point does not end the chase and the captain's does; five orders at the helm that end it, and four others that do not; the order given again; the old bearing; the steady bearing; lost to sight; come up with, under way and lying to; and `lay her aboard`.

A chase in hand is kept in a save: its row in `freesail/core/extra_stores.py`, and a new world of the checkpoint's census that plays it (`tools/checkpoint_names.py`, "chase").

**What was run:** @@RUN

## 7. What moves

@@MOVES
