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

## Before he weighs

He judges her cast, the room for it, and his own way out, by the chart's water at the hour she will be under way and its dangers. Where one of them
fails **he leaves her at her anchor and says which, and what he waits for.** Her captain may still weigh her himself; then he has her, and the pilot says so.

1. **How she will cast.** Measured first, a hundred and sixty-nine casts at four ports, she ordered on the tack against the way she lay canted. With the stream setting up before her beam, she pays off the way she is canted whatever is ordered from four points on (53 of 56), and as ordered with less
   (8 of 8); with the stream up in the wind's eye, either way from two points and three quarters; in a lee tide as ordered. He looks when she has swung to the stream, and reckons her cant by the stream as it will be when she breaks out. So: canted for certain, she is cast that way or not at all; where it may be either, there must be room both ways. Where his first
   course lies by the wind she must be cast on its tack.
2. **The room.** A cable clear astern, to leeward, and ahead by the wind, and the set of the stream meanwhile; longer in a strong stream, whose way she has to lose first (Messina). Cast on the other tack from his course, a cable and three quarters more to leeward while the hands wear her round. All of it
   with half a cable of water to either hand: at Calais there was water for her all along the line he had reckoned, and none half a cable inside it, where she fell.
3. **The way from there.** His legs are judged from where the cast leaves her, and from half a cable either side of it, by his line or straight for the mark, with three quarters of a point of
   leeway on any she sails by the wind. On a leg seven points from the wind she had made eleven degrees of it, out of the channel on to the Lugo rock.
4. **His own line.** Each leg of his track is asked of the chart. Where it runs over a rock or ground too shoal for her he waits for the tide that serves; where none does, he does not weigh her: "my way to 41 52 N 8 40 E
   lies over the Citadel Rock; we lie here and do not take her over it: no tide serves for it, sir."

What he says: "she has no room here to cast and come round for ..., the wind at N; we lie here and wait for water, about half past twelve in the afternoon"; "the stream has her lying with the wind on the larboard bow, and she has no
room to cast that way; we lie here and wait for it to turn her head"; "she will not lie up for ... with the ebb running a knot and the wind at SW by W; we lie here and wait for the wind to serve". Within a quarter of an hour of being given her; once for each thing he waits for, and
again when it is another.

**He brings her up only where she can swing** (carried fault 581): he asks the rule every berth of the game's is chosen by, `regimes.floats_on_her_circle`, which
counts the chart's dangers on her circle; he had read the water alone, and brought her up a cable from the Black Rock. The far captains ask the same function.

## When the captain takes her back

**What the pilot had ordered and is not begun ends with his conn, the weighing with it while the anchor holds, and the captain is told** what has ended, what is in hand and how she is: "I have the conn; Mr Pascoe stands by and will
still warn of his water. What he had ordered is belayed: wearing ship. The anchor is aweigh, and the hands are at it. She goes ahead at 3 knots, and the helm has SSE (158°)." On the way in he is told how she goes as well: one assertion of `tests/test_ports.py` had the shorter answer, and is turned.

**The captain's anchor, his `heave to` and his `box her off` do not wait behind the pilot's work,** in hand or not: "Belayed wearing ship, by the pilot's order: the captain's comes first, 'come to anchor'." Every order of the pilot's goes through one door, which marks what it starts as his; the mark is
saved with the work. Weighing her, boxing her off or anchoring her himself, her captain has her: he weighed while the pilot lay waiting, and the pilot conned her with no sail set.

## A pilot had at her anchor (carried fault 336, built here in part)

`hail the pilot` at single anchor in port by day makes the signal, and his boat brings him from the quay; he stays till he has taken her out or is told that he is not wanted (`decline the pilot`), when his cutter comes off for him. By night, where the port shows him no light, none comes, and the answer says so. @336@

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
   on her; a leg she sags off is good where the way on from it is.
4. **He lies for the tide where his channel wants it** (Setúbal's bar, Paimboeuf, Lisbon's north side), says the
   hour, and weighs for it. What no tide covers he goes round.
5. **Given her at anchor** he judges whether to weigh, and how, as above.
   **Given her adrift with no sail set** he brings her up first, and weighs from there with her topsails set.
