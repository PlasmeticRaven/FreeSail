# NOT YET: package 154's join, 798352957, item 1 (`combat/action.py`, the guns' mark). One must, and it is grave.

Python 3.11.18, beside the trunk it was joined with, cd5a44b8a. Read for the one hunk, `_watch_changed_hands`, and for `_watch_struck` beside it, which was given the same rule.

## The must: a mark that the fog hides is fired into after she has struck, and after she has become a friend

Nothing is told now of a mark nobody sees, which is right. But the telling was also what held the fire, and the guns still fire at a mark nobody sees (686, not mended yet). The two together:

| | rounds into her after it, the trunk | here |
|---|---|---|
| **A fight.** Our frigate and a French corvette, a quarter of a mile, a fog of a cable comes down; she strikes 160 s later; the ten minutes after | 0 | **82**, and her hurt go from 31 to **66** |
| **A change of hands.** A British brig in French hands under our fire, in the same fog, retaken by the *Amethyst*; the four minutes after | 0 | **38**, at a British ship |
| The same brig strikes instead; the four minutes after | 1 | **45** |
| Our fire held, the brig retaken, then `fire as they bear` | refused a mark, 0 | obeyed, **33** |

- It ends only when the fog lifts: then the mark is given up, or the fire held, within the minute.
- In plain sight both are as the trunk: the fire held, and no round after.
- Behind a head no gun fires, here as it should be, so nothing of this happens there.
- The trunk knew by magic that she had struck, and told her name too ("Gloire has struck her colours!"). The mend of that is good. It is the fire that must stop with it.

**To close it:** bring 686 in with it, no round at a mark the deck has not got; then there is nothing to hold. Or, until then, hold the fire in both functions as the trunk does, and say nothing of why until she shows.

The corvette is held abeam by hand in the fight, and the brig's change of hands is made by the game's own `prizes.retake`, called from outside. The gunnery is the game's.

## What holds

- **`disengage`**, in sight, in the fog and behind a head, with and without an unseen change of hands: she is let go, nobody is the guns' mark after it, `fire as they bear` is told that no mark is engaged, and no round is fired. After an unseen change, nothing is said of it later, once she is a mark no longer.
- **A mark that changes hands in sight:** told once in the trunk's words, by what she was called, and given up. Unseen, told when she shows, and given up before a round is fired at her in sight.
- **Her words:** a hidden mark is "a merchant brig", where the trunk gave her name, which nobody aboard had heard.

**`disengage from the brig`, the mark hidden:** refused, "She is engaged with the merchant brig: say 'disengage' to leave off with her." **I hold it a should, and no must.** The trunk refuses it too; the answer says what to say; `disengage` and `disengage from her` both do it. But the refusal denies what it says: the brig named is the brig engaged. Where the words fit what the mark is called, it should be taken. (Behind the land, for the first look after she is shut in, it is taken.)

**Run here:** `test_disengage`, `test_far_last_list`, `test_hidden_not_told`: 55 passed. None of them fires at a hidden mark after she has struck or changed hands: the must wants one.

## Not played

A mark shut in by a head that opens again after changing hands (I could not lay her so); night and rain; a captain by the rules in the fog.

Scripts: `reader/scripts/hidden154/` (`r.py fog|clear` the fight, `h.py change|order|dis`).
