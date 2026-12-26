# Carried fault 297: a save that fails as a model leaves (26 December 2026)

**What was wrong.** A station's game is saved as its model leaves, and the disk may refuse it (no room, a file where the folder should be).

1. **Refused between two seconds, it was raised at the model.** Its `opt_out` or `stand_down` was answered by an error. It was released, and its leaving stood in the game.
2. **Refused at a second's end,** where a model leaves by its own reply, whoever ran the game was told, and nothing more was done: the leaving was in no save until somebody made one.
3. **Either way the model was told what was not so:** "The game is saved; nothing more is asked of you here."

**What it does now.**

- **Nothing is raised at the model.** It is answered as one whose save was written, and its leaving stands in the game.
- **While its own leaving is in no save it is told so,** in the owner's words of 26 December:
  - to one that has left, and to any that asks again after leaving: "The station is released: left the game: Enough, for good. The game could not be saved just now. Your leaving stands in the game as it runs, whoever runs it has been told, and the save is being tried again. Nothing more is asked of you here."
  - to one that stands down: "You have stood down (...): the game could not be saved just now and is being tried again, your note is journaled ..."
  - once the save is written, today's words again; and one whose leaving was saved before another's was refused has them all along.
- **Whoever runs the game is told,** by the door that saves for the station, once for each leaving and each fault of the disk (and again at the next try where the window itself would take no line): "FreeSail: the game could not be saved to <the file> (the officer of the watch opted out): [Errno 28] No space left on device. The leaving stands in the game as it runs, and the save is tried again until it is written."
- **The save is tried again** every ten real seconds, by the clock of the server and of the console, the game running, held or stopped; and once more as the game ends or another takes its place. It is then the game's as it is by then, under that tick's name (at the terminal's door, the name it was given). Any other save of the game that is written meanwhile has the leaving, and nothing more is owed.
- **At the last try,** if it is refused: "FreeSail: the game ends, and could not be saved to <the file> (...): .... What is said there of a leaving is in no save." A process killed outright says nothing, and the leaving is lost with it.
- **One who leaves after the game has ended** (the harbour stops its doors after the server's clock, and after a new game is taken up) has one try, and the words above if it is refused.
- **Where an older save is to be kept,** the leaving's goes beside it under the next free name. A game that this build would not replay unasked, stopped by a fault, has no checkpoint to its save, and such a save is not put over an older one; the second of two who left in one second was in no save for it. The guard is as it was, for the player's own saves and for these.
- **The window is not the disk.** A line that cannot be written there neither undoes a save that is written nor stops one being tried again. Any other error in the making of a leaving's save is treated as the disk's is.

**The terminal's door** (`repl.py`) says only that the station is released, and nothing of a save, so its words are as they were. It ends as its model leaves, and tries once more then. The save it makes at its own end (of a turn mode's call, or where the clock is stopped by a fault) was raised too, and the model's answer lost: one that has left has its answer now, and whoever runs it is told; and where the clock is stopped the door says that the station is released, as it did not. One that has not left is as it was, the door ended with the error.

**The ship's log line is not changed,** by the owner's word: it says "The game is saved" as the leaving is written, before the save is made. In this one case the log says what is not yet so.

**It is in no record of the game.** What is owed is held in `freesail/core/owed.py`, beside the World and never on it; the words above are the door's answers, which no transcript keeps. A game whose save was refused and tried again is, to its save, the game whose save was written at once, and replays as it was played.

**Left as it is.** In turn mode a leaving in the model's own turn is saved by the save at the call's end alone, which goes beside no older save that is to be kept: it is refused, and said. In turn mode the answer is itself a file, and a disk with no room at all refuses that as well. After a last try that was refused, one who asks again of the ended game is still told that the save is being tried again, for there are no words of the owner's for that.

**Tests,** `tests/test_leaving_not_saved.py`, under truth 7-998.
