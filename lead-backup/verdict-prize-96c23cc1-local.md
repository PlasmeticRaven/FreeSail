**The prize named again, 96c23cc1 (read on the stage at 525d0774): NOT YET. One must, a third way into the last one, with a mend of one condition that I tried. Two shoulds. Everything else asked about holds.**

## Must
**M1. A captain out of his own hands still gives his old marks to the far body** (`brains.py`, `fold_back`). TRIED AND SAILED.
- The way: a merchant detached from the set, awake, her marks laid (`50 00 N 4 57 W, outer road, Carrick Road`). An order over the captain's head (`ship "Nancy": order steer ...`), or the player's hand, he standing aside. She is taken past the Lizard and falls asleep while the order holds. Awake he would throw those marks away when he took her back; `fold_back` hands them over whatever his state was, as if he had been steering by them.
- Sailed: with a north wind and the order given again each quarter hour, she really went from off Falmouth to 49 53 N 5 13 W. Asleep there: "crosses the land on the leg to Falmouth outer road". The plan held behind the order is the same.
- From Mounts Bay (50 00 N 5 24 W, set there by my hand, as in ways F and A) her far body then sails that plan: 103 minutes over dry land, and in port. From 49 57 N 5 18 W it is 159 minutes. The trunk's plan from both is clear, by the Ushant soundings, with no dry minute in 16 hours.
- She is not lost by it; it is the same harm as the last must.
- **Least mend:** hand the marks over only where `captain.state` is "on passage" or "beating". TRIED as a patch in my own probe: from Mounts Bay the plan is the trunk's, and let go and put to sleep off Falmouth in the ordinary way she keeps her marks as now.

## Should
**S1. The line that joins the track is not looked at when it is under two miles** (`captains.py`, `joining_the_track`: a mile skipped at each end, so nothing between). TRIED. The line is as it was at 590287e1 and I missed it then, so it is yours to say whether it counts here. Within a mile and a half of Plymouth's outer road (Cawsand Bay), south of Penlee and Rame Head, 11 of 80 places give "crosses the land on the leg to Cawsand Bay", and the trunk's plan is clear from all 80. Sailed asleep from one: 20 minutes dry, in port in 67. AWAKE it is no worse than the trunk: from two such places both her captains anchored safely; with the trunk's plan, from one of them, she took the ground. The same geometry occurs at 51 of the ports' roads by a coarse scan. Least mend: join only where `land_crossing` too finds the line clear.

**S2. The prize's new bearings quarrel with her station.** `prize-master.yaml`'s "bearings" in company: "Standing orders 'the station' and 'bearings' give contrary orders on the reckoning; the later stands", 15 times in the first five hours of `prize-home` as shipped. The fixes are taken all the same. A line of noise in her log only; it need not hold anything.

## (a) to (f)
| | Verdict | |
|---|---|---|
| (a) marks once | **NOT YET: M1** | Ways F and A are mended. What "once" costs: from 89 places round Falmouth, Plymouth and Brest a consort's fresh far plan is never longer than the trunk's, and up to 273 miles shorter. So no, the cost is not worse than the trunk for any ship that is no prize. The only places where the plan is worse are S1's. |
| (b) the court's three | holds | Salvage asleep is waited for, sentenced and paid (£251), then she is struck off. The reserved fourth is waited for and paid, asleep and awake. A ship retaken has the trunk's plan again. A lost day set again: by the builder's test. |
| (c) let go asleep by the rule | holds | By the builder's test, on the stage. |
| (d) 313 | holds | See below. |
| (e) gone in | holds | The builder's test at its named ports, and the code read: two miles of road or mooring, never where hostile. |
| (f) the meeting | holds | See below. |

**(d) The anchor first.** Brace sharp up, or set plain sail, and then let go, on five ships, against the stage without it. A merchant brig setting sail: never anchored in fifteen minutes before, 125 s now. Merchant brig braces: 393 s, now 125. Schooner setting sail: 757, now 76. Cutter: 402, now 76. The frigate is unchanged. The naval brig, braces only, is brought up later, 167 s against 133, though her hands go to the anchor 24 s sooner; I count that as nothing. A cast in the way is dropped for good and said so.

**Of the shipped days** I compared five for three to five hours, by every ship's place and state and every log. `squadron`, `convoy`, `dispatches-falmouth` and `the-channel-observed` are the same line for line; the 283 s of `dispatches-falmouth` lie later than I ran. `prize-home` differs in the prize's own log alone, by the new bearings (S2), no ship's place or state. So "dispatches-falmouth alone moves" is true only of the days without her.

**(f) The runner.** "Heave to", an anchor ordered, "wear ship": the anchor and the wear each wait behind the heaving-to and are told so. On the stage and at 96c23cc1 alone the work goes the same second for second; only the stage's answer about hands is added. The builder's finding is CONFIRMED: a cast let be for the anchor is never named as a thing waited behind. I did not play the officer woken at 456 s.

**(f) The scene asked for, PLAYED:** a prize asleep, her captain's station held and paused, comes in with the court due.
1. She anchors and lies; one court's job is set.
2. Condemned, the purse up £2,143; she is not done and still on the sea.
3. The station resumed: she still lies there, his ship.
4. The station stood down: she is struck off.

Neither road ends her too soon, and neither keeps her for good.

## For later
None met that is new. The officer not told that his bracing is dropped: not played.

## Not under reading
A far body beating to windward strays over the land on the trunk's own clear plan too (39 minutes dry near the Lizard, wind north).

## What I ran
- `test_anchor_first.py` and `test_prize_home.py` on the stage: 52 passed in the fast tier. Then with `--slow`, those named 221, 313 or gone in: 43 passed. Not every slow test falls under those names.
- My own probes: the ways into M1 and its mend, the cost, the joining line, the orders on five ships, salvage, the fourth, the paused station, five days compared.
- Two workers at most, each under a time limit and a memory limit; for some short spells a third short probe of mine ran beside them.

## What I did not check
The rest of the suite. The rest of the stage. The eleven days whole. A real model at a station. M1 sailed all the way into Mounts Bay under her own sail (the last miles were by my hand). The mend against the whole of the builder's tests.
