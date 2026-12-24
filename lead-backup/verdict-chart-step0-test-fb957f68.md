PASS WITH FINDINGS

# Step 0: the test of the harbours' rule in its place in the build (fb957f68)

Read at the stage's head 7afeecb5 (tree 48ab659c). No must, no should, one may. My should on step 0 is answered.
The stage was not changed; plants were made in my own copy.

## Finding

**MAY. The new docstring cites the wrong fault.** READ. `tests/test_chart_build.py`, line 14, says "(carried fault 287)". In
`docs/dev/CarriedForward-M7.md`, 287 is the captain who shapes a course over a rock and stands on. I found no entry there for this
test's want. Take the words out, or cite the report.

## a. My three plants again (TRIED)

Each was run on the file as it was before the commit, and as it is now.

| planted in `tools/build_charts.py` | old file | new file | where 7-1108 stops |
|---|---|---|---|
| the rivers cut before the rule | 4 passed | 1 failed, 4 passed | the river's depth along its line: 2.02 m out over the land |
| level 2 never given the harbours | 4 passed | 1 failed, 4 passed | the marks' ground from afar: still sea, 16.1 m out |
| the neighbour's patch not handed over | 4 passed | 1 failed, 4 passed | the neighbour's hill: still the 5.5 m fill, not 7 m |

Each is caught by 7-1108 alone, at the line meant for it. Two more of mine are caught the same way: the rule put after the
rivers and the marks' ground, and the neighbour's patch given without the region's own.
One other passes: a region's own tiles read as if a neighbour's. By then they are written afresh and hold the same ground, so I
count it no fault. The builder's four further plants I did NOT try.

## b. Is anything given up

**No.** The line removed is the fixture's record of the neighbour's tile, rewritten with the same name and with its corner and harbour
added. Of the build's code, only `harbours_elsewhere` reads those from another region, and it runs only under the switch; no older test sets
that. The reading of what another region lists goes by the tile's name alone, which stands (READ). TRIED: with that reading broken, 7-1088
fails at the same assertion in the old file and in the new. No older test's body is touched.

## c. The tier

Fast, and rightly: 2.1 s against the threshold of 5 s, so it needs no entry in `tests/conftest.py`. The file has no rows in
`tests/timings.csv`, its older tests neither.

## d. The merge 9a53d5db (TRIED)

- One file changed on both sides: `tests/test_known_truths.py`, as the builder says. Merging the two parents again gives the same tree.
- The joined file is whole: 593 tests on either side and in the join, none lost, none added, none doubled, no conflict mark. Each
  function is one side's own. The step's lines (three digests and their comments) and the trunk's lines are all there. The
  stage's head has the same.
- Numbers: neither side added a truth to this file, and no number new in step 0 (7-1093 to 7-1096b, 7-1108) is used twice in the tests.
  85 older numbers are borne by more than one test, the same count at the merge and the head. That is the file's old way.

## e. Anything else

Nothing I would not merge.

## What ran

- `python3 -m pytest -p no:cacheprovider --durations=8 -n 2 tests/test_chart_build.py tests/test_chart_tools.py`:
  **32 passed in 46.22 s, exit 0**. All 5 of `test_chart_build.py`, 27 of `test_chart_tools.py`.
- Seven plants, each on the old and the new `test_chart_build.py`: exit 1 where a failure is named above, exit 0 otherwise.

**Not checked:** the lint, the whole suite, the merged digests by sailing them, and the later commit that is to carry mays 1 and 4.
