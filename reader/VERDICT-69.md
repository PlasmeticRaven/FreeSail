PASS for `52b1313b189ee8743b134a8dc3386043a3a97eda` (package 148: carried faults 580 and 596). No must. ONE SHOULD: one reading of a save is not marked.

First reader, 1 January 2027: cdcbe402e, 37e54552b and 6f6d881ea. Scripts and the tried mend: `reader/hours-69/`. No session of any maker was started.

## The hours over a load

| How the save is read | Marked | An hour on, with nobody at the station |
|---|---|---|
| `start_world`, the checkpoint | once | 0.2 of 1 hours, as it was |
| `start_world`, the checkpoint gone (a replay) | once | the same |
| `start_world` with `--until` an earlier second | once, at that second | 0.1, as it was then |
| the harbour and the browser's server | by `start_world`: read in the code | not played by me |
| **the console's own `replay FILE`** | **no** | **the seat is spent and its station stood down** |

- **Read four times over,** saved at once in the second of the load, twenty minutes on, and after a session has taken the station: one mark stands for as long as nobody has come; a session's ten minutes are counted, and nothing else; each save replays by both roads to the play's log, seats and hours.
- **Taken again in the second of the load:** nothing lost or gained. **Stood down by the captain, or given up by the director, while marked:** as any seat.
- **A voice's seat of hours** (a person's, not a station's): marked and kept the same.
- **`seat again:` of a marked seat behind the API door** is refused in the words the game had: the harbour starts that door itself.

## SHOULD. `replay FILE` at the console plays on, and does not mark

`start_world` is the one reading of `--load`, and not the one reading of a save to be played on: the console's `replay FILE` takes the game up, and the clock goes on in it. There the fault is as it was: the hours run with nobody there, and at the hour "the director's budget of 1 hours is spent" stands the station down (`hours2.py`). The trunk does the same. **Least mend, tried** (`replay-mend.diff`, three lines in `Console._replay`): the hours stand; `test_console.py` and the package's file pass. It is rare: a director's seat of hours and the console's replay together.

## The sentence for the owner: an older copy and its saves

Tried with a real older copy, the trunk at `24bb47386`, each save with its checkpoint and without (`older.py`):

| The save | The older copy |
|---|---|
| a seat of hours, the game never read from a save | opens it |
| a seat of hours with its station held, the game READ FROM A SAVE and saved again, even in the same second | **refuses it in words** |
| the same game later, the seat long given up | **refuses it in words** |
| a seat of samples, read and saved again | opens it |
| a seat of hours, its station let go before the save was read | opens it |
| a seat of hours that no session had joined | opens it |

So the builder's case is the only one of these two faults, **with one thing to add: it is for good.** Once such a game has been read and saved, every later save of it is refused by an older copy, whether the seat is there still or not. The save it was read from opens there as before.

And the line these stand on has others of its own: a build of the trunk refuses too a save in which a seat was started again (`seat_again`), a spent seat was ended by the desk (`seat_spent`), or a director's order waited for a last word (`after_last_word`). Said from the list of kinds in the code; I did not open those with the older copy.

## 596

"Half hours", "0 hours", "0 samples" and "no samples" are refused in the sentence the game had; "one", "an" and "2" are taken. "Half an hour", "1.5 hours" and "one and a half hours" are refused by the form of the order, as before. A game played on the older copy in which "half hours" was taken replays here by both roads to its own log and seats.

## WHAT RAN

Two workers, a time and a memory limit, `--slow` set: `test_seat_hours_over_a_load.py`, `test_seat_again.py`, `test_director_limits.py`, `test_console.py`, `test_agent_api.py`: 138 passed.

## NOT CHECKED

The whole suite; plants (the builder's eight are not run by me); the harbour's page and a browser; another ship's captain with a seat of hours; the joins above and below it.
