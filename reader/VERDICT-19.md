**PASS WITH FINDINGS.** No must. One should, two mays. A model that leaves in a second that then breaks has now left: in the stopped game, in every later save, and in that save loaded by both roads and saved and loaded again. **The guard's changed test gives up nothing the old one caught.**

Read: 2a98904c against 3fbb2016, run on the stage c655b4f6 (tree ad861d1c). Python 3.11, four cores, scratch copies; the tests' own stand-ins for models, no real one. TRIED = I ran it and saw it. READ = I read it and reasoned.

## First: the changed test of the guard's

**Nothing the old test caught is now caught by nothing.** The new one is stricter at the one second that changed.

- **What the old test did at tick 390 (READ).** It held the stopped game beside the second before. The watcher's station then differed, held against let go, and the test let that pass because "state" is on the list. That was the fault itself, passed as allowed.
- **What the new one does.** It holds the stopped game beside a game the watcher truly left a second earlier. All the rest of the save must agree, the leaving's own lines and notes among it.
- **I planted three faults, and the new test fails on each (TRIED):** the leaving not made again; a stray line left in the watcher's journal; the broken reply left in its transcript.
- **The two figures taken out by name (READ).** `sail_salt` differs because two copies of the game are compared; every other second tried still holds it. `agents[].door_seqs[]` is only the number of the act, one higher because the lost reply had used one. A number too many or too few is still caught there, since that shows under another name (my first plant showed it).
- **"state" and "state_words" need not be found here any more (READ).** The test beside it requires both, in "her ship strikes", and passed here.

## SHOULD

**S1. If one model's leaving cannot be made again, no later one is tried. TRIED.** `freesail/core/fault.py`, `stopped`: the stations are gone through in one `try`. I had our model and the X's both leave for good in the broken second, and made the act fail for ours. The X's was then never made again. In the stopped game both still stand as gone; but in the later save, by both roads, **the X's model is held at its watch and barred from nothing**, though nothing was wrong with its own leaving. That is fault 302 again for a model that had no part in the failure. It is not a must, since it takes a failure inside the guard, two leavings in one second, and I had to make the failure by hand.

*Least mend, tried:* put the `try` round each station's own leaving, and add each error to the trace. The X's model is then gone and barred by both roads.

## MAY

**Y1. The line between its own word and another's is drawn by the words of a reason. TRIED.** A stand-down by the captain with the reason "its own word" is taken for the model's own, and kept. I know of no way a player comes to give just those words. *Mend, tried:* ask also that `left.by` is the station itself, "the officer of the watch".

**Y2. A note written in the same reply as the leaving is lost. TRIED.** A model that writes a last note in its journal and stands down in one reply: the leaving and its handover note are kept, and the journal's note goes with the second. It was so before, and the save written at the leaving has it. By the reasoning of this commit it is the model's word too. I only ask that you weigh it.

## What you asked

**a. The line: right. TRIED.** Stood down by the captain, and by the director, in the broken second: undone, and a load has the station held, as before. In the stopped game itself the station still stands as let go, which is also as before. A model's own is kept: `opt_out`, and a stand-down with a long note with brackets, colons and a new line in it, which came back whole. (Y1 is the one gap.)

**b. For good: YES. TRIED.** Barred in the stopped game, in the next save, by both roads, and after a second save and load. I asked for the captain's, the officer's and the watcher's seat on both ships. I tried it for our officer, a watcher, an officer in the launch, a model captain of the X, a director, a visitor aboard the X, a man whom the boat landed in that very second, both ships' models at once, and one that had stood down three seconds before and then sent the word for good. In each the loads were the same as the stopped game in every log and journal, and in who is held. Another model seated afterwards in the stopped game is held in the loads, and the one that left stays barred.

**c. When the act fails: never held again in the stopped game. TRIED.** The model stands as gone, and barred. In a later save it is not so by every road: by transcripts it is held again, since the act is not in its record; for ours, by the acts, it was gone. The trace says that the second could not be taken out. I made the act fail before it had done anything; a failure half way through I only READ, and the same lines answer it.

**d. The deck. TRIED** with the officer of the watch, who had it and left for good: he has it no more, in the stopped game and in the loads, and no other station has it, so it is the captain's. The ninth case, the lieutenant who stands down and then leaves, is the builder's test and passed here.

**e. The cost: none that matters. TRIED.** Two ships with three stations: what is held each second takes about 2.3 microseconds, against 1.4 to 2.2 before, my timings being rough. A second of that game takes about 5,500.

**f. The open half: not made worse. READ.** The save written inside the second is not touched by any line of this commit.

Also TRIED: a game whose stations' acts are in no record. The leaving is kept by transcripts, and barred.

## What ran

- `pytest --slow -n 2` on the stage, nine files: **406 passed, 1 expected failure, none failed**. They are leaving_in_a_broken_second, clock_fault, stopped_saves, consent_promises, ship_not_there, replies_placed, set_from_outside, agents and between_hulls.
- The changed test alone, with each of my three plants: failed each time, as it should.
- With my mends for S1 and Y1 only my own scenes were run, no tests.

## Not checked

- The whole suite, both tiers, Windows.
- A model's token as bare text in my own scenes: the builder's cases have it, and passed.
- A true door, and a leaving that comes through it while the second runs.
- Fault 300's mend together with this.
- Any real model, and any saved game of the owner's.
