# Carried fault 374: a captain who stops where his cable cannot reach, with 413 and 147: orders that wait for the lead

Found by the chart's reader on 25 December 2026, with the marks of sixteen outer roads (package 147, carried fault 369). Built by package 134's builder, laid on carried faults 221, 372 and 313.

## In brief

- **The fault.** A captain bound in stops short of the port for his tide or his wind, and orders his anchor there. He never asked whether there was ground within his cable. Refused, he ordered it again at his next look, and all the while his state said "at anchor" as she sailed on.
- **It is not only the new marks.** The trunk has it today at roads it already marks: off Orotava, by night, a schooner ordered her anchor 201 times in five hours and was refused every time.
- **The mend.** He asks whether there is ground for her where he is, by the water as he knows it: the last cast of the lead, or the chart at his own account. If there is, he anchors. If not, he stands on for the road itself and anchors over the first ground that serves. Come up with the road and still without ground, he lies to, and looks again every glass.
- **Near the land he takes her way off first.** With the shore close ahead of him he lies to before he anchors, and over the deep he stands on no nearer the shore than she needs to lose her way. Without this the guard left two runs of twelve off La Palma worse than the trunk; with it none is (section 3a).
- **Refused short of the place, he stands on for it.** And an order of his to fill away, or to put her about for the land, no longer waits behind a cast of his own that has no hands (carried fault 147). The chart session's 42 captains found both (section 3c).
- **An order to heave to waits for no cast of the lead** (carried fault 413), as an order to anchor does not since 313 (section 3b).
- **He is never told the true depth.** As first pushed, the guard asked the forecastle for it every minute. That was a road to the world's truth and is taken out (section 2a answers the lead's question).
- **It holds by that question, at every port, and by no list.** The anchorage itself is asked like the roads: there he ordered his anchor in the deep once, was refused, and gave no order more (section 3a).
- **His state is "at anchor" when the anchor holds her,** and never before.
- **With it go the chart's three marks** that waited for it: Gibraltar's, Tarifa's and Ceuta's outer roads.

## 1. What was wrong

At three places a captain stops before he is in:

1. at the outer road, when the tide does not serve or it is night;
2. as far in as the wind serves;
3. in pilot water, where the wind has failed him.

At the anchorage itself the fault was another: he gave his order once, half a mile off, and if it was refused for the depth he gave none after it.

He counts the road as reached a mile and a half off. The bottom there can be far out of reach where the road itself is good. **At 25 of the 127 ports** there are more than eighty fathoms at some place within a mile and a half of the road (72 places looked at round each, by the chart): these three and 22 that the trunk marks already. Eighty fathoms is as deep as the best bower can be used in, with its two cables of 120 fathoms spliced: the game lets no ship ride by less than three times the depth.

**And the world believed his state.** A ship put to sleep at such a minute was laid at anchor where she was: the chart's reader saw a brig making 4.6 knots in 298 fathoms counted "in port" a minute later, where she lay for an hour and a half.

## 2. What he does now

- **He asks the forecastle's own rule** (`no_anchoring_in`, in `freesail/evolutions/scripts.py`): the anchor he would let go and its cable. The depth is his to bring to it, from what he knows (section 2a). It is the same rule by which the order is refused.
- **She can anchor there:** he gives the order, as before.
- **She cannot, and the road is still before her:** the road is not yet reached for him. He stands on for it, as he did from farther off, and asks again every minute. Most roads have good ground at the mark, and there he anchors, nearer in than he used to.
- **Refused for the depth when he had thought that she could:** the same. He knows the water now, and stands on if the road is still before him (section 3c).
- **She cannot, and he is come up with the road** (within a quarter of a mile): he orders "heave to" once, and the log gives both reasons: "the tide does not serve to enter Gibraltar, and no anchoring ground here: ...". He fills away as soon as she drives over ground that serves. When half an hour is out he fills away too, if she has driven off the road, to stand for it again; if she is at it still, he lies to for another. That is standing off and on, as ships did there.
- **At the anchorage:** the same. He counts it as reached half a mile off; over the deep he stands on for it, and his voyage is done when the order can be carried out, not before.
- **The pilot.** The boat's second hail heaves her to. With the pilot aboard, no rule filled her away again in the deep: standing on, she lay to till she drove ashore (one run in twelve at La Palma, where the old captain's orders had anchored her). He fills away himself now, if it was for the pilot that she was hove to; hove to by another's order, she is let lie.
- **The wind foul beyond the road:** the same. He used to run past the road and order his anchor in the deep beyond it. He stands back for the road now.
- **With the shore close ahead, her way comes off first.** From the order to the let-go she stands on four to six minutes, for the light sails and the topsails come in before the anchor goes. Two rules, both by the chart at his own account, along the way she is heading, for a depth of her draught and a fathom:
  1. *Come on ground at last from the deep:* if she runs out of water within ten minutes at the speed she has, he heaves to first. He gives the order to anchor when she lies to, from where she lies.
  2. *Over the deep itself:* he stands on only while she has water for five minutes ahead of her. Nearer than that he lies to where he is, as he does at the road.

  He asks neither where he never was over the deep: a captain who has ground under him from the first anchors as he always did.
