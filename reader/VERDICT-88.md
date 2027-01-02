PASS for package 153's 0730e82d812dfd7cd8813df8aa1ef037583ba24f in the part that is mine, item 1 of the delta above c3b3930d6 (the scenario's own ship keeps her names, and an older save of her): no must.

The officer's reader, by play, 2 January 2027. The older saves are of d33026f59, the trunk's commit the bundle stands on ("the trunk"). Linux, Python 3.11. No model and no client was started.

## WHAT WAS ASKED

Each game: the player's own ship, a French corvette and a British brig put on the sea beside her, orders, a word to an officer by name, an hour and three minutes. I compared every person (name, post, home, where), every ship's muster (name, rating, both skills), and every ship's log.

**1. A trunk's save opened here.**

| own ship | flag / file | people and skills, by every road | logs |
|---|---|---|---|
| `trial-trade-stranger`: Mr Travers | British / American | as played | as played |
| `morocco`: Mr Travers | British / American | as played | as played but for the hail (below) |
| `biscay-north`: Mr Bowen | American / English | as played | as played |
| `lesson-falmouth`: Captain Bowen | British / English | as played | as played but for 522 (below) |

The roads: the checkpoint, the transcript, the acts, and as another build's save by the loader's own choice.

**Where a log parts** it is at another item of the bundle, and the loader says so with the second: "beyond hail" has other words (531), and `steer SE` given as she fills is taken where it was refused (522). In the trial and in `biscay-north`, sailed without the hail, every log is the play's to the letter. By the checkpoint nothing parts at all.

**2. Played on, saved and opened again:** sixteen minutes more with a French corvette newly met. Our people are the same, the two strangers met before keep the names they had, the new one has French names, and the second save is as played by all four roads (but for the same two partings, where the game was opened by its checkpoint and its second save is replayed).

**3. This build's own games** of the trial, `morocco` and `lesson-falmouth`: as played by every road, and again after playing on.

**4. My comparison finds the fault where it was.** The trial's trunk save opened on c3b3930d6 by the transcript: Mr Travers is "Mr Bowen" and the boatswain Mr Paul is "Mr Pascoe".

**5. Item 2, the skills:** in four games the corvette's 167 and the brig's 16 have other names than the trunk's, and every rating and skill is the trunk's, man for man.

**6. A save made on c3b3930d6:** it does not matter. It was never merged. By its checkpoint it would keep its people; a replay of it here would have other names and skills (by reading; not played).

## SHOULDS

None new. VERDICT-83's stand, one of them seen again: a British brig taken by the French corvette within the minute is manned with French names.

## WHAT RAN

`own.py` in `reader/own-88/`, on the hash, the trunk and c3b3930d6. Tests on the hash: `test_worlds_ships_153.py` and `test_small_things_153.py`, 37 passed.

## NOT CHECKED

The second save of `biscay-north` with the hail, and of `lesson-falmouth`, by every road from every opening: my time limit cut those runs. Stations held by models in these games; a ship taken and the player aboard her; a save older than d33026f59; the pinned days of the trials; items 3 and 4 (the play reader's); the suite, plants, Windows.
