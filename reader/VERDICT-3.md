FAIL (first part pushed for the builder; the rest follows in this file): on `86819b35` the corvette hove to in 30 knots is told an order that leaves her going astern, where `set the foresail` then `fill away` serves.

Read on the stage `e004af06`. The point numbers are the lead's of 11:23; this section answers the postscript of 11:41.

## Points 2 and 3: the ships with yards on three masts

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