- **His state.** From the order till the anchor holds her he is on passage, which is true. When it holds he is "in port", or "at anchor" if he lies outside the port's reach. The book for the wait ("the tide to go in") is read then.
- **An anchoring that comes to nothing** no longer leaves him waiting: he looks again the next minute.

- **A prize** goes no farther than the road, having few hands (carried fault 221). Where the road itself is too deep for her cable she is taken on to the anchorage, as she is at a port with no road marked. Of the 127 ports that is Gibraltar alone, by the chart, once its mark is back. Without this a prize sent in there would have been left without an order off Europa.

It is one new question, one new wait, one look ahead of her, one filling away and one place where the state is set, in `freesail/world/captains.py`; `freesail/world/brains.py` passes the prize's cable to the planner. **The saves.** Tried off Santa Cruz de la Palma, off Gibraltar and off Port Orotava, with the schooner bound in: a game saved when he knows that the anchorage has no ground, as she heaves to, as she lies to with the glass out, and at Port Orotava when the forecastle has refused him. Each of the ten was opened by its checkpoint and by replay and sailed on to the same second. All twenty end in the same log and the same place as the game that was never saved. And a trader put to sleep as she lies to off La Palma goes on, and is in port five minutes later.

## 2a. What he knows of the water

**The lead's question:** `_no_ground` asked the forecastle for the true depth every minute with no cast hove. Is that the same road to the truth?

**It is, and it is mended.** A player in the same place has the chart at the ship's account, the lead, and the answer to an order really given: "come to an anchor" is refused in the deep, with the depth. A player who gives no order and heaves no lead is told nothing. The captain was told every minute, in silence. Now he knows what that player knows (`Captain._no_ground`):

1. **The lead.** The last cast governs till she has run a cable from it by account, and at his next look however far she has run. "No bottom at a hundred and twenty fathoms" is no ground. "No bottom at twenty" by the hand lead says there is twenty at least. A lead that her way kept from the bottom says nothing.
2. **The chart, at his account,** with the tide by the master's own reckoning. Both may be out, and in the Strait they are out by a mile in an hour.
3. **The answer to an order he has given.** Where the chart gives him ground he orders the anchor. If the forecastle refuses it, he was told the depth, as the player is, and it is in the log. He lays his chart right by that figure. Then he does as section 2 has it: he stands on if the place is still before him and she has water ahead of her; else he lies to, and heaves the deep-sea lead. He does not give the order again till he has ground by what he then knows.
4. **The lookout.** Land hailed where his chart has water for twice as far shows that his account is out, so the deep his chart gives him is not to be believed. He gives the order, and has his answer.

**What he takes from the refusal is its words and no more.** `refused_for_the_ground` reads the depth out of the line in the log, to the half fathom that the line gives a player, and is handed nothing else. He sets that against the chart where he believes himself to be, with the master's own tide on it, and lays the chart right by the difference. Neither her true place nor the true depth passes with it. For no bottom the line gives no depth, and he takes none.

What 3 and 4 told him is put by when an observation moves his account by more than a cable, when an anchor order is carried out, or when he is bound elsewhere.

**`Planner._ground_at`** reads the sounding pricked at the mark (`chart.least_depth_along`, as `_room_ahead` does). `chart.depth_at(` is not in the file. The list in `test_nothing_in_captains_reads_the_worlds_truth_by_any_road` is longer by one word, `water_depth`, which is the road the guard took; nothing is taken from it.

**Two things were tried and are not in it.** Both left a run worse than the trunk:

- Refused, he went by the lead alone. Off Orotava she drove ashore in the fourteen minutes of the deep-sea cast.
- He stood on for a cast of the hand lead before he lay to on the chart's word. Off Europa the frigate struck at four knots and a half.

**In thick weather, with his account set wrong on purpose,** ten runs, old and new, the new sailed again on the commit named: sight a cable, night, twelve knots of wind, five hours or till she is brought up or aground. Nothing puts his account right there but the lead.

| Port | His account is out by | Orders to anchor (refused): old | New | Falsely "at anchor", minutes: old | New | Ended: old | New |
|---|---|---|---|---|---|---|---|
| La Palma | 0.4 miles to the NW by W | 29 (25) | 2 (1) | 44 | 0 | at her anchor, minute 89 | at her anchor, minute 118 |
| La Palma | 0.4 miles to the SE by E | 8 (7) | 1 (0) | 10 | 0 | aground at six knots, no anchor down, minute 49 | aground at one knot and a half, the anchor going, minute 54 |
| La Palma | 0.5 miles to the SW by S | 13 (12) | 1 (0) | 17 | 0 | at her anchor, minute 55 | at her anchor, minute 56 |
| La Palma | 0.8 miles to the NW by W | 78 (52) | 2 (1) | 188 | 0 | at her anchor, minute 232 | at her anchor, minute 118 |
| Gibraltar | 0.6 miles to the NE | 21 (20) | 1 (0) | 25 | 0 | at her anchor, minute 56 | at her anchor, minute 71 |
| Gibraltar | 0.6 miles to the SW | 8 (7) | 1 (0) | 12 | 0 | at her anchor, minute 72 | at her anchor, minute 84 |
| Gibraltar | 0.6 miles to the NW | 21 (20) | 1 (1) | 25 | 0 | at her anchor, minute 81 | off the port still, no harm |
| Tarifa | 0.6 miles to the N | 69 (64) | 2 (1) | 92 | 0 | at her anchor, minute 195 | at her anchor, minute 259 |
| Tarifa | 0.8 miles to the E | 1 (0) | 1 (0) | 11 | 0 | at her anchor, minute 85 | at her anchor, minute 85 |
| Tarifa | 0.6 miles to the S | 1 (0) | 1 (0) | 11 | 0 | at her anchor, minute 92 | at her anchor, minute 92 |

