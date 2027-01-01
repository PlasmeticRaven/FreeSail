NOT YET for `9e21b90dfa2c2bb8ff23dce0929d4b1809b37e29` (Falmouth's way in, carried fault 566): TWO MUSTS, both a ship lost on the Black Rock that the trunk brings in.

Reader by play, 1 January 2027. Sailed merged onto the trunk `1eed84bda`, beside that trunk alone; 12 June 1805, twelve knots, no gusts. The game's own pilot and rules captains only. Scripts and every game's record: `reader/falmouth-71/`.

## MUST 1. From the east, under the pilot

From 50 08 N 4 54 W: eight games in which the trunk berths her and the hash puts her on the Black Rock. Wind SE: the frigate at 10:30, 11:30 and 12:30, the schooner at 12:30 and 13:30; SSE: the frigate at 12:30; S: the frigate at 12:30 and 13:30.

He takes her west to the outer road first. There the mark is behind her, to the north-east, past the rock. He counts it astern and so passed (`_conn`: abaft, within six cables), steers NE for Carrick Road across the rock, warns of it at three cables and at two, and holds on (`why.py`). On the trunk the leg runs west of the rock and he leaves it to starboard.

**No mend of mine cures it.** I tried two ways of not counting the mark passed there (the second is `mend-that-fails.diff`): he turns her back for it, and she is on the rock all the same; at the outer road with the wind in the south she is too near. A ship from the eastward has to go straight for the mark. The report says that standard case 7's successor does this (he leaves a mark for the next that she can fetch). So: the two together, and these eight sailed on them.

## MUST 2. From the south, a merchant brig under a rules captain with the pilot aboard

From 49 54 N 5 04 W, wind SW, 11:30: aground on the Black Rock at 222 minutes; on the trunk she is at anchor in Carrick Road at 245 (`brig.py`). The captain's own line "the anchorage" has her coming to an anchor in the mouth, between the outer road and the mark; the pilot goes on conning; the way comes off her, and she drops back to the north-west, onto the rock.

## The tables

**In, under the pilot** (given to him at the start; "come to an anchor" at his word of the berth): 168 games on each tree: the lead's 48, and mine to measure the must, 120, chosen in the winds from SE to W where there was something to find. So the sums are no rate.

| | trunk | hash |
|---|---|---|
| berthed | 69 | 66 |
| waiting at anchor outside, or at sea | 37 | 41 |
| aground on the Black Rock | 12 | 8 |
| aground after his word of the berth, coming to an anchor | 14 | 15 |
| aground elsewhere, before it | 36 | 38 |

- **What the mark does well:** from the south with the wind W the trunk puts eleven on the rock and the hash none.
- **With the wind E** at 11:30 four that the trunk berths wait outside, from the south and from the east, frigate and schooner. At 05:30 they are berthed on both. The builder says so of the wind E.

Of the lead's 48 alone: trunk 18 berthed, 22 outside, 8 aground; hash 15, 26 and 7.

**In, under a rules captain,** sixteen hours allowed. The schooner from the south, from the east and from the mouth, 36 games; the brig from the south and the east, 19 games: I stopped her there, with the must found.

| | schooner, trunk | schooner, hash | brig, trunk | brig, hash |
|---|---|---|---|---|
| at anchor in Carrick Road | 5 | 1 | 2 | 1 |
| at anchor in the mouth or the outer road | 7 | 15 | 0 | 1 |
| at anchor outside, or at sea | 20 | 20 | 15 | 15 |
| aground on the Black Rock | 3 | **0** | 0 | **1** |
| aground elsewhere | 1 | 0 | 2 | 1 |

**Out, from Carrick Road for Brest,** schooner, brig and frigate, six winds at two hours: **36 of 36 the same on both trees, to the minute and the place.** The builder is right.

## The player's own way

- **`take the pilot` at his hail, wind SW:** hailed at 31 minutes, aboard at 33, his word of the berth at 86 (81 on the trunk), round the rock by the eastern channel. At wind W both trees berth her, and she takes the ground after, coming to an anchor. My own courses lost her before his hail at wind S and E, on both alike.
- **The mark is not shown to a player.** A port's tracks are read by the pilot and by the rules captains and by nothing of the page or the chart. A player hears of it only as the pilot's words, "steer NNE for 50 08.54 N 5 01.50 W".
- **By her own courses,** shaped again with a fix every five minutes: outer road, then Carrick Road, is on the rock in four winds of five. With the mark between, she comes in safe at SW, S and W and is on the rock at E. At NW she grounds elsewhere, either way.

## SHOULDS AND EDGES

- Four schooners that the trunk's captain brings to Carrick Road (E three times, SW once) and one at W bring up in the mouth instead, 1.2 to 1.4 miles short, one of them 210 m from the rock, and count themselves in port. The line "the anchorage" (under 1.8 miles and in soundings) is met sooner on the deeper way in.
- The mark by a name ("the eastern channel"), for the pilot's words and the chart.
- Ships going aground after the pilot's word of the berth, under plain sail before the wind: the trunk's, as often there.

## NOT CHECKED

The chart and the tests (the chart's reader has them); gusts, other strengths of wind, night; the brig's other 17 games; the joining with standard case 7's successor.
