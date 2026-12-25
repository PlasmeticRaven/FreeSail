# Report: the measuring scripts (package 90, the xebec's builder, 25 December 2026)

**Ready to be read.** A folder, `tools/measuring/`, of six scripts, what they share and a page; one test file, `tests/test_measuring.py`. Built from the trunk at 4c87ac4f, by the lead's nudge 513, point 3. It touches no other file: no code of the game, no data, no test that was there.

## What is in it

| Script | What it measures | What it found |
|---|---|---|
| `midwork.py` | orders given while a sail is still coming in, and every line said | 299 tellings of the xebecs moved by the words' 21d38e8c, where thirty roads that waited for the hands showed none |
| `midserve.py` | whether the orders a refusal names serve her, in those same states | the old `wear ship` left her going astern; 926 of 927 roads named now served |
| `astray.py` | whether an order to lie to puts her on record as hove to, and what she is told then | no order puts a xebec there, so words about lying to are never said of her |
| `scud_warning.py` | the warning to shift a lateen, before the wind | carried fault 233 |
| `berths.py` | how far from the mark a hull is laid up at each port | a figure gone stale: below |
| `two_trees.py` | any of these on two builds, and which roads differ | |

The page, `tools/measuring/README.md`, says how to run a road, how another builder runs the same one, and three ways these scripts have misled me.

## The lead's conditions

- **They only read and print.** Nothing is written but by `two_trees.py --out FOLDER`.
- **Linted with the rest:** `ruff check .` and `ruff format --check .` at the pinned 0.15.8, clean.
- **Each has a small test in the fast tier,** run on a small road, its printing read. Fifteen cases in 15 to 19 seconds on one worker, the longest about five, most of that the chart's one load.
- **No path of any machine, and no save,** in them or beside them.

## Carried fault 233: the roads that show it

| Road | On this branch |
|---|---|
| `python tools/measuring/scud_warning.py xebec --seed 2 --gusts 0.3 --knots 45` | 1,067 warnings in the hour, one every 3 s; the wind crosses her stern 358 times after `scud`; 2.27 times the yard's rating. `shift the foresail` is refused: "The foresail lies to leeward of its mast already." |
| the same, `--knots 40` | 630, one every 4 s. The shift is taken, and 9 come in the hour after |
| `... xebec --seed 7 --knots 45` | none: in a steady wind she runs with it 165 degrees off |

`steer two points to starboard` ends it on both. The words are `_pressed_words` in `freesail/physics/strain.py`.

## Proved against what the scratch scripts found

| Road | Then | Now, by this folder |
|---|---|---|
| `midwork.py`, xebec 35 knots; merchant xebec 45, seed 2; the builds before and after 21d38e8c | 25 and 26 lines differ | 25 and 26 |
| `astray.py`, the same two builds | xebec the same, brig differs | the same |
| `midserve.py`, merchant xebec 45 knots, seed 2 | one road of all fails, `wear ship`, her fore yard carried away | 73 of 74 served, and it is that one |
| `midserve.py`, xebec 35 knots | all served | 58 of 58 |
| `scud_warning.py` | 1,067, 630, none | the same |

**The tests can fail.** Eighteen faults planted one at a time are all caught: among them the hands let finish before the order, a refused state passed over, every road said to serve, a failed run compared, both runs made in one tree. Four were missed at first, and the tests were mended for them; a fifth miss showed a guard that nothing needed, and it is out.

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
| `tests/test_measuring.py` | 15 passed |
| with it `test_conftest_lists.py`, `test_downloads.py`, `test_pins.py`, `test_browser_skips.py`, `test_chart_tools.py`, `test_laid_afloat.py` | 114 passed, none skipped |
| the push check | runs on this branch's push; not waited for |
