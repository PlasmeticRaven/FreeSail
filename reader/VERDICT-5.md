PASS WITH FINDINGS

# Package 138's commit 9fcdec1e: the checkpoint's reader, fifth verdict

Read on the stage 7d18e41b, 22 December 2026; the change read is `914d03eb..9fcdec1e`. Python 3.11.18, Linux, four processors. OBSERVED: I ran it and saw it. INFERRED: read from the code. Everything was tried in copies.

**Everything asked for is mended, and the words and the pin are passed.** The one must is old and not of this commit. By your own measure ("unless it stops a game that loads") it belongs before the gate; where it goes is yours to say.

## MUSTS

**M1. An older game stops as soon as another ship is followed.** OBSERVED, in all three saves of milestone 5c. `freesail/world/crews.py:534`; the row would go in `freesail/core/gained.py`.
- *What I did:* loaded each, crewed a brig near her, and followed the brig. Within two minutes the second raised "AttributeError: captain". In the cutter's save I also did it by the world's own order, "follow the X", which was answered "Following the X."; the same end. The console and the page have a `follow` too. INFERRED.
- *Why:* a ship's own hull has carried a rules captain since package 40. These games' own hulls have none. While she is the ship followed nobody asks; when another is, her captain's state is read each minute.
- *The three other older saves I could try* (pre-100, the far seventy-four, the razee) have one and sail on.
- *Least mend, tried in a probe on the cutter's save:* her own hull given a `Captain` with no intent and no books, as `World.__init__` makes one for a ship that says nothing. She then sailed half an hour with the brig followed. None in its place is not enough: the same line reads the state from it.
- *On the trunk* these games stop sooner, at the crewing, so nothing is made worse.

## SHOULDS

None on this commit.

## MAYS

- **Y1. The scenario of a second hull is not given what it lacks.** OBSERVED, crafted. `_scenario_given` looks at the World's own scenario. A crewed hull's is an object of its own, and stayed without `director` and `things`. Both ships sailed two minutes on without harm, and none of the kept saves has a second hull. Going over every hull, as `ships_of` does, would close it.
- **Y2. A nation that today's table has not is given nothing, yet the line says "each nation has them now".** OBSERVED, crafted. The game then stops as before, "'Nation' object has no attribute 'habits'", when a captain of hers plans. No save of the game's own can have one unless a nation is taken out of the table. The class's own defaults would do for her.
- **Y3. These games' ships have no pumps in their files**, and "man the pumps" is refused in words. A ship holed in one has only her plugs. True of the game as it was; nothing stops.
- **Y4. What else these games lack.** OBSERVED on the cutter's, beside a game made today, by name alone: her hull has no `stations`, `fishery`, `needs`, `water`, `ship_lost`, `health`, `player_seat` or `captain`; the World no `offices`, `marks_of_interest`, `director_brief` or `director_state`; the ship no `fit_spec` or `fit`. The postscript of my fourth verdict lists the records' fields. Of all these only `captain` stopped anything in what I tried. For after the gate.

## 1. The exception: MENDED

OBSERVED. The same commit's code, three games of my own making beside the test's:

| Game | At the save | At the load | What is lost |
|---|---|---|---|
| the officer's, my case: station on the second ship, the first followed | the line | the line | "5 bells.", and her standing order at that second |
| the cutter's, station on the second ship | the line | the line | "6 bells." |
| the officer's, station on the followed ship herself | the line | the line | nothing |

In the third the line is said though nothing was lost. It says "what the other ships *had* still to do", so it is not false.

- **On every road a player loads by?** The line that starts the game, the console and the page's harbour all take a save up by one function, and say its words. I ran the server's and the harbour's (`prepare_game`): the line is there, once. The harbour's page shows those lines where it says "Starting...". INFERRED for the page itself (`client/harbour.js:528`). The console's `replay` command and the runner's turn read no checkpoint, so they have nothing to say of it. INFERRED.
- **A seat or a log?** Neither. OBSERVED, over every ship's log and every seat's turns.
- **Between two seconds?** No mark, in all three. OBSERVED.
- **Lost or kept wrongly?** No. Loaded, sailed a minute and saved again: no mark. That is right, since the new save is whole and holds the game as it now is. It does mean that the second save tells nobody that the game once lost a second; I think that no fault. The played game saved over the short one: the mark is gone. OBSERVED.

