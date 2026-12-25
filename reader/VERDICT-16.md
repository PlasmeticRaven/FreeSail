# Verdict 16: Dartmouth, the game's side (8429d1c6, on the stage 24f64e63)

Linux, 4 cores. "Old" is St Malo's stage, f545aab4. The sources, the depths and the truths of the chart are the chart's own reader's. All sails are of 12 June 1805, a steady wind of 12 knots, unless said.

## The result

**FAIL, on one must; and a better chart than the old one in everything else I tried.** Ships that went aground at Dartmouth now come in and float. But the game's captain does not reach the new anchorage. He lets go short of it, a frigate between the two castles, and the pilot tells the player she is in the harbour.

Two shoulds, four mays.

## MUST

### 1. The captain lets go in the entrance, and is told it is the harbour

**What I did.** I gave the player's ship to the game's captain, bound for Dartmouth from five miles off, the wind south, by day, on the flood. The pilot came aboard each time.

| Ship, hour | Where she brought up | From the anchorage |
|---|---|---|
| frigate, 14:00 | in the entrance, between the castles (50.3421 N 3.5634 W) | **1,206 m short** |
| merchant brig, 14:00 | the reach below Kingswear Point | 629 m short |
| merchant brig, 11:00 | in the river | 252 m off |
| frigate, 11:00 | the Range, outside | 1,932 m |
| frigate, 13:00, wind S S E | the mouth, before the castles, in six fathoms | 1,761 m short |
| 74, 14:00 | the reach below Kingswear Point, having touched there first at five knots | 551 m short |

Of the frigate at 14:00, lying between the castles, the pilot said: "she is brought up in Dartmouth harbour, abreast of Kingswear, and his charge is done".

**The cause is a true figure read by a rule that cannot use it.** Every captain's book has the standing order "the anchorage": "at a sounding, if the distance to {anchorage} is under 1.8 miles and the depth of water is under {anchorage_fathoms} fathoms ... then come to an anchor". That number is the port file's depth of the anchorage and two more (`freesail/world/captains.py`, about line 3302). The file said 5 and says 10, so the rule's 7 fathoms became 12. The Range has 5 and the mouth 7 and 8: he anchors at the first cast.

**Proved by a control.** The same stage with that one figure put back to 5, and nothing else changed:

| | With 10, as named | With 5 |
|---|---|---|
| frigate, 14:00 | 1,206 m | 252 m |
| merchant brig, 14:00 | 629 m | 97 m |

Five is no cure: it is not the water that is there, and that frigate touched twice as she swung, on the river's west side. The rule wants to know that she is *at* the anchorage, and not only that the lead has found so many fathoms within 1.8 miles of it. I tried no cure.

**How bad it is.** Not a danger, that I saw: the frigate lay there twenty hours, and the brig in her reach as long, and neither touched. It is false to the player, and a ship lies in the fairway of a narrow harbour. **It is not worse than the old chart,** where those same four sails all went aground. If you rule that it is the engine's and not this step's, I would not hold the chart for it; but it is new with this step. The same rule reads every port's figure, so a later step that deepens an anchorage inside a shoaler mouth will do the same. I tried no other port.

## SHOULD

### 1. The Homestone's own words now disagree with the chart

Its note says "two hundred and twenty fathoms south of the Blackstone". On the old chart the two lay 361 m apart, 198 fathoms: the words were near enough. They lie 750 m apart now, **410 fathoms**. It is a rock with three feet on it. The report says that White's figure is not taken, but the feature's `says` still gives it (`data/charts/features/channel-mid.yaml`, the-homestone). I found no place where the game shows that sentence to a player today: only the shore's and a point of interest's `says` are read by the lookout. So it is a should.

The mark in the same sentence, "keep the Castle open to the eastward of the Blackstone", still serves: that line passes 383 m east of the rock. MEASURED.

### 2. The pilot still promises "five fathoms and more in the channel"

It is true and no longer useful: the anchorage has ten. St Malo's pilot was given the new figure when her road moved. His words are the first thing a player hears there.

## MAY

1. The report has no word of what the deeper figure does to the captains' anchoring. A line would help the next hand.
2. The captain bound in at night has no pilot. The brig at 22:00 took the ground three times off the Range; the frigate anchored four thousand metres off and was safe. I did not sail the old chart at night.
3. Far ships still clip a point of the land now and then, a tenth as often as before: see point 1 below.
4. The two castles were not in the log's own first look from any of six places in the approach, only the Blackstone. It is the same on the old chart.

## Your five points

### 1. The game's own peopling

**No ship goes that did not go before. TRIED, 30 seeds, the western Channel, both charts:** every line of the draw is the same. 177 merchantmen, 9 bound for Dartmouth and 6 out of her, on each. Made by the guard, the ports are the same too: to her from Morlaix, Torbay, Weymouth, Poole, Alderney and St Malo; out of her to nine.

