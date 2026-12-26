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

- **Each nation is given what the table says of her today** (`NATIONS_GAINED`): her ways in action, her marines, her signals' book and system, and her navy's ways, packages 71 to 73, where she has none of a thing. They are facts of the table and not of the game: nothing in play changes them. Without them the first captain who asked how his nation fights stopped the game: in the same three saves, with a second ship crewed (the checkpoint's reader, 14:28). The player reads: "This game was begun before the nations' ways in action, their marines, their signals and their navies were written down: each nation has them now as the game has them today."
- **The scenario is given what one that says nothing has today,** for each thing it could not say then. Found behind the nations: `director` was missing, and the crewing of a second ship stopped at it. There is nothing to tell the player, and nothing is told.
  Every ship's scenario, and not the game's own alone.
- **A ship's own hull is given a captain of the rules** with no intent and no book, as a ship whose scenario says nothing of him has today (package 40). Without one, the game stopped within two minutes of another ship's being followed (the checkpoint's reader, 15:25). He gives no judgements: each of the three games sailed an hour with him and without, one log, one place, one heading. Nothing is told the player.
- **Not given:** I looked at ships, nations and the scenario, by crewing a second ship in each of the three, following her, and sailing an hour. The reader lists what else a hull, the World and a ship of these games lack, by name; only the captain stopped anything it tried. And a nation today's table has not would be given nothing, though the line says that each has them: no save can hold one unless a nation is taken out of the table. Another class may lack something that no test has asked for. That is what the try before trusting is for, after the cut.

## 3. The tests

`tests/test_older_checkpoints.py`: every kept save, loaded, answers the page itself, before and after a minute's sailing; with the table empty, the three of m5c fail. The three ships given no guns have none, and are refused every order at them. In each of the three a brig is put on the sea, crewed and followed, and both sail an hour; the page answers; saved again and loaded, there is nothing more to give; and each nation has what the table has.

**A pin moved,** in `tests/test_checkpoint.py`, `test_a_playtest_save_loads_from_its_checkpoint_and_runs_on_a_glass`: the loader's lines for the two playtest saves. Old: 1. Then 2, the second held to be the line of the guns, passed by an independent reader. Now 3, with the nations' line between: passed by the lead's checkpoint reader (its fifth verdict).
