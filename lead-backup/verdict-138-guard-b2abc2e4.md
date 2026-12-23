# Verdict, from the guard's side: package 138, b2abc2e4 (the delta above 2a98904c)

**PASS WITH FINDINGS. No must, no should, three mays.**

Read at the stage f87c90f6 against 14723ac6, in copies of my own. Python 3.11 on Linux.

## Must

None.

## Should

None.

## May

1. **My may 1 on 2a98904c stands; the delta does not touch it.** In a game taken up from a checkpoint
   from before package 42, a station that had left before the broken second, and whose model sends a
   further leaving in it, is made to leave anew: the released second, the reason and by whom are
   changed, the log line is another, and the load by the transcripts has another log and only the
   first leaving. The bar for good holds. Tried again here, for a stand-down before and for a token
   before. In `_left_again` (`core/fault.py`), in place of

   ```python
   before = {"agent.state": STATIONED, "agent.leavings": earlier}
   ```

   these lines:

   ```python
   gone = h.agent.released_tick is not None and int(h.agent.released_tick) <= kept
   before = {"agent.leavings": earlier} | ({} if gone else {"agent.state": STATIONED})
   ```

   Tried on this delta: both cases are then right, and the other six older-game cases stay right (the
   four ways of leaving; with the deck, for good and with a note).

2. **What becomes of the leaving that failed, once the save is loaded, depends on where it failed
   and on the road.** In the stopped game it is always right: released, barred if for good. In the
   loaded game the model may be held again, and seated unasked though it left for good. Seen where
   the act fails at its very start (both roads for the X's captain; the transcripts' road for our
   officer), and by the acts' road for the X's captain where it fails at the note, the record or the
   release (where it fails at the keeping of the leaving, released but not barred). The fault's file says the leaving could not be made again, but not that a load may have
   the model at its station. This wants two faults in one second, and is no worse than before the
   delta. A clause in that line would be enough: "a load of the save may have it at its station
   again".

3. **The put-back name in `itself` is held by no test.** With `named` alone, all 14 pass. I tried the
   one case I could think of that would want it, a stand-down at home and the boat landing in the
   same second: a released station is not moved, so the two names were one. It does no harm. Either
   a word on when it is wanted, or `named` alone.

My other two mays on 2a98904c (the saver off and back; the journal in no list) are not touched here.

## The questions

- **a. Where no leaving fails, nothing changed.** 13 games broken on both trees: the two whole saves
  differ in the build's `rules` mark and in nothing else. Among them: the deck, releases before,
  let go in the second and then leaving, the captains, general authority, a ship done with. Against
  the copy whose station left a second earlier, nothing outside the list differed, and both roads
  of a load gave the same log, leaving and bar. A visitor's leaving, and the saver, are right too.
- **b. Where one fails, the game is whole and loads by both roads.** I made one of two leavings fail at
  six places (the act's start, the note, the record, the release, the leaving kept, after all of
  it), for each of the two ships, for good and as a stand-down with a note: 24 games.
  - The other's leaving was kept and barred by both roads, in all 24.
  - The failed one was not held in the stopped game, in all 24. For a load, see may 2.
  - By the acts' road every log was the stopped game's. By the transcripts' road the failed one's
    ship had another log where it failed at the note or the record (8 of 24), since the replay
    makes the leaving whole. The load does not say so.
  - The new line, with the model's name, is in the fault's file. It is not in the save, the
    player's words, the stations' words or their turns. By reading, the trace also goes to the
    door's own window where the file cannot be written, as before.
- **c. `named` cannot raise, by reading.** `held[1]` lists harnesses only: a boat's crew and a consort
  never seated have none, and an emptied seat keeps its station. A station is set at a harness's
  making, by `move_to` and by one `dataclasses.replace`, never to None. If it ever did raise, it
  would be worse than S1: the line stands before `_put_back`, so the whole second would stay in the
  record. No finding, since nothing reaches it.
- **d. No leaving of another's is let in, by reading.** The leavings looked at are the station's own, so
  the question is only who wrote the words. The writers are "the captain" (fixed words), "the
  director", "the ship", "the world", "the handover", the terminal and the three doors' own names;
  none is a station's name but "the captain", whose words are "the captain's order". A door's reason
  is free text, but its name is not: "the MCP bridge", "the local runner", "the API door".
- **e. Plants**, below: the three you asked for are each caught.
- **f.** May 1.

## Plants (each on the new file, slow in, 14 tests)

| Plant | Failed | Which |
|---|---|---|
| none | 0 | |
| the one outer try put back | 2 | no model's leaving is lost by the failure of another's, both |
| `named` dropped | 1 | one carried to another ship |
| `named` alone | **0** | may 3 |
| the reason by its end only | 2 | another's stand-down is undone, both |
| whoever stood it down | 2 | the same two (on 2a98904c another file's test alone caught it) |
| `named` gathered after the putting back | 1 | one carried to another ship |
| nothing said in the trace | 2 | the failure of another's, both |
| held again where it fails | 2 | the same two |

The output is kept in `verdict-138-guard-b2abc2e4-plants.txt`, with the 24 games of b.

## Runs

- The new file, slow in: 14 passed.
- `test_clock_fault.py` and `test_conftest_lists.py`, slow in, `-n 2`: all passed.
- Slow marks: exact, 11 of 14.

## Tried against read

Tried: a, b, the plants, may 1 and its mend, may 3's case. Read only: c, d, the window's road in b.

## Not checked

The whole suite; Windows; a browser; a true network door; a true checkpoint from before package 42
(mine was made by hand); a second fault in more than one leaving at once; an officer coming home
and leaving in the same second; the owner's save, which I did not open.
