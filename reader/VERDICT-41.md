# Verdict 41: the four moved pins of package 154's join, at 027e2b891: PASS

No must. Read on the delta alone: 027e2b891 beside the days I kept from 6141f4be1, whose digests are the join's old pins. OBSERVED means I ran it and saw it; READ means read from the code. I did not read the join's code.

**Is each a move of those sentences alone? Yes, all four. OBSERVED:** I sailed each day whole and laid the two logs line by line. Every line has the same tick, kind and speaker in the same order.

| day | old, new | lines | lines that differ |
|---|---|---|---|
| the merchant passage | `f8070a43cdaad05a`, `2657ed1c316e7c06` | 3,146, the same | 2, at 18060 and 103740 |
| the fake captain's | `24256865ab2abd9a`, `c1b2f9ec4f967a4f` | 3,158, the same | 2, the same two |
| the schooner on an intent | `a6ef22c0aea79c85`, `fb03b7c19be06a8b` | 2,107, the same | 2, at 19500 and 22200 |
| the cruise | `4e32ea2a6dd12133`, `aede08d46609ed01` | 2,193, the same | 1, at 14220 |

Five sentences in all, as the builder says. Each is of one shape: "The cutter abeam to starboard shows her topsails over the land." is now "The Falmouth pilot's cutter abeam to starboard shows her topsails over the land, from the masthead." The name is true each time: the same log has her made out as that pilot's cutter before it (the merchant's at 15720 and 96060, the schooner's at 17280, the cruise's at 9960).

**Does each pin still protect what it did? Yes, READ:** in `tests/test_known_truths.py` the four digests are all that change since step 2, with a note beside each that says truly what moved. No count, tick or assertion is touched. Windows' count of 2,129 stands by reading, since no line is added; I cannot try it.

## A should, holding nothing

- The line that follows still forgets her name: "The Brest pilot's cutter … shows her topsails over the land" (103740), then "**The sail** on the starboard bow is shut in behind the land" (104340); the same in the schooner's day (20460, 22980) and the cruise's (14820). OBSERVED; the words are older than this join.

Not tried: the other eight pinned days, Windows, the tests themselves. The scripts are in `reader/land-between-join-41/`; cmp43 wants the older logs made by `reader/land-between-37/day39.py`.
