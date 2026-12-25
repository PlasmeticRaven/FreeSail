# The depth sweep, read: 35 roads against their pilots (package 147; the chart's share of carried fault 359)

By the chart session, 25 December 2026, for the lead, who says which rows are built and in what order. **Nothing here is built:** no data, no test, nothing named. Read on 7bc346cc (carried fault 352, with the outer roads under it). It goes on from `Report-Package147-ShoalRoads.md`: the 33 of its thirty-seven marks that 352 did not take, and San Sebastian de la Gomera and Santa Cruz
de Tenerife, which are on the list of truth 7-1123.

## How each was read

Each pilot's words were turned into a test of a place: his depth, his bearings, his distances, one mark seen on with another. Every place within a mile and a third of the present mark was held to them, every 40 metres. Of those that kept them, only places where a frigate floats on her whole circle were taken, by the engine's own rule (`regimes.floats_on_her_circle`). The tools are `kit/sweep2/`.

- **Bearings** are taken as each source gives them, by the heads of the features files. Tofiño's of the Mediterranean, Smyth, Norie, Bérard and the Derrotero are true. Purdy's, White's and Faden's are by compass, and are turned by the variation of the time: 17 to 18½ degrees west in the Mediterranean, 22 to 25 in the Channel.
- **A third witness, for the depth alone:** the Admiralty's pilots of 1913 and 1916. Where the old pilot and the later survey agree and our grid has less water, **the ground is wrong and not the mark,** and to move the mark would only hide it.
- **Three places and one measure are my own judgement.** The places, since the chart has no mark there: the Trinity bastion at Almería, the Isla Plana at Ivica, the little harbour in St Paul's Bay (taken for Mistra). The measure: the size of a "sail's breadth".

**In sum:** 22 marks go into their pilot's water by all his words, or by all of a second pilot's. Nine go into it, or near it, with one word of his that cannot be kept. At four the ground must be mended first.

Depths are the chart's water at its datum, in fathoms: *now*, *there*, and the *figure* that the mark bears. A braza is 0.91 of a fathom and a brasse 0.89.

## A. Twenty-two that move, the words kept

