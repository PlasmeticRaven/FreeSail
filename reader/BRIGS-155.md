# The 155 brigs bound into a port they lie near

22 December 2026. The reader's list for package 134's builder: the measure in `VERDICT.md`, Part 2. OBSERVED, every row. Trunk: 9caeb414. Guards: c0d051d3, as on the joint stage 38f43665 (the prize's hash is there too).

**How drawn and sailed.** Each is a far merchant brig of Britain, alone on the sea, the business off, in the world of the scenario named (its own seed and start), told `bound for <the port>` by `brain.set_intent` whether or not the order was refused. The wind is steady at 14 knots, from the degree given. Twelve hours, a minute at a time. The places and winds are drawn by Python's `random.Random(77)`, afresh for each scenario, the ports in the order of their ids; five to a port in `prize-home`, four in the others. The script is at the end and draws the same ships again exactly; the places in the table are rounded to a tenth of a minute, the winds to a degree.

**Came in** is the minute she was in port, at anchor, or on her plan's anchor leg within three miles of the anchorage. **Over** is the minutes over ground the chart has dry. **Off** is miles from the outer road, at the start and, with the guards, at the end. A dash: not in after twelve hours.

In port: trunk 127 of 155, guards 115. Stopped by the guards: 12.

| No. | Scenario | Port | Place | Off, start | Wind from | Trunk: came in | Trunk: over | Guards: order | Guards: came in | Guards: over | Guards: off, end | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | agincourt-sound | ajaccio | 41 50.0 N 8 42.1 E | 5.7 | 52 | 173 | 40 | done | 173 | 40 | 0.1 |  |
| 2 | agincourt-sound | ajaccio | 41 51.9 N 8 39.8 E | 5.0 | 306 | 45 | 0 | done | 45 | 0 | 0.1 |  |
| 3 | agincourt-sound | ajaccio | 41 51.0 N 8 42.5 E | 4.6 | 254 | 100 | 0 | done | 100 | 0 | 0.1 |  |
| 4 | agincourt-sound | ajaccio | 41 54.9 N 8 36.1 E | 6.5 | 306 | 111 | 0 | done | 111 | 0 | 0.1 |  |
| 5 | agincourt-sound | hyeres | 43 04.8 N 6 15.9 E | 4.8 | 29 | 17 | 0 | done | 17 | 0 | 4.8 |  |
| 6 | agincourt-sound | hyeres | 42 54.6 N 6 15.3 E | 6.7 | 199 | 146 | 2 | done | 146 | 2 | 4.7 |  |
| 7 | agincourt-sound | hyeres | 42 54.6 N 6 13.8 E | 6.4 | 277 | 151 | 10 | done | 151 | 10 | 4.7 |  |
| 8 | agincourt-sound | hyeres | 42 55.2 N 6 19.2 E | 7.7 | 13 | 363 | 38 | done | 363 | 38 | 4.7 |  |
| 9 | agincourt-sound | maddalena | 41 18.7 N 9 19.3 E | 7.5 | 270 | 296 | 1 | refused | - | 0 | 16.6 | **stopped** |
| 10 | agincourt-sound | maddalena | 41 15.5 N 9 28.2 E | 4.3 | 171 | 224 | 38 | refused | 240 | 33 | 1.6 |  |
| 11 | agincourt-sound | maddalena | 41 19.9 N 9 26.1 E | 7.7 | 84 | 236 | 23 | refused | 246 | 19 | 1.5 |  |
| 12 | agincourt-sound | maddalena | 41 11.5 N 9 33.7 E | 7.0 | 37 | 174 | 49 | refused | - | 0 | 27.6 | **stopped** |
| 13 | agincourt-sound | marseille | 43 15.5 N 5 17.4 E | 3.8 | 99 | 95 | 4 | done | 95 | 4 | 0.1 |  |
| 14 | agincourt-sound | marseille | 43 15.3 N 5 12.7 E | 6.7 | 60 | 269 | 0 | done | 269 | 0 | 0.1 |  |
| 15 | agincourt-sound | marseille | 43 19.2 N 5 14.1 E | 5.1 | 182 | 231 | 7 | done | 231 | 7 | 0.1 |  |
| 16 | agincourt-sound | marseille | 43 18.1 N 5 13.6 E | 5.4 | 254 | 109 | 3 | done | 109 | 3 | 0.1 |  |
| 17 | agincourt-sound | san-fiorenzo | 42 49.2 N 9 17.2 E | 6.3 | 211 | 222 | 0 | done | 222 | 0 | 1.9 |  |
| 18 | agincourt-sound | san-fiorenzo | 42 49.2 N 9 18.5 E | 6.5 | 54 | 92 | 0 | done | 92 | 0 | 1.9 |  |
| 19 | agincourt-sound | san-fiorenzo | 42 44.8 N 9 17.2 E | 2.0 | 11 | 81 | 0 | done | 81 | 0 | 1.9 |  |
| 20 | agincourt-sound | san-fiorenzo | 42 45.4 N 9 07.2 E | 6.9 | 337 | 120 | 0 | done | 120 | 0 | 1.9 |  |
| 21 | agincourt-sound | toulon | 43 01.0 N 5 48.9 E | 6.9 | 195 | 138 | 1 | done | 138 | 1 | 1.1 |  |
| 22 | agincourt-sound | toulon | 43 01.1 N 6 01.3 E | 6.0 | 200 | 74 | 0 | done | 74 | 0 | 1.2 |  |
| 23 | agincourt-sound | toulon | 42 59.6 N 5 48.8 E | 8.0 | 110 | 445 | 22 | done | 445 | 22 | 1.1 |  |
| 24 | agincourt-sound | toulon | 43 01.0 N 5 54.9 E | 4.7 | 109 | 235 | 0 | done | 235 | 0 | 1.1 |  |
| 25 | biscay-south | corunna | 43 22.7 N 8 28.6 W | 4.0 | 87 | 225 | 0 | done | 225 | 0 | 0.1 |  |
| 26 | biscay-south | corunna | 43 29.2 N 8 21.5 W | 7.7 | 62 | 76 | 0 | done | 76 | 0 | 0.1 |  |
| 27 | biscay-south | corunna | 43 23.5 N 8 29.8 W | 5.0 | 301 | 94 | 0 | done | 94 | 0 | 0.1 |  |
| 28 | biscay-south | corunna | 43 22.5 N 8 30.4 W | 5.2 | 74 | 286 | 12 | done | 286 | 12 | 0.1 |  |
| 29 | biscay-south | vigo | 42 14.3 N 8 50.4 W | 2.5 | 72 | 280 | 24 | done | 280 | 24 | 7.0 |  |
| 30 | biscay-south | vigo | 42 09.1 N 8 55.8 W | 4.6 | 254 | 206 | 21 | refused | 263 | 0 | 7.0 |  |
| 31 | biscay-south | vigo | 42 13.0 N 9 02.2 W | 6.5 | 306 | 172 | 0 | done | 172 | 0 | 7.0 |  |
| 32 | biscay-south | vigo | 42 14.5 N 9 00.4 W | 5.2 | 38 | 399 | 82 | done | 399 | 82 | 7.0 |  |
| 33 | bona | algiers | 36 48.6 N 3 04.8 E | 2.7 | 171 | 72 | 0 | done | 72 | 0 | 1.0 |  |
| 34 | bona | algiers | 36 55.0 N 3 09.5 E | 7.7 | 62 | 92 | 0 | done | 92 | 0 | 1.0 |  |
| 35 | bona | algiers | 36 49.4 N 3 02.0 E | 5.0 | 301 | 68 | 0 | done | 68 | 0 | 1.0 |  |
| 36 | bona | algiers | 36 49.0 N 3 12.3 E | 3.9 | 31 | 162 | 0 | done | 162 | 0 | 1.0 |  |
| 37 | bona | bona | 36 57.7 N 7 50.3 E | 2.5 | 72 | 314 | 0 | done | 314 | 0 | 0.1 |  |
| 38 | bona | bona | 37 03.1 N 7 51.5 E | 7.0 | 354 | 511 | 0 | done | 511 | 0 | 0.1 |  |
| 39 | bona | bona | 37 00.8 N 7 50.8 E | 4.8 | 29 | 529 | 0 | done | 529 | 0 | 0.1 |  |
| 40 | bona | bona | 37 02.3 N 7 54.0 E | 7.6 | 20 | 468 | 0 | done | 468 | 0 | 0.1 |  |
| 41 | bona | bougie | 36 50.2 N 5 04.0 E | 5.2 | 79 | - | 0 | done | - | 0 | 0.9 |  |
| 42 | bona | bougie | 36 43.1 N 5 06.2 E | 2.2 | 129 | 589 | 0 | done | 589 | 0 | 0.1 |  |
| 43 | bona | bougie | 36 48.1 N 5 05.9 E | 2.7 | 355 | - | 0 | done | - | 0 | 23.9 |  |
| 44 | bona | bougie | 36 50.4 N 5 01.8 E | 6.1 | 20 | - | 0 | done | - | 0 | 27.9 |  |
| 45 | bona | la-calle | 37 01.1 N 8 21.0 E | 7.5 | 270 | 422 | 0 | done | 422 | 0 | 0.1 |  |
| 46 | bona | la-calle | 36 57.1 N 8 26.0 E | 2.5 | 333 | - | 0 | done | - | 0 | 25.2 |  |
| 47 | bona | la-calle | 36 57.9 N 8 29.4 E | 4.3 | 171 | - | 0 | done | - | 0 | 9.5 |  |
| 48 | bona | la-calle | 36 56.7 N 8 23.5 E | 2.8 | 94 | 614 | 0 | done | 614 | 0 | 0.1 |  |
| 49 | bona | port-mahon | 39 59.3 N 4 20.6 E | 7.7 | 84 | 135 | 0 | done | 135 | 0 | 2.4 |  |
| 50 | bona | port-mahon | 39 47.3 N 4 19.0 E | 4.3 | 353 | 337 | 20 | done | 337 | 20 | 2.4 |  |
| 51 | bona | port-mahon | 39 50.8 N 4 28.1 E | 7.0 | 37 | 99 | 0 | done | 99 | 0 | 2.4 |  |
| 52 | bona | port-mahon | 39 48.6 N 4 20.2 E | 3.1 | 213 | 310 | 4 | done | 310 | 4 | 2.4 |  |
| 53 | bona | stora | 36 56.0 N 6 54.7 E | 2.1 | 51 | 641 | 0 | done | 641 | 0 | 0.1 |  |
| 54 | bona | stora | 37 00.2 N 6 58.4 E | 7.3 | 184 | 684 | 6 | done | 684 | 6 | 0.1 |  |
| 55 | bona | stora | 36 58.2 N 6 51.9 E | 4.3 | 166 | - | 33 | done | - | 33 | 0.6 |  |
| 56 | bona | stora | 36 56.5 N 7 01.7 E | 7.0 | 154 | 706 | 54 | done | 706 | 54 | 0.1 |  |
| 57 | channel-east | alderney | 49 44.9 N 2 17.5 W | 4.0 | 87 | - | 0 | done | - | 0 | 67.1 |  |
| 58 | channel-east | alderney | 49 44.9 N 2 15.4 W | 2.7 | 171 | 107 | 0 | done | 107 | 0 | 0.1 |  |
| 59 | channel-east | alderney | 49 38.4 N 2 14.8 W | 5.7 | 52 | - | 0 | done | - | 0 | 75.5 |  |
| 60 | channel-east | alderney | 49 40.3 N 2 17.3 W | 5.0 | 306 | - | 0 | done | - | 0 | 52.0 |  |
| 61 | channel-east | dartmouth | 50 21.7 N 3 27.3 W | 3.9 | 31 | 64 | 1 | done | 64 | 1 | 1.1 |  |
| 62 | channel-east | dartmouth | 50 21.0 N 3 29.3 W | 2.5 | 72 | 65 | 0 | done | 65 | 0 | 1.1 |  |
| 63 | channel-east | dartmouth | 50 15.8 N 3 35.6 W | 4.6 | 254 | 320 | 84 | done | 320 | 84 | 1.1 |  |
| 64 | channel-east | dartmouth | 50 26.3 N 3 27.8 W | 7.0 | 354 | 153 | 9 | done | 153 | 9 | 1.1 |  |
| 65 | channel-east | st-helier | 49 08.6 N 2 18.3 W | 6.5 | 306 | 103 | 0 | done | 103 | 0 | 1.0 |  |
| 66 | channel-east | st-helier | 49 10.0 N 2 16.2 W | 5.2 | 38 | 153 | 0 | done | 153 | 0 | 1.1 |  |
| 67 | channel-east | st-helier | 49 02.7 N 2 04.9 W | 6.7 | 199 | 88 | 0 | done | 88 | 0 | 1.0 |  |
| 68 | channel-east | st-helier | 49 14.5 N 2 00.3 W | 7.6 | 20 | 481 | 79 | refused | - | 0 | 13.2 | **stopped** |
| 69 | channel-east | st-peter-port | 49 32.8 N 2 40.4 W | 7.8 | 270 | 461 | 33 | refused | - | 0 | 23.8 | **stopped** |
| 70 | channel-east | st-peter-port | 49 33.4 N 2 33.0 W | 5.2 | 79 | 341 | 22 | refused | - | 0 | 21.5 | **stopped** |
| 71 | channel-east | st-peter-port | 49 22.2 N 2 28.6 W | 6.4 | 277 | 391 | 4 | refused | - | 0 | 16.5 | **stopped** |
| 72 | channel-east | st-peter-port | 49 22.8 N 2 22.5 W | 7.7 | 13 | 382 | 23 | refused | - | 0 | 15.2 | **stopped** |
| 73 | channel-east | torbay | 50 20.6 N 3 29.2 W | 6.2 | 34 | 222 | 39 | done | 222 | 39 | 2.3 |  |
| 74 | channel-east | torbay | 50 25.9 N 3 27.1 W | 2.6 | 304 | 92 | 0 | done | 92 | 0 | 2.3 |  |
| 75 | channel-east | torbay | 50 30.0 N 3 26.4 W | 4.3 | 171 | 235 | 0 | done | 235 | 0 | 2.3 |  |
| 76 | channel-east | torbay | 50 25.9 N 3 19.9 W | 7.0 | 37 | 79 | 0 | done | 79 | 0 | 2.3 |  |
| 77 | channel-east | weymouth | 50 33.8 N 2 30.3 W | 3.8 | 99 | 407 | 0 | done | 407 | 0 | 1.7 |  |
| 78 | channel-east | weymouth | 50 33.6 N 2 35.7 W | 6.7 | 60 | 399 | 0 | done | 399 | 0 | 1.7 |  |
| 79 | channel-east | weymouth | 50 30.3 N 2 25.5 W | 6.2 | 277 | 532 | 4 | done | 532 | 4 | 1.7 |  |
| 80 | channel-east | weymouth | 50 36.4 N 2 14.9 W | 7.2 | 314 | 456 | 6 | done | 456 | 6 | 1.7 |  |
| 81 | morocco | agadir | 30 25.3 N 9 42.1 W | 4.0 | 87 | - | 656 | refused | - | 0 | 53.7 |  |
| 82 | morocco | agadir | 30 25.3 N 9 40.5 W | 2.7 | 171 | - | 676 | refused | - | 0 | 38.6 |  |
| 83 | morocco | agadir | 30 18.8 N 9 40.0 W | 5.7 | 52 | - | 417 | refused | - | 0 | 31.9 |  |
| 84 | morocco | agadir | 30 20.7 N 9 41.9 W | 5.0 | 306 | - | 558 | refused | - | 0 | 16.6 |  |
| 85 | morocco | larache | 35 20.5 N 6 08.2 W | 7.7 | 62 | 61 | 0 | done | 61 | 0 | 0.1 |  |
| 86 | morocco | larache | 35 14.9 N 6 15.6 W | 5.0 | 301 | 67 | 0 | done | 67 | 0 | 0.1 |  |
| 87 | morocco | larache | 35 13.8 N 6 16.2 W | 5.2 | 74 | 268 | 0 | done | 268 | 0 | 0.1 |  |
| 88 | morocco | larache | 35 12.5 N 6 17.8 W | 6.5 | 306 | 72 | 0 | done | 72 | 0 | 0.1 |  |
| 89 | morocco | mazagan | 33 21.0 N 8 28.6 W | 4.8 | 29 | 146 | 0 | done | 146 | 0 | 0.1 |  |
| 90 | morocco | mazagan | 33 18.1 N 8 37.9 W | 5.2 | 38 | 145 | 0 | done | 145 | 0 | 0.1 |  |
| 91 | morocco | mazagan | 33 22.6 N 8 25.5 W | 7.6 | 20 | 129 | 0 | done | 129 | 0 | 0.1 |  |
| 92 | morocco | mazagan | 33 21.4 N 8 39.6 W | 7.8 | 270 | 101 | 0 | done | 101 | 0 | 0.1 |  |
| 93 | morocco | mogador | 31 35.8 N 9 50.0 W | 5.2 | 79 | - | 0 | done | - | 0 | 49.4 |  |
| 94 | morocco | mogador | 31 28.7 N 9 47.9 W | 2.2 | 129 | - | 0 | done | - | 0 | 61.1 |  |
| 95 | morocco | mogador | 31 33.6 N 9 48.2 W | 2.7 | 355 | - | 611 | done | - | 611 | 34.5 |  |
| 96 | morocco | mogador | 31 36.0 N 9 52.0 W | 6.1 | 20 | - | 0 | done | - | 0 | 44.7 |  |
| 97 | morocco | rabat | 34 09.2 N 6 56.2 W | 7.5 | 270 | - | 296 | done | - | 296 | 36.2 |  |
| 98 | morocco | rabat | 34 03.1 N 6 59.5 W | 6.5 | 10 | - | 0 | done | - | 0 | 28.8 |  |
| 99 | morocco | rabat | 34 05.2 N 6 51.4 W | 2.5 | 333 | - | 0 | done | - | 0 | 45.2 |  |
| 100 | morocco | rabat | 34 06.0 N 6 48.2 W | 4.3 | 171 | - | 0 | done | - | 0 | 30.7 |  |
| 101 | morocco | safi | 32 20.3 N 9 18.7 W | 2.8 | 94 | - | 0 | done | - | 0 | 5.9 |  |
| 102 | morocco | safi | 32 18.6 N 9 19.4 W | 2.5 | 59 | 612 | 0 | done | 612 | 0 | 0.1 |  |
| 103 | morocco | safi | 32 14.0 N 9 16.5 W | 4.3 | 353 | - | 0 | done | - | 0 | 13.9 |  |
| 104 | morocco | safi | 32 16.9 N 9 22.9 W | 5.6 | 176 | - | 54 | done | - | 54 | 0.6 |  |
| 105 | morocco | tangier | 35 49.9 N 5 46.3 W | 2.1 | 51 | 36 | 0 | done | 36 | 0 | 0.7 |  |
| 106 | morocco | tangier | 35 54.1 N 5 42.6 W | 7.3 | 184 | 256 | 0 | done | 256 | 0 | 0.7 |  |
| 107 | morocco | tangier | 35 52.1 N 5 49.0 W | 4.3 | 166 | 126 | 0 | done | 126 | 0 | 0.7 |  |
| 108 | morocco | tangier | 35 50.4 N 5 39.3 W | 7.0 | 154 | 172 | 0 | done | 172 | 0 | 0.7 |  |
| 109 | portugal | lisbon | 38 36.2 N 9 27.2 W | 5.7 | 52 | 304 | 27 | done | 304 | 27 | 9.8 |  |
| 110 | portugal | lisbon | 38 38.0 N 9 29.3 W | 5.0 | 306 | 158 | 0 | done | 158 | 0 | 9.6 |  |
| 111 | portugal | lisbon | 38 43.4 N 9 30.6 W | 5.0 | 301 | 343 | 14 | done | 343 | 14 | 9.6 |  |
| 112 | portugal | lisbon | 38 42.4 N 9 31.2 W | 5.2 | 74 | 362 | 29 | done | 362 | 29 | 9.6 |  |
| 113 | portugal | oporto | 41 04.7 N 8 44.3 W | 4.6 | 254 | 89 | 0 | done | 89 | 0 | 1.2 |  |
| 114 | portugal | oporto | 41 08.6 N 8 50.6 W | 6.5 | 306 | 90 | 0 | done | 90 | 0 | 1.2 |  |
| 115 | portugal | oporto | 41 10.0 N 8 48.8 W | 5.2 | 38 | 123 | 1 | done | 123 | 1 | 1.2 |  |
| 116 | portugal | oporto | 41 13.3 N 8 50.7 W | 7.8 | 270 | 107 | 0 | done | 107 | 0 | 1.2 |  |
| 117 | prize-home | brest | 48 15.2 N 4 44.6 W | 5.7 | 52 | 444 | 26 | done | 444 | 26 | 8.1 |  |
| 118 | prize-home | brest | 48 17.1 N 4 47.1 W | 5.0 | 306 | 318 | 0 | done | 318 | 0 | 8.1 |  |
| 119 | prize-home | brest | 48 22.5 N 4 48.6 W | 5.0 | 301 | 332 | 8 | done | 332 | 8 | 8.0 |  |
| 120 | prize-home | brest | 48 21.4 N 4 49.3 W | 5.2 | 74 | - | 23 | refused | - | 101 | 3.5 |  |
| 121 | prize-home | brest | 48 16.2 N 4 44.2 W | 4.6 | 254 | 611 | 0 | done | 611 | 0 | 8.0 |  |
| 122 | prize-home | falmouth | 50 01.7 N 4 58.6 W | 6.7 | 199 | 519 | 2 | done | 519 | 2 | 1.7 |  |
| 123 | prize-home | falmouth | 50 01.6 N 5 00.4 W | 6.4 | 277 | - | 0 | done | - | 0 | 15.2 |  |
| 124 | prize-home | falmouth | 50 02.2 N 4 54.2 W | 7.7 | 13 | - | 0 | done | - | 0 | 1.7 |  |
| 125 | prize-home | falmouth | 50 05.7 N 5 02.0 W | 2.2 | 129 | 454 | 0 | done | 454 | 0 | 1.7 |  |
| 126 | prize-home | falmouth | 50 01.9 N 5 00.4 W | 6.2 | 34 | - | 0 | done | - | 0 | 16.2 |  |
| 127 | prize-home | plymouth | 50 19.2 N 4 08.1 W | 2.6 | 304 | 274 | 0 | done | 274 | 0 | 1.9 |  |
| 128 | prize-home | plymouth | 50 17.9 N 4 13.6 W | 2.4 | 173 | 335 | 0 | done | 335 | 0 | 1.9 |  |
| 129 | prize-home | plymouth | 50 20.4 N 4 22.1 W | 6.5 | 10 | 428 | 0 | done | 428 | 0 | 1.9 |  |
| 130 | prize-home | plymouth | 50 15.7 N 4 11.9 W | 4.3 | 353 | 384 | 2 | done | 384 | 2 | 1.9 |  |
| 131 | prize-home | plymouth | 50 18.7 N 4 20.4 W | 5.6 | 176 | 351 | 0 | done | 351 | 0 | 1.9 |  |
| 132 | the-faro | lipari | 38 29.5 N 14 52.5 E | 4.0 | 87 | 172 | 17 | refused | - | 0 | 12.2 | **stopped** |
| 133 | the-faro | lipari | 38 23.0 N 14 54.8 E | 5.7 | 52 | 234 | 12 | refused | - | 0 | 12.4 | **stopped** |
| 134 | the-faro | lipari | 38 24.8 N 14 52.7 E | 5.0 | 306 | 183 | 12 | refused | - | 0 | 12.3 | **stopped** |
| 135 | the-faro | lipari | 38 35.9 N 14 59.1 E | 7.7 | 62 | 327 | 63 | refused | - | 0 | 33.3 | **stopped** |
| 136 | the-faro | messina | 38 13.3 N 15 36.8 E | 2.5 | 72 | 372 | 27 | done | 372 | 27 | 0.9 |  |
| 137 | the-faro | messina | 38 18.7 N 15 38.0 E | 7.0 | 354 | 91 | 0 | done | 91 | 0 | 0.9 |  |
| 138 | the-faro | messina | 38 06.2 N 15 36.8 E | 6.7 | 199 | 545 | 148 | refused | - | 0 | 4.9 | **stopped** |
| 139 | the-faro | messina | 38 17.9 N 15 40.6 E | 7.6 | 20 | 82 | 0 | done | 82 | 0 | 0.9 |  |
| 140 | the-faro | milazzo | 38 17.3 N 15 06.5 E | 7.8 | 270 | 216 | 0 | done | 216 | 0 | 0.1 |  |
| 141 | the-faro | milazzo | 38 17.9 N 15 12.7 E | 5.2 | 79 | 161 | 0 | done | 161 | 0 | 0.1 |  |
| 142 | the-faro | milazzo | 38 18.1 N 15 10.5 E | 6.1 | 20 | 194 | 0 | done | 194 | 0 | 0.1 |  |
| 143 | the-faro | milazzo | 38 19.5 N 15 10.0 E | 7.5 | 270 | 187 | 0 | done | 187 | 0 | 0.1 |  |
| 144 | the-faro | palermo | 38 10.0 N 13 23.0 E | 2.5 | 333 | 137 | 0 | done | 137 | 0 | 0.6 |  |
| 145 | the-faro | palermo | 38 10.8 N 13 26.4 E | 4.3 | 171 | 123 | 1 | done | 123 | 1 | 0.6 |  |
| 146 | the-faro | palermo | 38 15.2 N 13 24.4 E | 7.7 | 84 | 194 | 1 | done | 194 | 1 | 0.6 |  |
| 147 | the-faro | palermo | 38 09.4 N 13 24.0 E | 2.1 | 51 | 218 | 1 | done | 218 | 1 | 0.6 |  |
| 148 | the-faro | syracuse | 37 09.1 N 15 23.5 E | 7.3 | 184 | 392 | 0 | done | 392 | 0 | 1.1 |  |
| 149 | the-faro | syracuse | 36 56.8 N 15 19.2 E | 6.2 | 277 | 280 | 0 | done | 280 | 0 | 1.1 |  |
| 150 | the-faro | syracuse | 37 05.4 N 15 26.8 E | 7.0 | 154 | 212 | 0 | done | 212 | 0 | 1.1 |  |
| 151 | the-faro | syracuse | 37 02.9 N 15 27.6 E | 7.2 | 314 | 361 | 3 | done | 361 | 3 | 1.1 |  |
| 152 | the-faro | valletta | 35 59.1 N 14 31.8 E | 4.9 | 270 | 207 | 5 | done | 207 | 5 | 1.3 |  |
| 153 | the-faro | valletta | 35 48.4 N 14 37.0 E | 7.2 | 136 | 171 | 0 | done | 171 | 0 | 1.2 |  |
| 154 | the-faro | valletta | 35 53.3 N 14 34.6 E | 2.5 | 243 | 302 | 15 | done | 302 | 15 | 1.2 |  |
| 155 | the-faro | valletta | 35 56.8 N 14 35.9 E | 4.2 | 281 | 160 | 0 | done | 160 | 0 | 1.2 |  |

## The script

`TREE` is a folder holding a copy of the tree. `N` is 5 for `prize-home`, 4 for the rest.

```python
"""inbound.py TREE SCENARIO N : far brigs two to eight miles from a port, bound into it, twelve hours: who comes in?"""
import sys, os, json, math, random, time
tree,scen,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); S="SCRATCH"
os.chdir(f"{S}/{tree}"); sys.path.insert(0, os.getcwd()); sys.dont_write_bytecode=True
import freesail; assert freesail.__file__.startswith(os.getcwd())
from freesail import units
from freesail.world import captains as C
from freesail.world.geo import destination, bearing_and_distance as bd
from freesail.world.ships import vessel_from_spec
from freesail.world.scenarios import load_scenario, make_scenario_world
sf=load_scenario(f"data/scenarios/{scen}.yaml"); sf.scenario.business="off"; sf.scenario.ships=[]; sf.scenario.world_orders=[]
w=make_scenario_world(sf); ch=w.chart; R=random.Random(77); rows=[]; t0=time.time()
for pid in sorted(w.dealings.ports):
    port=w.dealings.ports[pid]; n=tr=0
    while n<N and tr<400:
        tr+=1; q=destination(port.outer_road.position,R.uniform(0,360),R.uniform(2,8)*1852); wf=R.uniform(0,360)
        d=ch.depth_at(q); cd=ch.coast_distance(q)
        if d is None or d<8 or not cd or cd[0]<900: continue
        ly=f"bound for {C.plain_position(q)}"
        try: v=vessel_from_spec(w,dict(description="merchant brig",name=f"I{pid}{n}",nation="britain",goal=ly,position=q,intent=ly),900+n)
        except Exception: continue
        n+=1; own=w.sea_vessels.vessels[:]; v=w.sea_vessels.add(v)
        try: res=w.world_order(f'ship "{v.name}": intent bound for {port.name}',"the probe").data.get("result")
        except Exception as e: res=type(e).__name__
        v.brain.set_intent(f"bound for {port.name}"); w.wind.base_direction=math.radians(wf); w.wind.base_speed=units.knots_to_ms(14)
        tk=w.clock.tick; w.sea_vessels.vessels=[v]; came=None; over=0
        for m in range(720):
            w.clock.tick+=60; v.brain.tick(); v.tick(w,60.0); dd=ch.depth_at(v.position); over+=dd is not None and dd<0
            if v.done or v.brain.state in("in port","at anchor") or (v.plan and v.plan[0][0]=="anchor" and bd(v.position,port.anchorage.position)[1]<3*1852): came=m; break
        rows.append(dict(port=pid,at=C.plain_position(q),off=round(bd(q,port.outer_road.position)[1]/1852,1),wind=round(wf),order=res,came=came,over=over,wants=v.brain._business.get("no_way_round",""),state=v.brain.state,end=round(bd(v.position,port.outer_road.position)[1]/1852,1)))
        w.clock.tick=tk; w.sea_vessels.vessels=own
json.dump(rows,open(f"{S}/out/in-{scen}-{tree}.json","w")); print(scen,tree,len(rows),"came in",sum(r["came"] is not None for r in rows),f"{time.time()-t0:.0f}s")
```
