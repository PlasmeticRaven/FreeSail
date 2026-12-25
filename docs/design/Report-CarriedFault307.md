# Carried fault 307: a save with an entry this build does not know (24 December 2026)

**What this build did,** tried with a kind of entry that nobody has, by either road, in a save of this build's stamp and of another's:

| where the entry was | what the load did |
|---|---|
| among the inputs | stopped on a bare error, "KeyError: 'line'" |
| among the stations' acts | went on, and said nothing: the act was passed over |
| among the inputs, the game taken from its checkpoint | went on, and said nothing; the next save has the entry in it |

The second was the worst of the three: another game than the one played, and not a word.

**What is done** (`core/replay.py`, `refuse_unknown`). Before anything is made of a save, its inputs and its stations' acts are looked over. Where one is of a kind this build does not know, nothing is loaded, whatever was asked for (`--replay-anyway`, a tick, a checkpoint beside it), and the player is told: "The game in the save was played on a newer build (...) than this one (...), and there are things in it that this one does not know. It cannot be opened here: load it with the build that wrote it, or a later one." At the console the game in hand is kept.

**What else it changes.** A save whose every entry is known, and that is every save of a build to this day: nothing. Every kept save among the tests is held to that. A checkpoint of a newer build with such an entry was read, and is refused now: what the entry did is in it, but what this build would make of it, and of the next save, is not known.

**What it does not reach.** Only the kind of an entry is looked at: a new field in an entry of a known kind, or a new field of the save's, is not told of. A transcript's act from outside the loop that a build does not know is left alone, as it was made to be (package 37g). And the builds there are already stop as they did.

**For whoever adds a kind:** `INPUT_KINDS` beside `_give`, and `APPLIERS` or `known_kinds` in `core/acts.py`. A test holds the first to `_give`'s own branches.

**Carried fault 310, a disk that fills while the checkpoint is written:** cured by the join of 24 December (94dda854), since every door's save goes by `save_and_say`, which keeps the save and says that it stands alone. Held at the desk's own saver by a test.

**Tests:** `tests/test_unknown_entries.py`, truth 7-998; `tests/test_save_in_place.py`, the desk's saver.