**Far ships arrive.** In three winds (south, west, north-east), four bound in each time: **12 of 12** came to an anchor within 0.1 miles of the mark. Of nine bound out, the six for Torbay and Weymouth sailed clear away or arrived, and so did the three for Falmouth, who were 45 to 60 miles on when I stopped. They pass over a corner of the land now and then, for five minutes or so: Kingswear's point, the Mewstone's side, Berry Head; and one bound in from the south-west crossed the land by the Bolt Head (carried fault 170's kind). **The new chart is much the better here:** with the south wind the same seven ships were over land at 13 of my five-minute looks, and at 143 on the old.

**Ships met near the player do badly on both charts.** Made eight miles off to the south-east, the player's ship at anchor off the Range:

| Bound in, wind southerly | New chart | Old chart |
|---|---|---|
| merchant brig, at 10:00, 13:00, 14:00 | anchored 1.05 miles from the mark; anchored 0.76 miles from it; aground in the river | aground; lost; lost |
| frigate, the same | aground; anchored at the Range; aground | aground, all three |
| 74, the same | aground, all three | aground, all three |
| **in the harbour** | **0 of 9** | **0 of 9** |
| **aground or lost** | **6 of 9** | **9 of 9** |

- At 04:00 on the new chart, the ebb, the brig, the frigate and the 74 all anchored off the Range, "in port", as at St Malo (carried fault 312).
- With the wind E N E or west none that I followed got in; they were beating when I stopped, or had anchored outside.
- Bound out at 05:00, the brig and the frigate took the ground in the river, on both charts. I stopped before the 74.

### 2. The way in and out, by the game's captain

| The player's ship | New chart | Old chart |
|---|---|---|
| in, wind south, day and flood (brig, frigate; 11:00, 14:00) | **4 of 4 afloat**; one in the river near the mark (and a 74 touched once, 551 m short) | **4 of 4 aground** |
| in, wind south, 05:00, the ebb | both anchored outside | not sailed |
| in, wind W S W | of six: two beating still after five hours, three anchored outside, one touched the Blackstone's reach (205 m off when I looked) | not sailed |
| out, wind N N W and N, 04:00 and 09:00 | **8 of 8 aground**, 11 to 16 minutes from the start | **4 of 4 aground** (N N W alone), 5 to 25 minutes |

- **Afloat all round her swing?** At the mark itself, yes, by the builder's truth 7-1098, which passes. Where the captain truly let go, not by the figures: the ground stands above the brig's or the frigate's keel somewhere on the whole circle in three of the four; the frigate off the Range was clear all round. In twenty hours or more of two tides none of the three I watched touched. The least under any keel was 2.7 m.
- **The rocks, coming in with the pilot:** the Blackstone was cleared by 385 to 436 m and the Homestone by 1,050 to 1,107 m with the wind south. The old chart gave 245 to 259 m and 525 m, and one frigate struck each of them there.
- **Going out** no captain got as far as the rocks. That is carried fault 344. I do not call it worse: every one was lost before too. But on the old chart two of the four had the pilot come aboard and went 0.6 to 0.8 miles, and on this one none went over 0.43.
- **What a pilot adds:** coming in by day on the flood, everything: four of four afloat with him. Going out he never came. I did not try a player's own order for him.

### 3. What a player sees and is told. TRIED by day from six places

- The Blackstone is seen and named from each, with the bearing and distance of its new place. Both castles answer a bearing from each, true to their new places.
- The Homestone is refused: "not in sight (a danger of the chart)", which is right for a rock under water; "where is" it gives its bearing by account.
- The pilot's warnings on the way in fit the chart: "the Blackstone five cables ahead, on the larboard bow; leave it to larboard". The words that do not fit are the two shoulds.

### 4. The shipped day that moves: the new line is true

`channel-east`: "The land is out of sight" at 2,100 seconds, for 2,040. It is night with no moon, and land is seen within one mile. The nearest ground above the tide, by the chart from her own place:

| At | New chart | Old chart |
|---|---|---|
| 2,040 s | 0.95 miles | 1.05 miles |
| 2,100 s | 1.04 miles | 1.14 miles |

Each chart's line is true of its own land, and the new one of cliffs that stand. In the first two hours nothing else differs; I did not sail the other ten.

### 5. The tests-only commit, 2fa6b3f0: a better guard, nothing given up. TRIED

| The lugger's beat | The test as it was | As it is |
|---|---|---|
| one mile, as staged | passes by the builder's word | passes |
| two miles | **passes** | **fails**, on her marks |
| three miles, as it once was | | fails: she is not made out |

It loosens her place at one moment from 1.1 to 1.5 miles, and asks for her four marks within 1.1, which hold every moment.

## Tests

On 24f64e63, by the four files you named (309 tests):

- **The 256 of the fast tier: none failed.** One was skipped. They ran in two parts, since my own time limit cut the first.
- **The 53 slow ones: not finished.** The run of all 309 with two workers had 52 tests done and none failed when its time ran out, some of them fast ones; I cannot say which slow ones it reached. The builder's account has them passing.
- Truths 7-157, 7-563 and 7-200: passed.

## Not checked

The chart's sources and depths; a graphics view of the river; the pinned days; the other eleven shipped days; Windows; a 74 of the world's bound out; the mooring; a pilot ordered to take her out; winds over 12 knots.
