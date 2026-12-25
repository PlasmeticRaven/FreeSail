# Carried fault 374: a captain who stops where his cable cannot reach, and 413: a heave-to that waits for the lead

Found by the chart's reader on 25 December 2026, with the marks of sixteen outer roads (package 147, carried fault 369). Built by package 134's builder, laid on carried faults 221, 372 and 313.

## In brief

- **The fault.** A captain bound in stops short of the port for his tide or his wind, and orders his anchor there. He never asked whether there was ground within his cable. Refused, he ordered it again at his next look, and all the while his state said "at anchor" as she sailed on.
- **It is not only the new marks.** The trunk has it today at roads it already marks: off Orotava, by night, a schooner ordered her anchor 201 times in five hours and was refused every time.
- **The mend.** He asks what the forecastle would say of the water where he is. If she can anchor, he anchors. If not, he stands on for the road itself and anchors over the first ground that serves. Come up with the road and still without ground, he lies to, and looks again every glass.
- **Near the land he takes her way off first.** With the shore close ahead of him he lies to before he anchors, and over the deep he stands on no nearer the shore than she needs to lose her way. Without this the guard left two runs of twelve off La Palma worse than the trunk; with it none is (section 3a).
- **An order to heave to waits for no cast of the lead** (carried fault 413), as an order to anchor does not since 313 (section 3b).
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

- **He asks the forecastle's own question** (`no_anchoring_here`, in `freesail/evolutions/scripts.py`): the anchor he would let go, its cable, and the water under the ship at that minute. It is the same rule by which the order is refused, so the two cannot differ.
- **She can anchor there:** he gives the order, as before.
- **She cannot, and the road is still before her:** the road is not yet reached for him. He stands on for it, as he did from farther off, and asks again every minute. Most roads have good ground at the mark, and there he anchors, nearer in than he used to.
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

It is one new question, one new wait, one look ahead of her, one filling away and one place where the state is set, in `freesail/world/captains.py`; `freesail/world/brains.py` passes the prize's cable to the planner. **Nothing new is kept in a save.** A save made while she lies to off Tarifa, opened by its checkpoint and by replay and sailed on two hours, ends in the same log and the same place as the game that was never saved.

## 3. At the roads

Twenty-five runs, each sailed old and new: from four miles off, at 20:00, 12 knots of wind, five hours or till she takes the ground, seed 7. "Foul" is a wind out of the port, so that she cannot go in; "fair" has it on her quarter as she comes. "Old" is this tree without the guard. "Falsely" is the minutes his state was "at anchor" or "in port" while nothing held her.

| Port | Ship | Wind | Orders to anchor (refused): old | New | Falsely: old | New | The anchor held her, from the road: old | New |
|---|---|---|---|---|---|---|---|---|
| Ceuta | schooner | 330° | 25 (24) | 1 (0) | 29 | 0 | minute 65, 1.55 miles | minute 54, 0.8 miles |
| Ceuta | schooner | foul | 0 (0) | 0 (0) | 0 | 0 | not in the five hours | not in the five hours |
| Funchal | schooner | foul | 13 (12) | 1 (0) | 18 | 0 | minute 47, 0.36 miles | minute 47, 0.09 miles |
| Gibraltar | schooner | foul | 0 (0) | 0 (0) | 0 | 0 | not in the five hours | not in the five hours |
| Orotava | schooner | foul | 201 (201) | 1 (0) | 201 | 0 | not in the five hours | minute 98, 0.25 miles |
| Ponta Delgada | schooner | foul | 7 (6) | 1 (0) | 12 | 0 | minute 42, 0.35 miles | minute 42, 0.32 miles |
| Syracuse | schooner | foul | 4 (4) | 0 (0) | 4 | 0 | not in the five hours | not in the five hours |
| Tarifa | schooner | foul | 133 (102) | 1 (0) | 261 | 0 | not in the five hours | minute 280, 0.68 miles |
| Ustica | schooner | foul | 10 (9) | 1 (0) | 16 | 0 | not in the five hours, aground | minute 48, 0.32 miles |
| Valletta | schooner | foul | 1 (0) | 1 (0) | 6 | 0 | minute 176, 1.94 miles | minute 176, 1.94 miles |
| Ajaccio | schooner | fair | 10 (9) | 1 (0) | 15 | 0 | minute 98, 0.74 miles | minute 98, 0.73 miles |
| Ceuta | schooner | fair | 1 (0) | 1 (0) | 9 | 0 | minute 110, 1.91 miles | minute 110, 1.91 miles |
| Genoa | schooner | fair | 3 (2) | 1 (0) | 9 | 0 | minute 47, 1.09 miles | minute 54, 0.59 miles |
| Gibraltar | schooner | fair | 7 (6) | 1 (0) | 11 | 0 | minute 50, 1.42 miles | minute 55, 1.46 miles |
| Lipari | schooner | fair | 19 (18) | 1 (0) | 23 | 0 | minute 59, 0.01 miles, aground | minute 61, 0.18 miles, aground |
| Messina | schooner | fair | 0 (0) | 0 (0) | 0 | 0 | not in the five hours, aground | not in the five hours, aground |
| Santa Cruz de Tenerife | schooner | fair | 0 (0) | 0 (0) | 0 | 0 | not in the five hours, aground | not in the five hours, aground |
| Syracuse | schooner | fair | 8 (7) | 1 (0) | 13 | 0 | minute 47, 0.86 miles | minute 47, 0.86 miles |
| Tarifa | schooner | fair | 134 (133) | 1 (0) | 138 | 0 | minute 192, 6.49 miles | minute 238, 1.1 miles |
| Funchal | frigate | foul | 15 (14) | 1 (0) | 20 | 0 | minute 49, 0.34 miles | minute 53, 0.32 miles |
| Syracuse | frigate | foul | 0 (0) | 0 (0) | 0 | 0 | not in the five hours | not in the five hours |
| Ustica | frigate | foul | 12 (11) | 1 (0) | 17 | 0 | minute 48, 0.22 miles | minute 51, 0.15 miles |
| Ceuta | frigate | fair | 83 (71) | 1 (0) | 151 | 0 | not in the five hours | minute 53, 0.57 miles |
| Gibraltar | frigate | fair | 10 (9) | 1 (0) | 15 | 0 | minute 49, 1.06 miles | minute 49, 1.07 miles |
| Tarifa | frigate | fair | 72 (69) | 1 (0) | 89 | 0 | minute 141, 5.14 miles | minute 81, 1.65 miles |

