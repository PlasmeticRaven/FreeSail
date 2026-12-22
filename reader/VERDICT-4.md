PASS WITH FINDINGS: the three musts of `86819b35` are mended and the table is built as ruled; one must remains, a word: ships with yards on three masts, hove to in 45 knots, are told `fill away` "fills her, and she stands on", and the foresail often splits, with nothing said of it.

Read on the stage `df712c025` (hash `21d38e8c`), beside `86819b35`. Report read at `5b2d1ee3`. "Share" is the part of the next hour she makes a knot and a half or more ahead. OBSERVED means I sailed it; INFERRED means I read it in the code.

## In plain words

- **What she is told now serves.** In 211 states with an order to follow, she made way for 92% of the next hour; left alone, 49%.
- **No order she is told is then refused,** in 308 roads and 18 ships. "She lies to" was said 370 times and was true every time.
- **The brigs, the cutter and the schooners are cured.** None of them did worse than if left alone.
- **In 45 knots the big ships' foresail often splits.** Lying a-try they are told it may. Hove to, they are not. That is the must.
- **The tests are good.** I put in nine faults of my own, and each was caught.

## MUST

1. **Three masts, hove to, 45 knots: the gusts are not spoken of. OBSERVED.** `freesail/orders/storm.py:1407`, where the warning asks for `a_try`.
   - How often it split: 7 of 10 states in my sweep, and 4 of 16 on a second set (frigate, corvette, sixty-four, seeds 1 to 9; the two sets overlap). At 40 knots and under, none of 41.
   - Worst: frigate, 45 knots, seed 5, `heave to`, `reduce sail` until refused, then the orders as told. The foresail was set at 294 seconds and split whole at 547, before the reef was in. Share 26; left alone, 25.
   - The order is still right: in the sweep's 45-knot hove-to states, 84 as told and 48 left alone. Only the words promise too much.
   - Nudge 367 ruled no warning here, so the builder built what was ruled. The ruling is what my states speak against.
   - Least mend: drop `a_try` from line 1407. The hove-to rows at 45 knots in `tests/test_shorten_sail_refusal.py` (corvette, seeds 4 and 9) then move; when I planted this very change, they were the ones that failed.

## SHOULD

1. **A-try in 40 knots the warning is silent too, and it split there, rarely. OBSERVED.** Same function: `gale` asks for more than 40.
   - 2 of 10 in the sweep (razee, three-decker), 1 of 18 on a second set, seeds 1 to 6.
   - Worst: razee, 40 knots, seed 5, `lie a-try`: share 11 for 63 left alone. On another road, same seed, 97.
   - Least mend: warn from 40, not from above it. If you judge 3 in 28 too few to speak of, say so in the ruling.

## MAY

1. **Tell the ships with two reef bands to close reef it. OBSERVED, on a small sample.** Razee, sixty-four and three-decker, 45 knots, `close reef the foresail` in place of `reef the foresail`.
   - All 8 foresails that split with one reef in were saved: 3 states I chose because they split, 5 I did not.
   - It is not clearly faster. In the 10 states not chosen for a split, the mean share was 75 either way; in two where one reef held, close reefing cost way (93 to 59, 97 to 87).
   - It does nothing for a sail that splits before the reef is in. Corvette and frigate have one band, so nothing changes for them.
2. **The worst cases are sails split whole. OBSERVED.** The foresail is set at 180 to 295 seconds and the reef is in only at 530 to 675. Shares of 6, 15, 26, 29, 52, 54 and 55 all came from that gap. `set the foresail close reefed` does not close it: the work takes the same time. I know of no order that does.
3. **Three masts, foresail lost, jib and staysail both set, a-try in 30 knots or less,** is told she has no sail forward sure to fill her. INFERRED; the builder carries it openly in the report. I did not sail it.

## 1. The three musts

All mended, OBSERVED on the kinds of state they failed on:

