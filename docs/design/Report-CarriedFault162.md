# Carried fault 162: a save cut short leaves the old one whole

Package 138's builder, 22 December 2026.

## 1. The fault

`replay.save_to_file` wrote the save with `path.write_text` on its own name, and the checkpoint beside it the same way. A server that died in the middle of a write left half a file, and the game saved there before was gone. A disk that filled did the same.

## 2. The mend

`core/replay.py`. A file is written beside its name, sent to the disk, and put in place in one move (`put_in_place`).

- **Over an older game,** the save and its checkpoint are both written and on the disk before either is moved, where there is room. Until then a death leaves the older pair as it was. The save is moved first.
- **Under a new name** there is nothing to keep, and the save is in its place before its checkpoint is taken.
- **The save is what is owed.** A checkpoint that cannot be taken, finds no room, or whose place refuses it is left out. The older checkpoint is then taken away; if it was room that lacked, the new one is tried once more in the room it left.
- **But an older game is not given up for one that would not load.** This build refuses to replay some games unasked (another build's, with a station's transcript from before package 42). Over an older pair, with no checkpoint to be had, such a save is refused and the older pair stands.
- **A death between the two moves** leaves the new save beside the older checkpoint. The loader told them apart by the seed, the tick and the counts of orders, and two games from one beginning can have all of these alike: the older game was loaded and nothing said (so on the trunk). The checkpoint's header has now the digest of the whole save it was written with, but for the stamps of the build.
- **A checkpoint from before the digest** is its save's only where the two bear one build's stamp; they were always written together. So the first save over an older build's game cannot be swapped for it.
- **A move refused** for any reason but want of room is tried again, five times in a second: on Windows a scanner, or a folder kept elsewhere, holds a new file for a moment.
- **A file system that has no sending to the disk,** or keeps no permissions, costs no save. A disk that fails does.
- **What a death leaves behind,** `.freesail-<twelve figures>.part`, is never listed or loaded, and is cleared at the next save in that folder when a day old. It is told by the whole of its name; no other file is touched.

Kept as they were: a save through a link writes the file it points to; the old file's permissions; a file that may not be written is refused; a pipe or a device is written straight, and so is an old save in a folder that takes no new file (there the fault stands as it was).

### 2.1 What the player is told

After "Saved to ...", at every door that says it (the page, the console, its watcher, a seat, the desk, the runner on its error stream), and at each only where a checkpoint was wanted and there is none:

| | |
|---|---|
| no room | "There was no room for its checkpoint, so it will be slower to load." |
| anything else | "Its checkpoint could not be written, so it will be slower to load." |
| and this build would not replay it unasked | "There was no room for its checkpoint. It will load only by a replay you ask for, and may not come back as you played it: add --load "THE SAVE'S WHOLE PATH" --replay-anyway to the line that starts the game." |
| the older pair kept | "Could not write ...: there was no room for its checkpoint, and without it this game would not load unasked; the older save stands." |

- **How a caller is told:** `save_and_say` gives the path and the words, or the path and "". `save_to_file` gives the path alone, so the Python door is as it was.
- **What a model is served:** nothing new. The page's line "Saved to ..." is in the ship's log, where it wakes a station (so on the trunk; carried fault 232). The sentence about the checkpoint is beside it in the line's `data`, and the page adds it for the player.
- **"Slower to load" is not all of it** for a game begun under another build: replayed, it is sailed again under this build's rules and may part from the game as played. The loader says so at the load.
- **At the load,** a checkpoint not its save's: "it was not written with this save", or, from before the digest, "another build wrote it, and not with this save".
- **The console's `save`** says "Could not write ..." and goes on. It ended the program with a traceback.

### 2.2 The turn door

The runner's turn door (`agents/repl.py`) saved a paused game, read the file, added when it was paused, and wrote it again in place: half a file where that was cut short, and, with the digest, a checkpoint no longer its own. The note is given to the save now and the file is written once. The door's consent state goes by the one move too.

## 3. The truth

7-998 (`tests/test_save_in_place.py`; the stations' own saves are carried fault 223, `Report-CarriedFault204.md` §7). The files are read byte for byte against a copy of those before.

- A program of its own saves over a game and dies half way through the save, half way through the checkpoint, or before the first move (the older pair is whole); between the moves (the new save loads by replay); and, under a new name, half way through the checkpoint (the save is there).
- **The disk fills in the checkpoint. Old (b9eac240): the save refused, the older pair whole, and under a new name nothing. New: the new save, alone, and said.** In the save: the older pair whole, as before.
- The older pair's room used for the new checkpoint; an older pair kept where the new save would not load unasked.
- Two games at one tick, her own ship and another followed; a checkpoint from before the digest.
- Each file sent to the disk before it is moved, by what the system was asked; a read-only save refused, by the system's answer planted; a move refused twice, and for ever; what a file system will not do.
- What is cleared, and eight files of a player's much like it that are not.
- Every door's words; the console going on; a paused turn-door save loading from its checkpoint (in `tests/test_agents.py`'s own pause).
- A folder in the checkpoint's place, a checkpoint that cannot be taken, a link, the permissions.

Held by no test: a pipe, and a folder that takes no new file. The lead's reader ran both by hand. Nothing was run on Windows before the lead's whole run.

## 4. Not done, and what stands

- **S1, the reader's:** a death between the two moves leaves the new save without a checkpoint of its own. Where the game in it is one this build will not replay unasked, it then loads only when asked ("--replay-anyway"). So it was on the trunk, for longer.
- The folder itself is not sent to the disk after the moves: after a loss of power the old names may still stand, each with a whole file.
- An older save is refused, as before, where the disk has no room for even the new save beside it. The trunk wrote over it, freeing its room first, and could lose both.
- The other files the game writes where they stand (settings, consent records, scenarios) are not saves.

