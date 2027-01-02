# Report: carried fault 571, a wear queued for a course she has come round to

*The chart session, 1 January 2027. The mend is 83335b2c and its successors on `claude/charts-st-malo`, which answer the musts of its readers: the captain's
last course. On the trunk, apart from standard case 7's; either merges without the other.
Code: `freesail/orders/navigation.py` (`course_laid_meanwhile`, `belay_for_a_later_course`, `give_judged_course`, `let_go_held_course`, `manoeuvre_ordered`,
`last_course_given`, `point_by_rule`, `hold_behind_work`, `keep_course_pending`, `watch_the_stern`; and for carried fault 650 `_water_for_her`), called from `orders/verbs.py`, `orders/ground_tackle.py` and `evolutions/runner.py`;
`TackScript._to_the_course` and `CourseToSteer.heading` in `evolutions/scripts.py`. Tests: `tests/test_queued_wear.py`, seventy-five, and one in `tests/test_ships.py`.*

## The rule, in three sentences

**The last order the captain gives is the one she obeys: whatever waits, or is held, for the course before it is belayed or let go, by whatever door the later order comes. A course she cannot have at
once, because she is going about or is to be, is held, and is hers when she has come round and the helm alone lays it, or she has the way to go about for it. A point to keep her sails full or
clear of a sail, given by the book or a rule, is no order of his.**

## The fault, by a player's own orders

A frigate at anchor in Carrick Road, a fair northerly, twelve knots, 14 June 1805, ten in the morning.

1. `get under way`. The anchor comes up, and the hands are at it for four minutes and more.
2. `steer SE by S`, for the eastern channel. "She is worn round for it. 'Wear ship' will follow 'get under way', which the
   hands are still at."
3. `steer SE by S` once more, a minute later. The same words.

On the trunk two wears wait. The first takes her round to her course in six minutes. In the same second the second begins, takes
her off it again through west, and **she is on the mud of the western shore fifteen minutes after the first order.**

The pilot does the same to her: he gives his course again as the bearing of his mark draws (two of the hundred games
at Falmouth in case 7's report).

## The cause

A course across the wind is the helm's order, and how to get there is the engine's judgement: it puts a tack or a wear in the
hands' queue. The judgement is made when the order is given and never again. By the time the turn comes she may have
been worn by the one before it, or have come round of herself, or been boxed off.

## What is done now

When the turn of such a tack or wear comes, the course is looked at once more:

- **The helm alone lays it:** the manoeuvre is let go, the helm has the course, and the log says so: "The wear is not wanted: she lays
  SE by S (146°) by the helm." The hands are piped down if nothing else wants them.
- **The course lies too near the wind, and she lies by the wind on the tack it was for:** let go; "she lies by the wind on the larboard tack".
- **Her head is nearer the wind than she lies close-hauled:** her sails do not draw and the helm lays nothing. The manoeuvre is hers still
  and is begun, as before; unless a boxing off waits behind it, ordered later, which fills her on the tack of her
  course: then the manoeuvre is let go, she is boxed off, and **the course is held for her and given her after it.** (At first it
  was let go with nothing held, and boxed off she was kept by the wind for good.)
- **The course still lies across the wind:** begun, as before. Across her stern too, by however little: the helm turns her eight points through the wind's wake by itself, and her yards stand for the old tack. In the earlier forms the wear was let go there: weighed in Carrick Road, `steer SSW`, 45 s, `steer SE`, she was taken
  aback and was on the mud in 23 minutes, where the trunk wears her and she stands out. Found by sailing the grid against the trunk; a test holds it.

## The last course the captain gives is the one she is left steering

The reader's must on the first commit. It gave the helm the waiting course only where the helm held none on that tack, and took any it held for
a later order. It may be an earlier one. Nothing recorded which order came last, so the rule guessed.

**Nothing has to be guessed if only the last order waits.** An order to the helm, once it is taken, belays every tack or wear not yet begun
for another course, and the log says so: "Belayed the wear for SE by S (146°), not begun: she is to steer SW (225°)." So when a turn comes, what has
waited is for the last course given, and that course is always given to the helm. "She lays" is said of nothing else. It is the rule
a course held for want of way has gone by since package 37m.

The reader's four, in Carrick Road with a fair northerly, a minute apart while the hands are at the anchor:

| Orders | 83335b2c: steers, and says | Now: steers, and says |
|---|---|---|
| `steer SE by S`, `steer SSE` | 146°; "she lays SSE (158°)" | **158°**, one wear; the wear for SE by S belayed |
| `wear ship`, `steer SE by S` | 67°; "she lays SE by S (146°)" | **146°**; worn by name, then "she lays SE by S (146°) by the helm" |
| `steer SE by S`, `steer SW`, `steer SE by S` | 225°; "she lays SE by S (146°)", twice | **146°**; the first wear belayed, and she is worn for the second, from SW across her stern |
| `steer SE by S`, `steer SW` | 225°; "she lays SE by S (146°)" | **225°**; "Belayed the wear for SE by S (146°), not begun: she is to steer SW (225°)." |

What counts as a later order: a course by the compass or in points, `keep her full and by`, a word to the wheel, a course shaped, a chase's, a
station's. What does not: the same course given again (the wear waits on), an order refused, and what the helm does of itself (putting
her by the wind till she has way for the course). Until she is wearing, whether the wear waits for its turn or for its hands, a later course belays it. Once she is wearing, a later course on the tack she is going to is handed to the wear, as
before this fault.

