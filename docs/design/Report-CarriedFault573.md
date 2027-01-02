# Report: carried fault 573, what is the game's and not a hull's

Package 154, by the lead's rulings of 1 January 2027 (04:12 and 05:12 UTC).

**For package 151:** `World.first_hull_gone()` is the one function to call, once, at the moment the game's first ship goes from the sea for good.

## The fault, as the trial found it

A frigate hove to, a brig three miles off, one hour with a stated current of three knots to the eastward against the same hour with none. Miles made good by the current:

| Followed | The frigate | Her launch | The brig |
|---|---|---|---|
| the frigate | 3.0 | | 0.1 |
| the brig | 3.0 | | 0.0 |
| the launch | 3.0 | 0.0 | 0.0 |

- **The current** was read from each hull's own scenario, and every hull but the first is made with none. So it set the first ship alone: a launch beside her was left three miles in an hour. No scenario under `data/` states one.
- **The sun** was worked from the metres a hull had made since she was made. 350 km from the start, sunrise came nineteen minutes later in the launch than in the ship beside her.
- **The first day** of a followed hull is the day she was made.
- **The brig's tenth of a mile,** traced: not a second reader of the frigate's place. Six miles from the frigate she goes over to the far shape, which steers 0.6 of a degree otherwise; the current carried the frigate after her and put that off.
- **A second reader, found by the tracing:** a stated current moved the first ship's place and not her easting, and the weather's plane is laid by the two. So the whole weather went along with the water, three miles an hour at three knots.

## The mend

- **One current,** `World.stated_current()`, asked by every hull's tick and by every far ship beside the tide's stream. A far ship at anchor is not set, as with the tide.
- **One sun,** worked from `sun_x`, a hull's easting on the weather's plane: in the World, the sights and the reckoning's noon.
- **The game's scenario,** `World.game_scenario`, kept by the World and asked of no hull: the pinned sky, the current, the first day. The dated blockades ask it. By reading they never went wrong in play, since they are drawn only as a game begins.
- **The weather stands over the earth:** the current's run is counted beside the first ship's easting. It is kept in a save only where a current is stated.
- **When the first ship is gone,** the plane stands where she last laid it (`first_hull_gone`): one pair, a place on the globe and its point of the plane. It is in a save only once she is gone.

**What is not true of the kept plane.** It is flat and the globe is not. A thousand miles from where she was lost, ten miles east and west read 9.0 to 9.8; ten miles north and south read true, leaning by up to 1.6. It is the same for all ships, and decides only which weather they have.

**Looked for, and no other of the kind found, by reading:** the air mass, the instrument, the historical course and the colours are copied to each hull and agree. Papers, chronometer, people and cargo are a ship's own. The stamp on a hull's pages before their first entry is the day she was made, and is left.

## Saves made before it

A save without the World's own scenario finds it on the first hull, as before.

## Tests

`tests/test_one_water.py`, eight, truths 7-1200 to 7-1203. All eight fail on the tree before.

# Each ship's weather in her own log, at its own minute

By the lead's ruling on player B's should (carried fault 568, 1 January 2027, 05:39 UTC).

- **Before:** rain came to the ship while her captain was in his boat. Her log said that four sails went out of sight in one minute, and never that it rained.
- **Now:** a change of the sky or the weather is in the log of every ship it comes to, at the minute it is over her, whoever is aboard, awake or asleep (`World._say_the_weathers_change`). It is not told again when she is followed. The words are the ones the game has.
- **The fog's last words said** are kept for each ship and no longer one for the game (`_fog_said`, a field of the hull). An older save's goes to the hull followed.
- **A ship made into a hull** opens under the weather of her own place, and is not told it as a change of ours.
- **The hour's line,** with the glass, stays the followed ship's alone, as it was.

# Runs

Python 3.11, the slow ones with them, on step 2's tree (`6141f4be1`): the twelve pinned days; the weather, the sky, the observer, hulls, boats, crews, sights, the reckoning, the sun, the tide, the trade, squadrons, captains, signals, the director, saves, checkpoints and replay; the lead's guards. **934 passed, none failed, and no pinned day moves.** It was run in two parts, the machine having restarted between them.

**Not run:** the whole suite, Windows, a browser; a game in which the first ship truly founders and goes, which is package 151's; and a far ship under a stated current for longer than an hour.
