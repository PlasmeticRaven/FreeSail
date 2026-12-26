# Package 134's kit

**A new session begins with `Handover-Package134.md`, beside this page.**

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
| `roadstrike.py PORT`, `tableroads.py` | The runs by a fair wind that take the ground, on past the first touch (carried fault 436); and the roads' runs as one table, old beside new. |
| `gib374.py` | The bay of Gibraltar minute by minute: what he orders, whether there is ground, and when his glass runs out. |
| `save374c.py`, `sleep374c.py` | A game saved with his mark on him, as she heaves to, and as she lies to: by checkpoint and by replay beside the game never saved. The voyage is given in the scenario, or a replay cannot know it. And a trader put to sleep as she lies to. |
| `mut374d.py` | The guard, 413 and the way-off rule: 33 breakages, each in a copy of the tree. |
| `heldcourt.py ARM` | A prize off Falmouth whose captain is free, or held by a paused model: does her court sit? |
| `IN42.sh`, `cmp42.py` | The chart session's 42 captains bound in (its `kit/f352`), and their count old beside new. |
| `D49n.sh TREE OUT PROCS [LIST]` | The shipped days by `day8c.py`. A day already written is not sailed again. |
| `readcheck.py RUN_ID COLLECTED` | A push check read by the log of each of its three jobs: the counts added up against what is collected, any failure line, the skips by kind. |
| `far404.py OUTDIR SCENARIO HOURS` | A day with every ship on the sea, asleep or awake, each hour, and each company let go because its leader is gone. `daylog.py` and `daycmp.py` see only the player's log and the ships in full detail. |
| `clog.py`, `clog2.py`, `clog3.py`, `clog4.py` | One of the 42 captains minute by minute: the whole log; the hands' work and what each waits for; the legs; the trace of his judgement of the ground. |
| `mut374f.py` | The guard with the two mends of 26 December: 54 breakages, each tried on the fast tests first and on the slow ones only if none was red. |
| `waitany.sh MARK...` | Ends when the first of the marks is there, or the first of the cloud's runs (`run:ID`) has ended. |
| `KT.sh TREE OUT` | The whole of the known truths with `--slow`: all but the pace truths four at a time, then those by themselves on a quiet machine. Before every naming, by the lead's rule of 26 December. |
| `PACE.sh`, `pace_ab.py`, `pace_prof.py`, `who_musters.py` | The pace truths alone; two trees measured in turn; where the time goes; and what first musters a ship's people. |
| `DLday.sh TREE OUT PROCS HOURS`, `daylog.py`, `daycmp.py OLD NEW [-v]` | The shipped days with their whole log kept, and two trees' days compared: the same to the bit or not, the first hour and line that part, where each hull ends, every grounding and every anchor. |
| `mut374e.py` | The guard as it stands after the lead's must: 48 breakages. |
| `side313.py`, `bound313.py`, `bound313b.py` | The frigate from the Downs to Spithead at eight seeds: on which side she passed the mark and what the standing order did; and where that order can hold. |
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
| `part1_0695a345_on_beb32bf4.patch` | Part (i) with its two readers' mends, on the guard's tip beb32bf4a. `G344p.sh` is its gate; not yet run on this tip. |
| `fault147_a_turn_before_the_lead_on_beb32bf4.patch` | 147, the wider mend: a tack or a wear goes ahead of a cast of the lead. On the guard's tip. `W2.sh` and `M4.sh` are its gate; not yet run. |

No longer here, for they are on branches of their own: the reach (330, 354) on `claude/pkg-134-reach`; the prize, 313 and the one hash on `claude/pkg-134-anchor`; 395 with 404 on `claude/pkg-134-company395`; the guard of 374 with 413 on `claude/pkg-134-road374`.

## Drafts

`reports/` holds the reports not yet pushed on their own branches. A word like `@@CHECKS` stands where a figure is still wanted.

## Added 26 December, the standard cases

| Path | What it is |
|---|---|
| `cloud/README.md` | The exact commands of two long runs for a cloud session, what a good end looks like, and the old side to lay them beside. |
| `plays/` | The builder's own plays of the standard cases, in the form of player B's (`reader/play/play.py` on `claude/reader-standard-cases-b`): the prize sent home to the court's sentence, and the captive for forty hours. `one.sh TREE CASE TAG` plays one of player B's. |
| `scripts/cap13.py HOURS` | Case 13 read by the half hour: where the captor is, her sail, her way, the set's pace, and how far her prize is off her station. |
| `scripts/lip.py`, `lip_v.py`, `lip_q.py` | The brig for Lipari, wind 94 degrees, minute by minute (carried fault 482). |
| `scripts/farcmp.py`, `rattler3.py` | The far ships of two trees side by side; and why the Rattler is put out of the sea (carried fault 483). |
| `patches/w147_wider.patch`, `w482_v7.patch` | 147's wider mend, and 482 on it: neither named. |
| `patches/w374_four_tests.patch`, then `w492.patch`, `w491_send_the_prize.patch`, `w453_the_chase.patch` | In that order on beb32bf4a: four tests the guard wanted, **which are in the guard's own tip now (c4dd333e4)**, so that on that tip one begins with `w492`; the squadron's pace; the order `send the prize to Falmouth`; the helm that keeps after a chase. **None is named.** 492 waits because the Didon, brought to Brest's outer road at last, takes the ground there (48.3305 N, 4.7125 W). |
| `patches/w374_pins_on_c4dd333e4_not_named.patch` | The four pinned days the guard moves, measured on c4dd333e4, with TuningNotes and the report. **Not to be used as it stands:** the guard goes back for a mend, and its pins are measured again on the trunk as it then is. |
| `reports/Report-CarriedFault492.md`, `491`, `453` | Their reports. A word like `@@RUN` stands where a figure is wanted. In 453's, section 4's table takes its old side from the wrong tree. |
| `scripts/pace492.py SCENARIO WHO HOURS` | What the set's rule sees and orders, by the two minutes. |
| `scripts/amz492.py HOURS` | Case 12's frigate: her reefs and her way beside her prize, by the ten minutes. |
| `scripts/near13.py SCENARIO_FILE WHO HOURS EVERY_S`, `plays/captive-near.yaml` | The captor's last leg for Brest with every line of her log. It does not stand for the whole passage. |
| `scripts/d13cmp.py` | A day by `day8c.py` beside the same hours by `daylog.py`. Until 26 December, 12:40, `day8c.py` stopped with a TypeError on the guard's tip wherever a captain lay to for want of ground. The fault was the script's. |
