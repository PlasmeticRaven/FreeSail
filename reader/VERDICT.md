FAIL

Three musts, all small. The mend itself holds: over an older save, no death I made left half a game or lost both. The musts are a door that writes its save again after the digest is taken (M1), a save now thrown away for want of room for its checkpoint (M2), and the silent swap still open on the first save over an older build's (M3).

Reading of carried fault 162: commits 8c910518 and b9eac240, on the stage d9a0441b (trunk parent 1a1a557e). 22 December 2026. 9aee58f5's own work was not read. Python 3.11.18, Linux. OBSERVED: I ran it and saw it. INFERRED: from the code.

# MUSTS

## M1. The turn door writes its save again in place, after the digest is taken. OBSERVED

`freesail/agents/repl.py`, lines 818 to 822 (`run_turn`). When the station is paused, the door saves the game, reads the file back, adds a key `repl`, and writes the save again with `write_text` on its own name. The one test of this door's pause (tests/test_agents.py) reads the key and never loads by the checkpoint, so I expect it to catch neither fault below (INFERRED; I did not run it).

- **The digest is broken by the game's own hand.** On the trunk such a save loads by its checkpoint. On the stage it loads by replay and says: "the checkpoint beside it is not this save's (it is another game's, saved at the same tick)". That is false. This is new with these commits. For a game that a replay refuses (S1), a paused save would be refused (INFERRED).
- **Fault 162 still stands there.** I killed the process half way through that second write. The save was half a file, and the loader said "cut short or spoilt". The game before it was gone too.

Least mend: leave `repl` out of `save_digest`, and write this second time through `_put_in_place`. Better: give the extra key to `save_to_file`, so that the file is written once. I tried the first half in a copy: the paused save loads by its checkpoint again. Add a test that loads a paused turn-door save and asks for "checkpoint".

## M2. With room for the save and not for its checkpoint, the save is thrown away. OBSERVED

Under a new name the trunk leaves a whole save, which loads by replay. The stage leaves nothing. This breaks your first rule, and the code's own words ("the save is what is owed").

- **At the terminal's console it costs the whole game.** `save` there does not catch the error: on both trees the program ends with a traceback. On the trunk the save is on the disk after it. On the stage nothing is.
- **A second loss the report does not name.** Saving over an old game used to free the old files' room first. Now both pairs must fit at once. With 200 kB free, a pair of 440 kB saved over one of 440 kB is written on the trunk and refused on the stage. The old game stands, but a player near a full disk can no longer save over it.

**Is it forced by the design? No.** `_put_in_place` already leaves the checkpoint out when its place is refused, before the writing and at the move. Only a failure in its writing or its sending to the disk is raised.

**Which serves the player better?** The save alone. It is small (17 kB beside 420 kB here), it is the game, and it loads by replay. A slow load is better than no game. One exception: over an old pair, if the new save alone would be refused by the loader (S1), keep the old pair and say so.

Least mend: in the writing loop, an `OSError` on the second file drops that file and goes on; after the save's move, remove the old checkpoint. I tried it in a copy (without the exception above): in all three cases of the full-disk table where the save fits, it was written and loaded by replay. The truth's case "the disk fills [in the checkpoint]" then fails, as it must: it holds the behaviour I doubt, and would have to be rewritten. The player should also be told: "Saved. There was no room for its checkpoint, so it will be slower to load."

## M3. The first save over an older build's can still load the old game in silence. OBSERVED

A checkpoint from before these commits has no digest, and is taken as it was. Two games from one beginning, at one tick with as many orders; the old pair is of an older build. I killed the process between the two moves. The name loaded the OLD game from its checkpoint beside the NEW save. The loader said only that the checkpoint was written by another build. The report admits this. It breaks your rule ("never a mix in silence"), and every game a player has now is in this state until saved once. The same swap follows with no death at all where the checkpoint's move is refused (Windows, a file held open; INFERRED). It is rare: tick and counts must agree.

Least mend, one test in `matches`: where the header has no digest, the checkpoint's build stamp must equal the save's. Both were always written together by one build. All four kept pairs have equal stamps. Tried in a copy: the new game loads by replay. The words for this case then need their own line, since they give two like sets of numbers.

If you judge the case too rare to hold the merge, this is the one to carry. M1 and M2 are not.

# SHOULDS

- **S1. Between the moves, some games are refused, not loaded. OBSERVED on both trees.** A game with a station's transcript from before package 42, taken up and saved by this build, with an older checkpoint beside it: "Not replayed ... say --replay-anyway". The new save is whole, but does not load without the flag. Not new, and the window is now far shorter. The report should say it.
- **S2. A file system that will not take `fsync` loses the save. OBSERVED with the error planted (EINVAL).** The trunk wrote it. Some network and user-space file systems may answer so (INFERRED). Suppress the error for "not supported" (EINVAL, ENOTSUP), and raise it for the rest (EIO, ENOSPC).
- **S3. Permissions that cannot be copied stop the save. OBSERVED with the error planted (EPERM).** The trunk wrote it. The permissions are a courtesy; the game is not. Go on without them.
- **S4. No second try at a refused move. OBSERVED with one refusal planted.** One refusal, and the save is not written. On Windows a virus scanner often opens a new file for a moment. Try the move a few times over about a second before giving up.
- **S5. "It is another game's, saved at the same tick" can be false. OBSERVED.** It is said of the same game when any field of the save was edited by hand (`chart_marks`, or a key added). Say instead: "it was not written with this save".
- **S6. The checkpoint left out is never said.** With its place refused, `save_to_file` returns as if all were written (OBSERVED), so the harbour says "Saved" and nothing more (INFERRED). The player meets it only at the next, slower load.
- **S7. The console's `save` ends the game on any refusal. OBSERVED on both trees with a full disk.** Older than these commits, but the mend gives it more refusals to meet. Catch `OSError` as the harbour does.
- **S8. ".part" files pile up. OBSERVED that they stay.** Each death leaves up to two, the larger as big as a checkpoint. Clear those older than a day in the same folder at the next save. Until then they eat the room that M2 needs.
- **S9. The turn door's consent state** (`repl.py` 692 and 697) is also written in place under the `--save` name. INFERRED. It holds a consent conversation, not a game.

# TABLE 1. A real death at each point

My own program, not the builder's: a child process killed by SIGKILL at each step. OLD and NEW are two games of one seed, one tick and as many orders. Every line OBSERVED.

| Point of death | Save over an older one: on disk | Loads | New name: on disk | Loads |
|---|---|---|---|---|
| Before anything | old pair | OLD, checkpoint, nothing said | nothing | no such file |
| Side files made, empty | old pair, 1 or 2 side files | OLD, checkpoint | side files | no such file |
| Midway in the save's side file | old pair, 2 side files | OLD, checkpoint | side files | no such file |
| After it, before the checkpoint's | old pair, 2 side files | OLD, checkpoint | side files | no such file |
| Midway in the checkpoint's side file | old pair, 2 side files | OLD, checkpoint | side files | no such file (trunk: NEW by replay) |
| Before each sending to the disk | old pair, 2 side files | OLD, checkpoint | side files | no such file |
| Before the first move | old pair, 2 side files | OLD, checkpoint | side files | no such file |
| Between the moves | new save, old checkpoint, 1 side file | NEW, replay; "not this save's (it is another game's, saved at the same tick)" | new save, 1 side file | NEW, replay; "there is no checkpoint beside the save" |
| Between the moves, old checkpoint without a digest | the same | **OLD, checkpoint: M3** | | |
| After the second move; after everything | new pair | NEW, checkpoint | new pair | NEW, checkpoint |

The trunk, for comparison: midway in the save, nothing loads ("cut short or spoilt"), over an old one or not. After the save and before the checkpoint, over an old one, OLD is loaded in silence. Midway in the checkpoint, NEW by replay.

Under a new name the trunk had the save on the disk before the checkpoint was taken. The stage has nothing on the disk until both are written. So a death in that longer time now loses a game the trunk kept. Under your rule this is "the whole old", which is none. Putting the save in place first under a new name would close it.

## The full disk (a small tmpfs of my own; a save of 17 kB, a checkpoint of 420 kB). OBSERVED

| Case | Trunk parent | Stage |
|---|---|---|
| New name, 100 kB free | "Could not write"; NEW loads by replay | "Could not write"; **nothing on the disk** |
| New name, 4 kB free | "Could not write"; half a save | "Could not write"; nothing left behind |
| Over an old one, 100 or 200 kB free | written whole, since the old room is freed | refused; OLD whole |
| Over an old one, 4 kB free | written whole | refused; OLD whole |

# TABLE 2. Planted faults, tests/test_save_in_place.py with --slow

With nothing planted: 15 passed. All OBSERVED.

| Planted | Caught by |
|---|---|
| The save written in place again | 9 tests: all four deaths, both full disks, both "same tick", the folder in the checkpoint's place |
| The checkpoint moved first | 1: the death between the two files |
| No sending to the disk | **NOT CAUGHT** |
| The digest not compared | 2: both "same tick" |
| A mismatch at the same tick loaded all the same | 2: both "same tick" |
| The side file named as a save, so listed | 3: the deaths before the first move |
| The old pair removed before the new is written | 8 |
| The old pair removed just before the moves | 4 |
| The save moved before the checkpoint is written | 5 |
| Side files not cleared after a failure | 4 |
| The check for a read-only save dropped | **NOT CAUGHT** |
| The words for another game's checkpoint dropped | 2: both "same tick" |
| A refused checkpoint move raised to the player | 2: both "same tick" |

**What no test holds.** None need be a must. The sending to the disk should have a test: count the `fsync` calls before the first `os.replace`; it needs no power cut. The read-only save should have one too, with `os.access` planted. The pipe and the folder that takes no new file can stay as they are. I ran all four by hand, with root's override of permissions taken away: a read-only save is refused and stands; a folder that takes no new file has its save written in place; a pipe is written straight and gets its 17 kB.

# THE OTHER QUESTIONS

**3. The digest.** It is a sha256 of the save's JSON with keys sorted, less `engine`, `build`, `builds` and `system`. It is taken of the save in memory, passed once through JSON's text, so it equals what the file reads back as. It is not read from the disk.
- Two different games share one only if the save's every other field is the same. INFERRED: then a replay would give one game from both.
- Still matched, OBSERVED: a copy in another folder under another name; Windows line endings; other spacing and key order; accents written plain; an edited build stamp; a game loaded and saved again. The gzip's time and name are no part of it.
- Not matched, OBSERVED: any other field edited; the turn door's paused save (M1). A byte-order mark added by an editor stops the load, on both trees.
- An old checkpoint with no digest is loaded, and nothing is said of the missing digest. That is right for a true pair, and wrong for M3.

**4. Old saves.** OBSERVED. All nine kept checkpoints load on both trees with the same log digest, tick and number of lines, and each log has the digest its header gives. The four with a save beside them load by checkpoint on both. By replay alone the letter, the officer and the cutter reach the same digest on both trees; the officer and the cutter are refused without `--replay-anyway` on both. The replay of the longest one (m5c-b-harpy, tick 602100) had not finished on either tree when this was pushed.
The other way: two games saved by the stage load on the trunk parent, by checkpoint and by replay, to the same digest, and sail on alike for 60 ticks. It says the checkpoint, or the save, was written by another build. The new line in the header is passed over in silence.

**5. Windows.** All INFERRED.
- `os.replace` is refused while another program holds the target open without sharing its deletion. Most editors read and let go. A scanner or a cloud-sync program may hold it for a moment (S4).
- The save held: "Could not write ...: Permission denied", or Windows' like words. True, and the old game stands. "Another program may have it open" would help the player.
- The checkpoint held: the save is written, the old checkpoint stays, the digest tells them apart, and the load is by replay. Nothing is said at the save (S6).
- `fsync` is given a file opened for writing, which Windows needs. The folder is not sent to the disk on any system, so after a loss of power the old names may stand. The report says so.
- Copying permissions sets only the read-only mark there, and a read-only save is refused before that.
- The side file's name is legal. A leading dot does not hide a file on Windows, so the player will see it in the folder. It is never listed or loaded by the harbour, which takes only `.json`. It can pile up (S8).

**6. Who writes and reads.** The harbour's `save`, the stations' two savers in `remote.py`, the console and its watcher, the turn door, and `tools/regatta.py` all go through `save_to_file`. Only `repl.py` line 822 still writes a game's save in place (M1). The director has no writer of its own. I found no timed autosave: a station's stand-down or opting out saves. The harbour's list takes `*.json` alone. `tools/bundle.py` and `tools/build_heights.py` use ".part" for files of their own, not saves. No reader holds a save or a checkpoint open past its reading. INFERRED, from a search of `freesail` and `tools`.

**8. The words.**

| Failure | What is said | True? In the game's voice? |
|---|---|---|
| Full disk, the save refused | "Could not write ...: No space left on device." | True on the stage. On the trunk it was false where the save had been written. Plain enough. |
| The same at the console | a traceback, and the game ends | No (S7) |
| Checkpoint left out | "Saved to ..." | True, but not whole (S6) |
| Another game's checkpoint | "Replayed from its journal: the checkpoint beside it is not this save's (it is another game's, saved at the same tick)." | True after a death; false after an edit (S5) and at the turn door (M1). "Journal" and "checkpoint" are the engine's words, but older than this. |
| Half a file | "the file is cut short or spoilt ... an earlier save of the game loads as it was written" | True |

**9. The tiers.** Of these commits, nine lines are added to `SLOW_TESTS`: the four deaths, each a program that plays and saves twice. That is right. Collected on both trees: the fast tier 11132 before, 11152 after; with `--slow` 12297 before, 12342 after. No test left either tier. The rest of the change to `conftest.py` on the stage is the earlier hash's, not read here.

**10. What ran**, on the stage, with `-p no:cacheprovider --slow -n 3`:

| File | Line |
|---|---|
| tests/test_save_in_place.py | 15 passed in 53.98s |
| tests/test_checkpoint.py | 21 passed in 434.69s |
| tests/test_replay.py | 22 passed in 220.36s |
| tests/test_boarding_checkpoint.py | 3 passed in 50.38s |
| tests/test_python_api.py | 10 passed in 69.58s |
| tests/test_server.py | 62 passed in 75.90s |

# NOT DONE

- Nothing was run on Windows, on a network drive or in a cloud-sync folder.
- No loss of power was tried; a killed process does not show what `fsync` is for.
- The mends were tried in a copy against tests/test_save_in_place.py and my own scenes only, not the wider tests. That file gave 14 passed and 1 failed, the case M2 names.
- Neither tier was run whole.
- The stage's saves were tried on the trunk parent with two scenarios, not all.
- The long replay of m5c-b-harpy, on both trees: still running when this was pushed.
