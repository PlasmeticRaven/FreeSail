PASS: aabbd977, my should on step 0. No must, no should, one may.

One commit, read by `git diff 1bb84705 aabbd977`; Linux, Python 3.13. All below is **TRIED** unless I say READ. My should is met, and the rivers' test is given back what I had shown it lost.

## The plants

Each in `freesail/api/viewer_coast.py`, with the whole of `tests/test_coast_in_sight.py`; the number of tests that fail:

| Planted | The trunk (7733e3d0) | What I read at the ninth | Now |
|---|---|---|---|
| nothing | 0 of 50 | 0 of 50 | 0 of 53 |
| the first half of `_covers` gone | 7 | 2 | **11** |
| the whole of it gone | 11 | 4 | **12** |
| the second half gone | 5 | 2 | 2 |
| *mine:* the finer ground read one cell off (`_highest_within`) | **0** | not tried | **4** |

- The builder's counts are right, each one. (The first two of the trunk's and of the ninth's are from my ninth reading, by the tests that read the far cells.)
- The last was caught by nothing on the trunk. The filled rivers catch it now.

## What was asked

- **Do they fail if they meet no cell? Yes.** I made the filling do nothing. All eight rivers fail, and the cell-by-cell test, each at its new line ("0", and "(1313, 1639, 0)").
- **What they meet:** 56 to 199 far cells filled on each river, and 16 to 238 whole under the tide in each of the eight blocks, 476 in all.
- **Is the made chart by the game's own road? Yes.** It is the game's own `Chart`, from the shipped manifest and tiles. The heights are put into its kept tile after it is read, and before any of the view's code. The tests then call the view's own functions. No part of the rule is copied.
- **Could they pass with the real rule broken, because their chart differs?** I see no way (READ). Their chart is the shipped one with land added where it had none; every other cell is the shipped one's, and is still asked for.
- **One thing looks both ways, and does no harm.** The filling chooses its cells by `V._highest_within`, which is the view's own. If that reads wrongly, the wrong cells are filled. I tried it, and it is caught (the last row).
- **Is anything the trunk caught still not caught? No.** With the second half gone, four rivers failed on the trunk and none does now; but the cell-by-cell test fails, as it did there, and so does the test of the blocks' edges, which there did not.
    - **MAY:** the rivers' filling is all of ground whole under the tide. A few cells whose middle alone is under it would give the rivers that half back too.

## The three mays of the ninth: all taken

- **The marks' test:** with the trunk's chart put back, all three fail, at 6.2, 6.3 and 7.8 m. On the shipped chart they pass.
- **The words** over the river's test, `_land_of_the_chart` and `_covers` are true now. READ: nothing in `viewer_coast.py` is changed but its docstrings.

## Not checked

The other test files, the whole suite, Windows, the chart's own rule, and the report's new pages.
