# Carried fault 226: a game from before ships carried guns loads, and its page answers

Package 138's builder, 22 December 2026. This is the first part, by the lead's ruling of 13:47: the table alone. That a checkpoint of another build be tried before it is trusted is built and read, and follows after the cut.

## 1. The fault

A checkpoint is the objects themselves, as the build that wrote it made them. What a class has gained since is missing on them, and the first thing to ask for it fails. The three kept saves of milestone 5c are from before ships carried guns: they loaded, and the page's two questions answered 500. Of the nine kept checkpoints only these three failed, only on the two questions, and only for want of `guns`.

## 2. The mend

`freesail/core/gained.py`, `SHIPS_GAINED`: the attribute, what it is given, since when, and the player's line. One row: `guns`, since package 70. The next thing ships gain has its place there.

- **What a ship is given:** the empty set, as an unarmed ship made today has it. Only a ship with no `guns` at all is given anything; one that has them, or has an empty set, is not touched.
- **What she can do with it:** nothing she could not before. She has no gun and no part of one, and each order at the guns is refused her in words.
- **No road is changed:** a game loads by its checkpoint or its journal as it did. (These three hold a station's transcript from another build, and their journals are refused unasked, so there was no going round by them.)
- **The player reads,** with the loader's lines: "This game was begun before ships carried guns: the Harpy carries none." A model seated there is told nothing of it.

## 3. The tests

`tests/test_older_checkpoints.py`: every kept save, loaded, answers the page itself, before and after a minute's sailing; with the table empty, the three of m5c fail. The three ships given no guns have none, and are refused every order at them.

**A pin moved,** in `tests/test_checkpoint.py`, `test_a_playtest_save_loads_from_its_checkpoint_and_runs_on_a_glass`: the loader's lines for the two playtest saves. Old: 1. New: 2, and the second is held to be the line of the guns. Passed by an independent reader, who read the table with the rest of the fault's mend and found no must in it.
