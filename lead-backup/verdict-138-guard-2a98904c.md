# Verdict, from the guard's side: package 138, 2a98904c (carried fault 302)

**PASS WITH FINDINGS. No must, no should, three mays.**

Read at the stage 14723ac6, in copies of my own. Python 3.11 on Linux.

## The changed guard's test

`test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it`

**Nothing it protected is given up.**

- It asks that the names found be exactly the list less those it looks for elsewhere. The stations'
  state and its words are now among the "elsewhere", so at its own second they must NOT be found.
  That is stricter than before. They are held by the case "her ship strikes".
- `door_seqs[]` is left out by its path only where the two lists are of one length. At 390 a
  difference in length has another name and is still caught; at the other seconds it is compared
  as before.
- The list's words beside `agents[].state` say what the code does: a station let go by the game, or
  stood down by another, is undone; one that left by its own word is kept.
- Plants: the list's test itself fails for 7 of the 14. Of the other 7, four are caught by another
  test of the two files, and three by none (below).
- One of those three, "journals not struck", is a line older than this commit. I made the same
  plant on the first parent (3fbb2016) with its old tests: 84 passed. The old test did not catch it
  either, so nothing was lost here.

## Must

None.

## Should

None. (The other reader's should and may, already taken, are not told again.)

## May

1. **An older game's station that had left before the second.** `_left_again`, where the state held
   is None, sets the station as stationed. If it was released in an earlier second and sends a
   further leaving in the broken one, the fallback makes a whole new leaving, not one after it: the
   log and journal say anew that it left and the station is released; the released second, reason
   and by whom are changed; and the replay by the transcripts has another log and lacks that leaving.
   The bar for good did hold. Reach: only a game taken up from a checkpoint from before package 42,
   whose station has not acted since the load. This mend, tried in my copy, put it right with the
   other older-checkpoint cases still right:

   ```python
   gone = h.agent.released_tick is not None and int(h.agent.released_tick) <= kept
   before = {"agent.leavings": earlier} | ({} if gone else {"agent.state": STATIONED})
   ```

2. **The saver, off and back, is held by no test.** With `h.save_fn = lambda *_: h.last_save` out,
   or with `h.save_fn = saver` out, both files pass (93). The second would cost a station every
   later save of its own, in silence. The code is right: I saw the saver called once only, before
   the fault, and put back after. A case that counts the calls and asks for the saver again would
   hold both.

3. **The strike of the journal a station writes in, where it is in no list** (`_hull_struck`,
   fault.py line 296), is held by no test. Older than this commit, as said above.

## The questions

- **a. The promise for all else: kept.** I set each game beside a copy whose station left by a door at
  the second before, and compared the whole save, the harness, the log and the leavings, then both
  roads of a load. Nothing outside the list differed. Tried: each way of leaving; with the deck;
  standing by; released earlier; let go by the captain or the game in the second and then leaving
  for good; two leavings in one second; captains and an officer of both ships; two stations of two
  ships; a ship done with in the same second; an officer put across by a boat; a visitor.
- **b. The held state is never changed in place.** 450 seconds of the first action, 2 stations, 900
  held states: none changed.
- **c. No save lost or wrongly written.** The last save's name still names the last file. The next
  save has the leaving by both roads, also where the leaving's own save is what broke the second.
- **d. State None:** right for all four ways and with the deck, by the transcripts (the acts' road is
  rightly not offered), but for may 1.
- **e. Another case of a leaving after a release:** right wherever the state is held.
- **f. Slow marks: exact.** 8 of the new file's 9 are listed and are the 8 marked; 15 of the 84 in the
  guard's file, the same.
- **g. Runs.** The new file, `test_clock_fault.py` and `test_conftest_lists.py`, slow in, `-n 2`: 96
  passed.

## Plants (14, each on the new file and the guard's file, slow in, 93 tests)

| Plant | Failed | The list's test fails |
|---|---|---|
| the mend out | 10 | yes |
| the state not set back | 10 | yes |
| the last act's state not put back | 10 | yes |
| saves not turned off | **0** | no |
| the saver not put back | **0** | no |
| a leaving after a release not used | 1 | no |
| the note lost | 4 | yes |
| whoever stood it down | 1 | no |
| the door numbers not cut | 1 | no |
| the station's own journal not struck | **0** | no |
| transcripts not struck | 13 | yes |
| acts not struck | 14 | yes |
| the state not taken as journaled | 1 | no |
| another change made in the leaving | 1 | yes |

The whole output is kept beside this file, in `verdict-138-guard-2a98904c-plants.txt`.

## Tried against read

Tried: a to g, the plants, the old tests with one plant, may 1 and its mend. Read only: the changed
test's logic (borne out by the plants), what the lost saver would cost, that the values within a
held state are frozen.

## Not checked

The whole suite; Windows; a browser; a true door over the network; a true checkpoint from before
package 42 (mine was made by hand); an officer coming home and leaving in the same second (my
copy of that game could not be made); the director's leaving; the owner's save, which I did not open.
