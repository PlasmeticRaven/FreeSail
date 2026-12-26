# The Strait's heights: the plan (package 147, after the gate)

**Nothing of this is begun.** The owner, 23 December 2026, on the order: "The Strait first, and the others as recommended make
sense"; and on when: "You may queue them to launch as the next work, once everything currently being built is settled, unless
they are relied on for what else is currently in flight." The lead gives the hour. The way is the method's section 9
(`Method-Coastline-Heights.md`), and this is its first trial from the page.

## What the owner will look at

1. **The Rock from the sea.** Shipped game `strait`: from five miles south-west of Cape Trafalgar to Gibraltar road, by day. The
   Rock stands some 205 m on today's grid. The source says 427, and the land model's own highest is 370. Is it the Rock?
2. **Both shores at once** in the narrows off Tarifa: Spain's hills north, the Sierra Bullones and Ape's Hill south.
3. **Gibraltar bay** from the road (shipped game `mahon` begins there): the Rock over the ship, Algeciras and the Green Island
   across the bay.
4. **Ceuta and Tangier,** by an order of the owner's own.

## What it touches

| | |
|---|---|
| the region | `strait`, 35.5 to 36.4 N, 6.5 to 5.0 W: 12 coarse tiles, 14 fine; 3.8 MB of depths |
| its harbours | Gibraltar with Algeciras, Tarifa, Ceuta, Tangier; one is patched from a sheet |
| new | about 0.7 MB of heights at three seconds, and some 0.4 MB for each of the harbours at one second |
| the neighbours | Portugal to the west, the western Mediterranean to the east, Morocco (El Araiche) to the south: seams to be drawn right on both sides. Cadiz's patch is Portugal's, and is not in this step |
| marks | 100 features. Of the 31 above the water read against the land model so far (36 to 37 N alone), 5 have no ground of their own near them (the tower of La Peña, Santa Catalina at Tarifa, Punta Mala, Fort San Felipe, the Devil's Tower), and Gibraltar's, Carbonera's and Meca's heights are read low by the grid |
| the tide | small, about a metre: no river to shut, no metres of raise |

## The order of work

1. **The waters by name** (`tools/chart_waters.yaml`): Gibraltar's road and the Old and New Moles; Algeciras by both ends of the
   Green Island; Getares; Tarifa's roads, east and west of the isle; Ceuta's bay; Tangier's bay. The narrows themselves.
2. **The fill.** The recipe's note says that the world's tide over the Strait is Le Conquet's; package 93 has since given each
   place its own. Read what it is now before anything is raised.
3. **The patch at Algeciras cut at its own soundings** (Tofiño's), which was measured in step 4 and left for after the gate.
4. **Later ground back to water:** Gibraltar's harbour moles and reclaimed west side, the airfield's runway into the bay,
   Algeciras's container port, Ceuta's and Tangier's harbours, Tarifa's causeway and port. This is the step's real work: more of
   this shore is new than of any in the western Channel. A list of works with their years comes first.
5. **The drowned heads,** by the tool: 25,980 cells in the four patches are under water where the model has land.
6. **The marks,** each on its own ground, all in one move.
7. **The heights,** with the coarse grid by the harbours' rule from the start, and then the pins, once.

## The sources, and their terms by rule 7

| source | for | terms |
|---|---|---|
| Tofiño, *Plano geométrico de la Bahía de Algeciras y Gibraltar*, 1786 (Atlas Marítimo 1789; Rumsey 13360.037) | the bay's soundings and shore; already held | out of copyright by age; the scan's own terms are noted in `scans-read.md`, facts read and no image carried |
| Tofiño, *Derrotero*, 1787, pp. 4 to 27; Purdy, 1826 | Tarifa, Tangier, Ceuta, the marks; already held | the same |
| Tofiño's plans of Ceuta and of Tangier, if the atlas has them, and an English plan of Gibraltar | Ceuta's and Tangier's shore; the Rock's west side before its works | *to be found.* Each is read for its terms on its own page first, and listed the day it is read |
| Copernicus GLO-30 | the land's heights, four tiles (35 and 36 N, 6 and 7 W); two are fetched | as the western Channel's: its notice is in the credits |
| EMODnet 2024, GEBCO 2025 | the depths; no new fetch | held |

Where no open or period source serves, the source is cited and kept, by the owner's ruling, and none comes to the owner as a
question.

## The days that may move

- **Pinned:** none of the 22 pinned days sails here. Six truths make a world in the Strait: 7-269 (a ship laid up), 7-276 (the
  lights by night), 7-286 (bound east by the current), 7-290 (the seam at 5 W crossed), 7-294 (the frigate from Gibraltar to
  Port Mahon) and 7-309 (what the lookout raises); with `test_scenarios`, `test_ports`, `test_chart` and `test_tide`. *To be
  listed exactly, by what each reaches, before a cell moves.*
- **Shipped:** `strait`, `mahon`, `morocco`; each sailed on both trees and compared line by line.

## What I am unsure of

- **The Rock itself.** Its crest is a knife edge, and the land model's 30 m cells round it: 370 m at 36.1256 N 5.3439 W, for
  427. So by the model alone the owner sees a Rock an eighth too low. Either a second open height source serves there, or the
  crest is raised to its source's height along its own line, a judgement said as one. The first thing to settle.
- **How far inland:** the hills behind Tarifa and Tetuán run to 800 m and more. The whole region is only 0.7 MB, so all is held.
