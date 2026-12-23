**PASS WITH FINDINGS**: 3975737a as staged at 78e9c01d, tools and data side. The earlier verdict's findings are mended, the built data is what the records say, and the two pilots' new words are true of the chart. One join of the new name check has no test, and the check looks one way only.

OBSERVED: I ran or counted it. READ: from the diff or files. INFERRED: neither.

# MUST

None.

# SHOULD (2)

**S1. The new check of other names is tested by its helper, not by its join: B1's shape again.** `check_region` gathers the other regions' features into `every` for `names_taken`. I took that gathering out, so that only the block's own region is compared; 7-1090b still passed (OBSERVED). *Least mend*: one case through `check_region` with a second region that holds the name.

**S2. The check looks one way.** It tests the `also` names of the block being checked against everybody. A new block whose feature's *own* name is already an `also` in another region is passed (OBSERVED: `names_taken` answers nothing). The guide says "in any region (refused too)", which is more than is held; the order would go to the new feature without a word. *Least mend*: test every region's `also` names, or correct the guide. Today there is no clash in any of the 24 feature files (OBSERVED).

# MAY (3)

1. Taking a feature's modern name out of the comparison is not caught by 7-1090b (OBSERVED).
2. The new bearings in the marks' `says` (087, 109, 040, 086, 270, 120, 140, 195) stand beside `source` lines naming Bellin and Faden. The report and test say plainly that they are this package's own; the feature file does not.
3. Morlaix's quays still carry "-1.5 fathoms, dries", where the chart as built has 42 m of hill. The new comment says so; it waits for the river's step.

# What was asked

**1. B1 to B3: all mended.**

| fault planted in a copy | caught by |
|---|---|
| B1: kept regions' tiles not read | 7-1019d [regions] |
| B1: corridors' tiles not read | 7-1019d [corridors] |
| B2: `also` not looked up; `also` before own names | 7-1090, each |
| B2: a clash let by | 7-1090b |

B3: the old land counts for Scilly and Roscoff now stand beside the new, with causes, in the test and report; the castle seen from afar is in the table (READ).

**2. The 38 cells: water before and after, now 8.3 m, not 4.7 (OBSERVED, by my own reading of old and new tiles).** Exactly 38 half-second cells moved (50.3627 to 50.3633 N, 4.1319 to 4.1334 W), and two 3-second cells, all by the same step. No distance, mask or other field in the two tiles moved, and no other tile file changed. By the tool's own ways, the Cattewater's and Sutton Pool's channels cross with unlike soundings in those 38 and 2 cells alone, and nowhere else in the region do two channels disagree.

*The days into Plymouth*: `dispatches-falmouth`, 14 hours at seed 7 to the Sound, on the old chart data and on the new: the same 1,034 lines and digest (OBSERVED). The schooner's day I did not sail.

**3. The new truths.** 7-1014e holds that the deeper channel stands in either order of the file. It fails if the later stands, the first stands, or the shoaler stands. 7-1019d and 7-1090/b: above. 7-1092, the refusal by any name, fails with `also` untried and with neighbours offered by the words said. All OBSERVED.

**4. The build.** Not run: the fetched grids are not on this machine, and I may not fetch them. The same bytes twice: not shown by me. Instead (OBSERVED): all 2,630 tile records of the manifest match a file on disk by name, bytes and SHA-256, the two changed tiles among them; and the `build_hash`, worked again from the tool, the hand files and the fetch checksums, is the manifest's (829adddc73520b44). The change to `marks_ground.py` is words alone (READ).

**5. The pilots' words, against the built chart (OBSERVED, by the project's reader).**
- *Brest*: 3.90 m at the mooring, and 3.9 m all along the river above it; 1.4 m at the mouth. At mean low water of springs (1.34 m) a frigate (4.6 m) has 0.6 m under her and a 74 (6.46 m) wants 1.2 m. "A frigate lies afloat and a ship of the line takes the mud" is true. At June 1805's lowest (0.95 m) she has 0.25 m. The bay's anchorage has 21 m.
- *Morlaix*: the quays stand at 42 m and the shore place at 38 m. The last ground under the highest tide is near 48.61 N, about two miles below. "No ship goes up to them" is true, and so is the comment. The river's anchorage has 8.0 m at the datum. "Six or seven fathoms" is Faden's and older than this step: 4.4 at the mark itself at the datum, six and more within half a mile.

