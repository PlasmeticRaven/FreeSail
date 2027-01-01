NOT YET: three musts. A ship's own sweeps, package 90 A7, d2733a6c5484c4dca057f9be72621f22418b9292, the play's side.

Read on Python 3.11.18, against the trunk it stands on (22c1b558a). `tests/test_sweeps.py` passes here. Scripts in `reader/scripts/sweeps/`. Two of the musts went as an early word at 11:50 UTC; the third is new.

## The musts

**1. The save's line names other ships, a hidden enemy among them.**
A trunk save, the player in the brig *Harpy*, a French brig *Curieux* in sight under British colours and another British brig *Harpy*. Opened here from its checkpoint: "the Harpy, the Harpy and the Curieux have theirs now ('out sweeps')." In a frigate, which has none: "the Harpy and the Curieux have theirs now". The player is given the true name of a ship showing false colours, and that she carries sweeps.
`core/gained.py`, `_sweeps_given`. To close it: say the player's own ship only; give the others theirs in silence.

**2. A course given with `sweep her`, or before it, is judged as if she had no sweeps, and she is never put on it.**
`orders/navigation.py` asks `pulled_in_a_calm` at the moment of the order; the sweeps take two or three minutes to man. So `sweep her`, `steer 150` in a flat calm answers "lies too near the wind to be laid; she is kept full and by", and when the sweeps pull she stays full and by, in the air of her own way.

| Course 150, brig, cutter and xebec, two hours of the day, no wind and two knots | On it |
|---|---|
| given with the order, or five minutes before it | 7 of 24 |
| given four minutes after it, the sweeps pulling | 12 of 12 |

Course 330, which the wind allowed, was right in all 36.
It loses the ship. The brig off the Manacles (50.03 N, 5.05 W, 2 in the morning, no wind, the stream setting her on):
- left alone: on the rock in 35 minutes;
- `sweep her` and `steer 150` together: aground after 3 h 16 min, at two knots;
- the same course four minutes later: clear, eight miles off.

A captain by the rules does it too: a brig bound for Plymouth from the same place headed WSW and SW for her first hour, calling all hands to box her off every six minutes, with the sweeps pulling.
To close it: a course ordered while the sweeps are being got out, or standing when they begin to pull, is taken up when they pull; and no boxing off while they do.

**3. `chase` in a calm steers her as near the wind as she will lie, with the sweeps pulling.**
`_chase_course` never asks whether she is pulled. No wind at all, the xebec at her sweeps, a brig bearing W by S: "as near the wind as she will lie. Helm ordered: steer SSW (202°)", 55 degrees off.
The enemy's captain does the same, and it undoes the report's own scene. A Spanish privateer xebec three miles E of my becalmed brig pulled down to 1.8 miles, gave chase, turned to SSW, and pulled away "chasing" for two hours, to 4.6 miles. She comes down only if the dead wind last blew from the right side.
To close it: where `pulled_in_a_calm`, no clamp to the wind. `orders/station.py` has the same clamp (read, not played).

## What is right

- Every ship that carries them goes at her sweeps, 1.7 to 2.5 knots, steered to the course; every one that does not is refused in words, and the frigate has hers by her fit.
- Once steered they do save her: brig, cutter and xebec each went on the Manacles left alone, and each came clear with the course given after.
- Captains' brigs becalmed near the land, sixteen starts, six hours, a knot of wind: none aground here, one on the trunk.
- The men: short-handed work says "the rest are at the sweeps"; the watch relieves them at eight bells, and says so; at quarters the gun crews go to their guns, and the sweeps keep what is spare.
- She is seen "pulled by her sweeps" by the lookout, and a captain who wants them no more lays them in. A consort's captain given the order by me did it and was steered by me.
- A save made here with the sweeps half laid in, an enemy at hers: checkpoint and replay play on to the same log an hour later, and `until` opens.

Not tried: a model's or a scripted agent's seat at the sweeps; men killed at them.

## Shoulds and edges, a line each

- Left out and pulling, nothing is said when it blows: brig, cutter and xebec pulled on in 32 knots for an hour and more, where `give way` is refused as "too fresh". She is stopped only by going faster than four and a half knots.
- `out sweeps` with them out already is not refused in 38 knots: it took twenty-four more hands from the deck, and the reefing that followed had one hand for the main topsail.
- `heave to`, accepted with the sweeps pulling, leaves her making 2.3 knots, and nothing is said.
- Anchored with the sweeps pulling, she pulls at her cable, and nothing is said.
- `sweep her` given just after `set plain sail`: the brig mans eight of sixteen, and they stay eight till `man the sweeps` is given. The line says eight, not the remedy.
- In three knots of wind and less, the braces wait for hands over and over ("the watch is at the sweeps"), dozens of lines in an hour of a captain's log.
- A captain's log reads "ining sweeps", and a refusal "Nothing in hand or waiting is outing sweeps".
