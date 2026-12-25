# Carried fault 374: a captain who stops where his cable cannot reach

Found by the chart's reader on 25 December 2026, with the marks of sixteen outer roads (package 147, carried fault 369). Built by package 134's builder, laid on carried faults 221, 372 and 313.

## In brief

- **The fault.** A captain bound in stops short of the port for his tide or his wind, and orders his anchor there. He never asked whether there was ground within his cable. Refused, he ordered it again at his next look, and all the while his state said "at anchor" as she sailed on.
- **It is not only the new marks.** The trunk has it today at roads it already marks: off Orotava, by night, a schooner ordered her anchor 201 times in five hours and was refused every time.
- **The mend.** He asks what the forecastle would say of the water where he is. If she can anchor, he anchors. If not, he stands on for the road itself and anchors over the first ground that serves. Come up with the road and still without ground, he lies to, and looks again every glass.
- **His state is "at anchor" when the anchor holds her,** and never before.
- **With it go the chart's three marks** that waited for it: Gibraltar's, Tarifa's and Ceuta's outer roads.

## 1. What was wrong

At three places a captain stops before he is in:

1. at the outer road, when the tide does not serve or it is night;
2. as far in as the wind serves;
3. in pilot water, where the wind has failed him.

He counts the road as reached a mile and a half off. The bottom there can be far out of reach where the road itself is good. **At 25 of the 127 ports** there are more than eighty fathoms at some place within a mile and a half of the road (72 places looked at round each, by the chart): these three and 22 that the trunk marks already. Eighty fathoms is as deep as the best bower can be used in, with its two cables of 120 fathoms spliced: the game lets no ship ride by less than three times the depth.

**And the world believed his state.** A ship put to sleep at such a minute was laid at anchor where she was: the chart's reader saw a brig making 4.6 knots in 298 fathoms counted "in port" a minute later, where she lay for an hour and a half.

## 2. What he does now

- **He asks the forecastle's own question** (`no_anchoring_here`, in `freesail/evolutions/scripts.py`): the anchor he would let go, its cable, and the water under the ship at that minute. It is the same rule by which the order is refused, so the two cannot differ.
- **She can anchor there:** he gives the order, as before.
- **She cannot, and the road is still before her:** the road is not yet reached for him. He stands on for it, as he did from farther off, and asks again every minute. Most roads have good ground at the mark, and there he anchors, nearer in than he used to.
- **She cannot, and he is come up with the road** (within a quarter of a mile): he orders "heave to" once, and the log gives both reasons: "the tide does not serve to enter Gibraltar, and no anchoring ground here: ...". He fills away as soon as she drives over ground that serves. When half an hour is out he fills away too, if she has driven off the road, to stand for it again; if she is at it still, he lies to for another. That is standing off and on, as ships did there.
- **The wind foul beyond the road:** the same. He used to run past the road and order his anchor in the deep beyond it. He stands back for the road now.
- **His state.** From the order till the anchor holds her he is on passage, which is true. When it holds he is "in port", or "at anchor" if he lies outside the port's reach. The book for the wait ("the tide to go in") is read then.
- **An anchoring that comes to nothing** no longer leaves him waiting: he looks again the next minute.

- **A prize** goes no farther than the road, having few hands (carried fault 221). Where the road itself is too deep for her cable she is taken on to the anchorage, as she is at a port with no road marked. Of the 127 ports that is Gibraltar alone, by the chart, once its mark is back. Without this a prize sent in there would have been left without an order off Europa.

It is one new question, one new wait and one place where the state is set, in `freesail/world/captains.py`; `freesail/world/brains.py` passes the prize's cable to the planner. **Nothing new is kept in a save.** A save made while she lies to off Tarifa, opened by its checkpoint and by replay and sailed on two hours, ends in the same log and the same place as the game that was never saved.

## 3. At the roads

One run each, from four miles off, at 20:00, 12 knots of wind out of the port so that it is foul to go in, five hours, seed 7. "Old" is this tree without the guard.

| Port | Ship | | Orders to anchor (refused) | Minutes "at anchor" with nothing holding her | Where the anchor held her |
|---|---|---|---|---|---|
@@ROADS

@@ROADSWORDS

## 4. The marks that go back

Gibraltar's and Tarifa's outer roads, as the chart had them at 2981e981, and Ceuta's, as at 4a63c00d. The list `ROADS_THAT_WAIT_FOR_374` goes out of truths 7-1117 and 7-1121 with them, as the chart session left it to be done. They are laid on the chart session's 52b30ddd. None of the three states a ground, for no pilot read names these places, and 7-1121 now asks that of sixteen marks where it asked it of thirteen; 7-1117 counts seventeen roads without a depth where it counted fourteen. The Strait's index holds 104 features, and the chart's hash is worked out again, d5bd91770d419fa0.

## 5. The tests (`tests/test_road_too_deep.py`)

| Test | On the old captain |
|---|---|
| Tarifa by night: he stands on over the deep to the road, and anchors there at his first order | @@OLD1 |
| Gibraltar by night, over the deep water: he lies to at the road, is told once why, lies to for another glass while she is at it, and anchors when ground serves | @@OLD2 |
| Gibraltar by day with the wind out of the bay: he stands off and on at the road till ground serves | @@OLD3 |
| A prize is not brought to lie in a road without ground | @@OLD4 |
| Put to sleep as she stands on, she is not laid at an anchor there | @@OLD5 |
| Anchored outside the port's reach he is "at anchor", reads his book for the wait, and weighs on the flood by day | @@OLD6 |

In the first three his state is tried at every minute, and is never "at anchor" or "in port" while nothing holds the ground. @@MUT

## 6. The shipped days

@@DAYS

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

@@PINSMORE

## 8. Not in this

- **At the anchorage itself** a captain still gives his order once and does nothing if it is refused. That is carried fault 357, in the design note.
- **A frigate told to blockade Gibraltar or Tarifa** was 12 and 21 miles off her station after eight hours (the chart's reader). The guard does not touch a captain on his station. The Strait's stream is enough to do it.
- **The wait itself** in the outer road, which is carried fault 312.

## 9. The checks

@@CHECKS
