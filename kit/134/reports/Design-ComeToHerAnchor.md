# How a captain comes to his anchor

A design note by package 134's builder, 25 December 2026, for the lead and the owner. It covers carried faults 357, 359 and 371, with 313 and 374 (both built, each as a step of its own) and easy sail (not built) beside them, because they are one subject. Of all this only 313 and 374 are built; the rest is proposed.

## In brief

- **To be read with the foul-water page** (`Report-CarriedFault330-FoulWater.md`), and with this from it: a covered rock near the coast is watched for by nobody, by day or by night (carried fault 367).
- **Today most captains let go their anchor by the depth of water, not by the place.** At 67 of the 127 ports that can happen more than half a mile short of the berth.
- **It fails the other way too.** Where the tide is large the road has more water than the sentence allows, and a ship passes over her own anchorage and nobody lets go (371).
- **He lets go by his own soundings, and not by the pilot's word.** At Ivica a brig ran past the berth and struck with the pilot beside him saying that this was the berth.
- **A captain refused his berth gives no further order,** and she drives on until she strikes.
- **Short of the port it is worse (374).** Where the outer road is too deep for his cable he gives the order again and again, and his state says "at anchor" while she sails.
- **Proposed:** he anchors where the anchorage is, with room reckoned from the way she has on; the lead is his guard and not his signal; the pilot's word that this is the berth is a signal to him; the pilot's charge is done at the berth and not before; and a captain refused comes in again, or anchors where he may.
- **Two commits, and neither needs easy sail.** Easy sail on the way in is a third thing, separate, and is not asked for here.

## 1. What happens today

**He lets go by the depth alone (359).** Nine captains' books hold the same sentence: "at a sounding, if the distance to the anchorage is under 1.8 miles and the depth of water is under so many fathoms and the speed is over 2 knots then come to an anchor". The fathoms are the anchorage's own depth and two more. Nothing in it asks whether she has come to the berth. Where the way in is no deeper than the berth, she lets go on the way in.

- At Dartmouth a frigate lets go between the two castles, 1,206 m short.
- At Falmouth she lets go abreast of the Black Rock, over a mile short of Carrick Road, and swings on to it. That is carried fault 243, and it has no other cause. The evidence: at the four seeds of `prize-home` where she strikes (of 34 sailed) her log has the anchor ordered "by standing order 'the anchorage'", between 17:19 and 17:44, in seven or eight fathoms. She was 223 to 278 m from the Black Rock and over a mile short of Carrick Road, with 34 to 41 fathoms of cable to veer. She struck by swinging, with no sail on her, between 16 and 106 minutes later.

**And it can keep him from letting go where he should (371).** The sentence knows nothing of the tide. The port's file gives the road's depth at low water, the two fathoms added are 3.7 m, and a tide stands higher than that at many places. At 28 of the 124 ports counted there is more water over the anchorage at half tide than the sentence allows. At St Malo the frigate that was refused 280 m short of the mark drifted back over the anchorage itself, in eleven fathoms, and nobody let go: the sentence wanted under eight.

**He has a second and better way (his plan).** At the last leg he orders the anchor when he is within half a mile of the mark, by his account. The sentence goes before it.

**Refused, he does nothing (357).** His plan ends when he gives the order, whether or not the anchor goes down. If the water is too little for her, or the anchoring fails, he has no leg left and no order to give.

**The pilot tells him, and he does not hear (Ivica).** The chart session watched a merchant brig go in there, the wind south, begun at 09:00, with the pilot aboard and the conn his:

| Minutes from the start | |
|---:|---|
| 76 | The last cast of the lead: eleven fathoms. The sentence wants less than nine |
| 78 | The next cast is ordered and not hove: "not hands enough on deck to heave the lead; the watch is bracing the fore topgallant yard" |
| 80 | The pilot: "this is the berth ... let go when you please" |
| 82 | "Shoal water, one fathom and a half, two cables ahead" |
| 84 | She strikes, 365 m past the berth, at four knots and a half |

The same brig begun two hours sooner had her cast in time, and still came to rest 300 m past the berth. Nothing in the captain's book or his plan reads what the pilot says.

**The pilot calls his charge done** when she is brought up within two miles of any of the port's places, and names the nearest as the place where she lies.

**The water is asked in two ways that do not agree.** When a berth is chosen, she must float with a fathom under her at the lowest tide the place ever has. When the anchor is to go, the captain takes the last cast, less what the master reckons the tide will fall to the next low water, and asks for the same fathom. So a berth can be passed by one and refused by the other. That is the second cause of 357: at St Malo the ships were refused over a patch of 5.8 m, on the way to a road that has water enough.

