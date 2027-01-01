# b74b7cc2c: carried fault 568, a fog gone when the captain is in the boat

*Player-reader B, 1 January 2027, 02:29 to 03:05 UTC. Linux, Python 3.11.18. Beside it the trunk at be0302cb0. No program and no model of any maker was started; no seat was taken.*

## Verdict: ONE MUST, in the second half. The first half, the pinned sky, is right on every road I played

## THE MUST: after a passage, the captain's ship is given the weather of the place where the game began

No sky pinned; the weather the systems' own. A game begun where it comes on to rain; nine hours east, 72 km off, in clear weather, the ship hove to, a brig three miles off in sight. `go to the boat`. By the same orders:

| In the next twenty minutes | Trunk | b74b7cc2c |
|---|---|---|
| The weather the captain's ship has | detached clouds, fine, the horizon | **dark and gloomy, rain, a mile** |
| The weather over her, by the systems | detached clouds, fine, the horizon | the same |
| The brig, from the ship's masthead | in sight all through | **gone in the first minute, and not seen again till the captain is aboard** |
| Her own log | nothing of the brig | "The brig on the larboard quarter is out of sight." |
| The boat's own weather | the rain | the rain |

The same with no boat, the brig followed by the drivers' `follow`: on the trunk the captain's ship keeps her in sight, and here she loses her.

**The cause.** `World._observe_weather` reads the systems at the followed hull's own `ship_x_km, ship_y_km`. Every hull but the first begins that plane at nought when she is made: the boat's were (-0.3, -0.4) km when she truly lay at (71.7, -1.2) on the systems' plane. So the boat, or any other ship followed, has the weather of the game's starting place. The trunk has that fault for her, and for every far captain, who sees by her weather. The mend's second half hands it to every ship awake.

**Why a must:** the captain's own ship is worse off than on the trunk, on an ordinary road: a long passage and a boat. It goes the other way too, by reading: fog or rain over the ship, clear at the start, and she sees through it.

**Where it is done right already:** `World._follow_weather` works an unfollowed hull's place from her position on the sphere, by the first hull's `_position` and `_geo_last`. The same place is wanted in `_observe_weather`; and by reading in `systems.locate`, called there with the boat's latitude beside her nought, and for the followed hull's own wind, read at the same x and y (9.6 knots for the boat where 10.0 blew).

**What would show it:** the third test's scene with the ship's place on the plane far from nought. `tests/test_pinned_sky.py` plays near the start, where the two places are one.

## 1. The pin, on every road

A fog of a cable pinned; what each awake ship's lookout and every far captain sees, by the minute.

| The hull followed | Trunk | b74b7cc2c |
|---|---|---|
| The ship | the fog | the fog |
| Her boat | fine, the horizon; six sails from the boat | the fog; the ship alone, a cable off |
| A consort, the Sparrow | fine; five sails | the fog; the one ship close by |
| A merchant brig, and a privateer asleep | fine; five sails each | the fog; none |
| The captain in the boat, the ship followed by a driver's word | the fog | the fog |
| A brig he visits by boat, then **takes command of**, and ten minutes on | fine; up to four sails | the fog; none past a cable |
| An observed world, a ship followed, and nobody | the fog lost while she is followed | the fog |
| Aboard again | the fog | the fog |

My own script of the finding says the same. A prize's hull was not among them.

## 2. An hour in the boat, the weather changing, near the game's start

The boat pulls south from the ship for an hour, and rain comes down on both. Here the second half does what it says:

- **Here:** the ship has the rain within minutes of its being over her, and loses the sails beyond a mile, the boat among them.
- **The trunk:** the ship stands in clear weather the whole hour, and sees four to eight miles through the rain.

**Is each hull's weather the weather where SHE is? No, and not on the trunk.** All have the followed hull's. At the rain's edge a cutter two miles on was in it fifteen minutes before she was told, and a brig five miles behind had it while it was clear over her. That is the older design (the brief of package 43) and not this fault. Her wind is her own place's.

**An edge, older:** the captain comes aboard, and the ship's log says "Rain set in." then, an hour and more after it did.

## 3. Every shipped scenario with a pinned sky

Twenty-nine, each played half an hour: aboard, hove to where she could be, the boat sent for, and aboard again. In **twenty** the captain went down into the boat; in nine she had too much way, or the order was refused.

- **Eighteen of the twenty-nine are the same to the line.**
- **In the other eleven** the boat's weather was not the pinned one on the trunk, and now it is: `agincourt-sound`, `biscay-north`, `channel-east`, `gate-5b-passage`, `gate-5b-passage-thick`, `lesson-falmouth`, `mahon`, `naval-cruise`, `strait`, `tarragona`, `tender`. In ten of them the pin is clear weather, and the trunk's boat had thick: four miles, a mile, or a cable's fog in `agincourt-sound`, `gate-5b-passage` and `mahon`.
- **No other line differs.** In five of the eleven nothing is said differently at all. In six the lines are the boat's own people's, of what they can now see: the land no longer "out of sight", a pilot boat raised, and rocks close aboard that her lookout now hails and on the trunk did not see. In `agincourt-sound` those lines are in the ship's log too, where the boat's log is entered when she is hoisted in.

## 4. Saves made on the trunk

Opened on both, and played on five minutes.

| Made | By checkpoint | By the transcript, by the acts |
|---|---|---|
| Aboard, a fog pinned | the same | the same |
| Aboard, no pin | the same | the same |
| In the boat, no pin | the same | the same |
| In the boat, a fog pinned | opens to the same digest, and parts as it is played on | **has parted already at the save:** sixteen lines for twenty-one, the sails the boat had raised in the lost fog not among them |

The builder's table says of the last that the boat's log is the same to the save. It is so only where there was no sail about for the boat to raise. The parting is right, since the old lines were the fault.

## 5. Tests

`tests/test_pinned_sky.py`, four, passed. `test_weather.py`, `test_weather_script.py`, `test_crews.py`, `test_ship_changed.py`, `test_boat_hull.py` and `test_hulls.py`, their slow tests left out: none failed.

I planted nothing; the officer's reader has the code.

## Not done

Windows; a fog, and not rain, made by the systems (rain is what the weather gave me; both are read at the same place); a prize's hull; a ship taken command of after a long passage (by reading, she has the starting place's weather for good, here and on the trunk); the harbour's page; the slow tests; the fast tier whole.
