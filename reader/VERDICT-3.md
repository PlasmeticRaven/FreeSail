FAIL: "lies to" is now said only when it is true, on every ship and in every state I sailed; but three kinds of ship out of their lie are told orders that leave them going astern, or stop one that was going ahead: ships with yards on three masts, brigs lying a-try, and the cutter and the schooners with no jib set. One rule in the same function would mend all three.

Read on the stage `e004af06` (hash `86819b35`). The point numbers are the lead's of 11:23.

## In plain words

- **The false comfort is gone.** 360 times a ship was told she lies to, and every time she did.
- **What is said of how she lies was right too:** 819 tellings, and none that misled.
- **The lugger is cured.** `take in the mizen` filled her within 77 seconds, all 22 times.
- **But one order in ten did not serve:** 49 of 489 given. They fall into the three kinds above, and for each I found an order that does.
- **The split jib is cured,** and said once and only once.

## MUST

1. **Ships with yards on three masts** (corvette, frigate, sixty-four), under 40 knots, are told `fill away`, or a staysail first, or nothing; `set the foresail`, then `fill away`, serves. OBSERVED. Section "Points 2 and 3".
2. **A brig lying a-try is told `fill away`, and it stops her. OBSERVED.** Brig and merchant brig, 28 knots, seeds 7 and 4: she is going 4.7 knots ahead, 103 to 105 degrees off. Over the next half hour, the share at a knot and a half or more:
   - no order: 100%;
   - `fill away`, as told: **7 to 8%**, and astern for 1,467 to 1,586 seconds;
   - `set the foresail`, `fill away`: **98 to 100%**, never astern. The same in 35 and 40 knots, 12 states of 12, where what she is told gave 16 to 100%.
3. **The cutter with no jib set, under 40 knots, is told `fill away`, and it leaves her in the wind's eye. OBSERVED.** Lying a-try this is her ordinary case, for that order takes in her jib. Share of the half hour:

| | `fill away`, as told | `take in the mainsail`, `fill away` | `set the jib`, `fill away` |
|---|---|---|---|
| Cutter a-try, 28 and 35 kn, 4 states | **0%**, astern throughout | **91%** | 93% |
| Cutter hove to, her jib taken in by order, 28 and 38 kn, 4 states | **0%**, astern throughout | **87 to 92%** | 71 to 94% |
| The same, 34 kn, 2 states | 74 and 93% | 90 and 94% | 73 and 91% |
| Topsail and privateer schooner, the same, 34 kn, seed 7 | **0%** | **90%** | 93% |

   She failed so in 22 and 35 knots too, hove to, in the wider sweep.

**The cause of all three is in one place,** `freesail/orders/storm.py:1240` to `1282`, `_astray_hove_to`:
- the fore staysail counts as a head sail standing (`headed`), and with one standing under 40 knots `fill away` is named alone. For the cutter it is her jib that bears her off, not that staysail;
- the foresail is never looked at, and only ships with yards on three masts are treated apart from the rest.

**Least mend, one rule:**
- a ship with yards on two or three masts, to 40 knots, lying a-try: `set the foresail`, then `fill away`; a ship with three, hove to as well;
- a fore-and-after with no jib standing: `take in the mainsail`, then `fill away`, in any wind;
- every other state as now. The brig hove to is served by `fill away` alone, 36 of 36.

## SHOULD

1. **The tellings that count a sail coming in as standing** (below, (c)). OBSERVED for two, INFERRED for the rest.
2. **The truths do not reach these states. OBSERVED.** Every case of `test_hove_to_she_is_told_how_she_lies_...` (`tests/test_shorten_sail_refusal.py`) is hove to, with her head sails as they were. Add one lying a-try and one with the jib in: musts 2 and 3 passed unseen for want of them.
3. **The lee shore's digest: assert it, or take it out. OBSERVED.** `tests/test_captain_trials.py:356` keeps `6e88e97cbdffac7b`, and the day gives `e4ea6e32b3b893b0` here. A figure that is wrong and that nothing holds misleads who reads it.

## MAY

1. `test_must_2_a_polacre_hove_to_...` now takes either telling in each of its four cases, and of the second asks only that `fill away` comes last. Each case could be held to its own.
2. Before the wind she is told "her head 16 points from the wind", in digits, where every other figure is in words. OBSERVED, six times.
3. "Out of her lie" is said of a brig running off at five to seven knots. True, but oddly put.

## Point 1: the must, tried

