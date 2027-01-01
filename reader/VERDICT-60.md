PASS for `4bf28458bf7df67b2635c06e0e504ae37ddbf27b` (package 154: carried faults 568 and 574 together, the successor of `b74b7cc2c`). My must of VERDICT-57 is cured at its root. No must; four shoulds, three of them tests.

First reader, 1 January 2027, against the trunk `24bb47386`. Scripts and outputs: `reader/weather-plane-60/`.

## What was asked

**1. My must and its replay.** Cured. The frigate 350 km east of her start, in rain with a few miles' sight: one rain aboard, in the launch, for the ship beside the launch, and with a brig three miles off followed (`real_fog.py`; on the trunk the launch and the brig have the start's fine weather). The save of the trunk's (the scenario's `ship_x` 350 km out, the captain in the launch): by the acts and the transcript the ship's log is as it was, the lookout losing the brig in the rain as on the trunk, and the launch's parts from the moment she is manned, as it should. By the checkpoint it opens as it was saved.

**2. "Mended, by reading": now tried, each** (`readers.py`, `locate.py`), the first ship far out and the launch, or a brig near her, followed:

| Reader | Trunk | This hash |
|---|---|---|
| the director's words, the field at the ship | the start's, 1012.7 | hers, 1013.0 |
| the wind in a watch | W by S 12, the start's | WSW 10, as aboard |
| the doubt of a deep low, and of a strong high, put 14 km from her | none; and a low put by the START is doubted as near her | doubted; the start's not |
| the centre that new systems are drawn about, 2,000 km out | back to the start | stays by her |
| the place that `director.py`'s wind of a system asks of | the start | hers (the place seen; no order of a system judged) |

**3. Each hull's own sky** (`consort.py`; a brig seven to eight miles off in rain with a mile's sight, we in clear weather).
- Her lookouts see nothing of us; on the trunk they had us in sight through her rain. Right.
- Her captain judges still by a sail bearing west at eight miles, which nobody aboard her can see: he looks by the followed hull's visibility. That is carried fault 575, left and named; before this hash he and his lookouts were wrong together, now they differ, so 575 is worth the sooner.
- Our deck is told nothing of her weather, and nothing that is hers. Our lookout sees her, eight miles off in rain that hides all past a mile: the sight is asked at the looker's end alone. The same on the trunk; for 575's measuring.
- Waked, and followed: no line of an old weather in her log. A fog that shut in or cleared while the captain was in his boat was told as news when he came aboard on the trunk, and is not here (`fog_late.py`).

**4. Saves of the trunk's** (`saves.py`, eight games, half an hour each). By the checkpoint all eight open with the same logs. By the transcript and the acts the same: aboard, pinned or not, near and far; in the boat or with a brig followed near the start; aboard 350 km out with the brig a hull twenty miles off. Parted: in the boat in a pinned fog; in the boat, and with a brig followed, far from the start: all three as they should. The report's table says so. The load says at the checkpoint that the save is another build's and goes on under this one's rules, which is true; of the weather it says nothing by name, as the report has it.
By reading: a trunk save whose first ship had sailed asleep holds a plane that has slid already; by the checkpoint it stays slid by so much, by the acts it is right.

**5. The first ship asleep while he commands another** (`asleep.py`, twelve hours; the day not run to its end). She sailed 30 miles asleep, and a fixed place on the globe moved 0.2 km on the weather's plane (her own course on the sphere). Waked and put to sleep six times: 5 metres. Her place, her easting and her weather go together.

**6. Plants of my own**, fourteen: ten red, four green (shoulds 2 to 4). The two functions themselves are well held: the plane by the hull followed, five tests red; by the player's ship, two; her own easting, five; a hull awake given the followed one's weather, one.

## SHOULDS

1. **In an observed world the weather slides with the eye.** `look at` moves the view's place and not its easting, and the view is the first hull, whose frame the plane is. Seen (`observed.py`, the shipped observed scenario with the systems' weather in place of its pinned wind): the Harpy, who has not moved, has fine weather and the wind WSW; the view is moved to 12° 30' W, and she has "dark and gloomy, squally, a mile" and the wind SW. The wind slid so on the trunk; her own sky does it since this hash. No must: the one shipped observed scenario pins its wind. Least mend, tried (`look-at-mend.diff`, three lines of `look_at`): the view's easting goes with it, as the sleeping ship's does now. Her weather then stays hers (a jump of 500 km leaves the plane some 15 km out, by the sphere). `test_observer.py` on it: 17 passed.
2. **No test holds a SLEEPING hull's own weather:** `crews.far_tick` giving her the followed hull's again stays green. Least mend: the consort's test once more with the brig asleep.
3. **Nor that a hull who slept is not told old weather as news** when she is followed: the same line of `far_tick`, green without it.
4. **Nor a squadron's wind and the regimes'** (`squadrons.py`, `regimes.py`): each put back to the current hull's frame stays green in `test_pinned_sky.py`; I did not run the squadrons' own files on the plants.

## WHAT RAN

Two workers, a time and a memory limit, `--slow` set.
- On the hash: `test_pinned_sky.py`, `test_observer.py`, `test_crews.py`, `test_ship_changed.py`, `test_weather.py`, `test_checkpoint_rulings.py`: 174 passed.
- Ruff on the changed files: clean.

## NOT CHECKED

- The whole suite, the twelve pinned days, the cost: the builder's word.
- A hull in the seconds between her making and the first minute, when she has the followed hull's weather still (read).
- A sea breeze really blowing by the coast's two hooks; a squadron's wind and the regimes' in play.
- A browser.
