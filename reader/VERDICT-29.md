NOT YET for package 151's group 1, by 5793781f. One must, small: a captain out of his ship is told that there is no letter he knows of, while his letters lie in his own cabin. One should. The four mends hold, and so do the saves, the checkpoints and the replays.

The twenty-ninth reading, 31 December 2026, beside the trunk's code at e3173aca. OBSERVED means I ran it and saw it; READ means I read it. Linux, Python 3.11.

## MUST

**Out of his ship, a captain with two letters or more left aboard her is told "there is no letter that you know of". OBSERVED, on both trees.** Two letters of ours, one on the cabin table and one in the hold. The captain goes to the Nancy by boat and says `read the letter`.
- The trunk: "'the letter' names two letters: the first, a sealed letter for Rochefort, on the table in the cabin; the second ...".
- The hash: "Nothing of that name is known: there is no letter that you know of. You keep nothing, and nothing lies here."

It is the same from his own ship's boat, in a game of ONE crewed ship, for `read`, `take` and `put`. So a game of one ship is not the same on both trees there.
- *The cause:* `_pick` now names only the things "of this ship", and `things.of_this_ship` asks it of the deck he stands on. In a boat that is the boat; on a visit, the other ship.
- *What it costs:* nothing is lost, and he could not have read them from there. But the words are false, and worse than the trunk's, on the road of a visit. By fault 507's own account a director told of missing letters made them again by hand. If the lead weighs false words in a refusal as an edge, this is the lead's to pass.
- *Least mend (tried):* give `of_this_ship` the person as well, and count his home ship's things with the deck's. With it both games say what the trunk says, and the new tests and the letters' tests pass. `mend31.py` has it.

## SHOULD

**A man who changes his ship loses his letter from the lists. OBSERVED.** This is a fifth parting, beside the four that were named. Mr Ward, given a letter for the prize master, takes a prize. Aboard her the trunk lists him with "a letter ... in his keeping"; the hash lists nothing. When the player takes command of another ship with his orders in his keeping, the trunk lists them as her late master's, and the hash as nobody's.
- On neither tree can he read, open or give it there: `Registry.rehome` changes his home, and his id where it must, and never the thing's. So the fault is older, and the hash takes away the one line that still told of it.
- *Least mend (tried):* in `rehome`, the things he keeps take his new id and his new home. The player then reads, opens and gives his orders in his new ship. 148 tests of people, letters, prizes and ships taken up pass with it.

## The saves, the checkpoints and the replay

**(1) One crewed ship. OBSERVED.**
- Spithead, Mahon, the Strait and four kept saves, with orders, a save, both ways back and ten minutes on: the same on both trees, the kept state to the byte. So are the convoy of six and a boat away between two ships, where two are crewed and none of the four questions is asked.
- One ship with four letters, a packet and a passenger, 24 orders on them and four of the director's: the same but for two things, both out of her in her boat. One is the must. The other is right: the director may speak as the coxswain, whom the trunk took for the player.

**Two crewed ships. OBSERVED.** Each parting below is one of the four named, and I found no other but the should.

| what is done | the trunk | the hash |
|---|---|---|
| the Lynx's voyage ends, or she founders, a letter in each captain's keeping | ours goes too | hers goes, ours stays and is read |
| the Nancy ends, or founders, her mate aboard us | he vanishes | "Mr Cannon, mate of the Nancy, a visitor aboard" |
| `read` and `give the letter` aboard either ship | refused, naming both captains' letters | her own |
| her boat sent for "the surgeon", hers being aboard us | brings off ours | brings hers home |
| `say as` her captain, whom nobody holds | refused | done |

In every one of these: the game loaded from its save goes on as the one never saved; the checkpoint, `game()` and the replay by the acts give the same logs, people and things, and are the same twenty minutes on. A prize taken by the test's hand could not be replayed by its acts on either tree.

**The player's own voice is still refused the director:** on his deck, in his boat, aboard the brig, and in command of another ship.

**(2) Saves of the trunk with a loss in them. OBSERVED.** Both letters gone with the Lynx, or the mate gone with the Nancy: opened on the hash by the checkpoint they stay gone, and nothing is said to be there. A save in which both letters were refused, replayed by its acts on the hash, has them given, and the loader says that the replay parted and between which ticks.

**(3) A letter with no keeper's ship on it. OBSERVED.** Opened on the hash it is the captain's, and can be read, given and listed. When the Lynx's voyage ends it stays; on the trunk it goes.

**(4) `tests/test_replay.py`** and nine files of tests more (older checkpoints, people, letters, boats, hulls, ships taken up, and the nine new ones): 229 pass.

## EDGES

- Aboard the Lynx `read the first letter`, where nothing was refused before it, still names OUR letter and whose keeping it is in: `_by_ordinal` is given every ship's. The trunk does so too.

## NOT TRIED

- The owner's two long games; Windows; a model at any station; the slow tests and the full suite.
- A captain taken prisoner, a crew's boat lost at sea with one of hers in it as she goes down, and a pilot who leaves with a letter: READ only.

The scripts are in `reader/known-by-ship-29/`.
