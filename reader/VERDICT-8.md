**PASS WITH FINDINGS**, for a4345a44: no must, no should, three mays. The empty station keeps its own officer's journal in the real trunk game, and a rank no longer passes a held station. Neither mend did anything else that I could find.

Read: `git diff a20cf098 a4345a44`, on the stage d38db6ae. The trunk's saves were made by 81497dad, the stage's second parent. Python 3.11.18, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "Loaded by its acts" is what happens to a save when its checkpoint is not used and another build wrote it.

`claude/pkg-138` has since gone on to 30861133: two commits, reports only. I did not read them.

## MUST, SHOULD

None.

## MAY

- **The refusal does not say which ship.** `freesail/world/orders.py`, `reach`. With a model at the watch of the X, `person: "Mr Bradley" comes aboard the X as mate` is refused: "the officer of the watch's station is held by a model, and goes with that rank ...; the stations held now: the captain (Captain Bowen, the player at the prompt)". The list that follows is of the player's ship, so the held station it speaks of is not in it. Naming the ship where she is not the player's would do. OBSERVED.
- **A trunk game that already did it.** A rank was given on the trunk under a model at the second officer's station, and the game saved. Loaded from its checkpoint, the model goes on in Mr Pearce's journal, and nothing is said. By the ship's file the station is Mr Pearce's by then, so I do not call it wrong. No new game can come to it by such an order. OBSERVED.
- **The two mays of the sixth reading** stand as they were, by your leave.

## What you asked

**1. M8: mended.** OBSERVED, on my own trunk game, held at the save, with no word left for Mr Pascoe. Loaded from its checkpoint and played on, the model's first act being a note, an order, or nothing at all. Each was then saved twice over: stood down, and still held.

- By the checkpoint, by this build's replay and by its acts, the watch is in Mr Pascoe's journal, all eighteen loads.
- Where it was stood down, the released model's leaving is written there too. Every person's journal is as it was, and the load says nothing of any differing.

*Does beginning a journal there do anything else?*

- **A visiting officer, a player's seat, the director, the second ship:** as in the last reading, by every road. OBSERVED.
- **A station never handed on:** has no key, so the new line is not reached. OBSERVED that it has none.
- **A nobody's journal later taken by a named man:** not reached either. The key is kept only by a station that wrote in one person's journal and took up another's. INFERRED.

*Is a journal ever begun for someone who never writes in it?* Yes: in a trunk game loaded and then silent, Mr Pascoe's journal stands empty. The load from the checkpoint begins it so too, so a replay does no more than play did. *Does it show?* To the player, `show the officer's journal` says "The officer of the watch's journal is empty." `read_journal` tells the model the same, and a brief says nothing of a journal, as at a first seating. All true. OBSERVED.

**2. The truth without the captain's word** fails with the old lines back. The one with the word does not. OBSERVED.

**3. S1: mended.** OBSERVED. My scene is refused, in the words you gave; and so with the player at that seat, "held by the player at his seat". The rank does not change and the station stays Mr Pascoe's. With the asking taken out, both cases of the new test fail.

*Does it refuse anything rightly done?* I found nothing.

| the order | with | answer |
|---|---|---|
| Mr Pascoe made first lieutenant; Mr Harvey second lieutenant; Mr Kemp master's mate | the watch held | done |
| Mr Russell made second, then first lieutenant; Mr Kemp lieutenant; Mr Pearce third lieutenant | the second officer held | done |
| Mr Pearce made commander | the second officer held | done; the captain is unchanged |
| a new second lieutenant made aboard | the second officer held | done |
| the X's Mr Cannon made second lieutenant aboard the X | the second officer of the *other* ship held | done |
| the X's Mr Nash and Mr Woods, and our Mr Pearce, made mate aboard the X | her watch (the mate's) held | done |
| Mr Pearce goes aboard the X as second lieutenant | our second officer held | **refused, and rightly:** Mr Pearce is still of our company and first in our list, so the station would pass |
| the order of S1 | nobody held | done |

*Shipped orders.* I searched the data, the tests and the playtests' records for `person:` orders that give anything. Those that come aboard "as" something name a station: master, passenger, officer of the watch. None gives a rank, so none meets the new refusal. I found no such order in any scenario. OBSERVED, by search.

*An old save that holds such an order.* I made one with the trunk's code. It loads by every road, to its last tick, and plays on.

- By its checkpoint: the second may.
- By its acts: the order is refused, the station stays Mr Pascoe's, and every person's journal is as it was. The player is told that the replay "parted from the game as it was played between ... tick 0, and ... tick 600. From there the Amazon's log is another game's from the same beginning". That is true. It does not say which order was refused.

*Are the words true and in-world?* True in each case I ran, but for the ship's name (the first may). They are the words the station's own refusal has always used, said to whoever gives a world order. "A model" and "the player" are not of the ship's world, but that was so before.

**4. What the builder does not say:** that a rank on one ship is weighed against the held stations of every ship, which is right, as the X's case shows; and that asking gives the person the new rank for a moment and takes it back. The taking back is sure even if the asking fails, and nothing reads it between. INFERRED.

**5. Pins and names.** I saw no pin move in what I ran. No model's name and no machine's path is in the diff (OBSERVED, by search).

**Also run:** four of my random games, those in which stations change hands most, a load after every step, three ways: 12 of 12 equal to play.

**Tests on d38db6ae, slow ones included:** `test_replies_placed`, `test_world_orders`, `test_director`, `test_agents`, `test_officer`, `test_people`, `test_replay`, `test_between_hulls`, `test_visitor_name`, `test_checkpoint_rulings`: 447 passed, 1 expected failure.

## Not checked
- The owner's own saved games: not given and not asked for.
- The whole suite, the known truths, lint, types, Windows, the page, a real door or a real model.
- A pinned day replayed for this: I searched its orders and did not run it.
- A ship with no file of her people, for the rank rule.
