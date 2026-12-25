# A captain who waits in the outer road for the tide (carried fault 312): the build

By package 134's builder, 25 December 2026, on the trunk c1c9e62d. The design and the ruling on it are in `Design-WaitInTheRoad.md`: THE 19 PORTS whose anchorage is beyond the reach of the road, built as that page has it. This page says what was built, what differs from the design, and what was sailed.

## In brief

- **A captain stopped in such a road by the tide or the wind now goes up when it serves.** Before, he counted himself in port as soon as his anchor was down, and lay there for good.
- **He is not in port while he waits,** his voyage is not done, and he trades when he has gone up.
- **At the other 108 ports nothing changes.** Falmouth has a test of its own that says so.
- **What moves in the days sailed:** @@DAYS

## 1. What was built

All of it is in `freesail/world/captains.py`, but for one line of the squadron's.

| Part | Where |
|---|---|
| The wait is kept with its port, its cause, the place and the time | `Captain._anchor_to_wait` |
| Whether the port's anchorage and mooring both lie beyond her reach | `beyond_her_reach` |
| Not in port while he waits: his tables, his first state, and his squadron's book | `lies_in_port` |
| Once a minute at anchor: does everything serve? Then he weighs | `Captain._wait_for_it` |
| The mark he waited at is counted reached when he does | `Captain._wait_over` |
| How long the flood or the ebb has yet to run | `Perception.tide_left_h` |

**He weighs when all of these hold:** it is day; he can see more than a mile; no boat is away and no work is in hand; the port's tide is running with three hours of it left; and the wind serves as far as the next place where she can lie.

**If the order to weigh comes to nothing** he gives it again after a quarter of an hour.

**After two days** the log says once a day: "(her captain) has waited 2 days at anchor for the tide to go up to Brest."

## 2. What differs from the design page

1. **The wind is asked for a ship that waits for the tide too.** The page asked it only of one stopped by the wind. A captain who weighed on a fair tide with the wind foul for the way in would be stopped again at the first mark.
2. **The wait outlasts the player's hand.** If the player gives her an order and then tells her captain to carry on, he goes on waiting where she still lies within two miles of the place. If she has been moved, he makes a new plan from where she is.
3. **If she never came to an anchor there, the road is still his mark.** An anchoring that is refused leaves her under way, and she has reached nothing.

## 3. What it does not do

- **A captain given the same errand again while he lies in the road** drops the wait with the old errand, and is in port there as today.
- **A ship that goes to sleep while she waits** (taken to far detail) is in port there as today. The far captain reckons no tides, and the page left him out.
- **He never turns to another port** when the wait is long. He says so and stays.
- **A trader's voyage to one of the 19 takes up to a day longer.** This is the design's own consequence, which the lead tells the owner.

## 4. The days for Brest

@@BREST

## 5. The tests

`tests/test_wait_in_the_road.py`, all new:

- the nineteen ports by name, so that a port's file which moves its road or anchorage is seen to move the list;
- in Brest's road he is not in port and her voyage is not done; in Falmouth's he is, as he was;
- each thing that does not serve keeps him at his anchor, one at a time; when all serve he weighs, and tries again if it comes to nothing;
- what he says after two days, once a day;
- the hours a tide has yet to run;
- the mark behind him when he weighs, and still before him if she never lay there or was stopped short of it;
- the player's hand, a new errand, and the squadron's book.

**Truth 7-1113** (slow, new): a merchant brig bound for Brest misses the tide in the afternoon, anchors in the road, and goes up on the next day's.

@@CHECKS
