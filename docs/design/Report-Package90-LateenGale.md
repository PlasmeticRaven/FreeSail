# Package 90, step A8: a ship of lateens in a gale

On `claude/pkg-90-lateen-gale`. The newest section is the last.

## Built (2027-01-01, 19:10 UTC; what ran, 2027-01-02, 01:25 UTC)

**Named: `91861ba661e3fc716b9e20a2d7a6abcb14d1c0fe`, on `claude/pkg-90-lateen-gale`.** It stands above the trunk's sixteenth merge (`aa2c68df7`), which has the sweeps. The commits above it are of this report alone. Git stops only at the tuning notes, and both sides' sections are kept whole. Both A8 and the sweeps change `evolutions/runner.py`, `evolutions/scripts.py`, `orders/verbs.py` and `tests/test_xebec.py`, and those join by themselves. What ran on it, and what did not, is under "What ran".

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
| The 72 rough games | `13d1fa424`, and the code of the merge with the sixteenth | 66 clean, every game the same as above |
| **Every lateen file and `test_trials_144.py`, slow ones too** | the named hash's code | 1,889 passed, and no pinned day moved |
| **The sweeps' file, the anchor's two and the stores in `extra`, slow ones too** | the named hash | 268 passed |
| **The mends' files and the captains' trials, slow ones too** | the named hash | 124 passed |
| **GitHub's fast tests, whole, on Linux** | the named hash | green: 16,737 passed, 370 skipped, 1 expected failure |
| **Lint and format** | the named hash | clean |

**Not run by me:** the lead's 27 long days, the slow tests of files not named here, and anything on Windows.

### For a reader's eye

- **The lateen's row is not tuned, though the plan has it in this step.** I tuned it, and took it out. Sailed near, the xebec already loses more of her best before the wind than the brig does: she keeps 0.71 of it in 15 knots and the brig 0.77, and 0.78 to 0.87 in 25. Only the far ships' table has it the other way (0.771 to 0.723). A row that puts the table right changes the near ship, who is right, and moves the polacre's and the tartane's heaving to and lying to: fifteen tests at the least, of 52 tried. The figures are in the notes. **If you want the table mended, its place is in how the table is reckoned, and that is a hash of its own.** Truth 7-1198 now holds X3 of the ship as sailed.
- **Ten tests have pins moved:** the table below, each old beside new, for the chart's reader to pass by name.

### The ten moved pins

All are of ships of whole lateens alone, the two xebecs and the shape of them that the tests use. No other ship's pin moves, and no day of `test_trials_144.py`.

| Test | Old | New | Why it moves |
|---|---|---|---|
| `test_lateen_gale.py`, `test_a_ship_with_no_head_yards_is_not_told_to_box_her_off` | under her mizen alone in 35 knots she came into irons of herself, and was told what serves there | she holds three knots, so the test puts her in irons; what she is told there is the same | with her foremost lateen in she is kept two points freer (`FORESAIL_OFF_POINTS`) |
| the same, `test_38_7_a_lateen_is_shifted_in_its_own_words` | her foresail's shift begins "... 'bear away two points' keeps her full while it is shifted, or she may come up and be taken aback." | "Brail up the mizen with it, or her head comes up."; the mizen is brailed up, and set again after | in 25 knots and over she went astern for 12 to 20 minutes whether the order was given or not |
| the same, `test_38_7_her_storm_canvas_is_called_by_its_name_and_its_set_names_the_shift` | `set the storm canvas` and `set the small lateens` refused, "None of them is bent" | taken: each is shifted in turn and set | the whole suit is one order now |
| the same, `test_xebec_4_storm_staysails_refused_names_her_sail_room_and_the_shift_that_serves` | she came to her last lateen by `reduce sail` given three times | by `take in the mainsail` and `take in the mizen`; what she is told at it is the same | `reduce sail` shifts her lateens for her small ones, and does not take them in one after another |
| the same, `test_38_7_the_gales_road_offers_her_storm_canvas_at_her_last_lateen` | the same | the same | the same |
| the same, `test_reader_2_2_a_shift_in_hand_is_never_named_again` | the same; and `set the storm canvas` refused, naming the next shift | the same; and `set the storm canvas` taken, the sail in hand set when it is bent | the same, and the whole suit is one order |
| `test_xebec.py`, `test_truth_7_1020_7_1021_each_xebec_is_told_her_last_lateen_and_the_order_that_serves` | by `reduce sail` given three times | by the two take-ins; every word and figure at it the same | as above; the gale's own road is truths 7-1194 and 7-1195 now |
| the same, `test_scud_named_at_her_last_lateen_runs_her_before_the_gale` | the same | the same | the same |
| `test_lateen_trim.py`, `test_x9_the_wind_risen_she_is_reduced_with_her_sheets_still_being_trimmed` | `reduce sail` takes in her mainsail | it shifts her mainsail for the small one | the first of the gale's road |
| the same, `test_x9_short_of_a_sail_of_her_plain_sail_she_is_a_six_point_ship` | six points with any one lateen in | six with her main or her mizen in, eight with her foremost | the two points freer; at six, in 20 and 35 knots, she went astern for as long as it was off her |

One helper moves with them. `test_shorten_sail_refusal.py`'s `_in_the_gale` lets the hands finish a shift of lateens before it gives the next order.

### Saved in the middle of it

No new class is in a save, and no new store in a ship's `extra`. The shift was there before, and its new fields have what an older save needs. I saved 35 games in the middle of these works, in each state they have: waiting a turn, shifting, the mizen brailed up, the course held off. Each was read back through the game's own gate and sailed on to the play's end. Her way, her head, her heel, her sails, the work in hand and the last forty lines of her log were the play's, in all 35. Six saves made on the trunk with a shift in hand open here and go on.

### Left as found

- **The tartane** reefs her great lateen and is not a ship of lateens alone. Her road ends with `reef the mainsail`, and `shift the mainsail for the bouffette` is taken when it is asked for. Nothing offers it to her.
- **The trader under plain sail on a course 60 or 70 degrees off** goes astern before any of this begins, her few hands not having her sheets in.
- **A squall that finds the xebec with her sweeps out:** `reduce sail` waits for hands until the player gives `in sweeps`. The deck says both, that the watch is at the sweeps and that `in sweeps` lays them in. Left so for 28 minutes in 30 knots she came to no harm.
