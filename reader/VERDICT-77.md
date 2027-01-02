# VERDICT 77: package 154's bundle, 888a5e5e94ec2583f2efaf3c55c7691809f0ab74

**NOT YET, by two musts.** Both are ways a hidden ship is still told of.

Read on the delta above 7a24aaada, on Python 3.11.18, Linux. Each try below was made on both hashes.

## The musts

**1. The reading `the enemy` tells that she has struck while nobody has her in sight, and in a fog her
name, range and bearing.** The bundle's sentence is that a ship which strikes in a fog, by night or behind
a head "is not known to have struck till she is in sight again". The log keeps to it. The reading does not
(`freesail/api/action_readings.py`, `_enemy` and `_estimate_m`, 443 to 498).

| Engaged, then hidden, then struck there | The log | `the enemy` |
|---|---|---|
| behind the Lizard | nothing | "a merchant brig, struck." |
| a fog of a cable, two miles off | nothing | "Renard, 20.9 cables on the larboard bow, struck." |
| by night, out of sight | nothing | "a merchant brig, struck." |

Her name was never learned, and the figures are the truth's. READ: `range` takes the same figure, and the
harness watches the same `struck` for a model (`freesail/agents/harness.py`, 2517). On the base the words
were the same, but behind the head and in the fog the log said it too; here the log is silent and the
reading gives it away.

A mend, in words: while the lookout has not got her, the reading keeps to what the deck last knew of her:
what she was called, no range or bearing, and `struck` once the deck has seen it.

**2. `take possession` answers of, and acts on, a ship nobody has in sight** (`freesail/orders/prize.py`).
- By name: "The Renard has not struck; her colours are flying.", behind the head, in the fog and by night.
  Fault 619's mend says such a ship is not told of by her name. Once she strikes unseen the same order
  turns to "Nothing in sight answers to 'renard'", so the two together tell when she struck.
- With no name, in a fog of a cable and she 0.7 of a mile off: she strikes, the log says nothing, and
  `take possession` is obeyed: "Possession taken of the Renard: Mr Ward and 8 hands put aboard her".

The question of sight (`unseen_by`) is asked only after `struck` and after the distance, and not at all in
`_struck_mark`. Asked first in both, it mends both.

## What was asked

- **(a) `World.air_of`: it cannot be stale by a changed place.** READ: `Position` is a frozen dataclass,
  nothing in `freesail/` sets round that, and every move makes a new one. The clock goes on before anything
  else in a second, so what was kept from outside is never met inside the next. TRIED: 127,554 answers in
  seven hours of two scenarios, asked from inside the seconds and from outside between them, each held
  beside one worked afresh: none differed, 82,976 of them from what was kept. Again through three hours
  with lows ordered in, 1,982 answers: none. A question from outside is worked and then put in the table,
  but the next one from outside clears it first, so nothing is answered from it: as it says, in effect.
- **(b) What is served.** But for the musts: no `ships` entry, no bearing, no distance by a hail or the
  boat of a ship unseen; a prize is "shut in behind the land", then "out of sight"; a ship that struck
  behind the head is told as struck when she opens and not before. All TRIED.
- **(c) The three sentences: none untrue where I met it.** The refusal and the prize's words TRIED. "The
  Active is out of sight." READ in its test: a consort of ours below the horizon, a stranger in sight
  giving her name.
- **The changed test, by name: PASSED.** `test_a_consort_below_the_horizon_is_still_the_ship_of_the_name`
  still asks that the order is refused and is of the consort; "beyond hail" told where she lay.
- **The cost.** By instructions 1.39 times (1,472 and 2,048 million), the builder's figure. By the clock
  here 1.55 and 1.65 times. Two hours of the merchant ship's scenario: 27.1 s without the land and 28.5 s
  with it, to the same log.

## Shoulds

- READ and TRIED: within a mile, `send the boat to the Renard`, unseen in the fog, is answered "The Renard
  has no captain of her own to receive the boat", so a name nobody has heard is known. `unseen_by` is asked
  there only past a mile. The same on the base.

## Tests

TRIED, the slow ones in: `test_each_her_own_sky`, `test_sight`, `test_sail_keys_ours`,
`test_sail_by_name`, `test_lookout`, `test_ships_in_sight`, `test_signal_guns`, `test_prizes`,
`test_hails`, `test_far_hail`, `test_far_action`, `test_boat_hull`: **481 passed, none failed, none
skipped.**

Not checked: the six pins (the chart's reader's), play at length (player B's), the sweeps with it, Windows,
a page in a browser, the whole suite.
