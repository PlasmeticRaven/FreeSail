# Carried fault 162: a save cut short leaves the old one whole

Package 138's builder, 22 December 2026.

## 1. The fault

`replay.save_to_file` wrote the save with `path.write_text` on its own name, and the checkpoint beside it the same way. A server that died in the middle of a write left half a file, and the game saved there before was gone. A disk that filled did the same.

## 2. The mend

`core/replay.py`, `_put_in_place`: a file is written beside its name, sent to the disk, and put in place in one move (`os.replace`).
- **The save and its checkpoint together.** Both are written and on the disk before either is moved. Until then a death or a full disk leaves the old pair as it was.
- **Two files cannot be moved in one.** The save goes first. A death between the two leaves the new save whole beside the old checkpoint. The loader told one save's checkpoint from another's by the seed, the tick and the counts of orders, and two games from one beginning can have all of these alike: the old game was loaded and nothing said (my reader's must, and so on the trunk). The checkpoint's header now has the digest of the whole save it was written with, but for the stamps of the build that wrote it, and a save beside another's checkpoint loads by replay. A checkpoint of before has no such line and is taken as it was, so the swap can still happen on the first save over one.
- **The checkpoint's place refused it,** before the writing or at the move (a file that may not be written, a folder in its way, one held open by another program on a system that minds it): the save is written, and said to be.
- **A checkpoint that cannot be taken,** whatever goes wrong, leaves the save alone and none beside it. Three kinds of error were caught before.
- **`write_checkpoint` alone** (its own callers) goes the same way.
- **What a death leaves behind** is a file named `.<letters and figures>.part` beside the save. It is not listed or loaded as a game. Nothing clears it away; `.gitignore` names it.

Kept as they were: a save through a link writes the file it points to; the old file's permissions; a file that may not be written is refused; a pipe or a device is written straight, and so is an old save in a folder that takes no new file (there the fault stands as it was). An old save in a folder that takes new files but lets none of another's be replaced is not written, where it was before, and that is said.

**What a player may notice:** where the checkpoint cannot be written for want of room, the save is not written either, and "Could not write ..." is said; before, the save was written, and the same was said. On Windows a save held open in another program may refuse the move where it took the writing: the old one stands, and it is said. A hard link to the save is broken by the move, and the file belongs to who wrote it last.

## 3. The truth

7-998 (`tests/test_save_in_place.py`), the files read byte for byte against a copy of those before:
- a program of its own saves over a game and dies half way through the bytes of the save, or of the checkpoint, or before the first move (three cases, slow): the old pair is whole and loads from its checkpoint;
- it dies between the two moves (slow): the new save loads by replay at its own tick;
- the disk fills in either file: the old pair is whole and nothing is left beside it;
- a second game at the same tick as the first is saved over it and its checkpoint's place refused: the second is loaded, aboard her own ship and following another;
- a folder in the checkpoint's place: the save is written;
- a checkpoint that cannot be taken (three errors): the save is written;
- a save through a link; the old file's permissions.

The last line's two held on the code of before and guard what the mend could have broken; with the three errors and the folder the save is written there too, but the error goes out to the player. The rest fail there. The two deaths at a move and the second game at one tick fail there only because the old code moves nothing: it is the two deaths half way through a file, and the full disk, that show a game lost. The swap itself was shown on the old code by the reader's own scene.

Held by no test: that the files are sent to the disk before the move, the pipe, the read-only save, the folder that takes no new file (the tests run as a user no permission stops). Nothing was run on Windows; its points are from reading.

## 4. Not done

- The folder itself is not sent to the disk after the moves: after a loss of power the old names may still stand, each with a whole file.
- The other files the game writes where they stand (settings, consent records, scenarios) are not saves and are left as they are.

## 5. What ran, and the reader

Python 3.11.18. Fast and slow tests, 500 passed: `test_save_in_place`, `checkpoint`, `replay`, `boarding_checkpoint`, `weigh_signals_checkpoint`, `python_api`, `outside_door`, `server`, `conftest_lists`, `extra_stores`, `neufchatel`, `director`, `captain`, `schooner_mast`, `replies_placed`. Left out: both tiers whole, and the known truths that write a checkpoint.

An independent reader read the draft twice, and the commit 8c910518 once, and found four musts, all mended above: the old game loaded in place of the new one, in the game's own ship and then following another; and the save not written where the checkpoint could not be taken, or not put in its place. On 8c910518 it found none left, and no save whose own checkpoint is refused (54 scenarios' saves and 63 more, two games re-saved and sailed on, four fixtures of older builds). Three small things of that reading are mended after it: the digest is taken of the save as it reads back; the loader says of a checkpoint of the same tick that it is another game's, where it gave two like sets of numbers; and a failure in copying the old file's permissions leaves nothing behind.