None is worse by the ground. In one, off Gibraltar, she is not in at the end of the five hours, where the old captain's twenty-first order was carried out. (It is the one of carried fault 441 that stands.)

## 3. At the roads

Twenty-five runs, each sailed old and new: from four miles off, at 20:00, 12 knots of wind, five hours or till she takes the ground, seed 7. "Foul" is a wind out of the port, so that she cannot go in; "fair" has it on her quarter as she comes. "Old" is this tree without the guard; "New" is the commit named. "Falsely" is the minutes his state was "at anchor" or "in port" while nothing held her.

| Port | Ship | Wind | Orders to anchor (refused): old | New | Falsely: old | New | The anchor held her, from the road: old | New |
|---|---|---|---|---|---|---|---|---|
| Ceuta | schooner | foul | 0 (0) | 0 (0) | 0 | 0 | not in the five hours | not in the five hours |
| Ceuta | schooner | 330° | 25 (24) | 2 (1) | 29 | 0 | minute 65, 1.55 miles | minute 55, 0.68 miles |
| Funchal | schooner | foul | 13 (12) | 1 (0) | 18 | 0 | minute 47, 0.36 miles | minute 47, 0.05 miles |
| Gibraltar | schooner | foul | 0 (0) | 0 (0) | 0 | 0 | not in the five hours | not in the five hours |
| Orotava | schooner | foul | 201 (201) | 2 (1) | 201 | 0 | not in the five hours | minute 98, 0.25 miles |
| Ponta Delgada | schooner | foul | 7 (6) | 1 (0) | 12 | 0 | minute 42, 0.35 miles | minute 44, 0.12 miles |
| Syracuse | schooner | foul | 4 (4) | 0 (0) | 4 | 0 | not in the five hours | not in the five hours |
| Tarifa | schooner | foul | 133 (102) | 2 (1) | 261 | 0 | not in the five hours | minute 282, 0.81 miles |
| Ustica | schooner | foul | 10 (9) | 1 (0) | 16 | 0 | not in the five hours, aground | minute 49, 0.23 miles |
| Valletta | schooner | foul | 1 (0) | 1 (0) | 6 | 0 | minute 176, 1.94 miles | minute 176, 1.94 miles |
| Ajaccio | schooner | fair | 10 (9) | 2 (1) | 15 | 0 | minute 98, 0.74 miles | minute 98, 0.73 miles |
| Ceuta | schooner | fair | 1 (0) | 1 (0) | 9 | 0 | minute 110, 1.91 miles | minute 110, 1.91 miles |
| Genoa | schooner | fair | 3 (2) | 1 (0) | 9 | 0 | minute 47, 1.09 miles | minute 57, 0.38 miles |
| Gibraltar | schooner | fair | 7 (6) | 1 (0) | 11 | 0 | minute 50, 1.42 miles | minute 55, 1.46 miles |
| Lipari | schooner | fair | 19 (18) | 1 (0) | 23 | 0 | minute 59, 0.01 miles, aground | minute 61, 0.18 miles, aground |
| Messina | schooner | fair | 0 (0) | 0 (0) | 0 | 0 | not in the five hours, aground | not in the five hours, aground |
| Santa Cruz de Tenerife | schooner | fair | 0 (0) | 0 (0) | 0 | 0 | not in the five hours, aground | not in the five hours, aground |
| Syracuse | schooner | fair | 8 (7) | 2 (1) | 13 | 0 | minute 47, 0.86 miles | minute 49, 0.72 miles |
| Tarifa | schooner | fair | 134 (133) | 1 (0) | 138 | 0 | minute 192, 6.49 miles | minute 238, 1.1 miles |
| Funchal | frigate | foul | 15 (14) | 1 (0) | 20 | 0 | minute 49, 0.34 miles | minute 50, 0.23 miles |
| Syracuse | frigate | foul | 0 (0) | 0 (0) | 0 | 0 | not in the five hours | not in the five hours |
| Ustica | frigate | foul | 12 (11) | 1 (0) | 17 | 0 | minute 48, 0.22 miles | minute 51, 0.15 miles |
| Ceuta | frigate | fair | 83 (71) | 3 (2) | 151 | 0 | not in the five hours | minute 149, 1.04 miles |
| Gibraltar | frigate | fair | 10 (9) | 1 (0) | 15 | 0 | minute 49, 1.06 miles | minute 49, 1.07 miles |
| Tarifa | frigate | fair | 72 (69) | 2 (1) | 89 | 0 | minute 141, 5.14 miles | minute 81, 1.65 miles |

