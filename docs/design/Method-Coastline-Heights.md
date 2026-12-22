# The coast's heights: the method, ports first

The owner's order V-g37 (Part F, at 74a5448c on the package's branch): "organize the
methodology that was used for constructing Cartagena's coastline, for future expansions of the
coastline by the chart session and sub-sessions. The focus should be on ports, as always, with
the coastline most detailed there, and the precise detail less important farther from marked
locations."

For the chart session, its sub-sessions and the lead. Written by the viewer session from the
WebGL pilot's third experiment (the coast behind, at da8160a) and V-g17 (the coast at its true
place). The pilot's branch is never merged: this file alone is carried to the package's branch.

- **Part 1** is what was done for Cartagena, step by step, measured.
- **Part 2** is the method for a new region, ports first.
- **Part 3** is how it fits the chart's build.
- **Part 4** is how it divides among sub-sessions.
- **Part 5** lists the rulings owed.

"(judgement)" marks every choice that is not a measure or a source. Every figure is measured on
the chart as committed at 8cdae52 (the pilot's base) unless it says otherwise.

## Ruled by the owner, 2026-12-11, later than the section below: judged heights

Added by the chart session where it carries this file (package 147). The owner's words, asked by
the lead: "No, a judged figure isn't necessarily part of the historical basis, and a modern,
sourced figure can stand for it, as long as it reasonably would not have changed much, like the
height of a fort."

- **It overrides V-g38's item 1 below on rule 5.5 for judged heights.** A height from a period
  source is kept against the model.
- **A judged height, or one from memory,** may be replaced by the model's where the thing
  reasonably would not have changed much since the period: a hill, a headland, an island's
  summit, a fort's ground. Each is ruled in a line, old beside new.
- **Where it may well have changed** (a town's skyline, a quarried or levelled hill, made ground,
  a work since rebuilt), the judged height stays, marked judgement.

## Ruled by the owner, 2026-12-06 (Part F, V-g38): the historical chart is the basis

Added on the package's branch by the coordinating session after this file was carried. It
**overrides** every step below that it touches.

The owner's words: "For modern height data, or discrepancies in general, we will ignore height
data that doesn't match our historical chart basis, and where our historical chart has a feature
that is not included in the modern heightmap, we will use judgement to fill it out so it reads
logically."

1. **Where the model and the chart disagree, the chart wins.** The model's heights there are not
   used, and the chart is never mended to fit the model.
   - **2.1, tier 1's bound 1 is reversed.** A cell the chart calls sea stays sea, whatever cliff
     the model stands there. The chart is not mended for it.
   - **2.2, item 1:** a height from a source, or a judged one, that the model contradicts is
     kept. The model's height there is not used. Still check the point's place, as written. Rule
     5.5 is settled: kept.
   - **2.2, item 7, and rule 5.6:** today's breakwaters, cranes, chimneys and buildings that the
     historical chart does not have are not used. They are taken out of the heights, not drawn.
2. **A feature the chart has and the model lacks is filled by judgement, to read logically.**
   Examples are a fort's height, a hill since quarried away, an island or bank since built over.
   - Shape it to the chart's own words, heights and views, and the sources by page.
   - Mark it "(judgement)" in the build's report, with what it rests on.
3. **Everything else stands as written:** the tiers, the steps, the checks, and rules 5.1 to 5.4,
   which are still owed.

## The owner's word, 2026-12-10, and the lead's rulings (nudges 165 and 166, on the trunk)

Added by the coordinating session. The method is now package 135's, for the coast step. The
lead's rule of the true position, and its rulings on rules 5.2 to 5.4, are in the trunk's
docs/dev/M7-WorkPackages.md at 6040f374 and 9d5deca0.

1. **Built for what can be seen from the water** (the owner, nudge 166): "the inland terrain,
   that which is not likely to be visible anywhere from the water, may be greatly simplified
   for performance and work concerns. Only terrain which is necessary for coastal navigation
   or pilotage need be detailed."
   - The coast step's plan says how "seen from the water" is decided. The lead's plain test is
     a line of sight from the sea within the served visibility. It also says what that saves.
   - Tier 3's inland cells beyond the coast's skyline may be coarser, or not drawn.
2. **Dangers above water are drawn,** first, with a fair first set of models. **Marks are
   drawn,** with stand-ins acceptable for most, at their true places and heights.
3. **Rule 5.2, Teide:** no real mountain is clipped. Propose how a land cell holds it (metres
   on land, or a second scale), with what it does to the tiles' bytes and tests; the lead rules
   on the measure.
4. **Rule 5.3:** the coast is drawn true against her reckoning, served from her own position,
   never as places on the globe (nudge 165's rule, points 1 to 3).
5. **Rule 5.1:** the licence accepted, with its notice in the chart's manifest and the about
   text.

## 1. What was done for Cartagena

### 1.1 The piece

1. **The place:** Cartagena's approaches, from the Cabeço de Roldán in the west to the isle of
   Escombrera in the east (the coordinating session's choice).
2. **The box:** 37.54° to 37.62° N, 1.06° to 0.92° W. About 12 km east and west by 9 km north and
   south.
3. **It lies almost on the chart's own harbour patch for Cartagena:** 37.53° to 37.62° N, 1.05° to
   0.92° W (the manifest's `harbours`, region `mediterranean-west`).
4. **Built in scratch** by a subagent under the owner's V-g4. Its scripts were scratch and are not
   kept. This part is the specification to build from again.

### 1.2 The source, and how it was fetched

1. **The model:** Copernicus DEM GLO-30 Public, the Copernicus WorldDEM-30, its 2021 release.
   - A digital surface model at 1", from the TanDEM-X mission.
   - Heights in metres above the EGM2008 geoid.
2. **Where it lies:** the open bucket `copernicus-dem-30m` (region eu-central-1), listed in the
   Registry of Open Data on AWS. No sign-in.
3. **A tile's address:** `https://copernicus-dem-30m.s3.amazonaws.com/NAME/NAME.tif`.
4. **A tile's name:** `Copernicus_DSM_COG_10_N37_00_W002_00_DEM`.
   - `10` names GLO-30 (the bucket's readme).
   - `N37` is the tile's southern edge, `W002` its western: it covers 37° to 38° N and 2° to
     1° W.
5. **The two tiles fetched,** once, by a plain HTTPS request:
   - `Copernicus_DSM_COG_10_N37_00_W002_00_DEM`: 27,713,326 bytes.
   - `Copernicus_DSM_COG_10_N37_00_W001_00_DEM`: 5,020,532 bytes (most of it sea).
6. **Each is a cloud-optimised GeoTIFF:**
   - one band of 32-bit floats, 3600 by 3600;
   - in tiles of 1024 by 1024, DEFLATE, with the floating-point predictor (3);
   - three overviews after the full image;
   - WGS 84, and pixel-is-point (raster type 2): the first sample's centre is the tile's north-west
     corner, 38° N and 2° W, and the samples stand on whole seconds;
   - the original's 3601st row and column, the next tile's first, are dropped.
7. **Tiles are narrower toward the pole** (the bucket's readme): 3600 columns up to 50°, 2400 (1.5"
   in longitude) from 50° to 60°, and 1800 from 60° to 70°.
   - **The Channel's ports lie between 48° and 51° N, so a region there reads both widths.**
   - A reader that assumes 3600 fails there. The Cartagena reader asserted 3600 by 3600 and
     the whole-second grid.
8. **The sea has no tiles.** The readme says to take 0 there. Each bucket lists its tiles in
   `tileList.txt`.
9. **A few countries' tiles are not released** in GLO-30 Public. GLO-90 (`copernicus-dem-90m`, at
   3") is the fallback. None was needed here; the chart's own tiles are to be checked against the
   list.
10. **The reader** was small: the standard library and numpy, no GDAL. It bounds-checked every
    offset and refused anything but the layout above.
11. **The licence document and the registry's pages** were saved beside the tiles, in scratch.
12. **Nothing downloaded was committed.** It was 33 MB in scratch.

### 1.3 The licence and its notice

1. **Its name:** "Licence for Copernicus DEM instance COP-DEM-GLO-30-F Global 30m Full, Free &
   Open".
   - It is a section of ESA's "Copernicus Contributing Mission Data Access Licence" (issued 21
     February 2025).
   - The provider's page for the dataset links to it, and the registry's entry points to it.
2. **It allows,** free of charge, worldwide and for all time: reproduction, distribution, showing to
   the public, and adaptation and combination with other data.
3. **It requires its notice** wherever the data are shown, adapted or not: "produced using
   Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018
   provided under COPERNICUS by the European Union and ESA; all rights reserved".
4. **It requires its liability sentence** in the licence the data go out under: "The organisations
   in charge of the Copernicus programme by law or by delegation do not incur any liability for any
   use of the Copernicus WorldDEM-30".
5. **No suggestion of endorsement.**
6. **The same terms on anyone** allowed to pass the data on.
7. **How the pilot meets it:**
   - the page writes the notice in its log when the coast is first drawn;
   - `client/coast-cartagena.licence.txt` beside the data carries the licence's name, the notice,
     the liability sentence, what it allows and requires, the source tiles, and the chart's own
     part.
8. **How a real build would meet it:** the notice in the chart's manifest and in the game's about
   text, with the chart's other sources; the liability sentence in the chart data's own licence.
   A ruling (5.1).

### 1.4 The shore: the chart's, never the model's

1. **The mask is the chart's.** A cell is land where `Chart.depth_at` at its middle reads 0 or less:
   dry ground, or a rock that dries. It is the game's own "on the land".
2. **Here every point was read from level 3** (0.5"): six tiles of Cartagena's harbour patch.
3. **Cross-checked:** the game's own reader, at all 16,393 points, against the subagent's copy of
   the rule. They agreed at every point.
4. **The line drawn along the water is the chart's coast line,** from
   `data/charts/coast/mediterranean-west.geojson`, clipped to the box: 12 pieces, 157 points.
5. **The model's shore is not used** (judgement). The game's rule wins, so the drawn land is where a
   ship takes the ground and the drawn sea is where she floats.

### 1.5 Sampling, resolution and datum

1. **The grid:** 3" (judgement). Cell centres on whole multiples of 3", 97 rows by 169 columns,
   16,393 cells.
   - 3" is 93 m north and south, and 73 m east and west here.
   - It is the chart's level-2 step, so the piece could be written into level 2 unchanged.
2. **A land cell's height:** the mean of the nine 1" samples in the 3 by 3 block centred on it.
   - It is rounded half up to whole metres, and never below 0.
   - The mean takes a little off a sharp summit: the highest cell is 474 m, and the highest 1"
     sample is 483.0 m (the Roldán massif, west of the harbour).
3. **A sea cell is -1.**
4. **9,372 cells are land** and 7,021 are sea.
5. **The datum is the model's:** metres above the EGM2008 geoid, near mean sea level.
   - It was not raised to the chart's datum (lowest astronomical tide, in levels 2 and 3).
   - In the Mediterranean the difference is small (judgement; not measured here). In tidal waters
     it is not: Part 3, step 4.

### 1.6 The files made

1. **`client/coast-cartagena.json`,** 55,828 bytes, holds:
   - `name`, `box`, `step_deg`, `rows` and `cols`;
   - `heights`, south row first, west to east, in whole metres;
   - `coast`: the chart's lines as `[lat, lon]`;
   - `source`, `licence`, `attribution`, `land_rule` and `made` in words;
   - `max_m` 474 and `max_1s_m` 483.0.
2. **`client/coast-cartagena.licence.txt`,** 3,524 bytes (1.3, item 7).
3. **Both lie in `client/` itself:** the client's own test reads every entry there as a file, so a
   folder would fail it.
4. **On the pilot's branch alone,** never merged.

### 1.7 How the view draws it

1. **The mesh is built once,** on the first draw: about 18 ms in software, kept for the session.
   - A vertex at each cell's centre, at its height.
   - A square drawn wherever any of its four corners is land.
   - Sea corners at the water, so the land falls to the water across one cell at the shore
     (judgement).
   - Each normal across the vertex's neighbours. One colour for the land (judgement).
   - The chart's line drawn half a metre above the water.
2. **It is laid flat** in metres north and east of the box's middle, 111,120 m a degree, east by the
   cosine of the latitude.
3. **It is placed from her:**
   - by her reckoned position on the game's own server, so where her reckoning is out, the land
     is drawn out with it;
   - at its true place where the pilot's server serves its offset from her truth (V-g17): metres
     north and east within 60 km (`COAST_REACH_M`, judgement). A ruling (5.3).
4. **The earth's curve:** every point is sunk by d² (1 - 0.13) / 2R. Here d is its distance from
   her middle and R is 6,371 km. 0.13 is the navigator's allowance for refraction (judgement).
5. **The haze:** each point's colour goes toward the sky's by 1 - exp(-d / L).
   - L is the served visibility over 3.912, so 2% of a thing's contrast is left at the
     visibility.
   - 10 miles where none is served (judgement). 12 miles in the pose.
6. **The eye** stands 400 m beyond her middle (`SCENE_EYE_M`, judgement), in perspective.
7. **The cost,** in software, at 960 by 600: 4.8 ms of pixels a turn, which took the turning from 60
   frames a second to 30. The file is fetched once.

### 1.8 The checks made

1. **The mask against the game's reader:** 16,393 of 16,393 agree (1.4, item 3).
2. **The shore, the chart's against the model's:** the model's 1" sample at each cell's centre,
   above 0 or not, against the chart's land.
   - **496 of 16,393 cells disagree (3.0%).**
   - **205 the chart calls sea are land in the model,** up to 79 m. These are chiefly the
     headlands of the Podadera and Navidad at the harbour's mouth, where the chart's shore (from
     EMODnet) lies inside the model's cliffs. They are drawn as sea, so the headland is drawn cut.
   - **291 the chart calls land are at the model's sea level.** They are drawn as a low fringe.
   - **Shifting the model** by whole seconds, up to 8" each way, cuts the 496 only to 415. So the
     difference is the chart's coarser shore, not a misreading of the model.
3. **The chart's height points,** each against the model's highest 1" sample within 100 m, 300 m
   and 1 km of the point. The seven features in the box with a height
   (`data/charts/features/mediterranean-west.yaml`):

| Feature | The chart's height, and where from | Within 100 m | Within 300 m | Within 1 km |
|---|---|---|---|---|
| The fort of Galeras | 200 m: Smyth 1854, p. 431, 655 feet | 95 m | 173 m | 208 m, 468 m off |
| The Cabeço de Roldán | 500 m: from memory, judgement | 0 m | 138 m | 465 m, 981 m off |
| The fort of the Podadera | 50 m: judgement | 91 m | 91 m | 208 m |
| The fort of Navidad | 15 m: judgement | 0 m | 53 m | 208 m |
| The isle of Escombrera | 60 m: judgement | 81 m | 155 m | 204 m |
| Cartagena, the town | 70 m: judgement (its castle hill) | 19 m | 51 m | 96 m |
| The arsenal | 5 m: judgement | 7 m | 77 m | 208 m |

   - **Galeras agrees:** its hilltop reads 208 m, 468 m from the feature's point. It is the only
     height of the seven from a source.
   - **Roldán's point stands on its shore:** the chart moved it 425 m to the nearest land of its
     tiles. The summit, 483 m, is 1.06 km north. A chart point names a hill; it does not stand on
     its top.
   - **The judged heights differ from the model near their points.** The Podadera's 50 m reads
     91 m within 100 m, Escombrera's 60 m reads 81 m, and the town's 70 m reads 51 m within
     300 m. The arsenal's 5 m reads 7 m.
   - **The point of Navidad reads 0 within 100 m:** it stands at the water.
4. **It is a surface model.** Buildings, the Escombreras works and trees stand on the ground and
   cannot be parted from it. The town reads 17 m.
5. **No voids:** the sea reads 0 in the model. The tile east of 1° W held 1" samples as low as
   -10.2 m; the piece took none below 0.

### 1.9 Every choice that was judgement

1. The box.
2. The 3" step, and the mean of nine.
3. Whole metres, -1 for the sea, nothing below 0.
4. The model's datum kept, not raised.
5. The land falling to the water across one cell at the shore.
6. The land's colour and its line's.
7. The haze's 2% at the visibility, and 10 miles where none is served.
8. The navigator's 0.13 for refraction.
9. The eye 400 m beyond her middle.
10. The coast's offset served within 60 km.

## 2. The method for a new region, ports first

### 2.1 Tiers of detail, by distance from the marked places

All radii and steps here are judgement, for the owner and the lead to rule (5.4).

**Tier 1, the port.**
1. **Where:** the chart's level-3 harbour patch about the port, and at least 3 miles about the
   port's anchorage, outer road, mooring and shore (`data/ports/<id>.yaml`).
   - Cartagena's patch reaches 1.7 to 3.7 miles from its anchorage, the Espalmador grande.
2. **Its step:** the model's own 1", taken into the level-3 cells (0.5") by bilinear interpolation
   between the four nearest samples. It is the finest the model has.
3. **Its shore:** the chart's level-3 shore. Every disagreement is listed, cell by cell.
4. **Its checks:** all of 2.2.

**Tier 2, the marks.**
1. **Where:** within 1 mile of every named feature of a kind seen from the sea: headland, hill,
   island, rock, castle, tower, light, church, mill, beacon, mark. Also along every transit's
   line. Outside tier 1.
2. **Its step:** level 2's 3", each cell the mean of the 3 by 3 one-second samples: Cartagena's
   rule.
3. **Its checks:** 2.3, items 1 to 3.

**Tier 3, the open coast.**
1. **Where:** every other land cell of the chart's level-2 tiles. They already run along every
   coast the chart holds.
2. **Its step:** the same 3" and the same rule.
3. **Beyond the level-2 tiles,** the land seen from the sea takes level 1's 30". Each cell is the
   mean of the 1" samples over it, within the tiles fetched; level 1's heights as now beyond
   them.
4. **Its checks:** 2.3, items 4 to 6, counted by region.

**Why tiers 2 and 3 share a step** (judgement):
- the level-2 tiles are one grid, and a finer step at a mark would need tiles the chart does not
  have;
- so the tiers differ in how closely they are checked, and tier 1 alone in its step;
- the owner's "precise detail less important farther from marked locations" falls on the checks.

**The bounds** (judgement; the first region measured sets them):
1. **Tier 1:** a cliff the chart cuts off (a cell the chart calls sea where the model stands over
   10 m) is mended in the chart's patch before the heights go in. "A cliff the chart cuts off is
   mended in the chart, not in the heights."
2. **Tier 2:** every stated height checked. A source's height off by more than 10% flags its
   point's place first.
3. **Tier 3:** the region's share of disagreeing cells reported, under a bound set per region.
   Cartagena's box gave 3.0% at 3".

### 2.2 What to check at a port

1. **Each height point in the patch** against the model's highest within 100 m, 300 m and 1 km,
   with the distance and bearing: a table as in 1.8, item 3.
   - **A height from a source** (Smyth's table, a pilot book, by page) that the model contradicts:
     look first at the point's place. A chart point names a hill and may stand off its top, as
     Roldán's does.
   - **A height from memory or judgement:** propose the model's, with the change listed, old beside
     new. The chart session rules.
2. **Each land feature's point on the land:** a castle, tower or town whose point the mask puts at
   sea, as Navidad's stands at the water.
3. **The shore's disagreement in the patch:**
   - both ways, counted;
   - the heights cut off, the highest first, and where;
   - the best shift of the model by whole seconds: if a shift cuts the count by much, suspect the
     registration before the chart.
4. **The leading marks, from the anchorage and along each transit:**
   - The chart holds nine transits (`kind: transit`, with `marks` and `bearing_deg`): Mahon's
     leading mark, the Manacles' clearing mark, Falmouth's eastern and western channels,
     Plymouth's western channel, St Mary's Sound, Broad Sound, Toulon's inner road and
     Villefranche's leading mark.
   - Each mark must stand above the sea's horizon, and not be hidden by nearer land. Test it by a
     sight line over the heights, with the curve less the refraction, from a deck's eye (6 m,
     judgement) at the anchorage and at the transit's outer end.
   - The two marks of a transit must lie in line on the stated bearing. Their places are the
     chart's; the heights only show whether both are seen.
5. **The landfall mark:** the land the sailing directions name as first seen coming in. The
   Cabeço de Roldán is Cartagena's: Tofiño 1787, p. 76, and Purdy 1826, p. 17, as the features
   file cites them.
   - From the offing, along the approach, it should be the first land above the horizon, by the
     model's heights and the curve less the refraction.
6. **The views:** the features with a `view` name a plate of Serres 1801 (plate 13: the Lizard, the
   Manacles, Pendennis Castle, St Anthony Head, the Dodman, Rame Head, the Land's End).
   - The coast drawn from each plate's bearing is a pose for the coordinating session to set
     beside the plate. Pictures are theirs.
7. **The modern works:** the model holds today's breakwaters, cranes, chimneys and buildings.
   - Where the mask calls them sea they are drawn as sea.
   - On land they stand as height: list the cells whose 1" sample stands over 30 m above the
     median of its 5 by 5 neighbours (judgement).
   - None was smoothed at Cartagena. Whether to smooth them is a ruling (5.6).
8. **The step at the patch's edge:** where level 3 gives way to level 2, the heights change from
   1" to the mean of nine. Measure the largest step along the edge.

### 2.3 What to check at the marks and along the open coast

1. **Every feature with a height,** region-wide, by 2.2's table.
2. **Every land feature's point on the land.**
3. **Every transit's marks seen,** by 2.2, item 4.
4. **The region's shore:** both counts and the share, by tier.
   - **In tidal waters** the mask's land includes the ground that dries at low water, between the
     chart's datum and the sea's mean level. The model reads it at 0 or below, so the count of
     "chart land at the model's sea level" grows there. Count it apart (judgement; not measured:
     Cartagena has no tide to speak of).
5. **Every land cell above the datum, and every sea cell at or below it.**
6. **No height clipped** unless the ruling (5.2) says so. The clipped cells are counted.

### 2.4 The order of work

1. **Cartagena first, again, by the chart's own step.** The step must give the pilot's figures
   (Part 3, step 9). That proves the step before any new region.
2. **Then the ports the game plays most.** 48 of the scenarios name ports: Falmouth and Plymouth
   in 32 each, Brest in 29, Roscoff in 8, St Mary's in 7, Torbay and Port Mahon in 3 each. So the
   western Channel comes first.
3. **Then region by region,** in the manifest's order. In each, the ports with a level-3 patch
   first, then the marks, then the open coast.
4. **The ports with no level-3 patch:** their patch is the chart's to make first. Until then their
   tier 1 falls back to level 2 at 3". They are marked * in the list below.
5. **The regions with no port** (the Salvages; Morocco's coast south of the Sous, `morocco-noun`)
   take tiers 2 and 3 only.

**The spine:** each port's anchorage placed in its region, and in a harbour patch or not.
- 127 ports; 112 lie in a level-3 harbour patch; 14 do not (*).
- Plymouth's file names its points by feature only, so it is placed by its region's features.

| Region | Ports |
|---|---|
| channel-west | Brest, Dartmouth, Falmouth, Morlaix*, Plymouth, Roscoff, St Mary's, Torbay |
| channel-mid | Alderney, Poole, Portsmouth, St Helier, St Malo, St Peter Port, Weymouth |
| channel-east | Boulogne, Calais, Dover, the Downs, Dunkirk, Le Havre |
| biscay-north | La Rochelle, Le Palais, Lorient, Paimboeuf, Rochefort |
| biscay-south | Corunna, Ferrol, Royan, Santander, Vigo |
| portugal | Cadiz, Lagos, Lisbon, Oporto, Setúbal |
| madeira | Funchal, Porto Santo |
| canaries | Arrecife, Cabras, Las Palmas, Orotava, San Sebastián de la Gomera, Santa Cruz de la Palma, Santa Cruz de Tenerife |
| azores | Angra, Horta, Ponta Delgada |
| strait | Algeciras, Ceuta, Gibraltar, Tangier, Tarifa |
| mediterranean-west | Alicante*, Almería, Cartagena, Málaga, Oran, Valencia* |
| balearics | Algiers, Ivica, Palma, Port Mahon |
| gulf-of-lion | Hyères, Marseille, Palamós*, Rosas*, Toulon, Villefranche |
| ligurian-sea | Ajaccio, Bastia*, Genoa, Leghorn, Maddalena, Porto Ferrajo, San Fiorenzo |
| tyrrhenian | Alghero, Cagliari, Carloforte*, Civita Vecchia, Gaeta, the Gulf of Palmas*, Naples, Oristano*, Ustica* |
| catalan-coast | Alfaques, Barcelona, Tarragona |
| sardinian-sea | Bona, Bougie, Collo, Djidjelli, Stora |
| tunis-coast | Bizerta, La Calle, La Goletta, Porto Farina, Tabarka |
| sicily | Augusta, Catania, Favignana, Girgenti, Lampedusa, Licata, Lipari, Marsala*, Marsaxlokk, Messina, Mgarr, Milazzo, Palermo, Pantelleria, Porto Palo*, Reggio, Sciacca, Scilla, St Paul's Bay, Syracuse, Terranova*, Trapani, Valletta |
| morocco-larache | Larache |
| morocco-sallee | Mazagan*, Rabat, Safi |
| morocco-mogador | Agadir, Mogador |

## 3. How it fits the chart's build

The steps of the presentation's "Consistent coastline heights across the whole chart" (the
viewer's report, at 47d8080 on the pilot's branch), as a plan. Each step is the chart's, in its
own build tool, after its merge.

1. **Fetch the source once.**
   - List the GLO-30 tiles under every level-2 tile with land. The chart's coast lines, 34,832
     km in 24 regions, touch 200 of them. The land of the level-2 tiles may reach a few more
     inland, so list by the tiles' land, not by the lines.
   - At 5 MB to 28 MB a tile off Cartagena, the 200 come to between 1 and 6 GB.
   - Fetch them into a cache outside the repository. Record each tile's name, bytes and SHA-256.
   - Never commit them, as with the chart's other sources.
   - Check the list against the bucket's `tileList.txt`: a tile wholly at sea is absent, and an
     unreleased one falls back to GLO-90.
2. **The manifest's source.** A new entry beside `gebco_2025`, `emodnet_dtm_2024`, `shom_homonim`
   and `histolitt`:
   - the licence's name, the notice, the address, the retrieval date and the checksums, as the
     build already records for each source;
   - the notice joins the manifest's attribution block and the about text;
   - the liability sentence goes into the licence the chart's data go out under.
3. **The heights, written over GEBCO's fill.**
   - The level-2 tiles at 3" carry GEBCO's smooth fill under the land today, in whole decimetres
     (int16).
   - Each land cell, by the chart's own mask, unchanged, takes the model's height. Level 2 takes
     the mean of the 3 by 3 one-second samples. Level 3 (tier 1) takes the 1" samples by bilinear
     interpolation.
   - Sea cells are untouched.
   - No new tiles. The 307 MB of level-2 tiles grow only as rough land compresses worse than the
     smooth fill: measure it on one region first.
4. **The datum.**
   - The model is above the EGM2008 geoid, near mean sea level. Levels 2 and 3 are above lowest
     astronomical tide.
   - The build already raises GEBCO's land by the mean level above that datum. The same raise
     serves the model.
5. **The ceiling of int16 decimetres:** 3,276.7 m.
   - The level-2 tiles as built already stand at that ceiling: 374 cells under Teide and 114
     under Mulhacén (counted on this tree).
   - The chart's features give Teide 3,720 m and Mulhacén 3,479 m.
   - Etna's tile reaches 3,263.1 m in GEBCO's fill. The model's sharper summit would likely pass
     the ceiling (not measured).
   - Metres on land, or the clip, is a ruling (5.2).
6. **Level 1** (30", in metres) within the fetched tiles: each land cell the mean of the 1"
   samples over it, so the near land and the far agree where they meet (judgement). Level 1's
   heights as now beyond.
7. **The build's report:** region by region and port by port:
   - the shore's disagreement by tier;
   - the height-point tables;
   - the cells clipped;
   - the tiles' growth in bytes.
8. **It runs where the downloads are present,** as the chart's other sources do. The committed
   tiles are what it made, byte for byte.
9. **Its tests,** in the chart's suite:
   - every land cell above the datum, and every sea cell at or below it, as the mask says;
   - the chart's height points against the model's highest within a set distance, with the
     known exceptions listed and explained (Roldán's point on its shore);
   - the shore's disagreement under each region's bound;
   - no height clipped unless ruled, and the clipped cells counted;
   - the notice in the manifest and in the about text;
   - the tiles byte for byte, as the chart's tests already hold them;
   - **Cartagena's figures pinned,** less the datum raise:
     - the highest 3" cell in the pilot's box 474 m;
     - Galeras's hilltop 208 m, 468 m from its point;
     - 496 cells of disagreement in the box at 3".
10. **To the page:**
    - the heights about her served by region as she nears, level 2 near and level 1 beyond;
    - placed in her frame by the ruling on her truth (5.3);
    - drawn with the pilot's curve, refraction and haze (1.7).

## 4. How it divides among sub-sessions

### 4.1 First, the chart session itself, in one hash

1. The build step (Part 3, steps 1 to 8), on Cartagena alone.
2. The manifest's source and the notice.
3. The tests (Part 3, step 9), with Cartagena's figures pinned.
4. The size measured on one region, old beside new.
5. The fetch's cache and its checksums, shared by every sub-session after: one fetch.

### 4.2 What one sub-session's brief holds

1. **Its share:** one region, or a run of three to six ports within one (judgement).
2. **Its ports by id,** with their harbour patches, and the * ports without one.
3. **The GLO-30 tiles it needs,** by name, from the shared cache.
4. **This method,** with the tiers, radii and bounds as ruled.
5. **The files it may touch:**
   - its region's level-2 and level-3 tiles, through the build step only;
   - its region's features file (a height replaced, a point moved);
   - its region's harbour-patch overrides (a cliff mended in the chart);
   - its region's entry in the manifest.
6. **The stop rule:** a step that needs any other file stops, and says what it needs and why.

### 4.3 What it produces

1. **The region's tiles,** rebuilt by the build step, never by hand.
2. **For each port, 2.2's tables;** for the region, 2.3's totals.
3. **Each mend proposed for the chart,** with its measure, old beside new:
   - a cliff cut off by the chart's shore;
   - a point moved onto its hill or its land;
   - a judgement height replaced by the model's.
4. **Poses for the coordinating session:** a port's leading marks from its anchorage, its landfall
   mark from the offing, each view's bearing.

### 4.4 What it checks and tests

1. The chart's tests, whole, on its hash.
2. The build reproduces the committed tiles byte for byte.
3. Every port check of 2.2, and every region check of 2.3.
4. The cache's checksums against the manifest's.
5. No test skipped, xfailed or loosened. A pin moves only where measured, old beside new.

### 4.5 What goes back

1. **To the chart session:** the tables, the mends proposed, the tiles' growth and the region's
   disagreement.
2. **To the lead:** anything that needs a ruling: a bound passed, a clip, a source's height the
   model contradicts.
3. **To the owner, through the coordinating session:** the poses.

## 5. The rulings owed, for the lead and the owner

1. **The licence notice.**
   - Where it is shown: the manifest, the about text, and the page's log as in the pilot.
   - The liability sentence in the chart data's own licence, and the same terms on whoever
     passes the data on.
2. **Teide and int16.** Metres on land, or a clip at 3,276.7 m.
   - The tiles as built already clip, under Teide (374 cells) and Mulhacén (114).
   - Etna stands near the ceiling.
3. **The coast drawn true, or by her reckoning** (V-g17).
   - The game's own server places it by her reckoning, so a reckoning out draws the land out.
   - The pilot's server places it by her truth. But its served offset is a fix: her true place is
     the box's middle less the offset, to anyone reading the page's traffic.
4. **The tiers' radii, steps and bounds** (2.1):
   - tier 1: the harbour patch, and at least 3 miles about the port's points, at 1";
   - tier 2: 1 mile about each mark and along each transit, at 3";
   - tier 3: the rest of level 2 at 3", and level 1 at 30" beyond;
   - the bounds of 2.1.
5. **Judged heights replaced** by the model's where it contradicts them (2.2, item 1), or kept.
6. **The modern works** in a surface model: kept as the model has them, or smoothed where they
   stand far above their neighbours (2.2, item 7).

## 6. Where each fact is

1. **The pilot's report,** on the pilot's branch, `docs/design/Report-Package90-Viewer.md`:
   - "the pilot's third experiment, the coast behind, with real heights, at da8160a";
   - V-g17's "The coast at its true place";
   - the presentation's "Consistent coastline heights across the whole chart", at 47d8080.
2. **The pilot's files:** `client/coast-cartagena.json`, `client/coast-cartagena.licence.txt`,
   `client/shipgl.js` (`coastMeshOf`, `coastPlace`, the curve and the haze), `client/app.js`
   (`coastOf`, `hazeOf`), `freesail/ui/pilot_ships.py` (`coast_place`).
3. **The chart:** `data/charts/manifest.yaml` (levels, regions, harbour patches, sources,
   attribution), `data/charts/features/<region>.yaml` (the height points, the transits and the
   views, each with its source by page), `data/charts/coast/<region>.geojson`,
   `freesail/world/chart.py` (`Chart.depth_at`).
4. **The ports:** `data/ports/<id>.yaml` (the anchorage, outer road, mooring and shore).
5. **The model's documents,** read at the fetch: the bucket's readme; the registry's entry; ESA's
   licence of 21 February 2025.

## 7. Where the coast ends, and the inland things of today seen from the sea

**The coast, for hand work** (the lead's ruling of 2026-12-12, 06:23, on the chart session's
measure; for every region unless a region's own worst case argues otherwise): the land within
**5 km of navigable water** (the chart's level-2 depth over 2 m), any land within **300 m of
any chart water** (a drying estuary's banks), and each port's 1″ piece whole. Works, features
and findings are attended to only there. Inland, the model is taken as it gives it, at full
detail, with no hand on it. Each region's report brings the same small table: the share of its
land within 2, 3, 5, 8 and 10 km, the highest ground the line leaves out and from how far off
it shows, the highest just beyond it, and its widest estuary.

**Inland things of today seen from the sea.** Ground needs no entry: a moor's top is the land.
A modern work of size on a skyline a sailor sees does: a spoil tip, a mast, a wind farm, a
reservoir's dam. Each is left as the model has it (the inland is not worked on), and listed
here for the owner to judge with the view in front of the eye, at the gate. Each with its
place, its height in the model, how far in from navigable water, and from where it is seen
(its top above the sea horizon from a 3 m eye).

| Region | What | Place | The model | In from navigable water | Seen from |
|---|---|---|---|---|---|
| channel-west | The china-clay tips of the St Austell district (Hensbarrow Down and the tips about it), of the nineteenth and twentieth centuries on the moor's top | about 50.365 to 50.396 N, 4.81 to 4.91 W (the highest at 50.3829 N 4.8129 W) | to 364 m; the tips stand up to about 100 m over the ground about them | 6.8 to 12.5 km | St Austell Bay and the offing to about 25 to 39 nm |

How the list is found, and its limit: the build's picture of the model beyond the line (the
mass over the surface opened by a 450 m disk, over 25 m) finds the tips, and as readily every
natural knoll of Devon and Cornwall. The model's shape cannot tell a tip from a hill. So an
entry is made only where the place names a work (the clay district here). A mast or a wind
turbine is too slender for the model's 30 m to show, and none is listed. An entry for another
is welcome from any reader with the place.

## 8. Before a figure is taken: the source's own terms (the owner, 22 December 2026)

The owner, when three sources of the tides' figures were found to bar the reuse our record had assumed:
"let's try and avoid such lapses in the future if they are to cause such issues." It is rule 7 of "What
gates a merge" in `docs/gates/README.md`. For this work it means, in this order:

1. **Ask first whether the open sources already in hand give it.** The twenty-two mean levels that began
   this could have been worked from the tide constituents we already held under CC BY 4.0.
2. **Read the terms where the source itself states them,** before the figure is copied: its own licence or
   legal page, and the record of the very file or item. Not a summary, not memory, not what another site
   says of it. A page that quotes someone else's table is not the source: the terms that bind are the
   table's owner's.
3. **Keep what was read:** the text, or a dated note of what binds, in `docs/references/licences/`, with the
   page's address and the day.
4. **Enter the source** in the builder's `SOURCES`, so the manifest, the credits and the allowed-licence
   check have it, though not a byte was fetched by a tool. A figure copied by hand is a figure taken.
5. **Say in the report** what the terms ask and how the use meets it.
6. **Where the terms clearly say the source is not to be used, stop on it and tell the lead.** Go on with the
   rest. Where they are unclear, a work that is open-source or out of copyright is kept: credit it to the work
   and to where it was read, write the unclear term down with the reason it was read as allowing the use, and
   name it in the report. A present-day work in copyright, with no open licence named, is left out where its
   terms are unclear. (The owner's change of 22 December 2026: "tend on the side of keeping open-source and out
   of copyright work, and only asking me when the source seems to clearly say not to be used, with no
   uncertainty.")
7. **A figure is a judgement only when we judged it.** One read from a table is named by its table, whatever
   its terms.

For a period sheet two things are asked, not one: the work, which its age has freed, and the scan, which is
somebody's and may not be. Facts are read from a scan; the image is not carried. The sheets read so far are
in `docs/references/licences/scans-read.md`, and a new one gets its line there on the day it is read.

## 9. What the western Channel taught: a region's order of work, and what it costs (package 147, 22 December 2026)

The western Channel was the first region taken whole: its heights, its drowned ground, its sheets'
soundings to the datum, its rivers. This is what to do otherwise at the next.

### 9.1 The order

1. **Name the waters first** (`tools/chart_waters.yaml`, the audit's check (j)). Each river, pool and
   sound a ship may want, with the band its sheet gives. Measure it before any cell changes. A raise of
   the land leaves every road and berth as deep as it was and can shut a river where no ship of the
   game's goes: step 4 left thirteen of twenty-four shut, and every other check passed.
2. **Find each sheet's datum before its depths.** A sounding is a depth under some low water. Collins
   (1693) says low water of springs; Bellin's brasses are the Dépôt's 1.62 m at low water of springs, by
   its practice; Tofiño says it on the plan. The step from that low water to the chart's lowest tide is
   0.4 m at Cadiz and 1.3 m at Roscoff. Write it in the patch (`datum_above_chart_datum_m`) with how sure
   it is.
3. **Raise GEBCO's fill to the datum in the same step as the soundings,** never after. Unraised, it reads
   metres too deep where the tide is great.
4. **Cut each channel at its own soundings, piece by piece,** parted midway between them. One depth for a
   whole channel, its least, was shoaler than the sheet over most of Aix's road and took two rates' berth
   from them. `ways:` does this for a river.
5. **Then look for ground later than the period that came up with the land:** every dock, base and quay in
   the harbour, by the list of works. It goes back to water in the same step.
6. **Then the drowned hills,** by `tools/marks_ground.py`: five metres and more over the highest tide needs
   no sheet; lower ground does.
7. **Then the marks.** Each named mark on its own ground, and its height there. Nine of the western
   Channel's stood off theirs, by 80 m to 1.1 km.
8. **Then the heights, and then the pins,** once each.

Taken in that order it is one rebuild. We took it in four, and moved the same pinned days three times.

### 9.2 The checks that found things, and those that did not

- **A raise is checked by two questions no road or berth asks:** does every named water still join the
  sea, and did later ground come up with it?
- **Count what a harbour holds** (its cells of land, its separate waters) and draw its coast afresh. One
  cell of dry land in the middle of Plymouth Sound passed every other test we had.
- **Move a mark, and the days move.** A cross bearing takes the marks that cut best, so a mark moved 230 m
  gives another fix, and the passage is another passage from that glass on. Expect every pinned day that
  sees the mark to move, and move all a region's marks in one step.
- **The slow tests are chosen by what they reach,** fixtures and helpers followed into other files, and a
  test that lists a folder is taken whole. The first choice read each test's own file and passed over 84.
- **Windows is pinned once,** from one whole run at the end. Its long days are its own.
- **Sail the ship the claim is about.** I worked out the frigate's tide at Bas from the cutter's track, seven
  metres. Sailed, she struck on eight tides out of eight: she is longer, the stream sets her, and the way she
  can take crosses a higher sill. She wants nearly nine.
- **A test may hold only while things are small.** 7-1000 read each cell's floor against every other
  cell's, and broke when a body grew longer than one step of the tide.

### 9.3 What a region costs

What the western Channel took: 153 depth tiles, 75 height tiles (6.4 MB with Cartagena's), six ports at one
second, five sheets read. A whole build of its ground, depths and heights takes five and a half minutes on
four cores. The machine is not the cost. **The cost is the hand's: reading sheets, judging bodies, and
answering for every pinned day that moves.** Seven long days and 29 shipped scenarios lie there. No other
region has more than three scenarios, and the pinned long days are nearly all the Channel's.

| region | land over the tide at 3 seconds | heights, about | harbour patches | drowned cells in them | shipped scenarios calling |
|---|---|---|---|---|---|
| channel-west (built) | 3.4 M | 4.1 MB, and 2.2 at one second | 5 | 103,564 | 29 |
| channel-mid | 2.1 M | 2.5 MB | 6 | 26,872 | 3 |
| channel-east | 6.6 M | 8.0 MB | 8 | 17,598 | 1 |
| biscay-north | 3.5 M | 4.2 MB | 6 | 8,545 | 1 |
| biscay-south | 4.8 M | 5.9 MB | 7 | 32,246 | 2 |
| portugal | 3.6 M | 4.4 MB | 6 | 25,234 | 1 |
| strait | 0.6 M | 0.7 MB | 4 | 25,980 | 3 |
| madeira | 0.1 M | 0.1 MB | 2 | 148 | 2 |
| azores | 0.3 M | 0.4 MB | 3 | 13,632 | 1 |
| canaries | 1.0 M | 1.2 MB | 7 | 20,080 | 1 |
| salvages | 0 | 0 | 0 | | |
| mediterranean-west (Cartagena built) | 26.3 M | 32 MB | 4 | 13,752 | 1 |
| balearics | 11.2 M | 14 MB | 4 | 30,945 | 3 |
| gulf-of-lion | 7.8 M | 9.5 MB | 4 | 95,085 | 1 |
| ligurian-sea | 4.7 M | 5.7 MB | 6 | 104,353 | 1 |
| tyrrhenian | 11.4 M | 14 MB | 6 | 13,550 | |
| catalan-coast | 2.7 M | 3.3 MB | 3 | 33,370 | 1 |
| sardinian-sea | 2.8 M | 3.4 MB | 5 | 17,040 | 1 |
| tunis-coast | 3.0 M | 3.6 MB | 5 | 37,242 | 1 |
| sicily | 4.3 M | 5.2 MB | 20 | 166,387 | 1 |
| morocco-larache | 0.5 M | 0.7 MB | 2 | 117 | 1 |
| morocco-sallee | 8.2 M | 10 MB | 5 | 3,290 | 1 |
| morocco-mogador | 0.9 M | 1.1 MB | 2 | 2,837 | 1 |
| morocco-noun | 2.1 M | 2.6 MB | 0 | | |

The heights' sizes are worked from the western Channel's 1.2 bytes a cell at three seconds; the inland of
the Mediterranean's regions could be cut at the horizon's reach (section 7) and would shrink most. The
one-second pieces about the ports come on top, about 0.4 MB a port.

- **Cheap:** Madeira, the Azores, the Canaries, the Strait and Morocco. Little land, little drowned, no
  tide to speak of in the Mediterranean's and small ones in the islands', few days moved.
- **Dear by their ground:** Sicily, the Ligurian sea and the Gulf of Lion, with 20, 6 and 4 patches whose
  heads the grid drowned. High ground needs no sheet, so it is the tool's work and a reader's, not a
  search.
- **Dear by their tide and their sheets:** the Channel's middle and east and the north of Biscay. Every
  raise there is metres, every river's narrows can shut, and each port wants its sheet and its datum.
- **Dear by size alone:** the western Mediterranean, the Balearics and the Tyrrhenian, until the inland is
  cut.

### 9.4 A rule proposed: no creek stands dry (for after the gate)

In the western Channel's five patches about 180,000 cells of half a second that the land model has **under**
the highest tide stand **over** it on the chart: GEBCO's half-kilometre land lying across creeks, slips and the
edges of shores. None of the 24 named waters is shut by it, but a small boat would find a creek filled in.
- **The rule:** in a harbour's patch, a cell the model has under the highest tide, joined to the sea through
  such cells, stands no higher than half the mean level (a way's bank): it dries, and the tide covers it.
- **What it leaves alone:** the ground file's land, a patch's own polygons, and any cell deeper already.
- **What it needs first:** the works and made ground set aside (a modern basin is not a creek), and the count
  of each harbour's land and separate waters, old beside new.
- **What it costs:** one more pass of `tools/marks_ground.py` and one rebuild. It moves no road, berth or track
  known today; it would move what the lookout sees of low shores, so pinned days with them.