| | Then | Now |
|---|---|---|
| Three masts, hove to, 24 to 40 kn | astern, or no order | share 78 to 98 or better |
| Brigs a-try, 28 kn | 7 to 8, against 100 left alone | 99 |
| Cutter and schooners, no jib standing | 0, astern | 81 to 95 or better |

The old figures are of the half hour, the new of the hour.

## 2. The table

I wrote a checker from the rulings alone and ran it over 231 different tellings, 24 to 45 knots, seeds mainly 5 and 6. Two differed, both harmless:

- Bilander hove to, 45 knots, no head sail standing: told `take in the mainsail`, `fill away`, the older row for 40 knots and over.
- Frigate hove to, 28 knots, foresail lost, jib already standing: told `fill away` alone, the last step of the road.

| Kind | Share as told: mean / least | Left alone |
|---|---|---|
| Three masts, hove to | 93 / 25 | 35 |
| Three masts, hove to, jib in | 95 / 78 | 23 |
| Three masts, a-try | 85 / 11 | 57 |
| Brigs and bilander, hove to | 100 / 99 | 85 |
| Brigs and bilander, a-try | 96 / 68 | 78 |
| Fore-and-afters, hove to | 100 / 100 | 83 |
| Fore-and-afters, a-try | 93 / 81 | 28 |
| Polacres, hove to | 92 / 60 | 48 |
| Polacres, a-try | 80 / 4 | 34 |

The polacre's 4 is one told "may fill her, but is not sure to", which is true. The nine brig and bilander states told no order, and their cost, are in the report as you asked.

## 3. Does it serve?

- **The figures hold.** Mine: 92 as told, 49 left alone. The ships session's: 92 and 54.
- **Worse than left alone: 13 of 211.** Eleven are three masts a-try, two are polacres (one hove to, 60 for 86, its jib split).
- **Your two gust cases are real.** Frigate, seed 2: 26 for 57. Razee, 45 knots, eight roads: 65 for 68 in the mean, and six of the eight split.
- **Is the warning true and enough?** True: with it said, 15 of 22 split. "May" is mild for the razee, but the order still pays over all 22 (74 for 57). Enough where it is said; the must is where it is not.

## 4. Orders refused, words that promise

No order named was refused. The one promise the sea did not keep is the foresail's, above. Silence, and "nothing sure to fill her", were said only where the rulings put them. Brigs a-try carry no gust word: 1 of 10 split in 45 knots, and that ship made 99 for 100, so I ask for none.

## 5. The builder's own two faults

Both have tests, and my sweep met neither fault. Planting the first again (`fill away` told to a brig with her foresail lost) failed three cases, the half-knot brig among them.

## 6. Pins

I sailed the station gale's day on both hashes and compared every line: 1,751 each, and only the one at 25124 differs, by the added words. Same final way and heading. **That is all.** The lee shore's digest is gone, as I asked; its 1,592 lines, its states and its not grounding are still asserted. In the files I ran I found no other pin, count or band moved, except the frigate's hove-to orders, moved by nudge 367.

## 7. The tests

- **`test_shorten_sail_refusal.py`** held words and some roads. It now has rows for each kind of ship, and follows the order for an hour. I found nothing caught before that now passes.
- **`test_captains.py`,** `world/captains.py` and `world/regimes.py` are the same as the trunk's on this stage. They came by the merge and are not this builder's, so I ran the tests but did not judge the change.
- **Nine faults planted, nine caught:** the reef named only from 44; the warning dropped; the warning said hove to as well; a fore staysail counted for a fore-and-after; a sail coming in counted as standing; a brig told `fill away` alone; "may fill" said as sure; a brig with no foresail told `fill away`; "out of her lie" never read.
- **The seven files you named, slow tests with them:** 297 and 886 passed, none failed.

## Not checked

- The whole suite, the other pinned long days, lint, Python 3.11 and Windows.
- The six digests waiting on the joined stage.
- Winds above 45 knots and gusts other than 0.3.
- The privateer schooner, and boats.
- Most seeds: the sweep used 5 and 6, with 2 and 8 for frigate and razee; only the foresail trials went from 1 to 9.
