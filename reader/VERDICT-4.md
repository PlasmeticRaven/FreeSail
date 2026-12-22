PASS WITH FINDINGS

# Package 138's tip, dbb53271: the checkpoint's reader, fourth verdict

Read on the stage 9c004bfb, 22 December 2026; the change read is `7538b19e..0778e5df`. Python 3.11.18, Linux, four processors. OBSERVED: I ran it and saw it. INFERRED: read from the code. Plants were in throwaway runs. The crafted checkpoints were made here, written by the game's own writer and read by its own loader, with harmless marks.

**My three musts are mended.** One is left, and it is the exception you took for now: such a save loads as another game, and nobody is told. The plain line you have asked for is the mend of it.

## MUSTS

**M1. The exception: a save made inside a second that keeps its checkpoint is not the game played, and says nothing.** OBSERVED. `freesail/core/replay.py:241`.
- *The game, a true one:* the kept save `m5c-c-37d-officer-tick5400`, of an older build with a station's transcript, taken up here by its checkpoint. A brig was put on the sea and crewed, a captain seated in her, the first ship followed. This captain stood down on the half hour, 06:30:00, in the brig's own turn. This build says it would not replay that game unasked.
- *What is lost:* the first ship's "5 bells.". Her standing order "tend the sheets", due at that second, is given a second late, and so is all that follows from it. My last verdict's case shows how far it can go: a heave of the log not made, and a noon account eight cables out.
- *What the player is told at the save:* only that it is saved, and the digest. *At the load:* "from its checkpoint", with the digest agreeing, and no more. Everything looks right.
- *Is a line needed? Yes, at the save and at the load.* It must say three things: that it was made in the middle of a second; that what the other ships had still to do in that second is not in it; and that it goes on from there a little otherwise than the game that was played. For instance:

  "It was made in the middle of a second. What the other ships had still to do in that second (a bell, a heave of the log, a standing order due then) is not in it, and the game loaded goes on without it."

- *Least mend:* that line from `_saved` where the exception is taken; a mark in the checkpoint's header; and the same line in the load's words where the mark is read. Not tried.
- *The whole mend* is still to put the save off to the second's end, as in my last verdict. It needs no exception, no line and no slower load. I tried it there, on the same two-ship case.

## SHOULDS

**S1. Two more errors of a crafted step stop the second.** OBSERVED. `freesail/evolutions/runner.py`, `NOT_TO_BE_DONE`. A whole number set to a figure without end raises OverflowError, and a tree cut short raises IndexError. *Least mend:* `ArithmeticError` and `LookupError` in the list; the second takes in KeyError. A crafted save spoils only itself by it.

**S2. A kept save falls over when a second ship is crewed in it. Old, not of this change; for fault 226's table.** OBSERVED. The kept save above, a brig put on the sea and made a hull of her own by `station_world`: the next plan of her captain raised "'Nation' object has no attribute 'habits'" out of the tick (`freesail/world/nations.py`, `habits_of`). The nations in that checkpoint were pickled before the field was. The game cannot go on from there. I gave the nations their habits by hand to go on with M1. The table of what an older checkpoint lacks wants this row too, and I would look at the nations' other later fields beside it.

## 1. Taken again after a load

OBSERVED. A captain stood down, saved by the desk's saver, loaded, and taken again by another. The count is how often the new model was asked in 1,300 seconds.

| | Loaded by | Loaded | Never saved |
|---|---|---|---|
| first ship, in its own turn, in a tick | replay (no checkpoint now) | 12 | 12 |
| first ship, by a door between ticks | checkpoint | 10 | 10 |
| second ship, in its own turn, in a tick | replay | 12 | 12 |
| second ship, by a door between ticks | checkpoint | 10 | 10 |

As often in every row, both games taken up at the same moment (in the last and the second row, within five seconds of it).

**Checkpoints written on 7538b19e's stage and loaded here:** four, both roads and both ships. All loaded from the checkpoint with the marks clear. The new model was asked 10 times in each, and a desk's door was signalled over 300 times in 1,200 seconds.

Clearing the marks at the reading is the better place, for the reason you give. It goes over every harness of every hull.

## 2. A save inside a second

