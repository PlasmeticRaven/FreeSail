PASS WITH FINDINGS

# Carried fault 204: the second reader's verdict

Read on the stage c5f2016e (trunk parent d087ed42, the hash 7225de0b merged), 22 December 2026. Python 3.11.18, Linux, four processors. OBSERVED: I ran it and saw it. INFERRED: read from the code. Every planted fault was in a throwaway copy and was put back.

The eight admissions are sound. One must, in a test's message. The most useful find is older than the hash: **a save written by a station's own door never loads from its checkpoint** (S1), and that is also what the builder could not explain.

## MUSTS

**M1. The failing truth does not name the class.** OBSERVED. I added `class Shelf` to `freesail/world/books.py` and ran truth 7-999. It fails with "ruled on by nobody" and three cut-off sets of other classes' names. The word `Shelf` is nowhere in the output. The test's description, which is shown, says to use `HELD` or `LEFT_OFF`, but not in which file. Every builder who adds a class will meet this message. To learn the name one must know to run `python tools/checkpoint_names.py --rulings`, which does print it.
*Least mend, tried in a copy, and it reads rightly:* in `tests/test_checkpoint_rulings.py`,

    unruled = sorted(classes - listed - off)
    assert not unruled, f"in tools/checkpoint_names.py put in HELD or LEFT_OFF: {unruled}"

The two asserts after it (on both lists; left off and no class any more) want the same.

## SHOULDS

**S1. A save by a station's door has a checkpoint that cannot be read. Old, not of this hash.** OBSERVED on the trunk and on the stage, both through the command-line door's saver (`repl._save_fn`) and through the desk's (`remote.Desk._saver`), the station stood down: "the checkpoint beside it could not be read (AttributeError: world)", and the game loads by replay.
- *Cause:* `Harness.world` is the hull and not the World, and `replay.write_checkpoint` pickles what it is given. Rooted at the hull, the World is built before the hull has its `world`. Package 109 mended the same fault for the dry run alone. The lead's playtest notes of 18 November record these very words for a released station's save.
- *Least mend, tried in a copy:* `world = world_of(world)` at the head of `write_checkpoint`. Both doors' saves then load from the checkpoint. I ran no suite on it.
- It wants a number of its own. It is the same loss to the player as fault 204.

**S2. A saved text is used as a format template. Partly old.** `SetteeChange.hoisted_words` is given to `str.format` with `side` (`scripts.py:759`). A crafted checkpoint could set both, and a template can walk from an object to its module's globals, and so could print what the process holds, the environment included, into the log. The same road was open before: an evolution's lines in hand go through `Runner._format` with its `params`.
- OBSERVED on live objects only, with harmless templates: both evaluate a template's attribute walk, and the runner's reaches a module's globals. INFERRED: that a crafted checkpoint reaches it. I made and loaded none.
- It writes no file, starts no process and calls nothing. It is a leak and not a hold on the machine, so I do not make it a must of this hash.
- *Least mend:* fill the named slots by plain replacement in both places.

**S3. Every checkpoint holds paths of the player's machine. Old.** See question 2. The ports' files, the people's file, an evolution's `path` and `Harness.last_save` are pickled as full paths. None is reached through the eight. Whoever shares a checkpoint shares their folder names.

**S4. The refusal no longer says which class.** The module is gone from the words, and 17 class names are used twice or more (`Book` three times; `Books`, `_Rig`, `Condition`, `Station`, `Entry`...). "'Books'" may be the signal books or the drafted ones. Good words for a player; keep the module on the exception for whoever mends it.

**S5. A living tool quotes the old words.** `tools/checkpoint_holders.py`, lines 8 to 10: "the checkpoint names ..., which a checkpoint may not hold". Words only.

**S6. The report's §3 should be put right.** It takes the recorder for the cause of "AttributeError: world". The cause is a copy rooted at a hull (S1).

**S7. The changed lateen test sees less than it could.** It compares `ids`, `left` and `side`, not `active` or `queue`. With both lost at the load it still passes. The slow truth 7-999 catches it; the fast tier does not. Two more fields would close it.

**S8. A class made by `type(...)` and its kin cannot be ruled on.** At a module's top level it is caught, but by the import test, whose complaint no line in the tool can answer. Made so inside a function it is not caught at all. No such class of either kind is ruled on today. A sentence in the tool would do.

## 1. Is each admission safe in play: YES

OBSERVED. My own harness: a game never saved; the same game saved at the thing's first second, at a random one and at its last; each loaded from its checkpoint, and the random one by its journal too. The log's digest was compared **every second** to about 90 seconds past the end. At the end the **whole graph** of the two worlds was compared, values and identities both: where one holds the same object in two places, so must the other. Checked first that it can fail: one spar replaced by its copy is found, and one count changed is found.

