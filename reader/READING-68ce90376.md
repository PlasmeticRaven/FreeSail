# One moved figure: package 149's 68ce90376

*Player-reader B, 26 December 2026, 13:42 to 13:49 UTC. Linux, Python 3.13.*

## Verdict: PASS

The figure is what the package's own rule gives. One thing beside it is a fault of the trunk's, not the package's, and is told below: a line repeated 331 times.

## 1. The test

`test_truth_7_923_every_situation_runs_to_its_end_twice_the_same[fight-equal-rules]`

| Tree | Result | Hits taken |
|---|---|---|
| 68ce90376 | passes | 27 |
| f992f964b | fails, on that condition alone | 27, where it asks 20 |
| 9fda0c6cd, the trunk under the package | passes with its own 20 | 20 |
| 6caa97d2c | passes with its own 20 | 20 |
| 68ce90376 merged into 6caa97d2c, here and not pushed | passes | 27 |

The logs of 68ce90376 and f992f964b are the same line for line. The merge has one conflict, in `TuningNotes.md`; no code or test conflicts.

## 2. Where the 27 comes from

The two logs, 9fda0c6cd's (659 lines) and the package's (1,064), are the same for their first 153 lines, to tick 1,440.

**The cause, seen in the ships and not guessed.** Our shot strikes the *Renard* at tick 1,268 in both, and hurts one man in both. On the trunk it is a hand of gun 3, by the fixed list. With the package it is the carpenter's idler below, by lot: a place the package's rule gives for a shot in the hull of a ship with one open deck. Gun 3 keeps its crew, and at 1,440 the *Renard* lands a shot that the trunk's has not. From there it is another fight.

So the first change is not "another man of ours falls": nobody of ours is hurt in either. It is a man of hers, and her guns fire at other ticks. It is the same rule.

**The kinds of line that differ** after that:
- the fire and what it does: shot, hits, lines and spars shot away, rigging set up, the bill, hands taken from the guns;
- the captain's answers and the ship's: engaging, courses, helm, leeway, sails trimmed, the wind across the stern;
- what is seen and told: the glass, sightings, the log, the reckoning at noon;
- **`yard.braced`: 1 line on the trunk, 334 with the package.** This is the finding below.

No round in either log is double-shotted, so the package's other change has no part in the figure.

"Hits taken" counts the minutes' lines, not the balls: 27 lines hold 28 hits, and the trunk's 20 hold 22.

### The repeated line: a carried fault of the trunk's

From tick 5,985 to 6,316 the log says every second:

> Square sail yard came in to 58° from 80° as the lower shrouds went out.

The larboard brace of that yard was shot away at 3,085, and the yard swings to the wind. Each second it swings past what the shrouds allow, is put back, and the log says that the shrouds "went out". They did not. The code is `_tend_catharpins` in `freesail/physics/strain.py`, which the package does not touch. I set the same yard swinging by hand on the trunk's own code, and it said the line 92 times in 300 seconds.

The package brings it out in this one fight and does not make it. A player in any fight where a lower yard's brace is shot away can meet it: hundreds of lines of the log, and each of them untrue. The lines are routine, and I saw nothing that they change in the fight. It does not hold this figure. I would put it on the carried faults as a small mend on standard case 11.

## 3. The pin's other conditions

Unchanged in the diff: the run goes to its limit, she does not strike, the enemy does not strike, two runs give one log. All hold with the package. The commit is three files, and only the one figure and its comment in the test.

## Not done

Windows, the package's other pins, and any reading of its rule beyond what this figure rests on.
