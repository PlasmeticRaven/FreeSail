# Carried fault 330: how far a rock reaches. The first report

**Changed since by a later ruling.** This report proposes one margin, a quarter more, for every judged size. The lead ruled otherwise on 24 December 2026 at 23:42 UTC: a size by a source or by the pilotage is the size; a judged rock takes a quarter more; one that never shows at low water of springs takes half a cable more; a shoal or a bank is its extent, and not less than a cable; with no size, a cable. Do not build from the table in (c). The rulings in force are in `docs/dev/briefs/Rulings-Package134.md`.

For the lead, by package 134's builder. By reading and by small probes on bb4a20b8 and 5d083577; nothing is built. The owner's ruling (24 December, about 21:29 UTC): "Certainly, the rock should only represent it's own size if known, and tending towards a more conservative size if unsure."

## In brief

- **The design, in one line each.** The keel strikes within a danger's own size where a source gives it; within the size and a quarter more, but never more than a cable, where the size was judged; and within a cable where there is none. The warnings, the planners and the berth keep their cable.
- **The first test, the owner's cutter, passes.** Sailed by the engine past the Blackstone at White's half cable, with the 50 m the chart session would give it, she goes by with 28 m to spare. Under the one-line rule (a judged size takes a cable) she strikes, as today.
- **One number does three jobs today:** where the keel strikes, where a prudent man steers, and when he is warned. The design parts them.
- **What moves is small, as far as I can see it.** In the 49 shipped days, as I sailed them, ships take the ground 18 times, and never on a charted danger. With the chart's step 0 in, one does: the Danish brig in `smack-falmouth`, on the Black Rock. By this design she was 50 m clear of it.
- **A trap for whoever builds it.** The keel's test reads a list of dangers made once a minute. A small rock could be sailed over between two looks: at 8 knots, a rock of 15 m radius would be missed six times in ten (reckoned, not sailed). The list must be made wider in the same commit.

## (a) What the reach is today

`Chart.danger_under` (`chart.py:1933`) strikes a hull when all three hold:

1. The danger is a rock, a ledge, a drying ground, or an isle the grid lacks. Banks and shoals are not read by it; their ground is the grid's alone.
2. There is less water over its head than she draws. The head is `dries_m`, else its height, else the datum.
3. Her bow, her stern or her middle is within the larger of its `extent_m` and **one cable** of its mark. The whole circle stands at the depth of the head, and nothing depends on the kind.

`extent_m` is a **radius** (`ChartBlocks.md`, line 62). It has been so since package 34 made the test (ac46ccea, 1 October), whose words give the reason: "a cable at the least: the chart's rocks are points".

| Kind | All | With a size | Of them under a cable | No size |
|---|---|---|---|---|
| rock | 152 | 92 | 64 | 60 |
| ledge | 75 | 75 | 8 | 0 |
| drying | 18 | 13 | 2 | 5 |
| isle the grid lacks | 27 | 27 | 10 | 0 |
| all | 272 | 207 | 84 | 65 |

## (b) Every reader

The chart session named five places: the keel, the search, the line's crossing, the lookout and the berth. The number is written in those five. The rest of this list reads it through the line's crossing, or keeps a cable of its own beside it.

"The cable" below is the same `max(extent_m, a cable)`, written out afresh in each place.

| Reader | Where | What it does with it |
|---|---|---|
| The strike, the coming off, the kedge | `ground.py:164, 175, 374` | `danger_under`, by a list made once a minute. Every hull at full detail; a far ship strikes no danger at all |
| The list itself | `chart.py:1973`, `dangers_about` | the cable and her length |
| A line crossed or passed | `chart.py:2401`, `line_passes` | "crosses" is within the cable |
| The planner's sea route | `captains.py:1499, 1594, 1648` | refuses a line that crosses; its berth of a mile is asked for and not used (package 147 found it) |
| The master, on a course shaped | `reckoning.py:4709` | "the line crosses ..." |
| The captain awake, and asleep | `captains.py:3730`, `crews.py:1078` | puts her about for a danger within the cable and two more of her track |
| The pilot's warnings | `dealings.py:1020` | the cable and one more |
| The pilot's judgement of a leg, and his conning | `dealings.py:1651, 1903` | a leg refused; the course laid two points off a rock within the cable of his line |
| The lookout | `lookout.py:1522, 1547` | "land ahead", by the danger's edge |
| The berth and the swing | `regimes.py:212, 292` | a berth is foul if her circle comes within the cable |
| The instruments: what lies ahead | `readings.py:2145` | "on her track" within a cable |
| The list of dangers near | `reckoning.py:4968` | the distance to the mark; no reach |
| The view and the audit | `viewer_coast.py:501`, `audit_chart.py:1295` | the size alone, never the cable |