| Class | My cases (none the builder's) | Checkpoint | Journal |
|---|---|---|---|
| Tripwire | cutter, seed 23, gusty: way settled; depth with "or eight bells"; speed under; speed over "or the wind over"; a point of interest; a sail within cables; all sailed on past the waking, the model's place filled | no difference | digest the same |
| LateenChange | polacre-of-war wearing (seed 11); coastguard tartane tacking (5); xebec wearing and **belayed** in the change (29) | no difference | same |
| SetteeChange | settee brig wearing (37) and tacking (61); the bilander wearing (17) | no difference | same |
| WatchCall | a seventy-four and a brig, at two in the morning | no difference | same |
| Books, Book | a sheet posted, a manifest and a note together, in a cutter | no difference | same |
| _Rig | a seventy-four's topgallant masts | no difference | same |
| StuddingSailsIn | a tack, where the builder wore | no difference | same |

By the journal the graphs differ only in bookkeeping: the world order door's mark, and where a station's seating is noted (tick 0 for tick 200). The digests agree every second. I take the seating's note for older than the hash and did not run it on the trunk.

Also aboard another ship, OBSERVED: a French frigate crewed 900 metres off, her watch coming up and her topgallant masts being sent down, saved 20 seconds in and loaded from the checkpoint. Both ships' logs agree every second for 900 seconds, and the whole graphs are the same.

**References.** OBSERVED. LateenChange and SetteeChange hold the ship and sails by id. StuddingSailsIn, _Rig and WatchCall hold sails, spars and hands themselves (3, 29 and 111 of them in my runs); after a load each is the loaded ship's own object, none a copy. Tripwire holds two texts and a number; Books, texts and numbers. No function, file, lock, thread, client or harness in any.

## 2. Nothing secret in a save: NO KEY, TOKEN OR MODEL'S STATE CAN COME THROUGH THE EIGHT

Read: the eight classes; `Harness._stand_by_watch` and the memory beside a Tripwire (ticks, speeds, headings, ids, the dialect's conditions); `Harness`, `_Pickler`, `ApiModel`.
- INFERRED: a Tripwire's fields come from a fixed table of words and one number. The harness's model and saver are left out by the pickler.
- OBSERVED: the API door's own model object seated with a made-up key, that key also in its kept exchanges, another in the environment, a Tripwire in hand, a book and a watch called. Neither key is in the checkpoint or the save, by a search of the bytes.
- **Paths of the machine: not through the eight's own fields, but yes in the checkpoint by older roads** (S3): 129 in that one, the same number on the trunk; none in the JSON save.
- The hash changes what is read and not what is written. OBSERVED: the same game's checkpoint is the same size on both sides.

## 3. The list still does its job: YES, with S2

INFERRED. None of the eight has `__reduce__`, `__setstate__`, `__getattr__`, `__new__`, `__del__` or a descriptor that acts. A pickle may call a listed class with arguments of its choosing, so I read each `__init__`: Tripwire, Book and Books store; LateenChange, SetteeChange, StuddingSailsIn and _Rig read the ship they are given; WatchCall marks hands of the crew it is given as turned up. None opens a file, starts a process, imports by a name it is given or calls a function it is given. Nothing of the list is admitted by its module, and `getattr` is still held to its two methods.

## 4. The check from the source

OBSERVED; each planted alone.

| Planted | Caught by |
|---|---|
| a new plain class in a module a world holds | every_class... |
| a dataclass | every_class... |
| a NamedTuple, class form | every_class... |
| an Enum, class form | every_class... |
| a class nested in a class | every_class... |
| a class made inside a function | every_class... |
| one by `type(...)`, top level | the_reading_finds... |
| one by `namedtuple(...)`, by `enum.Enum("X", ...)`, by `make_dataclass(...)`, top level | the_reading_finds... |
| one by `type(...)` inside a function | **NOT CAUGHT** |
| a class in a new file | every_class... |
| a class renamed (WatchCall) | every_class... |
| a class from ADMITTED to nowhere (LugDip) | every_class... |
| Books off ADMITTED | every_class..., and the book's world order |
| Tripwire ruled LEFT_OFF again | the slow stand-by scene only |
| a new class held by `Books`, ruled LEFT_OFF | the book's scene (slow) and the book's world order; caught because a test holds a book |
| the old list back | every_class..., and the three world order tests |

**A wrong ruling in `LEFT_OFF`: I found none.** For each class under the seven folders I read where it is made, whether it is stored there, and for those handed on by a call (Tripwire's road) where they go: `_LazyStream`, `_ShipAlone`, `_FarBody`, `_PlayersShip`, `Voice`, `Judgement`, `Order`, `BerthFigures`, `Planner`. Then by running, asking the game's own loader after each:
- 994 order texts taken from the tests, to several ships and three scenarios (369 accepted): no copy refused;
- all 98 examples of the director's 43 forms: none refused;
- a captain calling every tool, the library's pages open: no name off the list.

Two to watch, right today: `readings.Angle` and `Depth`, numbers that carry words. A standing condition keeps a reading's value in its memory for the readings of a *direction* alone, and neither of the two such rows gives one. A new direction row that gave an `Angle` would be held.

## 5. The tenet

OBSERVED: 476 classes: 340 admitted (8 of them by `HELD`), 132 left off, 4 made in functions. 44 modules have no class admitted and hold 105 classes; the other 31 left off are in 19 mixed modules.

**My judgement: keep the ruling by class, and mend its message (M1).** With M1 the cost is one line, the name in front of you, once for each class. Without the check the cost was a player's game, found by chance months later. That is less brittle.

**The shorter form, a module ruled once, I advise against.** It would put 44 lines for about 100. It would fail to catch exactly the fault in hand: `agents.tripwires` would have been ruled "no world holds it" in one line, and any class added there later passes unseen.

**A saving with little loss:** let the check pass a class whose base is an exception. That is 35 of the 132, all under one reason. It would miss an exception kept on a thing of the world. I found none kept so.

## 6. The moved test: PASSED

`test_the_change_is_built_only_when_a_lateen_is_to_be_shifted`. The old ask was that the checkpoint be refused. The new asks that it load with the change in hand, not done, its sails, seconds and side the same. The first half, that no change is built where none is wanted, is untouched. The new ask is at least as strong: a refusal proves nothing of the content, and this compares it.

What the old one protected still is, by two tests together. OBSERVED: seconds halved at the load fail this test; the queue and the active yards lost at the load pass it and fail `...goes_on_as_the_game_never_saved[the tartane's lateen]` (slow). See S7.

## 7. What the refused copy did: CONFIRMED

OBSERVED, both sides, two scenes: a station standing by on a Tripwire with a brig put on the sea and an error after; a book drafted and a passenger whose station then refused the binding.

| | Trunk parent | Stage |
|---|---|---|
| dry run | "it could not be tried ... (CheckpointRefused)" | "it would be performed" |
| the brig's order, failed inside | "what it had done by then stands"; **the brig on the sea** | "nothing of it was done"; no brig |
| the passenger's | **aboard** | not aboard |

Planted back (the old list): caught by the book's world order test, both yards' and every_class....

## 8. The words

| Where read | Old | New |
|---|---|---|
| the load's words (`--load`, console and server) | "...could not be read (CheckpointRefused: the checkpoint names freesail.orders.crew.WatchCall, which a checkpoint may not hold)" | "...could not be read (it holds a thing of a kind a checkpoint may not hold, 'WatchCall')" |
| the director's dry run, the player's or a model's | "...could not be copied to try it (CheckpointRefused)" | "...could not be copied to try it (it holds a thing of a kind a checkpoint may not hold, 'WatchCall')" |
| an old bound method | "the checkpoint asks for X.y, which..." | the same new form |

OBSERVED: the first two new lines as printed. They read rightly in both places. In the dry run "it" is the world, and reads so. Nothing expects the old words but S5 and the records. `test_checkpoint.py` asks only for "may not hold", which both have.

## 9. The thing not explained: EXPLAINED

OBSERVED. The first action sailed 34 hours, the Renard struck, its World copied and read back by the game's loader 201 times (every three minutes for four hours, then every quarter of an hour): read every time. A copy **rooted at a hull** fails every time: at the player's own hull "AttributeError: world", the builder's very words; at the Renard's, tried 11 times, "AttributeError: own". So a recorder handed a hull would say it. INFERRED: that the builder's was; I have not its code. But it is no harmless artefact: the game's own doors do the same (S1).

## 10. The tiers

OBSERVED, by every test's name.

| | Trunk parent | Stage | Gone | New |
|---|---|---|---|---|
| fast | 11,132 | 11,137 | none | 5 |
| `--slow` | 12,297 | 12,312 | none | 15 (the 5, and 10 slow) |

All the new ones are in `test_checkpoint_rulings.py`. No test left a tier, and every fast test is in the slow collection. The builder's report speaks of no rows moved; the four lines in `conftest.py` are a comment and two new rows.

## 11. What ran

With `-p no:cacheprovider --slow`, on the stage:

| | |
|---|---|
| tests/test_checkpoint_rulings.py | 15 passed |
| tests/test_checkpoint.py | 21 passed |
| tests/test_lateen_whole.py | 656 passed |
| tests/test_conftest_lists.py | 3 passed |
| tests/test_replay.py | 22 passed |
| tests/test_director.py | 59 passed |
| tests/test_known_truths.py -k 7_606 | 68 passed |

No command-line agent program was started, and none was on the path of any run.

## What I did not get to

- The two tiers whole, and the tool's long census.
- The suite with the mend of S1 in it.
- Six of the eight held aboard another ship than the player's (the two I tried are under question 1).
- A checkpoint of one Python read by another.
- Windows.