## A course given while she is being put about

Two more were lost on the trunk, and were met by the sequences below. Both are mended here.

- **A course on the tack she is leaving.** `steer SE by S`, and 45 seconds on, with the wear begun, `steer W by N`. The helm took it and the
  wear took the helm: she ended on SE by S. Now it is held: "she is to come round first". When the wear or the tack is done the course is judged
  again, and she is put about for it if it wants that.
- **A course on the new tack, given as her head pays off after stays.** The tack had taken its course a moment before, and ended on that one. Now it takes the later.
- **Come round, she wants way before she goes about again** (the chart's reader's must). Larboard tack at sea, `steer NW`, two minutes, `steer NE`: she tacked, was worn in the same second with no way
  on her, "Could not wear", and was going astern three quarters of an hour on. The course is given her at once if the helm lays it. If she must be put about or worn for it she has **three knots of headway** first, or a knot
  for three minutes. Those are the figures a course held across the wind's eye has waited for since package 37m (`PENDING_STAY_KN`, `STAY_WAIT_S`): a tack wants two knots, and at two just gathered the frigate missed stays. They are of her way and not
  of her kind; the games by lot below ask six kinds of them. Now: NE at 3 knots, 5 min 48 s after the first order, and by the wind on the larboard tack at the end.
- **A tack for a course given up ends by the wind.** Put about for W by N, and SE by S held, she was brought to W by N all the same, lay aback, and never had the way for the other. (That a tack for W by N
  alone leaves the frigate aback for half an hour is the trunk's, and is not touched.) A fore-and-after that will gybe for the course wants no way, and her tack is left as it was.
- **A course given while a tack or a wear by its name waits.** The schooner: `steer NE`, 45 s, `wear ship`, 45 s, `steer SE by S`. She came round to SE by S and the wear took her off it for good. The wear is the captain's and is done; the
  course is said to be "given her again when she has gone about by the order that waits", and is.
- **A course given while she is to be boxed off,** the same. The boxing off ends her by the wind, and took the course from her: the schooner aback, `box her off` still waiting for the hands at the mainsail, `steer S`, and she lay by the wind on ENE for good, on the trunk too (found by the games by lot). Now: "It is given her again when she is boxed off."

## A held course is let go by whatever door the next order comes

The must of the second reading. `steer SE by S`, 45 seconds, `steer W by N` (held for her till she is round), half a minute, `shape a course for Ushant`:
she ended on W by N, where the trunk steers the course shaped. So she did with `bear away two points`, and with `let go the anchor` she was worn at
her anchor. The lead's rule: **a held course is let go by every order that gives her another course or ends her sailing, by whatever door it comes.**

There is one function for it, `navigation.let_go_held_course`. The doors were found by one search of `freesail/`, for every place that gives the helm a course or starts a
manoeuvre:

| Door | Where it is let go | The test orders |
|---|---|---|
| a course by the compass; full and by; a word to the wheel (`helm a-weather`, `steady`, `luff`) | `verbs._put_the_helm` | `steer S`, `keep her full and by`, `helm a-weather` |
| points, while she is being put about | the same | `bear away two points`, `steer two points to larboard`, `steer ten points to larboard` |
| a course shaped, or a way by marks | `give_judged_course` | `shape a course for Ushant` |
| a chase | the same | the function itself, with a course held |
| a station | the same | the same test |
| the pilot | he gives his orders as the captain does, by `steer` | as the first row |
| a manoeuvre by its name | `manoeuvre_ordered`, from `verbs._ship_evolution` | `heave to`, `lie a-try`, `scud`, `tack ship`, `wear ship`, `box her off` |
| an anchor: `let go`, `come to an anchor` | the same, from `ground_tackle.execute` | `let go the anchor`, `come to an anchor` |

Each was ordered half a minute after W by N was held, and the log read for twenty-five minutes: W by N is given her by none.

**Her sailing ended, a tack or a wear waiting for a course is belayed too:** `heave to`, `lie a-try`, `scud` and the anchors. "Belayed the wear for SE by S (146°), not begun: she is to be hove to." Left waiting, it was worse than wrong. The whole run found a
brig in a gale whose captain shaped a course and then lay a-try: the tack's turn came first, the helm was given the course, refused it ("She is hove to; fill away before giving her a course"), and **the game stopped with an error**. That was in the first commit as well.

**Points are reckoned from the course she was last given.** While she is being put about her head is on its way from one course to another, and the helm's own course
is the manoeuvre's. `bear away two points` was reckoned from that, said, and lost, on the trunk too. Now it is two points from the last course given (the one held, or the one she is being put about for; put about by
name, the course she will lie by the wind), and is judged and kept as any course is. One assertion of `tests/test_ships.py` held the old way ("left to the helm as it always was") and is turned: `bear away a point`
in the middle of a tack for SW is now "steer SW by S (214°)", and she ends on it.

