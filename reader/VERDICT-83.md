PASS for package 153's 3799ed539715a0b973b5cd28b56ad6f6a1be1a56 in the two parts that are mine, the saves' road and the word to a held station: no must.

The officer's reader, 1 January 2027, as the diff from d33026f59 ("before" below). By play; Linux, Python 3.11. Every save is of my own making. The models are scripted stand-ins; no client and no model was started. The rest of the bundle is the play reader's.

## (A) THE SAVES' ROAD: 527 and its mark

**The game:** a British corvette, a French brig and a Spanish schooner met; their people spoken through by name; our officer's and the corvette captain's stations held; an intent changed; another ship met late. Saved at four times, before and here, and each opened here by its checkpoint, its transcript, its acts, and as another build's save by the loader's own choice. I compared every person in the game (name, post, home, where), every ship's whole muster, and every log.

- **Is anyone another person? No, in none of the 32 openings.** An older save has its "Captain Vallejo" still, where a game of this build has "Captain Pope".
- **Is the replay by the acts the play's?** This build's saves, yes, by every road. An older save's people and orders, yes; its log parts where this bundle words an answer otherwise or takes an order that was refused (531's "beyond hail", 522, 536, 543, and 518's answer to the director), and the loader says so each time, with the second. By its checkpoint nothing of this is met.
- **The mark.** Nought in this build's games. In an older save it is the second after the one it ends at, the same by each road, and it is written in the next save. A ship met after the opening has her nation's people, and that second save has both, by both roads.
- **Read wrongly in silence? I found no such road.** An older copy that opened this build's checkpoint and saved: by its checkpoint here everyone is who they were; by replay the two ships met in this build have other people, and the loader says it parted. As the builder says.

## (B) THE WORD TO A HELD STATION: 518

- **Once, and to the right holder.** Through the API door and through the chat door's bridge: one turn a second after the order, reason "your orders, changed", the sentence in it once. Two changes in one second come in one turn. Her officer's station, held by another model, is told nothing.
- **Not to a released or a paused one,** and then the director's answer does not say that it was put to anyone.
- **Saves.** Made between the word and the turn: the word waits, once, by all three roads, and both logs are the play's. Made after: nothing waits.

## SHOULDS

- **The player is never told.** The report and the code say "a model or the player". No seat is given the player at a captain's station; aboard her by `--ship`, or with her command taken, the order is done, nothing is said to them, and the line is in the game's record alone. As before this bundle.
- An older save in which a seated captain's intent was changed, opened by its acts: the word is left waiting, and the model is given it at the opening, forty minutes after the change in my game, and every older change with it. The loader says that the replay parted. Saved again from there, that game's transcript parts from it once more.
- The same intent ordered again is told again as a change.
- One that was paused, or let go and then seated again, is not told that the orders changed meanwhile.
- A ship taken as a prize before we come up with her is manned as her captor's nation's: a French brig that a British corvette took within the minute had Mr Byrne and Mr Spencer, where she should have French prisoners. Before, she had the American names of her type's file.
- A game opened from an older copy's save has the later mark for good, and every replay of it parts at the first ship met before. `wakes_below_from` has the same bound.

## WHAT RAN

`save.py`, `opened.py`, `older_copy.py`, `old_intent.py`, `word.py`, `word2.py`, `whose.py`, `nancy2.py`, in `reader/names-83/`. Tests on the hash: `test_worlds_ships_153.py`, `test_small_things_153.py`, `test_what_an_address_means_153.py`, `test_ships_own_orders_153.py`: 75 passed.

## NOT CHECKED

The sentence told to the model (the owner's); a pause that the game itself makes (I paused the station by hand); a prize's people after a replay; a save older than the line before this; the slow tests, the suite, plants, Windows; everything the play reader has.
