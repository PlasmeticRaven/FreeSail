NOT YET for the join of the three captains' lines, 8d12749eceb12020ff6bc82d0ae8db73b180859f: one must, and a ship is lost by it. It is one condition to mend; the rest I would pass.

The officer's reader, by play, 2 January 2027, beside the trunk aa2c68df7. Linux, Python 3.11.

## THE MUST: "2 MILES OF WATER", AND ASHORE IN FOUR MINUTES

A merchant brig off the Gull rock (50.1999 N 4.9029 W), wind NW 30 knots, her topsails ordered four minutes before and not yet set; `shape a course for Falmouth`:

> by the wind on the larboard tack she would be on the shoal in half a mile, and she is given S by W (197°), the nearest to it **with 2 miles of water for her** by the chart ... she gybes for it by the helm.

She is on the Gull rock **241 seconds** later. The trunk keeps her by the wind and she strikes at 2,731.

- **It is no odd case.** At that place, with three times of giving the order, a cutter, a smack, a tartane and the brig were told so 13 times (three of them the brig with her jib alone ordered). All 13 were ashore in 241 to 421 seconds. On the trunk, 3 of the 13 were afloat an hour on and the others struck at 836 to 3,025 seconds.
- **The cause:** `_water_for_her` looks at a course across her wake from where a WEAR would have left her, two cables on and two to leeward. A fore-and-after, or any ship with no square sail set, does not wear: she gybes by the helm from where she is. From there the same course leads on to the rock.
- **THE LEAST MEND, tried by me** (`reader/join-99/mend-tried.diff`): count a course as the helm's also where `_crosses` says "wake" and `_square_sail_set` says no. The brig is given SE, and is afloat in 67 metres an hour on. Of the 13, 12 are afloat after the hour; the last, a tartane already close in, strikes at 301 seconds for 361 here and 836 on the trunk. `test_no_room_to_wear.py` and `test_queued_wear.py` pass with it. A test should hold a cutter there.

## THE FOUR THINGS

**1. 599's and 650's answers where there is no room to wear: the order is right, and she is the safer but for the must.** 120 games off a lee shore, one course given and nobody at the conn for an hour:

| ashore | trunk | here |
|---|---|---|
| within twenty minutes of the order | 36 | 20 |
| of them, given another course (46 games) | 22 | 7 |
| within the hour | 62 | 56 |

"By the wind she would be on the shoal in ..." is mostly borne out by the trunk's own game, kept by the wind. Most of those lost later here are the captain's own course, carried out as ordered after the warning, with the land hailed and nobody answering (675, its own fault).

**2. 650's water with the tide, and from where she is if the helm lays it: true, but for the gybe above.** 98 games at all hours of the tide: ashore 38 on the trunk, 35 here. Of the 12 given another course, 10 on the trunk and 6 here. "Half a mile of it" and "2 miles of it" were there when she ran them.

**3. Water asked before she is put about by the head (the Isle Ayre): true and no worse.** On 7-499's morning she is told "by the head for it she would be on the shoal in a mile", claws off, and is afloat, as on the trunk.

**4. The sweeps: right.** 30 games of a xebec: the same end, game for game, on both trees (13 and 13 ashore). In my scenes no course was left held wrongly. A course given in stays is better here: the trunk loses it; here it is held, "She has come round: SE ...", and steered. In 63 games given in stays: ashore 32 on the trunk, 30 here; four were lost only here, each by the course ordered being carried out, where the trunk had lost it or kept her by the wind.

**A RULES' CAPTAIN:** 47 games of three hours: ashore 11 on the trunk, 10 here. One is lost only here, at 101 minutes, on the Manacles, with no answer of this join before it; one is lost at 83 minutes for 95, more than an hour after she was given a course with water; two are saved.

## SHOULDS

- Two cables is short for a wear that must wait. A frigate off the Gull rock was given SE "with 2 miles of water"; "wear ship" waited six minutes behind the bracing, and she struck at 555 seconds (trunk 467).
- A course across the wind's eye is looked at as if she came about at once. A brig in 10 knots, given SE by S "with 2 miles of water" and put about for it, struck at 738 seconds (trunk 1,951). A frigate given "a mile of it", aback with no way, struck at 601 (trunk 1,127).
- A course too near the wind that was held, and then given by the wind on the other tack, is given with no question of that tack's water. Two games of 120 were lost so.

## WHAT RAN

In `reader/join-99/`: `lots.py` (tide 98 games on each tree, stays 63, sweeps 30, rules 47, fore-and-afters 47: ashore 22 and 21), `gull.py` on the trunk, here and with the mend, `scenes.py`, `follow.py`, `cmp.py`, `true.py`; `last-course-80/shores.py`, seeds 31 and 32. The tests `test_no_room_to_wear.py` and `test_queued_wear.py`: passed here.

## NOT CHECKED

The pinned days (the chart's reader has them); the three lines' own code apart from the join; the mend over the 120 games or the long suite; ships of the line; saves across this change; a model at the conn; the suite, plants, Windows.
