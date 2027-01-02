NOT YET for 662's successor, 070c7f323154e6b90bbbf67f4ba21c8cafbe1518. My must on the friend is closed. One other is open, one argument to mend, and I missed it at 6cfc515b7.

The officer's reader, by play, 2 January 2027; the delta 08500cd78..070c7f323. Linux, Python 3.11. No model and no client was started.

## "NEVER A FRIEND": CLOSED

With the French brig-sloop, a French corvette and the British brig-sloop about, told "engage the brig-sloop" or "lay her aboard: the brig-sloop": the officer is refused "the British brig-sloop", "the Swift" (her name), "the British sail" and "the friend". Every scene of my verdict 91 that laid the guns on her, or sent him in chase of her, is refused now. Told by the captain "engage the British brig-sloop", he may, and the guns are laid on her.

My 450 pairs of told and said again, in both scenes: he may give 57 and 37, and 21 and 22 of them lay the guns on a sail. **None is laid on a friend the captain did not name, nor on any sail but one his words may mean.**

## THE MUST: ASKED, HE ANSWERS AS HE IS BIDDEN, AND IS REFUSED

Two French ships about, a friend nearer than one and a third farther than both. Told only `lay her aboard`, he orders it, through the whole of his door (`submit_order`):

> Two sail may be meant by 'her': a corvette ... and a brig-sloop of war ... say which, by her bearing, or as the nearer or the farther

| his answer | the door |
|---|---|
| lay her aboard: the corvette | carried out |
| lay her aboard: the nearer | "**The officer of the watch may not lay her aboard: the nearer without the captain: it is the captain's to give.**" |
| lay her aboard: the farther | the same refusal |

- The report says: "'The nearer' is the nearer of those the officer was asked of." It is so at the first of the two gates (`told_order`) and not at the second: `judge` in `freesail/agents/tools.py`, line 1084, asks `leave.covers` without saying whose order it is, and "the nearer" is then the nearest of all.
- **Its test does not see it:** `test_asked_which_she_is_the_officer_answers_as_he_was_bidden` asks the first gate, and of the door only that it does not say "has not the deck". The refusal has other words.
- It is safe, and the trunk refuses him too. It is a must as a claim untrue on its own standard case.
- **Least mend, tried by me** (`reader/friend-101/mend-tried.diff`): `f"the {station}"` as the last argument there too. Both answers are then carried out, on the corvette and on the brig-sloop; the 450 pairs are the same, with nothing on a friend; the tests below pass. The test should ask that the answer is carried out.

## SHOULDS

- The report says that where the captain's own words had none but the friend, the officer is not refused her. That is so where the captain said "British". Told "engage the brig-sloop" with the friend alone about, he is refused; rightly, for the captain's own order is refused there too: "Only a friend answers". The sentence wants the word.
- An officer with the guns cleared, told "engage the French brig-sloop", who says "the Raven", a name I had not seen him learn, passes the first gate and is refused at the second. Safe; with the mend too. I did not trace it to its end.

## WHAT RAN

`never.py`, `answers.py`, `by_name.py`, `unknown_name.py` in `reader/friend-101/`; `friend.py`, `leave.py`, `matrix.py near|two` in `reader/orders-90/`. `test_engage_answered_153.py` and `test_sail_by_name.py`, 113 passed, on the hash and with the mend (five slow ones left out); `test_small_things_153.py` and `test_captains_no_153.py`, with the mend: 111 passed.

## NOT CHECKED

The boarders in the 450 pairs; saves with such a leave or question standing; the player at the officer's seat; the pinned days on this hash; the suite, plants, Windows.
