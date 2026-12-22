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