**Not a point by the book or by a rule.** Two pinned days showed it. The starter book's "keep her full" (the wind forward of 55 degrees, bear away one point) fires in every tack, her sails shaking: taken for a course it ended each tack
a point off the wind. And the rules captain bears away two points by the rule of the road, in the same second in which he shapes the leg he is to tack for: the convoy's commodore stood on to the westward. Both are left as the trunk has them: they belay nothing, and a course held stays held.

**A course dead before the wind lies on either tack** (the chart's reader's find; the trunk's own, and mended here by the lead's word, one line in `CourseToSteer.heading`). Wind at N, going round from the starboard
tack to the larboard: `steer SE`, half a minute, `steer S`. The course's side of the wind was read as minus a half turn, "on the other tack", and she was left full and by on ENE. Within half a point of dead
astern a course is hers on the tack she has. The reader's five and a course a point off on each side, which still wears to its own side, are tests.

What is left as it was:

- A course held **for want of way**, not for a wear, is not let go by points: she bears away to get the way. That is package 37m's rule, and its test.
- A word to the wheel lets go the held course, and does not stop a wear in hand. So on the trunk.
- A way by marks whose mark is reached in the few minutes a course is held gives her the next mark's course over it. By reading, not sailed.

## An order refused her is none of hers

The must of the officer's reader on 8db63530. The frigate weighed in Carrick Road with a fair wind; `steer SE by S`, and the wear for it waits; half a minute on, `shape a course for Ushant`. The course shaped was refused for want of room to wear, and the wear was belayed all the
same: "she is to steer S (176°)", which she was not. She was ashore at thirteen minutes, where the trunk wears her to SE by S and stands out. Now **a course refused for want of room to wear belays nothing and lets go nothing held** (`Judgement.refused`, asked once, in `give_judged_course`: a course
shaped, a chase's and a station's come by it).

`moor` is the same rule. It is for a ship at her anchor; under way it is refused when its turn comes, and had belayed her wear at once. It belays nothing now.

## The owner's road out of Falmouth: carried fault 650, mended here

**`get under way`, and as she weighs `shape a course for Ushant`, with no second word, put her ashore in ten to seventeen minutes, on the trunk too.** "There is no room to wear with the land about Trefusis Point half a mile under her lee: she is kept full and by on the starboard tack to claw off." Any land
from abeam to abeam to leeward counts within two miles, which in a harbour is always so; and the land she was warned of was the land right ahead, on to which she was kept.

