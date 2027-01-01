# Carried fault 612, `2acc26a0a`: the weather's centre goes with a ship and never with who is watched

Player B, 1 January 2027. By play, under Python 3.11, with 188c69f78 beside it. Stand-ins only; nothing of the game changed.

**PASS. No must, no should.**

| Played | 188c69f78 | 2acc26a0a |
|---|---|---|
| A day's cruise south-west from the Lizard, a prize bound in to Falmouth 717 km off; the drivers follow her one hour and come back; beside it a copy where nobody followed (`reader/play/fog/prize-far.py`) | In the hour she is followed the captain's weather goes from clear, 1025.9 hPa, 6.8 knots to detached clouds, 1013.2 hPa, 1.2 knots. The one system is dropped and had not come back at the 1st, 6th or 12th hour after | The captain's sky, glass and wind are the same to the last figure before, in that hour, and at the 1st, 6th and 12th hour after, and so are the systems. The prize has her own weather where she is |
| The thirtieth hour after the same look | 1010.7 hPa and 11.0 knots, where nobody followed 999.7 hPa and 26.5 knots; all thirty hours apart | the same, 999.7 hPa and 26.5 knots; no hour of the thirty apart |
| The nine games again, every line of the log | | 0 lines differ in each of the nine |
| The captain takes command of a brig at Falmouth, his first ship left to drift off and go to sleep (`reader/play/fog/command-centre.py`) | asked about the brig | at every hour the systems are asked about the brig's place, where he is, and not the first ship's, 14 km off at the fifth hour. She falls asleep by the fourth |
| The observer's day | | no time compared is apart. Saved with the eye in mid ocean, it opens by all three roads to the same end |
| `tests/test_pinned_sky.py`, fast tier | | 22 passed |

**What each run could show**
- The prize was put where she was by the owner's order, as already taken. I began the whole road (taken off the Lizard, sent in, left three days behind) on both trees and stopped it: twelve hours in she was only 37 km off. It was too slow to finish here.
- The brig lay at Falmouth, so the centre had no cause to move, and the two trees agree there. What the play shows is whose place is asked about.

- The prize's people had retaken her at the 21st hour, before the drivers followed her. She was still the ship far off that the play wants, but no longer a prize.

**An edge, not this commit's.** One line of the captain's log differs on 2acc26a0a: the weather of the hour at which the drivers were still following the other ship ("Clear, fine; the glass 30.29...") is not written in his log. It is missing on 188c69f78 as well.

**Not done:** the two slow tests of `test_pinned_sky.py`; following the laid-up first ship from the brig.
