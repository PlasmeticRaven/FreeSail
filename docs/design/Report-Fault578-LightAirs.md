# Report: carried fault 578, a far ship in a light air

Branch `claude/pkg-90-light-airs`, cut from the trunk at 59728046 and the trunk of nudge 907 merged in. The ruling is nudge 895; the owner's go is in nudge 904: "clearly we don't want ships to sail at high speed in low wind erroneously, whatever the case of the test days changing". Built beside the sweeps (A7) and apart from them.

## Built and measured; the moved days still to run (2027-01-01, 04:06 UTC)

**A far ship in less than eight knots of wind now sails as the same ship does when she is near.** Before, she made what she makes in eight knots, whatever less it blew, and three to five knots in a flat calm. It moves no pinned day and two pins of the fast tests.

### What was built

- **The far ships' rows are drawn at half a knot, two, four and six knots of wind too,** beside the eight, fifteen and twenty-five there were (`POLAR_WINDS_KN`, `freesail/world/ships.py`). Each is the balance of her sails' thrust and her hull's resistance that drew the old rows. Nothing is drawn by hand.
- **Half a knot is the lowest** because it is the least air the game ever has (`Wind.MIN_SPEED`, a quarter of a metre a second). So in the game's calm she makes a fifth of a knot or so, and the near ship a tenth.
- **The floor of one knot is gone** from what she makes. It stays where a meeting with a ship under way is worked out, as a guess at her pace.

**One thing is not as the ruling has it, and nothing is lost by it.** It asks that the rows come from `tools/gen_ships.py`. That tool writes no such rows and no ship's file holds any: the game works them out from each file's own hull and sails when it loads her. So they are drawn there, and no ship's file changes.

### A far ship beside the same ship sailed near

Knots with the wind on the beam: **the far ship before / the far ship now / the same ship sailed near.** Near, she is under plain sail with all hands, steered on her course and trimmed every two minutes for an hour, and the last ten minutes averaged; all the physics are on her.