My unmerged guards (170, 287) read `line_passes` and the land, so they stand on the same number. Tests that write the cable out for themselves: `test_laid_afloat.py:666`. Tests that ask `danger_under`: `test_known_truths.py` (11 places), `test_chart.py`, `test_ground.py`, `test_heights.py`, `test_islands.py`; all but a few ask it at the mark itself.

## (c) The design

**The keel.** `extent_by` is the chart session's proposed field.

| `extent_m` | `extent_by` | The keel strikes within |
|---|---|---|
| given | `source` | the size |
| given | `judged`, or not said | the size and a quarter more, but no more than a cable, unless the size itself is more |
| none | | a cable, as now |

- **Why a margin at all.** The owner's word is "tending towards a more conservative size if unsure", and a size judged by eye is unsure.
- **Why not a cable for a judged size.** Then the owner's cutter is lost again.
- **Why a quarter.** Half a cable (93 m) is the least berth the period gives anything in the open sea, by the chart session's 46. A rule that strikes a ship at that berth is at odds with the pilots. 33 of the sizes on file are 60 m or less. With a quarter more, all 33 let a ship by at half a cable. With half as much again, a rock of 60 m reaches 90: the cutter clears it by a metre and the seventy-four strikes. The figure is judgement, and it stands in one place.
- **Why no more than a cable.** So that no danger reaches further than it does today.

**The first test, sailed.** A cutter, a frigate of 36 and a seventy-four were each sailed by the engine up past the rock's place at 5 to 7 knots, on two winds, with the mark laid so that the middle of the ship passes it at 92.6 m. The nearest of her keel to the mark, and what each rule makes of it:

| | nearest | today, and the one-line rule | half as much again | **a quarter more** | the size alone |
|---|---|---|---|---|---|
| the Blackstone at 50 m: the reach | | 185 | 75 | **62** | 50 |
| the cutter | 91 m | strikes | clear by 16 | **clear by 28** | clear by 41 |
| the frigate | 90 m | strikes | clear by 15 | **clear by 28** | clear by 40 |
| the seventy-four | 89 m | strikes | clear by 14 | **clear by 27** | clear by 39 |
| a judged rock of 60 m: the reach | | 185 | 90 | **75** | 60 |
| the seventy-four | 89 m | strikes | strikes | **clear by 14** | clear by 29 |

White's berth is from the rock itself, and the game measures from the mark at its middle, so a player who judges by the rock he sees has the rock's half breadth more.

**What a judged size must mean.** The best reading of the foul ground, and not a wide one: the margin is the rule's, and must not be taken twice. The chart session's 50 m for the Blackstone is such a reading (24 m from the rock's eastern point to the sunken rock, and the rock's own half breadth). So is the older 100 m of the Black Rock, as far as I can tell. A size by source is the **foul ground's** too, not the dry rock's, as `ChartBlocks.md` has it ("laid over the foul ground itself"); for an isle it is the isle's own.

**How her body is measured.** Today by three points of her: bow, stern and middle. I would measure to the line of her keel. A large ship's points lie some 25 m apart, wider than the smallest rocks. For the large dangers this changes nothing that can be seen (0.2 m on a reach of 500).

**The list of dangers** is made for her length **and a minute's run**.

**The prudent man: a cable, as now.** The planner, the master's words, the captains awake and asleep, the lookout and the berth keep the larger of the size and a cable. Their courses and their words then do not move. A player who gives the Blackstone half a cable is still told it lies on her track, and passes.

**In the code** it is two figures of the danger's own, `strikes_within` and `berth`, written once in `Feature`, and every reader in (b) takes one of the two. A file whose `extent_by` is any other word is refused at loading.

**The pilot, as a second commit.** He knows the rock, and his own directions pass it closer than a cable. I would have him keep the keel's reach and half a cable. Without it he lays a ship two points off any rock within a cable of his line, the Laxa in Cartagena's mouth among them, where the keel no longer needs it.

**The order.** The rule can go before the chart's pass. Until `extent_by` is in the files every size counts as judged and every rock without one keeps its cable, so nothing is taken for known that is not. Each then moves its own days, and each can be told from the other.

**Not in it:** the banks and shoals; the far ships, who strike nothing; faults 243 and 287; and the 29 dangers with neither height nor depth, which are the chart's.

## (d) What moves

**The ports' own ways.** Every leg of every port's tracks, with the legs that join them to the outer road and the anchorage, was tried against every danger, at low water, for a hull of 2.6 m and one of 5.5 m. Eight ports of 127 have a way inside today's reach, the same eight the chart session found:

