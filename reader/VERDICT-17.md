**PASS WITH FINDINGS.** No must and no should; one may. The save made as a model leaves another ship now loads rightly by the acts, in this build **and in the gate's build** (the tag `gate-m8a`, a945f8c2). In every case I made, the entry went to the right ship, the right station and the right man. Without the mend the same saves load wrongly in the gate's build, as the entry of carried fault 300 says.

Read: 0a3b8c56 against its parent ca084ce7, on the stage 8c7e4ec5 (tree c2d18a0b). Python 3.11, four cores, scratch copies; the tests' own stand-ins for models, no real one. TRIED = I ran it and saw it. READ = I read it and reasoned. "By the acts" is how a save is loaded after an update; "by transcripts" is how a build loads its own.

## MAY

**Y1. The player's own seat aboard another ship. TRIED.** The player follows the X and is seated at her watch. Every save now has one more entry, the state of that seat; and a save loaded by the acts and saved again has one more each time (5, 6, 7, 8 entries through four saves, where it was 4 each time). For the game's first ship it has always been so. The entries are true, the seat loads rightly in both builds, and nothing is lost: the save only grows by a little at each load. It comes of the seat's state not being marked as written down when it is made and when a load sets it. It can wait. But claim 2 below is not quite true as written.

## The builder's four claims

1. **8 of the 16 fail without the mend: TRUE. TRIED.** Exactly the eight of the model aboard the X.
2. **Only the save at a consort's leaving changes: TRUE but for Y1. TRIED.** I made 34 saves with the mend and without, and compared them. The saves made at a leaving from another ship differ by one act, and by nothing else but the build's stamps and the salt. Those made later, or at our own ship's leaving, or at six odd moments through half an hour with both ships crewed, are the same.
3. **An older build's save loads here as it did: by reading, I agree.** The commit changes only what is written, not what is read.
4. **This build's own replay by transcripts passes in all 16: TRUE. TRIED**, and in all my own cases too.

## What you asked

**a. The right ship, station and man: YES, in both builds. TRIED**, by the acts and by transcripts. What I compared after each load: each seat's ship, station, model, whether it is held or left, the man at it by name, its notes, who is barred from what, and every ship's log.
- a model leaves the X for good, or stands down, with our ship followed or the X;
- the same by its own reply, inside a second;
- a model leaves the launch;
- our officer, visiting the X, leaves there; and the X's officer leaves while ours is visiting her;
- the player is seated at a watch while the X's model leaves.

All came right in this build and in the gate's, but for one thing which is older (below). Of the saves made without the mend, the gate's build has the leaver held again each time, and one that left for good is barred from nothing. *READ:* the code that puts an act on its ship is the same, line for line, in both builds, and the new entry names the ship as every other act of hers does.

**b. The journal and the bar. TRIED.** The emptied seat holds the journal of the model that left it, with its last line, "Left the game by ...". A model that left for good is barred from **every** seat I asked for, the captain's, the officer's and the watcher's, on every ship, and not only from its own. One that stood down is barred from none.

**c. A model that leaves one ship and is seated aboard the other: nothing is crossed. TRIED**, from the X to us and from us to the X, saved at once and again as it left the second seat. Each ship's journal holds only what was written in her, each seat its own state, and each entry its own ship.

**d. Both leaving in one act: right. TRIED.** I had one model's leaving happen inside the save of the other's, both ways round. The two notes and lines come in the order they were made. The two states come last: whichever left second had not yet been written down, and is added at the end with its own ship's name. Each state is for its own station, so their order does not matter to a load. Both are left, both barred, in both builds.

**e. A leaving in a second that then faults: a little better, and otherwise the same. READ, and TRIED since it was quick.** I had the X's model leave in a second that then broke.

| | without the mend | with it |
|---|---|---|
| the save written at the leaving, inside that second, by the acts | the model is held, and not barred | left, and barred |
| any save made after the stop | no leaving in it | the same: no leaving in it |

So the file written at the moment is now right for another ship, as it was for ours. The builder's word is true: the guard strikes the act, and marks the station's state as already written down, so no later save has it. In the stopped game itself the model still stands as gone and barred, and a load of the later save has it at its watch again. Nothing here makes that worse.

## Seen beside it, older, not this commit's

A visitor's notes, loaded by the acts, are put in the journal of whoever holds the station of that name aboard the ship he visits. It is the same with and without this commit, and in the gate's build. Package 138 has the mend for it. TRIED.

**Joining package 138:** I tried the join with 0ec6c14e in memory only. The one clash is the list of slow tests in `tests/conftest.py`; `acts.py` joins by itself. I did not run the two together.

## What ran

- `pytest --slow -n 4` on the stage: consort_leaving_saved, replies_placed, clock_fault, between_hulls, boat_hull, consent_promises, seat_hook: **158 passed, none failed**.
- `pytest --slow -n 4 tests/test_consort_leaving_saved.py` on the parent, ca084ce7: 8 of the 16 failed.
- My own: 38 saves made with the mend, each loaded by the acts in this build and in the gate's; and the same made without it, loaded in the gate's.

## Not checked

- The whole suite, both tiers, Windows.
- The callers of `saved`, the journaling twice, and the slow marks, which are the guard's reader's.
- A prize, or a model captain aboard another ship.
- An older build's save run on this one (claim 3 is by reading).
- Any real model, and any saved game of the owner's.
