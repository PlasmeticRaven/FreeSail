# Step 0 after the gate: the harbours' ground seen from afar (package 147; the lead's 23 December 2026, 02:35)

**The rule, agreed by the lead on 23 December (02:57 and 03:17), and what was built by it.** Written first as a page before
any data was rebuilt, from a trial build; the figures here are the build's as committed. Dartmouth's berth, the page's (b), is
not in it: its channel proved to be drawn in the wrong place, and is a step of its own after this one (carried fault 266).

## The fault

The chart holds a harbour twice: at half a second (15 m), where the keel and the near view read it, and at three seconds
(93 m), which the view reads from beyond two kilometres. The western Channel's hills were raised and its rivers cut in the
fine grid alone. So from afar twelve marks sink or vanish (Drake's Island, Mount Batten, the Plymouth Mewstone, the Star
Castle, Peninnis Head, Round Island, Nornour, Annet, Hugh Town, the castle of Brest, Perharidy, the chapel of St Pol), and
the Truro river, the Helford, the Percuil, the Penryn, the Lynher and the Laira fill with land.

## The rule

1. **A coarse cell that lies whole on a harbour's fine patch is what most of the ground under it is:** the median of the
   36 fine cells there, land or water. It has no sounding of its own.
2. **No piece of land is lost for being small.** One that stands over the highest tide, and is the most of no cell, keeps
   the cell that holds the most of it, if it is a quarter of a cell or more in all (some 45 m by 30; JUDGEMENT). It is
   judged by its own size: by what lies in one cell, an islet across four would be lost and its like within one kept.

The named rivers are cut through that ground afterwards, as they are at every level: a river narrower than half a coarse
cell is the most of none. By the rule alone eight cells on five rivers' own lines would stand over the highest tide (two each
on the Penfeld, the Penryn and the Truro above Malpas, one each in Sutton Pool and Stonehouse creek), and 53 would dry on
nine; as built none is closed. (An earlier count, sixteen cells of the Penryn, was of Falmouth's own waterfront, which the
way it was taken along brushes.)

A neighbour's patch counts where it lies under this region's edge: Dartmouth's belongs to the middle Channel. A region takes
the rule when it is next built, by a switch in its recipe (`coarse_of_harbours`), so no other region's tiles part from the
tool. It lives in `tools/build_charts.py` (`coarse_of_fine`).

## What it does, on the five harbours

| | before | by the rule |
|---|---|---|
| marks of the harbours' own ground that stand from afar, of the fifteen read (truth 7-1095) | 4 | 15 |
| far cells of land where the harbour has none under them: Falmouth, Plymouth, Scilly, Brest, Roscoff (truth 7-1095b) | 118, 119, 19, 45, 16 | 0 |
| the 25 named waters in their bands | 25 | 25 |

Of the five harbours' 529,467 coarse cells some 3,900 change what they are: about 2,400 become land, 1,200 ground that dries,
300 water. The second line keeps 18 cells there, the Pierre Blanche's one of them, and one in Dartmouth's patch. The three
cells listed by hand for the English Castle in step 2b-ii are taken out: the rule holds her.

**No road, berth or track changes by the rule:** the keel reads the fine patch first. But two things take the lie of the coast
from the coarse grid (`Chart.coast_trend`): the sea breeze, and the planner when it lays a mark to seaward of a headland. So the
days were sailed again, old beside new: see "What moves in the days".

## The two smaller things in the same rebuild

- **The bank in Roscoff's road** (48.7377 N 4.0119 W; it dried 2.4 m, and struck a lugger that let go late). It was GEBCO's
  fill, for EMODnet knows nothing there, and came up with step 4's raise. Bellin writes **three brasses** twice in open water
  there, and dots drying ground at the cove's shore alone. The road's north edge goes from 48.7370 to 48.7383 N, between 4.0185
  and 4.0108 W, at the sheet's three brasses: 3.6 m at the datum, longer and no deeper than the road the owner ruled on.

  | the sheet fitted by | first sounding | second sounding | the nearer to the bank |
  |---|---|---|---|
  | **all seven marks (taken)**, the fit that places the sheet's rocks | 48.7359 N 4.0140 W | 48.7381 N 4.0150 W | 231 m |
  | the six marks nearest the road | 48.7377 N 4.0130 W | 48.7400 N 4.0137 W | 81 m |

  The fit taken is the one the Pierre Blanche and the Roche Piguet stand by, and it asks the lesser change. The east and west
  bounds, either side of both soundings, are JUDGEMENT.