| road | now, figure; ground on the chart | the pilot | where they part | what would change |
|---|---|---|---|---|
| **Morlaix**, the river | 4.3, fig. 6; mud and sand (judgement) | up past the small island till above the point on the other side, 6 or 7 fathoms (Faden 1793, p. 44) | the mark is on the edge of the deep | 160 m W, 6.5 there: 48.6705 N 3.8822 W. Off the list of 7-1123 |
| **Naples** | 11.2, fig. 16; mud and clay, fine sand | St Elmo on with the lantern, Posilipo open south of the Ovo, 14 to 18 (Smith 1818 in Purdy 1826, p. 110); SSE of the light, less than a mile, 16, fine sand (Derrotero 1849, p. 85) | Smith's marks now cross among the modern port's moles, where a frigate has no room, so the Derrotero's are kept | 120 m SSW, 16.1: 40.8279 N 14.2633 E. The sentence gives Smith's marks and must give the other's |
| **Alderney**, Braye | 3.6, fig. 6; fine clean sand | before the lower town, 5 to 10 (White 1835, p. 120) | depth alone | 200 m ENE, 7.3: 49.7291 N 2.1919 W |
| **St Peter Port**, the Great Road | 7.6, fig. 12; very fine sand | before the town and north-east of Castle Cornet, 9 to 16 (White, pp. 94–95); half a mile from the castle (Faden, p. 34) | depth alone | 400 m ENE, 13.9, five eighths of a mile from the castle: 49.4579 N 2.5161 W |
| **Almería** | 8.2, fig. 11.4; sand, ballast stones | SSW of the Trinity bastion, 10 to 15 brazas, three quarters of a mile off the beach (Tofiño 1787, p. 48) | the mark is south of the bastion and too near in | 640 m SW, 12.2: 36.8216 N 2.4678 W. The survey of 1913 (p. 149) has the grid's depths to the fathom |
| **Ivica** | 5.1, fig. 6.9; oozy mud (Michelot, by 352) | 7 or 8 brazas, nearer the Isla Plana than the town (Tofiño, pp. 181–182) | depth alone | 280 m SSE, 7.0: 38.9073 N 1.4456 E |
| **Le Havre**, the Little Road | 1.9, fig. 3.5; pebbles and oysters on clay | halfway between La Hève and Havre, 3 or 4 at low water (de Gaulle in Faden, pp. 18–19) | depth alone | 360 m WSW, 3.4: 49.4938 N 0.0745 E |
| **La Rochelle**, Chef de Bois | 3.0, fig. 6; muddy ground | 5 to 8 (Faden, p. 79) | depth alone | 480 m W, 6.4: 46.1503 N 1.2420 W |
| **Maddalena**, Agincourt Sound | 6.4, fig. 12; weed, good holding | SSE of Punta Sardegna and WSW of Fort San Giorgio, 10 and 12 (Derrotero, p. 150); 11, the point 331° true, a quarter of a mile off (1913, p. 641) | the mark is east of both bearings | 480 m WNW, 9.9, the point at 331° and the shore at 450 m: 41.1883 N 9.3735 E. *Figure 10 for 12* |
| **Tarifa** | 9.8, fig. 16; sand | east of the isle before the sea gate, 16 to 20 brazas (Tofiño, pp. 8–9) | depth alone | 480 m SSE, 16.4: 36.0023 N 5.5952 W |
| **St Paul's Bay** | 4.8, fig. 8; soft mud and clay | abreast the little harbour on the starboard hand going in, 10 to 6 (Purdy, p. 164) | the mark is under the *other* shore | 840 m NW, 9.1: 35.9543 N 14.4019 E |
| **Leghorn** | 4.3, fig. 6; mud and sand | Gorgona's south end just open north of the Malora tower, the light SSE½E or SE by S, 5½ to 7 (Purdy, p. 93) | depth alone | 920 m WSW, 6.2, both marks kept: 43.5629 N 10.2610 E |
| **Licata** | 5.1, fig. 8.5; mud | about a mile SW of the town, 7 to 12 (Smyth 1824, p. xxi) | depth alone | 640 m SW, 7.5: 37.0841 N 13.9172 E. *Figure 7½ for 8½* |
| **Bizerta** | 4.1, fig. 8; fine sand and weed | a long mile east of the Marina bastion, 9 or 10 brazas (Derrotero, p. 266) | the mark is NE of it | 840 m ESE, 8.5: 37.2817 N 9.9076 E |
| **Dunkirk** | 4.0, fig. 8; clay mixed with sand | west of the town 6, 7 or 8; east of it, close to the jetties, 9 or 10, very good ground, clay with sand (Faden, p. 2) | the mark is in neither. The east berth "close to the jetties" is dry or shoal by the modern port | 840 m WNW, to the west berth, 6.8: 51.0636 N 2.3574 E. *Figure 7 for 8.* The ground is the east berth's |
| **Horta** | 21.7, fig. 34; sand and small shell | a mile and a quarter off the town, 35 or 40 brazas (Tofiño 1789, pp. 222–224) | the mark is a mile off | 600 m E, 34.4: 38.5305 N 28.6001 W |
| **Le Palais** | 5.4, fig. 10; sand and mud (no source found) | under the castle, 8, 10 or 15 by the distance (Faden, p. 72) | depth; and the ground is no pilot's | 760 m NNE, 9.4: 47.3629 N 3.1369 W |
| **La Goletta** | 3.3, fig. 5; soft mud | Cape Carthage NNE½E or NE by N, the Goletta between NW by W and W, 5 to 6 (W. Smith in Purdy, p. 334) | the bay has shoaled | 1,360 m S, 5.0, the Goletta by his bearing and the cape within half a point: 36.8138 N 10.3407 E |
| **Carloforte** | 3.0, fig. 6; weed | between Sant'Antioco and Carloforte, 6 or 7 (Smyth 1828, p. 306); south-east of the island for deep ships (1913, p. 694) | the mark is close under the town | 1,240 m SE, 6.2: 39.1317 N 8.3317 E |
| **Tangier** | 4.5, fig. 9; sand, weed-roots, coral | before the city, Malabata on Europa Point, 10 to 13 brazas (Tofiño, pp. 22–23) | the mark is inside that line | 440 m SE, 9.1, on the line: 35.7853 N 5.7904 W |
| **Porto Farina** | 2.5, fig. 5; fine sand | east of the fort, a long mile off the beach, 5 or 6 brazas (Derrotero, p. 267) | the river has carried the shore out since | 680 m SSE, 5.4: 37.1468 N 10.2500 E |
| **San Sebastian de la Gomera** | 7.9, fig. 12; sand (judgement) | a cable off the beach with the main street open, 15 to 7 (Glas in Purdy 1825, p. 219) | none: the mark keeps his words, and a brig touches as she swings | 80 m ESE, 11.5, 185 m off: 28.0876 N 17.1053 W. Off the list of 7-1123 |