- **All told:** 768 orders to anchor of which 707 were refused, and 1,057 minutes falsely at anchor. Now 27 orders, eight of them refused, and not one minute.
- **The eight refusals** are in seven runs, at the edge of the deep, where his chart or his account was out. As first pushed, the guard had none, for he was told the true depth. He gives no order twice on the same knowledge.
- **None is worse by the ground.** Ustica took the ground on the old captain, and does not now. At Lipari she touches in both: at two knots as the anchor went on the old captain; now at half a knot, an hour after her anchor held her.
- **None brings up much later than it did, save one that brings up in the right place.** The schooner for Tarifa with a fair wind has her anchor down at minute 238, a mile from the road; the old captain had it down at minute 192, six miles and a half from it, after 134 orders. As it stood before the last two commits the guard had two that were worse in time: the schooner for Ceuta with the wind at 330° was brought up at minute 235, and the frigate for Tarifa with a fair wind not in the five hours (carried fault 441). They are brought up now at minutes 55 and 81. Both had been refused short of the road, and lay to where they were; now they stand on for it (section 3c).
- **In six runs she has no anchor down at the end or takes the ground first.** They are the same old and new, save that at Syracuse, by the foul wind, the old schooner ordered her anchor four times in the deep, and was falsely at anchor for four minutes.
- **Two take the ground under way, old and new alike,** before any order to anchor: Messina on the Braccio of San Raineri at four knots, and Tenerife at five knots and a half, five miles from the road. The guard has no part in it. Those are of the finding of the passage, and are not mended here.

## 3a. At an anchorage: Santa Cruz de la Palma

The chart session's captain counted himself at anchor there in 200 fathoms. The road is ninety metres from the shore, with a hundred fathoms and more half a mile off it. A schooner from four miles off, 12 knots of wind, seed 7, six hours; by night she stops for the tide or the dark, by day she goes straight in if the tide serves.

"Trunk" is this tree without the three commits. The column with rule 1 alone was sailed without 413. It and the one before it were sailed with the guard as first pushed, when he was told the true depth; the last column was sailed again on the commit named, and is the same in every run as it was before the last two commits. Speeds are those at which she took the ground, in the order she took it; after the first she floated off again. "No" is that she never touched in the six hours.

| Begun | Wind | Trunk: orders (refused), minutes falsely "at anchor" | Trunk | The guard alone | The guard and rule 1 | **As named: the guard, both rules, and 413** |
|---|---|---|---|---|---|---|
| 09:00 | SE (fair) | 1 (1), 0 | five knots, no anchor down | four knots as the anchor went | half a knot; one knot | **half a knot; one knot** |
| 09:00 | N | 12 (11), 16 | no | two knots and a half as the anchor went | no | **no** |
| 09:00 | E | 1 (1), 0 | five knots and a half, no anchor down | half a knot | no | **no** |
| 09:00 | S | 1 (1), 0 | five knots and a half, no anchor down | one knot | two knots | **one knot** |
| 09:00 | SW | 1 (1), 0 | seven knots, no anchor down | six knots as the anchor went | one knot | **no** |
| 09:00 | W | 7 (5), 20 | six knots, no anchor down | no | no | **no** |
| 20:00 | SE (fair) | 15 (14), 20 | one knot | one knot; half a knot; half a knot | two knots; half a knot | **half a knot; one knot** |
| 20:00 | N | 9 (8), 12 | six knots as the anchor went | six knots as the anchor went | no | **no** |
| 20:00 | E | 13 (12), 17 | one knot | one knot; half a knot; half a knot | one knot as the anchor went | **no** |
| 20:00 | S | 8 (7), 11 | six knots as the anchor went | six knots and a half as the anchor went | one knot | **no** |
| 20:00 | SW | 7 (6), 9 | six knots and a half as the anchor went | four knots and a half as the anchor went | one knot | **one knot** |
| 20:00 | W | 20 (10), 54 | no | no | no | **no** |

As named, in every one of the twelve he gives one order to anchor, none is refused, and he is never falsely at anchor.

**No run is worse than the trunk's in the column named.** Ten of the twelve took the ground on the trunk, eight of them at five knots or more. As named four do, none above one knot, and in each of the four she is at her anchor.

**Why both rules are in.** The guard alone left two runs worse than the trunk: the wind north by day (safe on the trunk, two knots and a half) and south by night (six knots, six and a half). Rule 1 cures both. But rule 1 alone leaves a third worse: the fair wind by night, two knots where the trunk struck at one. Rule 2 cures that.

**What else was tried on the one run,** the wind north by day, before the way-off rule was let in: her course shaped at every look (she struck at four knots) or at the order only (one and a half); easy sail (two knots), and again after the passage book had set plain sail (six); the two together (six, or aground with no way on her); and asking every five seconds, which changes nothing, for the depth under her was read once a minute. None cured it.

**That run was safe on the trunk by luck.** The old captain ordered his anchor a dozen times and shaped his course as often, and let go with the shore forty yards off. With the wind ten or twenty degrees to the west of north the trunk struck at six knots; as named she strikes at one knot in the first, and is safe in the second.

