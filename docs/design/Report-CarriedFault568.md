# Report: carried fault 568, a fog gone when the captain is in his boat

Found by the reader of package 154's step 1 (standard cases, player B); mended by package 154's builder in a hash of its own, with nothing of that package's step 2 in it. It touches the shared core: `freesail/core/world.py`, two functions.

## The fault, in two halves (each tried)

1. **A sky pinned by the scenario** was read from the scenario of the hull followed (`World._observe_weather`). Every hull but the game's first is made with no sky pinned, so with the player in his boat, or another ship followed, the pin was gone: the weather fine, and every far captain seeing to the horizon. Back aboard, the fog was back.
2. **A ship awake and not followed** took her weather from the game's first hull (`World._tick_weather_minute`), where its own words say the followed hull's. The first hull is herself not followed while the captain is in his boat, so her weather stood as it was when he left her: her lookout had the boat in sight half a mile off in a fog of a cable come down since. By reading, this half is of any weather, the systems' own with it.

A fog the weather's systems make was the same from the ship and from her boat before the mend (tried): the first half is the pinned sky alone.

## The mend

- The pin is read from `first_hull`, which keeps the game's scenario for the whole game.
- Another hull has the conditions of the hull that is followed, whoever she is, as a sleeping hull already had (`crews.far_tick`).

## What the lead asked

