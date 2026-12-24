# Verdict: ac5d20f5 (carried fault 311, the stop of a gone seat's door), second reader

**PASS WITH FINDINGS. No must, no should; two mays.**

Read on stage `wt148v`, head 60fa60a0, tree 7c8e9e58, unchanged at the end. Plants and runs in my own copy, `rd8`.
The test: `tests/test_harbour.py::test_the_harbour_starts_a_seats_door_as_the_directors_and_stops_it_when_the_seat_goes`.

## a. Is anything given up? No; more is held than before (observed)

All plants are in `freesail/ui/harbour.py`, at the harbour's own call, not in the stand-in door.

| Plant | Test before the mend | Mended test |
|---|---|---|
| none | 2 of 2 pass | 11 of 11 pass |
| the stop made 0.3 s late | 2 of 2 FAIL, `[] == ['d1']`, the cloud's words | 3 of 3 pass |
| the stop made 5 s late | not run | 3 of 3 pass |
| the stop never made | not run (by reading: its one look finds `[]`) | 1 of 1 fails, "the seat went and its door was never stopped", after the 60 s bound |
| a further tending stops the door again | **2 of 2 pass: not caught** | **3 of 3 fail**, `['d1', 'd1'] == ['d1']` |
| the same, each stop 1 s late | not run | 3 of 3 fail |
| two stops started at the first tending | 2 of 2 fail | 3 of 3 fail |
| two at the first tending, the second 1 s late | not run (by reading: missed too) | **3 of 3 pass: NOT caught** (May 1) |

## b. The second look

**Can it miss a second stop? Yes, in one shape:** a stop on a thread started before `before` was taken and still
running. The last plant shows it.

**Can the harbour's code take that road? No, by reading.** `tend_seats` takes the seat out of `seat_doors` under the
driver's lock before it starts a stop, each seat has its own door, and one tending starts one thread a door. A later
tending finds no seat to stop for. It would need a new fault in the harbour.

**One thing the commit does not say.** The driver's clock is running in this test (its thread was among those alive),
and it calls `tend_seats` every tenth of a second. So the first or the further tending may be the clock's and not the
test's. In the sound code that is harmless, the lock giving the stop to one of them only. It does mean that the
threads already alive at `before` need not all come from the test's own tending.

**Can the join hold the test up for nothing?** I found no road to it. In the run where I recorded them, no thread at all was
new between the two looks. The long-lived ones (the clock, the test client's two) were alive before and are not joined. By reading,
the only thread a tending starts here is a stop's. Were a long-lived one ever started there, the cost is one bound of 60 s,
and the test then goes on to its look.

Ten runs of the test, unplanted, one at a time, load about 3.2 to 3.7: **10 passed**. Call times in seconds:
12.2, 12.2, 11.1, 11.2, 11.6, 12.3, 12.4, 11.8, 11.2, 11.3.

## c. The same shape elsewhere: none found (by reading)

**The road not traced, now traced.** `_taken_up` stops on threads only the doors in `_player_codex`: sessions of a
command-line agent that the player started. It runs when a World is replaced. To race, a test must start such a
session, put a new game in place with it still running, and then look. No test does all three:

- `test_outside_door.py`, `test_claude_door.py`, `test_mcp_server.py` are where such sessions are started. Only two tests there put a
  new game in place. The one at line 466 reserves a launch and starts no door. Truth 7-987 (line 817) has a
  director's seat, not a player's session; and its `assert not first.running` follows `end`, which stops doors in line
  and returns after.
- The browser test in `test_harbour.py` (line 2990) starts two sessions, and no new game after them.
- Truth 7-773 and the API-door tests: API doors are never in that set, and `end` and the stop request are both in line.

**The other threads of `freesail/ui/harbour.py`, and who looks after them:**

| Thread | Tests that look | Why no race |
|---|---|---|
| a gone seat's stop (line 2548) | this test; truth 7b-130 | 7b-130 waits for "ended" and its code |
| the same, in `test_outside_door.py` (about 574 and 1179) and `test_mcp_server.py` (482) | assert the station's release, the doors' count or launches | none looks at the stop |
| `off_the_clock` (sign-in asked) | `test_outside_door.py`, `test_mcp_server.py` | set to run in line; truth 7-986 runs it on its own thread and joins it |
| a refused session's stop (line 796) | `test_claude_door.py` | they wait for the process and its reader; the stand-in runs an hour, so only the stop ends it, and `stopped` is set before the kill |
| a session's waiter and readers | `test_claude_door.py`, `test_outside_door.py` | joined, or waited for on a line of the child's |
| `close()` | fixtures | joins its stops |
| the fits read at the start (line 1121) | `test_harbour.py`, line 435 | read to its end first, by the test |

## d. Findings

- MUST: none. SHOULD: none.
- MAY 1. Take `before` ahead of the `unseat:` line, not after the first stop. Then a second stop started at the
  first tending, or by the clock, is waited out as well. Tried in my copy: unplanted passes, the late stop passes, and
  both slow second stops fail (1 run each), the missed plant among them. It costs no time. As it stands, the comment's
  "a second stop, if one were made, is seen" is true only of one started by the further tending or already finished.
- MAY 2. A word in the comment that the driver's clock tends the seats too in this test would help the next reader.

## What ran, and what was not checked

- `python3 -m pytest -p no:cacheprovider -o addopts= --tb=short --durations=3 --durations-min=0` on the one test: 42 runs.
  Mended, unplanted: 11 (10 timed, 1 recording the threads), all exit 0. Mended, planted: 19. Before the mend: 8. With May 1's cure: 4.
- All the runs were made on 23 December; on the 24th the stage was found at the same commit and clean.
- Not checked: the rest of the file, the whole suite, Windows, xdist load; no slow machine but for the planted
  delays. Part c is reading throughout. The stage's trunk was not read.

No agent program was started, no real model called, nothing of a key's shape written by me, nothing pushed.
`rd8` was removed at the end with its outputs.