- **Two marks beside their own hills.** St Michael's Mount stood in the sea 285 m from its top, and the Bec de la Chèvre 425 m
  from its head. Each point is the land model's top now (50.1165 N 5.4783 W; 48.1701 N 4.5528 W).

## The truths

- **7-1093,** the rule on a made patch laid askew: a hill stands, a river as wide as a cell runs, an islet of a quarter of a
  cell is kept within one cell or across four, a lesser rock is not, and a neighbour's patch counts.
- **7-1094,** every coarse cell on a patch is what the rule says, read from the tiles as shipped, for every region that has the
  switch: so a patch built again, and not the region it lies under, is found. On the trial build, made without the second line,
  it named its nineteen cells.
- **7-1095 and b,** the fifteen marks stand from afar, and no land is seen from afar where a harbour has none.
- **7-1096 and b,** the road holds three brasses at both of Bellin's soundings and where the lugger struck; the two marks stand
  on their own hills.
- **7-1108,** the rule in its place in the build: the made region of 7-1088 built under the switch, and without it. The marks'
  ground, given to the fine grid alone, stands from afar; so does a hill of a neighbour's patch over the edge; the river, the most of
  no coarse cell over the land, runs at its depth; and off the patches no cell changes. (Its fixture's record of the neighbour's tile
  carries its corner and its harbour now, as the manifest's do. No test that stood is changed.)
- *Changed:* 7-1017 read each sheet's sounding in every coarse cell too. On a harbour's patch, where a region has the rule,
  those cells are 7-1094's; it reads every fine cell as before, and its plants are found.

- *Changed, the view's own* (`tests/test_coast_in_sight.py`; the cloud's push check found it, and my list had not the file): four
  tests stood on what this step takes out of the shipped chart. **Ground that covers under a far height of 6 m** was found at
  three places by Falmouth and Plymouth. That height was the chart's fault and is gone, so the test puts it back in a chart of
  its own and asks of the view what it asked. **Land raised in the finer cells alone** was raised on Drake's Island, water when
  the test was written; the island stands in the far grid now and was read for it, so it is raised in open water. Planted in
  the view's code, each fault the four are for is found as before.

## Counts that move, old beside new

| | before | now |
|---|---|---|
| Roscoff's patch, cells of land over the datum (7-1012); the other four the same | 426,897 | 426,569: the false bank's 328 |
| the 3-second heights: cells held, bytes (7-969) | 3,392,661; 4,123,680 | 3,394,349; 4,126,454 |
| the ports' 1-second heights: bytes (7-970) | 2,248,468 | 2,248,531 |
| of them Roscoff's points, and Dartmouth's | 513,054; 308,827 | 513,056; 308,937 |

A port's piece reaches beyond its half-second patch, and there its points are ground as the coarse grid has it: so five tiles
of the near heights move, at the patches' edges. The twenty tiles of 75 whose count or mean moves (7-977):

| tile | points, mean height before | after |
|---|---|---|
| 1s/174688_-14656 | 208,638, 67.33 m | 208,639, 67.33 m |
| 1s/175200_-14656 | 60,988, 28.5 m | 60,989, 28.5 m |
| 1s/180832_-13120 | 77,605, 104.42 m | 77,651, 104.38 m |
| 1s/181344_-12608 | 3,188, 45.77 m | 3,169, 46.14 m |
| 1s/181344_-13120 | 187,738, 75.15 m | 187,821, 75.13 m |
| 2/173664_-16704 | 200,313, 65.86 m | 200,897, 65.84 m |
| 2/173664_-18240 | 42,605, 55.57 m | 42,602, 55.57 m |
| 2/175200_-15168 | 14,321, 35.1 m | 14,643, 34.74 m |
| 2/178272_-22848 | 1,086, 24.72 m | 1,204, 24.92 m |
| 2/178272_-24384 | 105, 14.01 m | 121, 13.8 m |
| 2/179808_-13632 | 39,595, 97.88 m | 39,596, 97.89 m |
| 2/179808_-15168 | 46,604, 72.48 m | 46,744, 72.37 m |
| 2/179808_-16704 | 18,366, 81.19 m | 18,413, 81.02 m |
| 2/179808_-18240 | 80,079, 78.94 m | 80,176, 78.92 m |
| 2/179808_-19776 | 141,740, 87.65 m | 141,922, 87.59 m |
| 2/179808_-22848 | 854, 18.63 m | 849, 18.78 m |
| 2/179808_-24384 | 194, 16.77 m | 187, 17.16 m |
| 2/181344_-13632 | 208,888, 103.63 m | 208,892, 103.63 m |
| 2/181344_-15168 | 259,987, 248.7 m | 260,171, 248.55 m |
| 2/181344_-16704 | 257,081, 147.63 m | 257,089, 147.63 m |

