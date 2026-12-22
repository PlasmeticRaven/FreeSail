PASS WITH FINDINGS. **I see no reason not to try one real seat on this line.** No must.

**Point 8, the way out sent beside a held call: the bridge did not lose or double one in anything I tried. The two failures were the tests' own clock, and I have made them happen. It does not change the verdict.** It is answered next, since the lead asked for it first.

Fourth reading: the stage `04cd04ff`, the seven commits `eb5142c6..4109b810`. **No command-line agent program of any maker was started.** Stand-ins named `claude` and `codex` were first on the path and in the home folder, and their mark was never written. Windows was read and not run. Line numbers are the stage's.

## 8. A way out sent beside a held call

**What failed, and why.** Each of the two tests holds the `stand_by` at a barrier of 20 seconds (`tests/test_mcp_server.py:1703`), and *inside* that time it sails the ship a whole glass, sends the way out and has the game saved. Alone, such a test takes six to ten seconds here. On a loaded machine it passes twenty. The held call then gives up inside the test ("the test never let the held poll go"), and the test fails.

| Barrier | Machine | The two tests' three cases |
|---|---|---|
| 20 s, as written | twelve busy loops beside them, four processors | **all three fail**: "the held call never reached its first poll", `KeyError: 'r'`, "assert (False)" |
| 300 s, nothing else changed | the same load, at the same time | **all three pass**, taking 42 to 62 s |
| 4 s and 1 s | light | the same kinds of failure, in these and their neighbours |

All OBSERVED. The lead's failing lines were not kept, so that these are the same failures is INFERRED: the same two tests, the same kind of load.

**The bridge itself, with no barrier.** A held `stand_by`, the turn opening on one thread and the way out sent on another at a random moment: before the turn, while the game was opening it, just after. The ways out were `opt_out` with and without a reason, and the token in a note and in a `stand_by`. 304 times on a loaded machine:

- released every time, one leaving kept each time, no turn left open;
- 273 times the held call was still held, and it was given the ending;
- 31 times the held call had already returned with its turn before the way out was sent, and the way out was taken as an ordinary call.

An earlier 180 seconds of the same showed no way out lost either; I threw its counts away because my own counter was wrong.

**At once?** Yes, but for the game's own lock. The slowest answer took 3.95 s, while my probe was sailing five minutes of the ship's time in one piece under that lock. No way out waited for the held call.

**The one crossing there can be.** After the held call has looked for the last time and while it writes its answer, a way out can still go past it. I forced that instant. The way out was taken in 0.01 s, with one leaving; the held call then said "Your turn is open", which was by then untrue; the next call of any kind was told that the station is released; a second `opt_out` was told that the leaving is already kept. The model has left and has been told so. The stale line harms nothing, though the bridge could look once more.

**Should: the tests.** They should promise what the bridge promises, and no speed of sailing. *Mend:* sail the glass before the barrier is counted, or stand by for five minutes and not for a glass; let the barrier be several minutes, since it exists only to stop a hang; and have a held call that gives up say so, in place of `KeyError: 'r'`.

**And one thing found beside it, which widens Should 1 below.** `opt_out` with an argument it does not take (`why`) leaves at once when sent beside a held call, and does **not** leave when it is the model's own turn, at a *station* as well as in the consent conversation: "opt_out does not take why; it takes reason, final." (OBSERVED). The model is told, and the next right call leaves; the program also shows the model the tool's proper arguments. So I do not make it a must. But a way out should not turn on an argument's name, and I would mend it next.

## In plain words

- The pane's last lines now come in a fixed order on every road I tried: what was written on the error output, what was left running, then the closing line.
- There is one exception. If a program steps out of the session on purpose and keeps the error output open, that one line comes late. The account of what was left still comes in its place.
- On every road by which a session can end, everything the door could see was gone afterwards, and the pane said so truly.
- Nothing that used to be refused is now let in. I put 22,400 made reports through the old rules and the new, and they agreed on every one.
- A model that calls the answer tool wrongly is no longer told it said nothing. That is right. It may be asked up to four more times, though, and the words do not name the plain way out it has at this door.

