# Report: standard case 7, the pilot takes her out, and Falmouth's way in

*The chart session, 1 January 2027. One bundle, by the lead's word: the case's second commit (the first, 6718ad4b2, was not passed by its readers), and Falmouth's way in by the eastern channel (9e21b90d, carried fault 566), which got two musts of
its own. Code: `freesail/world/dealings.py` (the pilot's conn), its constants in `freesail/world/ports.py`, his work and his captain's in `freesail/evolutions/runner.py`, one line of the captain's book in `freesail/world/captains.py`. Data: one mark in
`data/ports/falmouth.yaml`, and Carrick Road's mark in `data/charts/features/channel-west.yaml`. Tests: `tests/test_standard_case_7.py`, @N7@; two in `tests/test_ports.py`. The last course given (carried faults 571 and 650, 723e4c13) is merged beneath it.*

## The list

| Fault | What was done |
|---|---|
| standard case 7: given to him at her anchor the pilot put her ashore in many harbours where the trunk leaves her safe | he judges her cast, the room for it and his way from there before he weighs, and leaves her at her anchor and says why where one of them fails |
| the captain could not stop him in time | what the pilot had ordered and is not begun ends with his conn; the captain's anchor does not wait behind it; he is told |
| 336: a pilot could not be had at her anchor | her signal brings him from the quay, by day; told he is not wanted, his boat takes him off |
| 581: he brought her up where she could swing on to a rock | he asks the rule every berth of the game's is chosen by |
| 566, Falmouth: the way in ran over the Black Rock | one mark more, in the eastern channel |
| the two musts on that: eight games from the eastward and a brig from the south on the Black Rock | he leaves a mark she would turn back from; the captain's book does not anchor her under his conn |
| 305: a seventy-four at anchor in Carrick Road aground over low water | the road's mark moved to mid-channel; it also takes the frigate off the bank in the last of the eight |
| 566, Ferrol: the way out passed forty metres from the shore under San Felipe | both tracks laid again in mid-channel, out of the list of tracks still to be drawn, for he put her ashore on the old one in three winds of twelve |

## Before he weighs

He judges her cast, the room for it, and his own way out, by the chart's water at the hour she will be under way and its dangers. Where one of them
fails **he leaves her at her anchor and says which, and what he waits for.** Her captain may still weigh her himself; then he has her, and the pilot says so.

1. **How she will cast.** Measured first: 300 casts of a frigate under her topsails at 25 ports, in twelve knots and every stream the day had, ordered on either tack. 256 went as ordered and 44 against the order. What tells them apart is how she lies at a short stay, when the anchor breaks out: between the wind on her hull and the stream on it, which counts by
   the square of its rate (seven tenths of a knot holds her as hard as the twelve knots of wind). Two points off the wind so, or three and a half with the stream from abaft her beam, she may go the way she lies whatever is ordered; with the stream setting up in the wind's eye, either way. **That foretells 40 of the 44, and makes him wary for nothing in 39 of the 256.** How she lay to her long cable,
   which he went by at first, foretells 21: at Catania she lay 21 degrees off the wind then and 45 at a short stay, was cast against his word, and was on the town's rocks. So: where she may go another way than he orders, there must be room that way too. He reckons by the stream as it will be when she breaks out, at the soonest and the latest.
   Where his first course lies by the wind and she must be cast away from it, he wants five cables clear all round by the lee as well, for she stands on till her anchor is fished.
2. **The room.** A cable clear astern, to leeward, and ahead by the wind, and the set of the stream meanwhile; longer in a strong stream, whose way she has to lose first (Messina). Cast on the other tack from his course, a cable and three quarters more to leeward while the hands wear her round. All of it
   with half a cable of water to either hand: at Calais there was water for her all along the line he had reckoned, and none half a cable inside it, where she fell.
3. **The way from there.** His legs are judged from where the cast leaves her, and from half a cable either side of it, by his line or straight for the mark, with three quarters of a point of
   leeway on any she sails by the wind. On a leg seven points from the wind she had made eleven degrees of it, out of the channel on to the Lugo rock.
4. **His own line.** Each leg of his track is asked of the chart. Where it runs over a rock or ground too shoal for her he waits for the tide that serves; where none does, he does not weigh her: "my way to 41 52 N 8 40 E
   lies over the Citadel Rock; we lie here and do not take her over it: no tide serves for it, sir."

What he says: "she has no room here to cast and come round for ..., the wind at N; we lie here and wait for water, about half past twelve in the afternoon"; "the flood will have her lying with the wind on the larboard bow, and she has no
room to cast that way; we lie here and wait for the stream to slacken"; "with the ebb setting up in the wind's eye she may cast either way, and she has not the room for both"; "she will not lie up for ... with the ebb running a knot and the wind at SW by W; we lie here and wait for the wind to serve". Within a quarter of an hour of being given her; once for each thing he waits for, and
again when it is another.

**He brings her up only where she can swing** (carried fault 581): he asks the rule every berth of the game's is chosen by, `regimes.floats_on_her_circle`, which
counts the chart's dangers on her circle; he had read the water alone, and brought her up a cable from the Black Rock. The far captains ask the same function.

## When the captain takes her back

**What the pilot had ordered and is not begun ends with his conn, the weighing with it while the anchor holds, and the captain is told** what has ended, what is in hand and how she is: "I have the conn; Mr Pascoe stands by and will
still warn of his water. What he had ordered is belayed: wearing ship. The anchor is aweigh, and the hands are at it. She goes ahead at 3 knots, and the helm has SSE (158°)." On the way in he is told how she goes as well: one assertion of `tests/test_ports.py` had the shorter answer, and is turned.

**The captain's anchor, his `heave to` and his `box her off` do not wait behind the pilot's work,** in hand or not: "Belayed wearing ship, by the pilot's order: the captain's comes first, 'come to anchor'." Every order of the pilot's goes through one door, which marks what it starts as his; the mark is
saved with the work. Weighing her, boxing her off or anchoring her himself, her captain has her: he weighed while the pilot lay waiting, and the pilot conned her with no sail set.

## A pilot had at her anchor (carried fault 336, built here in part)

`hail the pilot` at single anchor in port by day makes the signal, and his boat brings him from the quay; he stays till he has taken her out or is told that he is not wanted (`decline the pilot`), when his cutter comes off for him. By night, where the port shows him no light, none comes, and the answer says so. **Left of 336, and not here:** a pilot inward who takes a ship standing off to round a point for one standing out to sea goes home
too soon, paid; and one whose work is long done is not always put off (Oran's was aboard twenty hours on, Falmouth's went to Roscoff). With her captain's word he goes now, at any time.

## Falmouth's way in, and Carrick Road

**From the eastward the pilot took her past the eastern channel's mark to the outer road, and from there across the Black Rock:** eight of the officer's reader's games. Now a mark from which she would turn back more than eight points for the next is left as soon as she makes the next by an open way. Six of the
frigate's and two of the schooner's, the wind SE, SSE and S: **all eight are berthed, in 83 to 98 minutes, and pass the rock at three cables.**

**A merchant brig from the south under her rules captain, the pilot aboard:** the captain's book has a line, "the anchorage", that brings her up within 1.8 miles of her berth in soundings, and it brought her up in the mouth while the pilot conned her on. The berth is his word as the leg is, and the book leaves out both while he has
the conn. She is anchored in Carrick Road at 255 minutes.

**Carrick Road's mark lay on the slope of St Mawes bank** (50.16307 N 5.03453 W): six metres of water forty metres to the eastward of it and three and a half at a hundred, where Imray has "between St Mawes and Falmouth banks, 7 to 17 fathoms". The frigate of the last of the eight, the wind SE at half past ten, was brought to it at five
knots; her hands take three minutes to come to stations; and she ran on to the bank. It is now in the middle of the channel, **50.1620 N 5.0370 W**, sixteen fathoms, with nine and a half metres or more for 230 m all round.

- **Carried fault 305 goes with it.** Over a spring's low water, fourteen hours at single anchor, the wind N, E, S and W: at the old mark the seventy-four lay aground 45, 80, 290 and 205 minutes, and a first-rate longer. At the new one neither touches.
- The track to sea from the new mark no longer runs through the Black Rock's own size, and the road has the water of its own figure: a row goes from each of the two lists of `tests/test_ports.py` that held them.

**From the southward, the frigate given to him a mile south of the outer road,** 14 June, twelve knots, at six, ten and half past two:

| Wind | the trunk | the way in alone (9e21b90d) | the bundle |
|---|---|---|---|
| S, SW | berthed, six of six | the same | the same, "this is the berth" at 33 to 43 minutes |
| W | three of three | three of three | two at 35 and 37; on the strong of the flood she will not lie up to mid-channel, and he waits at anchor for it to slacken: the berth at 162 |
| E | three of three, by the western channel | none: he waits for the wind | **three of three, by the eastern channel,** at 30 to 41 |
| NW, N | he waits for the wind, six of six | the same | the same |

None aground. **For the owner's question, why it is better seamanship to wait outside with the wind at E: it was not, and he no longer does.** The way in alone had taken her to the outer road first, from where she cannot lie up the eastern channel; from the southward she fetches it, and he sees that now. He
waits only with the wind before the beam of the channel, N and NW, in ten fathoms good ground; a ship of the day would have turned up with the flood, and he has not that art.

**And once he had begun to wait he could wait for ever:** given her in the first second of a game, he read tick 0 as "never looked" and did not look at the water again. The trunk's, one word.

## What the case was

Player B's game of 26 December 2026: into Falmouth under the pilot, anchored, ashore and back, and then
"let the pilot take her out". The frigate had weighed with no sail set and drifted half an hour before he
was given her. He steered her for the outer road, which lay astern, for forty minutes; she went
astern under his courses, took the mud, and did not float in twelve hours.

## The cause

**His way out was never the way he takes her in.** Inward he goes by the channel's marks, judges each leg for
the wind, the stream and the water, and brings her up to wait for the tide. Outward he had one mark, the
outer road, and a straight line to it. At Falmouth that line lies over the Black Rock. Given her at
anchor he took the conn and did nothing at all.

Every port's pilot was then tried, in two winds each, and the rest of the rules below are each
what some port showed.

## What he does now, outward

1. **He goes by the channel's marks.** The port's `out`, which Falmouth now has (the eastern channel, on
   White's leading line); or, where his track to sea begins across land or a shoal from the road (Ferrol,
   Setúbal), the marks he comes in by, backward. Where the marks end at the road he takes her on to an offing.
2. **He leaves a mark for the water between, and not for how far off it is.** Up with it, or nearer the next,
   and the way to the next open, he leaves it. The way foul until she is up to it, he stands on to within half
   a cable. A mark that lies inside her he does not go back to.
3. **His legs are judged from where she lies,** with the stream that would set her in again before she has way
   on her; a leg she sags off is good where the way on from it is, and **then he holds that board for the mark** and does not put her about for the line she has sagged from: at Bona, the wind at N, he was five hours within five cables of her anchor, and is out in 33 minutes.
4. **He lies for the tide where his channel wants it** (Setúbal's bar, Paimboeuf, Lisbon's north side), says the
   hour, and weighs for it. What no tide covers he goes round.
5. **Given her at anchor** he judges whether to weigh, and how, as above.
   **Given her adrift with no sail set** he brings her up first, and weighs from there with her topsails set.
6. **He brings her up only where she has room** to come to and to swing. An anchor refused he does not wait for.
7. **With no way on her** he gives her the wind abeam before he gives her his course, has the spanker brailed up
   or the jib set, and after two minutes going astern has her boxed off; and gives no order over that, nor over a
   wear that waits its turn. **What a spanker is to a frigate a mainsail is to a schooner, and a lateen mizen to a xebec:** the
   after sail of any vessel of two masts or more is taken in. A topsail schooner was boxed off thirty times in the Basque Roads with hers standing, and ashore.
   Her yards are left braced up till she has way to turn to a freer course.
8. **Her yards are trimmed** when the wind has drawn two points since they last were, and not for one great
   turn alone. *This one rule works inward too;* nothing else here does.
9. **At his last mark he gives her up:** "she is out by ..., and yours, sir", where he said "this is the berth". **Where his way ends in a road with the land beyond it he brings her up there first,** and she is the captain's at her anchor: in the road of Verdon, before
   Royan, he had given her up under sail, six cables from the shore ahead, and she was on it in seven minutes, in ten winds of twelve.

It is one way of finding the channel for both: the same judging of a leg, the same waiting, the same weighing,
asked outward as it was inward. No captain of the world reads Falmouth's new mark; a test holds it.

## What was sailed

**Every port at her anchor, twelve winds.** 127 ports, a frigate, or a topsail schooner where the road has under six and a half metres; single anchor, twelve knots, 12 June 1805, given to him at once; five hours allowed. On the trunk he does nothing for a ship at her anchor, and she lies there.

@NINE@

**Falmouth's sixty,** five times of the tide by twelve winds: @SIXTY@

**The reader's 254,** every port in two winds, given at her anchor: @254@

**Falmouth's hundred,** as in the first commit's report, four of its five ways of being given not at her anchor: @HUNDRED@

**The officer's reader's eight games and the brig,** the eighteen in from the southward, Carrick Road's mark over a spring's low water and the 300 casts are above.

## The ports he does not take her out of, and what he says

The captain may weigh her himself at every one. Where his own line wants water or lies over a rock it is the track that is wrong, and it is on the list to be drawn again (566).

@REFUSING@

## What is still lost, and why

@LOST@

## What it costs

Waiting. @WAITS@

Nothing while no pilot has the conn. With it he looks past the mark in hand once a minute and judges his legs every five, as he does inward; waiting for the tide he tries the hours ahead at each such look.

## The figures that are judgement

All in `freesail/world/ports.py`, each marked so, and in `docs/dev/TuningNotes.md`. Measured first, on a frigate under her topsails in twelve knots at four ports: what she covers while she pays off (a cable), while she gathers way (a cable and a quarter), and to leeward till she is worn (a cable and three quarters); and the 300 casts, from which the stream's hold on her, the two points and
the three and a half. Judged: half a cable to either hand of all of it; five cables all round, cast away from a course by the wind; two miles of open water before her when he gives her up; and the nine of the first commit.

## Pinned days and tests that moved

| What | What it protects | Before | Now |
|---|---|---|---|
| `tests/test_laid_afloat.py`, Falmouth's row and the counts | every hull laid up or taken up at her anchor floats on her circle | the corvette and the five greater moved off the mark; 268 hulls at their marks, 48 moved | the three-decker alone is moved, 265 m; 273 and 43. The five tests of a mark where she would touch keep the old mark, as a made case |
| `tests/test_captains.py`, fault 135's edge | within half a mile, in water fit for her, she has arrived | along the line to the outer road | down the channel: that line now runs over the bank to the south |
| `tests/test_prize_home.py`, eight | a prize let go or put to sleep keeps the marks still before her | one mark inside the outer road | two |
| `tests/test_ports.py`, the conn taken back | he says he has given her up, and why | "(the helm was given another course)." | the same, "She goes ahead at 5 knots, and the helm has NNW (338°)." |
| the same, the wardroom's save in the Goulet, from 114,000 | he waits for the slack, and she comes to her berth with water under her | fifteen fathoms the least | @GOULET@ |
| `tests/test_known_truths.py`, the naval cruise and the merchant passage | their days line for line | @CRUISE@ |

@N7ROWS@

## Plants

@PLANTS@

## What ran, and what did not

Python 3.11.

@RAN@
