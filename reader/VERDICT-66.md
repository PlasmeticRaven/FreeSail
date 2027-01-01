# VERDICT-66: a0b429f9, carried fault 573 (one current, one sun, one weather)

One commit above 4ac3894f (package 154 with 616). 1 January 2027, Python 3.11.18, Linux.

**PASS on a0b429f95bec7fd42215d89bfb1520ae26b7317d.** No must.

- **A night of the climate's weather,** the player's frigate, a brig-sloop with a captain, a merchantman far off, fourteen hours (TRIED, on both): the frigate's log is the parent's to the line. The brig-sloop's has one line more, "The sky clear", ten hours and two minutes in, a minute before ours has it. Nobody is told a change late by being followed, there and back.
- **Saves:** every ship's log is the same by the checkpoint and by the journal, and the same an hour on by both.
- **The parent's saves** (in fog, the player in another ship; and under a stated current): by the checkpoint each goes on with the same place, sky and plane, and no fog told again. By its journal the fog's is the same game; the current's parts, as it must, since the other ships are set now, and it says so.
- **A current of three knots, an hour with it less an hour without:** the frigate 3.0 miles, her launch 3.0, a far merchantman 3.0, a cutter on her station 2.9, a brig-sloop bound in 3.2. The observer's eye stays. Saved in it, both roads give the same places, the same plane and the same sun.
- **The sun:** an observer who looks at 30 W in November has sunrise at 08:26 by the game's clock; the parent had 06:51, with the longitude left out. Back where the game began it is as it was. A ship followed at 19 W has her own.
- **A stand-in captain in the consort** is woken as often as on the parent in four hours of squalls (49 times).
- **`_plane_pair` and `_say_the_weathers_change`** read whole; I found no reader of a hull's own easting left that wants the game's.

**Edge:** the sun by the plane is some minutes out far from the start (at 30 W about five in a hundred), as it was for a ship that sailed there.

**Tests:** `test_one_water`, the sights, the sun and the crews: 31 passed and none red so far, still running. **Not checked:** `first_hull_gone`, which nothing calls yet; a browser.

Probes: `reader/probes/p67/`.