## Must

None.

## Should (none holds up the real seat)

1. **`opt_out` with a wrong argument does not leave.** `freesail/agents/consent.py`, the settling of a turn; the refusal is from `freesail/agents/tools.py:2121`. OBSERVED: `opt_out` with `why: "no"` was answered "opt_out does not take why; it takes reason, final.", and the conversation stayed open. The second, right call left. This is older than these commits, and the model can call again at once. But the same call sent out of turn *does* leave (`leaving_in` asks only for the tool's name), and a withdrawal should not hang on an argument's name. The same is so at a station, in the model's own turn (point 8). *Mend:* a call named `opt_out` leaves, whatever its arguments.
2. **`CONSENT_CALL_NO_ANSWER` (`consent.py:197`) should name the tool that leaves.** It says "or leave with the token". At this door the tools are `answer` and `opt_out`, so say "or leave, with opt_out where you have it or with the token". The reminder has the same gap.
3. **Asked too often.** Three of these, then the reminder: a model that only ever miscalls is put the question four more times before silence is recorded (OBSERVED: the fifth wrong call closed it). Before, it was once. One such sentence and then the reminder would tell the truth and ask less. Your judgement; I would take one, or two at the most.

## May

- `consent.py:1240`'s comment says this road also serves "a tool that is not the answer's". It does not: after an unknown tool the turn stays open, and the model is told only which tools there are (OBSERVED six times running, with no limit). That is older than these commits.
- The error output is kept whole in memory until the session ends (`harbour.py`, `_read_errors`). A program that writes there for hours would grow the harbour. Keep the count, the length and the switches named.
- With the limit at 5,000,000, a line of fewer characters with no end is not noticed (OBSERVED with 2,000,000). It is a fair price for the pictures.
- Tests: three planted faults are caught by nothing (below).
- `Harness.md`, 19d, last list: "claims nothing. the door ends only": a capital is missing.
- After the real seat, "This project has not run the program" (`client/harbour.html:436`, and 19d) will need its new words.

## 1 and 6. The order, and what is left running

A stand-in with a child that ignores the ask to stop, ended by each road. "Told" is the error output's line. All OBSERVED, on Linux.

| Road | Closed after | The pane's end | Left running |
|---|---|---|---|
| the harbour's stop | 1.7 s | told, account, closing | none |
| the stop, the program deaf to it | 9.2 s | the same | none |
| a refusal | 3.8 s | refused, told, account, closing | none |
| a refusal, the program deaf | 10.0 s | the same | none |
| the program ends of itself (as when the model leaves) | 4.0 s | told, account, closing | none |
| a crash | 4.1 s | the same | none |
| closes its output and runs on | 5.8 s | refused, told, account, closing | none |
| the harbour's own closing | within it | told, account, closing | none |
| its child holds both outputs open | 4.1 s | the same | none |
| an **escaped** child holds both, stop | 6.0 s | account, closing, *told late* | the escaped one |
| an escaped child holds the error output only, stop | 6.0 s | the same | the escaped one |
| an escaped child holds both, the page looking | 10.5 s | the same | the escaped one |

"Escaped" is a child that made a session of its own. The account then says "none of it is left running. (A program that left the group of itself is not seen.)", which is true as worded.

**The real server** (`py -m freesail`'s own process) with a stand-in seated through the game's real bridge: ended by Ctrl-C, by a terminate and by a hang-up in about three seconds each, with nothing left. Killed outright, nothing was left either, but only because my stand-in dies when its pipes break. That is no promise for the real program on Linux. On Windows the job is meant to see to it.

**Can the join wait too long, or for ever?** No. Each wait has a limit: the errors six seconds, the waiter ten. The waiter's own work has a limit of about four seconds once the program has gone. **Can the two wait on one another?** No. The reader waits for the waiter; the waiter never waits for the reader, and the reader holds no lock while it waits (read). If something still holds a pipe, the stop closes after its own six seconds, or the page's look after ten, and in both the account is already written. **The first door** has no watch and leaves `_read` by its old road before any of this, so nothing changed for it (read; its 59 tests pass).

## 2. The words

Each of the five places is now true, on the page, in the pane and in `Harness.md`: the settings' note, "started ... and asked to leave out", "By their names", the Windows account with what it cannot see, and the four possible causes with none called likeliest. The page now says that nothing the door checks stands behind an add-on, in plain words. The kind of place is told and never the place (its test, and a planted copy). I found no sentence left that claims more than the door knows.

## 3. `e8cf9f6c`

The change to the test is right: the child now ignores the ask, so it is surely there when the grace runs out. Where a child goes of itself, "none of it is left running" is asked of the system at that moment and is true of the group; one that left the group is covered by the words in brackets. **Planted:** a child that survives the stop, caught; the same with the account also lying, caught. **Not caught:** the account alone made to say "none" while the ending works, since nothing in a test can be made that will not end. `group_account` and `job_account` are tested by themselves, and only the line that joins them to the door is not. It is one line, and I read it as right.

## 4. The error output's line

The builder's claim holds. On every road above it came before the closing line, except where something held the error output open past six seconds. A copy with that wait taken out is **not** caught by the door's file here, as the builder's report says of one copy.

## 5. `cd00baa0`

*The line:* how many lines, how many characters, and which of the door's own switches. Nothing else of the text is in it. OBSERVED with a name, a folder and a key's shape written there: none reached the pane. The text goes to no log and no save (read), and a copy that shows a line is caught.

*The sentence to the model:* true in every case I could make it come: a wrong argument's name, and a blank answer. It is not sent when the model wrote words (they go to the owner), when it was silent (the reminder), or when it left. The token in any argument of any call ends the conversation at once, this road included, and so does `opt_out` after three miscalls (both OBSERVED). It does not lean toward a yes: it is the first question's own words, and a no after it was recorded as no. What I would change is in Shoulds 1 to 3.

## 7. What a session is admitted for

Untouched. OBSERVED: 22,400 made reports, every mixture of right and wrong model, tools, servers, add-ons, key, mode and servers' errors, put to `eb5142c6`'s watch and to this one. None was judged otherwise, in the admission or in the refusal's words. Six were admitted, and they should be. A shut output, a message with text run into it, and a right report after the owner's stop are refused as before.

## Copies I planted

| Planted | Caught |
|---|---|
| a child that survives the stop | yes |
| the same, and the account says none is left | yes |
| only the account says none is left | **no** |
| the closing line not waiting for the account | yes |
| the closing line not waiting for the error output | **no** |
| a line of the error output shown | yes |
| miscalls without end | yes (`test_agent_api.py`) |
| a job that will not say, counted as none | yes |
| an add-on's place shown | yes |
| the reader started before the waiter | **no** (an instant's race) |

## The runs, `--slow`

`test_claude_door.py` 87 passed, `test_outside_door.py` 59, `test_agent_api.py` 47, `test_consent.py` 32. The mark was not written.

## Not checked

- Any real program, and what it does at each of these roads.
- Windows: the job, `terminate`, the launcher that showed the fault on the owner's machine. I did not reproduce that fault; I read its cause and the mend, and both hold together.
- The whole of `test_mcp_server.py` on this stage: I ran its 21 tests of ways out, withdrawals and handing over (all passed, alone on the machine), and those of point 8 many times more. The rest of the suite. Python 3.11; mine was 3.13.

**At the real seat, watch:** that the name on the model's messages is, letter for letter, the one in the first report; what kinds of place the report gives for the built-in parts; and that the pane ends with the account and then the closing line. If anything looks wrong, press stop first and read afterwards.
