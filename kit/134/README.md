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


## Gate 8b's days, and the guards by name

| Script | What it does |
|---|---|
| `day8c.py OUT SCENARIO HOURS` | A shipped day with no orders, and each time one of 221, 372, 313, 395, 374 or "gone in" does anything written down. A day with nothing written is a day none of them moved. `D8B.sh` sails all 49. `day8b.py` is the same without 404. |
| `days395.py` | The same for the prize and 395 alone, before 313 and 374. |
| `guards.sh TREE OUT` | The lead's list of tests that read the whole tree (`guards.txt`), by name. Before every naming. |
| `roads374.py LIST`, `roads374.py PORT HULL HOURS [WIND or fair]` | Which marked roads have water beyond a cable within a mile and a half; and a captain who comes there by night. `R374v3.sh` sails the list, old beside new. |
| `F344b.sh` | Falmouth in thirteen winds and fourteen ports in four, with a port's figure and without. |
| `mut395.py`, `mut404.py`, `mut404b.py`, `mut374b.py`, `mut221c.py`, `mutG.py`, `mutS.py`, `mutJ.py` | Each part of a mend taken out in turn. `mut75.py` does it for package 75's three, by the old scene and the new. |
| `brest_probe.py`, `brest_long.py` | A brig asleep at Brest under a paused captain, woken: where he thinks he is, who marks the voyage ended, and what becomes of her when his station is let go. |
| `held404*.py`, `player404.py`, `leader_in.py`, `diss404.py` | A set whose leader is gone, by whoever holds each ship's captain's station. |
| `join80.py`, `awake80.py`, `joinlen.py` | The line by which a ship joins a port's track, from ninety places round Plymouth's road and awake from eight. |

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
| `fault395_on_96c23cc1.patch` | A far ship out of her set is not lost from the sea. Here only until it is pushed on `claude/pkg-134-company395`. |
| `fault374_guard_and_three_marks.patch` | The captain without ground for his anchor, with the chart's three marks, its pins and pages. Goes on the prize's e377c46f with the trunk at 26809f6c, the chart session's 52b30ddd and 404's commit merged in, in that order. |
| `part1_344_on_374.patch` | Part (i) with its two readers' mends, its one asking joined with 221's (the land under two miles, and the next mark out). Goes on the one above. Not yet run there. |

The reach (330, 354) and the anchor before the lead (313) are no longer here: they are on branches of their own, `claude/pkg-134-reach` and `claude/pkg-134-anchor`.

## Drafts

`reports/` holds the reports not yet pushed on their own branches. A word like `@@CHECKS` stands where a figure is still wanted.
