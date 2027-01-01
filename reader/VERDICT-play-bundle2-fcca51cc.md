NOT YET. Package 153's second bundle, four musts: one grave (ships lost that were saved), three untrue lines.

Python 3.11.18. Played on 3799ed539 and, for the grave must, the signal book and the hails, again on its tip fcca51ccc5d83c552aabe21d58e004b51be07b01 (05e1ce6a0, and 518's telling taken out); each scene beside d33026f59. Scripts: `reader/scripts/bundle2/`.

## Musts

**1. A shot hole under water is left open while the carpenter caulks a small leak, and she is lost (535).** A captain by the rules now orders `stop the leak` for any leak of the ground or a seam, however small, in any state. It is the carpenter's work of some two hours and more. `_repairs` orders no plugging while `plug_shot_hole` is in hand, and the caulking does not turn to a hole that comes after it began.

The holes are of 12 centimetres, half a metre under water. The times are from the holes.

| The scene | d33026f59 | the bundle |
|---|---|---|
| `first-action.yaml`, a seam of 2 tons an hour in both cutters from the first minute; one hole in the Renard as she engages | plugged at 21 min; afloat at the end, three and a half hours on | never plugged; founders at 36 min |
| a cutter, the same seam, one hole 15 minutes after | plugged at 16 min, dry | founders at 2 h 17 |
| a frigate, the same seam, six holes | all plugged, dry | founders at 3 h 23 |
| a topsail schooner, a soft touch (0.4 tons an hour), one hole | plugged at 20 min, dry | founders at 2 h 50 |
| a corvette, a soft touch, four holes | all plugged by 1 h 26, dry | founders at 2 h 53 |
| a merchant brig, either leak, two holes | the first plugged at 13 min; never settling | said to be settling; the first plugged at 2 h 5 |

The seam, the touch and the holes were laid by hand; the fight and the captains' orders are the game's. To weigh: a hole under water breaks the caulking off, or is taken first by it.

**2. "Plugging the shot holes", of a ship with none.** The caulking is told by the other work's name. In `leak.yaml` the cutter has a started seam and no hole, and her log says again and again "the watch is plugging the shot holes"; an enemy's glass says it of her across the water ("under way, running before it; plugging the shot holes"). The name is old, but only an order given by hand reached it; now each captain's order does. In the first action with the seam: no such line before, 34 now.

**3. The signal book's new advice gives the wrong signal in a convoy (494).** With a merchantman in the set, `make the signal land ho` answers "The nearest in it: No. 11, 'land in sight' ... Say the meaning, or the number ('make the signal No. ...')". `make the signal No. 11` then bends on "the convoy to anchor", and the No. 4 offered for "the strange sail is a friend" bends on "the convoy to tack together". A bare number is read in the convoy book first. By the meaning it is right; without a merchantman the number is right too.

**4. "She has S (180°) when her sails are full", and she has not (522).** Given `fill away` and then `steer south`, with south on the other tack, she fills on the tack she is on and steers NW by N; the same for east, and for west, which lies too near the wind. The line of her filling says so 50 seconds after. The course she is given is right, as `fill away and steer` gives it; the promise is not.

## The tests changed for a name: each PASSES

I did not move them. Each holds what it held.
- `tests/test_captive.py`: PASS. "Goff" is of Le Goff, in the French list and no other; still once, still in French.
- `tests/test_the_ship_herself.py`: PASS. Still herself, and not her file's ship.
- `tests/test_company_moved.py`, four: PASS. The two names given by hand; no assertion changed.
- `tests/test_mends_120.py`, three: PASS. The mate is found by his post and named.
- `tests/test_hails.py`, one (slow): PASS, run here.
- `tests/test_known_truths.py`, truth 7-655: PASS. Her own Mr Pope is left out only of the namesakes made; the two refusals stand. Truth 7-143 stands unchanged and passes.

## What holds, by play

- **Passages and actions.** Seventeen scenarios of three hours, both hashes: eleven logs the same to the letter (`convoy`, `blockade`, `merchant-intent`, `gate-5b-passage` and others). Five differ by people's names alone, but that in `convoy-six` one course is laid a tenth of a mile from the old. `leak` differs by 535. `first-passage` did not end in my time.
- **The water.** "She is no longer settling" is said once as the pumps gain, and the warning is given again when she fills again. A soft touch after a rock leaves the rock's leak. I read no equation changed in `ground.py` or `water.py`, as the builder says; which leak is kept is a new rule.
- **Hails.** Nine nations in 1803 and 1806 name their own service (Algiers, with no row, "my country's"). A trader says her captain's voyage. A cruiser under her own colours says "Cruising"; under false ones "The Nancy of Guernsey ... for Falmouth", as before. Names in small letters, "Hail the brig we have seen a boat, take care", and "say to Mr Pearce Then pass the word to him" go where they should.
- **The squadron.** The whole list of ships joins; the player in company, a mile and up to 1.8 miles off, has each of the commodore's three signals in the log, seen and read once; before, none of them. By night "alter the course" to starboard and to port stops nothing.
- **The boat (517).** Hove to by order, she waited past her time and filled a minute after her boat was hoisted in; before, she filled with it away.
- **A shot across the bows** of a ship named; a name not in sight is refused with the sails there are. **Leave for the fore royal** leaves the main and the mizzen shut.

## A line each, holding nothing

- Four hands go from the guns to a seam of two tons in action: the first action with that seam ended in two hours before, and was not ended at four now.
- A soft strike at 8 knots and then a rock at 2: the greater figure kept is the soft one, and afloat she makes 15 tons an hour where the rock alone makes 34, told as strained seams.
- A French trader or privateer on passage under British colours now says "for Brest". She said "of St Malo" already.
- A British merchant brig has two Mr Popes, master and carpenter: `say as Mr Pope` is always the master.
- From June 1806 a Dutch ship is "The Batavian Republic's ship", "on the King's service".
- `say to the master of the brig: where bound?` goes to our own master, as before.

**Not played:** 540's letters, 545's cutter and 546's lugger (their tests pass), 509 by night, the saves' road and 518, which are the officer's reader's.
