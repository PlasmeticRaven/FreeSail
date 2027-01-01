# Verdict 46: getting under way, the successor (613, 617, 618), at ddc4675d6: PASS

On the delta from 639601535. No must. My must there is closed, and the pin I did not pass is passed. "The trunk" is 4dd561b38, as in verdict 42. OBSERVED means I ran it and saw it; READ means read from the code.

## My must (617 at Dover): closed

OBSERVED, by my own run: Dover's forty-two (wind 210 to 240, seven hours of the day, plain and "and steer S"), each sailed eighty minutes. **On the trunk 10 go ashore, here none.** (The builder's eight are counted at twenty-five minutes.)

And over the five ports in eight winds, a plain order, twenty-five minutes, by my own run:

| | trunk ashore | now ashore |
|---|---|---|
| the frigate, 40 | 25 | 13 |
| the brig, 40 | 23 | 14 |
| the 74, 40 | 24 | 17 |

The builder's table to a ship: 35 saved, 7 lost that were not. So what I said of 639601535, no gain over all, is not true of this.

## Truth 7-621: PASSED

OBSERVED. Two brigs are put close together ahead of her and raised in one minute, the test now asserts that some minute had two, and **with my planted fault it is red**. Eight sails still wanted.

## `test_settee.py`: PASSED

READ. Old: "get under way", which took the starboard always. New: "get under way on the starboard tack", for with no tack named she now takes the larboard there. All it asserts after is as it was.

## The seven lost that were not: seven edges, no must

**Why none is a must.** The trunk does not keep them; it loses them later. OBSERVED, each sailed on to eighty minutes, with a sensible course out or the tack she pays off on: **the trunk puts six of the seven ashore itself**, 25 to 54 minutes after weighing. The seventh, the 74 at Falmouth, is afloat only because she lies in irons, boxing off, going astern. The trunk's ships creep, and these sail. All are weighed with nobody steering after.

| ship | what she is told | by the chart, starboard / larboard | how she is lost |
|---|---|---|---|
| Falmouth, frigate, SE | "her head paid off already … to be cast on the larboard tack, with the more water before her" | 0.0 / 0.6 | land called at 522 s, strikes at 918 |
| Falmouth, 74, SE | the same | 0.0 / 0.2 | called at 402, strikes at 829 |
| Falmouth, frigate, W | nothing of the tack | 0.8 / 0.7 | **turned round by the stern in the road**; land close ahead called at 486, strikes at 550 |
| Ceuta, brig, NE | nothing of the tack | 3.0 / 0.3 | **the same**; called at 248, strikes at 443 |
| Lisbon, 74, SW | "the wind four points on the larboard bow, and is cast on that tack" | 0.6 / 0.3 | called at 284, strikes at 652 |
| Lisbon, 74, W | nothing of the tack | 0.7 / 0.2 | the trunk's own tack; called at 705, strikes at 1,323 |
| Dover, brig, SE | nothing of the tack | 3.0 / 3.0 | the trunk's own tack; called at 524, strikes at 1,393 |

**Would a seaman have cast her so, with that chart?** Dover, and Lisbon at W: yes. Falmouth at SE: yes, the other tack has no water at all; but he would not have weighed. Lisbon at SW: no, he would have had the starboard, with twice the water; it is four points to a hair, the edge of the rule. **Falmouth at W and Ceuta: no.** She has paid off on the larboard by herself, nobody has named a tack, and she is brought right round before the wind in a narrow road to get back to the starboard. I tried leaving her on the tack she paid off on: both still strike, at 790 and 1,006 seconds, so that alone saves neither.

## "The more water before her by the chart": does she know more than her deck has earned?

**In her own anchorage, by day, no. But it is not what it says: a should.** READ: `_clear_run_nm` asks the chart from the ship's true place (`world.position`) and by the true height of the tide, and never from her account. OBSERVED, at one in the morning in Dover's road: with her account right, and with it set four miles out by me, a person is told the same: "she has water for a cable and no more by the chart; on the starboard for three miles". So a ship that has anchored in thick weather off a shore she has not made out is told how it lies. Her account would do where she has no mark in sight, or her last bearings.

## Shoulds and edges, a line each

- **The chart's dangers are not asked, only its soundings**, as with 566. OBSERVED over every port's road by sixteen winds, 2,032 cases: in 18 the tack she takes runs over a charted danger within the water she counts (Messina's Braccio in three winds, Port Mahon, Plymouth's patches, Ivica, Djidjelli). Nowhere more than that.
- A plain order is told nothing of the water when both tacks have less than a mile. At Falmouth and Lisbon that is the thing to say: "she has water for seven cables on the one, and eight on the other".

**What ran:** the above, and 7-621 with the fault planted. The pinned days I take from your runner. Not the new file of tests, nor Windows. The scripts are in `reader/under-way-46/`.
