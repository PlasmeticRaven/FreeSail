# Package 147: the drowned ground in every region's harbour boxes (measuring only)

The lead's word of 2026-12-18, 03:26: measure every region's harbour boxes by 2b-ii's own
measure, and bring the table before anything is built. Nothing here is built; no tile moved.

## The measure

- **The chart**: each region's level-3 tiles over each harbour box as the trunk holds them
  (on 483fa9e7, before 2b-i), at 0.5″.
- **The land model**: Copernicus GLO-30 (the heights layer's), the works taken out where a
  region has a works file (channel-west and mediterranean-west), raised to the chart's datum
  by the tide's mean level. Its 1° tiles were fetched into a folder of their own and deleted
  after each region; none is committed. The same model serves every region. Three 1°
  squares have no model tile, being open sea: N50 W7 (channel-west), N42 E5 (gulf-of-lion),
  N40 E1 (catalan-coast).
- **Drowned**: a cell the chart has under its datum (below 0.0 m) where the model's ground
  stands more than a metre over the highest tide, outside the patches' own sea polygons.
  Bodies are joined eight ways.
- **For each body**:
  - its cells;
  - its centre;
  - the model's greatest height over the highest tide;
  - how far it lies past the chart's own shore (the greatest distance of its cells from the
    chart's land);
  - its cells 5 m or more over the tide, and how many of them survive the 45 m opening
    (2b-ii's test of old high ground against roofs and quays);
  - its elongation (the ratio of its long axis to its short);
  - whether it touches the chart's land;
  - the nearest feature by its period name, and the features standing in it.
- **The measure's reading**, by rule, for the lead's ruling and not a decision:
  - *old high ground: a head or island the chart lost*: a quarter or more of its cells
    survive the opening (and at least 50);
  - *shore strip: the chart's coast drawn inside high land*: as above, but long (elongation
    4 or more) and touching the chart's land. The level-3 grid's general offset, not ruled
    in;
  - *line-shaped: a mole, quay or breakwater?*: long, with under a tenth surviving the
    opening;
  - *low ground: a sheet needed, or the model's error*: under a tenth of its cells 5 m over
    the tide;
  - *mixed*: the rest (high ground thin or patchy: roofs, quays, a town's front).

Channel-west and channel-mid were measured before by the same rule, for 2b's note and the
Torbay finding. They are measured again here so that every row is alike. The level-2 heads
drowned in channel-west (Berry Head, Pentire Head, the Pointe de Primel, Barnenez, Efford
Beacon; Mount Batten's Old Stack reads −22 m) lie outside the harbour boxes and are not in
these counts.

## By region, and the cost

The cost of mending is given two ways:
- **(A)** every head, island and shore strip (the first two readings), any size;
- **(B)** only the bodies that hold a mark a pilot names (a feature standing in the body).

Cells and level-3 tiles are counted for each. Pinned days are not measured until something is
built: the shipped scenarios that call at a region's ports are counted as their measure. A
pinned long day is re-run old beside new when its waters change.

| region | boxes | bodies | cells | level-3 tiles | (A) heads, islands and shore strips: cells / tiles | (B) bodies holding a named mark: cells / tiles | shipped scenarios calling there | model tiles read |
|---|---|---|---|---|---|---|---|---|
| azores | 3 | 37 | 13,632 | 7 | 13,135 / 7 | 6,282 / 3 | 1 | 3 |
| balearics | 4 | 134 | 30,945 | 12 | 22,480 / 6 | 10,609 / 5 | 3 | 6 |
| biscay-north | 6 | 60 | 8,545 | 15 | 609 / 2 | 243 / 1 | 1 | 5 |
| biscay-south | 7 | 218 | 32,246 | 25 | 16,648 / 16 | 8,996 / 5 | 2 | 6 |
| canaries | 7 | 68 | 20,080 | 13 | 9,344 / 4 | 11,769 / 4 | 1 | 5 |
| catalan-coast | 3 | 60 | 33,370 | 12 | 2,767 / 4 | 6,546 / 3 | 1 | 3 (no tile, sea: N40_E001) |
| channel-east | 8 | 100 | 17,598 | 17 | 3,732 / 4 | 2,305 / 2 | 1 | 7 |
| channel-mid | 6 | 108 | 26,872 | 23 | 20,651 / 16 | 3,817 / 6 | 3 | 5 |
| channel-west | 5 | 318 | 103,564 | 43 | 92,797 / 35 | 21,730 / 15 | 29 | 6 (no tile, sea: N50_W007) |
| gulf-of-lion | 4 | 198 | 95,085 | 22 | 80,318 / 19 | 37,830 / 15 | 1 | 4 (no tile, sea: N42_E005) |
| ligurian-sea | 6 | 227 | 104,353 | 22 | 79,511 / 18 | 20,041 / 11 | 1 | 7 |
| madeira | 2 | 7 | 148 | 3 | 0 / 0 | 0 / 0 | 2 | 3 |
| mediterranean-west | 4 | 109 | 13,752 | 13 | 4,707 / 5 | 2,312 / 2 | 1 | 5 |
| morocco-larache | 2 | 3 | 117 | 2 | 0 / 0 | 0 / 0 | 1 | 2 |
| morocco-mogador | 2 | 12 | 2,837 | 2 | 0 / 0 | 0 / 0 | 1 | 2 |
| morocco-sallee | 5 | 27 | 3,290 | 6 | 208 / 1 | 40 / 1 | 1 | 5 |
| portugal | 6 | 140 | 25,234 | 19 | 13,293 / 9 | 6,277 / 4 | 1 | 8 |
| sardinian-sea | 5 | 69 | 17,040 | 15 | 4,219 / 6 | 14 / 2 | 1 | 6 |
| sicily | 20 | 324 | 166,387 | 49 | 140,125 / 29 | 74,958 / 18 | 1 | 14 |
| strait | 4 | 91 | 25,980 | 12 | 13,150 / 8 | 7,597 / 6 | 3 | 2 |
| tunis-coast | 5 | 353 | 37,242 | 17 | 98 / 1 | 0 / 0 | 1 | 5 |
| tyrrhenian | 6 | 66 | 13,550 | 13 | 11,217 / 7 | 270 / 4 | 0 | 7 |
| **all** | | **2,729** | **791,867** | | **529,009** | **221,636** | | |

(A) is two thirds of all the drowned ground, and (B) about a quarter. The largest of (B):
- Sicily's 74,958: chiefly the strait of Messina's shores drawn short (Reggio's road, Point
  Pezzo with the Torre di Cavallo, and Messina's citadel and braccio: 37,064), then
  Milazzo's castle (14,334), St Paul's Bay (7,259) and Trapani (5,251);
- the Gulf of Lion's 37,830: Pomègue (10,323), Toulon's Rascas (6,335) and the Grosse Tour
  (3,723), and Villefranche's Cape Ferrat and its fort and light (4,813);
- channel-west's 21,730: Falmouth town (5,231), St Mathieu's point and light (3,952),
  Pendennis (2,545), the Star Castle (2,529), Kermorvan (2,107) and Penlee (1,203). 2b-i takes
  the four marks; the rest are 2b-ii's.

## By box

| region / box | bodies | cells |
|---|---|---|
| azores / angra | 10 | 1242 |
| azores / ponta-delgada | 8 | 5297 |
| azores / horta-pico | 19 | 7093 |
| balearics / palma | 50 | 9874 |
| balearics / port-mahon | 34 | 16866 |
| balearics / ivica | 39 | 3935 |
| balearics / algiers | 11 | 270 |
| biscay-north / lorient-port-louis | 17 | 3051 |
| biscay-north / belle-ile-palais | 3 | 378 |
| biscay-north / quiberon | 2 | 86 |
| biscay-north / loire-paimboeuf | 29 | 1102 |
| biscay-north / la-rochelle | 5 | 3397 |
| biscay-north / aix-basque-roads | 4 | 531 |
| biscay-south / royan-verdon | 20 | 3495 |
| biscay-south / santander | 19 | 1100 |
| biscay-south / gijon | 18 | 5199 |
| biscay-south / ferrol | 70 | 4913 |
| biscay-south / corunna | 30 | 4475 |
| biscay-south / vigo | 44 | 12143 |
| biscay-south / bayona | 17 | 921 |
| canaries / santa-cruz-de-tenerife | 9 | 4122 |
| canaries / orotava | 7 | 6996 |
| canaries / las-palmas | 25 | 7445 |
| canaries / arrecife | 10 | 971 |
| canaries / santa-cruz-de-la-palma | 4 | 95 |
| canaries / san-sebastian-de-la-gomera | 11 | 301 |
| canaries / cabras | 2 | 150 |
| catalan-coast / barcelona | 26 | 17437 |
| catalan-coast / tarragona | 23 | 15847 |
| catalan-coast / alfaques | 11 | 86 |
| channel-east / spithead | 39 | 6757 |
| channel-east / poole | 23 | 4415 |
| channel-east / downs | 0 | 0 |
| channel-east / dover | 7 | 335 |
| channel-east / le-havre | 19 | 5283 |
| channel-east / boulogne | 0 | 0 |
| channel-east / calais | 10 | 801 |
| channel-east / dunkirk | 2 | 7 |
| channel-mid / dartmouth-torbay | 22 | 14286 |
| channel-mid / portland-weymouth | 35 | 9127 |
| channel-mid / guernsey | 23 | 819 |
| channel-mid / jersey | 4 | 16 |
| channel-mid / alderney | 20 | 2151 |
| channel-mid / st-malo | 4 | 473 |
| channel-west / falmouth-helford | 53 | 14206 |
| channel-west / plymouth-cawsand | 47 | 18080 |
| channel-west / scilly | 86 | 21311 |
| channel-west / brest-iroise | 110 | 41016 |
| channel-west / roscoff | 22 | 8951 |
| gulf-of-lion / toulon | 63 | 22867 |
| gulf-of-lion / marseille | 27 | 20646 |
| gulf-of-lion / hyeres | 100 | 43043 |
| gulf-of-lion / villefranche | 8 | 8529 |
| ligurian-sea / genoa | 38 | 6940 |
| ligurian-sea / leghorn | 54 | 31609 |
| ligurian-sea / porto-ferrajo | 21 | 8575 |
| ligurian-sea / san-fiorenzo | 20 | 11716 |
| ligurian-sea / ajaccio | 17 | 11421 |
| ligurian-sea / agincourt-sound | 77 | 34092 |
| madeira / funchal | 5 | 101 |
| madeira / porto-santo | 2 | 47 |
| mediterranean-west / malaga | 32 | 4078 |
| mediterranean-west / almeria | 15 | 1925 |
| mediterranean-west / cartagena | 24 | 5955 |
| mediterranean-west / oran | 38 | 1794 |
| morocco-larache / larache | 1 | 31 |
| morocco-larache / mamora | 2 | 86 |
| morocco-mogador / mogador | 4 | 489 |
| morocco-mogador / agadir | 8 | 2348 |
| morocco-sallee / sallee-rabat | 1 | 40 |
| morocco-sallee / fedala | 4 | 1604 |
| morocco-sallee / dar-el-beida | 7 | 1232 |
| morocco-sallee / mazagan | 0 | 0 |
| morocco-sallee / safi | 15 | 414 |
| portugal / oporto-douro | 8 | 747 |
| portugal / lisbon-tagus | 51 | 3672 |
| portugal / setubal | 35 | 7426 |
| portugal / lagos | 0 | 0 |
| portugal / faro | 6 | 306 |
| portugal / cadiz-bay | 40 | 13083 |
| sardinian-sea / bougie | 9 | 904 |
| sardinian-sea / djidjelli | 16 | 4845 |
| sardinian-sea / collo | 12 | 6614 |
| sardinian-sea / stora | 17 | 1580 |
| sardinian-sea / bona | 15 | 3097 |
| sicily / valletta | 28 | 13354 |
| sicily / marsaxlokk | 17 | 6435 |
| sicily / st-pauls-bay | 15 | 9214 |
| sicily / gozo-mgarr | 9 | 403 |
| sicily / syracuse | 5 | 481 |
| sicily / augusta | 37 | 1418 |
| sicily / catania | 11 | 640 |
| sicily / faro | 29 | 63126 |
| sicily / milazzo | 12 | 20731 |
| sicily / palermo | 11 | 675 |
| sicily / trapani | 67 | 14533 |
| sicily / marsala | 6 | 1601 |
| sicily / sciacca | 2 | 33 |
| sicily / girgenti | 9 | 886 |
| sicily / licata | 14 | 901 |
| sicily / terranova | 7 | 174 |
| sicily / passaro | 1 | 123 |
| sicily / lipari | 31 | 17733 |
| sicily / pantellaria | 6 | 5793 |
| sicily / lampedusa | 7 | 8133 |
| strait / gibraltar-algeciras | 60 | 14299 |
| strait / tarifa | 4 | 1222 |
| strait / ceuta | 11 | 7997 |
| strait / tangier | 16 | 2462 |
| tunis-coast / la-calle | 0 | 0 |
| tunis-coast / tabarka | 20 | 829 |
| tunis-coast / bizerta | 70 | 8612 |
| tunis-coast / porto-farina | 16 | 663 |
| tunis-coast / la-goletta | 247 | 27138 |
| tyrrhenian / cagliari | 0 | 0 |
| tyrrhenian / alghero | 28 | 3309 |
| tyrrhenian / civita-vecchia | 5 | 1169 |
| tyrrhenian / gaeta | 6 | 1460 |
| tyrrhenian / naples | 20 | 811 |
| tyrrhenian / ponza | 7 | 6801 |

## The bodies

| region / box | body | cells | centre | over the tide (m) | past the shore (m) | high (≥5 m) / of it natural | elongation | touches the chart's land | nearest feature (m) | features in it | the measure's reading |
|---|---|---|---|---|---|---|---|---|---|---|---|
| azores / angra | 1 | 1,190 | 38.6420 N 27.2217 W | 153.0 | 249 | 1060 / 1054 | 3.1 | yes | Angra Road (543) | - | old high ground: a head or island the chart lost |
| azores / angra | 3 | 5 | 38.6451 N 27.2334 W | 6.3 | 15 | 1 / 1 | 4.4 | yes | Monte Brasil (50) | monte-brasil | mixed: high ground thin or patchy (roofs, quays?) |
| azores / horta-pico | 1 | 4,986 | 38.5225 N 28.6256 W | 143.2 | 540 | 4274 / 4235 | 2.3 | yes | Porto Pim (289) | monte-da-guia, porto-pim | old high ground: a head or island the chart lost |
| azores / horta-pico | 17 | 1,291 | 38.5471 N 28.6053 W | 118.7 | 302 | 1231 / 1231 | 2.5 | yes | the Point of Espalamaca (192) | espalamaca-point | old high ground: a head or island the chart lost |
| azores / horta-pico | 18 | 244 | 38.5479 N 28.5139 W | 10.0 | 82 | 161 / 159 | 5.0 | yes | the Magdalena (1805) | - | shore strip: the chart's coast drawn inside high land |
| azores / ponta-delgada | 1 | 4,914 | 37.7358 N 25.6824 W | 55.3 | 642 | 4036 / 3999 | 5.0 | yes | the point of Ponta Delgada (728) | - | shore strip: the chart's coast drawn inside high land |
| azores / ponta-delgada | 5 | 349 | 37.7398 N 25.6625 W | 20.2 | 278 | 157 / 155 | 1.6 | yes | Ponta Delgada (500) | - | old high ground: a head or island the chart lost |
| balearics / ivica | 21 | 954 | 38.9060 N 1.4545 E | 38.7 | 419 | 287 / 251 | 1.5 | yes | the Isla Grossa (231) | isla-grosa-ivica | old high ground: a head or island the chart lost |
| balearics / ivica | 36 | 877 | 38.9162 N 1.4409 E | 11.0 | 283 | 147 / 42 | 2.5 | yes | the harbour of Iviza (797) | - | mixed: high ground thin or patchy (roofs, quays?) |
| balearics / ivica | 3 | 708 | 38.8732 N 1.3873 E | 4.4 | 205 | 0 / 0 | 3.0 | yes | Cape Falcon (2135) | - | low ground: a sheet needed, or the model's error |
| balearics / ivica | 18 | 287 | 38.9035 N 1.4375 E | 42.4 | 173 | 211 / 204 | 2.3 | yes | the castle of Iviza (378) | - | old high ground: a head or island the chart lost |
| balearics / palma | 1 | 4,277 | 39.4905 N 2.7405 E | 32.1 | 452 | 3876 / 3865 | 5.4 | yes | the road of Palma, before the Lazaretto (11655) | - | shore strip: the chart's coast drawn inside high land |
| balearics / palma | 39 | 1,552 | 39.5525 N 2.7262 E | 3.3 | 267 | 0 / 0 | 1.2 | yes | the cathedral of Palma (6881) | - | low ground: a sheet needed, or the model's error |
| balearics / palma | 46 | 1,222 | 39.5625 N 2.6391 E | 9.2 | 340 | 61 / 0 | 3.1 | yes | the mole of Palma (498) | palma-mole | low ground: a sheet needed, or the model's error |
| balearics / palma | 35 | 937 | 39.5469 N 2.6309 E | 14.6 | 176 | 93 / 83 | 3.1 | yes | Port Pi (778) | - | low ground: a sheet needed, or the model's error |
| balearics / palma | 11 | 361 | 39.5278 N 2.7320 E | 8.3 | 150 | 52 / 0 | 5.9 | yes | the cathedral of Palma (8430) | - | line-shaped: a mole, quay or breakwater? |
| balearics / palma | 12 | 240 | 39.5295 N 2.5879 E | 14.4 | 267 | 119 / 76 | 2.3 | no | the lighthouse of Porto Pi (4133) | - | old high ground: a head or island the chart lost |
| balearics / palma | 43 | 220 | 39.5568 N 2.6801 E | 7.1 | 112 | 34 / 0 | 4.9 | yes | the cathedral of Palma (2973) | - | line-shaped: a mole, quay or breakwater? |
| balearics / palma | 36 | 219 | 39.5480 N 2.6928 E | 8.9 | 161 | 77 / 67 | 1.9 | yes | the cathedral of Palma (4389) | - | old high ground: a head or island the chart lost |
| balearics / port-mahon | 5 | 3,851 | 39.8748 N 4.3168 E | 76.0 | 611 | 3403 / 3379 | 2.8 | yes | the ledge off Mola Point (367) | cape-mola-mahon, mola-ledge, philipet-ledge | old high ground: a head or island the chart lost |
| balearics / port-mahon | 21 | 3,532 | 39.8923 N 4.2883 E | 57.8 | 602 | 3204 / 3166 | 2.4 | yes | the anchorage off the Arsenal (776) | - | old high ground: a head or island the chart lost |
| balearics / port-mahon | 1 | 1,526 | 39.8558 N 4.3054 E | 38.9 | 308 | 1139 / 1136 | 6.6 | yes | the Golden Farm just open of the Lazaretto Point (1027) | - | shore strip: the chart's coast drawn inside high land |
| balearics / port-mahon | 20 | 1,379 | 39.8895 N 4.2707 E | 45.4 | 340 | 1166 / 1164 | 4.1 | yes | the Golden Farm, or San Antonio (502) | mahon-town | shore strip: the chart's coast drawn inside high land |
| balearics / port-mahon | 9 | 1,302 | 39.8811 N 4.2905 E | 22.1 | 340 | 1122 / 1107 | 2.5 | yes | Georgetown, or the Arrabal of St George (450) | - | old high ground: a head or island the chart lost |
| balearics / port-mahon | 6 | 1,278 | 39.8775 N 4.3036 E | 25.8 | 407 | 959 / 930 | 3.7 | yes | Quarantine Island (97) | philipet-point, philipet-ledge, mahon-lazaretto, quarantine-island, rat-island, isla-del-rey-shoal | old high ground: a head or island the chart lost |
| balearics / port-mahon | 26 | 782 | 39.8942 N 4.2724 E | 28.7 | 247 | 528 / 501 | 6.8 | yes | the Golden Farm, or San Antonio (119) | golden-farm | shore strip: the chart's coast drawn inside high land |
| balearics / port-mahon | 4 | 601 | 39.8728 N 4.3004 E | 14.6 | 193 | 389 / 387 | 4.7 | yes | the shelf of Es Redo (234) | es-redo-ledge | shore strip: the chart's coast drawn inside high land |
| balearics / port-mahon | 2 | 542 | 39.8660 N 4.3052 E | 21.2 | 329 | 429 / 422 | 1.9 | yes | the Golden Farm just open of the Lazaretto Point (132) | mahon-leading-mark, st-philip-castle | old high ground: a head or island the chart lost |
| balearics / port-mahon | 16 | 535 | 39.8863 N 4.2977 E | 43.7 | 262 | 427 / 417 | 2.4 | yes | the flat ENE of the Isla del Rey (640) | - | old high ground: a head or island the chart lost |
| balearics / port-mahon | 28 | 500 | 39.8974 N 4.3057 E | 59.0 | 366 | 388 / 365 | 2.0 | yes | the flat ENE of the Isla del Rey (1793) | - | old high ground: a head or island the chart lost |
| balearics / port-mahon | 18 | 280 | 39.8868 N 4.2872 E | 15.2 | 552 | 191 / 184 | 1.4 | no | the anchorage off the Arsenal (683) | - | old high ground: a head or island the chart lost |
| balearics / port-mahon | 15 | 231 | 39.8850 N 4.2811 E | 22.8 | 130 | 169 / 168 | 4.7 | yes | the anchorage off the Arsenal (505) | - | shore strip: the chart's coast drawn inside high land |
| biscay-north / aix-basque-roads | 1 | 507 | 45.9847 N 1.2377 W | 4.3 | 201 | 0 / 0 | 4.7 | yes | the Boyart (2090) | - | line-shaped: a mole, quay or breakwater? |
| biscay-north / belle-ile-palais | 3 | 366 | 47.3630 N 3.1575 W | 24.0 | 140 | 315 / 307 | 2.4 | yes | the Basse Palais (968) | - | old high ground: a head or island the chart lost |
| biscay-north / la-rochelle | 2 | 1,898 | 46.1527 N 1.2236 W | 11.3 | 625 | 240 / 73 | 1.4 | yes | the road of Chef de Bois (983) | - | mixed: high ground thin or patchy (roofs, quays?) |
| biscay-north / la-rochelle | 4 | 1,275 | 46.1608 N 1.2290 W | 11.9 | 637 | 91 / 17 | 1.5 | yes | the road of Chef de Bois (1312) | - | low ground: a sheet needed, or the model's error |
| biscay-north / la-rochelle | 5 | 215 | 46.1619 N 1.2394 W | 8.7 | 960 | 35 / 0 | 5.3 | no | the road of Chef de Bois (1351) | - | line-shaped: a mole, quay or breakwater? |
| biscay-north / loire-paimboeuf | 25 | 361 | 47.3032 N 2.1291 W | 8.1 | 141 | 77 / 0 | 4.2 | yes | the road of Paimbeuf (5271) | - | line-shaped: a mole, quay or breakwater? |
| biscay-north / loire-paimboeuf | 29 | 218 | 47.3067 N 2.0683 W | 4.1 | 175 | 0 / 0 | 1.9 | yes | the road of Paimbeuf (847) | - | low ground: a sheet needed, or the model's error |
| biscay-north / lorient-port-louis | 10 | 1,171 | 47.7328 N 3.3592 W | 11.9 | 260 | 222 / 38 | 3.6 | yes | the road of Pennemané (867) | - | mixed: high ground thin or patchy (roofs, quays?) |
| biscay-north / lorient-port-louis | 5 | 557 | 47.7163 N 3.3702 W | 7.3 | 181 | 69 / 0 | 1.6 | yes | the road of Port Louis (714) | - | mixed: high ground thin or patchy (roofs, quays?) |
| biscay-north / lorient-port-louis | 1 | 350 | 47.7092 N 3.3594 W | 9.5 | 172 | 99 / 80 | 1.8 | yes | Port Louis (343) | - | mixed: high ground thin or patchy (roofs, quays?) |
| biscay-north / lorient-port-louis | 11 | 243 | 47.7342 N 3.3453 W | 15.1 | 70 | 171 / 167 | 3.2 | yes | the road of Pennemané (196) | pennemane-road | old high ground: a head or island the chart lost |
| biscay-south / bayona | 14 | 698 | 42.1251 N 8.8508 W | 37.3 | 229 | 605 / 605 | 2.7 | yes | the castle of Monte Real at Bayona (410) | - | old high ground: a head or island the chart lost |
| biscay-south / corunna | 28 | 1,001 | 43.3858 N 8.3963 W | 23.8 | 322 | 744 / 676 | 3.5 | yes | the Tower of Hercules (828) | - | old high ground: a head or island the chart lost |
| biscay-south / corunna | 3 | 721 | 43.3458 N 8.3848 W | 43.0 | 236 | 602 / 583 | 2.7 | yes | the harbour of Corunna (1529) | - | old high ground: a head or island the chart lost |
| biscay-south / corunna | 9 | 699 | 43.3567 N 8.3905 W | 11.4 | 192 | 165 / 0 | 6.9 | yes | the harbour of Corunna (256) | - | line-shaped: a mole, quay or breakwater? |
| biscay-south / corunna | 22 | 503 | 43.3687 N 8.3908 W | 28.5 | 293 | 312 / 301 | 2.1 | yes | the castle of San Antón (404) | - | old high ground: a head or island the chart lost |
| biscay-south / corunna | 12 | 408 | 43.3617 N 8.3954 W | 14.7 | 480 | 92 / 67 | 3.2 | yes | the harbour of Corunna (534) | - | mixed: high ground thin or patchy (roofs, quays?) |
| biscay-south / corunna | 27 | 282 | 43.3824 N 8.4103 W | 24.6 | 146 | 191 / 166 | 4.0 | yes | the Tower of Hercules (485) | - | shore strip: the chart's coast drawn inside high land |
| biscay-south / corunna | 21 | 22 | 43.3657 N 8.3881 W | 4.7 | 487 | 0 / 0 | 1.6 | no | the castle of San Antón (45) | san-anton-castle | low ground: a sheet needed, or the model's error |
| biscay-south / ferrol | 14 | 1,255 | 43.4606 N 8.3355 W | 51.6 | 401 | 522 / 453 | 2.7 | yes | Cape Prioriño (861) | - | old high ground: a head or island the chart lost |
| biscay-south / ferrol | 21 | 499 | 43.4616 N 8.2352 W | 30.0 | 245 | 259 / 259 | 2.1 | yes | the harbour of Ferrol (1399) | - | old high ground: a head or island the chart lost |
| biscay-south / ferrol | 53 | 412 | 43.4786 N 8.2177 W | 14.5 | 278 | 107 / 105 | 1.4 | yes | Ferrol and the King's arsenal (1806) | - | old high ground: a head or island the chart lost |
| biscay-south / ferrol | 37 | 378 | 43.4648 N 8.2544 W | 23.4 | 278 | 318 / 314 | 1.2 | yes | the harbour of Ferrol (1109) | - | old high ground: a head or island the chart lost |
| biscay-south / ferrol | 57 | 305 | 43.4814 N 8.2546 W | 6.0 | 280 | 6 / 0 | 4.3 | no | Ferrol and the King's arsenal (1191) | - | line-shaped: a mole, quay or breakwater? |
| biscay-south / ferrol | 5 | 70 | 43.4539 N 8.3119 W | 27.0 | 82 | 55 / 51 | 2.6 | yes | the Point of Segaño (146) | segano-point | old high ground: a head or island the chart lost |
| biscay-south / gijon | 6 | 2,536 | 43.5544 N 5.6870 W | 13.4 | 1167 | 128 / 0 | 2.6 | yes | the Concha of Gijon (249) | gijon-road | low ground: a sheet needed, or the model's error |
| biscay-south / gijon | 14 | 2,392 | 43.5677 N 5.6913 W | 8.6 | 623 | 209 / 0 | 1.8 | yes | Cape Torres (668) | - | low ground: a sheet needed, or the model's error |
| biscay-south / royan-verdon | 6 | 912 | 45.5699 N 1.0648 W | 13.6 | 259 | 448 / 421 | 1.8 | yes | Grave Point (169) | grave-point | old high ground: a head or island the chart lost |
| biscay-south / royan-verdon | 1 | 632 | 45.5418 N 1.0431 W | 13.7 | 309 | 53 / 0 | 2.1 | yes | the road of Verdon (1194) | - | low ground: a sheet needed, or the model's error |
| biscay-south / royan-verdon | 7 | 563 | 45.5780 N 0.9908 W | 29.3 | 299 | 518 / 513 | 1.2 | yes | the road of Verdon (5305) | - | old high ground: a head or island the chart lost |
| biscay-south / royan-verdon | 10 | 363 | 45.6186 N 1.0336 W | 14.4 | 260 | 137 / 132 | 2.6 | yes | Royan (654) | - | old high ground: a head or island the chart lost |
| biscay-south / royan-verdon | 13 | 285 | 45.6218 N 1.0499 W | 10.9 | 173 | 196 / 187 | 2.5 | yes | the road of Royan (848) | - | old high ground: a head or island the chart lost |
| biscay-south / royan-verdon | 14 | 282 | 45.6264 N 1.0567 W | 15.9 | 188 | 229 / 226 | 1.6 | yes | the road of Royan (1564) | - | old high ground: a head or island the chart lost |
| biscay-south / santander | 5 | 567 | 43.4462 N 3.8178 W | 10.4 | 425 | 79 / 0 | 1.9 | yes | the road before Santander (1944) | - | mixed: high ground thin or patchy (roofs, quays?) |
| biscay-south / santander | 10 | 221 | 43.4566 N 3.7648 W | 3.8 | 123 | 0 / 0 | 8.6 | yes | the Oradada (1346) | - | line-shaped: a mole, quay or breakwater? |
| biscay-south / vigo | 21 | 5,456 | 42.2395 N 8.7220 W | 95.7 | 615 | 2624 / 2278 | 3.3 | yes | Vigo (160) | vigo | old high ground: a head or island the chart lost |
| biscay-south / vigo | 17 | 3,829 | 42.2305 N 8.7538 W | 12.7 | 894 | 540 / 335 | 2.4 | yes | the road of Vigo (2156) | - | mixed: high ground thin or patchy (roofs, quays?) |
| biscay-south / vigo | 14 | 1,866 | 42.2274 N 8.7346 W | 75.4 | 325 | 1552 / 1525 | 1.1 | yes | Vigo (1560) | - | old high ground: a head or island the chart lost |
| canaries / arrecife | 10 | 805 | 28.9729 N 13.5275 W | 9.9 | 477 | 66 / 0 | 1.3 | yes | Puerto de Naos (1276) | - | low ground: a sheet needed, or the model's error |
| canaries / las-palmas | 7 | 4,408 | 28.1387 N 15.4158 W | 10.4 | 1305 | 803 / 147 | 4.4 | yes | Puerto de la Luz (703) | puerto-de-la-luz | line-shaped: a mole, quay or breakwater? |
| canaries / las-palmas | 23 | 1,228 | 28.1553 N 15.4103 W | 11.5 | 324 | 229 / 115 | 3.5 | yes | Puerto de la Luz (1237) | - | mixed: high ground thin or patchy (roofs, quays?) |
| canaries / las-palmas | 21 | 508 | 28.1521 N 15.4068 W | 7.5 | 500 | 69 / 0 | 4.5 | no | Puerto de la Luz (1129) | - | line-shaped: a mole, quay or breakwater? |
| canaries / las-palmas | 15 | 269 | 28.1425 N 15.4274 W | 32.3 | 208 | 117 / 113 | 2.6 | yes | Puerto de la Luz (1252) | - | old high ground: a head or island the chart lost |
| canaries / orotava | 1 | 6,826 | 28.4124 N 16.5567 W | 99.6 | 313 | 6463 / 6438 | 4.6 | yes | Port Orotava (695) | port-orotava | shore strip: the chart's coast drawn inside high land |
| canaries / san-sebastian-de-la-gomera | 4 | 55 | 28.0885 N 17.1069 W | 5.1 | 160 | 1 / 0 | 1.5 | yes | the bay of St. Sebastian (109) | san-sebastian-gomera-road | low ground: a sheet needed, or the model's error |
| canaries / san-sebastian-de-la-gomera | 5 | 28 | 28.0892 N 17.1056 W | 3.7 | 98 | 0 / 0 | 2.1 | yes | the bay of St. Sebastian (134) | san-sebastian-gomera-road | low ground: a sheet needed, or the model's error |
| canaries / santa-cruz-de-tenerife | 1 | 2,019 | 28.4569 N 16.2517 W | 44.2 | 314 | 1097 / 1010 | 3.6 | yes | the mole of Santa Cruz (1207) | - | old high ground: a head or island the chart lost |
| canaries / santa-cruz-de-tenerife | 7 | 1,279 | 28.4918 N 16.2176 W | 25.5 | 210 | 257 / 143 | 4.3 | yes | the castle north of the town (2306) | - | mixed: high ground thin or patchy (roofs, quays?) |
| canaries / santa-cruz-de-tenerife | 2 | 452 | 28.4666 N 16.2456 W | 8.3 | 176 | 21 / 14 | 3.2 | yes | the mole of Santa Cruz (149) | santa-cruz-mole | low ground: a sheet needed, or the model's error |
| canaries / santa-cruz-de-tenerife | 6 | 362 | 28.4873 N 16.2304 W | 11.9 | 199 | 98 / 41 | 3.7 | yes | the castle north of the town (1036) | - | mixed: high ground thin or patchy (roofs, quays?) |
| catalan-coast / barcelona | 1 | 6,784 | 41.3361 N 2.1579 E | 20.3 | 1108 | 1264 / 614 | 1.9 | yes | the Tower of the River (1910) | - | mixed: high ground thin or patchy (roofs, quays?) |
| catalan-coast / barcelona | 9 | 2,950 | 41.3513 N 2.1660 E | 10.9 | 557 | 377 / 175 | 3.0 | yes | Montjui (1353) | - | mixed: high ground thin or patchy (roofs, quays?) |
| catalan-coast / barcelona | 2 | 1,987 | 41.3445 N 2.1731 E | 7.5 | 1743 | 96 / 0 | 11.6 | yes | Montjui (2178) | - | line-shaped: a mole, quay or breakwater? |
| catalan-coast / barcelona | 22 | 1,889 | 41.4046 N 2.2189 E | 20.2 | 337 | 981 / 871 | 7.5 | yes | within Barcelona mole (4176) | - | shore strip: the chart's coast drawn inside high land |
| catalan-coast / barcelona | 14 | 1,314 | 41.3687 N 2.1878 E | 13.5 | 702 | 298 / 250 | 1.9 | yes | the light on Barcelona's new mole (194) | barcelona-new-mole-light | mixed: high ground thin or patchy (roofs, quays?) |
| catalan-coast / barcelona | 11 | 661 | 41.3604 N 2.1805 E | 8.9 | 506 | 129 / 54 | 7.9 | yes | the bar of Barcelona (844) | - | line-shaped: a mole, quay or breakwater? |
| catalan-coast / barcelona | 26 | 359 | 41.4141 N 2.2300 E | 10.2 | 259 | 121 / 93 | 1.3 | yes | Badalona (4032) | - | old high ground: a head or island the chart lost |
| catalan-coast / barcelona | 18 | 303 | 41.3766 N 2.1837 E | 16.4 | 194 | 164 / 144 | 2.4 | yes | within Barcelona mole (114) | barcelona-port | old high ground: a head or island the chart lost |
| catalan-coast / barcelona | 15 | 283 | 41.3652 N 2.1794 E | 9.3 | 220 | 79 / 15 | 1.5 | yes | the bar of Barcelona (310) | - | mixed: high ground thin or patchy (roofs, quays?) |
| catalan-coast / barcelona | 12 | 247 | 41.3597 N 2.1753 E | 12.7 | 174 | 138 / 26 | 1.9 | yes | Montjui (847) | - | mixed: high ground thin or patchy (roofs, quays?) |
| catalan-coast / tarragona | 14 | 6,189 | 41.0955 N 1.2096 E | 10.6 | 1138 | 89 / 0 | 1.4 | yes | the lantern on Tarragona mole (2932) | - | low ground: a sheet needed, or the model's error |
| catalan-coast / tarragona | 13 | 4,929 | 41.0978 N 1.2367 E | 14.8 | 617 | 1204 / 427 | 5.9 | yes | the lantern on Tarragona mole (699) | tarragona-mole, tarragona-mole-light | line-shaped: a mole, quay or breakwater? |
| catalan-coast / tarragona | 19 | 2,205 | 41.1048 N 1.2328 E | 12.1 | 401 | 698 / 189 | 1.2 | yes | the mole of Tarragona (1009) | - | mixed: high ground thin or patchy (roofs, quays?) |
| catalan-coast / tarragona | 17 | 1,400 | 41.1009 N 1.2243 E | 6.9 | 393 | 53 / 0 | 2.0 | yes | the lantern on Tarragona mole (1637) | - | low ground: a sheet needed, or the model's error |
| catalan-coast / tarragona | 22 | 346 | 41.1084 N 1.2317 E | 6.9 | 124 | 11 / 6 | 4.6 | yes | the mole of Tarragona (1164) | - | line-shaped: a mole, quay or breakwater? |
| catalan-coast / tarragona | 2 | 216 | 41.0641 N 1.1805 E | 20.0 | 116 | 125 / 125 | 3.6 | yes | Cape Salou (1345) | - | old high ground: a head or island the chart lost |
| channel-east / calais | 7 | 368 | 50.9682 N 1.8641 E | 3.3 | 139 | 0 / 0 | 4.5 | yes | the Calais light (1053) | - | line-shaped: a mole, quay or breakwater? |
| channel-east / calais | 3 | 259 | 50.9666 N 1.8518 E | 5.4 | 283 | 1 / 0 | 1.7 | yes | the Calais light (592) | - | low ground: a sheet needed, or the model's error |
| channel-east / le-havre | 2 | 2,240 | 49.4263 N 0.2456 E | 8.1 | 407 | 80 / 0 | 3.7 | yes | Honfleur (1150) | - | low ground: a sheet needed, or the model's error |
| channel-east / le-havre | 11 | 1,992 | 49.4644 N 0.1407 E | 9.0 | 286 | 61 / 0 | 1.3 | yes | the Amfar (1136) | - | low ground: a sheet needed, or the model's error |
| channel-east / le-havre | 19 | 412 | 49.4859 N 0.1016 E | 9.2 | 185 | 137 / 0 | 2.3 | yes | the Havre (426) | - | mixed: high ground thin or patchy (roofs, quays?) |
| channel-east / le-havre | 6 | 367 | 49.4273 N 0.2277 E | 7.4 | 93 | 19 / 0 | 3.4 | yes | Notre Dame de Grace (853) | - | low ground: a sheet needed, or the model's error |
| channel-east / poole | 11 | 1,005 | 50.6874 N 1.9655 W | 32.2 | 247 | 951 / 951 | 1.8 | yes | Brownsea Castle (494) | - | old high ground: a head or island the chart lost |
| channel-east / poole | 10 | 851 | 50.6850 N 1.9479 W | 11.6 | 181 | 381 / 273 | 1.5 | yes | Brownsea Castle (775) | - | old high ground: a head or island the chart lost |
| channel-east / poole | 9 | 506 | 50.6833 N 1.9857 W | 15.0 | 139 | 356 / 285 | 1.7 | yes | Brownsea road (1885) | - | old high ground: a head or island the chart lost |
| channel-east / poole | 12 | 393 | 50.6898 N 1.9852 W | 29.7 | 110 | 296 / 296 | 5.7 | yes | Brownsea road (1219) | - | shore strip: the chart's coast drawn inside high land |
| channel-east / poole | 3 | 383 | 50.6416 N 1.9271 W | 31.2 | 164 | 296 / 291 | 4.1 | yes | Studland bay (562) | - | shore strip: the chart's coast drawn inside high land |
| channel-east / poole | 8 | 224 | 50.6754 N 1.9812 W | 14.5 | 105 | 168 / 127 | 2.2 | yes | Brownsea Castle (2007) | - | old high ground: a head or island the chart lost |
| channel-east / poole | 21 | 210 | 50.7239 N 1.9913 W | 4.7 | 93 | 0 / 0 | 3.3 | yes | Poole (1291) | - | low ground: a sheet needed, or the model's error |
| channel-east / spithead | 18 | 2,305 | 50.7963 N 1.1223 W | 9.0 | 351 | 352 / 66 | 2.6 | yes | Gosport (224) | gosport | mixed: high ground thin or patchy (roofs, quays?) |
| channel-east / spithead | 24 | 946 | 50.8029 N 1.1091 W | 9.5 | 446 | 131 / 0 | 3.8 | yes | the King's dockyard (259) | - | mixed: high ground thin or patchy (roofs, quays?) |
| channel-east / spithead | 8 | 689 | 50.7900 N 1.0312 W | 4.0 | 166 | 0 / 0 | 2.1 | yes | South-Sea Castle (4048) | - | low ground: a sheet needed, or the model's error |
| channel-east / spithead | 22 | 625 | 50.7949 N 1.1069 W | 15.3 | 242 | 241 / 149 | 2.4 | yes | Portsmouth (496) | - | mixed: high ground thin or patchy (roofs, quays?) |
| channel-east / spithead | 17 | 340 | 50.7935 N 1.0235 W | 4.9 | 273 | 0 / 0 | 3.0 | no | South-Sea Castle (4683) | - | low ground: a sheet needed, or the model's error |
| channel-east / spithead | 6 | 259 | 50.7874 N 1.1185 W | 5.5 | 157 | 3 / 0 | 1.8 | yes | Fort Monkton (946) | - | low ground: a sheet needed, or the model's error |
| channel-east / spithead | 26 | 247 | 50.8049 N 1.1034 W | 10.5 | 126 | 86 / 22 | 3.3 | yes | the King's dockyard (501) | - | mixed: high ground thin or patchy (roofs, quays?) |
| channel-east / spithead | 4 | 225 | 50.7789 N 1.0897 W | 4.5 | 153 | 0 / 0 | 3.6 | yes | South-Sea Castle (242) | - | low ground: a sheet needed, or the model's error |
| channel-mid / alderney | 13 | 854 | 49.7272 N 2.1846 W | 53.3 | 201 | 720 / 689 | 1.7 | yes | Braye Road (724) | - | old high ground: a head or island the chart lost |
| channel-mid / alderney | 5 | 387 | 49.7032 N 2.2306 W | 71.9 | 130 | 332 / 324 | 2.7 | yes | Les Etats (808) | - | old high ground: a head or island the chart lost |
| channel-mid / alderney | 16 | 255 | 49.7304 N 2.2551 W | 12.4 | 125 | 104 / 99 | 1.3 | yes | Burhou (263) | - | old high ground: a head or island the chart lost |
| channel-mid / dartmouth-torbay | 14 | 3,976 | 50.3990 N 3.4942 W | 58.5 | 504 | 3727 / 3721 | 3.3 | yes | the Berry Head (468) | - | old high ground: a head or island the chart lost |
| channel-mid / dartmouth-torbay | 15 | 2,885 | 50.4021 N 3.5263 W | 58.8 | 339 | 2675 / 2659 | 4.9 | yes | Brixham (1196) | - | shore strip: the chart's coast drawn inside high land |
| channel-mid / dartmouth-torbay | 22 | 2,560 | 50.4767 N 3.5069 W | 86.3 | 432 | 2496 / 2496 | 2.5 | yes | Hope's Nose (2094) | - | old high ground: a head or island the chart lost |
| channel-mid / dartmouth-torbay | 21 | 1,609 | 50.4679 N 3.4940 W | 96.1 | 270 | 1533 / 1527 | 2.3 | yes | Hope's Nose (757) | - | old high ground: a head or island the chart lost |
| channel-mid / dartmouth-torbay | 7 | 734 | 50.3409 N 3.5675 W | 98.7 | 207 | 670 / 669 | 2.2 | yes | Dartmouth Castle (308) | - | old high ground: a head or island the chart lost |
| channel-mid / dartmouth-torbay | 8 | 722 | 50.3479 N 3.5695 W | 82.4 | 142 | 637 / 636 | 2.8 | yes | Dartmouth harbour (176) | dartmouth-harbour | old high ground: a head or island the chart lost |
| channel-mid / dartmouth-torbay | 19 | 629 | 50.4552 N 3.5173 W | 66.7 | 227 | 585 / 579 | 2.8 | yes | the Thatcher (1044) | - | old high ground: a head or island the chart lost |
| channel-mid / dartmouth-torbay | 20 | 608 | 50.4621 N 3.4842 W | 58.8 | 410 | 513 / 484 | 1.3 | yes | Hope's Nose (198) | hopes-nose | old high ground: a head or island the chart lost |
| channel-mid / guernsey | 7 | 202 | 49.4571 N 2.4646 W | 59.5 | 137 | 183 / 180 | 2.6 | yes | Jethou (263) | - | old high ground: a head or island the chart lost |
| channel-mid / portland-weymouth | 12 | 4,574 | 50.5794 N 2.4752 W | 9.4 | 427 | 2064 / 41 | 26.9 | yes | Portland Castle (2351) | - | line-shaped: a mole, quay or breakwater? |
| channel-mid / portland-weymouth | 1 | 2,126 | 50.5179 N 2.4573 W | 52.2 | 422 | 1884 / 1878 | 2.8 | yes | Portland Bill lighthouse (217) | portland-bill, portland-high-light, portland-bill-light | old high ground: a head or island the chart lost |
| channel-mid / portland-weymouth | 2 | 1,155 | 50.5222 N 2.4436 W | 35.0 | 199 | 961 / 959 | 7.4 | yes | the lower light of Portland (851) | - | shore strip: the chart's coast drawn inside high land |
| channel-mid / portland-weymouth | 7 | 248 | 50.5412 N 2.4214 W | 22.9 | 73 | 164 / 164 | 7.7 | yes | the high land of Portland (2828) | - | shore strip: the chart's coast drawn inside high land |
| channel-mid / portland-weymouth | 19 | 221 | 50.5703 N 2.4582 W | 2.7 | 211 | 0 / 0 | 1.7 | yes | Portland Castle (848) | - | low ground: a sheet needed, or the model's error |
| channel-mid / st-malo | 2 | 361 | 48.6764 N 2.0733 W | 28.7 | 122 | 308 / 299 | 1.8 | yes | Cézembre (141) | cezembre | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 33 | 5,813 | 48.3045 N 4.5086 W | 36.6 | 776 | 4400 / 4289 | 3.2 | yes | the Bay of Brest (3655) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 47 | 4,306 | 48.3288 N 4.4445 W | 64.9 | 494 | 4127 / 4099 | 4.1 | yes | the Bay of Brest (3437) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / brest-iroise | 49 | 3,952 | 48.3301 N 4.7598 W | 36.7 | 331 | 3732 / 3711 | 6.2 | yes | St Matthew's Point (811) | st-mathieu-point, st-mathieu-light | shore strip: the chart's coast drawn inside high land |
| channel-west / brest-iroise | 97 | 2,705 | 48.3871 N 4.4372 W | 14.9 | 410 | 412 / 194 | 3.1 | yes | Brest (3898) | - | mixed: high ground thin or patchy (roofs, quays?) |
| channel-west / brest-iroise | 83 | 2,107 | 48.3642 N 4.7831 W | 27.0 | 406 | 1899 / 1842 | 1.2 | yes | Point Conquet (408) | kermorvan-point | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 94 | 1,668 | 48.3827 N 4.4924 W | 37.1 | 631 | 1316 / 1299 | 1.5 | yes | the castle of Brest (429) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 16 | 1,566 | 48.2874 N 4.5116 W | 29.3 | 235 | 1343 / 1331 | 1.4 | yes | Camaret road (5438) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 40 | 1,539 | 48.3129 N 4.5484 W | 40.1 | 215 | 1367 / 1358 | 6.8 | yes | the Fillettes (2650) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / brest-iroise | 53 | 1,388 | 48.3371 N 4.5360 W | 70.4 | 262 | 1337 / 1333 | 4.9 | yes | Penaleuch point (586) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / brest-iroise | 52 | 1,364 | 48.3309 N 4.7214 W | 44.0 | 201 | 1205 / 1187 | 9.0 | yes | the Cock (264) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / brest-iroise | 90 | 1,156 | 48.3754 N 4.5091 W | 28.5 | 284 | 340 / 128 | 4.0 | yes | the castle of Brest (1164) | - | mixed: high ground thin or patchy (roofs, quays?) |
| channel-west / brest-iroise | 71 | 1,152 | 48.3501 N 4.4413 W | 53.1 | 163 | 1093 / 1087 | 2.7 | yes | Brest road (3765) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 56 | 1,122 | 48.3340 N 4.4237 W | 69.7 | 309 | 1070 / 1070 | 2.0 | yes | the Bay of Brest (4899) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 80 | 984 | 48.3618 N 4.4325 W | 70.1 | 123 | 924 / 924 | 4.2 | yes | Brest road (4253) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / brest-iroise | 92 | 947 | 48.3796 N 4.4992 W | 28.8 | 576 | 393 / 279 | 1.8 | yes | the castle of Brest (373) | brest-castle | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 5 | 862 | 48.2614 N 4.6192 W | 52.3 | 137 | 813 / 813 | 4.7 | yes | Pointe des Pezeaux (483) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / brest-iroise | 20 | 845 | 48.2920 N 4.4618 W | 46.1 | 185 | 803 / 798 | 1.9 | yes | the Bay of Brest (5220) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 15 | 684 | 48.2859 N 4.6036 W | 53.1 | 159 | 644 / 628 | 2.0 | yes | Camaret (1084) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 87 | 564 | 48.3675 N 4.5216 W | 37.0 | 210 | 365 / 352 | 2.0 | yes | Portzic (1477) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 59 | 482 | 48.3373 N 4.5540 W | 63.6 | 77 | 453 / 447 | 4.1 | yes | Penaleuch point (1057) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / brest-iroise | 61 | 465 | 48.3377 N 4.4466 W | 40.0 | 103 | 421 / 419 | 4.1 | yes | the Bay of Brest (3222) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / brest-iroise | 65 | 359 | 48.3389 N 4.6283 W | 35.1 | 185 | 306 / 294 | 2.4 | yes | Petit Minou (878) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 50 | 336 | 48.3303 N 4.5682 W | 62.7 | 111 | 315 / 315 | 3.6 | yes | the Fillettes (336) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 45 | 308 | 48.3242 N 4.5771 W | 57.7 | 123 | 280 / 277 | 2.2 | yes | the Fillettes (757) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 81 | 260 | 48.3592 N 4.7788 W | 20.5 | 103 | 189 / 179 | 2.9 | yes | Conquet (509) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 9 | 256 | 48.2776 N 4.5776 W | 27.1 | 62 | 228 / 228 | 2.7 | yes | Camaret road (983) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 25 | 248 | 48.2960 N 4.5194 W | 5.7 | 175 | 8 / 3 | 2.3 | yes | the Bay of Brest (4851) | - | low ground: a sheet needed, or the model's error |
| channel-west / brest-iroise | 39 | 245 | 48.3051 N 4.5303 W | 19.5 | 144 | 207 / 204 | 2.2 | yes | Penaleuch point (4093) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 103 | 228 | 48.3907 N 4.4020 W | 27.7 | 142 | 202 / 202 | 2.4 | yes | Brest (6501) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 38 | 226 | 48.3032 N 4.5373 W | 23.4 | 133 | 188 / 186 | 1.4 | yes | the Fillettes (4006) | - | old high ground: a head or island the chart lost |
| channel-west / brest-iroise | 63 | 63 | 48.3377 N 4.6991 W | 20.1 | 62 | 43 / 38 | 4.2 | yes | Point Bertheaume (149) | bertheaume-point | mixed: high ground thin or patchy (roofs, quays?) |
| channel-west / falmouth-helford | 18 | 5,231 | 50.1594 N 5.0782 W | 63.6 | 309 | 4612 / 4599 | 4.0 | yes | Falmouth church (797) | falmouth-town | shore strip: the chart's coast drawn inside high land |
| channel-west / falmouth-helford | 15 | 2,545 | 50.1485 N 5.0489 W | 57.4 | 621 | 1934 / 1890 | 2.4 | yes | Pendennis castle (253) | pendennis-castle | old high ground: a head or island the chart lost |
| channel-west / falmouth-helford | 7 | 755 | 50.0938 N 5.1088 W | 40.6 | 148 | 693 / 693 | 5.9 | yes | Helford river (507) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / falmouth-helford | 51 | 595 | 50.2309 N 5.0208 W | 54.1 | 189 | 553 / 553 | 2.6 | yes | Mylor Point (5001) | - | old high ground: a head or island the chart lost |
| channel-west / falmouth-helford | 5 | 504 | 50.0896 N 5.0950 W | 41.9 | 234 | 460 / 459 | 2.0 | yes | Nare Point (691) | - | old high ground: a head or island the chart lost |
| channel-west / falmouth-helford | 3 | 498 | 50.0824 N 5.0768 W | 52.1 | 178 | 400 / 386 | 4.1 | yes | Nare Point (834) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / falmouth-helford | 11 | 474 | 50.1104 N 5.0843 W | 36.1 | 328 | 402 / 397 | 1.7 | yes | Rosemullion Head (377) | - | old high ground: a head or island the chart lost |
| channel-west / falmouth-helford | 45 | 462 | 50.2102 N 5.0301 W | 44.7 | 125 | 402 / 396 | 1.5 | yes | Mylor Point (2692) | - | old high ground: a head or island the chart lost |
| channel-west / falmouth-helford | 33 | 393 | 50.1863 N 5.0269 W | 34.2 | 89 | 321 / 320 | 9.2 | yes | Mylor Point (36) | mylor-point | shore strip: the chart's coast drawn inside high land |
| channel-west / falmouth-helford | 14 | 313 | 50.1419 N 5.0147 W | 52.6 | 200 | 266 / 266 | 2.1 | yes | St Anthony's Head (74) | st-anthony-head, st-anthony-light | old high ground: a head or island the chart lost |
| channel-west / falmouth-helford | 34 | 267 | 50.1901 N 5.0588 W | 36.9 | 77 | 236 / 236 | 2.1 | yes | St Just Pool (2331) | - | old high ground: a head or island the chart lost |
| channel-west / falmouth-helford | 28 | 228 | 50.1664 N 5.0232 W | 28.6 | 79 | 160 / 160 | 8.9 | yes | the tide at Falmouth (864) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / plymouth-cawsand | 37 | 9,791 | 50.3841 N 4.2079 W | 45.7 | 406 | 8961 / 8932 | 3.3 | yes | the Hamoaze (1464) | - | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 8 | 1,203 | 50.3221 N 4.1911 W | 98.8 | 189 | 1089 / 1076 | 3.7 | yes | Penlee Point (342) | penlee-point | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 24 | 816 | 50.3614 N 4.1641 W | 14.6 | 378 | 355 / 270 | 1.9 | yes | Drake's Island (258) | drakes-island | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 33 | 747 | 50.3661 N 4.1711 W | 30.3 | 256 | 544 / 526 | 2.6 | yes | Drake's Island (864) | - | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 34 | 583 | 50.3671 N 4.1815 W | 10.1 | 235 | 121 / 14 | 2.8 | yes | the Hamoaze (1225) | - | mixed: high ground thin or patchy (roofs, quays?) |
| channel-west / plymouth-cawsand | 2 | 451 | 50.3052 N 4.0736 W | 59.0 | 116 | 387 / 381 | 3.3 | yes | the Mewstone (2521) | - | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 13 | 439 | 50.3399 N 4.1272 W | 70.1 | 114 | 373 / 370 | 8.8 | yes | the rocky patches of the Sound (1279) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / plymouth-cawsand | 28 | 413 | 50.3623 N 4.1581 W | 14.3 | 242 | 356 / 352 | 1.5 | yes | Drake's Island (178) | drakes-island | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 23 | 396 | 50.3594 N 4.1290 W | 20.0 | 389 | 218 / 198 | 1.6 | no | Mount Batten tower (283) | - | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 26 | 372 | 50.3612 N 4.2200 W | 34.1 | 123 | 324 / 323 | 2.2 | yes | the Hamoaze (2600) | - | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 3 | 268 | 50.3072 N 4.1068 W | 29.1 | 185 | 198 / 185 | 1.4 | yes | the Mewstone (667) | - | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 46 | 254 | 50.4002 N 4.2030 W | 26.7 | 128 | 190 / 190 | 3.2 | yes | the Hamoaze (2805) | - | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 32 | 227 | 50.3633 N 4.1492 W | 8.7 | 170 | 136 / 92 | 1.8 | yes | Drake's Island (822) | - | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 47 | 219 | 50.4039 N 4.2013 W | 23.3 | 98 | 163 / 138 | 3.4 | yes | the Hamoaze (3181) | - | old high ground: a head or island the chart lost |
| channel-west / plymouth-cawsand | 45 | 207 | 50.3900 N 4.1907 W | 9.2 | 149 | 46 / 0 | 1.9 | yes | the Hamoaze (1558) | - | mixed: high ground thin or patchy (roofs, quays?) |
| channel-west / plymouth-cawsand | 18 | 203 | 50.3554 N 4.1535 W | 22.2 | 966 | 137 / 118 | 2.0 | no | Drake's Island (905) | - | old high ground: a head or island the chart lost |
| channel-west / roscoff | 19 | 6,154 | 48.7494 N 4.0174 W | 20.5 | 324 | 4885 / 4813 | 3.1 | yes | the Isle of Bas (731) | - | old high ground: a head or island the chart lost |
| channel-west / roscoff | 18 | 1,093 | 48.7450 N 4.0365 W | 13.6 | 240 | 703 / 658 | 2.1 | yes | the western entrance of the channel of Bas (1304) | - | old high ground: a head or island the chart lost |
| channel-west / roscoff | 2 | 490 | 48.7206 N 3.9683 W | 12.1 | 143 | 96 / 85 | 4.6 | yes | the church of Roscoff (1443) | - | mixed: high ground thin or patchy (roofs, quays?) |
| channel-west / roscoff | 20 | 365 | 48.7444 N 3.9924 W | 11.5 | 146 | 210 / 191 | 1.4 | yes | the Isle of Bas (1288) | - | old high ground: a head or island the chart lost |
| channel-west / roscoff | 11 | 213 | 48.7259 N 4.0039 W | 17.0 | 77 | 137 / 50 | 2.4 | yes | Pointe de Pergueridre (79) | perharidy-point | mixed: high ground thin or patchy (roofs, quays?) |
| channel-west / scilly | 16 | 2,590 | 49.9270 N 6.2844 W | 40.2 | 188 | 2154 / 2145 | 4.1 | yes | Crow Bar (1233) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / scilly | 14 | 2,529 | 49.9136 N 6.3207 W | 43.3 | 275 | 2044 / 2034 | 1.1 | yes | the Garrison (172) | star-castle | old high ground: a head or island the chart lost |
| channel-west / scilly | 8 | 2,062 | 49.8939 N 6.3318 W | 28.0 | 398 | 1681 / 1645 | 2.7 | yes | St Agnes (588) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 6 | 1,513 | 49.8869 N 6.3397 W | 17.1 | 460 | 998 / 880 | 2.1 | yes | St Agnes (786) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 74 | 1,235 | 49.9710 N 6.2942 W | 38.3 | 185 | 1063 / 1062 | 2.7 | yes | St Martin's (1230) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 12 | 988 | 49.9060 N 6.3036 W | 29.1 | 433 | 861 / 834 | 1.4 | yes | Peninnis Head (171) | peninnis-head, peninnis-mill | old high ground: a head or island the chart lost |
| channel-west / scilly | 56 | 834 | 49.9646 N 6.2642 W | 42.9 | 254 | 759 / 745 | 2.3 | yes | the daymark on St Martin's (966) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 54 | 828 | 49.9612 N 6.3551 W | 33.7 | 234 | 683 / 607 | 4.0 | yes | New Grimsby (765) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / scilly | 26 | 764 | 49.9361 N 6.3531 W | 30.5 | 205 | 593 / 580 | 1.7 | yes | Samson (814) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 42 | 707 | 49.9515 N 6.2572 W | 27.5 | 256 | 500 / 468 | 4.2 | yes | Nornour (531) | - | shore strip: the chart's coast drawn inside high land |
| channel-west / scilly | 10 | 664 | 49.8968 N 6.3731 W | 13.5 | 197 | 320 / 288 | 1.2 | yes | Annet (421) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 79 | 643 | 49.9730 N 6.3239 W | 38.7 | 185 | 525 / 511 | 1.6 | yes | Round Island (441) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 15 | 525 | 49.9129 N 6.2858 W | 20.6 | 224 | 443 / 431 | 2.4 | yes | St Mary's (1289) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 71 | 462 | 49.9685 N 6.3118 W | 25.0 | 187 | 208 / 156 | 1.7 | yes | Round Island (1231) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 85 | 443 | 49.9792 N 6.2934 W | 23.9 | 216 | 284 / 260 | 1.6 | yes | the daymark on St Martin's (1918) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 82 | 379 | 49.9766 N 6.2898 W | 16.1 | 229 | 214 / 71 | 2.0 | yes | the daymark on St Martin's (1530) | - | mixed: high ground thin or patchy (roofs, quays?) |
| channel-west / scilly | 47 | 279 | 49.9540 N 6.3696 W | 23.4 | 119 | 210 / 190 | 1.5 | yes | the Great Mincarlo (718) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 7 | 269 | 49.8898 N 6.3520 W | 15.1 | 163 | 166 / 157 | 2.5 | yes | St Agnes light (621) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 62 | 267 | 49.9654 N 6.3604 W | 19.9 | 185 | 167 / 77 | 3.0 | yes | New Grimsby (1342) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 64 | 265 | 49.9666 N 6.3493 W | 30.8 | 77 | 217 / 214 | 3.3 | yes | New Grimsby (1025) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 83 | 259 | 49.9787 N 6.3228 W | 36.8 | 226 | 211 / 194 | 1.4 | no | Round Island (199) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 9 | 255 | 49.8934 N 6.3679 W | 6.2 | 258 | 62 / 0 | 1.8 | no | Annet (149) | - | mixed: high ground thin or patchy (roofs, quays?) |
| channel-west / scilly | 31 | 234 | 49.9434 N 6.2639 W | 18.8 | 363 | 163 / 124 | 1.4 | no | Nornour (522) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 59 | 203 | 49.9649 N 6.2733 W | 20.6 | 159 | 147 / 107 | 2.7 | yes | the daymark on St Martin's (311) | - | old high ground: a head or island the chart lost |
| channel-west / scilly | 20 | 13 | 49.9284 N 6.3499 W | 3.5 | 18 | 0 / 0 | 6.8 | yes | Samson (67) | samson | line-shaped: a mole, quay or breakwater? |
| channel-west / scilly | 13 | 4 | 49.9074 N 6.3076 W | 4.2 | 15 | 0 / 0 | 4.6 | yes | Peninnis mill (67) | peninnis-mill | line-shaped: a mole, quay or breakwater? |
| gulf-of-lion / hyeres | 29 | 5,894 | 43.0137 N 6.3983 E | 124.7 | 415 | 5433 / 5408 | 6.2 | yes | Portcros (1090) | - | shore strip: the chart's coast drawn inside high land |
| gulf-of-lion / hyeres | 12 | 4,715 | 43.0033 N 6.1728 E | 64.3 | 1024 | 3993 / 3951 | 2.8 | yes | Porquerolles (2247) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 11 | 3,929 | 43.0013 N 6.3777 E | 153.3 | 359 | 3530 / 3521 | 1.2 | yes | Portcros (1131) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 25 | 3,471 | 43.0125 N 6.3634 E | 58.7 | 1249 | 3052 / 3035 | 3.0 | no | Bagueau (159) | bagaud | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 37 | 3,052 | 43.0316 N 6.1609 E | 43.6 | 1234 | 2460 / 2407 | 4.3 | yes | Cape Esterel (Point Badine) (321) | cape-esterel | shore strip: the chart's coast drawn inside high land |
| gulf-of-lion / hyeres | 18 | 2,621 | 43.0077 N 6.2170 E | 49.3 | 511 | 2128 / 2053 | 3.3 | yes | the anchorage off Porquerolles (1329) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 40 | 2,606 | 43.0368 N 6.1253 E | 74.0 | 366 | 2338 / 2324 | 1.5 | yes | Cape Escampebariou (2498) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 31 | 2,484 | 43.0173 N 6.2378 E | 76.1 | 498 | 2162 / 2150 | 6.0 | yes | the Seraniers (2147) | - | shore strip: the chart's coast drawn inside high land |
| gulf-of-lion / hyeres | 64 | 1,822 | 43.0861 N 6.1575 E | 11.9 | 347 | 616 / 297 | 4.1 | yes | Hyeres (4404) | - | mixed: high ground thin or patchy (roofs, quays?) |
| gulf-of-lion / hyeres | 20 | 1,650 | 43.0085 N 6.4163 E | 78.2 | 320 | 1475 / 1473 | 4.2 | yes | La Gabiniere (2099) | - | shore strip: the chart's coast drawn inside high land |
| gulf-of-lion / hyeres | 89 | 1,325 | 43.1146 N 6.2342 E | 11.4 | 394 | 508 / 376 | 6.6 | yes | the Road of Hyeres (2678) | - | shore strip: the chart's coast drawn inside high land |
| gulf-of-lion / hyeres | 1 | 1,200 | 42.9842 N 6.2050 E | 68.9 | 142 | 1008 / 1007 | 3.5 | yes | the light of Porquerolles (143) | porquerolles-light | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 32 | 1,082 | 43.0186 N 6.1435 E | 43.2 | 1636 | 830 / 772 | 1.3 | no | Great Ribaud (40) | grand-ribaud | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 60 | 878 | 43.0715 N 6.1515 E | 12.7 | 271 | 267 / 154 | 3.6 | yes | Cape Esterel (Point Badine) (4210) | - | mixed: high ground thin or patchy (roofs, quays?) |
| gulf-of-lion / hyeres | 84 | 718 | 43.1094 N 6.2903 E | 37.9 | 396 | 610 / 601 | 1.6 | yes | Bregancon (3110) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 14 | 600 | 42.9984 N 6.2432 E | 108.4 | 154 | 520 / 518 | 5.7 | yes | the Seraniers (109) | sarranier | shore strip: the chart's coast drawn inside high land |
| gulf-of-lion / hyeres | 7 | 519 | 42.9943 N 6.3985 E | 104.0 | 216 | 404 / 401 | 4.3 | yes | La Gabiniere (64) | gabiniere | shore strip: the chart's coast drawn inside high land |
| gulf-of-lion / hyeres | 76 | 451 | 43.1025 N 6.3659 E | 47.0 | 134 | 378 / 350 | 1.3 | yes | Cape Benat (1749) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 69 | 395 | 43.0914 N 6.3682 E | 50.3 | 236 | 323 / 319 | 1.4 | yes | Cape Benat (701) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 19 | 370 | 43.0034 N 6.1939 E | 22.5 | 161 | 300 / 296 | 1.8 | yes | Porquerolles (628) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 2 | 281 | 42.9883 N 6.3953 E | 48.9 | 864 | 203 / 201 | 1.5 | no | La Gabiniere (777) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 98 | 237 | 43.1175 N 6.2795 E | 15.3 | 180 | 161 / 151 | 2.0 | yes | Bregancon (4343) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 79 | 233 | 43.1027 N 6.1743 E | 4.1 | 164 | 0 / 0 | 3.3 | yes | the Road of Hyeres (3416) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / hyeres | 39 | 208 | 43.0311 N 6.1387 E | 44.2 | 151 | 169 / 169 | 1.8 | yes | Great Ribaud (1467) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 67 | 206 | 43.0878 N 6.3636 E | 49.6 | 235 | 159 / 132 | 1.4 | yes | Cape Benat (154) | cape-benat | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 86 | 201 | 43.1099 N 6.1860 E | 8.5 | 142 | 18 / 0 | 2.3 | yes | the Road of Hyeres (2880) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / hyeres | 70 | 175 | 43.0928 N 6.3223 E | 42.3 | 265 | 116 / 108 | 1.8 | yes | Bregancon (99) | bregancon | old high ground: a head or island the chart lost |
| gulf-of-lion / hyeres | 16 | 35 | 43.0003 N 6.2006 E | 5.4 | 45 | 5 / 0 | 1.4 | yes | Porquerolles (66) | porquerolles | mixed: high ground thin or patchy (roofs, quays?) |
| gulf-of-lion / marseille | 3 | 10,323 | 43.2762 N 5.3026 E | 73.3 | 722 | 8044 / 7757 | 3.3 | yes | Pomegue, or St. John (307) | port-of-pomegues | old high ground: a head or island the chart lost |
| gulf-of-lion / marseille | 13 | 3,378 | 43.2877 N 5.3535 E | 42.0 | 544 | 2848 / 2792 | 4.5 | yes | the light-house of Fort St. John (1184) | - | shore strip: the chart's coast drawn inside high land |
| gulf-of-lion / marseille | 18 | 1,803 | 43.3123 N 5.3633 E | 18.1 | 218 | 299 / 153 | 3.1 | yes | the road of Marseilles (1492) | - | mixed: high ground thin or patchy (roofs, quays?) |
| gulf-of-lion / marseille | 15 | 1,545 | 43.2979 N 5.3631 E | 31.7 | 536 | 673 / 631 | 1.8 | yes | the light-house of Fort St. John (267) | marseille-light | old high ground: a head or island the chart lost |
| gulf-of-lion / marseille | 26 | 1,252 | 43.3261 N 5.3538 E | 5.6 | 278 | 12 / 0 | 3.7 | yes | the road of Marseilles (2586) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / marseille | 27 | 322 | 43.3252 N 5.3479 E | 4.0 | 377 | 0 / 0 | 15.5 | yes | the road of Marseilles (2469) | - | line-shaped: a mole, quay or breakwater? |
| gulf-of-lion / marseille | 4 | 307 | 43.2641 N 5.3704 E | 5.7 | 229 | 8 / 0 | 3.4 | yes | Notre Dame de la Garde (2210) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / marseille | 23 | 278 | 43.3172 N 5.3545 E | 3.1 | 202 | 0 / 0 | 14.7 | no | the road of Marseilles (1626) | - | line-shaped: a mole, quay or breakwater? |
| gulf-of-lion / marseille | 1 | 246 | 43.2522 N 5.3742 E | 5.9 | 135 | 15 / 0 | 5.6 | yes | Notre Dame de la Garde (3539) | - | line-shaped: a mole, quay or breakwater? |
| gulf-of-lion / marseille | 11 | 230 | 43.2798 N 5.3258 E | 23.6 | 162 | 158 / 146 | 1.8 | yes | Chateau d'If (78) | chateau-d-if | old high ground: a head or island the chart lost |
| gulf-of-lion / toulon | 4 | 6,335 | 43.0788 N 5.9406 E | 125.4 | 587 | 5310 / 5236 | 2.4 | yes | Cape Cepet (Cape Sepet) (961) | rascas | old high ground: a head or island the chart lost |
| gulf-of-lion / toulon | 24 | 3,723 | 43.1072 N 5.9314 E | 30.8 | 992 | 2402 / 2223 | 1.6 | yes | the Great Tower (la Grosse Tour) (555) | grosse-tour | old high ground: a head or island the chart lost |
| gulf-of-lion / toulon | 10 | 2,664 | 43.0820 N 5.9153 E | 84.1 | 620 | 2220 / 2208 | 2.3 | yes | off St George's hollow (1086) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / toulon | 22 | 1,966 | 43.1020 N 5.9019 E | 39.6 | 401 | 925 / 868 | 3.5 | yes | the Tower or Fort of Eguillette (699) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / toulon | 12 | 1,485 | 43.0838 N 6.0210 E | 59.8 | 236 | 1294 / 1293 | 2.6 | yes | the Fornigues of Escampebariou (5719) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / toulon | 43 | 836 | 43.1100 N 5.8873 E | 8.7 | 576 | 41 / 0 | 2.2 | yes | Seine (La Seyne) (1059) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / toulon | 11 | 781 | 43.0795 N 5.8958 E | 9.2 | 210 | 69 / 0 | 3.7 | yes | St Elme's road and the low sands of the Sablettes (471) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / toulon | 19 | 725 | 43.0943 N 5.9078 E | 28.2 | 429 | 478 / 457 | 1.5 | yes | the Tower of Balaguier (317) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / toulon | 52 | 658 | 43.1176 N 5.9256 E | 11.6 | 585 | 52 / 0 | 1.3 | no | the Little or Inner Road of Toulon (657) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / toulon | 44 | 451 | 43.1145 N 5.8987 E | 4.6 | 268 | 0 / 0 | 1.6 | yes | the arsenal and the basins of Toulon (1726) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / toulon | 54 | 403 | 43.1178 N 5.9149 E | 6.5 | 383 | 11 / 0 | 2.5 | yes | the arsenal and the basins of Toulon (440) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / toulon | 56 | 240 | 43.1177 N 5.8900 E | 9.8 | 201 | 21 / 0 | 1.1 | yes | Seine (La Seyne) (1940) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / toulon | 8 | 235 | 43.0734 N 5.8823 E | 21.3 | 174 | 183 / 183 | 1.9 | yes | St Elme's road and the low sands of the Sablettes (926) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / toulon | 47 | 224 | 43.1160 N 5.9097 E | 4.6 | 175 | 0 / 0 | 2.0 | yes | the arsenal and the basins of Toulon (871) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / toulon | 59 | 223 | 43.1204 N 5.9149 E | 10.8 | 167 | 48 / 31 | 1.3 | yes | the arsenal and the basins of Toulon (265) | - | mixed: high ground thin or patchy (roofs, quays?) |
| gulf-of-lion / toulon | 32 | 202 | 43.1066 N 5.8848 E | 4.5 | 214 | 0 / 0 | 1.7 | yes | Seine (La Seyne) (643) | - | low ground: a sheet needed, or the model's error |
| gulf-of-lion / toulon | 1 | 114 | 43.0472 N 5.8579 E | 33.1 | 213 | 56 / 52 | 1.8 | yes | Cape Sicie (la Vieille Garde) (153) | cape-sicie | old high ground: a head or island the chart lost |
| gulf-of-lion / toulon | 23 | 14 | 43.1016 N 5.8832 E | 4.8 | 23 | 0 / 0 | 4.2 | yes | Seine (La Seyne) (71) | la-seyne | line-shaped: a mole, quay or breakwater? |
| gulf-of-lion / villefranche | 1 | 4,813 | 43.6839 N 7.3270 E | 88.0 | 543 | 4391 / 4379 | 3.2 | yes | Fort St. Hospice (613) | cape-ferrat, villefranche-lighthouse, st-hospice-fort | old high ground: a head or island the chart lost |
| gulf-of-lion / villefranche | 2 | 1,835 | 43.6862 N 7.3419 E | 47.9 | 1128 | 1491 / 1441 | 2.6 | yes | Fort St. Hospice (618) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / villefranche | 3 | 1,435 | 43.6878 N 7.3038 E | 125.0 | 275 | 1271 / 1263 | 2.6 | yes | Mount Boron (886) | - | old high ground: a head or island the chart lost |
| gulf-of-lion / villefranche | 5 | 393 | 43.6937 N 7.2821 E | 74.6 | 224 | 275 / 262 | 2.1 | yes | the castle of Nice (172) | nice-castle-hill | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 18 | 3,254 | 41.1990 N 9.4054 E | 73.8 | 354 | 2473 / 2449 | 5.5 | yes | Maddalena road (595) | fort-san-giorgio | shore strip: the chart's coast drawn inside high land |
| ligurian-sea / agincourt-sound | 3 | 2,751 | 41.1761 N 9.4143 E | 93.9 | 417 | 2428 / 2408 | 3.8 | yes | Bear Point (227) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 35 | 2,461 | 41.2311 N 9.3815 E | 73.6 | 524 | 1944 / 1874 | 1.8 | yes | the Guardia Vecchia (2125) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 76 | 2,437 | 41.2654 N 9.4208 E | 68.2 | 570 | 2133 / 2090 | 2.6 | yes | the Barettini (2166) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 44 | 2,312 | 41.2395 N 9.3957 E | 71.0 | 423 | 1945 / 1933 | 2.7 | yes | Magdalena Island (1590) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 11 | 2,039 | 41.1846 N 9.4757 E | 37.8 | 589 | 1870 / 1857 | 1.8 | yes | Port Palma (1992) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 9 | 2,031 | 41.1845 N 9.3799 E | 29.5 | 519 | 1717 / 1713 | 1.4 | yes | Agincourt Sound (289) | agincourt-sound | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 10 | 1,858 | 41.1857 N 9.4423 E | 55.3 | 324 | 1481 / 1462 | 2.8 | yes | Port Palma (834) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 36 | 1,393 | 41.2308 N 9.4605 E | 36.3 | 244 | 985 / 964 | 7.1 | yes | Caprera (1676) | - | shore strip: the chart's coast drawn inside high land |
| ligurian-sea / agincourt-sound | 48 | 1,247 | 41.2416 N 9.4624 E | 31.2 | 521 | 906 / 857 | 1.6 | yes | Caprera (2853) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 22 | 1,236 | 41.2038 N 9.3635 E | 59.5 | 389 | 1081 / 1079 | 3.2 | yes | Point Liche (120) | point-liche | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 7 | 881 | 41.1795 N 9.3943 E | 19.2 | 295 | 658 / 646 | 2.2 | yes | the watering place at the Pararau (910) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 30 | 859 | 41.2187 N 9.3783 E | 41.0 | 342 | 667 / 657 | 1.7 | yes | the Guardia Vecchia (1816) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 33 | 826 | 41.2233 N 9.4527 E | 17.5 | 279 | 512 / 487 | 1.9 | yes | Caprera (1246) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 15 | 798 | 41.1888 N 9.4367 E | 29.5 | 434 | 646 / 642 | 1.4 | yes | Port Palma (1306) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 64 | 770 | 41.2539 N 9.4040 E | 29.4 | 535 | 319 / 192 | 2.1 | yes | the Barettini (2586) | - | mixed: high ground thin or patchy (roofs, quays?) |
| ligurian-sea / agincourt-sound | 1 | 768 | 41.1740 N 9.4705 E | 20.9 | 722 | 501 / 418 | 3.1 | yes | Port Palma (2115) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 73 | 762 | 41.2595 N 9.4018 E | 27.5 | 1052 | 590 / 566 | 1.7 | no | the Barettini (1950) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 42 | 736 | 41.2340 N 9.4432 E | 9.6 | 251 | 228 / 206 | 1.7 | yes | Caprera (2650) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 23 | 584 | 41.2042 N 9.4195 E | 41.1 | 201 | 490 / 487 | 3.4 | yes | Maddalena road (1015) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 49 | 470 | 41.2408 N 9.4727 E | 29.4 | 139 | 322 / 307 | 4.7 | yes | Caprera (2852) | - | shore strip: the chart's coast drawn inside high land |
| ligurian-sea / agincourt-sound | 72 | 400 | 41.2587 N 9.4146 E | 16.7 | 242 | 238 / 218 | 2.0 | yes | the Barettini (2371) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 67 | 279 | 41.2528 N 9.4145 E | 15.5 | 174 | 168 / 165 | 2.1 | yes | Magdalena Island (2566) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 2 | 271 | 41.1743 N 9.4610 E | 19.7 | 772 | 174 / 147 | 2.2 | no | Port Palma (1596) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 17 | 249 | 41.1895 N 9.4186 E | 38.6 | 160 | 180 / 174 | 2.7 | yes | St Estevan (947) | - | old high ground: a head or island the chart lost |
| ligurian-sea / agincourt-sound | 13 | 211 | 41.1854 N 9.4534 E | 19.3 | 168 | 149 / 142 | 1.7 | yes | Port Palma (208) | porto-palma | old high ground: a head or island the chart lost |
| ligurian-sea / ajaccio | 5 | 3,797 | 41.8837 N 8.7897 E | 82.8 | 459 | 3213 / 3175 | 3.4 | yes | The Citadel Rock (5353) | - | old high ground: a head or island the chart lost |
| ligurian-sea / ajaccio | 11 | 1,673 | 41.9195 N 8.7384 E | 27.7 | 562 | 1215 / 1188 | 2.2 | yes | Ajaccio Citadel (57) | ajaccio, ajaccio-citadel | old high ground: a head or island the chart lost |
| ligurian-sea / ajaccio | 1 | 1,584 | 41.8568 N 8.7920 E | 22.7 | 310 | 1082 / 1066 | 4.1 | yes | The Citadel Rock (7728) | - | shore strip: the chart's coast drawn inside high land |
| ligurian-sea / ajaccio | 9 | 1,549 | 41.9126 N 8.7978 E | 3.6 | 536 | 0 / 0 | 2.6 | yes | Ajaccio Road (4403) | - | low ground: a sheet needed, or the model's error |
| ligurian-sea / ajaccio | 14 | 1,005 | 41.9244 N 8.7911 E | 9.8 | 198 | 50 / 0 | 1.7 | yes | Ajaccio Road (3747) | - | low ground: a sheet needed, or the model's error |
| ligurian-sea / ajaccio | 4 | 819 | 41.8743 N 8.7843 E | 47.5 | 423 | 676 / 672 | 1.2 | yes | The Citadel Rock (5782) | - | old high ground: a head or island the chart lost |
| ligurian-sea / ajaccio | 17 | 593 | 41.9344 N 8.7499 E | 7.8 | 213 | 39 / 7 | 2.9 | yes | Ajaccio Road (1468) | - | low ground: a sheet needed, or the model's error |
| ligurian-sea / genoa | 32 | 3,208 | 44.4086 N 8.8670 E | 25.2 | 316 | 311 / 233 | 2.0 | yes | the Lanthorn of Genoa (3037) | - | low ground: a sheet needed, or the model's error |
| ligurian-sea / genoa | 31 | 1,295 | 44.4075 N 8.8797 E | 18.2 | 247 | 229 / 95 | 1.5 | yes | the Lanthorn of Genoa (2022) | - | mixed: high ground thin or patchy (roofs, quays?) |
| ligurian-sea / genoa | 33 | 363 | 44.4076 N 8.9210 E | 15.1 | 125 | 264 / 246 | 1.9 | yes | the Old Mole of Genoa (189) | genoa-port | old high ground: a head or island the chart lost |
| ligurian-sea / genoa | 30 | 344 | 44.4057 N 8.8863 E | 6.8 | 132 | 55 / 0 | 2.4 | yes | the Lanthorn of Genoa (1468) | - | mixed: high ground thin or patchy (roofs, quays?) |
| ligurian-sea / genoa | 3 | 229 | 44.3939 N 8.9409 E | 13.3 | 293 | 85 / 77 | 1.5 | yes | Genoa (1755) | - | old high ground: a head or island the chart lost |
| ligurian-sea / genoa | 19 | 224 | 44.4004 N 8.9265 E | 7.7 | 154 | 35 / 0 | 1.2 | yes | Genoa (917) | - | mixed: high ground thin or patchy (roofs, quays?) |
| ligurian-sea / genoa | 8 | 220 | 44.3953 N 8.9331 E | 14.2 | 216 | 55 / 51 | 1.8 | yes | Genoa (1422) | - | mixed: high ground thin or patchy (roofs, quays?) |
| ligurian-sea / leghorn | 2 | 18,674 | 43.5339 N 10.3090 E | 21.0 | 587 | 10597 / 9289 | 5.3 | yes | the light-house of Leghorn (1715) | - | shore strip: the chart's coast drawn inside high land |
| ligurian-sea / leghorn | 25 | 5,930 | 43.5725 N 10.3015 E | 13.3 | 572 | 682 / 102 | 4.1 | yes | the Marzocco tower (1094) | - | line-shaped: a mole, quay or breakwater? |
| ligurian-sea / leghorn | 27 | 4,163 | 43.5914 N 10.2966 E | 7.9 | 397 | 142 / 0 | 4.3 | yes | the Marzocco tower (3216) | - | line-shaped: a mole, quay or breakwater? |
| ligurian-sea / leghorn | 26 | 584 | 43.5770 N 10.3193 E | 12.3 | 150 | 125 / 81 | 1.4 | yes | the Marzocco tower (2162) | - | mixed: high ground thin or patchy (roofs, quays?) |
| ligurian-sea / leghorn | 37 | 531 | 43.5899 N 10.3277 E | 8.6 | 169 | 64 / 0 | 1.7 | yes | the Marzocco tower (3704) | - | mixed: high ground thin or patchy (roofs, quays?) |
| ligurian-sea / leghorn | 1 | 412 | 43.5025 N 10.3206 E | 15.9 | 78 | 331 / 329 | 4.7 | yes | the church and convent of Our Lady of Monte Nero (2936) | - | shore strip: the chart's coast drawn inside high land |
| ligurian-sea / leghorn | 29 | 363 | 43.5876 N 10.3170 E | 6.4 | 142 | 31 / 0 | 6.2 | yes | the Marzocco tower (3043) | - | line-shaped: a mole, quay or breakwater? |
| ligurian-sea / leghorn | 45 | 340 | 43.5915 N 10.3056 E | 8.9 | 177 | 147 / 117 | 2.5 | yes | the Marzocco tower (3220) | - | old high ground: a head or island the chart lost |
| ligurian-sea / porto-ferrajo | 12 | 4,724 | 42.8156 N 10.3240 E | 70.3 | 1165 | 3330 / 3206 | 1.9 | yes | the light of Porto Ferrajo (135) | porto-ferrajo, porto-ferrajo-light, forte-falcone | old high ground: a head or island the chart lost |
| ligurian-sea / porto-ferrajo | 15 | 1,323 | 42.8177 N 10.3026 E | 108.2 | 156 | 1300 / 1300 | 2.6 | yes | Fort Falcone (1598) | - | old high ground: a head or island the chart lost |
| ligurian-sea / porto-ferrajo | 3 | 816 | 42.7986 N 10.3573 E | 35.0 | 226 | 523 / 521 | 2.3 | yes | the road of Porto Ferrajo (2999) | - | old high ground: a head or island the chart lost |
| ligurian-sea / porto-ferrajo | 1 | 787 | 42.7948 N 10.3456 E | 11.5 | 218 | 244 / 214 | 1.6 | yes | the road of Porto Ferrajo (2501) | - | old high ground: a head or island the chart lost |
| ligurian-sea / porto-ferrajo | 11 | 375 | 42.8081 N 10.3591 E | 57.0 | 697 | 314 / 314 | 3.2 | no | the road of Porto Ferrajo (2804) | - | old high ground: a head or island the chart lost |
| ligurian-sea / porto-ferrajo | 13 | 280 | 42.8147 N 10.3594 E | 64.5 | 1423 | 224 / 224 | 4.5 | no | the road of Porto Ferrajo (2827) | - | old high ground: a head or island the chart lost |
| ligurian-sea / san-fiorenzo | 7 | 5,443 | 42.6846 N 9.3097 E | 36.7 | 738 | 3319 / 3129 | 4.1 | yes | San Fiorenzo (710) | san-fiorenzo | shore strip: the chart's coast drawn inside high land |
| ligurian-sea / san-fiorenzo | 17 | 2,390 | 42.7123 N 9.3242 E | 78.1 | 414 | 2086 / 2070 | 5.0 | yes | San Fiorenzo (3905) | - | shore strip: the chart's coast drawn inside high land |
| ligurian-sea / san-fiorenzo | 19 | 1,106 | 42.7182 N 9.2506 E | 46.6 | 252 | 852 / 815 | 3.5 | yes | Mortella Tower (371) | mortella-tower | old high ground: a head or island the chart lost |
| ligurian-sea / san-fiorenzo | 16 | 931 | 42.6992 N 9.2669 E | 72.0 | 387 | 796 / 795 | 1.4 | yes | Tower of Fornali (Porto Forno) (1729) | - | old high ground: a head or island the chart lost |
| ligurian-sea / san-fiorenzo | 1 | 902 | 42.6739 N 9.2956 E | 36.2 | 401 | 300 / 263 | 2.7 | yes | San Fiorenzo (973) | - | old high ground: a head or island the chart lost |
| ligurian-sea / san-fiorenzo | 20 | 288 | 42.7185 N 9.2421 E | 38.0 | 154 | 216 / 206 | 2.3 | yes | Mortella Tower (1061) | - | old high ground: a head or island the chart lost |
| ligurian-sea / san-fiorenzo | 2 | 203 | 42.6736 N 9.2867 E | 13.5 | 154 | 94 / 80 | 1.5 | yes | San Fiorenzo (1529) | - | old high ground: a head or island the chart lost |
| mediterranean-west / almeria | 14 | 1,480 | 36.8322 N 2.4771 W | 14.2 | 679 | 301 / 130 | 2.0 | yes | Almeria (1389) | - | mixed: high ground thin or patchy (roofs, quays?) |
| mediterranean-west / cartagena | 2 | 2,010 | 37.5624 N 0.9636 W | 15.9 | 350 | 966 / 858 | 3.3 | yes | the sunken rock off Escombrera (285) | escombrera-shoal | old high ground: a head or island the chart lost |
| mediterranean-west / cartagena | 23 | 967 | 37.5912 N 0.9746 W | 47.0 | 201 | 193 / 147 | 2.0 | yes | the Laxa, or harbour shoal of Cartagena (552) | - | mixed: high ground thin or patchy (roofs, quays?) |
| mediterranean-west / cartagena | 22 | 761 | 37.5922 N 0.9887 W | 93.6 | 203 | 384 / 365 | 2.5 | yes | the Grand Espalmador, or Great Careenage (337) | - | old high ground: a head or island the chart lost |
| mediterranean-west / cartagena | 24 | 504 | 37.5985 N 0.9881 W | 5.4 | 137 | 25 / 0 | 2.5 | yes | Cartagena (251) | - | low ground: a sheet needed, or the model's error |
| mediterranean-west / cartagena | 8 | 375 | 37.5718 N 0.9579 W | 14.9 | 131 | 170 / 125 | 1.6 | yes | the little isle Escombrera (1260) | - | old high ground: a head or island the chart lost |
| mediterranean-west / cartagena | 19 | 338 | 37.5840 N 0.9877 W | 57.0 | 164 | 244 / 235 | 4.4 | yes | the fort of the Podadera (230) | - | shore strip: the chart's coast drawn inside high land |
| mediterranean-west / cartagena | 18 | 287 | 37.5822 N 0.9775 W | 34.5 | 202 | 224 / 218 | 2.1 | yes | the Laxa, or harbour shoal of Cartagena (634) | - | old high ground: a head or island the chart lost |
| mediterranean-west / malaga | 23 | 2,106 | 36.7053 N 4.4228 W | 8.7 | 924 | 245 / 93 | 1.8 | yes | the lantern of the mole of Malaga (1310) | - | mixed: high ground thin or patchy (roofs, quays?) |
| mediterranean-west / malaga | 26 | 1,005 | 36.7112 N 4.4138 W | 13.0 | 995 | 209 / 114 | 6.2 | yes | the lantern of the mole of Malaga (602) | - | mixed: high ground thin or patchy (roofs, quays?) |
| mediterranean-west / malaga | 27 | 264 | 36.7071 N 4.4276 W | 4.2 | 236 | 0 / 0 | 2.1 | yes | the lantern of the mole of Malaga (1388) | - | low ground: a sheet needed, or the model's error |
| mediterranean-west / oran | 2 | 302 | 35.7114 N 0.6404 W | 6.4 | 150 | 24 / 0 | 1.3 | yes | Oran road (225) | oran-road | low ground: a sheet needed, or the model's error |
| mediterranean-west / oran | 29 | 247 | 35.7371 N 0.7347 W | 26.7 | 63 | 193 / 192 | 6.0 | yes | the castle of Marsa Kibbeer (3005) | - | shore strip: the chart's coast drawn inside high land |
| morocco-mogador / agadir | 8 | 1,989 | 30.4276 N 9.6442 W | 10.7 | 217 | 168 / 1 | 1.4 | yes | Agadeer, or Santa Cruz (2035) | - | low ground: a sheet needed, or the model's error |
| morocco-mogador / agadir | 5 | 237 | 30.4208 N 9.6335 W | 4.4 | 123 | 0 / 0 | 1.8 | yes | Agadeer, or Santa Cruz (1222) | - | low ground: a sheet needed, or the model's error |
| morocco-mogador / mogador | 4 | 293 | 31.5110 N 9.7720 W | 12.5 | 122 | 60 / 36 | 1.2 | yes | Mogador, or Suera (291) | - | mixed: high ground thin or patchy (roofs, quays?) |
| morocco-sallee / dar-el-beida | 4 | 892 | 33.6100 N 7.5942 W | 7.2 | 241 | 11 / 0 | 1.6 | yes | Dar el Beida, or Anafee (2457) | - | low ground: a sheet needed, or the model's error |
| morocco-sallee / fedala | 1 | 1,589 | 33.7182 N 7.3967 W | 10.4 | 248 | 109 / 51 | 1.5 | yes | the road of Fedala (255) | - | low ground: a sheet needed, or the model's error |
| morocco-sallee / safi | 15 | 208 | 32.3260 N 9.2710 W | 32.9 | 91 | 159 / 158 | 6.5 | yes | the summer road of Saffi (2482) | - | shore strip: the chart's coast drawn inside high land |
| morocco-sallee / sallee-rabat | 1 | 40 | 34.0365 N 6.8396 W | 2.5 | 62 | 0 / 0 | 6.1 | yes | the bar of the Bu Regreg (42) | bu-regreg-bar | line-shaped: a mole, quay or breakwater? |
| portugal / cadiz-bay | 14 | 5,365 | 36.5343 N 6.2930 W | 26.3 | 384 | 3261 / 3128 | 1.6 | yes | Cadiz (547) | cadiz, el-fraile | old high ground: a head or island the chart lost |
| portugal / cadiz-bay | 8 | 3,602 | 36.5249 N 6.2516 W | 24.5 | 364 | 528 / 383 | 1.4 | yes | the castle of Matagorda (725) | - | mixed: high ground thin or patchy (roofs, quays?) |
| portugal / cadiz-bay | 39 | 1,237 | 36.6203 N 6.3328 W | 7.9 | 200 | 19 / 0 | 2.3 | yes | Rota (2162) | - | low ground: a sheet needed, or the model's error |
| portugal / cadiz-bay | 2 | 912 | 36.4986 N 6.2611 W | 16.4 | 212 | 327 / 291 | 2.3 | yes | the castle of Puntales (1093) | - | old high ground: a head or island the chart lost |
| portugal / cadiz-bay | 10 | 539 | 36.5229 N 6.2763 W | 26.2 | 199 | 198 / 176 | 2.0 | yes | the shoal of Santo Domingo (1231) | - | old high ground: a head or island the chart lost |
| portugal / cadiz-bay | 12 | 421 | 36.5291 N 6.2787 W | 10.1 | 162 | 52 / 0 | 1.7 | yes | Cadiz (1470) | - | mixed: high ground thin or patchy (roofs, quays?) |
| portugal / cadiz-bay | 34 | 276 | 36.5807 N 6.2357 W | 3.0 | 133 | 0 / 0 | 2.4 | yes | El Puerto de Santa María (1502) | - | low ground: a sheet needed, or the model's error |
| portugal / cadiz-bay | 13 | 163 | 36.5282 N 6.3154 W | 6.3 | 112 | 6 / 0 | 3.1 | yes | the lantern of San Sebastián (129) | san-sebastian-light | low ground: a sheet needed, or the model's error |
| portugal / cadiz-bay | 5 | 44 | 36.5086 N 6.2612 W | 5.7 | 88 | 2 / 0 | 2.0 | no | the castle of Puntales (67) | puntales | low ground: a sheet needed, or the model's error |
| portugal / faro | 1 | 248 | 36.9658 N 7.8733 W | 3.1 | 247 | 0 / 0 | 1.3 | yes | Cape Santa Maria (362) | - | low ground: a sheet needed, or the model's error |
| portugal / lisbon-tagus | 51 | 850 | 38.6999 N 9.1692 W | 10.5 | 216 | 91 / 0 | 7.0 | yes | the road before Lisbon (2148) | - | line-shaped: a mole, quay or breakwater? |
| portugal / lisbon-tagus | 15 | 442 | 38.6776 N 9.1462 W | 10.0 | 207 | 84 / 0 | 3.6 | no | the road before Lisbon (2942) | - | mixed: high ground thin or patchy (roofs, quays?) |
| portugal / lisbon-tagus | 14 | 397 | 38.6778 N 9.1502 W | 10.7 | 154 | 61 / 0 | 3.7 | yes | the road before Lisbon (2951) | - | mixed: high ground thin or patchy (roofs, quays?) |
| portugal / lisbon-tagus | 36 | 247 | 38.6873 N 9.1480 W | 23.0 | 196 | 84 / 83 | 2.5 | yes | the road before Lisbon (1881) | - | old high ground: a head or island the chart lost |
| portugal / lisbon-tagus | 7 | 65 | 38.6737 N 9.3246 W | 12.0 | 93 | 17 / 15 | 4.0 | yes | the castle of São Julião (98) | sao-juliao, sao-juliao-light | mixed: high ground thin or patchy (roofs, quays?) |
| portugal / lisbon-tagus | 2 | 18 | 38.6605 N 9.2989 W | 3.6 | 1009 | 0 / 0 | 1.2 | no | the castle of the Bugio (4) | bugio, bugio-light | low ground: a sheet needed, or the model's error |
| portugal / oporto-douro | 3 | 358 | 41.1478 N 8.6706 W | 10.6 | 108 | 110 / 80 | 8.7 | yes | the hermitage of São Miguel (45) | sao-miguel-o-anjo, douro-within-bar | mixed: high ground thin or patchy (roofs, quays?) |
| portugal / oporto-douro | 1 | 264 | 41.1416 N 8.6674 W | 5.0 | 326 | 0 / 0 | 3.3 | yes | the Cabedelo (164) | cabedelo | low ground: a sheet needed, or the model's error |
| portugal / setubal | 9 | 4,238 | 38.4900 N 8.8985 W | 16.3 | 548 | 2050 / 1705 | 1.5 | yes | the road before Setúbal (2464) | - | old high ground: a head or island the chart lost |
| portugal / setubal | 4 | 1,470 | 38.4816 N 8.8791 W | 15.3 | 282 | 975 / 833 | 8.1 | yes | the road before Setúbal (3653) | - | shore strip: the chart's coast drawn inside high land |
| portugal / setubal | 5 | 1,152 | 38.4807 N 8.8985 W | 5.6 | 205 | 4 / 0 | 2.2 | yes | the bar of Setúbal (2596) | - | low ground: a sheet needed, or the model's error |
| sardinian-sea / bona | 7 | 1,083 | 36.8956 N 7.7711 E | 8.7 | 166 | 42 / 0 | 5.3 | yes | Bona (1104) | - | line-shaped: a mole, quay or breakwater? |
| sardinian-sea / bona | 2 | 853 | 36.8462 N 7.8190 E | 8.3 | 243 | 102 / 74 | 2.1 | yes | the Cassarin (7870) | - | mixed: high ground thin or patchy (roofs, quays?) |
| sardinian-sea / bona | 5 | 394 | 36.8492 N 7.8108 E | 3.8 | 156 | 0 / 0 | 3.7 | yes | Bona (7234) | - | low ground: a sheet needed, or the model's error |
| sardinian-sea / bona | 14 | 326 | 36.9686 N 7.7850 E | 62.4 | 100 | 262 / 258 | 2.6 | yes | Bona's light on Cape de Garde (458) | - | old high ground: a head or island the chart lost |
| sardinian-sea / bougie | 6 | 349 | 36.7384 N 5.0791 E | 9.0 | 124 | 25 / 15 | 6.8 | yes | Bougie (1951) | - | line-shaped: a mole, quay or breakwater? |
| sardinian-sea / bougie | 1 | 340 | 36.7136 N 5.0820 E | 2.3 | 171 | 0 / 0 | 1.9 | yes | Bougie (4617) | - | low ground: a sheet needed, or the model's error |
| sardinian-sea / bougie | 8 | 14 | 36.7570 N 5.1022 E | 1.2 | 33 | 0 / 0 | 15.6 | yes | the road of Bougie (117) | bougie-road | line-shaped: a mole, quay or breakwater? |
| sardinian-sea / collo | 2 | 3,734 | 36.9742 N 6.5818 E | 7.5 | 295 | 660 / 459 | 2.8 | yes | the bay of Collo (2488) | - | mixed: high ground thin or patchy (roofs, quays?) |
| sardinian-sea / collo | 1 | 2,219 | 36.9701 N 6.6012 E | 4.7 | 230 | 0 / 0 | 3.6 | yes | the bay of Collo (3264) | - | low ground: a sheet needed, or the model's error |
| sardinian-sea / collo | 4 | 379 | 36.9813 N 6.5650 E | 6.2 | 115 | 24 / 0 | 2.0 | yes | the bay of Collo (2433) | - | low ground: a sheet needed, or the model's error |
| sardinian-sea / djidjelli | 11 | 1,421 | 36.8264 N 5.7669 E | 25.9 | 170 | 904 / 872 | 3.7 | yes | Djidjelli (611) | - | old high ground: a head or island the chart lost |
| sardinian-sea / djidjelli | 7 | 1,287 | 36.8261 N 5.7397 E | 19.1 | 210 | 693 / 588 | 1.5 | yes | Djidjelli (2405) | - | old high ground: a head or island the chart lost |
| sardinian-sea / djidjelli | 1 | 1,238 | 36.8063 N 5.8157 E | 6.4 | 206 | 89 / 79 | 2.3 | yes | the reef of Djidjelli (4059) | - | low ground: a sheet needed, or the model's error |
| sardinian-sea / djidjelli | 3 | 630 | 36.8090 N 5.7856 E | 11.2 | 123 | 390 / 382 | 6.4 | yes | Djidjelli (2198) | - | shore strip: the chart's coast drawn inside high land |
| sardinian-sea / stora | 1 | 530 | 36.8822 N 6.9338 E | 8.2 | 152 | 104 / 3 | 2.1 | yes | the cove of Stora (4271) | - | mixed: high ground thin or patchy (roofs, quays?) |
| sardinian-sea / stora | 8 | 339 | 36.8893 N 6.9092 E | 4.3 | 115 | 0 / 0 | 12.8 | yes | the cove of Stora (2027) | - | line-shaped: a mole, quay or breakwater? |
| sicily / augusta | 18 | 333 | 37.2217 N 15.2193 E | 15.8 | 124 | 186 / 172 | 4.1 | yes | Augusta (939) | - | shore strip: the chart's coast drawn inside high land |
| sicily / augusta | 17 | 264 | 37.2182 N 15.1884 E | 3.8 | 148 | 0 / 0 | 2.8 | yes | the harbour of Augusta (1778) | - | low ground: a sheet needed, or the model's error |
| sicily / augusta | 6 | 1 | 37.1813 N 15.2228 E | 1.0 | 1743 | 0 / 0 | 1.0 | no | the Hybla shoal (67) | hybla-shoal | low ground: a sheet needed, or the model's error |
| sicily / catania | 4 | 431 | 37.4945 N 15.0996 E | 5.5 | 151 | 4 / 0 | 16.6 | yes | the road of Catania (477) | catania-port | line-shaped: a mole, quay or breakwater? |
| sicily / faro | 1 | 15,120 | 38.1064 N 15.6426 E | 73.6 | 624 | 11586 / 11358 | 5.8 | yes | the road of Reggio (285) | reggio-road | shore strip: the chart's coast drawn inside high land |
| sicily / faro | 12 | 13,561 | 38.2371 N 15.6640 E | 236.2 | 398 | 11916 / 11626 | 7.3 | yes | the Torre di Cavallo (1601) | punta-pezzo, torre-cavallo | shore strip: the chart's coast drawn inside high land |
| sicily / faro | 6 | 13,049 | 38.1735 N 15.6447 E | 51.2 | 546 | 8278 / 7901 | 10.3 | yes | Point Pezzo (6334) | - | shore strip: the chart's coast drawn inside high land |
| sicily / faro | 20 | 8,442 | 38.2661 N 15.6380 E | 31.1 | 911 | 1597 / 870 | 2.7 | yes | the Faro point (1270) | - | mixed: high ground thin or patchy (roofs, quays?) |
| sicily / faro | 7 | 8,383 | 38.1839 N 15.5611 E | 21.4 | 1532 | 3391 / 2682 | 4.7 | yes | the citadel of Messina (332) | messina-citadel, braccio-south, braccio-middle, braccio-point, messina-light | shore strip: the chart's coast drawn inside high land |
| sicily / faro | 16 | 1,524 | 38.2528 N 15.7133 E | 171.1 | 386 | 1306 / 1304 | 2.5 | yes | Scylla (287) | scylla | old high ground: a head or island the chart lost |
| sicily / faro | 17 | 887 | 38.2527 N 15.7255 E | 105.7 | 206 | 802 / 795 | 3.1 | yes | Scylla (776) | - | old high ground: a head or island the chart lost |
| sicily / faro | 23 | 831 | 38.2731 N 15.6140 E | 4.6 | 201 | 0 / 0 | 8.5 | yes | the Faro point (3482) | - | line-shaped: a mole, quay or breakwater? |
| sicily / faro | 25 | 727 | 38.2776 N 15.5977 E | 3.0 | 241 | 0 / 0 | 4.8 | yes | the Faro point (4987) | - | line-shaped: a mole, quay or breakwater? |
| sicily / faro | 14 | 250 | 38.2173 N 15.5668 E | 15.9 | 121 | 127 / 121 | 2.4 | yes | the road off San Francesco di Paola (1130) | - | old high ground: a head or island the chart lost |
| sicily / faro | 28 | 230 | 38.2816 N 15.5828 E | 2.8 | 93 | 0 / 0 | 3.7 | yes | the Faro point (6359) | - | low ground: a sheet needed, or the model's error |
| sicily / girgenti | 7 | 766 | 37.2847 N 13.5380 E | 2.9 | 442 | 0 / 0 | 1.1 | yes | the light of Girgenti (887) | - | low ground: a sheet needed, or the model's error |
| sicily / gozo-mgarr | 1 | 294 | 36.0134 N 14.3189 E | 22.7 | 647 | 188 / 182 | 1.4 | no | Comino (1475) | - | old high ground: a head or island the chart lost |
| sicily / lampedusa | 7 | 5,366 | 35.5185 N 12.6121 E | 68.9 | 617 | 5310 / 5300 | 9.9 | yes | the castle of Lampedusa (2018) | - | shore strip: the chart's coast drawn inside high land |
| sicily / lampedusa | 2 | 1,277 | 35.5002 N 12.6284 E | 21.7 | 383 | 1163 / 1162 | 4.1 | yes | the castle of Lampedusa (2030) | - | shore strip: the chart's coast drawn inside high land |
| sicily / lampedusa | 1 | 674 | 35.4949 N 12.6059 E | 15.0 | 378 | 493 / 492 | 1.2 | yes | the harbour of Lampedusa (510) | - | old high ground: a head or island the chart lost |
| sicily / lampedusa | 4 | 549 | 35.4977 N 12.5964 E | 11.7 | 236 | 331 / 328 | 3.4 | yes | the harbour of Lampedusa (464) | - | old high ground: a head or island the chart lost |
| sicily / lampedusa | 5 | 252 | 35.5071 N 12.6262 E | 20.0 | 214 | 156 / 149 | 2.7 | yes | the castle of Lampedusa (1946) | - | old high ground: a head or island the chart lost |
| sicily / licata | 11 | 439 | 37.0986 N 13.9451 E | 11.2 | 185 | 128 / 65 | 1.8 | yes | Alicata (940) | - | mixed: high ground thin or patchy (roofs, quays?) |
| sicily / lipari | 13 | 5,783 | 38.4258 N 14.9599 E | 97.0 | 573 | 5168 / 5158 | 1.1 | yes | Vulcano (4005) | - | old high ground: a head or island the chart lost |
| sicily / lipari | 8 | 5,024 | 38.4135 N 14.9486 E | 156.9 | 876 | 3662 / 3555 | 2.9 | yes | Vulcano (2982) | - | old high ground: a head or island the chart lost |
| sicily / lipari | 7 | 3,335 | 38.4084 N 14.9764 E | 179.0 | 611 | 3105 / 3090 | 3.3 | yes | Vulcano (2276) | - | old high ground: a head or island the chart lost |
| sicily / lipari | 30 | 861 | 38.4854 N 14.9718 E | 131.0 | 185 | 674 / 663 | 4.5 | yes | the anchorage of Lipari (2114) | - | shore strip: the chart's coast drawn inside high land |
| sicily / lipari | 28 | 691 | 38.4781 N 14.9654 E | 115.9 | 159 | 564 / 564 | 6.8 | yes | the anchorage of Lipari (1147) | - | shore strip: the chart's coast drawn inside high land |
| sicily / lipari | 5 | 583 | 38.4030 N 14.9395 E | 102.5 | 432 | 410 / 404 | 1.2 | yes | Vulcano (2647) | - | old high ground: a head or island the chart lost |
| sicily / lipari | 20 | 319 | 38.4533 N 14.9609 E | 70.3 | 151 | 236 / 236 | 4.3 | yes | Lipari (1498) | - | shore strip: the chart's coast drawn inside high land |
| sicily / lipari | 17 | 316 | 38.4431 N 14.9443 E | 184.8 | 178 | 260 / 259 | 3.5 | yes | Lipari (2714) | - | old high ground: a head or island the chart lost |
| sicily / lipari | 26 | 218 | 38.4676 N 14.9571 E | 43.0 | 97 | 177 / 177 | 5.0 | yes | Lipari (258) | - | shore strip: the chart's coast drawn inside high land |
| sicily / marsala | 4 | 1,461 | 37.8052 N 12.4311 E | 14.8 | 228 | 785 / 761 | 5.1 | yes | the shoals of Cape Boeo (203) | boeo-shoals | shore strip: the chart's coast drawn inside high land |
| sicily / marsaxlokk | 1 | 3,170 | 35.8180 N 14.5398 E | 12.9 | 745 | 723 / 249 | 1.4 | yes | the Benhisa reef (1173) | - | mixed: high ground thin or patchy (roofs, quays?) |
| sicily / marsaxlokk | 6 | 2,252 | 35.8255 N 14.5592 E | 34.5 | 601 | 1846 / 1837 | 2.0 | yes | Marsa Scirocco (890) | - | old high ground: a head or island the chart lost |
| sicily / marsaxlokk | 15 | 512 | 35.8412 N 14.5701 E | 20.5 | 331 | 374 / 369 | 1.1 | yes | Marsa Scirocco (1771) | - | old high ground: a head or island the chart lost |
| sicily / marsaxlokk | 17 | 306 | 35.8491 N 14.5691 E | 28.4 | 350 | 265 / 249 | 1.6 | yes | the Munxar reef (1932) | - | old high ground: a head or island the chart lost |
| sicily / milazzo | 1 | 14,334 | 38.2111 N 15.2307 E | 98.9 | 618 | 12444 / 12279 | 9.7 | yes | the road of Milazzo (1649) | milazzo-castle | shore strip: the chart's coast drawn inside high land |
| sicily / milazzo | 12 | 2,469 | 38.2689 N 15.2336 E | 72.9 | 1204 | 2174 / 2164 | 2.9 | yes | Cape Milazzo (494) | capo-milazzo | old high ground: a head or island the chart lost |
| sicily / milazzo | 2 | 2,300 | 38.2088 N 15.2533 E | 12.9 | 212 | 667 / 496 | 3.5 | yes | the road of Milazzo (1024) | - | mixed: high ground thin or patchy (roofs, quays?) |
| sicily / milazzo | 10 | 1,355 | 38.2578 N 15.2377 E | 79.7 | 291 | 1245 / 1243 | 3.3 | yes | Cape Milazzo (960) | - | old high ground: a head or island the chart lost |
| sicily / milazzo | 5 | 7 | 38.2174 N 15.2478 E | 1.5 | 108 | 0 / 0 | 1.7 | no | the road of Milazzo (49) | milazzo-road | low ground: a sheet needed, or the model's error |
| sicily / palermo | 10 | 230 | 38.1416 N 13.3721 E | 4.4 | 139 | 0 / 0 | 1.3 | yes | the light of Palermo (878) | - | low ground: a sheet needed, or the model's error |
| sicily / palermo | 5 | 191 | 38.1299 N 13.3740 E | 3.6 | 97 | 0 / 0 | 13.2 | yes | the mole harbour of Palermo (298) | palermo-mole-harbour | line-shaped: a mole, quay or breakwater? |
| sicily / palermo | 7 | 134 | 38.1331 N 13.3703 E | 3.9 | 102 | 0 / 0 | 3.9 | yes | the mole-head battery of Palermo (51) | palermo-mole, palermo-light | low ground: a sheet needed, or the model's error |
| sicily / pantellaria | 3 | 3,121 | 36.8363 N 11.9521 E | 41.0 | 508 | 2750 / 2744 | 3.2 | yes | the castle of Pantellaria (1050) | - | old high ground: a head or island the chart lost |
| sicily / pantellaria | 1 | 2,620 | 36.8266 N 11.9328 E | 30.7 | 445 | 1643 / 1608 | 4.4 | yes | the castle of Pantellaria (992) | - | shore strip: the chart's coast drawn inside high land |
| sicily / st-pauls-bay | 1 | 7,259 | 35.9510 N 14.4096 E | 83.5 | 718 | 6555 / 6540 | 6.0 | yes | St Paul's Bay (305) | st-pauls-bay | shore strip: the chart's coast drawn inside high land |
| sicily / st-pauls-bay | 12 | 778 | 35.9677 N 14.3863 E | 65.1 | 325 | 634 / 630 | 1.7 | yes | Salmonetta (St Paul's islands) (976) | - | old high ground: a head or island the chart lost |
| sicily / st-pauls-bay | 11 | 407 | 35.9652 N 14.4008 E | 25.1 | 560 | 305 / 300 | 2.0 | no | Salmonetta (St Paul's islands) (356) | - | old high ground: a head or island the chart lost |
| sicily / syracuse | 4 | 244 | 37.0421 N 15.3020 E | 17.1 | 195 | 186 / 186 | 1.8 | yes | the Plemmyrium shoal (1168) | - | old high ground: a head or island the chart lost |
| sicily / trapani | 59 | 5,251 | 38.0180 N 12.5132 E | 26.8 | 873 | 3694 / 3481 | 3.7 | yes | Trapani (348) | trapani | old high ground: a head or island the chart lost |
| sicily / trapani | 22 | 4,585 | 37.9330 N 12.3365 E | 16.1 | 471 | 2648 / 2298 | 4.1 | yes | Favignana (1065) | - | shore strip: the chart's coast drawn inside high land |
| sicily / trapani | 29 | 1,359 | 37.9396 N 12.4872 E | 5.0 | 223 | 0 / 0 | 3.8 | yes | the harbour of Trapani (7466) | - | low ground: a sheet needed, or the model's error |
| sicily / trapani | 2 | 655 | 37.9132 N 12.4667 E | 4.9 | 327 | 0 / 0 | 3.2 | yes | the Formiche (9250) | - | low ground: a sheet needed, or the model's error |
| sicily / trapani | 18 | 531 | 37.9280 N 12.4766 E | 4.2 | 138 | 0 / 0 | 5.5 | yes | the Formiche (8176) | - | line-shaped: a mole, quay or breakwater? |
| sicily / trapani | 8 | 452 | 37.9224 N 12.3675 E | 17.3 | 238 | 305 / 289 | 1.8 | yes | Cala Rossa (2919) | - | old high ground: a head or island the chart lost |
| sicily / trapani | 12 | 339 | 37.9233 N 12.3601 E | 39.3 | 164 | 286 / 286 | 3.3 | yes | Cala Rossa (2744) | - | old high ground: a head or island the chart lost |
| sicily / valletta | 14 | 2,084 | 35.8952 N 14.5322 E | 38.0 | 492 | 1798 / 1785 | 5.1 | yes | Fort Ricasoli (403) | fort-ricasoli, ricasoli-reef | shore strip: the chart's coast drawn inside high land |
| sicily / valletta | 10 | 2,024 | 35.8904 N 14.5056 E | 53.3 | 321 | 1689 / 1681 | 2.8 | yes | the Grand Harbour (764) | - | old high ground: a head or island the chart lost |
| sicily / valletta | 16 | 1,993 | 35.8995 N 14.5149 E | 59.9 | 351 | 1765 / 1757 | 1.6 | yes | Valletta (224) | valletta, st-elmo | old high ground: a head or island the chart lost |
| sicily / valletta | 9 | 1,301 | 35.8874 N 14.5224 E | 36.1 | 657 | 1124 / 1117 | 1.6 | yes | the Grand Harbour (849) | - | old high ground: a head or island the chart lost |
| sicily / valletta | 8 | 1,121 | 35.8871 N 14.5172 E | 40.0 | 677 | 914 / 880 | 3.2 | yes | the Grand Harbour (374) | - | old high ground: a head or island the chart lost |
| sicily / valletta | 27 | 939 | 35.9073 N 14.5112 E | 31.9 | 513 | 778 / 778 | 2.1 | yes | Fort Manoel and the lazaretto (839) | - | old high ground: a head or island the chart lost |
| sicily / valletta | 12 | 889 | 35.8915 N 14.5258 E | 31.7 | 340 | 761 / 755 | 2.2 | yes | Fort Ricasoli (402) | - | old high ground: a head or island the chart lost |
| sicily / valletta | 5 | 738 | 35.8847 N 14.5111 E | 43.4 | 297 | 516 / 501 | 2.6 | yes | the Grand Harbour (305) | - | old high ground: a head or island the chart lost |
| sicily / valletta | 26 | 729 | 35.9039 N 14.5046 E | 26.3 | 348 | 560 / 554 | 1.8 | yes | Fort Manoel and the lazaretto (350) | manoel-lazaretto | old high ground: a head or island the chart lost |
| sicily / valletta | 28 | 663 | 35.9140 N 14.5046 E | 33.8 | 282 | 616 / 610 | 2.5 | yes | Fort Manoel and the lazaretto (1446) | - | old high ground: a head or island the chart lost |
| sicily / valletta | 1 | 414 | 35.8773 N 14.5058 E | 34.6 | 146 | 412 / 412 | 1.1 | yes | the Grand Harbour (1261) | - | old high ground: a head or island the chart lost |
| sicily / valletta | 22 | 26 | 35.8982 N 14.5049 E | 9.6 | 62 | 7 / 7 | 1.4 | yes | Marsamxett, the quarantine harbour (90) | marsamxett | mixed: high ground thin or patchy (roofs, quays?) |
| strait / ceuta | 6 | 3,538 | 35.9006 N 5.2894 W | 132.8 | 571 | 3213 / 3203 | 1.8 | yes | the Punta de Santa Catalina (308) | the-acho, almina-light, santa-catalina-ceuta | old high ground: a head or island the chart lost |
| strait / ceuta | 9 | 2,099 | 35.8966 N 5.3251 W | 28.0 | 499 | 530 / 443 | 1.9 | yes | Ceuta road (968) | - | mixed: high ground thin or patchy (roofs, quays?) |
| strait / ceuta | 2 | 2,070 | 35.8874 N 5.3071 W | 69.1 | 411 | 1758 / 1728 | 1.1 | yes | Ceuta (1086) | - | old high ground: a head or island the chart lost |
| strait / gibraltar-algeciras | 9 | 3,925 | 36.1278 N 5.4285 W | 10.7 | 1257 | 68 / 0 | 1.9 | yes | the Green Island (617) | - | low ground: a sheet needed, or the model's error |
| strait / gibraltar-algeciras | 31 | 3,291 | 36.1420 N 5.4387 W | 8.4 | 763 | 119 / 0 | 3.5 | yes | the Galera (1529) | - | low ground: a sheet needed, or the model's error |
| strait / gibraltar-algeciras | 40 | 1,346 | 36.1468 N 5.3602 W | 16.9 | 724 | 499 / 364 | 1.3 | yes | the Old Mole (416) | - | old high ground: a head or island the chart lost |
| strait / gibraltar-algeciras | 7 | 1,190 | 36.1120 N 5.3480 W | 94.2 | 348 | 1073 / 1071 | 2.3 | yes | the light of Europa Point (284) | europa-point, europa-light | old high ground: a head or island the chart lost |
| strait / gibraltar-algeciras | 1 | 1,131 | 36.0558 N 5.4551 W | 111.2 | 278 | 1021 / 1020 | 4.5 | yes | the Punta del Frayle (761) | - | shore strip: the chart's coast drawn inside high land |
| strait / gibraltar-algeciras | 48 | 1,051 | 36.1681 N 5.3760 W | 6.8 | 460 | 18 / 0 | 2.3 | yes | the fort of San Felipe (974) | - | low ground: a sheet needed, or the model's error |
| strait / gibraltar-algeciras | 13 | 630 | 36.1249 N 5.3542 W | 36.0 | 262 | 277 / 264 | 1.9 | yes | the New Mole (269) | new-mole, new-mole-anchorage | old high ground: a head or island the chart lost |
| strait / gibraltar-algeciras | 58 | 340 | 36.1775 N 5.4169 W | 8.0 | 315 | 49 / 0 | 1.7 | yes | the river Palmones (1908) | - | mixed: high ground thin or patchy (roofs, quays?) |
| strait / gibraltar-algeciras | 54 | 264 | 36.1735 N 5.3796 W | 9.0 | 271 | 20 / 0 | 1.5 | yes | the castle of Punta Mala (938) | - | low ground: a sheet needed, or the model's error |
| strait / gibraltar-algeciras | 6 | 19 | 36.1058 N 5.4313 W | 9.7 | 37 | 6 / 6 | 4.0 | yes | the tower of San García (65) | san-garcia-tower | mixed: high ground thin or patchy (roofs, quays?) |
| strait / tangier | 8 | 1,094 | 35.7901 N 5.8095 W | 66.7 | 478 | 373 / 365 | 3.2 | yes | the reef of Tangier Point (152) | tangier-point | old high ground: a head or island the chart lost |
| strait / tangier | 16 | 587 | 35.7944 N 5.8271 W | 67.8 | 247 | 483 / 483 | 2.6 | yes | Tangier Point (1409) | - | old high ground: a head or island the chart lost |
| strait / tangier | 1 | 327 | 35.7759 N 5.7877 W | 10.6 | 93 | 85 / 0 | 9.8 | yes | the shoal in Tangier Bay (628) | - | line-shaped: a mole, quay or breakwater? |
| strait / tarifa | 1 | 1,125 | 36.0032 N 5.6098 W | 12.9 | 622 | 903 / 895 | 1.2 | yes | the tower of the Isle of Tarifa (327) | tarifa-island, tarifa-island-tower, tarifa-light | old high ground: a head or island the chart lost |
| strait / tarifa | 2 | 1 | 36.0063 N 5.6087 W | 1.1 | 15 | 0 / 0 | 1.0 | yes | the Isle of Tarifa (21) | tarifa-island, tarifa-island-tower, tarifa-light | low ground: a sheet needed, or the model's error |
| tunis-coast / bizerta | 11 | 4,843 | 37.2251 N 9.9309 E | 10.4 | 290 | 235 / 127 | 3.2 | yes | the road of Bizerta (7221) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / bizerta | 16 | 697 | 37.2275 N 9.8971 E | 2.6 | 201 | 0 / 0 | 3.8 | yes | Bizerta (5667) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / bizerta | 46 | 478 | 37.2516 N 9.9453 E | 11.4 | 127 | 170 / 118 | 5.1 | yes | the road of Bizerta (5529) | - | mixed: high ground thin or patchy (roofs, quays?) |
| tunis-coast / bizerta | 14 | 364 | 37.2254 N 9.8291 E | 2.4 | 141 | 0 / 0 | 4.2 | yes | Bizerta (6554) | - | line-shaped: a mole, quay or breakwater? |
| tunis-coast / bizerta | 10 | 337 | 37.2136 N 9.9416 E | 3.3 | 268 | 0 / 0 | 3.0 | no | the road of Bizerta (8781) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / bizerta | 52 | 314 | 37.2665 N 9.8900 E | 3.9 | 147 | 0 / 0 | 2.9 | yes | Bizerta (1873) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / bizerta | 43 | 300 | 37.2449 N 9.8253 E | 9.3 | 157 | 23 / 0 | 3.0 | yes | Bizerta (5180) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / bizerta | 66 | 206 | 37.2792 N 9.8835 E | 3.1 | 185 | 0 / 0 | 2.5 | yes | Bizerta (1246) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 28 | 5,961 | 36.7845 N 10.2802 E | 6.4 | 386 | 53 / 0 | 4.8 | yes | the Goletta (4333) | - | line-shaped: a mole, quay or breakwater? |
| tunis-coast / la-goletta | 244 | 3,158 | 36.8432 N 10.2695 E | 12.3 | 395 | 659 / 335 | 2.3 | yes | the Goletta (4225) | - | mixed: high ground thin or patchy (roofs, quays?) |
| tunis-coast / la-goletta | 238 | 2,032 | 36.8326 N 10.3031 E | 8.7 | 387 | 109 / 0 | 3.0 | yes | the Goletta (1635) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 140 | 1,864 | 36.7989 N 10.2671 E | 13.5 | 338 | 370 / 44 | 4.2 | yes | the Goletta (3984) | - | line-shaped: a mole, quay or breakwater? |
| tunis-coast / la-goletta | 168 | 1,322 | 36.8046 N 10.2596 E | 10.8 | 415 | 51 / 0 | 2.2 | yes | the Goletta (4305) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 221 | 1,153 | 36.8146 N 10.2845 E | 7.5 | 580 | 7 / 5 | 2.0 | yes | the Goletta (1861) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 193 | 1,048 | 36.8098 N 10.3040 E | 10.9 | 173 | 100 / 0 | 3.0 | yes | the Goletta (920) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 246 | 991 | 36.8429 N 10.2814 E | 9.8 | 284 | 102 / 0 | 1.5 | yes | the Goletta (3474) | - | mixed: high ground thin or patchy (roofs, quays?) |
| tunis-coast / la-goletta | 139 | 940 | 36.8002 N 10.2898 E | 12.0 | 185 | 47 / 0 | 5.2 | yes | the Goletta (2403) | - | line-shaped: a mole, quay or breakwater? |
| tunis-coast / la-goletta | 237 | 740 | 36.8279 N 10.2122 E | 2.8 | 236 | 0 / 0 | 2.7 | yes | Tunis (4876) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 195 | 616 | 36.8083 N 10.2871 E | 5.8 | 196 | 5 / 0 | 2.9 | yes | the Goletta (1925) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 26 | 600 | 36.7753 N 10.2706 E | 7.7 | 239 | 26 / 0 | 3.5 | yes | the Goletta (5653) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 205 | 530 | 36.8103 N 10.2616 E | 13.4 | 623 | 106 / 0 | 1.8 | no | the Goletta (3957) | - | mixed: high ground thin or patchy (roofs, quays?) |
| tunis-coast / la-goletta | 33 | 525 | 36.7767 N 10.2675 E | 3.4 | 296 | 0 / 0 | 3.0 | yes | the Goletta (5676) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 69 | 521 | 36.7846 N 10.2239 E | 2.2 | 400 | 0 / 0 | 2.4 | yes | Tunis (5095) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 241 | 508 | 36.8378 N 10.2559 E | 6.5 | 170 | 92 / 88 | 4.4 | yes | the Goletta (4896) | - | mixed: high ground thin or patchy (roofs, quays?) |
| tunis-coast / la-goletta | 101 | 352 | 36.7857 N 10.2546 E | 3.5 | 676 | 0 / 0 | 1.6 | no | the Goletta (5750) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 59 | 261 | 36.7810 N 10.2579 E | 1.5 | 680 | 0 / 0 | 1.8 | no | the Goletta (5871) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 46 | 240 | 36.7779 N 10.2494 E | 1.9 | 612 | 0 / 0 | 1.2 | no | the Goletta (6664) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 43 | 213 | 36.7776 N 10.2599 E | 1.6 | 507 | 0 / 0 | 2.6 | no | the Goletta (6031) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / la-goletta | 2 | 202 | 36.7611 N 10.3003 E | 2.5 | 264 | 0 / 0 | 2.0 | no | the Goletta (6338) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / porto-farina | 5 | 389 | 37.1557 N 10.2294 E | 4.2 | 234 | 0 / 0 | 2.1 | yes | the road of Porto Farina (1593) | - | low ground: a sheet needed, or the model's error |
| tunis-coast / tabarka | 18 | 373 | 36.9508 N 8.7677 E | 8.6 | 185 | 84 / 67 | 1.7 | yes | the road of Tabarka (1000) | - | mixed: high ground thin or patchy (roofs, quays?) |
| tunis-coast / tabarka | 11 | 256 | 36.9458 N 8.7665 E | 3.0 | 244 | 0 / 0 | 2.5 | no | the road of Tabarka (1560) | - | low ground: a sheet needed, or the model's error |
| tyrrhenian / alghero | 18 | 2,356 | 40.5767 N 8.2015 E | 102.3 | 387 | 2133 / 2129 | 3.8 | yes | Porto Conte (1656) | - | old high ground: a head or island the chart lost |
| tyrrhenian / civita-vecchia | 2 | 673 | 42.0956 N 11.7779 E | 14.2 | 94 | 32 / 0 | 12.7 | yes | the port of Civita Vecchia (548) | - | line-shaped: a mole, quay or breakwater? |
| tyrrhenian / civita-vecchia | 5 | 426 | 42.1065 N 11.7720 E | 4.6 | 106 | 0 / 0 | 2.4 | yes | the port of Civita Vecchia (1735) | - | low ground: a sheet needed, or the model's error |
| tyrrhenian / civita-vecchia | 4 | 33 | 42.0946 N 11.7840 E | 5.5 | 69 | 2 / 0 | 1.4 | yes | the port of Civita Vecchia (97) | civita-vecchia-port | low ground: a sheet needed, or the model's error |
| tyrrhenian / gaeta | 2 | 1,120 | 41.2083 N 13.5875 E | 64.4 | 247 | 941 / 931 | 1.6 | yes | the light of Gaeta, on the east bastion (540) | - | old high ground: a head or island the chart lost |
| tyrrhenian / gaeta | 3 | 209 | 41.2074 N 13.5512 E | 30.3 | 130 | 168 / 160 | 3.1 | yes | Mount of the Holy Trinity (the cleft mountain) (1572) | - | old high ground: a head or island the chart lost |
| tyrrhenian / gaeta | 1 | 95 | 41.2054 N 13.5698 E | 47.9 | 81 | 68 / 66 | 4.7 | yes | Mount of the Holy Trinity (the cleft mountain) (238) | trinity-mount | shore strip: the chart's coast drawn inside high land |
| tyrrhenian / naples | 16 | 207 | 40.8354 N 14.2946 E | 4.5 | 124 | 0 / 0 | 2.4 | yes | the road of Naples (2693) | - | low ground: a sheet needed, or the model's error |
| tyrrhenian / naples | 7 | 107 | 40.8272 N 14.2489 E | 8.7 | 237 | 19 / 0 | 2.8 | yes | the Castle dell' Ovo (147) | castel-dell-ovo | mixed: high ground thin or patchy (roofs, quays?) |
| tyrrhenian / naples | 8 | 32 | 40.8285 N 14.2475 E | 9.1 | 62 | 14 / 0 | 1.0 | yes | the Castle dell' Ovo (50) | castel-dell-ovo | mixed: high ground thin or patchy (roofs, quays?) |
| tyrrhenian / naples | 1 | 3 | 40.7926 N 14.1853 E | 4.2 | 12 | 0 / 0 | 488097.6 | yes | the point of La Gajola (29) | gaiola-point | line-shaped: a mole, quay or breakwater? |
| tyrrhenian / ponza | 5 | 6,548 | 40.9237 N 12.9662 E | 164.6 | 729 | 6136 / 6127 | 3.5 | yes | La Gabia (2077) | - | old high ground: a head or island the chart lost |

Readings among them: line-shaped: a mole, quay or breakwater?: 43; low ground: a sheet needed, or the model's error: 102; mixed: high ground thin or patchy (roofs, quays?): 74; old high ground: a head or island the chart lost: 244; shore strip: the chart's coast drawn inside high land: 74
