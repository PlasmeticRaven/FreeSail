# Package 134's kit

For whoever takes this work on, or this session on a new machine. Nothing here is part of the game, and nothing here is named. Every commit carries `[skip ci]`.

The scripts only read a tree and print, or write a result beside themselves. They expect a scratch directory at `/scratch` with a Python environment in `/scratch/venv311`, and are run **from the root of the tree to be tried** (`cd <tree>; python /scratch/<script>`). Many are first tries kept for their method; the ones worth knowing are below.

## Observers

| Script | What it does |
|---|---|
| `e315.py OUT SCENARIO HOURS plain` | Sails a shipped scenario with no orders and writes a digest and every ship's place each hour, groundings, and each time a far ship sleeps or wakes. Old beside new: run it in two trees and compare every field but `wall`. |
| `e341.py` | The same, with a watch on every port asked for by name (`find341.py`). |
| `reach330.py`, `rule330.py` | What the reach of a rock says to a ship, by the old rule and the new. |
| `win313.py SHIP HOUR WIND FROM TO` | The whole log of a stretch of the St Malo case, with way, heading, water under her and the work in hand. |
| `e330.py OUT SCENARIO HOURS` | The reach's day: every hull that passes over a danger's own ground at any water, with the least distance and the water over it, every grounding, and the digest and places each hour. |
| `out344.py`, `ports344.sh` | A schooner sailed out of a port's berth. |

`days/w1_*.json` are the 49 shipped scenarios for a day at bb4a20b8 (faults 282 and 315). `days/g6_*.json` are 35 of them with the planner's guards at c19868ac.

## Counts by geometry, no ship sailed

`marks344b.py` (a port's marks out), `road312.py` (outer roads against the reach of the anchorage), `ways330c.py` (ports' ways over a danger), `berths330.py`, `roads344.py`, `audit330.py` (which dangers a lead cast at intervals would tell of; the roads farthest from their anchorage), `pilot330.py` (where each port's pilot lays her off a danger, by three rules).

## Trials

`malo313.py SHIP HOUR WIND [SEED] [HOURS]` (the chart reader's St Malo case), `wait312.py` (a captain waiting in an outer road), `say330.py` (what is said of a rock at half a cable, a quarter, and its edge), `cutter330.py` (the owner's cutter at the Blackstone), `mut344.py` and `mut344c.py` (each part of 62ccd1fd taken out in turn), `play313.py SHIP "order;order" [MIN] [KN]` (what a player reads of orders given together), `scene350.py [SECONDS]` (an errand given while she comes to an anchor), `names341.py` (every name of a scenario asked of the old finder and the new), `holds313.py` (the ship's own work, scripted or by steps), `beacons.py` (each beacon and the danger nearest it).

## Half-done work, as patches

Each name ends with the commit it applies to.

| Patch | State |
|---|---|
| `fault330_and_354_reach_c1c9e62d.patch` | The reach of a rock, built with its tests, and a beacon on a rock seen no farther than the rock. Not run whole; not named. |
| `fault313_anchor_first_0ff0e0e1.patch` | The order to anchor goes before the casts and the bracing, with its tests. Its pins are being measured; not named. |
| `pilot_berth_and_fault347_on_the_reach.patch` | The pilot passes a danger at half a cable from where it would strike; he says which tide serves to go out. Goes on top of the patch above. Not named. |
| `fault312_trial_58e508f7.patch` | A captain waits in an outer road for the tide. A trial, for the design page. |
| `fault287a_7030e9fe.patch` | The captain reads "the line crosses". Sailed worse than without it: 5 of 11 aground against 3. |
| `errands_db92082d.patch` | The errands, waiting for the guards. |

## Drafts

`reports/` holds the reports not yet pushed on their own branches. A word like `@@CHECKS` stands where a figure is still wanted.