It rides this commit because its cure is the same judgement: a course not given for want of room must leave her with one she can stand out on, and say so. So before she is kept by the wind to claw off, the chart is asked at her own account whether that tack has water. Where it has, nothing is changed. Where she
would be on the shoal within the two miles, **she is given the nearest course to the one wanted that has water for her, and is told so:** "S (176°) lies across the wind from her head, by the stern; by the wind on the starboard tack she would be on the shoal in half a mile, and she is given SE by S (142°), the most water for
her, a mile of it, by the chart: she is worn round for it." The courses are tried by half points to either side, from where the wear will leave her, a cable clear of every danger and half a cable of water to either hand, at low water. She stands out by the eastern channel, between the Black Rock and St Anthony's Head. When she
is clear her captain shapes his course again.

| Falmouth, the frigate, 12 knots | the trunk | now |
|---|---|---|
| wind N, 4 minutes after the anchor is aweigh, for Ushant, and for Plymouth | ashore, 13½ minutes, both | out |
| NNE (20°), 4 and 6 minutes | ashore, 13½ and 11½ | out |
| NE, 4 minutes | ashore, 13½ | out |
| N, 7 minutes, two cables from the western shore | ashore, 10½ | ashore, 19½ |
| `steer SE by S` and then Ushant | out, on SE by S | out, on SE by S (142°) |
| the reader's forty-eight roads (N and NNE; three courses first, and then Ushant or Plymouth) | 30 ashore | **6 ashore, every one of them ashore on the trunk** |
| Plymouth Sound, wind N, NNW, NNE, `steer S` and then Ushant, the frigate and the merchant brig | out | out |

From the Sound with the wind NNE, `steer S` and then `shape a course for Falmouth`, both ships go ashore here and not on the trunk. The course, W by S, is given her, and lies over the land, which the answer says ("the line crosses the land about Cawsand"); the trunk said it too and lost it behind the wear for S. It is her captain's last order.

**The five shoulds of the officer's reader (VERDICT-80):**