6. **He brings her up only where she has room** to come to and to swing. An anchor refused he does not wait for.
7. **With no way on her** he gives her the wind abeam before he gives her his course, has the spanker brailed up
   or the jib set, and after two minutes going astern has her boxed off; and gives no order over that, nor over a
   wear that waits its turn.
8. **Her yards are trimmed** when the wind has drawn two points since they last were, and not for one great
   turn alone. *This one rule works inward too;* nothing else here does.
9. **At his last mark he gives her up:** "she is out by ..., and yours, sir", where he said "this is the berth".

It is one way of finding the channel for both: the same judging of a leg, the same waiting, the same weighing,
asked outward as it was inward. No captain of the world reads Falmouth's new mark; a test holds it.

@MEASURES@

## Falmouth, old beside new

A hundred games: the frigate at anchor in Carrick Road and in the outer road; five winds, twelve knots; two hours of
the tide; and five ways of being given to him: under way by the game's own `get under way`; her topsails set, weighed,
and given as the anchor comes aweigh; given at her anchor; and weighed with no sail set, and given at once or
after twenty minutes' drift, plain sail ordered as he is. Two hours allowed. Seven are lost before he is given her, on both trees.

| given to him | games | out | at anchor, or under way still | aground |
|---|---|---|---|---|
| at her anchor | 20 | 0 → 12 | 20 → 7 | 0 → 1 |
| under way | 19 | 8 → 13 | 5 → 6 | 6 → 0 |
| as the anchor comes aweigh | 20 | 7 → 9 | 3 → 4 | 10 → 7 |
| weighed with no sail | 20 | 9 → 11 | 4 → 6 | 7 → 3 |
| twenty minutes adrift | 14 | 7 → 10 | 1 → 2 | 6 → 2 |
| **all** | 93 | 31 → **55** | 33 → 25 | 29 → **13** |

**Given to him at her anchor,** which is what a player would do, he used to do nothing in any of the twenty; she goes out now
in twelve, waits for the wind or the tide in seven, and is lost in one.

**Of the thirteen still put aground, nine were lost on the trunk too, and four were not** (three of those were brought up there;
one went out). Each of the four was played again with its log:

- **Two are one fault of the engine's** (below, *a wear that waited its turn*): a frigate at anchor in Carrick Road with a fair
  northerly wind, and one given as her anchor came aweigh in the outer road, the wind south-west.
- **Two lie going astern while the hands cat the anchor.** He has her boxed off after two minutes, and the order waits its turn
  behind the anchor; she has gone a cable or two astern by then. In both the trial weighed her itself, with her topsails aback
  or nothing set; by the game's `get under way` none of the nineteen is lost.

The one that went out on the trunk and waits now: the outer road, the wind west, weighed with no sail set. He brings her up again
to get sail on her, and then lies there, for she will not lie up for the outer road against the ebb.

## What is still lost, and why

