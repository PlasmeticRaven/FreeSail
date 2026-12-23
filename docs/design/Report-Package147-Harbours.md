# Step 0 after the gate: the harbours' ground seen from afar (package 147; the lead's 23 December 2026, 02:35)

**This page says what the rule is, before any data is rebuilt.** The figures are from one trial build in a tree of its own.
No tile, height or feature of it is committed. The lead agreed the rule and the three things below it on 23 December, 02:57.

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
cell is the most of none, and the rule alone would close the Penryn and the Penfeld in places.

A neighbour's patch counts where it lies under this region's edge: Dartmouth's belongs to the middle Channel. A region takes
the rule when it is next built, by a switch in its recipe (`coarse_of_harbours`), so no other region's tiles part from the
tool. It lives in `tools/build_charts.py` (`coarse_of_fine`).

## What it does, measured on the five harbours

| | today | by the rule |
|---|---|---|
| the twelve marks standing from afar | 0 | 12 |
| far cells held as land over a river or shore the tide covers | 610 | 195, all shore cells more land than water |
| the 25 named waters in their bands | 25 | 25 |

Of 529,467 coarse cells 3,902 change what they are: 2,384 become land, 1,213 ground that dries, 305 water. The second line
keeps 18 cells, the Pierre Blanche's one of them; without it the first line sinks her.

**What it moves.** The keel does not read these cells, since the fine patch answers first: no road, berth or track changes.
But the sea breeze takes the lie of the coast from the coarse grid, so pinned days near these harbours may move. They are
moved once, at the end, old beside new.

## Three smaller things in the same rebuild, each ruled yes

- **The bank in Roscoff's road** (48.7377 N 4.0119 W; it dries 2.4 m, and struck a lugger that let go late). It is GEBCO's
  fill, and came up with step 4's raise. Bellin writes **three brasses** twice in open water there: the nearer falls 81 m
  from the bank by one fit of his sheet and 231 m by the other, and he dots drying ground at the cove's shore alone. *Proposed:*
  the road's north edge goes from 48.7370 to 48.7383 N, between 4.0185 and 4.0108 W, at his three brasses. The owner ruled for
  Bellin's depth in this road on 19 December.
- **Dartmouth's berth.** The river there is 480 m wide at the highest tide and 310 at the lowest; the deep channel I gave it
  is 170 m, five fathoms with a wall on each side, and a brig and a frigate touched as they swung. Imray gives 10 to 3½
  fathoms abreast the town, White says to keep the western shore aboard, and neither gives a width. *Proposed:* 3½ fathoms on
  each side of the five, to some 30 m of the water's edge at the lowest tide. The width is JUDGEMENT.
- **Two marks beside their own hills.** St Michael's Mount stands in the sea 290 m from its top, and the Bec de la Chèvre
  420 m from its head. *Proposed:* each point to the land model's top (50.1165 N 5.4783 W; 48.1701 N 4.5528 W). Days that see
  them move, with the rest.

## The truths it will bring

- Every coarse cell on a patch is what the rule says, read from the tiles as shipped, for every region that has the switch;
  so a patch changed without its neighbour built again is caught.
- A piece of land of a quarter of a cell is kept, one of less is not, and a river as wide as a cell stays open (planted).
- The twelve marks and the Pierre Blanche have height in the far layer, and the six rivers have none.
- The road holds three brasses at both of Bellin's soundings; the Dart holds 3½ fathoms across the berth.

## Not in it

- **Rocks with no ground in either grid** (the Bishop, the Crims, the Tas de Pois, Toulinguet and others): they are for the
  stand-in marks and dangers.
- **Creeks that stand dry in the fine grid** (the method's rule 9.4).
- **Any other region.** Each takes the rule when the owner sends us there.