## B. Nine that move, with one word that cannot be kept

| road | now, figure; ground on the chart | the pilot | the word that parts | what would change |
|---|---|---|---|---|
| **Collo** | 7.1, fig. 13; mud | the mosque NNW, 14 and 15 brasses, mud (Bérard 1837, p. 118); the town NW, Point Adjerda north, 15 to 18 brazas, sand and mud (Derrotero, p. 257) | the mosque bears NW by W at best. The survey of 1913 (p. 391) has 10 and 11 fathoms two cables from the town, where the chart has land, or under one: **the ground inshore is wrong too** | 440 m SSE, 12.0, the town at 304°: 36.9929 N 6.5872 E. *Figure 12 for 13.* Off the list of 7-1123 |
| **Reggio** | 8.3, fig. 15; sand (judgement) | half a mile to three quarters off, 20 to 10, the bank steep (Norie 1831, p. 110; Purdy, p. 115) | the distance: the chart has 48 fathoms at half a mile | 120 m W, 15.5, 680 m off: 38.1086 N 15.6393 E |
| **Gaeta** | 5.3, fig. 11; weed and ooze over mud | north and north-west of the town, 10 to 12 (Purdy, p. 103); two cables off the land north of it, 12 to 14 brazas (Derrotero, p. 81) | the bearing: that water lies north-east of the town. The survey of 1916 has 6½ half a mile north, as the chart has | 320 m ESE, 10.2: 41.2194 N 13.5914 E |
| **Angra** | 18.7, fig. 32; sand | east of Monte Brasil, 30 or 40 brazas (Tofiño 1789, p. 204) | the bearing, by a point or two: east-south-east | 560 m SE, 27.6: 38.6399 N 27.2123 W. *Figure 27½ (30 brazas) for 32* |
| **Girgenti** | 5.4, fig. 9; stiff clay | a mile and a quarter from the mole steps, 9; and 7 to 10 between the bank and the mole-head (Smyth 1824, p. xxii) | two fathoms of the nine, at his distance | 480 m SSE, 7.0: 37.2684 N 13.5261 E. *Figure 7 for 9* |
| **Trapani** | 5.6, fig. 9; mud, uneven and patchy | near the Colombara and opposite the light, 8 to 10 (Smyth, pp. xxvi–xxvii) | the side: the water is WSW of the light. The survey of 1913 (p. 530) has 8 or 10 two and a half cables south of it, where the chart has 5 | 280 m W, 8.7: 38.0063 N 12.4968 E |
| **San Fiorenzo** | 6.9, fig. 10; ooze, sand and weed | the town SSE, Porto Forno WNW, Mortella NNW, 9 or 10 (Purdy, p. 82) | a fathom of the depth; his bearings meet where the chart has 7 | 320 m NE, 8.0: 42.6893 N 9.2930 E. *Figure 8 for 10* |
| **Tabarka** | 4.0, fig. 8; fine sand with weed | half a mile east of the island, 9 or 10 brazas (Derrotero, pp. 262–263); 7 to 9 brasses (Bérard, p. 142) | the distance: nearer nine tenths of a mile. The survey of 1913 (p. 418) has 5 to 7 half a mile off the beach | 360 m ENE, 7.2: 36.9610 N 8.7747 E |
| **Lagos** | 10.0, fig. 14.6; clean sand | a frigate in 16 brazas; ships of the line in 20, ENE of the point, a mile (Tofiño 1789, p. 96) | a braza of the sixteen; and there are no 20 within a mile, 13½ fathoms being the most | 640 m SE, 13.7: 37.0876 N 8.6504 W |

