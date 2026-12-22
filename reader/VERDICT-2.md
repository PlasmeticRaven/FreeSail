PASS WITH FINDINGS

No musts. My three musts are cured, each proved again by my own programs. Six shoulds. Two of them are statements in the builder's report that are not so: the words do reach a model's seat (S2), and under a new name the save is not yet in when its checkpoint is taken (S3).

Second reading of carried fault 162: ad0fa4e3, on the stage 08bc26f1 (tip 2c508488), beside the trunk c2cd00de. 22 December 2026. Python 3.11.18, Linux. OBSERVED: I ran it and saw it. INFERRED: from the code. No agent program was started.

# THE ONE THING YOU MOST WANT KNOWN

**An older game loaded in silence in place of a newer save: no way found.** After every death I made, the name loads the whole old pair or the whole new save. When the new save stands beside an old checkpoint, the new game is loaded and the reason said. OBSERVED, over nothing, over this build's pair, and over an older build's.

**No loadable game where the trunk would have left one: one way, small.** Under a new name, a death while the checkpoint is being taken in memory. The trunk had the save on the disk by then; the stage has nothing. OBSERVED by a kill there. The time is short: 0.27 s for the longest kept game (602,100 ticks), 0.03 s for the cutter. "Saved" has not yet been said. This is S3, and moving a few lines closes it.

**The old game kept where the trunk would have written the new one.** These are refusals, and the player is told; the old pair is whole:
- 4 kB free, over an old pair: not room for even the save beside it. OBSERVED.
- No room for both pairs, and a game that is not replayed unasked. The trunk fitted it into the old pair's room. OBSERVED.
- The save held open by another program for more than a second. INFERRED for Windows; OBSERVED with the refusal planted.

# MUSTS

None.

# SHOULDS

**S1. "The older save stands" is said when it does not. OBSERVED.** `freesail/core/replay.py`, `save_and_say`, the test `if said and over and path.is_file() and not _replays(held)`. In a folder that takes no new file, the save has already been written where it stands. If its checkpoint then fails and the game is one not replayed unasked, the older save is said to stand. It is gone, and the new one does not load unasked. I made it with a read-only checkpoint in such a folder. The trunk loses the same file, but does not say it stands. Rare. Least mend: make that test only when the save is still beside its place (`new[0] != new[1]`); otherwise go on, and say the game will load only when asked.

**S2. The words reach a model's seat. OBSERVED.** `freesail/ui/server.py`, `_save`. The page writes its sentence into the ship's log as `driver.saved`, a notable line. I seated a watcher, a captain and a director, with a fake in place of a model, and saved from the page with the checkpoint failing. All three were woken by the line. Their turn's reason read: "a notable event: Saved to ... Its checkpoint could not be written, so it will be slower to load." "Saved to ..." reached them before; the sentence about the checkpoint is new. So the report's "what a model is served: nothing new" is not so at this door. The harm is small. Least mend: keep `alone` out of the line's text and give it to the page in the line's `data`; or let it stand, and correct the report. Yours to rule.

**S3. Under a new name the save is not in before its checkpoint is taken. OBSERVED.** `save_and_say` calls `_checkpoint_file` before `_written(path, held)`. The docstring, the report and the test's name all say "before the checkpoint is begun"; that is true of its writing only. Least mend: where `over` is false, put the save in place first and then take the checkpoint. The test should die in the taking too.

**S4. "A replay you ask for ('replay anyway')" cannot be asked for on the page. OBSERVED.** I saved such a game from the page, then started it from the harbour. It answered 400: "to replay it all the same, say --replay-anyway". The page has no such choice, and `client/` has no such word. The way that exists is the command line. Least mend: end the sentence with how, "start the game with --load and --replay-anyway at the command line". A box on the harbour's page would be better, and is not this package's.

**S5. "Slower to load" is not the whole of it for a game begun under another build. INFERRED.** Loaded from its checkpoint such a game is exact. Replayed, it is sailed again under this build's rules, and may part from the game as played. Over an old pair, the save alone now takes the place of a pair that was exact. The one I tried did not part: the letter's game, sailed on 600 ticks and saved alone, came back by replay to the same log (OBSERVED). The loader says at the load that it was replayed under this build's rules. Least mend: one more clause for such a game, or a line in the report.

**S6. Only a refusal of permission is tried again. INFERRED.** `_moved` catches `PermissionError`. On Windows a file mapped by another program can be refused with another error, which Python gives as a plain `OSError`. The save is then refused at once and the old pair stands, so nothing is lost. Least mend: try again on any `OSError` but no room.

# MY OLD FINDINGS

