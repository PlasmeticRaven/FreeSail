# Every port's track: its least water, and how far to either side before it halves

*The chart session, 1 January 2027, for carried fault 566. Measured on the trunk's chart (ce3d50fe6; no chart, port or
code has moved on the trunk since) by `edges.py`, beside this page. A measure: nothing is mended here.*

**What each figure is.** The least water is at the chart's datum, the true least along the line (`Chart.least_depth_along`).
Then each leg is moved bodily sideways, ten metres at a time, until the least water on it is half the track's least; the
first leg to fall so far gives the distance. Sides are those of a ship on the track as its file writes it: `in` and
`from_sea` inward, `to_sea` outward. Legs run from mark to mark; `in` begins at the outer road and ends at the anchorage.
A frigate draws 4.6 m, a seventy-four 6.5, a three-decker 7.9.

**What it does not say.** Water by the chart alone: a rock that the grid does not hold is not in it. A leg that ends close to
a shore or a mole falls short quickly for that reason alone, and that is no fault of the track (Messina, Arrecife, Catania).
Where the least water is next to nothing its half says little either (Poole, Roscoff's eastern).

**230 tracks at 97 ports; 53 are knife edges,** a hundred metres or less to one side.

## Knife edges with less water than a frigate draws: 30

| Port | Track | Least water, m | Where | Leg | To larboard, m | To starboard, m |
|---|---|---|---|---|---|---|
| genoa | in | -3.3 | 44 24.13 N 8 55.06 E | 1 of 1 | 0 | 0 |
| civita-vecchia | in | -0.6 | 42 05.46 N 11 46.95 E | 1 of 2 | 0 | 0 |
| civita-vecchia | to_sea | -0.4 | 42 05.38 N 11 47.00 E | 1 of 1 | 0 | 0 |
| poole | to_sea | 0.1 | 50 41.00 N 1 56.93 W | 4 of 7 | 50 | 10 |
| roscoff | eastern | 0.2 | 48 44.17 N 3 59.78 W | 2 of 6 | 40 | 20 |
| catania | in | 1.0 | 37 29.94 N 15 05.90 E | 3 of 3 | 140 | 10 |
| poole | in | 1.0 | 50 42.05 N 1 57.91 W | 5 of 6 | 30 | 50 |
| oporto | in | 1.0 | 41 08.71 N 8 40.49 W | 2 of 2 | 210 | 80 |
| setubal | in | 1.1 | 38 25.99 N 9 04.08 W | 2 of 4 | 10 | 110 |
| paimboeuf | in | 1.9 | 47 16.93 N 2 10.12 W | 1 of 2 | 100 | 40 |
| paimboeuf | to_sea | 2.0 | 47 13.52 N 2 15.77 W | 3 of 4 | 220 | 100 |
| setubal | to_sea | 2.2 | 38 27.97 N 8 57.94 W | 1 of 4 | 340 | 10 |
| morlaix | in | 2.8 | 48 40.54 N 3 53.35 W | 3 of 3 | 40 | 20 |
| morlaix | to_sea | 2.9 | 48 40.74 N 3 53.47 W | 1 of 3 | 90 | 30 |
| palma | in | 3.0 | 39 32.79 N 2 38.40 E | 1 of 5 | 20 | 60 |
| santander | in | 3.0 | 43 28.31 N 3 45.77 W | 1 of 7 | 170 | 20 |
| hyeres | to_sea | 3.0 | 43 01.32 N 6 14.28 E | 1 of 3 | over a mile | 20 |
| hyeres | from_sea | 3.0 | 43 01.32 N 6 14.28 E | 3 of 3 | 20 | over a mile |
| santander | to_sea | 3.0 | 43 28.31 N 3 45.77 W | 5 of 7 | 20 | 170 |
| lisbon | to_sea | 3.1 | 38 40.39 N 9 19.62 W | 1 of 3 | over a mile | 50 |
| palma | to_sea | 3.1 | 39 32.84 N 2 38.42 E | 3 of 5 | 1250 | 20 |
| lisbon | in | 3.1 | 38 40.40 N 9 19.40 W | 2 of 5 | 40 | 30 |
| ferrol | in | 3.4 | 43 27.65 N 8 17.76 W | 1 of 2 | 20 | 20 |
| st-marys | to_sea | 3.5 | 49 53.72 N 6 19.36 W | 2 of 2 | 190 | 60 |
| st-marys | from_sea | 3.5 | 49 53.72 N 6 19.36 W | 1 of 1 | 60 | 1450 |
| plymouth | in | 4.1 | 50 20.00 N 4 11.78 W | 1 of 1 | 20 | 450 |
| palermo | to_sea | 4.4 | 38 08.25 N 13 22.50 E | 4 of 7 | 10 | 10 |
| palermo | in | 4.4 | 38 08.25 N 13 22.50 E | 4 of 7 | 10 | 10 |
| plymouth | to_sea | 4.5 | 50 19.94 N 4 11.78 W | 1 of 2 | 50 | 110 |
| plymouth | from_sea | 4.5 | 50 19.94 N 4 11.78 W | 2 of 2 | 110 | 50 |

## Knife edges with water for a frigate and not for a three-decker: 10

| Port | Track | Least water, m | Where | Leg | To larboard, m | To starboard, m |
|---|---|---|---|---|---|---|
| st-marys | in | 5.8 | 49 54.75 N 6 19.75 W | 1 of 2 | 1450 | 10 |
| ferrol | to_sea | 5.8 | 43 27.64 N 8 17.82 W | 1 of 2 | 450 | 30 |
| mgarr | to_sea | 6.2 | 36 01.11 N 14 20.20 E | 1 of 2 | 160 | 50 |
| mgarr | from_sea | 6.2 | 36 01.10 N 14 20.22 E | 2 of 2 | 50 | 160 |
| ajaccio | to_sea | 6.4 | 41 54.94 N 8 44.25 E | 1 of 1 | over a mile | 90 |
| ajaccio | from_sea | 6.4 | 41 54.94 N 8 44.25 E | 1 of 1 | 90 | over a mile |
| marseille | to_sea | 6.7 | 43 16.51 N 5 18.71 E | 1 of 1 | 320 | 30 |
| marseille | from_sea | 6.7 | 43 16.51 N 5 18.71 E | 1 of 1 | 30 | 320 |
| toulon | to_sea | 7.9 | 43 05.73 N 5 55.53 E | 1 of 2 | 700 | 60 |
| toulon | in | 7.9 | 43 05.73 N 5 55.53 E | 1 of 2 | 60 | 450 |

## Knife edges in deep water: 13

| Port | Track | Least water, m | Where | Leg | To larboard, m | To starboard, m |
|---|---|---|---|---|---|---|
| arrecife | to_sea | 8.0 | 28 57.82 N 13 32.11 W | 1 of 3 | 10 | 30 |
| arrecife | from_sea | 8.0 | 28 57.82 N 13 32.11 W | 2 of 2 | 30 | 10 |
| ferrol | from_sea | 8.7 | 43 27.71 N 8 19.53 W | 1 of 1 | 70 | 1550 |
| port-mahon | in | 9.3 | 39 52.79 N 4 17.68 E | 4 of 4 | 80 | 310 |
| maddalena | in | 10.3 | 41 11.97 N 9 23.85 E | 1 of 1 | 90 | 750 |
| ustica | to_sea | 14.1 | 38 42.39 N 13 11.76 E | 1 of 1 | over a mile | 60 |
| ustica | from_sea | 14.1 | 38 42.39 N 13 11.76 E | 1 of 1 | 60 | over a mile |
| palermo | from_sea | 24.2 | 38 07.51 N 13 22.83 E | 1 of 1 | 60 | 650 |
| reggio | to_sea | 28.3 | 38 06.51 N 15 38.35 E | 1 of 1 | 90 | over a mile |
| reggio | from_sea | 28.3 | 38 06.51 N 15 38.33 E | 1 of 1 | over a mile | 90 |
| messina | in | 34.2 | 38 11.75 N 15 33.73 E | 3 of 3 | 10 | 90 |
| messina | to_sea | 34.3 | 38 12.44 N 15 33.91 E | 1 of 3 | 10 | 300 |
| messina | from_sea | 34.3 | 38 12.44 N 15 33.91 E | 3 of 3 | 300 | 10 |

## The rest: 177

Not knife edges. 25 of them still hold less at the datum than a frigate draws.

| Port | Track | Least water, m | Where | Leg | To larboard, m | To starboard, m |
|---|---|---|---|---|---|---|
| agadir | from_sea | 6.1 | 30 24.41 N 9 38.52 W | 2 of 2 | 320 | over a mile |
| agadir | to_sea | 6.1 | 30 24.41 N 9 38.52 W | 1 of 2 | over a mile | 320 |
| alderney | from_sea | 13.2 | 49 43.75 N 2 11.51 W | 1 of 1 | 240 | 140 |
| alderney | to_sea | 13.2 | 49 43.75 N 2 11.51 W | 1 of 1 | 140 | 240 |
| alfaques | from_sea | 3.4 | 40 36.10 N 0 39.84 E | 3 of 3 | 1450 | 500 |
| alfaques | in | 5.5 | 40 36.34 N 0 41.71 E | 1 of 1 | 700 | 950 |
| alfaques | to_sea | 3.4 | 40 36.10 N 0 39.84 E | 1 of 3 | 500 | 1450 |
| alghero | from_sea | 17.2 | 40 34.44 N 8 17.58 E | 1 of 1 | 950 | over a mile |
| augusta | from_sea | 11.0 | 37 13.39 N 15 12.45 E | 2 of 2 | 600 | 170 |
| augusta | to_sea | 11.0 | 37 13.39 N 15 12.45 E | 1 of 2 | 170 | 600 |
| barcelona | from_sea | 35.5 | 41 21.60 N 2 11.76 E | 1 of 1 | 950 | over a mile |
| barcelona | to_sea | 35.5 | 41 21.60 N 2 11.76 E | 1 of 1 | over a mile | 950 |
| bastia | from_sea | 36.4 | 42 41.91 N 9 27.48 E | 1 of 1 | over a mile | 1000 |
| bastia | to_sea | 36.4 | 42 41.91 N 9 27.48 E | 1 of 1 | 1000 | over a mile |
| bizerta | from_sea | 15.6 | 37 16.90 N 9 54.46 E | 2 of 2 | over a mile | 750 |
| bizerta | to_sea | 15.6 | 37 16.90 N 9 54.46 E | 1 of 2 | 750 | over a mile |
| bona | from_sea | 12.8 | 36 56.84 N 7 47.41 E | 2 of 2 | over a mile | 300 |
| bona | to_sea | 12.8 | 36 56.84 N 7 47.41 E | 1 of 2 | 300 | over a mile |
| bougie | from_sea | 12.7 | 36 45.05 N 5 06.47 E | 3 of 3 | 450 | 550 |
| bougie | to_sea | 12.7 | 36 45.05 N 5 06.47 E | 1 of 3 | 550 | 450 |
| boulogne | from_sea | 11.2 | 50 44.02 N 1 33.74 E | 1 of 1 | over a mile | 600 |
| boulogne | to_sea | 11.2 | 50 44.02 N 1 33.74 E | 1 of 1 | 600 | over a mile |
| brest | from_sea | 9.2 | 48 20.51 N 4 41.60 W | 4 of 4 | 180 | over a mile |
| brest | in | 9.2 | 48 20.51 N 4 41.60 W | 1 of 8 | 360 | 380 |
| brest | to_sea | 9.2 | 48 20.51 N 4 41.60 W | 7 of 11 | 380 | 180 |
| cabras | from_sea | 12.2 | 28 29.62 N 13 50.85 W | 2 of 2 | over a mile | 310 |
| cabras | to_sea | 12.2 | 28 29.62 N 13 50.85 W | 1 of 3 | 310 | over a mile |
| cagliari | from_sea | 6.4 | 39 11.62 N 9 06.21 E | 1 of 1 | 220 | 320 |
| cagliari | to_sea | 6.4 | 39 11.62 N 9 06.21 E | 1 of 1 | 320 | 220 |
| calais | from_sea | 1.7 | 50 58.83 N 1 49.46 E | 1 of 1 | over a mile | 250 |
| calais | to_sea | 1.7 | 50 58.82 N 1 49.48 E | 1 of 1 | 250 | over a mile |
| carloforte | from_sea | 10.3 | 39 07.47 N 8 19.91 E | 2 of 2 | 1100 | 1250 |
| carloforte | to_sea | 10.3 | 39 07.47 N 8 19.91 E | 1 of 2 | 1250 | 1100 |
| catania | from_sea | 22.6 | 37 29.70 N 15 06.30 E | 1 of 1 | over a mile | over a mile |
| catania | to_sea | 22.6 | 37 29.70 N 15 06.30 E | 1 of 1 | over a mile | over a mile |
| civita-vecchia | from_sea | 22.1 | 42 05.28 N 11 46.80 E | 1 of 1 | over a mile | over a mile |
| collo | from_sea | 22.0 | 36 59.58 N 6 35.23 E | 2 of 2 | over a mile | 450 |
| collo | to_sea | 22.0 | 36 59.58 N 6 35.23 E | 1 of 2 | 450 | over a mile |
| dartmouth | from_sea | 7.2 | 50 19.97 N 3 32.18 W | 1 of 1 | over a mile | 110 |
| dartmouth | in | 7.5 | 50 20.08 N 3 33.22 W | 1 of 9 | 110 | 110 |
| dartmouth | to_sea | 7.2 | 50 19.97 N 3 32.18 W | 9 of 9 | 110 | 110 |
| djidjelli | from_sea | 9.0 | 36 49.90 N 5 46.56 E | 2 of 2 | 140 | 150 |
| djidjelli | to_sea | 9.0 | 36 49.90 N 5 46.56 E | 1 of 2 | 150 | 140 |
| dover | from_sea | 7.3 | 51 06.75 N 1 19.38 E | 1 of 1 | over a mile | 150 |
| dover | to_sea | 7.3 | 51 06.75 N 1 19.38 E | 1 of 1 | 150 | over a mile |
| downs | from_sea | 13.4 | 51 12.84 N 1 26.66 E | 2 of 2 | 1350 | 1800 |
| downs | in | 4.1 | 51 15.90 N 1 24.90 E | 1 of 1 | 1350 | 800 |
| downs | to_sea | 13.4 | 51 12.85 N 1 26.66 E | 1 of 2 | 1800 | 1350 |
| dunkirk | from_sea | 2.5 | 51 04.09 N 2 14.54 E | 1 of 2 | 550 | 330 |
| dunkirk | to_sea | 2.5 | 51 04.09 N 2 14.54 E | 2 of 2 | 330 | 550 |
| falmouth | from_sea | 15.0 | 50 07.98 N 5 02.10 W | 2 of 2 | over a mile | 1800 |
| falmouth | in | 6.5 | 50 09.32 N 5 02.08 W | 1 of 1 | 450 | 120 |
| falmouth | to_sea | 15.0 | 50 07.98 N 5 02.10 W | 1 of 2 | 1800 | over a mile |
| favignana | from_sea | 29.3 | 37 58.20 N 12 19.80 E | 1 of 3 | 1550 | 1200 |
| favignana | in | 29.3 | 37 58.20 N 12 19.80 E | 1 of 1 | over a mile | 1550 |
| favignana | to_sea | 29.3 | 37 58.20 N 12 19.80 E | 1 of 2 | 1200 | over a mile |
| gaeta | from_sea | 17.5 | 41 12.93 N 13 35.60 E | 1 of 1 | 140 | over a mile |
| genoa | from_sea | 47.7 | 44 23.28 N 8 54.90 E | 1 of 1 | over a mile | 1650 |
| genoa | to_sea | 47.7 | 44 23.28 N 8 54.90 E | 1 of 1 | 1650 | over a mile |
| girgenti | from_sea | 9.9 | 37 16.35 N 13 31.47 E | 1 of 1 | over a mile | over a mile |
| girgenti | to_sea | 9.9 | 37 16.35 N 13 31.47 E | 1 of 1 | over a mile | over a mile |
| gulf-of-palmas | from_sea | 14.1 | 39 00.30 N 8 31.80 E | 2 of 2 | over a mile | over a mile |
| gulf-of-palmas | to_sea | 14.1 | 39 00.30 N 8 31.80 E | 1 of 2 | over a mile | over a mile |
| hyeres | in | 13.8 | 43 01.03 N 6 12.26 E | 1 of 1 | over a mile | 950 |
| la-calle | from_sea | 19.0 | 36 58.13 N 8 24.63 E | 2 of 2 | over a mile | 750 |
| la-calle | to_sea | 19.0 | 36 58.13 N 8 24.63 E | 1 of 2 | 750 | over a mile |
| la-goletta | from_sea | 4.4 | 36 51.71 N 10 21.70 E | 2 of 2 | over a mile | 320 |
| la-goletta | to_sea | 4.4 | 36 51.71 N 10 21.70 E | 1 of 2 | 320 | over a mile |
| lampedusa | from_sea | 44.5 | 35 29.16 N 12 35.76 E | 1 of 1 | over a mile | over a mile |
| lampedusa | in | 10.4 | 35 29.67 N 12 36.20 E | 2 of 2 | 260 | over a mile |
| lampedusa | to_sea | 10.4 | 35 29.67 N 12 36.20 E | 1 of 3 | over a mile | 260 |
| las-palmas | from_sea | 13.2 | 28 08.70 N 15 24.88 W | 2 of 2 | over a mile | 150 |
| las-palmas | to_sea | 13.2 | 28 08.70 N 15 24.88 W | 1 of 3 | 150 | over a mile |
| le-havre | from_sea | 3.8 | 49 30.37 N 0 03.22 E | 3 of 4 | 390 | 500 |
| le-havre | in | 3.9 | 49 29.96 N 0 02.96 E | 1 of 1 | 500 | over a mile |
| le-havre | to_sea | 3.8 | 49 30.33 N 0 03.28 E | 1 of 3 | over a mile | 390 |
| leghorn | from_sea | 3.4 | 43 34.40 N 10 13.46 E | 1 of 1 | over a mile | over a mile |
| leghorn | to_sea | 3.4 | 43 34.40 N 10 13.47 E | 1 of 1 | over a mile | over a mile |
| licata | from_sea | 13.8 | 37 05.05 N 13 55.03 E | 1 of 1 | over a mile | over a mile |
| licata | to_sea | 13.8 | 37 05.05 N 13 55.03 E | 1 of 1 | over a mile | over a mile |
| lipari | from_sea | 22.1 | 38 28.12 N 14 57.53 E | 1 of 1 | 1200 | 1050 |
| lipari | to_sea | 22.1 | 38 28.12 N 14 57.53 E | 1 of 1 | 1050 | 1200 |
| lisbon | from_sea | 10.5 | 38 41.14 N 9 25.01 W | 1 of 1 | 230 | over a mile |
| maddalena | from_sea | 5.9 | 41 12.43 N 9 23.20 E | 1 of 1 | 140 | 250 |
| maddalena | to_sea | 5.2 | 41 12.44 N 9 23.13 E | 1 of 1 | 260 | 140 |
| marsala | from_sea | 21.1 | 37 46.44 N 12 24.48 E | 1 of 1 | over a mile | over a mile |
| marsala | to_sea | 21.1 | 37 46.44 N 12 24.48 E | 1 of 1 | over a mile | over a mile |
| marsaxlokk | from_sea | 15.8 | 35 49.79 N 14 33.15 E | 2 of 2 | 360 | 180 |
| marsaxlokk | to_sea | 15.8 | 35 49.79 N 14 33.15 E | 1 of 2 | 180 | 360 |
| milazzo | from_sea | 44.0 | 38 13.22 N 15 15.04 E | 2 of 2 | 1500 | 700 |
| milazzo | to_sea | 44.0 | 38 13.22 N 15 15.04 E | 1 of 2 | 700 | 1500 |
| mogador | from_sea | 30.8 | 31 39.08 N 9 46.51 W | 1 of 1 | 1350 | over a mile |
| mogador | to_sea | 30.8 | 31 39.08 N 9 46.51 W | 1 of 1 | over a mile | 1350 |
| morlaix | from_sea | 12.2 | 48 42.00 N 3 52.80 W | 1 of 1 | 1500 | 1450 |
| naples | from_sea | 29.3 | 40 49.67 N 14 15.80 E | 1 of 1 | 800 | over a mile |
| naples | to_sea | 29.3 | 40 49.67 N 14 15.80 E | 1 of 1 | over a mile | 800 |
| oporto | from_sea | 17.4 | 41 09.00 N 8 42.00 W | 1 of 1 | over a mile | over a mile |
| oporto | to_sea | 6.7 | 41 08.53 N 8 40.71 W | 1 of 2 | over a mile | 190 |
| oristano | from_sea | 14.1 | 39 46.50 N 8 29.10 E | 2 of 2 | over a mile | 950 |
| oristano | to_sea | 14.1 | 39 46.50 N 8 29.10 E | 1 of 2 | 950 | over a mile |
| orotava | from_sea | 144.7 | 28 25.50 N 16 33.60 W | 1 of 1 | over a mile | over a mile |
| orotava | to_sea | 144.7 | 28 25.50 N 16 33.60 W | 1 of 2 | over a mile | over a mile |
| paimboeuf | from_sea | 2.0 | 47 13.52 N 2 15.77 W | 1 of 2 | 150 | 220 |
| palma | from_sea | 20.8 | 39 31.80 N 2 37.80 E | 1 of 1 | over a mile | over a mile |
| pantelleria | from_sea | 48.6 | 36 50.54 N 11 55.58 E | 1 of 1 | over a mile | over a mile |
| pantelleria | to_sea | 48.6 | 36 50.54 N 11 55.58 E | 1 of 1 | over a mile | over a mile |
| poole | from_sea | 3.7 | 50 38.65 N 1 55.16 W | 1 of 1 | 120 | over a mile |
| port-mahon | from_sea | 36.6 | 39 51.82 N 4 19.72 E | 1 of 1 | over a mile | 1050 |
| port-mahon | to_sea | 13.8 | 39 52.15 N 4 18.54 E | 3 of 4 | 280 | 120 |
| porto-farina | from_sea | 9.8 | 37 08.81 N 10 15.00 E | 2 of 2 | over a mile | 1550 |
| porto-farina | to_sea | 9.8 | 37 08.81 N 10 15.00 E | 1 of 2 | 1550 | over a mile |
| porto-ferrajo | from_sea | 8.4 | 42 48.87 N 10 19.53 E | 1 of 1 | over a mile | 170 |
| porto-ferrajo | to_sea | 8.4 | 42 48.87 N 10 19.53 E | 1 of 1 | 170 | over a mile |
| porto-palo | from_sea | 14.2 | 36 39.96 N 15 07.41 E | 2 of 2 | over a mile | 170 |
| porto-palo | to_sea | 14.2 | 36 39.96 N 15 07.41 E | 1 of 2 | 170 | over a mile |
| portsmouth | from_sea | 2.8 | 50 44.17 N 1 05.95 W | 4 of 4 | 1050 | 260 |
| portsmouth | in | 2.8 | 50 44.17 N 1 05.95 W | 1 of 1 | 260 | over a mile |
| portsmouth | to_sea | 7.5 | 50 42.06 N 1 03.56 W | 3 of 3 | 950 | 700 |
| rabat | from_sea | 25.8 | 34 02.70 N 6 51.60 W | 1 of 1 | over a mile | 1250 |
| rabat | to_sea | 25.8 | 34 02.70 N 6 51.60 W | 1 of 1 | 1250 | over a mile |
| rochefort | from_sea | 12.4 | 46 02.78 N 1 15.68 W | 1 of 1 | over a mile | 900 |
| rochefort | in | 2.0 | 45 59.99 N 1 09.32 W | 4 of 5 | 260 | 1250 |
| rochefort | to_sea | 2.0 | 45 59.98 N 1 09.33 W | 1 of 5 | 1250 | 280 |
| roscoff | western | 3.6 | 48 44.14 N 4 01.21 W | 1 of 1 | 150 | 240 |
| safi | from_sea | 23.5 | 32 19.06 N 9 17.38 W | 1 of 1 | 650 | over a mile |
| safi | to_sea | 23.5 | 32 19.06 N 9 17.38 W | 1 of 1 | over a mile | 650 |
| san-fiorenzo | from_sea | 12.6 | 42 41.25 N 9 17.40 E | 2 of 3 | 550 | 550 |
| san-fiorenzo | in | 12.6 | 42 41.25 N 9 17.40 E | 1 of 1 | over a mile | 550 |
| san-fiorenzo | to_sea | 12.6 | 42 41.25 N 9 17.40 E | 1 of 2 | 550 | over a mile |
| san-sebastian-de-la-gomera | from_sea | 20.6 | 28 05.26 N 17 06.32 W | 2 of 2 | over a mile | 120 |
| san-sebastian-de-la-gomera | to_sea | 20.6 | 28 05.26 N 17 06.32 W | 1 of 3 | 120 | over a mile |
| santa-cruz-de-la-palma | from_sea | 29.7 | 28 41.04 N 17 45.43 W | 1 of 1 | over a mile | 1850 |
| santa-cruz-de-la-palma | to_sea | 29.7 | 28 41.04 N 17 45.43 W | 1 of 2 | 1850 | over a mile |
| santa-cruz-de-tenerife | from_sea | 55.6 | 28 28.42 N 16 14.03 W | 5 of 5 | 310 | 950 |
| santa-cruz-de-tenerife | to_sea | 55.6 | 28 28.42 N 16 14.03 W | 1 of 6 | 950 | 310 |
| santander | from_sea | 9.0 | 43 28.76 N 3 46.52 W | 1 of 1 | over a mile | 130 |
| sciacca | from_sea | 18.0 | 37 29.51 N 13 04.80 E | 1 of 1 | over a mile | over a mile |
| sciacca | to_sea | 18.0 | 37 29.52 N 13 04.80 E | 1 of 1 | over a mile | over a mile |
| scilla | from_sea | 21.8 | 38 15.28 N 15 42.62 E | 1 of 1 | over a mile | 750 |
| scilla | to_sea | 21.8 | 38 15.28 N 15 42.62 E | 1 of 1 | 750 | over a mile |
| setubal | from_sea | 7.0 | 38 26.40 N 9 06.18 W | 1 of 1 | 550 | 290 |
| st-helier | from_sea | 7.0 | 49 09.92 N 2 08.80 W | 1 of 2 | 450 | 1550 |
| st-helier | in | 8.9 | 49 09.85 N 2 08.64 W | 1 of 1 | 1550 | 1150 |
| st-helier | to_sea | 7.0 | 49 09.92 N 2 08.80 W | 1 of 1 | over a mile | 450 |
| st-malo | from_sea | 7.5 | 48 39.36 N 2 16.52 W | 1 of 1 | over a mile | 800 |
| st-malo | in | 5.8 | 48 39.44 N 2 16.08 W | 1 of 5 | 150 | 160 |
| st-malo | to_sea | 6.2 | 48 40.35 N 2 06.03 W | 2 of 4 | 150 | 140 |
| st-pauls-bay | from_sea | 16.6 | 35 57.26 N 14 24.11 E | 1 of 1 | 550 | 130 |
| st-pauls-bay | to_sea | 16.6 | 35 57.26 N 14 24.11 E | 1 of 1 | 130 | 550 |
| st-peter-port | from_sea | 4.0 | 49 29.28 N 2 29.34 W | 2 of 3 | 850 | 110 |
| st-peter-port | in | 8.8 | 49 27.97 N 2 30.64 W | 1 of 1 | 1400 | 300 |
| st-peter-port | to_sea | 4.0 | 49 29.28 N 2 29.34 W | 2 of 3 | 110 | 850 |
| stora | from_sea | 3.6 | 36 54.85 N 6 53.76 E | 2 of 2 | over a mile | 240 |
| stora | to_sea | 3.6 | 36 54.85 N 6 53.76 E | 1 of 2 | 240 | over a mile |
| syracuse | from_sea | 46.5 | 37 03.00 N 15 18.50 E | 1 of 2 | 800 | 800 |
| syracuse | in | 5.0 | 37 02.83 N 15 17.59 E | 2 of 3 | 390 | 180 |
| syracuse | to_sea | 5.0 | 37 02.83 N 15 17.59 E | 2 of 4 | 180 | 390 |
| tabarka | from_sea | 13.2 | 36 57.66 N 8 46.48 E | 2 of 2 | 1050 | 330 |
| tabarka | to_sea | 13.2 | 36 57.66 N 8 46.48 E | 1 of 2 | 330 | 1050 |
| tarragona | from_sea | 25.0 | 41 05.70 N 1 15.00 E | 1 of 1 | over a mile | over a mile |
| tarragona | to_sea | 25.0 | 41 05.70 N 1 15.00 E | 1 of 1 | over a mile | over a mile |
| terranova | from_sea | 9.9 | 37 02.32 N 14 14.65 E | 1 of 1 | over a mile | 450 |
| terranova | to_sea | 9.9 | 37 02.33 N 14 14.65 E | 1 of 1 | 450 | over a mile |
| torbay | from_sea | 10.2 | 50 24.75 N 3 29.78 W | 2 of 2 | 750 | over a mile |
| torbay | in | 10.2 | 50 24.75 N 3 29.78 W | 1 of 1 | over a mile | over a mile |
| torbay | to_sea | 10.7 | 50 24.60 N 3 29.70 W | 1 of 1 | over a mile | 750 |
| toulon | from_sea | 13.6 | 43 05.61 N 5 55.98 E | 1 of 1 | 130 | over a mile |
| trapani | from_sea | 15.6 | 38 00.21 N 12 29.47 E | 4 of 4 | 600 | 550 |
| trapani | in | 15.6 | 38 00.21 N 12 29.47 E | 1 of 1 | 850 | 600 |
| trapani | to_sea | 15.9 | 38 00.38 N 12 29.81 E | 1 of 3 | 550 | 600 |
| valletta | from_sea | 36.9 | 35 54.21 N 14 31.80 E | 1 of 1 | 1100 | over a mile |
| valletta | in | 12.0 | 35 53.80 N 14 31.38 E | 1 of 1 | 340 | 170 |
| valletta | to_sea | 36.9 | 35 54.21 N 14 31.80 E | 1 of 1 | 1150 | 1100 |
| villefranche | from_sea | 15.6 | 43 41.97 N 7 18.92 E | 1 of 1 | 150 | 270 |
| weymouth | from_sea | 6.9 | 50 35.87 N 2 26.20 W | 3 of 3 | 110 | over a mile |
| weymouth | in | 6.9 | 50 35.87 N 2 26.20 W | 1 of 1 | over a mile | 110 |
| weymouth | to_sea | 12.6 | 50 34.80 N 2 26.16 W | 1 of 2 | over a mile | 850 |
