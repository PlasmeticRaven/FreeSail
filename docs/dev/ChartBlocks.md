# How a chart block is built

For the six packages of milestone 6's chart line (39a to 39f: the Channel east, Biscay
north, Biscay south and Galicia, Portugal and Cadiz, Madeira, the Strait; spec M6 §26),
each a region on the pattern of package 35b (Roscoff's patch, the port file, the tiles
rebuilt) and of package 32 (the Channel west region whole). Package 38 made the chart
the whole manifest, so a block adds a region beside the others and touches nothing of
theirs: its tiles are built alone (`--region`), its features are indexed with every other
region's, its tide and its weather are rows in tables that already reach its water.

## What a block is

1. **The recipe**: an entry in `REGIONS` of `tools/build_charts.py`, the form every key
   of which is read (the comment above `REGIONS` says what each does): `title`, `bounds`
   (the region's box in degrees; the level-2 tiles that meet it are built whole, and the
   block's features must lie within it or within one of its harbour patches' boxes),
   `fetch` (the EMODnet subset: it must cover **the tiles** whole, not the bounds; a
   level-2 tile is 0.43° across, so the tiles reach past the bounds by up to that where
   the tile grid falls badly, and the harbour patches' level-3 tiles too: a quarter of a
   degree is not always enough, and `--check` says whether the box covers them; package
   39a's first box missed Dartmouth's by a fifth of a degree, and Biscay north's southern
   row starts 0.32° below its bound, package 39b), `harbours` (the level-3 patches as
   boxes, about 15′ by 15′ each, one per port of the block, named as the port file's road
   and the override name them), `sources` (the ids of `SOURCES` the tiles are cut from,
   in the order they are laid: EMODnet for the depth and the coast, GEBCO under it), and
   `fill_to_chart_datum: true` for every block from 39a on (below, "GEBCO's fill"; Biscay
   north, package 39b, was built beside 39a and without it, and wants a rebuild with it);
   with it, `fill_mean_level_m` where the block's gauges are held (package 39d: the
   world's mean level over a held block is a far gauge's, Le Conquet's 4 m over Portugal
   against the coast's 2, and raising by it turned the estuaries EMODnet lacks, the
   Guadalquivir to Bonanza, the Odiel, the Arade, into ground above low water; the
   figure is the block's own from its sources, said in the recipe's comment); and
   `skip_dry_tiles` where half the block is inland (package 39d: Portugal's 72 level-2
   tiles of Iberian land, 7.6 MB of its 21.7, have no water and are computed for the
   field and not written; the corridor answers there). The units of an override are
   `UNIT_M`'s; Tofiño's Spanish sheets are in `brazas` (six pies de Castilla, 1.6718 m,
   package 39d). Biscay south (package 39c) uses both: `fill_mean_level_m: 2.5` (the
   French gauges' 2.48 to 2.53 m; the Spanish ones' are not read) and `skip_dry_tiles`
   (its tiles of Castile, León and the Landes). **Not beyond the corridor** (package 79b):
   east of 1 W no corridor lies under the regions, so a dry tile left unwritten leaves a
   query there nothing at all; a block there writes every tile. A bound may be moved to its tile
   column's or row's edge to take in a mark at no cost in tiles, as Biscay south's west
   was to 9.33 W for Finisterre (the brief's 9.0 W left the cape out; the column from
   9.33 W meets 9.0 W already).
   A source not yet in `SOURCES` (Tofiño's sheets are period data, not a
   source of the tiles; a modern grid beyond EMODnet's reach would be) is added there
   with its licence id, which must be in `ALLOWED_LICENCES`, and the licence text under
   `docs/references/licences/`.
2. **The region in its chart**: the region's name appended to `CHARTS["atlantic-east"]["regions"]`,
   in the order the voyage sails them. The manifest's `charts:` lists the regions that
   are built; a region named and not built is listed under `regions_not_built`.
3. **The features file** `data/charts/features/<region>.yaml`, in the form of
   `channel-west.yaml` (its head says the rules: positions in the modern frame, checked
   against the coast and the shoalest cells; heights for the horizon; a light's `lit`
   dates; `dries_m` for a danger's head; `says` the line the log can say; `also` other
   names it goes by, for the orders alone). Every id is
   unique across the manifest (`check_region` refuses a clash), no `also` is a name another
   feature has in any region (refused too, whichever of the two is the block's: the chart
   would give the order to one of them without a word), every source in the
   references' form (`docs/references/README.md`: a work and its year, a section and a
   page; or a named modern reference), and the lights dated so that 1805 sees what 1805
   had. A danger's `extent_m` is a radius within which its head stands solid
   (`Chart.danger_under`: a ship within it with less water over the head than she draws
   is aground), so it is kept under a kilometre and laid over the foul ground itself, not
   over the water beside it (the Channel's largest is the Seven Stones' 1,500 m; package
   39b's first draft gave the Four of the Croisic five kilometres and the Boyart four,
   which closed the channel all ships take into the road of Aix). A mark that lies in
   another region's bounds goes in that region's features file, and is **not indexed**
   until that region's `index.json` is rebuilt from its file: the index is the other
   region's, which a block's build never writes; until then the mark is found by name
   and the lookout does not see it (39a's marks of Morlaix and 39b's of the Raz de Sein
   in `channel-west.yaml`; the lead rebuilt its index from the file at their merges,
   `build_index` over its features, and its counts in the manifest, no tile or coast
   touched). A block's own index is written by its build alone: marks added after the
   first build (the build is best made early, to fetch) are found by id and not by the
   lookout, nor a port's road by its note of the bottom, until the block is built again
   with `--skip-fetch` (package 39c, whose first tests failed so). **A mark whose kind
   changes and whose place does not** (package 94, the islets recast as islands) wants no
   build: the index holds the ids by their cell and no kind, so `build_index` over the
   features file gives the same bytes (say so, having run it), and the manifest's
   `features_by_kind` for the region follows the file, edited alone, no tile, coast or
   other region's entry touched. When the encyclopaedias refuse the build network for its rate (39b, 39c: every request answered 429), the
   lights' years are read from the Lighthouse Directory (R. Rowlett, ibiblio.org/
   lighthouse, a page a country's coast), which gives the year each station was first lit.
   The period's Spanish sources are on the Internet Archive in full: Tofiño's *Derrotero de
   las costas de España en el Océano Atlántico* (1789; A302201, the Universidad de
   Sevilla's copy, and bub_gb_04Yq4fsvB8gC), which covers Galicia, the Cantabrian coast
   from the river of Bayonne, Portugal to Cape Trafalgar and the Azores; and his *Atlas
   Marítimo de España* (A062039040, 46 sheets at about 7,500 by 5,000 pixels through the
   archive's IIIF server: among them the plans of Ferrol, Santander, Portugalete,
   Corcubión and Pontevedra, Cadiz's bay and Angra on Terceira). His soundings are brazas
   of two varas castellanas (1.672 m) at low water of spring tides, his tides in pies de
   Burgos; his longitudes are from Cadiz's meridian.
4. **The overrides** under `data/charts/overrides/<region>/`, one file per harbour patch
   read from a period sheet, each stating its `sheet`, its `source`, its `units`
   (fathoms, feet, brasses, metres), its `datum` in words and `datum_above_chart_datum_m`
   (the sheet's low water above the chart's LAT, in metres, from the modern tables: a
   number, which the check refuses when it is absent, since package 39b; before, a
   missing key was read as nought and passed), `datum_above_sure` (package 147: how sure
   that height is, one of `VERIFIED`, `AT SECOND HAND`, `FROM MEMORY` and `JUDGEMENT`,
   without which the check refuses the file), its `control_points` with their residuals,
   and its `patches` (depth, drying, land, sea polygons; a river's `ways`, below). **The
   sounding's sign**: a sounding `d` taken at a low water standing `above` over the chart's
   datum is ground at `above - d`, so the sheet's depth is shoaler on the chart by `above`,
   and a drying height `h` stands at `h + above` (package 147's step 4: built at
   `-(d + above)`, every patch lay too deep by twice the difference; truth 7-1017 reads
   every patch of every region from the built tiles). Where the datum's height cannot
   be read, there is no patch: the port file says `datum: unverified` instead. **A sheet's
   own terms are read on its source's pages** and kept under `docs/references/licences/`
   before anything is taken from it (the owner's word of 2026-12-22;
   `docs/design/Method-Coastline-Heights.md`, section 8). SHOM's
   Références Altimétriques Maritimes are readable from the build network as the WFS
   layer `RAM_BDD_WLD_WGS84G_WFS:ram_3857` of `services.data.shom.fr/INSPIRE/wfs`
   (GeoJSON, every station's NM, PMVE, BMVE; Licence Ouverte 2.0): the French and
   Biscay datums are read from it, not from memory.
5. **The port files** `data/ports/<port>.yaml` on package 35's machinery, with the road,
   the pilot's station, the nation and the port's state (Cadiz blockaded is a state of a
   port, M6 §26: `state: blockaded` with `blockade: by:`, `station:`, `since:` and
   `source:`, package 39d, closed to the blockaders' enemies, listed by
   `Ports.blockades()` for 6c's world's business; a scenario's `ports:` entry lays or
   lifts one); the nations index `data/nations.yaml` where a nation is new (Morocco,
   for Tangier). **Every spot that names a `feature:` repeats its `lat_deg` and
   `lon_deg` beside it**: a scenario with no `ports:` list (the gate-5b passages) loads
   every port file on the Channel's chart alone, where the block's features are not, and
   the spot falls back to its own position (without it the load is refused, and every
   such passage with it). A port of a block is loaded into the Channel's recorded
   passages that way: it moves no digest only while it is nowhere nearer to their tracks
   than the ports they had (the pilot and the readings take the nearest port), which a
   block far down the voyage is, and the Channel east was (package 39a). Where no period
   sheet is read for its harbour the file says `datum: unverified` (a top-level key the
   machinery does not read). The port is entered in the ports' index of
   `data/nations.yaml` (`ports:`, which `tests/test_nations.py` holds equal to the
   files), and `tests/test_ports.py` names the port files in a list: the block adds its
   own to both. Every road, anchorage and mooring has a note of the bottom (an anchorage,
   a road or a bottom feature with `bottom:`) within three kilometres (`test_tackle_orders.py`,
   on the whole chart), and every book the game ships names places of the whole chart
   (`test_log_lines.py`). `tests/test_ports.py` holds every port file to ten goods at
   least in its market, a yard's or a chandler's topmast and water, the three ratings
   of the crew pool and the pilot's four words (`channel`, `marks`, `anchorage`, `tide`):
   a small Moorish town has them too, judgement and said so (package 39f).
   **What was true only for some years is written in dated rows** (decisions 66 and 67;
   package 105, step 1). Beside `nation:` (79a's and 79d's form), a port file's `state`,
   `dockyard`, `closed_to`, `market`, `crew_pool` and `pilot` (`ports.DATED_KEYS`) may each
   be one value, as every file before 105 gives them, or a list of rows, each a mapping
   that names the key with its value for those years, its `since` and `until` (ISO days,
   either left open, both counted in, as the nation's rows are) and its `source`:

   ```yaml
   dockyard:
     - dockyard: {kind: chandlers, items: [...]}
       until: 1800-09-04
       source: "the Order's arsenal ... (the work, its page)"
     - dockyard: {kind: yard, items: [...]}
       since: 1800-09-05
       source: "..."
   closed_to:
     - {closed_to: [britain], since: 1798-06-12, until: 1800-09-04, source: "..."}
   state:
     - {state: blockaded, blockade: {by: britain, since: "1798"}, since: 1798-09-01, until: 1800-09-04, source: "..."}
   ```

   The row in force on the scenario's first day is loaded into the port's field: **the
   record seeds the port, and the port is then the world's** (decision 69, the lead's
   ruling of 2026-11-13; package 105 had the ports' tick put each key to the running day).
   Only a scenario that says `follows_history: true` has the record's rows as events: each
   row that begins or ends on a day is applied that day (`Port.on_events`, from
   `Ports.tick`), the holder's rows with them, and a key with no event keeps what play has
   made of it (a director's closure) until the next. Write the rows so that the first day
   of any year reads true; what follows in play is the world's. A day that no row covers reads
   the key as if the file gave none (no closures; the port open; the defaults of a pilot,
   a market, a chandler's and a pool with nothing in them): write a row for every year the
   game may be set in, or say why not. With no day (the harbour's lists) the first row is
   read. A `state:` row carries its own `blockade:`, laid over a top-level `blockade:`; a
   scenario's `ports:` entry goes over every row (its `state:` over each, its `closed_to`
   added to each). Rows that overlap, a row with no `source`, a day not in the ISO form and
   a row that ends before it begins are refused in words. **Every row is held to what one
   value is held to**: `tests/test_ports.py` reads each port's ten goods, its yard's or
   chandler's topmast and water, the three ratings and the pilot's four words on the
   loaded port, that is on its scenario's day only; a block whose ports give rows reads
   the same of each row (load the port on a day inside each), and a yard's `kind` is
   `yard` or `chandlers` in every row.
6. **The tide**: the block's gauges read from TICON's file (`TICON.txt` in the zip at
   doi.pangaea.de, as package 34 read it, by their coordinates; Vigo it has (package 39c,
   the IEO's and Puertos del Estado's series; its UHSLC series has every phase an hour
   early, a clock off: take the longest record and compare the others); whether it has
   Tarifa is **unverified** here and read when the block is built (package 39d
   read Cascais, Lagos, Huelva, Bonanza and Cadiz, and found no Leixões, Lisbon or
   Setúbal; package 39e Funchal, Ponta Delgada, Angra, Horta and Santa Cruz das Flores);
   the form is the eleven's: the record, the mean level above the
   chart's datum with its source, M2, S2 and N2), **in `gauges:` after the last, each with
   its `block:`**, the region of `data/charts/manifest.yaml` it serves (or a list of them,
   where a block became two or three), the eleven with none (package 89). **A block's
   gauge serves the positions within its own block's bounds and no other**: within the
   bounds the blend is the eleven within `reach_nm` and the block's gauges, by the
   inverse square as before; outside every block the eleven alone, so that a block's
   gauges move nothing beyond its water (until package 89 every block's were held under
   `held_gauges:`, since the blend took every gauge within 400 miles, and one gauge added
   at Brest's distance entered it at Falmouth and moved every recorded passage's digest).
   The loader refuses a `block:` that names no region or a region the manifest does not
   name, and a gauge with neither a block nor a mean level. A gauge's mean level not read
   stays null and is said unverified (or, as Sicily's six by the lead's interim answer of
   2026-11-13, is judged as M2 + S2 + N2 and marked JUDGEMENT where it stands, to be
   replaced by a published level when one is read; whether the older blocks take the same
   is settled at package 111's close, the levels measured first): it gives the blend its constants and not its level,
   and where no gauge of the blend has a level (the Strait's, the islands') the level is
   the eleven's there, as it was, which is the level the tiles' fill was raised by
   ("GEBCO's fill", below). **The fill raise reads the same water** (`mean_level_grid`,
   package 93: `Tide.constants_at` at each cell, the block's own within its bounds, the
   taper and the seams' gauges of package 94, the eleven alone outside every block), so
   that a block's land stands above its own high water; package 89 kept the eleven's raise until the blocks' tiles were rebuilt on
   it, which package 93 did, region by region (its notes give each region's figures). Each gauge lies within its block's bounds (`test_tide.py`
   holds it), and the bounds are the membership: water between two blocks' bounds that
   no region names reads the eleven alone, so abut a block's bounds on its neighbour's
   (the tiles' edge is not the bounds: `balearics` ended at 40.5 N under tiles to 40.56
   until package 89). **The block's test is that no recorded passage
   moves**: run them (below) before the gauges go in and after, and where a passage's
   water reaches into the block (a ship of its other sail patrolling across the block's
   bound) say which, with the old digest beside the new, for the lead to rule; never
   re-pin to make it pass. Bournemouth and Portsmouth (package 39a) lie in `channel-mid`,
   whose water west of 1 W the rule keeps the eleven's, and were held under
   `held_gauges:`, read by nothing, by the lead's ruling of 2026-10-30. **A tide region**
   (package 94): the manifest may carry, under `tide_regions:`, a region with a title and
   bounds and no tiles, for the gauges' membership alone; `Tide.region_bounds` reads it
   beside the chart's regions, a gauge's `block:` may name it, and nothing of the chart
   reads it (`Chart` and `load_chart` read `regions:` and `charts:` only). It is written
   from `TIDE_REGIONS` in `tools/build_charts.py` at every build, beside `REGIONS`, so
   that a region's rebuild keeps it (the manifest is written whole and drops a key the tool
   does not know). The first is `solent`, 50.62 to 51 N and 2.2 to 1 W (judgement from the
   gauges' places and the Wight's shores: Bournemouth twelve miles inside its west bound,
   Spithead nine inside its south, and north of 50.6 N, where the eleven's water a mile
   west of 1 W is a truth's), and Bournemouth and Portsmouth serve it (`block: solent`):
   Spithead has Portsmouth's tide within minutes where the eleven's blend was four hours
   and a half wrong. **The rule of the seams** (the lead's ruling of 2026-10-30,
   package 94): a gauge serves its own block, and also a block whose seam with its own
   lies within the taper's band (ten miles) of the gauge, the water a cable either side of
   a seam being the near gauge's; its `block:` a list then, its own block first
   (Portsmouth's `[solent, channel-east]`, the Isle of Aix's `[biscay-north,
   biscay-south]`, Cadiz's `[portugal, strait]`; `test_tide.py` holds it over every
   gauge). A block that adds a gauge within ten miles of a seam with another block lists
   that block too; the taper smooths a block's open edges, the rule the seams near a
   gauge, and a seam between two blocks far from every gauge stays a step (a finding). **A block with no gauge of its own** (the lead's ruling of
   2026-11-11, package 104): where no gauge lies within a block's bounds (TICON has none on
   the Algerian coast east of Algiers, on Tunis's, or in the open sea between Minorca and
   Sardinia), the seams' rule alone leaves the block no block of the tide's and its water
   the eleven's, the nearest far gauge's (Saint-Malo's M2 of 3.7 m and mean level of 6.83 m
   over the Sardinian sea): the fault, not the rule to keep. Such a block is served by its
   neighbours' nearest gauges within the reach, each listing it after its own (Mahón's
   `[balearics, sardinian-sea, tunis-coast]`, Carloforte's `[tyrrhenian, sardinian-sea,
   tunis-coast]`, Cagliari's `[tyrrhenian, tunis-coast]`), the level the blend's of those
   that have one (Mahón's 0.20 m there); `test_tide.py`'s seam test names the gauges so
   ruled beside the band's, and a test proves nothing outside the gaugeless blocks moves
   (the membership is by bounds). Decide it before the build: the fill raise follows the
   tide. **The seam's taper** (package 94): where a block's bounds meet charted
   water no block holds (a region's or the corridor's: 1 W where channel-mid meets
   channel-east, 48 N where Biscay north meets the Channel west, Biscay's and Portugal's
   ocean edges; not a seam between two blocks, and not an edge beyond which nothing is
   charted), the block's water rises over `SEAM_BAND_NM` (ten miles, judgement) inside it
   from the eleven's alone to its own, each constituent's amplitude and phase and the
   level by the smoothstep of the distance's fraction (`Tide.taper_at`, `open_edges`);
   where the eleven are beyond their reach (Portugal's and the islands' ocean edges, the
   Strait's) there is no honest water to taper toward and the block's own stands to its
   edge. Outside every block nothing changes. A block's gauge or port within the band of
   an open edge reads the taper's water, not its gauge's own whole: keep the ports and the
   gauges a block is tested by ten miles inside an open edge, or say which are not
   (package 94 tabled them: Concarneau's gauge 7.6 miles from 48 N across Brittany's land,
   Selsey Bill and the Owers within the band of 1 W).
   The stream areas in `data/tides/streams.yaml`, each with `chart: <region>` (and,
   for an area with no polygon, `bounds:`) and its `book:` in the period's form
   (`tests/test_tide.py` holds every statement to it: the set to a point, the springs to
   the half knot, the neaps half the springs unless the period gives both rates,
   `PERIOD_RATES`), are looked up first-match: an area within another's polygon goes
   before it (the Raz before the Iroise), and the block's areas go before `mid-channel`,
   whose statement in the directions has no polygon and answers within its own
   `bounds:` (package 39d; it had answered for every position within the limits).
   `book_limits` is a list of boxes since package 39d, each block appending its own (39a
   took the first box east to 1 W, 39b south to 45.9 N and east to 0.9 W; one box over
   the Channel and Portugal would have taken in the Western Approaches west of 7 W and
   Biscay south between): give the block an area over its whole box (Portugal's
   `portuguese-coast`, after its bars and rivers; Biscay south's `open-bay-south`, after
   its passes and narrows, package 39c) so that no position of the box is
   without a statement. **A constant current** under the
   tide (the Strait's inset from the Atlantic) is an area's `current:` (`toward_deg`,
   `kn`), added to the tidal stream as a velocity, and its `book:`'s `current:` (`set`
   to a point, `kn`), which the master works into his account as one more course
   (package 39f; `StreamArea.current_kn`, `BookStream.current_kn`); an area that names
   none has none. Keep the polygons off the water
   the recorded passages' other sail use (the naval cruise's Diamond within eight miles
   of 48 N 4 55 W and Harpy within ten of 47 50 N 6 W; the merchant passage's Palinure
   from the Raz and Hirondelle from Sein), or their digests move with them. The places
   of the master's epitome in `establishments.yaml`, Norie's and Moore's, with
   `rise_judgement` where the period gives no rise: such a rise is the world's spring
   range at the place to the foot (`test_tide.py` holds it), which over a block is the
   block's own gauges' (package 89: the places whose judged rise moved with the block's
   water are listed in its tuning notes, old beside new), and beyond the reach of every
   gauge and every block the nearest gauge's alone: give the period's rise where a pilot
   has one. The eleven gauges and their figures do not move, and a block's gauges'
   figures do not move once read.
7. **The weather**: nothing, unless the block's water lies in no box of
   `data/weather/climatology.yaml` (the four boxes do not cover the corridor whole:
   35 to 36 N east of 9 W, the Strait's southern half and the Moroccan coast, lies in
   none, and takes the nearest, Portugal's, by `Climatology.box_at`; package 39f); a block
   that reads a printed climatic table replaces a PROVISIONAL row and says so in the
   row's `note`.
8. **A scenario** `data/scenarios/<block>.yaml` that sails the block's stretch (a free
   passage, not a gate's), with `chart: atlantic-east` and a position in the region.
9. **The build**: `python tools/build_charts.py --region <region>` fetches the sources
   into `.cache/charts` (the network through the proxy reaches GEBCO's and EMODnet's
   services), builds the region's tiles at levels 2 and 3 and its coast and index,
   prints the checks (below), and writes the manifest with every other region, the
   corridor and the sources' earlier fetches carried over as they were (since 39a and
   39b each source's records of the files this run did not fetch are kept before this
   run's: a `--region` build had dropped the corridor's GEBCO extract and the other
   regions' subsets, the Channel's GEBCO extract among them). **The seam** (below): a
   tile another region of the manifest lists is that region's, and the build neither
   writes it again, lists it nor draws its coast (`tiles_listed_elsewhere`). After the build
   `git status` shows no change to any tile, coast or index file another region lists.
   The tiles are committed (the owner's ruling 5; a region is about 12 to 18 MB, but a
   region that is mostly open sea costs more: the Azores' 153 level-2 tiles are 40 MB,
   package 39e, below). **The 40 MB rule is in MiB** (the lead's ruling of 2026-11-13): a
   region's level-2 and level-3 tiles by the manifest's bytes, under 40 × 1,048,576 (the
   Azores' 40.3 million bytes are 38.4 MiB). **Every tile is written by `save_tile`** (package 39e), its zip
   entries dated alike, so that the same arrays give the same bytes: from 39e on a
   rebuild's byte-identity means array-identity, and a tile that changed in its bytes
   changed in its arrays. The tiles written before it keep their bytes (numpy's
   `savez_compressed` dated each entry with the clock) until they are rebuilt. **Every tile's
   record holds its bytes and its SHA-256** (package 147), which the audit's check (i) reads
   the files against, and a build stops at a tile of another region that is not its record's.
   **A region rebuilt loses its heights**: the land's heights were held on the last build's
   land, so the build drops their layer from the manifest and says so, and each of the region's
   pieces is built again after it (`tools/build_heights.py --piece ...`; without them the view
   there has no hills, and the heights' truths fail). **A region with a ground file**
   (`data/charts/ground/`) is built with it as it stands; a change of an override, of the tide's
   table or of the land model that could move it wants the three runs of "A harbour's waters"
   below. The manifest is moved into place at the build's end, so a build that dies leaves the
   last one, whose checksums then tell which tiles it had written.
10. **The tuning notes' section** and the report to the lead, as every package.

## The checks a block must pass

Printed by `python tools/build_charts.py --check <region>` without fetching (and at
every build of the region), each line saying what passed and `FAILED:` what did not,
the tool refusing to build on a failure:

- **the allowed-licence test**: every source the recipe names is in `SOURCES` with a
  licence in `ALLOWED_LICENCES` (public domain, CC BY 4.0, Licence Ouverte 2.0, OGL 3.0,
  LGPL 3.0, the named Histolitt permission; never ODbL);
- **features within the region's bounds**: every feature's position inside `bounds`;
- **ids unique across the manifest**: no feature id of the block is in any other
  region's file;
- **every feature's source in the references' form**: a work and its year, or a named
  reference (Trinity House, an encyclopaedia page with its date read, the modern chart,
  the study, an RMG or SHOM record);
- **the harbour patches' datum stated**: every override has `datum`,
  `datum_above_chart_datum_m`, a number (since package 39b: before, a missing key was
  read as nought and passed), and `datum_above_sure` (package 147);
- **the fetch box covers the tiles whole** (packages 39a and 39b): every level-2 tile
  that meets the bounds, the seam's included, and every harbour's level-3 tile lies
  within `fetch`;
- **the tiles another region lists** (packages 39a and 39b): how many of the block's
  tiles another region of the manifest lists, which stay that region's, not written and
  not listed (`tiles another region lists: n kept`, at the check by level and again at
  the build);
- **the shore swept for GEBCO's fill** (spec M5 §33 item 16): at the build, the cells
  where EMODnet has nothing and GEBCO's fill reads water shallower than three metres,
  clustered and printed largest first, for the block to patch (a town, an islet) or to
  say are water. With the fill raised to the datum (below) what is left is mostly real
  water EMODnet lacks: the Channel east's ten largest were Poole, Christchurch,
  Portsmouth and Langstone harbours, the Fleet behind the Chesil Beach, and the foot of
  Sark's western cliffs. On a low coast it finds the marshes and the lakes behind the
  shore (Biscay north: the Brière, the lake of Grand-Lieu, the Marais poitevin), closed
  from the sea and left as water, said in the notes; Biscay north, built without the
  raise, also shows the fault the raise mends: GEBCO's land, its heights above mean sea
  level read as above LAT, stands as ground that dries, and at high water springs the
  model floods the marsh behind a dyke.

## A harbour's waters, its ways and its ground (package 147, as built)

A harbour's patch has three things beside its polygons, wanted where the grids are too coarse
for a river or have drowned the hills.

- **The waters, named first** (`tools/chart_waters.yaml`; the audit's check (j)): each river,
  pool and sound a ship may want, with a point in it, a point in the water outside it, the
  band its least depth on the best way in must fall in, and the sheet that says so. Write
  them before the patch is touched: a raise of the land can leave every road and berth as
  deep as it was and shut a river at its narrows (step 4 left fourteen of twenty-five shut).
- **The ways** (`ways:` in the harbour's override): a river cut along its own line, from the
  open water inward, `[lat, lon]` a bend and `[lat, lon, depth]` a sounding. Each piece stands
  at the sounding nearest along the line, and the pieces part midway between. The way is
  joined at every level whatever its width, and takes its sheet's depth whether the grid is
  shoaler or deeper. Its bed between the channel and the shore is the ground file's, and no
  bed's bank is laid in the channel of a way before it. A river outside every harbour's patch
  is cut in the region's 3" cells, with no bed (the Aulne, the Dart). Truth 7-1017c reads
  every way back from the tiles at its own soundings.
- **The ground** (`data/charts/ground/<region>.yaml`, written by `tools/marks_ground.py`, never
  by hand but for each entry's terms): what the chart holds as water and the period had as
  land. A body holding a mark, a trim of a polygon drawn over a hillside, an island by its
  sheet's outline, and a harbour's high shores; and as water, the beds of the ways. The rule
  for the shores opens the hills by 45 m, so **an islet narrower than ninety metres is not
  found by it**: name it as a body. A body outside every harbour says `level: 2`. What the land
  model has not either is a `kind: land` patch by a harbour (the castle of the Taureau), and in the
  open sea an islet's own ground by its feature, `grid_lacks: true` (below). **Ground given in a
  fairway moves ships.** Land is a shore to the captains' planner, which keeps three miles off it;
  a rock is a danger to a ship's guard, which puts her about for one the planner let her line pass
  a cable from. So after any such ground read a table of passages, old beside new, and sail truth
  7-200 (the Eddystone was tried both ways in package 147 and taken out both times).
- **The marks stand on ground.** An islet, a headland, a castle or a lighthouse whose source
  has it above the highest tide can be sailed over where the grid has it as water: the
  audit's check (g) finds each one in a region whose land has its heights (`g-drowned`), and truth 7-1087
  holds channel-west to it. Where the mark itself is off its islet, move the mark, and keep the old
  point in its source; then sail the pinned days, for a mark moved is a fix moved.

The ground is derived from the chart as it stands without it, so a change of an override that
touches it is three runs, in this order (`--region` and the harbours as for any build):

    python tools/build_charts.py --region <region> ... --no-ground
    python tools/marks_ground.py --region <region> --cache <the land model's tiles>
    python tools/build_charts.py --region <region> ...

and then the region's heights, piece by piece (`tools/build_heights.py`). The manifest lists the
ground a build laid, and the ground tool refuses a region that lists any, so a skipped first run
is told; it refuses too a tile that is not the manifest's and a tile of the land model that is
not in its cache. Where a way was added or moved it writes the ways' beds first and asks for the
first two runs again, the chart it read having been cut to the old ones. The ground raises the chart and never lowers it.

Made ground later than the period goes back to water as a patch's polygon, `kind: sea` at a
sounding or `kind: drying` where the sheet has a flat, and never by the ground file.

**What guards a built region, and where.** The count of each harbour's land (truth 7-1012) and the coast drawn
afresh and compared (7-1013) stand over channel-west alone: a cell of water made dry elsewhere, recorded and
redrawn, is found by no test. Each other region gains both with its own heights' step. The tools themselves are
held by `tests/test_chart_tools.py`, rule by rule, and by `tests/test_chart_build.py`, which builds one small made
region from end to end in five seconds: run both after any change of a tool.

## The seam, and GEBCO's fill (package 39a)

**The seam.** The level-2 tiles are on one grid for every region (a tile's corner is a
whole multiple of 1,536″ from 90 S and 180 W), so a region's edge column may meet its
neighbour's bounds too: channel-west's easternmost column runs from 3.36 W to 2.93 W.
A tile another region of the manifest lists is that region's: the block's build computes
it with its own block (so that the distance field knows the shore across the seam:
Lyme's cliffs lie in channel-west's column, a cable from channel-mid's first) but
neither writes it, lists it nor draws its coast (`tiles_listed_elsewhere`, where the
region's tile lists are made; `_build_level`'s `taken`). The neighbour's tiles and its
manifest entry are not touched, and `git status` shows it: nothing of channel-west's
changed when channel-mid was built. The other side of the seam is the neighbour's: its
field knows only its own block, so within a cable or two of the seam it may give a
shore farther than the true one, until the neighbour is rebuilt (a finding, not a fix).
Abut the bounds on the neighbour's (3 W, 48 N) rather than overlapping them: the
features of the two then never share a box, and a query takes the one tile there is.
**Two neighbours built at once** (packages 39d and 39f, abutting at 36.4 N, neither in
the other's manifest): the tiles that meet both bounds (the Strait's two of the row from
36.29 N west of 5.92 W, which hold Cadiz bay) are built by both branches, and the seam
rule cannot keep them one region's until one is merged. The branch merged second
rebuilds its region against the merged manifest (`--region`, `--skip-fetch`), so that
the shared tiles stay the first's and are dropped from its own list; merge the block
whose water the shared tiles hold first (Cadiz's patch is `portugal`'s). Done so for the
Strait (package 39f, after 39d's merge): its files of the two tiles taken as
`portugal`'s at the merge, the region rebuilt, the check printing "2 kept".

**An isle the grid lacks.** EMODnet's sixteenth of a minute interpolates its soundings
across an isle a few hundred metres long, so the tiles have water where Santa Clara at St
Sebastian, Mouro at Santander and the Estelas stand forty metres high (package 39c): the
block's features give such an isle as an **`island` with `grid_lacks: true`**, its
`height_m` and an `extent_m` of its size (under a kilometre, laid over the isle as a
danger's is), so that a ship cannot sail through it (package 94; the blocks before gave
it as a `rock` of its height, and the lookout called it "a danger"). The keel takes it as
it takes a rock that stands above the water (`Feature.is_ground`, `Chart.danger_under`),
the pilot and the captain's chart name it on the line as a danger (`Feature.is_hazard`,
`Chart.line_passes`, `dangers_ahead`, `dangers_near`), the lookout makes it out as land
and calls it by its name, and stands into it by its extent though the tiles have water
there. Which kind is the source's: an isle or an islet by the pilot's words is an island,
a rock above water by his words a rock of its height (79c's and 79d's recast so, each by
its source line: the Fourmigues of Giens, the Boute of Gourjean, the Formiche of
Grosseto, the Toro, the Catalano and the Botte of Ponza stay rocks). An island the grid
holds is the tiles' ground and the feature's mark alone, `grid_lacks` absent, its
`extent_m` if any the isle's size and read by nothing (Belle Isle's nine kilometres). A
land patch is better, where a sheet can be read with its datum.

**A harbour patch whose land the grid smears keeps the eleven's raise until a sheet is
read, said so** (package 93, the lead's ruling): where EMODnet has no sounding over a
harbour's shores and GEBCO's fifteen seconds smear them some metres under mean sea level,
the block's own water lays them under and opens a harbour the real land closes; the patch
takes `fill_raise: eleven` in its recipe box, its comment naming the cause and the sheet
wanted, and its port file's head says so beside `datum: unverified`. Within the box the
cells are as they were built on the eleven's raise, outside it the block's water. Agincourt
Sound is the one case (the islands about it; Ryves's survey of 1802 the sheet wanted).

**GEBCO's fill.** Where EMODnet has no value (the land, mostly, and some harbours and
lagoons it does not survey) the tiles take GEBCO's height, which is about mean sea level,
while the levels are about LAT. Read against LAT that height is low by mean sea level's
height above LAT: at St Malo, where that is 6.8 m, the low land behind the town and the
marshes of the Cotentin read as drying ground under three metres, and were covered at
high water. A recipe with `fill_to_chart_datum: true` raises the fill by the world's own
mean level there, so that a low shore stands as high above the world's high water as it
does above the sea's (package 39a: the sweep's suspects fell from 37,348 cells to 2,772).
Channel-west's recipe has not the key, so its tiles, if rebuilt, come out as before (the
Roscoff town patch was the same fault mended by hand). Every block from 39a on sets it,
Biscay north since package 93 (built without it by 39b, its sweep found 34,053 cells in
267 places, the marshes behind its dykes flooding at high water springs; with it 3,808 in
133).
**The raise is the world's mean level at each cell** (`mean_level_grid`, package 93):
at each cell of a grid of 0.05 degrees `Tide.constants_at` itself, one source of truth
(the lead's ruling after package 94): the gauges that serve the cell (the block's own
within its bounds with the eleven, and a neighbour's gauge within ten miles of their seam),
the seam's taper within a block's open edge, the level the blend of the gauges that have
one, the eleven's where none has (the Strait's, the islands', the Tyrrhenian's, whose
gauges' levels are unread); outside every block the eleven alone, as every tile there was
built. The tool reads neither the gauges nor the manifest a second time: a change of the
tide's rule moves the raise with it, and the blocks it moves want rebuilding. Until package 89 a block's gauges
were held and the world's level over a block was a far gauge's (Le Conquet's 3.98 m over
Portugal and the Strait, Saint-Malo's 6.83 over the Balearics), so the blocks' land was
raised by it: the Mediterranean's six metres and more above its true water, its harbours
and lagoons EMODnet lacks (Port Mahon's inner harbour, Toulon's inner road, the Camargue,
the Albufera) dry land; Portugal's and Biscay south's recipes set their own figures
instead (`fill_mean_level_m`, 2.0 and 2.5 m), which package 93 took out for the rule.
Package 93 rebuilt every block whose raise the rule moves, one region a commit with a
control first (the head's tool on the same fetch giving the committed arrays), its
notes the figures region by region; Madeira's and the Azores' raise the rule does not
move, and they were not rebuilt. **Mind the coarse shore**: where EMODnet stops short of
the shore and GEBCO's fifteen seconds smear an island or a harbour's side under mean sea
level, a far gauge's raise had stood it up and the true water lays it under (the islands
about Agincourt Sound; the rule above, "A harbour patch whose land the grid smears");
measure a block's truths of its shore after a rebuild.
**EMODnet's `elevation_max` is empty in places** where `elevation` has a value
(over the Laja of Conil, package 39f): a check of a rock's head against the shoalest
sounding falls back to the mean grid there.

**Blocks built at once (packages 39c to 39f).** The neighbours' seams fall inside a
row of tiles: Portugal's northern row (41.84 to 42.27 N) and southern row (36.29 to
36.72 N) straddle Biscay south's 42 N and the Strait's 36.4 N. Built in parallel, neither
neighbour is in the manifest, so each block writes the row's tiles and lists them (four of
them both Portugal's and a neighbour's: `2/150624_-32064` and `-33600` with Biscay south,
`2/130656_-22848` and `-24384` with the Strait); at the merge the
lead keeps one listing (the seam rule makes the region that listed a tile first its
owner, whatever the regions' order), and the files of the other block's copy of those
tiles are dropped: Portugal was merged first, so Biscay south (package 39c) took
Portugal's two files at the merge, dropped its own listing of them, and rebuilt with
`--skip-fetch`, whereupon the rule kept them Portugal's. The copies differ
only by each block's distance field, its patches and its fill level. A mark across a
neighbour's bound goes in the report for the lead, not in a file that does not exist yet
(Portugal's Sancti Petri, Cape Roche and Trafalgar are the Strait's).

**The sources' reach from the build network (package 39d).** Wikimedia's API refuses
the build network for its rate (429, minutes at a time) when several packages ask at
once; the encyclopaedia's pages were read one by one through the session's own web
reader instead. The Internet Archive serves Tofiño's *Derrotero* (1789) in three OCR'd
copies and his *Atlas Marítimo* (the Universidad de Sevilla's copy, `A062039040`,
Public Domain Mark) at full resolution through its IIIF service
(`iiif.archive.org/iiif/<item>$<page>/<x,y,w,h>/<width>,/0/default.jpg`, the v3 path
answering 404). Puertos del Estado's REDMAR reports (`bancodatos.puertos.es/BD/informes/
globales/GLOB_2_3_<station>.pdf`, the stations' codes in `INT_3.pdf`) give a Spanish
gauge's mean level and LAT above its zero: the datum's height for a Spanish patch.

A block's test file asserts the same of its own files through `tests/test_chart.py`'s
helpers (the manifest's licences, the sources cited), and adds the block's own truths:
a landfall on its coast by day and by night, a depth in its road, a tide at its gauge
within the atlas's figure (once its gauges are blended), the scenario sailed. Several
tests of the whole chart were written when it held the Channel alone (its regions, its
features, the seam off Penmarch over the corridor, the directions' limits, the stream
areas' chart, the port files' list): a block updates them to hold its region beside the
others, as 39b did.

The recorded passages are the proof that a block moved nothing of the Channel: run
`python -m pytest tests/test_known_truths.py --slow -n 4` whole. A `-k "gate_5b or
gate_5c"` selects the tests by their names and not by their fixtures, and so runs one
test of the passages' many (39b found it so).

## The worked example: the Channel east block (`channel-mid`, package 39a, as built)

The recipe as built (the outline in spec M6 §26 had the west bound at 4 W, overlapping
channel-west by a degree, and the south at 49 N, leaving St Malo out; the brief abutted
the block on channel-west at 3 W and the build lowered the south to 48.5 N):

```python
"channel-mid": {
    "title": "The Channel east, Lyme Bay to the Needles, the Channel Islands and St Malo",
    "bounds": {"south": 48.5, "north": 51.0, "west": -3.0, "east": -1.0},
    "fetch": {"south": 48.15, "north": 51.30, "west": -3.70, "east": -0.70},
    "harbours": {
        "dartmouth-torbay": {"south": 50.30, "north": 50.50, "west": -3.62, "east": -3.47},
        "portland-weymouth": {"south": 50.50, "north": 50.64, "west": -2.50, "east": -2.38},
        "guernsey": {"south": 49.40, "north": 49.52, "west": -2.60, "east": -2.42},
        "jersey": {"south": 49.15, "north": 49.23, "west": -2.22, "east": -2.05},
        "alderney": {"south": 49.68, "north": 49.75, "west": -2.28, "east": -2.15},
        "st-malo": {"south": 48.60, "north": 48.70, "west": -2.12, "east": -1.98},
    },
    "sources": ["emodnet_dtm_2024", "gebco_2025"],
    "fill_to_chart_datum": True,
},
```

**A neighbour's water.** Dartmouth and Torbay (3.5 W) and Morlaix (3.83 W) lie in
channel-west's bounds. Where channel-west lists no level-3 tile the block may patch the
harbour and keep its marks in its own features file (the bounds' check takes a harbour
patch's box as the block's): Dartmouth and Torbay are channel-mid's, their marks never
read by a scenario on channel-west's chart alone, which keeps the recorded passages'
digests safe. Where the block patches nothing (Morlaix) the marks go in the
neighbour's features file, which is data and no tile; but **the neighbour's index**
(`features/<region>.index.json`) is then stale, and the runtime reads the index when it
is present (`Chart.__init__`): the marks are found by id (a port's spots) and not by the
lookout until the index is rebuilt. The brief forbade touching channel-west's index, so
package 39a left it and reported it: a decision for the lead (rebuild the index, one
file, which moves no digest while the marks are out of every recorded passage's sight;
or make the runtime index a feature its region's index lacks).

**The period data, as read.** Bellin's 'St Malo et environs' (Petit Atlas Maritime t. V
no. 44, Rumsey 6903.531) at full resolution through the IIIF server: a harbour plan,
georeferenced by five control points (residuals 71 to 102 m), the road and the Rance's
mouth patched at his soundings; his sheets of the islands (t. V nos. 39 and 40, Rumsey
6903.526 and .527) are coastal charts at four common leagues to the scale, with no plan
of a road, and no patch rests on them. Mackenzie's survey of the coast east of Plymouth
was not found from this machine (the RMG's collection search answered the keywords
with unrelated objects); Dartmouth's patch rested on Imray 1874's depths in the Dart,
which EMODnet's grid smooths to two or three metres (package 147 found Collins's sheet of
1693, and laid the river in its own bed at his soundings: carried fault 266). The directions
are Faden 1793 (in
period exactly, with Captain Dobree's directions for the islands), White 1835 (his own
survey of the islands from 1813) and Imray 1874; the lights' dates from Trinity House's
pages and the French encyclopaedia's (the Casquets 30 October 1724, Portland 1716, the
Needles' cliff-top tower 29 September 1786, Hurst 29 September 1786, Barfleur November
1775, Fréhel November 1702; the Start 1836, Berry Head 1906, St Catherine's 1838, Anvil
Point 1881, Alderney 1912 not yet). EMODnet's grid has no breakwater at Portland, Braye
or St Peter Port and no barrage across the Rance: at its sixteenth of a minute the
modern works are not in it, so the 1805 roads need no patch to remove them; what a
patch is for here is a depth the grid smooths (the Dart) or that has changed (the
Rance's mouth, four metres deeper in Bellin's day).

**The tide, as read.** TICON's file holds, in the block's water, Weymouth, St Helier,
Saint-Malo and Cherbourg (four of the eleven, their figures again to the centimetre) and
Bournemouth and Portsmouth (held, above; the Solent's since package 94); no gauge at St
Peter Port, Dartmouth or Portland. The streams of the Race and the Swinge are White's own (half-ebb to half-flood
south-westward, seven knots and more at springs); the Russels' hour Faden's; Portland's
hour Bowditch's; the rest judgement, marked.

What the block need not do: nothing of `freesail/` changes for a block, unless its
water wants a rule the engine lacks, which is a finding for the tuning notes and the
lead, not a patch in the block.

## The Channel's east block (package 79b, as built)

`channel-east`, 49 to 51.5 N and 1 W to 2.5 E, abutting `channel-mid` at 1 W: the seam's
column (1.23 to 0.80 W) is channel-mid's, six tiles kept; Spithead's and Poole's patches lie
in channel-mid's water where it lists no level-3 tile, and are the block's with their marks,
as Dartmouth's were 39a's. What it found, for the next blocks:

- **The world's tide can be wrong inside the Channel.** Dover is one of the eleven, and yet
  the blend east of the Wight sets Weymouth's and Cherbourg's small ranges against Dover's:
  the world's range at Newhaven and Dieppe is a fifth of the gauges' own. The block's
  gauges are held as every block's; a block of the Channel itself shows the held gauges'
  cost most, and its master's rises where the period gives none (the 37j rule) are the
  blend's and too small: give the period's rise wherever a table has one.
- **Norie's Table XLI of 1805 is legible in the page images** (Internet Archive
  `norie-1805-a-new-and-complete-epitome-of-practical-navigation`, pp. 248 to 252, the
  IIIF server at 800 pixels when 1,200 answers 504): the hours and rises of every English
  and French Channel place a block wants, the better table's own; and his 'Examination of a
  Young Sea Officer' (pp. 299 to 302) lists the lights on the coasts of England and France
  in 1805, which settles what 1805 sees on a coast where the encyclopaedias are silent.
- **The modern ports are the grid's land**: the Havre's industrial port, Dunkerque's Port
  Ouest and Dover's Western Docks are land or dredged water in EMODnet's grid where 1805 had
  sand, beach and shoal; the grid has no breakwater at its sixteenth of a minute. Without a
  sheet read with its datum there is no patch: say so in the port file's head.
- **A stream area is the period's statement of a water**: the Looe's three knots belong to
  the channel within the Owers, and drawn over the water outside them they set a ship
  going outside, as the pilots would not have it, two miles out in her account.
- **A block's chart may cross the meridian**: `Chart.bounds_words` now says so.
- **The pilots' texts go under `docs/references/pilots/`** with their README row (the
  brief's rule from 79b on), read as data; a sweep for identifiers will meet star names in
  the old navigators' tables (Gemini, Canopus) and an OCR's F for the T of "Table" (corrected).
- **The lookout calls the nearest marks first**: a truth of what a ship sees at a road asks
  the chart's `in_sight` for the farther high marks, the calls being a few a sweep.

## The Mediterranean west (package 79c, as built)

`mediterranean-west` (35 to 40.5 N, 5 W to 0.05 E, abutting `strait` at 5 W) and `balearics`
(the same rows, 0.05 E to 4.5 E; its north bound 40.56 N since package 89, its tiles' edge
and the Gulf's south bound, where it was 40.5 and the strip between answered to no block's
tide): one block of the brief's, built as two regions by the
lead's ruling when it measured 57.5 MB in one. What it found, for the next blocks (79d's
Gulf of Lion and Tyrrhenian among them):

- **Measure before committing, and plan the regions by the 40 MB.** A Mediterranean tile of
  open deep water is 125 to 130 KB (the multibeam relief compresses badly, as the Azores'),
  and a box of five and a half degrees by nine and a half is some 320 level-2 tiles: half of
  them all land (Andalusia's and the Rif's interior, 15 MB) and a third open sea. A seam
  between two regions of one block is drawn at a tile column's edge (0.05 E here, the column
  from 0.37 W to 0.05 E meeting both bounds and kept by the region built first); east of 1 W
  no corridor lies under them, so every tile is written, land and deep sea alike.
- **The world's tide over the Mediterranean is a far gauge's** while the block's gauges are
  held: Le Conquet's over the Alboran and **Saint-Malo's over the Balearics** (the nearest
  of the eleven), so `fill_to_chart_datum` raises GEBCO's fill by 6.83 m there and the
  world's range is metres where the sea's is a foot. The block keeps the world's level, as
  the Strait's recipe does (the land must stand above that tide's high water). The master's
  epitome takes its rises from the pilots (a foot or two; Málaga's three, Purdy 1826) and
  its hours from the block's own held gauges' establishments, not the world's.
- **Spanish gauges' mean levels**: Puertos del Estado's REDMAR reports (`GLOB_2_3_<code>.pdf`,
  the codes in `INT_3.pdf`) give the NMM and the lowest astronomical tide on the gauge's
  zero in their "Referencias de nivel del mar": the level above LAT is their difference
  (Málaga 3546, Motril 3543, Almería 3545, Melilla 3510, Ibiza 3856, Formentera 3855, Palma
  3851, Alcudia 3853, Mahón 3860).
- **Isles the grid lacks**, again (39e's finding): Alboran, the Hormiga off Cape Palos, Isla
  Grosa, the Isla del Aire and Port Mahon's harbour islands are water in EMODnet's grid;
  each a rock of its height with an extent then, an island the grid lacks since package
  94. A harbour's islands so smoothed become shoals in its channel (the Isla del Rey a ridge of 9 to 11 m): place them by the period's plan
  of the entry and keep the pilot's passage open.
- **Draft positions from memory miss by a kilometre** on a coast the builder does not know
  well: the features rule moves most within its reach, but render each harbour with its
  marks over the tiles' land and water before trusting it (Mahon's entrance marks came out
  a kilometre south of the mouth, its islands pushed onto the south shore by "the nearest
  land").
- **A region the business can people** wants the same good dear in one of its ports and
  cheap in another by the price ratio's least (1.3): with every port's market alike the
  region draws no trader at all; the Barbary grain (Oran's and Algiers' wheat in the Spanish
  ports' markets) was the period's trade that gave this block its routes.
- **The Admiralty's meteorological tables** (Mediterranean Pilot vol. I, 1913, and vol. II,
  1916, Appendix III) are printed sideways, and their OCR is upside down: read them from the
  PDFs' pages (`pdftoppm` at 200 dpi, turned upright), check each month's row against the
  printed totals; Port Mahon's wind columns are blank. A weather box's check rows from
  them, and its generator's figures fitted by simulated months (the checking tool's
  functions with the box named), held to the sea's plausible synoptic ranges.
- **The period's Spanish pilot of this sea is on the Internet Archive** (Tofiño 1787,
  `derroterodelasco00tofi`, and the Derrotero of 1849 for the coasts east of Cape Creus);
  Gallica, the Biblioteca Digital Hispánica, HathiTrust and Europeana refuse the build
  network with their own Cloudflare pages.

## Out in the ocean: the islands and the corridor (package 39e)

Madeira and the Western Islands are two regions with no neighbour (`madeira`, `azores`),
so the seam rule keeps nothing (`tiles another region lists: 0 kept`); what they found:

- **Widening the corridor rewrites it.** The corridor is whole tiles on the level-1 grid,
  but a tile reaches past its fetch box, and the cells beyond are `NODATA`: the old west
  column ran from 22.13 W with nothing west of 20.1 W. Moving the west bound to 32 W fills
  those cells, the distance field changes wherever new land is the nearest (the Azores,
  up to 613 cells in that column), and the bilinear sample at a new origin breaks the
  half-metre ties the other way (±1 m in a few hundred to two thousand cells of every
  tile, a land cell or eleven turning to sea). So a corridor's widening changes every
  existing tile in its arrays as well as its bytes. No recorded passage or trial reads
  the corridor (they are `region: channel-west`, whose chart has no corridor); the
  widening to 32 W is built and held for the owner's word (package 39e's report). A
  rebuild from the same cache is now byte-identical (`save_tile`).
- **A peak is seen beyond the search's reach.** `Chart.in_sight` searched the index
  only as far as the horizon of an object of 300 m, and the weather's clearest
  visibility is twelve miles: the Peak of Pico (2,351 m, seen thirty leagues off by the
  directions) could not be seen at forty. A feature taller than `chart.SEARCH_HEIGHT_M`
  is now looked for wherever she is, and in the clearest weather
  (`chart.CLEAR_VISIBILITY_NM`, the weather's "the horizon") seen to its own geographic
  horizon; no feature of the Channel is so tall, so nothing its lookout sees moves.
- **EMODnet does not hold every islet.** The Formigas, the Cabras off Angra, the islets
  of Vila Franca, the Mosteiros and the Magdalena are water in the grid (the Formigas'
  place has 66 m, nothing under 34 m within eight kilometres). An islet the grid lacks is
  the feature's alone: a rock with a height and an `extent_m` grounds a ship
  (`danger_under`), an island is a mark; check every islet against the tiles.
- **A block's gauges beyond every Channel position's reach** (the islands' are a thousand
  miles from Brest) would move no Channel tide if blended, but they want a mean level
  each, which no open source gave here: they are held as the brief has them, and the
  world's tide over the islands is the nearest of the eleven alone (Le Conquet's, four
  times the islands' range). The fill raise (`fill_to_chart_datum`) follows that tide.
- **The directions' limits were one box over the coast**, and within it the open
  Channel's statement answered where no area did; a block far out in the ocean puts its
  water in a box of its own in `book_limits` (package 39d's list of boxes, the open
  Channel's statement of its own bounds) rather than widening one box over the sea
  between.
- **Open sea is dear.** 131 of the Azores' 153 level-2 tiles hold no land and lie more
  than three miles from it, and the multibeam relief compresses badly (260 KB a tile,
  against Madeira's 107): 40 MB. Writing only the tiles within ten miles of land would be
  33 tiles and 10 MB, the corridor answering the rest at 30″ (a recipe rule for the
  lead, which wants the corridor widened first).
- **Tofiño's bearings are true**: the Punta Delgada to the Galera, "S 75 E seven miles
  and a half", fits the grid's points within five degrees and a mile, where a magnetic
  bearing would be twenty degrees out.
- **Norie's Table XLI** (1805), whose columns the OCR loses, is legible in the page
  images through the Internet Archive's IIIF server
  (`https://iiif.archive.org/iiif/<item>$<leaf>/full/900,/0/default.jpg`, the leaf from
  the archive's full-text search); the encyclopaedia's pages serve where its API refuses
  for its rate.

## The Gulf of Lion, the Ligurian sea and the Tyrrhenian (package 79d, as built)

Three regions in one package, the Gulf split by the lead at a column edge when its tiles
measured 46 MB: `gulf-of-lion` (40.56 to 44.5 N, 3 to 7.73 E, its south bound the row edge
where 79c's `balearics` ends, so that the two blocks' tiles meet), `ligurian-sea` (41 to
44.5 N, 7.74 to 11 E) and `tyrrhenian` (38.5 to 42.5 N, 8 to 15.5 E, its 32 tiles north of
40.99 N and west of 11.15 E the Ligurian sea's). What they found, for the next blocks:

- **Measure before committing, and split at a tile edge.** A block of thirty square degrees
  of deep sea runs past 40 MB (the Gulf's 180 tiles 46 MB); two regions whose bounds stop
  short of and start just past one column edge (7.73 E and 7.74 E) share no tile and keep
  "0 kept" both ways; a bound ending exactly on an edge takes in the column beyond it.
- **Mind the gap between two blocks' bounds.** Two neighbours whose boxes do not overlap in
  latitude leave the rows between them in nobody's tiles, and east of 1 W no corridor
  answers there (79c's 40.56 N and the Gulf's first 41.0 N left 26 miles of open sea with
  no chart); move one bound to the other's row edge.
- **The Mediterranean is tideless, and its streams are currents.** A stream area with
  nought at springs and neaps (Torbay's form) and a `current:` alone carries the coast's set
  (the Riviera's westward knot, the Roman coast's north-easterly half knot); every area of
  the box, and an open area over it after them. The world's tide over these blocks is Le
  Conquet's alone while the gauges are held (two metres of M2 where the gauges have five to
  twelve centimetres), and the fill raise follows it (3.7 to 6.8 m); the master's epitome
  gives Smyth 1854's few tide-hours (p. 178: Toulon, Spezia, Naples) and no 37j rise, which
  would be twenty feet.
- **Islets the grid lacks are many here**: seventeen of the three regions (Planier, Tino,
  the Giraglia, the Lavezzi, the Sanguinaires, Li Galli ...) read as water in EMODnet's
  sixteenth of a minute; each a rock of its height and extent then, eleven of them an
  island the grid lacks since package 94 ("An isle the grid lacks").
- **A road with its bottom was a feature of kind `anchorage`**: `Chart.bottom_near` read the
  note from `anchorage` and `bottom` features only, so a `road` with a `bottom:` left a
  port's spots without a note (`test_tackle_orders.py`). Since package 94 a `road`'s
  `bottom:` is read as an anchorage's (`chart.BOTTOM_NOTE_KINDS`); the roads given as
  anchorages stay so.
- **The business needs prices that differ**: a cargo is drawn between two of a region's
  ports only where a good's price at one is 1.3 times the other's; ports priced from one
  table draw no trader at all. Give each port its own produce cheap and its wants dear.
- **A port's nation may be dated** (`nation:` a list of `{nation, since, until}`, 79a's
  form; package 79d for Genoa's annexation of June 1805): the loader takes the entry in
  force on the scenario's first day, and `Ports.stance` reads that holder (decision 69:
  the running day moves it only where the scenario follows history).
- **The weather's box for a sea without one**: a printed table's days of wind by the eight
  points (the Admiralty's Mediterranean Pilot of 1913 and 1916 has them for Marseille,
  Genoa, Leghorn, Naples, Ajaccio and Cagliari) give the check row, each half-point's days
  split between two quarters; the systems are tuned toward it by the check tool's `run` with
  the box made the default. One track of lows a month cannot give two regimes at once (the
  mistral's lows east of the Gulf and the Levant's south of it): say which the box takes.

## The Catalan coast (package 101, as built)

`catalan-coast`, 40.56 to 41.9 N and 0.3 to 3 E, the hole between `balearics` and
`gulf-of-lion` closed. Its south bound is `balearics`' north bound and its tiles' edge (the
row edge 40.56 N takes in no row below: `tiles_over` starts on it), its east bound
`gulf-of-lion`'s west bound; the Gulf's first column (2.61 to 3.04 E) meets both and is the
Gulf's by the seam rule ("4 kept"), so the block's bounds own water whose tiles are the
Gulf's, and the depth does not step at 3 E. What it found, for the next blocks:

- **A small block in a corner is cheap**: 24 level-2 tiles of 3.4 MB (14 all land, written
  east of 1 W), the patches 2.6 MB, the whole 6.1 MB. Measure first all the same.
- **A delta the grid smears floods on the block's own water.** EMODnet has nothing over the
  Ebro's delta and GEBCO's fifteen seconds lay its flat land under mean sea level; on the
  block's own tide (0.2 m) the whole delta from Amposta to the Fangar read as shoal water
  (the sweep's 34,401 cells, its ten largest places all there), where the first build on
  the eleven's raise (Saint-Malo's 6.83 m, no gauge of the block's yet) had stood it up.
  Package 93's rule mends it: the Alfaques patch widened over the delta with `fill_raise:
  eleven` (the sweep then 1,642 cells, the modern harbours' basins). **Rebuild after the
  block's gauge goes in** and before trusting the shore: the raise follows the tide.
- **The four ports beside a block get no patch**: the tool builds a region's level-2 and
  level-3 tiles together, so a patch for a built region means rebuilding its level-2
  tiles. Their marks go in the neighbour's features file and its index is rebuilt from the
  file (`build_index` over its features, the diff additions only), the manifest's
  `feature_count` and `features_by_kind` for that region edited alone; `--check` on the
  neighbour passes and `git status` shows no tile or coast of it.
- **A new gauge in a built region changes its water and its tiles' fill** (package 93):
  Valencia's TICON gauge was left out of `mediterranean-west` by the lead's ruling, and the
  world's tide on the Valencian coast is still the Alboran gauges' blend (an M2 of 13 cm
  where Valencia's is 1.7): a gauge for that coast is a package of its own, with the
  region's rebuild.
- **The business needs its ports' tracks**: a port whose anchorage lies behind a spit (the
  Alfaques' haven) or whose straight line to its neighbour crosses a cape (Tarragona to
  Barcelona across the Garraf) has its routes refused by the far-detail guard
  (`land_crossing`), and the region draws no trader between them; `tracks:` to and from
  the sea in the port files open them.
- **A weather box's seam is not the region's**: `mediterranean-west`'s box ends at 40.5 N,
  so the strip to 40.56 N takes the nearest box, now Barcelona's.
- **The isles the grid lacks, again**: the Medas, Tabarca and the Hormigas (Formigues) are
  water in EMODnet's grid; given as islands the grid lacks (the first two) and a rock of
  its height (the third), as the pilots name them.

## The Sardinian sea and the coast of Tunis (package 104, as built)

`sardinian-sea` (36.29334 to 40.56 N, 4.5 to 8 E) and `tunis-coast` (36.29334 to 38.5 N, 8 to
11.1466 E): the chart's L-shaped hole, the open sea between Minorca and Sardinia and the arm
along Barbary to Cape Bon, closed in one package. The Sardinian sea's west bound is
`balearics`' east bound (its column to 4.75 E kept the Balearics', "10 kept"), its north bound
`gulf-of-lion`'s row edge, its east bound `tyrrhenian`'s west bound (its column 7.73 to 8.16 E
the Tyrrhenian's north of 38.43 N, "5 kept", and the Sardinian sea's south of it); the coast
of Tunis meets the Tyrrhenian at 38.5 N ("8 kept") and the Sardinian sea at 8 E ("5 kept").
What it found, for the next blocks:

- **A bound on a tile edge must sit inside it.** `tiles_over` takes in the row below a south
  bound and the column beyond an east bound that fall even a metre past the edge: the brief's
  36.2933 (3.7 m below the row edge 36.29333...) and 11.1467 (past the column edge 11.14667)
  would each have taken a row or a column more (`tunis-coast` 54 tiles, not 35). The bounds
  are written 0.7 m and 7 m inside their edges.
- **Deep water costs about 200 KB a tile**: 75 level-2 tiles of the Sardinian sea 14.7 MB, 35
  of the coast of Tunis 6.1 MB; with ten patches (74 level-3 tiles, 5.1 MB) and the coasts,
  26 MB for the two, the lead's estimate from the neighbours' sizes.
- **A block with no gauge of its own** takes its neighbours' nearest (the tide's paragraph
  above, the lead's ruling): without it the Sardinian sea had Saint-Malo's tide.
- **The block's own water floods the lakes behind the shore**: rebuilt on Mahón's 0.20 m (the
  measuring build had Saint-Malo's 6.83), the sweep found the lake of Tunis, Porto Farina's
  lagoon and the Medjerda's flats, the lakes and marshes behind La Calle and Bona (26,765
  cells in the coast of Tunis, 3,857 in the Sardinian sea): real water, left as water.
- **The period's longitudes are minutes out here**: Smyth's 1823 positions of the Fratelli
  two minutes west of the grid's islet; the pilots' Keith's reef seven minutes east of the
  grid's shoal head of the Skerki bank. Place a danger on the grid's head and say the
  pilots' place in `fix`.
- **A coast of capes wants every port's tracks out to a lane**: every straight line between
  two ports of either region crossed a cape (the Seven Capes, Cape de Fer, Cape Serrat, the
  Fratelli, Plana); each port's `tracks:` run out to a coast lane north of the capes (37° 12′
  N for the Algerian five, 37° 18′ to 37° 25′ N for Tunis's), checked leg by leg with
  `Chart.line_shore` as the business's guard reads it.
- **The pilots' bearings on this coast are magnetic** (Purdy's, with the true in brackets;
  the variation about 17 to 18 degrees west then): the road of Tunis placed by Purdy's
  bearings made true.

## Sicily and Malta (package 105, as built: steps 2 and 3)

`sicily` (35.01334 to 38.5 N, 11.1466 to 16.69332 E): all Sicily with its islands, the Sicilian
channel, Malta and Gozo, the Faro of Messina and Calabria's toe to Cape Spartivento, the chart's
east limit moved from 15.5 E to 16.69332 E. Its west bound is `tunis-coast`'s east bound
exactly, its north bound `tyrrhenian`'s south bound; the south and east 0.7 m and 4 m inside
their tile edges (104's finding). What it found, for the next blocks:

- **A bound that abuts a neighbour's bound 7 m short of a tile edge takes the column in
  beyond the neighbour's rows.** `tunis-coast` ends at 11.1466 E inside the column edge
  11.14667; abutting it, `sicily`'s tiles take in that column (10.72 to 11.15 E), whose rows
  from 36.29 N north are the coast of Tunis's ("5 kept") and whose three rows south of it no
  region had listed: they are written as `sicily`'s, the gulf of Hammamet and the Sahel to
  Monastir, outside every region's bounds, their water the eleven's tide (the lead's ruling
  of 2026-11-12: a later block's water). 126 tiles over the bounds, 17 kept, 109 written;
  22 MB of level 2, 76 level-3 tiles of 6.9 MB for twenty harbour boxes, 29.3 MB in all: one
  region.
- **The grid smooths a narrow mole away.** EMODnet's cells of some 115 m read 13 to 40 m of
  water over Messina's Braccio of San Raineri, the sickle that makes the harbour; GEBCO's
  fill under it cannot raise what EMODnet calls water. The sickle is three islands the grid
  lacks (package 94's rule, `grid_lacks: true`, each 130 m), the harbour's mouth left open
  to the north; Filfla off Malta is another. A block with a mole or a spit narrower than two
  cells looks for it in the grid before placing its port.
- **A block with gauges of its own, and none of a level.** TICON has six in the bounds
  (Palermo, Porto Empedocle, Catania, Messina, Reggio, Lampedusa; none in Malta) and no
  published mean level of theirs is on file; with every level null the blend's level falls
  back to the eleven's, Saint-Malo's 6.83 m. Each gauge's level is the sum of its M2, S2 and
  N2 amplitudes (the lead's ruling of 2026-11-12, JUDGEMENT: the model's lowest water on the
  chart's datum), 0.03 to 0.18 m, until a published level replaces it. Build after the
  gauges go in: the fill raise follows the tide.
- **The period's establishment and the world's may stand eight hours apart.** Smyth's high
  water at full and change off the Faro (6h 56m) and at Messina (8h 10m) are the epitome's;
  the world's by the modern gauges is 2h 17m and 0h 1m (the Strait's amphidrome). The
  master's tide is the period's; with an M2 of centimetres the error costs him nothing.
- **A strait that bends wants two stream areas.** The Faro runs north-north-west from Cape
  dell'Armi to Messina and north-east past the Faro point to Scylla: one axis is out by
  more than the book's half-point, so the stream is two areas of the same rates and hour
  (`faro-north`, `faro-south`), the block's set (`sicily-open`) after them.
- **A weather box fitted to a printed table** (Malta's, the Mediterranean Pilot vol. I,
  1913, p. 734, read from the item's leaf 906 through the Archive's IIIF server at its full
  size: `iiif.archive.org/iiif/<item>$<leaf>/full/max/0/default.jpg`, a scale over 100 per
  cent refused; the leaf from the item's `_page_numbers.json`): the fit by simulated months
  must give the candidate months to the box the weather reads (`Climatology.boxes[name]`,
  not the top-level `months`), or every candidate scores alike and the search keeps its
  first.
- **The ports' dated rows in use** (step 1's form): Valletta's holder in three rows (the
  Order, France, the King), its state blockaded from 12 October 1798 to the surrender, its
  yard from the first year the sources give (1816), and under the Order its pilot's words
  saying plainly what Smyth says of the Order's galleys' enslaved rowers (decision 68);
  Messina's British years in its pilot's words and its yard; Reggio's and Scilla's holders
  France's from 1806 by their rows, Scilla's castle British from 1806 to February 1808.

**Step 3** (the west, the south coast and the islands): sixty-five marks more in
`features/sicily.yaml` and Ustica's four in `features/tyrrhenian.yaml`, thirteen ports
(Palermo, Trapani, Favignana, Marsala, Sciacca, the Mole of Girgenti, Alicata, Terranova,
Cape Passaro's Porto Paolo, Lipari, Pantellaria, Lampedusa, Ustica), the scenario
`the-faro.yaml` (Valletta through the Faro to Palermo), and two closings of water no
region's bounds held. What it found, for the next blocks:

- **An unowned sliver inside a neighbour's own column is closed by its bound, not by
  tiles.** `tyrrhenian`'s tiles ran to its last column's edge (15.84 E) and its bounds
  stopped at 15.5 E: the water between (Capo Vaticano, Tropea, the gulf of Sant'Eufemia)
  answered and nobody owned it. The bound moved to 15.83999 E, 0.9 m inside the column
  edge, takes no tile more (`tiles_over`), and the build reads a region's bounds only for
  its tile list, its manifest entry and its checks, so no tile is written. Prove it so
  before trusting it: the world's mean level on the fill grid over the column and its
  neighbours before and after (here none moved, the block's gauges having no level), and
  `--check` on the neighbour. Move with the bound every box that stops at it (the streams'
  `book_limits` row, the open stream area's polygon, the weather box), and the audit's
  ceilings for the region's own findings that the sliver's water now joins (package 111's
  known list, old beside new).
- **Water a block's tiles reach and no bounds hold may still read the block's tide.** A
  tide region (the manifest's `tide_regions:`, bounds and no tiles, the Solent's form)
  over it, named in the block's gauges' `block:` lists, gives it the block's level instead
  of the Atlantic's (`gulf-of-hammamet`, `calabria-north`: 3.7 m to some 0.1 m). Rebuild
  the block after it, for the fill raise follows the tide; the audit still lists the water
  as unowned (its finding owned by the block, with its reason), until a later block's
  bounds take it.
- **Marks on a neighbour's kept tiles are snapped on the whole chart.** Lipari's anchorage
  and the Bentinck shoal lie in `sicily`'s bounds but on `tyrrhenian`'s tile row (38.43 N,
  the seam rule): the block's own chart has no depth there outside its harbour patch. Load
  `atlantic-east` to place them.
- **A port in a neighbour's bounds takes its marks in the neighbour's features file** (the
  brief's Ustica, 38.7 N): a section of its own at the file's end, the index rebuilt from
  the file (`build_index`) and the manifest's counts edited alone, no tile or coast
  touched (package 104's form for Oristano), and `--check` on both regions, which also
  finds an id given twice across the manifest (Sciacca's Cape St Marco met Sardinia's).
- **The grid holds the modern harbour works.** Palermo's basin is enclosed by today's piers
  in EMODnet's cells: a port's track from its mole harbour to its road must find the
  basin's mouth on the grid (a map of the cells' signs at a hundred metres finds it),
  whatever the period's mole was.
- **A deep-to island's road is its anchorage.** Lipari and Ustica have thirty to two
  hundred fathoms a cable off: a road placed off the town reads outside the pilot's depth
  band, so the anchorage serves as the outer road too (Scilla's form).
- **The order words take decimal minutes** (`38 16.5 N 15 40.8 E`), not seconds, and a
  road's name only as its feature's name; a scenario's test that asserts no order rejected
  finds both at once.
- **A pilot's word for a port the sources never call a port.** Cefalù's bay is a summer
  anchorage for coasters with a pier for fishing vessels, and Termini's road is frequented
  only by boats that can be beached (Smyth 1824, App. p. v): both are marks, not ports.

## What a new block runs before it reports (package 111)

**The audit, clean or declared.** `python tools/audit_chart.py --known` reads the whole
chart as the game reads it and prints its findings by region, each marked `!` that
`tools/audit_chart_known.yaml` lacks (beside the tool and not under `data/`, since the chart
session's tracks step, so that an edit of it leaves the build's fingerprint as it is); `--full`
is the slow tier's sweep. A block runs it
after its build and before its report, and comes in in one of two ways: **clean** (no `!`,
and `tests/test_chart_audit.py` green in both tiers), or **declared**: each finding its
block adds entered in the known list with its key, its place, its reason in a line, its
owner (the package) and its count as `most`, and named in the report for the lead to rule.
A block that mends a listed finding takes its entry out (the slow tier fails on a listed
finding no longer found) and lowers a count's ceiling where it shrinks it. The list is
findings owned, never a way round a failure.

What the checks ask of a block, so that it comes in clean: (a) its bounds on its
tiles' edges where open water lies beyond, and abutting its neighbours' exactly (no water
of its tiles that no region's bounds hold; no two regions claiming one box); (b) no water
of its bounds that only the corridor answers, and its coast meeting its neighbours' at the
seam; (c) a gauge of its own sea with its level read, or its neighbours' by the rule of the
seams and the gaugeless blocks; (d) its water in a box of the climatology, and the box's
edges on the region's; (e) its box in `book_limits` and a statement and a stream area over
all its water; (f) every port's spots on water that fits the file (a drying harbour no
higher than the file has it), its shore by the land, its depths within the band of the
grid's or the spot on its sounding, and its way in and out clear of the land by the game's
own guard (`tracks:` where a straight line is not); (g) no mark of the land afloat nor
danger ashore beyond the grid's grain, an islet the grid lacks given as one, every light
dated; (h) its scenario starting on its water; (i) its tiles, the depth's and the
heights', on the disk as the manifest records them; (j) every water it names in `tools/chart_waters.yaml` joined to the
water outside it, at a least depth its sheet bears out.

**A port's `tracks:` are the way the land allows, not a sounded channel.** The game's guard
(`ships.land_crossing`) judges land only, a cable's grain, and skips a cable at each end of a
leg; it does not judge depth. So the audit reads each leg of every port's tracks, the way in
as the business plans it and the way out by the track to sea. It samples the grid every 20 m,
and again every 2 m along any leg whose 20 m reading is under 8 m, and takes the least depth
there at the chart's datum (a negative figure is ground that dries). The step is finer than the
finest cell under any track (15.4 m): a 20 m step alone stepped over shoals one cell wide. A
block with cells finer than 4 m measures the step again (halving it must move no port's least
by more than a tenth of a metre).
A leg under 3 m is a finding, `f-shallow:<port>` (JUDGEMENT: about a laden trader's ten feet,
at the datum near the lowest water). A block that gives a port tracks draws them through
water at least that deep where the grid has it, within the pilot's sides. Where it has not, the
track stands with its least depth said in the port file beside it, and the finding is listed.

## The ocean carried south, the Canaries and the Salvages (package 106a, as built)

`canaries` (27.33334 to 29.46666 N, 18.29332 to 13.17334 W, 60 level-2 tiles, 12.5 MB) and
`salvages` (one tile, 29.89334 to 30.31999 N, 16.15999 to 15.73334 W, 0.38 MB), two regions
with no neighbour over **a second coarse layer**, `atlantic-south`. What they found, for the
next blocks (106b's African coast first):

- **A coarse layer beside the corridor, not the corridor widened.** Widening the corridor
  south rewrote all 48 of its tiles, as 39e found for the west, and worse: the build takes
  the distance field's east-west cell at the block's middle latitude, so every distance of
  every tile moves, up to 50.8 N. A layer of its own (`CORRIDORS["atlantic-south"]`, its
  `beside: atlantic-corridor`; the chart's `corridors_beside:`) leaves the corridor byte for
  byte. Its tiles that share a name with the corridor's (the corridor's south row runs from
  29.47 N, NODATA south of its fetch at 31.9 N: the Salvages and the passage from Madeira lay
  in it) are written in its own folder, NODATA wherever the corridor's tile has data, and the
  runtime fills the corridor's NODATA from them at load (`chart.Tile.filled_from`,
  `Level.beside`): elevation and distance in the empty cells, a block's shoalest sounding
  only where the corridor's block has none. Truth 7-521 reads every corridor cell through
  the new path and finds it its own. Within a cell of the corridor's data edge a bilinear
  read now finds its four corners known: the seam, 14 points of 10,000 sampled, all on
  31 54 N. The layer's north bound sits at the corridor's data edge (31.9 N). Since package
  111's step 2a Madeira's south bound is 31.60001 N and the layer opens that edge to the
  tide (`charted_bounds`); Madeira's tide does not move (11,449 points old beside new), the
  seam's taper being laid only where the eleven are within reach, and they are 1,300 miles
  off. `.gitignore` lets its folder through as the corridor's.
  **Carry it further the same way**: to 12.4 N (the Cape Verde Islands) it measured 9 tiles
  and 1.9 MB more (10 and 2.05 MB with a column from 26.4 W), none of the corridor's moved.
- **The bound a hair inside the tile edges** (104's rule) took the brief's 91 tiles to 60.
- **Open sea is cheap here, the shores dear**: the 22 tiles beyond ten miles of land are 87
  KB each (1.9 MB), the steep island shores 280 KB; written whole (the lead's ruling), the
  channels' middles at 3".
- **A gaugeless one-tile block** (the Salvages) by 104's ruling: Santa Cruz de Tenerife's and
  Funchal's gauges list it after their own (`[canaries, salvages]`, `[madeira, salvages]`),
  the level Santa Cruz's, Funchal's being unread; Madeira's water does not move, the
  membership being by bounds.
- **REDMAR's reports give the Spanish islands' levels too** (`GLOB_2_3_<code>.pdf`, 3450 to
  3471): the NMM less the BMMI on the gauge's zero, 1.17 to 1.60 m. TICON rounds Gomera's
  position to the degree (at sea); REDMAR's is the harbour's. Hierro's gauge is La Estaca.
- **The modern port is the grid's land** at Santa Cruz (its breakwaters close the road on
  the north and east: the track leaves it south-east), Arrecife (over the old Naos) and
  Cabras: the period's anchorages were moved to the nearest water of the pilot's depth and
  said so in `fix`.
- **Islands make the business's straight lines cross land**: 40 of the 42 pairs of the
  seven ports were refused by the far-detail guard until every port had `tracks:` out by
  its offing to one common mark in open water north of Tenerife (the eastern islands by the
  Bocayna, Gomera round Point Teno, Palmas round the Isleta); checked pair by pair with
  `land_crossing` itself.
- **A scenario's book with hourly re-shaping orders** sends a ship back for a mark she has
  passed once she heaves to and drifts: the Canaries' book shapes each leg once, at the
  mark before it.
- **The weather has no island lee**: the calms and south-westerly eddies to leeward of the
  high islands (Purdy 1825, pp. 213 to 215) are said in the box's head, not carried.
- **Run the chart's audit on a new block** (`python tools/audit_chart.py --full`, package
  111) before its slow tier: a region the audit's table of seas (`SEAS` in
  `tools/audit_chart.py`) does not name is taken for Mediterranean water, and an ocean
  island's metre and more of mean level for a fault; the Canaries and the Salvages are
  named there, the Salvages meeting both groups' seas. The audit found Palma's road in 38
  fathoms against the pilot's 15 or 20 and Santa Cruz's mooring on the modern breakwater,
  both moved; what is left is listed, with its reason, in the known list (then `data/charts/audit-known.yaml`, since the chart session's tracks step `tools/audit_chart_known.yaml`).

## Morocco's Atlantic coast (package 106b, as built)

Four regions, Cape Spartel to Cape Juby: `morocco-larache` (34.16 to 35.5 N, 7.62666 to 5.92001
W), `morocco-sallee` (31.6 to 34.16 N, 10.61332 to 6.34668 W), `morocco-mogador` (29.46666 to
31.6 N, 11.03999 to 9.33334 W) and `morocco-noun` (27.33334 to 29.46666 N, 13.17334 to 9.33334
W): 117 level-2 tiles and 30 level-3, 19.96 MiB. The northernmost abuts the Strait at 35.5 N
("2 kept"), the southernmost the Canaries' east bound ("5 kept"), the Mogador region the Noun's
north bound (its row below is the Noun's, built first: "3 kept"). What it found, for the next
blocks (the African coast south of the Canaries first, if the owner books it):

- **A diagonal coast wants stepped boxes.** One box a region over a coast that runs four degrees
  west in eight of latitude holds a triangle of open sea and one of land: the brief's two boxes
  measured 149 to 159 tiles and 27 to 28 MiB, the four stepped boxes (split at row edges, each
  reaching two tile columns seaward of its rows' coast) 104 and 19 MiB. Measure the coast row by
  row against the tile grid (the coarse layers' land and water are enough) before choosing.
- **Where no coarse layer lies under a block's land, write every tile.** The world's level 0 is
  not committed: `skip_dry_tiles` leaves a query on the land beyond the corridor's data (31.9 N)
  and east of `atlantic-south` (9.34 W) answering nothing. `morocco-sallee`, whose southern row
  is such land, writes all its tiles (package 79b's rule).
- **A gaugeless block's neighbours' gauges are of its sea, not merely nearest.** The Strait's
  gauges are the nearest to Larache and Sallee, but their M2 of 0.3 to 0.4 m is the Strait's
  inner water and none has a level read (the level would fall to the eleven's 3.98 m): the
  chart session's ruling took the Atlantic's, Cadiz and Huelva for the northern two (Huelva's
  level 1.96 m), Arrecife and Puerto de Cabras for the southern (1.53 to 1.60 m). The seam at
  31.6 N between the two pairs is a step (M2 1.04 to 0.82 m, the phase 57 to 35 degrees), far
  from every gauge. Name the audit's sea so that the gauges' seas meet it (`SEAS_THAT_MEET`).
- **A box that takes no water another box answers goes last in the file.** `box_at` takes the
  first box holding a point; the `morocco` box, last, answers only the water that lay in no box
  (east of 9 W from 30 to 36 N, the Strait's southern half with it), and the regions' water west
  of 9 W stays Madeira's and the Canaries': the audit's `d-split` for two regions, by design.
- **The grid closes the rivers.** EMODnet holds the Lucos, the Seboo and the Bu Regreg as land
  behind bars of one to three metres; the period's small craft went in at high water. The ports
  lie in their roads, as the pilots put ships of burden; a bar truth reads the grid's own bar
  with the world's tide.
- **The modern port is the grid's land again** (106a's finding): Agadir's moles enclose the
  first place of the period's road, and Mogador's two passages into the harbour within the island
  read 0.0 and 0.5 m where Purdy has five fathoms. Map the cells about every road at a hundred
  metres before placing it; a harbour the grid will not let a trader into is a mark, its port's
  spots in the road.
- **A coast that bulges seaward at its capes wants a lane mark beyond the bulge.** Every straight
  line from the northern ports to the southern crossed Cape Cantin or Cape Ghir; the southern
  three's tracks run out to one mark ten miles west of Cape Cantin (Santa Cruz's by an offing
  west of Cape Ghir), Rabat's to an offing clear of Dar el Beida, and no pair is refused.
- **The business is a region's.** A region with one port (Larache) draws no trader; the coast's
  own exchanges (Rabat's cotton, Saffi's almonds, Agadeer's dried fish) give the others routes.
- **A scenario's book on a lee shore with a current**: the account ran five miles to the
  westward of the truth over two days, and a book shaped for the road drove her onto the bank
  under Mogador's island; the marks' rings are their scale (ten miles for an offing), and she
  heaves to in the offing.

## The coarse seas (package 112, steps 1 and 2)

**The sea is coarse and whole; the fine detail is for water near the land.** A chart names
its coarse layers as **one ordered list**, `layers:` in its entry of `CHARTS` (the tool
writes it into the manifest). At each level the first layer that lists a tile answers in
it, and each later layer listing the same tile fills only the NODATA cells left
(`chart.Tile.filled_from`, in order). A tile no earlier layer lists is the later layer's
own. The finest level that answers, answers: a harbour (3), a region (2), the layers (1),
the world (0). 106a's `corridor:` and `corridors_beside:` are read as that list where a
manifest still gives them. Giving both forms is refused.

**The layers committed** (tools/build_charts.py `CORRIDORS`, each built by `--corridor
<name>` from GEBCO's area extract at 30″, the corridor's form: elevation, distance field,
the blocks' shoalest soundings), in the chart's order:

| layer | bounds | tiles | bytes | package |
|---|---|---|---|---|
| `atlantic-corridor` | 32 to 51 N, 32 to 1 W | 48 | 9,746,887 | 38, 39e |
| `atlantic-south` | 25.2 to 31.9 N, 22.13 to 9.34 W | 6 | 1,191,415 | 106a |
| `atlantic-verde` | 12.4 to 25.2 N, 26.4 to 9.34 W | 12 | 2,487,854 | 112 |

**An edge is open only where the chart answers water beyond it** (package 112, M1; the
lead's ruling of 2026-11-14). The seam's taper (package 94) runs from a block's open edge,
where the block's water meets charted water no block holds. A charted box beyond an edge is
no proof of water: the corridor's box ran over Spain's and France's land, and a
Mediterranean layer's box over the Pyrenees opened the Gulf of Lion's edges to the eleven's
6.6 m. So the tool writes the open stretches into the manifest at each build (`open_edges:`
with its `stretches:`, from `tide.candidate_edges` and `tide.water_stretches`, sampled every
0.01 degree, the water read 0.01 degree beyond on the side outside every block, from the
chart it has just written). The tide reads them as data, and so does the fill raise. A
manifest without the key reads the boxes as before. Truth 7-571 holds that no open stretch
faces land. Before a layer is committed, prove every region's tide on a grid, old beside new.
**A rebuild commits a tile only where its arrays changed** (the chart session's ruling of
2026-11-14): a tile written before `save_tile` (package 39e) rebuilds with new clock dates in
its zip entries and the same arrays. Keep its old bytes and its manifest record, and list
the tiles left out in the notes. A new sea is a layer appended to the list, `beside:` the layer whose tiles it shares
(the build writes NODATA where that one's committed tile has data). It never widens a
layer already laid: widening rewrites every tile of it (39e, 106a). Each folder is let
through `.gitignore` by name.

**Level 0, the world's picture, is committed over the Atlantic and the Mediterranean**
(`WORLD`, 70 S to 75 N and 100 W to 40 E; `--world`; 63 tiles, 11,283,534 bytes; the lead's
ruling of 2026-11-13). It is GEBCO's global tiles decimated to 150″, in steps of 2 m, the
land clipped at 50 m, with no distance field. **Adding the rest of the world later moves no
tile laid now:** each tile is its own place's cells, nothing is read across a tile's edge,
and the 63 tiles are byte for byte the whole world's build's (measured, package 112).
Widening `WORLD` to the globe writes the other tiles beside them. The manifest's `world:`
entry is carried by every later build while its tiles are present, as a layer is. The
runtime lays level 0 under a chart of the manifest's `charts:` only, after every layer, and
**never under a chart of one region**: such a chart is met where a scenario or a test says
`chart: <region>` outright, and its answers are pinned on that region alone. Level 0 does
not widen a chart's limits (`contains`, `bounds`, the lookout's "the chart has nothing"
line), which stay the envelope of its regions and layers. Over water only level 0 answers,
a depth is read and no shore distance: a ship there is in the open ocean of 4.6 km cells.

**Mind the datum** (package 112's measure, not mended; on the lead's list): levels 0 and
1 are at mean sea level and nothing is raised, while the tide adds its level above low
water to every depth. On water a coarse layer alone answers, the level is counted twice:
the open sea reads deep by it, and a coarse shore floods to it (765 cells of the corridor
and the south layer at the eleven's 3 to 4 m). A block's own tiles are at low water and
are not touched by this.
