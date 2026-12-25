# Report: the measuring scripts (package 90, the xebec's builder, 25 December 2026)

**Read once, at 2245032e: pass with findings (the lead's nudge 527). Both musts, the four shoulds and the five mays are mended here; what changed is under "The reader's findings".** A folder, `tools/measuring/`, of six scripts, what they share and a page; one test file, `tests/test_measuring.py`. Built from the trunk at 4c87ac4f, by the lead's nudge 513, point 3. It touches no other file: no code of the game, no data, no test that was there.

## What is in it

| Script | What it measures | What it found |
|---|---|---|
| `midwork.py` | orders given while a sail is still coming in, and every line said | 299 tellings of the xebecs moved by the words' 21d38e8c, where thirty roads that waited for the hands showed none |
| `midserve.py` | whether the orders a refusal names serve her, in those same states | the old `wear ship` left her going astern; and on today's trunk a new line that does the same, below |
| `astray.py` | whether an order to lie to puts her on record as hove to, and what she is told then | no order puts a xebec there, so words about lying to are never said of her |
| `scud_warning.py` | the warning to shift a lateen, before the wind | carried fault 233 |
| `berths.py` | how far from the mark a hull is laid up at each port | a figure gone stale: below |
| `two_trees.py` | any of these on two builds, and which roads differ | |

The page, `tools/measuring/README.md`, says how to run a road, how another builder runs the same one, and three ways these scripts have misled me.

## The lead's conditions

- **They only read and print.** Nothing is written but by `two_trees.py --out FOLDER`.
- **Linted with the rest:** `ruff check .` and `ruff format --check .` at the pinned 0.15.8, clean.
- **Each has a small test in the fast tier,** run on a small road, its printing read. Twenty-five cases in about 20 seconds on one worker, the longest about five, most of that the chart's one load.
- **No path of any machine, and no save,** in them or beside them.

## Carried fault 233: the roads that show it

| Road | On this branch |
|---|---|
| `python tools/measuring/scud_warning.py xebec --seed 2 --gusts 0.3 --knots 45` | 1,067 warnings in the hour, one every 3 s; the wind crosses her stern 358 times after `scud`; the most strain 2.27 times the rating, and that is the mast and yard "bending like whips"; the first warning, the mild one, is at 1.26. `shift the foresail` is refused: "The foresail lies to leeward of its mast already." |
| the same, `--knots 40` | 630, one every 4 s. The shift is taken, and 9 come in the hour after |
| `... xebec --seed 7 --knots 45` | none: in a steady wind she runs with it 165 degrees off |

`steer two points to starboard` ends it on both. The words are `_pressed_words` in `freesail/physics/strain.py`.

## Proved against what the scratch scripts found

| Road | Then | Now, by this folder |
|---|---|---|
| `midwork.py`, xebec 35 knots; merchant xebec 45, seed 2; the builds before and after 21d38e8c | 25 and 26 lines differ | 25 and 26 |
| `astray.py`, the same two builds | xebec the same, brig differs | the same |
| `midserve.py`, merchant xebec 45 knots, seed 2 | one road of all fails, `wear ship`, her fore yard carried away | 73 of 74 served, and it is that one; no refused `tack ship` on this road |
| `midserve.py`, xebec 35 knots | all served | 76 of 76 |
| `scud_warning.py` | 1,067, 630, none | the same |

## The reader's findings, and what was done

| Finding | Done |
|---|---|
| **M1.** `midserve.py` passed over "'wear ship' brings her round" | The verb is known, and four more the game uses (braces, trims, gives, serves). **Whatever a refusal quotes that was not tried is printed at the end with its clause,** by `midserve.py` and `astray.py` |
| **M2.** The tests passed while scripts printed wrong figures | Each script's figures are held to the same road sailed by hand in the test, or to a log made up there. The table below |
| **S1.** A second checkout is measured with the first one's game | A script that finds another folder's game stops and says so. The page says how to set `PYTHONPATH` |
| **S2.** `two_trees.py` says "the same" when its script lies beside a game | Such a script is refused |
| **S3.** The worst strain stood beside the first warning's words | The first warning is printed, and the worst with its own words |
| **S4.** `--beside X` took X from the count | A road that a refusal names is counted, whatever is beside it |
| Mays 1 to 5 | Files kept by `--out` are numbered; a road that cannot be read ends it before anything is sailed; what is kept of a road not whole says so; the page has the times, and whole commands with the control named |

**The reader's eighteen faults, planted again one at a time.** "Then" is the reader's finding at 2245032e.

| Planted | Then | Now, and by which test (`test_...`) |
|---|---|---|
| the road measures nothing | caught | caught: `midwork_gives_each_order_with_the_sail_still_coming_in`, and 5 more |
| `--out` writes in the parent of its folder | caught | caught: `two_trees_tells_what_differs_from_the_same_and_leaves_both_trees_alone`, and 1 more |
| every order given to one world, not to copies | caught | caught: `midwork_gives_each_order_with_the_sail_still_coming_in` |
| way unsigned | caught | caught: `the_road_is_what_it_says_at_the_second_the_order_is_given`, and 1 more |
| the tree not put on PYTHONPATH | caught | caught: `two_trees_tells_what_differs_from_the_same_and_leaves_both_trees_alone` |
| a stray file left in the new tree | **missed** | caught: `two_trees_tells_what_differs_from_the_same_and_leaves_both_trees_alone` |
| a run cut off by the limit called whole | **missed** | caught: `two_trees_never_calls_a_road_the_same_that_was_not_sailed_whole` |
| the berths' metres doubled | **missed** | caught: `berths_says_who_is_moved_and_how_far` |
| crossings of her stern always 0 | **missed** | caught: `scud_warning_sums_up_a_log_made_up` |
| gaps ten times too long | **missed** | caught: `scud_warning_sums_up_a_log_made_up` |
| the most strain always 0 | **missed** | caught: `scud_warning_sums_up_a_log_made_up` |
| `scud_warning`: the gale never comes on | **missed** | caught: `scud_warning_sails_the_road_and_tries_its_orders_from_the_first_warning` |
| a tried order's count takes in what was said before it | **missed** | caught: `scud_warning_sails_the_road_and_tries_its_orders_from_the_first_warning` |
| orders tried from the hour's end | **missed** | caught: `scud_warning_sails_the_road_and_tries_its_orders_from_the_first_warning` |
| `astray`: the gale never comes on in the copies | **missed** | caught: `astray_tells_a_ship_on_record_as_hove_to_from_one_that_never_is` |
| `astray`: the orders a refusal names never followed | **missed** | caught: `astray_follows_each_order_its_refusals_name` |
| every road ending in `scud` serves | **missed** | caught: `midserve_counts_every_road_named_and_those_that_do_not_serve` |
| way in metres a second, called knots | **missed** | caught: `midwork_gives_each_order_with_the_sail_still_coming_in`, and 3 more |

**Mine, twenty-seven:** all caught, one only at the second asking: the apostrophe of "the mainsail's place" read as an order's quote, for which a case was added. Among them each mend above: the verb not known, what is not read not printed, another checkout's game sailed, a script beside a game taken, the worst strain beside the first warning's words, `--beside` out of the count, two roads in one file, and a road not whole kept without a word.

## Found by the mended script: a line of X-9's that does not serve

**A must for X-9's line, I think; it is not mine to mend.** The xebecs' twelve roads were sailed again on the trunk at 4c87ac4f (both files, 20, 35 and 45 knots, steady at seed 7 and in gusts at seed 2): 942 roads named, 932 served, nothing quoted and not tried.

- **One of the ten is known:** the trader in 45 knots at seed 2, whose fore yard carries away as she wears.
- **The other nine are one line,** "She has not way enough on her to stay ...; 'wear ship' brings her round", said of `tack ship` (`Runner._wear_serves`, 786660e1). It is named alone on 15 roads and fails on 9: every one where her fore lateen is coming in and another stands abaft it.
- **The state:** both xebecs, brought head to wind and gathering way again, 3 to 60 s into `take in the foresail`. The King's in 45 knots, seed 7, under her fore and mizen, 3 s in:

| Order | 5 minutes on | 15 | 25 |
|---|---|---|---|
| none | 91 off, -0.2 kn | 89, -1.0 | 77, -1.1 |
| `wear ship`, as `tack ship`'s refusal says | 68 off, +6.7 | 79, 0.0 | 68, -0.1 |
| `take in the mizen`, then `scud`, as `box her off`'s refusal says at the same second | 165 off, +8.8 | 165, +8.8 | 165, +8.8 |

- **The cause, by reading:** `_wear_serves` asks whether she has whole lateens, headway, and the wear's own conditions. It doesn't ask what will stand when the hands are done, as `out_of_irons` does since 21d38e8c (`scripts.left_standing`).
- **The nine roads,** each a command after `python tools/measuring/midserve.py`, five to ten seconds each. The failure is the line "brought head to wind, ... | N s into 'take in the foresail'"; the other roads each names serve. Mended, each should end with nothing under "not:".

| Road | How she lies 25 minutes after `wear ship` |
|---|---|
| `merchant-xebec --knots 20 --seed 2 --gusts 0.3 --state "take in the mainsail" --waits 60 --orders "tack ship"` | 64 off, -1.3 kn |
| `merchant-xebec --knots 20 --seed 7 --state "take in the mainsail" --waits 60 --orders "tack ship"` | 65 off, -1.3 kn |
| `merchant-xebec --knots 35 --seed 2 --gusts 0.3 --state "" --waits 20 --orders "tack ship"` | 56 off, -1.5 kn |
| `merchant-xebec --knots 45 --seed 7 --state "take in the mainsail" --waits 3 --orders "tack ship"` | 72 off, -1.0 kn |
| `xebec --knots 20 --seed 2 --gusts 0.3 --state "take in the mainsail" --waits 60 --orders "tack ship"` | 65 off, -1.3 kn |
| `xebec --knots 20 --seed 7 --state "take in the mainsail" --waits 60 --orders "tack ship"` | 65 off, -1.3 kn |
| `xebec --knots 35 --seed 2 --gusts 0.3 --state "" --waits 20 --orders "tack ship"` | 56 off, -1.5 kn |
| `xebec --knots 45 --seed 2 --gusts 0.3 --state "take in the mainsail" --waits 3 --orders "tack ship"` | 78 off, -0.9 kn |
| `xebec --knots 45 --seed 7 --state "take in the mainsail" --waits 3 --orders "tack ship"` | 68 off, -0.9 kn |

- **It is no fault of the count in the xebec's report,** 926 of 927 (§53.5): that was on 86ee9118, and this line came after it.

## Left out, and why

- **The anchoring's** (fault 185, the dragging orders, the gap): the fault is mended and `tests/test_anchor.py` holds it, case by case.
- **The gale day by the hour, the trader's first hour, the wear's sternway:** each answered one question, and its answer is in her report (§15.3, §15.4).
- **What told the frigate from the xebecs at the words' last commit:** its cases are the follow-up's own tests now.
- **A comparer of two junit files,** test by test: it measures runs of the suite and no ship. If it is wanted it belongs beside `tools/test_census.py`, which doesn't have it.
- **The rest, some sixty,** were looks at one figure while she was built. They go with this session's machine.

## Found while proving it, and not changed

**Three figures in a comment of `tests/test_laid_afloat.py` are stale,** all at Dartmouth, with the western Channel's new heights. What the test holds, who is moved and where, still stands, and it passes.

| Hull | In the comment | Now, by `berths.py` |
|---|---|---|
| the two xebecs | 667 m from the mark | 638 |
| the polacre | 654 | 636 |
| the polacre of war | 643 | 627 |

Morlaix, Lisbon and Oporto are as written, and so are the tartane's two ports. It is a comment's line to mend, when that file is next open.

## Runs

| What | Outcome |
|---|---|
| `tests/test_measuring.py` | 25 passed, none skipped |
| with it `test_conftest_lists.py`, `test_downloads.py`, `test_pins.py`, `test_browser_skips.py` | 56 passed, none skipped |
| `test_chart_tools.py` and `test_laid_afloat.py`, at 2245032e | passed among 114; nothing they read has changed since |
| the push check | runs on this branch's push; not waited for |
