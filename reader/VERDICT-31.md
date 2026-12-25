**NOT YET: ONE MUST in my judgement, and it is older than this tip: the ruling is yours.** When a ship is lost under the player in a replay by the transcripts, a model aboard the player's *own* ship falls silent from then on, its notes are lost, and the loader does not say so. A small mend is tried.

The test changed in 8add0d5f gives nothing up. The new words of the refusal are true of every case a player can meet.

Read, as second reader: package 138's tip 017aca30, played on your stage 7f8e8c6b, against the trunk be8fab3c. Python 3.11.18, scratch copies. Stand-in seats only: no command-line agent program and no real model was started. Every loss, and every order that differs in the replay, was made by my hand. TRIED = I ran it and saw it. READ = I read it and reasoned. The scenes are in `reader/scripts/s31.py`, by the names given here.

## MUST

**M1. The officer of the player's own ship falls silent, and his notes are lost. TRIED** (scenes `silent`, `lost`, `gap2`). `freesail/agents/harness.py:5462`, `_due`.
- The player goes to the X by his boat (aboard at 1054), orders something there, calls his boat, and is home at 2100. A model is the Amazon's officer all the while, and writes a note a minute. In the replay alone the X is lost at 1140.
- By the transcripts the Amazon's officer writes nothing from 1171 on. **If the player gives no order at home, he has 23 of his 64 notes, and is still silent two minutes after the load.** If the player gives one, he begins again there, late, and gets no farther than 26 of 45.
- The loader says "what was done aboard *her* from then is left out", and "1 order you gave ... is left out". Of the 41 notes of an officer aboard a ship to whom nothing happened it says nothing.
- By the acts he has all of them. With the player at home when she is lost, he has all of them by both roads.
- The cause: in this replay a reply waits until as many *orders* have been carried out as in play. An order of the player's that is left out is put among the inputs, and not among the orders. So the count never catches up, for any model on any ship.
- **The trunk has the same gap** (24 of 45, by the same scene). There the other road stops on a bare error, so there was no good load to set beside it.

*Mend, tried* (at the end): where the reply says how many *inputs* came before it, wait for those. This package keeps that count in step. An older reply, that does not say, waits as before. The officer then has every note at its moment, with one or two nudges of the harness's own besides, and the ordinary visit is the same game by every road.

## SHOULD

**S1. A word for a boat's officer is written in the ship's officer's book. TRIED** (`b41.py`). The player is in the launch and says "tell the officer: keep her bailed" to the model who has her. The launch is not in the replay. The word is then written in the book of the *Amazon's* officer of the watch, who is another man: "The captain's word, kept for whoever takes the station: keep her bailed". The next model at the Amazon's watch would be told it.
- The loader does say that what he ordered there is given to the Amazon. But for a ship who was there and is *lost*, the same words are left out and counted.
- *Least mend, not tried:* leave out what is said to a station (`tell`, `ask`) where the ship he was in is not there, and count it.

## MAY

- **Y1.** The refusal ends "load it with the build that wrote it, or a later one". Where the save has this build's own stamp (the second half of the test's cases), the build that wrote it *is* this one. No player should meet it: this build refuses such a game before it could save it. "The build it was played on" would be true of both.
- **Y2.** The same sentence says "was played on another build" of a file that is only damaged, or altered by hand, where an entry has no kind at all. READ.
- **Y3.** A game loaded by the transcripts, in which the load put the player home, and which *another* build then opens by its acts, has one second in another order: the line "The drivers follow Captain Bowen aboard the Amazon" stands before the officer's order of that second, and not after it. The loader says that the log parted there, which is so. Nothing else differs. TRIED (`stays2`).

## What you asked

**1. The test changed in 8add0d5f** (`test_truth_7_998_where_nothing_parted_before_her_it_parts_there`). TRIED (`t41.py`, `pl41.py`).
- *Before,* it held this: in a save with no marks along its log, where a ship is not there, the loader names that moment as the parting. It built such a save by taking the marks out of a new one.
- *Why it had to change:* a new save now says as well when the player went into the launch (tick 30), which is a true parting, and sooner. The test's save was a mixture that no build ever wrote.
- *Now,* it takes that record out too, first asserting that it was there, and holds the same words as before. The new test beside it holds what is said where the record is there.
- **Nothing is given up.** I read the loader's words for five kinds of the same save, by both roads: of now, without marks, without marks and record, with everything of its age taken out, and without the record alone. Each names the right first parting, and still says that the launch was not there and what was left out.
- *Planted:* her absence not said, the changed test fails, and two more. The save's record never followed, or the boat spoken of as if she were there: the new test fails. A save without the record read as "he never left": neither of these two tells, but the two tests of an older save do.
- One small thing: its save still has `player_in` and `first_ship_foundered`, which none of that age had. Without them the words are the same.