## What moves in the days

Every day was sailed on the small hash before this step (cfbb125d) and on this one, and every line compared; and a third time on
this one with the two marks put back where they stood, to part that cause from the ground's.

**The pinned days: three pins move, each by one line, and the cause of all three is the Bec de la Chèvre's mark.** The other
twenty of the twenty-four tests stand. The lookout raises her at the same tick in the same words, and the bearing and the
distance under them are to her new place, about a degree and 40 m different. With the two marks put back each digest is the
old one: the harbours' rule itself moves no pinned day.

| the pin | before | now | the line |
|---|---|---|---|
| the merchant passage (`GATE_5C_MERCHANT_DIGEST`; truth 77 reads it too) | 3238f4ed0f59a9d2 | df9e0d2e3f011897 | 94440, "Le Bec de la Chèvre bearing SE by E, distant four leagues" |
| the schooner on an intent alone (`GATE_6A_INTENT_DIGEST`) | df452077bf7d1012 | 22afe7363d153f4c | 106620, the same, five leagues |
| the fake captain's day (`GATE_6A_FAKE_CAPTAIN_DIGEST`, truth 78) | 5ab38507d792a633 | 9ab5c2beb3aca2a3 | 94440, the same, four leagues |

**The nine shipped days that sail these waters, twelve hours each at seed 7** (no test pins them): five are the same to the last
byte (`merchant-ship`, `merchant-brig`, `merchant-cutter`, `prize-home`, `the-channel-observed`), and four move. The two marks
move none of them. Each cause was proved by giving that thing the old chart and nothing else: the day then has the
old digest.

| the day | lines, digest before | now | what moves | the cause |
|---|---|---|---|---|
| `dispatches-falmouth` | 920, 22f01bafdd9f7e07 | 899, 4781992491ceea22 | the ship's first mark out of Falmouth is a tenth of a mile over (50 06.3 N 5 01.9 W for 50 06.2 N 5 01.8 W), and the day goes on from there: 652 lines out and 631 in; she ends 111 m off | the planner's reading of the coast's lie, alone |
| `smack-falmouth` | 133, 153596cabce0f557 | 152, 08bdf8d6768db3bc | the smack's own track is the same; of the world's ships about her a merchant brig works out of the harbour otherwise: 6 lines out and 25 in | the same, alone |
| `merchant-schooner-plymouth` | 140, be49e4393f5fe2a8 | 140, 30dfe19a7698d936 | nine lines: five of the wind's shifts by 2 to 18 seconds, one gust's mean by a knot, a far schooner lost sight of sooner | the coast's lie again, read by the planner and by the sea breeze both |
| `lugger-roscoff` | 116, c5e271870ca97dc8 | 116, 9138f199a7b2e502 | two lines as she lies at anchor: the nearest land bears NW of her and not N; and figures no line prints, one of the world's ships 6 m off her old track from 19,800 s | two: the false bank gone from the road (put back, every word is the old one), and the coast's lie read by the sea breeze (put back with it, the digest is) |

*One of the world's ships is newly lost in this day, by the planner and not by the ground.* She is the Danish merchant brig in
`smack-falmouth`, tin from Falmouth to Roscoff. Sailed again for 24 hours three ways, her own log kept and her place each five seconds:

| the chart | what becomes of her |
|---|---|
| before this step (cfbb125d) | aground at 6,739 s on mud up the Carrick road (50.2010 N 5.0339 W), and there to the end of 24 hours; not lost |
| this step | "on the Black Rock" at 14,224 s, at three knots and a half on a falling tide, stove and making water; settling at 30,370 s; "lost where she lies" at 42,615 s (50.1434 N 5.0320 W) |
| the old chart, every cell of it, with the planner alone given this step's reading of the coast's lie | as on this step, her track the same to the last figure and the same four seconds; the player's day has this step's digest at 12 hours and at 24 |

