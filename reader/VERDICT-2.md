PASS WITH FINDINGS

# Package 138's tip, 2c508488: the checkpoint's reader, second verdict

Read on the stage 08bc26f1 (trunk c2cd00de with the tip merged), 22 December 2026. Python 3.11.18, Linux, four processors. OBSERVED: I ran it and saw it. INFERRED: read from the code. Plants and trial mends were in throwaway copies. The crafted checkpoints were made here, written by the game's own writer and read by its own loader; their walks are harmless and the one "key" is a made-up marker. Nothing went to the network.

**No musts.** All that was asked of the first verdict is cured. There is a fifth road, and it is not a line of text: it is an evolution's saved expressions (S1). It is old, and no door the game ships reaches a key by it today.

## MUSTS

None.

## SHOULDS

**S1. The fifth road: an evolution's saved expressions are evaluated. Old, not of this package.** OBSERVED. `freesail/evolutions/expr.py:338`, `freesail/evolutions/runner.py:3244` (`_assign`).
- A work in hand is pickled with its evolution, and with it the read trees of its conditions, its `sets` and its `ramp`. The runner evaluates them from the checkpoint. An expression may read any attribute whose name has no underscore before it, along any chain, and a step may set one. Whatever is put in the work's `params` is the chain's beginning, and that may be the World.
- *What I did:* a jib being set, saved with its steps' trees changed, and loaded from the checkpoint. A model of the API door's own class was then seated with a stand-in client.
  1. A condition that takes one from the client's key fails, and the failure says what it read: the marker stood in the game's log, "Cannot apply '-' to 'MARKER-KEY-0000' and 1", and in the next save. The log is what a station is served.
  2. A step that sets the client's address changed it.
- *How far it reaches today.* INFERRED: the API door runs in a process of its own, and the harness in the game's process holds a `RemoteModel`, whose one way on is a method, which an expression may not take. So no key is there to be read. The wall is where the door happens to run, and not the expression language. A test or a tool that seats the API's model in the game's process has no wall.
- *Least mend, tried in a copy:* before the `getattr` in `expr.evaluate`, refuse an object whose class is not of `freesail.ship` (a mapping is read by its keys before that). Both crafted games then come to nothing. With this mend and S3's in it, `test_evolutions`, `test_checkpoint`, `test_save_in_place`, `test_slots` and `test_settee` in the fast tier: 215 passed, 1 failed. The one, `test_expressions_evaluate_without_eval`, gives the evaluator a stand-in class of its own that is no part of a ship; on the stage it passes. The mend would want that test's stand-in changed, or the rule said another way. The error should also say the kinds of the things it could not take from one another and not their values (`expr.py:383`).

**S2. An exception that carries more than a message is NOT asked for by name.** OBSERVED. `tools/checkpoint_names.py:724`: every subclass of `BaseException` is ruled by kind. I planted `Lost(Exception)`, keeping a world, a book and a list, with a method of its own. No test spoke.
- Seven of the 35 ruled so carry more today: `DeskError`, `GameError`, `CheckpointRefused`, `ReplayRefused`, `Several`, `HarbourError`, `_JudgedOnly`. INFERRED: a world keeps none of them. The one exception I found kept in anything is the harbour's, in a box of its own.
- This is what my first verdict advised, so the builder did as told. If you want the finer rule, the *least mend* is one condition more, `"__init__" not in vars(thing)`, and seven rows in `LEFT_OFF`. An exception made inside a function is asked for already.

**S3. An older checkpoint can still be taken for a save it does not belong to.** OBSERVED. `freesail/core/replay.py:1263`. Two games from one beginning, one steered north and one south, saved at the same tick with as many orders. The second's checkpoint, with no digest of the save and the same build's stamp, was put beside the first's save. It loaded, and the ship lay on the other game's heading.
- It needs a checkpoint from before the digest, two such games, and files moved by hand; so it is small.
- *Least mend, tried in a copy:* a save has kept its log's own digest since package 138 (`log_end`). Where it has one, ask that the header's `digest` be the same. The pair above is then refused and the right pairs load. An older save without `log_end` stays as it is. I did not try it where the followed ship is not the game's first, whose log the header's may be.

**S4. The digest a door tells is the station's ship's, and the load tells another.** OBSERVED. `freesail/agents/remote.py:553` and `:1003`, `freesail/ui/console.py:206`. Old. For a station on the second ship the door says "the log's digest is ...", so that the owner can check the file against it. It is the second ship's log's. The load prints the followed ship's. The two never agree, and nothing is wrong with the file. The file's name has that ship's seed too (`remote.py:547`, `:994`): "freesail-seed1981645795" for a game of seed 7. *Least mend:* `world = world_of(world)` at the head of the three savers.

**S5. OldNotes' reason is not quite its own.** `tools/checkpoint_names.py:607`. The ruling is right; the row's reason says "taken off the World before the pickling", and it was never on the World. See A2's end.

## The old findings, by letter

| | | |
|---|---|---|
| M1, the message | **cured** | A1 below |
| S1, a station's save (fault 223) | **cured** | A4 below |
| S2, a saved text a template | **cured** | A3 below; the fifth road is another thing |
| S3, the machine's paths | not asked | fault 224 |
| S4, which class was refused | **cured** | the exception keeps `module` and `name`; the player's words are as they were |
| S5, the tool's old words | **cured** | read |
| S6, the report | **cured** | read: §3 gives the true cause now, and §7 fault 223 |
| S7, the lateen test | **cured** | with `active` and `queue` lost at the load it fails in the fast tier, saying "active" |
| S8, a class made by `type(...)` | **cured as said** | it is a sentence and not a catch: at a module's top the import test finds it, inside a function nothing does, and the tool now says so |

