FAIL, narrowly: the door is well built and its command line, its key and its tests' guard hold, but a session it has already refused can still be admitted and can go on playing for some six seconds, and the pane shows the program's unread lines nearly as they came; each has a small mend.

Read: the stage `62238411` (trunk `7ae86f64` with `e99e8755`), the commits `c63634f2`, `6b34b116`, `e99e8755`. No agent program of any maker was started: every run had stand-ins of both programs' names first on a PATH of my own, and a home folder of my own with another in it, each leaving a mark if started. No mark was ever left.

## In plain words

- The program is started tightly: no tools but the game's, none of the player's own settings, no key handed to it. Nothing goes through a shell.
- The harbour does say "refused" when the program's report is wrong. But if the program then sends a second, correct report before it has stopped, the harbour lets it into the game all the same.
- When a session is refused in mid-game (another model took over), it is told to stop, but the game goes on taking its calls until it has gone: about six seconds with a slow program.
- If the program writes a line the harbour cannot read, that line is put on the screen. E-mail addresses are blanked, but a person's name, an organisation's name and folder names are not.
- The sign-in answer is properly dropped. One word of it can be shown in a refusal, and that word is not checked against a list of known ones.
- No test I ran can reach a real program. Two roads remain open for a test written later.

## MUST

**M1. A refusal is not final: a refused session can be admitted.** *(before the merge)*
`claude_cli.Watch._first_report` and `harbour.Door._watched`. OBSERVED through the harbour: the stand-in's first report held `Bash` and its second was right. The pane said refused; then `admitted` became true, `admit_harbour_mcp` was called, and the refused session's own bridge was given the consent brief. The same happens in the watch when the model speaks before any report and a right report follows. The window is the time the program takes to end.
*Least mend:* set `admitted` only where `self.refusal` is empty, read no line after a refusal, and in `_watched` look at the refusal before the admission. One test with two reports.

**M2. A refused session is still served by the game until its process has gone.** *(before the merge)*
`harbour.Door._watched`. OBSERVED: admitted, in the consent conversation, then a message by another model, from a stand-in slow to end. The game took 20 more calls over 5.8 s after the pane had said "refused"; the session ended at 6.1 s. The Harness page says "No model that was not asked sits at a station".
*Least mend:* an `on_refuse` beside `on_admit` that calls `desk.close_harbour_mcp(launch)` at once, before the stop. It also closes M1's window from the other side.

**M3. The watch fails open.** *(before the merge)*
`claude_cli.Watch.line`, `harbour.Door._read`. OBSERVED: after admission, one JSON line whose `content` was a number raised `TypeError` in the reader's thread. The reader died; the next line, another model's message, was not seen; the session stayed "running" and the game still served it. A deeply nested line does the same (`RecursionError`). Such a line is unlikely, but the door's whole ground is that it does not trust the program's shape. Before admission the same fault is safe: nothing is admitted.
*Least mend:* in `_watched`, any exception from the watch is a refusal ("the program wrote a line the harbour could not read").