So the ground is older than this step: of 40,401 depths read within a kilometre each way of the rock none differs, and its record is the same. What this step
moves is the first mark of the plan, by a tenth of a mile (50 06.3 N 5 01.9 W, for 50 06.2 N 5 01.8 W); from there her tacks fall otherwise. On
both charts her master's own words, from the first course he shapes, are "the line crosses the Black Rock", and he stands on: carried fault 287.
Before, she took the mud before she came to it. (A danger is struck within a cable of its mark, `Chart`'s rule for every one, so she lies
193 m from it.) In `merchant-schooner-plymouth` another of the world's ships lies aground at one place on both charts (50.3187 N 4.1219 W).

**The planner's passages:** the 88 between eight ports and the two edges of the chart, laid on both. The same 32 are refused on
both. In 21 a turning mark is laid elsewhere, for the coast's lie at its headland is read a little differently: off the Isles of
Scilly by 1,142 m (four passages), off the Isle of Bas by 835 m (twelve), three others by 71 to 111 m, and Brest's to Morlaix
turns once fewer (refused on both). The marks moved are in 35 m of water or more; all but one lie over two miles from the shore, and
that one, on Brest's to Morlaix, 1.35 miles, where it was 1.42. (The chart's reader counts 22: two of them by less than a metre.)

## What was planted, and what found it

Each in a scratch copy; nothing planted, every truth passes.

