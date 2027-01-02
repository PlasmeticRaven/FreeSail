# Package 90, step A8: a ship of lateens in a gale

On `claude/pkg-90-lateen-gale`. The newest section is the last.

## Built (2027-01-01, 19:10 UTC; what ran, 2027-01-02, 01:25 UTC)

**Not named yet: it waits for stage 29 (the sweeps) to be on the trunk, to be joined with it and named there** (the lead's nudge 1097). `13d1fa4246a174c9d6145b8fe4325458e96fccbd` is ready above the thirteenth merge, and every check on it has passed. It has the trunk's thirteenth merge (`44a10808d`) in, which brings the night signals and the far ships' rows in light airs (carried fault 578). Only the tuning notes met, and both sides' sections are kept; no file of code or of tests was changed on both sides.

### What a player has

- **`shorten sail` shifts the xebec's lateens for her small ones, where another ship reefs.** Her mainsail at the first, her foresail and her mizen at the second. Then her small mainsail and her small mizen come in, and at her small foresail she is told of `scud`. From 30 knots to 45, both xebecs kept five knots and more on the whole road. Before, her lateens came in one after another and her small ones were never offered until the last.
- **`shift the lateens for the small lateens`** does the whole suit, and `set the storm canvas` too. **`set plain sail`** brings the large ones back. Before, it was refused, and a captain by the rules who had shortened sail so would have stayed under them for good.
- **They go one at a time, and she keeps her way.** Before, all three could be shifted at once, and she lay without a sail for eighteen minutes. Her mizen is brailed up while her foresail is off her. On a course near the wind she is kept full and by for it, and given her course again.
- **Before the wind nothing is changed.** X3 of her design holds already of the ship a player sails: see below.

A captain by the rules took the King's xebec through a gale and out of it with nothing new in his book.

### What playing her roughly found

My first trials gave each order at its proper time, and she did well in all of them. Then I let the wind wander and gave orders at random, and in fourteen games of 24 she lay going astern for many minutes. Each fault is mended where it arose and has a test:

- **Two orders five minutes apart left her with no sail set.** A shift waited only for a sail still drawing. It waits now for any whose new sail is still to be set.
- **Her last sail was brailed up with the foresail.** It is left to her.
- **Her mizen was left standing** when the foresail's turn came, where she had fallen off her course while the mainsail was off her. The course is read now, and not her head.
- **Her sheets were left flat,** in three ways: on a sail whose own shift waited, on a sail the shift had just set, and while the watch was still at a haul begun before.
- **`set plain sail` while she was shortening set both mizens on one yard.** The later order calls off the shifts that have not begun, either way about, and `reduce sail` shortens her as well.
- **The mizen brailed up for a shift was set again** though it had been ordered in meanwhile. It stays in.

Two dozen games more, with seeds I had not seen, found four others:

- **A sail was shifted while it was itself still being bent,** two works on one yard. The second waits for the first.
- **`set plain sail` under her small foresail alone** began with shifting that, and the trader lay bare for twenty minutes. The others are set first.
- **Her after sails were hauled flat** behind a foresail whose own work kept its sheet wide. They wait for it.
- **"Not hands enough on deck to trim the mainsail" was said every second,** three hundred times in five minutes, in nearly every game of the trader's. The watch does not haul while her foresail is off her: it eases, which is one hand at the pin.

#### How a reader plays the same 72

```
python tools/rough_play.py
```

It takes four to six minutes with four at a time on four cores. A game is its seed's alone, the same at every run, and has one line: the longest she was without a sail and with sternway, the least way she had, and what she ended under. **66 of the 72 are clean,** with neither for more than a minute. In none are two sails bent in one place, or a line said over and over. The six:

| Seed | Ship | No sail | Astern | Why |
|---|---|---|---|---|
| 2, 12 | King's, trader | 1,039 s, 952 s | 222 s, 510 s | ordered to shift her foresail, the only sail she had set |
| 100 | King's | 454 s | none | her mainsail ordered in while her foresail was off her |
| 214 | King's | 833 s | none | her great mainsail split in 42 knots while her foresail was off her |
| 6 | trader | none | 70 s | under her foresail alone: her mizen ordered in, her mainsail being shifted |
| 114 | trader | none | 88 s | steered a course under two small sails, her mainsail being shifted |

`--seeds 12 --story` plays one of them with every order as it is given, and where she lay when it went wrong. `--seeds 300-323` plays the two dozen: 22 clean, and two bare for four and five minutes after orders at odds with one another. `--seeds 400-423` would be two dozen that nobody has seen.

### What ran

| Tests | On | Result |
|---|---|---|
| Every file that sails a ship of lateens, and `test_trials_144.py`, slow ones too | `696eff669` | 1,889 passed, none failed |
| The 98 of `test_trials_144.py` in that run, its pinned days among them | `696eff669` | all passed, and no pin is moved there |
| The same files again | `13d1fa424` | 1,889 passed, none failed, no pin moved |
| The mends' three slow files, the captains' trials and the trim's order, slow ones too | `13d1fa424` | 122 passed |
| GitHub's fast tests, whole, on Linux | `13d1fa424` | green: 16,611 passed, 370 skipped, 1 expected failure |
| The 72 rough games | `13d1fa424`, and a trial join with stage 29 | 66 clean, every game the same as above |

### Beside her own sweeps

Tried on the trial join with stage 29. Git stops only at the tuning notes. Both steps change `evolutions/runner.py`, `evolutions/scripts.py`, `orders/verbs.py` and `tests/test_xebec.py`, and those join by themselves.

**A squall that finds the xebec with her sweeps out:** the men lie on them, and `reduce sail` waits for hands until the player gives `in sweeps`. The deck says both: the watch is at the sweeps, and `in sweeps` lays them in. Left so for 28 minutes in 30 knots she carried her large sails and came to no harm. Nothing is built for it. Whether `reduce sail` should lay the sweeps in by itself is for the ships' session to say.

### For a reader's eye

- **The lateen's row is not tuned, though the plan has it in this step.** I tuned it, and took it out. Sailed near, the xebec already loses more of her best before the wind than the brig does: she keeps 0.71 of it in 15 knots and the brig 0.77, and 0.78 to 0.87 in 25. Only the far ships' table has it the other way (0.771 to 0.723). A row that puts the table right changes the near ship, who is right, and moves the polacre's and the tartane's heaving to and lying to: fifteen tests at the least, of 52 tried. The figures are in the notes. **If you want the table mended, its place is in how the table is reckoned, and that is a hash of its own.** Truth 7-1198 now holds X3 of the ship as sailed.
- **Ten tests have pins moved,** each old beside new in the notes, for a reader other than me to pass.

### Left as found

- **The tartane** reefs her great lateen and is not a ship of lateens alone. Her road ends with `reef the mainsail`, and `shift the mainsail for the bouffette` is taken when it is asked for. Nothing offers it to her.
- **The trader under plain sail on a course 60 or 70 degrees off** goes astern before any of this begins, her few hands not having her sheets in.