**The nearest thing to a question is the fair wind by night.** On the trunk she touched once at one knot and stayed there. As named she touches at half a knot, floats, and touches again at one knot. The road is ninety metres from the shore and the wind blows on to it, so she swings to where the water is thin. It is no worse by the knots. Where he anchors belongs to the design note (`Design-ComeToHerAnchor.md`).

## 3b. A heave-to goes before the lead (carried fault 413)

The rule above orders "heave to" with the shore close ahead, and the order waited behind any cast of the lead that was in hand or waiting for hands. It waited in the same line as an order to anchor did before 313.

- **The mend.** `heave_to` is one more name where the casts are let be for an anchoring (`LETS_CASTS_BE`, in `freesail/evolutions/runner.py`). The log says "Belayed heaving the lead: the hands are wanted to heave to."
- **A station that stands by for the cast** is told and woken, as for the anchor (`cast_let_be`, in `freesail/api/readings.py`; it was `let_be_for_the_anchor`).
- **Not a tack and not a wear, in this commit.** The owner has answered since that they too go ahead of the lead (section 3c, at the end). A heave-to that waits for sail being set waits still.
- **Off Falmouth at four knots,** the lead just ordered: the frigate and the schooner began to heave to 87 seconds after the order. Now it is in the next second.
- **Off La Palma,** the twelve runs of section 3a and the four with the wind near north were sailed again with both rules and without 413. In six of the sixteen a heave-to waited behind a cast, seven times in all, for 14 to 87 seconds; at five knots she runs two hundred and forty yards in the longest. In none had she struck before the heave-to was begun, and the runs that take the ground are the same six with 413 and without. So it is not 413 that keeps her off here. It takes away a wait that could put her ashore, and it is no more than that.
- **What becomes of the cast, for a player:** order the lead and then "heave to", and the lead is put away. The log says so. Order it again when she lies to.
- **That is a cost.** A ship was commonly brought to for the deep-sea lead, and one who orders the cast first and heaves to after it loses the cast. The captain's own way is to heave to first and then to order the cast, and it is not touched.

The lead put this cost to the owner, whose word on 25 December is: "Yes, a heave to can go ahead of a sounding lead." It stands as built. It is a commit by itself because it was laid before that word was in. Section 3a's table was sailed with it.

## 3c. The chart session's 42 captains, and two runs that were worse

The chart session has a list of 42 captains of a merchant brig, bound in to fourteen ports in twelve knots of wind, each sailed for six hours or till she takes the ground. On the guard as it was joined with 404 (d4cff521) two took the ground that had not on the trunk. Both are mended here: the first in the guard itself, the second as carried fault 147, in a commit of its own.

**Ceuta, the brig, wind 119°, no sail set and four knots of way.** His chart gave him ground a mile short of the road, and he ordered his anchor. The forecastle refused it: a hundred and twelve fathoms. He hove to there and then, though the road lay before him. The heave-to wants the sails set and the yards braced, and with six or seven men to a watch it was eighteen minutes before she was hove to; she sailed ashore at five knots, thirty-nine minutes from the start.

- **The mend:** refused short of the place, he stands on for it, as he does when his chart had told him so beforehand (`_still_before_him`). It holds at a road and at an anchorage. Come up with the place, or with the shore too close ahead, or lying to already, he lies to as before.
- **Now** she stands on, anchors nine minutes after the refusal in thirty-five fathoms, and rides there safe for the six hours.

**Scilla, the brig, wind 233°.** She lies to off the road, and he orders the deep-sea lead to find ground. There are three hands to spare, and the cast is never begun. Six minutes later a fix puts his account right and he orders her filled away. That order waits behind the cast, and the cast waits for hands: she drives ashore in thirty-four minutes.

- **It befalls her a second time.** Saved from that, she beats for an hour and a half more. On a long leg a captain orders the deep-sea lead every hour (package 58b). It waits for hands; a minute later the land is right ahead at seven cables, and his order to put her about waits behind the cast. She strikes. That rule is the trunk's. The trunk's own captain does not come to that place, for his account is out and he steers away from the port.
- **The mend (carried fault 147):** he calls off his own cast of the deep-sea lead, if it still waits for hands, before he fills away and before he puts her about for the land or a danger (`_leaves_his_cast`). A cast that is begun is let end, and a cast that another ordered is not his to call off. The log says it: "belaying heaving the deep sea lead (the land, right ahead, bearing SE by S, seven cables)".
- **A third place had the same fault,** found by reading. Brought to for a cast on a long leg, he gives it a quarter of an hour and then fills away, and that order waited behind the cast that never came. It is mended by the same line. The log said "the cast had" there, and says now that there was none.
- **What the owner has answered** is wider: a tack or a wear goes ahead of any cast of the lead, whoever orders it (26 December, "As proposed"). That is a rule of the hands' work and not of the captain, and is a commit of its own after this.

**The 42 on the commit named,** beside the trunk's own, sailed the same day. Two of them, bound to Lisbon with the wind at 171° and 261°, touch in the first five minutes on both, by where they were set down. They are left out of the count.

