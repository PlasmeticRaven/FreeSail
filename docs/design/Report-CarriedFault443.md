# Carried fault 443 (and 259): a ship with someone seated aboard kept in full, chosen in the harbour

**What was wanted.** The owner, 23 December: "the harbour scenario maker should expose the \"always full
detail when stationed\" flag"; and on 26 December the option was looked for in the settings and in the
scenario maker, and was in neither. `crewed: {stationed: always}` (package 84, the owner's decision 3)
was read from a scenario's file alone.

**What is so now.** It is a choice in three places, laid on as the crewed cap and range are: the
settings (`game.crewed.stationed`), the start's form ("more for this game") and the scenario maker
("The sea about her"); and `--crewed-stationed always` on the console and the server. The start's
comes before the settings', and the settings' before the scenario's. What the option does is not
changed.

| Asked | Answer |
|---|---|
| A game already begun, when the settings are changed | Nothing: they are read when a game is started or a save is opened (tried, and a test). A save opened under them HAS them, as it has the cap and the range |
| A settings file of before, without the key | "As the scenario says": as it was |
| A word that is neither | Refused in words, by the settings and by the start |
| The maker | Writes the key only where it is chosen; a scenario read and saved with nothing chosen is the same file, byte for byte |
| The most at once | The cap still counts her: at a cap of N, N ships, and two more whose captains a model holds through a door (`HELD_OVER_CAP`). She takes the place of a ship with nobody seated, never of another who is |

**What it costs the clock** (`game seconds` a second of one core; ships 12 to 26 miles off, each with
a captain seated; the owner's machine, other work running):

| Ships | Kept by the cap | Kept in full however far off |
|---|---|---|
| none | 993 | |
| 4 | 702 | 148 |
| 8 | 588 | 82 |

The form says it: "Four such ships slow the fastest clock to about a fifth."

**Tests.** `tests/test_settings.py` and `tests/test_harbour.py`, `test_fault_443_*`: the setting and
its refusal; the start by the form, by the settings, by the scenario and by a save; the maker's file;
and the three places in the browser, as a player finds them.

**Beside it, and not in this commit:** what the harbour's forms give a new game is not in its save, so
that a replay by the orders or the acts alone is played at the scenario's own numbers. That was so of
the cap and the range before this, and is carried fault 444.
