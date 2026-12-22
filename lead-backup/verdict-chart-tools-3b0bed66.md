**PASS WITH FINDINGS**: the first verdict's must is cured and its shoulds are cured or mostly so, no tile moved by the cures, and nothing found is a must. The new tool that cuts the rivers is the least guarded part: its soundings can be wrong in the tiles and every test I ran still passes.

Read and run on 3b0bed66 (the hash's own tree), in two copies of my own. OBSERVED means I ran it or read it myself; INFERRED means I did not.

# MUST

None.

# SHOULD (6)

**A1. A river's soundings can be wrong in the tiles unseen.** Truth 7-1017 reads every sheet's *patches* and steps over the *ways*. OBSERVED (plant W2): I recut the Penfeld and the Aulne in the tiles with Bellin's brasses taken as fathoms, recorded and with the coast redrawn. All 156 tests run passed, the bands of 7-1011 among them. In the tool the same mistake (N2) and the wrong sign (N1) are caught by nothing either; the wrong sign, once in the tiles, is caught by twelve waters' bands (W1). *Least mend*: 7-1017 reads each way's channel at its own soundings as it does a patch, and one made case of `load_ways` with a sheet and a way in different units.

**A2. The rules are tested one by one, and their joining together is not.** I broke the tools twenty new ways and seventeen passed (table). Most are in how `build_region`, `_build_level` and `derive` call the parts:
- the ways never laid, or laid after the ground;
- the fill of GEBCO not raised;
- a tile's stated least depth not told of the sheet's own cells;
- the stop for ground in no harbour taken out, though the function it asks is tested;
- the check of other regions' tiles, and of the ground tool's own tiles, taken out at the place they are used (the cures of S3 and S6);
- the land model's checksum not looked at (part of S5's cure).

*Least mend*: one made build of a small region from end to end with a patch, a way, a raised fill and a ground cell, and one of `derive`.

**A3. The new guards stand over channel-west alone.** The count of each harbour's land (7-1012) and the coast drawn afresh (7-1013) read no other region. OBSERVED: thirty-six cells of Toulon's water made dry, recorded and redrawn, pass (D2); so do 1,600 cells there two metres deeper (D1). The other regions are to be rebuilt by this very method. *Least mend*: both truths over every region. Until then the guide should say it.

**A4. The Dart is still shut on the western Channel's own chart, and nothing says so.** Step 4's table of known faults has it ("dries 2.0 m, 50.3513 N 3.5737 W") among the waters step 2b-ii was to open. It dries 2.0 m at the same place now (OBSERVED). It is not among the 24 waters, and the report says of the two promised works "Both are done". On the whole chart it is open, 6.3 m by my measure. The report says this region's scenarios load channel-west alone. *Least mend*: name it in the list and cut it, or write it down as left.

**A5. The one list of sources lacks five.** `docs/references/licences/shown-and-carried.md` gained the Ordnance Survey and IGN rows and no others. By the rule as it now stands it wants a line, with what rests on each, for:
- the Internet Archive's scan of Collins, and the Rumsey scans (the note `scans-read.md` is good, and is not in the list);
- EPSG;
- eOceanic's pages with the UKHO's figures, and Puertos del Estado's. These are older than this hash. It records for the first time that they reserve their use, but only in `Charts.md` and `Tides.md`. No dated note stands beside the licences and neither is in the credits.

And Collins 1693, the source of eleven of the thirteen rivers, is reached in the game's credits only by "the charts and pilots named in data/charts/overrides".

**A6. "The encyclopaedia" is not a citation.** Two of the new marks at Bas (`batz-church`, `batz-st-pol`) take their positions from "the encyclopaedia's position", with no name, page or day, where the azores file says "pt.wikipedia, read 2026-10-10". *Least mend*: name it and the day.

# MAY (6)