1. The answer says how much water she was looked at to have: "the nearest to it with 2 miles of water for her".
2. Where the course given is the one he shaped, it says so: "NW by W (304°), the course itself, with 2 miles of water for her".
3. **Told of the shoal before her, she is not kept by the wind towards it till the sail she is making is set** (the helm's care in going about, package 133): she is worn round at once. The reader's four such games, each ashore in five to twelve minutes here and on the trunk, and two more of the draw (541 and 349 seconds), are
   afloat an hour on, all six; the nine others tried again end as they did. A test holds it, off Lowland Point.
4. "In no distance" is said in cables: "she would be on the shoal in a cable".
5. Not built: the merchant brig in Carrick Road, the wind NNW, four and seven minutes after she is aweigh. Where a wear would leave her, two cables on and two to leeward, is the bank itself, and no course from there has more water than the one she has. She wants her anchor, and that is the captain's.

## Every sequence of two courses, and a sample of three

`steer` two and three times, 45 seconds and two minutes apart, from ten courses round the compass: the ninety pairs, and forty of the eight hundred threes drawn by lot. Twelve knots at north, the frigate, each game sailed three quarters of an hour more or till she grounds.
**1,040 games.** (The last mend, of a wear across her stern, touches the nine games in which a wear had been let go; those nine were sailed again on it, and the rest stand.) (The 583 of the earlier form were a part of them. Its count of 576 was too good: it took a ship by the wind on the tack of her last course for right, and did not ask whether she had way. The reader found one that lay astern.)

| Where the orders begin | games | on her last course | not |
|---|---|---|---|
| As the anchor leaves the ground, or three minutes and a half after | 260 | 259 | 1, and said: SE by S, NE, SW, two minutes apart: held for her till she has way, and she has none yet |
| The first before it has left it, the others after | 260 | 260 | 0 |
| At sea, starboard tack | 260 | 260 | 0 (four of the seven before, NE and then NW, were these) |
| At sea, larboard tack | 260 | 257 | 3: NE, and two minutes after NW, W by N or SW: "Missed stays", and she keeps the course before it. So on the trunk, by the lead's ruling of 4 December on a tack that misses |

**Of the earlier form's seven, three are left.** In 38 games more she has her last course and no way on her: no going about was ordered or it was done, her yards are not trimmed, and the trimming is her captain's. The 34 of them at sea were sailed on the trunk as well: 32 end there the same, and in two the trunk has lost the course.

**Aground.** 357 of the games at the anchor end ashore, and every one was sailed on the trunk: 20 are afloat there, and in each of the twenty the trunk has lost the last course and is steering another. Carrick Road has no water to the SSW, SW, W by N or NW. No game is aground here
that the trunk, steering the same last course, keeps afloat.

**Two of them are sooner than that course alone would be:** W by N, S by E, and then NW or W by N, two minutes apart: aground at 8 and 7 minutes, for 31 and 17. The last comes half a minute after she has begun to wear for S by E: she comes round for that, is worn back, and the two wears carry her over the ground between. The log says each.
**What a captain has to do to avoid it is to give the last before the wear begins.** The game with NW, given at five times after S by E:

| NW given after | The wear | This code | The trunk |
|---|---|---|---|
| 45 s, 75 s | not begun: belayed | aground at 34, 33 min | NW lost: on S by E, afloat |
| 90 s, 2 min, 3 min | begun: she comes round first | 10, 9, 8 | the same |

On the trunk he has to give NW again when she has come round, or it is never hers; and then she is aground at 11 and 10 minutes. A seaman would right the helm half a minute into a wear and not go clean round. That is not built, and is the lead's to number.

## Games by lot, six kinds of ship

By the reader's own script (`reader/queued-wear-35/seq37.py`), with other seeds: two to five orders drawn by lot, among them words to the wheel, points, a heave-to, a tack or a wear by name, the last a course; 2 seconds to two minutes apart; at the anchor and on both tacks. The frigate, the topsail schooner, the lugger, the xebec, the tartane and the cutter, forty each.

| | on the trunk | here |
|---|---|---|
| not on the last course given, of 240 | 37 | 9 |
| aground | 37 | 36 |

Each of the nine ends the same on the trunk: six missed stays, or were refused the order; two (a wear that failed, a lugger full and by on the tack of her course) are in order; and one is the schooner boxed off, which is mended since (above). Four ships of the forty-odd that ground are afloat on the trunk, all by one game (`steer SE`, `luff`, `steer W by N`, two seconds apart, in Carrick Road), in which the trunk has lost W by N.

## A tack or a wear ordered by its name is never let go

The lead's question before it was built. `wear ship` and `tack ship` take no course (the grammar refuses one), and only
`verbs.manoeuvre_for_course`, which the helm's judgement calls, puts a course in the manoeuvre's record (`course_deg`). The rule
asks for that record first and answers nothing without it. So a player's `wear ship`, a captain's, and the
watch's `put her about` are done whatever she lays when their turn comes. A test orders one behind two queued for a course.

## Old beside new

**The hundred games at Falmouth** (the frigate given to the pilot in Carrick Road and the outer road, five winds, two hours of the tide, five ways of being given; as in
case 7's report):

| | out | at anchor, or under way still | aground | lost before he had her |
|---|---|---|---|---|
| the trunk | 31 | 33 | 29 | 7 |
| the trunk with this commit | 31 | 33 | 29 | 7 |
| case 7 (6718ad4b2) alone | 55 | 25 | 13 | 7 |
| case 7 (6718ad4b2) with the first commit | **57** | 24 | **12** | 7 |

On the trunk one game of the hundred moves, by a minute: in the outer road, the wind north, he had ordered S by E and then SSE, and the tack for the first was made after the second and laid her
head WNW; it is belayed now, and she falls off on to SSE. The rest are the same to the minute: its pilot, given a ship at her anchor, does nothing, and where he has her under way his wears are
wanted when their turn comes. With case 7 three move. Two that were lost go out: at anchor in Carrick Road with a fair northerly, in 53 minutes, and in the outer
road with the wind south-west, in 29. One that lay at anchor is lost: the wear let go, she is boxed off on to the right tack, as she should be, and the
pilot then brings her up a cable to windward of the Black Rock and she swings on to it. That is his choice of a berth, which reads the water by the chart and not the rocks; it
is carried fault 581. **Given to him at her anchor, none of the twenty is lost:** thirteen go out, seven wait. (Case 7 has a successor of its own, sailed above both commits of this; its report has
those figures.)

**Every port in two winds, 254 games,** on the trunk and on the trunk with this commit: out 175, waiting 9, under way 7, aground 38, lost before he had her 25, the same on both. **One
game of them moves,** Port Orotava with a fair wind. On the trunk she was worn round to her course NNW, held it two minutes, and was taken off it again by a second
wear to the eastward, and counted as out at ten minutes by her distance from the road alone; now the second wear is let go and she is out at seventeen, on her course.

## Pinned days and known truths

**An earlier form of this report said that one pinned day moves. That was wrong:** the first action had not been sailed. The whole run on 5adc0782 (349) was read to its end, and every day it found is here. Three of them were faults of
that commit and are mended above (the game stopped lying a-try; the convoy's commodore; a point by the book in every tack). The others move because a course that was lost is now hers.

### The first action (`first-action.yaml`, seed 7)

In the sixth minute the King's cutter, tacking by her captain's book for her station, is ordered in chase of the Renard, ESE. On the trunk the helm took the order and the tack took the helm, and she lay N, with the enemy abeam, by luck. Now she has the course when she
comes round, and the fight is fought from there.

**Does she fight worse for it?** Sixteen seeds on each tree, by the rules captains, three hours:

| Seed | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| the trunk: the privateer strikes, minutes after the first shot | 118 | 9 | no | no | no | 62 | 89 | 33 | 58 | 11 | no | 45 | 26 | 47 | 52 | 18 |
| now | 42 | 10 | 66 | 26 | 56 | 36 | **no** | 28 | 56 | 12 | no | 45 | 27 | 35 | 56 | 18 |

She strikes at 14 seeds of sixteen, at 12 before, and the first shot is sooner at twelve of the sixteen, by up to five minutes. At seed 7 the two part at long shot after an hour, the King's cutter's fore staysail halyard shot away.
The scenario says of itself that "an action of a quarter of an hour and one of hours are both outcomes of the seed". So that is the seed's fortune.

**But one thing was worse, and it is mended.** With stations seated on both ships (truth 7-901's scene) she lay **aback for half an hour**. She gybes for her chase by the helm, her topsail not set, and **her head sheets stay hauled for the tack she has left**: as the wind comes abeam they lie aback, and she gripes into the wind.
The deck says such a thing of lugs and of yards ("dip them when you will") and the rules captain answers it. Of head sheets it said nothing; and nothing at all while her private signal was going up, which was taken for work of the whole ship. Now: "The wind has come across the stern to the starboard quarter: her head sheets are held to windward; trim
the sheets when you will", and he trims them. It is the trunk's fault, met whenever a fore-and-after gybes by the helm (2.8 knots for 5.0, the cutter running SE), and more often met now that the course is hers.
In that scene the two still pass on opposite courses eleven hundred metres apart, and the Renard, at six knots by the wind for the weather gage, is not come up with. That is their captains' way of fighting, and is not touched.

| Truth | What it protects | The trunk | Now |
|---|---|---|---|
| 7-133, 7-148, 7-161, 7-183 | the privateer strikes, by the odds, within three quarters of an hour to three hours; no head in the wind's eye; the magazine; the carpenter and the pumps | asked at seed 7: struck at 6180 | asked at **seed 15**: 56 minutes after the first shot (52 on the trunk). Nothing else in them is changed. (On the join of the three they are asked at package 149's seed again, 1: `Report-JoinOfThree.md`) |
| 7-622 | the guns answer true when secured after a fight | the enemy abeam by luck | the player steers N, then engages to starboard |
| 7-629 | the rules captain's hold does not bind the player's engage | as above; first broadsides 3720, 3780, 3840 | he steers N; 2940, 3000 |
| 7-898 b | her guns run out are said once | action begun at 781; "on the starboard quarter" | 721; "abeam to starboard"; once |
| 7-905 f | a station replayed falls asleep where it did | 600, 1320, 1380, 1500, 1560, 1680, 1800 | 600, 1200, 1320, 1380, 1500, 1560, 1680 |
| 7-900, 7-901, 7-905 g | a game with a fight, and a strike between two ticks, replays line for line | seed 7: struck at 1680, scene ended at 1860 | **seed 11**: struck at 1440, ended at 1620, before possession is taken, as it was |

### The others

| Day | What it protects | The trunk | Now, and why it is truer |
|---|---|---|---|
| 7-888 b, a man of war with no colours | she is in doubt, is hailed, answers, and nobody fires | hailed at 1500 | 4800, in the same words. The Amethyst, wearing for her, is given a course led for a ship under way. It was lost, and is hers now. The player's frigate carries no sail and loses her way meanwhile, so that the Amethyst passes 600 m off and lays her course again at the glass. The scene runs an hour and a half for an hour |
| 7-519, Bona at seed 7 with all hands called | her book anchors her once, by the lead, never aground | within the mile at 211,884; let go at 212,740 in 12½ fathoms | 211,040; 211,960 in **seven**. At 194,400 her book shapes two courses in one second, N by E and then SSW again. She was worn round through north for the first. Her account differs, and the cast that orders the anchor is of ten fathoms for fourteen |
| the gale with sea room off Ushant: `test_captain_trials.py`, and 7-923 under the rules | her day, never aground | 1,752 lines, `f124558b58d8c6d5`; on her station 0.866 of the day | 1,716, `f78572663942abf3`; 0.915. At 52620 her captain shapes W for his station with a wear for SW by S, the course before it, waiting; she was worn for that one. Every line before it is the same |
| the gale with Ushant under her lee: `test_captain_trials.py` | never left hove to on to it, never aground | 1,594 lines | 1,596, with two lines in, at 53408 and 57112, and every other line of the day the same. Her captain shapes W by S while she waits to be boxed off; when that is done she is told of it, "lies too near the wind to be laid; she is kept full and by", which is how she lay already |
| the merchant passage, `test_known_truths.py` (and with the fake captain): | her day line for line | 3,143 lines, `3e3f59d4ea4004b0`; 3,155, `0a2ae20df1292f30` | 3,144, `ba419436dbd60e67`; 3,156, `a6408223f31c1a4e`. One line in, at 114603: the wind has come across her stern and her head sheets are held to windward |
| 7-923, the tideway at Falmouth under the rules (650) | a day to its end, twice the same | aground in the harbour at 2 h 07 m, and there to her limit | **never aground:** at anchor by the outer road from 5 h 49 m, where the day's end finds her. Her first course, for the marks to seaward, was refused her in the first minute for want of room to wear, and she was kept by the wind towards the land; she is worn round for it at once now |
| `test_ships.py`, a course given while she is going about | a point off, in the middle of a tack | "left to the helm as it always was": said and lost | "steer SW by S (214°)", and she ends on it: the lead's rule |
| `test_lateen_whole.py`, a lateen left on its mast by a gybe | the deck says it once | "shift the foresail, the mainsail and the mizen when you will." | the same "; and her head sheets are held to windward; trim the sheets when you will." |

The ships session's scene of the naval cruise (a tack for a course shaped on the hour, waiting behind the log, and `wear at the hour` before it: "she misses stays by it") does not arise on this tree: the cruise at seed 7 was sailed to 160,000 here and on the trunk, and the two logs are the same. The rule it wants is in the first commit: a tack whose turn comes when she lies by the
wind on that tack already is let go, and said (`test_by_the_wind_on_the_tack_it_was_for_she_is_not_put_about_again`).

## A game saved with the wear waiting

The game above saved on the trunk a minute after the second order, both wears waiting, and opened on this commit:

| Opened by | On the trunk, fifteen minutes on | On this commit, fifteen minutes on |
|---|---|---|
| its checkpoint | two wears, aground, `7d00261b1d62b481` | one wear, the other let go and said, on her course, `d631f6bd75ace2ac` |
| its journal, replayed | the same | the same |

On either tree the two roads open to one tick, one queue and one day. A save made after such a wear had run opens from its checkpoint
as it was; its journal alone, replayed, should go by the new rule from that moment (by reading, not tried). A test saves and opens the
same game by both roads within the commit.

## Found beside it, and not built

- **A tack for a course a point or so freer than by the wind leaves the frigate aback.** `steer W by N` alone, from the larboard tack, the wind N: her yards are braced sharp up, her helm is given the course with half a knot of way on her, she comes up to it against the helm and lies aback half an hour. By the wind (`steer NW`) the same tack is good. The same on the trunk.
- **A chase's course is laid once a glass by the rules captains.** A mark that stops within it is passed (the Amethyst, 600 m). The same on the trunk.

These two are numbered by the lead already.

- **A course given half a minute after a wear has begun** takes her clean round and back again (above): carried fault 648.
- **A course given while `wear short round` or `boxhaul` waits or is in hand** is taken and lost without a word, as on the trunk. And a tack that misses leaves the course before it steered, and does not say that the later one is given up.
- **A course shaped that is not refused is steered though its line lies over a rock.** Falmouth, wind NNW, six minutes after the anchor is aweigh: S for Ushant, "the line passes the Black Rock within a cable", and she is on it at seventeen minutes, on the trunk too. The answer names the rock, and the look-out calls the land twice. What is given her is the course asked for, and is left so.

- **A box off waits its turn behind the anchor: carried fault 579** (the other two of the four games). Ordered while the hands cat and fish the
  anchor it is done some four to six minutes after, and she goes astern a cable or two meanwhile. What it wants: its turn
  before the catting and fishing, the anchor left hanging at the cathead while she is boxed off, as work that answers her
  helm already goes before sail not yet being set (`Runner._turn_order`). That is a rule of the hands' work, for every ship.
- **"She has gathered way, -3.6 knots, her sails drawing": the cause of carried fault 62,** the helm that wears a ship with sternway on her. A course held till she has way is given her when she has a knot of way, and a knot
  astern is counted as well (`navigation.keep_course_pending` and the judgement read the speed without its sign). The
  frigate weighed under her topsails alone, head to wind, was put about going astern at three knots and a half.

## The first form, and why it was changed

The first form let the manoeuvre go whenever the course lay on the tack she was on. Of the hundred games at Falmouth it
lost two that the trunk takes out: she lay four points off the wind going astern at three knots, the wear was her way out of it, and the helm could lay
nothing. The rule of the sails' drawing is from those two games, and a test holds it.

## Plants

Each rule taken out by itself in a copy of the code, and the tests asked: fifty-three. The twenty-four of this form (the doors, the way she wants, what is held behind a manoeuvre by name or a boxing off, points by a rule, dead before the wind, across her
stern, the head sheets) were tried on this commit's code, and each is caught: twenty-three by the file's own tests, and one by the first action's (7-898 b and 7-905 f), whose cutter it is: a fore-and-after put about for a course given up since ends on that course, and not by the wind, where she can gybe from it by the helm. The twenty-nine of the first form, on the same rules, were caught on the commits before this one, and were not tried again.

Seven more for the last rules (a refused course, the water to claw off, where the courses are looked at from, a danger's berth, the course given in place of the one asked, `moor`), all caught.

Ten were not caught at first and have a test each now: a course held for a boxing off given her before she has way; a going-about whose hands are called and which is not begun, not counted among those a later course belays; a shaped course the helm alone lays, not given to the helm;
points that leave the course held; the weather side taken from the tack she is on while she turns; a point and a half off taken for dead astern; a course held for a wear by name given her while that still waits (it was said 113 times over); the helm given a course by a wear whose turn comes while she lies to, which stops the game; the wear before it belayed for the course asked and not the one given; `moor` under way.

## The tests

Python 3.11.

- **On this commit's code:** `tests/test_queued_wear.py`, seventy-four; `tests/test_ships.py` and `tests/test_captain_trials.py` whole; 7-923 by the rules in the gale and off the lee shore; the first action's truths, 7-340, 7-519, 7-622, 7-629, 7-788, the merchant passage's three; the guards by name: all passed. The last two rules moved no pinned day.
- **On 8db63530, the commit before it:** the lying-to, the handling, the lateen, the captains' and the placed replies' files whole, every test the whole run on 5adc0782 had found, the seats and the stations made ahead of the trunk's sixth merge: all passed.
- **The whole suite** ran in the cloud on f9c1821e (run 352), the same rules but for the last two, over the trunk of the morning: what it found in the long days is in the table above, one row of this file's own test is turned, and the two web page tests that failed are the browser's. It is **not run on this commit**: it runs on the join with the ships session's sailing fixes, by the lead's word.

Falmouth's hundred and the 254 were sailed on 5adc0782, before this form, and have not been sailed again on it. The pilot gives courses by `steer` alone, and what has changed for such is the way she wants before she goes about again, and a wear across her stern.
