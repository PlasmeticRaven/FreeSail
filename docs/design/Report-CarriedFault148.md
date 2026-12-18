# Carried fault 148: a game loaded and saved again is the same game

Package 138's builder, 18 December. The lead's word of 21:35 UTC (`docs/dev/CarriedForward-M7.md` §4, item 148): the owner's save v3.1-1, loaded, saved again by this build and loaded again, parted between ticks 28077 and 28120, every order of the two visiting stations given twice. This hash is stacked on package 138's hash A (f2a710bd, on `claude/pkg-138`), which is not yet on the trunk; it does not hold hash B (carried fault 142, `claude/pkg-142`), and touches none of its files but `tests/conftest.py`'s slow list.

Python 3.11.18 in a 3.11 environment of my own, the container's default being newer. Every station in my scenes and tests is the scripted fake's; the owner's save stayed with the lead, who ran my two probes on it.

## 1. What was found

### 1.1 The doubling, and why

`World.submit` journals an order as a player's input unless its actor is a station's; until now that was asked of `events.STATION_ACTORS`, one set for the whole process, filled as each `Station` is built. A replay by the acts gives a station's order from its act (`acts.give`), and if no Station of that name has been built in the process by then, the order is journaled as an input as well as kept as the act. Saved again, the game holds both; loaded again, it gives both.

The lead ran my probe on v3.1-1 (21:57 UTC): 730 orders given by acts, 33 of them with an actor no Station of the process then had, all 33 the two Lynx visitors' (the captain's 17, the officer's 16), and no Station of either name made in the whole replay. The movement never made their visitor stations aboard the Indefatigable: the one visitor station it made in that game was the Indefatigable's own officer aboard the Renard at 7374. So in that replay their harnesses never went aboard with them; in play they did.

SECTION 1.1b: WHY THEIR HARNESSES DID NOT GO ABOARD IN THE REPLAY (the second probe).

### 1.2 My own scenes, and a second fault, wider than visitors

`tests/test_replies_placed.py`, `two_visitors`: the brig X alongside the frigate, her captain and her officer of the watch each a fake's station on her, the captain ordering "send the boat to the Amazon with the captain and Mr Cannon" (v3.1-1 at 27680), each speaking aboard the frigate as a visitor. Saved in the old form (no reply kept in its place) and in today's, stamped this build's and another's, each loaded in a fresh process, saved again and loaded again:

| Form, build | Second load equals the first, line for line (unmended) | Mended |
|---|---|---|
| old, this build | yes (69 of 69) | yes |
| today's, this build | yes | yes |
| old, another build | yes, but told "The save is this build's" | yes |
| today's, another build | **no**: 59 lines of 69, parted at tick 62, the first station act | yes |

In none of my scenes did the visitors' orders double: the replay remakes their stations at the boat's arrival (`movement.put_aboard` finds the harness and calls `visiting_station`), as in play.