1. **The high-shore rule can take buildings.** Two pieces of Plymouth's shore stand where the works file itself says the land model shows 1960s tower blocks not taken out: 679 cells about 50.3664 N 4.1720 W and 244 about 50.3597 N 4.1784 W. Both are real hills, so the land is probably right and its edge doubtful. About forty cells more lie along the dockyard's edge at Devonport (30 at 50.3718 N 4.1830 W, ten at 50.381 N 4.183 W), where the model stands 12 to 15 m. The report says "none is a quay's, a dock's or a base's"; I would not say it so flatly. INFERRED.
2. **The rivers' widths have no source.** Each `width_m` (50 to 260 m) is given without a word of where it comes from, where every sounding has its leaf.
3. **`bed_mask` fails on a block that meets a way in one row** (`lats[1]` of one). OBSERVED on single tiles. A real build works in whole blocks, and I did not see it fail there. The guard above it should ask for two.
4. **The list of waters can be shortened unseen** (D6), and several bands are "the grid's own water": they hold the chart to itself, not to a sheet.
5. **A known fault's ceiling can still be raised unseen** (D4), as before.
6. **Depths in open water** are held by nothing where no sheet's patch lies and no named place is read: 2,506 cells of the Sound made 3 m shoaler pass (D3).

# 1. The first verdict's findings

| finding | state | what I ran |
|---|---|---|
| **M1**, the three sources of heights | **CURED** | read the OS page, IGN's record of its sheets and the EPSG page again; the OS's words, IGN's title and dates stand in the manifest's credits; the licence texts name what they serve. IGN's record names `fr-lo` and 2026-11-30, as the builder says. RGE ALTI's record on data.gouv.fr would not answer me; its date agrees with the catalogue I read before |
| **S1**, the tools' rules untested | **PARTLY** | the seven are caught, all seven (table); seventeen of twenty new ones are not (A2) |
| **S2**, a sheet's sign | **CURED for patches; PARTLY** over all | 7-1017 passes and reads by its own arithmetic; the ways are outside it (A1) |
| **S3**, no checksum | **CURED** | 2,630 records read against the disk by my own script, none amiss, the two old disagreements among them; check (i) reads them. The game's load still checks no depth tile, as the report says |
| **S4**, the heights builder locked out | **CURED** | my first probe again: a tile gone, and one of another size; both builds go on past the chart |
| **S5**, a missing model tile passed over | **CURED** | the tool stops (7-1018h); by reading, it checks the checksum too, which no test holds (N13) |
| **S6**, derived twice | **CURED** | it refuses a chart that lists its ground (7-1015d) |
| **S7**, ground lowering land | **CURED** | reading, and 7-1018b |
| **S8**, the guide and the source row | **CURED** | read |
| MAY 1, a build that dies late | **CURED** | 7-1019b |
| MAY 2, `build_hash` | **PARTLY** | the tide's table is in; `build_heights.py` and `marks_ground.py` are not |
| MAY 3, a damaged old tile | **CURED** | an empty file is written again |
| MAY 4, `confirm_sea`'s words | **NOT** | you have sent them |
| MAY 5, ground in no harbour | **CURED** | reading; the function is tested, the stop is not (N5) |
| MAY 6, an excuse for damaged tiles | **CURED** | read: the list's own test refuses any such entry |
| Brest's mooring held by a check | **CURED** | 7-1011's Penfeld and 7-1011c pass; widening the Penfeld's band is itself caught (D5) |

## The plants

The tools broken (T and N): `test_chart_tools` and `test_islands` whole; then, where those passed, the parts of `test_chart_waters`, `test_heights` and `test_chart` that call a tool.

