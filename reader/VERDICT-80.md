# VERDICT-80: package 154's bundle, its join with the trunk, 798352957107178152341d07ea32cba756b99e56

**NOT YET, by one must: the one rule is not kept by three orders that name her.** The must I had named in VERDICT-78, the readings and her striking, is CLOSED, and its edge too.

Python 3.11.18, Linux. Each try was made here and on 63d103f94 or the trunk beneath the join, cd5a44b8a, as said.

## The must: a ship known by her light alone, named in an order

TRIED. A merchant brig hailed at two cables by night, her name learnt; then two and then 2.6 miles off, and "a light abeam to larboard, bearing N" is all the lookout has.

| The order | Answer |
|---|---|
| `hail the Renard` | "She is beyond hail, 20.0 cables off" and "26.0 cables off": the truth, to the tenth of a cable |
| `send the boat to the Renard` | "The Renard is two miles off, beyond a boat's pull (1 mile)"; "two miles and a half off" |
| `take possession of the Renard` | not struck: "has not struck; her colours are flying"; struck: "lies 2.0 miles off ... close her first" |

So by a lantern the captain learns how far off she is, and whether she has struck. The rule as named is "no range at all ... of a ship only heard or seen by her light alone" and "a ship is known to have struck only when she herself is seen", the boat's line among its places. By her kind (`the brig`) all three are refused well, and in the fog, at nine cables with a drum heard, all three are refused by name too.

**It is no worse than the trunk,** which answers the same. I hold it a must for the rule's own words, on an ordinary evening.

Where: `unseen_by`, `freesail/world/lookout.py:3384`, asks `has_of` with her light in it. The mend, as words: ask `sees_her` there, as the rest now do. I tried that in a probe's own process, the tree untouched: at two miles all three are refused ("Nothing in sight answers to 'renard'"), and at two and at three and a half cables by night she is hailed and answers.

## My must of VERDICT-78: CLOSED

TRIED, my own two scenes, before and after.

| Engaged and out of sight | `the enemy`, `the range` on 63d103f94 | here |
|---|---|---|
| fog, a drum at 3, 4.5 and 9 cables | 4.1, 5.8 and 10.2 cables, abeam to larboard | "a frigate."; "the mark is out of the lookout's sight." |
| night, a lantern at 2 miles | 24.5 cables abeam to larboard | "a merchant brig."; the same |
| she strikes there | "struck", and the log at once | nothing, in the reading or the log |

As she shows she is told as struck. The edge is mended: "A frigate has struck her colours!" where it was "The sail".

## Does the page's data give her away?

**Not her striking, and nothing of the guns' mark.** TRIED: the same scene with her near and far, struck and not, engaged and not; every value of the page's snapshot, of the readings and of the log's own data compared, some 3,600 to 4,050 a time. Struck or not: no value differs, where on the trunk she is told. No ship is served to be drawn.

**Two things are left, as on the trunk, and I list them as shoulds.** They are of the lookout's own item, "a light" or "a drum":

- it carries an estimate that the words leave out (`estimate_m` 4542 and 5977, "two miles", "three miles"; for the drum 416 and 730); for a light it is in `land.nearest` too. I found nothing in the page or a model's tools that shows it.
- its id is `light:renard` and `sound:renard`, which says whose it is to anyone who reads the data.

## The join

READ: one conflict, `_watch_changed_hands`. The trunk's `give_up_the_mark` is kept, and what the mark was called is taken before it is given up. Right. TRIED: a fight of 25 minutes. By day and by night the whole log is the same, line for line, on 63d103f94, here and on the trunk (223 and 228 lines). In the fog it parts from 63d103f94 in the log by the one line of her striking, and in the readings by the range no longer told.

READ and passed by name: `test_crews.py`, a station on the Belle by a name nobody here has learnt is now refused.

## Tests

TRIED, the slow ones in: `test_hidden_not_told`, `test_each_her_own_sky`, `test_sight`, `test_prizes`,
`test_sail_by_name`, `test_sail_keys_ours`, `test_lookout`, `test_signal_guns`, `test_far_action`,
`test_hails`, `test_fight`, `test_observer`, `test_company_moved`: **599 passed, none failed.** The new test of a drum and a
lantern asks the two readings and the striking; it names her in no order. `test_crews` I read and did not run.

## Shoulds and edges (they hold nothing)

- The two of the lookout's item, above.
- In a fog of a cable, `hail the Renard` is answered by the trumpet at three cables, by her true name, where only a drum has been heard; as on the trunk.
- A prize of ours taken, and two miles off within the minute, is still "the enemy, struck" until she shows. Only by my moving her.

## Not checked

`disengage` (the play reader has it), the observer's view, Windows, a browser, the whole suite.