**312 roads, 13 ships,** hove to or lying a-try, before the gale and in it; 22, 28, 35, 40 and 45 knots; seeds 7 steady, 4 and 9 in gusts; some with the jib taken in after. `reduce sail` nine times, 330 seconds apart. At each new state the orders named were given to a copy, one straight after another, and she was watched half an hour. The smack was never told either thing. There is no xebec on this tree, and she is refused `heave to`, so she has no record to misread.

- **"Lies to", 360 tellings, none false,** by my own measure: her head 39 to 85 degrees off, and no more than 1.7 knots of way.
- **"Out of her lie", 819 tellings.** Five were of a polacre near enough lying to, 66 to 76 degrees off with less than a knot of way. Her watch keeps her to a narrower band than other rigs, and the two agree. No finding.
- **No order named was refused.** "Served" below is a knot ahead or more at fifteen or twenty minutes, or paid off where that was all that was said:

| Ship | Given | Served | Seconds till she filled, middle and longest |
|---|---|---|---|
| lugger | 22 | 22 | 66, 77 |
| polacre | 89 | 89 | 100, 983 |
| polacre of war | 87 | 87 | 124, 211 |
| coastguard tartane | 13 | 13 | 256, 657 |
| tartane | 3 | 3, paid off | 881 to 1,541 till she paid off |
| hermaphrodite brig | 15 | 15 | at once, 192 |
| sixty-four | 21 | 21 | at once, 680 |
| brig, hove to | 36 | 36 | at once |
| brig and merchant brig, a-try | 71 | **52** | MUST 2 |
| cutter | 84 | **65** | MUST 3 |
| corvette and frigate, hove to | 48 | **37** | MUST 1 |

## Point 2: the four states told more

At each longer telling `fill away` alone was given to a second copy. "Failed" here is less than a knot and a half at fifteen, twenty or thirty minutes.

| State | Is the fuller order true? | Did the short one fail? | Mine |
|---|---|---|---|
| From 40 knots: cutter, hermaphrodite brig | yes, 56 of 56 | cutter 16 of 49; hermaphrodite brig 7 of 7 | **approve** |
| The polacres, from 40 knots or with no head sail | yes, 99 of 99 | 14 of 99 | **approve** |
| Three masts, no jib or staysail, under 40 knots | not always | more often still | **replace by the foresail,** MUST 1 |
| A tartane, her topsail blown out | yes: she pays off, slowly | tartane 3 of 3; coastguard not in the 2 I met | **approve** |

- **Is anything told longer than it need be?** Yes: the polacres mostly, and the cutter two times in three from 40 knots. It costs little: on the polacres hove to, a third of a knot in the mean, and it left none astern where `fill away` alone left six.
- **Is anything told too short?** Yes, and that is where the harm is: musts 2 and 3.

## Points 2 and 3: the ships with yards on three masts

(First pushed at 12:13 for the builder; it answers the postscript of 11:41.)

**How I sailed it.** Plain sail by the wind in 15 knots forty minutes, `heave to` or `lie a-try`, 1,100 seconds, then the wind put up; `reduce sail` every 330 seconds till she was told "out of her lie". From that second four copies, each an hour: no order; the orders as told (lying a-try, where none is named, `fill away`); `set the foresail`, `fill away`; `set the jib`, `fill away`, and 90 seconds on `set the fore topmast staysail`. Seeds 7 steady, 4 and 9 in gusts of 0.3; the even seeds on the larboard tack. At 30 knots hove to I also ran a road giving the orders named on the way, 400 seconds apart. 34 states in all. OBSERVED throughout.

### (a) The finding stands on a second try. MUST 1
Corvette, hove to, 30 knots, share of the hour at a knot and a half ahead or more:

| Seed | No order | As told (`fill away`) | `set the foresail`, `fill away` | the jib, and the staysail after |
|---|---|---|---|---|
| 9, gusts | 0% | **0%**, astern 2,356 s | **95%**, 4.2 kn in the mean | 97% |
| 7, steady | 0% | **0%**, astern 2,497 s | **96%**, 3.0 kn | 98% |

`freesail/orders/storm.py:1240` to `1282`, `_astray_hove_to`.

### (b) The foresail where nobody had tried it