**Short of the port, he orders it again and again (374).** At three places a captain stops before he is in: at the outer road for the tide, as far in as the wind serves, and where he is told to stop. At each he gives the order to anchor without asking whether there is ground within his cable, and from that minute his state says "at anchor". Refused, he gives it again at his next look. A schooner bound for Gibraltar by night, wind SSW 12 knots, on the chart's branch: 30 orders in five hours, 27 of them refused. Bound for Tarifa, wind W: 16 in an hour and a half. While that state stands, a ship put to sleep is laid at anchor where she is, whatever is under her.

## 2. The count

By the chart of the trunk c1c9e62d, at low water, along each port's marks from the sea to the anchorage.

| The sentence is true | Ports of 127 |
|---|---:|
| somewhere more than half a mile from the berth | 67 |
| somewhere more than a mile from it | 53 |
| over a quarter or more of the way between 1.8 miles and half a mile | 53 |
| over half or more of it | 42 |
| over nine tenths or more of it | 19 |
| nowhere at all | 11 |

**The chart session counted it another way** and found the same: at half tide, along the ways in of the 96 ports that have one, the water is under the sentence's figure more than a quarter of a mile short of the berth at 64, and more than half a mile short at 50 (`ports-short.txt`, on `claude/charts-kit`).

It needs a cast at such a place as well. So 67 is where it can happen and 42 where it is likely.

- **Falmouth's figure is fourteen fathoms,** not the twelve of a silent file: its port file gives no depth, but the chart's Carrick Road has twelve, and two are added. Only three ports have no depth anywhere and take the twelve: Oporto, Royan and Setubal.
- **At three ports the sentence is never read,** because the anchorage's name has a comma in it: Cartagena, Oristano and Palma. There the captain already anchors by his plan.

**The files' figures and the chart do not agree either.** At 76 of 127 anchorages the chart's depth is more than a fathom from the port file's and more than a quarter of it: 17 have more water by the chart and 59 less. Falmouth has 7.1 m for 12, Bona 7 for 14, Lisbon 7.2 for 13.7, Naples 11.2 for 16. (The chart session's count of 25 December.) Where the road is shoaler than its figure, a rule of "the figure and two fathoms" must let go too soon, whatever the ship does. The files' figures are the pilots', at low water of springs.

**In the 49 shipped days.** Of the 49, thirteen have a ship at full detail that comes to rest near a port in the hours sailed (six to twenty-four). The sentence gave the order in two, and in both it was wrong:

| Day | What the sentence did |
|---|---|
| `prize-home` | The player's Amazon lets go by it off Falmouth, 2,742 m from Carrick Road |
| `dispatches-falmouth` | The Sherbourne is going **out**. She has weighed at Plymouth for the sea, and eight minutes after she is under way the sentence brings her to an anchor again, 1,242 m from the anchorage. Her order to get under way is put by, and she lies there for the rest of the day. The sentence does not ask which way a ship is bound |

In ten of the others the captain's own order brought her to, or a sleeping ship's plan did: `biscay-south`, `captive`, `channel-east`, `gate-5b-passage`, `gate-5b-passage-schooner`, `leak`, `lugger-roscoff`, `smack-falmouth`, `strait` and `the-channel-observed`. In the last, `merchant-schooner-plymouth`, nobody anchored: the São Pedro took the ground off Plymouth at 2 hours 4 minutes, was off again 43 minutes later, and was still near there when the day ended.

## 3. St Malo: why two ships still ran over

Two of the chart reader's eleven were lost at St Malo even with 313's mend. Neither was the sentence's doing at first: both had the captain's own order, within his half mile. It came too late, for two reasons.

**The road of St Malo has two marks in the staged step (ffb07a4a).** The port's file puts the anchorage in the middle of the channel. The chart's own feature of that name, `st-malo-road`, was left where it was, 483 m to the eastward. The captain measures to the chart's name. No other port has the two a cable apart. This is carried fault 363, and it is settled: the chart session makes one mark of the two, at every port, with a test that holds them together. The other guard, that a captain measures to the mark in his own plan, is in the first commit below.

**Half a mile is too little with the tide under her.** From the order to the anchor going down the brig ran 670 m at 5.6 knots over the ground. The 74 ran some 900 m at 6 knots and still had not rounded to. That is four to five minutes of her way.

The two ships, sailed again with the chart's mark laid where the port's is:

| Ship, hour, wind | As the stage was | With 313 | With 313 and the mark in its place |
|---|---|---|---|
| merchant brig, 03:00, NW | lost | lost | **at anchor, 385 m from the mark** |
| 74, 14:00, N | lost | lost | lost |

The 74 is fault 357 whole. She ran by her berth in rounding to, could not get back to the water she had chosen, and gave it up. For 29 minutes nobody gave an order. Then the sentence gave her three more to anchor, in six fathoms, in five and a half, and at last where she struck. At low water there would have been half a fathom at the first of those places and none at the second.

