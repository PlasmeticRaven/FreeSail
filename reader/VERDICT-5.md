PASS WITH FINDINGS, no must: `3978faf4` mends the must of `21d38e8c` as nudge 402 rules it, and changes nothing else; but on more seeds the foresail also split hove to in 40 knots, and both ways in 39, so each edge sits a knot or so too high.

Read on `3978faf4` itself and on the stage `ed96f7358`, beside `21d38e8c`. In `freesail/orders/storm.py` and the refusal's tests the stage and the commit are the same. "Share" is the part of the next hour she makes a knot and a half or more ahead. OBSERVED means I sailed it or ran it.

## In plain words

- **The missing warning is there.** All ten of my states hove to in 45 knots are now warned.
- **Only the warning changed.** I read the old words beside the new at the same second, 2,022 times on 18 ships.
- **No ship of one or two masts, and no lateen, is told anything new.**
- **I must correct my own figure.** I told you none of 41 split hove to at 40 knots and under. On other seeds, 2 of 33 split in 40 knots. Your line was drawn on my figure.

## MUST

None.

## SHOULD

1. **Hove to in 40 knots she should be warned too. OBSERVED.** `freesail/orders/storm.py:1408`, the `>` for one hove to.
   - Sixty-four and seventy-four, 40 knots, seed 2, gusts 0.3: `heave to`, `reduce sail` until she is told she is out of her lie, then the orders as told. The foresail split whole at 288 seconds, before the reef was in, with no word of it.
   - It did little harm: shares of 100 and 96.
   - Least mend: `>=` for both. The condition gets shorter, for it no longer asks how she lies. The rows for the frigate hove to in 40 knots, seeds 4 and 9, then move; when I planted this very change, those two failed and no other.
   - It is rare and need not hold the gate.

## MAY

1. **Warn from 39 both ways. OBSERVED.** In 39 knots it split in 2 of 25 hove to and 2 of 29 a-try; in 38, in none of 34. The two a-try did badly: seventy-four, seed 4, share 42, and sixty-four, seed 6, share 38. The two hove to split late and had 94 and 92. If you would sooner keep the line at the storm canvas's own 40, that is a fair choice, for these are few.
2. **The comment at `storm.py:1235-1237`** repeats my "at 40 and under in none of 41", as do the tuning notes and the report. It is true of that sweep only. Mend it when the line next moves.

## 1. The states of the must

- **Hove to in 45 knots:** ten of ten warned. The foresail split in seven and held in three (corvette, frigate and seventy-four, seed 6). "May" is true of that.
- **Hove to in 40 knots and under:** none warned, as ruled.
- **Is she ever warned where it never splits?** In no wind I sailed. It split at every wind where she is now warned.

## 2. Where the sea draws the line

Six ships on three masts, seeds 1 to 3; in 38 to 40 knots, five of them on more seeds. The orders as told, for an hour, gusts 0.3. The 45-knot row is my last sweep's.

| Wind, knots | Hove to: split / told | Warned | A-try: split / told | Warned |
|---|---|---|---|---|
| 38 | 0 / 5 | no | 0 / 29 | no |
| 39 | 2 / 25 | no | 2 / 29 | no |
| 40 | **2 / 33** | **no** | 0 / 17 here, 3 / 28 before | yes |
| 41 | 2 / 15 | yes | not sailed | yes |
| 42 | 3 / 16 | yes | not sailed | yes |
| 43 | 1 / 11 | yes | not sailed | yes |
| 45 | 7 / 10 | yes | 15 / 22 | yes |

- **The sea does not draw two lines.** Hove to and a-try, it begins at about 39 knots, and is rare until well above 40.
- **The seeds matter.** Every split hove to between 39 and 43 knots was on seed 2, one run of gusts. So the count of ships overstates how sure this is.
- **The new warning earns its place just above 40:** corvette hove to, seed 2, had 25 in 42 knots and 34 in 43.

## 3. Is anything else told anything new?

No. I sailed all 308 roads of the last sweep again, and at each refusal asked the old function and the new for their words of the same ship.

- **Of 2,022 tellings, 107 differ,** and each only by ", but the foresail may split in the gusts": 60 a-try in 40 knots and 47 hove to in 45. All are ships on three masts.
- **Orders and outcomes:** she was in the same state at the same second at every telling I had kept, on all 308 roads. In the code, the condition is the only line that changed.

## 4. The test

- **With the ten lines out it fails** in four rows: corvette hove to in 45 knots, seeds 4 and 9; corvette in 40 a-try, seed 1; sixty-four in 40 a-try, seed 9.
- **Both edges are held.** From 40 both ways: the two frigate rows fail. Above 40 both ways: the two a-try rows in 40 fail.
- **Nothing is protected less.** The same 16 rows stand, and each still asserts the orders, the exact end of the line and the hour's way. One assertion changed, and it is still exact both ways.

## 5. Pins, served words, names

- **Pins:** none moved. `test_captain_trials.py` is the same file and passes, with the station gale's digest as it was. The words that did move, in four rows, are old beside new in the report and the tuning notes.
- **Tests run on the stage, slow with fast, none failed:**

| Files | Passed |
|---|---|
| `test_shorten_sail_refusal` | 208 |
| `test_orders`, `test_in_world` | 825 |
| `test_captain_trials` | 8 |
| `test_lateen_gale`, `test_tartane`, `test_lying_to`, `test_gale` | 160 |

- **Names and paths:** I searched every added line from `21d38e8c` to `3978faf4` for a model's name, a machine's path or a key, and found none.

## Not checked

- The server's tests, which you are running, the whole suite, lint, Python 3.11 and Windows.
- The other pinned days. The report says the lines of the lee shore carried the warning already; I ran its test but did not compare its lines.
- Winds above 45 knots, 44 knots, a-try from 41 to 43, and gusts other than 0.3.
- What a ship left alone would have done in 38 to 43 knots.
- The rest of the stage, which came by the trunk.
