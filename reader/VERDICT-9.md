PASS WITH FINDINGS: 135e4704, the four tests of the view in the chart's step 0. No must, one should, three mays.

Each of the four asks the question it asked before. Read at 135e4704 beside the trunk's edcc8e5c, which it merges; Linux, Python 3.13, 4 cores. The step touches no code of the view: `freesail/` has no change. **TRIED** or **READ** is said of each.

## (a) The plants: all four caught, at all three places. TRIED

In copies of my own, in `freesail/api/viewer_coast.py`:

| Planted | `ground_that_covers` [clear of the centre] | [falmouth] | [plymouth] | `raised_in_the_finer_level_alone` |
|---|---|---|---|---|
| `_covers` dropped, so the far cell keeps its height | caught | caught | caught | |
| `_land_of_the_chart` by the level's own cells alone | | | | caught |

What they said:

```
_covers dropped: 4 failed, 10 passed (the three, and test_a_far_cell_keeps_its_height_but_over_ground_that_covers)
  AssertionError: (3000.0, 1.0)
  assert (np.uint8(1), np.float64(6.1)) == (2, 1.6 ± 1.6e-06)      the same at each of the three

_land_of_the_chart by its own cells: 1 failed, 13 passed
  assert 0.0 == 7.1 ± 0.1        Obtained: 0.0   Expected: 7.1 ± 0.1
```

The same `_covers` plant on the trunk failed at the three in the same way, with the chart's own 6.1 and 6.2.

- **Drake's Island is rightly left. TRIED:** at the old place the far heights now hold 20.5 m. At the new one the far grid has 8.6 to 9.6 m of water in the nine cells about it, and no height in the 25, on both charts.

## (b) What the old tests caught and these do not

**The shipped chart holding a far height again.** The new assertion keeps that at the three places only (READ). But another test keeps it nearly everywhere: `test_truth_7_1095b` of the same step, on all of the five harbours' ground.
- TRIED: I put 6.1 m over ground that covers at twelve other places by Falmouth, Plymouth, Scilly and Brest, one at a time, chosen by lot. It found eleven. The twelfth, 50.4446 N 4.1712 W, is a cell that lies only partly on Plymouth's patch, where the rule does not reach.
- So nothing of weight is lost there, and much is gained: before, only three places were asked.

**The rest of the file has lost some of its teeth.** This is the should.

| Planted in the view | Tests that failed on the trunk | Tests that fail now |
|---|---|---|
| `_covers` dropped | 11: the three, seven rivers, and the cell-by-cell test | 4: the three, and the cell-by-cell test |
| only its first half dropped (`under`: ground that lies whole under the tide) | 7: [falmouth], [plymouth], four rivers, and the cell-by-cell test | **2: [falmouth] and [plymouth]** |

- **Why (TRIED):** in the eight blocks of the cell-by-cell test the old chart had 183 far cells whole under the tide, and the new one has **none**. Nor has any block I counted about the five harbours. That test still passes, but no longer tries that half of the rule. The river tests pass now because the chart is right, whatever the view does.
- **[clear of the centre] never caught that half**, on the old chart or the new: a cell of 8 m stands beside it.
- Nothing is uncaught. But that half of the rule is now held by two made cells alone.
- **SHOULD:** put a few far heights back in the cell-by-cell test too, in a chart of its own, and have it assert that it met cells whole under the tide. It asserts `all(covered)` today, which the other half alone satisfies.

## (c) The test's own chart goes by the same road. TRIED

- It is the same class from the same manifest, with the same levels and height layers. Only the shared copy is passed by.
- Before anything is put in, it serves the same coast as the shipped one, figure for figure, by the same calls: `_read_block`, `_covers` and `_land_of_the_chart` six times each, and the near reader nine.
- The height is put into the layer's own kept tile, after the file is read, checked against its record and unpacked. So the case goes in before all of the view's code, and past nothing but the tile's own reading, which other tests hold.
- The shared chart is not touched by it.
- **One difference:** the old far cell had neighbours of its own kind, and the new one stands alone. The view's rule for a cell's neighbours is held by the cell-by-cell test: with it dropped, that test fails (TRIED).

## (d) What else of the view's reads the far grid, with no test that would see this step

1. **The marks as the view serves them.** `test_truth_7_1095` reads the chart's layers and not the coast the page is given. I asked the view itself, from 3 and 5 km, at the highest tide (TRIED):

    | From 3 km | Before | Now |
    |---|---|---|
    | Drake's Island | 6.2 m | 20.5 m |
    | the Star Castle | 6.3 m | 43.4 m |
    | Round Island | 6.3 m | 35.1 m |
    | the castle of Brest | 7.8 m | 35.4 m |

    Of the fifteen marks thirteen rise so, and two are as they were. The step does for the eye what it says. **MAY:** a test of two or three of them through `coast_from`, as the Channel of Bas has for its four.
2. **The page's chart** draws the coast's lines, and `data/charts/coast/channel-west.geojson` moved. I know of no test that looks at how they are drawn. READ.
3. **The edge of a harbour's patch,** where the rule stops and the old far ground goes on. No test looks at the join from afar. READ; I looked at none by eye.

The stand-in for a damaged heights tile reads `_land_of_the_chart` too, and has its own tests.

## Two small mays

- **MAY:** `test_a_river_is_open_water...` still says "The rivers are cut in the chart's finest level alone". That is not so of these harbours now.
- **MAY:** the words over `_land_of_the_chart` and `_covers` in the view's code name Drake's Island and these rivers as faults that stand. They are history now.

## What I ran, and did not

Each by `python -m pytest -p no:cacheprovider --slow`, at 135e4704, all passed:
- `tests/test_coast_in_sight.py`: 50.
- `tests/test_chart_waters.py -k 7_1095`: 20. `tests/test_chart_tools.py -k "7_1093 or 7_1094"`: 2.
- `tests/test_ship_gl_scene.py` and `tests/test_window_and_never_a_hand.py`, the coast's and the window's: 2.

**Not checked:** the whole suite, Windows, the chart's rule, the pins and the days (not mine), the regions without the rule, and the coast drawn on a page to the eye.