**The chart session sailed a frigate there too,** at 14:00 with a north wind and the mark in its place: refused at 12,140 seconds, the anchoring given up at 12,740, no order from her captain for the next fifty minutes and more, and aground at 16,750, 987 m past the berth. That is 357 with nothing else in it.

### Three scenes more, from the readers of the prize and of the ways out

| Scene | What happened | Where it belongs |
|---|---|---|
| **An anchor in an open road.** A prize let go off Falmouth in a fresh breeze or a gale blowing on shore (one seed each at 26 and 36 knots; the trunk does the same) | She anchors in the road as she should, and still ends aground. At 22 knots she lay safe | Neither commit. She did what a captain would do, and the road is open to that wind. The game may let her be lost so |
| **The land known by account alone.** Wind south, 26 knots, one seed: her tack waited behind the reefing for want of hands, 12 minutes after she was let go a mile off Lowland Point | She struck | Neither. Her captain now takes the land by sight as well as by account (221), which gives him the time she lacked |
| **Weighing at Dartmouth.** A ship casts from her berth, and is ashore on the pilot's course before any mark of the channel can guide her | Ashore | Not this note. The course out in the port's file is the chart's to set. How she casts and gathers way in a narrow place is a page of its own, if you want one |

### A road close under the land: Santa Cruz de la Palma

The road is ninety metres from the shore, with a hundred fathoms and more half a mile off. A schooner was sailed in from four miles off, 12 knots of wind from six quarters, begun at 20:00 and at 09:00: twelve runs.

| | Took the ground | At two and a half knots or more |
|---|---:|---:|
| Before 374's guard | 10 of 12 | 8, the most seven knots |
| With the guard: he asks for ground, and orders once, over the first that serves | 10 | 6, the most six and a half |
| With the guard, and her way taken off first: **as 374 is named** | 5 | none; the most one knot |

**In the six the order was right and came too late.** From the order to the anchor going down is four to six minutes with the hands free, and she runs on all that time. The chart session read the same at Lipari and Villa Franca.

**The third row is in 374's gate** (`docs/design/Report-CarriedFault374.md`, section 3a), because the guard alone left one ship ashore that the trunk had safe: come off the deep, with the shore ahead of her nearer than she runs in ten minutes, he heaves to first and anchors when her way is off; still over the deep, he does so when it is nearer than she runs in five. It asks only a captain who comes in over the deep. One with ground under him from the first anchors as he always did, and that is most of them: item 2 of the first commit below is for him, and should ask the shore ahead of her as well as the mark.

**The five that remain** lay at their anchors and swung or drove on to the ground, at a knot or less, ten minutes to an hour and twenty minutes after it went down. She veers five times the depth, and the shore is nearer than that. That is the scope for the berth, which nothing in this note mends yet.

**An order to heave to no longer waits behind a cast of the lead** (carried fault 413, in the same gate). A tack and a wear still do.

### A mark moved farther in: Aix (carried fault 418)

The chart session moved the mark of Aix 1,150 m further in, to where the road is, and seven of twelve captains went ashore. Nothing of the captain's had changed. The sentence in his book lets him order his anchor when the mark is under 1.8 miles off, and that point, moved in with the mark, now falls on the flat. **So the sentence works by chance of where the mark lies,** and a right mark can make it worse. That is 359, and the third way in which the sentence fails him, after "too soon" and "never". I have the case from the lead and have not sailed it. It should be sailed with the first commit: twelve captains, the mark where it now is.

### Aground before any order: Messina and Santa Cruz de Tenerife (carried fault 436)

Found with the roads of 374's guard, 25 December. A schooner from four miles off the road, by night, the wind fair, 12 knots: she takes the ground under way, and her captain has not yet ordered an anchor.

| Port | Where she struck | Way on her |
|---|---|---:|
| Messina | On the Braccio of San Raineri, the arm that closes the harbour | 4 knots |
| Santa Cruz de Tenerife | Five miles from the road | 5½ knots |

The captain without 374's guard and the captain with it do the same. **Neither commit of this note mends it,** and nor does any rule for the anchor: she never came to where one is ordered. It is the finding of her way in. The lead has numbered it with this note. My advice is that it be judged with the finding of the passage, and that these two runs be sailed again after each commit here only to see that they are no worse.

## 4. The first commit: he anchors at the anchorage (359)

