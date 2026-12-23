# Package 138 merged with the gate's trunk (23 December 2026)

The saved games' package (a4345a44, passed by the journals' reader) and the trunk as the gate was cut from it (a945f8c2, with the view's step 9 and its guard on the clock). One merge commit. Beside what the two sides brought, it holds what had to be settled between them, carried fault 249 (a), and the rulings on seven new classes.

## 1. Settled, file by file

Both sides are kept in each.

- **`freesail/core/world.py`, `World.tick`.** The guard stands whole and its `_second` keeps its name. The mark that a second is going on (`_in_a_second`) is set inside the guard, and taken away however the second ends, by an error or an interrupt too. The log checks of a ship followed with no station aboard take both the guard's id and the mark.
- **`freesail/core/replay.py`.** Writing the save is this package's (`save_and_say`); the guard's refusal of a checkpoint (`PartWay`) is met inside it, and said: "A stopped game has no checkpoint, so it will be slower to load."
- **`freesail/ui/console.py`.** A save says the guard's sentence and then this package's. A save that could not be written is said, and the game goes on. A load has both refusals: a replay stopped by a fault, and a file not found or not read.
- **`freesail/ui/server.py`.** The guard's sentence is in the log's line; this package's is beside it, for the player alone.
- **`freesail/agents/remote.py`.** Two additions at one place: the desk's one saver, and the harbour's words to a session.
- **`tests/conftest.py`.** Both sides' slow tests.

## 2. Where the two sides met and git saw nothing

- **`freesail/core/fault.py`, a nobody's journal.** Once a named person has its station, it is in none of the game's lists, so the broken second was not struck from it. The journal each station writes in is struck too.
- **`freesail/core/fault.py`, an older build's game.** One that this build replays only when asked, stopped by a fault, is refused over its own older save, since it would not load unasked and has no checkpoint. The guard's sentence promised that "the save loads as any other". For such a game alone it says now: "'save NAME', under a new name, keeps the game as it stood before it, and the save loads only by a replay you ask for." (`Fault.asks`, judged once, when the clock stops, by the loader's own rule; the lead's ruling, the owner's to overturn). `docs/agents/Harness.md` says so too.
- **`tools/checkpoint_names.py`, seven classes nobody had ruled on.** None goes into a checkpoint: `viewer_coast.Ground`, `viewer_sea.SeaCarry` and `viewer_ships._Copies` are the page's, kept beside the World; `fault.Fault` is on a stopped World, which has none; `replay.ReplayStopped` is an error; `console.FaultKeeper` and the command-line door's `Watch` are a door's own.

## 3. Carried fault 249 (a)

A ship sunk or done with in the second that breaks is gone from the stopped game's save. `hulls` and `hull_logs` are on the guard's list (`OF_THE_BROKEN_SECOND`), and the sentence that such a save loads as the game of the second before has its exception: with a station held aboard her, her stations' replies are gone with her, the replay parts, and the loader says so. (b) is not here; it goes with carried fault 216.

## 4. Tests

- **New, `tests/test_stopped_saves.py`,** five under truth 7-998: what a stopped game's save is and says, at the function and at the page; an older build's game; a save made inside the second that breaks; and the nobody's journal.
- **New in `tests/test_clock_fault.py`:** a ship done with in the broken second, with a station aboard and without; it fails without the two names.
- **Changed in `tests/test_clock_fault.py`:** `test_the_console_says_it_and_takes_no_tick_and_no_order` held that the answer to a save ends with the guard's sentence. It holds that sentence and this package's after it.

## 5. What ran