## 5. What ran, and the readers

**On the tip, 2c508488** (faults 148, 162, 204 and 223 together; 22 December, Python 3.11.18), fast and slow tests of each file:

- 2,036 passed, 2 expected failures: `save_in_place`, `station_saves`, `slots`, `checkpoint_rulings`, `checkpoint`, `replay`, `boarding_checkpoint`, `weigh_signals_checkpoint`, `python_api`, `agents`, `server`, `console`, `mcp_server`, `outside_door`, `harbour`, `knowledge`, `token_doors`, `conftest_lists`, `date_and_war`, `extra_stores`, `replies_placed`, `director`, `captain`, `captains`, `evolutions`, `settee`, `lateen_whole`, `studding`, `catalogue`, `downloads`, `boat_towed`, `rollup`, `between_hulls`, `aboard_another`, `visitor_name`, `officer`, `consent`, `regatta`.
- Known truths 50, 85, 7-170, 7-171, 7-384, 7-392, 7-458, 7-60x, 7-61x, 7-652, 7b-9x and 7b-10x: 114 passed, 1 expected failure.
- Lint and format, the whole tree: clean.
- Left out: both tiers whole, every other file's slow tests, the other known truths, and Windows.

**Before the lead's reader:**

Python 3.11.18. Fast and slow tests, 500 passed: `test_save_in_place`, `checkpoint`, `replay`, `boarding_checkpoint`, `weigh_signals_checkpoint`, `python_api`, `outside_door`, `server`, `conftest_lists`, `extra_stores`, `neufchatel`, `director`, `captain`, `schooner_mast`, `replies_placed`. Left out: both tiers whole, and the known truths that write a checkpoint.

An independent reader read the draft twice, and the commit 8c910518 once, and found four musts, all mended above: the old game loaded in place of the new one, in the game's own ship and then following another; and the save not written where the checkpoint could not be taken, or not put in its place. On 8c910518 it found none left, and no save whose own checkpoint is refused (54 scenarios' saves and 63 more, two games re-saved and sailed on, four fixtures of older builds). Three small things of that reading are mended after it: the digest is taken of the save as it reads back; the loader says of a checkpoint of the same tick that it is another game's, where it gave two like sets of numbers; and a failure in copying the old file's permissions leaves nothing behind.

**The lead's reader** (b9eac240) failed it on three musts: the turn door, the save thrown away for want of room for its checkpoint, and the swap still open on the first save over an older build's. All three, and its shoulds, are in §2; its S1 is in §4.

## 6. The lead's reader, a second time (22 December, 11:56), and the new tip

PASS WITH FINDINGS on ad0fa4e3, no must. Taken, each with its test, which fails on the code of before:

- **"The older save stands"** was said where it did not: in a folder that takes no new file the save had gone in where it stood. That test is made now only where the save waits beside its place.
- **The page's sentence** woke a watcher, a captain and a director. It is out of the ship's log.
- **Under a new name** the save is in its place before its checkpoint is taken, and not only before it is written.
- **"A replay you ask for"** says how it is asked for.
- **Any refusal of a move** is tried again but want of room.
- **A checkpoint with no digest** is known besides by its log (the checkpoint's reader's S3): its header's digest must be the log's of a ship of the save's. The reader had not tried it with another ship followed; there the true pair was refused by the first form of the mend, for that ship's log is kept in `hull_logs`, and it is looked at too. An older save that keeps no such digest is as it was.

**Words, old beside new.** Old: "It will load only by a replay you ask for ('replay anyway')." New: "It will load only by a replay you ask for, and may not come back as you played it: add --load "THE SAVE'S WHOLE PATH" --replay-anyway to the line that starts the game." The page: old, in the log's line; new, the same sentence, beside it.

### The same reader, a third time (13:43)

PASS WITH FINDINGS on 7538b19e, no must. Taken:

- **The sentence could not be followed:** it left out the save's file, and did not say that what comes back may not be the game as played (the reader's parted at tick 0). It has both now, as above. A test puts what is printed to the game's own command line, from a folder with a space in its name.
- **`--load` with a name there is no save of** ended in a traceback. New: "No such save was found: (the path looked for). Say the save's file by its whole name, its folder and its .json with it."
- **A refused save** put its reasons in the ship's log, and a seat was served them. Old: "Could not write NAME: its checkpoint could not be written, and without it this game would not load unasked; the older save stands." New: the line is "Could not write NAME.", and the rest is beside it, for the page. So with any other reason a save is refused for.
- **The report's line on "slower to load"** is in §2.1.

**What ran on the new tip:**

On a4345a44, the tip as named (22 December, 19:52), Python 3.11.18 on Linux, slow tests in: the journals, the stations, the saves' and the older games' checkpoints, the people and the world orders, 32 files and the seven known truths in which somebody comes aboard: 788 passed, 1 expected failure.

On a20cf098, one commit before it (named at 18:55, and failed by the journals' reader on one must, `Report-CarriedFault148.md` §15):

- The journals, the stations, the doors and the saves in place, 21 files: 929 passed, 1 expected failure.
- The checkpoint's and the older games' files, seven of them, before the push: 87 passed.

On the hashes before it, and not run again:

- 133150a7: the saves' and the server's files, 576 passed; the known truths chosen, 126 passed, 1 expected failure.
- 9fcdec1e: the evolutions and the rigs, 14 files, 2,008 passed, 1 expected failure.
- 0778e5df: the 39 pinned days, 38 passed, 1 expected failure.

The push check on a20cf098 was green on its three jobs (3,390, 4,444 and 3,379 passed). On a4345a44 it was not waited for, by the lead's word (17:35): the whole run on both systems is to cover it. Left out here: both tiers whole, the other files' slow tests, the other known truths, Windows.
