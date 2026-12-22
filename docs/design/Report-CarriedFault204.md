# Carried fault 204: what a world can hold, a checkpoint may hold

Package 138's builder, 22 December 2026, from the trunk at 007818f6.

## 1. The fault, and what else was missing

A checkpoint's loader admits an exact list of names (`freesail/core/checkpoint_names.py`). The list was written from a census of the games the tool plays, with the kin of what it met, and the kin spread only from modules the census had met. A module no game of it touched never came up.

Eight classes the game keeps on a thing a world holds were not on it. Each was run, and refused:

| Class | Held |
|---|---|
| `world.books.Books`, `Book` | once a book is drafted, for the rest of the game |
| `orders.crew.WatchCall` | "call the watch", while the hands are coming up |
| `evolutions.scripts._Rig` | the upper masts sent down or up, while the work goes on |
| `evolutions.scripts.StuddingSailsIn` | a tack or a wear, while the studding sails are taken in first |
| `evolutions.scripts.LateenChange` | a tack, a wear or their kin, while the lateens are shifted (a tartane wearing: from 262 s after the order to 757 s) |
| `evolutions.scripts.SetteeChange` | the same, of a settee |
| `agents.tripwires.Tripwire` | a station standing by for its ship's way, the depth, the speed, the wind, or a sail or a point near: until it wakes |

The eighth is my reader's find: my first hash had it among the classes let go inside one call, and it is not. `LateenChange` and `SetteeChange` were left off by a ruling on package 90, which weighed the load alone. The lead overturned it on 22 December (06:47 UTC) for what §2 shows.

## 2. What the refusal cost, run before the mend

