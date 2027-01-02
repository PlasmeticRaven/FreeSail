# Report: the join of the three, the captain's last course, the captain coming in, and the sailing of a cast

*The chart session, 2 January 2027, by the lead's order. One line above the trunk at 44a10808d (the thirteenth merge) that holds, each merged by its hash and whole:*

| Hash | Whose | Carried faults | Its own report |
|---|---|---|---|
| 723e4c131, with the officer's reader's four shoulds above it (d7e9ca98) | the chart session | 571, 650 | `Report-CarriedFault571.md` |
| e917538f5 | package 134 | 500, 567, 569, 599, 602, 614, 629 | `Report-CarriedFaults500-567-599-602.md` and the four it names |
| 5effe8227 | the ships session | 613, 617, 618 | `docs/dev/TuningNotes.md`, three sections |

Nothing of carried fault 663, of the sweeps or of standard case 7's bundle is in it. The physics and the trim are as those lines have them. **Why together:** the ships session sailed the long passage's last day 24 times on each tree from places a few metres apart. Lost: 6 on the older trunk, 20 with the sailing fixes alone, none with package 134's alone, none with the two. A ship that sails
better stands on to the rock sooner, where the captain does not see to it.

## The one place of the code where they meet

`_judge_course` in `freesail/orders/navigation.py`: a course is shaped that she must be worn for, and there is no room to wear. 650 and 599 each had an answer. In order:

