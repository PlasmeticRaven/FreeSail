# Package 138, 299d2e02, 6c60c494 and 3fbb2016: the guard's reader

| Commit | Verdict |
|---|---|
| 299d2e02, carried fault 264, given from outside the World | **PASS WITH FINDINGS** (two mays) |
| 6c60c494, fault 249, put back with the stations | **PASS WITH FINDINGS** (one may) |
| 3fbb2016, carried fault 252, the emptied seat | **PASS WITH FINDINGS** (two mays) |

No must and no should. **My S8 is met.**

Run in copies of my own of the stage's head b7ba6b0e and of the gate's build a945f8c2 (Python 3.11, Linux). OBSERVED is run by me; BY READING is not.

## MAY

**299d2e02**

1. **A seat the harbour refused, which the game would have stopped for a reason of its own, is written otherwise in the replay's director's log (OBSERVED, by the transcripts; by the acts it is right).** In play the harbour is asked first. In a replay the harbour's refusal is looked for last, after the budget, the limits and the form.
   - *Two cases met:* one reply that spends the day's last act and then asks for a seat: "Refused (...)" in play, "Over the budget" in the replay. And a seat aboard a ship that is not there, under a brief with limits: "Refused" in play, "Not performed" in the replay.
   - *What it touches:* the ship's log and the seats held are as played, and the loader says nothing.
   - *New or older:* for a seat through a command-line agent it is new with this commit; the parent had both right. For a seat by the API the parent had it wrong already, and the second case parted the ship's log too, which it no longer does.
   - The report's "the words of the director's log are the same" wants "but where the game would have stopped it as well".
2. **A save with either new input does not open in the gate's build (OBSERVED).** Its replay ends with a bare `KeyError: 'line'`. The harbour passes a cap for every game it starts (BY READING), so this will be so of most new saves. An older build owes a newer save nothing, but the report does not say it. It matters only if the owner should go back to m8a with a later save.

**6c60c494**

3. **The quick tier has no case of what this commit puts back (OBSERVED).** All its new cases are slow. The same is so of 3fbb2016. Of 299d2e02 the harbour's four answers are quick, the cap and the ship opened are slow. `test_a_second_man_of_the_name...`, which needs no load, would be the cheapest to have quick.

**3fbb2016**

4. **In an older save a right seat is still emptied between the last thing her stations did and the tick she went (OBSERVED).** In my scene her officer's last act is at 241 and she goes at 360: loaded to 241 or to 359 he is let go, and the player is told "she was gone by the time of the save". The save has nothing later of her stations to tell by, and his part is kept, so I ask for nothing. The report's words, "has something that a station aboard her did after that tick", say it rightly.
5. **The test's name "the tick itself, an older save" does not hold the edge for an older save:** at the tick before, he is let go there too, by (4). It holds that an act must come later, which is worth having (my plant on it fails that case alone).

## a. S8 (OBSERVED, all)

The X's watch held from 61, her last act at 241, she gone at 360, the save's end at 361, the log parted.

| Loaded to | With the record of her going | Older save, her name known | Older save, no name |
|---|---|---|---|
| 200, 240 | held, journal hers | held, journal hers | let go, part kept |
| 241, 359 | held | let go, part kept (may 4) | let go, part kept |
| 360 | let go, part kept | let go, part kept | let go, part kept |
| the end | let go, part kept | let go, part kept | let go, part kept |

The column "no name" was read off a save in which she was never followed. With the record, the never-followed save is right too. A load to the end is as before.

## b. What is given from outside

