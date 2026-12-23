**299d2e02 (fault 264): PASS WITH FINDINGS.** No must; one should, which needs your ruling; one may.
**6c60c494 (fault 249): PASS.** Nothing found.
**3fbb2016 (fault 252): PASS.** Nothing found. My must of the sixteenth is **met**, and its should.

**For your ruling, before the whole run:** a save with one of fault 264's new entries **cannot be opened by any build before it**, the gate's among them. It stops with a bare `KeyError: 'line'`. I call it a should, because this build opens its own saves rightly and I found no promise that an older build opens a newer one's. If the owner is to be able to go back to the gate's build with such a save, it is a must.

Read: the three commits, run on the stage fb868af0 (tree 2d683761). Python 3.11, four cores, scratch copies; the tests' own stand-ins for models, no real one. TRIED = I ran it and saw it. READ = I read it and reasoned. "By the acts" is how a save is loaded after an update; "by transcripts" is how this build loads its own.

## 3fbb2016: the emptied seat's journal

**The empty journal in place of the deleted one: right, and better than my deletion.**

- **My must is met. TRIED**, by my scene of the sixteenth. An older save, X and Y both gone, the Y with the X's number, her seat emptied; a new model seated there and played on. Its journal holds its own notes only: in the game, in the next save, by the checkpoint and by both roads. (The builder's test asks the transcripts' road too, and passed here.)
- **What the next model is shown: nothing of the gone one. TRIED.** I looked through everything it was given and told, and the X's words are nowhere. Its brief has no line of a station's journal at all. I had it call `read_journal`, plain and for notes: "The officer of the watch's journal is empty." The log of the Y has none of the gone model's notes.
- **The "name#2" reason is true. TRIED.** I put my deletion in place of the builder's line and ran the test of the second man: it fails, and his journal is not found. The search starts at the plain name and stops at the first gap, so with the first deleted the second man is given a new book. I should have seen it.

**a. S1 of the sixteenth: met. TRIED.** The model that had left for good aboard the X: its station is let go, its journal is in `left_out`, the player is told that the seat is left empty, its leaving is said to be from the X, and it is held to.

**b. The guard's reader's S8 and the edge.** My own scenes, TRIED: with her name written down she is held at 299 and not at 300, 301 or the end, she going at 300; in an older save that has no name for her the seat is emptied as before and its part kept. An older save that knows her name because she was once followed: by the builder's tests, which passed here, and READ. "What a station did aboard her later" is a sound sign: it can only miss a ship aboard whom nothing more was done, and then the seat is emptied and its journal kept.

**c. The plants.** I tried one of the three, the deletion: it fails as the builder says.

## 6c60c494: put back with the stations

**When and by what. READ.** Before each second of the clock the game notes where every station is, whose journal each writes in, which journals each ship has, where the player's seat is, and which ship is followed. These are references, not copies. If the second breaks, the guard (`fault._put_back`) sets them all back as they were, before anything is saved or shown.

**Is any journal put back to the wrong man or the wrong ship? No. TRIED**, with two models aboard the X and one aboard us, the boat landing its man in the very second that breaks:

| who is carried | before this commit | with it |
|---|---|---|
| our officer, a model | his journal is under both ships in the save | under his own only |
| the player, seated at our watch | shown aboard the X, and his journal under both ships | aboard us, as at the second before |

With the commit, the stopped game is the same as at the second before in all that I compared: every log, every journal and whose it is, the seats, the player's seat, the ship followed. Its save loads the same by both roads, twice over. One thing in the save still differs: the X's list of stations keeps the place made for the visitor. It is older, and it is in the guard's own list of what a stopped game keeps.

## 299d2e02: what is given from outside

**What it is: three things.**
1. how many ships are crewed, and how far off, from the flags or the harbour's settings;
2. the harbour's answer when a director's model asks for a seat;
3. a ship opened by the harbour's page when a station aboard her is asked for, before any model takes it.

**The game you asked for: all right. TRIED.** Two ships, a model aboard each, the player following the X and seated at her watch, an order given there, the X opened by the desk at tick 39 and seated at 48, the crewed settings set at the start and changed in the middle. I compared every log, every journal and its man, the ship followed, the player's seat, the crewed settings, the inputs and the seats held. By the checkpoint, by transcripts and by the acts, and each of the last two saved and loaded again: **all the same**.

**Is there a fourth thing?** I looked for one in what the console, the harbour and the desk set on a game. The folder where consent records are kept is set from outside and is in no save. TRIED: a director's seat for a model whose record is only in another folder is held again by both roads, since a replay goes by what was given in play. The rest that I saw set are the pace, the chart's pencil marks and the loader's own notes; none is of the ship's play. READ.

### SHOULD

**S1. No earlier build can open a save with the new entries. TRIED.** `crews.ship_opened` and `crews.give_crewed` write entries of a new kind among the game's inputs. A build that does not know the kind takes it for a line of the log, and stops:

    KeyError: 'line'

So it is in the gate's build (a945f8c2), in the trunk before this (ca084ce7), and in package 138 before this commit. It is not rare: it is every save in which a model took a station aboard another ship by the harbour or the desk where she was not yet crewed, and every one begun with a crewed cap or range set. A save of this stack from before this commit did open in an earlier build: I tried one in the trunk's for my sixteenth.

*Least mend, NOT tried:* keep the two kinds in a list of their own in the save, each with its tick and the count of inputs before it, as the stations' acts are. An older build then passes over the list and opens the save as it did before. If you rule that this is not wanted, one line in the report should say it.

### MAY

**Y1. A ship opened, never seated, and missing in the replay. TRIED.** The player is told "the X was not there in the replay, and what was done aboard her from then is left out". Nothing was done aboard her: the harbour's page only asked. It is harmless. The words could wait until something of hers is left out.

## What ran

- Ten files on the stage, `pytest --slow -n 2`: **441 passed, 1 expected failure, none failed**. They are ship_not_there, clock_fault, stopped_saves, replies_placed, consent_promises, checkpoint_rulings, checkpoint, agents, boat_hull and between_hulls.
- `pytest --slow -n 2 tests/test_set_from_outside.py`: **10 passed**.
- With the deletion in place of the empty journal, three tests of `test_ship_not_there` by name: the second man's fails, as said above.
- My own scenes as told, those of the broken second also on 0ec6c14e, before the mend.

## Not checked

- The whole suite, both tiers, Windows.
- A true harbour page and a true door: I used the desk itself, as the builder's test does.
- The first and third of the builder's plants.
- Fault 300's mend together with these.
- Any real model, and any saved game of the owner's.
