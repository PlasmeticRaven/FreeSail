FAIL

# The prize (carried fault 221; package 134): be8aa737, and 76922d3c above it

Read and run on the stages 46503d58 (the old tip) and 3a4c3124 (the new, tree 4b096a6f), beside the trunk be8fab3c; Python 3.11. No agent program was started and no model's API was called: every model in it is a script. My scripts are in `prize-28/`.

**Three musts were found; two are closed on the new tip, and one is open.** M3: a prize let go off her port turns back to sea when the player sails on. `prize-home` as shipped does what it claims at every seed I sailed.

## MUSTS

**M3, OPEN. Let go off her port while the player stays at sea, she turns back within sight of her road.** (Sailed; both tips.) The two ships of `prize-home` begun five miles off Falmouth's road at 04:00, the wind fair for her. The player is told "Deux Frères parts company, to make her own way into Falmouth."

| | what she does |
|---|---|
| the Amazon hove to where she was | at anchor in the road 70 minutes after |
| the Amazon sails on | 1.8 miles from the road at 50 minutes; the Amazon is then over six miles off, and she is put to far detail; she puts about and stands out to sea. Ten hours in she is back within 5.2 miles, is put to far detail again, and is sent out again |
| the same in four winds of mine (as begun, north, onshore, a fresh westerly), old tip | not in after nine hours, at any |

Cause: `Planner.joining_the_track` is asked only by the full captain (`captains.py`). The far body's `_plan` (`brains.py`) lays the port's whole track, whose first mark is ten miles behind her. `prize-home` does not show it, because the Amazon goes in too and stays near.
*Least mend, tried in a copy (`trial_mend28.py`):* in `brains.py`, `_plan`, where her captain was let go from company, pass the legs through `joining_the_track` too. She is then in port some 80 minutes after. `test_prize_home`, `test_prizes`, `test_squadrons` and `test_brains`, fast tier, pass with it: 53. No more was run on it.

**M1, CLOSED. Truth 7-1105 sailed one seed and not six.** It set `sf.scenario.seed`, which nothing reads, so all six cases were seed 7. The test now gives the seed in the call, and asserts it.

**M2, CLOSED. A prize whose captain's station a model holds was left with no book, and not told why.** By my own scene again: she keeps her book, her station and her place in the set; the player is told of no way of her own; and the model is told (below).

## SHOULDS

**S1. The player is told what his deck could not see.** (Sailed, half an hour before midnight, the prize a mile and a half to two miles off and not made out.) "Deux Frères parts company, to make her own way into Falmouth." came at the minute she was let go. The same with "The prize Deux Frères has gone down", though the trunk also told that unseen ("Deux Frères has gone down"). The aground line does wait till she is seen. *Least mend:* keep the parting line till she is made out, as the aground line is kept.

**S2. "Once" is once for ever.** (Run.) A model told at 10:03 that the land is close, then well off the land by her account, then close to it again: nothing is said the second time. Nothing in the code takes the two marks back (`told land`, `told gone` in `Squadron.made`). A model who joins later would not be told of either in words (read, not tried). *Least mend:* forget the mark when neither holds any more, and when the station changes hands.

**S3. A model whose door was silent is not told in words that his ship was let go.** (Played.) After an hour of the game with no reply she was let go. The model was shown that the deck went to the captain while it gave no reply, and that the captain is "on passage (carry the prize to Falmouth)". Nothing says that she has parted company, or why. *Least mend:* write the line `prize.parted` in her log here too.

## WHAT WAS ASKED

**1. `prize-home` as shipped.** The seed given properly, no order given.

| | seeds | the prize |
|---|---|---|
| mine, to midnight, old tip | 23, 61, 137, 271, 404, 619, 1066, 1588, 2024, 3141, 5555, 7919 | at anchor at all twelve, 0.13 to 0.50 of a mile from the road's mark, between 17:18 and 18:03; never struck |
| the truth's other five, to 20:00, old tip | 11, 31, 42, 101, 9001 | at anchor at all five; never struck |
| mine, to 19:00, new tip | 23, 619, 3141, 5555 | at anchor at all four, at the same second as on the old tip; never struck |

The player's Amazon took the ground at 619, 1588, 3141 and 9001: the known fault, not counted.