- **Three things:** the crewed budget (the flags, the harbour's settings), a ship opened by the desk for a station asked for aboard her, and the harbour's answer to a director's seat.
- **I looked for others set on the World by the drivers (BY READING):** the compression, the chart's marks, the pace's rule and the folder of consent records. The compression shapes what a model is shown, and its replies are in the record. None is an act on the sea.

**Is each where it was? Yes (OBSERVED).** A game under a cap of 1, two ships opened at 39 and 41, their captains seated at 45 and 47, the cap changed at 120, one opened again at 150, one captain gone for good at 180. Loaded to 40, 43, 46, 100, 119, 120, 121, 149, 150, 200 and 240 by both roads, 22 loads, each beside a play stopped at that tick: every ship's log, station, journal length, hull and budget the same, no parting said. Loaded to 130, played on, saved and loaded: the same.

**Partings (OBSERVED).**

- None is said where there is none.
- An order altered, a ship opened three seconds later, and the openings taken out: each is said, with its span.
- An opened ship not in the replay: said by her name at tick 41, the input keeps its place, the budget changed while she was followed is still given, and the next load says nothing.

**Also tried (OBSERVED).** A ship opened in a game the guard has stopped is in the save, and both roads have her. An older checkpoint taken up and its budget changed twice: right by both roads at four ticks.

**Older saves open (OBSERVED).** Three made in the gate's build, loaded here and there:

- *Plain, and under a cap of 1:* as played, in both builds. (The cap made no difference in that small scene; the builder's encounter is where it does.)
- *A ship opened six seconds before her seat:* parted at 39, the same in both builds, and said. The save has nothing of the opening.

**Pinned:** no pinned figure is in the three commits. `test_pins` and `test_determinism` pass.

## c. Put back when, and by what road

- **When:** once, in the running game, as the guard stops it in a second that breaks (`fault.stopped`), and not at a load (BY READING). A save then made is of the last whole second, and has no journal twice (OBSERVED by its tests).
- **Both roads, and earlier ticks (OBSERVED).** The player moved in the broken second, as second officer and as captain: loaded to the end, to 40 seconds before it and to tick 60. By both roads the ship followed, his seat, his journal and the brig's part are the same. At the end the journals' count and the brig's part are those of the save made before the second.
- **The gate's saves, opened here:** as before; see b.

## d. What is kept of the gone model (OBSERVED)

Both ships gone, her officer held, and her officer gone for good before her.

- **In the save:** his four notes in two places only, the stations' acts and the part left out. In no ship's journals, and in no person's.
- **In the checkpoint:** the same, and nothing in the game's journals.
- **Brought back by a load:** nothing. By the checkpoint, by both roads, and by both roads once more after 60 seconds: the notes are in the same two places and no more of them, one part, nobody at the watch, the logs the same.
- **His leaving for good** is held to at all of them, and said to be from the X.
- **Two of one name:** held by the builder's test, and by the plant below. I made no save of it.
- **One who had left, his ship still at sea at the end:** not let go, by either road, and the ship's part of the save is unchanged. The wider rule (S1) takes nothing it should not.

## e. The plants (OBSERVED)

The builder's three counts are right. Every one of the 15 is caught. A plant on 3fbb2016 was run with 22 cases, on 299d2e02 with 10, on 6c60c494 with 12.

| Taken out or changed | Fail |
|---|---|
| the must's mend (no empty journal) | 3 |
| the journal deleted and not replaced | 1, the second man |
| S1 | 1, "had left for good" |
| S8 | 1 |
| S8 without the later act | 1 |
| S8 without her name | 2 |
| gone "at or later than" | 1, the edge (my earlier may, closed) |
| the opening not written | 3 |
| the budget not given again | 3 |
| what the game began with not kept | 1 |
| what never reached the World not asked | 2 |
| the harbour asked in a replay | 1 |
| the journals not put back | 3 |
| the player's seat not put back | 1 |
| the ship followed not put back | 1 |

## f. The slow marks (OBSERVED)

Right: 32 of 81 in `test_ship_not_there`, 6 of 10 in `test_set_from_outside`, 15 of 84 in `test_clock_fault`; each list is exactly what `-m slow` gives. For the quick tier, see may 3.

## What I ran

- `python3 -m pytest -p no:cacheprovider --slow -n 2` on `test_ship_not_there`, `test_set_from_outside`, `test_clock_fault`, `test_conftest_lists`: 178 passed, exit 0.
- The same on `test_pins`, `test_determinism`, `test_conftest_lists`, `test_checkpoint`: 30 passed, exit 0.
- The 15 plants; their whole output is in `verdict-138-guard-3fbb2016-plants.txt`, beside this file.
- Eight scripts of my own: the director's seats (three, also with the director's part of 299d2e02 taken out), the two ships, S8, the gate's saves, the stopped game and the missing ship, the gone model.

**Not checked:** a true harbour or a door over the network (I used the desk itself); fault 300's mend, which is not in this stage; the owner's save; Windows; a browser; the whole suite.

I changed nothing on the stage, pushed nothing, started no agent program and opened no save of the owner's.
