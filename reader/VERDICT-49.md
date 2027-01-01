# Verdict 49: a far ship in a light air (carried fault 578), at cce64f081: PASS

No must. **Both moved pins: PASS, by name, below.** Read against the trunk it stands on, 4eb1ffa56. OBSERVED means I ran it and saw it; READ means read from the code. My probes read and print; nothing of the tree was changed.

## Are a far ship's speeds now the near ship's? Yes

OBSERVED: six ships sailed near by me, fifty minutes under plain sail with the sails trimmed every two: the frigate, the brig, the cutter, the 74, the merchant xebec and the topsail schooner, in 0, 1, 2, 3, 5, 7 and 10 knots of wind, at 60, 90, 135 and 180 degrees off it: 168 sailings. Three of those winds lie between the drawn rows on purpose.

- **With the wind abeam or abaft it, in 7 knots and less, never more than 0.16 of a knot apart.** The frigate abeam in 3 knots: far 1.74, near 1.68. The 74 abeam in 1: 0.56 and 0.55. The cutter right aft in 5: 1.86 and 1.87.
- **Close-hauled the far ship is the faster where they differ:** the brig by 0.55 of a knot in 5 knots of wind and 0.78 in 7 (near, she lies at 53 degrees and not the 60 asked); the frigate and the 74 by a third of a knot in 7. In 10 knots, where nothing was changed, it is 0.39 to 0.46 for those three. So it is the far ship's old want of leeway, as the report says, and not this fault.
- At 8 knots and over the rows are as they were (READ: the same sum at the same winds).

**Does a ship file now say what the game does not sail by? No.** No file under `data/ships` holds a speed by the wind, nor does `tools/gen_ships.py` write one. The rows come from each file's own hull and sails.

## Does a chase or a convoy run worse for it?

OBSERVED, old beside new, far ships alone unless said:

| Case | Before | Now |
|---|---|---|
| The convoy of six as shipped, 12 knots, the player's brig commodore, five hours | | the same at every hour |
| The same in 4 knots | formed in 4 hours | formed in 7 to 8 |
| A far convoy of six, in 3 and 6 knots | formed in 4 hours | formed in 10, and in 5; none lost |
| A brig-sloop after a merchant of her own speed, from four places, in 1, 3 and 6 knots (eight chases), 14 hours | given up after three hours' chase | the same, each at its own slower pace |
| A schooner after a merchant brig at half her way, 3 knots, from 1.2 miles | taken in 32 minutes | taken in 82 |
| The same merchant at eight tenths of her way, in 1, 3, 5 and 7 knots | taken in 2 h 52 min in every one | **never taken:** see the first should |
| Merchants bound in to Falmouth, Plymouth and Brest, 3 and 6 knots, the tide running | in port in 9 hours | in 6 knots in 9 to 12 hours; in 3, two within 24 and Brest's still coming on. A fourth, beating down to Falmouth, was not in by 24 hours before either |

Nobody is becalmed for ever: in 3 knots of wind and over each ship gains on her port over the day. In 1 knot the tide has them, and in 24 hours they make six to ten miles through the water and are little nearer. That is a calm, and it is right.

## The two pins

- **`tests/test_bilander.py`, the bilander's list of beating angles: PASS.** 60 degrees in all seven winds, OBSERVED in the rows themselves; her speeds at 8, 15 and 25 knots, pinned in the same test, hold.
- **`tests/test_brains.py`, the cruiser who takes his merchant three minutes sooner: PASS.** OBSERVED: the merchant makes 0.53 of a knot where she made 1.00. I put the floor of a knot back in memory on the new tree and had the old story to the tick (possession at 2,100, the frigate at 2,400, on passage at 2,460). So the floor is the whole cause, and the new pin holds more than the old.

## Shoulds, holding nothing

- **The cruiser's three hours now end chases he is winning.** OBSERVED: in 7 knots the schooner has closed from 1.2 miles to 0.46, is still gaining a quarter of a mile an hour, and goes back to her station. The rule is a mile gained in three hours (`chase_stale_hours`, and `_chase_stale` in `captains.py`), and in light airs a ship must be a third of a knot the faster to keep it. It is an old rule, and a near captain has it too; the false speeds hid it. Judging the gain against what is left of the chase would mend it.
- **A far ship hove to still goes a mile an hour to leeward in a flat calm.** OBSERVED: 1.00 mile in the hour in no wind, and the same in 3 knots, where the frigate hove to near made 0.08 and 0.36. It is the other half of what the owner said, it is on the trunk, and it is four times what the far ship now makes under sail (`LYING_TO_KN`, `ships.py`).
- **In a knot of wind a convoy does not form, and opens slowly.** OBSERVED: the pace of a set is never put under half a knot (`pace_cap_kn`, `squadrons.py`, a quarter of a metre a second), and its ships make 0.43. The dullest is 1.7 miles astern after twelve hours, from 1.1; under the player's brig the six are opening a quarter of a mile an hour by the eighth. Before, they sailed as in 8 knots.
- The comment on `VESSEL_MIN_SPEED_KN` is true: a far ship still lays her course to meet another as if she made a knot. In a light air she aims too far back on the other's track. I saw no chase lost by it.

**What ran:** the above; `tests/test_brains.py` and `tests/test_squadrons.py` whole, truths 7-1192, 7-1193 and the convoy's 7-153, and the bilander's polar test: all passed. **Not sailed by me:** the 27 long days, the captains' trials and `test_mends_126.py`, which your runners have; the far ships of the Mediterranean; a wind that shifts or comes in gusts; chases between crewed ships in light airs, but for the convoy's own; Windows. The scripts are in `reader/light-airs-49/`.
