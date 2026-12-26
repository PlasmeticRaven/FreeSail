**PASS** on d37b980354fe8e3a3e94695d82d01439779492f0 (a share of carried fault 450, beside 0335b5bfd). No answer is changed that I could find, by reading, by a snapshot of the whole world round each question, or by eleven games on both trees. No must, no should.

Python 3.11.18, scripted stand-ins only. No file of the game was changed. All tried unless marked read.

## (a) Does either question change anything by being asked?

**No.** In eight scenes (by day and by night: the captain on deck, below, asleep, and below with the player at the officer's station) I laid the whole world, some 4.7 MB of it, beside itself before and after each of the four askings: `is_asleep`, `effective_place`, `_captain_asleep_or_below`, `held_officers`. People, random streams, logs, inputs, caches on the world: nothing changed.

- **There is one write in the road, and it is not reached (read).** `People._asleep` spends a watch-keeper's call (`p.up = False`). For the captain it returns before that line, and the captain is the only person asked of here. Asked of Mr Pascoe, the snapshot sees the change, so it can see one.
- **A muster (read):** the old `held_officers` mustered a ship's people by reading the bindings, and with nobody seated the new one does not. All who ask it where that could matter ask after the muster: `reports.tick` and `_devolution` look first, `watches.tick` too, and the boat's report wants somebody of hers ashore, whom only a muster can have put there.

## (b) Is there a third way for a station to be held?

**None that this could miss (read).** The early answer looks at the same two things, `agents` and `player_seat`, that the loop after it takes a holder from. With both empty the loop could only answer nobody. So a director's seat, a visitor's station, a seat waiting its turn in a loaded game or a station bound in a file is either in one of the two, and the loop runs as before, or it was not counted before either.

## (c) By play

The western Channel with the business on, strangers put on the sea, the same inputs on each tree. **Every ship's log the same line for line, with its data; every person's place; and the save, but for the salt each save draws for itself.**

| Game | reports sent down | calls for the captain |
|---|---|---|
| on deck, by day | 0 | 0 |
| below, by day | 22 | 0 |
| below by night, then standing in on the land till she grounds | 19 | 6 |
| asleep by night | 12 | 3 |
| asleep by night, then the land, till she grounds | 19 | 6 |
| asleep by night, a stand-in model the officer | 0 | 0 |
| below by night, a stand-in model the officer, the land | 0 | 0 |
| below by night, the player the officer, the land | 0 | 0 |
| a model seated, paused, resumed and stood down, the captain up and down between | 36 | 1 |
| the same by night, and the land | 18 | 5 |
| the captain sent aboard a brig and home, then below: the command devolves once and is resumed once | 11 | 0 |

With an officer's station held from the start the rules' officer says nothing, on both trees.

## Its tests

Two, both pass; both fail on 0335b5bfd.

## What I did not check

- A game loaded in the middle of any of these. A ship with a second officer's station by her wardroom file. The whole suite; Windows; a real model.
- The time saved, and what was named as not under reading.
