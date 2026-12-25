# Verdict 23: package 138's renamed tip (017aca30, on the stage `claude/trial`, 7f8e8c6b)

The delta on verdict 20 (5f8f4ad3): 241f658a and 017aca30. Python 3.11.18, stand-in seats only. "The player" is the player's person in the game.

## The result

**FAIL, one must, with one root.** Both musts of verdict 20 are closed in the scenes that found them, and the two shoulds are built. But the first of them has a hole left: **a player who is *watching* a ship by a driver's `follow` when the boat brings the player aboard her.** It is not made by these two commits.

## MUST: a body that goes into a ship already followed is written nowhere, and noticed by nothing (TRIED)

`movement._drivers_follow` returns at once where the ship followed is the one the player goes into. So there is no entry in `his_moves`. And `_as_recorded` (`freesail/core/left_out.py`) holds the record against the ship *followed*; the place of the body, which it keeps too, is held against nothing. Two scenes come of it.

**1. The replay takes the player where play did not.** In play the player stays at home, follows the X for twenty minutes to watch her, follows the Amazon again, and orders "set the royals". In the replay a boat brings the player to the X meanwhile (I changed one order in the save, to make it part). Nothing notices. "Set the royals" is **refused**, "You are aboard the X as a visitor", and the player is handed over with the body in the X and the view at home. The loader says nothing of where the player is.

**2. The journals' reader's old must, back again; no order changed.** The player sends the boat, watches the X as it pulls, goes aboard, comes home by "come aboard", and orders "set the royals" and "say all is well at home". The save's only move is the coming home. The X is lost in the replay alone, with the player aboard. By both roads:

- the two orders given **at home** are left out with the others ("4 orders among it");
- the player is handed over **in the X, who is not there**, body and view;
- the loader says the opposite: "You were following her, and are following the Amazon now."

*Where the replay runs true it does no harm:* by checkpoint and both roads, at the end and at a moment aboard, the player is where the play had the player, and every log is the play's (TRIED). The record is untrue all the same, and `player_in` in the same save is right.

By the reading, and not tried: the move of the body written down whatever is followed, and the record held against the body as well as against the ship followed.

## 1. The two musts of verdict 20 (TRIED)

| Scene | Now, by both roads |
|---|---|
| A boat refused in play for distance and taken in the replay; four orders at home | handed over at home; all four accepted, in the Amazon |
| The same after a driver's follow and back, the boat coming later | at home; the orders given there |
| Not brought home in the replay | at home; "set the royals" accepted |
| Never gone in the replay, aboard in play | aboard the X; the order there given there |
| The next save of each | the same game |

**The next save, harder.** A game with a model officer in each ship, who writes and orders every minute. The save governs at the load, new officers go on, and the player orders. Then saved, loaded by checkpoint, by transcript and by acts, played on from there, saved again: three saves deep, both ways round, the first load by either road. Every ship's log, every journal, the inputs and `his_moves` are the same at each. (A game once taken up by its acts goes by its acts after that, by the loader's own rule. Forced by its transcripts against that rule it is another game, as it always was.)

## 2. `put` and `view`: older saves, and the trunk (TRIED)

- *A save of the trunk,* with none of it: runs true, the play's log.
- *A save of 5f8f4ad3's,* with moves and no `put`: a visit, one aboard, a driver's follow and the launch, by checkpoint and by replay: the player in the right ship, no parting.
- *Where the replay runs true on this tip:* a visit, one aboard, a prize, twice away, a driver's follow, the launch, a ship lost in play after. 99 loads by the three roads, to the end and to the seconds about each move: none had the player anywhere but where the play did.
- *A save of this tip, with a `put` in it, on the trunk:* by its checkpoint, the play's logs to the line. Replayed, the trunk reads no `put`, has the player in the X, and says "Its replay parted from the game as it was played between ...". A plain word, and true; it does not say that the player is elsewhere, which the trunk cannot know. No harm more than before.

## 3. The count that places acts and replies: it does not move (TRIED)

In the game of section 1 the inputs were the save's own after the load that governed, eleven for eleven and eight for eight, though a `put` was written. In every save after it the acts stood at the same tick, station, ship and count of inputs, and each officer's replies came where they had.

## 4. The two changed expectations (READ)

- *"newer build" to "another build":* gives nothing up. The rest of the test holds the refusal, the build's name where there is one, and that nothing is loaded. The new words are truer (my may 2).
- *The test of the save that governs:* its sentence is new, its check that the orders were done stands, and it has a check more, that no order at home is refused. That is stricter. The stand-in for `follow_him` now lets a load's own move through, or it would undo what it tests.

A third changed with them: "carried out" became "is given there: 4 orders." with the count still held, and a check for "0 orders".

## 5. Plants of my own on the three new tests (TRIED)

Each taken out in a copy, by the transcript road:

| Taken out | Fails, of 4 |
|---|---|
| the record begins with the ship the game begins with | 2 |
| the mark `put` | 4 |
| a `put` is no parting | 4 |
| the load's move is written at all | 4 |
| the `view` | 1 |
| the body put where the record has the body | 1 |
| a driver's follow told to the record | 1 |
| said whatever parted before it | 3 |
| **put in place as the player gives an order** | **none** |
| **put in place as the replay ends** | **none** |
| the going aboard not written a second time | none |

**SHOULD 1: two of these are held by no test here.** Both are for the very second in which the two part: an order given in it, and a load `--until` it. The second after, the ordinary way does the work, and every scene of the three tests lies later. They were run by the transcript road alone, and an older test may tell of one: I did not run them all.

## SHOULD 2: one sentence is untrue one way round (seen)

"In the game as it was played you were with the X, and in the replay **you had gone into another ship**." Where the player went aboard in play and never left home in the replay, the player had gone nowhere. "And in the replay you were not" is true both ways.

## Verdict 20's shoulds and mays

- The loader says "is given there", with no "0 orders" and no "first of those" after it (seen). The report says what the guess can lose (READ).
- The player's being kept is said whatever parted before it, and the log said to be shown is that of the ship the player is with (seen).

## Tests, Python 3.11

`test_ship_lost_in_the_replay`, `test_unknown_entries`, `test_load_to_a_moment`, `test_ship_not_there`, slow tests in: 156 passed.

A wider run, with `test_leaving_for_good_holds`, `test_replay` and `test_checkpoint` too, I stopped for time after 120 had passed and none had failed.

## Not checked

The join with the ships session's tip. A player who holds a station with a model at it, moved by a load. Windows; the rest of the suite.

I changed nothing of the game on any branch; the parts were taken out in a copy, since deleted. My scripts are in `reader/probes/p23`.