| Port | The danger | Off the line | Its size | By this design |
|---|---|---|---|---|
| Port Mahon | the reef off St Philip's Point | 173 m | 100 | clear by 48. In `mahon`, `bona`, `tarragona` |
| Valletta (5.5 m only) | the reef off Ricasoli | 162 m | 40 | clear by 112. In `the-faro` |
| Oporto | the Filgueira | 118 m | 100 | **strikes, by 7 m**, unless the size is by a source (then clear by 18). In `portugal` |
| Falmouth | the Black Rock | 87 m | 100 | strikes, until the chart moves the track |
| Plymouth | the Knap | 128 m | none | strikes, until the pass gives its depth (18 feet by White: then it stops no hull of 5.4 m or less at low water) or its size |
| Le Havre | L'Éclat | 424 m | 500 | strikes, as now. In `spithead` |
| Djidjelli, Santander | the reef; the sand bank | 374 m; 411 m | 500 | strike, as now. In no scenario |

The distances are the chart session's to the metre, found apart from it. Oporto is the price of the margin: it is no worse off than today, and it wants a size by a source, or its track moved a little.

Dartmouth's laid way keeps clear of the Blackstone. It is the pilot's words that do not.

**The reach itself.** Of the 272 dangers, 123 have a size of a cable or more and 65 have none: these 188 do not change. Of the 84 between, 21 are of 150 or 180 m and keep their cable while they are judged. **So 63 dangers reach less than today**, and more as the pass finds sizes by source.

**The shipped days, by where ships struck.** I read the groundings of the 49 days as I sailed them on the cure (a18f8ce5, 24 hours, nobody giving orders). Ships take the ground 18 times, in 15 of the days. **None is on a charted danger:** the nearest lies 285 m from one, on the grid's own ground. The chart of those days is the one before step 0. With step 0, by the chart session's account, the Danish brig of `smack-falmouth` strikes the Black Rock at 14,224 s; her middle is then 190 m from the mark and her bow some 176, and by this design the rock reaches 125. She would not have struck there. Where she goes then only the sailing can say, and the chart session is sailing the days with the keel as proposed. The 49 days now under way for faults 315 and 341 carry an observer of the reach (they too are on the chart before step 0), so I will have figures of my own to lay beside its.

**The known truths and the tests, by reading.** `danger_under` is asked in 11 places of `test_known_truths.py`. Eight ask at the mark itself and three at a place clear today; none can change. In the other test files it is asked at the mark, but for:
- `test_laid_afloat.py:666`, which writes the cable out for itself. It is the berth's cable, which stays.
- `test_chart_waters.py:877`, which makes its own line test, by the size.
- `test_heights.py:420`, which holds the answers of two readings of one chart to each other.

The truths that sail for hours are not judged by reading. They are to be run with the observer before the build is named.

## (e) Saves and replay

- **A save replayed** plays another game from the first strike that no longer happens. The loader says so already: "It was written by another build, and is replayed from its orders under this one's rules", and, where the logs differ, "Its replay parted from the game as it was played between ...", with the hour and the tick. Nothing new is needed.
- **A save taken up at its checkpoint** goes on from where she lay, "under this build's rules". A ship lying on a rock's old circle and off its new one would come afloat at the next second, with no cause said. I would leave it, and say it in the release's notes.

## (f) Falmouth's mark, and what is left of 287

My message of 22:30 has most of it, and one statement in it was wrong; this is put right below (25 December, 00:15).

- **The chart's mark alone does harm going out.** I wrote that it does nothing there. Sailed, a schooner weighing from Carrick Road counts it reached at once, for such a mark counts as reached within two miles; she then shapes for the outer road from her berth, and takes the ground on the Black Rock. Today, with no mark, she goes out on the pilot's course, 415 m clear of it.
- **Coming in, the mark alone does a little:** a ship who turns at 0.4 mile from it passes the rock at 146 m, struck today and clear by 21 m by this design.
- **The mark and the first engine part belong together:** the file says how near its mark must be passed.
- **The second part waits for the boards:** giving the track out to a ship already under way in the harbour. That part made 5 of 11 seeds of `dispatches-falmouth` strand, against 3.
- **What of 287 remains with a clear track:** the ship who begins under way in a port's water, who is given no track; and the boards, where seeds 2, 4 and 8 strike the harbour's shore and no rock. This design cures neither.
- **The guards of 216cf127** were not built for the Black Rock's line. But their 49 days were measured on the old track, so those that touch Falmouth must be sailed again on the new one before they are gated.

## What I ask

1. **The quarter.** Is it the figure? The table in (c) has the other two beside it.
2. **The pilot's nearer berth:** with this, or a commit of its own after it? I would keep it apart.
3. **The order:** the rule before the chart's pass, as I propose, or after?
4. **Of the chart session:** that a judged size be its best reading and not a wide one; and sizes first for the rocks the pilots send a ship close to: the Blackstone, the Knap, the Filgueira, and the Lavandière and the Pierre Blanche at Roscoff.
