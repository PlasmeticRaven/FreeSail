# Verdict 18: package 138's three commits after verdict 13b (d9683c99, db63480e, 239c4b9e)

Read at tip 7d959b93 on the stage `claude/trial-7`, 48fceb6d, and held against bf972314, on which my must stood. Python 3.11.18. Stand-in seats only. The seven commits of carried fault 329, and the one added above them, are another reader's: not read.

## The result

**PASS. No must. The must of verdict 13 is closed. Three shoulds, two mays.**

The three commits do what they say in ordinary play. The shoulds are of a fault, of a save an older build has already spoilt, and of the words for one rare case.

## The five questions

**1. My must: closed** (played). My own scenes of verdict 13, run again:

| Scene | bf972314, by transcripts | 48fceb6d, both roads |
|---|---|---|
| Loaded to before it was seated, run on past its old tick | seats itself | at no station; barred |
| Stood down, seated again later, then left for good | seats itself | at no station; barred |
| Another model had the station first, and it relieved that one | relieves it | the first stays; barred |
| It took a second station later | seats itself there | at no station; barred |
| The captain's recorded order | "setting the main topsail" again | not given |
| Another model asks for the station at the moment loaded | refused, "held by" it | brought to its consent question |

- *Ours, a consort's and one in the launch* alike. The next save, by both roads, has the same log and the bar.
- *Loaded to after its seating and before its leaving:* its station is empty, the loader says so, and it stays empty run on.
- *By checkpoint:* the game loaded early by the console's own door, saved, and taken up again from its checkpoint and without it, at three moments, each run on 150 seconds. Nobody comes.

**2. Nothing of the later record acts** (played, for an hour of the game). I made one game of 1,100 seconds on two ships with every kind I could: orders, journal notes, words said, a stand-by and its waking, a reply that came between two seconds as a live door's does, hails both ways, letters, the player's own orders and hail, a ship made by a world order, a seating, a relief, a stand-down, a leaving for good and one not. I loaded it and ran it on 3,600 seconds.

What I held it to is the same game played live to that moment and then left alone, with nobody at any model or key. **Each ship's log and each station's journal were the same, line for line,** by both roads, at 50, 220, 345, 470 and 650 seconds; and so with the leaving for good, at 50, 220 and 470, against a game where that captain leaves at the moment loaded. What was already under way still comes, as it should: a stand-by begun before the moment wakes at its time.

**3. The figures that differ: nobody can see them or be acted on by them** (measured and read).

- *Where in the play a station was seated* (`_start_after_inputs`, `_start_after_orders`). It differs only inside the save's record of the stations' acts, on a full load too. The live station's own figures are the same by both roads. The code reads them only to seat a station that has not yet started.
- *The mark of an order said twice* (`repeat_digest`), in one act's record. This one could matter, since a third same order brings the nudge. The live mark, its count and the nudge were the play's own by both roads: at every second by transcripts, and at each moment I loaded to by the acts, the seconds an order was given in among them.
- The game loaded by transcripts has these figures otherwise than the play did; by the acts it has the play's own. Saves of such loads, loaded again by both roads, have the same log and stations.

**4. The sight: right after every load of this build's own saves** (played).

- *For good:* 13 loads (six moments by both roads, and the checkpoint), at each of the three doors, at its own station and two others: 117 askings, all refused with the words of its leaving. The desk's table and the page's station line say "released: left the game: Enough, for good", or have no line at all where it had not been seated.
- *Not for good,* loaded to before the leaving: shown at its station, and it was there. That is true.
- *The case left* is far from play, but not quite as it is told. Nobody need break the act by hand: **one cause that lasts is enough,** if it breaks the second as the model leaves and breaks the leaving again when the guard makes it. I tried seven places. Only a fault in the acts' own recorder (`acts._entry`) did it, for one who left by the token, loaded by the acts. No reply a model can write reaches that place that I could see. The fault's file says it may be so.

**5. A fault in the writing: the leaving holds; it is not always said** (played). I planted the fault in the journal's note and in the log's line, once and every time, inside a second and between two, for good, by the token, and a stand-down with a note: 24 scenes, 48 loads.

- **In all 24 the station is released, the deck is back, and the model is barred or asked again as it should be; in all 48 loads too.** At bf972314 the same fault between two seconds left the model at its station.
- *Inside a second, failing once:* said in the log and the journal, and the same by both roads.
- *Inside a second, failing every time:* the log has no line of it; the table and the fault's file say it.
- *Between two seconds:* see should 1.

## Shoulds

1. **A leaving between two seconds whose writing fails is not said, and its own save is not written** (seen). This is how a real model leaves, by its door. The error goes to the door, the game goes on, and the log has no line that the model has left for good. The save that every leaving makes is skipped, since it stands after the block that failed (`Harness.leave`, and `stand_down` the same). If the game closes before its next save, the last one on the disk has the model at its station, barred from nothing. The save belongs with the release, in what is done whatever the words meet. It was worse before.
2. **A save an older build made after such a load still has the old game to come** (played). Loaded early on the trunk (be8fab3c), saved there, and taken up by this build from its checkpoint: the recorded models seat themselves at their old ticks as before. Without the checkpoint they never start, yet their stations stand in the game as if held. From bf972314, with no checkpoint, a barred model is shown at its station. The hand-over is mended, and not the save that was handed over wrongly before. How many such games there are I cannot say: it needs an earlier `--until`, and a save after it.
3. **The report's words on the case left** ("two faults in one second, reached only by breaking the act by hand") should say one lasting cause, as in 4 above.

## Mays

1. One fault inside `_release` still loses a leaving whole, inside a second or between two: the leaving is kept there last, after `_sync_captain`. The model is let go but barred from nothing, and a load has it back (seen, planted; so has a fault at the door of `leave` itself). `_sync_captain` only sets three marks, so I know of nothing that would fail in it. The comment says that a leaving "hangs on nothing else"; kept first, it would be so.
2. A fault in the acts' recorder between two seconds, for a leaving for good: the save has the bar by transcripts and not by the acts, the road another build takes (seen, planted).

## Tests

On 3.11, the four files named and the four these commits change (`test_leaving_for_good_holds`, `test_load_to_a_moment`, `test_leaving_in_a_broken_second`, `test_ship_not_there`):

- Fast: 241 passed, 1 expected failure.
- Slow: 112 passed.

## Not checked

- Carried fault 329's commits; the whole suite.
- The page in a browser: I read the station lines the server gives it.
- A real model at any door. A game with the director seated, or one in a fight, loaded early.

I changed nothing of the game and tried no cure. My scripts are in `reader/probes/p18`.
