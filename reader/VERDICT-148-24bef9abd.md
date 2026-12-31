# 24bef9abd: the first command-line door's seats turned on from its card

*Player-reader B, 31 December 2026, from 22:57 UTC. Linux, Python 3.11.18. Everything behind the tests' own stand-ins; no program and no model of any maker was started.*

## Verdict: PASS

**What ran:** `test_director_door.py`, `test_outside_door.py` and `test_settings.py` whole, none failed. A probe of my own (`reader/play/probe_switch.py`, run from `tests/`) with a director truly seated through the game's door, where the hash's own test puts a list in the place of the director's ear.

## 1. The two changed tests

- **Truth 7-982, the refusal.** Still protected. The refusal begins with the old words whole, and the test now also asks that "codex" is nowhere in it, which the old one held only by equality. The rest of that test is untouched. The new words are held to the constant they come from; their content is asked in `test_director_door.py`.
- **The settings' kept keys.** Still protected: it is an equality over the whole of what is kept, with the one new field, off.

## 2. The switch, played

| Asked | Seen |
|---|---|
| Nothing set | off |
| The tick alone | on, read at once |
| Ticked off again | off |
| The variable alone | on |
| Tick turned off with the variable on | still on, and the director told nothing, rightly |
| In the file: `'true'` in quotes, `1`, `[true]`, `null`, or the line gone | off |
| In the file: bare `yes`, `on`, `True` | on: YAML's own true |
| The page sends `"yes"` | refused, 400, in words |
| Turned with no director seated | nothing told, nothing fails |
| Settings kept, nothing turned | nothing told |
| Turned on; kept again | one notice, not two |
| At the director's next turn | the notice is in its turn once, and not in the one after |
| The second door ticked, its program not found | nothing told |
| The game's log | no line of it |

## 3. The words, whole

The refusal:

> the owner has not enabled seats through a command-line agent here (the owner's to turn on: the tick box on that door's card in the harbour's settings, which is read at once; or the server's own variable for it, which is read only when the server is started)

The notice, on:

> The owner has turned on your seats through its first command-line agent: add 'via codex' to a seat order, after the budget and before any 'within'. The same grant and the same budgets apply, and such a seat costs the owner too.

The notice, off:

> The owner has turned off your seats through its first command-line agent: a seat asked 'via codex' is refused until they are on again. Seats already held are as they were.

The refusal names no maker. The notice names none but in the form `via codex`, which is the word the director must type and is in its brief already where the door is on. Truth 7-982 is of the seat's form, the refusals and the log, and none of them has it.

## Plants

| Breakage | Caught |
|---|---|
| The tick not read | yes, 7 tests |
| The director not told | yes, 1 test |

## Edges

- "through **its** first command-line agent": the owner's or the harbour's, it is not said.
- By reading: with the box ticked before, the owner setting the program's path is told as "has turned on your seats"; and the notice does not look whether the scenario grants any seat.
- The notice does not say what the brief does, that this door takes only a model whose consent is on record already.

## Not done

Windows; a browser on the settings page (the card was read, not clicked); the fast tier whole.
