# Verdict 36: a save opened with one of the three keeps the other two (6c70d597)

The delta 6dadf3c8 to 6c70d597, one commit: `crews.set_crewed` and two tests. Python 3.11.18, Linux.

**PASS for 6c70d597.** No must, no should. One line for later.

- **467 is closed** (TRIED). My game of verdict 35, begun at `always` and opened with a cap of two alone, is now at two, four miles, `always`, and the far ship stays awake. By the checkpoint, the orders and the acts it is as played.
- **My plant now fails 444's test** (TRIED): the numbers set and no input made, it stops at the new line, no input where one at tick 120 is asked.
- **The nine games of verdict 35** (TRIED): all twenty-seven loads as played, as before.
- **Older saves** (TRIED on this and on 6dadf3c8): seven saves of 10afb4b7, the trunk and 1f59b4e3, with and without their checkpoints, each opened plain and with each of the three given alone, then played on and replayed by the acts. Where the save has none of the three, both trees print the same lines. The only lines that differ are of saves begun under a cap and a range, and there the other number is now kept, as it should be. For the cap alone and for nothing given, 6dadf3c8 printed what the trunk prints (verdict 35); the range alone I did not run on the trunk again.

## FOR LATER

- The start form's hints say of an empty box "your settings' number if they have one, else what the scenario says, else three". Of a save opened, empty now keeps the save's own number (READ, with the games above). It was so already where nothing at all was given.

Tests run: `tests/test_harbour.py`, `tests/test_settings.py` and `tests/test_set_from_outside.py` whole, slow ones in, two workers: all passed. Not checked: Windows; `--until` with a later change. The push check was queued when I looked.
