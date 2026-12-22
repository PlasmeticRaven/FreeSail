# Carried fault 204: what a world can hold, a checkpoint may hold

Package 138's builder, 22 December 2026, from the trunk at 007818f6.

## 1. The fault, and what else was missing

A checkpoint's loader admits an exact list of names (`freesail/core/checkpoint_names.py`). The list was written from a census of the games the tool plays, with the kin of what it met, and the kin spread only from modules the census had met. A module no game of it touched never came up.

Seven classes the game keeps on a thing a world holds were not on it. Each was run, and refused:

| Class | Held |
|---|---|
| `world.books.Books`, `Book` | once a book is drafted, for the rest of the game |
| `orders.crew.WatchCall` | "call the watch", while the hands are coming up |
| `evolutions.scripts._Rig` | the upper masts sent down or up, while the work goes on |
| `evolutions.scripts.StuddingSailsIn` | a tack or a wear, while the studding sails are taken in first |
| `evolutions.scripts.LateenChange` | a tack, a wear or their kin, while the lateens are shifted (a tartane wearing: from 262 s after the order to 757 s) |
| `evolutions.scripts.SetteeChange` | the same, of a settee |

The last two were left off by a ruling on package 90, which weighed the load alone. The lead overturned it on 22 December (06:47 UTC) for what §2 shows.

## 2. What the refusal cost, run before the mend

- **The load:** by the journal from the start, as the entry says.
- **The director's dry run:** every order answered "it could not be tried: the world could not be copied to try it (CheckpointRefused)". Run with a book drafted, a lateen being shifted and a settee being changed.
- **A world order** was performed on the world itself with no trial. One that failed inside left what it had done:
  - with a book drafted, a passenger whose station then refused him (truth 7-652's scene): "failed part-way, and what it had done by then stands", and he was aboard;
  - with a lateen or a settee in hand, a merchant brig put on the sea and an error made to follow it: the same words, and the brig stood on the sea.
- **A director's order is judged** on the world itself where there is no copy (`director._judged_on`). Read, not run.

With the mend each order is tried on the copy, says "nothing of it was done", and leaves nothing.

## 3. The check

It begins from the game's design and not from what was played (`tools/checkpoint_names.py`):
- `game_classes` reads every class out of the source of every file under `freesail/`: 472 on this trunk. A class inside a class, under an `if` or a `try`, in `__main__` or in a module nothing imports is read like any other.
- Each must be on the list, or in `LEFT_OFF` by its name, under the reason it is in no checkpoint. A class that is neither fails truth 7-999 the day it is written, whatever is played. One that is both fails too, and so does a name left off that is no class any more.
- `HELD` names what a world holds that no game of the census has shown, with where it is held. The tool writes it with the rest; `--rulings --write` does so without a census. The tool will not write while a class is ruled on by nobody.

Nothing is admitted by its module: the list gained the seven names and no other, by the tool.

**Why it cannot miss a class quietly:** it does not ask whether a class was met. The two ways left are loud or a person's: a wrong ruling, which stands by name with its reason; and a class made inside a function, which no pickle can name, so that the checkpoint fails as it is written.

**What it cannot see:**
- **a function kept on a thing the world holds,** and another library's class. I looked for both once, by the code: every value stored on an attribute, in a mapping or a list, or handed to a listed class. No library's class was found that the list lacks, and one function: `api.session.attach_crew`, which a replay's ship carries until her World is made and takes off. It is not a standing check;
- **whether a ruling is right.** @@HARVEST@@

## 4. The tests

`tests/test_checkpoint_rulings.py`, truth 7-999:
- every class is ruled on; none is missed for where it is written; the reading finds every class an import finds;
- **a game saved with it in hand goes on as the game never saved** (slow, seven: the xebec probe's lateens, the tartane's, a settee, the studding sails, the topgallant masts, a watch coming up, a book). Saved at the thing's first second, midway and in its last, and loaded from the checkpoint, the game is compared second by second to two minutes past the end with the one never saved: its log, the ship's motion, every sail and spar, the work in hand and the thing itself, field by field. The same save loaded by its journal agrees with both. A copy is made at each;
- **a world order is tried before it is done** with a book drafted, and (slow) with a lateen and a settee in hand: the dry run answers, and one that fails inside leaves nothing;
- a refused checkpoint is said in the game's words.

The first, the seven and the three orders fail on the old list.

**One test's last lines changed** (`tests/test_lateen_whole.py`, `test_the_change_is_built_only_when_a_lateen_is_to_be_shifted`), on the lead's word:
- **old:** `with pytest.raises(replay.CheckpointRefused, match="LateenChange")`: a tack 100 s on, its checkpoint refused as it is loaded;
- **new:** the same tack, its checkpoint loaded, the change in hand with its sails, its seconds left and its side the same.

What its name says it holds is as it was. Its description said that no checkpoint of the game's own holds one; it says now that one does. The class's own description in `scripts.py` said the same and is corrected.

## 5. The words of a refusal

- **old:** "the checkpoint beside it could not be read (CheckpointRefused: the checkpoint names freesail.world.books.Books, which a checkpoint may not hold)"
- **new:** "the checkpoint beside it could not be read (it holds a thing of a kind a checkpoint may not hold, 'Books')"

The dry run says the same where it said "(CheckpointRefused)". The class's own name is left in, for whoever has to mend it. An error of any other kind keeps its engine's name in both places: that is more than a line or two, and is not taken.

## 6. What ran, and the reader

@@RUNS@@
