**PASS WITH FINDINGS**: on dee76b69 (`claude/charts`) my six shoulds are answered or left with a reason. Every cell of the chart that moved belongs to something the report names, and nothing found is a must. Two sentences of the report claim more than is so, and one new thing has no test.

This is the reading of dee76b69 against 3b0bed66. The reading of 3b0bed66 that had this file's name is kept whole beside it: `VERDICT-2-of-3b0bed66.md`. OBSERVED: I ran it. READ: from the diff, the tests or the report. INFERRED: neither.

# MUST

None.

# SHOULD (3)

**B1. "All eighteen are caught. Nothing of A2 is left" is not so: one is not caught.** Report, line 4995. I put my seventeen breakages in again. Sixteen are caught. The one left: `write_manifest` taking the tiles of *other* regions back into the manifest without reading them (`tools/build_charts.py`, the call of `seal_kept` for the regions kept). It passes `test_chart_build`, the tools' and waters' rule tests, `test_islands` and the recipe and manifest tests of `test_chart` (OBSERVED). It is where the first verdict's S3 is cured: that call is what stops a damaged tile of Biscay being recorded as sound when the Channel is built. `test_chart_build` writes its own manifest and never comes to that line; 7-1019 tests the helper by itself. *Least mend*: in 7-1019b, one kept region with a changed tile, and `write_manifest` refused.

**B2. The word `also` has no test.** `freesail/world/chart.py`, `Feature.also` and `find_feature`. It works: "the English Castle" and "the Great English Castle" find the right islet (OBSERVED). Taken out, nothing that names it would fail: no test asks a feature by such a name (searched). Nor does the build say so when an `also` name is already another feature's; it is passed over in silence (READ), and an order would go to the other place. *Least mend*: one test of three lines, that the name is found and that another feature's own name is never taken; and a line in the guide.

**B3. Two sets of moved figures are not old beside new.**
- `tests/test_chart_waters.py`, `LAND_CELLS`: Scilly 172,725 → 174,831 and Roscoff 426,801 → 426,897. They are replaced with no word in the test, and I found neither figure in the report. The cause is the chart's: Annet, Nornour, Round Island and Peninnis Head; the English Castle and the Pierre Blanche.
- The report's table of the marks' ground (7-1000) leaves out `grand-chateau-aux-anglois-far`, 3 cells at three seconds. The test and the manifest have 28 entries, the table 27. The mark itself is told elsewhere in the report.

# MAY (5)

1. **Thirty-eight cells of the Cattewater still stand at three fathoms.** The report says "the mouth has its four and five fathoms". Of the 461 cells it counts, 423 were mended. The other 38, about 50.3627 N 4.1324 W, lie where Sutton Pool's own *channel* crosses the river's, and there the pool's figure still wins (4.7 m where the river's sounding gives 8.3). Truth 7-1017c steps over places where two ways meet, so it does not say so. Harmless; the sentence should say it, or the deeper of two channels should stand (OBSERVED).
2. **At the coarser cells the 45 m opening does nothing.** `marks_ground.body` at level 2: the disk is narrower than one cell, so it is one cell (OBSERVED). A roof or a wood there would be taken as ground. For the islets named it does not matter; for a town's shore later it would. The tool's words should say so.
3. **Two of my new breakages of the coarse ground pass**: `--no-ground` still laying it at level 2, and an islet looked for in one tile only. The first would, I think, stop the next derivation loudly (INFERRED).
4. **A modern name rests on a list not named**: the Roche Piguet's "Ar Pigued ... from the Breton heritage inventory's list", with no page or day, and I found no note of it among the sources. The Pierre Blanche's modern name says honestly "from memory, UNVERIFIED".
5. **`bed_mask` on a block of one row** is left, as the report says. It did not arise in anything I ran.

# What you asked

## 1. A1 to A6

| | answer | how I know |
|---|---|---|
| **A1**, rivers' soundings unseen | **answered whole**, and it found a real fault in the Cattewater | 7-1017c, d and 7-1018j pass; all 96 soundings are read by some cell, none left out; my two breakages (the sign, the unit) are caught |
| **A2**, the parts' joining untested | **answered but for one** (B1) | `test_chart_build.py` passes in 14 s on the loaded machine; sixteen of seventeen caught |
| **A3**, guards over channel-west alone | **left, with its reason** in the guide, as I asked | read, `docs/dev/ChartBlocks.md` line 426 |
| **A4**, the Dart | **answered**: cut, and the 25th water | 7-1011 for the Dart passes; 52 coarse cells moved under its way and no others. Its five fathoms are a judgement, and it says so |
| **A5**, the one list | **answered** | read: the Archive, Collins's scan, the Rumsey scans, EPSG, eOceanic and Puertos del Estado each have a row with what rests on it. Collins, Bellin, Faden, White and Imray are named in the credits by work and year |
| **A6**, "the encyclopaedia" | **answered** | both marks name the article, the site and two days. I did not open the pages |

## 2. Does each new truth fail when what it guards is taken out?