## C. Four where the ground must be mended first

| road | now, figure; ground on the chart | the pilot, and the later survey | what the chart has there | what I would do |
|---|---|---|---|---|
| **Bona**, Fort Genois | 7.0, fig. 14; mud mixed with sand | the fort N 20° E, two cables and a half off, 15 or 16 brasses (Bérard, p. 131). **1913, p. 405: 13 and 14 fathoms, three cables south of the fort** | from nothing to three and a half | nothing to the mark. The bay south of the fort wants a patch from Bérard's words. A mark in 14 fathoms on this grid would lie three quarters of a mile from his |
| **Cagliari** | 3.5, fig. 7; mud | a mile SW by S of the mole, 6 to 8 (Smyth 1828, p. 206). **1913, p. 675: 6½ with Sant'Elia light 122° true, 10 with it 97°** | 1½ at Smyth's place; under one with the light at 122°; 4 or 5 with it at 97° | a patch likewise. *Until then* the Derrotero's berth, SSW of the city, would do: 1,320 m S, 6.3 |
| **Augusta** | 6.0, fig. 10; stiff clay | abreast the town, 8 to 11, moor in 10 (Smyth 1824, p. xv). **1913, p. 572: 9 or 10 abreast the town** | 7.6 at the most abreast the town | a patch likewise. *Until then* 560 m S, 7.6, the town NE |
| **Santa Cruz de Tenerife** | 30.4, fig. 30; dark sand and ooze | half a mile off, 35 or 30; a cable off, 6 to 8 (Purdy 1825, p. 215); 26 (H.M.S. *Tartar*, 1820) | thirty fathoms is 230 m off, on a steep slope. Nowhere between the town and the castle to the north does a brig float on her circle; abreast of the castle one does, in 17 | the bank to be drawn as he has it. With 339's harbours |

## What waits on 359, and what does not

- **No row needs a figure raised.** Each mark goes to its figure's own water, or the figure comes down to the water that is there, as Aix's did in 352. The seven figures that come down are in italics above; Augusta's and Cagliari's would with the marks. *These do not wait on 359.*
- **What does wait on it:** whether a captain gets there. His order lets go at the figure and two fathoms, by his own soundings, on the way in. A mark in its own water ends the case where that must fire before he can arrive. It does not mend the way he comes to an anchor, as the 42 captains of 352 showed.
- **The depths that fall short of the pilot with no survey to say why** (Girgenti, San Fiorenzo, Lagos) may be the grid's too. I have no witness, and say so.

## If they are built

- **It is data, and no tile:** features, port files, indexes, the fingerprint, as 352 was. A row of C is a patch, with its region's tiles built again.
- **The ways in.** 26 of the 35 ports have tracks that start and end at the mark, and each is read again by the audit, as Lisbon's had to be. The marks that move more than half a mile (Leghorn, La Goletta, Carloforte and, if it moves, Cagliari) are the likely ones to want a new last leg.
- **Tests that name a mark or its place:** Naples, La Goletta, Carloforte, Cagliari, Maddalena, St Paul's Bay, Bona and Tenerife in the known truths; Almería, Dunkirk, Le Palais, Lagos and Tangier in `test_chart.py`; Angra and Horta in `test_islands.py`; St Peter Port in `test_scenarios.py`. The table of ships laid up (`test_laid_afloat.py`) names Morlaix, La Rochelle, Le Palais and Lagos.
- **The order I would take:** first the three on the list of 7-1123 that have a place (Morlaix, Gomera, Collo; the fourth, Tenerife, has none). Then the two where a frigate has not her whole circle now (Le Havre, Porto Farina) and the nine where a seventy-four has not (Alderney, Ivica, La Rochelle, Maddalena, St Paul's Bay, Tabarka, Bizerta, Dunkirk, La Goletta). Then the rest of A and B, by region. C goes with 339 and 377, region by region.