| How she ended, of forty | The trunk | As named |
|---|---|---|
| Aground | 13 | 6 |
| In port | 7 | 10 |
| At anchor short of the port | 6 | 11 |
| Under way at the end of the six hours | 14 | 13 |

**No ship that is afloat on the trunk is aground as named.** Of the rest, 22 end in the same way as they did. Here are those that end otherwise, and those aground on both:

| Bound to | Wind | The trunk | As named |
|---|---|---|---|
| Ceuta | 29° | aground, minute 41 | in port, minute 53 |
| Ceuta | 119° | under way, 25.5 miles off | at anchor, 1.7 miles off, in 22 fathoms |
| Ceuta | 299° | aground, minute 46 | in port, minute 56 |
| Lampedusa | 184° | aground, minute 59 | in port, minute 58 |
| Lipari | 94° | aground, minute 46 | aground, minute 46 |
| Lipari | 184° | aground, minute 302 | under way, 3.6 miles off |
| Marsaxlokk | 160° | aground, minute 52 | in port, minute 54 |
| Milazzo | 41° | aground, minute 198 | aground, minute 198 |
| Milazzo | 131° | in port, minute 283 | at anchor, 1.2 miles off, in 60 fathoms |
| Rochefort | 301° | in port, minute 168 | at anchor, 0.9 miles off, in 3 fathoms |
| Rosas | 45° | aground, minute 285 | aground, minute 285 |
| Rosas | 135° | aground, minute 196 | aground, minute 196 |
| Santa Cruz de la Palma | 97° | aground, minute 44 | aground, minute 46 |
| Scilla | 53° | aground, minute 62 | aground, minute 59 |
| Scilla | 323° | under way, 12.4 miles off | in port, minute 79 |
| Villefranche | 92° | aground, minute 92 | at anchor, 0.9 miles off, in 29 fathoms |
| Villefranche | 182° | in port, minute 50 | at anchor, 0.8 miles off, in 35 fathoms |
| Villefranche | 272° | aground, minute 87 | in port, minute 89 |

**Three that were in port on the trunk lie at anchor outside it:** Rochefort, Milazzo and Villefranche, from eight cables to a mile and a quarter off. Each captain has let go over the first ground that served him and holds his voyage done, as six did on the trunk and eleven do as named. That is safe, and it is short of the port. Where he should choose to lie belongs to the design note (carried faults 357 and 359).

**Lipari, the brig, the wind at 94°: she strikes harder than on the trunk, and it is not mended here.** She takes the ground on both, in the same minute and within a cable and a half of the same place, on sand with the tide rising: at three knots and a half on the trunk, and at four and a half here.

- **He does what he should.** At the forty-first minute, over ninety-four fathoms, he orders her hove to, with the shore nearly five minutes ahead.
- **The heave-to never begins.** It waits behind eight yards that are to be braced, and they wait for hands: a brig's watch is setting the main topgallant.
- **The trunk's captain** orders his anchor in the deep at the thirty-seventh minute. That waits too, behind the lead, and begins two minutes before she strikes. All hands are called for it, the light sails come in, and that takes the knot off her.
- **What would cure it** is an order to heave to that takes the hands from the sail being set, as an anchoring does. That is the hands' work, and is the same for any station's order. The lead has made it a fault of its own (carried fault 482), to be built above this commit with this brig for its test, and has accepted this one run knowingly and in writing (26 December, 09:15).

Two more take the ground on both at the same speed: Santa Cruz de la Palma with the wind at 97° at four knots, and Scilla with the wind at 53° at half a knot.

## 4. The marks that go back

Gibraltar's and Tarifa's outer roads, as the chart had them at 2981e981, and Ceuta's, as at 4a63c00d. The list `ROADS_THAT_WAIT_FOR_374` goes out of truths 7-1117 and 7-1121 with them, as the chart session left it to be done. They are laid on the chart session's 52b30ddd. None of the three states a ground, for no pilot read names these places, and 7-1121 now asks that of sixteen marks where it asked it of thirteen; 7-1117 counts seventeen roads without a depth where it counted fourteen. The Strait's index holds 104 features, and the chart's hash is worked out again, d5bd91770d419fa0.

## 5. The tests (`tests/test_road_too_deep.py`)

