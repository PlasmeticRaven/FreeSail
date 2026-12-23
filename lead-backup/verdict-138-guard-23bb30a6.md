# Package 138, 23bb30a6: the guard's reader

**PASS WITH FINDINGS.** No must. One should, for saves already made; four mays. My must on f4bb1255 is met for every save that has the new record.

Run in a worktree of my own at the stage's head e5bf66c6 (Python 3.11, Linux). OBSERVED is run by me; BY READING is not.

## SHOULD

**S8. A save made before the record still loses a right seat at an earlier tick, though its name is known (OBSERVED).** The X, followed once in play, her watch held from tick 61, she gone at 360; a save with no `ships_gone`; its log parts; loaded to tick 200. The follow line gives her name, and the ship in the replay has it. Her officer is let go all the same, and the player is told "the officer of the watch's station of the X is left empty: she was gone by the time of the save". She was not gone at 200.

- It is milder than the must was: the journal is now kept in the save, and it is said. But no save written before f4bb1255 has the record.
- **A mend I tried in my own copy:** pass over a hull whose name is the one the save has for her number, where the save has an act of a station aboard her later than the tick loaded to. She was there in play, then. The scene is right with it, and the 14 cases I ran with it pass (seats kept and emptied, two of one name, gone before the save).
- Where the save has no name for her at all, nothing can tell, and leaving the seat empty with its journal kept is right.

It need not hold this commit back.

## MAY

- **The edge has no test (OBSERVED).** The code is right, but with "gone later than" made "gone at or later than" the tests I ran of these seats still pass. A case at exactly the tick she went would hold it.
- **The namesake (OBSERVED, scene made by hand): rightly left.** See 2.
- **An emptied seat's journal is in the save, and in no station's journal of the game handed over (OBSERVED for the save, BY READING for the showing).** The brief tells a model its journal is "shown when the human asks for it". It is so for every missing ship since the field was made. A way to show it would answer that.
- **The report:** the sentence on 284 ships and five names now stands at the end of "Not mended", about a game played on. It belongs to the bullet on two ships of one name.

## What was asked

**1. The must: met (OBSERVED).** The X gone at tick 360, the save's end at 361, the log parted, by the acts:

| Loaded to | Her officer | Said |
|---|---|---|
| 359 | at his watch, his journal hers | only that the log parted |
| 360, the tick she went | let go, his part kept | left empty, by her name |
| 361, and the whole | let go, his part kept | left empty, by her name |

- 360 is right: the save has her gone within that second.
- Loaded to 359, played on 30 seconds, saved and loaded: the same two logs, and he is there still. On f4bb1255 that parted.
- The X missing from the replay, and gone at 240: at 150, at 240, at 290 and at the end she is said not to be there, and nobody is held aboard the Y, who has her number.

**2. The namesake.** I made the first ship fail to be made, and the second of her name come at the first's tick.

- *Loaded to 150:* the first's officer is at the watch of the only X on the sea. The player sees an X with her officer, and is told only that the log parted at the start and that the game is another from there.
- *The whole load:* he is let go, his part is kept, and it is said by name.
- *The second not yet made at 150:* the X is said not to be there, and nobody is held.

I judge it a may, not a must. The earlier must put a model aboard a ship of another name, which the save could tell. Here the save has nothing to tell them by, the game is said to be another, and it needs three things together: a name that comes twice (five in 284 ships), the first not made, and the second already there when the first's watch was taken. If it is ever wanted, the tick she was made could be written in `ships_gone` beside the tick she went.

**3. The kept part (OBSERVED).** In my scene it is 7,546 bytes of 40,656.

- *This build and 168c6028,* by checkpoint and by replay: read whole, nobody at a wrong watch, and the next save has the part unchanged. Over three loads here it stays the same, and is not doubled.
- *The trunk's build,* which has no such field: opens both and says nothing wrong. It drops the part at its next save, and by replay seats the officer aboard the Y, as it always did. The notes are in the stations' acts still.
- *Digests:* our own ship's log is the same in all six openings. The other ship's log parts once at the next load and then agrees, as the report says. The save itself is longer by the part.
- *What the model was told:* its journal "is saved with the game" and is "a record and not a secret". Keeping it is what was said; losing it was not. The part has the station's record as any save has it, and its transcript was empty in all my scenes. Nothing under `docs/agents/consent/` is in the commit.

**4. The slow list: right (OBSERVED).** All 24 names of this file exist, and `-m slow` gives exactly those 24. 73 cases are collected with `--slow`, 49 without. The four new ones are among the 24, ran and passed.

**5. Beyond the message:** nothing in the code. The report also takes in my S7 and the other reader's S2, and mends the words on how long the acts stay in the other's log, which the message does not list. The words without a name are as they were.

## What I ran

- `test_ship_not_there` and `test_conftest_lists`, slow in: 76 passed, exit 0.
- Five scenes of my own, and the kept part opened by three builds.
- Three plants: the later tick not asked (1 failed), the part not kept (1 failed), the edge moved (none failed; see the first may).

**Not checked:** `test_clock_fault` on this stage (the commit touches nothing of the guard); a visitor or a prize's officer aboard such a ship; the launch twice; a truly old save; Windows; a browser; the whole suite. The ships in my scenes are done with by hand.

I changed nothing on the stage, pushed nothing, started no agent program and opened no save of the owner's.