- **The load:** by the journal from the start, as the entry says.
- **The director's dry run:** every order answered "it could not be tried: the world could not be copied to try it (CheckpointRefused)". Run with a book drafted, a lateen being shifted and a settee being changed; by the reader, with a station standing by (on my first hash, `Tripwire` still off the list).
- **A world order** was performed on the world itself with no trial. One that failed inside left what it had done:
  - with a book drafted, a passenger whose station then refused him (truth 7-652's scene): "failed part-way, and what it had done by then stands", and he was aboard;
  - with a lateen or a settee in hand, and by the reader with a station standing by, a merchant brig put on the sea and an error made to follow it: the same words, and the brig stood on the sea.
- **A director's order is judged** on the world itself where there is no copy (`director._judged_on`). Read, not run.

With the mend each order is tried on the copy, says "nothing of it was done", and leaves nothing.

## 3. The check

It begins from the game's design and not from what was played (`tools/checkpoint_names.py`):
- `game_classes` reads every class out of the source of every file under `freesail/`: 476 on this trunk (340 on the list, 86 left off by name, 33 errors and 17 of the interface left off by kind). A class inside a class, under an `if` or a `try`, in `__main__`, in a module nothing imports or inside a function is read like any other.
- Each must be on the list, or in `LEFT_OFF` by its name, under the reason it is in no checkpoint. An error (a class that is an exception) and a class of `freesail/ui` are left off by their kind, with no row. A class that is none of these fails truth 7-999 the day it is written, whatever is played. One that is both fails too, and so does a name left off that is no class any more. A class made inside a function is asked after like any other: no pickle can name one, and a world that held it would have no checkpoint and no copy, with nothing said. The four there are today are the interface's.
- `HELD` names what a world holds that no game of the census has shown, with where it is held. The tool writes it with the rest; `--rulings --write` does so without a census. The tool will not write while a class is ruled on by nobody.

Nothing is admitted by its module: the list gained the eight names and no other, by the tool.

**Why it cannot miss a class quietly:** it does not ask whether a class was met. What is left is a person's: a wrong ruling, which stands by name with its reason. `Tripwire` was one, for an hour. My scan for it followed a class to where it is stored only when made in the same function, and that one is handed over by a call and kept in a pair. My reader found it by hand, then followed by a script every value whose maker is annotated or builds the class directly, and found no other.

**What a builder is told** (`python tools/checkpoint_names.py --rulings` prints it too, for every class of its tree, and writes nothing): "freesail.world.weather.Barometer is ruled on by nobody. If a world can hold one, add it to HELD in tools/checkpoint_names.py and run: python tools/checkpoint_names.py --rulings --write. If none ever does, add it to LEFT_OFF there, under its reason." My first form of the test failed with the whole of both lists and no name.

**What the rule by kind does not catch:** an error, or a class of the interface, that a world does come to hold. Nobody is asked, and its game's checkpoint is refused at the load, by its name, as any unruled class's is; it goes in `HELD` then. A guard at each save, which would say it when it is written, is booked as a hash of its own.

**What it cannot see:**
- **a function kept on a thing the world holds,** and another library's class. I looked for both once, by the code: every value stored on an attribute, in a mapping or a list, or handed to a listed class. No library's class was found that the list lacks, and one function: `api.session.attach_crew`, which a replay's ship carries until her World is made and takes off. It is not a standing check;
- **whether a ruling is right,** as above. I also ran some of the suite with a recorder on every world it made, at a class's first tick alive, every half hour and at each test's end: it was too slow to finish, and in what it did run it met only the books. It also said once that a world of truth 7.183 (the first action, to the next morning) could not be read back ("AttributeError: world"). I sailed that action 30 and 34 hours, reading its copy back between ticks and at the end of ticks, whichever ship was being worked, and it was read every time. I take the recorder for the cause and have not proved it.

## 4. The tests

`tests/test_checkpoint_rulings.py`, truth 7-999:
- every class is ruled on; none is missed for where it is written; the reading finds every class an import finds;
- a class written into a copy of the game is named, with what to do: one of `freesail/world`, one of `freesail/agents`, one inside a function; and an error, an error's kin and one of `freesail/ui` ask for nothing;
- **a game saved with it in hand goes on as the game never saved** (slow, eight: the xebec probe's lateens, the tartane's, a settee, the studding sails, the topgallant masts, a watch coming up, a stand-by for her way, a book). Saved at the thing's first second, midway and in its last, and loaded from the checkpoint, the game is compared second by second to two minutes past the end with the one never saved: its log, the ship's motion, every sail and spar, the work in hand, the stations' words, and the thing itself with its lists and tables. Every hand of the crew is compared too. The lines, the stores, the weather and the other ships are compared only so far as the log speaks of them. The stand-by is compared through the second of its waking, after which only a model could go on. The same save loaded by its journal agrees with both. A copy is made at each;
- **a world order is tried before it is done** with a book drafted, and (slow) with a lateen and a settee in hand: the dry run answers, and one that fails inside leaves nothing;
- a refused checkpoint is said in the game's words.

The first, the eight and the three orders fail on the old list. My reader compared the whole of the two games, but for the chart, the hooks and the load's own marks, 40 s in and 700 s later, for the watch, the masts, the book, the tartane and the settee: no difference.

**One test's last lines changed** (`tests/test_lateen_whole.py`, `test_the_change_is_built_only_when_a_lateen_is_to_be_shifted`), on the lead's word:
- **old:** `with pytest.raises(replay.CheckpointRefused, match="LateenChange")`: a tack 100 s on, its checkpoint refused as it is loaded;
- **new:** the same tack, its checkpoint loaded, the change in hand with its sails, its seconds left and its side the same.

What its name says it holds is as it was. Its description said that no checkpoint of the game's own holds one; it says now that one does. The class's own description in `scripts.py` said the same and is corrected.

## 5. The words of a refusal

- **old:** "the checkpoint beside it could not be read (CheckpointRefused: the checkpoint names freesail.world.books.Books, which a checkpoint may not hold)"
- **new:** "the checkpoint beside it could not be read (it holds a thing of a kind a checkpoint may not hold, 'Books')"

The dry run says the same where it said "(CheckpointRefused)". The class's own name is left in, for whoever has to mend it. An error of any other kind keeps its engine's name in both places: that is more than a line or two, and is not taken.

## 6. What ran, and the reader

Python 3.11.18.
- Lint and format, the whole tree: clean.
- **Fast and slow, on 5442f2ba: 1,032 passed**: `test_checkpoint_rulings`, `checkpoint`, `replay`, `boarding_checkpoint`, `weigh_signals_checkpoint`, `boat_towed`, `extra_stores`, `conftest_lists`, `lateen_whole`, `director`, `token_doors`, `downloads`; and known truths 7.605 to 7.608 and 7.652: **72 passed**.
- After it only `tests/test_checkpoint_rulings.py` and this report changed; that file again, whole: 15 passed.
- The words and the rule by kind came last, in the tool and the same test file: that file whole again, and `test_checkpoint`, `test_conftest_lists`, `test_downloads`, `test_extra_stores`, `test_boat_towed`: 214 passed.
- Left out: both tiers whole, every other slow test, and the tool's long census (`--write` without `--rulings`), which finds what the games it plays hold and is no part of the new check.

**An independent reader** read it twice. On f260ba19, two musts: `Tripwire` ruled off and held; a class made in a function said to be a loud failure and a quiet one. Both are mended. On 5442f2ba, none; two of the eight scenes could pass wrongly (the stand-by with its watch's memory lost, the watch with copies of the crew's hands). Both compare more now, and both fail with the reader's faults planted. It passed the changed lines of `test_the_change_is_built_only_when_a_lateen_is_to_be_shifted`, old beside new. It has not read what came after: those two mends to the tests, this report's corrections, and the words and the rule by kind (the lead's asks of 22 December, 09:17).
