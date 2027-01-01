# Falmouth's `to_sea` with the mark in the eastern channel: the twelve games, for carried fault 344

**The line, as it would stand in `data/ports/falmouth.yaml`:**

    to_sea: [50 08.54 N 5 01.50 W, falmouth-outer-road, 50 00 N 4 57 W, 49 52 N 5 06 W]

The mark is the one `in` begins with (carried fault 566's small hash, on the trunk): White's leading line, 489 m from the middle of the Black Rock, which is 100 m in
extent, and 366 m from the Lugo rock.

**The setting** (`capout.py OUT WIND HOUR [SHIP]`, the working directory the tree; `OUT` `-` prints, `TALK=1` tells the game):
`data/scenarios/merchant-intent.yaml` with its other ships and its weather taken out: the topsail schooner at 50.1631 N 5.0345 W (Carrick Road), seed 7, her
head to the wind, at the best bower; "bound for Brest"; 12 June 1805 at 05:00 and at 11:00; twelve knots steady from 315, 0, 270, 45, 225 and 90 degrees; no gusts, no shift, no sea.
Four hours are sailed, a minute at a time. **Out:** south of 50 06.0 N. **Aground:** any `ship.aground`; **on the rock:** that line names the Black Rock. No
order is given her but her captain's.

| wind | hour | the trunk 464551463 | the same with the mark in `to_sea` |
|---|---|---|---|
| 0 | 5 | aground at 49 min, on the rock | out at 103 |
| 0 | 11 | out at 101 | out at 123 |
| 45 | 5 | aground at 66 | aground at 63 |
| 45 | 11 | aground at 61 | aground at 67 |
| 90 | 5 | out at 144 | aground at 66 |
| 90 | 11 | aground at 69, on the rock | aground at 59 |
| 225 | 5 | aground at 69 | aground at 45 |
| 225 | 11 | aground at 29 | aground at 29 |
| 270 | 5 | out at 90 | **aground at 46, on the rock** |
| 270 | 11 | out at 86 | **aground at 41, on the rock** |
| 315 | 5 | out at 101 | **aground at 47, on the rock** |
| 315 | 11 | out at 99 | **aground at 42, on the rock** |

The trunk's six are as much worth your eye as the four: with the wind at SW and NE she is ashore in every game on both.
