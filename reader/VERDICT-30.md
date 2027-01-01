PASS for the sail in the lookout's own words, by 2207fc8e8. No must and no should. One edge of its own.

The thirtieth reading, 1 January 2027: `claude/ships-glass` at 2207fc8e8, beside the trunk be78f8265 and beside 2607bf203, the hash it succeeds. OBSERVED means I ran it and saw it; INFERRED, that I read it in the code. On Linux, Python 3.11.18.

Carried over from 2607bf203: the three longer games, the nine kept games, and the convoys by the minute. All the rest was tried again on 2207fc8e8.

## 1. Saves and checkpoints. OBSERVED.

Six games (a frigate close by with a speck beyond her, a convoy of six, a squadron, an encounter, the naval cruise, a merchant schooner out of Plymouth) were played and saved on the trunk, and again on 2607bf203. Each of the twelve saves was opened on 2207fc8e8.

- **By the checkpoint, all twelve are the same to the byte** as their own tree reads them. They are the same after ten minutes more, and the same as the game that was never saved.
- **By the acts, nine are the same and three part:**

| save | parts where |
|---|---|
| the trunk's convoy of six | 5 of 70 orders naming a sail fall on another ship, the first at tick 1200 |
| the trunk's merchant schooner | 2 of 35, the first at tick 4800 |
| 2607bf203's frigate and speck | the glass and the bearing fell on the far speck, and now fall on the frigate close by: the mend itself |

- **The game says each parting, and between which ticks.** It does not say why: "another game's from the same beginning". Before it comes the line that another build wrote the save and that it is replayed under this one's rules.

My games name sails far oftener than a player would, so 3 in 12 is a high figure.

## 2. The same games on both trees. OBSERVED.

- The 49 shipped scenarios, two hours each: every ship's log and the kept state are the same on both trees. Seven had two sails or more in sight and the others one or none. The game itself never asked for a sail by words.
- On 2607bf203, and not run again: the naval cruise ten hours, the squadron and the schooner six; and nine fresh and kept games saved, read back and replayed. All the same as the trunk.

## 3. Does the order find his ship? OBSERVED.

Orders by the lookout's words, and how many fell on the ship he meant:

| words | trunk | 2207fc8e8 | of | lost |
|---|---|---|---|---|
| all that he says, fresh | 385 | 456 | 492 | 0 |
| kind and bearing | 308 | 341 | 344 | 0 |
| kind and quarter | 208 | 225 | 229 | 0 |
| "a sail" and the bearing | 236 | 282 | 285 | 0 |
| "a sail" or "a ship" and the quarter | 119 | 136 | 137 | 0 |
| all that he says, five minutes old | 303 | 331 | 468 | 7 |

"The sail abeam" with the frigate close by and the speck beyond is the frigate, as on the trunk.

## 4. The tests. OBSERVED.

- **Merged with the night signals (98e3c772a): no conflict.** In the merged line 413 tests pass: the sail by name, the sail keys, the lookout, the signals, the signal guns and the replay.
- **`tests/test_trials_144.py` with `--slow`:** the 28 situations sailed twice to their ends all pass with their pins. The whole file ran to my time limit with 95 of 98 passed and none failed.
- **`tests/test_pinned_days.py` is not in this tree.** The pinned days in the slow truths I did not run; the 49 scenarios above stand for them.
- **The new cases hold the change:** on the trunk's code six of them fail, two of the sail by name and four of the boat.
- **The changed cases, old form on the new code:** thirteen fail, and every one because its beginning is gone. Two brigs or cutters that the old rule confused are now told apart by his words, so there is nothing to refuse. What they protected still stands: with two that are alike in every word, the order is refused and nobody is steered for.

## EDGES

- "Distant six miles" is not read back as six miles but as two leagues. Of two sails on one point, one judged six miles off and one two leagues, those words go to the second. The other 24 distances read back as themselves. OBSERVED.
- A sail crossing from one point to the next, named in words a few seconds old, can go to the other: 3 of 735 in the convoys by the minute, for 58 gained. OBSERVED on 2607bf203.

## NOT TRIED

Windows; the slow truths; a model at a station; any game of the owner's.

The scripts are in `reader/glass-30/`.