1. **The sentence is struck from the nine books.** The order is given in one place, the captain's last leg in. So a ship going out is never brought to by it, and no depth can keep her from letting go at her berth. That is all that 371 wants.
2. **He gives it by the room she needs:** what she runs over the ground in five minutes, never less than a quarter of a mile nor more than a mile, measured along the marks to the mark in his own plan, which is the port's, and not to a name on the chart (363's second guard). A ship going fast orders sooner. If the mark comes abeam he gives it at once.
3. **The lead is a guard, both ways.** Within that room, if the last cast and the master's tide give too little water for her at low water, or more than her cable serves, he does not let go there. He stands on while he is short of the mark, and otherwise does as in the second commit. **Both askings use one tide:** the depth at low water of springs, whether it comes from the chart, the file or a cast less the master's tide over that datum. The master reckons that height today, for laying a cast on the chart. A figure from a port's file is taken as at that datum and the tide is added.
4. **The pilot's word is a signal.** When a pilot has the conn and says that this is the berth, the captain gives the order at once, whatever the last cast was, unless the guard of item 3 forbids it. A cast that was ordered and could not be hove does not hold him back.
5. **The pilot's charge is done at the berth.** He asks for his boat when she lies within half a mile of the anchorage, or in the mooring. Brought up short of that, he says so and by how much, stays aboard, and will take her up when the tide serves. If she has not weighed by the end of the next tide that serves, he asks for his boat and says that she lies short of the road by her captain's choice.

## 5. The second commit: he acts again when he is refused (357)

1. **His plan ends when she is brought up,** not when he gives the order.
2. **He says so,** with the reason: "There is not water for her here at low water. We haul off and come in again."
3. **He stands off** to the last mark he passed coming in, by the pilot if the pilot has the conn, and comes in again with more room.
4. **Refused a second time,** he anchors at the first place on the way out where the water serves her, and says that it is not the berth. If there is none within the marks he goes to the outer road.
5. **Two tries, then the road.** He does not go round for ever.

## 6. What is one change, and what is separable

| | What it moves | Needs |
|---|---|---|
| **313,** the anchor before the lead (built) | An anchoring ordered with a cast in hand: up to four minutes sooner | nothing |
| **St Malo's mark** (the chart's data) | St Malo alone | nothing |
| **359 with 371,** the place and not the depth | Every arrival, at any port, of a ship in full detail with a captain of the game's. She lies nearer her berth, and later | nothing; it is safest with 357, because at the 67 ports he goes farther in than he did |
| The pilot's charge | His words, and when he leaves her, at a ship brought up short | 359, or he would stay aboard at half the ports |
| **374,** a place where his cable cannot reach (built, a step of its own) | Every captain who would anchor over the deep, at a road or at the anchorage itself. He asks what the forecastle asks; refused, he stands on for the place, anchors over the first ground that serves, and if he comes up with it and finds none he lies to and looks again each glass. His state is "at anchor" when the anchor holds her | nothing |
| **357,** he acts again | An anchoring refused or failed at the berth | nothing; it is the only one of these that saves the 74 |
| **Easy sail** on the way in (313's half 2) | The speed of every arrival, some minutes longer | nothing, and nothing needs it |

**So 359 with the pilot's words is one change, and 357 is a second.** They can be made and judged one after the other. I would not ship 359 long without 357. **374's guard stands alone and can go before both:** with it, the schooner for Gibraltar gives one order, which is carried out, two hours and a quarter later than her first anchoring today and 1.8 miles from the road instead of under half a mile.

**Not changed by any of these:** a ship in far detail, who lies at her berth as the plan has it; a player's own order, which if refused stays refused with its reason; and the wait in the outer road for the tide, which is carried fault 312 and has its own page.

## 7. Is easy sail wanted as well?

**Not for these faults.** Easy sail gives her less way to lose. The room reckoned from her speed gives the same by ordering sooner: five minutes is 860 m for the brig, who ran 670, and 930 m for the 74, who ran some 900.

What it would add is a margin where the reckoning is wrong (a gust, a stream that turns). One limit is known from the prize, who has it already: by the wind she must keep her courses, or she cannot lie her course. **So this note does not ask for it.** If the 74 of section 3 is still lost with both commits in, it comes back with figures.

## 8. Trials before either is named

- **The figure to beat: 16 ashore of 42.** The chart session's captains bound in at 42 ports, on the chart with carried fault 352 mended (`kit/f352`, on `claude/charts-kit`). Ten of the sixteen strike a mile or more from the road, and those are another matter.
- La Palma's twelve runs, above.
- Dartmouth's frigate and merchant brig, and the four Amazons of `prize-home` at seeds 3, 53, 1805 and 9001.
- St Malo's eleven, with the chart's mark mended. The 74 at 14:00 is the hardest of them.
- Ivica's merchant brig with the wind south, begun at 07:00 and at 09:00, and what 313 alone does for her (not tried yet).
- One port of each kind: a berth deeper than its way in, a berth shoaler than it, a bar, and a mooring.
- The shipped days that anchor, old beside new, and every pinned truth with an arrival in it, counted.

## 9. To be ruled

1. **The pilot at a ship brought up short:** he stays until the end of the next tide that serves (proposed), or goes at once and says that she lies short.
2. **After two refusals:** the first good water on the way out (proposed), or always the outer road.
