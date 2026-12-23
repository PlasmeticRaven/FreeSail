**FAIL**, on one MUST that is fault 252's own and not of ccf102e9's making: a save in which the player *followed* the missing ship still stops the load with the old bare line. I missed it in my last reading. The mend is a few lines, tried. **The three mends of ccf102e9 themselves all pass.** Beside the must: no should, three mays.

Read: `git show ccf102e9`, on the stage 1b298677. Python 3.11.18, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "By its acts" is how a save is loaded after an update.

**For the lead's decision.** The trunk (a945f8c2) stops at the same place, so nothing is worse than it was. I call it a must because it is a save that cannot be taken up, and because it is the very stop that fault 252 was opened to end.

## MUST

### M1. A followed ship that is not there stops the load. OBSERVED
`freesail/core/replay.py`, `_give`, for a `driver.follow` line.

A brig, the X, is made; the player follows her ("Following the X."); the game is saved. In the replay there is no X. By transcripts and by its acts alike, the load ends with:

    ValueError: No ship named 'ship-1' is on the sea; the sail: none

The new code passes over what was *done* aboard a missing ship and the *orders* given her. The driver's line that moves the player's eye to her is a third kind of entry, and is still given to a ship that is not there.

**Mend, tried,** before `world.follow(...)`:

    ship = str(data.get("ship") or "")
    first = str(getattr(getattr(world, "first_hull", None), "id", "") or "")
    if ship != first and left_out.passed_over(world, ship, int(entry["tick"]), given=at):
        world.inputs.append(dict(entry))  # she is not there: the drivers stay where they are
        return

With it both loads go on and the player follows the first ship. The loader says the X was not there. The entry keeps its place, and the game saved again loads again to the same logs. `test_ship_not_there`, slow ones included: 22 passed.

An observer's game has a like line, `driver.look_at`, just below. I read it and did not try it.

## The three mends

**S1, the sentence: PASS.** OBSERVED, each by both roads:

| what is missing | the player is | what is said |
|---|---|---|
| the X, with her officer and her watcher held | aboard; in the launch; following a third ship, the Y | "The stations aboard her are left empty (officer of the watch and watcher)." and no more |
| the launch, one station, nobody at ours | aboard | "... it may be taken up aboard the Amazon." |
| the same, our own watch held | aboard | "... is left empty." |
| the launch, two stations, nobody at ours | aboard | "...; officer of the watch and watcher may be taken up aboard the Amazon." |
| the same, our own watch held | aboard | "...; watcher may be taken up aboard the Amazon." |

All true.

**S2, what our stations may know: PASS, and better than my least mend.** OBSERVED. I seated our officer, captain and watcher and, aboard a third ship, the Y's officer. Each called `read_log` for everything at every turn. The model was then asked again and answered. I did this with the X missing, with the X there, and with the X let go in play.

- Nothing of the model, the question, the X's station or the leaving was in any sample, any turn, any `read_log`, any journal, or the play log.
- I read each place in the code that reads the log for a station or for the page: each asks whether a line is for the record only. The director's view shows it, as that view shows all of the record.
- *Is anyone the worse for it?* I think not. The answer is in the save and its replay, and the consent record has the question, its reason and the answer (INFERRED from its file, which is unchanged). With the X there, the line went to her own log, which a player aboard us does not read either.

**S3, a leaving lost in play: PASS.** OBSERVED.

- The X let go after a model left her for good: the bar holds in play, by the checkpoint and by both replays.
- The launch, twice over: manned, left by one model for good (the second time by its own word) and by another that only stood down, and hoisted in. For all of them and for a stranger, the rule of seating gives the same answer before she is hoisted in and after. It still does after the checkpoint and after four loads in a row, with the kept leavings the same.
- *A launch manned again:* right in the games where she was missing at the load, ten loads of ten. In the game where she was twice hoisted in, the ship had way on by then and refused me the boat, so I did not try that.
- *A station that has not left:* nothing changes. A launch hoisted in with a model at her watch who never left keeps nothing, and adds no name to the save. One that stood down is kept too, and that changes no answer.

**My mays:** the visitor's leaving now reads "at the officer of the watch of the Amazon's station". Good. The station at home that reads as held is left, as you say.

**A save with nothing lost is byte for byte what it was at c7318ac8,** by the same game as last time. **The consent conversation's file is unchanged.** OBSERVED.

## MAY

- **An answer given after the ship has gone is not kept.** The question is put again to a model while the launch is out; she is hoisted in; the model answers no. The answer goes to the station that is gone, and the kept leaving does not have it, so the model is asked once more another time. It errs on the safe side. Finding the leaving anew when the answer comes (`agents/remote.py`, near 1269) would mend it. OBSERVED.
- **"watcher may be taken up"** wants "the watcher's" as the rest of the sentence has it. OBSERVED.
- **A missing ship's number may be another ship's.** Ships are numbered as they are made. I took out the order that made the X, with the Y made after her: the Y had the X's number in the replay, the X's station was seated aboard the Y, and the X's leaving was said to be "of Y". The new words do not come, since a ship of that number is there. It is older than these commits, and the save has her name to tell by. OBSERVED.

## Your question on 249 (b): what a held model has by each road

I measured one held model, with a book open and eight turns behind it, in a game where the launch had been hoisted in after a model left her. OBSERVED:

| | by the transcripts | by its acts |
|---|---|---|
| the log of the ship | parts, at the second the launch's station left; said | as played |
| its journal, its record of replies, its samples counted | whole | whole |
| its conversation so far | whole, 34 turns | none |
| the book it had open | open | **shut** |
| what a live model is sent when it takes over | a fresh brief and the situation; the readings afresh | the same |

So the loss is smaller than it sounds. A live model that takes over begins at its own brief by either road, and a door reads only from there. What the acts' road really loses is the open book, with the count of turns that shuts it; and, I expect, a sample still open and unanswered at the save, which the transcripts' road sends again (INFERRED). What it gains is the right game.

**On mixing the two:** I would not begin there. By the transcripts, each reply and each door's act has a number that puts it in order among all the others, across every station. The acts have only the second and the count of inputs before them. Within one second, a lost station's acts could then fall on the wrong side of another station's reply. The transcripts' road also writes the acts afresh as it goes, so the lost station's would have to be woven in without being written twice.

**What I would try first:** take the acts' road for such a save, and carry over from the save the few things it drops for a station still held: the books, the turns ended, and an open sample. That is one road, already proved to give the log as played, and a short list. All of this last is INFERRED.

**Tests on 1b298677, slow ones included:** `test_ship_not_there`, `test_clock_fault`, `test_stopped_saves`, `test_replies_placed`, `test_consent_promises`, `test_checkpoint_rulings`, `test_checkpoint`, `test_agents`, `test_boat_hull`: 371 passed, 1 expected failure.

## Not checked
- The owner's own saves: not given and not asked for.
- The whole suite, lint, types, Windows, the page in a browser, a real door or a real model.
- An observer's game whose view is on a missing ship.
- The director's seat beside a kept leaving.
