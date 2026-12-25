# Package 147: the land's heights, the chart's part — the report

The chart session's report on package 147 (brief: `docs/dev/briefs/Brief-Package147.md`; method:
`docs/design/Method-Coastline-Heights.md`, carried here unchanged from `claude/pkg-90-webgl-pilot`,
where it was committed at 9f72fa7e; its blob da9a94e1). Step 0 first: a ground report, a document alone. Nothing under `data/charts/`
is changed. Every figure is measured on `claude/charts` at 08ebca30 (the trunk 83b4662a merged
in, its tree the trunk's) unless it says otherwise. "(judgement)" marks every choice that is not a
measure or a source.

## Step 0: the ground report (11 December 2026)

### What was used, and where it lies

- **The model's tiles:** fetched into a cache in the session's scratch, outside the repository:
  Cartagena's two and channel-west's sixteen. Nothing downloaded is committed.
- **The reader:** my own, about a hundred lines, with the standard library, `zlib` and numpy. It reads
  only a little-endian classic TIFF holding one band of 32-bit floats, DEFLATE with the
  floating-point predictor (3), in tiles. It requires pixel-is-point and 3,600 rows by 3,600, 2,400 or
  1,800 columns, bounds-checks every offset and count, and refuses anything else. No other tool
  opens a downloaded file.
- **The scratch scripts:** kept beside the cache, not in the repository: the reader, the land census,
  Cartagena, a region rebuilt, the sight lines, the modern works. Step 1 brings the reader into
  `tools/` with its tests.

### 1. The fetch

1. **Reachable from this container,** by plain HTTPS with no sign-in: the bucket
   `copernicus-dem-30m`, its `readme.html` (8,536 bytes) and `tileList.txt` (26,450 tiles).
2. **The tiles under the chart's land:** every level-2 and level-3 tile the manifest lists,
   2,418 tiles, read through the game's own `Tile.load`. A cell is land where its value is at or
   above the datum and not nodata.
   - The land touches **265 one-degree tiles**. All 265 are in GLO-30's list, so GLO-90 is
     needed for none.
   - Their bytes, from each tile's `Content-Length` (nothing downloaded): **6,180,112,685 bytes,
     6.18 GB.**
   - The method listed 200 tiles at 1 to 6 GB by the coast lines; listing by the tiles' land
     gives 65 more.
   - By region, the tiles needed run from 2 (the Salvages) and 3 (Madeira) to 46 for
     mediterranean-west (1.47 GB): its level-2 tiles reach far inland in Spain.
3. **Fetched and checked:**

| Tile | Bytes | SHA-256 |
|---|---|---|
| `Copernicus_DSM_COG_10_N37_00_W002_00_DEM` | 27,713,326 | `8522d92de8e4187b837336c8c8e3bc67282023a73af921d9b2f71a39c93de8af` |
| `Copernicus_DSM_COG_10_N37_00_W001_00_DEM` | 5,020,532 | `cbb955454fd7b1c6d9f7fb775734848a8bcab78f94baeb10410d39ee7561444d` |

   - Their bytes are the pilot's, to the byte.
   - Channel-west's sixteen came to 275 MB. Their names and checksums are in the cache's
     `SHA256SUMS`; step 1's manifest entry records the tiles that step uses.
4. **The narrower tiles north of 50°** (2,400 columns, 1.5″ east and west) read without
   refusal. The rebuild of channel-west below takes heights from both widths.

### 2. Cartagena again, from the chart and the model

**On the pilot's own grid** (cell centres on whole multiples of 3″; 97 rows by 169 columns; land by
the game's `Chart.depth_at` at each centre), with the model's datum and no raise, as the pilot had it.
Every figure the pilot gave is reproduced:

| | The pilot's | Here |
|---|---|---|
| Cells, land and sea | 16,393; 9,372 and 7,021 | 16,393; 9,372 and 7,021 |
| The highest 3″ cell (the mean of nine, rounded half up) | 474 m | **474 m** |
| The highest 1″ sample in the box | 483.0 m | 483.0 m |
| Cells where the chart and the model disagree | 496: 205 chart-sea that are model-land, 291 chart-land at the model's sea | **496: 205 and 291** |
| The highest of the 205 | "up to 79 m" | 78.8 m (the mean of nine; the centre's single sample reads 83.1 m) |
| Galeras's highest within 100 m, 300 m and 1 km | 95, 173 and 208 m, the last 468 m off | **95, 173 and 208 m, the last 468 m off** |

**The datum's raise.** The build raises the land by the tide's mean level above the chart's datum,
from the world's tide: `Tide.constants_at`, through `mean_level_grid`.
- **At Cartagena it is 0.33 m.** So by the build, every height above stands 0.3 m higher, and the
  highest cell is 474.3 m.
- **In the Channel it is not small:** Falmouth's is 3.21 m and Brest's 4.14 m. Santa Cruz de
  Tenerife's is 1.37 m.

**On the chart's own level-2 grid the figures are other** (item 8, point 1):
- The level-2 cells are centred on odd multiples of 1.5″ (`Level.global_cell`), half a cell from
  the pilot's.
- The same box there holds 96 by 168 cells, 9,220 of them land.
- The highest land cell, as the mean of the model's surface over the cell, is **478.4 m** (478.8 m
  with the raise).
- **483 cells disagree,** 247 one way and 236 the other.

So step 1 pins the pilot's figures as a test of the reader, on the pilot's grid, and the chart's own
figures (478 and 483) as what the build writes.

### 3. What reads a land cell's height in the game today

**The finding, by measure: land heights written into the depth tiles WOULD move how a ship sails
within a cell of the shore.**

- **The cause.** `Level.elevation_at` reads bilinear between the four cell centres about a point.
  - Within one cell of the shore (92 m at level 2, 15 m at level 3) a land corner's height enters the
    depth of the water beside it.
  - So `depth_at`, `aground`, `least_depth_along` and `first_under` there move with the land's
    height, though no code reads land as land.
- **The measure** (below, "The fast tier against raised land") found three such moves:
  - Setúbal's least, on a track that passes a cell off the land: **from 1.13 m to −2.56 m, aground.**
  - Roscoff's patch: a height its sheet gives (12 m) read as 18 m.
- **The general mend:** do not write the model's heights into the tiles the game sails by. Write
  them into a layer of their own (item 5(a)), read only by the view's reader.
  - Then every tile and every depth stays byte for byte as it is.
  - So nothing that sails moves, **by construction.**

What a reader does with a land cell today, surveyed over every reader of the tiles (the claims below
checked myself):

- **The lookout sees land by the feature's height, not by the tiles.**
  - `Chart.in_sight` takes `horizon_nm(eye, f.height)`, `f.height` being the features file's
    `height_m`.
  - The shore's own reading (`lookout.py`, `nearest_shore`) asks only whether a cell stands above
    the datum.
- **About 75 sites read a land cell only by its sign or against a tide:**
  - aground, the keel's short cut, `land_window`, the distance field, the line's least, the
    shore's distance, a berth or circle at low and high water, the anchor;
  - and the captains, crews, dealings and fishing through the same calls.
  - These read the sign alone, but through the bilinear lookup above, so near the shore they read
    land's magnitude too.
- **Four places take land heights into a slope or a span near the shore.** None of them is a rule
  about land; each would move only where a sounding is taken within a cell or two of the shore:
  - `Chart._contour_normal` (the bearing of a contour, which the lead-line fix uses);
  - `_deeper_side`;
  - the sounding's slope in `reckoning.py` (its σ);
  - `chart_depths_within_doubt` (`api/readings.py:687`), whose docstring says land counts as no
    water but whose code keeps the negative heights.
- **Pinned tests that read land heights** (`tests/test_known_truths.py`), all unmoved under a
  layer of its own:
  - **7-305:** the Somme's and Dungeness's land against high water; Romney's and Pevensey's
    medians.
  - **7-306:** the median height of the land within 600 m of the quays of Mahón (15 to 35 m above
    the mean level) and of Naples (10 to 30 m).
  - **7-307:** the count of the Somme's cells between its low and high water.
- **What pins the tiles' bytes:**
  - The build fingerprint (`core/world.py`, `fingerprint_of`) leaves `data/charts/tiles/` out, but
    takes `data/charts/manifest.yaml`, which holds every tile's bytes and SHA-256. So **any new
    tile, or a layer listed in the manifest, changes the build stamp.**
  - Under a new stamp, a kept save is replayed by its acts, and one holding a station's transcript
    asks `--replay-anyway`: the same as any other chart step.
  - The committed saves in `tests/fixtures/saves/` already carry other stamps.
- **The measure:** the fast tier run whole against a scratch copy of the chart with every land cell
  at or above 10 m raised by half: 1,391 tiles, 205,092,315 cells, the mask and the sea untouched.
  The figures are in "The fast tier against raised land" below.

### 4. The bytes

**Two forms were measured:** heights written into the depth tiles (the method's form), and heights in
a layer of their own (the form item 3 calls for).

**Channel-west's level-2 tiles, 80 of them, rebuilt in scratch by the build's own writer**
(`save_tile`, `differenced`):
- the model's heights written into the land above the mean level;
- each cell the mean of the model's surface at nine points within it, plus the raise;
- never below the mean level plus 0.1 m;
- the intertidal and the sea untouched.

| | Bytes | Growth |
|---|---|---|
| As committed | 11,926,886 | |
| The same arrays rewritten | 11,909,286 | |
| **Every land cell above the mean level** (3,803,143 cells) | 14,940,999 | **+25.5%, +3.0 MB** |
| **Only land seen from the water** (item 5(b); 1,123,856 cells, the rest keeping today's fill) | 12,963,946 | **+8.9%, +1.1 MB** |
| **A layer of its own** (uint16 decimetres, the sea 0, differenced; the depth tiles unchanged), every land cell above the mean level | 11,926,886 + 4,547,826 | **+38%, +4.5 MB** |
| **A layer of its own, the seen land only** | 11,926,886 + 1,571,471 | **+13.2%, +1.6 MB** |

The layer costs about half as much again as writing in place, because the depth tiles keep GEBCO's
fill under the land beside it.

**Cartagena's level-3 patch,** six tiles, by tier 1's rule (the model's 1″ surface taken bilinear
into each 0.5″ cell):
- **from 419,172 bytes to 892,021: +113%.**
- The fine land compresses far worse than GEBCO's smooth fill.

**The whole chart, estimated.** The estimate uses channel-west's rate per land cell and
Cartagena's level-3 rate, so it is rough; the first region measured sets it.

| | Growth | The chart |
|---|---|---|
| Level 2, all land | about +96 MB | 393 MB today |
| Level 2, the seen land only | about +33 MB | |
| Level 3, all patch land | about +53 MB | |
| **All land** | | **about 540 MB** |
| **The seen land, with every patch** | | **about 480 MB** |

These figures are for heights written in place. **The layer adds about half as much again:** about
+50 MB on level 2 with the seen land only, about +145 MB with all land.

**Against the 40 MB rule** (a region's level-2 and level-3 tiles under 40 MiB, the lead's ruling of
13 November), by the same rough rates:
- **With all land, three regions pass it:** mediterranean-west (25.0 MiB to about 47), the
  Tyrrhenian (35.5 to about 46) and the Balearics (28.9 to about 40.5).
- **With the seen land only,** the Tyrrhenian alone stands at the line (about 40.3), and the Azores
  near it (38.4 to about 39).
- **With the layer and the seen land:**
  - the Tyrrhenian stands at about 42 MiB and the Azores at the line;
  - the rest are under, mediterranean-west at about 38.
- So the owner's bound on inland ground is not only work saved. **Without it, the rule fails in
  three regions.**
- **Whether the layer counts against the rule** is the lead's to rule. The rule was written for
  the tiles the game sails by. I propose the layer has its own line in each region's figure, and
  the bound is ruled for it.

### 5. Rulings 2, 4 and 6, proposed with their measures

**(a) Ruling 2: no real mountain clipped. Proposed: the heights in a layer of their own, in
unsigned decimetres.** This is also item 3's mend.
- **The clip today.** `to_int16` clips at 32,767 decimetres (3,276.7 m). **716 cells of level 2
  stand at that ceiling:** 374 under Teide (canaries), 228 in gulf-of-lion and 114 under Mulhacén
  (mediterranean-west). They lie far from any water a ship sails, and they stay as they are in the
  depth tiles.
- **The layer:**
  - one file beside each level-2 or level-3 tile that has land to hold, in a folder of its own
    (`data/charts/heights/2/` and `/3/`, judgement);
  - one array `heights_dm`, uint16, decimetres above the chart's datum;
  - 0 for the sea and for land left to the depth tile's fill;
  - differenced and written by `save_tile`, as the tiles are;
  - listed in the manifest beside the region's tiles, with bytes and SHA-256.
- **Its range:** **0 to 6,553.5 m** in decimetres, so Teide (3,720 m by the chart's feature), Mulhacén and every summit of the chart's lands is held whole. Nothing
  is clipped, and low coasts keep their decimetres.
- **The reader:**
  - **added, not changed:** `Chart.land_height_at(pos)` reads the layer (bilinear among land
    corners, the nearest where some are sea) and falls back to the depth tile where there is no
    layer;
  - with `Chart.land_window`'s heights beside it for the view's grid;
  - no existing reader changes, so `Level.value` and `elevation_at` are untouched.
- **The tests that hold the tiles:**
  - every depth tile stays byte for byte;
  - the manifest gains the layer's lines;
  - truth 7-523 pins the features file's 3,720 m, not a tile.
- **An engine step under the standing brief:** the new reader and the build's writer, named to the
  lead before it is built. It is step 1's, since Cartagena's heights need it.
- **Not proposed:**
  - **a knee in the int16:** it changes the depth tiles under the three massifs and their
    readers;
  - **metres on all land:** every land tile changes.
  - Both write into what the game sails by, which item 3's measure rules out.
**(b) Ruling 4: "seen from the water". Proposed: a sight-line test, with each choice a judgement.**
- **The eyes:**
  - sea points on two rings, 0.4 to 1.4 km and 7.5 to 8.5 km off the chart's shore, one every
    2 km along it;
  - a 20 m eye, a lookout at the masthead (judgement; a 6 m deck's eye gives 23.2% in place of
    25.2%).
- **The sight lines:**
  - rays every half degree out to 20 miles;
  - the earth's curve less the navigator's refraction (0.13), as the pilot's view has it;
  - the terrain pooled to 15″ by each block's highest.
- **A land cell is seen** if its top stands above every nearer sample on some ray.
- **Channel-west:** **25.2% of the land** (35,607 of 141,491 cells at 15″) is seen.
- **What the test is for:**
  - Seen cells, with a margin of one cell, take the model's heights. The rest keep today's fill.
  - Saved: about **two thirds of the level-2 growth** (3.0 MB to 1.1 MB in channel-west) and of
    the work of checking, since only seen land is checked.
- **Tier 1** (the harbour patch at 1″) and **tier 2** (a mile about each mark) are kept as the
  method has them, inside the seen land. The patches are where the bytes go.
- **Level 1 (30″) is left as it is.** The seen land lies inside the level-2 tiles, which run along
  every coast the chart holds.
- **The test is the build's and is recorded:** each region's share is seen in its report, and the
  mask is rebuilt from the tiles, never committed.

**(c) Ruling 6: modern works. Proposed: a rule by place, not by shape.** The method's measure (2.2,
item 7: a 1″ sample over 30 m above the median of its 5 by 5) was tried at Cartagena:

| Over the 5 by 5 median by | 1″ samples on the chart's land in the box (83,512) |
|---|---|
| more than 30 m | **0** |
| more than 15 m | 263 |

- **The 263 are natural.** They lie on the Roldán massif and Escombrera's hills. Their 5 by 5 range
  is 58 m against 19 m for the box's land: steep ground.
- **At 30 m the model shows no lone work.** Its 30 m posting smooths a chimney or a crane into its
  ground.
- **So a shape test removes hills and leaves works.** Proposed:
  1. **Today's works on what the historical chart calls sea** (breakwaters, reclaimed quays,
     today's docks) are never drawn as land. **V-g38 already rules this:** the chart's mask is the
     basis, and the model's height there is not used.
  2. **Today's built ground on the chart's land seen from the water:**
     - the town's blocks, a refinery's tanks and stacks, a power station;
     - each named by place in the region's file of works, with a box and its reason (judgement);
     - within the box the land takes the ground under the works: the 20th percentile of the 1″
       samples within 150 m (judgement);
     - each listed old beside new.
  3. **What stays unmended and listed:** works outside a box, works on land no ship sees, and
     forests (the model is a surface model, and trees stand on it; a period wood is not removed).
- **V-g38 widens this.** Where the chart has land that the model reads at sea level (291 cells at
  Cartagena: the chart's coarser shore), the model's height is not used. The cell takes a height
  by judgement, to read logically: the low fringe the pilot drew, marked as judgement.

**(d) Not asked: the tide's ground is left to the depth tiles.**
- The layer holds heights only for land the chart has **above the highest tide** of the cell's
  regime, each at least that tide plus 0.1 m. It is 0 elsewhere.
- So the view draws the intertidal from the depth tiles and the tide, as the game reads it.
- The drawn land never stands where the game's water is, nor lower than the tide that would cover
  it.
- (The scratch rebuilds above used the mean level; the bytes differ little.)

### 6. The dangers that show above water, and the marks

The chart's features (`data/charts/features/*.yaml`), counted by kind.

**The dangers, by kind and what the pilot gives:**

| Kind | All | Above water | Dries | Awash at the datum | Under water at the datum |
|---|---|---|---|---|---|
| rock | 151 | 67 | 5 | 10 | 69 |
| ledge | 75 | 22 | 6 | 19 | 28 |
| drying | 18 | | 14 | | 4 |
| bank | 24 | | 1 | 13 | 10 |
| shoal | 57 | | | 26 | 31 |

- **Wrecks: none. Buoys: none** (a buoy is no kind of the chart's).
- **Every danger carries `height_m`,** and 81 rocks, 36 ledges, 18 drying grounds, 11 banks and
  31 shoals carry `dries_m`. 92 rocks and every ledge carry an extent.

**The marks:** 131 lights, 53 towers, 3 beacons, 36 churches, 129 castles, 1 mill and 10 marks.
- Each carries a `height_m`.
- A light also carries its years, its range and its `character` (131 of 131).
- By region, the Channel and Portugal hold most: channel-west alone has 46 rocks, 15 lights and
  8 churches. The Canaries have no danger at all.

**What the view needs that the chart lacks:**
1. **A danger's form:** a pinnacle, a flat ledge or a reef line, and its outline beyond a point and
   a radius. Proposed: a `form` key by kind, with the radius kept; a line of points for a reef from
   the pilot, where it gives one.
2. **Which dangers break:** the pilot's "breaks", "always breaks" or "breaks in a swell", today in
   `says` alone. Proposed: a `breaks` key, read from the pilots already cited.
3. **A mark's form beyond its kind:** a round or square tower, a spire, a beacon's top-mark. Kind is
   enough for a stand-in.
4. **A mark's height above its ground** against its height above the sea. Today's `height_m` is the
   top above the sea; with the tiles' heights the view can stand it on its ground. Where the top
   stands below the ground the tiles give, that is a finding, as with Roldán's point.
5. **Wrecks and buoys,** none held: the 1800 sources name few buoys (judgement). Listed, not
   proposed.

This is a list and a proposal only: the models and stand-ins are package 135's, and the keys are a
change to the features' shape, which the lead rules on before any is added.

### 7. The order of work and its division

1. **Step 1, Cartagena alone,** in one hash. It is mine (the method's 4.1, with the changes of
   item 8).
2. **Then channel-west,** the ports the game plays most (Falmouth and Plymouth in 32 scenarios
   each, Brest in 29). Also mine: it proves the tide's raise, the narrower tiles and the seen
   test on a tidal coast, and fixes the bounds the method leaves open.
3. **Then the rest, region by region, as sub-sessions, two at a time at most** (the runners).
   Each holds one share, fetches its own tiles into its own container, checks them against the
   list its brief gives, and reports one hash a region:

| Sub-session | Its share | Regions | Model tiles (some shared between shares) |
|---|---|---|---|
| A | The Channel | channel-mid and channel-east | 25 (0.65 GB) |
| B | Biscay and Portugal | biscay-north, biscay-south and portugal | 40 (1.10 GB) |
| C | The western Mediterranean | strait, mediterranean-west, balearics, catalan-coast and gulf-of-lion | 89 (2.65 GB), with Mulhacén and gulf-of-lion's 228 clipped cells |
| D | The central Mediterranean | ligurian-sea, tyrrhenian, sardinian-sea, tunis-coast and sicily | 67 (1.29 GB), the Tyrrhenian at the 40 MiB line |
| E | The Atlantic islands and Morocco | madeira, canaries, azores, salvages and the four Moroccan regions | 47 (0.76 GB), with Teide |

   None is launched without the lead's word, and the lead tells the owner first.
4. **The layer and its reader (item 5(a))** are step 1's engine part. They are named to the lead
   before they are built, and read as one.

### 8. What I would change in the method, read against today's chart

1. **The grid.** Level 2's cells are centred on odd multiples of 1.5″, not on the pilot's whole
   multiples of 3″.
   - A cell's height is the mean of the model's surface over the cell, taken at nine points within
     it, not the mean of nine samples centred on it.
   - Cartagena's pins are 478 m and 483 cells on the chart's grid, with the pilot's 474 and 496 kept
     as a test of the reader on its own grid.
2. **The datum.** The raise is the cell's mean level from the world's tide: 0.33 m at Cartagena,
   3 to 4 m in the western Channel.
3. **The heights go into a layer of their own, never into the tiles the game sails by** (items 3
   and 5(a)).
   - The method's Part 3, step 3 ("each land cell ... takes the model's height") would move the
     depth beside every shore through the bilinear lookup. Measured: Setúbal's least to −2.56 m,
     and Roscoff's sheet height from 12 to 18 m.
   - The layer holds land above the highest tide only (5(d)).
4. **V-g38 overrides three of the method's lines:**
   - **2.1's tier-1 bound "a cliff the chart cuts off is mended in the chart"** is struck. The chart
     is not mended to fit the model; its sea stays sea.
   - **2.2 item 7** gives way to 5(c).
   - **Chart land at the model's sea level** takes a judgement height, marked so, not the model's
     zero.
   - 2.2 item 1 (a source's height kept; a judged height replaced by the model's, old beside new)
     I read as agreeing with V-g38: a height of judgement or memory is not the historical chart's
     basis. **I flag it for the lead in case V-g38 is meant to keep the features file's judged
     heights.**
5. **The fetch:** 265 tiles and 6.18 GB, listed by the tiles' land.
6. **"One fetch, shared by every sub-session" cannot hold.** Each cloud session has its own
   container. Each fetches its share once and checks every tile against the bytes and SHA-256
   that the manifest's entry records.
7. **The bound on inland ground** (5(b)) is part of the method, not an afterthought: without it the
   40 MiB rule fails in three regions.
8. **Level 3's tier 1 doubles a patch's bytes** (measured in place; the layer's level-3 cost is
   step 1's to measure). Keep it (the patches are where a pilot looks), but
   only on seen land, and measure it on Cartagena in step 1 before any region.
9. **The narrower tiles** need no other rule: the reader takes the samples' own step east and west.
   Measured on channel-west.

### The fast tier against raised land

**The run:**
- **The tree:** 08ebca30 in a scratch worktree, every land cell of levels 2 and 3 at or above 10 m
  raised by half; the mask, the sea and the land under 10 m untouched.
- **The command:** `python -m pytest -n 4`, the fast tier whole.
- **The result: 10,585 passed, 4 failed, 1 xfailed**, in 65 minutes.
- **Each of the four passes on the unchanged tree,** run alone afterwards.

| Test | Read on the raised land | Why |
|---|---|---|
| `test_chart.py::test_setubals_shoal_is_read_at_its_true_least` | least −2.56 m, against 1.10 to 1.16 m | a track leg passes within a level-3 cell of the land; the bilinear lookup takes the land's height into the water |
| `test_chart_audit.py::test_a_shoal_narrower_than_the_old_step_is_found` | the same leg, the same −2.56 m | the same |
| `test_ports.py::test_the_roscoff_patch_gives_the_sheets_depths_and_cites_its_sheet_in_the_manifest` | −18.0 m, against the sheet's −12.0 m | a height of the period sheet, in Roscoff's patch override: the historical chart's own (V-g38) |
| `test_known_truths.py::test_truth_7_306_mahons_and_naples_quays_stand_their_height_above_their_own_water` | Mahón's median 35.3 m, against under 35 | the land's height by the quay, as the truth pins it |

**What it shows:**
- Heights written into the depth tiles move the depth beside the shore.
- Two of the four failures are how a ship's track reads the water. The third is a period sheet's
  height, which V-g38 keeps.
- So the heights go into a layer of their own (5(a)). Under it all four stand as they are, since
  no depth tile changes.
- **No other test of the fast tier failed:** those of the passages, digests, saves, the captains, the
  fishing and the business all passed on the raised land. The slow tier was not run on it.

## The lead's rulings on step 0 (11 December 2026, 09:17 UTC)

Recorded here as the lead gave them to this session.

- **A, the layer:** yes, in place of the method's Part 3, step 3. `data/charts/heights/<level>/`,
  uint16 decimetres, land above the highest tide only, listed in the manifest.
  `Chart.land_height_at` and the heights beside `land_window` are added, and no existing reader
  changes.
  - At Cartagena, measure the level-3 layer at the model's own 1″ beside 0.5″, and take 1″ if it
    loses nothing a pilot's eye would see.
- **B, the 40 MiB rule:** the layer has its own line and does not count against the depth tiles'
  40 MiB. Its own bound is 15 MiB a region, provisional until two regions are measured.
- **C, seen from the water:** accepted as proposed. For the first region that has high land
  beyond the rays, measure rays out to the greatest visibility the game serves.
- **D, modern works:** by place, as proposed. By V-g38 they are taken out of the heights, not
  drawn. Chart land the model has at sea level takes a height by judgement.
- **E, the pins:** both grids.
- **F, the fetch:** each session fetches its own share and checks it against the manifest.
- **G, the order:** step 1 is Cartagena alone, in one hash.
- **H:** the dangers and marks counts go to package 135's builder. No key is added to the
  features file.
- **The brief's ruling 5 is withdrawn.** The method on `claude/pkg-90` (blob 937ef344, carried in
  step 1 in place of the pilot's copy) records rule 5.5 as settled by V-g38: a feature's height,
  from a source or judged, that the model contradicts is kept.
  - Whether a judged height is "our historical chart basis" is put to the owner.
  - Until then no height in the features file changes. Each one the model contradicts is listed
    below.
- **The owner's ruling on judged heights, 11 December, word for word** (asked by the lead, 09:20
  UTC): "No, a judged figure isn't necessarily part of the historical basis, and a modern, sourced
  figure can stand for it, as long as it reasonably would not have changed much, like the height
  of a fort." It replaces the hold above.
  - **A height from a period source is kept.**
  - **A judged height or one from memory may be replaced** by the model's where the thing
    reasonably would not have changed much (a hill, a headland, an island's summit, a fort's
    ground), each ruled in a line.
  - **Where it may well have changed** (a town's skyline, made ground, a work rebuilt), the judged
    height stays, marked so.
  - Each replacement moves what the lookout sights and when, so it is a pin's matter: listed, and
    any moved truth goes to the lead before it is committed.
  - **This session's choice: the split.** Step 1 is the layer and its reader alone; the features'
    heights are step 1b, a small hash of their own.
- **Carried fault 97 (the lead's):** `chart_depths_within_doubt` keeps negative heights, and a
  land corner's height enters the depth within a cell of the shore. Not this package's to mend.

## Step 1: Cartagena's heights, in one hash

### What was built

- **`tools/dem_reader.py`,** the bounded reader of one GLO-30 tile (step 0's, made the tool's).
  - It takes only a classic little-endian TIFF of one band of float32 samples, DEFLATE with the
    floating-point predictor, tiled.
  - The layout must be pixel-is-point, with 3,600 rows and the bucket's widths. Every offset,
    count and inflated length is checked.
  - It refuses anything else in words.
  - `DemMosaic` reads the model's surface across tiles of either width.
- **`tools/build_heights.py`,** the build of a piece. Cartagena is its first, on the pilot's box.
  It does the following:
  - **fetches** the piece's tiles, or reads them from a cache outside the repository, and checks
    each against the manifest's bytes and SHA-256;
  - **takes out works** by place (`data/charts/works/<region>.yaml`);
  - **writes the layer:**
    - held only where the chart's own land stands above the highest tide;
    - the highest tide is the mean level and the sum of the tide's amplitudes, a tenth more for
      the nodal factors (judgement);
    - each value raised by the tide's mean level, at least that tide and a decimetre;
  - **writes the manifest's entries:** the region's `heights` with each tile's bytes and
    SHA-256, the source's fetches and the attribution;
  - **reports its figures,** below.
- **The layer's two grids:**
  - **"1s":** the model's own samples on whole arc-seconds, over the piece. This is the lead's
    ruling A, measured below.
  - **"2":** level 2's own cells, each the mean of the model's surface at nine points within the
    cell.
- **`freesail/world/chart.py`,** added:
  - `HeightLayer`;
  - `Chart.land_height_at`: the finest layer holding a value about the point, bilinear, a corner
    it does not hold read from the depth tiles and never below the datum; None on water; the depth
    tiles' own reading where no layer holds one;
  - `Chart.land_heights_window`.
  - **No existing reader changes.** Truth 7-955 asserts it: the depth readers answer alike with
    the layer and without it.
- **`tools/build_charts.py`:**
  - the source `copernicus_dem_glo30` and its licence;
  - `attribution_text()`, the manifest's about text, with the licence's notice and its liability
    sentence;
  - a rebuilt region's heights entry is dropped, and the build says so.
- **The licence,** read whole in the provider's document of 21 February 2025:
  `docs/references/licences/copernicus-dem-glo-30.md`. Articles 6(b) and 6(c) give the notice
  and the sentence word for word.
- **`docs/references/Charts.md`** names the source.

### The level-3 layer at 1″ beside 0.5″ (ruling A)

Cartagena's patch was measured both ways, each read back bilinear against the model's own surface
at 200,000 points on land:

| The layer | Bytes | Largest difference | 99.9% under | Mean |
|---|---|---|---|---|
| 0.5″ cells (the level-3 grid) | 276,876 | 5.20 m | 2.13 m | 0.156 m |
| 1″ cells centred half a second off the samples | 90,531 | 10.74 m | 4.86 m | 0.542 m |
| **1″ on the model's own samples (taken)** | **94,982** | 11.31 m (at the shore, where a sample below the sea was read as 0) | **0.43 m** | **0.019 m** |

- **1″ on the samples loses nothing:** the reader's surface is the model's own, to rounding.
- It costs a third of the 0.5″ layer's bytes.
- **So the harbour's grid is "1s"** and not level 3's 0.5″.

### The build's figures (in the manifest, `regions.mediterranean-west.heights`)

**The tiles:**

| Layer | Tiles | Bytes | Held |
|---|---|---|---|
| "1s" | 4 | 115,648 | 82,476 of the box's 145,945 points |
| "2" | 2 | 18,875 | 9,104 of the box's 16,128 cells |
| **The piece** | **6** | **134,523** | |

**The highest held:**
- **483.3 m** in "1s": the model's 483.0 m and the raise.
- **478.8 m** in "2".

**The datum:** the raise is 0.33 to 0.34 m. The highest tide is 0.55 m.

**The floor, judgement (ruling D):** where the chart has land above the highest tide that the
model has at the water's level, the height is that tide and a decimetre, marked so.
- 1,782 points of "1s" and 99 cells of "2" stand at the floor.
- These are the chart's coarser shore (step 0's 291 cells), filled "to read logically" (V-g38).

**The pins (ruling E),** reproduced by the build's own code and pinned (truths 7-958 and 7-959):

| Grid | Highest | Disagree | Chart sea, model land | Chart land, model sea |
|---|---|---|---|---|
| The pilot's (centres on whole 3″) | 474 m | 496 | 205 | 291 |
| The chart's level 2 (centres on odd 1.5″) | 478.4 m | 483 | 247 | 236 |

Also from the committed layer, less the raise: the pilot's 474 m again, and Galeras's hilltop
208 m, 468 m from its point.

**Every depth tile byte for byte.**
- All 2,547 tiles under `data/charts/tiles/` were hashed before the build and after it, and every
  one is the same.
- The build, run twice, gives the same layer and the same manifest to the byte.

### The features' heights against the model (held for the owner's ruling; nothing changed)

The model's highest sample within 100 m, 300 m and 1 km of each feature's point, as height and
distance. Contradicted by the lead's rule: more than a tenth or 5 m from the 300 m reading
(judgement: a point names a hill and may stand off its top).

| Feature | Its height, and from | Within 100 m | Within 300 m | Within 1 km | Contradicted |
|---|---|---|---|---|---|
| The Cabeço de Roldán (37.5783 N, 1.042 W) | 500 m, memory and judgement | 0 m at 99 m | 138 m at 285 m | 465 m at 981 m | yes |
| Cartagena, the town (37.600 N, 0.986 W) | 70 m, judgement | 19 m | 51 m | 96 m | yes |
| The arsenal (37.596 N, 0.992 W) | 5 m, judgement | 7 m | 77 m | 208 m | yes |
| The isle of Escombrera (37.5605 N, 0.958 W) | 60 m, judgement | 81 m | 155 m | 204 m | yes |
| **The fort of Galeras** (37.5925 N, 0.999 W) | 200 m, **Smyth 1854, p. 431** | 95 m | 173 m | 208 m at 468 m | yes by the rule; within 1 km it agrees |
| The fort of Navidad (37.5873 N, 0.9845 W) | 15 m, judgement | 0 m | 53 m | 208 m | yes |
| The fort of the Podadera (37.583 N, 0.990 W) | 50 m, judgement | 91 m | 91 m | 208 m | yes |

- **Galeras's height is from a source and is kept.** Its point stands 468 m from the hilltop the
  model gives at 208 m. That is its place to look at first (2.2, item 1), not its height.
- **The other six are judged heights.** Under the owner's ruling above, each is ruled in step 1b
  with the pins it moves. Step 1 changes none of them.

### The modern works (ruling D)

`data/charts/works/mediterranean-west.yaml` holds the rule and no box. What stays unmended at
Cartagena:
- the industry of the valley of Escombreras;
- the modern town's blocks;
- the container and bulk quays.

They stay because no source in hand places them, and the model shows none standing out of its
ground:
- No sample stands 30 m over its 5 by 5 median.
- Of those over 15 m, and of 7,595 samples standing 8 m over their 150 m 20th percentile on low
  ground, every cluster lies on a hillside (Galeras, the Podadera, the Roldán massif,
  Escombrera).
- The quays the chart has as sea hold nothing.

The rule is proven on made data (truth 7-962): a work of 50 m on ground of 20 m is taken down to
20 m within its box, and listed.

### The whole chart, estimated again from Cartagena's layer (ruling G)

| | Rate | The whole chart |
|---|---|---|
| Level 2, the seen land, at Cartagena's rate | 2.07 bytes a held cell | about 74 MB |
| Level 2, the seen land, at channel-west's measured rate | 1.40 bytes a cell | about 50 MB |
| The ports' pieces at Cartagena's "1s" (115,648 bytes for a box of 0.08° by 0.14°) | 127 ports | about 15 MB |
| **In all** | | **about 65 to 90 MB**, against 393 MB today |

**By region:**
- Mediterranean-west is the largest: about 10.4 to 15.5 MiB, **at the provisional 15 MiB line.**
- The Balearics come next at 5 to 7.5 MiB.
- Each region's line is measured at its own hash.

### The gate

On a89bc81a (3e425556's code and data; the two commits after it are documents only),
each tier whole and in its own run:

| Run | Result | Time |
|---|---|---|
| `ruff check .`, `ruff format --check .` | clean | |
| the name sweep over the changed files | clean | |
| the fast tier whole | 10,616 passed, 1 xfailed | 1:05:37 |
| the slow tier whole (`--slow -m "slow and not pace"`, the audit's full sweep in it) | 768 passed, 9 xfailed | 1:41:57 |
| the pace tests alone and last (`--slow -m pace`) | 16 passed | 0:06:15 |
| the audit, sampled | no finding the known list lacks | |
| every depth tile's SHA-256, before and after | 2,547 of 2,547 byte for byte | |

The code was pushed before the gate ended, at a89bc81a; this section is pushed alone after
it.


## Step 1b: the lead's list of 13:59, in one hash

The lead's two readers passed step 1 with findings. Step 1b is the whole list, and no further
region is built before it is on the trunk. Each item below gives what was done or proposed.

### A. The engine and its tests

1. **Truth 7-955 now covers every public reader of `Chart`.**
   - It asks each reader on 160 points over the piece and 140 points on the shore, where a
     changed reader would show first. It also runs 40 tracks across the shore.
   - Each answer must be the same to the bit with the layer present and with it taken out.
   - The truth names its readers, so a reader added to `Chart` fails it until it is named.
   - **Proved:** a copy in which `aground` read `land_height_at` fails it at the first shore
     point.
2. **Every held cell is checked (7-956), and the window is masked by the water.**
   - The truth checks all 72,904 held values (65,665 in "1s" and 7,239 in "2"), no longer a sample.
   - `land_heights_window` is now masked by the chart's water, as `land_height_at` is.
   - New truth 7-956b writes 25 m into a harbour cell; neither reader returns it.
   - **Cost:** the mask takes 0.63 s for the piece's whole "1s" window (82,476 cells read before
     the seen test).
3. **The loader on damaged files (7-965):**
   - A truncated tile and a flipped byte are each a `ChartError` naming the tile.
   - A tile the manifest lists and the disk lacks is an error, never a fallback.
   - A 20,000 by 20,000 array is refused from its header before any data is read. The archive's
     stated sizes are checked first.
   - All four are refused in words within two seconds.
   - `Tile.load` has the same gap for `zipfile.BadZipFile`. It is left alone, as ruled.
   - **The SHA-256 on load** costs 0.017 ms a tile against 1.1 ms for the load itself, about 2%.
     It is not added; it is for the lead to rule.
4. **`tools/dem_reader.py`:**
   - Each tile side is now bounded to the bucket's 1,024, so the padded image is less than one
     tile larger than the image. The hostile file (3,600 by 3,600 with tiles 16 across and
     65,520 down) is refused from its tags in under a millisecond.
   - A file of six bytes, or a directory cut short, is refused in words.
   - Both are in the refusals' tests (7-951, 7-952).
5. **`build_hash` is left as it was, and that is right by its meaning.**
   - It is the hash of the last full build's inputs: `build_charts.py`, the features, the
     overrides and the fetched files' hashes. The heights build fetched and built nothing of the
     chart.
   - **Nothing checks it.** On the trunk (08ebca30) the inputs already hash to
     `f83552bff0e3f89b` against the recorded `aeb1e9676898bb7b`, because every package that
     edited a features file left it.
   - **Proposed:** either a check that names it stale, or the manifest calls it the last full
     build's. The lead rules.
6. **`tools/build_heights.py --out DIR`** writes the tiles and the manifest under a scratch
   folder, copying the tree's manifest there first. Rebuilt into scratch, the layer and the
   manifest are byte for byte the tree's.

### B. The data

7. **Seen from the water (ruling C) is now in the build.** It is step 0's test, every choice a
   judgement:
   - eyes on the chart's water on two rings, 0.4 to 1.4 km and 7.5 to 8.5 km off its shore, one
     every 2 km;
   - a 20 m eye, rays every half degree to 20 miles;
   - the earth's curve less the navigator's refraction;
   - each level-2 cell's top its highest sample;
   - a margin of one cell.

   **Cartagena's piece has no land over 1,000 m,** so the rays stop at 20 miles. 79 eyes; of
   the box's 9,201 level-2 land cells, 3,758 are seen and 5,947 held with the margin.

   **Found while building it:** land not seen is left to the depth tiles' fill, which the view
   draws. Where the fill stands over the model it raises a hill the model does not have: the
   town behind the arsenal read the fill's 27 m against the model's 7 m. So land is also held
   where **the fill stands more than 5 m over the model's ground** (judgement). That holds
   12,955 points of "1s" and 1,389 cells of "2".

   | | Step 1 (all land) | Step 1b (seen, and fill over model) |
   |---|---|---|
   | "1s" held | 82,476 | 65,665 |
   | "1s" bytes | 115,648 | 101,692 |
   | "2" held | 9,104 | 7,239 |
   | "2" bytes | 18,875 | 17,256 |
   | **The piece** | **134,523** | **118,948** |

   A harbour's piece is nearly all seen, so it saves little. A region saves more. Channel-west
   under the same two rules, from step 0's rebuild and seen mask:

   | Channel-west, level 2's layer | Cells | Bytes |
   |---|---|---|
   | All land (step 0) | 3,803,143 | 4,547,826 |
   | Seen only (step 0) | 1,123,856 | 1,571,471 |
   | **Seen, and fill over model (step 1b)** | 1,427,614 (307,559 for the fill) | **2,345,745** |

   **The whole chart, estimated again:**
   - **level 2:** 75 MB at channel-west's measured rate, 108 MB at Cartagena's (2.38 bytes a
     held cell);
   - **the ports' pieces:** 127 at Cartagena's 101,692 bytes, about 13 MB;
   - **in all, about 88 to 121 MB,** against 393 MB of depth tiles today;
   - **mediterranean-west:** about 15.5 to 23 MiB, **over the provisional 15 MiB line.**

   If the view draws unbuilt land as "no height here" (item 9), the fill-over-model cells are
   not needed. That is about a fifth of the held land, and brings the whole chart to about 70
   to 95 MB.
8. **The works are taken out** (`data/charts/works/mediterranean-west.yaml`):
   - **The tank farm of Escombreras:** the lead's box. Its highest falls from 73.1 m to 50.1 m.
     671 of 754 samples are lowered, by 6.5 m in the mean and 32.6 m at most. The box's highest
     is the valley's flank, not a tank.
   - **The town's roofs:** the plain the old town and the Ensanche stand on (37.5955 to
     37.6125 N, 0.995 to 0.965 W). The town's five hills keep the model's surface: each is the
     samples of 25 m and more about its top, plus 90 m, by the build's measure. The hills' names
     are by place and are a judgement: the Concepción, Despeñaperros, the Molinete, San José,
     Monte Sacro. The roofs' highest falls from 45.3 m to 23.0 m, 4,182 of 5,471 samples
     lowered, 3.1 m in the mean.
   - **The build accepts exceptions within a box** (`except`, each named), proved in 7-962.
     Without them the rule would take the hills down to their own feet.
   - **Unmended:** the valley's other works (under 10 m over their ground) and the quays, which
     the chart has as sea.
9. **The walls at the seams.** They come in two kinds:

   | Seam | Neighbour pairs (1″) | Largest step | Over 10 m |
   |---|---|---|---|
   | The piece's edge (the layer beside the fill) | 892 | 114.8 m | 103 |
   | Inside the piece, held land beside unheld (behind the hills) | 6,025 | 62.7 m | 760 |
   | For comparison: both neighbours held (natural cliffs) | 127,651 | 51.8 m | 18,685 |

   - The edge goes when the region is built whole.
   - **The inner seam is new with the seen test.** Land the water cannot see can still be seen
     by a camera above.
   - **Proposed:** `land_height_at` keeps answering the fill where no layer holds, so the land
     stands wherever the game's land does. A small reader is added, `land_height_from(pos)`,
     answering "model", "fill" or None, so the view can draw unbuilt land as it chooses (lower
     it, fade it, or smooth across the seam).
   - **The other answer**, "no height here", lets the view own the question outright and saves
     the fill-over-model cells. It is the viewer's choice, and the lead takes it to them.
10. **The pits.**
    - The 31 points are the shore's own points, not holes inside cliffs: each has 2 to 5 water
      neighbours.
    - Of their eight neighbours, 0 to 4 are held. **None is ringed by held land, so the rule as
      worded touches none.**
    - **Proposed instead:** a point the chart calls intertidal, beside the water, with at least
      two held neighbours, where the model stands over 5 m. It takes the lower of the model's
      height and its highest held neighbour, marked judged in the build's report. The cliff then
      meets the water as a cliff.
    - **It touches 29 of the 31.** The two with no held neighbour stay.
    - Six of the 31 stand over 20 m, about the Podadera, Navidad and Santa Ana.

### C. The licence

11. **"The about text the game shows" was not true.**
    - The licence file, `docs/references/Charts.md` and my docstrings now say that the block
      goes to the client in `/api/chart`'s answer and that no page draws it yet (the lead's
      fault 98).
    - The manifest's own header line ("the attribution block the game shows in its about text")
      is written by `build_charts.write_manifest`. It is left for fault 98.
12. **Articles 7 and 9 are added, quoted whole:**
    - Article 7: the indemnity.
    - Article 9: the rights not given up, and the trade marks.
    - **`data/charts/heights/LICENCE.md`** says the folder goes out under the Copernicus
      WorldDEM-30 licence, not MIT, and states the obligations that travel with it (6(b) to (e),
      7, 9). Pinned in 7-961.

### D. The features (the lead's last word)

| Feature | Before | After | Why |
|---|---|---|---|
| The Cabezo de Roldán | 500 m, from memory, at 37.5783 N 1.042 W (placed from memory, then moved 425 m by the build to the nearest land) | **483 m at 37.5878 N 1.0406 W,** the model's summit | A hill has not changed. Tofiño states no position, and the build's move is not the historical basis. |
| The fort of the Podadera | 50 m, judged | **90 m,** the model's highest within 100 m | The ground under a fort |
| Fort Navidad | 15 m, judged | kept | Its point is at the water |
| The town | 70 m, judged | kept | A skyline |
| The arsenal | 5 m, judged | kept | Made ground |
| The fort of Galeras | 200 m, Smyth | kept | A source's height |
| **The isle of Escombrera** | 60 m, judged | **kept** | See below |

**Escombrera:**
- **The sources:** Tofiño gives the isle as 215 by 60 toesas (419 by 117 m), lying E¼NE, hilly,
  with a lookout house on its summit. The strait between it and the main is 225 toesas (438 m)
  with 12 brazas. Purdy gives its latitude as 37° 33′ 30″ (37.5583 N). **Neither gives a
  height.**
- **The model shows no isle:**
  - Purdy's latitude falls on the model's south shore at 0.953 W, a sample of 52 m.
  - From there the ground rises without a saddle to 150 to 196 m on the mainland ridge.
  - The strait is land in the model and in the chart (fault 99).
- **So no summit of the isle can be measured,** and the owner's rule has nothing to set
  against the judged height. It stays, marked so, until a period plan places the isle.

The lookout's figures that move:
- **Roldán:** seen from 50.3 nm in place of 51.2 nm at a 5 m eye (geographic horizon). Its
  bearing from the sea moves by 0.8° to 3.5° (the new place is 1.05 km north).
- **The Podadera:** seen at 24.4 nm in place of 19.4 nm by the geometric horizon, but the
  weather's 12-mile limit bounds it first, so the lookout sees no change.
- No recorded line of the suites moved (the gate, below).

### E. Fault 99 (the lead's; not mended here): the harbour patch follows today's works

- **What the patch was built from:** Cartagena's level-3 patch is EMODnet's DTM 2024, a 1/16′
  grid of today's surveys, sampled at 0.5″. The chart's coast is its zero contour. So it has:
  - the twentieth century's breakwaters across the harbour's mouth;
  - the fill and piers of the Escombreras basin.
- **What a period plan shows:** Tofiño's plan of the port (his atlas, 1786 to 1789) is not in
  hand. His directions, which are in hand, give:
  - the narrows: 325 toesas between Navidad and Santa Florentina;
  - the Espalmador, 5 to 6 brazas of mud;
  - the Laxa, with 3 palmos;
  - the strait inside Escombrera: 225 toesas wide, with 12 brazas;
  - the bay of Escombrera: a mile deep and as wide at its mouth, 15 and 16 brazas of sand at its
    entrance.
- **What a mend would move:**
  - an override sheet lowering the works' cells to period depths in the level-3 tiles, and in
    level 2 under them;
  - the coast lines;
  - the features placed by the nearest water (Escombrera Bay was moved 881 m);
  - every least depth, grounding and road through the harbour;
  - the tests and scenarios that sail into Cartagena (`test_ports`, `test_chart`,
    `test_scenarios`, `data/scenarios/mahon.yaml`);
  - the heights layer's mask (the build is rerun).
- It is a step of its own.

### The gate of step 1b

The fast tier whole on the working tree, before the commit: 4 failed, 10,620 passed,
1 xfailed (1:02:40). No recorded line moved. The four were:
- **Truth 7-800, twice:** the game's run opened `data/charts/heights/LICENCE.md`, and the
  downloads did not list it because git did not yet track it. Committed, it ships beside the
  tiles, which is what its licence asks.
- **Truth 7-380 and the reach guard of `test_knowledge`:** the tile's member names,
  `heights_dm.npy` and `layer.npy`, read as two kinds of log line. Both names are now in
  `knowledge.NOT_KINDS` beside the other file names, as the guard's design says.

After the mends, the four tests pass, and so do the 35 heights tests. `ruff` is clean
(456 files), and the name sweep over the changed files is clean. The heights tiles are
rebuilt in the tree; a rebuild to `--out` is byte for byte the same. Every depth tile is
unchanged (2,547 of 2,547).

The trunk was merged once on the lead's word of 16:08 (1099ea8c, as ed201d4d), and the
ruling of 16:16 was built after it (cf2c7662; the report's correction c81e8e0c). Each tier
was run whole, in its own run, on c81e8e0c:

| Run | Result | Time |
|---|---|---|
| `ruff check .`, `ruff format --check .` | clean (457 files) | |
| the name sweep over the changed files | clean | |
| the fast tier whole (the audit's sampled grid in it) | 10,632 passed, 1 xfailed | 1:03:33 |
| the slow tier whole (`--slow -m "slow and not pace"`, the audit's full sweep in it) | 809 passed, 9 xfailed | 1:39:09 |
| the pace tests alone and last (`--slow -m pace`) | 16 passed | 0:06:01 |
| every depth tile's SHA-256, before and after | 2,547 of 2,547 byte for byte | |

### The lead's ruling of 16:16: where no layer is built

The ruling: outside a piece whose heights are built, the reader answers "land here, no
height built", and the depth tiles' smooth fill is never served as a height of the land. It
is built in this hash; nothing in the game called either reader, so no caller moves.

**The form (`freesail/world/chart.py`):**
- `Chart.land_height_at(pos)` gives one of three answers:
  - `None` for water: the chart reads the point below the datum, or knows nothing there.
    This is the same answer as before.
  - a number: land with a built height.
  - `NaN`: land, no height built.
- **Why NaN for the point:**
  - not None, because None already meant water;
  - not a raising, because "no height here" is the everyday answer over most of the chart,
    not a fault;
  - NaN is the same value the window gives the same cell.
- `Chart.land_heights_window(key, r0, r1, c0, c1)` now returns `LandHeights(heights, land)`:
  - `land` is the chart's own test (the datum or above) at each cell's centre, on that
    layer's grid. Water is `~land`.
  - a built height is `land & isfinite(heights)`;
  - land with no height built is `land & isnan(heights)`.
  - Each cell is answered by its own case, and nothing is smoothed across a piece's edge.
  - A key with no layer is a `ChartError`.
  - The whole of Cartagena's 1″ window (360 by 576 cells) answers in about 1 s.
- **The point's corners:** a corner on the chart's water stands at the datum, as before. A
  corner of land the layer does not hold is left out, and the other corners are weighed
  again. Before, it was read from the fill.
- **The contract** says it in a sentence, in both docstrings and in `docs/references/Charts.md`:
  "the depth tiles' smooth fill is not a height of the land".

**Recorded lines that move, by the ruling (old beside new):**

| Test | Point | Old | New |
|---|---|---|---|
| 7-957 | (37.6 N, 1.2 W), outside the piece | `land_height_at == elevation_at`, the fill | NaN |
| 7-964 | land north of the town, unseen, no corner held | `land_height_at == elevation_at`, the fill | NaN |

- 7-956b, 7-957's sweep and 7-959 read the new form. Their figures are unchanged.
- Roldán's place reads 482.7 m, the same before and after: all four 1″ corners are held
  (480.2, 483.3, 482.5 and 481.1 m), and the point lies between them. 7-966's bound of 1 m
  about 483.3 m holds.

**New truth 7-967:**
- the three answers of the point;
- the contract's sentence in both docstrings;
- a level-2 window across the piece's west edge, 0.02° each side. In it:
  - each cell's `land` is the chart's own test at its centre;
  - every water cell is NaN, and the point reads None there;
  - every built cell lies within the piece;
  - no cell outside the box carries a height;
  - land outside the box reads NaN at the point too;
  - each of the three cases occurs more than ten times.

**One proposal, not built:** retire `FILL_OVER_MODEL_M`. It held unseen land only where the
fill would have raised a false hill, and the reader no longer serves the fill. A scratch
build without it:

| Layer | Now | Without the rule |
|---|---|---|
| "1s" | 101,692 B | 84,210 B |
| "2" | 17,256 B | 15,123 B |

That is about 17% less, and the whole chart's estimate would scale the same way. Without
it, the view draws its stand-in on unseen land, where no eye at sea can tell. The rule stays
until the lead rules.

## Step 1b, the second pass: the lead's list of 19:46, in one hash

48205cdd did not pass the gate. This pass mends the whole list. The trunk has moved since
(ea218656) only in `docs/dev/` and `docs/dev/ShipsNudge.md`, none of them my files, so it
is not merged again.

### A1. A port's piece holds every land point above the highest tide

- **The ruling:** a port's piece holds every land point above the highest tide inside its
  box, on both its layers, with no seen test there. The seen test, its rings,
  `FILL_OVER_MODEL_M` (B2) and the centre-of-cell mask the reader found are gone from
  `tools/build_heights.py`; the layer grows back towards step 1's bytes.
- **Cartagena's layer, old beside new:**

  | | Step 1 (all land, works by box) | Step 1b at 48205cdd (seen test) | Now (all land, works by footprint) |
  |---|---|---|---|
  | "1s" held | | 65,665 | 82,476 of 145,945 samples |
  | "1s" bytes | 115,648 | 101,692 | 113,984 |
  | "2" held | | 7,239 | 9,104 of 16,128 cells |
  | "2" bytes | 18,875 | 17,256 | 18,743 |

- **What the layer does not hold:** the intertidal, 1,036 samples and 131 cells (land
  between the datum and the highest tide). At the floor: 1,782 samples and 99 cells.
- **Truth 7-964** now checks every sample of the 1″ layer and every cell of level 2's in the
  box: each is held exactly where the chart has land above the highest tide.

**The wide coast too (the owner's word, relayed by the lead at 19:51):** every land point above
the highest tide is held, in port pieces and on the wide coast alike. The seen test is out of
the build, not kept behind a switch; no page of design is written for it.

### A2. The modern works, taken out by their own footprint

**The rule (`build_ground`)** finds the works in the model itself:
- **The opened surface:** the model opened by a disk of 90 m (a grey-scale erosion, then a
  dilation), taken over the land's samples alone, so the sea never pulls the shore down.
  A bump narrower than the disk is taken off, and a plane or a concave flank is left
  exactly as it was.
- **The bump** is taken off in full from 4 m over that surface and not at all under 1 m,
  in proportion between.
- **Only on ground of little relief:** the opened surface's range within 150 m. Under 15 m
  the bump comes off in full, over 30 m not at all, in proportion between. A hill keeps the
  model's surface, its crest too: an opening flattens a crest, so a slope gate failed there,
  and a hilltop of 278 m lost 49 m in a trial.
- **Tapered** over three samples from the area's edge and from the natural ground a work
  names.
- **The rule's limit, said in the works file:** a knoll of less relief inside an area,
  narrower than the disk, reads as a work. So an area is drawn about the works' own ground
  and never about a hill.

**The areas (`data/charts/works/mediterranean-west.yaml`; each a judgement):**

| Work | Area | Lowered | Mean, most (m) | Lowered on relief over 30 m |
|---|---|---|---|---|
| The tank farm, with the tanks east of the first box | 37.570 to 37.590 N, 0.945 to 0.920 W | 1,471 | 2.6, 19.9 | 0 |
| The town's roofs, its five hills kept | 37.5955 to 37.6125 N, 0.995 to 0.957 W | 3,024 | 2.8, 24.5 | 0 |
| The suburbs north of the town | 37.6080 to 37.6200 N, 1.000 to 0.957 W | 3,072 | 2.4, 24.5 | 0 |

- **The town's area keeps the old west edge (0.995 W).** A wider trial took in the arsenal
  west of its basin. That is the period's own work, and the point behind it went from the
  model's 7.0 m to 1.6 m.
- **The town's east edge is 0.957 W.** A trial at 0.955 W lowered ground of 109 m to 88 m
  at 37.6011 N 0.9556 W, where the reader named no roofs.

**The greatest step between neighbouring samples, before beside after:**

| Work | In the model | Left by the box (before) | Left by the footprint (after) |
|---|---|---|---|
| Tanks | 38.3 m | 30.6 m (37.58111 N, along 0.930 to 0.937 W) | 7.0 m |
| Town | 19.7 m | 17.6 m (37.60306 N, 0.965 W) | 5.2 m |
| Suburbs north | 14.0 m | | 5.6 m |

- "Left" is the most a step between neighbours grows over the model's own step there.
- **In the layer, across the first box's edge** at 37.58111 N, the neighbours on either side
  of 0.930 W read 55.1 and 60.8 m, against the box's 30.1 inside and 60.6 out.
- Truth 7-963 pins this.

**The town's plain, old beside new.** The lead asked that it be kept. Over the old box, the
hills taken out, on the 2,868 samples held in both layers:

| | Mean | Median | 90th percentile |
|---|---|---|---|
| Old | 6.3 m | 6.3 m | 12.0 m |
| New | 7.6 m | 6.8 m | 14.2 m |

- 124 samples are more than 5 m higher, and 17 more than 8 m.
- Most of the 17 stand on the flank east of Despeñaperros, about 37.6015 N 0.966 W, where
  the relief gate spares ground the box took down (15 m then, 23 to 26 m now). The rest
  stand by the hills' tapered edges, at 37.602 N 0.988 W and 37.606 N 0.982 W.

**Still standing:**
- the works on ground of relief;
- the bay of Escombrera's made ground, which the chart has as land (2,434 samples under
  30 m, carried fault 99). The works file now says it as it is: the old sentence, that the
  quays the chart has as sea hold nothing, was untrue of it.

**Truth 7-962, on a model made by hand, checks that:**
- a work on a plain is taken down to the plain;
- a hill in the same area keeps every sample, its top too;
- the land beside the sea keeps its own;
- a work outside the area stands;
- an exception keeps its ground;
- the taking out leaves no step.

### A3. The DEM reader's directory

`tools/dem_reader.py`:
- **Only the tags read are unpacked,** each to the count its meaning allows: one value, a
  scale's three, a tie point's six, 256 GeoKeys, and the tiles' offsets and counts exactly
  as many as the image's own sizes make. Every other tag is passed over unread.
- **A refusal names the file.**
- **`MAX_BYTES` is 40 MB,** against the largest real tile's 27.7 MB.
- **The file's size is taken before any buffer is laid out:** it used to read into a buffer
  of `MAX_BYTES` whatever the file.

**Truth 7-952b, the reader's two files:**

| File | Before the mend | Now |
|---|---|---|
| 64 unread tags of 500,000 shorts | 1,268 MB | refused within twice the file's size and 1 MB |
| 64 unread tags of rationals | 1,269 MB | refused within twice the file's size and 1 MB |

- The bound is memory (`tracemalloc`), not the clock.
- A read tag holding more than its count is refused in words that name the file.

### A4. The ruling's own pin

Truth 7-967 now checks a window across the piece's west edge, 0.02° each side, on both
layers. It is a check of every cell:
- `land` is the chart's own test at the cell's centre;
- water is NaN;
- every built cell is the layer's own value, exactly;
- every land cell the layer does not hold is NaN;
- nothing is built outside the box, up to the edge's own column.

**The smoothing, planted:** the same check run on a copy of the window, in which each unbuilt
land cell is given the mean of its built neighbours, finds faults on both layers. The test
asserts that it does. The band `lon >= edge - 0.005` is gone.

### A5 and C2. The point and the window agree

**`land_height_at`'s contract (in its docstring):**
- **The layer:** the finest whose piece's box holds the point. Inside a 1″ piece a sample it
  does not hold never falls through to level 2's, so at Cartagena the point reader reads
  "1s" alone.
- **Its four samples about the point** are each held, water or unheld land:
  - water (the chart reads water at the sample) stands at the datum, whatever the layer
    holds there;
  - where all four are held or water, the answer is bilinear;
  - else the unheld ones, and any sample more than one cell from the point, are left out,
    and the rest weighed again;
  - the answer is NaN where the nearest sample is unheld or no held sample is left.

**What follows from it:**
- at a sample's own point the answer is the window's cell;
- no height comes from a sample more than a cell away;
- the intertidal reads NaN, and its drying height is the depth chart's own (`elevation_at`).
  Both docstrings say so.

**The tests:**
- **Truth 7-956c** plants 250 m in every sea sample beside the shore about the harbour's
  mouth. Five points between each and its land neighbour read the same before and after.
- **Truth 7-968:**
  - every sample point of a window over the harbour and the town reads at the point what
    the window gives its cell;
  - all 1,036 intertidal samples of the box read NaN;
  - 1,800 points between the samples give a number only from a held sample within one cell,
    and never over it.

### A6. No test reads the clock

7-952 and 7-965 now bound their work by memory (`tracemalloc`):
- the tall-tiled file is refused under 4 MB;
- every damaged tile is refused under 20 MB, against the 800 MB the bomb once cost.

`time` is no longer imported by the heights tests.

### A7. The estimate, from what is built

**The count (`count_land.py` in scratch):** level 2's land above the highest tide, over every
region's level-2 tiles, is 135,331,710 cells. The lead's reader had 136,973,389. Regions that
overlap are counted in each.

**The bytes a cell, measured with every land cell held:**

| Measure | Cells | Bytes | Bytes a cell |
|---|---|---|---|
| Channel-west's level 2, whole | 3,803,143 | 4,565,426 | 1.20 |
| Mediterranean ground: the model's 37 to 38 N, 2 W to 0, five whole level-2 tiles of mediterranean-west | 600,509 | 746,048 | 1.24 |
| Cartagena's level 2 | 9,104 | 18,743 | 2.06 |

Cartagena's level 2 is a small piece, cut by its box and by the sea, and rugged. The 1.90
and 0.54 the reader gave were rates on a layer cut by the seen test.

**The estimate.** Assumptions: every land cell above the highest tide held, at 1.20 to 1.50
bytes a cell (the two whole measures, and a quarter more for the Alps behind the Ligurian
and Tyrrhenian coasts); and 127 ports' pieces at Cartagena's 1″ bytes each:

| Part | Low | High |
|---|---|---|
| Level 2 | 162 MB | 203 MB |
| Ports' pieces | 14.5 MB | 14.5 MB |
| **The whole chart** | **177 MB** | **218 MB** |

The most likely figure is about 182 MB, at the measured 1.24 B a cell.

**By region, level 2 alone,** every land cell above the highest tide held, at the two measured
rates and a quarter more (a region's ports' pieces add about 0.11 MB each):

| Region | Cells above the highest tide | Level 2 at 1.20 to 1.50 B a cell | Over 15 MiB |
|---|---|---|---|
| mediterranean-west | 30,206,344 | 36.2 to 45.3 MB | at every rate |
| balearics | 14,711,327 | 17.7 to 22.1 MB | at every rate |
| tyrrhenian | 12,224,228 | 14.7 to 18.3 MB | at the higher rates |
| gulf-of-lion | 11,755,642 | 14.1 to 17.6 MB | at the higher rates |
| channel-east | 9,097,873 | 10.9 to 13.6 MB | no |
| morocco-sallee | 8,194,440 | 9.8 to 12.3 MB | no |
| ligurian-sea | 6,325,369 | 7.6 to 9.5 MB | no |
| biscay-south | 4,984,463 | 6.0 to 7.5 MB | no |
| sicily | 4,883,715 | 5.9 to 7.3 MB | no |
| biscay-north | 4,569,691 | 5.5 to 6.9 MB | no |
| catalan-coast | 4,506,146 | 5.4 to 6.8 MB | no |
| channel-west | 4,233,272 | 5.1 to 6.3 MB | no |
| channel-mid | 3,891,228 | 4.7 to 5.8 MB | no |
| portugal | 3,839,456 | 4.6 to 5.8 MB | no |
| tunis-coast | 2,970,101 | 3.6 to 4.5 MB | no |
| sardinian-sea | 2,903,423 | 3.5 to 4.4 MB | no |
| morocco-noun | 2,132,331 | 2.6 to 3.2 MB | no |
| canaries | 1,012,202 | 1.2 to 1.5 MB | no |
| strait | 987,310 | 1.2 to 1.5 MB | no |
| morocco-mogador | 895,916 | 1.1 to 1.3 MB | no |
| morocco-larache | 549,344 | 0.7 to 0.8 MB | no |
| azores | 346,150 | 0.4 to 0.5 MB | no |
| madeira | 111,229 | 0.1 to 0.2 MB | no |
| salvages | 510 | 0.0 to 0.0 MB | no |

**What the 15 MiB line protects.** It is the heights layer's own bound a region, set beside the
depth tiles' 40 MiB rule (the lead's ruling B of step 0, provisional until two regions are
measured). Every tile is committed (the owner's ruling 5) and ships in every download (truth
7-800: the game opens the layer, so the downloads carry it), so the line bounds what each
region's heights add to the repository's history and to each player's download. With every
land point held, mediterranean-west and the balearics pass it at every rate, the tyrrhenian
and the gulf of Lion at the higher rates; every other region is under it. The size is measured
as each region is built.

### B. The lead's word on the proposals

- **B1:** each heights tile's bytes and SHA-256 are checked against the manifest's on load,
  before it is read (`HeightLayer._array`). The bytes are read once and parsed from memory.
  - Truth 7-965 adds the reader's tile with one value 100 m higher: refused.
  - **Named and left, for the lead to carry:** `Tile.load`, the depth tiles' loader, has the
    same gap. It checks no SHA-256 on load.
- **B2:** `FILL_OVER_MODEL_M` is retired.
- **B3:** no rule for the pits. They stay unheld. At 1″ there are 28 intertidal samples with
  the model over 5 m (with the raise), each beside the chart's water:

  | Place | Samples (N, W, model's height) |
  |---|---|
  | The Escombrera shore | 37.56167, 0.96139, 10.1 m; 37.56250, 0.96083, 9.1; 37.56278, 0.96056, 8.2; 37.56306, 0.96000, 8.6; 37.56389, 0.96111, 6.9; 37.56389, 0.95667, 15.4; 37.56583, 0.95500, 5.4; 37.56833, 0.95167, 5.4 |
  | West of the mouth | 37.57417, 1.01583, 6.1 m |
  | The harbour's mouth and the Podadera's foot | 37.58167, 0.97611, 19.3 m; 37.58278, 0.99056, 29.9; 37.58333, 0.98861, 12.5; 37.58389, 0.98778, 33.2; 37.58417, 0.98750, 38.3; 37.58472, 0.99917, 7.0; 37.58639, 0.98694, 22.1 |
  | Navidad and the Laxa | 37.58889, 0.97444, 6.3 m; 37.58917, 0.98972, 14.8; 37.58917, 0.97278, 48.5 |
  | Inside the harbour | 37.59333, 0.99000, 20.5 m; 37.59361, 0.99000, 13.3; 37.59361, 0.97139, 5.9; 37.59444, 0.97167, 7.1 |
  | The town's quays | 37.59861, 0.98611, 5.7 m; 37.59861, 0.98583, 7.1; 37.59917, 0.98750, 5.5; 37.59917, 0.98722, 5.8; 37.59944, 0.98778, 6.0 |

  - Each has two to five water neighbours.
  - The coast line there is the chart's (fault 99's kin), and a hole a sample wide is the
    view's stand-in to bridge.
  - The reader's 21 or 22 was counted on the layer of 48205cdd, cut by the seen test. These
    28 are on the layer that holds every land point.
- **B4:** the manifest's head now says what `build_hash` is: "the hash of the last FULL
  build by this tool (its code, the features, the overrides and the sources' fetches); a
  heights build leaves it". `build_charts.MANIFEST_HEAD` is written by both builds. No test
  yet; it comes with the next full build.
- **B5:** answered by the ruling.

### C. The small mends

- **C1:** "heights_dm" and "layer" are out of `knowledge.NOT_KINDS` (the file is as the
  trunk has it). The reach guard's scan in `tests/test_knowledge.py` skips `.npy` and `.npz`
  names, by the lead's ruling.
- **C3:** the loader checks a tile's own members against its name and its layer: `layer`,
  `south_sec`, `west_sec`, `step_sec`, `offset` and `unit_m`, each read within 4 KB and never
  as a pickle. Truth 7-965 adds a tile whose corner is not its name's.
- **C3, the band of 7-966:** it is now 0.01 m about 482.69 m. The place lies among four held
  samples (480.2, 483.3, 482.5 and 481.1 m), 0.08 of a sample north and 0.84 east of the
  first: bilinear, 482.69. The comment beside the test says so.
- **C4:** the window's cost is said in its contract: about 6 µs a cell, about a second for
  Cartagena's 1″ window, and tens of seconds for a region's level-2 window. The lead
  carries it.
- **C5, the licence:**
  - Article 9's first sentence is added to the note, which now quotes it whole.
  - `data/charts/heights/LICENCE.md` says where a player reads the notice today: nowhere
    yet, by fault 98.
  - The manifest's head no longer says "the attribution block the game shows in its about
    text".

### C6. What a player is served differently (declared)

The lookout and the coast's naming move with the two features. The lead's reader measured, on
50,000 sampled points near Cartagena:
- `in_sight` differs at 50,084 answers, `nearby` at 741 and `coast_at` at 562 (Roldán is
  now named there).
- **Roldán's place moved 1,063 m;** its old place read 0 m, the sea's edge. From a 30 m eye
  it rises at 57.11 miles for 57.90, and bears 1.18° more easterly from ten miles south of
  the mouth.
- **The Podadera rises at 31.13 miles for 26.10.**

**The Podadera's 90 m is the fort's ground,** the hill's top it stands on:
- the model's highest within 100 m of the point is 91.3 m, at 37.58361 N 0.99028 W, 72 m
  north-north-west of the point;
- the point itself, 37.583 N 0.990 W, reads 59.3 m in the layer today (28.8 m on the layer
  of 48205cdd), the model 69.1 m.
- **Proposed, not done:** the point moves to the fort's ground, 37.5836 N 0.9903 W. It came
  from memory, and the owner's rule lets the build move it; it moves on the lead's word,
  old beside new.

### C7. Corrected

- **The pits:** 28 at 1″ on this layer (B3), in place of "29 of 31".
- **mediterranean-west:** its level 2 is 36.2 to 45.3 MB with every land cell held (A7), in
  place of "15.5 to 23 MiB", which laid channel-west's seen share on the region; the
  reader's 17.7 to 25.8 MiB at my own rates is corrected by the same.

### The moved pins, old beside new, and the independent reader

| Truth | Old (48205cdd) | New | Why |
|---|---|---|---|
| 7-952 | refused in under 1.0 s | refused within 4 MB of memory | A6: no clock |
| 7-962 | a box's 49 samples, 9 lowered by 50 m | the area's 783 samples, the same 9 lowered by 50 m; a hill, the sea's edge and a work outside the area added | A2 |
| 7-963 | the tanks 73.1 m to 50.1; the town 45.3 to 23.0 | each work's whole record pinned: tanks 6,643 samples and 1,471 lowered; town 7,207 and 3,024; suburbs north 6,820 and 3,072, 45.3 m to 40.7. The highest of each area is a hill's, kept. Each work's step at most 7.0 m | A2 |
| 7-964 | the seen figures; "1s" held 65,665, "2" 7,239 | no seen figure; "1s" held 82,476, "2" 9,104; every sample held exactly where the chart has land above the tide | A1 |
| 7-965 | four faults, under 2.0 s | eight faults (the bytes, the SHA-256, the members), within 20 MB | A6, B1, C3 |
| 7-966 | 483.34 m ± 1.0 | 482.69 m ± 0.01, its measure beside it | C3 |
| 7-967 | built cells only to lie within 0.005° of the edge | every cell's case, every built cell the layer's own value, the planted smoothing caught | A4 |
| `test_knowledge` | `.npy` and `.npz` not skipped | skipped as file names | C1 |

**The independent reader** read both versions of every changed test and ran the file:
- **PASS:** 7-952, 7-952b, 7-956c, 7-957, 7-965, 7-966 and 7-968, and the knowledge guard's
  skip. No clock is read.
- **Four concerns,** each a check dropped without the design's reason. All four are
  restored, and the 44 tests pass:
  - 7-962 now pins the whole record again;
  - 7-963 pins each work's figures exactly;
  - 7-964 keeps the town behind the arsenal between 6 and 8 m;
  - 7-967 keeps `land`'s type, and on level 2's window the point reader's None on water and
    NaN outside the edge.
- **A limit it named, not mended:** 7-968's "no height from afar" bounds the answer above by
  the held samples within a cell, and not below. A water sample's datum may lawfully pull it
  lower.

### A7, added at 20:28: detail by distance from the water (a count and a document; nothing built)

**The line:** the distance of each level-2 land cell above the highest tide from the nearest
navigable water, which is the chart's own level-2 cells deeper than 2 m (the reader's line).
It is measured by the build's chamfer field (`build_charts.distance_field`, about 2% at its
worst angle) over each region's own level-2 tiles. Water beyond a region's tiles is not seen,
so a cell near another region's sea reads a little far. Overlapping regions count a cell in
each. The count is `band_count.py`, in scratch.

**Level-2 land above the highest tide, by distance from navigable water:**

| Region | Above the tide | 0-5 km | 5-10 km | 10-20 km | 20-40 km | 40-80 km | 80+ km |
|---|---|---|---|---|---|---|---|
| channel-west | 4,233,272 | 965,318 | 777,887 | 1,062,168 | 1,052,504 | 375,395 | 0 |
| channel-mid | 3,891,228 | 493,712 | 453,477 | 830,961 | 1,372,935 | 740,143 | 0 |
| biscay-north | 4,569,691 | 396,214 | 292,902 | 632,535 | 1,063,188 | 1,604,963 | 579,889 |
| biscay-south | 4,984,463 | 1,101,697 | 872,710 | 1,424,321 | 1,391,163 | 194,572 | 0 |
| portugal | 3,839,456 | 829,595 | 769,969 | 1,223,538 | 975,442 | 40,912 | 0 |
| madeira | 111,229 | 79,865 | 31,147 | 217 | 0 | 0 | 0 |
| canaries | 1,012,202 | 591,002 | 296,250 | 124,950 | 0 | 0 | 0 |
| salvages | 510 | 510 | 0 | 0 | 0 | 0 | 0 |
| azores | 346,150 | 307,780 | 38,370 | 0 | 0 | 0 | 0 |
| strait | 987,310 | 229,036 | 208,034 | 317,771 | 229,153 | 3,316 | 0 |
| channel-east | 9,097,873 | 536,873 | 610,498 | 1,227,726 | 2,042,739 | 2,872,230 | 1,807,807 |
| mediterranean-west | 30,206,344 | 973,647 | 954,443 | 1,826,551 | 3,561,451 | 6,052,790 | 16,837,462 |
| balearics | 14,711,327 | 795,789 | 582,733 | 884,785 | 1,376,634 | 2,587,430 | 8,483,956 |
| gulf-of-lion | 11,755,642 | 582,578 | 528,461 | 1,050,031 | 1,940,814 | 3,034,151 | 4,619,607 |
| ligurian-sea | 6,325,369 | 933,255 | 673,090 | 1,112,147 | 1,577,015 | 1,660,145 | 369,717 |
| tyrrhenian | 12,224,228 | 1,132,168 | 1,057,401 | 1,983,487 | 3,462,498 | 4,119,841 | 468,833 |
| catalan-coast | 4,506,146 | 197,135 | 192,086 | 380,354 | 817,332 | 1,581,231 | 1,338,008 |
| sardinian-sea | 2,903,423 | 285,910 | 267,644 | 508,885 | 963,016 | 877,968 | 0 |
| tunis-coast | 2,970,101 | 409,086 | 352,404 | 560,325 | 735,779 | 872,187 | 40,320 |
| sicily | 4,883,715 | 995,172 | 821,710 | 1,367,501 | 1,411,626 | 287,706 | 0 |
| morocco-larache | 549,344 | 107,309 | 111,809 | 189,452 | 139,967 | 807 | 0 |
| morocco-sallee | 8,194,440 | 276,531 | 295,038 | 581,948 | 1,146,940 | 1,957,362 | 3,936,621 |
| morocco-mogador | 895,916 | 172,811 | 143,507 | 249,157 | 311,121 | 19,320 | 0 |
| morocco-noun | 2,132,331 | 349,432 | 341,089 | 519,978 | 768,413 | 153,419 | 0 |
| **whole chart** | **135,331,710** | **12,742,425** | **10,672,659** | **18,058,788** | **26,339,730** | **29,035,888** | **38,482,220** |

**The heights in MB, near band at level 2 and the rest at level 1, beside all at level 2.**
Assumptions:
- level 2 at 1.20 to 1.50 B a cell: channel-west and Murcia measured with every land cell
  held, and a quarter more for the mountains;
- level 1 at 1.79 to 2.71 B a cell: Murcia's model and channel-west's layer, each blocked to
  30″, measured;
- a level-1 cell is a hundred level-2 cells' land;
- the ports' 1″ pieces, about 14.5 MB for the whole chart, are not in the table.

| Region | All at level 2 | Near 40 km | Near 20 km | Near 10 km | Near 5 km |
|---|---|---|---|---|---|
| channel-west | 5.1 to 6.3 | 4.6 to 5.8 | 3.4 to 4.2 | 2.1 to 2.7 | 1.2 to 1.5 |
| channel-mid | 4.7 to 5.8 | 3.8 to 4.7 | 2.2 to 2.7 | 1.2 to 1.5 | 0.7 to 0.8 |
| biscay-north | 5.5 to 6.9 | 2.9 to 3.6 | 1.6 to 2.1 | 0.9 to 1.1 | 0.6 to 0.7 |
| biscay-south | 6.0 to 7.5 | 5.8 to 7.2 | 4.1 to 5.1 | 2.4 to 3.0 | 1.4 to 1.8 |
| portugal | 4.6 to 5.8 | 4.6 to 5.7 | 3.4 to 4.3 | 2.0 to 2.5 | 1.0 to 1.3 |
| madeira | 0.1 to 0.2 | 0.1 to 0.2 | 0.1 to 0.2 | 0.1 to 0.2 | 0.1 to 0.1 |
| canaries | 1.2 to 1.5 | 1.2 to 1.5 | 1.2 to 1.5 | 1.1 to 1.3 | 0.7 to 0.9 |
| salvages | 0.0 to 0.0 | 0.0 to 0.0 | 0.0 to 0.0 | 0.0 to 0.0 | 0.0 to 0.0 |
| azores | 0.4 to 0.5 | 0.4 to 0.5 | 0.4 to 0.5 | 0.4 to 0.5 | 0.4 to 0.5 |
| strait | 1.2 to 1.5 | 1.2 to 1.5 | 0.9 to 1.1 | 0.5 to 0.7 | 0.3 to 0.4 |
| channel-east | 10.9 to 13.6 | 5.4 to 6.8 | 3.0 to 3.7 | 1.5 to 1.9 | 0.8 to 1.0 |
| mediterranean-west | 36.2 to 45.3 | 9.2 to 11.6 | 5.0 to 6.3 | 2.8 to 3.7 | 1.7 to 2.3 |
| balearics | 17.7 to 22.1 | 4.6 to 5.8 | 2.9 to 3.7 | 1.9 to 2.4 | 1.2 to 1.6 |
| gulf-of-lion | 14.1 to 17.6 | 5.1 to 6.4 | 2.8 to 3.5 | 1.5 to 2.0 | 0.9 to 1.2 |
| ligurian-sea | 7.6 to 9.5 | 5.2 to 6.5 | 3.3 to 4.2 | 2.0 to 2.5 | 1.2 to 1.5 |
| tyrrhenian | 14.7 to 18.3 | 9.2 to 11.6 | 5.2 to 6.5 | 2.8 to 3.6 | 1.6 to 2.0 |
| catalan-coast | 5.4 to 6.8 | 2.0 to 2.5 | 1.0 to 1.3 | 0.5 to 0.7 | 0.3 to 0.4 |
| sardinian-sea | 3.5 to 4.4 | 2.4 to 3.1 | 1.3 to 1.6 | 0.7 to 0.9 | 0.4 to 0.5 |
| tunis-coast | 3.6 to 4.5 | 2.5 to 3.1 | 1.6 to 2.0 | 1.0 to 1.2 | 0.5 to 0.7 |
| sicily | 5.9 to 7.3 | 5.5 to 6.9 | 3.9 to 4.8 | 2.2 to 2.8 | 1.3 to 1.6 |
| morocco-larache | 0.7 to 0.8 | 0.7 to 0.8 | 0.5 to 0.6 | 0.3 to 0.3 | 0.1 to 0.2 |
| morocco-sallee | 9.8 to 12.3 | 2.9 to 3.6 | 1.5 to 1.9 | 0.8 to 1.1 | 0.5 to 0.6 |
| morocco-mogador | 1.1 to 1.3 | 1.1 to 1.3 | 0.7 to 0.9 | 0.4 to 0.5 | 0.2 to 0.3 |
| morocco-noun | 2.6 to 3.2 | 2.4 to 3.0 | 1.5 to 1.8 | 0.9 to 1.1 | 0.5 to 0.6 |
| whole chart | 162.4 to 203.0 | 82.6 to 103.6 | 51.4 to 64.8 | 30.1 to 38.2 | 17.5 to 22.4 |

- **all at level 2:** over 15 MiB: mediterranean-west, balearics, gulf-of-lion (high), tyrrhenian (high).
- **near 40 km:** over 15 MiB: none.
- **near 20 km:** over 15 MiB: none.
- **near 10 km:** over 15 MiB: none.
- **near 5 km:** over 15 MiB: none.

**What the 15 MiB line protects** is said above: each region's addition to the repository's
history and to every download.

**My judgement:**
- **Level 1 flattens the first range.** It is a grid of about 900 m. It takes off a third to
  half of the first range's height as it stands against the sky from five to ten miles off.
  - Seen from 37.45 N 0.985 W at a 30 m eye (eight miles south of Cartagena's mouth), the
    skyline at level 2 and at level 1:

    | Bearing | Ridge distance | Level 2 | Level 1 |
    |---|---|---|---|
    | 010° | 15 km | 39.9′ (a 220 m ridge) | 17.4′ (122 m) |
    | 020° | 13 km | 49.0′ (230 m) | 32.8′ (169 m) |
    | 045° | 20 km | 40.7′ (298 m) | 23.3′ (202 m) |
    | 345° (Roldán's shoulder) | 16 km | 52.6′ | 33.2′ |

  - The ridge's notches fill, and its peaks become rounded humps.
  - The whole profile, bearings 300° to 055° every 5°, is in scratch (`level1.py`).
- **A middle grid is worth its cost.** Over the same bearings:

  | Grid | Ridge lost | Bytes a cell | Share of level 2's bytes for the same land |
  |---|---|---|---|
  | 9″ | 2 to 9′ | 1.47 | about 16% |
  | 15″ | 5 to 16′ | 1.60 | about 5% |
  | Level 1 | 8 to 22′ | 1.79 | about 1.4% |

- **My proposal, if the owner wants the saving:** a near band at level 2, then a 15″ band to
  40 km or so, then level 1 beyond. The first range keeps most of its line for a twentieth
  of level 2's bytes, and the far mountains, which show only as the far skyline, cost
  nearly nothing.
- **Withdrawn (12 December):** the owner has dropped the banding, and the data's reader
  found the coarse grids' highest point overshoots the skyline. See "The readers of
  3c921dcb" below.

**What it would touch, if ordered later:**
- **The format:** two new layer keys in `HEIGHT_LAYERS` (15″ and level 1's 30″), with each
  piece's band written in the manifest as the region it covers.
- **The reader's contract:** the point reader already takes the finest layer whose piece
  covers the point. It would take it by the band instead, and never blend across the band's
  edge.
  - The window would answer each cell of the layer asked, and NaN where that layer is not
    built. So a view that draws across the edge asks two windows, and must join them
    itself (a seam of up to the coarse grid's loss: tens of metres on a ridge).
  - The truths of the straddling window (7-967) would be written again, for each band's edge.
- **The build:** it would take the distance field above, choose each cell's band, and write
  the coarser layers by the mean of the model over each cell, as level 2 is written now. The
  intertidal and the works stay as they are.
- **The figures:** each band's cells and bytes, by region, in the manifest, so that the size
  is measured as each region is built.

### The lead's ruling of 21:00

#### 1. The fourth case, told apart (built, d2d52c70)

`LandHeights` is now `(heights, land, built)`. `built` is True where a piece built on the
layer has the cell's centre in its box. A caller tells four cases apart from the masks alone:

| Case | Test |
|---|---|
| Water | `~land` |
| Land with a built height | `land & isfinite(heights)` |
| The ground between the tides where a layer is built | `land & built & isnan(heights)` |
| Land where no layer is built | `land & ~built` |

The ground between the tides has its drying height in the depth chart's own reading
(`elevation_at`).

- **The point's match is `Chart.heights_built_at(pos)`,** a public reader named in 7-955's
  list. Where `land_height_at` answers NaN, True means the ground between the tides and False
  means land where no layer is built.
- **Truth 7-967** checks `built` cell by cell in both straddling windows:
  - no cell outside the box is built, and every cell inside is;
  - on level 2's window, the point reader's `heights_built_at` agrees cell by cell;
  - the four cases are counted.
- **Truth 7-968** checks that all 1,036 samples between the tides in the box read NaN with
  `heights_built_at` True, and that land outside the piece reads NaN with it False.

#### 2. The band's table, with the viewer's conditions

The table adds near bands of 40 and 55 km, and beside each a middle grid of 15″ beyond the
band in place of level 1.

**The bytes a cell:**
- level 2: 1.20 to 1.50, measured;
- 30″: 1.79 to 2.71, measured;
- 15″: 1.60 measured on Murcia, and 2.42 an estimate. That high figure is Murcia's 1.60
  scaled by level 1's ratio between channel-west and Murcia (1.51).

A 15″ cell is 25 level-2 cells' land, and a 30″ cell a hundred. The ports' 1″ pieces, about
14.5 MB, are not in the table. The figures are MB, each "rest 30″ / rest 15″".

| Region | All at level 2 | Near 5 km: rest 30″ / rest 15″ | Near 10 km: rest 30″ / rest 15″ | Near 20 km: rest 30″ / rest 15″ | Near 40 km: rest 30″ / rest 15″ | Near 55 km: rest 30″ / rest 15″ |
|---|---|---|---|---|---|---|
| channel-west | 5.1–6.3 | 1.2–1.5 / 1.4–1.8 | 2.1–2.7 / 2.3–2.9 | 3.4–4.2 / 3.5–4.3 | 4.6–5.8 / 4.7–5.8 | 5.0–6.2 / 5.0–6.2 |
| channel-mid | 4.7–5.8 | 0.7–0.8 / 0.8–1.1 | 1.2–1.5 / 1.3–1.7 | 2.2–2.7 / 2.3–2.9 | 3.8–4.7 / 3.8–4.8 | 4.4–5.5 / 4.4–5.6 |
| biscay-north | 5.5–6.9 | 0.6–0.7 / 0.7–1.0 | 0.9–1.1 / 1.1–1.4 | 1.6–2.1 / 1.8–2.3 | 2.9–3.6 / 3.0–3.8 | 3.8–4.7 / 3.8–4.8 |
| biscay-south | 6.0–7.5 | 1.4–1.8 / 1.6–2.0 | 2.4–3.0 / 2.6–3.3 | 4.1–5.1 / 4.2–5.3 | 5.8–7.2 / 5.8–7.2 | 6.0–7.5 / 6.0–7.5 |
| portugal | 4.6–5.8 | 1.0–1.3 / 1.2–1.5 | 2.0–2.5 / 2.1–2.6 | 3.4–4.3 / 3.5–4.3 | 4.6–5.7 / 4.6–5.7 | 4.6–5.8 / 4.6–5.8 |
| madeira | 0.1–0.2 | 0.1–0.1 / 0.1–0.1 | 0.1–0.2 / 0.1–0.2 | 0.1–0.2 / 0.1–0.2 | 0.1–0.2 / 0.1–0.2 | 0.1–0.2 / 0.1–0.2 |
| canaries | 1.2–1.5 | 0.7–0.9 / 0.7–0.9 | 1.1–1.3 / 1.1–1.3 | 1.2–1.5 / 1.2–1.5 | 1.2–1.5 / 1.2–1.5 | 1.2–1.5 / 1.2–1.5 |
| salvages | 0.0–0.0 | 0.0–0.0 / 0.0–0.0 | 0.0–0.0 / 0.0–0.0 | 0.0–0.0 / 0.0–0.0 | 0.0–0.0 / 0.0–0.0 | 0.0–0.0 / 0.0–0.0 |
| azores | 0.4–0.5 | 0.4–0.5 / 0.4–0.5 | 0.4–0.5 / 0.4–0.5 | 0.4–0.5 / 0.4–0.5 | 0.4–0.5 / 0.4–0.5 | 0.4–0.5 / 0.4–0.5 |
| strait | 1.2–1.5 | 0.3–0.4 / 0.3–0.4 | 0.5–0.7 / 0.6–0.7 | 0.9–1.1 / 0.9–1.2 | 1.2–1.5 / 1.2–1.5 | 1.2–1.5 / 1.2–1.5 |
| channel-east | 10.9–13.6 | 0.8–1.0 / 1.2–1.6 | 1.5–1.9 / 1.9–2.5 | 3.0–3.7 / 3.3–4.2 | 5.4–6.8 / 5.6–7.1 | 6.8–8.5 / 6.9–8.7 |
| mediterranean-west | 36.2–45.3 | 1.7–2.3 / 3.0–4.3 | 2.8–3.7 / 4.1–5.6 | 5.0–6.3 / 6.2–8.2 | 9.2–11.6 / 10.2–13.2 | 12.3–15.5 / 13.2–16.9 |
| balearics | 17.7–22.1 | 1.2–1.6 / 1.8–2.5 | 1.9–2.4 / 2.5–3.4 | 2.9–3.7 / 3.5–4.6 | 4.6–5.8 / 5.1–6.5 | 5.7–7.2 / 6.2–7.9 |
| gulf-of-lion | 14.1–17.6 | 0.9–1.2 / 1.4–2.0 | 1.5–2.0 / 2.0–2.7 | 2.8–3.5 / 3.2–4.2 | 5.1–6.4 / 5.4–6.9 | 6.4–8.1 / 6.7–8.5 |
| ligurian-sea | 7.6–9.5 | 1.2–1.5 / 1.5–1.9 | 2.0–2.5 / 2.2–2.9 | 3.3–4.2 / 3.5–4.4 | 5.2–6.5 / 5.3–6.6 | 6.2–7.8 / 6.3–7.9 |
| tyrrhenian | 14.7–18.3 | 1.6–2.0 / 2.1–2.8 | 2.8–3.6 / 3.3–4.3 | 5.2–6.5 / 5.5–7.0 | 9.2–11.6 / 9.5–11.9 | 11.6–14.5 / 11.7–14.7 |
| catalan-coast | 5.4–6.8 | 0.3–0.4 / 0.5–0.7 | 0.5–0.7 / 0.7–1.0 | 1.0–1.3 / 1.2–1.5 | 2.0–2.5 / 2.1–2.7 | 2.7–3.4 / 2.8–3.5 |
| sardinian-sea | 3.5–4.4 | 0.4–0.5 / 0.5–0.7 | 0.7–0.9 / 0.8–1.1 | 1.3–1.6 / 1.4–1.8 | 2.4–3.1 / 2.5–3.1 | 3.1–3.9 / 3.1–3.9 |
| tunis-coast | 3.6–4.5 | 0.5–0.7 / 0.7–0.9 | 1.0–1.2 / 1.1–1.4 | 1.6–2.0 / 1.7–2.1 | 2.5–3.1 / 2.5–3.2 | 3.0–3.8 / 3.0–3.8 |
| sicily | 5.9–7.3 | 1.3–1.6 / 1.4–1.9 | 2.2–2.8 / 2.4–3.0 | 3.9–4.8 / 3.9–4.9 | 5.5–6.9 / 5.5–6.9 | 5.9–7.3 / 5.9–7.3 |
| morocco-larache | 0.7–0.8 | 0.1–0.2 / 0.2–0.2 | 0.3–0.3 / 0.3–0.4 | 0.5–0.6 / 0.5–0.6 | 0.7–0.8 / 0.7–0.8 | 0.7–0.8 / 0.7–0.8 |
| morocco-sallee | 9.8–12.3 | 0.5–0.6 / 0.8–1.2 | 0.8–1.1 / 1.2–1.6 | 1.5–1.9 / 1.8–2.4 | 2.9–3.6 / 3.1–4.0 | 3.8–4.8 / 4.0–5.1 |
| morocco-mogador | 1.1–1.3 | 0.2–0.3 / 0.3–0.3 | 0.4–0.5 / 0.4–0.5 | 0.7–0.9 / 0.7–0.9 | 1.1–1.3 / 1.1–1.3 | 1.1–1.3 / 1.1–1.3 |
| morocco-noun | 2.6–3.2 | 0.5–0.6 / 0.5–0.7 | 0.9–1.1 / 0.9–1.2 | 1.5–1.8 / 1.5–1.9 | 2.4–3.0 / 2.4–3.0 | 2.6–3.2 / 2.6–3.2 |
| whole chart | 162.4–203.0 | 17.5–22.4 / 23.1–31.0 | 30.1–38.2 / 35.3–46.0 | 51.4–64.8 / 55.8–71.3 | 82.6–103.6 / 85.7–108.3 | 98.5–123.4 / 101.0–127.2 |

**Over the 15 MiB line:**
- With everything at level 2: mediterranean-west and balearics; tyrrhenian and gulf-of-lion
  at the higher rates.
- With a near band of 5 to 40 km: none, at 30″ or 15″.
- With a near band of 55 km: none at 30″. At 15″, mediterranean-west at the high rate only.

**The highest point or the mean.** I would hold a coarse cell's highest point. A mean lowers
each summit the offing sees. *(Corrected on 12 December: holding the highest point does not
cure the skyline, it overshoots it. See "The readers of 3c921dcb" below.)*
- **Roldán's 483.3 m** (with the raise), as one cell:

  | Cell | By the mean | By the highest |
  |---|---|---|
  | 30″ | 344.5 m | 483.3 m |
  | 15″ | 393.1 m | 483.3 m |
  | 3″ (level 2) | 478.8 m | 483.3 m |

- **The cost of the highest point,** on Murcia's model: about 2% more bytes at level 2
  (1.286 to 1.308 B a cell), and 3 to 4% at 15″ and 30″.
- **What it does besides:** it stands every flank cell at its upper edge. Each hill is
  fattened by up to half a cell, and so is the land's line along a steep shore. At 15″ or 30″,
  beyond a band of sea-level shore, that is the skyline's own shape. At level 2 it is not
  wanted on the shore.

**What is already built: level 2's cells are means,** as the viewer says: of the model at nine
points within each 3″ cell. Against the 1″ layer, Cartagena's five highest summits, each at
least 800 m from the others:

| Summit | 1″ | Level-2 cell | Lower by |
|---|---|---|---|
| Roldán, 37.58778 N 1.04056 W | 483.3 m | 478.8 m | 4.5 m |
| 37.58917 N 1.05583 W | 397.5 m | 376.3 m | 21.2 m |
| 37.59472 N 0.93028 W | 297.3 m | 292.1 m | 5.2 m |
| 37.58139 N 0.96528 W | 290.4 m | 283.8 m | 6.6 m |
| 37.58722 N 0.92833 W | 278.4 m | 248.3 m | 30.1 m |

- **It matters on the wide coast:** there level 2 is the finest grid, and a sharp peak loses
  up to 30 m.
- **What holding the highest point at level 2 would cost and change:** about 2% of the layer's
  bytes. It would fatten every slope by half a cell, which shifts the land's line on steep
  shores.
- **I would propose instead:** a cell keeps the highest of its nine where it is a summit
  (higher than its eight neighbours' highest), and the mean elsewhere. Summits are then kept
  and slopes are not fattened, at about the same cost.
- Not built.

### The lead's list of 21:25: the licence, for the credits section

**No source asks for more than a credits section a player can open, with the notices beside
the data in the repository and in every download.** None asks that its notice be drawn with
the data, that a link be live, or that a logo be shown. The table is
`docs/references/licences/shown-and-carried.md`. It is a reading of the texts, not legal
advice.

1. **EMODnet's words.** The attribution (`build_charts.SOURCES`, the manifest's source entry
   and its `attribution`) now reads, after the DOI: "licensed under the Creative Commons
   Attribution 4.0 International licence (CC BY 4.0,
   https://creativecommons.org/licenses/by/4.0/); changed here: resampled to the chart's grids
   and merged with other sources. Do not use for navigation." That meets CC BY 4.0's sections
   3(a)(1)(B) and (C). Truth 7-961 pins the words.
2. **The table:** for each source the build names, what is shown to the public and how, what
   goes with the data, and whether the credits section meets it.
   - **GEBCO:** an acknowledgement in its own form.
   - **EMODnet:** the creator, the licence named with its URI, and the change, "in any
     reasonable manner". The URI need not be a live link.
   - **Copernicus:** Article 6(a) and (b), the notice, "inform the General Public of the
     source", in no stated manner; 6(c), the liability sentence in the notice the data go out
     under; 6(e), the same bound on whoever passes the data on.
   - **SHOM's HOMONIM and Histolitt:** named in the build and not fetched, so nothing is
     shown.
3. **Where a player reads the notices:** "in the game's credits section, not yet built,
   carried fault 98". It is said so in `data/charts/heights/LICENCE.md`, the manifest's head,
   the licence note, `docs/references/Charts.md` and `build_charts`' docstrings. The manifest's
   head is rewrapped (`build_charts.MANIFEST_HEAD`).
4. **The stamps.**
   - **The game's build stamp** (`freesail.core.world.rules_fingerprint`, over `freesail/`
     and `data/`) moves with this pass, the manifest and the code alike. It is given with
     the hash.
   - **The chart build's own `build_hash`,** computed as the build computes it, is now
     09f9710640176e68 (3380d1058ed21a4a on the trunk). The manifest still records
     aeb1e9676898bb7b, the last full build's, as its head now says.

### The gate on eb163ca7

The second pass (the list of 19:46, the owner's word of 19:51, the measures of 20:28 and
21:00, the fourth case, the licence of 21:25) is whole at eb163ca7. The trunk has moved since
ed201d4d only in `client/`, `docs/dev/` and `tests/test_page_keys.py`, none of them a file of
this package, so it is not merged again. Each tier was run whole, in its own run, on eb163ca7:

| Run | Result | Time |
|---|---|---|
| `ruff check .`, `ruff format --check .` | clean | |
| the name sweep over the changed files | clean (branch names only) | |
| the fast tier whole (the audit's sampled grid in it) | 10,640 passed, 1 xfailed | 1:02:34 |
| the slow tier whole (`--slow -m "slow and not pace"`, the audit's full sweep in it) | 809 passed, 9 xfailed | 1:36:53 |
| the pace tests alone and last (`--slow -m pace`) | 16 passed | 0:05:41 |
| every depth tile's SHA-256, before and after | 2,547 of 2,547 byte for byte | |

**The stamps at eb163ca7:** the game's build stamp (`rules_fingerprint()`) is
0c6a7c4c36bc4419; the chart build's own `build_hash` computes to 09f9710640176e68 (the
manifest records aeb1e9676898bb7b, the last full build's). This section is a document only:
it moves neither stamp nor any test.

### The readers of 3c921dcb (the lead, 12 December, 00:54)

The data's reader passed it with findings; the engine's reader failed it on two small things
in the reader's contract and its pin. One commit on top mends them: tests, the contract and
documents. No tile is rebuilt and no data moves.

**A1. A point and a coarser window.** At level 2's 16,128 cell centres in the piece, the
point's reader and level 2's window agree on water at every one. On land they differ in case
at 30: at 21 the window is NaN and the point a number, at 9 the other way. Where both give
numbers (9,095), they differ by 0.53 m in the median and 10.6 m at most. I measured the same
figures. The point reads the finest layer built there, and that is ruled right. The contract
now says it, in `land_height_at`, `land_heights_window` and `docs/references/Charts.md`:
- a point is answered from the finest layer built there;
- a window is answered from the layer asked for, on its own grid;
- so they agree at the finest layer's samples, and a coarser window inside a finer piece
  differs from the point on land by the grids' difference.

Truth 7-968 pins the agreement at the 1″ samples, as before, and now pins level 2's too:
water agrees at every centre, the five counts are exact, and the median and the most hold.
The docstrings' words are pinned.

**A2. 7-967 checks every cell** of level 2's straddling window against the point. It had
checked one cell in nine.

**A3. 7-965 damages a tile of each layer.** Its eight faults now run on a "1s" tile and on a
"2" tile, sixteen cases. With the SHA-256 check skipped for layer "2" alone, the flipped byte
in the "2" tile now fails the test; before, every test passed.

**A4. The words for "NaN and built".** At a sample the ground is between the datum and the
highest tide. Between samples that need not hold. The engine's reader found, of 40,000 random
points, 6 land points more than a metre above the datum that read NaN with
`heights_built_at` true (one at 16.31 m, its nearest sample intertidal). It also found 13 of
212 intertidal points between samples that read numbers. The contract now says what is so:
built, and no height at this point, because the sample nearest it is between the tides or no
held sample is left within a cell. A caller takes the depth chart's own height there
(`elevation_at`).

**A5. `docs/references/Charts.md`** now gives the four cases, `built` and `heights_built_at`.

**A6. 7-963 pins the works' ground itself.** Each area's highest point is a hill's, kept, so
the record's figures would pass with the works put back. It now pins five named samples, the
model's height before beside the layer's after. The layer stands 0.3 m above the model there,
by the raise to the datum.

| Work | Sample (arc-seconds) | Model | Layer |
|---|---|---|---|
| The tanks' highest lowered | 135292 N, −3377 E (37.58111 N 0.93806 W) | 63.5 m | 47.3 m |
| The tanks, most lowered | 135285, −3352 (37.57917 N 0.93111 W) | 44.0 m | 24.4 m |
| The town, most lowered | 135394, −3549 (37.60944 N 0.98583 W) | 34.1 m | 9.9 m |
| The town's highest lowered | 135345, −3454 (37.59583 N 0.95944 W) | 55.3 m | 44.7 m |
| North of the town's area | 135419, −3536 (37.61639 N 0.98222 W) | 25.8 m | 12.8 m |

**A7. The coarse grids, corrected.** I wrote that holding a coarse cell's highest point would
keep the skyline. The data's reader drew the skyline from my own eye point and found it is
not so. Holding the highest point overshoots the skyline:
- **Against level 2,** the 15″ grid raises the skyline by up to 33.8′ of arc (median 5.8′),
  and the 30″ grid by up to 36.1′. At 005° the 15″ skyline reads 54.2′ where level 2 reads
  20.3′. Each block's top is pulled 450 to 900 m nearer the eye.
- **By the mean,** the coarse grids lose up to 17.3′ (15″) and 22.8′ (30″).
- **A coarse grid looks like level 2** within two minutes of arc only when the coarse land is
  35 to 40 miles off.

My proposals of three bands, and of holding the highest point at summits only, are not to be
built. The owner has dropped the banding. Every region is built at full detail (level 2, and
the ports' 1″ pieces), and cut down afterwards only if it proves needed.

## Step 2: channel-west, and first the items from step 1b's gate

The lead's word of 2026-12-12, 05:43: step 1b merged (the trunk's f0d30fc9, its record
2204b528); step 2 is channel-west, every land point at full detail; the inland taken as the
model gives it; each region built once, the bytes rewritten said. The branch was brought to
the trunk's 2204b528 (a fast-forward: the trunk held 26c39052).

### Where the coast ends, proposed (sent to the lead at 05:46; ruling awaited)

The coast, for hand work: the land within **5 km of navigable water** (the chart's level-2
depth over 2 m) and any land within 300 m of any chart water (the drying estuaries' banks),
with each port's 1″ piece whole. Measured on channel-west's level-2 grid with the model's
heights at its centres (scratch `coastband.py`, `coastband2.py`):

| Distance | Share of the land above the tide (4,233,272 cells) |
|---|---|
| 2 km | 9.0% |
| 3 km | 13.9% |
| 5 km | 22.8% |
| 8 km | 34.3% |
| 10 km | 41.2% |

- **Highest ground left out at any distance from 1 to 20 km:** High Willhays on Dartmoor,
  617 m at 50.6854 N 4.0112 W, 32 km from navigable water; its top above the sea horizon from a
  3 m eye to about 37 nm offshore.
- **Highest just beyond 5 km:** Hensbarrow Down above St Austell Bay, 364 m at 50.3829 N
  4.8129 W, 7.4 km in, above the horizon to about 39 nm offshore; the model's surface there
  carries the china-clay tips, modern works, which the rule leaves.
- **At 3 km the line cuts Ménez-Hom,** 326 m at 48.2196 N 4.2346 W, 3.4 km from Douarnenez Bay;
  at 5 km it is in.
- **The widest estuary:** the Aulne above the Rade de Brest, its water under 2 m from about
  48.24 N 4.10 W, the bank there 7.7 km from navigable water; the 300 m rule takes it in (368
  cells, 2 km², beyond 5 km).
- **The sources:** the region's ten land tiles of the model are in the cache, checked by their
  bytes as fetched: N48 W004 to W006 (Ushant in N48 W006), N49 W006 (the Lizard) and W007
  (Scilly), N50 W004 to W006; N48 W007, N49 W004 and W005 and N50 W007 are open sea and the
  bucket has none. (The note to the lead put Ushant in N49 W006: corrected here.) The Channel
  Islands lie east of 3 W, in channel-mid, not in this region. No port piece exists yet for
  Falmouth, Plymouth or Brest.

### a to e, in this hash

**a. The window's words for "built, no height", made true.** `LandHeights` and
`land_heights_window` said that such a cell's centre is the layer's own sample and ground
between the datum and the highest tide. On level 2 that is not so: `land` is the chart's test at
the centre by its finest level, while the layer holds a cell only where level 2's own value
stands above the highest tide. At 12 of level 2's 116 such cells in Cartagena's piece the chart
reads the centre above the tide while level 2's own cell is under water (counted again here: 12
of 116). The words now say the rule as it is, for each layer, and that the caller takes the
depth chart's own height there.

**b. 7-968's median as a band:** within 0.02 of 0.53 (measured 0.5250), and the most within 0.05
of 10.6.

**c. 7-963's empty check dropped:** `after < model - 10` compared two figures written in the
test. Nothing in the repository holds the model, so the model's figure stays in the table as a
record and the check on it is gone; the layer's figure after is still pinned at each sample.

**d. The data:**
- **The block west of the tank farm** (37.5700 to 37.5714 N, 0.9450 to 0.9464 W, to 25.5 m):
  a work of its own, `escombreras-west-block` (37.5685 to 37.5725 N, 0.9480 to 0.9440 W). The
  build lowered 95 of its 210 samples, by 20.3 m at most (4.3 m mean), on no ground of relief,
  and left no new step over 0.8 m. Widening the tank farm's area to 37.568 N instead also took a
  mound by the shore at 37.5694 N 0.9267 W that no reader named, so it was not done.
- **The bump at 37.5853 N 0.9997 W: left, and listed unmended.** It is a knoll to 35.0 m by the
  model, 15 m over the saddle behind it, on a slope from 42 m to the water: ground of relief. A
  trial area about it lowered only its seaward flank, by up to 12.7 m, and kept its top, leaving
  a step that was not there. The rule cannot take it out without harm; it waits for a source
  that places a work there.
- **The Podadera's point moved** to 37.5836 N 0.9903 W, the fort's ground, 72 m from the old
  point; the layer reads 90.9 m there. The features' index is unchanged (the same cell).
- **The pits, counted again: 31,** as the data reader makes them. They are the intertidal
  samples of the 1″ piece where the model's ground with the raise stands over 5 m. Step 1b's
  table said "the model over 5 m (with the raise)" and counted 28, but its rule left the raise
  out. That was my error. Counted with the raise, or on the model before the works, the count is
  31. No rule for them is built (B3 stands).

**e. The licences:**
- **Every source the chart is made from names its licence in the manifest.** The tide's two
  sources join it: TICON (CC BY 4.0) and the Shom's RAM, 2025 edition (Licence Ouverte 2.0). So
  does the period charts and pilots' entry, out of copyright by their age
  (`docs/references/licences/period-works.md`). Each carries `held` where it is kept, in place
  of a fetch.
- **Both tools now write every source** through one function (`build_charts.source_record`).
  So a source added to the build's table reaches the manifest by whichever tool writes next: a
  heights build wrote this manifest.
- **The attribution** (the credits tab shows it as it is) now carries each source's clause:
  - GEBCO's grid: "placed in the public domain by GEBCO's terms of use; not to be used for
    navigation";
  - the Copernicus model: its licence named (COP-DEM-GLO-30-F) and the change said;
  - TICON: its citation, licence and change;
  - the RAM: its source and edition;
  - the period works' sentence.
- **CC BY's items "if supplied"** are said in `shown-and-carried.md`, one by one.
- **Open:** the Licence Ouverte asks for the RAM's date of last update. The tree records only
  the 2025 edition. data.gouv.fr refused this machine's connection three times on 2026-12-12,
  so the day is not read. (Read on 2026-12-22: 6 June 2024, now in the attribution.)
- **Nothing beside the data names the game's own licence:** the MIT sentences are gone from
  `data/charts/heights/LICENCE.md` and the Copernicus note, and 7-961 pins that neither they nor
  the manifest name one.

**The bytes rewritten by this hash:** two tiles of Cartagena's piece, 10,128 bytes. They are
`1s/134752_-3904.npz` (6,546 to 6,514 B; the block) and `2/133728_-4416.npz` (3,614 B, its
means moved with the ground). The other four tiles are byte for byte, and so are the 2,547 depth
tiles. Held counts are unchanged: "1s" 82,476 and "2" 9,104.

**Moved pins, old beside new:**

| Truth | Old | New | Why |
|---|---|---|---|
| 7-961 | "not under the repository's MIT licence" stands beside the tiles | the tiles "go out under the terms of the licence they were made under", and no file beside the data, nor the manifest, names the game's licence; the tide's and the period works' sources, each with its licence, in the attribution | e, and the owner's licence |
| 7-963 | three works, two unmended; `after < model - 10` | four works (the block's record pinned: 210 samples, 95 lowered, 31.4 m highest kept, 20.3 m most; and two samples of its top, 25.2 m by the model to 5.2 m in the layer, and 24.5 to 4.8); three unmended, the bump named; the empty check gone | c, d |

**The independent reader** (a reader other than me, on d5894c2d) ran the four and passed each:
7-968 (a real figure in a band), 7-963 (only the empty check dropped), 7-966 (the old point
reads 59.3 m, so moving it back fails) and 7-961 (restoring the MIT sentence fails its check on
the three files). **One gap, mended in the next commit:** nothing read the layer inside the new
block, whose record's highest is a hill's edge kept, so a layer rebuilt with the block standing
would have passed. Two samples of its top are pinned now. It noted, not asked: the "go out under
the terms" phrase was in the file before, so the guard is the check that no licence of the game
is named; and the loop over the attributed sources leaves HOMONIM and Histolitt, which are not
attributed (not used), to the older checks.
| 7-966 | the Podadera at 37.583 N 0.99 W | at 37.5836 N 0.9903 W, the layer 90.9 m there | d |
| 7-968 | the median rounded to 0.53 | within 0.02 of 0.53 | b |

### Channel-west, built (the lead's ruling of 06:23)

**The ruling:**
- The coast ends where proposed. Hensbarrow's tips are left as the model has them, and listed.
- The ports' pieces are taken from where the game is played.
- The works pass is by the game's years, 1792 to 1825.
- The heights follow the depth chart at the Plymouth breakwater.

**Built:** the region at level 2 over its bounds (48 to 51 N, 7 to 3 W), every land cell above
the highest tide, and six port pieces at 1″. The tool now builds a piece of either layer
alone. A region's level 2 is built tile by tile, its ground with the works where an area meets
the tile, and each feature's reading on a ground of its own. Cartagena's piece, rebuilt by the
changed tool, is byte for byte.

| Piece | Layer | Box | Held | Why this box |
|---|---|---|---|---|
| channel-west | 2 | 48–51 N, 7–3 W | 3,374,741 cells | the owner's word: every land point at full detail |
| falmouth | 1″ | 50.02–50.27 N, 5.22–4.90 W | 652,844 | the harbour patch's box: the outer road, Carrick Road, St Just Pool, the Helford |
| plymouth | 1″ | 50.28–50.42 N, 4.28–4.05 W | 227,700 | the patch's box: the Sound, Cawsand Bay, the Hamoaze, the Cattewater |
| brest | 1″ | 48.25–48.42 N, 4.85–4.40 W | 420,981 | the patch's box: the road, the Goulet, Bertheaume, Camaret |
| st-marys | 1″ | 49.85–49.99 N, 6.42–6.22 W | 16,087 | the patch's box: St Mary's road and sound |
| roscoff | 1″ | 48.55–48.76 N, 4.07–3.78 W | 498,387 | Roscoff's patch and Batz's road, with Morlaix's river to three miles (`morlaix.yaml`, the lugger's scenario) |
| dartmouth | 1″ | 50.30–50.50 N, 3.66–3.42 W | 305,415 | no patch: Dartmouth's harbour and the Range, and Torbay with Brixham's road, each to three miles |

**Left at level 2,** each because no port file or scenario uses it as a port:
- Ushant;
- Douarnenez;
- the Pierres Noires (rocks west of the Brest piece; named by `brest.yaml` as a mark, not a
  road);
- the Lizard;
- Penzance and Mount's Bay;
- Fowey;
- the scenarios' offing points (all at sea).

**Sizes as built:**

| Layer | Tiles | Bytes |
|---|---|---|
| Level 2 | 35 | 4,107,895 |
| 1″ | 40 | 2,107,966 |
| Together | 75 | 6,215,861 (5.9 MiB) |

The region does not reach the 15 MiB line. Level 2's highest is 618.9 m (High Willhays, with
the raise). The intertidal cells number 84,073 and those at the floor 20,005.

**The bytes this hash rewrites:**
- channel-west's 75 new tiles, 6,215,861 bytes;
- Cartagena's two tiles from a to e, 10,128 bytes.

No other tile moved: the 2,547 depth tiles and Cartagena's other four are byte for byte.

**The works, by the period** (`data/charts/works/channel-west.yaml`). Each area is drawn about
the works' ground from the build's own picture of the model, and named by place (judgement: no
sheet of today's was read for them).

| Work | Date | Samples (lowered) | Highest kept | Most lowered |
|---|---|---|---|---|
| Brest's town roofs on the plateau | rebuilt after 1944 | 35,225 (12,545) | 103.5 m | 23.0 m |
| Plymouth's, Stonehouse's and the Dock's roofs on their plain | rebuilt after 1941 | 19,440 (4,854) | 104.2 m | 15.7 m |
| Royal William Yard | 1826–35 | 576 (189) | 17.6 m | 11.1 m |
| East of the Cattewater (Cattedown's tanks, Turnchapel's depot, Mount Batten's hangars, Plymstock's cement works) | 20th c. | 18,697 (4,795) | 103.7 m | 29.8 m |
| Falmouth Docks' sheds | from 1858 | 3,171 (499) | 56.0 m | 8.4 m |
| Bloscon's terminal, Roscoff | 1970s | 990 (194) | 19.7 m | 13.4 m |

- **No sample lowered on ground of relief.** Royal William Yard and Bloscon stand almost wholly
  on the chart's water (their reclaimed ground is the period's sea), so their held samples are
  lowered by at most 0.8 and 0.3 m.
- **Kept, as standing in the period:**
  - Brest's arsenal on the Penfeld's banks, excepted by two boxes, none of its samples lowered.
    What of it the model shows that is later: the arsenal's buildings and quays as rebuilt after
    1944. The Laninon extension west of the Penfeld's mouth and the commercial port's quays are
    the chart's water by the harbour patch, so neither is held. The Pont de Recouvrance (1954)
    spans the Penfeld's water.
  - Pendennis Castle and Mount Batten's tower, each excepted, none lowered.
  - Plymouth's Citadel and the Hoe, south of the town's area.
  - Devonport's dockyard (the 1690s on): its shore is the chart's water in the patch and holds
    no height.
- **The greatest new step a work leaves** is 8.2 m at Turnchapel (50.35806 N 4.10444 W). A
  depot sample is lowered from 13.0 to 4.8 m beside one kept at 13.7 m, where the relief gate's
  ramp meets the cliff behind. That is over Cartagena's 7.0 m, and it is said here, not tuned.
  The next are Brest's 6.8 m (48.39056 N 4.48500 W) and Plymouth's 6.2 m.
- **Unmended, listed for the readers** (the works file's `unmended`), the model's shape not
  telling woods from buildings there:
  - Devonport's 1960s tower blocks on the slope over the Hamoaze;
  - the roofs of Paignton, Preston and Brixham;
  - Dartmouth's naval college (1905, on ground of relief);
  - Hugh Town and Porthmellon;
  - the heights over Morlaix and its viaduct (1861).

**The Plymouth breakwater:** the depth chart has the Sound without it. The harbour patch
`plymouth-cawsand` returns its footprint to six fathoms by White's soundings of 1835 about the
work. Along the work's line today the chart reads 11.8 m of water, and no height is held (7-972).
No depth tile is changed. Whether the Sound has its breakwater is the owner's question, with the
period's data (milestone 7c).

**The features against the model** (the build's report, the 300 m reading, nothing in the
features changed):
- Of the region's 151 features with a height, the model contradicts 105, and none is a judged
  height by its own file's words.
- Most are towns and points whose figure is the place's own while the model's highest within
  300 m is the hill behind. Cawsand is 15 m against 75; Mevagissey and Fowey the same.
- Lights on rocks the model does not hold read 0: the Bishop, the Wolf, La Vieille.
- Points set off their land read 0 within 300 m: Nare Head, the Gull Rock, the Sept-Îles.
- All of them lie on the coast, so they are findings for the readers by the coast's rule, not
  mended here.

**Inland things of today seen from the sea:** the method's new section 7 holds the coast's rule
and the list. One entry so far: the St Austell clay tips.

**Moved pins:** none. 7-954 now reads every region's layer, not the Mediterranean's alone: the
same checks, over more tiles. New truths: 7-969 (every level-2 land cell above the tide held in
the region's bounds; the bytes), 7-970 (the ports' 1″ pieces, sampled; the held counts and the
bytes), 7-971 (the works by the period and by place, with named samples) and 7-972 (the
breakwater's line).

**The independent reader** (a reader other than me, on 2c061a27) ran the five tests. It passed
7-954, 7-969, 7-970, 7-971 and 7-972, and the refactor. It found no path where Cartagena's
piece would take a different branch than before: the same ground, pins and features, and the
figures in the same order.

It named limits, not losses:
- 7-969 compares the mask held and not the values; the bytes guard those, by 7-954's hashes.
- 7-970 is sampled, 3,000 points a port.
- 7-971 has no named sample for Royal William Yard or Bloscon, whose held ground is barely
  lowered. Its except boxes are checked by name, not by what they cover.
- 7-972 reads nine points along the breakwater's line, about 150 m apart.

### The gate on 2c061a27

Run whole on 2c061a27, the trunk's 2204b528 merged (no file of mine moved there since):

| Run | Result | Time |
|---|---|---|
| `ruff check .`, `ruff format --check .` | clean | |
| the name sweep over the changed files | clean | |
| `tests/test_heights.py`, `test_knowledge.py`, `test_chart.py`, `test_chart_audit.py` with `--slow` (the audit's full sweep in it) | 199 passed | 0:04:04 |
| the fast tier whole (the audit's sampled grid in it) | 10,658 passed, 1 xfailed | 1:28:00 |
| every depth tile's SHA-256, before and after | 2,547 of 2,547 byte for byte | |

The slow tier whole is the cloud's, at the lead's gate. **The stamps:** the game's build stamp
(`rules_fingerprint()`) is 4ffeebd4d37e1ff7, moved by the code, the data and the works. This
section is a document only.

## Step 2, the mend (the lead's list of 2026-12-17, 19:41)

Both of the lead's readers failed 7ae36e7b. Two defects were in the data, and no test would
have caught them. The trunk's 02dd7891 is merged (c4ac3e83), for `tests/conftest.py`.

**1 and 2: the model's tiles a box reaches, every one named.**
- **The cause:** Falmouth's piece listed one tile, N50 W006, and ran east to 4.90 W. Level 2
  listed no W003 tile, and its column at 3.0004 W reads samples on 3° W itself. The region's
  bottom row did the same at 48° N.
- **The rule:** each piece now names every model tile its box and the build's reach (a minute)
  meet, as its own or as sea (a tile the bucket lacks, confirmed by its 404 when fetching, and
  refused if the cache holds it). A tile met and named in neither is refused in words naming
  it. The first build under the rule refused St Mary's: its reach passes 50° N into N50 W007,
  open sea, now named so.
- **channel-west:** eighteen land tiles and twelve of sea.
- **Old beside new:**

| What | Old | New |
|---|---|---|
| Falmouth's piece east of 5° W (106,390 held samples) | every one at the floor, 6.2 m | mean 55.9 m, highest 108.4 m |
| Level 2's column at 3.0004 W (1,279 cells) | 1,274 low, by up to 49.8 m; 23.9 m under its western neighbour in the mean | 0.33 m under it in the mean; highest 305.7 m at 48.22792 N |
| Level 2's bottom row (48° N) | read without N47's tiles | read with them |

- **The tiles rewritten,** 1,381,214 bytes:
  - Falmouth's four 1″ tiles;
  - eight level-2 tiles: the east column's five, and the bottom row's three west of it.
- **Unchanged, byte for byte:** Cartagena's six, the other ports' pieces and the rest of level
  2, each rebuilt under the new rule.
- **The sizes now:** level 2 35 tiles, 4,106,681 B (was 4,107,895); 1″ 40 tiles, 2,206,067 B
  (was 2,107,966). Held counts are as before; level 2's at the floor are 20,022 (was 20,005).

**3: the values pinned by states, counts and bands.** Each truth was planted against in a
scratch copy of the tree, the manifest re-recorded as an honest rebuild does, and each fails:

| Truth | What it pins | Plant that fails it |
|---|---|---|
| 7-974 (slow) | every 1″ sample of the six ports' pieces, held exactly where the chart has land above the tide | 300 m on a sea sample in Plymouth Sound |
| 7-972 | read by the layers' own values: every 1″ sample and level-2 cell of a corridor about the breakwater's line (old: the point reader, which reads water corners as the datum) | heights held along the line |
| 7-975 | Nare Head (Imray 1874), Rame Head (White 1835), St Mathieu (Faden 1793), Ménez-Hom (330 m, from memory), the Dodman (White's 380 feet), each in the fine piece and level 2, within the lead's contradiction bound of its source and within 0.2 m of its measure; the 3° W column by its state beside its western neighbour, and its values | the old Falmouth tiles (Nare Head 6.2 m); the old column alone (23.9 m under its neighbour) |
| 7-976 | every work of both regions: its area's held mean, the mean of a ring 15″ about it clear of every area, and its exceptions' mean, each within a centimetre; the ring and the exceptions at the model's own | Royal William Yard's work not applied; the docks' lowering spilled into the town west of its area |
| 7-977 | every one of the 81 heights tiles by its held count and its mean, within a centimetre | a level-2 tile, and a Dartmouth fine tile, scaled by 1.01 |

- St Mathieu's band runs to 45 m, not Faden's 30 ± 5. The surface model carries the abbey's
  ruins and the light tower of 1835 on the point, and its own point reads NaN on the
  intertidal edge.
- The lead's reader's plant spilled the docks' lowering north of its area. North of it is the
  harbour's water, which holds no sample, so a spill there lowers nothing. The plant was made
  where a spill lowers ground.

**4.** 7-969's slow mark is gone from the test file. 7-969, 7-974 and 7-955b are named in
`SLOW_TESTS`.

**5.** A rebuild removes the tiles of its box it no longer writes, their listing and their
file. Two pieces that would write one tile of a layer are refused. 7-973 pins both, with the
two refusals of 1 and 2 and the sea's.

**The pins moved, old beside new:**

| Truth | Old | New |
|---|---|---|
| 7-969 | level 2's bytes 4,107,895 | 4,106,681 |
| 7-970 | 1″ bytes 2,107,966 | 2,206,067 |
| 7-972 | the point reader along nine points | the same, and every sample and cell of the corridor by its own value |

**May follow, done or left:**
- **6, left:**
  - **St Anthony Head's light (of 1835, out of the period) and its 22 m:** a light taken out of
    the features changes what is in sight on the pinned long days of Carrick Road. That is a
    change of its own, for the gate that passes such moves.
  - **Godolphin Hill's place:** the same.
  - **Start Point, checked:** its feature (50 m, at 50.2225 N 3.6462 W) stands on the chart's
    shoreline (0.6 m above the datum). The chart has water where the point's tip and its light
    stand today (about 3.6416 W), and the point's spine reads to 104 m in the layer 0.6 km west.
    The chart's shore there is short of the point, like the harbours' patches of fault 122. It
    is said here and not mended: no depth tile changes in step 2.
- **7, measured:** the rule measures relief on the surface opened by the works' own disk, and on
  it no lowered sample stands on relief over 30 m. On the raw model, relief over 30 m within
  150 m counts 700 lowered samples in Brest's area, 732 in the Cattewater's and 145 in
  Plymouth's (the lead's reader counts 215, 21 and 11 by its own measure). In each the greatest
  is a work: a 23 m block on Brest's plateau (48.39 N 4.529 W) and Plymstock's cement works
  (29.8 m). There the raw relief is the work's own height over its ground. Turnchapel's 8.2 m
  step is the place: a depot's sample lowered at the foot of the 24° bank it stands against,
  the bank kept by the gate. The step is the bank's own rise, uncovered.
- **8, corrected:** this report said Pendennis Castle, and with it Drake's Island, the Garrison
  of St Mary's and Recouvrance, were "kept". They hold nothing: the depth chart has water over
  the castle's ground, the island, the Garrison and Recouvrance, so the layer holds no sample
  there. Pendennis's exception holds 77 samples of the headland's foot, which the chart has as
  land. What is kept is only what the chart has as land. The rest is step 2b.
- **9, done:** 7-955b compares the depth readers with and without the layer on channel-west, at
  points across the six pieces and level 2 and on the shore about them, and on 40 tracks.
- **10, measured:** a sweep of every one of the region's 75 tiles through the layers' windows
  holds 41.3 MiB at its peak (`tracemalloc`). The process's resident set rises from 58 to 127
  MiB with the depth tiles. That is under the lead's reckoning of 64 MB a layer, so nothing is
  changed.

## Step 3, the coast as drawn (the lead's ruling of 2026-12-17, 22:04)

The owner's check at the gate: the channel of Bas sailed from west to east by the eye, and
the page drew its eastern neck closed (the owner's picture: a two-cable ring about 48.7367 N
3.9955 W). The tiles hold it open. This step draws the coast from the tiles, so that what
the page draws is what the game's readers hold; it changes no depth tile.

### What was wrong

The coast was the zero contour of the depth build's own grid at level 2 (3", some 90 by 60 m
a cell), chained and simplified at about 30 m, inside `build_charts`' level-2 pass. At the
neck, level 2's cell at 48.73625 N 3.99458 W holds exactly 0.0 m: water by the rule (land is
above nought), between land of 0.6 m to its south and 2.7 m to its north, with 0.6 and 1.3 m
of water either side. The interpolated crossings of both shores fell exactly on its centre,
so the chain joined the south bank and the north tongue through it: line 48's vertices 2462
and 2626, six metres apart. And a saddle (two land cells across one diagonal, two of water
across the other) was resolved by the centre's mean, which joined the land wherever the land
stood higher than the water was deep.

Counted on the tiles as built (level 2, each region's own block), the places where the old
drawing closed water the tiles hold open:

| region | level-2 cells of nought pinched between land | saddles the old rule joined as land | of which in harbours (nought, saddles) |
|---|---|---|---|
| channel-west | 225 | 452 | 49, 70 |
| channel-mid | 71 | 166 | 4, 19 |
| biscay-north | 89 | 198 | 3, 12 |
| biscay-south | 94 | 160 | 4, 4 |
| portugal | 157 | 630 | 31, 138 |
| madeira | 1 | 32 | 0, 0 |
| canaries | 4 | 108 | 0, 8 |
| salvages | 0 | 3 | 0, 0 |
| azores | 11 | 71 | 0, 3 |
| strait | 41 | 185 | 0, 4 |
| channel-east | 129 | 100 | 37, 16 |
| mediterranean-west | 26 | 190 | 1, 2 |
| balearics | 24 | 93 | 4, 6 |
| gulf-of-lion | 14 | 35 | 3, 3 |
| ligurian-sea | 32 | 214 | 9, 18 |
| tyrrhenian | 63 | 387 | 12, 42 |
| catalan-coast | 3 | 6 | 2, 5 |
| sardinian-sea | 14 | 52 | 7, 13 |
| tunis-coast | 24 | 213 | 8, 28 |
| sicily | 64 | 358 | 5, 38 |
| morocco-larache | 3 | 124 | 1, 19 |
| morocco-sallee | 18 | 494 | 8, 63 |
| morocco-mogador | 6 | 368 | 1, 45 |
| morocco-noun | 5 | 311 | 0, 0 |
| **every region** | **1118** | **4950** | **189, 556** |

(My chat note gave the whole chart as 1,152 and 5,027 before every region was counted; the figures are these.)

The lead's two named places: the neck of Bas (a cell of nought) and Plymouth's
(50.3608 N 4.18 W, a saddle). The 49 and the 70 of my note of 22:00 are channel-west's in its
harbours' boxes, the same here.

### What is built

`tools/build_coast.py` draws each region's coast from its own built tiles, read from disk and
never written; `build_charts` now calls it for a region after writing the region's tiles, in
place of its own contour in the level-2 pass (so a rebuild of the depth draws the same way).
The rules:

1. The datum's line is traced half a step of the tiles' unit above nought (0.05 m): the same
   land and water as the build's rule (a cell of 0.0 is water), but no crossing can fall on a
   cell's centre. (My note of 22:00 said "a hair below the datum"; below would have made a
   nought cell land and closed the neck. Above is what keeps it water.)
2. Every saddle is resolved to the water: each land corner is cut off by its own segment
   (`contour_segments` in `build_charts`, for every caller).
3. Each crossing is kept a quarter of a cell from either cell's centre (`margin`): beside a
   high bank the interpolated crossing slid onto the water cell's centre, and two shores
   either side of a single cell of water were drawn half a metre apart, which the rounding to
   five decimals then joined (107 such meetings in channel-west at my first try). One cell of
   water is now drawn at least half a cell wide.
4. Inside a region's harbour patches the line is traced from level 3 (0.5", some 15 by 10 m),
   in groups of touching level-3 tiles read with the tiles about them (level 2's values where
   no level-3 tile is on disk); level 2 draws everywhere else. A tile another region lists is
   read for its values and not drawn over (the seam, as before); a level-2 tile a recipe left
   unwritten as all land (`skip_dry_tiles`) is read as land.
5. The simplification (Douglas-Peucker, about 30 m at level 2 and 10 m at level 3) keeps a
   chord only where it passes over no square of the grid whose four cells are all open water
   (a tenth of a metre or more under the line's level); the points are rounded to five
   decimals before the chords are judged, so the chords judged are the chords written. A
   line traced by marching squares lies in squares with land at a corner by its making; a
   chord across a bay, a creek or a passage two cells wide or more does not.
6. Where two simplified lines of one level meet (a chord laid across a neighbour), both are
   drawn as traced, unsimplified; traced lines keep a quarter cell from every centre and do not
   meet.
7. Level 2's block is read a tile beyond the region's own on every side (the neighbours' tiles,
   from disk), so a window across the region's outer edge is traced like any other and the
   midpoint's tile says whose it is: the western Mediterranean's line now meets the Balearics'
   at their seam, where at first it did not.

A region draws in 5 to 30 s (the open-water test, first written chord by chord over the whole
block, took minutes; it now reads the block's open water once and every chord at once, the
same samples and the same answers: channel-west redrawn byte for byte).

### What is newly served, and what keeps its meaning

- `coast_lines()` and the API's `"coast"` (read by `freesail/api/queries.py` for `/api/chart`
  and by `freesail/ui/harbour.py` for the harbour page) stay the datum's line: the edge of the
  ground above the chart's datum, now unpinched and, in the harbours, traced from level 3.
- `shore_lines()` and the API's new `"shore"`: the shore at the world's highest tide (the mean
  level and the sum of the amplitudes, a tenth more: `build_heights.highest_tide_grid`, the
  line above which the heights layer holds its land), as polylines of [lon, lat]. Where no
  ground dries it runs with the coast's line.
- `drying_rings()` and the API's new `"drying"`: the drying ground (above the datum, under the
  highest tide) as closed rings of [lon, lat], to be FILLED by the even-odd rule and NOT
  stroked: a ring closes along the edge of the tiles it was traced from, so a fill drawn region
  by region and level by level meets without a seam.
- On disk: `coast/<region>.geojson` (as before; each feature `properties: {source, level}`),
  `coast/<region>.shore.geojson` (`{source, level, line: "high water"}`) and
  `coast/<region>.drying.geojson` (`{level, fill: "drying"}`); the manifest's region entries
  name them under `shore` and `drying` beside `coast`. The harbour page's chart carries `shore`
  and `drying` beside `coast`, thinned as its coast is.
- The page draws none of the new two yet: that is the ships session's (the lead carries it).

### Who reads the coast's lines

- `freesail/api/queries.py:125`, the captain's chart for the browser (`/api/chart`), and the
  browser's `client/map.js` and `client/harbour.js` that draw it;
- `freesail/ui/harbour.py:872`, the harbour page's chart;
- `tools/audit_chart.py`'s `check_coast`, the ends of level 2's lines that meet no other line:
  it now meets them against every level's ends (a level-2 line may end where a harbour's
  level-3 line takes the coast on) and still reports level 2's alone. Seven ends remain where
  level 3 holds the shore more than the audit's cell and a half of level 2 from where level 2
  held it, each at the edge of a harbour patch's level-3 tiles (Vigo twice, Ferrol, Las Palmas,
  Falmouth's west edge, Hyères, Leghorn, the Aeolian islands): owned in
  `tools/audit_chart_known.yaml` by this package, with that reason. A level-2 line cannot be
  bent to meet another grid's shore; the two lines are the one coast at two grains. And three
  the list owned before no longer occur, the block now read a tile beyond the region's own:
  channel-west's with channel-mid's (package 39a's) and the Ligurian sea's with the
  Tyrrhenian's, both ways (package 79d's), all three taken out as the full sweep asks;
- tests that count the lines or weigh the files (`test_chart.py`'s sum over the regions and
  the size budgets, `test_server.py`, `test_harbour.py`).
Nothing in the game's play reads them. The lookout's land, the shore it names and every
distance to the shore come from the depth tiles (`chart.depth_at`, the distance field:
`coast_at`, `coast_distance`, `coast_trend`, `contour_point` all read the tiles). So no
pinned day, scenario or track can move by this step; only pictures could, and none is pinned
by its bytes.

### Old beside new, every region

| region | lines, old → new | rings, old → new | points, old → new | crossings, old → new | meetings old → new within a level (and at the seam) |
|---|---|---|---|---|---|
| channel-west | 2,595 → 1,940 | 1,404 → 1,876 | 19,893 → 26,640 | 722 → 0 | 957 → 0 (13) |
| channel-mid | 897 → 818 | 592 → 788 | 9,585 → 12,932 | 401 → 0 | 219 → 0 (3) |
| biscay-north | 833 → 818 | 603 → 768 | 9,619 → 12,561 | 362 → 0 | 98 → 0 (9) |
| biscay-south | 885 → 495 | 366 → 453 | 13,123 → 15,147 | 611 → 0 | 542 → 0 (5) |
| portugal | 1,706 → 1,212 | 573 → 1,174 | 12,287 → 27,599 | 479 → 0 | 729 → 0 (6) |
| madeira | 201 → 130 | 70 → 121 | 1,709 → 2,014 | 44 → 0 | 181 → 0 (2) |
| canaries | 683 → 617 | 287 → 597 | 7,907 → 9,569 | 281 → 0 | 564 → 0 (2) |
| salvages | 25 → 34 | 19 → 34 | 242 → 248 | 0 → 0 | 31 → 0 (0) |
| azores | 992 → 474 | 280 → 463 | 6,048 → 6,119 | 112 → 0 | 898 → 0 (0) |
| strait | 160 → 123 | 58 → 109 | 2,091 → 2,566 | 73 → 0 | 56 → 0 (1) |
| channel-east | 619 → 612 | 306 → 576 | 5,635 → 10,096 | 303 → 0 | 205 → 0 (3) |
| mediterranean-west | 1,250 → 600 | 306 → 587 | 10,818 → 11,657 | 292 → 0 | 1,145 → 0 (1) |
| balearics | 1,146 → 712 | 440 → 691 | 10,191 → 10,967 | 233 → 0 | 904 → 0 (5) |
| gulf-of-lion | 424 → 430 | 345 → 406 | 7,614 → 9,392 | 243 → 0 | 62 → 0 (5) |
| ligurian-sea | 1,613 → 1,053 | 583 → 1,018 | 13,254 → 17,583 | 372 → 0 | 1,248 → 0 (5) |
| tyrrhenian | 2,480 → 659 | 318 → 635 | 16,015 → 16,290 | 361 → 0 | 2,175 → 0 (2) |
| catalan-coast | 44 → 33 | 19 → 25 | 1,549 → 2,236 | 55 → 0 | 26 → 0 (1) |
| sardinian-sea | 807 → 503 | 231 → 482 | 5,259 → 13,144 | 61 → 0 | 804 → 0 (5) |
| tunis-coast | 1,382 → 541 | 257 → 512 | 7,770 → 10,410 | 77 → 0 | 1,344 → 0 (2) |
| sicily | 1,732 → 1,089 | 497 → 1,025 | 12,832 → 18,303 | 336 → 0 | 1,342 → 0 (11) |
| morocco-larache | 267 → 218 | 7 → 212 | 1,247 → 2,264 | 80 → 0 | 51 → 0 (1) |
| morocco-sallee | 891 → 571 | 73 → 556 | 4,392 → 9,821 | 166 → 0 | 315 → 0 (5) |
| morocco-mogador | 524 → 357 | 41 → 353 | 2,543 → 4,247 | 100 → 0 | 164 → 0 (0) |
| morocco-noun | 637 → 419 | 73 → 418 | 3,822 → 4,484 | 163 → 0 | 113 → 0 (0) |
| **every region** | | | **185,445 → 256,289** | **5,927 → 0** | **14,173 → 0 (87)** |

Crossings: chords of the datum's line over a square of four cells of open water, judged on the
grid each line was traced from. Meetings: two lines (or two parts of one) that share a point
or cross. At the seam, where a harbour's level-3 line takes the coast on from level 2's, the
two traces of one shore may cross near the patch's edge: they close no water, and are counted
apart (87 over the chart; truth 7-990 holds them at 100 or fewer).

### Sizes

| region | coast bytes, old → new | shore: lines, points, bytes | drying: rings, points, bytes |
|---|---|---|---|
| channel-west | 710,029 → 764,405 | 910, 14,499, 416,854 | 2,784, 30,165, 903,190 |
| channel-mid | 299,311 → 355,892 | 443, 11,298, 287,423 | 1,297, 19,690, 532,820 |
| biscay-north | 292,157 → 348,288 | 667, 14,065, 374,051 | 1,413, 25,029, 651,631 |
| biscay-south | 368,304 → 361,493 | 327, 21,116, 466,637 | 2,067, 17,263, 568,918 |
| portugal | 451,176 → 694,193 | 1,516, 20,684, 625,352 | 2,930, 30,312, 922,232 |
| madeira | 60,094 → 57,857 | 18, 1,313, 30,053 | 463, 2,985, 112,936 |
| canaries | 247,975 → 274,843 | 641, 8,433, 266,818 | 1,642, 8,922, 365,524 |
| salvages | 8,117 → 9,357 | 42, 204, 10,243 | 49, 238, 10,365 |
| azores | 246,638 → 185,466 | 24, 3,781, 82,692 | 1,670, 9,937, 390,241 |
| strait | 61,010 → 65,957 | 56, 2,239, 52,489 | 422, 3,794, 121,503 |
| channel-east | 182,125 → 267,297 | 893, 17,999, 468,908 | 1,246, 26,264, 636,985 |
| mediterranean-west | 366,564 → 304,287 | 424, 9,668, 252,251 | 2,888, 15,996, 632,365 |
| balearics | 331,430 → 293,461 | 738, 10,699, 306,498 | 811, 4,130, 166,291 |
| gulf-of-lion | 195,212 → 229,311 | 344, 9,013, 218,953 | 1,210, 12,319, 364,432 |
| ligurian-sea | 450,953 → 466,367 | 381, 10,704, 260,183 | 2,570, 16,191, 593,830 |
| tyrrhenian | 611,590 → 395,786 | 240, 13,264, 292,077 | 3,830, 29,051, 982,507 |
| catalan-coast | 34,646 → 46,140 | 35, 2,255, 47,391 | 200, 888, 38,561 |
| sardinian-sea | 197,217 → 308,197 | 536, 7,472, 216,464 | 1,288, 8,043, 291,865 |
| tunis-coast | 318,950 → 267,825 | 593, 8,740, 253,823 | 1,786, 12,798, 443,918 |
| sicily | 465,150 → 495,039 | 1,136, 17,575, 509,376 | 1,212, 6,998, 270,799 |
| morocco-larache | 57,218 → 71,370 | 29, 1,512, 34,191 | 368, 3,361, 107,022 |
| morocco-sallee | 195,420 → 264,019 | 204, 4,514, 118,546 | 1,296, 10,590, 352,035 |
| morocco-mogador | 114,358 → 127,912 | 131, 2,840, 75,035 | 748, 6,104, 203,478 |
| morocco-noun | 157,089 → 144,596 | 97, 3,134, 79,376 | 1,004, 8,218, 281,394 |
| **every region** | **6,422,733 → 6,799,358** | **217,021 points, 5,745,684** | **309,286 points, 9,944,842** |

The page's load: `/api/chart` sends the coast, and now the shore and the drying rings, of the
chart the world sails (the whole chart for a world of every region). Over every region the
coast's lines go from 6.42 to 6.80 MB of GeoJSON on disk (185,445 to 256,289 points: level 3
in the harbours, and lines no longer broken where the old chaining left them open), and the
two new collections add 5.75 MB (217,021 points) and 9.94 MB (309,286 points): some 22 MB in
all where it was 6.4. They are served beside the coast on the ruling's terms; if the page
finds them heavy, fetching them on their own when it first draws them is the ships session's
choice, and nothing in the game reads them.

### The truths

- **7-978**: the contour on cells made for it: a saddle whose centre is land keeps its water
  joined; the neck as level 2 held it draws its banks at least half a cell apart.
- **7-979**: by name. The neck of Bas: the drawn coast crosses the meridian 3.9949 W twice,
  at 48.73554 and 48.73643 N, the deepest way's water (0.8 m at the datum, 48.7359 N) between
  them, 99 m of it. Plymouth's: level 2 held two cells of water there joined at a corner;
  level 3, which the harbour's patch reads, holds Mount Wise's ground across it (8 to 24 m
  above the datum), so the line drawn there is level 3's and every crossing of the old
  diagonal is a shore of level 3's.
- **7-990** (slow, 54 s): every region: no crossing, no meeting within a level, the seam's at
  100 or fewer.
- **7-991**: each region's rings within a tenth of the count as built (a band, not a digest).
- **7-992**: the shore and the drying served by their names in every region; every drying ring
  closes; channel-west holds both.
No tile's bytes changed: every tile's SHA-256 before and after (2,481 under `tiles/`), at the
gate.

## Step 4's note: the sheets' soundings to the datum (fault 130), before any tile

Measured and read on 2380f350 (step 3, which holds step 2's mend). No tile, file or pin is
changed by this note; it is what the lead asked for at 22:04 and 22:08 before step 4 is built.

### The fault and the mend proposed

`load_overrides` (`tools/build_charts.py`) builds a `depth` or `sea` patch at −(d + above),
where d is the sheet's sounding and `above` the height of the sheet's low water over the
chart's datum: a sounding taken at that low water lies at `above` − d. So every such patch
is 2 × `above` too deep. The `drying` kind (h + above) and the `land` kind are right. The
mend is the sign, `elevation = above − d`, in both branches; nothing else in the build moves.

### The twenty-one patches

| file | patch | sheet's figure | at the sheet's low water | built today | should be | change |
|---|---|---|---|---|---|---|
| aix-basque-roads | the road of Aix and the channel toward the Charente, five brasses | 5 brasses (depth) | 8.1 m | 9.1 m | 7.1 m | -2.0 m |
| aix-basque-roads | the approach to the Charente, three brasses | 3 brasses (depth) | 4.9 m | 5.9 m | 3.9 m | -2.0 m |
| dartmouth-torbay | the Dart within St Petrox castle, eleven fathoms | 11 fathoms (depth) | 20.1 m | 20.9 m | 19.3 m | -1.6 m |
| dartmouth-torbay | the Dart abreast of Kingswear and the town, five fathoms | 5 fathoms (depth) | 9.1 m | 9.9 m | 8.3 m | -1.6 m |
| st-malo | the road of St Malo, four brasses and a half | 4.5 brasses (depth) | 7.3 m | 8.8 m | 5.8 m | -3.0 m |
| st-malo | the mouth of the Rance off the Pierre de Rance, seven brasses | 7 brasses (depth) | 11.4 m | 12.9 m | 9.9 m | -3.0 m |
| st-malo | the reach toward Solidor, six brasses | 6 brasses (depth) | 9.7 m | 11.2 m | 8.2 m | -3.0 m |
| brest-iroise | the commercial port's quays, water before the 1860s | 3 fathoms (sea) | 5.5 m | 6.5 m | 4.5 m | -2.0 m |
| brest-iroise | the naval port's ground west of the Penfeld, water before its works | 3 fathoms (sea) | 5.5 m | 6.5 m | 4.5 m | -2.0 m |
| falmouth-helford | the docks' ground, a foreshore before 1860 | 1.5 fathoms (sea) | 2.7 m | 3.3 m | 2.1 m | -1.2 m |
| falmouth-helford | the inner harbour off the town before the dredging | 2 fathoms (depth) | 3.7 m | 4.3 m | 3.1 m | -1.2 m |
| plymouth-cawsand | the Sound without the breakwater | 6 fathoms (sea) | 11.0 m | 11.8 m | 10.2 m | -1.6 m |
| plymouth-cawsand | the Sound's eastern arm without the breakwater | 5 fathoms (sea) | 9.1 m | 9.9 m | 8.3 m | -1.6 m |
| roscoff | the road of the Isle of Bas, three brasses at low water | 3 brasses (depth) | 4.9 m | 6.2 m | 3.6 m | -2.6 m |
| roscoff | the channel west of the road, six brasses | 6 brasses (depth) | 9.7 m | 11.0 m | 8.4 m | -2.6 m |
| scilly | Crow Bar, three feet at low water | 3 feet (depth) | 0.9 m | 1.6 m | 0.2 m | -1.4 m |
| cadiz-bay | the channel of Puntales, four brazas and two feet | 4.333 brazas (depth) | 7.2 m | 7.6 m | 6.8 m | -0.8 m |
| cadiz-bay | the water east of the channel toward the Trocadero, four brazas and a half | 4.5 brazas (depth) | 7.5 m | 7.9 m | 7.1 m | -0.8 m |
| cadiz-bay | the Cabezuela de Poniente before the isthmus, a braza and four feet | 1.667 brazas (depth) | 2.8 m | 3.2 m | 2.4 m | -0.8 m |
| gibraltar-algeciras | the water east of the Green Island | 4 brazas (depth) | 6.7 m | 7.0 m | 6.4 m | -0.6 m |
| gibraltar-algeciras | the water before the town and inside the Green Island | 2 brazas (sea) | 3.3 m | 3.6 m | 3.0 m | -0.6 m |

None turns from water to drying or back: the shallowest, Crow Bar, stands 0.2 m under the
datum when corrected (the tiles hold tenths, so it stays water), and the game's low water of
springs there is 0.84 m above the datum, so the bar keeps 1.0 m at low water springs where it
kept 2.4 m.

### `above`, patch by patch: how sure

| file | `above` | what the file says of it | the game's low water of springs there (its lowest in 1805) | sure |
|---|---|---|---|---|
| aix-basque-roads | 1.0 m | SHOM's RAM at the Île d'Aix, BMVE 1.00, read from the RAM's layer: VERIFIED | 1.54 m (1.20) | stated in a source, read |
| st-malo | 1.5 m | SHOM's RAM, BMVE 1.50, as the tide study quotes it (read by the study, not the package) | 1.72 m (1.06) | stated in a source, read at second hand |
| roscoff | 1.3 m | SHOM's RAM, BMVE 1.30, as the tide study quotes it | 1.41 m (0.93) | stated in a source, read at second hand |
| brest-iroise | 1.0 m | Brest's BMVE FROM MEMORY, unverified (the RAM not reachable) | 1.34 m (0.97) | from memory |
| falmouth-helford | 0.6 m | the modern tables' MLWS at Falmouth FROM MEMORY, unverified | 0.95 m (0.65) | from memory |
| plymouth-cawsand | 0.8 m | Devonport's MLWS FROM MEMORY, unverified | 0.91 m (0.62) | from memory |
| dartmouth-torbay | 0.8 m | UNVERIFIED: Devonport's figure borrowed, no table for Dartmouth read | 1.12 m (0.86) | borrowed from another port |
| scilly | 0.7 m | St Mary's MLWS FROM MEMORY, unverified | 0.84 m (0.52) | from memory |
| cadiz-bay | 0.4 m | Huelva's REDMAR levels (BMVM 0.47 less BMMI 0.07): VERIFIED for Huelva, put for Cadiz by the constants' agreement | 0.20 m (0.00) | judged from a neighbour's source |
| gibraltar-algeciras | 0.3 m | JUDGEMENT: the gauge's forty amplitudes, M2 + S2 0.44 m, so low water of springs at most 0.34 m over the lowest tide | 3.54 m (3.48): see below | judged |

The game's own tide is the other test of consistency: its low water of springs (the mean
level less M2 and S2) beside `above` in the table. Where they differ the corrected chart and
the game's tide together still give the sheet's figure at the game's low water within the
difference shown.

### The roads, anchorages and berths in a corrected patch

Of the game's 127 port files and every feature of kind `anchorage` or `road` (717 points in
all), five points lie inside a corrected patch:

| port's point | patch | depth at the datum, today → corrected | at the game's low water of springs / its lowest in 1805 | the period's word on it | the ships the game sends there | holds? |
|---|---|---|---|---|---|---|
| Roscoff's anchorage, the road of the Isle of Bas (48.7356 N 4.0160 W, `batz-road`) | the road, 3 brasses | 6.2 → 3.6 m | 5.0 / 4.5 m | Bellin 1764: 3 and 3 in the Chenal de Bas south of the island's middle (the patch); Faden 1793 p. 46: "over-against [the great cove] you may anchor in 4 fathoms at low water"; La Barre 1825: "from three to four fathoms, with sandy bottom"; Norie 1839 p. 148: "frequented only by smugglers and fishermen". No source names a ship of war in it | every ship drawing over 9 ft (the harbour dries); the lugger's scenario lies here | lugger, cutter, brig: yes. Frigate (4.6 m): 0.4 m at low water springs, aground 7 hours of 1805 at the year's lowest tides, under 0.5 m for 170 hours. A 74 (6.46 m): no, aground 1,469 hours of the year (today: 0.67 m at the lowest) |
| Dartmouth's anchorage, abreast of Kingswear (50.3490 N 3.5712 W) | the Dart abreast of Kingswear, 5 fathoms | 9.9 → 8.3 m | 9.4 / 9.2 m | Imray 1874 p. 69: the river "varies from 10 to 3½ fathoms" abreast the town (the patch's 5 is a judgement within it); White 1835 p. 40: "anchor abreast of Kingswear or Dartmouth", "well adapted for trading vessels in any number", the flaws against it "as a rendezvous for cruizers" | any | yes, to a three-decker (1.2 m at the lowest) |
| Dartmouth's mooring, the pool off the town (50.3525 N 3.5750 W; the file's 4 fathoms) | the same | 9.9 → 8.3 m | 9.4 / 9.2 m | as above | drawing 14 ft or less | yes |
| Falmouth's mooring, the harbour off the town (50.1545 N 5.0560 W; the file's 3 fathoms) | the docks' ground, a foreshore, 1½ fathoms (a judgement: "no sounding of this shore was read from a sheet") | 3.3 → 2.1 m | 3.05 / 2.76 m | the port file's pilot: "a small vessel may lie off the town in three fathoms", from Imray 1874 p. 90, whose words are three fathoms at the entrance of the channel to the anchorage "gradually decreasing ... to one fathom at the town of Flushing" (the inner harbour's patch, two fathoms judged from Imray's three at the entrance decreasing to one, lies 159 m away); White 1835 p. 26 (the file's `deep_draught_ft: 15`): frigates of 18 ft pass within the Black Rock at half tide | drawing 15 ft or less | smack, cutter: yes (the cutter 0.15 m at the lowest). Schooner (3.3 m), brig (3.5), corvette (3.78): NO, aground 378, 691 and 1,199 hours of 1805 at low water (today all float) |
| Cadiz's mooring, the channel of Puntales (36.5130 N 6.2550 W) | Puntales, 4⅓ brazas (Tofiño 1789's least of the line) | 7.6 → 6.8 m | 7.0 / 6.8 m | Tofiño 1789: the line Matagorda to Puntales 6, 6⅙, 6½, 6⅓, 6⅙, 5⅓, 4½, 4⅓, 4⅓ brazas on gravel; the port's directions: "within the shoals anchor where you please in four to seven brazas, ooze, by your draught" | any | a 74: yes (0.34 m at the lowest; under 0.5 m for 98 hours). A three-decker: no, nor today (−0.34 m) |
| Algeciras's mooring, off the mole (36.1315 N 5.4405 W; the file's 2 fathoms) | before the town, 2 brazas (Tofiño 1786) | 3.6 → 3.0 m | 6.5 / 6.5 m (the game's level, below) | Tofiño 1786: 2, 2½, 3 and 4 close before the town | drawing 10 ft or less | yes; and at a true low water of springs (0.3 m over the datum) 3.3 m, 0.25 m under a 10-ft keel |

FLAGS (the owner's rule: a road holds the draught it really could):

1. **FALMOUTH's MOORING: FLAG.** Corrected, the harbour off the town keeps 3.05 m at the
   game's low water of springs, and the port file sends every ship of 15 ft or less there: the
   schooner, the brig and the corvette would lie aground at low water (378 to 1,199 hours of
   1805), where today all three float. What I see: the mooring's point stands on the docks'
   foreshore patch (1½ fathoms, a judgement, no sounding read), not on the inner harbour's
   (2 fathoms, also judged, 159 m off). Imray 1874 p. 90 gives three fathoms at the ENTRANCE of
   the channel to the anchorage off Falmouth, "gradually decreasing ... to one fathom at the
   town of Flushing" (the dredging to eighteen feet on p. 89 is the new docks' own harbour and
   channel); the port file's "three fathoms off the town" reads his entrance as the berth. The
   sign is the build's fault either way; what is wrong is the point and its limit. What I would
   do, with your word, in step 4's hash: move the mooring's point onto the inner harbour's patch
   (3.1 m at the datum corrected, 4.05 m at low water springs, 3.75 m at the year's lowest) and
   set `deep_draught_ft` to what that holds with half a metre at low water springs, 11 ft: the
   schooner moors off the town, and the brig and the corvette go to Carrick Road as the frigate
   does now. Or, unmoved, the limit at 8 ft (the smack and the cutter alone).
2. **ROSCOFF's ROAD: FLAG, MARGINAL.** Corrected, the road gives Bellin's own three brasses at
   the game's low water of springs (5.0 m against his 4.9). It holds the lugger, the cutter
   and the brig as before; the frigate keeps 0.4 m at low water springs and touches for 7 hours
   of 1805 at the year's lowest tides (under half a metre for 170 hours); a 74 cannot lie there,
   where today she just could. Faden's "4 fathoms at low water" and La Barre's "three to four"
   would be 5.5 to 7.3 m: the pilots are a brasse deeper than the sheet (Faden's English is a
   translation from the French: if his four fathoms are the original's four brasses, 6.5 m; I
   have not the original to read). I do not read it as a
   mis-transcription: Bellin's two soundings of 3 were read at full resolution (package 35b) and the patch is
   drawn on them; the sources differ by a brasse, and no source names a ship of war in the road
   (Norie 1839: "frequented only by smugglers and fishermen"). What I would do: build it as
   corrected, and tell the ships session that at Roscoff a frigate lies in the road at the
   neaps and with care at the springs, and a ship of the line not at all. If you would rather
   have the pilots' figure, the patch at three brasses and a half (4.4 m at the datum) gives the
   frigate 1.2 m at low water springs; that would be a change of the patch, not of the sign.
3. **NO FLAG at Dartmouth** (8.3 m: a three-decker floats at the year's lowest), **at Puntales**
   (a 74 keeps 0.34 m at the lowest; a three-decker grounds there today as well) **or at
   Algeciras** (below).
4. **THE STRAIT's LEVEL, which decides more than step 4 there.** The game's mean level over
   the bay of Algeciras and Gibraltar (and Tarifa, Ceuta, Tangier, Funchal) is Le Conquet's,
   3.98 m over the datum, because the Strait's gauges hold no mean level and the blend falls
   back on the eleven's (`freesail/world/tide.py`, `_blend`): the water there never falls
   below 3.48 m over the datum, where the gauges' own amplitudes say the lowest tide is at most
   0.8 m. So every depth in the bay reads some three metres deeper at every hour than its own
   tide would give, and step 4's 0.6 m is lost in it. This is the audit's booked `c-level`
   finding (the brief's "water-level question"); I name it because it bears on the owner's
   rule more than the sign does there. Not step 4's to mend.

### Roads named by a patch whose game point lies outside it (unchanged by step 4)

| game point | its depth today (the modern grid; unchanged by step 4) | the patch that names it | distance |
|---|---|---|---|
| the road of Aix (`aix-road`, 46.0014 N 1.1518 W; Rochefort's anchorage) | 6.45 m | the road of Aix and the channel toward the Charente, 5 brasses (9.1 → 7.1) | 872 m outside |
| the road of St Malo (the port's own point, 48.64532 N 2.03813 W, 4½ fathoms) | 8.30 m | the road of St Malo, 4½ brasses (8.8 → 5.8) | 113 m outside |
| the road of St Malo (`st-malo-road` feature, 48.6456 N 2.0370 W) | 4.11 m | the same | 196 m outside |
| the anchorage in the Sound (`plymouth-sound-anchorage`, 50.3420 N 4.1480 W) | 10.82 m | the Sound without the breakwater, 6 fathoms (11.8 → 10.2) | 710 m outside |
| Crow Sound (`crow-sound`, 49.9400 N 6.2850 W) | 4.45 m | Crow Bar, 3 feet (1.6 → 0.2) | 154 m outside |
| the Penfeld under the castle (Brest's mooring, 48.3815 N 4.4935 W; the file's 6 fathoms) | 1.38 m | the commercial port's quays, 3 fathoms (6.5 → 4.5) | 296 m outside |

### What pins it, and what sails in it

How measured: a recorder (a pytest plugin in my scratch, measuring only) wrapped the chart's one
cell reader (`Level.value`, under every depth, elevation and shore reading) and noted, test by
test, every read of a cell inside one of the twenty-one patches. It ran on 2380f350, `--slow`,
over the 229 tests that sail any scenario starting within five miles of a patch (picked by
their fixtures and constants, not by name) and the whole of `test_chart.py`, `test_ports.py`,
`test_anchor.py` and `test_tow.py`: all passed, 25 minutes on four workers. Sixty-eight tests
read a corrected cell. The rest of the suite was not recorded; step 4's gate runs both tiers
whole, and any pin that moves there and is not below is a finding I report as such.

**(a) Pins of the patches' own depths, which move by design (old beside new in step 4):**
`test_chart.py`: the channel east's roads (St Malo 4½ brasses + 1.5, the Dart 5 fathoms + 0.8),
Biscay north's Aix (5 brasses + 1.0), Portugal's Puntales and the Cabezuela (+ 0.4), the
strait's water inside the Green Island (2 brazas + 0.3); `test_ports.py`: the Roscoff patch
gives the sheet's depths (3 and 6 brasses + 1.3). Each states the wrong sign in its own
arithmetic and becomes − `above`. `test_the_period_patches_are_in_the_tiles` holds its bands
(Plymouth 8 to 14 m: 10.2; Falmouth's docks 1 to 5 m: 2.1).

**(b) Long days and truths that sail, anchor or sound in a patch** (reads in brackets); whether
each moves is measured when it is built:
- gate 5c's naval cruise, the Sound over the breakwater's patch (1,192): its constants and
  truth 72's replay digest; truth 7-200, the tender sent to Plymouth (248); truth 7-240 and
  `test_date_and_war`'s twin, the date in every line (the Sound 3,408, Crow Bar 80, Falmouth's
  two 122).
- gate 6a's schooner on an intent, Falmouth's inner harbour (1,166): its constants and replay
  digest; the same day under the captains (`test_captains`, two under way; `test_captain_trials`,
  three; truth 7-656, a far ship sent to a position).
- truth 78, the fake captain's merchant passage, and `test_captain`'s silent and fake captains
  (Falmouth's two, 4 to 162); truth 7-621, the officer within the hour (Falmouth 244, Crow Bar 80).
- `test_ports`: the pilot boards a neutral off the Isle of Bas and she anchors in the road (the
  road 16,335, the channel 3,666); Roscoff hostile, closed by an order (the road 4,368); the
  pilot joins his track (Aix's road patch, 24). The lugger's own scenario lies in the road of
  Bas and is sailed by `test_business` alone, which read no patch cell.
- truth 7-545, no goal square on dry ground (Crow Bar 144, Falmouth 20, the road of Bas 4).

**(c) Reads made when a world is built** (2 to 264 reads, of Crow Bar's cells or Falmouth's
mooring point): thirty-three tests across the harbour page, the director, the papers, the
service and the ship's own reading. They read the Crow Bar bank's head and the mooring's depth,
not a ship's track; whether any line moves will show at the gate.

**(d) Reads of the shore only**, which the sign cannot move (land and water are unchanged): the
nearest shore by the road of Bas, westward of it and in Carrick Road; every port leg's least
depth at or under its readings (the Dart 8,678, St Malo 4,100), which is self-consistent.

Not read by any recorded test: Brest's two patches, the Rance's mouth and the reach toward
Solidor, the approach to the Charente, the water east of Puntales, the water east of the Green
Island. Package 134's stored runs (the road) are its own and were not recorded here; the lead
has asked its builder which of them anchor in these waters.

## Step 3, mended (the lead's list of 2026-12-18, 03:09), on the trunk merged at a007f11d

Both readers passed the datum's line; the shore and the drying ground came out of the step,
and four shoulds were asked in the same commit. One commit on the trunk merged once.

**Must 1, the shore and the drying ground: taken out, code and all.** They were true to the
tiles and untrue to the ground (the Île de Batz painted awash). Taken out: their drawing in
`tools/build_coast.py` (the tide grid, the shore's contour and the rings), `Chart.shore_lines`
and `Chart.drying_rings`, `/api/chart`'s and the harbour page's `"shore"` and `"drying"`, the
manifest's 48 keys and the 48 files (15,690,526 bytes). I took the code out rather than
leave it switched off: unread code drifts, and 2380f350 holds it whole for its return. What
is served is the coast alone, as before step 3: 24 files, 6,928,429 bytes (6,422,733 before
step 3, 6,799,358 at 2380f350). When they come back is for 2b's note to propose.

**Must 2, a level lost whole.** Truth 7-991 now counts each region's lines AND its rings at
level 2 and at level 3 apart, each within a tenth of the count as built and two at the least
(`LINES` in `tests/test_coast.py`). biscay-south's 64 level-3 lines among its 495 lost whole
now fail it, as would the Azores', the Strait's and Madeira's.

**Should 4, the guard at 0.0 m.** The chords' guard now judges open water as the line does:
every cell at or under nought (`open_water`: under the line's own level, on the tiles' tenths
of a metre). The old drawing (2380f350's files) judged by the new guard: 5,618 chords over a
square of four such cells over the chart (my count reads a chord as soon as any point of it,
every tenth of a cell, lies in such a square beyond a metre's rounding, so it is wider than
the reader's 1,486 reaching a quarter cell in). Redrawn: 0 in every region. The points go
from 256,289 to 262,656.

**Should 5, the line that touches itself.** The meetings test missed a vertex lying on
another chord: Larache's level-3 line whose vertex at 35.18906 N 6.17243 W lies on its own
chord four on. It is now exact (the coordinates read in whole hundred-thousandths of a
degree, as written) and counts a crossing, a shared point and a touch, and it gives the
meeting's own place. The old drawing judged so: 4 meetings within a level (Larache 2,
Mogador 2) and 90 at the level seam; redrawn, 0 within a level and 88 at the seam (held at
100 or fewer by 7-990). A line that meets or touches is drawn as traced, as before.

| region | chords over water, old → new | meetings within a level | at the seam | points |
|---|---|---|---|---|
| channel-west | 401 → 0 | 0 → 0 | 13 → 11 | 26,640 → 27,090 |
| channel-mid | 333 → 0 | 0 → 0 | 3 → 3 | 12,932 → 13,318 |
| biscay-north | 425 → 0 | 0 → 0 | 9 → 10 | 12,561 → 13,049 |
| biscay-south | 155 → 0 | 0 → 0 | 5 → 5 | 15,147 → 15,327 |
| portugal | 322 → 0 | 0 → 0 | 7 → 7 | 27,599 → 27,606 |
| madeira | 21 → 0 | 0 → 0 | 3 → 3 | 2,014 → 2,038 |
| canaries | 88 → 0 | 0 → 0 | 2 → 2 | 9,569 → 9,667 |
| salvages | 0 → 0 | 0 → 0 | 0 → 0 | 248 → 248 |
| azores | 72 → 0 | 0 → 0 | 0 → 0 | 6,119 → 6,211 |
| strait | 30 → 0 | 0 → 0 | 2 → 2 | 2,566 → 2,600 |
| channel-east | 611 → 0 | 0 → 0 | 3 → 3 | 10,096 → 10,812 |
| mediterranean-west | 289 → 0 | 0 → 0 | 1 → 1 | 11,657 → 12,001 |
| balearics | 221 → 0 | 0 → 0 | 5 → 5 | 10,967 → 11,230 |
| gulf-of-lion | 340 → 0 | 0 → 0 | 5 → 7 | 9,392 → 9,817 |
| ligurian-sea | 246 → 0 | 0 → 0 | 5 → 5 | 17,583 → 17,860 |
| tyrrhenian | 401 → 0 | 0 → 0 | 2 → 2 | 16,290 → 16,779 |
| catalan-coast | 49 → 0 | 0 → 0 | 1 → 1 | 2,236 → 2,287 |
| sardinian-sea | 353 → 0 | 0 → 0 | 5 → 4 | 13,144 → 9,048 |
| tunis-coast | 460 → 0 | 0 → 0 | 2 → 3 | 10,410 → 10,941 |
| sicily | 553 → 0 | 0 → 0 | 11 → 10 | 18,303 → 18,933 |
| morocco-larache | 33 → 0 | 2 → 0 | 1 → 1 | 2,264 → 4,237 |
| morocco-sallee | 94 → 0 | 0 → 0 | 5 → 3 | 9,821 → 9,934 |
| morocco-mogador | 53 → 0 | 2 → 0 | 0 → 0 | 4,247 → 7,056 |
| morocco-noun | 68 → 0 | 0 → 0 | 0 → 0 | 4,484 → 4,567 |
| **every region** | **5,618 → 0** | **4 → 0** | **90 → 88** | **256,289 → 262,656** |

The lines and the rings by region and level are the same counts as at 2380f350 (the chaining
is the guard's and the meetings' to change, not the tracing's). Sardinian sea's points fall:
lines that met before were drawn as traced, and with the guard's chords kept short they meet
no more, so they are simplified; Larache's and Mogador's rise, the touching lines now drawn
as traced.

**Should 6, the audit keyed by place.** A level-2 end at the edge of a harbour patch's level-3
tiles is keyed by the tile it abuts (`b-coast:<region>@<tile>`, with `/<across>` where it
meets another region's tile): the seven entries by region are nine by tile, each with its
count (Vigo twice, Ferrol, Las Palmas, the west edge of Falmouth's patch, Hyères 2, Leghorn,
Vigo across the seam twice, the Aeolian islands across the seam 2). A gap opened anywhere
else in the region is a finding of its own, and the audit fails on it.

**Should 7.** Truth 7-993: every region names its coast file, it is on disk, and nothing else
lies in the coast's folder (no region unlisted, no shore or drying file). Truth 7-992 (the
two layers served) went out with them; its number is not reused.

**May follow, not done:** a one-cell rule for the guard (the guard is blind to a passage one
cell wide; 2b's note will say whether it is worth its cost); a parse-once of the coast for
`/api/chart`; the constant −6.5 m block over Recouvrance, the depth tiles' and 2b-ii's.

## The heights' tiles out of the rules' fingerprint (the lead's 2026-12-18, 06:34)

The rules' fingerprint (`freesail/core/world.py`, `fingerprint_of`) read every file under
`data/` but the depth tiles, so it read all of `data/charts/heights/` on every process start.
That is 6.4 MB now, and a hundred and more when every coast's heights are built, against
package 128's bound of 64,000,000 bytes. The manifest already lists every height tile with its
bytes and its SHA-256, and has since step 1 (3e425556): 81 tiles, each matching its file.
So the heights' tiles leave the fingerprint as the depth tiles have, and a tile changed still
moves the stamp, by its line in the manifest.

- **The line**: `fingerprint_of` leaves out `data/charts/heights/**/*.npz`, the tiles the
  manifest lists. The heights' notice (`data/charts/heights/LICENCE.md`) is data like any
  other and stays in.
- **What is read:**

  | | files | bytes |
  |---|---|---|
  | before: the trunk at 3f57d99b with this branch merged | 825 | 29,291,850 |
  | after: this hash | 744 | 22,846,734 |

  The 81 tiles go out, 6,445,443 bytes; world.py's own new lines add 327.

- **The truths:**
  - `tests/test_replay.py`'s fingerprint test: its set of what is read leaves the heights'
    tiles out and keeps their notice. Its tree of its own shows a height tile changed
    leaving the fingerprint as it was, and the notice changed moving it. The bound stays
    64,000,000 bytes.
  - **7-1004**: one of channel-west's real tiles, with its manifest entry, in a tree of one
    rule. One byte changed leaves the fingerprint as it was. The manifest rebuilt (the
    tile's bytes and SHA-256 written again, as `write_manifest` writes them) moves it.
  - **7-965** is the other half, as it stands: a tile changed WITHOUT the manifest rebuilt is
    refused by the chart's reader, a `ChartError` naming the tile, its bytes and SHA-256
    checked against the manifest's.
- **Every save's stamp moves once, at this merge**: the fingerprint is of other files. The
  owner's standing word of 18 December covers it (saves need not outlast a build, for now).

**The renumbering** (the lead's 06:51): step 3's truths in `tests/test_coast.py` are
renumbered, a renaming alone with no assertion changed. 7-980 → 7-990, 7-981 → 7-991,
7-983 → 7-993, and 7-982 (kept for the shore's return) → 7-992. The numbers 7-980 to 7-989
are package 148's. This report's mentions and conftest's slow list are renamed with them.

**With this hash**: 61d34d2e, the drowned ground in every region's harbour boxes
(`docs/design/Report-Package147-DrownedGround.md`, documents alone), which the lead ruled at
06:05.

## 2b-i, the marks (the lead's rulings of 2026-12-17, 21:24, 21:32 and 22:02, and of 2026-12-18, 03:25)

The owner's word of 17 December ("the chart session may mend the harbour patches to properly
represent land, or at least not-water") taken for the four marks the trunk's chart drowned:
Pendennis Castle under 5.4 m of water, Drake's Island 7.4 m, the Star Castle on St Mary's
6.8 m and Brest's château 1.0 m. With them come the three polygons drawn over high ground,
trimmed, and the heights rebuilt on the new mask. Nothing of 2b-ii is built.

### How it is built

- **`data/charts/ground/channel-west.yaml`** (new) holds each body and trim by its runs of
  level-3 cells. `tools/marks_ground.py` (new) derives them from the land model: the
  heights layer's own, Copernicus GLO-30 with the works taken out and raised to the datum
  by the mean level. Its `runs`, `cells` and `highest_over_tide_m` are the tool's; the rest
  is the ruling's. (This said that the derivation is idempotent over cells it already made
  land. That was so of these seven entries and not of the rule, and it is no longer asked: the
  ground is derived only from a chart built without it. See "The second reading of step 4".)
- **Rule 4.** `tools/build_charts.py`'s `apply_ground` makes each listed cell land at the
  highest tide and a decimetre (the build's floor), after the patches and before the
  distance field. The heights layer then holds the ground. The manifest lists the file and
  the cells (`ground:`), and the ground files enter the build's hash.
- **The rebuild.** channel-west, through the builder, from its three fetches (EMODnet's mean and
  greatest elevation, GEBCO's grid) downloaded again on 18 December 2026. The manifest gives that
  date and the new files' checksums: the files differ from October's and November's, their values do
  not (the dry rebuild below). `save_tile` now writes a tile only when its arrays differ: the old tiles were
  written by numpy's own `savez` (zip version 45), so a rebuild could not reproduce them
  byte for byte, though it reproduced their values exactly. A dry rebuild before any
  change left all 2,547 tiles byte-identical.
- **The datum-fill key.** The builder now writes `fill_to_chart_datum` only where it is
  true, as every region built without it is listed; a rebuild of channel-west had added
  `false`.

### The bodies and the trims, counted

| entry | ruled as | water | low land | cells | highest over the tide |
|---|---|---|---|---|---|
| pendennis-headland | the headland east of 5.0505 W (1,946 water as measured) | 1,948 | 233 | 2,181 | 57.4 m |
| drakes-island | the island placed by the model | 203 | 0 | 203 | 22.2 m |
| the-garrison | the Garrison and Star Castle (2,529 water as measured) | 2,549 | 646 | 3,195 | 43.3 m |
| brest-chateau | the château and its rock | 1,674 | 0 | 1,674 | 37.1 m |
| brest-naval-port-trim | Recouvrance's hillside and the plateau over Laninon (79 left water) | 11,878 | | 11,878 | 103.1 m |
| brest-quays-trim | the château's rock under the commercial port's polygon (260 of the sheds left water) | 1,154 | | 1,154 | 49.7 m |
| crow-bar-trim | the islands' ground beside Crow Bar, all on one side of it (none left water) | 336 | | 336 | 40.2 m |
| **all** | | | | **20,621** | |

**The water beyond the ruled counts** is the 0.0 m cells, which step 3's guard (Should 4)
makes open water: Pendennis's 2, the Garrison's 20 and the château's 6.

**The low land, a choice of mine, said to the lead at 04:46 and let stand at 04:53.** The Pendennis and Star Castle
points stood on chart land at 0.1 to 0.5 m, under the highest tide, so a body of water alone
left them unheld. A body therefore also takes the chart's land under the highest tide that
is joined (eight ways, through such land) to the mark's own point, where the ground opened
by 45 m stands a metre over the tide. My first version also reached that low land from the
body's water. The Garrison then ran through Hugh Town along St Mary's shore toward Peninnis
(4,723 cells, 1,528 of them east of the Garrison), and the château took the town's slope
north of it (2,094). Low land is now never reached from the water: the Garrison keeps its
hill's own ring (646), Pendennis its headland's (233), and the château none. The first
version's failure is a test, both ways:
- 7-1000 holds the Garrison's body west of 6.3125 W and north of 49.9080 N. It ends at 6.31299 W,
  Hugh Town's isthmus, which its ruled water crosses.
- 7-1000b plants a drowned hill with its mark on a ring of low land, and a strip of low land
  under a town's roofs along the next shore from the hill's water. The body takes the hill
  and the ring and never the strip. Run against the first rule, the plant fails at "the next
  shore's, never".

**The trims** are of old ground, not of roofs (rule 3, the lead's 21:24): a polygon's water
where the ground opened by about 46 m (a disk of 45 m) stands five metres over the highest
tide and is joined, four ways, through such ground to ground outside the polygon. A polygon
cell five metres over the tide by the surface that the opening or the joining leaves is
listed as left water: the naval port's 79, the quays' 260 (the commercial port's sheds), and
Crow Bar's none. What remains as land is Recouvrance's hillside and the plateau over
Laninon, and the château's rock where the commercial port's polygon covered it.

**Pendennis and the docks, LEFT for 2b-ii** (the lead's 04:53, 2). 84 samples of Pendennis's
body lie north of the docks' works exception ("Pendennis Castle and its headland", south of
50.150 N), inside the docks' area: 50.1503 to 50.1528 N, 5.0503 to 5.0475 W. The heights hold
them lowered by the works, 9.2 to 42.5 m, mean 14.8 m. They are the docks' made ground east
of 5.0505 W, the waterfront that 2b-ii judges, and they are counted in 7-976's re-recorded
row.

### The tiles, exactly

The depth tiles: seven level-3 tiles change cells, two more only their distance field, and
channel-west's coast is redrawn (`coast/channel-west.geojson`).

| tile | cells changed | water to land | low land raised | distances moved |
|---|---|---|---|---|
| 3/173920_-16192 | 714 | 714 | 0 | 6,427 |
| 3/173920_-16448 | 5,263 | 5,263 | 0 | 7,349 |
| 3/174176_-16192 | 2,114 | 2,114 | 0 | 3,509 |
| 3/174176_-16448 | 6,615 | 6,615 | 0 | 6,615 |
| 3/179552_-22848 | 3,531 | 2,885 | 646 | 12,734 |
| 3/179552_-23104 | 0 | 0 | 0 | 18 |
| 3/180320_-18240 | 2,181 | 1,948 | 233 | 38,420 |
| 3/181088_-14912 | 0 | 0 | 0 | 1,033 |
| 3/181088_-15168 | 203 | 203 | 0 | 11,640 |

Brest's four tiles hold the château and the two Brest trims (14,706 cells); Scilly's
179552_-22848 the Garrison and Crow Bar (3,531); Falmouth's 180320_-18240 Pendennis (2,181);
Plymouth's 181088_-15168 Drake's Island (203). 179552_-23104 and 181088_-14912 change their
distances only (18 and 1,033), the new land being within their reach across the seam.

The heights tiles: fifteen change. The fine tiles gain samples only where the marks' ground
now stands. Falmouth's 180320_-18240 and 180832_-18240 also move on the seam at 5° W (246 and
136 samples, by −5.7 to +5.9 m), and seven level-2 tiles on their seams (up to 1.8 m).

| tile | held before → after | gained | moved (m) |
|---|---|---|---|
| 1s/173664_-16192 | 65,837 → 65,990 | 153 | 0 |
| 1s/173664_-16704 | 111,869 → 113,110 | 1,241 | 0 |
| 1s/174176_-16192 | 38,009 → 38,523 | 514 | 0 |
| 1s/174176_-16704 | 68,209 → 69,917 | 1,708 | 0 |
| 1s/179296_-22848 | 8,303 → 9,135 | 832 | 0 |
| 1s/180320_-18240 | 92,956 → 93,471 | 515 | 246 by -5.7..+5.9 |
| 1s/180832_-15168 | 57,188 → 57,230 | 42 | 0 |
| 1s/180832_-18240 | 70,102 → 70,102 | 0 | 136 by -2.0..+2.4 |
| 2/179808_-15168 | 46,250 → 46,250 | 0 | 73 by -0.5..+1.0 |
| 2/179808_-18240 | 79,732 → 79,732 | 0 | 214 by -1.3..+1.2 |
| 2/181344_-12096 | 64,799 → 64,799 | 0 | 98 by -1.8..+0.5 |
| 2/181344_-15168 | 259,806 → 259,806 | 0 | 426 by -1.0..+1.4 |
| 2/181344_-18240 | 139,239 → 139,239 | 0 | 145 by -0.9..+0.8 |
| 2/182880_-12096 | 103,680 → 103,680 | 0 | 191 by -1.7..+0.9 |
| 2/182880_-15168 | 122,875 → 122,875 | 0 | 162 by -1.0..+0.5 |

### The two features moved, and Drake's checkpoint (the lead's 21:24, 2, and 21:32, 1)

- **drakes-island**: 50.36211 N 4.16060 W → **50.3554 N 4.1535 W**, the island's rock as
  the model sets it (its centre). The old point stood 430 m north-west, on Devil's Point's
  foreshore. The Plymouth patch's control point for the island moved with it, from
  50.3577 N 4.1548 W: hand-entered with no source, 170 m north in the Sound's water. No
  period fix was worked: White 1835's transit wants Tor House, which the data lacks.
- **brest-castle**: 48.38294 N 4.49824 W → **48.3825 N 4.4945 W**, the castle on its rock at
  the Penfeld's mouth, where the Brest patch's checkpoint sets it. Bellin 1773 draws the
  château there, his fit's residual on Brest's north shore 0 to 100 m. The old point stood
  250 m west, on the foreshore west of the Penfeld.

Each feature's `source` says so, old beside new. On the 2b-i chart both old points are
foreshore under the highest tide, where the heights hold nothing (7-1000).

**What moves in sight** (the lead's 21:24, 2). The candidates are every test whose closure
names a scenario in which either mark can be seen: 269 entries, 577 tests, 509 of them
fast and 68 slow.
- The fast ones pass whole in the gate (below).
- The 68 slow ones were run on 2b-i's tree with a recorder of `Chart.in_sight` and
  `Chart.nearby`. Twenty of them meet a moved feature: drakes-island in the Plymouth days
  (the tender's, the powder's, the maker's, the trials' doors) and brest-castle in gate 5c's
  and 6a's.
- Five pinned days move, each traced by diffing the day's every line against the trunk's
  (cc672108) and declared below. The rest hold their pins: their lines are the same.
  Gate 5b's passage failed once under the recorder (781 lines for 753) and passes plain, on
  both trees: the recorder's own doing, not 2b-i's.


### Every game point the new ground touches

Every latitude and longitude in the game's data inside channel-west (355 points: the ports'
roads, anchorages, moorings and quays, the tide tables' places, the features, the
scenarios), read on the trunk's chart and on 2b-i's, old beside new. The four marks' points
(Pendennis 0.1 → 6.1 m above the datum, Star Castle 0.45 → 6.3, and the two moved) now
stand on land, as they should. Two other points do too:

- **The tide tables' "Scilly"** (Moore's and Norie's, 49.914 N 6.317 W): −3.69 → 6.3 m. It
  stands on Hugh Town's isthmus, which the Garrison's ruled water body crosses. It is a
  place in the epitome's tables, read for distances only; on land it does nothing wrong.
- **Brest's mooring**: see below.

### Brest's mooring, moved into the Penfeld (the owner's word of 2026-12-18, 04:55)

`data/ports/brest.yaml` put "the Penfeld, under the castle" at 48.3815 N 4.4935 W. That point
lies EAST of the castle, on the château's rock as the model and Bellin 1773 both have it,
inside the château's ruled body. On 2b-i's chart it read 7.8 m above the datum, 128 m from
water, the audit's one new finding (f-dry). Before 2b-i it read 1.38 m at the datum, the
known f-depth finding, carried for 2b-ii. The lead refused a pool inside the rock. The owner,
asked "Shall the chart session move Brest's mooring into the Penfeld as proposed?", answered
"Yes, the Brest mooring may be moved."

- **The point**: 48.3815 N 4.4935 W → **48.3848 N 4.4961 W**, 390 m north-north-west: the
  river's mouth on the castle's west side. The castle stands on the east bank, and the
  Penfeld runs in north past its west wall to the arsenal. The file says so in its own
  words; the mooring's name is unchanged, as it now agrees with its point.
- **The water is a hole, and carried fault 134 stands** (corrected 21 December, from the first
  reader's measure and mine after it; this section said "hours aground in 1805: 0" and "2.5 m under
  her keel", both read at the one point). The 7.6 m at the datum is one block of 49 cells, 108 m by
  72 m, and all the river round it is shoaler. The least water on the way in from the Bay is **1.0 m**
  at the datum on 2b-i's chart. On step 4's, whose fill is raised, the river **dries 3.1 m**
  (48.3815 N 4.4959 W), and the pool is the same.
- **Lying on the point, a long hull has an end over the bank.** The headings, with their opposites,
  on which she touches at low water of mean springs (1.34 m over the datum):

  | ship (length, draught) | under her at the point | 2b-i's chart | step 4's chart |
  |---|---|---|---|
  | smack, lugger, cutter, schooner, brig, corvette (12 to 35 m; 1.9 to 3.8 m) | 5.2 to 7.0 m | none | none |
  | the frigate (41.8 m; 4.60 m) | 4.34 m | none (085 to 095 at 1805's lowest) | 065 to 115 |
  | the 74 (51.2 m; 6.46 m) | 2.48 m | 050 to 130 | 045 to 135 |
  | the three-decker (61.3 m; 7.94 m) | 1.00 m | 035 to 145 | 035 to 145 |

- **At a single anchor no hull lies there, on either chart.** The game's 27 fathoms of cable carry her
  clear of the pool, and the castle's bank is 56 m to the eastward. In twelve knots from the
  south-west, for fourteen hours from 14 June 1805, the smack, the lugger, the cutter, the frigate and
  the 74 each touched the pool's rim or that bank inside two minutes, struck 10 to 22 times, and lay
  aground for 819 to 837 minutes of the 840. A ship lay in the Penfeld made fast ahead and astern, which the game does
  not yet do.
- **What the file says now** (`data/ports/brest.yaml`). The point stays (the lead's ruling of 21
  December, 23:49) and the four fathoms stay as the pool's. The comment says what the pool is and
  what lies round it, and `deep_draught_ft: 6` sends a ship that draws more to the Bay. The six feet
  come from both charts:
  - On 2b-i's it is the metre in the river, with 1.34 m of tide over it and half a metre to spare.
  - On step 4's, a vessel of six feet crosses the bank with half a metre to spare on nine high waters
    in ten of 1805, one of nine feet on half of them, the frigate on none.
  - No engine code reads the limit yet (`Port.mooring_for` has no caller), so no day moves for it.
- **What a player is served differently**: nothing shipped puts a ship on this point. A player who
  takes one there finds the hole.
- **The cure is step 2b-ii's.** Bellin's chart of 1773 has soundings in the river: 1½ brasses at its
  mouth under the castle, then 3, 3 and 3 up to the arsenal, with 3¼ and 4 outside. The river is to be
  cut from the Bay to the arsenal, each piece at its own sounding, as the road of Aix was.
- **The audit**: f-dry is gone. The known f-depth entry is out too, because the grid holds the file's
  depth at the point and the known list may carry only what the sweep finds. The audit reads the point
  alone and cannot see a hole. A note stands in the entry's place in `tools/audit_chart_known.yaml`,
  and **Brest's mooring stays on fault 134's list** until 2b-ii. The old point (the paragraph above)
  held 1.38 m at the datum before this step.

**The pinned days that move, old beside new.** Each is traced, and each pin is re-recorded
with the old value beside the new, measured on the trunk 76c976ea (package 134's pilot's
let-go among it) and on that trunk with 2b-i merged:

| day | what parts | the pin, old → new |
|---|---|---|
| gate 5c, the merchant passage (constants; truth 77) | the castle of Brest at its rock is raised three minutes later (97020 for 96840), and in the Goulet's fixes the castle and the town are named the other way about: 36 lines out and 37 in, words alone. Her ticks and end state are the same to the bit. | lines 3,151 → 3,152; digest 9af0040e9721e5bb → 736dbf45778377b4 |
| gate 5c, the naval cruise (constants; truth 77) | Drake's Island at its rock bears N by W nine cables from her start in the Sound, for NNW a mile: seven lines' words. Her lines and end state are the same. | digest 3072cf0b83a8bee2 → 1ef1a38673a90095 |
| gate 6a, the schooner on an intent (constants; truth 77) | the castle is raised off the Goulet on another bearing; her fixes, and so her track, part there. She anchors a tick sooner and is brought up three sooner, 60 m on (48.326109 N 4.706457 W for 48.325934 N 4.705702 W). 35 lines out and 35 in, of 2,111. | anchored [57, 110305] → [57, 110304]; brought up 111238 → 111235; digest bf2abd9170d3c4b6 → 3e72dacc25572720 |
| truth 78, the fake captain's merchant passage | the merchant passage's line | lines 3,163 → 3,164 (the merchant's and twelve); digest 9753920965f6a76c → e08023b637e9a610 |

No pinned day moves for Brest's mooring: the gate passes whole, the brig's test in Carrick Road
with it (below), and every moved line above is a sighting of one of the two features, or follows
from one.

**The shipped days with the world's business in them, which no pin holds** (the first reader's second
must). Every shipped scenario of the region with `business: on`, nine of them, sailed for twelve hours at
seed 7 on the tree before this step (155cc207) and on it. A list, not a pin. Four part and five are the
same to the digest:

| scenario | lines, old → new | digest, old → new | where it parts, and what moves |
|---|---|---|---|
| dispatches-falmouth | 971 → 910 | e405516b11fe7e13 → a4e48420c9943229 | tick 1260, words; at 2400 **the player's own ship sails otherwise**. Pendennis Point is land now: the captain, beating out, has it five cables ahead and puts her about, where he shaped a new course for land at eight. She is up to 4.4 km from her old track, and lets go in the Sound at 30524 for 32052, 420 m from the old place |
| merchant-schooner-plymouth | 138 → 140 | 2a2ed53a754a971a → 6ea56010b0079c04 | tick 12600. The Sao Pedro (`business-2`) takes her bearings on Drake's Island at its new place from tick 3600, and is up to 867 m off her old track at 21000; `business-3` up to 155 m at 24000. The player's ship does not move |
| merchant-ship | 164 → 164 | 354561ba668f456f → 74ea8f47faf544d9 | tick 0: the lookout names the land about Pendennis Point, eight cables. Two lines out and two in; no vessel moves |
| prize-home | 861 → 862 | f9b2dc00bce5a5ac → 18203042a81b7d8b | tick 27540: the lookout calls land ahead. One line out and two in; no vessel moves |
| lugger-roscoff, merchant-brig, merchant-cutter, smack-falmouth, the-channel-observed | 115, 120, 117, 132, 41 | the same | nothing |

**Windows' pins** (the lead's question of 2026-12-21, 22:10). One test may turn red on Windows
alone, and none other is expected to:
- `tests/test_known_truths.py::test_the_schooner_on_an_intent_alone_at_seed_7_has_its_own_constants`.
  Its Windows figures are the trunk's, not measured on this chart. On Linux she anchors a tick
  sooner (110305 → 110304) and is brought up three sooner (111238 → 111235), because the castle of
  Brest gives her another bearing, so Windows' 110371 and 111302 may move by as little. The states,
  the pilot's wait, the boat for the prices and the count of lines do not move on Linux.
- Possible, and not expected: the four tests under `ON_WINDOWS_THE_BRIG_TAKES_THE_GROUND` (gate 5c's
  merchant constants, truth 77's merchant, truths 78 and 79) are strict expected failures there. The
  mark's own words trace the brig's grounding to a fix by cross bearings that takes another third
  mark, and the castle of Brest has moved. Should she now come in on Windows, they turn red by
  passing, which is the mark's own signal to take it off.

So that one Windows run gives every figure, gate 6a's six figures that are each system's own are
now tried together and all that part are said at once. Each was an assertion of its own, and a run
said the first alone. The figures and the comparisons are the same.

**The one test that waited on the planner**:
`tests/test_ports.py::test_a_crewed_stranger_in_carrick_road_deals_with_the_port_by_her_own_boat`.
Its brig is made in Carrick Road bound for Falmouth. The planner sent her out to sea to
come in, and her first leg crossed Pendennis Point, now land, so her making was refused.
The lead ruled it the planner's (fault 135, package 134's builder), and the test was not
edited. That mend, af57885a, is in the trunk at 3d52a4d3 and merged here at 155cc207. On the
merged tree the test passes, run on 21 December.

### Laninon, and what Faden shows (the lead's 21:32, 3)

The naval polygon lies wholly on Bellin 1773's land: the plateau he marks "Cemetière",
inland of the Butte. His shore runs south-west from the Butte as a hachured cliff, and
today's chart has its shore along that cliff, within his fit's 100 m. The model's shore
bulges seaward of it only near the Butte, at Laninon's quays: low ground 0 to 5 m over the
highest tide, in chart water, east of 4.506 W between 48.372 and 48.379 N. At and south of
the polygon's southern edge the chart has water there, before 2b-i and after; the trim
leaves it alone. Faden 1793 has no plan of the port, and his text says nothing of this
shore. So no wide made ground waits south of the polygon to be returned, and no polygon to
the south is proposed (the lead agreed at 21:54).

### The seam (the lead's 21:24, 5)

`tools/dem_reader.py`'s `DemMosaic.at` now interpolates across a tile's last column and last
row into its neighbour's first, east and south. Before, it repeated the last column: where
the columns are 1.5″ apart north of 50° N, the step between two tiles fell on one repeated
value. Without a neighbour it still clamps. Pinned by value in 7-1001: synthetic tiles read
across both seams. The heights at Falmouth's point 50.14500 N 5.00028 W: 25.0 m held before,
19.9 m after (the reader's decode gives 19.9). Level 2's column at 3.0004 W: its mean 145.819
→ 145.808 m (7-975).

### The lead's five findings of 22:02

1. **A moved box's old tiles.** `write_manifest` now takes the tiles of the piece's old box as
   well as its new box: unwritten tiles that either meets are removed. 7-973 adds the
   moved-box case: Plymouth's box moved 0.3° east, and none of its old tiles stays listed
   or on disk.
2. **7-977 is a tripwire, not a pin**, and its docstring says so. The pins are 7-975's heads
   (Ménez-Hom's band now from IGN's site 62973, 329.43 m, not from memory) and the new
   **7-1002**:
   - thirty-one heads and summits by the Ordnance Survey's pillars (23) and IGN's geodetic
     sites and RGE ALTI (8), over level 2 and every fine piece. Each is banded from its
     figure and the mean level's raise, 15 m under to 10 m over. The worst stand 12.5 m
     under (Brown Willy, a tor's crown in 3″ cells) and 6.6 m over (Carantec's Tour Blanche,
     trees and the tower);
   - the crowns: seventeen of the heads are each the highest ground within 300 m, lying
     within 100 m of the mark, so a block moved or mirrored off its hill is caught;
   - the spike: no sample whose eight neighbours are all held stands more than 10 m (1″)
     or 20 m (3″) over every one of them, in every region built. Measured: 7.0 m and
     11.1 m in channel-west, 6.8 m and 15.1 m in Cartagena.

   No head is pinned on drowned ground: Barnenez and the Pointe de Primel stand on the
   chart's water at level 2 and are 2b-ii's. Hensbarrow is left out (its china-clay tips
   stand over the pillar), and Berry Head is not pinned.
3. **7-976's ring** is widened from 15″ to 60″ about each work's area, which takes in the
   docks' spill north (0.0055 to 0.01°). Every ring is re-recorded (below).
4. **`confirm_sea` offline** asks the chart's own tiles: a 1° square named as sea is accepted
   only if some level of the chart holding the region covers the square whole and no level
   holds land there. Otherwise the build refuses, in words. 7-973: N50_W005 is refused ("holds
   land in its square"); N49_W008 is accepted.
5. **7-955b's sample** is spread over every piece and level 2: 30 points and up to 20 shore
   points a box.

### The marks pinned (7-1000)

By states and counts:
- each entry's cells, in the file and in the manifest;
- every listed cell land at the floor (the highest tide and a decimetre), and none listed
  twice;
- each mark's point land in the depth chart and held by the heights, with its highest
  ground in a band, held within 0.2 m;
- the two moved points, and the old ones now foreshore unheld;
- Drake's control point.

| mark | read within | highest held | band | its source |
|---|---|---|---|---|
| Pendennis Castle | 300 m | 65.2 m | 62.0 to 87.0 | Imray 1874 p. 88, "233 feet above high water" (71.0 m), and the highest tide, 6.0 m |
| Drake's Island | 150 m | 29.6 m | 21.1 to 33.2 | none found: a JUDGEMENT (15 m over the highest tide; the feature's 20 m, the raise and 10 m) |
| the Garrison | 150 m | 50.0 m | 21.2 to 53.2 | none found: a JUDGEMENT, as above (the feature's 40 m) |
| the château | 150 m | 40.1 m | 22.7 to 54.1 | none found: a JUDGEMENT, as above (the feature's 40 m) |

The pilots in `docs/references/pilots/` give no height for the last three. The web reader
read English Wikipedia's pages on Drake's Island and Pendennis Castle and both French and
English pages on the château; Historic England refused it (403), and no Garrison page
answered. None gave a figure.

### The truths re-recorded, old beside new

| truth | what | before | after | why |
|---|---|---|---|---|
| 7-969 | level 2's bytes | 4,106,681 | 4,106,676 | the seam |
| 7-970 | 1″ bytes | 2,206,067 | 2,212,270 | the marks' ground held, the seam |
| 7-970, 7-974 | 1″ samples held: Falmouth, Plymouth, Brest, St Mary's | 652,844, 227,700, 420,981, 16,087 | 653,359, 227,742, 424,597, 16,919 | the marks' ground held (Roscoff and Dartmouth unchanged) |
| 7-975 | level 2's column at 3.0004 W, its mean | 145.819 | 145.808 | the seam |
| 7-976 | every work's ring | at 15″ | at 60″ | finding 3 |
| 7-976 | falmouth-docks: area, exception | 793 at 23.289, 77 at 26.808 | 877 at 22.475, 450 at 39.606 | Pendennis's headland held (84 in the area, lowered; 373 in the exception) |
| 7-976 | brest-town-roofs: exception | 7,766 at 37.435 | 8,413 at 38.793 | the naval port's trim held by the Penfeld |
| 7-977 | tiles by count and mean | | 7 of the 15 changed tiles | the other eight moved under its centimetre |

### The marks of the five patches against their ground (the lead's 21:24, 2)

Measured before 2b-i on the features' points: the two moved rows on their old points. The
last two columns are on 2b-i's chart, at each feature's point as it now stands. Off = metres
from the point to the nearest model ground 3 m or more over the highest tide, for land marks
only; OFF flags more than 60 m. Nothing moves but the two: the doubtful ones were ruled for
2b-ii at 21:54.

| patch | id | kind | stated height | chart at point | model over tide at point | off (m) | highest within 400 m | at (m) | flag | after 2b-i: chart at point | held at point |
|---|---|---|---|---|---|---|---|---|---|---|---|
| falmouth-helford | coverack | place | 20 | 22.1 | -2.9 | 97 | 60.3 | 390 | OFF | 21.9 | 6.2 |
| falmouth-helford | lowland-point | headland | 10 | 20.2 | 4.5 | 5 | 71.9 | 400 |  | 19.9 | 10.0 |
| falmouth-helford | manacle-point | headland | 40 | 0.6 | -1.5 | 31 | 55.3 | 349 |  | 0.4 | none held |
| falmouth-helford | st-keverne-church | church | 110 | 90.8 | 86.0 | 5 | 97.9 | 399 |  | 90.8 | 92.1 |
| falmouth-helford | helford-river | place | 10 | 0.5 | -2.8 | 164 | 46.0 | 398 | OFF | 2.1 | 2.2 |
| falmouth-helford | rosemullion-head | headland | 40 | 0.4 | -2.8 | 116 | 52.3 | 398 | OFF | 0.4 | none held |
| falmouth-helford | mawnan-church | church | 60 | 54.6 | 67.6 | 4 | 70.7 | 398 |  | 54.6 | 73.6 |
| falmouth-helford | nare-point | headland | 30 | 2.2 | -2.8 | 142 | 57.1 | 398 | OFF | 2.7 | none held |
| falmouth-helford | pendennis-castle | castle | 71 | 0.1 | 18.2 | 1 | 57.4 | 209 |  | 6.1 | 23.8 |
| falmouth-helford | pendennis-point | headland | 30 | 1.5 | -2.7 | 36 | 57.4 | 266 |  | 1.6 | none held |
| falmouth-helford | st-anthony-head | headland | 22 | 0.1 | 52.1 | 9 | 65.2 | 272 |  | 0.6 | none held |
| falmouth-helford | st-anthony-light | light | 22 | 0.1 | 52.9 | 8 | 65.2 | 265 |  | 0.5 | none held |
| falmouth-helford | st-mawes-castle | castle | 25 | 11.2 | 26.1 | 6 | 64.3 | 399 |  | 10.8 | 30.7 |
| falmouth-helford | mylor-point | headland | 15 | 1.9 | 28.0 | 2 | 62.1 | 302 |  | 2.0 | none held |
| falmouth-helford | trefusis-point | headland | 20 | 8.4 | -2.8 | 155 | 66.7 | 399 | OFF | 3.8 | none held |
| falmouth-helford | falmouth-town | town | 25 | 1.3 | 34.4 | 7 | 56.1 | 337 |  | 0.7 | none held |
| falmouth-helford | falmouth-church | church | 30 | 33.8 | 35.7 | 2 | 57.5 | 321 |  | 33.7 | 41.3 |
| falmouth-helford | st-budock-church | church | 90 | 63.1 | 67.9 | 2 | 90.5 | 396 |  | 63.2 | 74.0 |
| falmouth-helford | nare-head | headland | 100 | 91.9 | 92.4 | 5 | 100.6 | 177 |  | 91.9 | 98.5 |
| plymouth-cawsand | rame-head | headland | 100 | 19.4 | -2.6 | 42 | 100.2 | 398 |  | 19.6 | 6.2 |
| plymouth-cawsand | rame-church | church | 110 | -3.1 | -2.9 | 75 | 93.1 | 399 | OFF | 1.4 | 5.0 |
| plymouth-cawsand | penlee-point | headland | 40 | 1.3 | 57.1 | 7 | 99.7 | 399 |  | 1.0 | none held |
| plymouth-cawsand | cawsand-town | town | 15 | 37.3 | 31.0 | 2 | 87.8 | 400 |  | 37.2 | 36.8 |
| plymouth-cawsand | maker-tower | church | 130 | 75.2 | 64.8 | 5 | 109.9 | 398 |  | 75.3 | 68.6 |
| plymouth-cawsand | plymouth-mewstone | island | 59 | 0.6 | -2.9 | 244 | 53.0 | 399 | OFF | 0.6 | none held |
| plymouth-cawsand | drakes-island | island | 20 | 0.5 | 6.6 | 5 | 14.6 | 359 |  | 6.2 | 23.6 |
| plymouth-cawsand | mount-batten | tower | 25 | 0.2 | -2.9 | 128 | 27.6 | 396 | OFF | 0.7 | none held |
| plymouth-cawsand | plymouth-citadel | castle | 40 | 12.4 | 25.6 | 5 | 33.9 | 215 |  | 12.7 | 32.3 |
| plymouth-cawsand | plymouth-town | town | 30 | 17.3 | 10.7 | 8 | 27.1 | 400 |  | 17.4 | 16.6 |
| scilly | st-agnes-light | light | 47 | 11.3 | 12.7 | 5 | 26.0 | 97 |  | 11.4 | 18.3 |
| scilly | st-agnes-island | island | 30 | 6.3 | 20.9 | 7 | 25.5 | 83 |  | 6.0 | 26.5 |
| scilly | st-marys-island | island | 50 | 17.7 | 17.8 | 9 | 33.5 | 398 |  | 17.5 | 22.7 |
| scilly | hugh-town | town | 10 | 1.6 | -3.0 | 105 | 35.1 | 391 | OFF | 1.6 | none held |
| scilly | star-castle | castle | 40 | 0.1 | 41.6 | 9 | 43.3 | 78 |  | 6.3 | 48.2 |
| scilly | peninnis-head | headland | 30 | -10.8 | 19.6 | 8 | 31.8 | 394 |  | -11.1 | water |
| scilly | peninnis-mill | mill | 45 | 0.0 | 1.7 | 8 | 32.1 | 214 |  | 0.1 | none held |
| scilly | st-martins-daymark | beacon | 67 | 0.5 | -3.0 | 125 | 36.9 | 271 | OFF | 0.6 | none held |
| scilly | st-martins-island | island | 45 | 1.2 | -3.0 | 334 | 15.6 | 394 | OFF | 1.2 | none held |
| scilly | hangman-island | island | 15 | 0.3 | -3.0 | 194 | 35.7 | 327 | OFF | 0.3 | none held |
| scilly | samson | island | 40 | 2.0 | 10.4 | 7 | 34.4 | 135 |  | 2.3 | none held |
| scilly | annet | island | 18 | 0.9 | -2.9 | 76 | 7.9 | 398 | OFF | 0.9 | none held |
| scilly | nornour | island | 25 | 0.1 | -3.0 | 213 | 5.9 | 238 | OFF | 0.1 | none held |
| scilly | tresco | island | 40 | 11.3 | 5.3 | 9 | 36.4 | 162 |  | 11.4 | 12.2 |
| scilly | round-island-scilly | island | 40 | 0.1 | -3.0 | 73 | 36.8 | 170 | OFF | 0.1 | none held |
| brest-iroise | le-conquet | place | 15 | 17.2 | 27.2 | 8 | 31.4 | 398 |  | 17.0 | 34.7 |
| brest-iroise | kermorvan-point | headland | 15 | 1.9 | -3.5 | 43 | 27.0 | 396 |  | 1.9 | none held |
| brest-iroise | st-mathieu-point | headland | 30 | 0.6 | 24.5 | 7 | 30.9 | 399 |  | 0.8 | none held |
| brest-iroise | st-mathieu-light | light | 50 | 0.5 | 23.4 | 3 | 30.7 | 397 |  | 0.5 | none held |
| brest-iroise | bertheaume-point | headland | 40 | 2.7 | -1.3 | 9 | 35.7 | 396 |  | 3.1 | none held |
| brest-iroise | petit-minou | headland | 30 | 0.5 | -3.5 | 133 | 50.4 | 400 | OFF | 0.1 | none held |
| brest-iroise | pointe-des-espagnols | headland | 50 | 0.8 | -3.5 | 54 | 76.1 | 353 |  | 0.4 | none held |
| brest-iroise | portzic | headland | 40 | 3.9 | -1.5 | 20 | 54.8 | 302 |  | 4.1 | none held |
| brest-iroise | brest-castle | castle | 40 | 0.1 | 18.2 | 5 | 44.6 | 308 |  | 7.8 | 18.6 |
| brest-iroise | brest-town | town | 40 | 15.5 | 32.8 | 5 | 49.9 | 394 |  | 15.7 | 40.5 |
| brest-iroise | camaret-town | town | 15 | 0.9 | -3.5 | 134 | 26.3 | 334 | OFF | 1.0 | none held |
| brest-iroise | pointe-des-pezeaux | headland | 60 | 3.7 | -2.4 | 32 | 55.7 | 354 |  | 3.9 | none held |
| roscoff | ile-de-batz | island | 30 | 3.7 | 12.5 | 9 | 27.7 | 200 |  | 3.5 | none held |
| roscoff | roscoff | place | 15 | 3.9 | -4.6 | 125 | 7.6 | 271 | OFF | 4.0 | none held |
| roscoff | roscoff-church | church | 40 | 12.0 | 4.3 | 5 | 8.3 | 360 |  | 12.0 | 14.1 |
| roscoff | ile-verte-roscoff | island | 10 | 10.0 | -2.2 | 401 | 1.6 | 386 | OFF | 10.0 | 9.9 |
| roscoff | perharidy-point | headland | 10 | -0.4 | 8.6 | 4 | 17.1 | 117 |  | -0.4 | water |

### Sources

Cited in `docs/references/Charts.md` ("The named heights the heights layer is checked
against"): the Ordnance Survey's triangulation archive (OGL v3.0), IGN's geodetic sites
(Licence Ouverte, its first version) and RGE ALTI (Licence Ouverte 2.0), and Imray 1874 for
Pendennis. Nothing downloaded is committed. What each asks, and that it is met, is in "The
second reading of step 4", below.

### Step 3's carried findings taken here (the lead's 2026-12-18, 06:32), and a correction

**A correction to step 3's report.** Step 3's table gave the meetings within a level as
4 → 0 and at the seam as 90 → 88. Those were counted by a version of `meetings()` from before
its touch rule was final. Counted by the final code over every region:

| drawing | within a level | at the seam | all |
|---|---|---|---|
| 2380f350's (old) | 2 | 95 | 97 |
| 483fa9e7's (new) | 0 | 94 | 94 |

The reader's 94 is the count, and no collinear overlap stands among them: a vertex on
another's chord is already a touch. 2b-i's own redraw of channel-west leaves the seam at 94
(channel-west 11).

- **(i) a harbour patch's lines.** Truth 7-1003 counts each of the 120 harbour patches' level-3
  lines and rings by name: a line belongs to the patch whose box, widened by 0.08°, holds
  its centre, the nearest box's where two do. Each must stand within max(1, a twentieth) of
  its count as built, and no patch may hold none. The reader's plant (the Goulet's 47 lines
  and 45 rings removed) fails it.
- **(iii) the pins "as built".** 7-991's table (7-981 before the lead's renumbering of 06:51) is re-recorded to the counts as built on 2b-i's
  tree, and its band narrowed from max(2, a tenth) to max(1, a twentieth): catalan-coast's
  four level-2 lines no longer pass at two. The seam is pinned at 94 within the same band,
  where it had only a ceiling of 100.
- **(ii) the double coast** where two regions overlap waits for the shore layers' return,
  and **(iv)** Bas's least water is step 4's.

7-991's pins (lines / rings) that move, as pinned → as built on 2b-i's tree. Channel-west's
level 3 moves with 2b-i's own redraw; the rest were the twelve pins the reader found off.

| region | level 2 | level 3 |
|---|---|---|
| channel-west | 1385 / 1350 → 1385 / 1346 | 555 / 531 → 559 / 534 |
| channel-mid | 565 / 552 → 565 / 551 | 253 / 240 → 253 / 237 |
| biscay-north | 652 / 628 → 652 / 623 | 166 / 145 → 166 / 145 |
| portugal | 765 / 747 → 765 / 747 | 447 / 429 → 447 / 427 |
| channel-east | 377 / 362 → 377 / 361 | 235 / 219 → 235 / 215 |
| gulf-of-lion | 355 / 343 → 355 / 343 | 75 / 64 → 75 / 63 |
| ligurian-sea | 858 / 838 → 858 / 837 | 195 / 181 → 195 / 181 |
| catalan-coast | 4 / 1 → 4 / 1 | 29 / 25 → 29 / 24 |
| sicily | 668 / 636 → 668 / 636 | 421 / 390 → 421 / 389 |

### The moved days, line by line (the lead's 2026-12-18, 11:11)

Every line that differs, the trunk's (76c976ea) beside 2b-i's, from each day sailed whole on
both trees at seed 7, for the reader to read the day rather than re-derive it.

### gate 5c, the merchant passage: 3,151 lines → 3,152; 36 lines out, 37 in

Each block: the trunk's lines (−), then 2b-i's (+), as `tick` · actor · kind · text.

```diff
- 96840 · sim · lookout.sighting · The castle of Brest bearing NE by E, distant four leagues.

+ 97020 · sim · lookout.sighting · The castle of Brest bearing NE by E, distant four leagues.

- 114300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Penaleuch point S, Petit Minou W by S, the castle of Brest NE; the lines met within five cables. 48° 21' N, 4° 33' W by the fix, good to two cables, the fix the poorer figure; the account kept, within half a cable of it.
+ 114300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Penaleuch point S, Petit Minou W by S, Brest NE; the lines met within five cables. 48° 21' N, 4° 33' W by the fix, good to three cables, the fix the poorer figure; the account kept, within half a cable of it.

- 115500 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.
+ 115500 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N by E, Petit Minou W; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 115800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 115800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N by E, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.

- 116100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W by N; the lines met within seven cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within two cables of it.
+ 116100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within seven cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within two cables of it.

- 116400 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within five cables. 48° 19' N, 4° 29' W by the fix, good to three cables, the fix the poorer figure; the account kept, within five cables of it.
+ 116400 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. The account moved a cable to the ESE: 48° 19' N, 4° 29' W by the fix, good to three cables.

- 116700 · standing order 'pilot water' · bearing.taken · Penaleuch point bore WNW, two miles by estimation: the account kept.
+ 116700 · standing order 'pilot water' · bearing.taken · Penaleuch point bore WNW, two miles by estimation: the account moved a cable to the NNE.

- 116700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.
+ 116700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.

- 117000 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within two cables. The account moved a cable to the SE: 48° 20' N, 4° 30' W by the fix, good to two cables.
+ 117000 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within two cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 117600 · standing order 'pilot water' · bearing.taken · Penaleuch point bore WNW, two miles by estimation: the account kept.
+ 117600 · standing order 'pilot water' · bearing.taken · Penaleuch point bore WNW, two miles by estimation: the account moved a cable to the SSW.

- 117600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.
+ 117600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.

- 117685 · sim · sounding · And a quarter fifteen; mud. Two fathoms of tide allowed by the epitome: thirteen fathoms and a half on the chart. The account kept.
+ 117685 · sim · sounding · And a quarter fifteen; mud. Two fathoms of tide allowed by the epitome: thirteen fathoms and a half on the chart. The account moved a cable to the N by E.

- 118200 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.
+ 118200 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 119700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within two cables of it.
+ 119700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.

- 120300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.
+ 120300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N by E, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.

- 121800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. 48° 19' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.
+ 121800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.

- 122100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.
+ 122100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within half a cable of it.

- 122400 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 122400 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N by E, Petit Minou W by N; the lines met within four cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 122400 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within two cables. 48° 19' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.
+ 122400 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within three cables. 48° 19' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.

- 123300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 123300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within two cables of it.

- 123600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within two cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 123600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within two cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 123900 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within two cables of it.
+ 123900 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within three cables of it.

- 124800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.
+ 124800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.

- 125700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within half a cable of it.
+ 125700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 126000 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met in a point. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 126000 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met in a point. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.

- 126000 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W by N; the lines met within eight cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within two cables of it.
+ 126000 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within seven cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within three cables of it.

- 126300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, Brest N by E, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 126300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 126600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.
+ 126600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within two cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.

- 126900 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.
+ 126900 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within half a cable of it.

- 127200 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within seven cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within two cables of it.
+ 127200 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within seven cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within three cables of it.

- 127500 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within two cables of it.
+ 127500 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within two cables of it.

- 127800 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.
+ 127800 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.

- 127800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met in a point. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.
+ 127800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met in a point. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.

- 128100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.
+ 128100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.

+ 128487 · standing order 'the mark in the Bay' · order.rejected · Standing order 'the mark in the Bay': order not carried out ('come to an anchor'): she is at anchor already, riding by the best bower

- 129000 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within two cables of it.
+ 129000 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.

- 129600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within a cable. 48° 19' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within five cables of it.
+ 129600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within a cable. 48° 19' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure: it stands five cables to the SE by S of the account, and the account, good to a cable, is the better figure; the account moved two cables to the SE.

```

### gate 5c, the naval cruise: 2,274 lines → 2,274; 7 lines out, 7 in

Each block: the trunk's lines (−), then 2b-i's (+), as `tick` · actor · kind · text.

```diff
- 0 · sim · lookout.sighting · Drake's Island bearing NNW, distant a mile.
+ 0 · sim · lookout.sighting · Drake's Island bearing N by W, distant nine cables.

- 1800 · standing order 'bearings' · bearing.taken · Drake's Island bore NNW, a mile by estimation: the account moved a cable to the SSW.
+ 1800 · standing order 'bearings' · bearing.taken · Drake's Island bore N by W, nine cables by estimation: the account kept.

- 1800 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: the Shagstone SE, the Citadel N by E, Maker tower W by N; the lines met within a cable. The account moved a cable to the NE by N: 50° 21' N, 4° 09' W by the fix, good to a cable.
+ 1800 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: the Shagstone SE, the Citadel N by E, Maker tower W by N; the lines met within a cable. 50° 21' N, 4° 09' W by the fix, good to a cable; the account kept, within a cable of it.

- 3600 · standing order 'bearings' · bearing.taken · Drake's Island bore NNW, a mile by estimation: the account kept.
+ 3600 · standing order 'bearings' · bearing.taken · Drake's Island bore N by W, nine cables by estimation: the account kept.

- 5400 · standing order 'bearings' · bearing.taken · Drake's Island bore NNW, a mile by estimation: the account kept.
+ 5400 · standing order 'bearings' · bearing.taken · Drake's Island bore N by W, nine cables by estimation: the account kept.

- 7200 · standing order 'bearings' · bearing.taken · Penlee Point bore W by S, two miles by estimation: the account moved two cables to the S by E.
+ 7200 · standing order 'bearings' · bearing.taken · Drake's Island bore N, two miles by estimation: the account moved a cable to the NE.

- 7200 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: the Shagstone ESE, Drake's Island N by W, Penlee Point WSW; the lines met within two cables. The account moved two cables to the NE by E: 50° 20' N, 4° 09' W by the fix, good to a cable.
+ 7200 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: the Shagstone ESE, Drake's Island N by W, Penlee Point WSW; the lines met within two cables. The account moved a cable to the E: 50° 20' N, 4° 09' W by the fix, good to a cable.

```

### gate 6a, the schooner on an intent: 2,111 lines → 2,111; 35 lines out, 35 in

Each block: the trunk's lines (−), then 2b-i's (+), as `tick` · actor · kind · text.

```diff
- 108060 · sim · lookout.sighting · The castle of Brest bearing NE by E, distant three leagues.

- 108180 · sim · lookout.sighting · The Cock bearing NE by N, distant three miles: a danger.
+ 108180 · sim · lookout.sighting · The Cock bearing NE by N, distant two miles: a danger.
+ 108180 · sim · lookout.sighting · The castle of Brest bearing ENE, distant four leagues.

- 108540 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: La Parquette NNE, St Matthew's light NNW, the Cock NNE; the lines met within a cable. 48° 18' N, 4° 45' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.
+ 108540 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: La Parquette NNE, St Matthew's light NNW, the Monks NW; the lines met within a cable. The account moved a cable to the NNW: 48° 18' N, 4° 45' W by the fix, good to a cable.

- 108780 · sim · lookout.closing · The Cock bearing NNE, steady and closing: distant three miles.
+ 108780 · sim · lookout.closing · The Cock bearing NNE, steady and closing: distant two miles.

- 108840 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: La Parquette N by E, St Matthew's light NW by N, the Cock NNE; the lines met in a point. 48° 18' N, 4° 45' W by the fix, good to a cable; the account kept, within a cable of it.
+ 108840 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: La Parquette N by E, St Matthew's Point NW by N, Point Bertheaume NE by N; the lines met in a point. 48° 18' N, 4° 45' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.

- 109140 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: La Parquette N, St Matthew's light NW, the Cock NNE; the lines met within a cable. The account moved a cable to the WNW: 48° 18' N, 4° 44' W by the fix, good to a cable.
+ 109140 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: La Parquette N, the Cock NNE, St Matthew's light NW by N; the lines met within a cable. 48° 18' N, 4° 44' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.

- 109740 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: La Parquette NW by W, the Cock N by W, St Matthew's light WNW; the lines met within a cable. 48° 19' N, 4° 43' W by the fix, good to a cable; the account kept, within half a cable of it.
+ 109740 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: the Cock N by W, La Parquette NW by W, Point Bertheaume NE by N; the lines met within two cables. 48° 19' N, 4° 43' W by the fix, good to a cable, the fix the poorer figure; the account kept, within half a cable of it.

- 109740 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: La Parquette NW by W, the Cock N, St Matthew's light WNW; the lines met within a cable. 48° 19' N, 4° 43' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.
+ 109740 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: the Cock N by W, La Parquette NW by W, Point Bertheaume NNE; the lines met in a point. The account moved a cable to the S by E: 48° 19' N, 4° 43' W by the fix, good to a cable.

- 109740 · captain's rule 'on passage' · helm.set · Shaped a course for the road of Bertheaume: NE by N by account, 2 miles; the line passes the Buzec within three cables and the Cock within seven cables and the line passes the shore under Point Bertheaume within a cable. Allowing the flood, three quarters of a knot to the NE by N, steer NE by N to make it good; the allowance holds till the tide turns, about a quarter to five in the afternoon. Helm ordered: steer NE by N (35°).
+ 109740 · captain's rule 'on passage' · helm.set · Shaped a course for the road of Bertheaume: NE by N by account, 2 miles; the line passes the Buzec within three cables, the Cock within seven cables and La Parquette within nine cables and the line passes the shore under Point Bertheaume within a cable. Allowing the flood, three quarters of a knot to the NE by N, steer NE by N to make it good; the allowance holds till the tide turns, about a quarter to five in the afternoon. Helm ordered: steer NE by N (32°).

- 109786 · sim · helm.steady · Steady on NE by N (35°).
- 109786 · standing order 'trim to the course' · order.accepted · By standing order 'trim to the course': trimming sails.
- 109786 · standing order 'trim to the course' · sail.trimmed · Two yards to be braced to the wind, 51° on the larboard bow; the braces wait for hands: the watch is trimming the foresail, the mainsail and the fore staysail and at other work; trimming the sheets of the foresail, the mainsail and the jib; the sheet of the fore staysail stands as trimmed.
- 109787 · sim · evolution.waiting · Bracing the yards: not hands enough for all at once; the watch takes them in turn.
- 109787 · sim · evolution.waiting · Not hands enough on deck to brace the fore topgallant yard; the watch is trimming the foresail, the mainsail and the fore staysail and at other work.
- 109787 · sim · evolution.waiting · Bracing the yards: some of it waits its turn, behind the same work, which the hands are still at.
- 109788 · sim · evolution.short_handed · Only four hands to the fore topsail yard; the rest are trimming the foresail, the mainsail and the jib.
+ 109748 · sim · ship.leeway · Leeway 3° to starboard.
+ 109790 · sim · helm.steady · Steady on NE by N (32°).
+ 109790 · standing order 'trim to the course' · order.accepted · By standing order 'trim to the course': trimming sails.
+ 109790 · standing order 'trim to the course' · sail.trimmed · Braced two yards to the wind, 49° on the larboard bow; trimming the sheets of the foresail, the mainsail and the jib; the sheet of the fore staysail stands as trimmed.
+ 109791 · sim · evolution.short_handed · Only four hands to the fore topsail yard; the rest are trimming the foresail, the mainsail and the jib.
+ 109791 · sim · evolution.waiting · Bracing the yards: not hands enough for all at once; the watch takes them in turn.
+ 109791 · sim · evolution.waiting · Bracing the yards: some of it waits its turn, behind the same work, which the hands are still at.

- 109823 · sim · sail.trimmed · Trimmed the sheets of the fore staysail, the jib, the foresail and the mainsail; 22° to 25° off the centreline.
+ 109823 · sim · sail.trimmed · Trimmed the sheets of the fore staysail, the jib, the foresail and the mainsail; 20° to 23° off the centreline.

- 109895 · sim · evolution.started · Man the jib sheet.
- 109920 · sim · port.pilot_warns · The pilot warns: the Buzec seven cables ahead, on the starboard bow; leave it to starboard, the deeper water is to larboard.
- 109938 · sim · sail.trimmed · Trimmed the sheets of the foresail, the mainsail and the jib; 24° to 27° off the centreline.
+ 109897 · sim · evolution.started · Man the jib sheet.
+ 109899 · sim · ship.leeway · Leeway 2° to starboard.
+ 109941 · sim · sail.trimmed · Trimmed the sheets of the foresail, the mainsail and the jib; 22° to 26° off the centreline.

+ 110160 · sim · lookout.land_ahead · Land ahead, fine on the larboard bow, seven cables: she is standing into it.

- 110185 · sim · ship.leeway · Leeway 3° to starboard.
- 110220 · sim · lookout.land_ahead · Land ahead, on the starboard bow, six cables: she is standing into it.
- 110220 · sim · port.pilot_warns · The pilot warns: shoal water, one fathom, four cables ahead; the deeper water is to starboard.
+ 110185 · sim · ship.leeway · Leeway 4° to starboard.
+ 110220 · sim · port.pilot_warns · The pilot warns: the shore four cables ahead; the deeper water is to starboard.

- 110280 · standing order 'pilot water' · bearing.taken · Point Bertheaume bore NNE, a mile by estimation: the account moved a cable to the W by S.
+ 110280 · standing order 'pilot water' · bearing.taken · Point Bertheaume bore NE by N, a mile by estimation: the account moved a cable to the W by S.

- 110305 · sim · evolution.step · Stand clear of the cable; stream the buoy; let go the best bower! Let go in ten fathoms.
- 110305 · sim · ship.anchored · The best bower let go in ten fathoms; veering to fifty-one fathoms, five times the depth.
+ 110304 · sim · evolution.step · Stand clear of the cable; stream the buoy; let go the best bower! Let go in ten fathoms.
+ 110304 · sim · ship.anchored · The best bower let go in ten fathoms; veering to fifty-one fathoms, five times the depth.

- 110353 · sim · evolution.step · Veered to fifty-one fathoms; brail up the spanker.
- 110550 · sim · evolution.step · Brought up. Stations for furling sail; square the yards.
- 110880 · sim · motion.change · Pitching a little.
- 111238 · sim · ship.brought_up · Brought up by the best bower in ten fathoms and a half, fifty-one fathoms of cable; Riding by the best bower to the flood, the wind across the tide.
- 111238 · sim · crew.piped_down · Piped down; the larboard watch has the deck.
+ 110352 · sim · evolution.step · Veered to fifty-one fathoms; brail up the spanker.
+ 110547 · sim · evolution.step · Brought up. Stations for furling sail; square the yards.
+ 110820 · sim · motion.change · Pitching a little.
+ 111235 · sim · ship.brought_up · Brought up by the best bower in ten fathoms and a half, fifty-one fathoms of cable; Riding by the best bower to the flood, the wind across the tide.
+ 111235 · sim · crew.piped_down · Piped down; the larboard watch has the deck.

- 111660 · sim · reckoning.noon · Noon. Latitude by observation 48° 16' N; the reckoning was 48° 20' N: the account kept. Course made good since yesterday S by E, 144 miles. Longitude by account 4° 42' W. The day's work carried the master's tide by the directions and the epitome.
+ 111660 · sim · reckoning.noon · Noon. Latitude by observation 48° 16' N; the reckoning was 48° 20' N: the account kept. Course made good since yesterday S by E, 144 miles. Longitude by account 4° 43' W. The day's work carried the master's tide by the directions and the epitome.

- 115860 · sim · lookout.sail_lost · The sail on the larboard quarter is out of sight.
+ 115800 · sim · lookout.sail_lost · The sail on the larboard quarter is out of sight.

- 120068 · sim · boat.ashore · The long-boat landed at the quay below the castle of Brest.
+ 120089 · sim · boat.ashore · The long-boat landed at the quay below the castle of Brest.

- 120968 · sim · boat.returning · The long-boat shoved off from the quay.
+ 120989 · sim · boat.returning · The long-boat shoved off from the quay.

```

### truth 78, the fake captain's merchant passage: 3,163 lines → 3,164; 36 lines out, 37 in

Each block: the trunk's lines (−), then 2b-i's (+), as `tick` · actor · kind · text.

```diff
- 96840 · sim · lookout.sighting · The castle of Brest bearing NE by E, distant four leagues.

+ 97020 · sim · lookout.sighting · The castle of Brest bearing NE by E, distant four leagues.

- 114300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Penaleuch point S, Petit Minou W by S, the castle of Brest NE; the lines met within five cables. 48° 21' N, 4° 33' W by the fix, good to two cables, the fix the poorer figure; the account kept, within half a cable of it.
+ 114300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Penaleuch point S, Petit Minou W by S, Brest NE; the lines met within five cables. 48° 21' N, 4° 33' W by the fix, good to three cables, the fix the poorer figure; the account kept, within half a cable of it.

- 115500 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.
+ 115500 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N by E, Petit Minou W; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 115800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 115800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N by E, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.

- 116100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W by N; the lines met within seven cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within two cables of it.
+ 116100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within seven cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within two cables of it.

- 116400 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within five cables. 48° 19' N, 4° 29' W by the fix, good to three cables, the fix the poorer figure; the account kept, within five cables of it.
+ 116400 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. The account moved a cable to the ESE: 48° 19' N, 4° 29' W by the fix, good to three cables.

- 116700 · standing order 'pilot water' · bearing.taken · Penaleuch point bore WNW, two miles by estimation: the account kept.
+ 116700 · standing order 'pilot water' · bearing.taken · Penaleuch point bore WNW, two miles by estimation: the account moved a cable to the NNE.

- 116700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.
+ 116700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.

- 117000 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within two cables. The account moved a cable to the SE: 48° 20' N, 4° 30' W by the fix, good to two cables.
+ 117000 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within two cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 117600 · standing order 'pilot water' · bearing.taken · Penaleuch point bore WNW, two miles by estimation: the account kept.
+ 117600 · standing order 'pilot water' · bearing.taken · Penaleuch point bore WNW, two miles by estimation: the account moved a cable to the SSW.

- 117600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.
+ 117600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.

- 117685 · sim · sounding · And a quarter fifteen; mud. Two fathoms of tide allowed by the epitome: thirteen fathoms and a half on the chart. The account kept.
+ 117685 · sim · sounding · And a quarter fifteen; mud. Two fathoms of tide allowed by the epitome: thirteen fathoms and a half on the chart. The account moved a cable to the N by E.

- 118200 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.
+ 118200 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 119700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within two cables of it.
+ 119700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.

- 120300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.
+ 120300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N by E, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.

- 121800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. 48° 19' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.
+ 121800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.

- 122100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.
+ 122100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within half a cable of it.

- 122400 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within four cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 122400 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N by E, Petit Minou W by N; the lines met within four cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 122400 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within two cables. 48° 19' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.
+ 122400 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within three cables. 48° 19' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.

- 123300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 123300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within two cables of it.

- 123600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within two cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 123600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within two cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 123900 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within two cables of it.
+ 123900 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within three cables of it.

- 124800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.
+ 124800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.

- 125700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within half a cable of it.
+ 125700 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 126000 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met in a point. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 126000 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met in a point. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.

- 126000 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W by N; the lines met within eight cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within two cables of it.
+ 126000 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within seven cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within three cables of it.

- 126300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, Brest N by E, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.
+ 126300 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within three cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within a cable of it.

- 126600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.
+ 126600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within two cables. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within two cables of it.

- 126900 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.
+ 126900 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within half a cable of it.

- 127200 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within seven cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within two cables of it.
+ 127200 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within seven cables. 48° 20' N, 4° 30' W by the fix, good to four cables, the fix the poorer figure; the account kept, within three cables of it.

- 127500 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within two cables of it.
+ 127500 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within five cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within two cables of it.

- 127800 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.
+ 127800 · standing order 'bearings' · reckoning.fix · Fixed by cross bearings: Portzic NW by N, the castle of Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.

- 127800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met in a point. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.
+ 127800 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met in a point. 48° 20' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within three cables of it.

- 128100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.
+ 128100 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, the castle of Brest N, Petit Minou W by N; the lines met within a cable. 48° 20' N, 4° 30' W by the fix, good to a cable, the fix the poorer figure; the account kept, within a cable of it.

+ 128487 · standing order 'the mark in the Bay' · order.rejected · Standing order 'the mark in the Bay': order not carried out ('come to an anchor'): she is at anchor already, riding by the best bower

- 129000 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within two cables of it.
+ 129000 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N by E, Petit Minou W by N; the lines met within six cables. 48° 20' N, 4° 30' W by the fix, good to three cables, the fix the poorer figure; the account kept, within a cable of it.

- 129600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within a cable. 48° 19' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure; the account kept, within five cables of it.
+ 129600 · standing order 'pilot water' · reckoning.fix · Fixed by cross bearings: Portzic NW, Brest N, Petit Minou W by N; the lines met within a cable. 48° 19' N, 4° 30' W by the fix, good to two cables, the fix the poorer figure: it stands five cables to the SE by S of the account, and the account, good to a cable, is the better figure; the account moved two cables to the SE.

```

### What the second reading found (the data; the lead's 2026-12-22, 00:03), and where each is cured

The reader worked all 20,621 cells and 75 heights tiles again and found the counts, the checksums, the
build's hash and the four marks right. These are the exceptions. **Each stands in this step as built and
is cured in step 2b-ii's rebuild** (the last section below, "What the second reading found, cured").

- **A quay apron at Brest made land as "the château and its rock"**: 48.3795 to 48.3812 N, 4.4940 to
  4.4895 W, 275 of the entry's 1,674 cells, 4.4 hectares. It was water 1.1 to 8.0 m deep and is held a
  median 3.1 m over the highest tide. It ends in a straight line where the polygon of the commercial
  port's quays begins. `body` in `tools/marks_ground.py` has no test against quays; only `trim` has.
  Bellin 1773 has the castle's bastions standing in the water there, with 1½ and 3¼ brasses at their foot
  and 1 to 4 to the eastward, so the apron goes back to water: the quays' polygon is to be carried west.
- **An islet of nine cells alone in the naval port's water**, 48.3791 to 48.3792 N, 4.5016 to 4.5010 W,
  in `brest-naval-port-trim` (11,869 cells and these 9). It was 6.5 m of water and stands 15.5 to 17.9 m
  above the datum: a building on made ground, which the rule's own words refuse. The rule asks for high
  ground outside the polygon in the model and never that the chart has land there. It is to ask that.
- **Falmouth docks' ground raised from water under Pendennis's entry**: about 50.1510 to 50.1530 N,
  5.0505 to 5.0473 W, 234 cells, 3.6 hectares, water 2.2 to 6.0 m deep before. The eighty-four samples
  left for 2b-ii (above) are heights; that water was made land there was not said, and is said here. It
  is cured with the docks of step 4's known faults.
- **Water shut in by a body.** Hugh Town's new isthmus encloses a pool of 43 cells to 2.6 m deep (49.9152
  to 49.9156 N, 6.3145 to 6.3127 W); there is one cell at 49.9145 N 6.3152 W (2.5 m) and there are three at
  48.3804 N 4.4917 W (5.4 m). Water wholly enclosed by a mark's body becomes its ground.
- **Two castles' marks do not stand on their castles.** The Star Castle's feature is at 49.9125 N 6.3225 W,
  340 m south-west of the castle (49.9153 N 6.3206 W, carried fault 122's own place). Pendennis Castle's
  is at 50.14631 N 5.04966 W, 230 m south-west of the keep (50.1472 N 5.0468 W), where the ground holds
  58.0 m and not 23.8. This step moved the two marks that stood in the water or across it and did not ask
  the same of these two, whose ground was right. That was an oversight. They move in 2b-ii, with every day
  that moves for them.
- **No test catches open channel raised to dry.** One cell, or a block of six by six, made land in the
  middle of Plymouth Sound passed every test of the chart. 2b-ii brings a count of each harbour's land
  cells and a fresh trace of its coast, each of which must fail on the reader's three plants.
- **At level 2 all four marks are still water** (Drake's Island 7.1 m, Pendennis and the Garrison 5.4 and
  6.8 m, Brest 1.0 m). Play reads level 3 first, so play is right. A window of the heights at level 2 over
  the marks has 218 land cells, 209 of them with no height. Nothing calls that window yet; the view's
  builder should know it.
- **A second derivation gives the same cells.** `tools/marks_ground.py` was run again on this step's own
  tree on 22 December: the ground file came out the same byte for byte, in 23 seconds.
- **`height_m`** 20, 40 and 40 for Drake's Island, the Garrison and Brest are the roofs of 7-1000's bands
  and a judgement. The features file is to say so with 2b-ii.

## Step 4: the sheets' soundings to the datum, GEBCO's fill raised, two tracks re-laid (the lead's rulings of 2026-12-18, 23:07 and 23:18, of 2026-12-19, 00:11 and 00:23, and of 2026-12-21, 20:45)

Built on 2b-i's tree. Measured old (2b-i) beside new with the trunk merged at dc820c27; every
figure below is measured on those two trees unless it says otherwise. The trunk at 155cc207
(package 134's in-port mend) is merged since.

### What is built

- **The soundings' sign (fault 130).** `tools/build_charts.py load_overrides`: a `depth` or
  `sea` patch at `above − d` (it was `−(d + above)`, every such patch 2 × `above` too deep);
  `drying` and `land` were right. Ten sheets in five regions: channel-west, channel-mid,
  Biscay north, Portugal, the Strait.
- **How sure each sheet's height is.** A new key, `datum_above_sure`, one of `DATUM_SURE`
  (VERIFIED, AT SECOND HAND, FROM MEMORY, JUDGEMENT), beside `datum_above_chart_datum_m` in
  every override file and in the manifest's record; the build's check refuses a file
  without it, or with other words (`test_chart`). The brasse (1.624 m) is marked UNVERIFIED
  in the tool, the sheets that use it and the port file.
- **GEBCO's fill raised to the datum in channel-west** (fault 149): `fill_to_chart_datum`
  on channel-west's recipe, the last block without it; every recipe now has it
  (`test_chart` 7-1005).
- **Brest's track by a mark east of Bertheaume's fort**, 48 19.8 N 4 41.4 W, in `from_sea`
  and `to_sea`.
- **Morlaix's river track past the Taureau by one mark west of the castle**, 48 40.62 N
  3 53.49 W, in `in` and `to_sea`. The track's own data says it is a tide-port's river and
  holds 2.76 m.
- **A track's own data** (`track_notes` in a port file, `Port.track_notes`;
  `freesail/world/ports.py`): by the track, its least depth at the datum (`least_m`, which
  `test_ports` 7-1006 holds to the chart's) and its tide in words. No planner reads it yet
  (carried fault 149 proper).
- **Falmouth's mooring** on the inner harbour's patch, 50.1560 N 5.0630 W, 1.7 fathoms
  (3.1 m) at the datum, `deep_draught_ft: 11`. It was 50.1545 N 5.0560 W on the docks'
  foreshore patch, 3 fathoms, 15 ft.
- **Roscoff's road says the water it holds, and by what sheet** (the port file's anchorage,
  `depth_fathoms: 2`; the feature `batz-road`, 2 fathoms; the pilot's words): see below.
- **A damaged height tile** (the lead's ruling of 23:07): the chart's load checks each
  listed tile's presence and size, with a stat and no read (`HeightLayer.check_listed`;
  7-1008). The SHA-256 stays checked at a tile's first read (7-965). The audit's new check
  (i) reads every heights tile whole against the manifest's bytes and SHA-256 (7-1009).
- **Rebuilt:** channel-west, channel-mid, Biscay north, Portugal and the Strait from their
  sources, then channel-west's seven heights pieces on the new land.
- **The manifest's `build_hash` is the last build's** (a6e031beefae5a3b). The sheets' notes and the ground
  file's words were set right after it, so the hash worked from the files today differs. No cell, line or
  height depends on those words. 2b-ii's rebuild writes it anew.

### What the rebuild changed

| region | level-2 tiles | level-3 tiles | what moved |
|---|---|---|---|
| channel-west | 36 | 65 | GEBCO's fill raised by the world's mean level, 1.20 to 6.23 m: the land, and the holes in EMODnet's water; 168,382 water cells now dry at the datum. The sheets' sign at Falmouth, Plymouth, Brest, St Mary's and Roscoff |
| channel-mid | 5 | 1 | the road of St Malo's patch 3.0 m and the Dart's 1.6 m shallower; Normandy's land at 49.0 to 49.4 N, 0.8 to 1.0 W by −0.1 to +0.2 m, the world's mean level since channel-mid was last built (package 112, 2026-11-14): land only, no cell crosses the datum |
| Biscay north | 1 | 1 | the road of Aix's patch 2.0 m shallower |
| Portugal | 1 | 2 | Puntales's patch 0.8 m shallower |
| the Strait | 3 | 1 | Algeciras's patch 0.6 m shallower; Morocco's land at 35.44 to 35.53 N by −0.1 to −2.1 m, the world's mean level since the tile was built (2026-10-10): land only |

Another 25 tiles change in their distance field alone. The coast: channel-west's 1,944
lines are 1,388, the islets that stood in the unraised fill joined to the land. Each other
region has two lines moved by a vertex where a shoaled patch meets the shore (channel-mid
twelve), because the datum's line is placed between cells by their values. The heights:
channel-west's level 2 holds 3,392,903 samples (3,374,741) in 4,123,471 bytes
(4,106,676); its 1″ pieces 2,237,599 bytes (2,212,270), each piece more (the table in
7-970); 60 of its 75 tiles move (7-977, the tripwire). One of 7-1002's named heads moves:
St Martin's Head, 46.3 to 47.0 m, within its OS pillar's band, because a cell by the pillar
that the chart held as water is now land above the tide.

### The road of Bas, first

Bellin's sheet of 1764 sounds the road **three brasses at low water**.
- The brasse is the Dépôt's, five pieds de roi: **1.624 m, UNVERIFIED** (`BRASSE_M`).
- Its low water is read as low water of spring tides, the Dépôt's practice, **UNVERIFIED for
  Bellin**.
- That low water stands **1.30 m** over the chart's datum, by SHOM's RAM (BMVE 1.30), **AT
  SECOND HAND** (the tide study read it).
- So the road holds 4.87 − 1.30 = **3.6 m at the datum** (6.2 m before: 4.87 + 1.30, fault
  130's sign). By the game's own low water of springs there, 1.41 m, it would read 3.5 m.
- It holds 5.0 m at the game's low water of mean springs, about sixteen feet, and 4.5 m at
  1805's lowest (0.93 m over the datum).

The owner ruled at 2026-12-19, 00:23: "We may keep Bellin's depth there, and consider that
reasonably only some of the ships currently modelled would be berthing there frequently, or
going in to the road itself." A master lets go with **a fathom under her keel at low
water** by his own tide (`too_little_water`). Measured by the world's tide at each day's low
water, the days of 1805 a ship has her fathom at the road's mark (6.2 m before):

| hull | draught | days of 1805, old → new |
|---|---|---|
| smack, lugger, cutter | 1.9, 2.1, 2.6 m | 365 → 365 |
| topsail schooner | 3.3 m | 365 → 285 |
| merchant brig, brig | 3.5 m | 365 → 256 |
| frigate | 4.6 m | 365 → 92 |
| a ship of the line | 6.46 m and more | 365 → 0 |

The master's own reckoning (his epitome's rise and hour, never the world's tide) is
stricter. On 10 June 1805 the world's tide leaves the schooner 5.6 m at low water and he
reckons 2.7 m.

**The port's data says it** (`data/ports/roscoff.yaml`, the anchorage):
- `depth_fathoms: 2` and the comment above, by sheet;
- the pilot's words: "in three brasses at low water of the springs, some sixteen feet, on
  sand, sheltered from the sea by the island; a ship drawing above ten feet lies here at
  the neaps, not at the springs";
- the feature `batz-road`: 2 fathoms and "three brasses at low water of the springs on
  sand" (3 fathoms and "three or four fathoms" before, the pilots' words).

**The test moved by its mover**
(`test_the_pilot_boards_a_neutral_off_the_isle_of_bas_and_she_anchors_in_the_road`), the
same American schooner (3.3 m), the same pilot, the same words; and beside it
`test_at_the_springs_the_master_will_not_let_go_in_the_road_of_bas_for_the_schooner`, the
same ship at the springs of 28 June, pinning the master's refusal: "Could not come to an
anchor: the lead gives two fathoms and a half; by the master's tide two fathoms and a half
at low water, and she draws 11 feet; too little water to let go in."

The truth where she rounded to, beside the master's words. Each day sails 10:00 from the
same place and lets go or is refused about 11:17 to 11:40. "True" is the world's tide at the
minute and its next low water:

| day | where she rounded to | at the datum there | true tide then | the day's true low water | true water at low water | the master's fall, and the true | the master over-reckons by | the master's words |
|---|---|---|---|---|---|---|---|---|
| 10 June, before step 4 | in the road's patch | 6.20 m | 2.96 m | 2.30 m | 8.50 m | 3.85 m, 0.66 m | 3.19 m | "let go in five fathoms" |
| 10 June, step 4 (the old day) | in the road's patch | 3.60 m | 2.96 m | 2.30 m | 5.90 m | 3.85 m, 0.66 m | 3.19 m | refused: "one fathom and a half at low water" |
| 6 June | in the patch | 3.60 m | 6.60 m | 3.27 m | 6.90 m | 4.12 m, 3.30 m | 0.83 m | "let go in five fathoms and a half" |
| 7 June | 15 m east of the patch, the modern grid's water | 6.42 m | 5.71 m | 3.16 m | 9.58 m | 4.62 m, 2.55 m | 2.08 m | "let go in six fathoms" |
| **21 June (the new day)** | in the patch | 3.60 m | 6.87 m | 3.27 m | 6.89 m | 3.98 m, 3.58 m | 0.41 m | "let go in five fathoms and a half; veering to twenty-nine fathoms" |
| 22 June | in the patch | 3.60 m | 6.38 m | 3.10 m | 6.70 m | 4.66 m, 3.28 m | 1.38 m | "let go in five fathoms and a half" |
| 28 June (the springs case) | at the patch's edge | 3.09 m | 0.99 m | 0.93 m | 4.02 m | 0.29 m, 0.06 m | 0.22 m | refused: "two fathoms and a half at low water" |

**It is the master's tide, not the place.** On the old day she rounds to in the road's own
3.6 m. By the world's tide she would have 5.9 m at low water, 2.6 m under her keel: more
than her fathom. Her master reckons a fall of 3.85 m where the tide will fall 0.66 m, an
over-reckoning of 3.19 m, so he finds "one fathom and a half". On the six days tried he
over-reckons by 0.22 to 3.19 m (the navigation's, carried fault 154). At the springs of the
28th the refusal is true by the world's tide as well (4.0 m at low water against her 5.13).
The test's new day is the **21st**, not the 7th first offered: on the 7th she rounds to
15 m east of the patch, in the modern grid's 6.4 m, which is not the road's water. On the
21st she lies in the road's 3.6 m with the widest margin of the days tried.

**(b) A berth for a deep ship at Roscoff: none in the sources read.** Faden 1793 pp. 45 to
46 anchors "over-against [the great cove] ... in 4 fathoms at low water" and names no other
anchorage. The western passage is a passage ("push it with a long oar"). Imray 1874 pp. 211
to 212 names none: Roscoff "dry at low water", the island "not ... nearer than 1½ miles, nor
into the depth of 25 fathoms". La Barre 1825 has the road, "from three to four fathoms".
Bellin's six brasses west of the road are the channel's sounding, not an anchorage. So a
deep ship lies in the road, as the period's ships did, at the neaps.

**The owner's second clause (a list; nothing built).** Every shipped scenario and world
trader that sends a ship into the road who cannot lie there through a spring low water:

1. FIRST, a player's ship on her scenario's own start day. By the world's tide none is
   refused at the road on her start day: the frigate of merchant-ship has her fathom on 5
   October 1805, though not on the three days after. By the master's own reckoning, a ship
   coming to the road on her start day is let go at some hours and refused at others:

   | ship | scenario, start | hours of the day the master lets go: start day, and the three after |
   |---|---|---|
   | frigate, 4.6 m | merchant-ship, 5 October | 11.0, 10.7, 10.8, 10.7 |
   | merchant brig, 3.5 m | merchant-brig, 12 June | 13.8, 14.0, 14.3, 15.0 |
   | topsail schooner, 3.3 m | merchant-schooner-plymouth, 21 June | 20.7, 16.3, 15.5, 14.5 |
   | topsail schooner, 3.3 m | trial-trade-thick and trial-trade-stranger, 14 June | 14.8, 15.8, 17.8, 22.7 |

2. The player's ships of the scenarios that list Roscoff, by the days of 1805 they have
   their fathom: the frigate (merchant-ship) 92; the merchant brig (merchant-brig) 256;
   the schooner (merchant-schooner-plymouth, trial-trade-thick, trial-trade-stranger) 285.
   The cutter (merchant-cutter), the smack (smack-falmouth) and the lugger (lugger-roscoff)
   have it every day.
3. The world's traders, in every scenario that lists Roscoff and has its business on
   (lugger-roscoff, merchant-brig, merchant-cutter, merchant-schooner-plymouth,
   merchant-ship, smack-falmouth): the merchant brig 256 days and the schooner 285; the
   lugger every day. A trader drawn lying in the road is placed at anchor, never let go, and
   is not refused. A trader bound in at near detail comes to the let-go rule.

### One rule for every sheet

The build uses **the height the file states** for every sheet: the modern tables' low
water of springs over the modern chart datum at the place, with how sure it is. It never
uses the game's own tide's low water there. The tiles stand on the modern surveys' datum,
and the game's tide is a model checked against it. Over the Strait the game's level is Le
Conquet's (the audit's `c-level` finding), and there the other height would put Algeciras's
two brazas above the datum.

The heights each sheet's patches are built by, beside the other:

| sheet | units | the height the build uses (how sure) | the game's low water of springs there (1805's lowest) | patch | the sheet's figure | at the datum, as built | by the game's low water |
|---|---|---|---|---|---|---|---|
| aix-basque-roads | brasses | 1.00 m (VERIFIED) | 1.54 m (1.19) | the road of Aix and the channel toward the Charente, five brasses | 5 (8.12 m) | 7.12 m | 6.58 m |
| aix-basque-roads | brasses | 1.00 m (VERIFIED) | 1.54 m (1.19) | the approach to the Charente, three brasses | 3 (4.87 m) | 3.87 m | 3.34 m |
| dartmouth-torbay | fathoms | 0.80 m (JUDGEMENT) | 1.12 m (0.85) | the Dart within St Petrox castle, eleven fathoms | 11 (20.12 m) | 19.32 m | 18.99 m |
| dartmouth-torbay | fathoms | 0.80 m (JUDGEMENT) | 1.12 m (0.85) | the Dart abreast of Kingswear and the town, five fathoms | 5 (9.14 m) | 8.34 m | 8.03 m |
| st-malo | brasses | 1.50 m (AT SECOND HAND) | 1.72 m (1.06) | the road of St Malo, four brasses and a half | 4.5 (7.31 m) | 5.81 m | 5.59 m |
| st-malo | brasses | 1.50 m (AT SECOND HAND) | 1.72 m (1.06) | the mouth of the Rance off the Pierre de Rance, seven brasses | 7 (11.37 m) | 9.87 m | 9.65 m |
| st-malo | brasses | 1.50 m (AT SECOND HAND) | 1.72 m (1.06) | the reach toward Solidor, six brasses | 6 (9.74 m) | 8.24 m | 8.02 m |
| brest-iroise | fathoms | 1.00 m (FROM MEMORY) | 1.34 m (0.95) | the commercial port's quays, water before the 1860s | 3 (5.49 m) | 4.49 m | 4.15 m |
| brest-iroise | fathoms | 1.00 m (FROM MEMORY) | 1.34 m (0.95) | the naval port's ground west of the Penfeld, water before its works | 3 (5.49 m) | 4.49 m | 4.15 m |
| falmouth-helford | fathoms | 0.60 m (FROM MEMORY) | 0.95 m (0.65) | the docks' ground, a foreshore before 1860 | 1.5 (2.74 m) | 2.14 m | 1.80 m |
| falmouth-helford | fathoms | 0.60 m (FROM MEMORY) | 0.94 m (0.65) | the inner harbour off the town before the dredging | 2 (3.66 m) | 3.06 m | 2.72 m |
| plymouth-cawsand | fathoms | 0.80 m (FROM MEMORY) | 0.91 m (0.62) | the Sound without the breakwater | 6 (10.97 m) | 10.17 m | 10.06 m |
| plymouth-cawsand | fathoms | 0.80 m (FROM MEMORY) | 0.91 m (0.62) | the Sound's eastern arm without the breakwater | 5 (9.14 m) | 8.34 m | 8.23 m |
| roscoff | brasses | 1.30 m (AT SECOND HAND) | 1.41 m (0.93) | the road of the Isle of Bas, three brasses at low water | 3 (4.87 m) | 3.57 m | 3.47 m |
| roscoff | brasses | 1.30 m (AT SECOND HAND) | 1.41 m (0.93) | the channel west of the road, six brasses | 6 (9.74 m) | 8.44 m | 8.34 m |
| scilly | feet | 0.70 m (FROM MEMORY) | 0.84 m (0.52) | Crow Bar, three feet at low water | 3 (0.91 m) | 0.21 m | 0.08 m |
| cadiz-bay | brazas | 0.40 m (JUDGEMENT) | 0.20 m (-0.00) | the channel of Puntales, four brazas and two feet | 4.333 (7.24 m) | 6.84 m | 7.05 m |
| cadiz-bay | brazas | 0.40 m (JUDGEMENT) | 0.20 m (0.00) | the water east of the channel toward the Trocadero, four brazas and a half | 4.5 (7.52 m) | 7.12 m | 7.32 m |
| cadiz-bay | brazas | 0.40 m (JUDGEMENT) | 0.20 m (-0.00) | the Cabezuela de Poniente before the isthmus, a braza and four feet | 1.667 (2.79 m) | 2.39 m | 2.59 m |
| gibraltar-algeciras | brazas | 0.30 m (JUDGEMENT) | 3.54 m (3.48) | the water east of the Green Island | 4 (6.69 m) | 6.39 m | 3.15 m |
| gibraltar-algeciras | brazas | 0.30 m (JUDGEMENT) | 3.54 m (3.48) | the water before the town and inside the Green Island | 2 (3.34 m) | 3.04 m | -0.19 m |

### Ships deeper than their places at 1805's lowest tide, port by port, old beside new

The shipped scenarios' placings: 1,255 in all.
- The scenario's start.
- Its ships at their places.
- The player's ship at each port her scenario lists: at its outer road and anchorage, and at
  its mooring where she draws no more than its `deep_draught_ft`.
- The world's traders at the anchorage of each port, where the business is on.

A row is a ship drawing more than the place holds at the lowest tide there, with the hours
of 1805 she would touch:

| port | place | ship (draught) | scenario | depth at the datum, old → new | 1805's lowest there | short of her draught, old → new | hours of 1805 she would touch, old → new |
|---|---|---|---|---|---|---|---|
| downs | the Small Downs (anchorage) | frigate-36 (4.6 m) | spithead.yaml | 4.08 m → 4.08 m | 0.5 m | 0.02 m → 0.02 m | 2 → 2 |
| la-calle | in the cove, moored four ways to the quays (mooring) | frigate-36 (4.6 m) | bona.yaml | 1.87 m → 1.87 m | 0.09 m | 2.64 m → 2.64 m | 8,760 → 8,760 |
| le-havre | the Little Road of Havre (anchorage) | frigate-36 (4.6 m) | spithead.yaml | 3.55 m → 3.55 m | 1.02 m | 0.04 m → 0.04 m | 4 → 4 |
| morlaix | the quays of Morlaix (mooring) | lugger (2.1 m) | lugger-roscoff.yaml | -37.13 m → -42.03 m | 1.04 m | 38.19 m → 43.09 m | 8,760 → 8,760 |
| oporto | within the bar of Oporto (anchorage) | topsail-schooner (3.3 m) | portugal.yaml | 2.15 m → 2.15 m | 0.38 m | 0.77 m → 0.77 m | 1,653 → 1,653 |
| oporto | within the bar of Oporto (mooring) | topsail-schooner (3.3 m) | portugal.yaml | 2.15 m → 2.15 m | 0.38 m | 0.77 m → 0.77 m | 1,653 → 1,653 |
| poole | Brownsea road (anchorage) | frigate-36 (4.6 m) | spithead.yaml | 2.85 m → 2.85 m | 0.84 m | 0.9 m → 0.9 m | 3,642 → 3,642 |
| roscoff | the harbour of Roscoff (mooring) | smack (1.9 m) | smack-falmouth.yaml | -2.9 m → -2.9 m | 0.92 m | 3.88 m → 3.88 m | 4,050 → 4,050 |
| roscoff | the harbour of Roscoff (mooring) | lugger (2.1 m) | lugger-roscoff.yaml | -2.9 m → -2.9 m | 0.92 m | 4.08 m → 4.08 m | 4,270 → 4,270 |
| roscoff | the harbour of Roscoff (mooring) | cutter (2.6 m) | merchant-cutter.yaml | -2.9 m → -2.9 m | 0.92 m | 4.58 m → 4.58 m | 4,826 → 4,826 |
| roscoff | the road of the Isle of Bas (anchorage) | frigate-36 (4.6 m) | merchant-ship.yaml | floats → 3.6 m | 0.93 m | — → 0.07 m | 0 → 7 |
| st-malo | the strand under the town (mooring) | lugger (2.1 m) | lugger-roscoff.yaml | -2.5 m → -2.5 m | 1.06 m | 3.54 m → 3.54 m | 2,318 → 2,318 |
| (a scenario ship) | Hirondelle's place (the Isle of Saints) | topsail-schooner (3.3 m) | directed-passage.yaml | -0.03 m → -0.62 m | 1.07 m | 2.26 m → 2.84 m | 3,118 → 4,064 |
| (a scenario ship) | Palinure's place (the Raz) | brig (3.5 m) | directed-passage.yaml | -0.1 m → -4.22 m | 1.08 m | 2.52 m → 6.64 m | 3,558 → 8,760 |

Step 4 adds one row, the frigate in the road of Bas (ruled above). The rest stand as they
stood:
- Roscoff's and St Malo's harbours dry by design, for vessels that take the ground.
- Morlaix's quays are the chart's land, the port having no patch.
- The two scenario ships at the Raz and the Isle of Saints are carried fault 152.
- La Calle, Oporto, Poole, the Downs and Havre are other regions' and untouched.

**By the let-go rule** (a fathom under her keel at each day's low water), the moves in
channel-west's ports, in days of 1805 she has her fathom, old → new:
- **the road of Bas** (above): the frigate 365 → 92, the merchant brig 365 → 256, the
  schooner 365 → 285;
- **Falmouth's mooring**, the berth moved and its limit 11 ft:
  - the brig and the merchant brig, sent there before at 15 ft: 42 → every day, now sent to
    Carrick Road;
  - the cutter: 258 → 186;
  - the lugger: every day → 322;
  - the schooner: 71 → 41.

**Falmouth's limit of 11 ft stands** (the lead, 2026-12-21, 20:45): a mooring is not an anchor
let go. The let-go rule there (3.1 m at the datum and 0.95 m over it, less a fathom) would give
7 ft; the half-metre rule that gives 11 is the mooring's. No code sends a ship to a mooring by
her draught today (`Port.mooring_for` has no caller outside the tests), so the limit is the
harbour's words and the player's guide.

### Every road, berth, anchorage mark and track that moves (the whole chart, old beside new)

127 ports' outer roads, anchorages and moorings and every track leg, both common tracks,
336 anchorage and road features, and 37 scenario starts were read. These move:

| place | old → new (m at the datum) |
|---|---|
| algeciras mooring (off the mole of Algeciras) | 3.6 → 3.0 |
| brest road_to_anchorage | -37.36 → -41.46 |
| brest from_sea RE-LAID | least of its legs 4.21 → 9.15 |
| brest to_sea RE-LAID | least of its legs 4.21 → 9.15 |
| cadiz mooring (the channel of Puntales) | 7.6 → 6.8 |
| dartmouth anchorage (Dartmouth harbour, abreast of Kingswear) | 9.9 → 8.3 |
| dartmouth mooring (the pool off Dartmouth town) | 9.9 → 8.3 |
| dartmouth anchorage_to_mooring | 9.9 → 8.3 |
| dartmouth in[3] 50 20.90 N 3 34.19 W mark | 9.9 → 8.3 |
| dartmouth in leg to 50 20.90 N 3 34.19 W | 6.73 → 6.11 |
| dartmouth in[4] Dartmouth harbour mark | 9.9 → 8.3 |
| dartmouth in leg to Dartmouth harbour | 9.9 → 8.3 |
| dartmouth to_sea[0] 50 20.80 N 3 34.08 W mark | 20.9 → 19.3 |
| dartmouth to_sea leg to 50 20.80 N 3 34.08 W | 9.9 → 8.3 |
| falmouth mooring (the harbour off the town) | 3.3 → 3.1 |
| falmouth anchorage_to_mooring | 3.3 → 3.1 |
| morlaix mooring (the quays of Morlaix) | -37.13 → -42.03 |
| morlaix road_to_anchorage | -2.1 → -2.2 |
| morlaix anchorage_to_mooring | -63.13 → -68.13 |
| morlaix in RE-LAID | least of its legs 3.31 → 2.76 |
| morlaix to_sea RE-LAID | least of its legs 3.01 → 2.76 |
| plymouth mooring (the Hamoaze) | 8.81 → 8.52 |
| plymouth anchorage_to_mooring | -0.97 → -3.52 |
| roscoff anchorage (the road of the Isle of Bas) | 6.2 → 3.6 |
| roscoff road_to_anchorage | 6.2 → 3.6 |
| scenario data/scenarios/lugger-roscoff.yaml | 6.2 → 3.6 |
| feature batz-road | 6.2 → 3.6 |
| feature dartmouth-harbour | 9.9 → 8.3 |
| feature the-hamoaze | 8.81 → 8.52 |

Falmouth's mooring moved from 50.1545 N 5.0560 W to 50.1560 N 5.0630 W. Brest's and
Morlaix's lines between the road and the anchorage crossed the land before and do still;
ships sail the ports' tracks.

### The pinned days and scenarios that move, with what moved each

| day | lines, old → new | out, in | what moved it |
|---|---|---|---|
| gate 5b's passage | 753 → 753 | 1, 1 | the lookout's sighting of Manacle Point a minute sooner and a mile nearer, the land there as raised |
| the passage in thick weather | 474 → 474 | 1, 1 | the land lost to sight a minute later, 53460 for 53400; her end the same to the bit |
| the gale off a lee shore (`trial-station-gale`) | 1,749 → 1,749 | 3, 3 | the land ahead a minute sooner, 7260 for 7320, "right ahead" for "fine on the larboard bow", and with it the book's order and the putting about (7261 for 7321); her end the same to the bit |
| gate 5c's merchant passage | 3,152 → 3,152 | 13, 13 | the pilot of Brest, on the ground as raised, warns five minutes sooner of shoal water nine cables ahead, 100260 for 100560, and she lets go by the order that waits on his warning: the hands called at 100311 for 100312, a cast of the lead at 104199 for 104198, the anchor at 100616 as before. Three of the 13 out and two of the 13 in are the lookout's (94800, 100260, 112380). Her end 3 cm on, her heading 3e-6 of a radian (truth 77's end) |
| gate 5c's cruise | 2,274 → 2,274 | 1, 1 | the world order's Palinure "bound for the Start" adds "(her plan crosses the land on the leg to the Start)": the Start's foreshore now dries beyond the guard's last cable; she sails exactly as before for six hours sampled |
| gate 6a, the schooner on an intent | 2,111 → 2,102 | 104, 95 | her plan from the Iroise by the mark east of Bertheaume's fort; in the road two minutes later (110430 for 110304) and in ten fathoms and a half (ten) |
| truth 78, the fake captain | 3,164 → 3,164 | 13, 13 | as gate 5c's merchant passage |

The digests and ticks re-recorded in `tests/test_known_truths.py`, each with its old figure
and its mover. Merging the trunk at dc820c27 moved none of them. Nor did the trunk at
155cc207, with package 134's in-port mend: every day was sailed again on it on 21 December, the first
three on both trees, and gate 5c's two, 6a and truth 78 give the same lines as on the 18th.

| day | digest, old → new |
|---|---|
| gate 5b's passage | 6a9b0a33e23385b7 → 42f28f02a2b3205e |
| the thick weather | 631bf1138e0f502e → a0492d07fbf05ac7 |
| the gale | ae39c66eeca93425 → 8083965e04057929 |
| gate 5c's merchant passage | 736dbf45778377b4 → eb835123abc310cb |
| gate 5c's cruise | 1ef1a38673a90095 → ad0a9f1d1f2038da |
| gate 6a | 3e72dacc25572720 → 094193e883b0482b |
| truth 78 | e08023b637e9a610 → 980527cb4bac10ae |

**The shipped days with the world's business in them**, sailed as 2b-i's section has them (twelve hours at
seed 7), on 2b-i's tree and on this step's. No pin holds them. Seven part, and in one of the seven the
player's own ship moves:

| scenario | lines, 2b-i → step 4 | digest, 2b-i → step 4 | what moves |
|---|---|---|---|
| lugger-roscoff | 115 → 116 | f67bce577b83e8b3 → f5b09ffd3df4852d | tick 0, the lookout's bearing of the Isle of Bas. The player's ship up to 101 m off her old track read every ten minutes (115 m every five, at 30300), 13 m at the end; `business-1` 10 km at the end of the day |
| merchant-schooner-plymouth | 140 → 138 | 6ea56010b0079c04 → 1ac1722bb96140c9 | tick 10080, a stranger's tack. `business-15` up to 5.8 km, `business-3` 3.7 km; the player's ship under a metre |
| prize-home | 862 → 862 | 18203042a81b7d8b → 05a31cbbf83a0bed | tick 27660, the pilot warns of one fathom where he said two. `business-1` up to 2.6 km, `business-24` 2.3 km |
| merchant-cutter | 117 → 117 | bc1319d76f7b27d1 → d27b355030f0efb5 | no word of the log. The Hirondelle 11 km off by the end; `business-14`, gone by 39000 before, still at sea |
| merchant-ship | 164 → 164 | 74ea8f47faf544d9 → 2e2be1761eebdb28 | no word. `business-20` up to 5.0 km, `business-22` 2.2 km |
| merchant-brig | 120 → 120 | e99ac8e076dae11b → be0aa0571a55ac0f | no word. `business-15` up to 322 m, the Hirondelle 281 m |
| dispatches-falmouth | 910 → 910 | a4e48420c9943229 → a153519fedeac912 | no word and no vessel; the figures of a sighting, of a shaped course's distance off the shore and of a sounding |
| smack-falmouth, the-channel-observed | 132, 41 | the same | nothing |

### Windows: what is expected red there alone, and why (the lead's question of 2026-12-21, 22:10)

**Expected red, one test:**
`tests/test_known_truths.py::test_the_schooner_on_an_intent_alone_at_seed_7_has_its_own_constants`
(gate 6a). Her passage really changes, and its Windows figures are the trunk's from before step 4.
All six of the figures that are each system's own are expected to part, by about the two minutes
they move on Linux:

| figure | Linux, 2b-i → step 4 | Windows, as pinned (not measured on this chart) |
|---|---|---|
| in port | 110340 → 110460 | 110400 |
| anchored | 110304 → 110430 | 110371 |
| the pilot waits | 109980 → 110100 | 110040 |
| brought up | 111235 → 111355 | 111302 |
| the boat for the prices | 111300 → 111420 | 111420 |
| lines | 2,111 → 2,102 | 2,130 |

They are tried together, so one Windows run gives them all (2b-i).

**Possible, and not expected.** Red here would want reading, not a pin at once:
- `test_the_passage_for_gate_5b_at_seed_7_has_its_own_constants`,
  `test_the_passage_in_thick_weather_makes_its_landfall_wrong_on_the_reckoning`,
  `test_the_naval_cruise_at_seed_7_has_its_own_constants` and
  `test_truth_77_the_naval_cruise_sails_under_her_book_with_the_captain_named_and_aside`, all in
  `tests/test_known_truths.py`. Each holds one digest for every system, and Windows gave Linux's until now. Each moves by one line on Linux,
  and a sighting that falls on another minute on Windows would part them.
- The four tests under `ON_WINDOWS_THE_BRIG_TAKES_THE_GROUND`, strict expected failures (carried
  fault 88), red only if the brig now comes in:
  `test_the_merchant_passage_at_seed_7_has_its_own_constants`,
  `test_truth_77_the_two_scenarios_sail_under_their_books_with_the_captain_named_and_aside`,
  `test_truth_78_the_fake_captain_commands_the_merchant_passage_by_its_book_and_six_orders` and
  `test_truth_79_a_silent_captains_door_passes_the_deck_to_the_book_and_the_book_brings_her_in`.
- `tests/test_ports.py::test_the_pilot_boards_a_neutral_off_the_isle_of_bas_and_she_anchors_in_the_road`
  and `test_at_the_springs_the_master_will_not_let_go_in_the_road_of_bas_for_the_schooner`, whose
  words of fathoms are measured on Linux alone.
- `tests/test_trials_144.py::test_truth_7_923_every_situation_runs_to_its_end_twice_the_same[lee-shore-fake]`
  and `[landfall-haze-fake]`, whose new counts of groundings are measured on Linux alone (the old ones
  held on both systems). The same test's `[long-passage-rules]`, whose count is each system's own, is
  not among them: her week is the same on both charts, line for line.

The gale's digest is asserted on Linux alone; its states and its 1,749 lines, held on both systems, do
not move.

### The road of Aix cut between its soundings (the lead's ruling of 2026-12-21, 21:29)

**What the build showed.** Package 39b gave the whole of Bellin's corridor below the road of Aix
the least of its soundings, five brasses. Taken to the datum that is 7.1 m (9.1 m before, fault
130's sign), and the 74 and the three-decker had no berth left at Rochefort. A hull laid up wants a
fathom under her keel over her whole swing at the lowest tide, within a mile of the port's mark.

**What the sheet gives** (Bellin 1764, Rumsey 6903.572, read again on 21 December at full size from
the Internet Archive's image server; the five control points refitted give 39b's 4.69 m a pixel,
0.6 degrees and the same residuals):

| sounding | where it stands | along the corridor (2,024 m) |
|---|---|---|
| 6 brasses, beside a drawn anchor | 45.9964 N 1.1408 W | 22 m |
| 5 | 45.9896 N 1.1357 W | 874 m |
| 10 | 45.9848 N 1.1328 W | 1,446 m |
| 9 | 45.9801 N 1.1296 W | 2,030 m |

An 8 (45.9892 N 1.1454 W) lies 632 m off the line and stays out. Faden (p. 82) anchors near the
isle in 7 or 8 fathoms.

**What is built.** The corridor's outline is unchanged, cut at the midpoints between the soundings,
each piece at its own: 6 brasses (8.7 m at the datum) for the first 450 m, 5 (7.1 m) for the next
710 m, and the lesser of 10 and 9 (13.6 m) for the last 860 m. Two tiles change. **Its doubt:** the
sheet's points fit the modern shore to 230 to 600 m, so the cuts are no surer than that. It is a
commit of its own, so that it comes out cleanly.

| hull (draught) | berth before step 4 | step 4 uncut | with the cut | least under her keel, with the cut |
|---|---|---|---|---|
| razee 44 (5.88 m) | 9.1 m | 7.1 m | 8.7 m | 2.41 m |
| 64 (6.33 m) | 9.1 m | 7.1 m | 8.7 m | 1.96 m |
| 74 (6.46 m) | 9.1 m | none | 8.7 m | 2.01 m |
| three-decker (7.94 m) | 9.1 m | none | 8.7 m | 1.92 m |

`tests/test_laid_afloat.py` passes whole on the built chart, 86 tests with `--slow`. The three cases
that failed uncut are among them and are not changed: the 74 in ordinary, and the three-decker in
ordinary and at an anchorage. Taken out again in a scratch tree, the cut reverts without a conflict
and leaves the uncut chart, 7.1 m throughout.

**The laying-up rule for every ship file, old beside new**, at 110 ports, which are all the ports of
the five rebuilt regions and those of the others first by name:
- **Rochefort**: the 74 and the three-decker lost their berths uncut, and have them with the cut.
- **St Malo**: the three-decker loses hers (8.8 m before, none within a mile now). The road's patch
  stands on one sounding, 4 1/2 brasses by the sheet's anchor, 5.8 m; the 5 to the north lies outside
  it. Left as the sheet has it.
- **Roscoff**: the frigate, the razee, the 64 and the 74 no longer lie at the mark. They have a berth
  in 8.4 m in the channel west of the road (the berth table's row is re-recorded). The laying-up
  rule finds it by its own search; the port's file names no deep berth. The water is package 35b's
  patch of Bellin's six brasses, 11.0 m before step 4.
- **St Malo**, besides: the razee, the 64 and the 74 lie farther off the mark, 198, 220 and 234 m before and 457,
  467 and 484 m now, in 9.9 m for 8.8.
- **Roscoff**, besides: the three-decker, never at the mark, 701 m before in 11.0 m and 1,239 m now in 12.7.
- **Dartmouth**: the corvette lies 671 m from the mark for 850, in 19.3 m for 8.5; the schooners, the brigs, the
  polacres and the bilander 11 to 21 m from where they lay. The frigate where she lay.
- **Rochefort**, besides, uncut: the razee, the 74 and the 64 lie 11, 7 and 5 m from where they lay (the 74 was left
  out here, and the razee given as 10, till the reader of step 2b-ii found it).
- No other berth moves: 2,640 cases, by the place itself.

*A correction:* this list ended "No other port and hull". I had compared only whether a ship lay at the mark, was
moved or was refused, and not where. The gate's reader found it. Every ship above floats with her fathom at the
lowest tide.

**The class: patches that took the least of several soundings.** Five more did. No hull loses a berth
by them, and they are left:

| patch | built at | the sheet's soundings there |
|---|---|---|
| Cádiz, the channel of Puntales | 4 2/6 brazas, 6.8 m | nine, 4 2/6 to 6 3/6 |
| Cádiz, toward the Trocadero | 4 3/6, 7.1 m | 4 (ooze), and 4 3/6 to 7 2/6 |
| Cádiz, the Cabezuela shoal | 1 4/6, 2.4 m | 1 4/6 to 3 3/6 |
| Algeciras, east of the Green Island | 4, 6.4 m | 3 on a rock, and 4 to 9 |
| Algeciras, before the town | 2, 3.0 m | 2 to 4 |

**The sheets' notes** stated the depths of the wrong sign (Aix, the Dart, St Malo, Roscoff, Cádiz).
They state the built ones now, old beside new. At St Malo this undoes the reason given for the patch:
the period road is two metres shoaler than the modern survey (5.8 m for 7.8), not deeper.

### Plans over the new ground, old beside new

**The ports: none better, none worse.** The game's own plan (`Planner.legs_for`, each port's track
and all) from 12 starts at sea to seven ports of channel-west (Falmouth, Plymouth, Brest,
Roscoff, Morlaix, Dartmouth, St Mary's), read by the far guard (`ships.land_crossing`): 17 of 84
are refused old, and the same 17 new; the same 17 on the trunk's chart at 155cc207 too. Brest's plans have one leg more and Morlaix's one fewer,
the tracks re-laid.

The 17, by the start and the leg that crosses, on step 4's chart:

| port | starts (N, W) and the leg |
|---|---|
| Falmouth | 50.4, 5.6 (49 52 N 5 06 W) |
| Plymouth | 50.4, 5.6 (50 11 N 4 18 W) |
| Brest | 50.4, 5.6 (the Passage de l'Iroise) |
| Roscoff | 48.0, 5.6 (the western entrance of the channel of Bas); 48.15, 4.9 (48 17.2 N 4 36.7 W); 49.6, 3.6 (the western entrance of the channel of Bas); 50.4, 5.6 (the western entrance of the channel of Bas) |
| Morlaix | 48.0, 5.6 (48 22.3 N 4 51.6 W); 48.15, 4.9 (48 21.4 N 4 27.6 W); 48.6, 6.0 (48 45.00 N 3 52.80 W); 50.4, 5.6 (48 45.00 N 3 52.80 W) |
| Dartmouth | 48.15, 4.9 (48 22.3 N 4 51.6 W); 49.8, 5.3 (50 19.48 N 3 28.33 W); 49.9, 6.0 (50 19.48 N 3 28.33 W); 50.0, 4.6 (50 19.48 N 3 28.33 W); 50.4, 5.6 (50 19.48 N 3 28.33 W) |
| St Mary's | 48.15, 4.9 (48 29.7 N 5 08.9 W) |

**One goal that is worse: the bare point 48 20 N 4 50 W**, among the rocks south of Béniguet, in
4.9 m. From the same 12 starts, 6 of its plans cross the land old and 9 new. Three truths
(7-355, 7-356, 7-366) make their French frigate off the Lizard bound for it, from one of the
three starts that change, and she is refused at her making.
- The water has not closed: from her first mark, off Le Conquet, the straight line to the goal is
  clear of the land on both charts.
- The search is the planner's (`_round_headland`). It stops when a mark repeats at once, not when
  two marks alternate. On the new chart its first mark falls 240 m from the old, and it goes to
  and fro between that and a mark west of Béniguet until its rounds are spent. Package 134's mend
  (af57885a) does not touch this. It is carried fault 168.

**The tests' goal is moved** (the lead's ruling of 2026-12-21, 21:45), one line, the default goal of
`_struck_to_a_crewed_frigate` in `tests/test_captive.py`:

| | the goal | the water there |
|---|---|---|
| old | "bound for 48 20 N 4 50 W" | 4.9 m, among the rocks south of Béniguet |
| new | "bound for 48 15 N 4 50 W" | 48 m, open water five miles south; the plan is clear on both charts |

These truths are of the capture and not of the pilotage. No assertion, band or figure of theirs
changes.

### The anchorages' own marks by the planner's rule, old beside new (the lead's 2026-12-21, 21:26)

The rule is `Planner.arrived`'s (fault 135): a fathom under her keel over her whole swinging
circle at the lowest of the tide (`regimes.on_her_circle`, `BERTH_UNDER_KEEL_M`), read at each
port's anchorage mark, 127 ports.

| hull (draught) | under a fathom somewhere on her circle, old → new | she takes the ground on it, old → new | no water fit for her within half a mile |
|---|---|---|---|
| merchant brig (3.5 m) | 39 → 40 | 27 → 27 | none |
| topsail schooner (3.3 m) | 39 → 40 | 26 → 26 | none |
| frigate (4.6 m) | 51 → 52 | 38 → 39 | 2 (Genoa, Paimboeuf), old and new |

**The one port that joins is Roscoff**, for all three, as the owner ruled the road: least under
the brig 3.58 → 0.98 m, the schooner 3.78 → 1.18 m, the frigate 2.48 → −0.12 m. Fit water lies
430 to 465 m from its mark, in the channel west of the road. No port leaves the list. Dartmouth
stays on it and reads better, the brig −3.11 → −0.87 m: the mark is shoaler (9.9 → 8.3 m), so
her cable is shorter and her circle smaller (103 → 96 m), and it no longer reaches the shore 103 m
off. Every other port reads the same old and new.

### Known faults of this step: waters cut from the sea, and later ground come up

Found on 21 December, after the slow tests, and sent to the lead at 23:51. The lead's ruling of 22 December,
00:00: the step goes in as it stands with these written, step 2b-ii opens the waters and takes the
ground back to water before anything else, and **no build goes to the owner with this step and without
those two works**. Both are done in step 2b-ii, the last section below. No port's track, trader, test or pinned day goes into any of the waters below.

**Waters shut off, or nearly, by the raise.** GEBCO's fill is the bed wherever EMODnet is silent, and a
river's narrows are where it is silent. The sill is the least water on the best way in from the open sea,
at the datum; "dries" is above it.

| water | the sill before | the sill after | where, after | the tide there, lowest to highest |
|---|---|---|---|---|
| the Penfeld, to Brest's mooring | 1.0 m | **dries 3.1 m** | 48.3815 N 4.4959 W | 0.9 to 7.4 m |
| the Truro river, to King Harry reach (note) | 0.3 m | **dries 1.6 m** | 50.2115 N 5.0270 W | 0.7 to 5.8 m |
| the Percuil, above St Mawes | 1.7 m | **dries 0.9 m** | 50.1563 N 5.0041 W | 0.7 to 5.8 m |
| the Aulne, above Landévennec | 0.7 m | **dries 0.9 m** | 48.2587 N 4.2213 W | 1.1 to 7.4 m |
| the Dart, above Dartmouth, on the western Channel's chart alone | 1.2 m | **dries 2.0 m** | 50.3513 N 3.5737 W | 0.8 to 5.6 m |
| the Penryn river | 3.8 m | 0.6 m | 50.1633 N 5.0770 W | 0.7 to 5.8 m |
| Old Grimsby, Scilly | 2.2 m | 0.2 m | 49.9613 N 6.3191 W | |

*Note.* These sills join cell to cell by their edges, not their corners. The game's own water is drawn smooth between
the cells' middles. So by `depth_at` the Truro river keeps a throat a few metres wide, 2 to 3 m deep at the datum,
at 50.2094 N 5.0260 W, where two deep blocks meet at a corner. No ship passes it.

On the whole chart (`atlantic-east`) the Dart is joined, at 1.1 m before and after: there
channel-mid's own Dart stands, whose fill was raised long since. The scenarios of this region load
channel-west alone.

Two small pieces besides are cut on the chart's coarser level, of 26 cells at 48.3413 N 4.2979 W and 23
cells at 48.8188 N 3.4312 W, each by 0.1 to 0.2 m. The naval port of Brest behind its modern moles is
cut too, and is a later work. Three waters of the lead's list of 17 December were shut at the datum
**before** this step, and are shut now: the Lynher (dries 5.7 m, unmoved), the Laira (6.8 m) and Sutton
Pool (4.8 m), the last two by more than 8 m now. They are 2b-ii's as well.

**Ground made after 1805 that came up with the land**, in cells of 15 m by 10 now above the datum:

| place | cells |
|---|---|
| Falmouth docks | 692 |
| the Royal William Yard, Stonehouse | 732 |
| the Cattewater's east side | 997 |
| the Bloscon terminal, Roscoff | 722 |
| round Île Longue, outside Bellin's outline | 3,870; at 2,082 of them today's land model stands over the highest tide, the chart's own ground nowhere above 4.1 m |
| Laninon and the naval port, a box | 1,996 |
| the commercial port of Brest to the Moulin Blanc, a box | 6,116, part of it old shore, not yet sorted |

**Why it was missed.** I read the depth of every road, berth, mark and track, old beside new, and each
was sound. I never asked whether a water still joined the sea, because no point the game uses lies up
these rivers. The slow tests could not say it either, since no ship sails there. The measure that finds it
is a different one: from each named water, the least depth on the best way to the sea, before and after.
It takes a quarter of a minute a harbour, and 2b-ii holds it as a truth.

### Carried, not mended here

- **Fault 152** (the lead's 23:55 and 00:11): a ship placed, or bound, by a name that is
  land is put on the land's own point.
  - "At the Raz" is the Pointe du Raz's tip, +0.1 → +4.2 m; "at the Isle of Saints" is the
    island, +0.03 → +0.6 m. Eight scenarios use them: directed-passage, merchant-brig,
    merchant-cutter, merchant-intent, merchant-passage, merchant-schooner-plymouth,
    merchant-ship (both), naval-cruise (Saints).
  - Each ship is made far, on passage, under plain sail, the same plan old and new. After
    the first hour she is in 24 to 53 m, identical to five decimals.
  - The cruise's Palinure is bound for the Start's point: the same six hours old and new,
    the new words only.
  - `_off_the_land` lays only a patrol square's marks (rings a quarter mile apart to twice
    the radius, 10 m under her), never a "bound for" goal's.
- **The refused let-go leaves her without way** (the trunk's carried fault 153): in the
  test it is the player's ship and the test's own script. The come-to-anchor evolution had
  clewed up her topsails and hauled down her jib to round to; it fails, and nobody orders
  sail or helm after.
- **Fault 154**, the master's tide over-reckons the fall (the table above).
- **Carried fault 149 proper**, the planner's: `line_shore` skips a line's first cable and
  reads land at the datum, never her draught. `first_under` per leg and the tide's
  `height_at` are what it will ask of the chart.

### The tests

**Added:**
- 7-1005, every block raises GEBCO's fill and fault 149's start dries (`test_chart`);
- 7-1006, a track's own data says its least depth and its tide as the chart gives
  (`test_ports`);
- 7-1008, a listed heights tile checked at load for presence and size, 8 cases
  (`test_heights`);
- 7-1009, the audit reads every heights tile whole (`test_chart_audit`);
- 7-1010, Roscoff's road and Falmouth's mooring say the water they hold (`test_ports`);
- the springs case at the road of Bas (`test_ports`);
- the refusal of a sheet without how sure its height is (`test_chart`).

**Changed, each with old beside new in its comment:**
- the five sheets' depth pins (`test_chart`: St Malo, the Dart, Aix, Puntales and the
  Cabezuela, Algeciras), the Roscoff patch test (`test_ports`), and the seam test's
  channel-west fill;
- the Bas test's day; Falmouth's `deep_draught_ft`;
- the coast-trend witness across the road of Bas (`test_chart`: 9 turns of the old field,
  32 before, the track's samples on the ground 212 for 181; the new reader's measure
  unchanged);
- 7-965 (the load finds what it can);
- the recipe-form test's fixture (it lays the heights tiles the load now checks);
- 7-969, 7-970, 7-975, 7-976, 7-977, 7-1002's St Martin's Head; 7-991 and 7-1003 for
  channel-west;
- the seven days' pins (above);
- Roscoff's row of the berth table and its counts (`test_laid_afloat`: at the mark 247 → 243, moved
  69 → 73);
- the default goal of the captive tests' helper (`test_captive`, above);
- 7-308's clause that channel-west has no raise, turned about.

**The audit's known list:** `f-shallow:morlaix` (the tide-port's track, 2.8 m; most 4) is
added. Three findings that the full sweep no longer makes are taken out:
- `a-unowned:channel-west:north-east`, 85 cells of water beyond the region's bounds;
- `b-coast:channel-west@180064_-19008`, the coast's gap at the west edge of Falmouth's patch;
- `g-afloat:peninnis-head`, a mark off the grid's shore.

### The slow tests: the rule they are chosen by, and what was run

**The rule** (remade on 21 December, for the gate's guide):
1. A slow test is a chart hash's own when anything it reaches names a region whose tiles changed, or
   a scenario, situation or port in one. Its fixtures, constants and helpers are followed, into other
   test files too.
2. A test that lists a folder of scenarios or situations is taken whole, for it names none of them.
3. What is chosen is run in the files' own order. In another order, a test that changes a shared world
   can fail its neighbour.

The first choice, of 18 December, read the names in each test's own file alone. It passed over truth
7-923 (all 14 trial situations lie in channel-west) and 83 tests more.

**What was run**, each on step 4's tree, on Linux:
- the slow tests of `test_captive`, `test_chart_audit`, `test_court`, `test_laid_afloat` and
  `test_ship_changed`, and truths 7-308, 7-355, 7-356, 7-366 and 7-565, whole files with their fast
  tests: 160 passed;
- the 83 that the first choice passed over, 140 cases: all passed;
- the seven pinned days, sailed (above);
- the first choice, on 18 to 21 December before the cut at Aix, 1,468 tests: 16 failed. Two fail
  without step 4 too (the Carrick Road, fault 135, mended since; 7-284, fault 146), one was the order
  they were run in (the rule's third line), and the 13 of step 4's are answered above: three at Aix,
  three the Medusa's, two the audit's list, 7-308, and four pinned days;
- the fast tests of the files it touches: one failed of 275, the count of the Aix sheet's patches (two
  for four), and was mended with the cut;
- truth 7-923, 28 cases, below.

### The trial situations (truth 7-923), sailed on both charts

All 14 situations lie in channel-west. Each is sailed under the rules-based captain and the scripted
one ("fake"), twice: 28 cases. 2b-i passed all 28. On step 4, 26
passed as they were pinned and two did not. The logs of 15 are the same on both charts to the digest,
the rules captain's long passage for Corunna and his lee shore among them.

**The two pins that move**, both under the scripted captain, both by GEBCO's fill as raised (fault 149):

| case | the pin, old → new | what moved it |
|---|---|---|
| `lee-shore-fake` | aground 2, ran to her limit → aground 1, ended by `ship.foundered` at 66202 (18 h 23 m) | she strikes at the same tick (42013) at the foot of Plymouth Hoe, 50.3624 N 4.1379 W, at ten knots and a half. The water off it is 6.0 m, old and new, and in no patch; the land ahead is 3.2 m higher. Half a fathom under her bow for two, so she stays, bilges and is lost; before, she came off at 48420 and touched again |
| `landfall-haze-fake` | aground 10 → 9 | by Porthleven on the land as raised: the first three ticks sooner, the least water 2.7 m for 2.5 |

**Is the lee shore still a fair trial for a seat that commands alone** (the lead's question of
2026-12-21, 23:18)? Yes.
1. The rules-based captain, from the same start, keeps the sea the whole day on step 4's ground: never
   aground, never nearer Ushant than 3.07 miles, his track and log the same at every minute as before.
2. The shore the situation tries her on is Ushant's. The scripted captain does not strike there: his
   drill trims and reefs and never alters course, so she runs on one heading for eleven hours and a
   half, across the Channel into Plymouth Sound.
3. What has changed is the price of going ashore: the land stands higher at the water's edge, so a ship
   that strikes there may stay where she floated off before.

**The other eleven that part move no pin.** In each, the first thing that parts is the lookout's reading
of the land as raised: its bearing, its distance, or the minute it is called.
- In three no word of the log changes, only a sighting's figures: `casualty-leak-rules`, `errand-fake`,
  `long-passage-fake`.
- In four a line or two of the lookout's change and nothing else: `anchor-tideway-rules`,
  `casualty-spar-rules`, `chased-rules`, `chased-fake`.
- In four she sails otherwise from there: `anchor-tideway-fake`, `gale-sea-room-rules`, and the two of
  the next paragraph, which end otherwise.

**For the trials' package: two situations that end otherwise.** Findings, not the chart's to mend (the
lead's ruling of 2026-12-21, 23:44). Neither moves a pin.
- **`casualty-spar-fake`** strikes a rock where she struck none. She tacks off Black Head at tick 43560
  (43680 before), and at **tick 57001** strikes the Stags, a charted ledge off the Lizard, at
  **49.94908 N 5.20725 W**, ten minutes before her limit of 57600. Step 4 leaves the ledge's mark and
  water as they were. Before, she ended in 84 m, four miles off, and never touched.
- **`errand-rules`** touches once for twice. She goes about off Black Head at tick 7081 (7141 before), and
  in Scilly on the second day touches at **tick 126075, 49.92186 N 6.30849 W**. Before, she touched at
  tick 125494, 49.92383 N 6.31168 W, and again at 127752.

## Step 2b-ii: every named water joined to the sea, later ground back to water, the drowned hills at the gate's three harbours (the lead's rulings of 2026-12-22, 00:00, 00:03 and 00:24)

Built on step 4 (a0b83494). Every figure below is measured on those two trees, old beside new, unless
it says otherwise. Channel-west alone is rebuilt; no other region's tile changes.

**In short.**
- All 25 named waters are joined to the water outside them, each at a depth its sheet bears out. On
  step 4's chart 14 were shut. (The Dart is the twenty-fifth, added by the second readings, below.)
- No made ground later than the period stands above the tide at Falmouth, Plymouth, Brest or Roscoff in
  the places step 4 listed. What stands there now is hills the period had.
- The high ground that was drowned round Falmouth, Plymouth and Roscoff is land.
- The channel of Bas is sailed from west to east by four marks and the helm: a lugger, a cutter, a brig and a
  frigate about any high water of the month, and a 74 about most. A frigate wants 4.8 m of tide there and has it
  for half of June's hours. (Until the second reading this report said, wrongly, 8.9 m and the springs alone.)
- No islet, headland or castle of the region can be sailed over, but at Béniguet's mark, which stands in the wrong place.
  The Eddystone and the Longships still can, as they always could. All three wait till after the gate.
- **A 74 does not lie afloat in the Penfeld at low water of springs.** By Bellin's sheet she cannot.
- Of the roads, berths, moorings and tracks of all 127 ports, one changes its depth: Brest's mooring,
  which is that finding.

### The waters, truth first

`tools/chart_waters.yaml` names each water, a point in it, a point in the water outside, and the band its
least depth on the best way in must fall in, from its sheet. The audit's new check (j) measures it by the
chart's own reader, and truth 7-1011 holds it. It was written and failing before a cell was cut. A minus
sign is ground that dries.

| water | step 4 | now | the sheet |
|---|---|---|---|
| the Penryn river to the town's lower quays | **-13.8 m** | 0.3 m | Collins 1693, half a fathom off St Gluvias |
| Falmouth's inner harbour | 3.1 m | 3.5 m | Imray 1874, two fathoms; Collins, 2½ on the bar |
| St Mawes creek and the Percuil | **-20.5 m** | 0.3 m | Collins, 3, 2 and 1, then a channel drawn clear |
| the Truro river to Malpas | **-5.3 m** | 3.1 m | Collins, not under 2 fathoms to Malpas |
| the Truro river, Malpas to the town | **-23.2 m** | -0.6 m | Collins, "take the tide, and there lie dry at low water" |
| the Helford river to its pool | 2.1 m | 2.1 m | Collins, nine feet on the bar and before the town |
| the Helford river to the parting of the creeks | **-20.5 m** | 0.3 m | Collins, 1, 1 and half a fathom |
| the Hamoaze | 9.1 m | 9.1 m | White 1835; the grid's own water |
| the Tamar to Saltash | 7.3 m | 7.3 m | Collins, 10 and 12 fathoms; the grid's own water |
| the Lynher | **-5.7 m** | 0.1 m | Collins, 3 and 2, then a channel drawn clear |
| the Cattewater | **-10.0 m** | 4.7 m | Collins, 5 to 10 fathoms, 3 off Oreston |
| the Laira to Saltram | **-9.9 m** | 0.1 m | Collins, 2, 1 and half a fathom |
| Sutton Pool | **-9.9 m** | -0.8 m | Collins, "ships lie aground on soft ooze at low water" |
| Stonehouse Pool and its creek | **-9.0 m** | 0.1 m | Collins, 7, 5 and 1, then a creek drawn clear |
| Mill Bay | **-8.0 m** | 2.9 m | Collins, 8, 5 and 2 fathoms |
| the Dart to the pool off the town | **-2.0 m** | 6.2 m | Imray 1874, abreast the town 10 to 3½ fathoms |
| the Penfeld to the arsenal | **-15.0 m** | 1.4 m | Bellin 1773, 1½ brasses at the mouth, 3 within |
| the Elorn | 4.0 m | 4.0 m | Bellin 1773; the grid's own water |
| the Aulne to the passage of Rosnoën | **-1.8 m** | 7.9 m | Bellin 1773, not under 5½ brasses |
| the Bay of Brest by the Goulet | 21.2 m | 21.2 m | Faden 1793; the grid's own water |
| the road of Bas from the westward | 5.3 m | 5.3 m | Bellin 1764 and Faden 1793 |
| the road of Bas from the eastward | 0.3 m | 0.3 m | Faden 1793, the eastern passage for the tide |
| St Mary's Pool | 3.4 m | 3.4 m | White 1835; the grid's own water |
| St Mary's Road by St Mary's Sound | 9.7 m | 9.7 m | White 1835; the grid's own water |
| St Mary's Road by Crow Sound | 1.3 m | 1.3 m | White 1835, three feet on Crow Bar |

These figures run to the head of each water, so step 4's are worse than its own table of known faults,
which stopped at the first sill.

**None had to be stopped on.** The lead allowed three ways: a sheet's soundings, the directions as a
judgement marked so, or a stop. Collins's two charts sound every river of Falmouth and Plymouth, and he
gives his datum: "The Depths of Water are all put down at Low-water on Spring Tydes". Six stretches rest
partly on a **judgement**, each said in its file:
- the heads of the Percuil, the Lynher, the Laira and Stonehouse creek, where he draws the channel clear
  between drying banks and gives no figure, stand at half a fathom, the least he gives any such channel;
- the last mile to Truro, and Sutton Pool, stand at the low water itself, by his words.

**How a river is cut** (`ways:` in a harbour's override; general, for any region). The way is a line from
the open water inward with the sheet's soundings on it. Each piece stands at the sounding nearest along
the line and the pieces part midway between, which is the rule of the road of Aix. The channel is joined
at every level whatever its width. Its bed is the water the land model has abreast of it: no deeper there
than the channel, no higher than half the mean level, so that the banks dry at low water of springs and
cover at half tide (JUDGEMENT; the sheets stipple them and give no height).

| way | width | soundings, inward |
|---|---|---|
| the Truro river, Turnaware to Malpas | 110 m | 5, 7, 10, 10, 12, 10, 10, 15, 10, 7, 4, 3, 3, 2, 2 fathoms |
| Malpas to Truro | 50 m | 2, 1, 1, ½, 0, 0 |
| St Mawes creek and the Percuil | 60 m | 3, 2, 2, 2, 1, ½, ½, ½ |
| the Penryn river | 70 m | 3, 2½, 2, 1½, ½, 0 |
| the Helford river | 80 m | 2, 1½, 1½, 1, 1, ½ |
| the Cattewater | 260 m | 5, 4, 5, 7, 10, 6, 5, 3 |
| the Laira | 60 m | 3, 2, 2, 1, ½, ½ |
| Sutton Pool | 100 m | 5, 3, 0, 0 |
| the Lynher | 120 m | 10, 3, 2, ½, ½, ½ |
| Stonehouse Pool and creek | 60 m | 7, 5, 1, ½ |
| Mill Bay | 100 m | 8, 5, 2 |
| the Dart, at the region's coarser cells | 170 m | 11, 11, 5, 5 fathoms (Imray's words; the five JUDGEMENT within his ten to three and a half) |
| the Penfeld | 140 m | 3¼, 1½, 3, 3, 3, 3 brasses |
| the Aulne | 120 m | 9, 10, 12, 11½, 10, 9, 8, 7, 7, 6½, 6, 6, 5½, 5½ brasses |

The Aulne lies outside Brest's patch, so its way stands at the region's coarser cells only. No sheet gives a
channel's breadth in figures: the widths are judgement, taken by eye within the river's bed.

### The Penfeld, and what lies afloat in it

Bellin's sheet sounds a brasse and a half at the river's mouth and three within. Brest's mooring stands on
that water: 3.9 m at the datum, where step 4's chart had 7.6 m of the modern grid's. The port file's
depth and draught limit now follow the sheet: two fathoms, 15.4 feet.

Made fast ahead and astern along the river, at the low water of mean springs (1.34 m over the datum):
- a **frigate floats, with 0.6 m under her**;
- a **74 grounds, by about 1.2 m, on every heading**. In the period she lay in the mud or lay in the road.
  The lead takes this to the owner.

No code sends a ship to a mooring by her draught today (`Port.mooring_for` has no caller outside the
tests). The limit is the harbour's words and the player's guide.

### Later ground back to water

Cells that were water before the raise, in the boxes of step 4's table. "Dries" is ground between the
datum and the highest tide.

| place | step 4: over the datum | now: dries | now: over the tide |
|---|---|---|---|
| Falmouth docks | 716 | 2,717 | 742 |
| the Royal William Yard, Stonehouse | 732 | 500 | 417 |
| the Cattewater's east side | 1,041 | 511 | 176 |
| the Bloscon terminal, Roscoff | 722 | 301 | 17 |
| round Île Longue | 6,084 | 1,560 | 3,177 |
| Laninon and the naval port, a box | 1,830 | 0 | 82 |
| the commercial port of Brest to the Moulin Blanc, a box | 6,847 | 1,707 | 85 |

**Every cell in the last column is the ground file's**, old high ground by its rule or Île Longue inside
Bellin's outline. By its place none is a quay's, a dock's or a base's; but the land model is of today, and about
forty cells along the dockyard's edge at Devonport (50.3718 N 4.1830 W and 50.381 N 4.183 W) stand where it may read
a building's height for the hill's, as the tools' reader found.

- **Falmouth docks** are the flat Collins draws along the whole north side of Pendennis, drying, with
  water off its edge; the only work of his time is Arwenack's mole.
- **Brest's quays**: water carried west to the castle's foot, where Bellin sounds 1 to 4 brasses under
  the bastions; and eastward a shoal of one brasse along St Marc to the Moulin Blanc.
- **Bloscon** is water at two brasses, a judgement between the shore and the 7 Bellin sounds off it.
- **Île Longue** is land inside Bellin's outline and water outside it, at three brasses. The base's sheds
  are taken off its heights.
- **The Royal William Yard** is foreshore (JUDGEMENT; Collins has no work there and no figure).

A correction to step 4's table: it said that 2,082 of the cells round Île Longue stood over the highest
tide. They are cells where today's land model stands over it. The chart's own ground reached 4.1 m there.

### The drowned hills

**The rule** (the lead's, of 2026-12-17, 21:15): ground five metres and more over the highest tide, of
natural shape, is land without a sheet. It is applied whole to three harbours, by the ground file's new
kind `shores`: Roscoff 12,161 cells, Falmouth 16,035, Plymouth 19,201. No such ground is left under the
tide in the three that is wide enough to survive the opening by 45 m; an islet narrower than that is not found by this
rule, and the English Castle at Bas was one (the second readings, below). Ground lower than that stays as it was: it would want a sheet.

**Left, and not the gate's:** about 43,800 cells round the Rade de Brest and 15,300 in the Scillies.

**What else stands in the ground file**, 2b-i's figure first:

| entry | 2b-i | now |
|---|---|---|
| Pendennis's headland | 2,181 | 1,828 |
| Drake's Island | 203 | 203 |
| the Garrison | 3,195 | 2,933 |
| the castle of Brest | 1,674 | 1,397 |
| the naval port's hillside | 11,878 | 13,770 |
| the castle's rock under the quays' polygon | 1,154 | 1,208 |
| the old cliff to the Moulin Blanc | | 3,316 |
| Crow Bar's islands | 336 | 336 |
| Île Longue | | 3,184 |

### What the second reading found, cured

1. **Brest's quay apron** is water: of the 341 cells of its box, 314 lie under the datum and 27 are the
   castle's own rock.
2. **The islet of nine cells** is gone. A trim now takes only ground joined to land the chart itself has.
3. **The docks' ground under Pendennis** is the drying flat above, at 1.5 m over the datum. The headland's
   entry stops at 50.1508 N, the old shore.
4. **Open channel raised to dry is caught.** Truth 7-1012 counts each harbour's cells above the datum, and
   7-1013 draws the region's coast afresh and wants it line for line. The reader's three plants are kept
   as tests: each moves the count, and the two that were drawn are found as a ring.
5. The truth numbers are in `docs/references/Charts.md`.
6. **Water shut in by a mark's body** is its ground: the pool by Hugh Town and the two single places.
7. **The Star Castle and Pendennis Castle** stand on their castles.
8. `height_m` of Drake's Island, the Star Castle and Brest's castle says it is a judgement.

At level 2 the four marks are still water, as the reader noted. Play reads level 3 first.

### Sources new to the repository in this step, and what their terms ask

By the gate's rule 7, as the owner left it on 22 December 2026: open or out-of-copyright sources first, and otherwise
the source is cited and kept. Each source's terms were read on its own pages that day; those that do not grant the use,
or are unclear, are on the one list in `docs/references/licences/shown-and-carried.md`.

| source | taken | its terms, and the use |
|---|---|---|
| Collins 1693, the Internet Archive's scan from microfilm | soundings, names and directions for Falmouth and Plymouth | the item names no licence; the Archive's terms grant access "for scholarship and research purposes only", for noninfringing use, and ask to be listed. The work is out of copyright by its age; facts are held and no image; the Archive is listed |
| Bellin 1764, *Port de Plimouth*, the David Rumsey Map Collection's scan at the Archive | a comparison only: it is a copy of Collins | CC BY-NC-SA 3.0 on the image, with a credit; no image is held, and the credit is given |
| Bellin 1773 and Bellin 1764, *Isle de Bas*, the same collection's, read before this step too | the Penfeld, the Aulne, St Marc's shore, Île Longue; the shore of Bloscon | the same |
| EPSG's record 10393 (its figure held since October, its entry new) | the Portuguese datum under Cascais and Lagos | IOGP's terms: free use with the ownership acknowledged, the dataset not sold; the acknowledgement is in the manifest and the credits |

**What was read at the Internet Archive for this hash and is not on the trunk** (the lead's 22 December, 09:21, 3).
Two works are new to the repository with this step: **Collins 1693** and **Bellin's Port de Plimouth of 1764**. The
owner keeps them ("Yes, keep the sources", 22 December): the Archive's term is unclear for a game, and why it was read
as allowing this is in `docs/references/licences/scans-read.md`. Every entry below is a figure or a word read off a work
out of copyright; no image is held. Figures marked JUDGEMENT are mine, where the work gives words or none.

| work, and its item | what is taken | where |
|---|---|---|
| **Collins 1693** (`bim_early-english-books-1641-1700_great-britains-coasting_collins-grenville_1693`, leaves 63, 64, 67, 68). New to the repository | five rivers at Falmouth, 41 soundings: the Truro river to Malpas (15) and to the town (6), St Mawes creek and the Percuil (8), the Penryn river (6), the Helford river (6). The flat under Pendennis, drying, where the docks are now (its height half a fathom, JUDGEMENT) | `overrides/channel-west/falmouth-helford.yaml` |
| the same | six waters at Plymouth, 31 soundings: the Cattewater (8), the Laira (6), Sutton Pool (4), the Lynher (6), Stonehouse Pool and its creek (4), Mill Bay (3). The foreshore under the Royal William Yard, drying (its height JUDGEMENT) | `overrides/channel-west/plymouth-cawsand.yaml` |
| the same | the bands fourteen of the named waters are held to | `tools/chart_waters.yaml` |
| **Bellin 1773** (`dr_5e-carte-particuliere-des-costes-de-bretagne-12066036`). The trunk cites its small image; read here at full size | the Penfeld (6 soundings) and the Aulne (14); the shore of St Marc, now the commercial port's eastern works; Île Longue's outline and the water about it; the bands of three waters; Brest's mooring in the river, by the same soundings | `overrides/channel-west/brest-iroise.yaml`, `ground/channel-west.yaml`, `works/channel-west.yaml`, `ports/brest.yaml` |
| **Bellin 1764, the Isle of Bas** (`dr_carte-de-ientree-des-rivieres-de-morlaix-de-st-paul-de-leon-et-isle-de-ba-6903538`). On the trunk; read again, from the Archive's small copy | the water before Bloscon's port (2 brasses, JUDGEMENT); five marks new, the island's church, the chapel of St Pol, the Great English Castle, the Roche Piguet and the Pierre Blanche; the channel's soundings compared; the Isle Verte's place checked | `overrides/channel-west/roscoff.yaml`, `features/channel-west.yaml` |
| **Bellin 1764, the Charente** (Rumsey 6903.572). On the trunk, its soundings with it | nothing new is read: the trunk's one patch at 5 brasses is cut into three, at the sheet's 6, 5 and 9, all of them in the trunk's own notes | `overrides/biscay-north/aix-basque-roads.yaml` |
| **Bellin 1764, Port de Plimouth** (`dr_carte-de-la-baye-et-port-de-plimouth-engraved-by-croisey-sculp-6903359`). New | no figure: compared with Collins, whose copy it is | the note on scans |
| **Imray 1874**, 'Dartmouth', p. 69. On the trunk, its soundings with it (`overrides/channel-mid/dartmouth-torbay.yaml`) | the Dart's channel, laid on this region's own chart as well | `overrides/channel-west/dartmouth.yaml` |
| the pilots' texts: Faden 1793, White 1835, Imray 1874, Norie 1839. All on the trunk | no figure new to the chart; their words, on the tide at Morlaix and Bas and beside the marks moved | the port files, `features/channel-west.yaml` |

The notes are `docs/references/licences/scans-read.md` and `epsg-terms-of-use.md`. The rule is written into the
method (`docs/design/Method-Coastline-Heights.md`, section 8).

### The marks moved, and the marks of the channel of Bas

Nine marks stood off their ground. Each keeps its old point in its source.

| mark | old | new | by |
|---|---|---|---|
| the Mewstone | 50.3132 N 4.1068 W | 50.3073 N 4.1067 W | 650 m |
| Mount Batten | 50.3590 N 4.1251 W | 50.3590 N 4.1290 W | 280 m |
| Pendennis Castle | 50.1463 N 5.0497 W | 50.1472 N 5.0468 W | 230 m |
| the Gull Rock | 50.2021 N 4.9066 W | 50.1956 N 4.9049 W | 730 m |
| the Star Castle | 49.9125 N 6.3225 W | 49.9153 N 6.3206 W | 340 m |
| St Martin's | 49.9600 N 6.2950 W | 49.9635 N 6.2802 W | 1,130 m |
| St Martin's daymark | 49.9653 N 6.2776 W | 49.9666 N 6.2660 W | 840 m |
| Round Island | 49.9769 N 6.3230 W | 49.9784 N 6.3224 W | 170 m |
| the Isle Verte | 48.7309 N 3.9867 W | 48.7314 N 3.9875 W | 80 m |

**Five more moved after the second reading**, each onto the ground its source gives it, and each point it left kept
in its source: Nornour (238 m), Looe Island (325 m), the Île de Sein (354 m), the Île Vierge (391 m) and the Sept
Îles (665 m).

**Five are added at Bas:** the island's church, the chapel of St Pol, the Great English Castle (Ti Saozon, 13.8 m over
the tide by the model), the Roche Piguet and the Pierre Blanche. The Pierre Blanche is a rock. The Roche Piguet is
written as a mark and not a rock: the chart has its ground already, and a rock's danger reaches a cable, which would
close the channel beside it. Six of the pilots' names I cannot place within a cable, and the file says so: Couillon,
Saddle Rock, Roche Porz, Le Loup, Isle Ledanet, Pointe Porzou.

### The channel of Bas, by the eye

**This section was wrong until the second reading of the step (the lead's 22 December, 10:16), and is written
again.** It said that a frigate wants 8.9 m of tide in the channel and a 74 never passes. Both are false. I had
taken one rock for another and steered over the bank to the north of it. The ground was right and is left as it
was; the words, a rock's name and the directions were wrong, and what I told the lead and the owner with them.

**What Bellin draws** (1764, *Petit Atlas Maritime* t. V no. 51, engraved south up). One clear channel goes from
the road eastward between two drying banks, with soundings in brasses: 3 in the road, ½ and ½ in the narrows north
of Roscoff, 2, 1, and 12 close to the north of a rock he names Pierre Blanche. The bank north of the channel carries
the Grand Château aux Anglois at one end and the Roche Piguet at the other.

I fitted the whole sheet to the chart on seven points, from the Archive's copy of 1,536 by 943 pixels:

| point | off by |
|---|---|
| the church of Roscoff | 199 m |
| the point of Perharidy | 347 m |
| the Isle Verte | 163 m |
| the west end of the Isle of Bas | 258 m |
| the church of the Isle of Bas | 261 m |
| the chapel of St Pol | 312 m |
| the English Castle | 172 m |

So the sheet is to be trusted to 160 to 350 m, and a rock placed by it alone is "about there". By the fit:
- his two half-brasses fall 27 and 31 m from the deepest way through the chart;
- his **Pierre Blanche** falls at 48.7293 N 3.9681 W, on the north edge of the bank off Bloscon. The chart has no
  head of a rock of its own within that distance, so the point is Bellin's, about there;
- his **Roche Piguet** falls within 20 m of a rock the chart has, drying 7.1 m, at 48.7335 N 3.9703 W, and the
  chart's own rock takes the name. That is the rock this step had called the Pierre Blanche, 490 m to the north
  of the true one.

**The channel runs between those two rocks.** Its shoalest place on the best way through is in the narrows north of
the town, at 48.7349 N 3.9830 W: **0.3 m of water at the lowest tide**, where Bellin's half-brasse would dry 0.5 m.
The ground stays as surveyed, by the lead's ruling of 22 December (10:42). The owner, the same day: "I'd say,
personally, to tend towards the slightly deeper cut, if only for a tiny bit of grace for pilotage, but I am amenable
to either, if reasonably accounted for."

**The Pierre Blanche has a head in the grid** (the lead's question of 22 December, 14:38: the directions steer for it, and
the view showed open sea). Bellin draws it with the sign he gives the Roche Piguet, a small outlined rock, alone in clear
water with no drying ground about it: so it stands. That it is steered for is these directions' own; the sheet draws no
leading line. The head is small, 70 m by 45, at the fitted place, and its top a metre over the highest tide, JUDGEMENT.
The place is still "about there". The water beside it is as it was, 13 to 15 m where Bellin has twelve brasses, and no
ship below comes nearer it than 260 m.

**The English Castle has her ground in the coarse grid too** (the lead's 22 December, 15:11). The view reads the 1-second
heights within two kilometres, and beyond that the 3-second grid and heights alone. Her ground had gone into the fine grid
only, so from the road she was a ledge 9.8 m high that grew sixteen metres as a ship closed to a mile. Three cells of
three seconds, by the same tool, give her 17.6 m from afar, for 25.6 near. Truth 7-1016c holds each of the four marks to
be there, asked of each level by itself, depths and heights both.

*The same gap elsewhere, listed and not mended.* All the ground this step gave inside a harbour's patch is in the fine grid
alone. So these are low or gone in the view from beyond two kilometres, where they stand near to:

| mark | the tide's highest | heights near (1 second) | far (3 seconds) |
|---|---|---|---|
| Drake's Island | 5.8 | 29.6 | none held; the depth grid under water |
| Mount Batten | 5.8 | 27.9 | none held; 1.9 |
| the Mewstone, Plymouth | 5.8 | 35.9 | none held; 1.8 |
| Star Castle on the Garrison, St Mary's | 5.9 | 45.7 | none held; under water |
| Peninnis Head | 5.9 | 34.4 | none held; 1.7 |
| Round Island | 5.9 | 43.4 | none held; under water |
| Nornour | 5.9 | 12.3 | none held; 1.9 |
| Annet | 5.9 | 12.2 | none held; 0.9 |
| Hugh Town | 5.9 | 10.8 | none held; 1.8 |
| the castle of Brest | 7.4 | 40.1 | none held; 3.1 |
| the point of Perharidy, Roscoff | 9.3 | 27.9 | none held; 8.9 |
| the chapel of St Pol, Bas | 9.3 | 24.5 | none held; 8.9 |

Pendennis has 50.4 m from afar for 65.2 near, and stands. The mend is one rule in the build, a coarse cell being land where
the fine ground under it is, and wants every one of these places read again: after the gate. (Read with 120 m about each
mark; channel-west alone, the other regions having no such ground.)

**The directions**, by three marks and the helm alone (truths 7-1016, 7-1016d and 7-1016e). *True* is by the chart. *As
asked* is what the ship answers to `the bearing of <mark>` in the shipped games, whose seed is 7: her compass, with the old
chart's variation allowed, which is two degrees and a half out by 1805, and her own iron.

| from west to east | true | as asked, seed 7 |
|---|---|---|
| 1. from the western entrance, steer for the **English Castle**, kept on | **087** | **090** |
| 2. when the **Isle Verte** bears | **120** | **122** |
| steer for the **Pierre Blanche**, kept on | **109** | **112** |
| 3. when the **English Castle** bears | **040** | **042** |
| steer **east**, between the Roche Piguet and the Pierre Blanche, to the open water | | |

| from east to west | true | as asked, seed 7 |
|---|---|---|
| 1. from the open water, 48.7316 N 3.9560 W, steer for the **Isle Verte**, kept on, between the same two rocks | **272** | **274** |
| 2. when the **English Castle** bears | **040** | **042** |
| keep the **Pierre Blanche** astern on | **109** | **111** |
| 3. when the **English Castle** bears | **086** | **088** |
| keep her astern on that, through the narrows and the road | | |

**None of these bearings is the period's.** Faden names the rocks to pass, and by compass gives only the set of the tide;
Bellin's sheet draws no leading line. The figures are this package's, found by sailing them.

**In another game her compass is another.** The figures as asked are the shipped games' alone. Of eight seeds tried with a
frigate, three tides each, they serve six both ways and at every tide, seeds 3 and 13 with a hand's breadth at the neap.
At seed 1, whose compass is nearly true going east, she strikes at all three; at seed 2 at the spring and on 12 June; and
going west at seed 1 at the neap. **What serves any ship is the true figure with her own compass's error added**, and the channel gives her that at either end: the two spires
of **St Pol de Léon** come on with the **Lavandière**, at the western entrance, bearing **140** true, and with the **Pierre
Blanche**, at the eastern, bearing **195**. What she answers over that is her error (truths 7-1016f and 7-1016g). Of 80
passages so made, eight seeds and both ways, 79 came through; a frigate at seed 1 struck, eastbound at a spring. The error
is had to about a degree and no better, for the lookout looks once a minute and the line opens faster.

*How nice each must be*, a frigate at three tides and a 74 at the spring, one bearing at a time, all true. Going east: the
Castle on 085 to 090, the turn with the Isle Verte on 115 to 125, the Pierre Blanche on 107 to 112, the last turn on 025 to
050. Going west: the Isle Verte on 268 to 274, the turn on 030 to 050, the Pierre Blanche on 107 to 112, the Castle astern
on 084 to 088: **on 089 a frigate and a 74 strike at a spring.** Without the Isle Verte ahead, steering west alone, the
stream sets every ship on the Roche Piguet's bank at a neap.

*What the readings changed.* The last turn was by the Roche Piguet on 070; her head is 6.6 m over the datum, and from 7.5 m
of tide a player's eye finds no rock, though the lookout still gives her bearing (a carried fault of the lookout's). The
Castle stood on 088 and the Pierre Blanche on 110, which come through steered closely, but the pair is near the top of what
serves: with the Pierre Blanche on 112 a frigate was ashore at a spring. And the directions did not say that they were true,
so a frigate steered by asking for them struck at the top of a neap (the play reader's three verdicts, 22 December). *And
the fourth, on 3975737a (23 December), moved the first bearing of the road west by two degrees, 270 to 272 true and 272 to
274 as asked:* on the old one a 74 passed close under the Roche Piguet, and by a slack helm, two degrees of course for each
a mark is out, once a minute, the reader put her on its south end at a spring. By that helm in the truth's own ship she has 0.64 m
on the old figure, 0.94 on the new, and strikes on one degree less than the old (truth 7-1016h). The price is some of the
water of the neap by a close helm. A frigate has 1.43 m for 2.09, and that at the top of the tide: 1.20 entering half an
hour earlier, 0.89 an hour earlier (the play reader's fifth reading). A 74 strikes where she had 0.18. The new line passes
277 m from the Roche Piguet's point, where the old passed 233, and just before the turn it crosses a bank that dries 1.2 m,
where the old line's dried 0.4 (the tools' reader's).

Sailed so in 12 knots of wind from astern, 45 minutes to 80 from end to end. The least water under her:

| ship, her sail | east, true: neap, 21 June (6.9 m) | spring, 28 June (9.3 m) | east, asked: neap | spring | west, true: neap | spring | west, asked: neap | spring |
|---|---|---|---|---|---|---|---|---|
| lugger, plain sail | 3.78 m | 6.91 | 4.06 | 6.61 | 3.45 | 5.99 | 3.36 | 5.78 |
| cutter, plain sail | 3.05 | 6.38 | 3.62 | 6.18 | 3.09 | 5.36 | 2.88 | 5.26 |
| schooner, topsails | 3.20 | 4.69 | 3.23 | 4.47 | 2.82 | 4.02 | 2.92 | 4.06 |
| brig, topsails | 2.78 | 4.79 | 3.06 | 4.63 | 2.50 | 4.19 | 2.88 | 4.15 |
| frigate, topsails | 1.84 | 3.78 | 1.86 | 3.49 | 1.43 | 3.24 | 1.71 | 3.24 |
| a 74, topsails | **strikes** | 2.00 | **strikes** | 1.52 | **strikes** | 1.30 | **strikes** | 1.27 |

On 12 June, from 16:40, a frigate has 3.36 m going east by the true figures and 3.07 asked, and 2.56 going west asked. A 74
has not the water at a neap, by any figures. A three-decker was sailed by the old pair alone, going east at the spring, and
struck in the narrows with 0.24 m under her middle; by depth alone she would pass, and the lead's reader took one through
that evening with 0.56 m, by other marks.

**What tide each ship wants**, on the best way through, with half a metre under her. The hours are June 1805's, by the
game's own tide in the narrows: low water 0.9 m at the springs and 3.3 at the neaps, high water 9.3 and 6.9.

| ship | draws | tide wanted | of June's hours | at low water of springs | at low water of neaps |
|---|---|---|---|---|---|
| a boat | 0.6 m or less | 0.8 m or less | all | passes | passes |
| smack | 1.9 m | 2.1 m | 93 in the hundred | no | passes |
| lugger | 2.1 m | 2.3 m | 91 | no | passes |
| cutter | 2.6 m | 2.8 m | 84 | no | passes |
| schooner | 3.3 m | 3.5 m | 71 | no | no: clear by a hand, not by half a metre |
| brig, merchant brig | 3.5 m | 3.7 m | 68 | no | no: by a hand's breadth |
| corvette | 3.8 m | 4.0 m | 64 | no | no |
| **frigate** | 4.6 m | **4.8 m** | **54** | no | no |
| razee | 5.9 m | 6.1 m | 38 | no | no |
| a 64 | 6.3 m | 6.5 m | 32 | no | no |
| **a 74** | 6.5 m | **6.7 m** | **29** | no | no |
| three-decker | 7.9 m | 8.1 m | 6 | no | no |

**So Faden's "at low tide there is no passing at all" holds** at a spring's low water for every ship and vessel, all but
a ship's boat, and at a neap's for a schooner and all that draw more. A smack, a lugger and a cutter pass at a neap's
low water. High water serves every ship but the three-decker every day of the month, and a 74 for two hours about the
top of the poorest neap; a three-decker has 23 of June's 58 high waters.

**By depth alone, that is.** The pilots call the channel dangerous at any tide. Faden (p. 45): "steer through the
middle of the channel, where at high water you have 7 or 8 fathoms, but at low tide there is no passing at all, on
account of the multitude of rocks ... you ought always to take a pilot". None of them speaks of a ship of force in it.

**For the gate's page.** The shipped day is `lugger-roscoff.yaml`, from 05:00 on 12 June 1805, ship's time. High water
is at 05:02 (8.1 m) and 17:16 (8.2), low water at 11:10 (2.1) and 23:24 (2.0).

| on 12 June | the hours that serve |
|---|---|
| lugger | 05:00 to 10:22, and 11:58 to 22:34 |
| cutter | to 09:46, and 12:34 to 22:00 |
| brig | to 09:02, and 13:18 to 21:16 |
| frigate | to 08:18, and 14:02 to 20:32 |
| a 74 | to 07:02, and 15:16 to 19:20 |
| three-decker | 17:02 to 17:34, by depth alone |

What a player sees, sailed on that day in a westerly of 12 knots:
- **The frigate from 16:40**, an hour or so before the top of the tide, goes through in 48 minutes with 2.6 m under her
  at the least.
- **The frigate from 10:40**, on the last of the ebb, strikes in the road off the town at 11:20: "She has taken the
  ground forward, on sand: two fathoms and a half of water by the chart, and she draws 15 feet; she struck at four
  knots". The master thinks she will float as the flood makes, and here he is right: the tide has six
  metres still to rise.
- **The lugger from 10:45** strikes in the narrows at the same minute.
- **What warns her.** At low water the lookout calls the dry ground ahead, "Land right ahead, four cables", a minute
  before she strikes. A bank under a little water is not called, where no lead is going and no pilot is aboard. The
  pilots' boat hails twice on the way in, and bears away if she is not answered.
- **The master's word is not to be leaned on.** A ship that strikes near the top of the tide is told the same "she will
  float as it makes". He judges by whether the tide is rising and not by how far it has yet to rise. That is the
  engine's (carried fault 228), older than this chart, and not mended here.

**If the owner would have the narrows cut to Bellin's half-brasse** the ground is ready for it: one more patch in
`overrides/channel-west/roscoff.yaml` at the two soundings' places, and none of the marks or bearings changes. Every
ship then wants 0.8 m more: a frigate would have 44 of June's hours in the hundred, and a 74 fifteen.

Roscoff's file has the two passages with their least depths and tides: the western 3.6 m at the datum, at every tide;
the eastern a lane fifty metres wide of 0.2 m and more, for the tide only. Its first eastern track, laid over the bank
north of the Roche Piguet, dried 1.2 m. No captain plans by them yet (carried fault 149).

### Every road, berth and track in play, old beside new

All 127 ports, the two common tracks, the 37 scenarios' starts and the 336 anchorages and roads of the
whole chart were read on both trees. **Two readings move:** Brest's mooring, above; and at Plymouth the
straight line from the anchorage to the mooring, which crosses land on both (3.5 m up, now 4.0).

**No ship's berth moves.** The laying-up rule for every ship file at the region's eight ports (Brest, Dartmouth,
Falmouth, Morlaix, Plymouth, Roscoff, St Mary's, Torbay), 192 cases, compared by the place itself: all the same.

**No water is newly cut off.** Separate waters under the datum in each harbour's patch, old and new:
Falmouth 19 and 14, Plymouth 13 and 11, Scilly 13 and 13, Brest 18 and 10, Roscoff 8 and 8. Every cell that
went from water to dry belongs to a named entry: the shores and Île Longue (11,331), the drying flats of
Falmouth docks and the Royal William Yard (2,467), and the beds' banks at Truro and Stonehouse (437).

### The pinned days, with what moved each

| day | lines, old → new | out, in | what moved it |
|---|---|---|---|
| gate 5b's passage | 753 → 756 | 102, 105 | the same to 50400 (18:00). There she fixes by Lowland Point, the Beast and Pendennis Castle, where she had Coverack, the Beast and Rosemullion Head. The pilot two minutes sooner; she brings up at 58384 for 58390, 300 m from her old berth |
| the schooner's passage | 791 → 791 | 0, 0 | no word; the figures of her sighting of Pendennis Castle at 50760, 342.0 degrees for 341.4 and 30 m farther; her end the same to the bit |
| the passage in thick weather | 474 → 474 | 0, 0 | nothing |
| the gale off a lee shore | 1,749 → 1,749 | 0, 0 | nothing |
| gate 5c's merchant passage | 3,152 → 3,155 | 856, 866 | the same to 18000. There she fixes by the Black Rock where she had Pendennis Castle, and crosses on another line. The pilot of Brest at the same tick; the road of Bertheaume five minutes sooner, in ten and a half fathoms for eight and a half; the Goulet at 112227 for 112142; the tin sold at 124970 for 124710; her end 220 m off |
| gate 5c's cruise | 2,274 → 2,190 | 981, 898 | the same to 10800. There she fixes by Penlee Point and the Mewstone where she had Rame Head, the Mewstone and the Eddystone. The letter three minutes later; the Palinure sighted and chased at the same ticks, spoken at 108093 for 107736 and lost astern at 112020 for 119700; her end six miles off |
| gate 6a, the schooner on an intent | 2,102 → 2,102 | 1, 1 | one line's words, the fix of 19920: "Pendennis castle NNW" for "NW by N"; her end the same to the bit |
| truth 78, the fake captain | 3,164 → 3,167 | as the merchant's | as gate 5c's merchant passage |
| the merchant's trial of a day (`trial-trade-stranger`) | 1,354 → 1,354 | 1, 1 | the Mewstone sighted sooner (below); her end the same to the bit |

**It is the marks that move them**, Pendennis Castle's 230 m and the Mewstone's 650, not the ground. None
of these ships goes aground, on either tree.

Two things in them to know:
- **The merchant tries five times to anchor when she is at anchor** ("Could not come to an anchor: she is
  at anchor already"). The scenario's own order, "the mark in the Bay", fires at a bearing; she now brings
  up on the edge of it and swings across. The order was always written so, and is not the chart's.
- **The cruise's save moves** from the 30th hour to the 31st. The test wants the Palinure spoken at the
  save, and she is spoken a minute and a half after the old one.

| day | digest, old → new |
|---|---|
| gate 5b's passage | 42f28f02a2b3205e → 76a5c595792e1a8f |
| the schooner's passage | 12b707c5f095cb57 → f94c8d0cf96580a1 |
| gate 5c's merchant passage | eb835123abc310cb → 97224d7b8acd470c |
| gate 5c's cruise | ad0a9f1d1f2038da → 77f9249d4b9eb690 |
| gate 6a | 094193e883b0482b → 944a928976c75462 |
| truth 78 | 980527cb4bac10ae → 927502dd72912c64 |
| the merchant's trial of a day | 0b1dc5860e8812ab → 19b89421b9738236 |

**The shipped days with the world's business in them**, sailed as step 4's section has them (twelve hours at
seed 7), on step 4's tree and on this one. No pin holds them. Five part, and in one the player's own ship moves:

| scenario | lines, step 4 → now | digest, step 4 → now | what moves |
|---|---|---|---|
| prize-home | 862 → 879 | 05a31cbbf83a0bed → ab6cdec40eb0dab5 | tick 240, Pendennis Castle sighted two minutes sooner than before; at 22680 the fix off the Manacles takes her, and the course for the road. The player's ship up to 162 m off her old track, 99 m at the end; the prize is lost in another place (below) |
| merchant-schooner-plymouth | 138 → 140 | 1ac1722bb96140c9 → 880fb7b51cdeda1e | tick 13200, a stranger seen in the glass. `business-2` up to 6.4 km, `business-3` 4.3 km; the player's ship not at all |
| merchant-ship | 164 → 164 | 2e2be1761eebdb28 → f29a5f7d349c073f | tick 31800, a sail lost to sight. `business-3` up to 4.1 km; the player's ship not at all |
| lugger-roscoff | 116 → 116 | f5b09ffd3df4852d → 3923b108f0f53dfe | tick 0, Perharidy a mile off for seven cables. `business-15` up to 514 m; the player's ship not at all |
| dispatches-falmouth | 910 → 910 | a153519fedeac912 → 452b723f23aeec96 | seven lines of the lookout's: the Mewstone and Pendennis Castle; no vessel moves |
| merchant-brig, merchant-cutter, smack-falmouth, the-channel-observed | 120, 117, 132, 41 | the same | nothing |

**A fault this sweep found, older than the chart: the prize in "prize-home" is cast away at Falmouth on every
tree.** The player's Amazon anchors in the outer road by her book, about 500 m from the Black Rock, and the
Deux Frères, in company, sails up to take her station and does not stop or look for ground.
- On the trunk, on 2b-i and on step 4 she runs past, strikes under Trefusis Point (50.16435 N 5.04992 W, 2.7
  km inside) by tick 32300, and lies there in distress to the end of the day. The log says nothing of it.
- On this chart she comes up later, on another line, strikes at the Black Rock (50.14041 N 5.03258 W, 197 m
  from its mark) by tick 35300, and goes down at 37646: "A merchant brig has gone down; her people are in
  the water and her boats."

It is a scenario the owner may play, and **whoever plays it should expect to lose the prize and not be told why.** She was lost in
every play of it, by me and by the lead's reader: seeds 1, 2, 7, 11 and 42. At seed 42 she struck 28 minutes *before* the
Amazon let go, so the fault is wider than a leader at anchor: a ship in company keeps her station and does not look for
ground. No line ever says that the brig gone down is the prize. It is the world's (carried fault 221), not the
chart's: nothing here mends it.

**The merchant's trial of a day** (`test_the_merchant_hauls_off_from_a_privateer_and_waits_in_the_road_for_a_wind`,
in `tests/test_captain_trials.py`): 1,354 → 1,354 lines, one out and one in. The lookout has the Mewstone at
46080 bearing N by E, where he had her at 47400 bearing N, for she stands on her own rock now. Her end is the
same to the bit. The digest, 0b1dc5860e8812ab → 19b89421b9738236, is re-recorded old beside new.

**Truth 7-923's trial situations**, 28 cases, each sailed twice, set beside step 4's logs. In 19 the log is the
same to the digest. In seven more a line or two of the lookout's change, and her track is the same to the metre:

| case | what the lookout says otherwise |
|---|---|
| `casualty-spar`, `chased`, both captains | Pendennis Castle a minute or two later, or a point more to the east |
| `errand-fake` | the Mewstone four minutes sooner, Mount Batten tower two |
| `lee-shore-fake` | the Mewstone two minutes sooner, Mount Batten tower one |
| `convoy-station-rules` | St Martin's four leagues for three |

Two sail otherwise, and one of them moves a pin.
- **`anchor-tideway-fake`: aground 1 → 0.** The scripted captain brings a schooner into Carrick Road, lies there
  through the tide and goes out on the ebb.
  1. Coming in, the lookout now hails land two cables off, fine on the starboard bow, at 2340 (0 h 39 m). It is
     the shore north of St Mawes castle, which this step gives back as land. Before, it was a foreshore with
     three metres over it at that tide, and he said nothing.
  2. The hail wakes the captain, who counts his ten minutes from there. He lets go at 3245 for 3361, 280 m to
     the south, in 16 fathoms for seven and a half.
  3. Before, she weighed from the northern berth, went stern first up the road for forty minutes and took the
     mud at 50.1894 N 5.0282 W, at 41804. The chart has the same mud there now, 1.5 m at the datum. From the new
     berth she drifts out to the eastward and brings up again in 15 fathoms, never touching.

  In both she never reaches the outer road she was ordered to. The trial still tries what it tried.
- **`errand-rules`: aground 1, as pinned, at another place.** Off Scilly at 86700 she fixes by Hugh Town where
  she had St Mary's, and stands on 500 m from her old line at the most. She touches at 126209, 49.91964 N 6.3094 W,
  for 126075, 49.92186 N 6.30849 W, both on sand with a fathom and a half by the chart.

### Windows: what may be red there alone, and why

Not measured: the one whole run gives them, and Windows is pinned once from it.

**Expected red:** gate 6a's own test, for step 4's reason (its section above). This step moves one line's
words in it and no tick, so step 4's table of six figures stands.

**Quite possible now, where step 4 called them unlikely.** Each holds one digest or one set of moments for
every system, and each day is now sailed otherwise from its third to its fourteenth hour, so a rounding
that differs has the rest of the day to grow in:
- `tests/test_known_truths.py::test_the_passage_for_gate_5b_at_seed_7_has_its_own_constants`
- `tests/test_known_truths.py::test_the_naval_cruise_at_seed_7_has_its_own_constants`
- `tests/test_known_truths.py::test_the_naval_cruise_speaks_the_stranger`
- `tests/test_known_truths.py::test_truth_77_the_naval_cruise_sails_under_her_book_with_the_captain_named_and_aside`

**The four under `ON_WINDOWS_THE_BRIG_TAKES_THE_GROUND`** are strict expected failures (carried fault 88),
listed in step 4's section. The merchant's track up to the Goulet is new, so on Windows the brig may now come
in. If she does, the four are red by passing, and the marks come off.

**New here:** truths 7-1016 and 7-1016b in `tests/test_chart_waters.py` sail nine passages of the channel of Bas under
sail and hold bands, not digests. The least to spare on Linux is 0.23 m, the 74's at the neap, who must have less than half a
metre under her and has 0.27; the next is 0.95 m. None is expected red. Step 4's two of the road of Bas and its two trials stand as listed there.

### The tests

**Added**, in `tests/test_chart_waters.py`:
- 7-1011, each of the 25 named waters joined, its least depth in its band; and land raised at a river's
  narrows is found; and Brest's mooring in its river and in no pool
  (7-1011c);
- 7-1012, each harbour's land counted, and the reader's three plants in Plymouth Sound each moves it;
- 7-1013, the region's coast drawn afresh is the file's line for line, and a plant is drawn as a ring;
- 7-1014, a way's pieces at their own soundings, joined at every level, its bank no higher than it should, and
  (7-1014d) never in another way's channel;
- 7-1015, the ground tool: refused on a chart built with its ground, a trim joined to the chart's own land,
  water shut in taken, a shore's high ground and no lower;
- 7-1016, the channel of Bas by four marks, under sail: a lugger, a brig, a frigate and a 74 at the top of a neap and
  of a spring, all with half a metre and more but the 74 at the neap; and 7-1016b, at a spring's low water a
  cutter does not pass, and from half flood she does;
- 7-1016c, the four marks steered by at Bas stand in the chart's ground, in each level of the depths and of the heights by
  itself: three over the highest tide, and the Roche Piguet drying more than half of it;
- 7-1087, what its source has above the tide has ground above it (Béniguet, the Eddystone and the Longships excepted by
  name), and the English Castle drowned again is found; 7-1087b and c, the Eddystone puts no ship out of her way, east
  from Plymouth or in from the west, and the rock given back is found.

In `tests/test_chart_tools.py`: 7-1017c and d, each river's channel at its own soundings in the tiles, and the reader's
plant found; 7-1018j, a river in another unit than its sheet; 7-1018h, a tile of the land model of other bytes refused.
In `tests/test_chart_build.py`, new: 7-1088 and 7-1089, a small region built, and its ground derived, from end to end.

**Changed, each with old beside new in its comment:**
- 7-1000: the twelve entries' cells, the two castles' points and heights. It read each cell's floor against
  every other cell's, which held while the bodies were small; it reads each at its own now;
- 7-969, 7-970, 7-971, 7-976 and 7-977: the heights as rebuilt, twenty tiles of 75, and Île Longue's works;
- 7-991 and 7-1003, the coast's lines: level 3, 431 to 416 (the lakes of the Fal, the Penryn and the Helford
  joined by their rivers);
- the Falmouth docks' point in `test_chart`: a flat that dries, with water off its edge, for 1 to 5 m;
- the features' count, 227 for 222; Roscoff's patches, 8 for 5; the region's sheets, 6 for 5, one of which, the
  Dart's, says that no period sheet was read and so has no points of a fit;
- 7-1009 reads every depth tile against its record, for the regions' heights alone before, and the known list may never
  hold a tile's damage;
- truth 77's two ends, the merchant's and the cruise's, as their days are now sailed;
- in the merchant's day, the pilot put off at 119040 for 118860 and the cast at the Iroise at 90250 for 90318;
- in 7-1000, Drake's Island's old point is dry land at Stonehouse, 12.7 m, where it was foreshore;
- 7-810's two places at Falmouth town: the nearest water NE by N for NNE and NNE for N by E, five cables both
  times, by the town's hill held and the Penryn river cut; a third place added that still gives N by E;
- 7-1006: Roscoff's two passages held to the chart's least depths; the eastern a lane that nowhere dries;
- the seven days' pins, and truth 7-923's `anchor-tideway-fake`, aground 0 for 1 (above).

**The audit's known list:** eight come in by check (g)'s new part: Béniguet, the Eddystone, the Longships and five of the
western Mediterranean's. The two lights keep the lines they had as lights standing in water. Check (j) finds nothing.

### The slow tests

Chosen by step 4's rule, for channel-west alone, and run on this tree, on Linux, on 22 December. **684 cases:
682 passed or failed as expected, and two failed, each by a pin that moves.** Both are re-recorded old beside
new and pass.

| what was run | outcome |
|---|---|
| the long ones apart: `test_laid_afloat`'s berths and rides through a tide, `test_mends_126`'s 7-779 and 7-779b, `test_via`'s frigate by Ushant and Finisterre, the schooner's day | 77 passed |
| 607 cases of 65 test files, truth 7-923's 28 and 15 pace tests among them | 601 passed, 4 expected failures, 2 failed |
| the pinned days' own tests, their figures re-recorded first | 63 passed, 1 expected failure, and the schooner's failed: its figures were re-recorded and it is among the 77 |
| `test_chart_audit` whole, the full sweep in it, and `test_chart_waters` | passed; the known list unchanged |

**The two that failed:** the merchant's trial of a day and `anchor-tideway-fake`, both above.

**How the 607 were run, said plainly.** My own time limit cut the first run of them short after 579, with three
failures and no names. I ran again, by name, every case that could be one of the three or had not finished, 107
of them. Two are the two above. The third can only have been a pace test, sailed beside three others: alone on
the machine, one after another, all 15 passed.

**Left out:** every other slow test, by the rule. None of them names this region, nor a port or a scenario in it,
nor lists a folder of them. And everything on Windows, which the one whole run gives.

### The second reading of step 4 (the lead's 22 December, 07:16), cured

The lead's second reader took step 4's tools and its sources' terms: a pass with one must, eight shoulds and six
mays. All but the mays named at the end are in this step. **No cell of the chart moves by them.** channel-west
was built again whole with the mended tools (without its ground, the ground derived, the depth tiles, the
coast, the seven pieces of heights): every depth tile, every heights tile, the coast's lines and the ground
file came out byte for byte as they were. The manifest changed, by its records.

**The must: the surveyed heights' sources, by rule 7.** Thirty-two heights in `tests/test_heights.py` check the
land's heights. None is in the tiles, but they go out with the tree, and three sources' terms were not met.

| source | what its own page says | what it asks | how it is met |
|---|---|---|---|
| Ordnance Survey, the triangulation archive, 23 heights | "available for use under Open Government Licence Terms"; nowhere "OpenData", as our row had it | its own statement, "Contains OS data © Crown copyright [and database right] [year]" | the statement in the chart's attribution, the page named, the licence's text saying it serves this too |
| IGN's geodetic sheets, 8 heights | the sheet names no licence. **IGN's own record of its sheets on data.gouv.fr names the Licence Ouverte**, last updated 2026-11-30 | the source, and the date of its last update | both in the attribution; the licence's first version kept beside the others |
| IGN, RGE ALTI, 1 height | Licence Ouverte 2.0, last updated 2026-10-01 | the same | the date added, in the attribution |

- **The geodetic sheets, said plainly.** The reader found no licence on the sheet, on the geodesy site's legal page
  or in the layer's own entry, and all three are so. The record is a fourth place. It links IGN's sheet server,
  which is down. IGN's geodesy site says that the same sheets are read meanwhile on cartes.gouv.fr. Ours came from
  data.geopf.fr, that site's service: this last step is my inference. The service's conditions say besides
  that where a provider names no licence, the Licence Ouverte applies. Our row said "2.0"; the record says no
  version, and its link gives the first. The eight files are each dated 26 November 2026.
- **The owner's word**, on 22 December: "The eight French survey marks may be kept."
- They stand in the manifest as `os_trig_archive`, `ign_geodesy` and `ign_rge_alti`.

**The shoulds:**

- **S1, the tools' rules had almost no test of their own.** `tests/test_chart_tools.py` (new) holds each on a made
  case (7-1018, nine tests). I broke the tools in 26 ways in a scratch copy, among
  them the seven that had passed the reader unseen: every one is caught.
- **S2, the sheets' sign could turn back in the tiles.** Truth 7-1017 reads every patch of every sheet from the
  built tiles, at both levels, by its own arithmetic: 32 patches on ten sheets in five regions, 97,266 cells, all at
  `above - d`. The reader's plant (Plymouth's Sound 1.6 m too deep) is found.
- **S3, no depth tile had a checksum.** Every record now holds its SHA-256 beside its bytes: the regions' 2,420, the
  corridors' and the world's. The audit's check (i) reads them all. A build stops at a tile of another region
  that is not its record's, in place of recording the damage. The two records that disagreed with the disk (the
  Downs' and Valletta's, each a tile two harbours share and both write) now give the file as it stands.
  **The game's own load still checks no depth tile.** The manifest is 682 kB for 478, and its load took 1.25 s
  for 1.01, once each on a busy machine.
- **S4, the heights' builder would not start with a heights tile lost.** It now reads the depth tiles alone.
- **S5, a tile of the land model lacking was passed over.** The ground tool now stops, and checks each model tile
  against the manifest's SHA-256.
- **S6, the ground derived twice.** Step 2b-ii's tool already refused a chart that held the ground, but it knew the
  ground by its height, and a tide table moved by two decimetres would have hidden it. Now the manifest lists the
  ground only where a build laid it, and the tool refuses a region that lists any. A file emptied of all its runs
  gives back the committed file, byte for byte, in two rounds. My first try did not: the chart without the
  ground is still cut to the file's river beds, so the tool now derives those first and says when the chart
  must be built again.
- **S7, laying the ground could lower land.** It takes the greater of the two. On this step's chart it lowered none of
  its 75,572 cells, the lists having been derived again on the raised fill.
- **S8, the guide for the next builder** (`docs/dev/ChartBlocks.md`) has the sounding's sign, `datum_above_sure`, the
  ground file, the checksums, and that a region rebuilt loses its heights. `Charts.md` says which copy of Bellin 1773
  gave the soundings: the full-size one, 12,319 by 7,823 pixels.
- **The first may, asked as a should:** the manifest is written beside and moved into its place at the build's end.

**What was run on this tree**, on Linux: `test_chart`, `test_chart_audit` with its full sweep, `test_chart_tools`,
`test_chart_waters`, `test_coast`, `test_heights` and `test_islands` whole, with their slow tests, 253 cases. 252
passed; one failed, `test_chart`'s region build that leaves the rest untouched, by this step's own rule: its
stand-in tiles carried the real tiles' records. They have their own now, and it passes. The chart's truths in
`test_known_truths`: 20 passed. No trial, passage or plan was sailed again, since no tile moved.

**The other mays.** Taken: `build_hash` covers the tide's table; a damaged old tile is written again; ground that lies in
no harbour patch stops the build; no entry of check (i) is ever allowed on the known list. `confirm_sea`'s
words were wrong in this report and not in the code (the lead's 22 December, 09:21): the report said that every
level must cover the square, where the code asks that some level cover it and none hold land. Mended above.

**Two things this report had not said** of how the ground is found:

- a body leaves out the patches of kind `sea` and not those of kind `depth`;
- a trim looks for high ground outside its polygon only within 200 cells of it, and another patch's ground counts as
  outside.

**Brest's mooring.** The audit reads a spot's depth at the point alone, and the point was a pool, so its line left
the known list with the river still dry about it. A check should hold it, and two now do: check (j)'s way up the
Penfeld passes the mooring, and truth 7-1011c holds the river at the mooring's depth for a cable either way.
No check asks the same of the other ports' spots, that the water there is no pool and is joined to the sea. I
propose that one with fault 184, whose track dries and was found by eye.

### The trunk taken in, and what the settlement changed (the lead's 22 December, 09:21)

3b0bed66 did not stage: the credits' last list had reached the trunk after 155cc207. The trunk at b416bed6 is merged
here. Three files conflicted, and the trunk's credits stand as the trunk has them.

| file | what was settled |
|---|---|
| `tools/build_charts.py` | Shom's entry: the trunk's citation, its DOI as the home and its note of where the date is read; this branch's `held` line kept. The manifest's head: the trunk's "shown in the credits tab of the game's harbour", with this branch's "the marks' ground, the tide's table" |
| `docs/references/licences/shown-and-carried.md` | the trunk's row for Shom's RAM; this branch's three rows (the Ordnance Survey's archive, IGN's sheets, RGE ALTI) after it |
| `data/charts/manifest.yaml` | written again by the tool. Against 3b0bed66 it differs in the head's words, TICON's and Shom's citations in their entries and in the attribution, Shom's home, and `build_hash` (0d88f8117a0331b2 → 478cc0a8f0bde5b3, since the tool's own bytes are in it). No tile's record moves |

`data/charts/heights/LICENCE.md` comes from the trunk without a conflict. This branch's five entries the trunk has not
(EPSG, the period's tide works, and the three above) are in the manifest and the attribution beside the trunk's.

**Channel-west was built again whole** on the merged tree: the ground, the depths, the seven pieces of heights. Every
depth tile, heights tile, coast line and ground cell is byte for byte 3b0bed66's, and the 24 waters are in their bands.
The merge touches no feature, override, port or tide file.

### The credits' follow-up taken in, and what the settlement changed (the lead's 22 December, 13:53)

The credits' follow-up (`claude/pkg-135-credits-follow`, 90db51ed) is merged on top of the readings' mends. Five files
conflicted. The credits' words stand as the follow-up has them, with this step's added.

| file | what was settled |
|---|---|
| `tools/build_charts.py` | the period charts' credit: the follow-up's text whole, and before it this step's sentence that names Collins, Bellin, Faden, White and Imray by work and year. The comment that three of the tides' sources were "with the owner" now says what he ruled, and where they are named |
| `docs/references/Charts.md` | this branch's rows (Shom's with the date of its last update, EPSG, the tides' period works); the follow-up's name for the period charts' row, "most of the features and overrides" |
| `docs/references/licences/shown-and-carried.md` | the table: this branch's three rows and the follow-up's two. **There were two lists of the sources whose terms do not grant the use, one from each branch: there is one now, the follow-up's,** which its test holds against the data. The rows here for eOceanic, Puertos del Estado, visitMyHarbour, bateaux.com, Ifremer, Figaro Nautisme and the Armorique park were in it already and are gone; the three on scans (the Internet Archive, its Collins, the Rumsey collection's Bellin) follow it, and no test reads those |
| `docs/references/licences/period-works.md` | both sides' paragraphs, and the credit quoted as it is now shown. Its counts are of the chart with this step's five new features: 1,968 for 1,963, and 151 for 149 that rest on a present-day page, 122 for 120 of them Wikipedia's (the church of Bas and the chapel of St Pol) |
| `data/charts/manifest.yaml` | written again by the tool |

**The tides' three sources have no entry in the manifest,** where I had said that they would. The follow-up names them to
a player on the credits tab and in the download's notice, with what their terms say, as sources that are *not* in the
manifest, and its tests hold those words. An entry would need a licence that none of them gives, would show each of them
twice, and would make the tab's words untrue.

**Channel-west was built again whole** on the merged tree: the ground, the depths, the seven pieces of heights. No depth
tile, heights tile, coast line or ground cell moves, and the 25 waters are in their bands. The manifest differs in four
places: `build_hash` (0de608a5f95defbe → 38c4e65f30afcc28, since the tool's own bytes and the words of three features are in
it), the period charts' name and credit, and the attribution that holds them. The follow-up rewords the sources
of three of the chart's features (the Needles' cliff light, the Casquets, the Wolf) and of one tidal stream, and moves no
figure of any.

**After that push (d6db3ae3) three things changed,** and channel-west was built again whole: the two lights' rocks taken out,
as two slow tests had failed on them; the Pierre Blanche given a head; and the English Castle her ground in the 3-second
grid (each told below). One tile of each depth level and one of each heights layer move, all at Bas, with the coast lines
there; `build_hash` is cb661f14c5826292 now.

### The two readings of this step, and what was mended (the lead's 22 December, 10:16, 10:42 and 10:48)

The lead gave the step to two readers at 3b0bed66. The one who plays failed it on **two musts, both in the channel
of Bas**, and passed every pin. The one who reads the tools passed it, with six findings. All are answered here, in
one new hash. Channel-west is built again whole; no other region's tile changes.

**First must: what was said of the channel of Bas was not what the chart does.** It is written again above ("The
channel of Bas, by the eye"), with how I came to be wrong.

*The names, old beside new.* No build of the trunk ever had either name: both came in with this step.

| | at 3b0bed66 and 8f17ec4b | now |
|---|---|---|
| `pierre-blanche-bas`, "the Pierre Blanche" | a mark at 48.7335 N 3.9703 W | a **rock** at 48.7293 N 3.9681 W, 494 m to the south |
| `roche-piguet`, "the Roche Piguet" | not there | a mark at 48.7335 N 3.9703 W, the old place |
| `grand-chateau-aux-anglois` | answered to "the Grand Château aux Anglois" and "Ti Saozon" | answers to "the English Castle" and "the Great English Castle" too (the reader's S5; features may now carry `also:`, read after every feature's own names) |

- *Files that held the old place:* `data/charts/features/channel-west.yaml` and its index, `data/ports/roscoff.yaml` (the
  eastern track and its notes), `docs/references/Charts.md`, this report, and `tests/test_chart_waters.py` (truths 7-1016
  and 7-1016b steered by it).
- *Orders and replies:* no scenario, book, captain, order, reply or other test names either rock. The lookout and the
  pilot name them from the features, and say the new names at the new places.
- *A saved game or a book of orders that names "the Pierre Blanche":* only one made on this branch between 3b0bed66
  and now can. A save keeps no chart: the world reads the chart's files again when it is loaded, and an order looks a
  mark up by its name when it runs. So such a rule works still, and means the southern rock from then on.

**Second must: the English Castle could be sailed over.** So could others. I swept every feature of the region whose
source has it above the highest tide against the ground of the chart. Rocks, ledges and drying heads are
ground to a keel by themselves, wherever the grid has them. **Fifteen islets, headlands, castles and towers were
not**, and thirteen now have their ground. The two lights have not (below).

| mark | the chart held at most, within its reach | what it has now |
|---|---|---|
| the English Castle, Bas | 6.4 m, under a tide of 9.3 | the land model's islet, 103 cells of half a second, 13.8 m over the tide |
| Annet, Scilly | under the tide | its two rises, 255 and 685 cells |
| Nornour, Scilly | under the tide | 48 cells; the mark moved 238 m onto it |
| Round Island, Scilly | under the tide | 259 cells |
| Peninnis Head, Scilly | under the tide | 995 cells |
| St Michael's Mount | under the tide | 13 cells of three seconds |
| Looe Island | under the tide | 15; the mark moved 325 m |
| the Île de Sein | under the tide | 6; the mark moved 354 m |
| the Île Vierge | under the tide | 6; the mark moved 391 m |
| the Sept Îles | under the tide | 57 in three islets; the mark moved 665 m |
| Béniguet | open water: the mark stands **6 km** off, by Quéménès | 56, the island at its own place; the mark is left (below) |
| the Bec de la Chèvre | under the tide | 147 |
| the castle of the Taureau, Morlaix | 3.6 m | a patch of land on its rock, a hundred metres square, 12 m (JUDGEMENT), the model having none |
| the Pierre Blanche, Bas (added after the lead's question of 14:38) | 6.1 m of water | a patch of land at Bellin's place, 70 m by 45, 10.5 m, a metre over the highest tide (JUDGEMENT) |
| **the Eddystone** | 10 m of water, and no rock under the tower | as before, on the known list |
| **the Longships** | 11 m of water, the same | the same |

- All but the Taureau, the Pierre Blanche and the two lights are the land model's own ground, found by the tool that found the drowned
  castles (`data/charts/ground/channel-west.yaml`). It now takes an islet outside every harbour too, in the region's coarser cells.
- **The Eddystone and the Longships are left as they were, and why.** They have stood on the audit's known list since
  package 32: "a ship may sail through the lighthouse". The model has neither rock. I made them ground in two ways, and
  took both out:
  - *Land in the grid, under each light.* It stops a ship, but to the planner land is land: the Eddystone lies 1.4 miles from
    Plymouth's own mark in from the sea, inside the three miles it keeps from a shore, and it sent every ship from Brest,
    Morlaix and the west round by the Lizard, 12 to 27 miles about. No test saw it; my table of 88 passages did.
  - *A rock to the keel by the light's own feature,* as an islet the grid lacks is one (`grid_lacks`, package 94). **It lost the
    owner's tender** (truth 7-200). The way east from Plymouth's outer mark passes about 110 m from the tower. The planner
    lets such a line by: it refuses a danger only where the line crosses it. The guard of a ship asleep and held by a
    model does not: "The Eddystone ahead by the chart, a mile and a half: the plan puts her about". She went about, her
    head S by E, and stood on so, past her plan's end, to 49° 34' N 4° 07' W, eighteen hours later. The merchant's trial
    of a day moved too: 1,400 lines for 1,354. An extent of 300 m for the reef cured neither. **I pushed this at b64a5dc3
    and d6db3ae3 and told the lead that no slow test had failed, when two had: I had not read the log again.**
  - *What the cure wants, after the gate:* the planner to give a charted danger the berth its own words promise ("a berth of a
    mile"), and the far guard to bring a ship back to her course when the danger is past. Then the rocks can go in.
  - Truth 7-1087b holds that a ship bound east from Plymouth meets nothing her guard would put her about for, and finds
    the rock when it is given back; 7-1087c holds the way from Brest to Plymouth to the straight one.
- **Béniguet's mark is not moved, and why.** Faden's "southernmost of the isles" is the isle that bears the name today,
  and the mark stands 6 km from it. I moved it and sailed the pinned days: gate 5c's merchant then fixes by it on
  another line, passes the mark of the Iroise at 1.5 miles by her account where the scenario's book wants less, and
  **casts no lead there**, a moment the scenario promises and a test holds. She misses by some 30 m. So the island has its
  ground, the mark waits till after the gate, and it stands on the known list with this reason (`g-drowned:beniguet`).
- **The check that was asked for** is in the audit, under (g): a mark whose source has it above the tide, with no ground
  above the highest tide within its reach, is found. Truth 7-1087 holds channel-west to it, Béniguet
  and the two lights excepted by name, and finds the Castle when it is drowned again.
- The check finds **five more in the western Mediterranean**, the other region whose land has its heights: Cape
  Falcon, Cape Palos, the Hormigas (Île Plane), the Linterna of Mers el-Kébir and Fort Navidad. They are on the known list,
  for that region's next build. The check asks nothing yet of the regions without heights.

**The reader's shoulds.**
- *S1:* 7-1016 and 7-1016b sail under plain sail or topsails now, and no longer under bare poles.
- *S2:* at Rochefort the razee, the 74 and the 64 lie 11, 7 and 5 m from where they lay; mended in step 4's section.
- *S3:* the prize's fault is wider than was told: mended above, with the fault of the days.
- *S4:* four changed assertions this section had not named are in "The tests", below.
- *S5:* the alias, above. *S6* and *S7* are the lead's, carried; the Taureau, which S7 names, is mended here.

**The tools' reader.**
- **A1, a river's soundings could be wrong unseen. Mended, and it found a real fault.** Truth 7-1017c reads every way's
  channel from the tiles at its own soundings, and finds the reader's plant (the Penfeld and the Aulne in fathoms
  for brasses). On its first run it failed: **the Cattewater's mouth stood at three fathoms over 461 cells where
  Collins sounds four and five.** Sutton Pool opens there, and the pool's bank had been laid over the river's channel. A bank
  is never laid in another way's channel now (truth 7-1014d), and 423 of the 461 cells had their four and five fathoms
  so. No other river had it. 7-1018j holds a sheet in one unit with a river in another. **The other 38 were left at
  dee76b69, and this said that the mouth was mended:** they lie where Sutton Pool's own channel crosses the river's, and
  the later in the file stood. The deeper stands now (the small hash after the cut, below).
- **A2, the tools' joining together was untested. Done whole.** `tests/test_chart_build.py` builds one small region from end
  to end from made grids: a patch, a river over sea and land, its banks, a raised fill, ground at both levels, a
  tile two harbours share and one that is another region's (7-1088), and derives its ground from the build without it
  (7-1089). It takes five seconds. I broke the tools again in the seventeen ways that had passed the
  reader, and one more. **This said that all eighteen were caught, and one was not:** another region's tiles taken back into
  the manifest unread, which the reader put in again and saw pass. My own breakage had been of the helper and not of the
  call. Truth 7-1019d catches it now (the small hash after the cut, below).
- **A3, booked:** the guide says that 7-1012 and 7-1013 stand over channel-west alone.
- **A4, the Dart: cut.** Her sounding was at hand: Imray's, already used for the harbour's fine patch in the next region
  (`overrides/channel-mid/dartmouth-torbay.yaml`), which a world on channel-west alone does not load. She is a fourteenth
  way, at the same soundings, and the twenty-fifth named water: 6.2 m to the pool off the town, where she dried 2.0 m.
  *What a player of a western Channel scenario met at Dartmouth before:* 1.7 m of water at the anchorage at the lowest
  tide, the pool off the town dry, and ground drying 2.0 m between them, so that a ship drawing ten feet took the
  ground at low water in the road the pilot gives, and wanted five metres of tide to go up to the pool. Now the
  anchorage has 8.3 m, the pool 6.0 and the way in 6.2.
- **A5, the one list:** the Archive's scan of Collins and the Rumsey scans of Bellin have their lines, with what rests on
  each. The game's credits name Collins, Bellin, Faden, White and Imray by name and year. EPSG's acknowledgement stands in
  the credits already.
- **A6:** the two marks name the encyclopaedia's articles and the days they were read; both positions were read again
  on 22 December and agree.
- *The mays.* Taken: 2, the rivers' widths are now said to be judgement in each file; 1, in part: "none is a quay's, a dock's
  or a base's" is now said less flatly. Left: 3 (`bed_mask` on a block of one row, which no build makes), 4, 5 and 6,
  which ask for more guards than this step should carry. `confirm_sea`'s words were mended before.

**MORLAIX, for the gate's page.** The quays of the town, six miles up the river, are shut in: the chart has
high ground across the river, 42 m of it where the quays should be, so no ship of any draught reaches them or leaves them at any
tide. Nothing in the game lies or goes there of itself: no scenario starts there, the traders of `lugger-roscoff`
bound to or from Morlaix (in nine worlds of twelve) lie at the anchorage in the river below, which is open at every
tide, and only a player who asks for the town's quays would meet it.

### The days sailed again with the readings' mends

Beside 3b0bed66's (8f17ec4b's are the same), on the trunk at 32f328a6 merged, which brings package 134's headland search.

| day | lines, 3b0bed66 → now | what moves |
|---|---|---|
| gate 5b's passage, gate 5c's merchant, gate 5c's cruise, gate 6a, truth 78's fake captain | 756, 3,155, 2,190, 2,102, 3,167: the same | nothing, to the last line |

**The passages, for carried fault 170.** Eighty-eight between eight western ports and two places at the edges, planned on
3b0bed66 before the headland search came, and on this hash with it: 32 refused both times, the same ones. No plan that
stands changes. Three refused ones do (Torbay and Dartmouth for Brest, Roscoff for Morlaix), each by one mark that moves
less than half a mile. Neither the search nor the readings' mends open any of them.

**Package 134's own cases on this chart.** The fifth, the frigate off the Lizard bound among the rocks of Béniguet, passes: one mark
and a way off the land. Two of the others were written with the marks of the chart before this one, and are
re-recorded, old beside new, in `tests/test_captains.py`. Off the Penmarks the search no longer went to and fro, the isle
of Sein being land, so a place that still does stands for what that case is about, found with the old search itself on
this chart; the first place is kept beside it. The way to Morlaix has its second mark by St Matthew's. With the old
search put back, three of the five fail.

**The shipped days with the world's business in them,** sailed as step 4's section has them (twelve
hours at seed 7), 3b0bed66 → now:

| scenario | lines | digest | what moves |
|---|---|---|---|
| `prize-home` | 879 | ab6cdec40eb0dab5 → aba6fd8ac62284b0 | one line: Looe Island is sighted at 25200 for 25320, two minutes sooner, her mark being on her islet now |
| `dispatches-falmouth` | 910 → 920 | 452b723f23aeec96 → eba3883a2bd07fe8 | Looe Island a minute sooner, at 4320 for 4380; so other bearings and another fix at 18480; so she is at her anchor in the Sound at 30162 for 30524, six minutes sooner, about 120 m from the old berth, with the same pilot; never over 944 m from her old track |
| `lugger-roscoff` | 116 | 3923b108f0f53dfe → c5e271870ca97dc8 | one line at the start: the lookout names the Pierre Blanche, "distant two miles: a danger", for a point of the land inshore; one of the world's traders is up to 687 m from her old track |
| `merchant-schooner-plymouth` | 140 | 880fb7b51cdeda1e → be49e4393f5fe2a8 | no line and nothing of hers; the French schooner `hirondelle` is up to 343 m from her old track |
| `merchant-ship`, `merchant-brig`, `merchant-cutter`, `smack-falmouth`, `the-channel-observed` | 164, 120, 117, 132, 41 | the same | nothing of the player's |

Truth 7-923's trials are under "The slow tests on the mended chart", below.

### The slow tests on the mended chart

By step 4's rule, for channel-west alone, on Linux, on 22 December. This table stands for the hash as it is named; the one
under "The slow tests", above, is of 3b0bed66.

| what was run | on which tree | outcome |
|---|---|---|
| the slow tests the rule chooses, first part, 394 cases, truth 7-923's 28 among them | the two lights' rocks out; before the head of the Pierre Blanche and the Castle's coarse cells | 390 passed, 4 expected failures |
| the rest, 170 cases | 9e43c637 | 170 passed |
| the pinned days' own tests, 22 | the head in; before the Castle's coarse cells | 22 passed, no digest moved from 3b0bed66's |
| the nine shipped days | the same; `lugger-roscoff`, which lies at Bas, on 9e43c637 as well | the table above |
| the chart's files, `test_ports`, `test_places`, `test_captains` and the credits' whole, their slow tests and the audit's full sweep with them, 426 cases | 9e43c637 | 423 passed; three failed by a helper's name, below |
| `test_chart_waters` whole, 56 | 10058c32 | passed |
| the 15 pace tests, alone on the machine | 9e43c637 | 14 passed; 7-159 read 491 ticks a second for its floor of 500 |

- **Truth 7-923's trials:** all 28 are 3b0bed66's, line for line.
- **7-159, the pace with a convoy of six.** Timed again by itself, turn about with the trunk's tree: this one 550, 547 and 553
  ticks a second, the trunk 560, 555 and 531. The test passes run alone. The low reading came late in a run of fifteen in
  one process, and is not the chart's.
- **The three that failed by a name:** 7-1014, 7-1014c and 7-1014d, on 9e43c637 alone. A new helper in the same file had
  taken their helper's name. It has its own at 10058c32.
- **The run before these** was on b64a5dc3, with the two rocks in: 206 passed and two failed, truth 7-200 and the merchant's
  trial of a day, told under the second must. It was stopped there and begun again on the mended chart.
- **Where two trees differ,** they differ at Bas: a head of sixteen fine cells in open water, and three coarse cells inside
  the fine grid, which no ship's keel reads there.
- **Left out:** every other slow test, by the rule, and everything on Windows, which the one whole run gives.

### Every figure moved in `tests/test_heights.py` and `tests/test_chart_audit.py`, old beside new

Neither reader passed these by name (the lead's 22 December, 10:48). "Trunk" is b416bed6; "3b0bed66" is the hash both
readers had, whose figures 8f17ec4b kept; "now" is this hash. A figure the readings' mends did not move is one figure
for the two.

**`test_chart_audit.py`:** no figure is changed. The known list's own test now refuses an entry of check (i); the made chart of
(g) says that its region has no heights; truth 7-1009 is new with step 4 and reads every depth tile since 3b0bed66. The
list itself, `tools/audit_chart_known.yaml`: 120 entries on the trunk, 117 at 3b0bed66, 125 now. Four of the trunk's are gone:
`a-unowned:channel-west:north-east`, `b-coast:channel-west@180064_-19008`, `f-depth:brest:mooring`, and Peninnis Head, a mark
that stood in water. Nine are new: `f-shallow:morlaix` (step 4) and the eight drowned marks above.

**`test_heights.py`:**

| truth, what is counted | trunk | 3b0bed66 | now |
|---|---|---|---|
| 7-969, the bytes of the coarse layer | 4,106,681 | 4,123,029 | 4,123,680 |
| 7-969, its land cells held | 3,374,741 | 3,392,353 | 3,392,661 |
| 7-970, the bytes of the ports' layer | 2,206,067 | 2,247,375 | 2,248,468 |
| 7-970 and 7-974, falmouth's samples held | 652,844 | 656,719 | the same |
| 7-970 and 7-974, plymouth's samples held | 227,700 | 234,234 | the same |
| 7-970 and 7-974, brest's samples held | 420,981 | 430,540 | the same |
| 7-970 and 7-974, st-marys's samples held | 16,087 | 20,625 | 21,123 |
| 7-970 and 7-974, roscoff's samples held | 498,387 | 513,016 | 513,054 |
| 7-970 and 7-974, dartmouth's samples held | 305,415 | 308,827 | the same |
| 7-971, Île Longue's sheds taken off its heights (samples, lowered, highest before and after, most lowered) | not there | 4,081, 733, 40.7, 38.9, 12.8 m | the same |
| 7-975, Menez Hom's band of its source's figure | 297.0 to 363.0 m | 296.5 to 362.4 | the same |
| 7-1002, thirty-one named heads and two bounds on a spike, new with 2b-i | not there | 31; 10 and 20 m | the same |

**7-976, the works by value** (samples and their mean, metres). The ring about each work is read to 60″ since 2b-i, where it was 15″,
so every ring's count grew, Cartagena's four with nothing else of theirs moved.

| work | trunk | 3b0bed66 | now |
|---|---|---|---|
| escombreras-tanks | area 6,643 at 53.253; ring 4,516 at 103.775; without it 53.841 | area 6,643 at 53.253; ring 19,805 at 102.311; without it 53.841 | the same |
| escombreras-west-block | area 210 at 5.716; ring 1,604 at 33.955; without it 7.685 | area 210 at 5.716; ring 10,972 at 96.517; without it 7.685 | the same |
| cartagena-town-roofs | area 6,716 at 11.838; ring 4,081 at 38.681; except 1,286 at 20.446; without it 13.09 | area 6,716 at 11.838; ring 24,678 at 74.408; except 1,286 at 20.446; without it 13.09 | the same |
| cartagena-north-roofs | area 6,820 at 13.323; ring 2,571 at 26.578; without it 14.412 | area 6,820 at 13.323; ring 18,373 at 63.09; without it 14.412 | the same |
| falmouth-docks | area 793 at 23.289; ring 1,010 at 37.101; except 77 at 26.808; without it 23.866 | area 1,321 at 23.468; ring 14,108 at 42.545; except 473 at 39.591; without it 23.844 | the same |
| plymouth-town-roofs | area 19,073 at 37.566; ring 6,299 at 48.84; without it 37.973 | area 19,261 at 37.365; ring 31,951 at 51.86; without it 37.78 | the same |
| royal-william-yard | area 2 at 7.05; ring 75 at 14.213; without it 7.65 | area 223 at 13.958; ring 5,122 at 49.111; without it 15.91 | the same |
| cattewater-east-works | area 16,040 at 27.686; ring 7,344 at 43.049; without it 28.446 | area 15,828 at 28.26; ring 40,419 at 57.03; without it 29.052 | the same |
| brest-town-roofs | area 33,691 at 67.499; ring 4,874 at 51.508; except 7,766 at 37.435; without it 68.235 | area 33,130 at 68.516; ring 27,527 at 64.431; except 8,474 at 38.798; without it 69.261 | the same |
| ile-longue-base | not there | area 739 at 25.325; ring 4,778 at 31.639; without it 27.045 | the same |
| bloscon-terminal | area 63 at 17.34; ring 518 at 22.646; without it 17.354 | area 209 at 17.789; ring 6,222 at 25.197; without it 18.208 | area 209 at 17.789; ring 6,246 at 25.162; without it 18.208 |

**7-977, the heights' tiles** (samples held and their mean, metres): 60 of 81 have moved since the trunk, 13 of them in this hash. It is a
tripwire for a rebuild and no pin, by its own words.

| tile | trunk | 3b0bed66 | now |
|---|---|---|---|
| 1s/173664_-16192 | 65,837 at 56.04 | 66,912 at 55.6 | the same |
| 1s/173664_-16704 | 111,869 at 54.49 | 116,931 at 53.66 | the same |
| 1s/173664_-17216 | 68,242 at 48.41 | 69,767 at 47.83 | the same |
| 1s/174176_-16192 | 38,009 at 66.4 | 37,919 at 67.0 | the same |
| 1s/174176_-16704 | 68,209 at 60.29 | 69,998 at 60.8 | the same |
| 1s/174176_-17216 | 67,433 at 72.54 | 67,520 at 72.47 | the same |
| 1s/174176_-17728 | 1,366 at 38.62 | 1,477 at 37.26 | the same |
| 1s/174688_-14144 | 194,053 at 71.18 | 195,139 at 70.9 | the same |
| 1s/174688_-14656 | 207,922 at 67.51 | 208,638 at 67.33 | the same |
| 1s/175200_-13632 | 3,178 at 74.98 | 3,184 at 74.86 | the same |
| 1s/175200_-14144 | 33,261 at 59.99 | 34,591 at 58.38 | 34,605 at 58.36 |
| 1s/175200_-14656 | 49,473 at 31.64 | 60,964 at 28.51 | 60,988 at 28.5 |
| 1s/179296_-22848 | 8,303 at 26.57 | 10,527 at 25.13 | 10,755 at 25.11 |
| 1s/179296_-23360 | 364 at 16.91 | 837 at 14.78 | 1,042 at 14.19 |
| 1s/179808_-18240 | 1,307 at 30.17 | 1,410 at 28.49 | the same |
| 1s/179808_-18752 | 118,489 at 77.57 | 118,902 at 77.38 | the same |
| 1s/179808_-22848 | 6,278 at 20.34 | 7,578 at 19.01 | 7,643 at 19.04 |
| 1s/179808_-23360 | 1,142 at 17.63 | 1,683 at 17.31 | the same |
| 1s/180320_-17728 | 9,504 at 79.12 | 9,593 at 78.52 | the same |
| 1s/180320_-18240 | 92,956 at 47.74 | 94,880 at 47.47 | the same |
| 1s/180320_-18752 | 239,705 at 93.51 | 241,461 at 93.14 | the same |
| 1s/180832_-13120 | 76,969 at 105.08 | 77,605 at 104.42 | the same |
| 1s/180832_-14656 | 20,275 at 59.79 | 20,347 at 59.68 | the same |
| 1s/180832_-15168 | 57,188 at 57.82 | 60,218 at 56.1 | the same |
| 1s/180832_-15680 | 28,399 at 61.32 | 28,982 at 60.41 | the same |
| 1s/180832_-18240 | 70,102 at 51.95 | 69,692 at 52.31 | the same |
| 1s/181344_-12608 | 2,990 at 46.18 | 3,188 at 45.77 | the same |
| 1s/181344_-13120 | 185,245 at 75.95 | 187,738 at 75.15 | the same |
| 1s/181344_-13632 | 25,427 at 68.06 | 25,512 at 67.97 | the same |
| 1s/181344_-15168 | 74,337 at 54.89 | 77,082 at 53.79 | the same |
| 1s/181344_-15680 | 34,488 at 48.04 | 34,592 at 48.46 | the same |
| 2/172128_-15168 | 147,429 at 122.42 | 147,441 at 122.41 | the same |
| 2/172128_-16704 | 79,061 at 76.03 | 79,844 at 75.47 | 79,991 at 75.48 |
| 2/172128_-18240 | 4,074 at 55.5 | 4,140 at 54.99 | 4,146 at 54.92 |
| 2/173664_-13632 | 262,132 at 166.38 | 262,140 at 166.37 | the same |
| 2/173664_-15168 | 257,530 at 131.93 | 258,326 at 131.57 | the same |
| 2/173664_-16704 | 195,606 at 67.11 | 200,307 at 65.86 | 200,313 at 65.86 |
| 2/173664_-18240 | 41,560 at 56.6 | 42,549 at 55.63 | 42,605 at 55.57 |
| 2/173664_-19776 | 1,738 at 27.37 | 1,963 at 26.4 | the same |
| 2/175200_-12096 | 87,525 at 64.19 | 88,868 at 63.47 | the same |
| 2/175200_-13632 | 51,220 at 76.64 | 52,014 at 75.74 | 52,071 at 75.69 |
| 2/175200_-15168 | 12,011 at 39.21 | 14,313 at 35.12 | 14,321 at 35.1 |
| 2/175200_-16704 | 162 at 16.93 | 477 at 13.47 | the same |
| 2/178272_-22848 | 918 at 26.58 | 1,086 at 24.72 | the same |
| 2/178272_-24384 | 44 at 16.02 | 105 at 14.01 | the same |
| 2/179808_-13632 | 39,182 at 98.77 | 39,595 at 97.88 | the same |
| 2/179808_-15168 | 46,250 at 72.92 | 46,604 at 72.48 | the same |
| 2/179808_-16704 | 18,263 at 81.57 | 18,351 at 81.24 | 18,366 at 81.19 |
| 2/179808_-18240 | 79,732 at 79.21 | 80,079 at 78.94 | the same |
| 2/179808_-19776 | 141,197 at 87.93 | 141,727 at 87.66 | 141,740 at 87.65 |
| 2/179808_-21312 | 36,604 at 120.9 | 36,838 at 120.23 | the same |
| 2/179808_-22848 | 701 at 20.02 | 854 at 18.63 | the same |
| 2/179808_-24384 | 134 at 17.14 | 194 at 16.77 | the same |
| 2/181344_-12096 | 64,799 at 104.75 | 65,116 at 104.28 | the same |
| 2/181344_-13632 | 206,999 at 104.5 | 208,888 at 103.63 | the same |
| 2/181344_-15168 | 259,806 at 248.87 | 259,987 at 248.7 | the same |
| 2/181344_-16704 | 256,974 at 147.69 | 257,081 at 147.63 | the same |
| 2/181344_-18240 | 139,239 at 118.8 | 139,503 at 118.62 | the same |
| 2/181344_-19776 | 4,778 at 45.39 | 4,831 at 45.11 | the same |
| 2/182880_-16704 | 96,582 at 145.16 | 96,641 at 145.08 | the same |

**7-1000, the marks' ground**, by entry (cells). The first 12 are 2b-i's and 2b-ii's as both readers had them, unmoved; the
others are the second must's (three seconds to the cell where it is said).

| entry | cells |
|---|---|
| pendennis-headland, drakes-island, the-garrison, brest-chateau, brest-naval-port-trim, brest-quays-trim, brest-st-marc-trim, crow-bar-trim, ile-longue, roscoff-shore, falmouth-shore, plymouth-shore | 1,828, 203, 2,933, 1,397, 13,770, 1,208, 3,316, 336, 3,184, 12,161, 16,035, 19,201 |
| grand-chateau-aux-anglois | 103 |
| grand-chateau-aux-anglois-far, the same castle from afar | 3 at three seconds |
| annet | 255 |
| annet-head | 685 |
| nornour | 48 |
| round-island-scilly | 259 |
| peninnis-head | 995 |
| st-michaels-mount | 13 at three seconds |
| looe-island | 15 at three seconds |
| ile-de-sein | 6 at three seconds |
| ile-vierge | 6 at three seconds |
| sept-iles | 34 at three seconds |
| sept-iles-west | 18 at three seconds |
| sept-iles-north | 5 at three seconds |
| beniguet | 56 at three seconds |
| bec-de-la-chevre | 147 at three seconds |

### Left, each with what it wants

- **Real water that stands as dry land.** By the land model about 61,000 cells in Falmouth's patch, 58,000
  in Plymouth's, 39,000 in Brest's and 11,000 each in Roscoff's and Scilly's lie under the highest tide,
  and the chart has them over it: GEBCO's half-kilometre land lying over creeks and shores. Most is older
  than step 4 (2b-i had 67,000, 61,000, 26,000, 4,000 and 6,000). None of the named waters is shut by it. It
  wants a rule after the gate: no harbour cell the model has under the highest tide stands over it.
- **The harbours' ground in the 3-second grid,** one rule in the build: a coarse cell in a harbour's patch takes the ground of
  the fine cells under it, land or water. Two faults are one there. Twelve marks are low or gone from afar (the table under
  the channel of Bas). And the rivers are filled: they are cut in the fine grid alone, the old hill stands 10 to 14 m in
  the coarse one, and the heights, whose land model has the river under the tide, hold their floor there, 6.1 or 6.2 m,
  where the banks dry 1.6 m and cover. Far cells that hold a height over fine ground under the highest tide: Falmouth 268
  (the Truro river 108, the Helford 52, the Percuil 51, the Penryn 28), Plymouth 218 (the Lynher 99, the Laira 66, the
  Cattewater 25, Sutton Pool 14, Mill Bay 6), Brest 55, Scilly 40, Roscoff 29. The view's reader found them (the lead's
  22 December, 18:45).
- **The drowned hills round Brest and in the Scillies** (above), by the same tool.
- **Low drowned ground**, under five metres over the tide: a sheet for each.
- **The six names at Bas**: a better sheet.
- **The Eddystone and the Longships as rocks**: the planner to keep its berth off a danger, and the far guard to bring a ship
  back to her course; then the lights' own ground, with truth 7-200 and the merchant's trial sailed on it.
- **Béniguet's mark**, 6 km from its island: its move, with gate 5c's merchant, 6a and gate 5b's days re-recorded, and the
  cast at the Iroise brought back by the scenario's own book. The lead's ruling (22 December, 13:58): left where it is, and
  moved after the gate together with the test that holds gate 5c's merchant to it.
- **The Dart above the pool**: the grid's own river, three metres and four to 50.36 N, and shut beyond.

### The small hash after the cut: the tools' reader's findings on dee76b69 (the lead's 22 December, 18:48)

The tools' reader passed dee76b69 with three shoulds and five mays, no must.

| finding | what is done |
|---|---|
| B1, another region's damaged tile could be recorded as sound unseen by any test | truth 7-1019d: a kept region's tile, and a corridor's, that is not its record stops the build, and the last manifest stands |
| the tools' reader's S1 (on 3975737a), the check's gathering of the other regions' features was held by no test | truth 7-1090b goes through the block's own check, with a second region beside it |
| the same reader's S2, the check looked one way: a new block's feature whose own name another region's feature goes by was let in | it looks both ways, as the guide says; two other regions' clash is theirs |
| the same reader's mays | *all three taken:* modern names are compared in the truth; the four marks' entries say that their bearings are this package's own; Morlaix's mooring says that its figure is the period's and the chart has a hill there |
| B2, `also` has no test, and a name another feature has is passed over in silence | truth 7-1090: the English Castle is found by her other names, and another feature's own name is never taken. The block's check refuses an `also` that is another feature's, in any region (`names_taken`, truth 7-1090b), and the guide says so |
| B3, figures not old beside new | the land counted in each harbour's patch (7-1012): Scilly 172,725 → 174,831, by Annet, Nornour, Round Island and Peninnis Head; Roscoff 426,801 → 426,897, by the English Castle's 80 cells and the Pierre Blanche's 16. The marks' table has its 28th entry |
| may 1, 38 cells of the Cattewater at 4.7 m where the river is sounded 8.3 | where two channels cross the deeper stands, whichever is laid first (truth 7-1014e) |
| may 2, the 45 m opening does nothing on the 3-second grid | the tool's words say so |
| may 4, a modern name resting on a list not named | the Roche Piguet's says now what it rests on: a caption told by a search, the dossier not opened |
| the play reader's S1, the last turn made by a rock that is under water, and no directions for the road west | the turn by the English Castle on 040, and the road west by the same marks, both sailed in truths 7-1016 and 7-1016d ("The channel of Bas, by the eye") |
| the play reader's F1 (on 5b38584c), the directions are true bearings and the ship answers by her compass | both given, and said which is which; the ship asked in truth 7-1016e, and in 7-1016f at two other seeds by the error her compass shows on a line of two marks. The Castle 088 → 087 and the Pierre Blanche 110 → 109, the middle of what serves. The four marks' words say "true" |
| the play reader's F2, out of sight the English Castle refused in other words by that name than by the chart's | one refusal by any of her names (truth 7-1092; `mark_in_sight`, `freesail/orders/navigation.py`). *Left:* "The Grand Château aux Anglois are not in sight", the verb taken from the name's last letter, older |
| the play reader's S3, two pilots' words that are not true of this chart | Brest's says that a ship of the line takes the mud in the Penfeld at low water of the springs and lies better in the bay, and that stays: it is what Bellin sounds. Morlaix's no longer sends the coasters up to the town: on this chart the river's bed ends near 48.61 N, close on two miles below the quays, which stand on forty metres of hill. The old words come back when Morlaix's step cuts the river |
| the play reader's S2 and S4, Morlaix's outer road without a feature and Dartmouth's tight anchorage | left, by the lead's word: with Morlaix's step, and with the harbours' |
| the play reader's S1 (the fourth reading, on 3975737a), the first bearing of the road west carries a 74 close under the Roche Piguet | 272 true and 274 as asked, for 270 and 272; truth 7-1016h, by a slack helm. The Isle Verte's words on the chart give the true one. Neither pilot gives a figure |
| the play reader's mays on it | *taken:* Morlaix's file said that no boat reaches the quays, and the game's boat does. *Left:* "three leagues up", which are Faden's words for a way the chart has at two, and come true or not when the river is cut; the English Castle without her capitals when a fix is refused at night, as every mark is; and "are not in sight" |
| mays 3 and 5 | left: `--no-ground` laying coarse ground, an islet sought in one tile, and `bed_mask` on a block of one row |

**What the 38 cells move.** Measured before it was built, over every river of the region: 38 cells of half a second at
50.3627 to 50.3633 N, 4.1319 to 4.1334 W, and two of three seconds, all water before and after. Built, those forty and no other moved, from 4.7 m to
8.3. No height, no coast line, no ground cell and no pinned figure moves with them; the land counted at Plymouth is the
same, and the 25 waters are in their bands.

**Three pinned logs move, by words alone.** Brest's pilot says all his words into the log as he comes aboard, so the play
reader's S3 moves one line of each. Each day was sailed with the old words and the new and every line compared: his line
parts (`port.pilot_words`), and every other line, tick and count is the same, and the merchant's end with them. Sailed on
the trunk as cut (a945f8c2) and on this hash merged with it.

| pin | tick, of lines | old → new |
|---|---|---|
| gate 5c's merchant passage | 96540, of 3,157 | 0c86f0aabf9ab6f5 → 3238f4ed0f59a9d2 |
| gate 6a's intent | 108480, of 2,104 | bcfb79de47bfac94 → df452077bf7d1012 |
| truth 78 | 96540, of 3,169 | 0254322926022acf → 5ab38507d792a633 |


*Run on it, merged with the trunk as cut (3975737a) and again with the two readers' shoulds on top (23 December), on Linux:*
the chart's files, `test_ports`, `test_places`, `test_captains`, `test_reckoning`, `test_orders`, `test_lookout` and the
credits' whole with their slow tests and the audit's full sweep, 1,456 passed and then 1,458; the 22 tests of the pinned days
with truth 7-200 and the merchant's trial of a day, 24 passed both times, the three logs above at the same figures; and the
two shipped days that come into Plymouth, `dispatches-falmouth` and `merchant-schooner-plymouth`, the same byte for byte as
on the trunk as cut. The words of the marks at Bas moved the build's hash and nothing else: every tile, height and coast
line is the same byte for byte.

Each breakage was put in again, one at a time, in a copy: the later channel standing, the regions' tiles unread, the
corridors', `also` not looked up, `also` before the features' own names, a clash let by. Each truth fails on its own.
So do the later ones: her other names not tried in the refusal, or marks offered for her by the words said (7-1092); the
figures first written, asked of the ship, going east and going west (7-1016e); no error taken from the line, or seed 7's
kept at every seed (7-1016f); a line three degrees out (7-1016g); the first bearing of the road west as it was
(7-1016h); the block's own region alone compared, the check looking one way, and modern names left out (7-1090b).

## Fault 179's measure: the tide's reserved figures beside open ones (22 December 2026)

**Nothing of this is built, and nothing is to be.** The owner keeps the sources as they are, cited, and will resolve
them if the game is ever sold. This is the plan for that day (the lead's 22 December, 09:54).

**How an open level is worked.** Each gauge's own open record (TICON-4, CC BY 4.0: forty constituents) is predicted
hourly over nineteen years with the moon's node; the lowest hour, under the mean, is the mean level above the lowest
tide. Tried first on Shom's open levels: 23 tidal French gauges differ by −0.68 to +0.07 m (median −0.20), 13
Mediterranean by −0.34 to −0.19. So where Shom gives a level, keep it. The 22 below agree far better.

| gauge | held | open | gauge | held | open |
|---|---|---|---|---|---|
| Newlyn | 3.00 m | 2.98 | Málaga | 0.43 | 0.40 |
| Devonport | 3.20 | 3.25 | Motril | 0.39 | 0.37 |
| St Mary's | 3.20 | 3.04 | Almería | 0.29 | 0.27 |
| Huelva | 1.96 | 1.89 | Melilla | 0.33 | 0.31 |
| Bonanza | 1.54 | 1.48 | Ibiza | 0.17 | 0.17 |
| Arrecife | 1.60 | 1.53 | Formentera | 0.16 | 0.18 |
| Cabras | 1.53 | 1.47 | Palma | 0.16 | 0.19 |
| Las Palmas | 1.44 | 1.37 | Alcúdia | 0.19 | 0.20 |
| Tenerife | 1.37 | 1.32 | Mahón | 0.20 | 0.23 |
| La Palma | 1.26 | 1.20 | Barcelona | 0.21 | 0.20 |
| Gomera | 1.18 | 1.12 | La Estaca | 1.17 | 1.11 |

The Cadiz patch's low water over the lowest tide: 0.40 held, 0.41 by TICON's own Cadiz gauge.

**What would move in play.** 32 of the 124 ports with a level, by 2 cm or more, and 13 by 5 cm or more; the most is St
Mary's, 16 cm less water at every state of the tide. GEBCO's fill is raised by a level blended from every gauge within
400 nautical miles, so it moves by over 5 cm in parts of channel-west (14% of it), portugal (9%), strait (12%) and
morocco-sallee (5%), and in all of madeira, canaries, salvages, morocco-mogador and morocco-noun. It is a rebuild of the
chart and its heights, with the pinned days read again.

**What holds a reserved figure:** `data/tides/constituents.yaml`; `data/charts/overrides/portugal/cadiz-bay.yaml`; the
notes of seven port files (Barcelona, Tarragona, Valencia, Cadiz, Cabras, Santa Cruz de Tenerife, Alicante);
`docs/references/Tides.md` and `Charts.md`; `docs/design/Tides1805.md`; `test_tide`'s Santa Cruz, and the truths that read
a height of tide at those ports. **Built from one:** the fill's raise, the heights' raise, the highest tide (the floor
of the held ground) and the ways' banks.

**The seven streams** (`data/tides/streams.yaml`, by eOceanic's summaries): Falmouth's entrance 1.0 knot, the Manacles 1.2,
Falmouth's approaches 0.7, the Lizard 2.3, the Start 3.0, Scilly and the Land's End 1.8, Scilly 1.2. Imray 1874, p. 114,
gives the Start three knots, the same. For the other six the period's books I have read give the set and the hours and no
rate. The open source to try is Shom's atlas of streams (Licence Ouverte 2.0), not read yet.

**Is any single figure the better one, and not only the freer?** I would name none. Only St Mary's differs by enough to
matter, and I cannot say which is right: the open figure takes the chart's datum there to be the lowest tide, and no
source read says so.

## The staging of the owner's walk with the tender (truth 7-200; the lead's ruling of 23 December 2026, 12:46)

A commit of its own, before Dartmouth's. No tile moves, and no assertion of the walk is touched, added or taken away: one thing changes, where the
director puts the French lugger that the tender passes on her way home.

| | the lugger is put | her beat | its farthest point from the tender's track | she is passed at |
|---|---|---|---|---|
| before | at 50 09 N 3 44 W | "patrolling off 50 08 N 3 42 W within 3 miles" | 5.7 miles | 4.0 miles |
| now | at 50 08.5 N 3 43 W | "patrolling off 50 08.5 N 3 42 W within 1 mile" | 3.2 miles | 1.6 miles |

**What the walk protects:** that the tender's lookout makes the lugger out by name of rig, that she is not fought, and that she stands in the tender's
log and not in the player's.

**Why it wanted mending.** A lookout makes out a rig at four miles (`ships.RIG_MADE_OUT_NM`) and no farther. The lugger beats round four
marks while the tender goes by, so how far off she is passed is a matter of the minute; and the old beat reached 5.7 miles from the
tender's track. She was passed at 4.0, on the very edge. With Dartmouth's step in, the tender is six minutes later on the road, passes
her at 4.7, and sees "a sail" and no more.

**How near to chance it is now.** No point of the new beat is over 3.2 miles from the tender's track, so she is made out wherever on it the
tender finds her by daylight. Tried: the lugger put at the place above, and at the north, the east, the south and the west of her beat, on this
chart and on Dartmouth's. The whole walk passes all ten times; she is made out by rig at 3.8 to 4.0 miles and passed at 1.4 to 2.5, still beating to
and fro.

**A line added after its first reading: she is not fought.** The walk was said to protect that, and nothing in it asked. The view's reader had the
tender fire seven rounds at the lugger as she passed, none hitting, and the walk went through. It asks now that neither ship has a far round
on her and that neither has struck. The same planted again here (seven rounds, from 1.6 to 2 miles): the walk fails at the new line, and with
that line out it passes.

*What keeps the peace in it:* the lugger has no captain, and the tender's leaves the ship to the seated script, which orders no fight. By the game's
rules she would not be fought either: she shows no colours, and is passed beyond the mile at which a cruiser engages. The reader notes that a rules
captain would rather have closed her to make her out; that is a different walk, and nothing is built for it. By the reader's own trial, the
lugger's beat slid against the tender's day by up to four hours each way, the old staging loses her in 26 of 161, the first at three minutes, and
this one in none.

**And why she is not fought, after both its readers.** The play's reader gave the lugger a captain, and she chased from seven miles and took the
tender; so the line alone proved little. The test asks now that she has none, that she is beating round her four marks still at the end, and that
neither ship has struck or is a prize; and it asks for rounds and hits by name, since a hull put to sleep unhurt has a record of noughts.

| planted | the walk before these lines | now |
|---|---|---|
| nothing | passes | passes |
| the tender fires seven rounds at her, none hitting | passed at e39aa900, failed at 5398beb7 | fails, at the rounds |
| the lugger given a captain | the tender is taken, and not home in 18 hours | the same |
| the lugger given a captain, and the tender the part of a cruiser | passed, chase and all (the reader's) | fails, at the captain |

The reader sailed the way home 65 times, old staging beside new: by day the lugger is made out in every one of the new, at 1.28 to 3.14 miles. By
night she is passed unseen, on either. The old staging had held one thing more by chance, that a rig is made out at four miles and no
less; `test_ships` holds it now, a brig at 3.9 miles and at 4.1. *Left to the owner (carried fault 321):* the tender sails by a merchantman's
doctrine, and would yield to a lugger without a shot.

## Carried fault 184: St Malo's track, and every port's berths joined to the sea (22 December 2026)

A step of its own, after 2b-ii. No tile moves.

### St Malo

Her track ran from the road over Cézembre itself, on ground that dries 8.7 m, so the game's guard let no ship in or
out: of 127 ports she was the one whose own track crossed the land. The audit's known list held her shut for a reason
that was wrong: "The only way the grid's water allows is ... the Décollées". It allows the Grande Porte, on this chart
and on the trunk's before it.

| leg, coming in | least depth at the datum | a cable to either side |
|---|---|---|
| from the sea at 48°44.50′N 2°15.00′W to the bay of La Fresnaye | 7.5 m | 6.2 m |
| from the bay to 48°41.10′N 2°06.90′W | 5.8 m | 5.2 m |
| to 48°40.37′N 2°06.11′W, the Jardin to larboard | 8.2 m | 7.5 m |
| to 48°39.80′N 2°04.28′W | 6.2 m | 1.4 m |
| to 48°38.99′N 2°02.93′W | 7.8 m | 0.4 m |
| to the road, in the channel's middle | 9.0 m | 5.8 m |

By Faden 1793, p. 40 (the Grande Porte "when you come from the west, or from Cape de Frehel", the beacon of the Jardin
"which you leave on the larboard side") and White 1835, p. 85: "The only navigable channels into St. Malo at low water are
those of La Grande and La Petite Porte." It is a narrow way: a ship a cable off her line off the Jardin and Cézembre has little
water at the lowest tide. Her three entries leave the known list.

**The first track did not open her, and it was a reader who said so.** Named as bdb0f25e, it laid the channel in `from_sea` and
never named her outer road, the bay of La Fresnaye. The planner adds a port's outer road at the end of any way in that names none,
and laid the bay after her anchor, nine miles back across the land. Nobody sails that leg (a far ship rode at her anchor 72 hours and
never took it up), but the guard at a ship's making reads the whole plan: **none could be made bound for St Malo.** The audit and 7-1085
read the way in cut at her anchor, and were content.

It was worse than the refusals. A captain bound for her, sailed for the first time after that reading, went in on the ebb without
waiting; the pilot would not take the conn ("bring her to the station first, the bay of La Fresnaye"); and she took the ground
again and again for seven hours.

*The bay is her outer road rightly:* ships are bound there "either to wait for the tide to go up to St. Malo, or to take a pilot"
(Faden, p. 41). So the track has the form that Brest's and Lisbon's have: `from_sea` ends at the bay, where the tide is waited for, and the
channel's marks stand in `in`, along which the pilot conns. Naming the bay between the old track's first two marks also lets the ships
be made, but the pilot refuses still. The first mark is moved four minutes west, to 2°15′ W: from 2°11′ a passage up from the
north-east was laid round Guernsey, 262 miles from Portland for 97 now.

**The road itself was in the wrong place, and moves.** Of the first two captains sailed into it, one lay with her anchor on the strand under the
town, on ground that dries 1.9 m, 465 m beyond the anchorage, and took the ground at each low water. The pilot had named the berth in good time; the
anchoring took seven minutes more, and she carried two knots of way across the river. The road stood 150 m short of that strand, on the line
she came in by, and where it stood even a merchant brig's swinging circle lay over the sand. (Carried fault 134 had it on its list: off the patch of its own sounding.)

| | before (package 111) | now |
|---|---|---|
| the anchorage | 48.64532 N 2.03813 W | 48.64532 N 2.04358 W, 400 m to the west, in the middle of the channel |
| the water at the datum, and at low water of springs | 8.3 m; 9.8 m, 5.4 fathoms | 9.8 m; 11.3 m, 6.2 fathoms |
| the depth the file gives | 4½ (Bellin's brasses, by his anchor) | 6 fathoms |
| under a merchant brig's keel, all round her circle, at the lowest of the tide | she touches, by 1.1 m | 3.3 m |
| a frigate's; a 74's | they touch, by 3.0 and 5.2 m | 2.2 m; 0.3 m |
| the last mark of her track | the chart's mark of the road, in 4.1 m at the edge of the strand | the channel, half a mile short of the anchorage, and then the anchorage |

*By what sources:* Faden, p. 40: "under the city, where you cast anchor in 6 or 7 fathoms water". White, p. 86: the best anchorage is between the
Brutart, the Pierres de Rance and the town, "Grande Conchee in sight to the westward of Petite Baie Fort, and Fort Royal appearing between Grande
Baie Island and the Garrison of St. Malo : here you will never have less water than 30 feet." Both his marks hold from the new place: the Conchée bears north,
25 degrees to the west of the Petit Bé, and the Fort Royal shows 1 to 3 degrees clear of the town's corner. From the old place the fort stood at the
very corner. Bellin's anchor stands between the two, with his 4½ beside it. The pilot's own words said four or five fathoms, and say Faden's six or seven.

*A 74 is not held out of it.* She has 0.3 m under her at the lowest the tide can be, where her circle takes in the patch of Bellin's 4½, and 4.3 m at the
mark itself. White's thirty feet is nine more than she draws. Of the ships of war he says that the road of Solidor "is the general rendezvous",
where "long-heeled vessels take the ground occasionally"; no source read bars the outer road to them. The port's file holds a limit of draught for a
mooring and none for a road. A three-decker would touch there, by 1.1 m: the game lays none at St Malo. *What was left, and is mended by a small commit after Dartmouth's (carried fault 363):* the chart's own mark of the same name stayed by the
strand, 483 m to the east, and a captain measures his distance to the mark: he ordered his anchor two minutes late. The mark stands on the anchorage now, with its depth, and the port's file names it. No other port's
anchorage stands apart from its mark, and truth 7-1117 holds them so.

| a captain bound for St Malo, off Cape Fréhel, 12 June 1805, 12 knots | with the mark by the strand | with the mark on the anchorage |
|---|---|---|
| a merchant brig, the wind N W, at 03:00 | aground on the strand, 984 m past the road | at anchor, 393 m from the anchorage |
| a merchant brig, N, 14:00 | let go 890 m off, and swung on to the Pierre de Rance | at anchor, 203 m |
| a 74, N W, 03:00 | at anchor, 315 m | at anchor, 213 m |
| a schooner, N W, 05:00 | at anchor, 15 m | at anchor, 344 m |
| a 74, N, 14:00 | aground, 986 m past | aground, 920 m past |
| a frigate, N, 14:00 | at anchor, 421 m | **aground, 987 m past** |
| a merchant brig and a frigate, N W, 05:00 | at anchor in the bay, for the tide | the same |

**One is worse, and it is not the mark's doing.** (The schooner lies further off than she did, 344 m for 15, and is afloat in both.) The frigate gives her order in good time now, two minutes sooner, and rounds to 280 m from the anchorage in eight fathoms and a half; her master reckons
three fathoms there at low water, and she will not let go. She is to stand back for ten fathoms, cannot, and has no further order: she drifts over the strand. That is carried fault 357, the engine's, as the 74's
is. Of the six who went up to the road three took the ground before, and two do now.

**Six captains sailed with the bay and the road as they are now,** a schooner off Cape Fréhel, each watched fourteen hours after her anchor was down:

| the wind | at | where she lies | the least water about her | aground |
|---|---|---|---|---|
| N W | 05:00, the flood under her | the road, 100 m from the mark | 11.7 m | never |
| N | 14:00, the flood under her | the road's channel, 550 m past the mark: she let go late again | 8.7 m | never |
| N W | 08:00 | off the bay, to wait for the tide | 17.1 m | never |
| N W | 20:00 | the same | 9.4 m | never |
| W | 11:00 | the same | 14.5 m | never |
| N E | 02:00 | the same | 22.9 m | never |

So four in six stop in the bay now, where on the first track they went in on the ebb and took the ground. *These six are the player's own captain*, a ship in full
detail from sea to anchor. The world's traders are not in the figure: the readers of this step sailed those. Of ten far passages ten came to an anchor in the road; of three
merchantmen met near none reached it, for a ship that changes shape near the player in mid-approach is planned again from the sea mark (what is left of carried fault 135).

*Two things she shows that are not hers,* carried by the lead: a captain who anchors in an outer road for his tide counts as in port, and did not go
up on the next flood in 26 hours, as at any port (312); and the order to anchor waits behind the bracing of the yards and the lead (313). *What they cost here, by the chart's
reader's sails:* of eleven captains who went up on the flood three took the ground at the road, two merchant brigs and a 74; and six who stopped in the bay in a
north-westerly were still there at 40 hours.

**Who can sail for her now.** Made under the guard: from Weymouth, Poole, Alderney, Plymouth and Falmouth, and from 25 of 30 places at
sea. Out of her: for Falmouth and Plymouth. The rest are refused by the planner, which finds no way among the Channel Islands: to her
from Portsmouth, St Helier, St Peter Port and Brest, and from her to every other port of the middle Channel. That is carried
fault 170 (below).

**What it does in play.** The middle Channel peopled at the start under eight seeds:

| | merchantmen, by seed | in all | hers |
|---|---|---|---|
| St Malo shut (the trunk) | 6, 6, 6, 6, 6, 6, 6, 6 | 48 | none |
| open, now | 6, 6, 5, 5, 5, 6, 6, 5 | 44 | seven, in six of the eight seeds; four of them bound for her |

The fall is not the track's: a trader drawn for a passage that the planner cannot find among the islands is refused, and the draw's try is
spent (fault 170). On the first track none of hers was bound for her.

**No sea-track was added for the gulf.** One was tried, by four marks west of the Minquiers, Guernsey and the Casquets,
clear of the land by the captains' own offing on every leg. It opens Portsmouth, Weymouth and St Helier to her. But
the planner takes any track's mark as a stepping stone at any cost in miles, and it sent Dartmouth's ships to Plymouth
by the Casquets.

### Fault 170, measured further

By `Planner.legs_for` and `ships.land_crossing`, on 3b0bed66's chart: 32 of 88 passages between eight ports of the
western Channel (Falmouth, Plymouth, Torbay, Dartmouth, Brest, Roscoff, Morlaix, St Mary's) and two places at its edges
are refused, Torbay to Plymouth and Falmouth to Dartmouth among them; and from St Malo and from St Helier 8 of 10
each. Also, 83 of the 127 ports have their first mark from the sea within three miles of the land. The planner's test
of a clear line forgives the offing at her starting point and not at her goal, so no track can be joined to such a port.

### The berths

Nothing asked of a berth whether a ship could leave it. Brest's mooring was a pool in a river that dried round it, and
was found by a reader. Check (k) of the audit asks it of every port, from the mooring to the anchorage and from the
anchorage to the outer road: at the highest of the tide, does the best way by water hold the draught of the deepest of
the game's ships that floats there at the lowest (at a mooring, no more than its file lets in)? No room under her keel
is asked, so what it finds is a berth no such ship can leave at all.

125 berths are tried, in about 17 seconds. Fifteen are shut in, at fourteen ports:

| port | the berth | the best way holds | the cause |
|---|---|---|---|
| Cartagena, Oran | the anchorage | dries 0.2 and 0.5 m | a modern mole; ruled on 13 November: they stay shut |
| Genoa | the anchorage; the mooring | dries 0.5 m; 0.6 m | the same |
| Civita Vecchia | the anchorage | dries 0.4 m | modern moles; the tide read there is another sea's |
| Boulogne, Dunkirk | the mooring | dries 8.5 and 8.9 m | modern port ground over the period's channel |
| La Rochelle, Morlaix | the mooring | dries 9.1 and 41.7 m | the grid has no channel or river to the town |
| Barcelona | the mooring | 2.1 m | the modern port over the period's bar, which let in 12 feet |
| Catania | the mooring | 5.0 m | the grid's sill, or the file's 18 feet too much for the mole |
| Palermo, Palma | the anchorage | 5.3 and 3.5 m | modern port works |
| Syracuse | the anchorage | 5.0 m | the grid shoals the Great Harbour's mouth, where Nelson's fleet went in |
| the Alfaques | the anchorage | 5.5 m | the delta's sands; short by a tenth of a metre |

Each is on the known list with its cause. None is mended here: each wants its period's plan, as 2b-ii's rivers did.
Dunkirk, La Rochelle, Morlaix and Boulogne are of 2b-ii's kind, and its `ways` would cure them.

The search for the best way (`best_way`, check (j)'s too) now heads for its goal among ways equally deep. The named waters
hold the same least depths as before.

### The tests

- **7-1085:** St Malo by the Grande Porte: clear both ways, its least depth, the Jardin and Cézembre to larboard coming
  in, its first mark beyond the offing.
- **7-1105:** a port no ship can be made bound for is found. The audit reads each port's way in whole now, as the guard does
  (`f-made`). None of the 127 is found; with the first track put back, St Malo is.
- **7-1107:** ships are made bound for St Malo, from five places at sea and out of three ports, and bound out of her for two; and
  one made off her coast sails in by the bay to an anchor in the road. **7-1107b** (slow): the captain with the flood under him, and
  with the ebb.
- **7-1086:** the Penfeld's mouth raised: Brest's mooring is found shut in. **7-1086b:** a way out that goes round is
  no finding, and is one if the search is not widened.
- **7-1109:** the road lies in six fathoms; a brig, a frigate and a 74 float there all round; and a ship carried a quarter of a mile past it is in
  water still. The old place fails each of the three.
- **7-1106:** an entry of (k) on the known list says the least its way held, and a way shoaler than that by a decimetre is found
  again. The Alfaques, listed for 5.5 m, had been walled with thirty metres of ground and nothing said. **7-1106b:** a mooring is
  asked for no deeper a ship than its file lets in; nothing had failed with that passed over.
- **Changed by design:** the crossing at 3° W (`test_squadrons`, and truth 7-157). Its world had two ports in the middle
  Channel, Weymouth and St Malo. St Malo was shut, so every ship drawn there was Weymouth's: three. With her open, and no
  way out of her to Weymouth, none is drawn at three seeds of four. It has Poole and Portsmouth too, which come out when fault 170 is
  mended, and it is sailed at seed 1: at seed 7 the draws now end in traders alone, with no convoy.
- **Changed by design:** truth 7-563, the ports the land guard refuses: Genoa, Cartagena and Oran, where it had St Malo
  too.

*What check (k) does not ask:* it stops at the outer road, so what lies between that and the sea is check (f)'s, by the land alone; and
where two of a port's three places are one spot, nothing is asked between them (129 of 254, against the 125 tried).

**What the crossing test protected, and whether it does still.** Planted in the business's code, on the tree before St Malo
opened with the test as it was, and on this one with the test as it is:

| the fault planted | before | now |
|---|---|---|
| no ship is carried over the edge with the player (what the test is for) | found | found |
| every ship is carried over, near or far | found | found |
| the business stays in the region she has left | found | found |
| the region she enters is not peopled | found | **not found**, when the two ports were first added; found, as the test is now |

*The last was a loss, and I had not seen it.* The test asked only that more ships be drawn than before, and the ordinary
draw of the hour brings one at the same moment. Before, the fault showed by chance: with nobody drawn, a later line found
no trader to look at. The test now asks for what the peopling alone brings, a convoy and her escort beside the traders.

Run on this tree, with their slow tests: `test_chart_audit`, `test_chart_waters`, `test_ports`, `test_squadrons`,
`test_business`, `test_via`, `test_places` and `test_nations`, 197 passed; and the truths of the middle Channel and of
the audit (7-157, 7-270, 7-274, 7-275, 7-282, 7-283, 7-314, 7-560 to 7-565) with 7-200, the owner's tender, 14 passed.
Run again on the trunk as cut with the small hash under it: 219 passed, and 14; and on the trunk with the small hash merged in
it (e1adc306): 221 passed, and 14. The
plants above were made on this tree, each found. No shipped day begins in the middle Channel with the business on, so none is moved.
