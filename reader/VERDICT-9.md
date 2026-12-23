# The reader's ninth verdict: 68eac624, d0fd96b8 and 62410851

- **68eac624 (the seventh reading's shoulds): PASS.** No must, no should.
- **d0fd96b8 (the second door's effort): PASS.** No must, one should (a test).
- **62410851 (the answer to the eighth): PASS WITH FINDINGS, one must.** All four things the lead holds as musts are met. The queue that meets the second brings a new fault: a `stand_down` that was *not run* can be answered "The result of stand_down is ready", with nothing to say it was not run.

**Still not shown by anything here: that the real program hands its model a part of 24,000 characters whole.** No real program was started.

## 62410851

### The four held as musts: met, each by trying it

| | What I tried | What came |
|---|---|---|
| M1 | the two named tests, in their whole files, fast and slow | passed |
| M2 | through the protocol at the real length: `get_brief`, the grammar and the catalogue, all sent together | 2, 5 and 9 parts, one result after another; the two pages compared with a direct call, the same; nothing lost |
| S1 | `hand_over` at the captain's station, taken and refused, mid-brief (the builder's test, which I read and ran) | the parts are kept; the order after it is not run; the brief comes whole |
| S2 | a first call to an unlisted name, then another | part 1 of 2, then part 2; the token in an unlisted name still leaves at once |

My eighth's S2 (the promise "taken at once") is met by no longer promising it. My S4 has its three tests.

### MUST

**M1. A `stand_down` that was not run is answered as if it were.** OBSERVED at the real length. An officer in the convoy stood by, asked for the catalogue whole, and a long turn opened before the next part. `stand_down` was sent. The answer, all of it:

> The result of stand_down is ready and is kept whole, in 4 parts: the result of library is still being read (8 of its parts to come), and its parts come first. ...

The station was not released. The words that say so ("Your call to stand_down was not run: this turn opened after your last result") are inside the kept result, eight parts away. A model may well take the answer for its leaving and stop calling, with the station still in its name. `hand_over` takes the same road (INFERRED). At 95073bde the same call was answered with those words first.

It needs a turn longer than 24,000 characters. This one opened after 1,200 seconds of play. `opt_out` and the token are not touched: they released the station every time.

Cause: `served` (`freesail/agents/mcp_server.py`) keeps any long result behind the page. Least mend: put a way out's own long result in front of the page and not behind it. And a test.

### SHOULD

**S1. The urgent line is not said where the next part is the last.** OBSERVED. `next_part` says it only `if urgent and self._parts`, and by then the last part has been taken off. A captain's brief in the bare game is two parts, so an urgent line that came after part 1 was not said on part 2, which ends "calls are run again". The next call, an order, was run, and the line came after it. So the lead's ruling holds for long pages and not for a short brief. Least mend: say it on the last part too, without the sentence on leaving the page.

**S2. An urgent wake can be kept behind a page.** OBSERVED at the real length. A `stand_by` was held; the catalogue was asked for beside it; an urgent line woke the station; the wake was longer than one part. The `stand_by` was answered "ready and is kept whole", and the urgent line was said after ten more parts. The bridge counts the kept turn as shown. Least mend: with M1's, put any result that brings a turn in front; or say its urgent lines in the "kept" answer.

**S3. `read_log` after an urgent line drops a brief half read, and orders are then run on it.** OBSERVED: a captain's brief of three parts; urgent after part 1; `read_log` at part 2; part 3 never read; `submit_order` run. The model is told the parts are dropped, so this is not false; but it is what S1 of my eighth was held as a must to prevent. It drops as well any result kept behind the page, which its call was told is not lost (OBSERVED). Least mend: run `read_log` and keep the parts.

**S4. Two clauses of the urgent line are not always so.** OBSERVED.
- "that call is run": where the line opened a turn, `read_log` was answered "Your call to read_log was not run", and brought the turn.
- "the turn this opened": where the brief's own turn is open, no turn was opened; the line was added to that one.

**S5. Copies no test caught.** `read_log` leaving a page with no urgent line said, so that a brief could be dropped by one ordinary call; the count of parts still to come wrong by one; the third of three results served before the second.

### MAY

- **A part can pass 24,000 characters.** Eight urgent lines of about a hundred characters made one of 24,487. It is under both of the program's limits as the report gives them for plain letters, but it is over the bridge's own. Counting the urgent line in the room would do.
- **Each part now asks the game first, on the thread that serves every call.** With a game that took 3 seconds to answer, an `opt_out` sent beside a part waited those 3 seconds. The other calls run on a worker thread.

### What the builder asked by name

**The three new served lines.** *A result kept behind another*: plain and true, but for M1 and S2. *The last part that says another follows*: plain and true. *The urgent line*: its first half is good, the log's own words and then the next part whole; its second half is S4. *The changed last line* of every part but the last is true: "answered as at any time" promises no more than happens.

**The tests that lower the length to 6,000.** They prove what does not hang on the length: that no part is lost, that results do not mix, and that the urgent line comes once. I ran the side-by-side case at 24,000 and it held. Two things they cannot show, because they are about the real figures: a part passing the limit (the first MAY), and a brief of two parts, where the next part is the last (S1; the test's page has four or more).

## d0fd96b8

**The command line, as the stand-in saw it.** Nothing chosen: `--effort=medium` (my own trial). Each of the five levels goes as one item, and `unset` puts nothing (the builder's tests, which I read and ran). Ten other values I sent (the sixth word, `auto`, a second switch, a new line, a null byte, a number, a list, a wide letter, and others) were each refused in words with nothing started.

**No real program is started by any test.** What stands in is a small Python script the test writes in its own temporary folder, set as the door's program. It writes down its arguments and environment, prints a report made up by the test, and ends.

**Nothing of a credential is handled.** The commit touches no sign-in code. The program's own variable for the effort, set in the harbour's environment, did not reach the stand-in.

**The pane says only what was asked.** Its line is the first in the pane, names the level asked, and says the harbour cannot check it. `unset` says nothing was asked. No line says an effort is in force.

**The page,** in a browser: the setting shows `medium`; `High` is kept as `high`; empty is `medium`; `two words` did not become a setting; the start form sends its own word; no page error. A settings file with no effort in it reads as `medium`.

**SHOULD.** No test asks that `--effort` is on the door's list of its own switches (`OWN_SWITCHES`, `claude_cli.py`). With it taken out, all passed. The report leans on it: it is how an owner would learn that their program refuses the switch.

**MAY.** As at the first door, the word chosen for one session stays in its field after a refused start.

## 68eac624

- **A yes the game's rule refuses** is now given the rule's words above "for the reason given above". OBSERVED.
- **The owner's window with the clock stopped** says "yes. No station is taken in this game now." OBSERVED.
- **The own-lines sentence** says "ordered". Instructions are 1,493 and 1,457 bytes, under 2,048.
- **The wake between parts** is held by a test that fails if a part takes the turn; my own trials in the eighth reading agree.
- No consent word moved.

**MAY.** Where the *rule* refuses the yes, the owner's window still says "The station follows." and, in its next line, why it does not. OBSERVED.

## What ran

Python 3.13, stand-ins only; the mark mine leave if ever started was never written. All fast and slow.
- 62410851: `test_mcp_server`, `test_token_doors`, `test_pictures`: 165 passed. `test_sail_keys_doors`, `test_claude_door`, `test_outside_door`, `test_settings`, `test_harbour`, `test_agent_api`, `test_clock_fault`, `test_consent`: 454 passed.
- 68eac624: `test_token_doors`, `test_mcp_server`: 155 passed.
- d0fd96b8: `test_claude_door`, `test_outside_door`, `test_settings`: 220 passed.
- Seven faults planted, three caught: parts kept after a release; the pane naming a level not asked; the pane silent for `unset`. The four not caught are S5 above and the should of d0fd96b8. The copies were run against the new tests of their own file only.

## Not checked

The real program of any maker, and so whether it takes `--effort`, in this form, in this kind of session, and what it does with a level its model has not. What its documentation says: I took the builder's figures. Any real model. The whole suite. Windows. The lead's stage.
