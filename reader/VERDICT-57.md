NOT YET by the letter of rule 10 for `b74b7cc2c42f79727b54f93d015c058a14fbb440` (package 154, carried fault 568): ONE MUST, whose root is the trunk's. The pinned fog itself is mended as the report says. Whether the root goes into this hash or behind it is the lead's to rule.

First reader, 1 January 2027, against `be0302cb0`. Scripts, the tried mend and the outputs: `reader/pinned-sky-57/`.

## MUST. Out at sea, the captain's own ship now takes the weather of the place the game began

**The root, the trunk's, with nothing pinned.** The systems' plane is counted from the start of the game. `World._observe_weather`, and `_follow_weather` for the hull followed, ask it at the followed hull's own easting and northing (`ship_x_km`, `ship_y_km`). Those of a boat, or of any ship but the first, are counted from where SHE was made, so they are about nought. The captain down in his boat, or a player following another ship, has the sky, the sight, the glass's pressure and the wind of the start, however far off that is.

Seen (`real_fog.py`, the easting set by hand; `saves.py`, the scenario's own `ship_x`; `frame.py`, a passage of 54 km really sailed):

| 350 km east of the start, in rain with a few miles' sight | trunk | this hash |
|---|---|---|
| aboard | rain, a few miles | the same |
| the captain in the launch beside her | fine, the horizon | fine, the horizon |
| his ship, awake beside the boat | rain, a few miles | **fine, the horizon** |
| a brig three miles off followed | fine, the horizon | fine, the horizon |

**What this hash makes worse:** the last but one row. On the trunk his ship kept the weather he left her in; now she has the boat's, and so the start's. A game saved on the trunk and replayed on the hash shows it in her log: there her lookout lost the brig in the rain, here she does not. It is fault 568's second half come back by another road, in any long game of the systems' weather.

**Least mend, tried** (`plane-mend.diff`, 14 lines of `world.py`): the followed hull's place on the plane is worked from the first hull's, as `_follow_weather` already does for a hull not followed; used for `locate`, `conditions_at` and the surface wind. With it the rain is one rain in all four rows. On it `test_pinned_sky.py`, `test_weather.py`, `test_crews.py`, `test_ship_changed.py`, `test_boat_command.py`: 140 passed. Test wanted: the scenario's `ship_x` far from the start, and the same words aboard, in the boat, for the ship beside it and with another ship followed.

## What was asked

**1. Other readers of the same kind.** Beside fault 573's pinned current (`_tick_geo`), by reading unless said:
- **The systems' plane by the followed hull** (above; seen): also `readings.py`, the director's words on the field at the ship and on the wind in a watch; `orders.py::_doubt_high` and `_doubt_weather` ("put N km from the ship"); `director.py`, the wind a system would make. And `Weather.locate`, which then draws new systems about the start.
- **The air mass:** `_follow_weather` gives every hull not followed `own.wind.air_mass`, the FIRST hull's. She is herself not followed while he is in his boat, and then reads her own: it stands still, as her sky did. Under a scenario with neither systems nor a script the base wind is read so too, and is steady there.
- **The game's first day:** every other hull's scenario has `start_time` as the time SHE was made. `business.py` (the dated blockades "by the scenario's first day") and `places.py` (the date on a paper there from the start) read `self.world.scenario`, the followed hull's. Seen only that the two times differ; no blockade was tried.
- What a later hull copies from the scenario whole (the script of the wind, its first air mass, the crewed ships' settings) is the same for all, and right.

**2. A hull far from the one followed.** She is given the sky and the sight of the followed hull, and not of where she is; her wind is her own place's. Seen: a brig twenty miles east, where there was rain with a few miles' sight, had "fine, the horizon" on both trees. A sleeping ship: neither better nor worse, since `crews.far_tick` read the followed hull already. A ship awake (within the crewed range): better than the trunk while he is in his boat under a pin or near the start, worse far out, by the must. The weather of her own place is the truer thing for her; it is a larger change (every far lookout's sight, every replay), by package 43's own brief it was left so, and I would not ask it of this hash.

**3. The first hull.** Never given up: `crews.release_done` passes over her, and `first_hull` is the World's own, set once. Gone from the sea her hull stays, and her scenario with it; the builder's fourth test holds that. Taken, or left for good: by reading the same. One thing for the must's mend: where she sleeps (he has taken another ship), her place on the globe moves and her easting does not, so the plane worked from her drifts by what she sails asleep; the wind of every hull not followed has that already.

**4. Saves of the trunk's** (`saves.py`, six games, thirty minutes in the boat). By the checkpoint all six open with the same logs. By the transcript and the acts:
- the same: aboard with a fog pinned and with none; in the boat, none pinned, near the start; a brig followed, none pinned;
- parts: in the boat with a fog pinned, as it should;
- parts: in the boat far from the start, NONE pinned. So "the same but where a boat was followed in a pinned fog" is not the whole: it is wherever the boat's weather and the ship's differ.

**5. The four tests, each half put back.** The pin read from the followed hull again: all four red. The first hull's conditions given again: the third alone red. (The report names two for it.) A plant of mine, the pin read from the PLAYER'S ship in place of the first: all four green, since in none of them has he taken command of another. SHOULD: that case in the fourth test.

## WHAT RAN

Two workers, a time and a memory limit, `--slow` set.
- On the hash: `test_pinned_sky.py`, `test_weather.py`, `test_crews.py`, `test_ship_changed.py`, `test_checkpoint_rulings.py`: 147 passed.
- Ruff on the two files: clean.

## NOT CHECKED

- The whole suite; the builder's twelve pinned days.
- A player who has taken command of another ship, and then his boat; a first ship really taken by an enemy.
- The first day's blockades and papers, as said.
- A browser, and the sea and the glass as the page shows them.