- **All told:** 768 orders to anchor of which 707 were refused, and 1,057 minutes falsely at anchor. Now 19 orders, none refused, and not one minute.
- **In six runs he gives no order now:** she does not come to the road in the five hours, or takes the ground first. Five of them are the same old and new. In the sixth, Syracuse by the foul wind, the old captain ordered his anchor four times in the deep, and was falsely at anchor for four minutes.
- **No run is worse.** Ustica took the ground on the old captain, and does not now. At Lipari she touches in both: at two knots as the anchor went on the old captain; now at half a knot, an hour after her anchor held her.
- **Two take the ground under way, old and new alike,** before any order to anchor: Messina on the Braccio of San Raineri at four knots, and Tenerife at five knots and a half, five miles from the road. The guard has no part in it. Those are of the finding of the passage, and are not mended here.

## 3a. At an anchorage: Santa Cruz de la Palma

The chart session's captain counted himself at anchor there in 200 fathoms. The road is ninety metres from the shore, with a hundred fathoms and more half a mile off it. A schooner from four miles off, 12 knots of wind, seed 7, six hours; by night she stops for the tide or the dark, by day she goes straight in if the tide serves.

"Trunk" is this tree without the three commits. The column with rule 1 alone was sailed without 413. Speeds are those at which she took the ground, in the order she took it; after the first she floated off again. "No" is that she never touched in the six hours.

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
| 20:00 | S | 8 (7), 11 | six knots as the anchor went | six knots and a half as the anchor went | one knot | **one knot** |
| 20:00 | SW | 7 (6), 9 | six knots and a half as the anchor went | four knots and a half as the anchor went | one knot | **one knot** |
| 20:00 | W | 20 (10), 54 | no | no | no | **no** |

In every run but the trunk's he gives one order to anchor, none is refused, and he is never falsely at anchor.

**No run is worse than the trunk's in the column named.** Ten of the twelve took the ground on the trunk, eight of them at five knots or more. As named five do, none above one knot, and in each of the five she is at her anchor.

**Why both rules are in.** The guard alone left two runs worse than the trunk: the wind north by day (safe on the trunk, two knots and a half) and south by night (six knots, six and a half). Rule 1 cures both. But rule 1 alone leaves a third worse: the fair wind by night, two knots where the trunk struck at one. Rule 2 cures that.

**What else was tried on the one run,** the wind north by day, before the way-off rule was let in: her course shaped at every look (she struck at four knots) or at the order only (one and a half); easy sail (two knots), and again after the passage book had set plain sail (six); the two together (six, or aground with no way on her); and asking every five seconds, which changes nothing, for the depth under her is read once a minute. None cured it.

**That run was safe on the trunk by luck.** The old captain ordered his anchor a dozen times and shaped his course as often, and let go with the shore forty yards off. With the wind ten or twenty degrees to the west of north the trunk struck at six knots; as named she strikes at one knot in the first, and is safe in the second.

**The nearest thing to a question is the fair wind by night.** On the trunk she touched once at one knot and stayed there. As named she touches at half a knot, floats, and touches again at one knot. The road is ninety metres from the shore and the wind blows on to it, so she swings to where the water is thin. It is no worse by the knots. Where he anchors belongs to the design note (`Design-ComeToHerAnchor.md`).

## 3b. A heave-to goes before the lead (carried fault 413)

The rule above orders "heave to" with the shore close ahead, and the order waited behind any cast of the lead that was in hand or waiting for hands. It waited in the same line as an order to anchor did before 313.