| | planted | caught by |
|---|---|---|
| T1 | the sheets' sign turned | 7-1018 |
| T2 | a trim without the joining | 7-1015 |
| T3 | the ground one row north | 7-1018b, 7-1018d |
| T4 | the ground never laid | 7-1018d |
| T5 | `save_tile` keeps any tile there | 7-1018d, 7-1018f |
| T6 | a body ignores the sea patches; and, apart, its clip | 7-1018g; 7-1018g |
| T7 | the seam ignored | 7-1018e |
| N1 | a way's sign turned | **NOT CAUGHT** (in the tiles, W1: yes) |
| N2 | a way's own unit not read | **NOT CAUGHT** |
| N3 | a way's banks at the whole mean level | 7-1014c |
| N4 | the build never lays the ways | **NOT CAUGHT** |
| N5 | no stop for ground in no harbour | **NOT CAUGHT** |
| N6 | GEBCO's fill not raised | **NOT CAUGHT** |
| N7 | a tile's least depth ignores the sheets' cells | **NOT CAUGHT** |
| N8 | a shore from two metres, not five | 7-1015c |
| N9 | a shore laid over the sheets' patches | **NOT CAUGHT** |
| N10 | water shut in, not taken | **NOT CAUGHT** |
| N11 | a bed not joined to its river | **NOT CAUGHT** |
| N12 | a bed reaching 4 km, not 400 m | **NOT CAUGHT** |
| N13 | a land-model tile of other bytes accepted | **NOT CAUGHT** |
| N14 | the ground tool's water taken at the datum | **NOT CAUGHT** |
| N15 | other regions' tiles not read by the build | **NOT CAUGHT** |
| N16 | the ground tool takes a damaged depth tile | **NOT CAUGHT** |
| N17 | the ways laid after the ground | **NOT CAUGHT** |
| N18 | a drying height taken off the low water | 7-1018 |
| N19 | an outline ignored | **NOT CAUGHT** |
| N20 | a shared tile's record taken too soon | **NOT CAUGHT** (the audit's check (i) would find it after a build: INFERRED) |

Of the twenty new ones, three are caught. After an honest rebuild of channel-west, the counts of 7-1000 and 7-1012 and the waters' bands would show most of these (INFERRED). Those are the numbers a builder re-records.

The tiles and lists altered, as a bad rebuild would leave them, each recorded with its new size and SHA-256:

| | planted | caught by |
|---|---|---|
| W1 | the ways' sign turned, in the tiles | twelve waters of 7-1011, 7-1012, the full sweep |
| W2 | the Penfeld and the Aulne in fathoms for brasses | **NOT CAUGHT** |
| D1 | Toulon, 1,600 cells 2 m deeper | **NOT CAUGHT** |
| D2 | Toulon, 36 cells of water dry, coast redrawn | **NOT CAUGHT** |
| D3 | the Sound outside the sheets, 2,506 cells 3 m shoaler | **NOT CAUGHT** |
| D4 | the Morlaix ceiling 4 to 400 | **NOT CAUGHT** |
| D5 | the Penfeld's band widened to 50 m either way | 7-1011b |
| D6 | the Percuil taken off the list | **NOT CAUGHT** |

D1 to D3 ran the five files and `test_coast`, less eleven long tests. W1 and W2 ran the same without `test_heights` and some long ones. D4 to D6 ran the audit's and the waters' tests alone. "Not caught" means by none of those.

# 2. "No tile moved"

**True of this hash** (OBSERVED). Every file under `data/charts` compared by its git digest: between cf794e60 and 3b0bed66 no tile differs, nor any coast line, nor the ground file; the manifest and one sheet's words do. The tiles that moved since a0b83494 are 2b-ii's own: 42 depth tiles and 20 height tiles, all channel-west's. Against the trunk only the five regions the work names differ.

**Do the mended tools make these tiles?** I could not rebuild: the sea bed's grids and the land model are not on this machine. I did what can be done without them. I put every harbour of the five regions, and channel-west's coarse level whole, through the mended tool's sheets, ways and ground again. Of some 250,000 cells they lay, **none came back other than it stands**. The cells that rest on the grids alone, and the heights, are the builder's word.

# 3. Step 2b-ii's own rules