## A1, A2: the message and the kinds

OBSERVED, each planted alone.

| Planted | What the failure says |
|---|---|
| `class Shelf` in `world/books.py` | its full name, `HELD` or `LEFT_OFF`, the tool's file, and the command to run |
| a NamedTuple in `agents/tripwires.py` and a class in `ui/server.py`, together | both, each on a line of its own |
| an exception inside a function | named, with `<locals>` in its name |
| an exception with fields and a method | nothing (S2) |
| `type(...)` at a module's top | the import test fails |
| `type(...)` inside a function | nothing |

I then did what the words say for `Shelf`: a row in `HELD`, and the command. One line was added to the list, and the truth passed. A new class under `freesail/ui` is asked for by name, as you ruled.

Counts: 476 classes; 340 admitted, 101 left off by name, 35 by kind.

**OldNotes: the ruling is right.** INFERRED. It is a local of `replay.replay`, made for one replay and let go with it. What it leaves on the World is `_note_books` and `_notes_placed`: numbers, texts and the World's own journals, whose class is admitted. No OldNotes is on the World at any time.

## A3: the four roads

OBSERVED. Each by a crafted checkpoint, loaded "by checkpoint", and played on or asked:

| Road | The walk, as it comes out |
|---|---|
| an evolution's line | as written, in the log |
| a settee's words | as written, in the log |
| a captain's book | as written |
| a drill's refusal | the order's words filled, the walk as written |

`fill` reads a name in braces and nothing else, once, and does not read a filled value again.

**The search for a fifth.** By the source of every file under `freesail/`: each `format` and `format_map` whose line is not a constant, `%`, `Template`, `eval`, `exec`, `compile`, `import_module`, `strftime` by a variable, and an attribute called by a variable name.
- *Thirteen* calls of `format` are left on a line that is not a constant in its place. I read each. Each line is the code's, or the vocabulary's, the hails' or the paroles' table, read from the game's files. None comes from a checkpoint or a save.
- No `%`, no `Template`, no `eval`.
- `core/acts.py:795` imports a module that a save names. It takes only a module of the game and only a record class defined there. Read, not tried; truth 7-608 is its test.
- `core/acts.py:631` and `:633` set a harness's fields by names a save gives. They are plain values and nothing is evaluated. Read, not tried.
- **The expressions: S1.** Tried, and open.

## A4, fault 223: the doors

OBSERVED. Not through the tests' helpers, but with the door's own code:
- the runner's `_save_fn`;
- the desk's `_saver`;
- the desk's `_default_save`, by `Desk.mark` and `Harness._save`, with no saver given;
- the console's watcher's own.

Each with a captain and with an officer, aboard the first ship and aboard a second in company: sixteen games. The seat's four were done again with the stand-down as the desk gives it (`door_act`).

**My measure of equal:** at every tick for 420 seconds, the digest of both ships' logs; at the end, the whole graph of the World, every value, and which things are the same thing.

**All sixteen, and the four again: loaded from the checkpoint; no log parts at any second; the graphs are the same but for one number.** That number: the save is written in the middle of the stand-down's own act, before the act's closing state is in the journal. The loaded game writes that state at its next tick, so it is dated one second late.

Does it matter? I saved again fifteen minutes on, took the checkpoint away, and replayed. A captain and an officer both replay the same, from the game never saved and from the loaded one. No harm found.

## Across the seam

**1. `world_of` holds on every path of the save in place.** `save_and_say` takes the World in its first lines, before anything is read of it. OBSERVED, each given the hull:

| Path | What came |
|---|---|
| a new name | loads by the checkpoint |
| over an older pair | by the checkpoint |
| no room, a new name | "There was no room for its checkpoint..."; replays |
| no room at first, over an older pair | the room freed is used; by the checkpoint |
| no room, and a game that would not load unasked (made so by a stand-in) | refused; both older files byte for byte as they were, and they load |
| the turn door's one write, with its note | by the checkpoint; the note is in the save |

No part file is left by any. One thing to know: `write_checkpoint` by itself, beside a save with a door's note in it, writes a checkpoint the loader refuses as not that save's, and rightly. Nothing in the game calls it so now.

**2. A checkpoint beside a save it does not belong to.** OBSERVED:

| Put beside another game's save | |
|---|---|
| as this build writes it | refused: "it was not written with this save" |
| no digest, another build's stamp | refused |
| no digest, the same stamp | **loaded** (S3) |
| the save's digest written into it by hand | **loaded** |

The last cannot be helped by a digest: whoever can craft the one can reckon the other. The digest tells mistakes apart and not malice; against malice stand the list of names, and S1. INFERRED: the checkpoint is also read in full before it is matched, so the match is no guard for the reading.

## What ran

`-p no:cacheprovider --slow`, on the stage:

| | |
|---|---|
| tests/test_checkpoint_rulings.py (truth 7-999) | 21 passed |
| tests/test_slots.py | 7 passed |
| tests/test_station_saves.py (truth 7-998) | 8 passed |
| tests/test_checkpoint.py | 21 passed |
| tests/test_lateen_whole.py | 656 passed |

By name, `-k "7_999 or 7_998"` over all the tests also finds 33 in `tests/test_save_in_place.py`: 33 passed.

Not run: either tier whole; `test_replies_placed`, `test_rollup` and the orders', server's and in-world tests; the desk over a live socket; Windows; a disk truly full (the refusal was made by a stand-in). No command-line agent program was started, and none was on the path of any run.
