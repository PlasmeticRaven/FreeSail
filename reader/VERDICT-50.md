# Verdict 50: a brace that waited is turned only where she has gone about (the mend of 613, 617 and 618), at 5effe8227: PASS

No must. On the delta from ddc4675d6, one commit. OBSERVED means I ran it and saw it; READ means read from the code. My probes read and print; nothing of the tree was changed. "Unturned" below is this tree with the turning switched off in memory, which is what the trunk did before 618.

## Is 618's own case still mended? Yes

OBSERVED: the frigate, the brig and the bilander in 14 knots, off each tack, "trim sails" given with a course she must be worn for, one she must be tacked for, `tack ship`, `wear ship`, `wear short round`, `box haul her`, and a tack with a wear after it: 42 cases. **No yard is left on the wrong side in any.** Unturned, 22 of the 42 are, and the brig that tacks goes astern for half an hour. (The bilander, short of hands, mostly trims first and goes round after, so the proof is the frigate's and the brig's.)

## A ship thrown aback: is she braced for the wrong side?

**In a captain's hands, no.** OBSERVED: fifteen passages of truth 7-779(b)'s, a spar carried away, seven ships in 25 knots and in 20 rising to 38. The bilander in 25 at seed 3 makes **15.878 miles, 5 minutes astern, never aback**, where ddc4675d6 made 4.538, 49 and 3. Thirteen of the fifteen are the unturned days to the last line of the log. In the other two she had gone about by order, and her braces were rightly turned: the merchant brig does a quarter of a mile better for it, the bilander at seed 7 a seventh of a mile worse.

**In a player's, no, where the wind comes back.** OBSERVED: a trim waiting behind a reef, the wind shifted across her bow for two minutes and back, eight cases (frigate, brig, bilander, 74; 5 to 28 knots). No yard is wrong in any; on ddc4675d6 five of them had yards braced for the wrong side, and the brig in 25 knots lay astern eight minutes for half a one.

**A tack that misses stays** marks nothing (READ, `_fail`). OBSERVED, the frigate in 5 knots, three cases, each fallen back on the old tack: braced right in all. I did not get one that fell off on the other tack.

Where the wind shifts and stays shifted, the trim is for the side it was ordered for, as on the trunk, and she wants another. That is the price of the rule, and it is as the trunk was.

## Does `GOING_ABOUT` miss a way of going about by order? One, and it is a should

- **Before the wind by the helm alone.** OBSERVED: the bilander at SW, the wind at N, "steer SE" and "trim sails". She is not worn, she steers round; her braces wait for hands, are not marked, and all seven yards are braced for the tack she left. She makes 3.6 knots, where ddc4675d6 made 5.5. She is not aback, and it is as the trunk was, so no must; but it is 618 again by that road. The frigate does the same on every tree, for hands enough begin her braces at once: 4.0 knots with twelve yards wrong.
- Club-hauling: the game has no such work (READ).
- Getting under way and the cast: no hole. OBSERVED, in Falmouth's road: "trim sails" at anchor is refused till she weighs.
- Boxing off: in the list, and braced right, OBSERVED for the three ships. Heaving to, filling away and scudding do not bring her round; hove to, a trim is refused.

## Shoulds, holding nothing

- The course steered round before the wind, above.
- **The mark does not say which tack she came to.** OBSERVED: she tacks, the trim still waits behind a reef, and only then is she thrown aback for two minutes: the 74 in 14 knots has all fourteen yards on the wrong side, the brig in 25 five of eight. It is no worse than unturned for the 74, and the same as ddc4675d6. Marking the brace with the tack she came to, and turning it for that and not for the wind of the moment, would close it.
- **A wear or a tack belayed after she is through the wind** marks nothing. OBSERVED: the frigate's tack belayed at "mainsail haul" lies astern the forty minutes, where ddc4675d6 had her sailing in half a minute; the frigate's wear does better now. It is the trunk's in every case.

**What ran:** the above, and `tests/test_trim_order.py`: 16 passed. **Not sailed by me:** the 27 long days, `test_trials_144.py` (7-923's long passage is your runner's to judge), `test_captain_trials.py`, the other passages of 7-779(b), a ship thrown aback by the sea alone, gusts and squalls in a player's hands, fore-and-aft ships but for the cutter's and the schooner's passages, whole-lateen ships, Windows. The scripts are in `reader/gone-about-50/`.