| Ship | 0 kn of wind | 2 kn of wind | 4 kn of wind | 6 kn of wind | 8 kn of wind |
|---|---|---|---|---|---|
| brig | 4.5 / **0.3** / 0.1 | 4.5 / **1.1** / 1.1 | 4.5 / **2.3** / 2.2 | 4.5 / **3.4** / 3.2 | 4.5 / **4.5** / 4.3 |
| xebec | 3.7 / **0.2** / 0.1 | 3.7 / **0.9** / 0.9 | 3.7 / **1.8** / 1.9 | 3.7 / **2.8** / 2.9 | 3.7 / **3.7** / 3.9 |
| frigate-36 | 4.6 / **0.3** / 0.1 | 4.6 / **1.2** / 1.1 | 4.6 / **2.3** / 2.2 | 4.6 / **3.5** / 3.4 | 4.6 / **4.6** / 4.5 |
| cutter | 4.3 / **0.3** / 0.1 | 4.3 / **1.1** / 1.1 | 4.3 / **2.2** / 2.2 | 4.3 / **3.3** / 3.2 | 4.3 / **4.3** / 4.3 |
| lugger | 5.2 / **0.3** / 0.1 | 5.2 / **1.4** / 1.4 | 5.2 / **2.7** / 2.8 | 5.2 / **4.0** / 4.1 | 5.2 / **5.2** / 5.3 |
| topsail-schooner | 4.6 / **0.3** / 0.1 | 4.6 / **1.2** / 1.1 | 4.6 / **2.3** / 2.3 | 4.6 / **3.5** / 3.4 | 4.6 / **4.6** / 4.6 |
| merchant-brig | 4.5 / **0.3** / 0.1 | 4.5 / **1.1** / 1.1 | 4.5 / **2.3** / 2.2 | 4.5 / **3.4** / 3.2 | 4.5 / **4.5** / 4.3 |
| seventy-four | 4.5 / **0.3** / 0.0 | 4.5 / **1.1** / 1.1 | 4.5 / **2.3** / 2.2 | 4.5 / **3.4** / 3.3 | 4.5 / **4.5** / 4.4 |
| tartane | 3.0 / **0.2** / 0.1 | 3.0 / **0.8** / 0.8 | 3.0 / **1.5** / 1.5 | 3.0 / **2.3** / 2.3 | 3.0 / **3.0** / 3.1 |
| polacre | 3.3 / **0.2** / 0.1 | 3.3 / **0.8** / 0.8 | 3.3 / **1.7** / 1.7 | 3.3 / **2.5** / 2.5 | 3.3 / **3.3** / 3.4 |
| corvette-20 | 4.6 / **0.3** / 0.1 | 4.6 / **1.1** / 1.1 | 4.6 / **2.3** / 2.2 | 4.6 / **3.5** / 3.3 | 4.6 / **4.6** / 4.4 |
| smack | 3.5 / **0.2** / 0.1 | 3.5 / **0.9** / 0.9 | 3.5 / **1.8** / 1.9 | 3.5 / **2.6** / 2.8 | 3.5 / **3.5** / 3.6 |
| bilander | 3.8 / **0.2** / 0.1 | 3.8 / **0.9** / 0.9 | 3.8 / **1.9** / 1.8 | 3.8 / **2.8** / 2.8 | 3.8 / **3.8** / 3.7 |
| hermaphrodite-brig | 4.8 / **0.3** / 0.1 | 4.8 / **1.2** / 1.2 | 4.8 / **2.4** / 2.3 | 4.8 / **3.7** / 3.5 | 4.8 / **4.8** / 4.7 |
| coastguard-tartane | 3.0 / **0.2** / 0.1 | 3.0 / **0.8** / 0.8 | 3.0 / **1.5** / 1.5 | 3.0 / **2.3** / 2.3 | 3.0 / **3.0** / 3.1 |
| polacre-of-war | 3.4 / **0.2** / 0.1 | 3.4 / **0.8** / 0.9 | 3.4 / **1.7** / 1.7 | 3.4 / **2.6** / 2.6 | 3.4 / **3.4** / 3.4 |
| razee-44 | 4.5 / **0.3** / 0.1 | 4.5 / **1.1** / 1.1 | 4.5 / **2.2** / 2.2 | 4.5 / **3.4** / 3.3 | 4.5 / **4.5** / 4.3 |
| sixty-four | 4.3 / **0.3** / 0.0 | 4.3 / **1.1** / 1.1 | 4.3 / **2.2** / 2.1 | 4.3 / **3.2** / 3.2 | 4.3 / **4.3** / 4.2 |
| three-decker | 4.5 / **0.3** / 0.0 | 4.5 / **1.1** / 1.1 | 4.5 / **2.3** / 2.2 | 4.5 / **3.4** / 3.3 | 4.5 / **4.5** / 4.4 |
| merchant-xebec | 3.7 / **0.2** / 0.1 | 3.7 / **0.9** / 0.9 | 3.7 / **1.8** / 1.9 | 3.7 / **2.8** / 2.9 | 3.7 / **3.7** / 3.8 |
| privateer-schooner | 4.6 / **0.3** / 0.1 | 4.6 / **1.2** / 1.1 | 4.6 / **2.3** / 2.3 | 4.6 / **3.5** / 3.4 | 4.6 / **4.6** / 4.6 |

**On the other points, the mean of the 21 ships** (before / now / near):

| Off the wind | 0 kn | 2 kn | 4 kn | 6 kn | 8 kn |
|---|---|---|---|---|---|
| 60°, close-hauled | 2.62 / 0.16 / 0.12 | 2.62 / 0.66 / 0.69 | 2.62 / 1.31 / 1.26 | 2.62 / 1.97 / 1.81 | 2.62 / 2.62 / 2.33 |
| 90° | 4.14 / 0.26 / 0.08 | 4.14 / 1.04 / 1.02 | 4.14 / 2.09 / 2.07 | 4.14 / 3.12 / 3.09 | 4.14 / 4.14 / 4.10 |
| 135° | 3.57 / 0.23 / 0.18 | 3.57 / 0.90 / 0.92 | 3.57 / 1.79 / 1.80 | 3.57 / 2.69 / 2.70 | 3.57 / 3.57 / 3.59 |
| 180° | 2.92 / 0.18 / 0.17 | 2.92 / 0.73 / 0.73 | 2.92 / 1.46 / 1.46 | 2.92 / 2.19 / 2.17 | 2.92 / 2.92 / 2.90 |

**Where they still differ:** close-hauled, by 0.14 of a knot on the mean in four knots of wind and 0.17 in six. The brig is the worst, 0.67 too fast in six: sailed near she fell off her course to 53 degrees and slowed. The far ship makes no leeway and is never luffed, in any wind, and that is as it was at eight knots and over.

