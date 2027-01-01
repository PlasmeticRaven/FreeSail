# ed7b14a29: package 154, step 1, one rule for whether a ship is seen

*Player-reader B, 1 January 2027, 01:00 to 01:41 UTC. Linux, Python 3.11.18. Beside it the trunk's code at be78f8265. No program and no model of any maker was started; no seat was taken.*

## Verdict: PASS. No line of the game differed in anything I played

One fault of the trunk's was found on the way: a fog pinned by the scenario is gone when the captain goes down into the boat (section 4).

## 1. The same orders into each

Twenty-four games by the same orders on the two codes, and one typed at the console through a pty. Compared: every line of the log with its data, every answer to an order and reading, and **once a minute what every ship on the sea saw of every other** (who, how far, what was made out, what colours), with the lookout's own sightings and readings. **All the same to the last character, and the log's digest with them.**

| Played | Light and weather |
|---|---|
| A busy sea of my own making (`busy-sea.yaml`): a frigate, a seventy-four and a cutter in her squadron, a brig, a smack, a privateer lugger, a three-decker, a schooner; some with a stern lantern and some with none; two more put on the sea by the world's order | clear into dusk and night; night into dawn; haze; fog of a cable; rain at dusk; fog of a mile by night |
| The same, a chase, quarters, the guns loaded | by day; into the night |
| The same, the captain sent by boat to the cutter | by day; into the night |
| The same, the captain in the launch, pulling for the seventy-four and back | by day; into the night |
| The same, another chase with more refusals in it | by day; into the night |
| The shipped convoy of six | by day; into the night |
| The shipped encounter | by day; by night |
| The shipped first action, squadron, blockade, directed passage, passage in thick weather, and Channel observed | as they ship |

Between them: sails raised and lost over the horizon and at nightfall, lanterns seen beyond the hull, ships heard and not seen in the fog, signals made, answered and read, a broadside action, stragglers, consorts keeping station.

The plays and the runner are in `reader/play/sight` (`games.txt` lists them); the first tries of the chase and of the boat, four games, were the same too but were written over with better ones and are not kept.

**The sum itself,** old beside new on a million draws, many of them at the very edge of the reach or the next number either side of it, in every light and with no weather known: the same answer and the same reach every time.

## 2. Saves

Two games saved on the trunk (the busy sea at dusk, the convoy), opened on the trunk and on the hash by the checkpoint, by the transcript and by the acts, and played on fifteen minutes: the same digests. Three older saves kept with the tests (`m8a-captain-let-go-on-a-visit`, `m5c-c-37d-officer-tick5400`, `m5c-cutter-tick34091`), by the checkpoint and by the transcript, played on ten minutes: the same.

## 3. What step 1 costs

| | Trunk | Hash |
|---|---|---|
| The looking alone: 200 ships about the Lizard, each asked once (40,200 lines), best of 25 in each of two runs | 108.3 and 108.8 ms | 112.1 and 113.5 ms: **about four in a hundred more** |
| The naval cruise, 9,000 seconds, 14 ships | 13.87 s, twice | 13.97 and 13.88 s |
| The Channel observed, 9,000 seconds, 27 ships | 16.66 s | 16.51 s |

On a passage I cannot tell the two apart. These are by the clock: my counting of instructions was too slow and I stopped it.

## 4. A FAULT OF THE TRUNK'S: a pinned fog is gone in the boat

The same on both codes. `busy-sea.yaml` in a fog of a cable, by day, no sail in sight from the ship for fifteen minutes. `heave to`; `go to the boat`. At the next minute, from a boat's eye two metres up:

> Sail ho! A brig right ahead, bearing SE by E, distant three miles.

> Sail ho! A sail right ahead, bearing SE, distant three leagues.

Six sails raised at once, the ship's own among them. The weather reads "fine" and the visibility "the horizon". Every far captain on the sea sees twelve miles too, for they look by the followed hull's weather. Back aboard, the fog is back.

**The cause:** each other hull's scenario is made with `sky=None` (`crews.py`), and `World._observe_weather` reads the pinned sky from the scenario of the hull being followed. So it should be met by the captain in any boat, and by reading whenever he follows or commands another ship, in every scenario that pins its sky. Not tried: a fog that the weather's systems make of themselves. To show it: `reader/play/sight/fog-in-the-boat.py`.

It matters to this package: one rule for seeing is only as true as the weather it is given.

## 5. Where the game still judges sight by a rule of its own

The three copies are gone: both looks in `ships.py` and the doubt in `orders.py` ask `sight.py`. I searched for horizons, visibilities, the night's mile and distances between ships, and read each. The report's table B stands. These I did not find in it:

| Place | What it does |
|---|---|
| `boats.py`, `_mark_position` | the coxswain steers for a ship by where she truly is, and says "lost sight of" only when she is gone from the world. In fog or by night he pulls straight for what he cannot see. By reading |
| `captive.py`, the cartel | steers for the ship she is to meet by the truth, at any distance. By reading |
| `captains.py`, closing a struck ship to take possession | her distance by the truth. By reading; the order he then gives goes through the lookout |
| `lookout.py`, `glass_tier` | its own night's mile (`GLASS_NIGHT_NM`) and visibility, beside `NIGHT_LAND_NM`. It is asked mostly of sails already in sight. The two numbers are both 1.0 today, and nothing holds them together |
| `sea.py`, `horizon_nm` | the horizon's sum written out a second time, 2.08 and all. I found nobody in the game who calls it. The new test passes it by, by name |

None is step 1's to mend. The first is the one a player would meet.

## 6. The new test, and plants

`tests/test_sight.py`: 11 passed. Plants one at a time:

| Breakage | Caught |
|---|---|
| The rule deaf to the weather | yes |
| A boat's limit dropped | yes |
| The night dropped | yes |
| The far look given no weather | yes |
| The lookout given no weather | yes |
| The doubt deaf to the night | yes |
| **Twilight taken for day** | **no** |
| Exactly at the edge taken as beyond | no, and nothing of ordinary play turns on it |

The twilight one matters a little: at dusk and dawn a sail is seen at a mile and not at twelve, and the new test has only day and night. `test_signals.py`, `test_practice_lookout.py`, `test_sun.py` and `test_hulls.py` passed with it too, their slow tests left out. A pinned day may hold it; I did not look. One more row in the first test would.

## Not done

The pinned days and the whole fast tier; Windows; the harbour's page and its drawing of other ships; an eye on deck (the lowest I played is the launch's); a mast lost during a chase; the director's own doubt of a ship put into the sea, in play; the owner's own long saves, which are not in the repository. Step 2, which is on the same branch above this hash, was not read or played.
