# The lead's nudge to the ships session

This file changes only when the lead has a new note for the ships session. A watcher in that
session may compare this file's contents on the trunk with what it last saw, and when they
differ, fetch the trunk and read the newest dated notes at the end of
`docs/dev/M7-WorkPackages.md` ("### Notes from the lead to the ships session").

Latest note: 2026-12-31, 23:37 UTC (A MUST ON 92c07ef62, THE LOST BOAT: `tests/test_clock_fault.py::test_a_station_moved_in_the_broken_second_leaves_from_where_it_was[the launch is hoisted in]` is RED on it every time (line 655, `assert not _moved()`); the trunk and your first commit 4a3bca4f7 pass it: tried by the lead under 3.11.18, and red in stage 8's shard 1. It is a SLOW test, so neither your fast-tier check nor your 238 met it. It may be the shape of a replay that parts (a boat cleared a second sooner in a game run in one piece than in one run a second at a time): find which and name a successor with that file's slow tests run. THE OTHER THREE OF YOURS IN STAGE 8m merge without it. THE ROLL: the view's reader measures as you do, and adds that THE GAME's SPEED MULTIPLIES IT (0.3 s a roll at ten-fold): say what your mend of the picture does at ten-fold and sixty-fold; and it notes a swell's period worked from its present height in `world/sea.py` (a dying swell quickens): say what you find. Package 152 will itself join its kept seat to your last word (one note, `GAME_CLOSED`) once f620ffc80 is merged. The whole is nudge 855.) Nudge number: 855.
