# Carried fault 573, `a0b429f95`: one current, one sun, one weather

Player B, 1 January 2027. By play, under Python 3.11, beside its parent 4ac3894fb. Stand-ins only; nothing of the game changed. The scenes are in `reader/play/water/`.

**NOT YET, by one must. Everything else asked for passes.**

## The must
**A stated current carries off every crewed ship that lies at anchor** (`anchor.py`). In Carrick Road, two crewed consorts put there "lies: at anchor", for an hour:

| The current | Ship | This hash | Its parent |
|---|---|---|---|
| two knots to the eastward | the Nancy | 1.99 miles over the ground, aground after 15 minutes | 0.01 miles |
| | the Medusa | 2.01 miles, aground after 9 minutes | 0.10 miles |
| | the first ship | 2.00 miles | 2.00 miles |
| half a knot | the Nancy | 0.51 miles, aground after 53 minutes | not run |
| | the Medusa | 0.54 miles, aground after 26 minutes | not run |

It is a must because two ships go aground that the tree before kept safe. Against it: the first ship always did this, so the fault is old and is only spread; no scenario under `data/` states a current, though the scenario maker's page offers one. A far ship at anchor is rightly not set on either tree. `World._tick_geo` adds the current to a hull's place and asks nothing of her anchor or the ground; the first ship went on moving after she had grounded, too.

## What was played and passes

| Asked | What happened |
|---|---|
| The nine games, every line of every log | No line differs in five of them. In the other four the lines are this rule's: "The sky dark and gloomy..." and "Rain set in." now stand in the logs of the consorts, of the ship whose captain is in his boat, and of a launch, at the minute each has the rain. In two of those four, a ship made into a hull no longer has the first ship's rain for her first minute or two |
| My should of 05:39 | Mended. The captain in his boat, the rain reaches his ship at tick 2400, and her log says so before it says the sails are out of sight |
| A current of two knots, no anchors (`current.py`) | In an hour the first ship, a crewed consort, a far ship, a ship in company and the launch are set 1.9 to 2.2 miles to the eastward. On the parent the first ship alone. A brig hove to by order also went 1.58 miles to the northward; she went 1.12 on the parent, so it is not the current's work, and I did not trace it |
| The sun far from the start (`sun.py`) | At 15 W noon is 35 minutes later than at the start, and at 1 30 E 30 minutes earlier. By longitude it should be 36 and 30. The parent gives the start's noon at both |
| The first ship truly founders, the captain in command of a brig (`founder.py`) | Her seams worked and nobody at the pumps, she went down at tick 2406. Beside it, the same game where her seams held. For nineteen hours after, looked at every ten minutes, his sky, glass, wind and sun are the same in both, but for a last figure in one look of 117 |
| The same with a current of half a knot | The same place lies 10 metres apart at most on the weather's plane in the two games, and 22 looks of 117 differ, by a last figure in those I read. On the parent it lies 5.9 kilometres apart, and all 117 differ |
| Saved an hour after she foundered | Opened by the checkpoint, the transcript and the acts: an hour on, the same sky and the same log, with and without a current |
| A scripted officer seated in a consort, a day of a low passing (`officer.py`) | Below |
| `test_one_water.py`, `test_pinned_sky.py` | passed, fast tier, 31 |

**`first_hull_gone` was not called in any of this.** Nothing calls it yet; the report leaves that to package 151. So the play shows that the weather holds while the lost ship's hull is kept, as the game keeps it today. It does not show the kept plane.

**Is the officer woken, and is it right?** In the day he was sampled 17 times, against 13 on the parent. The four more are all one thing: he stood by for "a change in the sky, or eight bells", and the sky changed: showers at 09:13, rain at 18:56, the rain over at 00:56, the sky changing at 05:29. On the parent he asked for the same and was never told, though the weather had changed over him. So this is right for a watch at sea, and mends something. The sky's and the rain's lines are routine and wake nobody who did not ask. A fog settling in is a notable line, and a station sampled on notable events would be sampled for it. In another day, of the climate's weather, there were 16 weather lines in the consort's log, one of them notable.

## Seen by the way, the same on both trees
- **The captain is told of his own lost ship as of an enemy:** "A frigate has gone down; her people are in the water and her boats.", by the kind `action.enemy_sunk`. She was his ship until half an hour before.
- A scenario's ship with the intent "keep the station off the Lizard within 90 miles" stops the game from starting: `station_off` in `captains.py` raises "cannot convert float infinity to integer". Within 10, 20 or 30 miles it starts.

## Not done
- The first ship taken by an enemy, rather than foundering.
- A far ship under a stated current for longer than an hour; a prize, a tow or a boat at the quay under one.
- The two slow tests of `test_pinned_sky.py`.
