**FAIL**, on one MUST, new in this commit: the seat left empty can empty the **right** seat. A game is loaded to an earlier moment, at which the X was in the game with a model on her watch. The replay has the X, by her own name, and the save has that name written down. If the log has parted anywhere before that moment, the model is put out of its place, its journal goes from the next save, and the player is told what is not true. A mend of four lines is tried. **My must of verdict 14 is met.** Beside the new must: three shoulds, no may. The residue of the namesake may stand said in the report.

Read: f4bb1255 against fe45c604; run on the tip, 168c6028. Python 3.11, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "By its acts" is how a save is loaded after an update; "by transcripts" is how this build loads its own.

## MUST

### M1. On a load to an earlier tick, a model is put out of its right place. OBSERVED
`freesail/core/left_out.py`, `_not_to_be_held`.

The X is made at the start; a model holds her watch from tick 61 and writes in its journal; the X goes from the game at 300; the game is saved at 357, with her name in `ships_gone`. In the save I changed one early order, so that the log parts at about tick 5. I loaded it by its acts to ticks 150, 200 and 260. The X is there each time under her own number and name, as in play.

| | fe45c604 | f4bb1255 |
|---|---|---|
| the model at the X's watch | held | **let go** |
| its journal in the next save | yes | **no; only the bare acts are** |
| what the player is told | nothing | "a station of **a ship the save has no name for** could not be placed ... **she was gone by the time of the save**, and what was done aboard her may have been done aboard another" |

The save has her name, she was not gone at that moment, and it was done aboard herself. Where the log has not parted, all three ticks are right.

I hold it a must because it loses a model's place and journal where nothing was wrong, and because its condition is common: a log that has parted is the ordinary case after an update that changes the rules.

**Mend, tried,** in the loop over the hulls:

    if any(g["id"] == ship and g["name"] == _name(hull) and int(g["gone"]) > until
           for g in data.get("ships_gone") or []):
        continue  # she is there by her name, and in play had not gone yet

With it the three ticks are right again. S1's mend goes with it for older saves.

## SHOULD

### S1. The journal of a seat left empty is in no save after. OBSERVED
In an older save there is no name, and the same early load still empties the seat, rightly made or not. The loader cannot know which, and I accept that. But the journal is thrown away with the seat, and a model that was in its right place loses it for good. Least mend, tried: before the station is let go, take its part of the save (`h.save()` and its journal) and put it in the `left_out` record of that ship. The journal then goes on through three loads in a row.

I would mend it in the same commit as M1. For saves already made it is the same loss, and only the missing name excuses it.

With M1's and S1's mends together, `test_ship_not_there`, slow ones in: 69 passed.

### S2. After a seat is left empty, the game played on does not load as it was played. OBSERVED
What the model did aboard the ship was done in the first load and stands in her log. The next load passes all of it over. So I loaded, played on for a minute, saved, and loaded again: that ship's log is another, and the player is told that the game parted. fe45c604 loaded the same game again unchanged. It happens once; the loads after that agree. Both of my scenes show it: an old save with both ships gone, and M1's. In my scenes the Amazon's log stayed the same; where the ships had dealt with each other it need not (INFERRED). A mend I would look at, **not tried**: leave the acts standing as done aboard that ship, and record the letting go as an act at its own tick.

### S3. "A ship the save has no name for" is said where it has her name. OBSERVED
Also on a load to the end, where the replay keeps the X at sea longer than the play did, or where a namesake has her number. Say then: "the officer of the watch's station of the X is left empty: she was gone by the time of the save".

## What you asked

**(a) My must of verdict 14: MET.** OBSERVED, by my own scenes. *One* is X gone and Y in her number; *two* is X, Y and Z.

| | what is aboard the wrong ship | where the journal is | what the next save keeps |
|---|---|---|---|
| by the acts, one and two | nothing | in no journal of the game | the acts, and the lost ship by name under `left_out` |
| by the transcripts, one and two | nothing | nowhere | nothing of hers: carried fault 249 (b), as before |

By the acts the player is told of the X, or the Y, by name. The leaving made aboard the X is said to be the X's by both roads. The journal was already gone from the save when the ship went; that is for the third road to mend, and not this commit.

**(b) Two of one name, by the transcripts: right.** OBSERVED. With both made together, and with the second made after the first was gone; with the first in the replay, and missing. In all four nobody is put aboard the namesake, and saved again it is the same. Nothing is said of the first, and nothing of hers is kept (249 (b) again). By the acts, also in all four, nobody is held aboard the namesake at the end.

**(c) The seat left empty.**
- *Can it empty a seat in a true replay?* Yes, on a load to an earlier tick once the log has parted: M1. With an unparted log, not at any tick I tried.
- *The journal* is lost: S1. *The leaving* made there earlier is kept, still refused, and still said to be the X's. *A final "no"* given at the consent question there is held, through three loads. The model let go is not barred, and may be seated again: right, for it did not leave.
- *Is anything said to a model?* No. The release is the loader's, before any live model is joined; it writes no leaving in the model's name, and no line in the ship's log (by reading). The words are the loader's, to the player.

**(d) Who is not written down.** A ship only followed, and a ship followed and ordered by the player while following her, are not. OBSERVED. I found no harm in it: the line of her being followed has her name, and with X or Y missing the right ship was named and the count of orders was right, by both roads. The launch is written down when she goes. I saw one going; in my scene she would not come in a second time, so two records for her I have only by reading. A prize I did not try.

**(e) The namesake: no must; let it stand said.** By a whole load no model is left at the wrong watch, and the player is told. What remains is that her orders were done aboard the namesake, which is in the namesake's log. It takes a name given twice, the first ship gone, and a replay that does not make the first. One thing to add to the report: on a load to an earlier tick, with M1's mend, a namesake in her number would be taken for her (INFERRED).

**(f) The inputs: the builder's word holds again.** OBSERVED. My scene of verdict 14 came out line for line as before, and in every scene of this verdict the inputs were the save's own to that tick.

**Y1: met.** **The rest of my scenes** came out as on fe45c604: X, Y and Z; the launch's two trips; the loads to a tick; a loss saved and loaded five times; the late answer. My reference game, with nothing missing, still saves the same file, byte for byte.

## What ran

- Ten test files on 168c6028, slow ones in: **426 passed, 1 expected failure, none failed**. They are ship_not_there, clock_fault, stopped_saves, replies_placed, consent_promises, checkpoint_rulings, checkpoint, agents, boat_hull and between_hulls.
- With my mends, `test_ship_not_there` only.
- In my scenes the ship is made to go by hand, by marking her done. So a true replay by the acts keeps her at sea after the play had lost her, and there the seat is emptied at the end.

## Not checked

- The whole suite, your stage, and the builder's other files.
- The older build on the new save: the builder's trial, not repeated.
- The kept "no" through four loads (S6), which is the guard's reader's; its test ran.
- A prize, a tow, or another ship's boat with a model in her.
- Any real model, and any saved game of the owner's.