| planted | found by |
|---|---|
| the mean for the median; an islet judged by what lies in one cell; the least size a twentieth of a cell, or a half; cells part on the patch taken | 7-1093 |
| the second line taken out; the patch laid a fine cell off | 7-1093 and 7-1094 |
| no neighbour's patch read | 7-1094 |
| the coarse tiles as they were: all, or one alone (Brest's, one of Scilly's, the one under Dartmouth's patch) | 7-1094 |
| Roscoff's fine tiles as they were, and not the region | 7-1094, 7-1096 |
| the coarse tiles as they were | 7-1095, eleven marks |
| the far heights as they were, with their records in the manifest | 7-1095 and b |
| the two marks as they were | 7-1096b, both |
| *in the build itself:* the rivers cut before the rule; level 2 never given the harbours; a neighbour's patch not handed over (the tools' reader's three, which nothing found before) | 7-1108 |
| the harbours handed over without the marks' ground; the cells taken not marked as written; the rule kept where a region has no switch; the switch not recorded | 7-1108 |

*What they do not find:* a coarse tile whose distances to the shore alone are old, its ground being right; the build's own check of
each tile against its record finds that.

## Four tests of the view that stood on the old far ground

`tests/test_coast_in_sight.py` was not in this step's first list of tests, and the cloud's check found four of its tests failing. Each
had taken its case from the shipped chart, and the case was a fault that the rule puts right. Each now makes its case in a chart of its
own, and asks the view the same question.

| test | it stood on | it stands on | planted, and found by it |
|---|---|---|---|
| `test_ground_that_covers_is_drawn_by_the_tide_and_not_by_the_height_a_far_cell_holds`, `[clear of the centre]` | far heights of 6.1 to 6.2 m that the shipped layer held over ground that covers | 6.1 m put over such ground in the test's own chart, after asserting that the shipped layer holds none | the far cell keeps its height over ground that covers (`_covers` dropped, `freesail/api/viewer_coast.py`) |
| the same, `[falmouth]` | the same, off Falmouth | the same | the same |
| the same, `[plymouth]` | the same, off Plymouth | the same | the same |
| `test_land_raised_in_the_finer_level_alone_is_never_open_sea` | an island raised at 50.3558 N 4.1535 W, water in the far grid; it is Drake's Island, and the far grid has it now, 20.5 m | an island raised in open water at 50.3450 N 4.1480 W | land read by the level's own cells alone (`_land_of_the_chart`) |

**Two more had lost their case and passed without a word;** the view's reader found the first (its ninth verdict) and measured the loss of
both. The shipped far layer had held land over ground that covers, and with the harbours' rule it holds none: right for the chart, and
nothing left for these to judge.

| test | it met before the rule | after it | now |
|---|---|---|---|
| `test_a_far_cell_keeps_its_height_but_over_ground_that_covers` | 183 far cells whole under the tide, in eight blocks | none | 476, put into a chart of its own, by twos; it asserts that it met them in every block |
| `test_a_river_is_open_water_at_high_water_from_afar_as_from_close_by`, eight rivers | rivers filled in the far layer | rivers cut in it | each filled again in a chart of its own, 56 to 199 far cells; it asserts that it did |

*What it gains, by the tests of this file that fail when a fault is planted in the view:*

| planted in `_covers` | on the trunk (the reader's count) | with the rule, before this | now |
|---|---|---|---|
| dropped whole | 11 | 4 | 12 |
| its first half: ground that lies whole under the tide | 7 | 2 | 11 |

And one is added, by the reader's leave: `test_a_harbours_mark_stands_at_its_height_from_afar`, Drake's Island, the Star Castle and the castle
of Brest as the page is given them from three kilometres. On the chart before this step all three fail it.

## What the chart's reader found beside it (its sixth verdict: no must)

- **The Black Rock's mark at Falmouth stands 365 m south of the rock,** in 9 m of water; older than this step. To be mended with Mylor Point's
  mark, the next of this harbour.
- **Roscoff's road ends in a wall on the north:** 3.6 m of water and then ground that dries 2 m, within two or three cells. A lugger let go
  near Bellin's second sounding (48.7378 N 4.0145 W) swung to the edge and lay aground 4.8 hours at a spring's low water. The port's own
  berth is clear of it.
- **One passage passes the Isle of Bas nearer,** at 1.5 miles for 2.1: from the south-west edge to Morlaix. Its water is good.
- **Older, and as before:** in ten coarse cells a river is cut where the fine grid has no such depth (the Cattewater, the Laira, off Sutton
  Pool, the Dart and one by St Mawes), seen from afar alone; and a 74 at Carrick Road's anchorage swings toward the St Mawes bank and lay
  aground 2.9 hours at a spring's low water.

## What the tools' reader found (no must, one should, five mays)

- *The should:* no test held the rule's place in the build. 7-1108 does, above.
- **A tie takes neither side's height.** Where 18 of a coarse cell's 36 fine cells are land and 18 water, the median is the mean of the two
  middle heights, which is neither; about 920 cells tie so between land and water at the datum. It is kept: at a shore of one to one
  a height between the two is as true as either. The rule's own words are to say so, in the next commit that moves the build's
  fingerprint, for they stand in the tool.
- **Two small rocks in one coarse cell are counted together.** Left: of the nineteen kept today none is such a pair, and a cell that two
  rocks fill by a quarter between them is as foul as if one did.
- **3,239 coarse cells at the patches' edges are read by neither 7-1017 nor 7-1094:** they lie part on a patch. Left, and said: none
  lies under a sheet's patch today.
- **The two marks' own lines say "by the land model" and do not name it.** To be named in the same commit as the first.
- **St Michael's Mount's mark lies 67 m from its top,** at 37.7 m of its 41.9. Left: it is on its own hill.

## On the trunk again

The trunk at 7733e3d0 was taken in (the crewing pause, and the ships in view): no file changed on both sides. Run here on the merged tree, with the
slow tests: the files that joined, the view's and the ships' in WebGL, 295 passed and one failed; that one is the picture's time budget
(`test_picture_gl`), which by its own words is run alone on a quiet machine and was run beside four other jobs; the cloud ran it
alone on this tree, and it passed. Then six pinned days (the merchant's, truths 77 and 78, the intent's, the cruise's part of 77, and the owner's
tender), 6 passed; and `test_chart`, `test_chart_tools`, `test_chart_waters`, `test_heights`, `test_ports`, `test_squadrons`, `test_business` and
`test_replay`, 405 passed. The push check on 135e4704 is green: 12,455 passed, none failed. An earlier push of this step shows a failed
"downloads" run: GitHub found no Apple-silicon Mac to try it on, and nothing of this step is in that.

## Not in it

- **Dartmouth's berth**, above.
- **Rocks with no ground in either grid** (the Bishop, the Crims, the Tas de Pois, Toulinguet and others): they are for the
  stand-in marks and dangers.
- **Creeks that stand dry in the fine grid** (the method's rule 9.4).
- **Any other region.** Each takes the rule when the owner sends us there.
