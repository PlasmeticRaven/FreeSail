# Verdict 24: package 138 at f957e798

The three commits over 017aca30: 1c70f74d, 0c26b0d9, f957e798. Python 3.11.18, stand-in seats only. "The player" is the player's person in the game.

**The mend, 289d1f9c: PASS for package 138.** The observed game says nothing false now, by both roads, at the end, at a moment and at the next save; the new test fails by both roads with the old beginning put back; scenes (a) and (b) are word for word as they were; `squadron` and `captive`, another ship followed and the player's again, are quiet too; 15 tests of the file passed (TRIED). What follows is of f957e798.

## The result

**NOT YET: one must, small, new in 1c70f74d.** The must of verdict 23 is closed in both its scenes by both roads, both plants are now told of, and the mended Windows test protects what it did. But every replayed load of an *observed* game that has followed a ship now says that the replay parted, and it did not.

## MUST: a true replay of an observed game is said to have parted (TRIED)

`data/scenarios/the-channel-observed.yaml`, in which no ship is followed at the start. `follow "Two Brothers"`, a few seconds, save, load by the same build with no checkpoint. The replay is the same game: the same log, the same ship followed. The loader says:

> Its replay parted from the game as it was played at Morning watch (04:00), tick 3: you were aboard another ship in the game as it was played, who is not there in the replay. What you ordered there is given to the ship you are in instead. From there the game is another from the same beginning.

None of it is true. It is said by both roads, at the end and at a moment, after an order to her, after `follow nobody`, and again at the load of each next save. **017aca30 says nothing on the same scenes.** Nothing but the words is wrong.

**Why** (`freesail/core/left_out.py:279`, in `_as_recorded`): the record's body begins as the ship *followed* at the start, which here is none. This commit holds it against `world.his_body`, which is then "the ship". The two are never the same.

**Least mend** (tried in a copy on the shortest scene: the false words are gone, the log is the same): begin it with `"body": world.his_body`. And a test: an observed game, a ship followed, saved and loaded, says nothing of a parting.

## The measure (TRIED)

| What | On f957e798 |
|---|---|
| Scene (a): the player watches the X from home and follows home again; the replay takes the player to her | at home, body and view; "set the royals" accepted in the Amazon; the parting is said; the next save is the same game. To a moment while the X is watched: body at home, view on the X |
| Scene (b): the player watches the X, goes aboard, comes home; the X is lost in the replay alone | at home, body and view; the 2 orders given aboard are left out, the 2 given at home are given there, and the loader says just that |
| Nothing parted, the same goings aboard: checkpoint and both roads, at the end and at a moment | the move is written; every log is the play's; no word of a parting |
| Plant: not put at an order | told of, by both roads |
| Plant: not put at the end | told of, by both roads |

Both scenes and the two plants were by transcript and by acts.

## The rest of the three commits

- **The builder's own mend** (orders counted as left out only for a ship the replay lost). With the launch never hoisted out in the replay, the two orders given from her are carried out in the Amazon, and the loader says they are given there and not that they are left out (TRIED). 017aca30 says the same in this scene, so I did not see the false words that the builder's gate found. The other side, orders left out aboard a ship who was lost, is scene (b).
- **The mended test for Windows.** It still protects it: with the pattern made blind to capitals the test fails (TRIED, on Linux). The new name has digits that no other file there has, so it can no longer be the same file on Windows (READ; I have no Windows).
- **The two shoulds** are built. "And in the replay you were not" is what the loader says.
- **The launch**: going down into her is written by both the boat's road and the common one, once (TRIED).
- **Saves three deep** with officers at work: the player, the logs, the journals, the inputs and the moves are the same at each. (One taken up by its acts and then forced by its transcripts is another game, as it always was.)

No shoulds. Nothing for later.

## What I ran

Every probe under a time limit; the scenes above, on f957e798, and the observed game and the launch on 017aca30 too. Tests, two workers: 13 of `tests/test_ship_lost_in_the_replay.py` (the new ones, and those on where the player is and what is followed) and the whole of `test_save_in_place.py` and `test_observer.py`: 72 passed, none failed. None of `test_observer.py` holds the loader's words, so none tells of the must. I began the rest of the first file, with `test_ship_not_there.py` and `test_load_to_a_moment.py`, and stopped them unfinished, for they were slow; I claim nothing for them.

## What I did not check

The whole suite; Windows itself; the join with the ships session's tip; the seated officer's going aboard beyond its own test; a game with a real model; the console and the browser by hand (the words are the loader's own).
