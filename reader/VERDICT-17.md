# The reader's seventeenth verdict: the outside door's stack of four above 0454875c

The first three commits were read and run on the stage 429ad4af, the fourth on 9ba2a13a, which differs from it only by that commit and the lead's records. OBSERVED unless I say READ or INFERRED. No real agent program was started, and no model called.

| | verdict | |
|---|---|---|
| 60dc9731, the order of arrival | **PASS** | both my musts are mended |
| 2026882f, the page's two shoulds | **PASS** | both seen done in a browser |
| b740c0ee, no key or token in the suite | **PASS** | |
| ac5d20f5, the mended test (fault 311) | **PASS WITH FINDINGS** | one should, two mays |

**No must.** The should: the same race stands in one more test, `tests/test_claude_door.py:1359`.

No consent file is touched (`docs/agents/consent/`, `docs/agents/ConsentBrief.md`).

## 60dc9731

**M1, a way out beside a part, is mended.** My own case again, through the protocol, the way out sent 0.3 s after the call for a part:

| the game takes | way out | at 0454875c | here |
|---|---|---|---|
| 3 s | `opt_out` | 2.8 s | **0.3 s** |
| 3 s | the token, in an argument or a tool's name | 2.8 s | **0.1 s** |
| 3 s | `stand_down` | 5.8 s | **0.1 s** |
| 9 s | `opt_out` | 5.1 s | **0.1 s** |

(The middle column is from my fifteenth.)

**M2, the two uncaught plants, now have their test.** Both are caught, by a lock of the test's own.

**The `finally`:** a read beside a held call that fails with an unexpected error no longer blocks the line. The order after it was answered.

**Is anything of the door's promise changed unsaid?** I found nothing.
- *A way out no longer waits at the gate.* So could it now overtake an order sent just before it in the same batch? I sent an order, or a word, and then `opt_out`, `stand_down` or `hand_over`, together, 12 times each, at three builds. The way out nearly always went first at 47dc0cea and 0454875c, and it does here. Nothing is lost that was kept before.
- *A call for a part gives its number up at once.* With one part left I sent a read and three orders together, 188 times. No order ran before the part was read, but for one case (may 1).

### MAY
1. **Once in 188 tries the last of the orders sent together with the read of the last part was run.** It happened once in 45 at 0454875c too, so this stack did not bring it. I did not catch it with the events recorded. INFERRED: that call reached the bridge after the part had been answered, and the bridge cannot tell it from one sent after reading.
2. Each half of M1's mend is enough alone, so the test fails only with both taken out. The builder says so.

## 2026882f, in a browser

**The row and its door.** I gave the page's state a running door at the officer's station, under each name (the state changed on its way to the page; no session started):

| the door's station | the officer's row |
|---|---|
| none | "the game's own", its start button on |
| "officer" | "a door is asking (Claude Code through MCP)", button off |
| "officer of the watch" | the same: **mended** |
| "master" | "the game's own", button on |

**The words on a desktop client's file**, with show and then write pressed:

| the file is named by | the page says, after writing |
|---|---|
| the variable | not where the client keeps its file; the client does not read it; starting it again will not bring the stations in |
| the settings' place | not where it is kept unless you have moved it; if it is your client's file, quit and start it again; if not, the client does not read it |
| nothing, or the variable naming the client's own file | quit the client fully and start it again |

All true. The client's own file was untouched in the first two. No page errors.

## b740c0ee

The five names are gone before collection, and the test holds the list against the door's own. The doors' tests pass as before. READ: the tests that need such a name set it themselves, so nothing is given up.

## ac5d20f5, the mended test

**(a) Nothing is given up.** Planted in copies:

| planted | |
|---|---|
| the stop never made | fails, as it should |
| the stop made twice | fails, as it should |
| a further tending stops it again | fails, as it should |
| the stop made 2 s late | passes, as it should |
| a second stop, half a second after the first | **passes: missed** (may 3) |

**(b) The threads.**
- *Held a minute for nothing?* Only if some unrelated long-lived thread began in the few thousandths of a second between the two looks. I did not see it: the test took 14 to 19 s every time, and its bound is on each thread.
- *A second stop missed?* A thread that starts and ends between the looks is no trouble, since its stop is already on the list. A second stop on a thread begun before the first look is missed: that is the plant above.

**(c) The same shape elsewhere.** I made a copy in which every stop the harbour makes on a thread of its own comes 2 s late, and ran `test_outside_door`, `test_harbour`, `test_mcp_server` and `test_claude_door` on it.

### SHOULD
**S1. One more test has the race.** `tests/test_claude_door.py:1359`, in `test_a_session_once_refused_is_never_admitted_by_a_later_report`, asks `asked.is_set()` on the line after reading the output. The stop is asked for on a thread begun at the refusal (`harbour.py:796`). With that thread late it fails; as it is, it passes. The builder's search did not name this file. Least mend: `asked.wait(LINE_WAIT_S)`, as the next test already does.

### MAY
3. To catch a second stop from the same tending, take the first look at the threads before the seat is given up, and not after the first stop.
4. **The road not traced, a new game taken up** (`_taken_up`, `harbour.py:1133`): no test in the four files reaches that stop, so none races it, and none tests it. The tests that go to a new game end the old one first, and that waits for its stops (READ).

### Seen beside it, not of this stack
- `test_harbour.py:2366` asks for the ship's name as soon as the page says "connected". The name comes with the next message. It failed four times in my late copy and passed twice there; it passed every time on the stage. The late stops play no part in it (none was made during it), so it is a race of its own. Least mend: wait for the name.
- In `test_mcp_server` and `test_outside_door` a late stop can outlive its test and run during a later one. It cost one warning and no failure.

## Planted faults in the first three commits

Ten planted. Eight caught; the other two are M1's two halves, each alone, as said.

| planted | |
|---|---|
| a way out waits at the gate; a part keeps its number: both | caught, all three cases |
| either one alone | not caught (the other half is enough) |
| the line not left when a read beside fails | caught |
| a later call takes the free bridge | caught |
| the lock chooses who is next | caught |
| a cut order that was not run headed "it was run" | caught |
| the row's door looked for by the whole name | caught |
| the settings' place not told to the page | caught |
| the keys left in the suite's environment | caught |

## Tests run

- On 9ba2a13a: `test_mcp_server`, `test_harbour`, `test_settings`, `test_outside_door`, 342 passed. `test_claude_door`, 105 passed.
- In the copy with late stops: 259 passed and 1 failed (the ship's name, above); `test_claude_door`, 104 passed and 1 failed (S1).

All on Python 3.13.

## Not checked

- Python 3.11, the game's own: my environment for these tests is 3.13. The new test forces the order with its own lock, so it should not depend on it (INFERRED).
- Windows and macOS; a real desktop client; a real session of any agent program.
- The two merges the trunk has gained since, and the whole suite.