| what | rule or hand | sourced? |
|---|---|---|
| a named water joined to the sea | **a rule for measuring, places by hand**: 24 waters listed. Cutting follows one general rule (each piece at the sounding nearest along the line, parted midway, a bed between), along thirteen lines drawn by hand | soundings yes, by leaf; six stretches a judgement, marked so; the widths not |
| later ground made water | **by hand**: a polygon each at Falmouth, Plymouth (one yard), Brest (four) and Bloscon | each names its sheet; the depth is a judgement at Falmouth, the yard, Bloscon and Brest's two yards, and says so |
| drowned high ground made land | **one rule** (five metres over the highest tide, opened by 45 m, under no sheet's patch), **switched on by hand** for three harbours. Brest (about 43,800 cells) and Scilly (15,300) are left, and the report says so | needs no sheet, by the lead's rule |
| Île Longue; Pendennis's north edge | by hand | Bellin's outline; the lead's ruling and Collins |

**Could it turn real land into water, or the reverse, elsewhere?** I looked at every cell of all five harbours and of channel-west's coarse level that moved since a0b83494 (OBSERVED):
- Every moved cell lies under a named way, patch or ground entry, but for 375, and those are old ground given back: 88 at Pendennis, 285 at the Garrison, 2 at Brest's castle. Nothing moved by accident.
- **Water made land by the shore rule**: 7,312 cells at Falmouth and 2,856 at Plymouth that lay under the datum, none at Roscoff. Drawn on a map they follow the known headlands: Falmouth's town hill, Penlee, Staddon, the Mewstone, St Anthony. Only three pieces stand apart from older land: the Mewstone, Mount Batten and the point below Stonehouse, all high in the model. The doubtful edges are in MAY 1.
- **Land made water**: only along the ways and in the patches. The largest is the shoal of St Marc at Brest, 8,357 cells, where the ground file gives the old cliff back.
- A bed takes any ground the *modern* model has under the highest tide within 400 m of a river, down to a drying bank. So a low marsh or quay floor of the period beside a river may now be foreshore. It never becomes deep water. INFERRED.
- Old Grimsby keeps 0.2 m, as before. Creeks nobody named are still shut, and the report says so ("Real water that stands as dry land").

# 4. Sources new to the hash

| source | its terms, on its own page | cited | dated note | in the one list |
|---|---|---|---|---|
| Collins 1693, the Internet Archive's scan | the work is free by age. The item names no licence (I read its record). The Archive's page gives me no text without a browser, so its words are the builder's | in each river, `Charts.md`; not by name in the credits | yes | **no** (A5) |
| Bellin 1764, *Port de Plimouth*, Rumsey | open with conditions: CC BY-NC-SA 3.0 on the image, credit asked. Read by me | yes | yes | **no** |
| Bellin 1773, *full size*, and Bellin 1764, *Isle de Bas*, Rumsey | the same. Read by me | yes | yes | **no** |
| EPSG record 10393 (figure older, entry new) | allows use and subsets with IOGP's ownership acknowledged; distribution for profit of the data forbidden; those given it to be told of the terms. Read by me | yes, in the credits | yes | **no** |
| OS archive; IGN's sheets; RGE ALTI | open. The first two read by me, the third in IGN's own catalogue | yes, in the credits | yes | yes |
| "the encyclopaedia" (two positions at Bas) | cannot be told: it is not named | **no** (A6) | no | no |
| eOceanic (UKHO), Puertos del Estado | older than the hash; the builder now records that they do not grant the use. Not read by me | `Charts.md`, `Tides.md`; not in the credits | **no** | **no** (A5) |

What this hash takes from works read at the Internet Archive that the trunk had not: Collins's soundings, names and words for the rivers and pools of Falmouth and Plymouth; Bellin 1773's soundings of the Penfeld, the Aulne and St Marc's shore and his outline of Île Longue; Bellin 1764's names at Bas.

**No picture, passage or file copied from a source that does not allow it** was found. Collins's short quotations are from a work of 1693. Île Longue's outline is a line of 27 points read off Bellin's sheet by hand: facts of a free work, though the nearest thing here to a tracing, where `scans-read.md` says "no tracing of one is in this repository".

# 5. The tests

Each with `--slow`, `-p no:cacheprovider` and `-o addopts=""`:

| file | |
|---|---|
| `test_chart_tools.py` and `test_chart_waters.py`, together | 62 passed in 138.48s |
| `test_chart.py` | 80 passed in 332.97s |
| `test_chart_audit.py` | 20 passed in 271.13s |
| `test_heights.py` | 75 passed in 238.18s |

# Not checked

- No rebuild from the grids or the land model; the "26 breakages" and the "byte for byte" rebuild are the builder's word.
- The sheets themselves were not opened: no sounding was read against its leaf.
- The passages, pinned days, marks' new places and the sailing of Bas, beyond the tests above. The conflict with the trunk. Windows.
- Tests outside the files named, against the plants.

# Left and removed

Scripts and outputs are in `v2/` beside this file, the pages read in `web/`. Removed: my worktrees `c1` and `c2`. The hash's worktree was only read; nothing was committed or pushed.
