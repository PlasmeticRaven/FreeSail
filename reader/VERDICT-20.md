# Verdict 20: package 138 again (5f8f4ad3, on the stage `claude/trial-4`, 128499ff)

Read on **Python 3.11.18**. Stand-in seats only. Compared with 7d959b93 (verdict 18) and, for older saves, with the trunk, be8fab3c. "The player" is the player's person in the game.

## The result

**FAIL, two musts, both in `his_moves`.** Everything else asked for holds: my should 1 of verdict 18 is closed, the changed test gives nothing up, the seat is stored in one place, and a refused save is refused in plain words.

Where the replay runs true, the player is in the right ship every time. The two musts are where it has parted from the play, which is what the record is for.

## MUST 1: until the player's first move, the save does not govern (played)

In play the player orders the boat to the X and is refused: "The X is a mile off, beyond a boat's pull". The player stays at home, orders "set the royals", "say all is well at home", "take in the royals", "make sail", and saves. The save holds it plainly: `his_moves` is `[]`, `player_in` is "the ship". It is loaded as another build's, in a replay that has the X nearer. There the same order is taken, and the boat goes.

- **The player is handed over aboard the X,** a ship never entered in play.
- All four orders are given aboard her, and the three to the sails are refused: "You are aboard the X as a visitor".
- The loader says that the Amazon's log parted, and nothing of the player's being in another ship. One line is untrue: "The log shown is the X's, the ship followed at the save's end."

The record of the replay begins with no ship, and with none nothing is compared (`_as_recorded`, `freesail/core/left_out.py`). An empty `his_moves` is a word too: never moved. A driver's `follow` clears the record in the same way: followed the X and back, then the same boat, and it ends the same (played).

At 7d959b93 the scene ends the same way, so this is not made worse. But the report's rule is that the save governs, and here it does not.

I made the replay part by changing the X's place in the save's first order. The refusal and the acceptance are the game's own.

## MUST 2, NEW HERE: after a load where the save governed, the next save is another game (played)

In play the player visits the X and comes home. In the replay the player does not come home (I changed the "come aboard" in the save). The save governs, and the player is handed over aboard the Amazon: rightly. The player orders "set the royals", which is carried out, plays on two minutes and saves.

That save, this build's own, replayed by either road:

| | 7d959b93 | 5f8f4ad3 |
|---|---|---|
| The player after the first load | in the X (wrong) | in the Amazon (right) |
| The next save, replayed | the same game, both ships line for line | **"set the royals" is refused, "You are aboard the X as a visitor"; no royal is set; both logs differ** |

The other way round (aboard in play, never gone in the replay) is the same: "set the royals", refused in play, is then carried out by the X.

The hand-over puts the player's body in the ship (`_put_in`). That is written in `his_moves`, but it is no input and no act, and the next replay does not make it: it gives the orders to the ship and leaves the body where it was until the end. The report says "by either road the next load is that game". It holds for a ship *lost* under the player, which the builder's test has. It does not hold here.

The same shows inside one replay: with the player not home in the replay, the "set the royals" ordered at home is given to the Amazon and refused there.

Not reached where the save is taken up from its own checkpoint (read). Reached by `--until`, by a missing checkpoint, and by another build that replays it.

## 1. The test changed: nothing given up (tried)

The old test put back beside the new code **fails**, as it should. Its save has `his_moves`, so the parting is now found at tick 30, where the player went into the launch, and no more at tick 60, where something was first done aboard her. The sentence it looks for no longer carries the words "Its replay parted".

- *What it protected:* that on a save with no marks in its log, the first word of a missing ship is also the word of the parting. It still protects that, on a save of that age, and first checks that `his_moves` was there to take out.
- *The new form* has a test of its own, stronger than the old. No save with `his_moves` lacks the log's marks, so no real save falls between the two.

`tests/conftest.py` puts one fixture and three tests in the slow tier. Every entry carries the name of `test_ship_lost_in_the_replay.py`, and the lookup is by file, so no other file's test is moved (read; I began a count of both tiers and it was too slow to finish).

## 2. My should 1 of verdict 18: closed (played)

A stand-in seated through the desk by each of the three doors, leaving with its turn open and out of turn, by six ways: `opt_out` for good and not, the token, `stand_down`, the door closing, and `opt_out` after a release; the note failing, and the log's line failing. **72 leavings: 72 saves made,** and each loaded by both roads has the model gone, and barred where it left for good.