| Old | Now | How I know |
|---|---|---|
| M1, the turn door | Cured | OBSERVED. A paused game loads by its checkpoint. I killed the turn at six points over a paused save: every one loads by checkpoint with its pause kept. |
| M2, no room for the checkpoint | Cured | OBSERVED, the table below |
| M3, the silent swap from an older build | Cured | OBSERVED. Killed between the moves: NEW by replay, "another build wrote it, and not with this save". |
| S1, a save refused between the moves | Not mended, and in the report as asked | INFERRED: that road is unchanged |
| S2, `fsync` not taken | Cured | OBSERVED: EINVAL planted, written whole. A failing disk still refuses. |
| S3, permissions not copied | Cured | OBSERVED: EPERM planted, written whole |
| S4, a second try | Cured, but see S6 | OBSERVED: refused once, written; refused always, the old pair stands |
| S5, "another game's" | Cured | OBSERVED: "it was not written with this save" |
| S6, the checkpoint left out, unsaid | Cured | OBSERVED at the page; the other doors by the truth's own test |
| S7, the console's `save` | Cured | The truth's own test, run and passed; I did not repeat the full disk there |
| S8, `.part` files | Cured | OBSERVED, below |
| S9, the consent state | Cured | INFERRED: both writings go by `put_in_place` |
| Death under a new name before the save is in | Partly: S3 | OBSERVED |

# THE FULL DISK. OBSERVED

A small tmpfs of my own; a save of 17 kB, a checkpoint of 420 kB.

| Case | Trunk | Stage: on the disk, and what loads | What is said |
|---|---|---|---|
| New name, 4 kB free | half a save, loads nothing | nothing left | No space left on device |
| New name, 100 kB | save and half a checkpoint; NEW by replay | the save alone; NEW by replay | "There was no room for its checkpoint, so it will be slower to load." |
| New name, 900 kB | NEW by checkpoint | NEW by checkpoint | nothing more |
| Over old, 4 kB | NEW by checkpoint | the old pair whole; OLD by checkpoint | No space left on device |
| Over old, 24, 100 and 200 kB | NEW by checkpoint | the new pair, in the old one's room; NEW by checkpoint | nothing more |
| Over old, 900 kB | NEW by checkpoint | NEW by checkpoint | nothing more |
| Over old, a game not replayed unasked, no room for both | NEW by checkpoint, in the old pair's room | the old pair whole; OLD by checkpoint | "there was no room for its checkpoint, and without it this game would not load unasked; the older save stands" |
| The same game, new name | the save and part of a checkpoint; refused unless asked | the save alone; refused unless asked | "There was no room for its checkpoint. It will load only by a replay you ask for ('replay anyway')." |

# THE DEATHS. OBSERVED

A child process killed by SIGKILL at each step: 18 points under a new name, 17 over a pair of this build, 17 over a pair of an older build without a digest. The two games have one seed, one tick and as many orders. A killed process tells the player nothing at the time; the last column is what the load says.

| Killed | Over nothing | Over this build's pair | Over an older build's pair | The load says |
|---|---|---|---|---|
| Anywhere before the save's move | nothing loads; at most one side file | OLD by checkpoint | OLD by checkpoint | nothing; for an older build's, that another build wrote it |
| Between the two moves | NEW by replay | NEW by replay | NEW by replay | over nothing: "there is no checkpoint beside the save". Over this build's: "it was not written with this save". Over an older: "another build wrote it, and not with this save". |
| After the second move | NEW by checkpoint | NEW by checkpoint | NEW by checkpoint | nothing |

On the trunk, a death between the save and its checkpoint loaded the OLD game in silence, and a death midway in the save loaded nothing.

# THE PLANTED ERRORS. OBSERVED

| Planted | On the disk | The next load | Said |
|---|---|---|---|
| `fsync` answers EINVAL | the new pair | NEW by checkpoint | nothing more |
| Permissions answer EPERM | the new pair | NEW by checkpoint | nothing more |
| One move refused, then let go | the new pair | NEW by checkpoint | nothing more |
| The save's move always refused | the old pair | OLD by checkpoint | Permission denied |
| The checkpoint's move always refused | the save alone, the old checkpoint taken away | NEW by replay | "Its checkpoint could not be written, so it will be slower to load." |
| A read-only checkpoint | the save alone | NEW by replay | the same |

# THE `.part` FILES. OBSERVED

Cleared: the game's own name, a day and a minute old. That one only.
Left: the game's own at a minute short of a day, at an hour, and dated ahead; one figure short; one too many; upper case; a letter that is not hex; a capital F; a capital suffix; a line's end after the name; an Arabic figure in it; a letter before it; the right name in another folder; and a link of the right name, with the file it points to.

# THE WORDS, BY NAME