| Test | On the old captain |
|---|---|
| Tarifa by night: he stands on over the deep to the road, and anchors there; he may be refused once, at the edge of it | fails: his order is refused, and given again |
| Gibraltar by night, over the deep water: he lies to at the road, is told once why, lies to for another glass while she is at it, and anchors when ground serves | fails: he never lies to |
| Gibraltar by day with the wind out of the bay: he stands off and on at the road till ground serves | fails: he never stands off and on |
| A prize is not brought to lie in a road without ground | fails: she is brought to lie in the road off Europa |
| Put to sleep as she stands on, she is not laid at an anchor there | fails: she is asleep "at anchor" |
| Anchored outside the port's reach he is "at anchor", reads his book for the wait, and weighs on the flood by day | fails: "at anchor" for the four minutes before it held her |
| At the anchorage itself, off La Palma by day: he stands on over the deep, and his one order is carried out | fails: his order is refused, and no anchor holds her |
| The same, nearer the shore: her way comes off first, once, and his one order is carried out | fails: the same |
| La Palma from four miles off, the wind north by day: she is safe at her anchor | **passes: it keeps what the trunk had.** With the guard alone it fails |
| Come up with the anchorage and still without ground: he lies to, glass by glass, and stands back if she has driven off | fails: he orders the anchor in the deep |
| Hove to for the pilot he fills away to stand on; hove to by another's order he does not | fails: he orders the anchor in the deep |
| He knows the water by the chart and the lead: the sea's own depth changed under her changes nothing; a cast within a cable governs; a lead kept from the bottom says nothing | cannot be asked of him |
| Land hailed where his chart has none, and the deep is not believed, till an observation puts his account right | cannot be asked of him |
| What the forecastle tells him he lays his chart right by | cannot be asked of him |
| Refused short of the anchorage he stands on for it; with the shore too close, or come up with it, he heaves to; lying to already, he lies to for another glass | cannot be asked of him |
| Ceuta, the brig: refused a mile short of the road she is not hove to there; she anchors in the road and is there an hour later | fails: his order is refused nineteen times |
| 147: a cast of his that waits for hands is called off when he fills away; another's is not, and the work at the sails goes on | cannot be asked of him |
| 147: the same when he puts her about for the land, and when she was brought to for a cast and gets none | cannot be asked of him |
| In fog off La Palma, his account four cables nearer the shore than she is: refused once, he lies to and sounds, and the lead finds him ground | fails: ordered and refused again and again, "at anchor" as she sails |

The second was red when it was first run with 413 under the guard, on 25 December at 21:54: until then it had been run with the guard alone and with the way-off rule, and not with 413. With 413 the heave-to waits for no cast, so she lies to a little farther out, and ground comes under her twelve minutes later, in the second glass and not in the first. The test had asked that he anchor before the first glass was out. It now asks what its words said: that no minute with ground under her goes by before the order, and that the order comes within the glass then running and not at its end. A captain who looks for ground only at the end of a glass fails it.

- Before: `assert len(let) == 1 and let[0].tick < glass`, where `glass` is the end of the first.
- Now: `assert len(let) == 1`; `assert all(no for _, _, no in lay)`, where `lay` is every minute before the order and `no` is why he holds that there is no ground; and `assert let[0].tick < lay[-1][1]`, the end of the glass then running.

**Changed again with the mend of section 2a,** in the three tests in the Strait, for he goes by his account now and the stream there sets it a mile out in the hour:

- His place is found for him each minute (`found=True`), so that they try the rule and not his reckoning.
- Where they asked that no order be refused, two ask that one be refused at the most. The chart and the sea differ there by a fathom or two at the edge of the deep.
- The first asked that he anchor within half a mile of the road, and asks a mile and a half: he takes the first ground that serves, as he is meant to.
- The third asked for two orders to heave to. It asks for one or more, and that he fill away again to look for ground.

**What each of the three caught before and catches now:**

| Test | Before | Now |
|---|---|---|
| Tarifa by night | A captain who orders his anchor over the deep and is refused, once or more; who lies to where he need only stand on; who anchors more than half a mile from the road | One who is refused more than once, or orders it twice; who lies to without having been refused; who anchors more than a mile and a half from the road. No longer: a single refusal at the edge of the deep |
| Gibraltar by night | One who does not lie to at the road, or is told why more than once; who lets a minute with ground under her go by, by the true depth | The same, the ground being judged as he knows it, by chart and lead. No longer: a single refusal |
| Gibraltar by day | One who does not stand off and on: two orders to heave to at the least | One who does not lie to for the wind, or who does not fill away again to look for ground. No longer: that he does it twice. Refused at all, it still fails |

The trunk's captain fails all three, before and now.

In the first three, and in those at La Palma, his state is tried at every minute, and is never "at anchor" or "in port" while nothing holds the ground.

**The breakages.** The rule was broken on purpose in 53 ways, one at a time, and the tests above run on each, first the fast ones and then, where those passed, the slow. 49 were caught. FOUR WERE NOT, and none of the guard's own tests on this commit would tell of them:

- over the first leg in, he anchors whether the wind serves or not;
- he keeps the leg that lies beyond the road;
- a cast taken before the refusal outranks the refusal;
- refused, he does not sound.

