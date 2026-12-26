# Verdict 35: the full-detail option joined with the trunk (6dadf3c8)

The whole piece, 0335b5bf to 6dadf3c8. Python 3.11.18, Linux. "The trunk" is 0335b5bf.

**PASS for 6dadf3c8.** No must. One should, on a test. One for later.

## (a) It does what it says

- **The choice reaches the game** (TRIED) from the start's form and the settings, from `py -m freesail` with a settings file, and from `--crewed-stationed` on the console and on `py -m freesail`, where the flag comes before the settings. The maker's file and the three places in the browser are by the builder's tests, which pass here.
- **Its save keeps it, and a save opened under other settings goes by its own numbers from there on** (TRIED). A small sea with a stand-in captain on a ship twelve miles off. Nine games: begun with nothing, with `always`, with all three; and saves of these opened under `always`, all three, a cap of none, `by the cap`, a cap of two, and nothing said. Each by the checkpoint, the orders and the acts. In all twenty-seven loads the numbers, every ship's log, who is awake and where each ship lies are as played. The far ship is awake under `always` and asleep without it.
- **My cases of verdict 33 are ended** (TRIED). The convoy opened under a cap of none and played on, its checkpoint gone: the replay no longer crews the Vengeur, and every ship lies where the play had her. The tender's day opened under six within five miles: the same. The loader has nothing to say because nothing parts.

## (b) Nothing that works on the trunk is worse

- **None of the three set, and the cap and the range by the flags** (TRIED on both). The saves of the trunk and of this are the same file but for the build's name and the sail's salt.
- **Older saves** (TRIED on both). Saves of 10afb4b7 and of the trunk, with none set and with a cap and a range, opened with and without their checkpoints, plain and under a cap of none, and played on: the two trees print the same lines, all of them. An old game with a cap, its checkpoint gone, still parts and is told so, as on the trunk.
- A save of 1f59b4e3 with `always` in its scenario record opens here with it.

## SHOULD

1. **444's test cannot see the case it names last** (TRIED; `tests/test_harbour.py`, `test_fault_444_…`, its last three lines). It says a save opened under others has "hers from there on, and what it was begun with before it", but asks only for the three numbers at the end. I planted the old way in a copy (`lay_the_starts_crewed` writing `world.crewed_settings` and no input): in five of my games the replays then gave the new numbers from the first tick, and other logs. This test passed, and so did all of `tests/test_set_from_outside.py`. **Least mend:** after "played-on", ask that the game's one `crewed_settings` input is at the tick the save was opened at, which the planted fault fails.

## FOR LATER

- A save opened with one of the three given loses the other two it was played with: begun at `always`, opened with a cap of two alone, it is by the cap again (TRIED). The trunk does the same with the cap and the range, and the form's hints do not say otherwise; there are now three to lose instead of two.

## Not under reading

The forms' lines in `client/` are the ones I passed, letter for letter (READ).

## Tests run

`tests/test_harbour.py` and `tests/test_settings.py` whole, slow ones in, two workers: all passed. `tests/test_set_from_outside.py` whole: passed.

## Not checked

Windows; a real model at a station; `--until` with a change of the three after that tick. The push check of 6dadf3c8 was still running when I looked.

The probes are in `reader/probes/p35`; `p31/silent.py` again for verdict 33's cases.
