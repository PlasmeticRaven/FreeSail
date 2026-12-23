PASS WITH FINDINGS

# The harbours (step 0): the tools and the build

Read at 8a497065 (tree 5fc2da7e) against its first parent f37fc6d33. No must; one should; five may.
The stage was not changed. All work was in my own copies.

## Findings

**1. SHOULD. No test holds the rule's place in the build itself.** TRIED, three plants in `tools/build_charts.py`, each run on
`test_chart_build.py` with 7-1017, 7-1088, 7-1089, 7-1093 and 7-1094 (24 passed each time, none failed):
- the rivers cut before the rule instead of after it;
- the harbours never handed to level 2, so the rule never runs;
- the neighbour's patch (Dartmouth's) not handed over by the build.

7-1094 works the answer again by its own calls and compares the shipped tiles. So the tiles shipped today are proved. But a
fault put into the build would show only after the region is next rebuilt. The small whole build in `test_chart_build.py` has
no harbour under the switch. One there, with a river across it, would hold all three. It need not hold up the whole run.

**2. MAY. A tie is not spoken of, and gives a height neither side has.** TRIED. Of 36 fine cells split 18 and 18, the tool takes
the mean of the two middle ones: half at 60 m and half 5 m of water gives 27.5 m of land. In the shipped grid about 920 cells
tie between land and water at the datum, some 575 of them coming out land. In about 690 ties the two middle values lie over
5 m apart. No mark or named water suffers by it. The rule should say who wins.

**3. MAY. Two rocks in one coarse cell are counted together.** TRIED on a made patch: one rock of 5 fine cells is lost, two of 5
in the same cell are kept. The report says a piece is judged by its own size. None of the 19 cells kept today is such a pair.

**4. MAY. Cells on a patch's edge are now read by no truth.** TRIED. 3,239 coarse cells have their centre on a patch but do not
lie whole on it. 7-1017 passes them over and 7-1094 does not take them. None lies under a sheet's patch today, so nothing is
lost yet. 7-1017 could pass over only the cells that lie whole.

**5. MAY. The two marks' new places say only "by the land model".** READ. The model (Copernicus GLO-30) is in the manifest's
sources, but the `fix` line does not name it. The `source` lines still cite Imray 1874 and Faden 1793, which name the places
and do not fix them to a few metres.

**6. MAY. The Mount's mark is 67 m from the highest ground in the fine grid.** TRIED. It stands at 37.7 m; the top there is 41.9 m, at
50.1170 N 5.4779 W. It is on its own hill, and "its top" is a little strong.

## a. Built again

**The full build was NOT run.** It wants the fetched sounding grids and land-model tiles, which are not on this machine and which I
may not fetch. So the far heights and the fine heights were not derived again: they are READ, and tested only by the truths.

TRIED: the project's own level build, over the trunk's tiles, with the stage's patches and rule.
- All 73 fine and 80 coarse tiles: ground, distance to shore and patch marks exactly the shipped ones. None differs.
- The one figure I cannot work again is each tile's least depth, taken from the fetched grid. With the shipped figure put in, 136 of
  153 files are the same bytes. The other 17 hold the same data, are untouched by this step, and differ in the file's wrapping only.
- The coast file and the features' index: the same bytes. The build's hash worked again: 27cae244f993dbb1, the manifest's.
- Control: the rule off and the old patches in gives the trunk's tiles, equally exact.

## b. The rule

- Half on the patch: left as it was. 5,119 such cells, none changed (TRIED).
- A tie: finding 2 (TRIED).
- A patch at the chart's edge: taken where it lies under the region; Dartmouth's 86,700 cells are, from the neighbour (TRIED).
- Order: patches, then the rule, then the rivers, then the marks' ground, fixed in the code (READ). The patches taken in
  reverse: no cell parts, and no coarse cell lies on two (TRIED). Among the rivers themselves file order still counts, as before.

## c. What changed (TRIED, every cell)

| | changed | off a harbour's patch |
|---|---|---|
| coarse ground | 218,848 cells in 15 tiles | 0 |
| the other 22 coarse tiles | distance to shore only | - |
| fine ground | 550 cells in 2 tiles | 0 outside the new road |
| far heights | 3,927 cells in 15 tiles | 1, within one coarse cell of a patch |
| fine heights | 604 cells in 5 tiles | 6, within one coarse cell of a patch |

**Nothing changed that the rule, the road or the marks do not account for.** The two marks moved no ground.

## d. The two marks and the false bank

- St Michael's Mount and the Bec de la Chèvre: the `lat_deg`, `lon_deg` and `fix` lines in `features/channel-west.yaml`. Built ground
  at each: 37.7 m and 99.2 m. Findings 5 and 6.
- The bank: the patch "the road's north part, to Bellin's second three brasses" in `overrides/channel-west/roscoff.yaml`. Cited to
  Bellin 1764, his second sounding; the east and west bounds are owned as JUDGEMENT. It reads 3.6 m at both soundings and where the
  lugger struck (TRIED). 328 cells of land go. 84 cells the grid had deeper, to 5.2 m, come UP to the sheet's 3.6. The ground just north
  of the edge still dries. By the owner's measure this is right: the road holds what the sheet gives and no more.

## e. `tools/chart_waters.yaml`

READ. One comment line changed ("his ruling" to "the lead's ruling"). There is no new entry, so none to try.

## f. The truths, old beside new (READ, plants TRIED)

| | old | new |
|---|---|---|
| 7-1017 | each sheet's depths in fine and coarse cells | fine as before; coarse cells on a patch left to 7-1094 |
| land cells, Roscoff | 426,897 | 426,569 (the 328) |
| heights held, Roscoff; Dartmouth | 513,054; 308,827 | 513,056; 308,937 |
| far heights held; bytes | 3,392,661; 4,123,680 | 3,394,349; 4,126,454 |
| fine heights, bytes | 2,248,468 | 2,248,531 |
| tiles by value | - | 20 re-taken |
| the English castle's 3 hand-listed far cells | listed | gone; 7-1095 holds the castle |
| Roscoff's patches | 8 | 9 |
| Beniguet to Morlaix, second mark | 4 48.0 W | 4 47.9 W; the refusal is the same |

New: 7-1093, 7-1094, 7-1095 and b, 7-1096 and b. **No catch is given up that wants the owner's word.** The nearest is 7-1017's coarse
reading. Its cells are read by 7-1094 against the fine ground, which 7-1017 still reads; only finding 4's edge is left.

Plants found: cells part on the patch (7-1093, 7-1094); mean for median (both); Brest's old coarse tile (7-1094, 7-1095); Scilly's
(7-1094, and three marks of 7-1095); the old road (7-1017, 7-1094, 7-1096); the old marks (7-1096b, both). A coarse tile with
only its distances old is passed by the tools' and waters' files (130 passed), as the report owns. `test_chart.py` finds it (1 failed, 75 passed).

## g. The tests

`python3 -m pytest -p no:cacheprovider -o addopts="" -q -n 2 --slow` on `test_laid_afloat`, `test_chart`, `test_chart_tools`,
`test_chart_waters`, `test_chart_audit`, `test_chart_build`, `test_ports`, `test_heights`, `test_captains`:
**511 passed, none failed, none skipped** (1 h 59 min, with two other readers' runs on the machine). No failing output to keep but the plants', named above.

Not read, as asked: the four tests of `test_coast_in_sight.py` and the days' digests.