Twenty-three of the 254 games at every port. **Twenty-one were lost on the trunk as well; two were not** (Morlaix with the wind on
the beam, St Mary's with it fair).

- **Sixteen within a quarter of an hour of being given to him,** under way with the shore close to leeward and a cable or two of water:
  Augusta, Cartagena, Civita Vecchia, Gaeta, Lampedusa, Lorient, Marsaxlokk, Morlaix twice, Oran, Port Mahon, Porto Palo, Rochefort,
  Santander, Syracuse twice. The trial weighs her by `get under way` at every port, whatever the wind, and gives her to him
  after. Given to him at her anchor, see the table below.
- **Morlaix** is one of them and new with the wind on the beam. The river holds 2.8 m at the datum along his marks, and a frigate draws 4.6;
  the trial puts one there because the anchorage has eight. The trunk brought her up where she lay. Now he finds no room
  for her to swing, which is so, and stands on for a better berth that the river has not got. A merchant brig is taken out.
- **St Mary's** is new with the wind fair: she strikes the Bartholomew Ledge 191 m from its head. That is the reach every
  rock is given (carried fault 330): the Sound is three cables wide there. On the trunk she passed it by the luck of
  another course.
- **Four after he has given her up:** Vigo twice, La Rochelle and Royan with the wind on the beam. He takes her to the
  road, says so, warns of the shoal ahead, and nobody in the trial gives an order; she stands on and strikes.
- **Two at the anchor he brought her up by:** La Maddalena, fair, where she falls back on her cable on to the reach of the rocks
  in the middle of the sound, which the water by the chart does not show him; and St Malo, on the beam, where she
  tails over the bank as the ebb leaves it, at the same minute as on the trunk.

**What an open track would mend and this does not:** tracks that hold less water than the ships that lie in the
road (Lisbon's north side, 3.2 m at the datum; Setúbal's bar, 2.1; Morlaix; Paimboeuf). He lies for the tide
at each. They are the chart's to draw again, each against its pilot.

## The lines the lead asked for

- **The ship already adrift:** brought up first, and weighed from there with her topsails set; where the water is too
  deep to bring her up, her topsails are set and she is taken from where she is.
- **The pilot who leaves in the middle:** his boat, asked for while she lay at anchor, came off and took him out of her
  in the middle of Carrick Road under his own conn. Given the ship again he sends the boat home. Put over the side by the captain's
  order he goes, as before.
- **"The master thinks she will float as it makes", said at the top of a spring:** it is in
  `freesail/world/ground.py`, `_masters_word`, and is not the pilot's. Not mended here: a line for the carried list.
- **Falmouth's captains coming in, old beside new:** eighteen games, six winds by three hours, four hours allowed. Twelve berthed on both trees, each within three minutes of the other;
  the six with the wind north and north-west lie brought up and wait for it on both.
- **The test's side:** the whole games ask that she pass to the eastward of the Black Rock, as White, Imray and Collins
  have the channel; my first draft of them asked for the west. No test of the trunk's is changed by this commit.

## A wear that waited its turn: the engine's fault (carried fault 571), not built here

**A tack or a wear the helm orders for a course waits its turn while the hands are at other work, and is begun when the turn
comes whether she has come round meanwhile or not.** She is then taken round a second time, on to the tack she had left. In Carrick
Road the pilot orders SE by S, she comes round of herself to SSE, and the wear runs then: north-west, and the mud at
45 minutes. Valletta and St Anthony's Head show it too. It is in `freesail/evolutions/runner.py`, the same on the trunk, and acts
on any ship under any captain; so it has a hash of its own, by the lead's ruling, and neither waits for the other. Tried in a
copy, a mend of some 25 lines takes both the games above out, in 53 minutes and in 29.

## The figures that are judgement

Nine, in `ports.py`, each marked so: half a cable to a mark that opens the way; four cables to cast and to
come to in; half a metre under her before he puts her about from a shoal; five miles of looking along a way out; half a
knot of stream weighed against by the wind, and a knot and a half with it abeam or abaft; a knot ahead to steer
at all, and two to be steered by; two minutes going astern before she is boxed off.

## What was tried and what it costs

- **Thirty-seven plants:** each rule taken out by itself in a copy of the code, and the thirty tests asked. Five were not caught at
  first, and each was given its test; all thirty-seven are caught now.
- **Two rules tried and dropped:** keeping her off a shoal only towards deeper water, which helped no game; and waiting for the tide
  by the depth under her alone, which stopped her for ever before the isles of Marseilles.
- **The cost:** nothing while no pilot has the conn. With it, he looks past the mark in hand once a minute and judges
  his legs every five, as he does inward; waiting for the tide he tries the hours ahead at each such look.

## The tests

Python 3.11, on this commit's code over the trunk at 0d2d188b1, whose code is ce3d50fe6's. (The trunk has since taken in be0302cb0, which
touches the replay, the look-out, the signals and five test files, and none of this commit's.)

- `tests/test_standard_case_7.py`, `tests/test_ports.py` and `tests/test_visitor_ashore.py` whole, the slow ones in: 152 passed.
- The guards by name: 15 passed, and again on this commit.
- The whole fast tier is the push check's on this commit.
- `tests/test_known_truths.py --slow` was **not run here**: it rides the stage's whole run (rule 9). What could move there is rule 8 alone,
  the yards trimmed on his way in.

## Every port, old beside new

127 ports, two winds: fair for the sea, and on the beam. A frigate, or a schooner where the road has under
six and a half metres. Under way by the game's own `get under way`, 12 knots of wind, 12 June 1805, nine in
the morning; three hours allowed. The figures are minutes from his taking her. "-": aground before he was given her, which is
the weighing's and not his.

| | out | waits at anchor for the tide or the wind | still under way | aground | lost before he had her |
|---|---|---|---|---|---|
| the trunk | 175 | 9 | 7 | 38 | 25 |
| now | 191 | 13 | 2 | 23 | 25 |

| port | fair, the trunk | fair, now | beam, the trunk | beam, now |
|---|---|---|---|---|
| agadir | out 25 | out 22 | out 10 | same |
| ajaccio | out 14 | out 13 | out 9 | same |
| alderney | out 12 | same | out 48 | out 22 |
| alfaques | under way | waits | waits | same |
| algeciras | aground 70 | out 108 | aground 44 | out 49 |
| alghero | out 14 | same | out 9 | same |
| algiers | out 36 | out 31 | out 19 | same |
| alicante | out 14 | out 12 | out 10 | out 8 |
| almeria | out 32 | same | out 28 | out 23 |
| angra | out 34 | out 15 | out 33 | out 6 |
| arrecife | - | same | - | same |
| augusta | out 12 | same | aground 3 | aground 8 |
| barcelona | out 12 | out 11 | out 7 | same |
| bastia | out 12 | same | out 7 | same |
| bizerta | out 26 | out 17 | out 10 | same |
| bona | out 16 | out 14 | out 10 | same |
| bougie | out 8 | same | out 110 | out 41 |
| boulogne | out 18 | out 17 | out 10 | same |
| brest | out 175 | out 144 | aground 168 | waits |
| cabras | waits | out 14 | out 47 | out 8 |
| cadiz | out 74 | same | out 61 | same |
| cagliari | out 13 | same | out 7 | same |
| calais | out 12 | same | out 8 | same |
| carloforte | out 12 | same | out 10 | same |
| cartagena | aground 2 | same | - | same |
| catania | out 12 | same | out 8 | same |
| ceuta | out 38 | out 39 | out 31 | same |
| civita-vecchia | aground 2 | same | - | same |
| collo | out 22 | out 15 | out 10 | same |
| corunna | out 54 | same | out 13 | same |
| dartmouth | out 33 | same | - | same |
| djidjelli | - | same | - | same |
| dover | out 23 | out 27 | - | same |
| downs | out 64 | same | out 108 | same |
| dunkirk | out 13 | same | out 8 | same |
| falmouth | out 37 | out 38 | aground 14 | out 29 |
| favignana | out 37 | same | under way | waits |
| ferrol | aground 38 | out 70 | aground 48 | out 61 |
| funchal | out 33 | out 15 | out 50 | out 6 |
| gaeta | aground 10 | same | out 9 | same |
| genoa | - | same | - | same |
| gibraltar | out 45 | out 43 | out 32 | out 33 |
| girgenti | out 15 | out 16 | out 9 | same |
| gulf-of-palmas | out 14 | same | out 9 | same |
| horta | out 10 | out 85 | out 5 | same |
| hyeres | out 161 | out 93 | under way | out 95 |
| ivica | out 31 | out 30 | out 22 | out 23 |
| la-calle | aground 36 | out 19 | out 12 | same |
| la-goletta | out 27 | out 34 | out 10 | same |
| la-rochelle | out 8 | same | aground 32 | same |
| lagos | aground 11 | out 13 | out 10 | out 8 |
| lampedusa | aground 1 | same | out 20 | out 18 |
| larache | out 32 | out 18 | out 13 | same |
| las-palmas | out 19 | out 14 | out 17 | out 8 |
| le-havre | out 66 | out 65 | out 105 | out 92 |
| le-palais | out 12 | out 13 | out 13 | out 10 |
| leghorn | out 16 | out 15 | out 8 | same |
| licata | out 15 | out 13 | out 9 | same |
| lipari | out 12 | same | out 8 | same |
| lisbon | under way | waits | under way | waits |
| lorient | aground 4 | same | - | same |
| maddalena | aground 135 | aground 17 | aground 11 | out 119 |
| malaga | out 23 | same | out 22 | same |
| marsala | out 16 | out 14 | out 12 | same |
| marsaxlokk | out 11 | same | aground 5 | aground 8 |
| marseille | out 10 | out 13 | under way | out 21 |
| mazagan | out 28 | out 18 | out 14 | out 12 |
| messina | out 15 | out 13 | - | same |
| mgarr | out 22 | out 21 | out 8 | same |
| milazzo | out 10 | same | out 9 | out 8 |
| mogador | out 11 | same | waits | same |
| morlaix | aground 18 | aground 4 | waits | aground 5 |
| naples | out 14 | same | out 9 | same |
| oporto | - | same | - | same |
| oran | - | same | aground 1 | same |
| oristano | out 13 | same | out 10 | same |
| orotava | out 10 | same | out 6 | same |
| paimboeuf | out 110 | out 111 | out 140 | waits |
| palamos | aground 9 | out 13 | out 12 | out 10 |
| palermo | - | same | - | same |
| palma | - | same | - | same |
| pantelleria | out 18 | out 14 | out 8 | same |
| plymouth | waits | out 62 | aground 26 | out 45 |
| ponta-delgada | out 33 | out 14 | out 32 | out 6 |
| poole | - | same | - | same |
| port-mahon | aground 2 | same | out 51 | out 53 |
| porto-farina | out 12 | same | out 9 | same |
| porto-ferrajo | out 12 | same | out 9 | same |
| porto-palo | out 10 | same | aground 5 | aground 15 |
| porto-santo | aground 6 | out 14 | out 10 | out 9 |
| portsmouth | out 150 | out 92 | out 150 | out 90 |
| rabat | out 16 | out 13 | out 7 | same |
| reggio | out 14 | same | out 8 | same |
| rochefort | aground 6 | aground 4 | - | same |
| rosas | out 11 | out 14 | out 11 | out 8 |
| roscoff | - | same | aground 17 | waits |
| royan | - | same | aground 59 | same |
| safi | out 14 | same | out 8 | same |
| san-fiorenzo | out 42 | same | out 41 | same |
| san-sebastian-de-la-gomera | out 27 | out 24 | out 9 | same |
| santa-cruz-de-la-palma | out 13 | same | out 7 | same |
| santa-cruz-de-tenerife | out 30 | out 15 | out 15 | out 7 |
| santander | aground 26 | out 45 | aground 1 | same |
| sciacca | out 15 | out 14 | out 8 | same |
| scilla | out 10 | out 16 | out 4 | same |
| setubal | aground 89 | under way | waits | under way |
| st-helier | out 29 | same | out 31 | same |
| st-malo | out 149 | out 164 | aground 118 | same |
| st-marys | out 36 | aground 19 | aground 10 | waits |
| st-pauls-bay | out 19 | same | out 14 | same |
| st-peter-port | out 35 | out 37 | out 29 | same |
| stora | out 16 | out 14 | out 9 | out 10 |
| syracuse | aground 5 | same | aground 3 | same |
| tabarka | out 23 | out 18 | out 12 | same |
| tangier | out 29 | out 33 | out 27 | out 30 |
| tarifa | out 40 | same | out 47 | out 29 |
| tarragona | out 18 | out 17 | out 9 | same |
| terranova | out 16 | out 15 | out 8 | same |
| torbay | under way | out 170 | waits | same |
| toulon | out 38 | out 34 | out 93 | out 40 |
| trapani | out 24 | out 20 | waits | same |
| ustica | out 13 | same | out 10 | same |
| valencia | aground 10 | out 11 | out 11 | out 10 |
| valletta | out 31 | same | out 24 | same |
| vigo | aground 132 | aground 108 | aground 99 | aground 88 |
| villefranche | - | same | out 9 | same |
| weymouth | out 73 | out 33 | waits | same |
