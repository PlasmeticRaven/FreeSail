# Carried fault 444: what the harbour gives a game is in its save (mended already by carried fault 264)

**What was found**, on 10afb4b7: the crewed cap and range of the start's form, the settings or the flags
were laid on the World alone, and a replay of the game's orders or acts was played at the scenario's own
numbers, or at three ships within four miles.

**It was mended before it was found.** Carried fault 264 (299d2e02, on the trunk since 0335b5bf) makes
what a driver sets an INPUT of the game at its place (`crews.set_crewed`), given again by every road of a
load. Its way is the better: it holds for a save opened under OTHER settings and played on, too. A first
mend here (1f59b4e3) wrote the numbers into a new game's scenario record and left that case; at the join
with the trunk it is taken out again, whole, and the choice of carried fault 443 goes by `set_crewed` as
the cap and the range do.

| Game, tried on the joined tip | By the checkpoint | By the orders | By the acts |
|---|---|---|---|
| begun at 6 within 5 miles, always | as played | as played | as played |
| begun with nothing said | as played, and no word of it in the inputs | as played | as played |
| begun with nothing said, opened under 6 within 5, always, and played on | as played | as played | as played |

**What stays of it:** `tests/test_harbour.py::test_fault_444_what_the_start_gives_a_game_is_in_its_save`,
which asks this of the harbour's own start, by a scenario and by a bare ship, for all three.
