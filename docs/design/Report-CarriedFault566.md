# Report: carried fault 566, its first part: Falmouth's way in goes round the Black Rock

*Package 147, the chart session, 1 January 2027. One small commit on the trunk. Data: `data/ports/falmouth.yaml`. Tests: `tests/test_ports.py`, two.
The planner's tests of Falmouth's legs (`tests/test_captains.py`, carried fault 135) have the mark among them; the test that he keeps her off the Black Rock is held on the old track, over it.*

`data/ports/falmouth.yaml`: one mark more in the track `in`, `50 08.54 N 5 01.50 W`. From the outer
road straight to Carrick Road the soundings hold 6.5 m all the way, and the line runs 87 m from the middle of the Black Rock,
which is a hundred metres in extent: a schooner with no pilot, beating into Falmouth in the regatta's `anchor-tideway`, was lost
on it (package 134). The mark is the one standard case 7 takes her out by, in the gate between the rock and St Anthony's Head on White's
leading line ("Killiganoon House on with Milor Point", 1835, p. 26).

| From the outer road to Carrick Road | least water at the datum | off the Black Rock's middle | off the Lugo rock |
|---|---|---|---|
| old, one leg of 3,342 m | 6.5 m | 87 m | 689 m |
| new, two legs, 1,258 and 2,402 m | 10.6 m | 489 m | 366 m |

**A track is now asked of the dangers as well as of the soundings,** every leg of every port's as the planner sails it: 658 legs.
Ten tracks of six ports run through a charted danger's own size, and `tests/test_ports.py` holds them by name, so that none can be
added and each goes when it is mended: Djidjelli (to sea and from it, its reef, 374 of 500 m), La Maddalena (to sea and in, the rocks in the middle of the
sound, 32 and 35 of 100), Le Havre (in, the Éclat, 274 of 500), Rochefort (to sea and in, the Boyart, 1,702 of 2,000), Santander (to sea and in, its bank, 411 of 500), and
Falmouth's own to sea, from the berth straight to the outer road.

## The pilot's way in, old beside new

The frigate given to him a mile south of the outer road, 14 June, twelve knots, six winds at three hours of the tide, two hours allowed: 18 games. Aground in none.

| Wind | the trunk | the mark |
|---|---|---|
| S, SW, W | berthed, nine of nine, in 29 to 38 minutes | berthed, nine of nine, in 31 to 38 |
| NW, N | he brings her up to wait for the wind, six of six | the same |
| E | berthed, three of three, in 27 to 35: he leaves the rock to starboard, by the western channel | **he brings her up to wait, three of three:** she does not lie from the outer road for the mark |

With the wind at E a ship from the southward fetches the eastern channel's mark without going to the outer road first, and he does not see it. Standard case 7's successor mends that
(he leaves a mark for the next one that she can fetch), and there she berths in all three, in 30 to 50 minutes. On the trunk alone he waits at anchor, and says for what; her captain may take her in himself.

**Captains:** `anchor-tideway` joined with carried fault 569 (package 134's 569ca76b) brings the schooner into port at 8 h 07 m, where she was lost. The nine situations that could come into Falmouth under the rules
hold their pins on the trunk with the mark: anchor-tideway, landfall-haze, errand, chased, the casualties and the strangers.

## The way to sea: the mark laid, sailed, and taken out again

The same mark was laid first in `to_sea`. A topsail schooner under a rules captain, at anchor in Carrick Road and bound for Brest, 12 June, twelve knots, six winds at two hours:

| | out | aground | of these, on the Black Rock |
|---|---|---|---|
| the trunk | 6 | 6 | 2 |
| the mark in `to_sea` | 2 | **10** | **4** |

**With the wind at W and NW, all four times, the trunk takes her out and the mark puts her on the rock.** A captain who weighs counts any mark within two miles as passed (carried fault 344). He shapes
for the mark, drops it a minute later from his berth, and shapes for the outer road, which is the straight line over the rock; without the mark he stands out on the pilot's course, S by E, and passes clear. So it goes
in with 344's mend (package 134's `reached_nm`) and not before, and the test of the dangers keeps Falmouth's `to_sea` on its list till then.
