# Verdict 43: a ship aground towed off by her boats (carried fault 630), its figures, at a51a9d7ca: PASS

No must. Only the figures of `freesail/world/ground.py` were asked of me. OBSERVED means I ran it and saw it; INFERRED means read or reckoned.

**What a crew can pull: right.** 50 newtons a man at no way. Reckoned from Rankine's rower as I know the table (26½ lb at the handle, two feet a second, not checked at the page), with an oar about two and a half times as long outboard as in, I get 40 to 50. So a launch of ten oars pulls half a kilonewton and all the frigate's boats 2.5 (OBSERVED from the files). Her launch might have rowed a few more oars; it alters nothing.

**What holds her: right, in kind and in size.** The water she lacks, times her waterplane, times a friction. The frigate's waterplane is 367 square metres, 9.4 tons to the inch, which is a frigate's; 0.4 on sand and 0.8 on rock are the usual order. That is 14.8 kN a centimetre (OBSERVED). So her launch overcomes a third of a millimetre of water, and all her boats under two; no ship of the twenty-one does better than a millimetre and a half. No boat drags a ship off, and the order says so. Not in it, and it was not before: a ship bedding herself in sand, and the suck of mud.

**"A foot of tide": true of the game, and it is the game's own foot.** The ground stops bearing her when she has her draught; the game calls her afloat only with 0.3 m more (`AFLOAT_MARGIN_M`, older than this). The boat earns her that foot, because she is drawn into deeper water. It is not that a boat's pull is worth a foot. In words: "a boat takes her off as soon as she lifts, and need not wait for the foot". OBSERVED: 6.1 minutes for 24.9 at two o'clock, 66.1 for 84.9 at one.

**The two judgements: the result hangs on neither.** OBSERVED, wider than was tried: drawn at 0.0625 to 1 m/s, off in 6.5 to 6.0 minutes, and even at 0.01 in 9.2; the boat giving way at 0.5 to 50 kN, 6.1 every time. She is drawn only some three metres there. At a second place on the bank (50.150 N 5.046 W) she is drawn twelve, off in 33.4 minutes for 42.9, and in 34.6 to 33.2 from a quarter of the speed to twice it.

**Does it bring her off where she should hold?** Not by force: never while the ground bears on her, and not on the ebb (OBSERVED, one and the same bank); nor against 5 knots of wind or more, though she comes off against 4. One thing is left out, below.

**No equation of the ship's own physics is changed.** READ: nothing under `freesail/physics/` differs from the trunk. In `ground.py` the grip is untouched; the boat's pull is added to the kedge's, and the new draw moves her place on the ground, as heaving off already did. With no boat towing she comes off at the same second as on the trunk, in three scenes (OBSERVED).

## Shoulds, holding nothing

- **The stream is not counted, and it is a greater force than the wind that is.** A knot of stream on the frigate's side is some 25 kN by my reckoning, fifty launches. OBSERVED, with the stream at Falmouth turned about by me to set her on the bank at 1.1 knots: "She is towed off by her boat, and afloat again", and she strikes seven more times in the next quarter of an hour (alone, once). As it really runs there, it helps her and she strikes no more. The boat's pull less the stream's, as is done for the wind, would mend it, and the order's line could say so.
- She is drawn at the same quarter metre a second by any boat: the jolly boat takes the frigate off in the same 6.1 minutes as the launch (OBSERVED). A matter of a few metres, so small.
- A boat's pull is added to the kedge's whole, whichever way each points (INFERRED): half a kilonewton at most.

**What ran:** `tests/test_ground.py` whole, 13 passed. Not the play, nor the other files of the bundle. The scripts are in `reader/tow-off-43/`.
