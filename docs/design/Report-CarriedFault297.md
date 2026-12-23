# Carried fault 297: a save that fails as a model leaves (23 December 2026)

**What was wrong.** Two things, each about the save that a station's game makes as its model leaves.

1. **A save that could not be written was raised at the model.** Its `opt_out` or `stand_down` was answered by an error. It was released, and its leaving stood in the game; asked again, the door told it "The game is saved; nothing more is asked of you here", which was not so. Whoever ran the game was told nothing.
2. **Two who leave in one second write one name.** In a game stopped by a fault that this build would not replay unasked, a save has no checkpoint and is not put over an older one. The first leaving's save was the older one, and the second's was refused: the file had not the second's leaving.

**What it does now.**

- **It is not raised at the model,** which gets its release as one whose save was written does. Its leaving is kept in the game.
- **Whoever runs the game is told,** once for each reason, at each door that saves for a station (the desk, the console's watcher, the terminal's door): "FreeSail: the game could not be saved (the officer of the watch opted out): No space left on device. The leaving is kept in the game as it runs, and the save is tried again until it is written."
- **The save is tried again:** every ten real seconds by the clock of the server and of the console, whether the game is running, held or stopped; and once more as the game ends or another takes its place. The terminal's door ends as its model leaves, and tries once more then. Any other save of the game written meanwhile has the leaving, and nothing more is owed. Written late, it is the game's as it is by then, under that tick's name.
- **If it is never written** the last try says so: "FreeSail: the game ends, and could not be saved (...): .... That leaving is in no save." A process killed outright says nothing, and the leaving is lost with it.
- **What the model is told is not changed,** and in this one case it is not true: the release and the answer to one who asks again say "The game is saved; nothing more is asked of you here", and a stand-down says "the game is saved", before it is. Those words are the owner's to settle. The log's own line of a leaving says it too.
- **A leaving's save is put over an older one of the same game at the same tick,** where it has all that the older has: its inputs and its stations' acts, and more. Over another game's of the same name it is refused as before, and that is said. The player's own saves are as they were.

**The trying again is in no record of the game.** It is the real clock's, and what is owed is held beside the World and never on it: it is in no log, journal, input, act, save or checkpoint. A game whose save failed and was tried again as the ship sailed on is, to the byte of its save, the game whose save was written at once, and it replays as it was played.

**What it costs, once.** A game saved with a checkpoint, then stopped by a fault in the very next second, and left by a model then, is saved at the same tick with none: the older file loaded at once, and the newer loads only when asked. It has the leaving, which the older had not.

**Beside it:** the save made at a consort's leaving had not the leaving in its acts, which is carried fault 300, mended by itself.

**Not covered:** a save asked in the middle of a second, which the ships session's saver writes when the second is over.

**Tests,** `tests/test_leaving_not_saved.py`, under truth 7-998: two who leave in one second; another game's save of the same name; the writing of a file made to fail, through the door, for both ways of leaving, in the model's turn and out of it: answered, told once, tried when due and not before, and written; paid by the player's own save; in no record of the game; a stand-down ordered at the server's prompt; tried by the drivers' clock, and as the game ends, written then or never; and a saver that has nobody to tell.