**6. `navigation.py`: as said, and no more.** Only the words of a refusal can change: every path touched ends in one, and a mark said by its own name takes the same road as before (READ). One feature in the whole chart has `also` names, so only the English Castle, out of sight, is affected. For the pinned days: I put back Brest's old words alone, all else as staged, and the three days gave their old digests exactly (0c86f0aa..., bcfb79de..., 02543229...); with the new words all three pass (OBSERVED).

**7. Sources.** No figure from a new source (READ). The bearings are the package's own. The Roche Piguet's modern name was there before; it now says honestly that it is UNVERIFIED, a caption told by a search, the dossier not opened.

# What I ran

- `test_chart_tools`, `test_chart_waters`, `test_reckoning`, whole and slow: 179 passed.
- The three pinned days: 3 passed as staged; 3 failed, as they should, with the old words.
- Twelve breakages, one at a time: ten caught, two not (S1, MAY 1).
- `dispatches-falmouth` twice, and my own readings of tiles, manifest, ground and tide.

# Not checked

The build itself; the other pinned days; the schooner's day into Plymouth; the ships, ports, captains and credits files; anything on Windows; the sheets themselves. Of the channel of Bas I ran the truths and judged nothing. My copies are removed; nothing was changed or pushed.

# The commit on top, cfbb125d

**PASS.** Read on the stage 7e7feeaa (tree bbf8a4de), in a copy of my own. **MUST: none. SHOULD: none. MAY: one.**

**MAY.** The new bearing going west trades one danger for another, and only the report says so. By the chart as built (OBSERVED), the Isle Verte on 272 passes 277 m from the Roche Piguet's point, where 270 passed 233; but just before the turn (3.9766 W) it crosses a bank that dries 1.2 m, where on 270 it dries 0.4. That fits the report's own figures: a frigate's 1.43 m at a neap for 2.09, and a 74 now striking there for 0.18 m before. The report says a 74 has not the water at a neap. The trade is a fair one at a spring; it is the other reader's to judge in play.

**1. S1 and S2: both mended (OBSERVED).** Planted one at a time, all caught by 7-1090b:

| breakage | |
|---|---|
| the gathering of other regions taken out of `check_region` (my first) | caught |
| the check looking one way, a new block's own name being another's `also` (my second) | caught |
| the other way round: only other regions' `also` looked at | caught |
| the clash found and not refused | caught |
| two other regions' clash stopping this block | caught |
| modern names left out (my earlier MAY) | caught |

7-1016h also catches its fault: with the old figure asked, the 74 has 0.64 m and the truth fails.

**2. Nothing standing is refused (OBSERVED).** All 24 feature files, each taken as the block: no name shared. `check_region`'s own line says "none shared" for every one. Only the English Castle has `also` names today. The guide's sentence now says what is held.

**3. The data (OBSERVED).** All 2,630 tile records match the disk in bytes and SHA-256. The build hash worked again from the files is the manifest's, 3ab76ab22709981e. In `data/charts/`, between bb6ca9dc and cfbb125d, two files moved: `features/channel-west.yaml` (five lines: four `source`, one `says`) and `manifest.yaml` (two lines: `build_hash`, and `built`, the day, which the claim leaves out). The folders of tiles, heights, coast, ground, overrides and works are the same git trees at bb6ca9dc, at cfbb125d and on the stage.

**4. `tools/build_charts.py` (READ).** Its changed lines are the names check, its words and one line of the build's printed report. None touches a tile, so the bytes written should be the same (INFERRED). I still could not run the build: the fetched grids are not on this machine.

**5. The changed lines.** *Morlaix*: the figure is kept and marked as the period's; "forty metres of hill" is true (42 m there). "No ship reaches them" is true of the ground; that her boat goes to the quays I did not try. *The feature file*: 272 lies between the two rocks as built (the Isle Verte bears 259 from the one and 279 from the other). The four sources now say that the bearings are the package's own: my earlier MAY, answered.

**6. The three pinned days: unmoved (OBSERVED).** 3 passed on the stage, at the three digests claimed; the commit does not touch the file that holds them.

**What I ran**: seven breakages, all caught; the truths 7-1014, 7-1016, 7-1017, 7-1019 and 7-1090 with their slow cases, 54 passed; the pinned days, 3 passed; my own readings of manifest, names and ground.

**Not checked**: the build; the other pinned days; the Plymouth days again; the report's table of depths at Bas beyond the truths; Windows. My copies are removed; nothing was changed or pushed.
