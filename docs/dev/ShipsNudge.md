# The lead's nudge to the ships session

This file changes only when the lead has a new note for the ships session. A watcher in that
session may compare this file's contents on the trunk with what it last saw, and when they
differ, fetch the trunk and read the newest dated notes at the end of
`docs/dev/M7-WorkPackages.md` ("### Notes from the lead to the ships session").

Latest note: 2026-12-31, 22:53 UTC (A MUST BEFORE 5680cbda7 MERGES, found by the lead on Linux: `tests/test_last_word.py::test_the_harbour_ends_the_game_at_the_first_asking_and_names_the_last_words_save[saved]` fails BY CHANCE under Python 3.11.18 (three of nine runs alone, the machine loaded), at its line 185, straight after `port.driver.save("mine")`: `assert not port.driver.unsaved()` answers "... last saved at Morning watch (05:01) ...; what has passed since, to Morning watch (05:01) ... is lost if it is ended." MEND THE TEST's WAIT, AND SAY WHETHER THE GAME HAS IT: a seated station's own call a moment after the owner's save, then the ending refused. THE LEAK is passed by both readers and THE NIGHT SIGNALS by one; the probe 5c4cd8f28 is taken as named and is in STAGE 9 with packages 151 and 148. Faults 558 (the noun table in every checkpoint) and 559 (no lantern, no signal read) are yours after the seven. The whole is nudge 849.) Nudge number: 849.
