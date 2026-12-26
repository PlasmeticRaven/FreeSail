# Verdict 40: the fourteen lookouts' heights (d7a31447)

8d12cb74 to d7a31447. Python 3.11.18, Linux. Read by rule 10. Its join with stage 5 is to be read when it is named.

**PASS for d7a31447.** No must, no should.

## 1. One fact, read by one road

- **TRIED on all 26 files** (`two.py`): the player's lookout, a far ship's lookout and the view from the masthead have the same height in every ship. It is `lookout.masthead`: what her file names (`lookout_m`) and a man's eye above it, or the topmast head where it names nothing.
- **How far she herself is seen** is a second figure and rightly so: her rig's head (`rig_head`), and no ship's has moved.
- **No older figure is left to say** (READ): every place in `freesail/` and `client/` that asks for a lookout's height goes by `masthead`. No page of the primer gives one in metres.

## 2. The ship files

TRIED: `tools/gen_ships.py` run in a copy writes every file of `data/ships` as committed, byte for byte.

## 3. An older save, opened as a player opens it

The cutter Sherbourne of milestone 5c, `m5c-cutter-tick34091` (she comes down), by the harbour's own start:

- By her checkpoint she opens and plays on an hour. The lookout says "at the masthead: the ship's own lookout; in sight: Sail ho! A brig abeam to larboard, bearing ENE, distant four miles". **The eye is at 22.6 m, where that game always had it,** and the view from the masthead is from there too. A new game's cutter has 18.65.
- With no checkpoint she is refused in words, as any save of another build with a station's transcript is.
- The test in `test_letters.py` has the schooner's old save by both roads: by its journal alone today's height, and every other word the same.

## 4. The mended tests

- **The pins** of the days and the trials each keep the old figure in their note. The two trials whose pins moved (`test_captain_trials.py`, the stranger and the thick weather) pass.
- **`test_letters.py`** now lays the two roads' logs side by side, all but the height, where it held one digest for both: it still holds every line, moment and word.
- **`test_deck_places.py`** held one table for the eye and the rig. It holds two, the rig's as it was to the last figure. I took her own height from the lookout's again, and then had other ships look from the old place: each is caught.
- **`test_lookout.py`, `test_hull_schooner.py`, `test_rig_classing.py`:** a figure and a key named, and nothing more let through (READ).
- The five files `test_deck_places`, `test_lookout`, `test_letters`, `test_hull_schooner` and `test_rig_classing`, whole, slow ones in: passed.

## 5. Sightings, played

A French brig standing in from the southward on a clear forenoon, a tenth of a mile nearer each minute (`sight.py`):

| Our ship | We raise her, before | Now | She raises us, before and now |
|---|---|---|---|
| topsail schooner (down) | 21.3 miles, from 29.0 m | 19.4, from 19.7 m | 21.3 |
| cutter (down) | 20.0, from 22.6 m | 19.1, from 18.6 m | 20.0 |
| seventy-four (up) | 23.9, from 43.8 m | 25.0 or more (my first step), from 52.3 m | 23.9 |
| frigate (stays) | 22.6, from 35.9 m | the same | 22.6 |

The hail is the same in all: "Sail ho! A sail abeam to larboard, bearing S, distant seven leagues." for the schooner, and the leagues follow the distance.

**The view from the masthead** (looked at, twelve pictures): the seventy-four's looks out over her fore topgallant; the schooner's stands under her main topmast with the fore topsail before it; the tartane's is at the yard, with the great sail in front looking ahead.

## Edge

- In a game from an older save our own lookout keeps the old height, while the far ships of that game look from the new (READ).

## Not checked

The seven pinned days line by line (the ships session's proof); the join with stage 5; Windows.

The probes are in `reader/probes/p41`.