**M4. Lines that are not JSON are shown nearly raw.** *(before the owner's first supervised start)*
`claude_cli.Watch.line` and `_plain`. OBSERVED, all shown whole: `Welcome back Jane Doe (Acme Shipping Ltd)`; a path under a person's own folder; `sk-ant-short12345`; a token broken by dots and slashes; `jane.doe@localhost`; and the game's own sentence "It is what was asked: the seat is admitted to the game", written by the program after `program>`. A first report **cut short** is not JSON, so it too is printed, with its working folder; only its address and long runs are blanked. The program's error output is joined to the same pipe, so a cut or mixed line is a real possibility (INFERRED). The error text of a `result` and of a tool's error go the same way: an organisation's name in one was shown (OBSERVED). This is against the owner's limit (no account's name, no organisation), and this pane is the one the owner is asked to copy to the project.
*Least mend:* do not show such a line. Say "The program wrote a line of its own that the harbour does not show (N characters)". So that a renamed switch can still be diagnosed, add which of the door's **own** switches the line names, if any. Treat the `result` and tool error texts the same way, or show only known phrases.

## SHOULD

1. **The softer rule: refuse the absence** (best before the first start). OBSERVED: with no `apiKeySource`, or a null one, the seat is admitted; with `plugins` given as an object holding an add-on, the pane says "not reported by this version", which is untrue, and admits. *Mend:* absent, null or of an unknown shape refuses, for both, in words that name the field. See answer 4.
2. **A tool server in an unexpected shape is passed over.** `_first_report` drops entries that are not objects. OBSERVED: `["other-server", {freesail, connected}]` was admitted and the pane showed freesail alone. *Mend:* an entry that is not an object with a name refuses. `mcp_server_errors`, which the study names, is not read either.
3. **"The game's tools" is judged by a prefix.** OBSERVED: `mcp__freesail__run_shell` was counted as the game's. A player may well have an entry of their own called `freesail`; should the strict switch ever fail, its tools would look right. *Mend:* compare with the bridge's own list of names.
4. **The reserved station is not kept.** `remote.Desk.station`. OBSERVED: with the launch reserved and not yet seated, a bridge with no key and another model's name was given the station's consent conversation; the harbour's own session then got "An MCP client is already connected to this seat". The first door shares this code. The other model is asked its own consent, so no consent is crossed, but the claim that the station goes to nobody without the key is not true. *Mend:* refuse a keyless request for a station held by a live entry of `_harbour_mcp`.
5. **A report that never comes is waited for without end.** OBSERVED: "starting", an empty pane, no limit. *Mend:* refuse after about 90 s, in words.
6. **Two likely false alarms at a first start** (INFERRED, from general knowledge of the program; only the real one can show it). (a) The program may write messages of its own under a placeholder name such as `<synthetic>`, for instance at a usage limit; the pane would say "written by another model (<synthetic>)" and hide the reason. (b) The name in the first report and in the messages may differ by a suffix such as `[1m]`; the seat would be admitted and then stopped at the first message. *Mend:* words of their own for (a); for (b) keep the exact rule, but have the refusal show both names and say so.
7. **The model's name can stand on the command line as a switch.** `seat_command`. OBSERVED: the setting `--dangerously-skip-permissions` gives the items `--model`, `--dangerously-skip-permissions`. The program probably takes it as the value (INFERRED), but the function's docstring says no name can become a switch. The first door writes `--model=...`. *Mend:* the same form, and refuse a name that begins with a dash.
8. **The withheld variables are a short list.** `seat_env`. OBSERVED still passed on: `CLAUDE_CODE_OAUTH_REFRESH_TOKEN`, `CLAUDE_CODE_API_KEY_FILE_DESCRIPTOR`, `CLAUDE_CODE_SUBAGENT_MODEL`, `CLAUDE_CODE_EXTRA_BODY`, `CLAUDE_AUTO_BACKGROUND_TASKS`, `MCP_TOOL_TIMEOUT`, `NODE_OPTIONS`, `OPENAI_API_KEY`. These are names I tried; I do not vouch that the program reads each. *Mend:* withhold the whole `CLAUDE_CODE_` family but for a named few (on Windows perhaps the one that says where Git's shell is), and the first door's keys.
9. **The sign-in's words.** `signed_in`. OBSERVED: (a) `authMethod` is shown if it is any plain word of up to 40 characters, so an identifier like `0f0f0f0f-1111-...` or `MARKED-KEY-abc123` is printed; *mend:* show only the documented values, else "another way". (b) The right method with the wrong provider reads "not by your own subscription (it says: claude.ai)", which contradicts itself; *mend:* name which of the two was wrong. (c) A deeply nested answer raises `RecursionError` past the function; nothing of the answer is in it; *mend:* catch it with `ValueError`.
10. **Things the tests do not catch:** the model compared by its beginning or without case; the sign-in's answer kept in memory; the claude door's children not ended; and M1 to M3. A test for each.
11. **Two roads round the guard for a later test.** OBSERVED in a throwaway test: where the machine sets `FREESAIL_CODEX_EXECUTABLE`, `codex.executable("")` returns that program under a test run; and a harbour left at its default settings path reads the person's own settings, whose `executable` is then used. No test does either today. *Mend:* clear that variable and set `FREESAIL_SETTINGS` for the whole suite in `conftest.py`.
12. **Read two more fields where they are reported:** the permission mode (OBSERVED: `bypassPermissions` in the report was admitted without a word) and the program's version, which would make the owner's first report far more useful.
13. **Most refusals do not say what to do.** The model's name does. A tool, a server, an add-on or a key does not. *Mend:* one closing sentence, for example "Nothing is wrong with your game; copy this pane to the project" or "sign in with your subscription".
14. **"A server killed outright stops nothing: nothing can."** OBSERVED on Linux: with the harbour killed, the program and its child were still running two seconds later. On Windows the job could end them if it carried the kill-on-close limit (INFERRED; `_Job` sets only the leave to break away). *Mend:* add it on Windows; say on the Harness page what is left elsewhere.

## MAY

- The launch's key is in the process list (OBSERVED), twice, by way of the configuration on the command line. Another account on the same machine could read it. It opens one station of one game and only until the seat is taken.
- A program that will not start leaves its empty `freesail-seat-` folder behind (OBSERVED).
- A `result` that names another model in `modelUsage` ends as "The session ended (success)" (OBSERVED). It may be an internal call, so tell and do not refuse.
- The program may expand `${NAME}` in its server configuration (INFERRED). A ship's name such as `${HOME}` goes through as written (OBSERVED). Refuse `${` in the names.
- The sign-in question is asked from the harbour's own folder; an empty one would be more alike to the session. Its exit code is not looked at (OBSERVED: signed in with exit 1 passes).
- `TEST_MARK` set in a player's own environment would give "not found. Looked for: ..." naming a place where the program is. One more sentence would mend it.

## The ten points

**1. The command line.** The switches: print mode, stream of JSON lines, text in; no session kept; strict tool servers; no slash commands; `--tools ""`; setting sources `project` in an empty folder; `dontAsk` and no prompts; the game's tools allowed; 22 tools denied by name; four settings; the model; one server. The opening words go on standard input, which is then closed.

| What | Asked for by a switch, a setting or a variable | Checked in the report |
|---|---|---|
| shell, files, web, other agents | yes, twice | yes, any tool outside the prefix |
| other tool servers | yes, twice | yes, but see SHOULD 2 and 3 |
| add-ons | only by leaving the user's settings out | yes when reported as a list |
| a key | variables withheld, and the sign-in setting | yes when reported |
| the model | yes | yes, there and in each message |
| hooks, model switching on a flagged request, other sessions' messages | yes | **no**; the pane says so |
| the player's settings, memory, instruction files | yes | **no**, and the pane does not list them |
| permission mode, skills, slash commands | yes | **no** |

An ignored or renamed switch is noticed only where its effect is in the report. A switch refused outright should end the program (INFERRED), and the pane then says "it died". Settings imposed by a machine's administrator cannot be left out by any switch here.

**2. Injection.** No shell anywhere: a list of arguments, and on Windows a native `.exe` only. A path with spaces, quotes, `$(x)`, `&` and `;` stayed one item (OBSERVED on Linux), and the harbour tried one with a space and `;`. The station's and ship's names are items inside one JSON argument, and control characters are refused. The model's name is the one exception (SHOULD 7). No game text is in the opening words: a note, a book or a person's name reaches the model only as a tool's result. The two are kept apart.

**3. The sign-in's answer.** The claim of `6b34b116` holds on every path I tried: malformed, partial then hanging (10 s), exit 1, wrong method, wrong provider, too deep. Only the method's word is ever shown. Two objects hold the answer for a moment, the parser's error and the time-out's; neither is kept, printed or raised again.

**4. The first report.** Before admission: nothing is given, the bridge is told to call again (OBSERVED). Never comes: SHOULD 5. Twice: a right one then a wrong one is refused; a wrong one then a right one is M1. Cut short or not JSON: not admitted, but shown (M4). The blanking is not enough, and such lines should not be shown. *The softer rule* is not sound for this door. It lets by a session on a key that a settings file or an administrator supplies, and any add-on at all, precisely when the version is one nobody has seen. The sign-in question and the login setting still stand behind the key; nothing stands behind the add-ons. The least safe-enough rule: **both must be reported, in a shape the door knows, and be right.** A false refusal costs the owner one more try and tells the project something; a false admission is not seen.

**5. The key.** With the key while seated: refused. The key after a stop: refused. In the pane or the state: not shown, and blanked in a stray line. In the process list: yes (MAY). Without the key: SHOULD 4. From another machine: `guard.py` refuses starting, speaking and stopping, and the settings, to any client not on the machine itself, mark or no mark (read, not tried); a device with the game's mark can still **read** the pane, which is one more reason for M4.

**6. Stopping.** OBSERVED on Linux: a stop ends the program and its child; a child that made a session of its own is left running, as the code says; the harbour killed outright leaves both. Closing the harbour uses the same stop for every kind (read; tested for the first door). A new game or an ended one stops the session by `_taken_up` (read).

**7. No test can start a real program.** `test_claude_door`, `test_outside_door`, `test_token_doors`, `test_harbour`, `test_settings`, `test_page_credits`, `test_page_keys` and `test_browser_skips` were run, slow tier included, with the stand-ins in place and the launch's variable and the player's settings file both naming one of them; the three doors' files and `test_settings` also without those two set. **No mark.** A child inherits the runner's mark when it is given the environment, as the page's and the harbour's children are; one given an environment built without it would search (OBSERVED), as would code at collection time. The bundle's smoke test starts the game with such an environment; I found no door started there by a search of its text. A guard in the game's own module does carry a danger: under test the search answers "nothing" where the game would find a program. Here that is confined to one function and one test switches it on, so I judge it acceptable, with SHOULD 11 beside it.

**8. The two doors side by side.** The search is now guarded in both. Only the second has: a watch and an admission, an empty folder of its own (the first starts in the game's folder, by `Door`'s default), one place looked in when a path is set (the first searches the PATH for whatever name is set). Only the first has: `--model=` in one item, its maker's keys withheld, the program's exit code read. The first door's output is shown raw, so M4 applies to it more strongly; that is not this hash's doing.

**9. The tests.** 108 passed in `test_claude_door`, `test_token_doors` and `test_settings` together, 57 in `test_outside_door`. None removed, skipped or marked as expected to fail by these commits. One pin was moved and reported (truth 7-989: the list of doors holds the fourth). The report's "eight that are not" is right.

| Fault planted | Caught by |
|---|---|
| a tool let through | `..._refuses_the_seat_in_words[a tool...]`, `..._is_refused_and_stopped[a tool...]` |
| a second server let through | `..._refuses_the_seat_in_words[a second tool server]` |
| the model compared by its beginning | **nothing** |
| the model compared without case | **nothing** |
| the status's whole answer kept in the module | **nothing** |
| the same answer printed to the terminal | `test_nothing_else_of_the_programs_account...` |
| the same answer added to the refusal | `test_the_sign_in_is_the_players_own...`, `test_the_door_refuses_in_words...` |
| admission given before the report | `test_a_session_is_given_nothing_of_the_game_before...` |
| a refused child not stopped | `..._is_refused_and_stopped` (all three), `test_a_model_that_changes...` |
| the claude door's own children not ended | **nothing**, in `test_claude_door` or `test_outside_door` |

**10. The words.** Plain and mostly true. Not true as they stand: "none is shown raw" (code and report; M4); "No model that was not asked sits at a station" (M2); "not reported by this version" for a shape the door did not understand (SHOULD 1). Section 19d is clear enough for a person who does not program. The refusals need the "what to do" of SHOULD 13. Nothing told to a model at a seat is something its station could not know; the "not admitted" words speak of the harbour only.

## Not checked

- Anything only the real program can show: that the switches are accepted together, that the empty `--tools` value survives, the exact names and shapes in its report and messages, what is on its error output, whether it expands `${...}`, a call held past half an hour, a usage limit reached in mid-game.
- Windows entirely: the job, `terminate`, the children's ending, the quoting of the empty and the JSON arguments, the `.exe` search.
- The question of serving another device, and the commits after `e99e8755`, as asked. (Those later commits do not touch `claude_cli.py`.)
- The whole suite. My runs were on Python 3.13, not 3.11.
- `test_downloads`, `test_browser_probe` and the other test files were not run with the stand-ins.

---

# The mend: `8a4af71b`, read on the stage `bcac9704`

PASS WITH FINDINGS: M1, M2 and M4 are mended; M3 is mended for every line that is read, and not for a stream that closes, which still leaves an unwatched session seated, and that small mend should go in before the merge.

**The owner's steps: not as they are; they may go to the owner as I have rewritten them below.** The one must left does not hold up a single start with the owner watching.

No real agent program was started. The stand-ins' mark was never written, in any run.

## In plain words

- A refused session is now refused for good, and the game shuts to it at that moment. I tried it with a program that ignored the order to stop: it asked twelve times in six seconds and was given nothing.
- One gap is left. If the program goes on running but shuts its output, the harbour goes deaf and does not notice. The model keeps its seat with nobody reading over its shoulder.
- The program's own lines are no longer shown. The *names* it reports are, and an odd one could hold something private. The steps tell the owner what not to copy.
- I walked the owner's ten steps in a real browser with a stand-in in the program's place. The watcher's station is offered and the door seats there.
- Several steps said something the page does not do. The worst: one asks the owner to paste a refusal that can hold the name of the owner's Windows folder.

## 1. The four musts

**M1, MENDED.** OBSERVED in the tests and by a planted copy: wrong then right admits nothing, and nothing is read after a refusal. Right then wrong refuses and closes. Two reports in one line are not JSON, so they admit nothing. *One neighbour of it is not covered:* after the owner presses **stop**, a right report still admits. OBSERVED with a stand-in that ignores the stop: `admitted` became true with `stopped` set, and its bridge was given the consent brief, until the stop finished. See SHOULD 1.

**M2, MENDED.** OBSERVED, with the stop ignored for 6.0 s after another model's message: the first call 0.01 s after the refusal, and all twelve after it, were answered that the session had ended. A fresh bridge with the same key got no station. The same from a seated station: `stand_by`, `note`, `look_up`, `say` and `hail` were all told the station is released. `get_brief` still repeats the brief, from the bridge's own memory of what it had been sent (read in the code); nothing new of the game. With the saving made to fail at that moment, the seat was still closed. What cannot be closed is the moment between another model's message being written and read, as the page now says.

**M3, NOT WHOLLY MENDED.**

| What the program does | What happened | Shut? |
|---|---|---|
| silent, no report | refused after ninety seconds (its test) | yes |
| exits before a line, in mid-line, after the report | pane says it ended, the key opens nothing, no reservation left | yes |
| a line whose shape cannot be read | refused (its test, and two planted copies) | yes |
| **shuts its output after admission and runs on** | six seconds later: running, not refused, its bridge still answered in the consent conversation | **no** |
| **a line with no end** (4 MB, another model's message in it) | two seconds later: not read, not refused | **no** |
| **another model's message with other text before it, two messages in one line, or a message inside a list** | "a line of its own", told, not refused | **no** |

All OBSERVED. The third matters because the program's error output is on the same pipe, so a warning can run into a message.

**MUST (before the merge):** in `harbour.Door._read`, when the output ends and the process has not ended within a second or two, refuse. It is a few lines, with one test. **SHOULD, in the same mend:** read the error output on a pipe of its own; refuse, after admission, a line that is not a JSON object but holds one; and refuse a line over a set length, by reading in bounded pieces.

**M4, MENDED for lines.** OBSERVED not shown: a short key, an address, a Windows path, an escape sequence, 300,000 characters, half a JSON line, and the words of the two kinds of error. **Not so for the names in the report.** OBSERVED shown whole: a key's source of `/home/jane/.key sk-ant-short1`; a server's status of `failed: Jane Doe at Acme`; a permission mode given as an object with a name and a folder in it; an add-on's name holding an escape sequence and a path; a version of `sk-ant-short12345`; a result's kind of `error-Jane-Doe`. The page writes text and not markup, so none of it can act there. See SHOULD 2.

## SHOULD

1. **Close the game at the owner's stop, as at a refusal.** `Harbour.stop_door` closes the launch only after the process has gone. *Mend:* close it first, and have `_judged` admit nothing where `self.stopped`. On Windows the stop ends the program at once, so little is lost there meanwhile (INFERRED).
2. **Show only known words of the reported names:** the documented statuses, sources and modes, else "another"; a version that begins with a digit; an add-on's or a tool's name only where it is one plain word.
3. **A message with no writer's name passes.** OBSERVED: no `model` in it, and its text and call were shown as the model's. Consent is by exact name, so refuse.
4. **Only a part of type `tool_use` counts as a call.** OBSERVED: `server_tool_use` for `web_search` and `mcp_tool_use` for another server were passed over without a word, under the right name and under `<synthetic>`. *Mend:* any part whose type ends in `tool_use` is a call.
5. **The closing line sends the reader to lines that are no longer shown.** OBSERVED: exit code 1 says "it failed (its last lines say why)", and exit code 3 says "its station was released". Those are the API door's meanings. *Mend:* for the agents' doors, "its program ended with code N; to see why, run it yourself in a terminal".
6. **The refusal "was not found. Looked for: ..." and "The door could not be started: ..." hold a full path**, and so the owner's folder name (OBSERVED). *Mend:* write the installer's place as "`.local\bin` under your user's folder".

## 2. The builder's open points

- **(a) The placeholder name.** Right as built. No model wrote it, so no consent is crossed, and refusing would hide a usage limit behind a false alarm. A call under it refuses (planted copy, caught). It needs SHOULD 4 to be whole.
- **(b) The permission mode and the version.** It does **not** fail shut. OBSERVED: with the mode absent, null, or given as `permission_mode: bypassPermissions`, the pane says "not reported" and the seat **is admitted**. By your ruling, absence should refuse. For the one supervised start I would leave it: the exact list of tools stands behind it, and the pane will show whether the name is right. Once it has been seen, require it. The version need only be told.
- **(c) `mcp_server_errors`.** Right. Anything in it refuses; an empty list passes (planted copy, caught).
- **(d) The kept station's sentence.** It gives away nothing of the ship, only that the harbour has started a session there. It is not true every time: OBSERVED after the session's model had left and its program still ran, when the session is neither starting nor in play. And that other bridge is then stopped for good, though "while" suggests asking again. *Better:* "... it is given to nobody else until that session has ended. To ask again after that, this session must be started anew."

## 3. What the program is given

The limit holds. OBSERVED withheld: the keys of all the game's other doors, the first door's three, everything of the three families but the two kept, `NODE_OPTIONS`, `AWS_BEARER_TOKEN_BEDROCK`. The settings hold no key by their own rule, and none is put on the command line. The two kept are rightly kept: one is a folder's place and one a shell's, and neither is a credential. Still passed: whatever else the player's own machine holds, such as `GITHUB_TOKEN` or `AWS_SECRET_ACCESS_KEY`. They are not another door's, the session has no tool to read them, and the switches that would make the program use a cloud's keys are withheld. I would add `BUN_OPTIONS` to the list beside `NODE_OPTIONS` (INFERRED: the native program may be built on that runtime). Of the sign-in's answer, only documented words are shown now.

## 4. Copies I planted (against `tests/test_claude_door.py`)

| Planted | Caught by |
|---|---|
| a refusal not final, in the watch and the harbour | `..._refuses_the_seat_in_words[a tool...]` |
| the game not closed at the refusal | `test_a_session_once_refused_is_never_admitted...` |
| the watch failing open, in both places | `test_a_line_the_watch_cannot_read...` |
| a line of the program's own shown when it is twelve characters or fewer | **NOT CAUGHT** (no short line in the test; a small gap) |
| the error words of a result shown | `test_a_line_of_the_programs_own_is_never_shown` |
| the key's source absent, admitted | `...[a key's source not reported]` |
| a second report not judged | `test_after_the_first_report_another_model...` |
| a call under the placeholder name passed | `test_a_message_of_the_programs_own_is_told...` |
| the `CLAUDE_` family passed on | `test_the_seats_environment_holds_no_key...` |
| the station kept only until somebody is seated | `test_a_station_the_harbour_started...[reserved]` |
| the tool servers' errors not read | `...[errors of the tool servers]` |
| the event of a fallback not read | `test_after_the_first_report_another_model...` |
| the tablet's warning not in the pane | `test_the_door_starts_with_a_warning...` |
| no limit on the first report | `test_a_first_report_that_never_comes...` |
| the game's server not connected, passed | `...[the game's server not connected]` |

Each run stopped at its first failure, so the table names the first test that caught it.

**The job on Windows, from the code only.** `0x2000` is the platform's kill-on-close limit and is set beside the leave to break away. The handle is not made to be inherited, so the harbour's is the last one. The Windows test's shape is right: it kills the holder and reads the held process's output close. Two things remain: a process the program starts in the moment before it is put in the job is outside it, and if Windows refuses the job the session goes on without one, silently. A line in the pane would be better than silence.

## 5. The owner's steps

**Tried** in Chromium against `py -m freesail`'s own server on Linux, with a stand-in in the installer's place that really started the game's bridge. "A first passage" lists **the watcher**, "the game's own", and the door seated there, both by the form and by the table's row, under the name `watcher`. The first report's line was as the steps say.

**What was wrong or missing:**
- Step 3: the button is "keep the settings"; the page then says "Kept in ..." with a path in it.
- Step 4: the button reads "begin: A first passage". The way back is the link "harbour" on the ship's page, which opens another tab.
- Step 5: the watcher is *in* the table, so its row is the plainer way. The pane opens far down the page, under "Model sessions", where the owner would not look. "Paste the refusal whole" can paste a user's folder name.
- Step 7: the pane does **not** show the model's answer. It shows "model calls answer". Whether it was yes is seen from the words at the pane's head and from the table.
- Step 8: at the ordinary speed a glass is half an hour of the owner's time. The speed must be raised, and the clock held afterwards, since the model is asked again every glass, on the owner's subscription.
- Step 9: the harbour itself runs as `python.exe`, and the desktop client may also be `claude.exe`. The owner can only compare a count from before.
- Step 10: "end the game" is inside a fold called "In play", and a second button must be pressed.
- "Stop at the first step that fails, nothing after it needs doing" would leave the harbour, and perhaps a session, running.

**What I could not show:** the watcher's *answer* arriving in the log. My stand-in is no model; the question reached it, and its words went to its journal. The words under step 9 are Linux's but for the exit code.

### THE FIRST START OF THE NEW DOOR, BY THE OWNER'S HAND

*Do the steps in order. Where a step says PASTE BACK, copy only what it names. Never paste your name, an address, a key, or anything with a folder in it (it will have `\` marks, such as `C:\Users\...`): write "(a folder)" in its place. If a step does not show what it should, paste back what it says, then go straight to step 9 and step 10, so that nothing is left running.*

**1. Sign in.** Open a terminal and run the Claude Code program as you always do. If it asks you to log in, do so with your own subscription. Then close it.
*Should show:* its usual prompt. *Paste back:* nothing.

**2. Start the harbour.** In a terminal, in the game's folder, type: `py -m freesail`
*Should show:* the harbour opens in your browser on the tab **begin**. *Paste back:* nothing. If it does not open, say so and paste the terminal's last line, with any folder taken out.

**3. Name the model.** Press the tab **settings**. Find the box **Claude Code through MCP**. In **Model's exact name** type the model's full name, not a short name for it. Leave **Claude Code executable** empty. At the bottom press **keep the settings**.
*Should show:* a line beginning "Kept in". *Paste back:* the name you typed, and not that line.

**4. Start a game.** Press the tab **begin**, then the button **begin: A first passage**.
*Should show:* the ship's page, with "held at 1x". Do not say go yet. *Paste back:* nothing.

**5. Count what is running.** Open the Task Manager (Ctrl+Shift+Esc), the tab **Details**, and press the heading **Name** to sort. Write down how many lines say `claude.exe` and how many say `python.exe`. Leave it open.
*Paste back:* the two numbers.

**6. Start the seat.** On the ship's page press the link **harbour** at the top; it opens in another tab. Press the tab **stations**. In the table find the row **the watcher**. In that row, under "give it to a model, through", choose **Claude Code (MCP)**, and press **start its door**.
*Should show, within about ten seconds:* either red words under the table, or a new box far down the page, in the part called **Model sessions**. Scroll down to it. That box is "the pane".
*Paste back:* if there are red words, paste them, with any folder taken out, then go to step 9. If they say the program was not found: in **settings**, type its full path in **Claude Code executable**, press **keep the settings**, and do this step once more; tell the project that you had to, not the path.

**7. Read the pane.** Wait up to a minute and a half.
*Should show:* a line beginning "The program's first report of this session:". It gives the program's version, the model answering, "(some number) of the game's, 0 other", "freesail (connected)", its add-ons "none", a key's source "none", and its permission mode. Then one of these:
 - "It is what was asked: the seat is admitted to the game." Go on.
 - "== The seat is refused and the session stopped:" and why.

Lines saying "The program wrote a line of its own that the harbour does not show" are expected.
*Paste back:* every line from the top of the pane to the admission or the refusal. Read them first. Leave out any line that holds a name of yours, an address, a key or a folder, and say that you left one out.
*If it was refused:* only if it says "enter that exact name as the door's model in Settings", copy the name the program reported into **settings**, press **keep the settings**, and do steps 6 and 7 again, once. Otherwise go to step 9.

**8. The consent question, and one turn.**
 a. If the model asks you something, its question appears under the pane with a line to type in. Answer as you like and press Enter. If this model has already consented in an earlier game, it may not be asked.
 b. *Should show:* at the top of the pane, "The Claude Code session at the watcher: seated." In the table, the watcher's row shows the model's name. The pane does not show the answer itself, only "model calls answer". If the model said no, or left, the top of the pane does not say "seated": that is its right and no fault. Tell the project and go to step 9.
 c. On the ship's page, in the order line at the bottom, type `go` and press Enter. Then type `speed 60` and press Enter. Wait one minute.
 d. Type `ask the watcher what the wind is doing` and press Enter.
 e. *Should show:* in the ship's log, "Asked the watcher:", and within a few minutes a line beginning "[watcher]" that speaks of the wind.
 f. Type `hold` and press Enter. This stops the clock, so that the model is not asked again and again on your subscription.

*Paste back:* the words at the top of the pane; the "[watcher]" lines; and any line of the pane with "error" or "refused" in it. If no answer came in five minutes, say so.

**9. Stop it.** In the pane press **stop**. If the button is grey, the session has already ended. If there is no pane, go on.
*Should show, within about fifteen seconds:* a last line "== The Claude Code session at the watcher has ended (exit code ...): stopped from the harbour. ==", and in the table the watcher's row says "the game's own". Then look at the Task Manager again and count `claude.exe` and `python.exe`.
*Should show:* the same two numbers as in step 5, unless you opened or closed something of your own. The harbour itself is one or more of the `python.exe` lines and stays until step 10.
*Paste back:* the pane's last line, and the two numbers. If there are more than before, wait a minute and count again.

**10. End.** In the harbour press the line **In play** at the top of the page. It opens. Press **end the game**, then **end it, losing what is not saved**. Then go to the terminal and press Ctrl+C.
*Should show:* the terminal is back at its prompt. *Paste back:* nothing. If something of the session was still running at step 9, say whether it is gone now.

**Not in this first start:** do not start the harbour with `--host`; do not use a tablet; do not leave the clock running and walk away.

## 6. The runs

On the stage, `-p no:cacheprovider -o addopts="" --slow`, with the stand-ins `claude` and `codex` first on the PATH and one in the home folder's `.local/bin`:

- `tests/test_claude_door.py`: 64 passed
- `tests/test_outside_door.py`: 57 passed
- `tests/test_token_doors.py`: 72 passed
- `tests/test_mcp_server.py`: 61 passed

**The mark was not written.**

## Not checked

- Any real program: whether its report names these fields so; whether it lists tools of its own for a server that offers resources, as the game's bridge does (OBSERVED that it offers them), which would refuse the first start; what it writes on its error output.
- Windows: the job, the stop, the Task Manager's counts, and the browser there.
- Python 3.11; mine was 3.13. The cloud check's result.
- In one of my two full walks, a count taken nine seconds after the stop gave one process of the session. It was a bare count, and nothing was there when I looked afterwards. The second walk, listing names, showed none. I cannot explain the first, so step 9 asks for a second count.
