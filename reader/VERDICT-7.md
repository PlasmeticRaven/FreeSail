**FAIL**, on one MUST, small and narrow: the widening the builder added does not hold in the real trunk game, only in the test's. The mend touches code: three lines in `freesail/core/acts.py`. M7 itself is mended.

Read: `git show a20cf098`, on the stage 791290fb. The trunk's saves were made by 406fcde9, the stage's second parent. Python 3.11.18, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "Loaded by its acts" is what happens to a save after an update when its checkpoint is not used.

**For the lead's decision.** The MUST is M6 over again for one kind of game, and does there what M6 did, so I call it by the same name. It needs a trunk game, loaded from its checkpoint, then the station stood down, saved, and loaded by its acts. It is no worse than 133150a7. If you would rather carry it, nothing else here stops the tip.

## MUST

### M8. The key kept at the load is thrown away where the new officer has no journal yet. OBSERVED
`freesail/core/acts.py`, `give`, for a `"state"`: `if key in persons:`.

1. My trunk game: Mr Pearce's model has the watch and is stood down; the watch is given to Mr Pascoe and seated again; Mr Pearce is master, with a model. Saved, both held.
2. Loaded here from its checkpoint, and played on. All is right (answer 1).
3. The watch is stood down. The game is saved, and loaded by its acts. A save that began on the trunk goes by its acts in this build too, not only after an update.

The empty watch has gone back to **Mr Pearce's** journal. When Mr Pascoe's released model then leaves the game for good, its leaving and its reason are written there. The load also says that the officer's notes differ. By the checkpoint it is right.

**Cause.** The key is recorded at the first act after the load, before Mr Pascoe's model has written anything. The replay looks for Mr Pascoe's journal, finds none begun, and passes on; the key does not change again, so it never looks twice. In the builder's scene the captain had left a word for Mr Pascoe before the save, which had begun the journal. Without such a word it fails, whether the model's first act is a note, an order or nothing at all; I ran all three.

**Mend, tried.** Begin the journal there, as a note does:

    from freesail.core.note_books import _by_key
    h.journal = world.agent_journals[station] = _by_key(world, (key,), station)

in place of the `persons = ...` line and the `if key in persons:` with its line. With it, all three games are right by every road. Tests with it in, slow ones included (`test_replies_placed`, `test_replay`, `test_between_hulls`, `test_visitor_name`, `test_boarding_checkpoint`): 124 passed. The new truth would hold it if its scene left out the captain's word.

## SHOULD

### S1. "It can touch only a game an older build handed on" is not so: a rank can pass a held station. OBSERVED
`freesail/core/replay.py`, `read_checkpoint`; the cause is in `freesail/world/orders.py`, near 2680.

`person: ... comes aboard as second officer` is refused while a model holds that station. But the ship's file binds some stations by **rank**, and giving a rank is not refused. With a model at the second officer's station (Mr Pascoe's) and Mr Pearce free, I ordered `person: "Mr Pearce" comes aboard as second lieutenant`. It was done. The station is then Mr Pearce's, with Mr Pascoe's model still at it, writing in Mr Pascoe's journal.

- Play, and a load by transcripts: it goes on in Mr Pascoe's.
- Loaded from its checkpoint: it now moves to **Mr Pearce's**, and nothing is said. This is new; at 940e8848 it stayed.
- Loaded by its acts: it moves too, as it has since 914d03eb.

It is a should and not a must because by the ship's own binding the station *is* Mr Pearce's by then, so no journal is plainly right. It also needs an odd order: a rank taken by someone who stands earlier in the ship's list. Where Mr Pearce was held by a model too, the order was refused. The least mend is to refuse a rank that would pass a held station, as the station's own name is refused. I have not tried it.

## MAY

- The two of last time that the builder left and said: still as they were. I ran the first (an empty handed-on station saved by 914d03eb or 9fcdec1e, loaded by its acts).

## What you asked

**1. M7 on the real thing: mended.** OBSERVED. My trunk game, loaded from its checkpoint and played on: Mr Pascoe's model writes in its own journal. `read_journal` shows nothing of Mr Pearce's, neither the old notes nor what is written as master since. What was written before the save stands where it stood, entry for entry. Saved again while held: right by all roads. Stood down, then saved: right by the checkpoint, and M8 by the acts.

**2. The widening, in a game that needs nothing.**

- **A station never handed on:** no key is kept, and the journal is the same. OBSERVED on the master's station in the game above.
- **A visiting officer, a player's seat, the director:** my scenes give what they gave before, from the checkpoint and by the other roads. OBSERVED. The code keeps a key only where the journal changes. A player's seat is no harness, and the load does not touch it; the director's journal is nobody's (INFERRED).
- **Can a held station be given to another?** Not by name: the order is refused. OBSERVED. By rank it can: S1. Taking command of a ship whose captain's station is held is refused, and a holder killed or unbound is stood down first (INFERRED, from every place in the code that binds a station). `stations.bind` itself allows it and says so, but no order I found calls it on a held station without a check.

**3. The one method used by both roads: the seating again is unchanged.** OBSERVED. I ran again all the scenes of the last reading that touch it: the note given once and to a third person, the same person again, the first officer back, a model's leaving, a take-over after a load, the deck, an officer's own note, the player between, the visitor, the second ship, the director, and the saves of the trunk, of 914d03eb and of 9fcdec1e. Every answer is as it was, but for M7, now right.

**4. The eight random games: 24 of 24 equal to play.** OBSERVED.

**5. The two new tests, each against its line taken out.** OBSERVED.

| taken out | caught |
|---|---|
| the call in `read_checkpoint` | yes, by the new truth |
| the key kept | yes, by the new truth and by the empty station's |
| p5, the old note dropped at the officer's own | yes, now, by the second new truth |

**Tests on 791290fb, slow ones included:** `test_replies_placed` and the seven others: 356 passed, 1 expected failure.

## Not checked
- The owner's own saved games: not given and not asked for.
- The whole suite, lint, types, Windows, the page, a real door or a real model.
- A prize's captain's station held by a model when she is taken: read, not run.
- M8 and S1 aboard a second ship.