A test for each is written, and is the first commit of the next hash (carried fault 492's), where all four are caught. They change no line of the rule. Two breakages more are still to be tried, and their result is told by message.

## 6. The shipped days

Thirteen were chosen as the likeliest to move. Each is sailed for 24 hours on beb32bf4a and laid line by line beside the same hours on b99d9011, the hash below. Five are done as this is written; the other eight are told by message as they finish.

| Day | Lines, old and new | What moved |
|---|---|---|
| `captive` | 2,065 and 2,065 | nothing |
| `channel-east` | 1,529 and 1,529 | nothing (aground at 75,333 on both) |
| `gate-5b-passage` | 1,063 and 1,063 | nothing |
| `strait` | 733 and 733 | nothing (aground at 29,823 on both) |
| `gate-5b-passage-schooner` | 1,089 and 1,101 | from 56,461: see below |

**The schooner's day** moves by 413. At 56,461, taking the Falmouth pilot, she is ordered hove to while a cast of the lead is in hand. Before, the heave-to waited for the lead. Now the cast is dropped, and said to be. Her order to anchor off the town, her own book's, comes at 57,262 and not at 56,719, and the best bower goes at 57,587 and not at 57,257. She lies seven cables from St Anthony's Head in eight fathoms and a half, and not a mile from it in twelve. She rides there to the end of both days; the least cast of the lead at her anchor is seven fathoms.

The whole 49 days, 36 hours each, are to be sailed on this commit by a cloud session.

## 7. The pins that moved

One trial, the schooner for Falmouth in thick weather (`trial-trade-thick`), for the lead's own reason: she was "at anchor" by his state from 12,540 and her anchor was let go at 12,850. To be passed by a reader.

| | Before | After |
|---|---|---|
| "At anchor" | 12,540, when he gave the order | 12,900, his first look after the anchor held her |
| "In port" | 12,900 | 12,960 |
| Her anchor let go | 12,850 | 12,850 |
| Lines of the log | 430 | 434 |
| Digest | 4603ff694a4b1e21 | 878db368ce836756 |

The four lines are the book of his passage, which goes on for those six minutes: "the leg" held and the lead ordered at 12,660, the cast waiting its turn, and the cast belayed at 12,762 for the anchor. Every other line is the same. Written in `docs/dev/TuningNotes.md`.

Whether any other pinned day moves is asked with the shipped days, in section 6.

## 8. Not in this

- **How a captain comes to his anchor** (carried faults 357, 359, 367 and 371, the design note). Where he has ground under him from the first he still gives the order with all her way on, the hands are four to nine minutes about it, and she runs on. Nor does he choose where she will swing. An order refused for any other reason than the depth, too little water among them, is still given once.
- **A frigate told to blockade Gibraltar or Tarifa** was 12 and 21 miles off her station after eight hours (the chart's reader). The guard does not touch a captain on his station. The Strait's stream is enough to do it.
- **The wait itself** in the outer road, which is carried fault 312.

## 9. Sailed beside it: a prize whose captain is held

The lead asked for this on 25 December, 22:28. While another stands in for a held captain (a model that is paused), he ends no voyage (carried fault 381), so a prize he brings in is never marked as arrived. Does her court sit? It had been answered by reading only.

A prize let go ten miles off Falmouth, seed 7, her captain free and her captain held by a model that is paused; six runs:

| How she came in | Her captain | Marked arrived | The court | Our purse |
|---|---|---|---|---|
| Put to sleep a mile off the road | free | yes, when the court has sat | sits, condemned | £2,143 |
| The same | held | no, but within ten minutes of his having her back | sits, condemned | £2,143 |
| By herself, asleep part of the way, awake again in the road | free | yes | sits, condemned | £2,143 |
| The same | held | no, but within ten minutes of his having her back | sits, condemned | £2,143 |
| Awake all the way | free | yes | sits, condemned | £2,143 |
| The same | held | no, but within ten minutes of his having her back | sits, condemned | £2,143 |

The court goes by the prize lying in the port and not by that mark. In every run its day was set within a minute of her anchor going down, and the seven days were then cut short by hand. The one difference: asleep, with the court done, a prize with a free captain is gone from the sea, and one whose captain is held lies at her anchor till he has her back. That is the ships session's rule for any ship with a station held.

## 10. The checks

On the commit named (beb32bf4a), 26 December:

- **`tests/test_captains.py` and `tests/test_road_too_deep.py`,** whole, with their slow tests: 76 passed. `test_nothing_in_captains_reads_the_worlds_truth_by_any_road`, which went red on 75929e35, is among them.
- **The slow tests of the captains' other files:** eight files, 56 tests, all passed.
- **The guards that read the whole tree:** 38 passed, run by name on this commit.
- **The trials with models** (`tests/test_trials_144.py`, with its slow tests): 98 tests in the file; 71 have passed and none has failed as this is written. The rest are told by message.
- **The fast tier:** the push check of beb32bf4a, green: 13,613 passed, 144 skipped and one expected failure, 13,758 in all, which is the 15,557 collected less the 1,799 slow. Of the skips 136 want a browser and eight an old commit (f5be9110) that a shallow clone has not.
- **The breakages:** section 5.
- **The shipped days:** section 6.
- **The runs** of section 2a (thick weather), section 3 (the roads), section 3a (La Palma) and section 3c (the 42 captains) were all sailed on it.
- **Lint:** clean.

On d4cff521, before the two mends of section 3c, neither of which writes anything new in a save but the mark of his own cast:

- **The saves** of section 2: twenty, all the same.

On 803fc6a7, before the join with 404:

- **The files beside its own,** with their slow tests (`test_anchor_first`, `test_prize_home`, `test_company_left_asleep`, `test_ports`, `test_crews`, `test_captain_trials`, `test_brains`): 289 passed, the pinned trial of section 7 among them.

**Not run here:** `tests/test_known_truths.py` with its slow tests, two hours for one hash, which rides the whole run of the stage (the lead's rule 9, as amended on 26 December). **Not run:** Windows.