**The words: PASSED,** at the save and at the load.

## 2. The wider catch: RIGHT

- **Does a step of the game's own raise either kind today? No.** OBSERVED. 45,436 expressions of the step-list evolutions, on every ship of the game's files, as she lies and with everything wrecked: neither a LookupError nor an ArithmeticError. Dividing by nothing was already said as the expression's own error.
- **Would it hide a defect that before was seen?** It makes one quieter. I planted a fault in a helper that every setting of a jib asks (`halyard_of`), once as an IndexError and once as a division by nothing. Before this commit the second stopped. Now the player reads: "Order not carried out ('set the jib'): The jib: set_jibheaded: the check '...' could not be read (list index out of range)."
- So it is said, at the order and in the ship's log, with the evolution, the check and the error's words. Its line is *routine*, so it wakes nobody. A builder sees it by any test that asks whether the order was carried out. I would not narrow it.

## 3. The nations: RIGHT, but for Y2

- **Over a value the save holds? No.** OBSERVED, crafted: a France with habits of her own and no navy kept her habits and was given the navy alone.
- **By replay and by checkpoint:** the officer's game taken up both ways has the same nations, field by field, the same wars, and the same scenario. OBSERVED. The two logs are not the same. The loader says why in its own words: that save is from before each station's reply was kept in its place. That is nothing to do with the table.

## 4. The scenario: RIGHT, but for Y1

`Scenario` has 12 fields with a factory, 35 with a plain default and none without a default. OBSERVED.
- *A plain default* is on the class, so a save from before the field reads it there. Two taken out by hand read as today's, and nothing need be given. OBSERVED.
- *A field with no default* would not be given, and the first to ask for it would stop. There is none. A builder who adds one breaks older games; that is worth a line where the class is.
- **Nothing told: right.** A scenario that did not speak of a director had none, and has none now.

## 5. The nations' words: PASSED

"This game was begun before the nations' ways in action, their marines, their signals and their navies were written down: each nation has them now as the game has them today." True, plain, and in the game's voice. It is a little long and I would leave it. For a save from between those packages it would name more than was given; none is kept.

## 6. The pin: PASSED

`test_a_playtest_save_loads_from_its_checkpoint_and_runs_on_a_glass`. Old: two lines, the build's and the guns'. New: three. The build's is held as it was, first; the guns' is held whole as it was, now last; the new one stands between them and is held by its beginning, "This game was begun before the nations' ways in action". That line is the only change. Its whole wording is held nowhere: the new test asks for the same few words. Not a finding, only so that you know.

## 7. Sailed further than the test

OBSERVED, on the officer's and the cutter's saves, with a French privateer and a brig both crewed beside her:
- 501 things asked of each: every second one of the order texts the tests give and of the examples of the director's forms, a few seconds between; and every reading of every ship. In the officer's nothing raised. In the cutter's one thing did: M1.
- **An action in the officer's game.** A French frigate laid by her, firing for some minutes. Sheets shot away, two wounded, the bill said, boarders repelled by order, a sheet rove anew, a signal to engage made. She sailed an hour after it.
- *The cutter's:* the same frigate could not make out an enemy to engage, so there was no fire. The signal was made, and she sailed an hour.
- **A boarding was not reached.** I could not hold the two within a grapnel's throw.
- *The Harpy's* I tried only for M1.

## What ran

`-p no:cacheprovider --slow`, on the stage:

| | |
|---|---|
| tests/test_older_checkpoints.py | 16 passed |
| tests/test_slots.py | 35 passed |
| tests/test_station_saves.py | 17 passed |
| tests/test_checkpoint.py | 21 passed |
| tests/test_checkpoint_rulings.py | 23 passed |
| tests/test_evolutions.py | 97 passed |

**Not checked:** either tier whole; a page in a browser; a boarding, a capture or a prize in an older game; the six older checkpoints from after milestone 5c, beyond M1; the journals' mend. No command-line agent program was started, and none was on the path of any run.
