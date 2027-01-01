# Verdict 42: getting under way and the trims that wait (613, 617, 618), at 639601535: NOT YET, for one must and one pin

Base for "old": 4dd561b38, the trunk it stands on. OBSERVED means I ran it and saw it; INFERRED means read from the code. Linux, Python 3.11.

## The must (617)

**A frigate that comes off clean from Dover on the trunk is put ashore here.** OBSERVED. Dover's road, 12 June, wind SW 12 knots, 09:00, a plain "get under way" with no tack named: on the trunk she casts to starboard and stands out; here she strikes, some eleven minutes after the anchor is aweigh. I ran 42 pairs about it (wind 210 to 240, seven hours of the day, with and without "and steer S"): six are afloat there and aground here, two the other way, 34 the same. The six are 08:30 and 09:00 at 225, and 09:00 at 240, by both orders.

Why: `_held_for_the_tack` reads which bow the wind is on at the moment her sails are to be set. Here it is twelve to fourteen and a half points off, near dead aft, and she is sheering about over the tide, so that the side is chance. At 1,158 s "she lies to the tide with the wind thirteen points and a half on the larboard bow, and is cast on that tack", her after yards are braced for it, and at 1,272 s "she would not cast on the larboard tack: she has paid off on the starboard". She comes up with no way, boxes off, and strikes.

Tried roughly: the rule left alone with the wind more than ten points off (`mend617-rough.diff`). All six come off clean. **But it is not free:** of my 104 departures it also gives back three that 617 saves at Ceuta with the wind west (the frigate twice, the 74). So that line is not the mend as it stands; the tack wants settling as the anchor breaks out, when she has paid off, and not two minutes before. INFERRED.

## The four things that moved

**1. Bona (truth 7-519): passed, the floor of seven fathoms with it.** OBSERVED. The day parts at 1,770 s, as she pays off at Port Mahon, which is 613's line; on the trunk she is taken aback at 169,767 and here she is not, and she comes in the sooner. She anchors once, in seven and a half, lies 0.23 miles off the mark in 6.6 fathoms, never aground. The trunk lies as far off, in 11.7. The chart has seven at the mark itself, so seven is the road's own water.
"Called before the mile" still means what it did, which is a guard: I called all hands at 2.0, 1.6, 1.4, 1.28, 1.1, 1.0, 0.9 and 0.7 miles, and not at all, on both trees, and she lets go at the same second each time. A call that held up the casts or the anchor would show. Reckoning the call from her distance and not from a second is the better form.

**2. The naval cruise: passed.** OBSERVED: 2,194 lines to 2,269, and both digests as given. The first line to differ is at 6,529, 613's ("right the helm, brace round the head yards." with no spanker), and at 6,625 "She has way on her". She is never aback where she was once.

**3. The station's gale: passed.** OBSERVED: 1,752 to 1,759, both digests as given. The first to differ is at 52,626, and the cause is the line after it: six yards braced "49° to 54°" where they were "0° from square", 618's. Aback 70 times in both, the same wears, tacks and states, never aground.

**4. Truth 7-621's second half: NOT passed as it stands.** OBSERVED. It was written for two things: each sail hailed is sent down, and **a minute's sails are gathered as the lookout says them** ("two sail sighted on the larboard bow"). At the trunk's two hours and a half she has hailed 13 sails in 11 minutes, two of those minutes with two sails. Now she stops at eight minutes of one sail each, and in five hours of this day no minute has two. I planted the fault (the count of a minute's sails kept at one): **the trunk's test fails, and the new one passes.** I found no other test that holds it. The move itself is 618's own (the day parts at 2,331 s, where her yards stood untrimmed). It wants a scene where two sails are hailed in one minute, and an assertion that one was. For the sails sent down singly, eight of them is as strong as the two hours and a half were.

## The figures of the mends at sea

OBSERVED over 104 departures (frigate, brig, 74; Dover, Ceuta, Gibraltar, Falmouth, Lisbon; eight winds; 7, 12 and 20 knots), a plain "get under way":
- **Gathering way:** from the cast to her after sails filled, 101 seconds in the middle; with the wind on the beam or before it at the cast, 112, from 71 seconds to the ten minutes. Ten of 94 reach the ten minutes. That is reasonable for two knots.
- **Sternway:** the worst is 1.9 knots for 2.4, and she is taken aback 6 times for 15.
- **Ashore within 25 minutes of weighing:** 54 on the trunk, 55 here; ten ships other than before lost, nine saved. Most, on both, are ships standing on full and by into the land because nobody gave a course, so this is no count of bad weighing. But 613 and 617 do not make a plain "get under way" safer over all, and "none lost since" is true of the thirteen departures tried.
- **Which way she casts to the tide:** with the wind four to ten points on a bow she is cast as she lies, and that is right: it saves the Ceuta frigate and the 74 with the wind north. Nearer aft it is the must above.

## Edges, a line each

- Till she has two knots she falls off much further than she did: at Dover, 20 knots from the SE, the frigate to 107 degrees from the wind where the trunk kept 68, and she strikes within three minutes of the cast where the trunk cleared; the brig goes ashore there too. An onshore wind near a gale, so an edge.
- The new cruise has two wears that fail ("Could not wear: she would not come round", 145,462 and 159,842) and one tack missed (115,912), none on the trunk: each is a manoeuvre begun in the very second the last one ended. The notes name the tack and not the two wears. It is kin to 571.
- The tuning notes say yards and sheets are asked again as the work begins; the mend is the yards' alone. The sheets had it already, when no angle is ordered (INFERRED).

**What ran:** the cruise, the gale, Bona and 7-621's game whole on both trees, and truth 7-621 with the fault planted. Not the other pinned days, nor the new file of tests, nor Windows; I take the lead's runs for those. The scripts are in `reader/under-way-42/`.
