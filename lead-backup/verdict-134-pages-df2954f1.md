FAIL: four musts, all in the words (three on the foul-water page, one on the wait's page). Nothing in the rulings page is a must. A few lines mend them.

Read: the four pages of df2954f15 on the stage (HEAD eb671cc88; its code is the trunk's, be8fab3c: no difference under `freesail/` or `data/`). 25 December 2026.

## Musts

**M1. The foul-water page says an unmerged build is present.** Its head says "Nothing here is built" and that it reads the trunk. But:
- section 6, line 116: "Until this build the warnings were true of a circle a cable wide, and so was the strike. Now that the strike is the rock's own size ... That is why the words had to change in the same commit."
- section 3, line 70: "The build's own test now holds the words that give a distance to the truth".

On the trunk the strike is still a cable at the least (`freesail/world/chart.py`, `danger_under`: `reach = max(float(f.extent_m), units.CABLE)`), and the lookout still says "she is standing into danger" for any danger in his way (`lookout.py:1486`). The new words ("she will pass close by it", "within a quarter of a cable") are nowhere in `freesail/`. The record has the reach as not named. Mend: say "the reach's build, not merged, would ..." in both places and in the head of the table's third column; or leave section 6's column and last paragraph for the reach's own commit.

**M2. "It is hove every five minutes and read by nobody" (foul-water, line 25) is not so.** Every cast that gets bottom is worked into the account: `reckoning.py`, about 2960 to 3090, looks for the depth and ground on the chart within the master's doubt, and moves or confirms the account (`observe_line`), or widens the doubt if nothing answers. The captain steers by that account. The page's own section 1 says too that one standing order reads the cast. It matters because the line calls the lead "the one help of a ship that has lost her place", which is the very use the game has built. Section 1's "What is said, and to whom" (a line in the log, to the player and the book) leaves it out as well. What IS true, and is the page's real point: no captain alters course or sail because the water shoals. Checked by reading, and by one test run (`test_a_sounding_moves_the_account_onto_the_charts_contour_consistent_with_the_ground`, passed).

**M3. "when beating, his book puts her about" at the lookout's call (foul-water, line 100) is not so.** The order "land ahead" is in no rôle's `beating` book. I read all ten: it stands only under `in company` (all ten) and `keeping station` (King's ship and commodore). The code says it of itself (`captains.py`, `_danger_ahead_by_chart`: "the beating book with no 'land ahead'"). Beating, the call only makes him shape his leg again, as on passage (`captains.py:4352`). What puts her about when beating is the book's "the offing" (nearest land) or the captain's own rule `_danger_ahead_by_chart`, once in ten minutes, not in pilot water and not with a pilot aboard. The verdict "Right as it is" for the lookout leans partly on this.

**M4. "Two shipped scenarios are bound for Brest, `directed-passage` and `merchant-intent`" (the wait's page, line 44) is short.** `captive` is too: the Didon has `intent: "bound for Brest"` (`data/scenarios/captive.yaml:41-42`), is made a full ship at the first switch, and is a captain this design changes. `the-channel-observed` has a ship with the intent "run home to Brest". So the list of days to be measured, which the ruling takes from this page ("the two Brest days"), misses at least `captive`. The record's entry 312 repeats the two. Mend: name them, and measure or say why not.

## 1. Ten facts against the code

| | Said | Found | Where |
|---|---|---|---|
| 1 | A captain does nothing because a cast shoals | TRUE of course and sail; "read by nobody" UNTRUE (M2) | `captains.py` (the only use of a cast is `:3947`, filling away); `reckoning.py:2960-3090` |
| 2 | The book heaves the hand lead every 5 minutes inside 6 miles of the anchorage; nine rôles of ten, not the fisherman | TRUE, on passage only | `data/captains/merchant.yaml:149` and eight others |
| 3 | The captain's own casts: half an hour under 20 fathoms, an hour inside 100; none in pilot water or with a pilot | TRUE, but the deep-sea cast is only within 15 miles of the coast, and she is brought to at most once a watch (S5) | `captains.py:3933-4000` |
| 4 | "The anchorage": anchor when shoal enough and near | TRUE: at a sounding, under 1.8 miles, under the figure, over 2 knots | `merchant.yaml:150` and eight others |
| 5 | The planner refuses a line that crosses a danger; the mile's berth is asked and not used | TRUE: only `crosses` is read | `captains.py:1499-1502`; the same at 1594 and 1648 |
| 6 | The strike: rock, ledge, drying, isle the grid lacks; the larger of the size and a cable; at bow, stern or middle | TRUE of the trunk; the foul-water page contradicts it (M1) | `chart.py:1933-1971` |
| 7 | The swinging circle: a berth is foul if her circle comes within the cable of a danger | TRUE for a danger whose head leaves her too little water at the lowest tide. No page gives a figure for a circle. The code's is the cable's run along the ground at the depth's scope, and her length: 111 m for the frigate of 36 and 96 m for the merchant brig in 9 m with 5 m of tide (run) | `regimes.py:192-218, 280-300` |
| 8 | The pilot: ten minutes ahead or three cables, within a cable, each danger once; shoals once in ten minutes; half that when thick; two points off | TRUE | `ports.py:172-185`; `dealings.py:985-1090, 1903` |
| 9 | The lookout: dangers at three miles; calls at ten and four minutes; within a point; not when covered | TRUE; what a captain does with it when beating UNTRUE (M3) | `lookout.py:181-185, 1522`; `chart.py:111, in_sight` |
| 10 | A captain anchored to wait in an outer road is in port, whatever he waits for | TRUE | `captains.py:1971-1983, 2524, 4527-4535` |

Counted by a run on the stage and all as the pages have them: 272 dangers by kind, with sizes, under a cable and with none (the whole table); 63 that reach less by the quarter; 33 of 60 m or less; nine leading marks; 73, 54, 35 and 19 ports, all nineteen distances, all nineteen entered on the flood.

## 2. Built, merged or ruled that is not; page against record

- Built: M1. Nothing else is called built or merged that is not. 315 with 341 is "named and staged" on the page and in the record, and is not on this trunk: right.
- **S1. The wait's page does not know it is ruled.** It says "for the lead's word" and asks "The 19 ports, or all 54?". The record (312) and the rulings page have "THE 19 PORTS", 25 December 02:05. One line at its head.
- **S2. The first report on 330 does not say its design was changed.** It has one margin for every judged size, "a quarter more". The record (330, 23:20 and 23:37) and the rulings page have the pilotage's size first, a quarter for a rock, half a cable for one that never shows, and a shoal or bank its extent and not less than a cable. A reader who builds from the report builds the wrong rule. One line at its head.
- **S3. "The owner has half 2 of fault 313 before him in effect already" (foul-water, line 27).** The record: "half (2), the easy sail on the last leg to any anchorage, is not covered by the word and is not built", and of this audit "To be put to the owner when the rock's reach is named". The rulings page: "try 357's mend first". I find nothing that says the owner has it.
- **S4. The rulings page stops at 02:05; the record goes on to 02:32.** The page: the prize is named, then the guards, then 313. The record (313): the prize and 313 "are named when its gate is through, staged once together", and "no whole run of its own" for 313. Record (359): 359 with the pilot's words is one change and 357 a second, and the note on it is "one subject for the owner"; the page does not say it goes to the owner. The page should say "as of 02:05" or take these in.

**The owner's words:** every quotation is word for word in the record, and every date and hour given agrees with it. None is a misquotation. **S6:** three are cut in mid-sentence with nothing to show it: 25 December ("... the better behavior", the owner goes on ", as it almost always is what you want to happen as soon as the order is given, from what I can say"); 24 December 23:36 ("... unfair and excessive situation", the owner goes on ", rather, where they might be in real life", which is the half the lead's "life, not safety" rests on); 23 December ("... for now though", the owner goes on ", only clearing up what is in flight, and getting briefs drafted ..."). Add "..." or, better, the rest.

**The lead's words:** could not tell for most. They are from messages, and the record holds only some of them; those I found agree in sense.

**S7.** The wait's page calls package 45's rule "what the owner ruled". The quotation is right (`M6-WorkPackages.md`, about line 1096), but it is the work package's rule, written from the owner's notes 8 to 10, and not the owner's words.

## 3. Figures that do not say who, on what, or tried or read

- The wait's page: the port counts and the table of nineteen (no hand, no tree). They are right.
- Foul-water: the five ports' distances; right too. The lead's table says how, but not that it is reckoned and that no ship was sailed.
- **S8.** Under that table, "Two to four more have no open water": the rows add to 268, 270 and 271, so it is one to four.
- 330's report: "missed six times in ten" at 8 knots (reckoned or sailed?); "the least berth the period gives, by the chart session's 46" is said well.
- Rulings page, I: "it moves weighing at 75 ports": no hand, not said if tried.
- Said well: the first test, the 49 days, the eight ports, the wait's trial (stage, ship, seed, wind), "one day in ten" ("by my reckoning").

## 4. What must not be in a pushed page

None found in the four pages: no path of a machine, no user's name or address, no key, no model's name, no session's id. (The commit messages carry the usual attribution lines; those are not the pages.)

## 5. The wait in the road, in three lines

1. At the 19 ports whose anchorage lies beyond the road's reach, a captain who anchors in the road to wait is "at anchor" and not "in port", and his voyage is not done.
2. He weighs himself when the tide serves by day with a mile of sight and three hours of it left; if none does he waits for the next, and after two days says so.
3. So traders there go up before they trade, voyages end up to a day later, and a squadron is not told its commander is in port.

It is plain that all this is PROPOSED and not built. It is not plain what is DECIDED: S1.

## Other shoulds and mays

- **S5.** Foul-water section 1: "Running for shelter: every ten minutes" is in five books (merchant, packet, indiaman, privateer, prize-master) and not in the others; and see fact 3.
- **S9.** Foul-water section 4, "He never asks how much water is over a danger on his way": out of pilot water, with no pilot and no land in sight, he does, at the datum (`captains.py:3728-3737`, `wants_m=draught + 1.0`, `tide_m=0.0`). "Never by the tide in hand" would be true. Section 6 leaves this rule out too, and it is what guards him by night.
- May: the rulings page says the messages do not tell to whom the words of 4 December were said; the record does (`CarriedForward-M7.md`, about line 701: package 133's question, put to the owner).

## What ran

One count over the chart and the 127 port files; the berth's figures for two hulls; one test (passed); searches. One worker, each under a time limit. The stage is unchanged.

## NOT CHECKED

The lead's table (161, 138, 74), the wait's trial, the first test past the Blackstone and the 49 days were not run again. The lead's messages. The chart session's counts (87 and 80). "Far ships, whose tides are not reckoned". Which days besides Brest's move among ships bound for the other eighteen ports. The branches named on the rulings page.
