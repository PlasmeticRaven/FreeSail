PASS WITH FINDINGS. Nothing of hers has changed since f1a6e813, no merge was settled by hand, and the words' new tellings are true of her and better than the old; there is no MUST.

Read on the stage 5123e5e7 (`claude/trial-4`), beside a worktree of f1a6e813. Python 3.11.18, Linux.

## In plain words

- Her ships, her people and her tests are the same as when I passed her.
- What is new for her is a few refusals' words, said while her fore lateen is coming in. The old words then named one of two orders, and one of those never got her out.
- Every new order I followed put her before the wind and going ahead.
- In the gale the game's captain still puts her ashore on the same days, at the same places. That is as I said last time, and it is in the lead's book.

## MUST

None.

## SHOULD

None new. S1 and S2 of `reader/VERDICT.md` stand as carried faults 217 and 215; see point 3.

## MAY

- **M1. `wear ship` in 45 knots, gusts to 60, can cost the trader a yard.** It is the case her builder reports, and I met it on more than one second. OBSERVED.
  - `box her off` is refused with "Taken aback, 'wear ship' fills her." It is said of any whole-lateen ship not off the wind with her fore lateen standing, aback or not (`no_head_yards_words`, `freesail/evolutions/scripts.py`).
  - Seed 2, 45 kn, gusts 0.3, going ahead at 8 kn, her main or her mizen coming in. In six of twelve states a yard goes in the wear.
  - Worst: her mizen coming in for 20 s. Left alone she is 69° off at 8.1 kn after 25 minutes. Given `wear ship` she loses her fore yard at 574 s and ends 55° off with 0.1 kn.
  - She is warned first: "Fore yard bending like a whip, the foresail lying on the mast; she will carry it away: shift the foresail", 474 s before.
  - The six states I compared read and end the same on f1a6e813. The words are true, as she was not aback. Nothing here is new.

## What was asked

### 1. Nothing of hers changed, and no merge settled by hand: so

- `git diff f1a6e813 d10c969b` is empty over `data/ships`, `data/people`, `tools/ships`, and `test_xebec.py`, `test_anchor.py`, `test_lateen_gale.py`, `test_lateen_whole.py`, `test_sweeps.py` and `test_heave_to_guard.py`.
- I made every merge between f1a6e813 and d10c969b again with git, bd4ea470, 86ee9118 and d10c969b among them, and those inside the branches merged in. Each comes out byte for byte the same, so none holds anything that is neither parent's.
- The stage's tree is what git makes of the trunk 52444b9a and d10c969b, and is hers outside the documents.
- Of the game's code, what changed is `scripts.py`, `storm.py`, a comment in `scud.yaml`, and the trunk's headland search and berth figures in `captains.py`, `brains.py` and `regimes.py`.

### 2. The new tellings: true, and better than the old

Eight roads: the King's in 20 and 35 kn steady, and 35 and 45 in gusts; the trader in 35 and 45 steady, and 20 and 45 in gusts. In each, 21 states 3, 20 and 60 s into taking in a lateen, and four orders in each state (`heave to`, `lie a-try`, `box her off`, `reduce sail`): 672 tellings on both trees.

- **213 moved,** all with her fore lateen coming in and another standing abaft it, and all in the first three orders. `reduce sail` reads the same throughout. Her head, way and sails were the same in every state.
- **Each order was then given and followed for 25 minutes,** beside giving none. Counted by the state and the distinct orders named:

| What she was given | Before the wind and going ahead | Ending astern | A sail or yard lost, or a failure said |
|---|---|---|---|
| nothing | 0 of 72 | 66 | 6 |
| the new: the lateens abaft taken in, then `scud` | **141 of 141**, 165 to 172° off, 4.1 to 9.6 kn | 0 | 0 |
| the old: `scud` alone | 63 of 72 | 9 | 2 |
| the old: `wear ship` | 0 of 69 | 59 | 10 |

- **Is any order named that she then refuses?** None, in the 141.
- **Does any leave her worse than doing nothing?** None of the new. Of the unchanged words, `wear ship` in M1.
- **The old `scud` failed her too,** which her report does not say. It mostly served; but in nine cases, with all three set as her fore began to come in (the trader in 45 kn steady and in gusts, the King's in 35 in gusts), it left her 34 to 41° off going astern at 2 to 3 knots. The new words cure that.
- **The price of the new words** is that she ends under bare poles, at about the speed the old gave where it served.

### 3. Her gale: as it was

- **The rules-based captain, the King's xebec, the five seeds:** the whole day's log is the same, line for line, as on f1a6e813. Aground on seed 3 at 11.46 h, seed 4 at 12.47 h and seed 7 at 18.82 h; on seed 2 astern for the last 14.6 h; seed 1 never in trouble.
- **S1 stands.** Seed 4, 43440 s: `put her about` still says "Put about: tacking, the Bizzies 2 miles under her lee, where wearing would lose the ground", and she is aground in 21 minutes. `wear ship` from the same second keeps her clear for the two hours sailed. `navigation.py` is unchanged.
- **S2 stands.** The captain still has no rule for a ship that cannot lie to.
- Both are the trunk's, and are in `docs/dev/CarriedForward-M7.md` as 217 and 215.

### 4. Pins of hers moved: none

- No digest, count or band of hers has moved: her six test files are unchanged.
- The pins that moved since f1a6e813 are the words' own, in `test_captain_trials.py` (the station gale's digest and two line counts), `test_tartane.py`, `test_orders.py` and `test_shorten_sail_refusal.py`. I did not pass them; they are the words' reader's.
- The mend of the dragging orders (13856998) is untouched, and its test passes.

### Her tests on the stage

With `--slow`: **2,001 passed, none failed, none skipped.**

- Her builder's five: `test_orders.py` 727, `test_tartane.py` 64, `test_in_world.py` 98, `test_xebec.py` 43, `test_shorten_sail_refusal.py` 212; 1,144, as reported.
- The rest of the six I ran last time: `test_anchor.py` 55, `test_lateen_gale.py` 25, `test_lateen_whole.py` 709, `test_sweeps.py` 40, `test_heave_to_guard.py` 28.

## Not checked

- The words' own rows, on any other ship.
- The builder's 927 orders one by one, the roads from head to wind, the thirty gale roads, and the 726 orders to lie to.
- The trunk's part: the credits, the demonstrations, the headland search, beyond its not moving her gale day.
- The whole suite, the browser's tests, Windows, and the captains' own tests.
- The trader's gale day.
