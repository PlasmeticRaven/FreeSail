0c9b3c4b (carried fault 21, the rulings): NOT YET by the letter of the bins, by one small must. No game is lost by it, and whether it holds the hash is yours to say. The must of VERDICT-40 is closed.

# The delta 31e59458..0c9b3c4b

Python 3.11, each run under a time and a memory limit; every model a script; no agent program or client started. Scripts in `rulings-41/`, and those of `names-40/` run again.

## (a) The pencil: closed

My own case: two files, the mark in its own. A mark already in the file and in this game too: one file.

## MUST

**M1. The same game at one tick is not always one file now; it was on 31e59458.** (Run on both, `rulings.py`.) The clock stopped, one station leaves; the player gives, belays or strikes a STANDING ORDER, or the director's brief is changed; a second station leaves. 31e59458: one file, and by its code the trunk too. Here: a "-2". "The same in both" is the wrong ruling for `standing_orders`, `stations` and `director`: they are how the game stands now. The journal, the inputs and the journals of the stations say how they came to be so, and those are asked for. The report says of a second station leaving after the first that it "is written over as it always was".
**What it costs:** a second file that is not needed. Nothing is lost, and the line that names the file is true. Not every leaving does it, only one with such an order between.
*Least mend, tried (`mend21b.py`):* those three keys moved to `SAID`. One file again in each; the two-game cases are still two files; the builder's sixteen tests pass.

## (b) What was right is right still

- One file, with the clock stopped between the leavings: nothing done; an order; a world order; a mark made; a third station seated; the station seated again by another, once or to leave again; taken up by the checkpoint and left at once, twice over.
- My four kinds of differing games: two saves each, as in VERDICT-40, each with its checkpoint (a stopped game has none).
- Twelve saves of older builds, by the checkpoint and by the replay: the same on the trunk and here. The delta touches no digest.

## FOR LATER

1. A mark RUBBED OUT between two leavings makes a "-2". Rightly, I think: the file has what the game has not.
2. Two games alike to the last word but for the token budget their client gave are one file (`budget_tokens`, ruled "how it stands now"); the first's number is lost. No other thing of the game is.

## WHAT RAN

- `test_own_save_names`, `test_checkpoint`, `test_older_checkpoints`, `test_station_saves`, `test_save_in_place`, `test_stopped_saves`, slow ones too: 123 passed.
- `ruff` clean on the two Python files.

## NOT CHECKED

- The standing order given through a running page or console; I gave it to the game itself. Saves of a later build, and two servers, by your brief.