**2. The three conditions, and none of them.** *Off her own port:* by scene, three minutes after the start. *The land close:* by scene off the Lizard, 14 miles from the road, let go at seven minutes. *Her captor gone in:* by the builder's tests alone; I made no scene of it that did not meet another condition first. *None:* in the open sea, for an hour and a half by night; with her captor heaving to, filling, tacking, bearing away and wearing; and in 38 knots of wind. Both ships end where they do on the trunk to the last digit, and the player's log is the same line for line. Her own log differs only by the new line of her book, "bearings", where that book is loaded. `give chase` found no stranger to chase, so a real chase was not tried.

**3. What the player is told.** The parting once, in every scene; both prizes by name where there were two. See S1.

**4. Other prizes.** *Taken in play* (`take possession of her`): in company as on the trunk, to the same place after 40 minutes; that far out at sea nothing lets her go, and I did not sail her home. *Two prizes:* both let go in the same minute, each named. *The player's own order aboard her:* old tip, her captain stands aside and she is not let go. *A model:* M2. *A port that is not her captor's:* by the builder's tests alone.

**5. Saves.** (Old tip.)
- The trunk's, a prize in company, loaded on the stage: it opens by both roads. By checkpoint, by replay and never saved, she is let go at the same second and is in the same place to the last digit at 1.8 hours. The replay says that her log parted, which is so: her book has a new line.
- The stage's, made 15 minutes after she was let go: the same place and the same two logs by checkpoint, by replay and never saved.
- A save with a held prize, on the new tip, was not tried.

**6. `tests/conftest.py`.** The seven lines name truth 7-1105's six cases in `SLOW_TESTS`. Nothing changes for any other test; its own check (`test_conftest_lists.py`) passes. It does mean that the push check never runs that truth.

**7. The mends undone (`plants28.py`, `plants28b.py`),** against the fast tests of `tests/test_prize_home.py`:

| undone | |
|---|---|
| her captain not told that she left (old tip) | caught, 7 tests |
| **the rule never asked, so no prize is let go** | **old tip: NOT caught by any fast test;** new tip: caught, by the player's-hand test |
| the cast of the lead not put off; a prize let go not watched; an order to her sends her back out; her loss told as an enemy's (old tip) | each caught |
| new tip: a held prize let go all the same | caught, 3 tests |
| new tip: the holder not told | caught, 4 tests |
| new tip: told again every minute (the land's line) | caught, 2 tests |
| new tip: the book struck at a parting by order; the parting not remembered for when she is his again | each caught |

**8. My two musts:** closed, as above.

**9. The two urgent lines.** The first wakes a model standing by: written at the minute, and the model has its turn one second later, with the whole sentence as the reason and in its log. It came once in 35 to 90 minutes of play. The second ("is gone in", "has come to an anchor") I did not meet in play. In time? By the builder's run two hours pass between the first line and the ground; in mine she was told five and a half miles off the road.

**10. A silent door.** An hour of the game with no reply at all. A model that only stands by has replied, and was not taken for silent in 85 minutes; I did not try one that is only slow to answer. After the hour the captain's judgement stands in, and she was let go a minute later. For what the model is told, see S3.

**11. Parted by an order, her station held.** *Detached:* she keeps her book, and her log says "We are of the company no more: detached by order. The order to keep our station stands till our captain ends it."; the model is woken by it. *The set dissolved:* the same, with "the set dissolved". *The signal:* "part company" is made as No. 18, the convoy to disperse; her log has it seen and read, and she stays in the set, since obeying is the model's. That is as I would have it.

**Tests run.** 3 to 4 processes at a time, 2 of them test workers at most.

- Old tip: `test_prize_home.py` whole with its slow tests, 17 passed (its six seeds all seed 7); `test_prizes`, `test_prize_scenarios`, `test_squadrons`, `test_water`, fast tier, 41 passed; `test_conftest_lists`, 3 passed.
- New tip: `test_prize_home`, `test_prizes`, `test_prize_scenarios`, `test_squadrons`, `test_water` and `test_conftest_lists`, with their slow tests: 71 passed, truth 7-1105 at its six true seeds among them.
- `ruff check .`: all checks passed, on both tips.

## NOT CHECKED

- The 49 shipped scenarios, the truths at large, and the rest of the suite.
- A chase, thick weather, a convoy, a prize of another nation's captor.
- A day of the four winds: they were sailed nine hours, on the old tip.
- The report and the primer, but for what I met in play. The primer does not say that a prize sent in is given a far plan when the player leaves her.
