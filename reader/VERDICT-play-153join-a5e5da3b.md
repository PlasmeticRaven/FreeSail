# PASS: package 153's join, a5e5da3b5, the two Mr Popes (516 case 5). No must.

Read by play on Python 3.11.18, beside 0730e82d8 (the bundle before the join) and 587809b65 (a trunk of 2 January, without the bundle).
Read for this one line only; the officer's reader has the rest of the hash. The branch has since gone on to cb353bcc1, which I have not read.

## What was played

**No two of a renamed ship's named people have one surname: true.**
Fourteen kinds and nations, each put on the sea by a world order at six seeds (7, 1, 2, 3, 11, 42): 84 ships.

| | ships | with a pair |
|---|---|---|
| renamed by her nation, at this hash, six seeds | 60 | 0 |
| the same at seeds 7, 1, 2 only | 30 | 0 |
| the same at 0730e82d8, seeds 7, 1, 2 | 30 | 15 |

- The merchant brig of Britain at seed 7 had two Mr Popes, master and carpenter. The master is still Mr Pope and the carpenter is Mr Walker. `say as Mr Walker` is spoken by the carpenter.
- Only names move. Over 42 ships and 5193 people (seeds 7, 3, 11), 44 people have another name than at 0730e82d8. Each ship has the same set of names as before, and nothing else of anybody (post, station, watch, skill) differs, but for the new field `books`, which was empty in all of them.
- The test passes here, and the same test fails at 0730e82d8 for five of its cases. `test_worlds_ships_153`, `test_one_deck_153`: 45 pass. `test_director_moves_a_person_aboard`, `test_hands_lent_and_taken_off`, `test_crew_model`: pass.

**Saves: does anybody's name change under a player?**

| the save was made on | checkpoint | replay | replay to a tick |
|---|---|---|---|
| the trunk, 587809b65: a corvette with Captain Vallejo and Mr Vallejo, and a frigate | nobody | nobody | nobody |
| the trunk: a corvette with the same pair, met, then asleep 8 miles off at the save, woken after it | nobody | nobody | not played |
| this hash: the brig with Mr Pope and Mr Walker | nobody | nobody | nobody |
| **0730e82d8**: the brig with two Mr Popes | nobody | **the carpenter, Mr Pope, is Mr Walker** | **the same** |

The last row is a real change of a name, and I do not hold it a must, for one reason: no trunk ever wrote such a save.
None of fcca51ccc, c3b3930d6, 0730e82d8 and a5e5da3b5 is in the trunk (b25fa17db), and the trunk has no `nations_names_from` at all.
Only a game played on the package's own branch, before this hash, can hold one.
**If anybody has such a game that is to be kept, it is a must for that game: say so and I change the word.**

## Shoulds and edges (they hold nothing)

1. That save of 0730e82d8, opened by its checkpoint, keeps both Mr Popes. Saved again here and later replayed, its carpenter is Mr Walker. The report says that the replay parted from the game, and in which span, but not that a name changed.
2. A ship of her own file's nation still has pairs, as on the trunk and with the same names as there: 14 of 24 such ships at the six seeds (the British seventy-four 5 of 6, the British brig-sloop 4, the Spanish xebec 4, the French lugger 1). At seed 7 the brig-sloop has Captain Pope and Mr Pope the gunner. The line claims renamed ships only, so it is true; but a player meets the same confusion there. To mend it needs a mark of its own in the save, since these ships are in the trunk's saves.

## Not played

The ship the player commands (not renamed, and not touched by this line); a pair in a prize or in people taken off by boat; any real model (none was started).

Scripts: `reader/scripts/popes/` (`popes.py seeds|mk|open`, `popes2.py` who moved, `popes3.py` a trunk save with a pair, `popes4.py` the sleeper).
