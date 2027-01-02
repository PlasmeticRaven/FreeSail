# NOT YET: package 151's carried fault 690, 0a8b98898, by one must, in the seats. The saves and the replays pass.

Python 3.11.18, beside d79acd3c0. My part: the saves, the replays, a model's seat, and the second of a ship afloat. She founders by her own keeper of the water at a set second, as the package's tests have it.

## The must: a model waiting for a bell in a ship who has sunk is never woken

The officer of the watch (a stand-in) sits in our frigate; she founders and is kept, with the player aboard her; it has said `stand_by` until eight bells. She sank at 10:05.

| it waits until | d79acd3c0: it is asked again at | here |
|---|---|---|
| eight bells | 12:00 | **never**, to the end of the run, 15:33 |
| two bells | 13:00 | **never** |
| a glass | each half hour | each half hour |
| eight bells, with the stations' own sampling, the officer and the captain | 12:00 each | **never**, to 14:26 |

- **Why:** the wait is ended by the bell's line in the log of its ship, and that line is gone. By reading, a wait for any event at all with the deck ends at the next eight bells by the same line, so that has lost its end too.
- **Why it holds:** the model has its station, its budget and no turn, for as long as she is kept, which may be for good; and with no turn it has no door to leave by. Only an urgent line, or its station's release, would reach it.
- **To close it:** it is fault 657 again, a boat, who strikes no bell either. `harness._the_bell_in_a_boat` gives the half hour to the stand-by alone, in no log and no sample, and `_bells_in_a_boat_since_the_horizon` the one missed; let both serve a hull that has gone down. The director has its own bells here already. With a test that waits for eight bells in a kept ship.

## What holds

**1. A save made before this hash, opened on it.** Seven games made on d79acd3c0 and saved with her foundered: he ashore with her launch on its way back; aboard her, with orders given her after she sank; gone from her in her launch; and with a seat in her, the officer's in three and the captain's in one. **Each opens by the checkpoint, as the player's load has it with no checkpoint, by the transcript and by the acts, and each is played on an hour.**
- By the checkpoint the player is told that another build wrote it, and "the game goes on from where it was saved".
- By a replay: "It was written by another build, and is replayed from its orders under this one's rules", and, where a line differs before the save's end, "Its replay parted from the game as it was played between ... tick 188, and ... tick 352. From there the Amazon's log is another game's from the same beginning."
- At the save's end each road has the same as the save: who is where, whether she is given up, which ship is followed, and the seat with the same replies, released or not. The log alone differs: no bells, and one line of a sail a second later.
- **I hold it no must:** nothing that opened on the trunk fails to open here, and the parting is said.

**2. Saves made on the hash, in the minutes she is kept:** the same seven, by all four roads, come to one log an hour on (those with a model at the end go on without it alike, as any load). Loaded to a tick 200 seconds after she sinks (three of them, old and new), played on, saved and opened again by checkpoint and replay: the same.

**3. The seat, but for the must:** asked at the same seconds as on d79acd3c0 when she founders, by the glass, and when the deck is given to it; it leaves by `opt_out` in the kept ship at the same second, in the same words; it is released when he takes to her launch and she is given up, as before. In another ship, kept with her captain in her boat, it is stood down by the world within the minute, as before.

**4. A ship who has not foundered:** twenty-six hours on both trees at seed 7 (our frigate by the rules off the Lizard, a British sloop and a French privateer about, all three crewed, and our captain in her boat and back): the logs of all three ships are the same to the letter, and we end at the same place to seven decimals of a degree. A ship lost on the ground and filled does her work as on d79acd3c0, the same log.

**Run here:** `test_ship_gone_while_followed`: 7 passed.

## Not tried

A budget spent to its end in a kept ship (the stand-in spends none); a real model (none was started); a ship who founders by shot holes of an action.

Script: `reader/scripts/foundered690/s.py mk|open|until|long|default|door|harpy|day|bilge`.