**Between the rows** she is read by a straight line from one to the next, and that is never more than 0.02 of a knot from the same balance drawn at the wind itself (1,575 points: every ship, every ten degrees, at 1, 1.5, 3, 5 and 7 knots).

### Seen on the way, and not this fault

The merchant brig sailed near, in eight knots of wind and steered at 60 degrees off it, ended at 37 degrees off, going astern at 0.3 of a knot. The brig-sloop on the same hull held her course. It is the same on the trunk.

### Truths

Two numbers of the twelve given for A7 and A8: **7-1192**, the brig and the cutter far beside near in two and four knots, to a fifth of a knot; **7-1193**, no ship's file gives a far ship half a knot of way in a calm, and a far brig bound somewhere is within half a mile of where she was after an hour. Both hold.

## The long runs: no pinned day moves (2027-01-01, 15:29 UTC)

**Named (2027-01-01, 20:36 UTC): `cce64f0810d1b9664795ca45d9324901fd64c050`** on `claude/pkg-90-light-airs`, above the trunk's ninth merge (`91a074bc2`). GitHub's fast tests are green on it in three shards of three: 16,379 passed, 1 failed as expected, 370 skipped; the speed test run alone passed. The commits above it touch this report only. **It wants a reader other than me for the two moved pins below.** The long runs in the table were sailed before the eighth and ninth merges; the two truths of this fault were run again after them, and the slow tests were not.

**No pinned day has moved.** The long runs below show it: none of them fails. I also counted, in each test, the times a far ship's speed is asked in less than eight knots of wind, which is the only place the new rows are read. That count does not see the floor of a knot, which is gone in every wind; one of the two moved pins at the end of this section is of that kind, and GitHub found it, not the count.

| Run | Result | Tests that ask it |
|---|---|---|
| The known truths whole, with the slow ones, but the speed tests | 906 passed, 8 failed as expected | 14, two of them this fault's own |
| Every slow test of the files with another ship in them, but two files | 1,632 finished: none failed but one that is expected to | 6 |

**The twenty that ask it all pass as they stood.** Most ask it for a few minutes of a day in seven knots and over, where the old speed and the new are within half a knot. Four are in lighter airs than that: the *Harpy*'s kept save and the weather test on it, in 1.1 knots; the day of the owner's sea that lays no passage again and again, in 3.1; and the cutter's kept save, in 4.6. None of the four holds where a far ship is, or when.

So there is no table of moved days to read, old beside new.

**Two pins move, for a reader other than me to pass.** GitHub found both: the first hash of this fault, `33446da94`, was red by these two tests and by no other.

| Test | What it holds | Old | New |
|---|---|---|---|
| `test_bilander.py::test_her_polar_as_measured_and_tuned_beside_the_brig_sloops_and_the_merchant_brigs` | the angle off the wind the bilander beats at, in every wind her rows are drawn at | 60° in each of three winds (8, 15, 25 knots) | 60° in each of seven (half a knot, 2, 4, 6, 8, 15, 25) |
| `test_brains.py::test_a_cruiser_chases_a_merchant_she_can_fight_and_speaks_her_within_hail` | the last states of the cruiser's captain at tick 2,400, and when | possession at 2,100, on passage at 2,340, turned to the frigate at 2,400, where the test stops | possession at 1,920, on passage at 2,160, turned to the frigate at 2,220, on passage again at 2,280 |

The second is the floor of a knot. The test gives the merchant a tenth of her way so that the cruiser comes up with her; in its 14 knots of wind that is half a knot, and the floor made it one. He has her three minutes sooner, and the story is the same to the end: on the old rows too he was on passage again a minute after he turned to the frigate (2,460), when the test had stopped. It now holds four states with their ticks, where it held three states and one tick.

The first protects what it did, and holds her in four winds more. Her speeds at 8, 15 and 25 knots, which the rest of the test pins, are as they were. What is left for a reader to judge is the new rows themselves, in the tables above.

**Where each ran:** the slow tests on `0f5c5e396` and the truths on `2bbfa9880`, both on Linux here. The hash has the trunk's stages 16 and 17 besides.

**The slow tests of `test_mends_126.py` and `test_laid_afloat.py`** ran on `33446da94`: 73 passed.

**Not run by me:** the speed tests, and the fast tests, which are GitHub's.

**It meets the sweeps' successor in one file,** `tests/test_known_truths.py`, where each adds its truths at the end: both are kept. Whichever reaches the trunk second joins. It joins the boats' bundle at `25c9c09e9` clean.