- **The first hull when the player's ship is lost or left for good:** the pin does not die with her. She is never given up (`crews.py`, "the game's first hull is never given up"; `tests/test_ship_changed.py` holds it), and a test here follows another ship, takes the first from the sea, and has the fog ten minutes after.
- **A save made before the mend** (tried: made on the trunk's code at 950c6954 aboard and in the boat, with a pinned fog and without, and opened on the mended code):

| Save | By its checkpoint | By its replay |
|---|---|---|
| made aboard, fog or none | the same digest, and the same five minutes on | the same |
| made in the boat, no fog pinned | the same, and the same on | the same, and the same on |
| made in the boat, a fog pinned | opens as it was saved, the weather fine, with the same digest; the fog comes down within the minute and the game parts from the old one there, as it should | the fog is there from the start. **Corrected by player B:** the boat's own log is the same to the save only with no sail about, as in my trial; with sail about it has parted already at the save, since the sails she raised through the lost fog are not raised. The parting is right, by the lead's ruling |

  The load says already that the save is another build's and is played on under this one's rules. It says nothing of the fog by name. Of a save made in the boat with two brigs about, opened by its replay, it says whose log parted and between which ticks: "Its replay parted from the game as it was played between Forenoon watch, 4 bells (10:00), tick 0, and Forenoon watch (10:06), tick 360. From there the Amazon's launch's log is another game's from the same beginning."

## Tests

`tests/test_pinned_sky.py`, four: one fog from the ship, from her boat, for a far captain, in a save made in the boat, and back aboard; the same with another ship followed; the ship's own weather while the captain is away; the pin outliving the first ship. On the code before the mend the first two fail; with the first half alone the third does.

# Carried fault 574: the weather of the place where she is

The officer's reader and player B, reading the mend above, each found a must on it: **a followed hull that is not the game's first read the weather of the place where the game began.** The mend's second half then gave that weather to the ship beside her too. My trial had found "a fog the systems make the same from ship and boat", and it was so because both stood near the start. What follows is one successor of `b74b7cc2c`.

## The rule, and the mend

**Every hull has the weather of the place where she is,** whoever is followed, wherever the game began, pinned or the systems' own.

A hull counts her easting (`ship_x`) from where she was made, and the weather is kept on the plane of the game's first hull. So:

- **One function places anything on the weather's plane:** `World.weather_plane(pos)`, from the first hull's position and frame. `ship_x_km` and `ship_y_km`, which by my search only the weather's readers ask for, are made true for every hull by it; for the first hull they are her own figures, to the last bit as before.
- **One function gives a hull her weather:** `World.weather_of(hull)`, the systems' answer at her own place with the scenario's pinned sky laid over it. Followed or not, awake or asleep, every hull asks it.

| What | Before | Now |
|---|---|---|
| the followed hull's conditions and wind, and where the next system is drawn about (`_observe_weather`, `_follow_weather`) | by her own easting: the start's, in a boat | her place |
| a hull awake and not followed (`_tick_weather_minute`), or asleep (`crews.far_tick`) | handed the followed hull's | her own |
| a far ship's wind (`Vessel._wind_at`), a squadron's (`squadrons.py`), and the one `regimes.py` asks | by the current hull's frame | by the weather's plane |
| the coast a sea breeze asks after (`_coast_of_plane`, `_coast_trend_of_plane`) | by the current hull's frame | by the weather's plane |

**Left as it is, and numbered apart:** a far captain looks by the followed hull's visibility (carried fault 575, to be measured first). The stated current and the sun's place, read in the same wrong way, are carried fault 573.

**An edge older than both, mended in the same lines:** the captain came aboard and his ship's log said "Rain set in." then, an hour after it had. A hull not followed now keeps step with her weather in silence, so that an old change is not told as news when she is followed again. Her log does not say when the rain came: a hull not followed has no line of the weather's, as before.

**From the officer's reader (its verdict 57), two more, each tried and mended:**

- **The weather slid with the first ship as she sailed asleep.** With the player in command of another ship, the first hull's place on the sphere moved and her easting did not, and the whole plane is worked from that pair. Her easting now goes with her place (`crews.mirror_far`).
- **The air mass** of a hull not followed was the first hull's, which stands still while the captain is in his boat. It is now that of her own place (`_follow_weather`).

**The reader's list of others that read the wrong place:**

| Reader | The successor |
|---|---|
| `readings.py`, the director's words on the field at the ship and on the wind in a watch | mended: they ask `ship_x_km` |
| `orders.py`, the doubts of a high and of a low put so far from the ship | mended, the same |
| `director.py`, the wind a system would make at the ship | mended, the same |
| `Weather.locate`, which draws new systems about her | mended, the same |
| the air mass | mended, above |
| the game's first day (`business.py`, `places.py`) | not here: carried fault 573 |

## Tests

`tests/test_pinned_sky.py` has fourteen, two of them in the slow tier. On the trunk `be0302cb0` **all of the first nine fail**. On `b74b7cc2c` the four of fault 568 pass and the first five below fail. **Where they stand on the plane:** 1, 2, 3, 6, 9 and 10 at 350 km from nought, the brig followed by the drivers' `follow` in 1, 2, 6 and 9; 4 at more than 50 km and 5 at nine hours' sail, both really sailed; the four of fault 568, 7 and 8 near nought.

1. a frigate 350 km from the start in rain: aboard, in her launch, her own lookout while the captain is away, and a brig three miles off followed: one rain, and one wind;
2. a consort sixty miles off, outside the rain: her weather is hers, whichever of the two is followed;
3. the coast the weather asks after is the same whoever is followed;
4. a run really sailed of more than 50 km, no easting set by hand: the boat's pressure and wind are her ship's;
5. player B's scene: a game begun in the rain, nine hours to the eastward; the ship keeps the brig in sight while the captain is in the boat. Their own script was run on this code too, with the same end;
6. a ship taken command of 350 km from the start has the weather of her place ten minutes on. Player B had read that she kept the start's for good; the one function mends it;
7. rain that came while he was in the boat is not said to set in as he comes aboard: it fails without that mend;
8. the pin is the game's and not the player's ship's, he in command of another: red where the pin is read from the player's ship, which the officer's reader planted and the first four let by;
9. the weather does not slide with the first ship as she sails asleep: fails without that mend;
10. the air mass of a ship not followed is that of her place: fails without that mend.

## Saves made before it (tried)

Made on the trunk five hours from a start that lies under a low, and opened on this code:

| Save | By its checkpoint | By its replay |
|---|---|---|
| aboard | the same digest | the same digest, and the same as the checkpoint's five minutes on |
| in the boat, none pinned | opens as it was saved, in the start's rain, with the same digests; within the minute she has the weather of her place | the weather of her place from the moment she is manned, so both logs part from the old ones there |

The load says that the save is another build's and is played on under this one's rules; it says nothing of the weather by name.

## What it moves

**No pinned day moves:** the twelve passed with their digests as they are, on `8d84a4f90` and again on the last code. No fate changes, and no time or bearing in them. By reading, what moves is a game with a boat or another ship followed under the systems' weather, and one with a crewed ship some way from the ship followed.

## Runs

- On `8d84a4f90`, before the late rain, the sliding plane and the air mass: 889 passed, none failed: thirty files of boats, hulls, crews, captains, weather, squadrons, the director, sights, signals, saves and replay with the slow ones; the twelve pinned days; the lead's guards.
- On `44961db22`, the last code: 493 passed, none failed: the files of boats, hulls, crews, weather, following and saves, the twelve pinned days, the guards.

## The cost

An hour of the game each, on a quiet machine, the trunk `be0302cb0` and the last code by turns, three runs each; the time of the processor and the wall's are the same to a tenth of a second. Every log came out with the same digest on both trees.

| Scenario | Ships | Hulls awake | Trunk, seconds | Successor, seconds |
|---|---|---|---|---|
| `squadron`, the most hulls shipped | 4 | 4 | 23.6, 24.2, 27.8 | 23.3, 24.6, 25.0 |
| `convoy-six` | 8 | 2 | 11.7, 11.7, 12.4 | 11.6, 11.6, 11.9 |
| `blockade`, under the systems' weather | 4 | 1 | 8.9, 9.0, 9.7 | 8.6, 8.8, 9.0 |
| `merchant-brig`, the same, with the trade about her | 28 | 1 | 6.8, 7.1, 7.4 | 6.8, 6.8, 7.3 |

**No cost shows.** None of the four has both several hulls and the systems' weather, so the question itself was timed: 18 millionths of a second, once a minute for each hull, where a minute of a hull awake takes about a tenth of a second in `squadron`. That is some two parts in ten thousand. No hour with guns firing was measured: none of these four was seen to come to an action.

# The officer's reader's four shoulds, and the observer's eye (above `4bf28458b`)

**An observer's eye moves no ship's weather,** far or near, out and home, or round a square.

- **The fault of `4bf28458b`:** the view is the hull whose frame the weather's plane is, and `look at` moved its place and not its easting. Every ship's weather went along with the eye.
- **The first mend, `f9c2b7f36`, was not enough** (the view's reader, VERDICT-55, and the chart's, VERDICT-32). It gave the eye its easting, and with it the eye carried the place the systems are drawn about: one minute's look at Lisbon dropped the Channel's systems for good. Round a square of ten degrees every ship was left 130 km off on the plane.
- **The mend now.** In an observed world the plane is laid by the place where the game began, and by nothing of the eye's (`World._plane_pair`). The eye's own sky is read there by its place, as any ship's is. The three lines in `look_at` are out again.
- **Whose place the systems are drawn about:** a ship's, and never that of whoever is watched (`World._locate_the_weather`). In a player's game it is the player's own ship (`World.players`, the first hull until another is taken command of). In an observed world it is the ship nearest the place they are drawn about already, so that it goes along with her, and a ship put into the world far away does not move it. With no ship on the sea it stays.

**`follow` a ship far off** (the view's reader, VERDICT-57). Two minutes of it, 1,100 km away, turned the wind of the player's own ship from 345 at 25 knots to 252 at 24. This was not the older design, as the builder had said: it came with `4bf28458b`. The trunk read every followed hull as if she were near the start, so its centre went there and no farther.

- **Restored from the trunk:** a ship far off followed and let go changes nothing for the ships near.
- **New:** nor does a hull followed bring the centre back to the start, when the player's ship has sailed far from it.

**One centre serves ships far apart, up to a distance.** Twelve drawn weathers of twenty days, the wind at a point of the plane:

| From the centre | Mean wind | Hours under 3 knots |
|---|---|---|
| at it | 8 knots | 32 in a hundred |
| 1,100 km, east or west | 7 knots | 31 and 35 |
| 1,500 km, north, east, south, west | 6, 6, 4, 5 knots | 31, 35, 55, 50 |
| 2,500 km, east or west | 2 and 1 knots | 74 and 95 |

Past some 1,500 km a ship has little but the month's mean flow, which is one or two knots in most of the boxes. That is so on the trunk too, for any ship that far from the player's: it is as package 38 built it, one place to draw about. Two such ships of one game would want two.

**Tests wanting, now there,** each with the plant that had stayed green, in `tests/test_pinned_sky.py`:

| Test | Red with |
|---|---|
| a consort asleep has the weather of her own place | the followed hull's given to a sleeping one (`crews.far_tick`) |
| rain that came while she slept is not said to set in as she is followed | the same plant, and the last weather left as it was there |
| a squadron's wind and the regimes' are the winds of the place | either of the two put back to the followed hull's frame |
| an observer's look moves no ship's weather: Lisbon for a minute, 45 N 20 W for an hour, a square and home | `f9c2b7f36`, all three |
| an observer's weather is drawn about the ships | `f9c2b7f36` |
| `follow` to a ship far off and back moves nobody's weather: a player's game, and an observed world | `188c69f78`, both |
| the sky an observer sees is that of the place looked at | the parent, by the view's reader's trial; not run here |

The looks are held against a world beside it where nobody looked: every system and every ship's wind and sky the same to the last figure, while the eye is away and after. The view's reader's own probe (`reader/probes/p59/eye.py`) was run on it: the ships' weather the same at every step, and its save opens alike by both roads.

**Not in it:** a far captain still goes by the daylight of the place where the eye is, as on the trunk. That is carried fault 575's kind, and is said there.

**Run on carried fault 612's mend:** the twelve pinned days, `test_pinned_sky.py`, `test_observer.py`, `test_weather.py` and `test_checkpoint_rulings.py`, the slow ones with them: 111 passed, and no pinned day moves. The view's reader's two probes (`pf.py` and `follow.py`): the player's wind the trunk's own figures, and the near ship's as if nobody was followed.