**2. The journals.** TRIED. In each scene I compared every book, of every station and person, on every ship, by who wrote it and when: play beside the checkpoint, the transcripts and the acts, and then the next save by both.

| the player | the books |
|---|---|
| goes to the X and comes home; or is there at the end | all the same, by every road, and in the next save |
| the same, seated as the officer (his own book goes with him) | the same: there at the end, by every road |
| follows the X by his choice, his body at home | the same; and the X lost at 150: hers end there, the Amazon's are whole |
| was fetched home in play, and in the replay is not: the load puts him | nothing in a wrong book; the Amazon's officer notes "The captain has the command again" at 2102 for 2100 |
| went in play, and in the replay does not: the load puts him aboard | nothing in a wrong book; the words said aboard her are in her books |
| seated as the officer, went in play and not in the replay | his seat stays home, and his notes go in his own book |
| the X lost under him | M1; the rest right |
| the X lost, he aboard her at the end | refused, in true words; with `--replay-anyway`, he is put in the Amazon, and no book is a wrong one |

After each load I had the player speak and give words to the stations: each went to the right book, and was the same in the next save as that save truly is. Where he is a visitor, his word is said to the man and not written in a book, as in play.
Not tried: the seated player's own coming home (the launch was away, and I did not find another way home for him).

**3. The refusal** (`tests/test_unknown_entries.py`). "Another build" is truer than "a newer build", and nothing is given up: the sentence before it, the name of the build where it is known, and the bar on naming the entry are all still held.
- I looked through every version of `core/replay.py` in the history for the kinds of input it gives again: this build knows them all. So no older save is refused. The kept saves have a test.
- A real case is coming: the ships session's tip has a kind of act, `with_its_person`, that this tip has not. Until they are joined, a save of that build is refused here in these words, and they are true. The list of acts is made from the game's own table, so the join brings it in without a hand. READ.
- Y1 and Y2 are what is left.

## What ran

- The four plants above, each against the tests named.
- With my mend of M1, `--slow -n 2`: test_replies_placed, test_ship_lost_in_the_replay, test_ship_not_there, test_replay, test_checkpoint, test_unknown_entries: 282 passed, none failed. None of them tells the gap itself: a test of it is wanted.

## Not checked

- What the view's reader has: the save governing from the first second, and the two new kinds of move, but for the journals' side of them.
- 138 joined with the ships session's tip. The mend of M1 is in `harness.py`, which that session holds open.
- The rest of the suite; Windows; the page in a browser; any real model or saved game of the owner's.

## The mend of M1, as tried

```diff
diff --git a/freesail/agents/harness.py b/freesail/agents/harness.py
index 8ae65a8ee..d15c1b374 100644
--- a/freesail/agents/harness.py
+++ b/freesail/agents/harness.py
@@ -5459,10 +5459,13 @@ class Playback(Transcript):
     def _due(self, e: dict[str, Any]) -> bool:
         w = self.world
         tick = int(e.get("tick") or 0)
-        if w.clock.tick < tick or len(w.journal) < int(e.get("after_orders") or 0):
+        if w.clock.tick < tick:
             return False
-        # an act made after an input that is no order (package 37i; absent before it)
-        return "door" not in e or len(w.inputs) >= int(e.get("after_inputs") or 0)
+        if e.get("after_inputs") is not None:
+            # an input left out (`core.left_out`), or an order refused here that play carried out,
+            # is counted among the inputs and not among the orders, which would never catch up
+            return len(w.inputs) >= int(e["after_inputs"])
+        return len(w.journal) >= int(e.get("after_orders") or 0)
 
     def reply(self, turns: Any) -> Reply | None:
         if self.at >= len(self.entries):
```