| | States | No order | As told, or `fill away` a-try | **Foresail, `fill away`** | Jib and staysail | Foresail split |
|---|---|---|---|---|---|---|
| Hove to, 30 kn | 7 | 0 to 2% | 0 to 99% | **88 to 99%** | 97 to 99% | 0 |
| Hove to, 35 kn | 7 | 0 to 2% | 56 to 99% | **94 to 99%** | 82 to 99% | 0 |
| Hove to, 40 kn (the frigate alone was told) | 3 | 0 to 5% | 50 to 99% | **90 to 99%** | 42 to 99% | 0 |
| Hove to, 45 kn (corvette, frigate) | 4 | 4 to 25% | **91 to 99%** | 87 to 99% | 36 to 99% | **2** |
| A-try, 30 kn | 6 | 0 to 100% | 0 to 4% | **81 to 98%** | 92 to 100% | 0 |
| A-try, 40 kn | 7 | 14 to 53% | 2 to 41% | **91 to 97%** | 36 to 96% | 0 |

- **The order was taken in all 34,** and the sail was set in 170 to 295 seconds, unreefed.
- **It serves in every state to 40 knots,** hove to and lying a-try. She stands on 65 to 74 degrees off at 2.4 to 6.2 knots in the mean. She is astern for at most 382 seconds of the hour, mostly before the sail is up.
- **It costs little heel:** at 40 knots 11 to 29 degrees at the greatest, two to five more than with no order. No spar was lost in any trial.
- **In 45 knots it is the worse order.** It split in both gusty states tried (corvette seed 9, frigate seed 4) and stood in both steady ones. What she is told there now does better: `take in the mizzen topsail`, `fill away`, or `fill away` alone, 91 to 99% and nothing lost. Under the foresail she goes 5 to 7.5 knots there at up to 29 degrees: standing on, but carrying it at its end.
- **The jib is no answer from 35 knots:** it or the staysail split in 16 of the 21 states from there up.

### (c) The two causes: true, and not the whole of it
1. **A head sail coming in is counted as standing. True.** `headed` (`storm.py:1274`) asks `standing(sl)` and not `coming_off`. At seed 7 the staysail was being hauled down as she was told `fill away`.
2. **Named at 30, measured at 35. True.** The frigate in 30 knots, seed 9, told the staysail then `fill away`, had 52%.
3. **There is a third, and it is the larger. OBSERVED.** At seed 9 no work was in hand and the staysail truly stood. She was told `fill away`, and it gave her nothing for the whole hour. Mend 1 alone would leave that state as it is. What she wants is drive forward of her main mast, and the rule looks only among her head sails (`ids`, from `headsails` and `jibs`). A staysail beside a close-reefed main topsail does not give it, and her foresail does.

**Who else reads a sail coming in as standing:**

| Where | What it does | |
|---|---|---|
| `storm.py:1263`, `needed` in the same function | a sail she lies by that is coming in counts as standing, so the tartane's other branch is missed | INFERRED |
| `storm.holds_her_to`, `storm.lies_by` | **says it holds her up.** Polacre hove to, 30 kn, seed 7, `take in the mizen` begun: "..., and the mizen holds her head up", while it is being brailed up | OBSERVED |
| `scripts.holding_her_up`, `would_bear_up`, `may_scud` | `scud` can be named on the strength of a forward sail that is coming in. Tartane, 36 kn, her jib coming in: named, and it served, for she had 8 knots of way | OBSERVED, no harm met |
| `scripts.out_of_irons` | a fore lateen coming in still has `wear ship` named | INFERRED |

- `storm.her_last_forward` and `scripts.lets_her_pay_off` read `coming_off` already, and are right.
- **One more of the kind. OBSERVED:** tartane, 36 knots, `take in the jib` given and the hands on it, then `reduce sail`: "The jib is left on her: ... the next 'shorten sail' takes it in, or 'take in the jib'." It is coming in as that is said.
- **Least mend for the family:** read `_staying(ship)` in place of `standing` in each. These are a SHOULD; the corvette's is the must.

### (d) What I would have her told
For a ship with yards on three masts, out of her lie, hove to or lying a-try alike:

| State | Tell her | Ground |
|---|---|---|
| Under 45 knots, her foresail whole and not set | how she lies; `set the foresail` and then `fill away` | 30 states of 30, 81% of the hour or more |
| 45 knots and more | as now: `take in the mizzen topsail` where it stands, then `fill away` | 4 of 4, 91% or more, nothing lost |
| Lying a-try, 45 knots and more | not tried: how she lies, and no order | |
| Going ahead well already (corvette and frigate lying a-try in 30 kn, seed 7: 1.9 and 3.2 knots in the mean, no order given) | how she lies, and no order, or the foresail; **never `fill away` alone**, which took the share from 100% to 2 and 3% | 2 states |
| Her foresail split or gone | not tried. The jib and staysail served to 30 knots | |

