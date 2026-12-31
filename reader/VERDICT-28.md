PASS for the leak's mend, by 19fae307. No must and no should. The saves and the checkpoints of ordinary play are the same with it and without it, and the memory is let go.

The twenty-eighth reading, 31 December 2026: `claude/ships-leak` beside the trunk be78f8265. Between them the game's code differs in the ten lines of `_Unpickler.load` alone (READ). OBSERVED means I ran it and saw it. On Linux, by Python 3.11.18, 3.12.3 and 3.12.0. I read 7f32bd1da; 19fae307 adds a test to it and nothing else.

## 1. The saves and the checkpoints are the same. OBSERVED.

Nine games on both trees, each step by step: Spithead, Mahon, the Strait, a convoy of six, a frigate with her boat away to a brig, and four of the kept saves (the Harpy's at tick 602,100, a captain on a visit, the officer's, the bilander's with the boat called). In each:
- two world orders refused and two done, by the door that tries them first on a copy;
- a save with its checkpoint, read back by the game's own loader and by `game()`;
- the five that were begun afresh replayed by their acts;
- each road run on ten minutes, and saved and read once more.

**Every line is the same on the trunk and on the hash:** the log of every ship, the save's digest, and the kept state to the byte. The game never saved, the one from the checkpoint and the one by its acts end alike. All nine were run by 3.11.18 and again by 3.12.0.

A save written by the trunk opens on the hash by its checkpoint, the boat still away, and goes on as it did; and one written by the hash opens on the trunk.

## 2. The memory after forty world orders. OBSERVED.

The process's size in MB, before and after; and the Worlds alive after a collection, where one is right.

| Python | game | trunk | hash |
|---|---|---|---|
| 3.12.0 | the Harpy's | 127 to 1,053; 42 Worlds | 115 to 177; 1 |
| 3.12.0 | the convoy | 153 to 505; 42 Worlds | 152 to 199; 1 |
| 3.12.3 | the Harpy's | 120 to 225; 1 | 120 to 181; 1 |
| 3.12.3 | the convoy | 145 to 234; 1 | 146 to 192; 1 |
| 3.11.18 | the Harpy's | 110 to 143; 1 | 110 to 122; 1 |
| 3.11.18 | the convoy | 145 to 168; 1 | 145 to 151; 1 |

- **The leak is 3.12.0's, and the mend ends it.** On the trunk each order leaves a World, some 23 MB on the Harpy's game. On the hash 120 orders end at 195 MB.
- **3.11.18 and 3.12.3 do not leak on the trunk.** The mend still lowers what is held: on 3.11 `tracemalloc` has 23 MB before a collection on the trunk and 13 on the hash, and half a MB after one on both.
- **Loading a save leaked too on 3.12.0,** a World each time: eight loads, eight Worlds. On the hash none. So it is for a file written of a ship and not of her game.

## 3. The tests. OBSERVED.

- `tests/test_checkpoint_of_a_ship.py` with its slow tests: 21 pass on 3.11.18 and 21 on 3.12.0.
- With the ten lines taken out: both cases of the added test fail on 3.11.18, and the first test fails on 3.12.0. So the pair holds the mend on every Python that I tried it on.
- 163 more fast tests of the checkpoints, the saves, the hulls and the clock's faults pass on 3.11.18.
- A file that names what it may not, and one cut in half, are refused in the same words on both trees.

## EDGES

None found.

## NOT TRIED

- Windows, and the owner's own game with its 138 MB an order: these games are smaller.
- A game with a model seated and playing. The kept saves have stations in them, and no model was asked for anything.
- The slow tests but for that one file, and the full suite.

The scripts are in `reader/leak-28/`.