**Today's form is not free of a re-save fault, and it is wider than visitors.** A game of another build, in today's form, loaded (by its acts, as another build's game is) and saved again:
- the re-save forgot the builds the game was played under: a replay began the World's list anew with this build alone, so the save said `builds: [this build]`;
- its next load took it for this build's own game in today's form, and replayed it by its transcripts;
- but its stations had been driven by their acts in the first load, and a driven station keeps no transcript: every station said and did nothing, and the replay parted at the first station act.

The old form escapes this only because a save without its replies' places is replayed by its acts whatever its build. The lead's item 4 (the list of builds lost at a re-save) is this fault's cause.

## 2. The mend

**The doubling: a station of the game is the game's own fact** (`World.is_station`, `core/world.py`; `world.station_titles`; `acts.known`). Each World answers whether an actor is its station: a station a harness of any of its hulls holds or has held, or one its acts name. An act names its station as it is journaled in play and as a replay gives it, so an order a replay gives from a station's act is that station's by the act, whether or not a harness holds that station in the replay when it comes. `World.submit`'s three questions (a station's order on a sleeping hull, on an awake one, and whether to journal it as an input) and the needs' `person_of` ask it.

What it costs: a set of the game's stations' actors kept on the game's World (`_station_titles`, beside its acts), a lookup an order, and where the actor is not in it a walk over the game's harnesses (a handful). A World from a checkpoint of before is given the stations its acts name the first time it is asked. The set is pickled with the World (a set of strings, no name for the checkpoint's list). Measured: SECTION TIMING.

**The re-save** (`core/replay.py`):
- a replay keeps the builds the game was played under, from the save's `builds`, and adds this one, as a checkpoint's load always has (`_rebind`);
- a save whose stations' acts are whole is replayed by them whenever it holds a station, its transcripts kept or not (a re-save of a game replayed by its acts keeps none).

### 2.1 The larger thing, for the lead to place

`events.STATION_ACTORS` is still one set for the whole process, and still read by:
- `events.kept`: whether a line is held out of the hourly roll-up (the log's roll-up and the server's `kept` for the page);
- `orders.crew.whose_order`: whose order a line of the ship's says it carried out ("the officer of the watch's" or "the captain's");
- `tests/conftest.py`, which puts it back around every test and module (package 128's step 2).

Each is a fact of one game read from what any game of the process built. `whose_order` has only the ship (the order's actor is kept on her `extra` while it is carried out); `kept` has only the line, and is called by the `Log` and by the server with no World. Making them the game's means giving the log its game's stations (a reference on each hull's `Log`, kept out of the checkpoint or rebound at a load) and the ship's order its station-ness beside its actor (a key on `extra` that hash B's register of extra stores would row): not small, and not this fault's, so not done. Until then a second game in the process can make a line of the first kept that would have rolled up, or name a station's order where it was the captain's; no save or replay is touched by either, since neither is journaled.

## 3. The words

| | Old | New |
|---|---|---|
| A replay by the acts that parts (item 4) | "This save is from before each station's reply was kept in its place, so it was replayed by its stations' acts, which give the log as it was played." then "Its replay parted ..." | "This save is from before each station's reply was kept in its place, so it was replayed by its stations' acts." then "Its replay parted ..." (unparted, as before) |
| A save written by this build of a game played in part under another | "... but the game in it was played in part under another (...) and taken up from its checkpoint." | "... and taken up by this one." (it may have been taken up by a replay, now that a replay keeps the builds) |
| A game of another build loaded and saved again, loaded | "Replayed from its journal: there is no checkpoint beside the save. The save is this build's (...)." | "The save was written by this build (...), but the game in it was played in part under another (...) and taken up by this one." then "It is replayed from its orders under this build's rules, its stations as they played, each order and word at its moment." |

The second row moves one pin: `tests/test_checkpoint.py`'s refusal of a save of a game begun under an unstamped build, which ended "taken up from its checkpoint." and ends "taken up by this one."

SECTION MAY (item 5).

## 4. The tests

Beside the replay's truths, in `tests/test_replies_placed.py`:
- **7-997 a** (slow; four cases): the two visitors' game, loaded, saved again and loaded again, in the old form and today's, of this build and of another: the play's log line for line, the play's inputs, the builds kept, and no parting said. On the unmended code the two cases of another build fail.
- **7-997 b**: an order a replay gives by the act of a station no Station of the process was ever built for is no input. Fails on the unmended code (the order journaled).
- **7-997 c**: a station of one game is not another's: the officer's harness on one World, his order on another with none is an input there. Fails on the unmended code.
- **7-997 d** (slow): a replay by the acts that parts does not say it gave the log as played; unparted, it still does. Fails on the unmended code.

**The gap, as the lead asked:** the suite had one test of a save saved again, `tests/test_checkpoint.py`'s (by the checkpoint, of the builds and the refusal), and none that loads a re-save and asks whether it is the same game. 7-997 a is that test for a game with stations and visitors; the number 7-997 is the next free on the trunk at 3e395a3b.

## 5. What ran

SECTION RUNS.

## 6. Readers

SECTION READERS.
