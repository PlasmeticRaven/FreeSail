# Verdict 21: the officer is told that the hands are too few (c8a82e03, on the stage `claude/trial-7`, cb961caf)

The second reading, by the code. Read on **Python 3.11.18**, stand-in seats only, against the trunk, be8fab3c. The scene and what the player sees are the outside door's reader's.

## The result

**FAIL, one must, small: the mark outlives the officer it was set for.** The rest is sound. No game without a station is changed, the three roads make one game, and what the officer is told was true every time I set it beside the log.

## MUST: a relief is told of "your order" that it never gave (played)

The cutter's officer orders the topgallants and the yards square behind the mainsail, is told that there are not hands enough, and stands down. Another model is seated there, gives no order, and stands by until eight bells. It is woken twice, at 481 and 771: "**Your order that waited for hands is in hand**: There are the hands now to set the topgallant, and they are at it."

It gave no such order, and the stand-by it chose is ended by it. The mark holds the station's *name*, and `_manned_in` asks no more than that. With nobody seated after, the two lines go into the log for an empty station: harmless.

A relief may well want to know that work ordered before it is begun. It is "your order" that is wrong, and the wake.

## 1. The mark in `freesail/core/world.py` (read, and tried)

- *What it is:* the station's name, under `told_few`, in the params of each piece of work that waits. `World._submit_awake` counts the work begun before the order, and calls `Runner.hands_for` after it with the station.
- *In a save:* no. A save holds orders and acts, and a replay sets the mark again.
- *In a checkpoint:* yes, with the work. One made on the stage loads there with every mark. One made on the trunk loads on the stage without any, and goes on as it was.
- *Cleared:* as the hands come to the first of the order, from all of that order's work. With a belay it goes, since the work goes. **Not when the station is let go:** the must.

## 2. No game without a station is changed (read, and proved)

- *The paths:* in `world.py`, only for an actor who is a station's. In `runner.py`, `_begin` calls `_say_manned` for all work, which returns at once where there is no mark. `tools.py` and `harness.py` run only for a seated model.
- *The player at an officer's station* is another actor ("the officer of the watch (the player)"): the same orders on the cutter give the same log on both, to the digest.
- *The shipped days,* nobody seated, trunk beside stage, every ship's log:

| Scenario | Hours | Ships with a log | Lines | Of them, work waiting for hands | Trunk and stage |
|---|---|---|---|---|---|
| gate-4c-day | 24 | 1 | 546 | 9 | the same |
| naval-cruise | 12 | 1 | 561 | 18 | the same |
| convoy | 3 | 1 | 247 | 26 | the same |
| first-action | 3 | 2 | 790 | 16 | the same |
| captive | 3 | 2 | 1,303 | 263 | the same |

No `evolution.manned` in any.

## 3. The same judgement? A copy, that need not be one

`hands_for` calls the same small functions as `_take_hands` (`hands.request`, `_watch_too_few`, the pool, the aloft), but it puts them together again itself, and leaves things out: the guns lending hands at quarters, a spar's work giving way, the hands of an all-hands manoeuvre topped up, a whole lateen's party.

**It comes true all the same, for a reason it does not say** (measured). The order itself has already sent the work through `_take_hands` when the answer is made. Over 300 orders at random in three ships, one of them at quarters, "not hands enough" was told 49 times. Each time the work had already asked for its hands, been refused, and been marked `waiting_for = "hands"`. The second asking only finds again what the first left there. So I could not make it untrue: not at quarters, with the guns lending, nor with a wreck in hand that gave way, nor with several orders in one second.

**SHOULD 1: read what the manning left, and do not ask again.** `waiting_for` and `assignment` on the new work say it all. As it is, the copy is right only while the first asking comes first, and nothing holds that. Reading it would also close the one gap I found: now and then an order is told nothing, though some of its work waits for hands by the log's own line, because that work also stands behind older work (3 of the 702 orders I set beside the log; "not hands enough", told 134 times there, was never untrue).

## 4. The three roads (played, every line)

A game of six orders on the cutter, saved while four pieces of work waited, and again at the end; each loaded by checkpoint, by the transcript and by the acts:

- the four marks are there after each load, and the log up to it is the play's, line for line;
- run on, the line and the wake come at the play's seconds;
- **one line and one wake for each order**, three of each over the game, and none twice.

*An older save* with such an order, made on the trunk and replayed here: two new lines and nothing else another, and the loader says that it parted. As the builder says.

## 5. The tests: each of the four parts is told of (tried)

| Taken out, in a copy | The new tests |
|---|---|
| the answer's words | 3 fail |
| the mark | 1 fails |
| the wake | 1 fails |
| the new line | 1 fails |
| *and five more of mine:* | |
| **the hands let go again after the asking** | **all pass** |
| the other marks of the order cleared ("once") | all pass |
| the wake in flight (`IN_FLIGHT`) | all pass |
| a sleeper not woken | all pass |
| only this station's line wakes it | all pass |

**SHOULD 2: the test that "nobody is taken" asks nothing.** It calls `hands_for` *before* the order is given, when there is no new work and it returns at once. With the letting go taken out, hands stay taken for good by work that does not exist, and the tests pass. It wants an order that waits, and the hands counted before and after the answer. Should 1 would take the whole question away.

**SHOULD 3: "once" is not held.** The test compares only the first two lines. An order for three yards, each of which would say it, passes with the clearing taken out.

## May

The wake in flight, the sleeper and the other station's officer have no test (the last three rows above).

## Tests, Python 3.11

`tests/test_officer.py` and `tests/test_checkpoint.py`, slow tests in: 103 passed.

## Not checked

- The scene by play, the wake by each stand-by, and what the player's log shows: the other reader's.
- A station on a consort, or a visitor's, told so. The 74.
- The rest of the suite: my plants were run against three tests of `tests/test_officer.py` alone, so another file may tell of one.

I changed nothing of the game on any branch: the parts were taken out in a copy, since deleted. My scripts are in `reader/probes/p21`.