**The case on the hour, carried to two in the afternoon.** OBSERVED, both ways about: station on the second ship with the first followed, and station on the first with the second followed. One file is written, with no checkpoint. Replayed, and sailed on three hours beside the game never saved:
- both ships' six bells are there, and the heave at 11:00:39 ("one knot and a half");
- **the noon account is the played game's**: "the account moved a cable to the NE by N", where the checkpoint had eight;
- every line of both logs, both digests and both ships' places are the same at 14:00.

Saved so over an older pair, the older checkpoint is taken away and the new save replays. OBSERVED.

**(b) The loader's check. A parting is not passed as the game played, but it may be passed as "not checked".** OBSERVED. Each was planted in the replay of a save made inside the second, the station on the second ship:

| Planted in the replay | The loader |
|---|---|
| the six minutes before, a line changed on each ship | tells the parting |
| a line of that second which the save has: changed | tells it |
| the same line lost | tells it |
| the same line written twice, the second after the save's last | not told |
| the bells of the ship whose second was still to come: lost | not told |
| that ship turned 29 degrees one second before, with no line of it | not told |

- The three not told are what the save cannot know: it had not those lines when it was written. For the followed ship's log the loader says how far it was checked, and that from there to the end "it is as replayed and not checked". So it claims nothing false.
- Of a save made between two seconds the same extra lines are told, by the log's end. That is as before.
- "After that second" there is nothing to plant: the save ends there. A turn with no line would show at the first later save's marks, and in no save by itself. INFERRED.
- The rule is right as it stands.

**The new words: PASSED.** "It was made in the middle of a second and has no checkpoint, so it will be slower to load." True, plain, and it says what follows from it.
- They are shown after "Saved to ..." by the desk to whoever runs the game (OBSERVED), by the command-line door on its error stream and by the console's watcher on its own output (INFERRED).
- No seat gets them. INFERRED from the three doors. OBSERVED for one station: nothing of it is in what its model was served.

**`World.tick`'s wrapper: sound.** OBSERVED:
- *Another hull's second* runs inside the followed one's, with the mark on throughout; it neither sets it nor takes it off.
- *An error raised inside:* the mark is off after it, the first ship is current again, and the next save has its checkpoint.
- *The pace:* the wrapper costs about half a microsecond. A second of two ships costs about 4,700.
- The mark does not get into a checkpoint: the pickler leaves it out.

## 3. What an expression may touch

OBSERVED. **My crafted checkpoint is refused**: the World class keeps its figure. Each of these was put in the work's params, read through and set upon:

| Given | Read | Set |
|---|---|---|
| a module, a function, a bound method, a built-in function | refused | refused |
| a class of the game, a class of a ship's, a class of a ship's own kinds of state | refused | refused |
| the World, the runner | refused | refused |
| an instance of a class of a ship's part, defined elsewhere | **taken** | **taken** |
| a list, a tuple, a set or a queue, whatever is in it | refused | refused |
| a mapping | by its keys | refused |
| a mapping, a text or a number of a kind of its own, with a mark on it | by its keys; refused; taken | taken, on that one thing alone |

- The part defined elsewhere is by your rule ("or of a kind of one"). A checkpoint can hold it only if its class is on the list.
- The last row changes the one thing in the save and nothing of the program. No harm found.
- **Does a true evolution read a list or a tuple by a dot? No.** I swept again, with the tests' own rigs in it, which the builder's had not: 46 evolutions, 27 ships, 50,692 expressions, none refused, and no list, tuple or set touched. Lists come back from the helpers, as the sails on a spar, and are given whole to other helpers, which read them themselves.

## 4. The wider S2, and S3

- *S2:* the mapping's own name, the ramp not begun, no tree at all, a tree that holds itself, and a pair where three are wanted: each now ends its own work, said in the log, and the second goes on. OBSERVED. Two are left (S1).
- *S3:* cured. With the second ship followed the file is "freesail-seed7-tick3600.json". OBSERVED.
- My old S1 (the false pair with one followed log) is left for after the cut, as you say.

## What ran

`-p no:cacheprovider --slow`, on the stage:

| | |
|---|---|
| tests/test_slots.py | 33 passed |
| tests/test_station_saves.py | 16 passed |
| tests/test_checkpoint_rulings.py | 23 passed |
| tests/test_save_in_place.py | 40 passed |
| tests/test_evolutions.py | 97 passed |
| tests/test_checkpoint.py | 21 passed |

Not run: either tier whole; the desk over a live socket; Windows. `core/gained.py` and the journals' mend are not in this stage and were not read. No command-line agent program was started, and none was on the path of any run.