| truth | |
|---|---|
| 7-1017d, 7-1016b, 7-1087, 7-1087b | each carries its own plant or its contrary case (READ; 7-1017d, 7-1087 and b run and passed) |
| 7-1017c | failed on the Cattewater as the builder says; now reads every sounding |
| 7-1018h, the model's checksum | yes, tried |
| 7-1018j | READ: it would fail on the unit and the sign. In my tries 7-1088 failed first |
| 7-1014d, a bank in another's channel | yes, tried |
| 7-1088, b; 7-1089, b | yes, tried: the table below |
| 7-1016c, Bas's four marks | READ: it asks each grid by itself, so it fails if any one loses a mark |
| 7-1087c, no way round by the Lizard | READ: a band of 170 to 184 miles, where the long way is 190 |
| 7-1016, the ships through Bas | not run: the play's |
| the audit's check (g) | yes: 7-1087 drowns the Castle and it is found |

| what I broke | caught by |
|---|---|
| a way's sign; a way's unit; ways never laid; ways after the ground; fill not raised; least depth without the sheets; a shared tile sealed early | 7-1088 |
| no stop for ground in no harbour | 7-1088b |
| a shore over the patches; water shut in left; a bed not joined; a bed of 4 km; water at the datum; an outline ignored | 7-1089 |
| a damaged depth tile under the ground tool | 7-1089b |
| a land-model tile of other bytes | 7-1018h |
| **other regions' tiles not read** | **NOT CAUGHT** (B1) |
| *new:* a bank laid in an earlier channel | 7-1014d |
| *new:* coarse ground never laid | 7-1088 |
| *new:* no stop for coarse ground in no tile | 7-1088b |
| *new:* `--no-ground` laying coarse ground; an islet sought in one tile | **NOT CAUGHT** (MAY 3) |

## 3. The moved figures

Yes, but for B3. The heights' figures moved since 3b0bed66 all stand in the report as trunk, 3b0bed66 and now. I set the diff of `tests/test_heights.py` against its tables: the two layers' bytes and count, two ports, Bloscon's ring, and thirteen tiles, all there. Their cause is the chart's: thirteen height tiles moved, and all lie by the new ground. `tests/test_chart_audit.py` changes no figure. The two places in `tests/test_captains.py` are old beside new, with the chart's cause (the isle of Sein now land; a mark a cable off its old place); I read them and did not run them. "No pinned day moves" is the builder's word: I sailed none.

## 4. Unsaid, or said and not done?

**Nothing in the chart is unsaid** (OBSERVED). All 2,501 regional tile records match the disk. 34 tiles moved since 3b0bed66, all channel-west's: 21 of depths and 13 of heights. I took every depth cell that moved and asked what it lies under. **None lies under nothing**: sixteen entries of marks' ground, the Taureau's and the Pierre Blanche's patches, the Dart's way, and the Cattewater. Five of the 21 moved in their distances alone. The features are 227. The manifest's `build_hash`, its credits and its record of the sheets are what the files give today, which was not so at the first reading.

**Said and not wholly done**: B1's sentence and MAY 1's.

## 5. The audit's known list

125 entries. The eight new ones are all of the new check (g). I ran that check over the whole chart: 33 findings, every one on the list and none beyond it.
- **None hides a new fault.** The Eddystone and the Longships could always be sailed over; the reason they stay is written, and truths 7-1087b and c hold it. The five of the western Mediterranean are old ground found by a new question.
- **Béniguet is the one that is plainly wrong and known**: a mark 6 km from its island. It is there by your ruling, with its reason and its cure. I would not keep it past the gate.
- The check asks nothing of regions without heights, and it reads the finest grid only. The report says the first, and lists the marks low from afar.

## 6. Is the build more brittle?

A little less, on the whole.
- **Better**: two new stops (coarse ground in no tile; a damaged tile under the ground tool), and the hash true to its files.
- **To know**: a river's bank yields only to channels laid *before* it, and channels overwrite one another, so the order of the ways in a file now matters (MAY 1 is that). The coarse ground is a second list to derive, and a harbour's mark wants an entry in each grid to be seen from afar; twelve have it in one alone, as the report lists.
- `test_chart_build.py` works in a folder of its own and loads its own copies of the tools. After my runs no file of my tree had changed.

# Not run, and not checked

- Not run, by your word: the full build, the audit's full sweep, whole test files. Not run by my choice: `test_heights`, `test_captains`, `test_ports`, the pinned days, the passages, the sailings through Bas.
- What I ran: `test_chart_build` whole (4 passed); thirty chosen tests of the tools and the waters (30 passed); nineteen of the manifest and the tiles, with B1's breakage in; check (g); my own two readings of the tiles. One process at a time, at low priority.
- No sheet, page or land model was opened. That the tools make these tiles from the grids is the builder's word.
- The trunk's own changes that came in by the merges (the credits, the door, the harbour's page) are not mine, and I did not read them.

Scripts and outputs are in `v3/`. My copy of the tree is removed; it was not a worktree, and nothing was committed or changed.
