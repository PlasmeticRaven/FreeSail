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

A ship sunk or done with in the second that breaks was gone from the stopped game's save, with her log and every reply given aboard her.

**First form, and why it went.** `hulls` and `hull_logs` were put on the guard's list, and the promise that such a save loads as the game of the second before had an exception: with a station aboard her the replay parts, "and the loader says so". The guard's reader failed it: her captain gave one silent order, and the save loaded with her log short and nobody at her station, and not a word said. The player's own sentence and `Harness.md` had no exception at all.

**As it is now** the promise is kept and has no exception. The World's hulls are held through the second, and where it breaks, a ship it let go of is among them again, in her place (`fault._put_back`), before the second is struck from the logs. So her block, her log, her stations' replies, a visitor's aboard her and her own people's elsewhere are in the save as they were. The two names are off the list, and the sentences in `fault.py`, on the page and in `Harness.md` are true as they stand. It is smaller than having the loader name what was lost, and it covers the reader's visitors and the station stood down before.

- **Tried by hand with a true foundering** in the second that breaks, a captain held aboard her: the save differs in nothing from the one before, and loads to the same logs. She is told that the clock is stopped, as every station is (she was not told before, being gone); the page's state is served; and when she leaves, her leaving is in the next save.
- **A station moved in the second that breaks** (the journals' reader's should on c7318ac8, a must by the lead's ruling that a leaving is never lost by a load; older than that commit). A boat puts an officer aboard another ship, or home, in that second: the station stayed where the second had put it, and when its model left the game, a load by the acts, whose record has it where it was, held it again with the leaving lost. The World holds through each second where every station is, as it holds the hulls, and puts it back with them (the reader's mend, with the stations' order aboard and the journal each writes in kept too). Truths by both roads: our officer going across and coming home, each to the second his boat lands him; the launch hoisted in with a station in her; and, which the guard's reader had named as untested, a captain leaving a ship that was put back. The first two fail without this mend.
  - **What it costs:** some 10 microseconds a second of the game with two ships and two visitors aboard, where the hulls alone cost 0.4, and that game's second takes 3,800: 0.3 %.
- **The rest of what a moved station leaves** (the guard's reader on 470deecb: one should, and the player's seat). As a station came aboard another ship its journal was entered under her too, and stayed there: the save had our officer's journal twice, and the brig went from `hull_logs` to `hulls`. Each ship's journals are put back with her stations, so the guard's list needs no more names. And the player's own seat, and the ship the page follows, are put back: a stopped game is shown as it was at the second it is kept at, and had shown the player aboard the ship of the second that broke. Truths: the save beside the one of the second before, in every case above; the player going across, seated as an officer and as the captain at the prompt; and a station that writes in a journal of nobody's, whose man goes across. Each line put back is held by one that fails without it.
  - **Cost now:** some 13 microseconds a second in the same game: under 0.4 %. (The guard's reader measured less in all, 1.3 against 0.24 for the hulls alone.)
  - **An officer in the launch as she is hoisted in** comes back aboard at the order "come alongside", and not in a second of the clock, so that second cannot break with him in it.

- **(b) is not here.** Once a ship is gone in a second that was whole, her stations' replies leave every later save. The guard's reader found that such saves, replayed by the stations' acts, gave the player's log as played in every probe, and the brig's own log and captain in the one compared. That may be the road for (b).

## 4. Tests

- **New, `tests/test_stopped_saves.py`,** five under truth 7-998: what a stopped game's save is and says, at the function and at the page; an older build's game; a save made inside the second that breaks; and the nobody's journal.
- **New in `tests/test_clock_fault.py`:** a ship done with in the broken second, five ways: nobody held aboard; her captain, who gives silent orders that move her; the same stood down before; our officer aboard her; and her people aboard us. Every ship's log and heading and every station are as before the second. All five fail with the mend taken out.
- **Changed in `tests/test_clock_fault.py`:** `test_the_console_says_it_and_takes_no_tick_and_no_order` held that the answer to a save ends with the guard's sentence. It holds that sentence and this package's after it.

## 5. What ran

Python 3.11.18 on Linux, slow tests in, on the merge 649e1e6f: the guard, the saves, the checkpoints, the replay, the journals, the stations, the world orders, the people, the doors, the server, the console and the harbour, 43 files: 1,411 passed, 1 expected failure, and one failed.

The one was `test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it`, broken by the first form of fault 249 (a), whose two names its action never finds. It is as it was on the trunk, but for a word of its description, now that the names are gone.

On the commit that mends the guard's reader's must (§3): `test_clock_fault`, `test_stopped_saves`, `test_checkpoint_rulings` and `test_conftest_lists`, slow tests in: 108 passed.

Left out here: both tiers whole, the known truths, the pinned days, the evolutions, Windows. The whole run on both systems covers them.