| Words | True? | Plain? | |
|---|---|---|---|
| "There was no room for its checkpoint, so it will be slower to load." | Yes; see S5 | "Checkpoint" is not known to a player, but what follows tells them all they need | PASS |
| "Its checkpoint could not be written, so it will be slower to load." | Yes; see S5 | The same | PASS |
| "It will load only by a replay you ask for ('replay anyway')." | Yes at the command line; on the page there is no way to ask | No: it does not say how | FAIL, by S4 |
| "Could not write ...: there was no room for its checkpoint, and without it this game would not load unasked; the older save stands." | Yes, but for the folder of S1 | "Unasked" is stiff; the last clause is plain, and is the one that matters | PASS, with S1 mended |
| "it was not written with this save" | Yes, and after an edit by hand too | Yes | PASS |
| "another build wrote it, and not with this save" | Yes, for a pair the game wrote | Yes | PASS |

If you want the word made plain once: "There was no room for the file that makes it quick to load (its checkpoint)."

**How the telling reaches each door.**
- **The harbour's page:** in the log's line. That line is read by models too (S2). OBSERVED.
- **The console:** printed after "Saved to ...". INFERRED, and its test passed.
- **The console's watcher and the desk's two savers:** in the line they print for whoever runs the game, not in what a seat is served. INFERRED.
- **The command-line and turn doors:** on the error stream, only when there is something to say. The page of the turn does not hold it. INFERRED, and its test passed. A model that runs that door from a shell of its own would see the error stream.

# THE PIN MOVED: PASS

Old: a disk full in the checkpoint left the older pair, and the save refused. New: the new save stands alone, or its checkpoint goes into the old one's room, and it is said. This is what M2 asked for. The case "the disk fills in the save" still holds the older pair whole.

The truth still fails on the fault it was written for. I put the writing in place back, and 15 of its 33 cases fail: among them all four deaths over an older game, and the disk that fills in the save.

# PLANTED FAULTS ON THE STAGE. OBSERVED

With nothing planted: 33 passed. All twelve are caught.

| Planted | Caught by |
|---|---|
| The save written in place again (the first fault) | 15 cases |
| No room for the checkpoint refuses the save (the old way) | 4 |
| The checkpoint moved first | 4 |
| Both written before the first move under a new name | 1: the new name's save is in |
| No sending to the disk | 3 (not caught before) |
| A failing disk taken for one that cannot send | 1 |
| No second try at a refused move | 1 |
| An older pair given up for a game that will not load | 1 |
| A checkpoint without a digest taken by its counts alone | 1 |
| The older checkpoint left beside a save alone | 4 |
| Any `.part` file a day old cleared | 1 |
| The saver takes the hull it is given (fault 223) | 8, in test_station_saves.py |

# WINDOWS. ALL INFERRED

I looked at the cloud's run 51041054115 during this reading: every job was still queued, so it tells nothing yet.
- **The save held open without sharing its deletion:** the move is refused, tried five times over one second, then refused in words. The old pair stands. The game's lock is held for that second, so the page waits.
- **The checkpoint held open:** the save is in, the move of the checkpoint is tried for a second and given up, and the player is told. Taking the old checkpoint away will be refused too, so it stays. The digest, or the build's stamp, tells it apart.
- **A scanner holding the new file for a moment:** covered by the second tries.
- **Permissions:** only the read-only mark is copied. A read-only save is refused before anything is written.
- **A full disk** comes to Python as "no space" there too, so the right sentence is said.
- **The side file** is not hidden there, and is cleared after a day at the next save in that folder.

# ACROSS THE SEAM: carried fault 223

Nothing in ad0fa4e3's roads writes a checkpoint by a way that mend does not cover. INFERRED. Every checkpoint is made by `_checkpoint_file`, which has two callers, `save_and_say` and `write_checkpoint`. Both take the World of what they are given first, and `save_to_file` goes through the first. The stations' own saves passed at all four doors. With that mend taken out, all eight fail (OBSERVED).

# WHAT RAN

On the stage, `-p no:cacheprovider --slow -n 2`:

| File | Line |
|---|---|
| tests/test_save_in_place.py | 33 passed in 184.23s |
| tests/test_station_saves.py | 8 passed in 61.08s |
| tests/test_replay.py | 22 passed in 162.35s |
| tests/test_agents.py | 109 passed, 1 xfailed in 191.34s |

Truth 7-998 is the whole of the first two files: 41 passed.

# NOT DONE

- Nothing on Windows, and no loss of power.
- Neither tier whole, nor the builder's other files.
- The builder's count that 18 cases fail on the code before was not repeated.
- The mends I propose here were not tried.
- 2c508488 was read only for the seam.