1. **She can be put about by the head, has three knots, and the course has no less water than she has by the wind: she is** (599). A tack that waits already has the course, and is not belayed for it. The question of the water is the join's own (below).
2. **By the wind on her own tack she would be on the shoal: she is given the nearest course with water for her instead,** and is told how far off the shoal is and how much water she has (650). Nothing is held behind it.
3. **Else, if a tack is a way round for her, the course is held** till she has the way to stay, and she is kept by the wind meanwhile (599).
4. **Else it is refused her,** and she is kept by the wind to claw off: a ship who has missed stays for it or is like to, and one that would be put about on to a shoal (571's `refused`).

Package 134's builder proposed the same from reading, but that a ship like to miss stays should claw off before 2 is asked. She wants 650's course the most of any, and had it in 723e4c131 as the officer's reader passed it.

**Not put about by the head on to the land she had no room to wear over (599's own weakness, found here by truth 7-499).** Off Port Mahon at six in the morning the frigate's book shapes W for the channel between the islands. The line crosses the Isle Ayre, a mile under her lee, so there is no room to wear. On the trunk, with 571 and 650, and with the sailing fixes she is kept by the wind, drops the island, and is given the course an hour later. With 599 she was put about for it by the head, and took the ground on the island: at 5,799 s on package 134's line by itself, at 5,351 s on the join. Now the course is asked for its water before she is put about, by the same chart, tide and reach as 650's. With less than she has by the wind, she claws off as before, and is told: "by the head for it she would be on the shoal in a mile". `test_no_room_to_wear.py` sails it both ways.

**The course with water is looked at anew (650's own weakness, found here).** With 613 a ship pays off and gathers way sooner. In Carrick Road, 14 June, ten in the morning, the wind NE, a frigate given SSE "with 2 miles of water" ran on for three minutes while her hands were at the anchor, and the ebb set her across the Black Rock. Two things are changed in `_water_for_her`:

- a course is looked at **along the way she makes good with the tide her master allows,** at three knots and at six;
- one that the helm alone lays is looked at **from where she is,** and only one she must be worn for from where a wear will have left her.

**The owner's road out, counted:** the frigate in Carrick Road and in Plymouth Sound, 14 June at ten, twelve knots, six winds from NW round to ENE, `get under way` and the starboard tack by name, and three, four and five and a half minutes after aweigh `shape a course` for Ushant or for Plymouth; fifty minutes more. 108 games.

| | the trunk, 44a10808d | 571 and 650 alone | the three, 650 as it was | the three, as named |
|---|---|---|---|---|
| ashore | 82 | 30 | 44 | **38** |
| Carrick Road, of 72 | 64 | 30 | 44 | 38 |
| the Sound, of 36 | 18 | 0 | 0 | 0 |

Game by game, 52 that the trunk puts ashore are brought out, 30 go ashore on both, 18 on neither, and **eight that the trunk brings out are lost.** They are four scenes, each met by both first orders: in Carrick Road, the wind NNW, Ushant shaped for at three, four and five and a half minutes, on the Black Rock 16 to 18 minutes after; and the wind N, Plymouth at five and a half minutes, on the mud after 20.

**What is left of it is carried fault 675, and is taken first above this join,** by the lead's ruling: she has mostly paid off so soon that the helm lays the course shaped, and she is steered for it as ordered. The eight are all of that shape. She is not steered so in silence: the answer to the order says "the line crosses the Black Rock and the Manacles", or "passes the Black Rock within a cable", and the lookout hails the rock at eight cables, at five and at two, the first fourteen minutes before she strikes. These games give no order after the course, so they count a captain who hears none of it. That the master warns of such a line and does not turn her from it was the design of milestone 5 (`docs/dev/M5-WorkPackages.md`, the captain's chart in his hands), and 675 has to settle with it.

**The officer's reader's shores,** a ship by the wind near a lee shore and one course shaped, by lot: 33 games of 240 come to this judgement. Ashore within the hour: 13 on 571 and 650 alone, 14 on the join, 12 of them the same.

## Tests turned, old beside new

| Test | What it protects | Old | New |
|---|---|---|---|
| `test_queued_wear.py`, the scene of `_weighed` and its fifteen or so tests | the last course given is the one she is left steering | the wind at N, `get under way`, the first order four minutes after aweigh | the wind at NNE, the starboard tack by its name, three minutes and a half: with 613 and 617 the helm lays the course by then, and no wear waits |
| the same, the course refused | it belays nothing | the frigate as she is | a ship like to miss stays, the only one still refused; the assertion unchanged |
| the same, NEW | a course held for want of room is the last given: the wear before it is belayed, and she is put about for it | | |
| the same, a course shaped as she weighs | she can stand out on what she is given | winds N, NNE, NE | NNE, NE, ENE, two of them games lost to the ebb before the mend; for Plymouth in a wind at N the helm lays it, and she is not worn |
| the same, out of Plymouth Sound | she is not put ashore by a course shaped | four minutes after aweigh, both given the course itself | the brig, who has three knots, is put about for it by the head |
| `test_no_room_to_wear.py`, the schooner in Carrick Road | she is not carried on to the shore | one tack, and out by the mark | sailed twice: with water for her by the wind, as it was; and by the chart's own water, where she is given SSE, runs out at three knots and a half, **is never put about,** and is out by the mark |

| `test_known_truths.py`, 7-341, the frigate among the Molène islands | she is never worn on to the land | ten in the evening | one in the morning, at slack water, every assertion as it was; and at ten, when six knots of flood set her on to the rocks, she is given a course with more water by the helm and is not worn then either. Sailed both ways at that hour she is aground in 14 and in 15 minutes |
| `test_replies_placed.py`, a fight saved in the middle | the same people hurt by every road | saved at 1500 | at 1430: she strikes at 1440 at the seed where the fight is had |
| the same, 7-905f | a sleeper falls asleep in the replay where he did in play | seven hours of sleep in the first action, to 1680 | six, to 1560: the first broadside is at 960 |
| `test_taken_captains_seat.py`, the taken model's door | she is told through it that she is taken | the scenario's own seed, 7, where no broadside is fired now | the seed of its sister scenes, 11 |
| `test_sail_by_name.py`, the dusk fight `fe` | the enemy is had by every way of naming her | seed 7, where the two are now in sight by turns and never together | seed 2, both in sight from the 47th minute |

## Pinned days that moved, laid once

@PINS@

## What ran, and what did not

@RAN@
