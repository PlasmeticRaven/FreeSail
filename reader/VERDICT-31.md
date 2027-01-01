NOT YET for standard case 7, 6718ad4b2. One must: given to him at her anchor, the pilot puts her ashore in many harbours where the trunk leaves her safe.

The thirty-first reading, 1 January 2027: `claude/charts-harbours` at 6718ad4b2, beside the trunk be0302cb0. OBSERVED means I ran it and saw it; INFERRED, that I read it in the code. On Linux, Python 3.11.18. All games have twelve knots of wind, on 12 June 1805.

## THE MUST. OBSERVED, on both trees.

**"let the pilot take her out", with the ship at anchor.** The report calls this what a player would do. It tried it at Falmouth alone, and lost one game in twenty. Its table of 127 ports gives her to him under way, and says of the rest "given at her anchor he would wait". He does not.

**Every port, at anchor, at nine in the morning, the wind fair and then abeam: 254 games.**

| | games |
|---|---|
| aground on the hash | 35 |
| of these, aground on the trunk too (Santa Cruz de Tenerife twice, Poole twice, Stora) | 5 |
| **of these, safe at anchor on the trunk** | **30** |

Twenty-six of the thirty strike within an hour and a quarter of the order, and three strike after he has left her. They are at Falmouth, Civita Vecchia (2), Cartagena (2), Leghorn (2), Lorient (2), Oran (2), St Mary's (2), Ferrol, Gaeta, Dover, La Goletta, Marseilles, Morlaix, Mgarr, Paimboeuf, Palma, Port Mahon, Roscoff, Ustica, Valletta, Villefranche, and after he has left her Augusta, Porto Palo and Reggio. Falmouth's trunk game is the one with the wind at N.

**Falmouth, twelve winds at five hours: 11 of 60 aground.** At six with the wind N, NNE, NE, W and NNW; at nine with N, NNE, NE, ENE and E; at noon with NNE; none at three in the morning or three in the afternoon. I ran the trunk for eight of the eleven, and she lies safe in all eight.

**It is not fault 571 alone.** I made a rough mend of 571 in a copy: a queued wear is dropped when she has come round already.
- At Falmouth it takes out six of the eight that I tried.
- Elsewhere it saves none of the twenty-five that I tried.

So 571 merged beside this hash would not clear it.

**What he does wrong.** Two things I see in the code and in the logs:
1. `_wait_at_anchor` asks `_room_to_cast` of each tack and, **where neither has room, weighs on the first all the same** (`tacks[0]`).
2. He looks only ahead. She drives astern first, and at Ustica, Mgarr, Villefranche and Dover she strikes by the stern.

**Least mend.** Where no tack has room he leaves her at her anchor and says so, and he asks a cable of water astern too. I tried that in a copy on twenty-six of the thirty: twelve are safe, and fourteen still strike. It does nothing for Falmouth. The fourteen want his first course judged from where her cast leaves her, with the room she takes to come round. At Falmouth at six with the wind W he weighs her and then wears her twelve points toward the mud.

## SHOULDS

1. **The report says of the trimmed yards "This one rule works inward too; nothing else here does". Not so.** A ship with no sail set and no way on her, given to him to be taken in, is now brought up, and weighed again with her topsails. Of ten such games six end otherwise than on the trunk, or at another time. At Plymouth with a fair wind she strikes the Knap after 57 minutes, where the trunk berths her in 69. At Falmouth with the wind abeam it is the better: berthed, where the trunk strikes. Least mend: ask `conn_inward` in `_bring_up_adrift`, or say it in the report and test it.
2. **The room to cast has no test.** With `_room_to_cast` not asked at all, the thirty tests of the case pass, the slow ones in, and so do the fast ones of `tests/test_ports.py`. The report says every rule taken out is caught.

## THE LEAD'S QUESTIONS

**(a) The nine figures: no cliff. OBSERVED.** Falmouth, Plymouth, Marseilles, Ferrol and Portsmouth, two winds, under way, each figure a fifth down and a fifth up: 180 games. Seventeen of the eighteen settings lose no ship that the figures as they stand do not. The one that does is two knots to be steered by, put up to 2.4: Marseilles with a fair wind goes aground at 116 minutes. That port's game is on an edge, for 1.6 knots and a smaller depth under her change it too, to waiting. I did not run Falmouth's hundred again with the figures moved. Each is a judgement a pilot could make. The mark at Falmouth is on White's leading line as he prints it, and no figure looks to me fitted to it.

**(b) Does he know too much? INFERRED: no.** He uses the chart, the tide for an hour to come, and the wind where she is and as it is now. He foretells no change of wind, and reads no other ship's intent.

**(c) The water he judges by. INFERRED.** The datum, the tide and her draught are rightly put together. The draught is her ship's file's: the game has no other for a laden day, and the ground uses the same one. One edge is below.

**(d) The two new groundings: his fault more than the port's. OBSERVED, given to him under way.**
- St Mary's, fair: on the hash he steers her S by E down the Sound on to the reach of the Bartholomew Ledge, at 19 minutes; the trunk has her under way still after three hours. He knows that ledge and its reach. The Sound is narrow, and there he would better lie at anchor.
- Morlaix, abeam: he says rightly that there is no water for her yet and that he brings her up in three fathoms to wait, and she runs ashore two minutes later as she comes to. The trunk has her waiting at anchor. The river is short of water, but the place and the moment he brings her up in are his.
- In my games Morlaix fair and Marseilles abeam go aground on both trees, under way, and sooner on the hash.

**(e) Saves. OBSERVED, sound.** Whole games at Falmouth, with the pilot taken at his hail, saved while he takes her in, while he weighs, while he waits for the ebb, and with a leg half sailed: ten on each tree.
- The hash's own: every checkpoint opens with the same logs. The nine with no order given after them go on as the game never saved did. All replay by their acts to the same logs.
- The trunk's, opened on the hash: every checkpoint opens with the same logs. Those with her under way go on by the new rules, and none goes aground.
- The trunk's by their acts: the nine saved after he is told to take her out part where he is given her, and the loader says so and between which ticks. The one saved on the way in does not part.

**(f) The way in. OBSERVED.** Thirty-five ports, two winds, under plain sail: all seventy games end the same on both trees, and at the same minute; in nine of them some order on the way is different. The pinned days themselves I did not run.

**(g) Plants on the yards' rule. OBSERVED.** Three of four are caught: one great turn alone as before, four points for two, and a trim at every course. The fourth is not: the angle never marked when she is trimmed for a turn in hand.

## EDGE

A close-hauled leg judged for a later hour is given that hour's stream and this minute's height of tide (`_run_clear`), so where such a leg wants the flood he may say the wrong hour or "wait for the wind to serve". INFERRED.

## NOT TRIED

Other strengths of wind and other days; the slow truths and the pinned days; Windows; a model at a station; the whole fast tier.

The scripts are in `reader/pilot-out-31/`.