- **The mend.** `heave_to` is one more name where the casts are let be for an anchoring (`LETS_CASTS_BE`, in `freesail/evolutions/runner.py`). The log says "Belayed heaving the lead: the hands are wanted to heave to."
- **A station that stands by for the cast** is told and woken, as for the anchor (`cast_let_be`, in `freesail/api/readings.py`; it was `let_be_for_the_anchor`).
- **Not a tack and not a wear:** a captain who sounds as he comes about would lose every cast. And a heave-to that waits for sail being set waits still.
- **Off Falmouth at four knots,** the lead just ordered: the frigate and the schooner began to heave to 87 seconds after the order. Now it is in the next second.
- **Off La Palma,** the twelve runs of section 3a and the four with the wind near north were sailed again with both rules and without 413. In six of the sixteen a heave-to waited behind a cast, seven times in all, for 14 to 87 seconds; at five knots she runs two hundred and forty yards in the longest. In none had she struck before the heave-to was begun, and the runs that take the ground are the same six with 413 and without. So it is not 413 that keeps her off here. It takes away a wait that could put her ashore, and it is no more than that.
- **What becomes of the cast, for a player:** order the lead and then "heave to", and the lead is put away. The log says so. Order it again when she lies to.
- **That is a cost.** A ship was commonly brought to for the deep-sea lead, and one who orders the cast first and heaves to after it loses the cast. The captain's own way is to heave to first and then to order the cast, and it is not touched.

The lead put this cost to the owner, whose word on 25 December is: "Yes, a heave to can go ahead of a sounding lead." It stands as built. It is a commit by itself because it was laid before that word was in. Section 3a's table was sailed with it.

## 4. The marks that go back

Gibraltar's and Tarifa's outer roads, as the chart had them at 2981e981, and Ceuta's, as at 4a63c00d. The list `ROADS_THAT_WAIT_FOR_374` goes out of truths 7-1117 and 7-1121 with them, as the chart session left it to be done. They are laid on the chart session's 52b30ddd. None of the three states a ground, for no pilot read names these places, and 7-1121 now asks that of sixteen marks where it asked it of thirteen; 7-1117 counts seventeen roads without a depth where it counted fourteen. The Strait's index holds 104 features, and the chart's hash is worked out again, d5bd91770d419fa0.

## 5. The tests (`tests/test_road_too_deep.py`)

| Test | On the old captain |
|---|---|
| Tarifa by night: he stands on over the deep to the road, and anchors there at his first order | fails: his order is refused, and given again |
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

The second was red when it was first run with 413 under the guard, on 25 December at 21:54: until then it had been run with the guard alone and with the way-off rule, and not with 413. With 413 the heave-to waits for no cast, so she lies to a little farther out, and ground comes under her twelve minutes later, in the second glass and not in the first. The test had asked that he anchor before the first glass was out. It now asks what its words said: that no minute with ground under her goes by before the order, and that the order comes within the glass then running and not at its end. A captain who looks for ground only at the end of a glass fails it.

- Before: `assert len(let) == 1 and let[0].tick < glass`, where `glass` is the end of the first.
- Now: `assert len(let) == 1`; `assert all(m[4] for m, _ in lay)`, where `lay` is every minute before the order and `m[4]` is why she could not have anchored in it; and `assert let[0].tick < lay[-1][1]`, the end of the glass then running.

In the first three, and in those at La Palma, his state is tried at every minute, and is never "at anchor" or "in port" while nothing holds the ground. Each part of the three commits is being taken out in turn, 33 breakages, and what each does to the tests is written here when they have ended.

## 6. The shipped days

**Being sailed when this page was first pushed,** old beside new, and written in here when they have ended: the days that move, and in how many a captain is "at anchor" by his state on the trunk while nothing holds his ship.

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

The court goes by the prize lying in the port and not by that mark. In every run its day was set within a minute of her anchor holding, and the seven days were then cut short by hand. The one difference: asleep, with the court done, a prize with a free captain is gone from the sea, and one whose captain is held lies at her anchor till he has her back. That is the ships session's rule for any ship with a station held.

## 10. The checks

On the three commits, laid on 404 and the one hash of the prize (bac12d8e), 25 December:

- **Its own tests and those beside it,** with their slow tests (`test_road_too_deep`, `test_anchor_first`, `test_prize_home`, `test_company_left_asleep`, `test_ports`): 225 passed.
- **Beside the ships session's mend of 381,** which changes neighbouring lines of `Captain._leg_reached`: `test_crews` and `test_captain_trials` with their slow tests, 64 passed, 381's four cases and the pinned trial of section 7 among them.
- **Lint:** clean.

**Not yet run when this page was first pushed,** and to be run before the hash is named: the breakages, a save made while she lies to on this base, the shipped days, the chart session's 42 captains, the guards that read the whole tree, and `tests/test_trials_144.py` with its slow tests. **Not to be run here:** the known truths, the gate days, Windows.