- **So silence lying a-try is not needed,** and it is not honest to call it for want of an order: there is one, and it serves both ways of lying to.
- **The line between 40 and 45** I have not found; the mean at which it splits in gusts is somewhere between. 40, the storm line, is the safe one to write: 40 itself was served, in gusts too.
- **The state in which nine orders did nothing** is the words' fault and not the ship's: nothing to carry by a number of its own.

### Lighter winds, tried since
The three ships hove to, the jib taken in by order, 22 and 28 knots, seeds 7 and 4, an hour each. OBSERVED:

| | As told (`fill away`) | `set the foresail`, `fill away` |
|---|---|---|
| Corvette and frigate, 8 states | **0% in all eight** | 64 to 95% (64 and 67 in 22 knots in gusts) |
| Sixty-four, 4 states | 52 to 85% | 95 to 100% |

So the foresail holds down to a fresh breeze: 42 states of 42 to 40 knots, none split.

## Point 4: the two shoulds

- **S1: cured. OBSERVED.** My own case, the polacre in 45 knots, seed 5: the jib splits at second 68 and she is told at 69. Nineteen roads on six ships in 45 knots: the kept jib split on ten, and on each the line was said once and never again in eighty minutes. Its orders, given then, were all taken and had her 157 to 168 degrees off at 7.8 to 10.4 knots within twenty-five minutes. It serves the brig and the corvette as well as the polacres.
- **S2: cured. OBSERVED.** My plant (`scud` said to run her from 90 degrees, sternway or not) now fails all three of its cases. The split line planted out fails both of its own.

## Point 5: the pins, by name

| Pin | Old | New | |
|---|---|---|---|
| `TRIAL_STATION_GALE_DIGEST`, `..._LINES` | `1a2908e3c931ca17`, 1,750 | `545c63c8c33d23be`, 1,751 | **PASSED** |
| `TRIAL_STATION_LEE_SHORE_LINES` | 1,591 | 1,592 | **PASSED** |
| `test_reader_3_hove_to_...`, the brig | "lies to" in 35 knots | how she lies, and `fill away`, followed by sailing; both old lines held in 20 knots | **PASSED**, stronger |
| `test_must_2_a_polacre_hove_to_...` | "lies to", four cases | either, read against her head and way | **PASSED**, MAY 1 |
| `test_a_fore_and_after_hove_to_...`, the cutter | "lies to" | how she lies; no order names her mainsail | **PASSED** |

- **The station gale is words alone. OBSERVED,** both days sailed whole: 25124 reworded, 26581 said again. Every other line is the same at the same second, and she ends with the same way and heading.
- **The lee shore: the same two lines and nothing else. OBSERVED.** The builder says "not asserted" of its *digest*. Its *count* is asserted, at `tests/test_captain_trials.py:377`, with her states and that she never grounds. SHOULD 3 is of the digest.
- `tests/test_captain_trials.py` asserts nothing else differently.

## Point 6: every new line

| Line | True where said | In her world, and plain |
|---|---|---|
| "she has fallen off, her head ... points from the wind" | yes | yes, but "16 points" (MAY 2) |
| "she has come up, her head ..." | yes | yes |
| "she lies with her head ..." | yes | yes |
| "forereaching at ...", "with ... of sternway", "sagging to leeward at ..." | yes | yes; the watch's own words |
| "out of her lie" | yes | yes; the watch's own words |
| "'take in the mizen' lets her pay off", and of two sails "let" | yes | yes |
| "'fill away' fills her, and she stands on" | **not always:** musts 1, 2 and 3 | yes |
| "'take in ...' and then 'fill away' fills her, and she stands on" | yes | yes |
| "'set the fore topmast staysail'" or "'set the fore staysail'", then the like | **not always:** MUST 1 | yes |
| "The jib has split: she will gripe without it; ... let her pay off, then 'scud'." | yes | yes |

None uses a word of the engine's.

## Run

- `test_shorten_sail_refusal.py` and `test_lateen_gale.py`, slow with fast: 175 passed.
- `test_captain_trials.py`, `test_orders.py` and `test_in_world.py`, slow with fast: 833 passed.
- **Not run:** any other file, the whole suite, the other pinned long days, and lint. The brig hove to with the foresail; the ships of MUST 1 lying a-try in 45 knots; the seventy-four, the razee, the three-decker and the bilander.
