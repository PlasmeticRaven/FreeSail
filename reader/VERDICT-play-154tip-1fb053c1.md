# PASS: package 154's one tip, 1fb053c18, my part of it (the guns' mark, 686, `disengage`). No must of its own.

Python 3.11.18, beside 798352957 and its trunk cd5a44b8a. The hail (681) and the three orders are the view's reader's.

**One thing stands beside this PASS, and it is the trunk's:** a ship put by an order at a place on a line of the land's cells (50 0 N 5 5.4 W) stops the clock for good, `sight._hidden`. This tip has it as the trunk has: `EARLY-sight-crash-230e2167.md`. It is not this delta's, and it wants mending by the same builder.

## 1. My grave must: closed

| in a fog of a cable | trunk | 798352957 | here |
|---|---|---|---|
| a British brig retaken, four minutes after | 0 | 38 | **0** |
| the same brig strikes, four minutes after | 1 | 45 | **0** |
| fire held, she is retaken, `fire as they bear` | 0 | 33 | **0** |
| as the fog lifts, the next two and a half minutes | 0 | | **0**, told first |

`r.py`, the fight with the corvette: in the clear she strikes at 240 s and no round follows, as before. In the fog she is not fired into, and does not strike. Another trial, a corvette that has struck behind a head and opens again: "A corvette has struck her colours!" and no round.

## 2. `disengage from the brig`, she hidden by the fog: taken

And from the merchant brig. By its test, from the lugger is still refused.

## 3. 686 by play

Our frigate and a French corvette, both firing, rounds a minute:

| | in sight | hidden | in sight again |
|---|---|---|---|
| a fog bank, three cables off (by hand) | 13 and 10 | 7 minutes: 0 and 0 | 14 and 10, and on |
| the same, a captain by the rules in ours | 6 to 10, and 8 to 10 | 8 minutes: 0 and 0 | 15 and 10, and on |
| behind the land by the Lizard, half a mile (49 58.8 N 5 15 W) | 5 to 11, and 1 to 10 | 4 minutes: 0 and 0 | 38 of ours in 200 s |

- Told once in each ship: "The guns hold their fire: the mark is out of sight." The captain by the rules goes on engaging, and is not heard to order anything over and over.
- **Dusk, which its builder had not played:** six tenths of a mile, from 20:02 by day through the twilight, and another from 20:37 into the night at 20:51, she with no light: seen all the while, and our guns go on, 3 to 12 a minute. Nightfall hides nobody within the mile. At a mile and five hundredths she goes out of sight as the twilight begins, and there no gun had reached her.
- **A light by night** tells for the guns only past the mile, where I had no round fall: not tried by play further than that.
- **A save** as a French brig runs out of a mile's sight in rain under our guns: checkpoint and replay go on to the same log.
- Five minutes of the fight cost 1.7 s, and 1.5 at 798352957.

**Run here:** `test_guns_by_sight`, `test_hidden_not_told`, `test_disengage`: 56 passed.

## Shoulds (they hold nothing)

1. A gun ordered by itself still goes off at nobody: in the fog, `fire No. 3 gun` and `fire across her bows` are taken, and the minute says "Two shot at a corvette: one across her bows and one into the sea." Neither goes into her, but nobody could see her bows. Refuse them in the words of `the range` ("the mark is out of the lookout's sight").
2. `fire` and `fire a broadside` in the fog answer "16 guns ready to go together as they bear", and do not say that she is hidden and that none will go.

The fights are held abeam by hand; the gunnery, the fog's sight and the land's are the game's.

Scripts: `reader/scripts/hidden154/` (`n.py bank|rules|dusk|head|save`, `h.py`, `r.py` with `leaving/f.py`).