- *The note fails:* the log has its line.
- *The log's line fails:* the log has none, and could not; the save and the table say it.
- My other scenes of verdict 18, inside a second and between two, hold as before. My two mays stand, and the report says so.

## 3. `his_moves` where the replay runs true: right (played)

Loaded by checkpoint and by both roads, to the end and to moments before, at and after each move. **No load of these had the player in another ship than the play did:**

- a visit and home;
- aboard a prize we had taken, staying there;
- the X lost after the player was home, and lost with the player aboard;
- away a second time after coming home;
- in the ship's own launch; followed elsewhere by the driver and back; never moved.

*The X lost in the replay alone,* with the player aboard: put home at the tick play had it, both orders given there carried out, and the loader says both truly.

## 4. An older save, made on the trunk (played)

The player visits the X, calls the boat, and waits fifteen minutes for it: says three things and writes a letter meanwhile. At home, three more orders. Where the replay runs true, the game is the play's, line for line. With the X lost in the replay:

- **Where:** the Amazon, from the moment she was lost if the boat was called already. **What is told:** that, from when, how many orders are carried out, and that the save does not say when the player was home. All true but one word.
- **What it loses is more than fifteen minutes.** The letter puts the player in the *Amazon's* cabin, and nothing brings the player up again. "Set the royals" and "take in the royals", ordered on her deck in play, are refused: "You are in the cabin; go on deck". One order in the gap spoils those after it, to the save's end.

It is far better than 7d959b93, which threw all of them away.

**SHOULD 1.** The loader says "what you ordered from then on is carried out there: 6 orders", and two were refused. "Is given there" would be true. The report's "what the guess gets wrong" should say that an order in the gap can spoil the later ones.

## 5. The player's seat: one place (tried, and read)

`set_seat` in `freesail/agents/seat.py` is the only thing that puts a seat into a ship's `extra`; two other places, in the same file, only take one out. `tests/test_extra_stores.py` fails on 7d959b93, naming `freesail.core.fault 'player_seat'`, and passes on the stage.

## 6. The words of a refusal and of a failed save (tried)

*Refused:* "Not loaded: ... The game in the save was played on a newer build (...) than this one (...), and there are things in it that this one does not know. It cannot be opened here: load it with the build that wrote it, or a later one." Plain, and it says what to do. The same with `--until`, with `--replay-anyway`, with a checkpoint beside it, and for an act as for an input.

*Failed at the second's end:* "Not done at the second's end: the save .../freesail-seed7-tick30.json: OSError: [Errno 28] No space left on device". It names the save now. By the console's own `save`: "Could not write ...: No space left on device."

## SHOULD 2: what the loader says where the save governed (seen)

- The sentence that the player was in one ship in play and another in the replay is left out wherever a log parted earlier, and in all three of my scenes one had. The player is handed over in another ship than the replay had, with orders refused on the way, and is not told.
- "The log shown is the X's, the ship followed at the save's end" is said when the player is handed over in the Amazon.

## Mays

1. A model that leaves by its own reply while the disk is full: the log says "the game is saved", the save fails, and only the terminal is told. The desk's own words to the player say nothing.
2. The refusal says "newer" of any build that is not this one: of an older one and of one with no stamp too. "Another build" would always be true.
3. An older save, loaded to a moment before any order is carried out at home, is told "0 orders. This save does not say when you were home, so the first of those may have been given aboard the X."
4. That same line, "Not done at the second's end", has the error's own name and number in it, and no word on what to do.

## Tests, Python 3.11

Ten files with their slow tests: `test_ship_not_there`, `test_ship_lost_in_the_replay`, `test_leaving_in_a_broken_second`, `test_save_in_place`, `test_unknown_entries`, `test_extra_stores`, `test_leaving_for_good_holds`, `test_load_to_a_moment`, `test_clock_fault`, `test_replay`: 411 passed.

## Not checked

- Coming home from a prize: in my scene she drew off beyond a boat's pull, and the order was refused.
- A boat of the player's own missing in the replay, beyond the builder's test.
- The brig's striking and the loss of the X are made by my script at the same second in play and in the replay, not by gunfire or the sea.
- The journals' reader's must; the join with the ships session's tip; Windows; the rest of the suite.

I changed nothing of the game and tried no cure. My scripts are in `reader/probes/p20`.
