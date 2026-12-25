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
| `heldday.py` | A day of `prize-home` with a made-up model at the prize's captain's station that only stands by: when she is told, and when she strikes. |
| `anch.py`, `read359.py` | From a day's log: who gave each order to anchor, and where. |

`days/w1_*.json` are the 49 shipped scenarios for a day at bb4a20b8 (faults 282 and 315). `days/g6_*.json` are 35 of them with the planner's guards at c19868ac.


## Counts by geometry, no ship sailed

`count359.py`, `count359b.py` (at which ports the depth alone would let go the anchor, and how far short), `twomarks.py` (ports whose road has two marks), `covered2.py` (dangers the tide can cover, by their distance from the coast).

`marks344b.py` (a port's marks out), `road312.py` (outer roads against the reach of the anchorage), `ways330c.py` (ports' ways over a danger), `berths330.py`, `roads344.py`, `audit330.py` (which dangers a lead cast at intervals would tell of; the roads farthest from their anchorage), `pilot330.py` (where each port's pilot lays her off a danger, by three rules).

## Searches

`deadseed.py` (tests that take a seed and do not use it, or write it where nothing reads it), `fidcount.py` (how many ships a day has at each detail).

## Trials

`malo313.py SHIP HOUR WIND [SEED] [HOURS]` (the chart reader's St Malo case), `wait312.py` (a captain waiting in an outer road), `say330.py` (what is said of a rock at half a cable, a quarter, and its edge), `cutter330.py` (the owner's cutter at the Blackstone), `mut344.py` and `mut344c.py` (each part of 62ccd1fd taken out in turn), `play313.py SHIP "order;order" [MIN] [KN]` (what a player reads of orders given together), `scene350.py [SECONDS]` (an errand given while she comes to an anchor), `names341.py` (every name of a scenario asked of the old finder and the new), `holds313.py` (the ship's own work, scripted or by steps), `beacons.py` (each beacon and the danger nearest it).

## Half-done work, as patches

Each name ends with the commit it applies to.

| Patch | State on 25 December |
|---|---|
| `fault312_waits_for_the_tide_on_c1c9e62d.patch` | A captain whom the tide stops in the outer road waits there and weighs when it serves. Built as ruled; its slow truth, the four Brest days and its report are still to do. |
| `faults316_and_364_noon_on_c1de01f6.patch` | Two commits: a run since noon is not run on over a ship's sleep; a ship asleep at noon works her noon then. Tests pass; the count of days is still to do. |
| `fault360_the_books_lead_on_c1c9e62d.patch` | The book's lead begins where the captain's own casts stop: nine ports. Waits for the reach. |
| `pilot_berth_and_fault347_on_bb1a8c82.patch` | Two commits: the pilot passes a danger at half a cable from where it would strike; he says which tide serves to go out. Goes on the reach. |
| `fault287a_7030e9fe.patch` | The captain reads "the line crosses". Sailed worse than without it: 5 of 11 aground against 3. |
| `errands_db92082d.patch` | The errands, waiting for the guards. |

The reach (330, 354) and the anchor before the lead (313) are no longer here: they are on branches of their own, `claude/pkg-134-reach` and `claude/pkg-134-anchor`.

## Drafts

`reports/` holds the reports not yet pushed on their own branches. A word like `@@CHECKS` stands where a figure is still wanted.
