# Report: package 148, the outside agent's door, mended on its branch

Branch `claude/pkg-148-outside-door`. The brief is `docs/dev/briefs/Brief-Package148.md`. The door's own two commits (28c854ea as its author made it, 8994b1fd the formatter's pass) are not rewritten; the mends are commits on top, with the trunk merged in as it moved (at the start; at ca1546c, documents only; and later merges that brought code, the last named in section 10; no conflict at any).

**No command-line agent of any maker was started for this work, and no network was reached by any test or probe.** Every launched program is a stub written by the tests (a script that answers the sign-in check and then waits to be stopped). No model was seated or asked anything: a held station in a test is the scripted bridge's own calls.

## 1. Declared first: every difference in what is served

"Served" here is what reaches a player's page, a director's brief, sample or result, or a model's seat. Two comparisons: against **8994b1fd** (what the mends changed in the door) and against **the trunk** (d25ecbf7, where the door began; what the door, as mended, changes for everybody).

### 1a. Against 8994b1fd: what the mends changed

**A player is served:**

1. The three links of the harbour's page and the redirect after *start the game* go to `/` again, as on the trunk. On 8994b1fd they went to `/?view=webgl&light=1&...`, the play folder's switches.
2. Under the inputs `#t-codex-station` and `#t-codex-ship` there is now a sentence each (`client/harbour-words.js`).
3. The catalogue's `doors` is `["api", "local", "codex"]` (was two), and the refusal of an unknown door says "the harbour starts api, local, codex".
4. A station's, a ship's or the settings' model's name holding a control character is refused in words before the launch: "The station's name holds a control character, which no command line carries: type it again in plain letters." On 8994b1fd a NUL gave an uncaught error and left the station reserved; other control characters were passed on.
5. A game read from a save that holds a seat given `via codex`: the start's lines carry one more line a seat ("The director's seat (... at ...) was held through a command-line agent's session when this game was saved. A game read from a save starts no session: ..."), and no program is started. On 8994b1fd, with the owner's switch set, a session was started for the save's model.
6. A station released because its launched session ended has the reason "its session ended" in the log and the save (was "its Codex session ended"). The refusal of a second launch at one station reads "A session is already starting or in play here." (was "A Codex session ...").
7. Nothing else on the page changed: its labels, its panes and the settings' two fields are the author's.

**A director is served:**

8. **Its brief, in a game without the door, is the trunk's to the character** (item 3). On 8994b1fd every director's brief had the rewritten seat paragraph (which dropped that a seat costs money, that each sample is a request carrying the conversation, "where the game has a harbour", and that an uncallable model is refused, and told every director of "Codex seats" and "the owner's ChatGPT plan") and, in a game with a grant, a paragraph naming the grant's numbers and models.
9. In a game whose harbour has the door enabled (the owner's switch set **and** the program found) and whose grant names a model, one paragraph more, after the seat-and-channel words and before the words on the player's brief: `director.COMMAND_LINE_SEAT_BRIEF`. It gives the form's two words, what the harbour starts, that the grant and budgets are the same and that such a seat costs the owner too, that the model's consent must be on record, what happens when a session cannot join, and the grant's numbers and models. **It keeps the author's grant sentence, but only there**: in every other game a director learns the grant as on the trunk (by the refusal that names it). It does not say whose account or plan serves the seat.
10. The grammar's entry for `seat` (`WORLD_ORDER_FORMS`) and the words of a malformed seat order (`seats.SEAT_FORM`) are the trunk's again; on 8994b1fd both told every director of `via codex`.
11. The result of a seat held `via codex` (written in the director's log, and so in the save) says "the harbour starts a fresh session of a command-line agent for it, and gives it the game's bridge as a tool server" (was "a fresh Codex session"). The harbour's word of an ended session now carries the program's exit code (section 12). The harbour's notices say "The harbour has started a command-line agent's session for your seat" and "The session started for MCP seat N ended" (were "a Codex session", "The Codex session for MCP seat N ended").
12. A seat asked `via codex` where the owner's switch is not set is refused with "the owner has not enabled seats through a command-line agent here" (was "... Codex seats for this harbour"); with no harbour, "a seat through a command-line agent needs a running harbour". The refusal that the program was not found keeps the program's name (a player must act on it).
13. A seat given `via codex` is served at the first tending after the program has answered the sign-in check (five seconds at most, usually a fraction of one), and no longer within the tending that met it: the check is asked off the clock's thread (item 7).
14. A seat that a save held is told to the director as in 5, once.

**A model's seat is served:**

15. **The session's opening words** (item 2) are the invitation quoted in section 3. On 8994b1fd they ordered it to play.
16. **A bridge a chat client started is the trunk's again**: it lists no `get_brief`, its instructions are the trunk's words, and a call to `get_brief` there is a call to a tool it does not have. On 8994b1fd every bridge listed `get_brief` and was told to call it. **This is a narrowing of the author's door that the brief's gate asks for ("the tool list a desktop seat is given") and the brief's "not yours" might be read to forbid; see section 9, question 1.** A bridge the harbour launched (a director's numbered seat, a player's start) lists `get_brief` as before, with a description that gives no order ("Read the harness's brief for the station this session was started for ...", was "Call this first, then follow the brief."), and is told the author's instructions reworded the same way.
17. The desk's refusal of a launch key that matches no station reads "This launch has no matching station in this game." (was "This Codex launch ...").
18. **The session is started with one setting more, `agents.enabled=false`** (section 16): on the build probed its agent is no longer offered the tools to start, message or wait on another agent. And its opening words hold one sentence more than an invitation's freedoms: that the invitation is to it alone and the station is not to be handed on (sections 3 and 14).
19. A director whose seat's session ended is told the program's exit code with it (section 12).

### 1b. Against the trunk: what the door, as mended, changes for everybody

These are the author's, kept, and each is something a seat, a director or a player of a game **with no such session** can meet:

1. **The page** (every player): a panel *Codex through MCP* on the stations tab and a fieldset of that name in the settings; the option *Codex (MCP)* in each row's door; the panel head "The API door and the local runner" reads "Model sessions", its hint "start a session for each station ticked above"; the error for a row with no door chosen lost its last words (": the API door or the local runner."); every door's pane has a place for a consent question, its input's placeholder reads "your word in a consent conversation; Enter sends" (was "a line to the door's terminal (...)"), and the line typed is cleared when the server has answered and not before.
2. **The harbour's state** (every player): a station the desk lists as released is shown with phase "stopped" (the author's line in `Harbour.stations`); the settings have `doors.codex.model` and `doors.codex.executable`; the catalogue's `doors` has the third entry.
3. **The seat order** (every director): `seat: ... for 20 samples via codex[, within ...]` parses, where the trunk answered with the seat form's words. A model whose exact name ends in " via codex" can no longer be seated by the plain form (none is known).
4. **The agent API** (every door): a request may carry `mcp_seat`, `mcp_game` and `harbour_mcp`; a station at which a seat `via codex` is held admits only the bridge that shows the seat's number and the voyage's key, and refuses every other door with "This station requires a matching open MCP reservation."; a model with no consent on record asking for such a seat is refused with 403 and told to complete the consent step at a regular door.
5. **The director's station** is built with `station_brief_text(world)`: the same text as the trunk's in a game without the door (truth 7-982 compares them whole).
6. Nothing else: the tool list, instructions and waits of a chat client's bridge, the wait's ceiling and default, the API door, the local runner, the consent files and the consent brief are the trunk's (section 5).

## 2. What was done, item by item

| Item | Done | Where |
|---|---|---|
| 1. The four failing tests | yes: two sentences; the three links and the redirect as on the trunk; `_ask_owner` on the list with its token test | `client/harbour-words.js`, `client/harbour.html`, `client/harbour.js`, `tests/test_token_doors.py` (truth 7-983) |
| 2. The opening words | yes | `freesail/agents/codex.py` `SEAT_PROMPT`, `ASK_OWNER_WORDS`; truth 7-980 |
| 3. The director's brief | yes | `freesail/agents/director.py`; `docs/agents/Harness.md` 19b is the trunk's again and 19c says the rest; `tests/test_director.py` is the trunk's with one test added; truth 7-982 |
| 4. The confining switches pinned | yes; **not confirmed against the program** (section 6) | truth 7-981 |
| 5. Two guards | yes, both | truth 7-984 (two tests) |
| 6. A NUL in a typed name | yes; any control character; and the platform's own refusal now gives the reservation up | `harbour._no_control_characters`; truth 7-985 |
| 7. The sign-in check under the lock | yes: asked off the clock's thread | `Harbour.tend_seats`, `agent_ready`, `off_the_clock`; truth 7-986 |
| 8. The two-door lists | yes | truth 7-989 |
| 9. `Harness.md` | yes: section 19c, its own heading after 19b, written for the repository, with the time-out's setting | `docs/agents/Harness.md` |
| 10. A replay starts no session | yes | `Harbour.seats_as_saved`; truth 7-987 |
| 11. Process care | **measured, not mended** (section 7) | |
| 12. The child's environment | **said and proposed, not built** (section 8) | |
| The names | yes (section 4) | |

**A fifth failing test, found by the fast tier and mended (not on the brief's list).** `tests/test_knowledge.py::test_every_kind_the_code_writes_is_placed_or_falls_to_the_deck_by_design` fails on 8994b1fd through the door itself (run there alone: "kinds with no reach, to be placed in knowledge.REACH: ['codex.exe']"): the guard reads every quoted dotted word in the code as a kind of log line, and the launcher's literal `"codex.exe"` is one. Mended in the launcher (the name and its ending joined where used), with no change to the guard or to the knowledge's tables. It is the same kind of mend as item 1's and one line, so it was made and is declared here instead of stopping for it.

**Left, and why.** Item 11's mend: what is left running is a child of the agent that does not read its input, and none is known (the game's own bridge ends with its agent); the mend changes how the real program is started (a process group of its own), which nobody here can try against the real program, so it is proposed and not built. Item 12 was to be proposed only.

**How item 7 was done.** `tend_seats` is called by the driver's clock every tenth of a second, on the clock's own thread; taking the check out from under the lock alone would still have stalled the clock. So the readiness of the agent (its program found, the owner's switch, its sign-in asked of the program, five seconds at most) is `Harbour.agent_ready`, and for a director's seat the tending hands it to `Harbour.off_the_clock` (a daemon thread; a test gives its own) and returns. A later tending finds the answer and starts the session or tells the director the refusal. A seat that goes while its answer is awaited is forgotten. A player's start from the page asks it on the request's own thread, under no lock, as on 8994b1fd.

**How item 10 was done.** The loader marks a World read from a save (`loaded_from`, the console's and the harbour's alike). When the harbour first tends such a World it notes the seats `via codex` it holds, by key and number; for those it starts nothing, marks the seat as having no door, and tells the director once, at the first tending at which a director is at its station to be told. The harbour's *start* from a save adds the same words to the lines it prints. A seat given again in the running game has a new number and is served.

## 3. The opening words, whole

A director's seat's session is told:

> This is an invitation, not an order. The owner of a FreeSail game invites you to take a station in it through the freesail MCP tools, and you are free to decline. The invitation is to you alone: if you take the station it is yours, and it is not to be handed to another agent or played through one, since no other has been asked. The get_brief tool comes first: it holds the game's consent brief, which says what taking part involves, and, where your consent is not on record, the owner's question whether you are willing. Where you are asked, you may decline with the answer tool, and you may leave at any time with opt_out or stand_down; nothing is lost if you do. If you take the station, the station's brief says what is asked of you there. For your information: a stand_by call may return while the game is still waiting, and may be given again. This session ends when the game stands the station down, when you leave, or when the seat is refused.

A session the player started is told that and:

> Before you answer the owner's question you may ask the owner questions of your own with ask_owner; while the owner's reply is awaited, ask_owner may be called again without a question. A final reply with no tool call closes this session.

**One departure from the brief's words, declared:** the brief lists "that it may ask the owner questions with `ask_owner` before it answers" among what the opening holds. `ask_owner` exists only at a session the player started. A director's seat is given only to a model whose consent is already on record (the desk refuses it otherwise), its bridge has no such tool, and telling it of one would be untrue; so that sentence is in the player's opening and not in the director's seat's, and truth 7-980 pins both.

"A final reply with no tool call closes this session" is a statement about the program (its `exec` run) that the project has not seen: it is the author's, kept as information, and is on the list to confirm.

## 4. The names: every place one remains, and why

The ruling: the maker's and the product's names stay where they select the door or the program and where a player must act on them; they go from prose, the director's brief, reasons written into a log or a save, and test names and docstrings.

**Gone:** the launcher's, the desk's, the bridge's and the seats' docstrings and comments; the director's brief (every game) and the harbour's notices to the director; the seat's result in the director's log; the release reason in the log and the save; the desk's refusals served to a bridge; the grammar's entry and the seat form's words; the names and docstrings of the door's three tests (renamed, section 5). A test reads the words this door writes for a log or a model, each for the names (`test_no_name_of_a_maker_stands_in_what_the_door_writes_into_a_log_or_tells_a_model`).

**Remaining:**

| Where | What | Why |
|---|---|---|
| `freesail/settings.py` | the key `doors.codex`, `DOORS`; "The Codex model must be text." | selects the door; a player acts on the error |
| `freesail/world/seats.py` | the order's word `via codex`; the seat's record `door: "codex"` (which a save holds as data, with the order's own text) | selects the door |
| `freesail/agents/director.py` | `'via codex'`, twice, in `COMMAND_LINE_SEAT_BRIEF` | the word a director must type, said only where the door is enabled |
| `freesail/agents/codex.py` | the executable's names (`codex`, `codex.exe`), the variables `FREESAIL_CODEX_EXECUTABLE`, `FREESAIL_CODEX_SEATS`, `OPENAI_API_KEY`, `CODEX_API_KEY`, `OPENAI_BASE_URL`; the flags, features and keys; `forced_login_method="chatgpt"`; `login status` and the words `Logged in using ChatGPT`; the refusal "Codex CLI was not found (set its executable in the harbour's settings)" | the program, its switches and its sign-in check; the error that says which program was not found |
| `freesail/ui/harbour.py` | the door's kind `"codex"`; the pane's label "Codex session"; the refusals a player reads at the page: "Enter the exact Codex model ID in the harbour's settings.", "Codex CLI was not found. Set its executable in Settings.", "Sign Codex CLI in to ChatGPT before seating a Codex model.", "A Codex session needs a running game.", "Name the station the Codex session should join.", "The Codex session is not waiting for a reply." | the harbour's labels and the errors a player must act on. **One of these also reaches a director**: where a seat's session cannot be started, the notice quotes the harbour's refusal ("No door was started for your seat (...): Sign Codex CLI in to ChatGPT ..."), since the director must relay or wait on it; say if that should be reworded for the director |
| `client/harbour.html`, `harbour.js`, `harbour-words.js` | the panel, the fieldset, the option, the buttons, the status line ("ChatGPT-signed-in session"), the placeholders, the two fields' sentences and the new input's | the harbour's labels for the setting and the door |
| `docs/agents/Harness.md`, 19c | the steps, the commands, the list to confirm | the steps |
| identifiers | the module `freesail/agents/codex.py`; `codex_seat_refusal`, `codex_reservation`, `_player_codex`, `signed_in_to_chatgpt`, the regex group `codex`; the ids `t-codex-*`, `st-codex`, `btn-door-codex` | code, carrying the door's key; the brief names the module by this name. Renaming them is a wider diff across the author's files: **the lead's to rule** (section 9, question 3) |
| tests | `tests/test_outside_door.py`, `tests/test_mcp_server.py`, `tests/test_harbour.py`, `tests/test_token_doors.py`, `tests/test_director.py` hold the key, the order's word, the settings' fields, the program's switches and the page's labels they assert | they read what selects the door; no test's name or docstring names the maker beyond the order's word `via codex` and the settings' key |

## 5. The gate

**The four failing tests pass**, and the tiers are in section 10.

**Each new truth fails with its mend taken out.** For each row the file was changed as said, the truth run, and the file put back byte for byte (`git status` clean of them after). Fifty changed copies, every one fails. The whole table was run again on the final tree of this report (18 December 2026), after the mends of sections 11 to 14; the last six rows are of that day:

| Truth | The changed copy | The truth |
|---|---|---|
| 7-980 | "Stay in character." put back in the opening | fails |
| 7-980 | "Play your assigned role in FreeSail." put back | fails |
| 7-980 | "keep watching when it does" put back | fails |
| 7-980 | "and you are free to decline" dropped | fails |
| 7-980 | "with opt_out or stand_down; nothing is lost if you do" dropped | fails |
| 7-981 | `--ephemeral` removed | fails |
| 7-981 | `--skip-git-repo-check` removed | fails |
| 7-981 | `--ignore-user-config` removed | fails |
| 7-981 | `--sandbox read-only` removed | fails |
| 7-981 | `--sandbox` made `workspace-write` | fails |
| 7-981 | `--color never` removed | fails |
| 7-981 | `--disable shell_tool` removed | fails |
| 7-981 | `--disable hooks` removed | fails |
| 7-981 | `--disable plugins` removed | fails |
| 7-981 | `--disable apps` removed | fails |
| 7-981 | `--disable multi_agent` removed | fails |
| 7-981 | `--disable multi_agent_v2` removed | fails |
| 7-981 | `forced_login_method="chatgpt"` removed | fails |
| 7-981 | `approval_policy="never"` removed | fails |
| 7-981 | `web_search="disabled"` removed | fails |
| 7-981 | `mcp_servers.freesail.required` removed | fails |
| 7-981 | `default_tools_approval_mode="approve"` removed | fails |
| 7-981 | the tool time-out made equal to the bridge's wait | fails |
| 7-981 | `CODEX_API_KEY` taken off the list of variables withheld | fails |
| the player's seat's test | the loop that withholds them removed from `agent_ready` | fails |
| 7-982 | "A seat costs the owner money." dropped from the brief | fails (and the trunk's own test in `test_director.py`) |
| 7-982 | "Where the game has a harbour" dropped | fails |
| 7-982 | the door's paragraph said in every game | fails |
| 7-982 | "uses the owner's ChatGPT plan" put in the door's paragraph | fails |
| 7-982 | `via codex` put back in the seat form's words for every director | fails |
| 7-983 | `_ask_owner` taken off `DOORS_THAT_BUILD_A_REPLY` | `test_every_door_that_builds_a_reply_...` fails |
| 7-983 | the token no longer kept from the tool's own road (`and not token` removed) | fails: the token written while the owner's reply is awaited, and at the station, was lost |
| 7-984 | the bridge's arguments joined by hand, not `json.dumps` | fails |
| 7-984 | the voyage check (`entry[0] is not parent`) removed | fails: the launch was admitted into the next game |
| 7-985 | the control-character check removed | fails |
| 7-985 | `ValueError` at the launch no longer said in words | fails |
| 7-985 | a failure of any other kind leaves the reservation held | fails |
| 7-987 | the seat marked as told though no director is at its station | fails |
| 7-986 | the sign-in asked on the clock's thread again | fails |
| 7-987 | a save's seat served as any other | fails |
| 7-988 | `get_brief` listed by every bridge | fails |
| 7-988 | the launched bridge's instructions told to every bridge | fails |
| 7-989 | the harbour's list of doors two again | fails |
| 7-981 | `agents.enabled=false` removed | fails |
| 7-981 | `agents.enabled` written as a string, `"false"` | fails |
| 7-980 | the sentence that the station is the model's own taken out of the opening | fails |
| 7-996 | the picture the page posts also kept in a file beside the game (no picture's suffix; found by its first bytes) | fails |
| (a test, no truth's number) | the launcher's reading-back of its settings no longer refuses | fails |
| (a test, no truth's number) | the exit code no longer told to the director | fails |

**The other doors are as on the trunk.** By the trunk's own tests, untouched: against d25ecbf7 the four trunk test files this branch touches have **no line removed or changed**, only lines added (`git diff d25ecbf7 -- <file>`: `tests/test_director.py` 0 removed, `tests/test_harbour.py` 0, `tests/test_mcp_server.py` 0, `tests/test_token_doors.py` 0).

- *The tool list a desktop seat is given:* `test_the_bridge_lists_package_27s_tools_with_their_own_words_and_say` and `test_the_bridge_runs_over_stdio_against_a_game_on_a_local_port` assert the trunk's list again. **The door's author had changed three assertions of those two trunk tests** (adding `"get_brief"` to the expected lists); they are put back to the trunk's, and the launched bridges' lists are asserted in truth 7-988.
- *The wait's ceiling and default:* `mcp_server.py`'s constants are untouched by the door (`git diff d25ecbf7` shows no change to them) and the trunk's tests of them pass untouched; truth 7-981 reads the ceiling as 14,400 s.
- *Admission by the API door and the local runner:* `tests/test_agent_api.py`, `tests/test_api_door.py` and the runner's tests are untouched and in the tiers.
- *The director's brief in a game without the door:* `test_the_seats_spending_is_in_the_directors_budget_line_and_its_brief_says_the_cost` is the trunk's to the character again (the author had changed two of its assertions), and truth 7-982 compares the whole brief with the three parts the trunk joined; the three constants' source text is identical to d25ecbf7's (compared by script).

**Where a test of the trunk's was changed: nowhere.** Tests of the door's author were changed: its three tests were renamed for the ruling on names (`test_a_director_at_an_mcp_door_has_a_session_started_for_its_numbered_seat`, `test_the_player_starts_a_session_and_answers_a_consent_question_from_the_harbour`, `test_in_the_browser_the_player_sets_and_starts_a_command_line_agents_session`), given docstrings, and the first has one expected phrase changed with the refusal's words and the readiness asked where the test stands; nothing else of them changed and none was weakened.

**The two things the owner values hold**, by tests with a stubbed program:

- a player seats a model from the harbour's control: `test_a_player_seats_a_model_from_the_harbours_controls_with_a_stub_for_the_program` (the request the page's button sends; the stub is really started by the harbour; the bridge the session would start is given the arguments read from the command line; the consent question is relayed and answered; the station is held; stopped, it is released), and the author's own test of the same and of the page in Chromium;
- a director seats a model: `test_a_director_seats_a_model_through_the_door_with_a_stub_for_the_program` (the order, the harbour's tending, the stub started, the bridge admitted under the seat's budget, the unseat), and the author's own;
- the time-out pair, 14,400 s and 14,430 s: truth 7-981 and the author's assertions.

## 6. What must be confirmed on the owner's machine

Nothing below was verified by this session, and nothing was guessed: each name is as the author wrote it. `docs/agents/Harness.md`, section 19c, carries the same list. **Since this list was written the lead has read the program's own listing from the owner's machine against the launch (18 December 2026): section 12 says which of these lines it settled and which stand open.**

- Subcommands: `exec`; `login`; `login status`, and that it exits 0 and prints `Logged in using ChatGPT` when signed in so; `mcp add` (the by-hand steps).
- Flags: `--ephemeral`, `--skip-git-repo-check`, `--ignore-user-config`, `--sandbox read-only`, `--color never`, `--model=<id>`, `--disable <feature>`, `-c <key>=<value>`.
- Feature names: `shell_tool`, `hooks`, `plugins`, `apps`, `multi_agent`, `multi_agent_v2`; and that with `shell_tool` disabled the session has no way to run a command.
- Configuration keys and values: `forced_login_method="chatgpt"`, `approval_policy="never"`, `web_search="disabled"`, `mcp_servers.<name>.command`, `.cwd`, `.args`, `.required`, `.tool_timeout_sec` (that it takes 14430 and is not capped below it), `.default_tools_approval_mode="approve"`; and that `--ignore-user-config` leaves no other tool server configured.
- Environment variables the program reads for a key or an endpoint: `OPENAI_API_KEY`, `CODEX_API_KEY`, `OPENAI_BASE_URL`, and whether there are others.
- That a final reply with no tool call ends an `exec` session.
- That the program reads each `-c` value as TOML: the bridge's argument list is written as JSON, and the two agree for every name the harbour passes (a control character, where they differ, is refused before the launch).

## 7. Item 11: what a stop leaves running

Measured on Linux (this session's machine), with `harbour.Door` itself and a stub in the agent's place that starts a child of its own; the stub either ends on the interrupt ("polite") or ignores it and is ended outright after six seconds ("deaf"); the child is either **the game's real bridge** (`python -m freesail.agents.mcp_server`, idle on its input, pointed at a closed local port) or a process that ignores its input and sleeps.

| The stub | Its child | The stop took | The child, 0 s, 1 s and 5 s after |
|---|---|---|---|
| polite | the real bridge | 0.5 s | gone, gone, gone |
| deaf | the real bridge | 6.1 s | gone, gone, gone |
| polite | a sleeper | 6.0 s | running, running, running |
| deaf | a sleeper | 12.0 s | running, running, running |

So the bridge ends with its agent, by its input closing, however the agent ends. A child that does not read its input is left running, and while it lives it also holds the pane's pipe open: the door's reader never sees the end, the stop waits its six seconds for the reader, and the pane never prints its "has ended" line (the door's state is right all the same: *stopped*).

**Not measured:** a bridge in the middle of a held call (its wait is polled in two-second slices on a worker thread, so it should end within a slice; no test here holds one across its agent's end); anything on Windows. **What would differ on Windows:** there is no interrupt to send, so the agent is ended outright at once (`terminate`), and gets no chance to close its children; the bridge should still end as its input closes; a sleeper would be left as here.

**The mend, proposed and not built:** on POSIX, start a session of this kind in a process group of its own and send the interrupt, and the ending, to the group; on Windows, a job object that ends with the agent. The first is about ten lines; it changes how the real program is started, which cannot be tried here, and the second is not small.

## 8. Item 12: what a seat's process can read from its environment

The session's process is given the harbour's whole environment less `OPENAI_API_KEY`, `CODEX_API_KEY` and `OPENAI_BASE_URL`, plus `PYTHONUTF8=1`, `PYTHONUNBUFFERED=1` and `PYTHONPATH` (the game folder first). So it can read everything else the owner's terminal had, among it:

- **the API door's key, where the owner keeps it in the environment** and not in the credential store: the four names `freesail/agents/api.py` reads (`KEY_ENV` and `OPENROUTER_KEY_ENV`: the game's own two and the two the SDKs read); and any other key or token the terminal holds for other tools;
- the game's own variables (`FREESAIL_SETTINGS`, `FREESAIL_CODEX_SEATS`, `FREESAIL_CODEX_EXECUTABLE`), the paths (`PATH`, the home and application-data folders), the user's name, and proxy and certificate settings.

The model at the seat has no shell and no file tool (if the switches hold), so it cannot read these itself; the agent's program can, and may pass them to what it starts. Whether it passes its environment to a tool server is the program's own and not known here. The game's bridge needs none of it: it is started with its folder as the working directory.

**Proposed (not built):** give the session an environment built from a list and not the whole: `PATH`; the home and profile folders the program finds its sign-in by (`HOME`, `USERPROFILE`, `APPDATA`, `LOCALAPPDATA`, `XDG_*`, and the program's own home variable, **a name to confirm**); the temporary folder; the system's own (`SystemRoot`, `COMSPEC`, `PATHEXT`, `LANG`, `LC_*`, `TZ`); the proxy and certificate variables the program needs to reach its maker; and the three `PYTHON*` the harbour sets. Everything else withheld, and above all every `FREESAIL_*` and every variable whose name holds `KEY`, `TOKEN`, `SECRET` or `PASSWORD`. A list is safer than a longer list of names to remove, and it needs the program's own listing of what it reads, which is owed from the owner's machine anyway.

## 9. Questions for the lead, and things seen and not built

1. **`get_brief` on every bridge, or on the launched ones.** The gate says the tool list a desktop seat is given is as on the trunk, shown by the trunk's tests untouched; the author's door listed `get_brief` on every bridge and changed those tests. I took the gate at its word: the tool, the branch that answers it, and the reworded instructions are the launched bridges' alone. The by-hand steps in `Harness.md` therefore tell the session to connect in its own words, since a bridge started by hand is the ordinary one. If the lead wants the tool on every bridge after all, it is one condition in `build_server` and one in `_call_seated`, and the three assertions.
2. **The harbour's refusal quoted to the director** names the program (section 4). Reword for the director, or leave.
3. **Identifiers and the module's name** (section 4).
4. **A second command-line agent as a sibling, not a copy** (seen, none built). What is particular to this agent is now gathered in `freesail/agents/codex.py`: the executable's names and its variable, the switch's variable, the sign-in check, the variables withheld, the confining set and `seat_command`, the opening words. What is general is in the harbour (`agent_ready`, the reservation, the tending, the pane, the consent relay, the replay rule), the desk (the numbered seat, the voyage's key, the player's launch) and the bridge (`get_brief`, `ask_owner`). So a second agent is a second small module with the same six names (`executable`, `seats_enabled`, `seat_refusal`, a sign-in check, `WITHHELD_ENV`, `seat_command`), and three places that would take the agent's key in place of the literal: the harbour's `kind == "codex"` tests (about ten), the settings' `doors.<key>`, and the seat form's `via (codex)`, whose captured word would become the seat's `door`. The opening words and the bridge's side need no change. Cheap to do with the second agent in hand, and better not guessed before its switches are known.
5. **Seen in passing, outside the scope, not touched:** a game loaded from a save that holds an **API** seat has the API door started for it by the tending, as on the trunk (the trunk's behaviour, the API door's and not mine to change); and the author's line in `Harbour.stations` that shows a released station as "stopped" changes the stations' table for every door (declared in 1b; its tests pass).

## 10. What was measured on which tree

Interpreter: **Python 3.11.18** (`/usr/bin/python3.11`) in an environment of its own, made for this work with `pip install -e ".[dev,server]"`: pytest 9.2.0, pytest-xdist 3.9.0, ruff 0.15.8, mcp 2.3.0, Playwright 1.66.0 with the machine's Chromium. The machine's own default interpreter is 3.13 and was not used for anything reported.

**The tree the gate is asked on is measured once, and its figures are not in this file.** The lead's word of 18 December 2026 is one measured tree: both tiers run once on the final tree, merged with the trunk as it then stood, and that hash named. A file cannot hold the figures of a run on the tree that holds it, so the counts and times of that run, shard by shard, are in the message that names the hash to the lead (which begins "From package 148:") and in the lead's record of it. Every reported run: `python -m pytest -n 4 -q -p no:cacheprovider` for the fast tier, the same with `--slow -m "slow and not pace"` for the slow tier, in shards (`FREESAIL_SHARD=i/n`), each shard on the tree as committed with nothing uncommitted, its hash written at the head of its log. Lint on the same tree: `ruff check .` and `ruff format --check .`, both clean.

**Earlier trees, for the record (none of them the reported one):**

| Tree | What ran | Result |
|---|---|---|
| 8994b1fd (the door before the mends) | the four named tests; `tests/test_knowledge.py`'s one test | fail, as the brief says; the fifth fails there too (section 2) |
| 6ed09d7 | fast tier, shard 0 of 2 | 5,025 tests, 1 failure (the fifth test, mended in 289ff4c), 3 skipped |
| 289ff4c (the trunk at ca1546c) | fast tier whole, 2 shards | 10,698 tests, none failing, 9 skipped; 37 minutes a shard |
| 289ff4c | slow tier whole, 4 shards | 867 tests, none failing, 9 skipped; 28 to 44 minutes a shard |
| 6a9f9f2e (the trunk at e95f9e32, which brought code) | fast tier whole, 4 shards; slow tier, shard 0 of 6 | none failing; stopped there when the lead's notes brought changes to the code |
| ab4b9c95 | started, stopped | the owner's decision changed the seat's words |
| 841abd9b (the trunk at 05478636) | fast tier whole, 4 shards | 10,824 tests, 2 failures of one cause, 1 skipped: the guard that every dotted name in the code is a placed kind of log line read the new setting's name as a kind (`tests/test_knowledge.py`, and truth 7-380 which calls it). Mended in the next commit (section 16); the slow tier was stopped there |

Two restarts of this session's machine and one time limit cut shards short on the way; a shard that was cut was run again whole, and no shard's result is counted twice. The table of changed copies (section 5) was run whole on the final code of the door (11a2e283, and the four rows added after it each on the tree it was added to), before the last merge of the trunk.

## 11. The independent reader, and what was mended on its findings

One independent reader read the mends (07ade70 against 8994b1fd) with the brief, reading only. Its findings, each taken:

1. Two tests set the owner's switch in the process's environment by hand, and it stayed set for the rest of the worker's tests. They use the test's own patching now, which puts it back.
2. The launcher's import of the bridge's module (not light, and absent without the `agents` extra) was made under the driver's lock after the station was reserved: a missing module left the station reserved, and for a director's seat was asked again every tending. The module is read in `agent_ready` now (off the lock, off the clock, before anything is reserved, a miss said in words); the command line is built inside the guarded part; **any** failure of a launch gives its reservation up; and the tending marks a seat as having no door whatever stopped its start. **This last touches the API seats too**: an unexpected error starting an API seat's door was raised to the clock every tenth of a second (the terminal's line each time), and is now told to the director once, as a refused start is.
3. A seat that a save held was marked as told although no director was at its station yet to hear it. It is told at the first tending that finds a director there.
4. Nothing pinned that the maker's three variables are really kept from the session. The player's seat's test reads the environment the launch is given.
5. The new test file was skipped whole on Windows. Only the tests that run the stub are skipped there now; the opening words, the switches and the names' tests run everywhere.
6. The owner's switch and the program are looked at again under the lock when a director's seat is started, since the asking can take seconds.
7. The opening's "You may decline with the answer tool" was untrue of a director's seat, which is asked no question: "Where you are asked, you may decline with the answer tool".
8. "with the game's own tools and no others" stated as fact what rests on the unconfirmed switches: "with the game's bridge as its only tool server", in the director's paragraph and the seat's result. (Narrowed again on the lead's note, section 12: "and gives it the game's bridge as a tool server".)
9. Two statements of this report corrected (1a's item 13; the telling of a save's seat), and a name in the launcher's docstring that did not exist.

Noted by the reader and left for the lead: the by-hand steps of `Harness.md` use two forms of the program the game's code never uses (`mcp add`, the interactive start); they are the author's, are on the list to confirm, and can be cut until the owner's listing arrives. And the director's brief now depends on the machine (the switch, the program found): a station's brief is not part of the log or of a replay's comparison as far as the tiers show, and it was not traced further.

## 12. The program's own listing, from the owner's machine (the lead's note of 18 December 2026, 06:18 UTC)

The lead sent what the door's author's session and the owner's machine reported of the installed program. It is data about a tool; this session still ran no such program. What was done with each point:

**A. The rules' stamp.** Noted. Nothing of it touches the branch: the playtest scenario that changed the play folder's stamp is not in the repository and was not asked for.

**B1. Every switch of the launch exists in that build.** Entered in `Harness.md` 19c as confirmed present, beside what stays open. No change to the launch.

**B2. The settings ride on a switch the build calls deprecated, read as TOML or, failing that, as a literal string in silence.** Said here and in `Harness.md` 19c: the bridge's whole definition and the three confining settings are given with `-c`, beside `--ignore-user-config`, and the program's own listing calls `-c` deprecated. Two things were built, each with a test:

- *The quoting.* The launcher now reads back, as TOML, every string and list it writes (`codex._as_toml`), and refuses to build a command line for a value that would not come back as it went. The one such case found: a character TOML's strings do not carry and JSON writes bare (the delete character). The harbour already refused it at the control (truth 7-985); the launcher refuses it itself now, for any other caller. Test: `test_a_value_the_settings_cannot_carry_is_refused_and_never_handed_over_to_be_misread`. For every other name the two readings agree (truth 7-984's seven names, the argv test).
- *A build that refuses.* A program that refuses a switch, a setting's value or a feature's name ends at once (codes 1 and 2 on the owner's build). That was already safe: nobody is seated, the reservation is given up, the pane keeps the program's words. The director's word of it now carries the code and says the program may have refused what it was started with: "The session started for MCP seat 1 ended (exit code 2: its program may have refused what it was started with). Its status and output are in the harbour." Test: `test_a_program_that_refuses_what_it_is_started_with_seats_nobody_and_its_exit_is_told`, with a stub that exits 2. A player's own launch shows the same in its pane, as before.

**Not built, and said plainly: a build that accepts `-c` and ignores it is not caught before the session starts.** Such a session has no bridge: it can take no station and is told nothing of the game, and the seat stays held and unadmitted. But it runs, with the opening words and whatever tools the program gives it, until it ends or is stopped. So "never a seat started unconfined" is **not yet met for that case**. The check that meets it is a question put to the program before the session, with the launch's own switches: what server it would load (the author reports that `mcp get freesail --json` with the generated `-c` options showed the loaded values) and what features it would have (`features list`). I did not build it, for two reasons: the form of both answers is not known to me, and a check written against a guessed form either passes what it should refuse or refuses every seat on the owner's machine, which would break the one thing the owner values in the door. **Asked for, to build it: the text those two commands print on the owner's build with the launch's switches given** (the server's entry as JSON; the features' list), names and paths blanked. With that, the step is small: in `Harbour.agent_ready`, beside the sign-in check and off the clock like it, refuse the seat in words unless the loaded server's command, arguments and time-out are the ones the launch wrote, the approval policy and the web search read as set, and every feature the launch disables reads false. It would also turn B3's dead session (a later build that has dropped a feature's name) into a refusal before anything starts.

**B3. The refusals' exit codes.** Used as above. The door reads no meaning into a particular code (the codes are one build's): any code but 0 is told with the same words.

**B4 and B5. What the session's agent is offered besides the bridge's tools is not known.** Taken as the rule for every word of this branch:

- (a) *No claim that the seat has the bridge's tools alone.* The two served sentences that said "with the game's bridge as its only tool server" (the director's paragraph where the door is enabled; the result of a seat held through the door) now say "and gives it the game's bridge as a tool server". The launcher's docstring, the tests' comments and `Harness.md` say "the one tool server the launch configures" and that what else the program offers is not known. `Harness.md` 19c has a part of its own, *What is known of the session's tools, and what is not*, which also says that a read-only sandbox does not keep the game's knowledge: a session that can read the game's folder knows what nobody at its station could. Section 8 of this report (what a seat's process can read from its environment) stands beside it.
- (b) *A check by the door, proposed and not built.* Where the program's event stream (`--json`) names the tools a session is offered, the door could read the stream's first events and stop a session that reports any tool outside the bridge's, telling the owner which. It needs the stream's form from the owner's machine, and it changes what the pane shows (events, not the program's plain words), so it is a step for the lead to rule on. It is not built.
- (c) *Features I would have the owner's session try disabling*, one at a time, since the program refuses the whole seat for a name it does not know. None is added to the launch here. For running commands: `unified_exec`, `unified_exec_tty`, `code_mode_host` (a seat needs no command; with `shell_tool` off these are the likeliest road left to one). For reaching outside the game: `computer_use`, `browser_use`, `browser_use_external`, `browser_use_full_cdp_access`, `in_app_browser` (a seat's only world is the game's). For reading files: `view_image` (it reads a file by its path). For writing or fetching: `image_generation`, `skill_mcp_dependency_install`, `workspace_dependencies` (each may fetch or install). For being steered by anything but the brief: `tool_suggest`. Left alone, with the reason: `sleep_tool` and `goals` (they read nothing of the game; a seat that waits is the bridge's business, but a sleeping tool does no harm), `mcp_connection_sharing` (not understood; to ask of the listing). And one thing no feature's name answers: whether the read-only sandbox lets the session's own tools read files under the game's folder. If it does, the remedy is not a feature but the session's working folder: start it in an empty folder of its own (the build lists `-C/--cd`), the bridge keeping its own `cwd` as now. That too is for the owner's session to try, not built.

**C. The hash.** Section 10 names the hash and the trunk it holds.

## 13. The live reading of the session's tools (the lead's note of 18 December 2026, 06:35 UTC)

The lead relayed a live audit from the owner's machine, made by the session that wrote the door: the door's own arguments, a throw-away game, the tools read from the session's first request, with and without the six `--disable` switches. Data about a tool on one build; this session ran nothing. The raw text is with the lead. What was done with each of the lead's six points:

1. **The six switches are load-bearing; the seat has no command tool on that build; it does not have the bridge's tools alone.** Entered in `Harness.md` 19c in those words: with the switches the agent is offered twenty-three tools of its program's own beside the bridge's nineteen and none that runs a command; without them the command tool and about a hundred app tools appear. Truth 7-981 already fails if any one of the six is lost; its reason is now a measured one. Section 12's "(a)" stands: no served word claims the bridge's tools alone.
2. **The image viewer reads a picture under the game's folder.** The rule is written where a later builder meets it (`Harness.md` 19c): nothing a station must not know is written under the game's folder as an image. **Truth 7-996 pins it**, on the lead's word and in the form proposed (`test_truth_7_996_a_game_played_and_saved_leaves_no_picture_of_itself_on_the_disk`, fast tier, four seconds): a station held through the bridge asks for the chart and the ship's view, which the page draws and the game hands on as pictures; the game is saved to a file and handed down; afterwards no file in the folders the game wrote to is a picture by its name or its first bytes, the repository holds no picture it did not hold before, and neither save holds the picture inside it. What it does not see: a picture written by a path the test does not play (the truth plays the chart and the ship's view, the two pictures the game handles today). The lead extended this package's numbers by 7-996 to 7-999 for it; 7-997 to 7-999 are not used.
3. **Whether the file patcher can write** was not shown by this audit; the probe of section 14 showed it refused, on that build.
4. **The collaboration tools, and a second agent that was never asked.** Built: nothing. Proposed, in the order I would take them:
   - *A feature to try disabling on the owner's machine* (named, not added): the six tools are offered though `multi_agent` and `multi_agent_v2` read false, so another name governs them. From the listing's names I cannot tell which; the question for the owner's session is which feature, switched off, removes the `collaboration.*` tools from the first request. If one does, it joins the six in `DISABLED_FEATURES` and truth 7-981's set, and this is closed at the root.
   - *The seat's opening words*, one sentence: built on the owner's word, section 14.
   - *What the bridge can detect*: nothing directly. A sub-agent that plays through the first one's session uses the same bridge process and the same seat: the game sees one station's calls. The bridge could not tell two minds behind one pipe. So detection belongs to the check of the tool list before the seat (point 6), not to the bridge.
   - *The cost*: a second agent spends the owner's account outside every budget the game keeps (the seat's samples count the bridge's calls only). That is the owner's to know; `Harness.md` says the station is the asked model's own and why.
5. **The other tools.** Agreed for the sleep, the wait, goals, the image maker and the user-message tools: they read nothing of the game. Two notes. The real clock lets a seat measure how long the game took to answer; no secret of the world is in that, but a seat can tell a paused game from a running one, which the bridge's own answers already say. And the three resource tools are harmless only while the bridge serves no MCP resources: that is a second rule for a later builder (a resource the bridge served would be readable by every seat's agent, whatever its station), written beside the first.
6. **How the door could notice a build that offers something else** (proposed, not built). The audit read the tools from the first request of a session run with `--json`. So: the door starts the session with the event stream on, reads events until the first request's tool list is seen, and compares the names with a list kept in `codex.py` (the bridge's own tools, read from the bridge, and the program's tools the owner has accepted, each with its reason). A name outside the list: the session is stopped before the model's first reply is acted on, the seat is not admitted, and the owner is told the name. Needed to build it: the stream's form on the owner's build (the event that carries the tools and how a nested catalogue shows in it), and a ruling on the pane, which would show events and not the program's plain words unless the door renders them. Two limits to say now: the nested catalogue was read by the audit from inside the code host, not from the first request, so the stream may not show nested names at all; and the comparison is made after the program has started, so it bounds what a seat is admitted with, not what a refused session could do in its first second. The earlier proposal (section 12, B2: ask the program what it would load, before any session) stays the first guard; this is the second.

## 14. A seat's agent can start another agent that plays through its bridge (the lead's note of 18 December 2026, 06:46 UTC)

A third probe on the owner's machine (the same build, the door's own command with all six switches, a throw-away game) showed: the file patcher is refused by the read-only sandbox and the approval setting (the scratch file unchanged); the image viewer refuses a file that is no image; and **the tool that starts another agent works**: a child agent was started, made a request of its own, and was offered all nineteen of the bridge's tools nested in its code host, with the tool that starts another agent among its own. So **a seat through this door is not confined to the model that was asked**: an agent that was never shown the consent brief nor asked can, through the first one's bridge, answer the owner's question, give orders, speak, opt out and stand the station down, on the owner's account. **The owner's decision** (18 December 2026, relayed by the lead word for word; asked "Shall package 148 stay unmerged until a seat cannot hand its station to another agent?"): "Don't hold package 148, let's use the words only for now, and list it as a known possible shortcoming."

**So, a known possible shortcoming of this door, in plain words: a seat through this door could hand its station to an agent that was never asked; nothing in the door or the bridge notices it; the seat's words alone stand against it.** It is carried fault 136 on the trunk (`docs/dev/CarriedForward-M7.md`). It is listed here and in `Harness.md` 19c, which is the page that says what the door does and does not confine; the harbour's page and the served words say nothing of confinement, so nothing is listed there.

**Built: the words.** `SEAT_PROMPT` says, straight after "you are free to decline": "The invitation is to you alone: if you take the station it is yours, and it is not to be handed to another agent or played through one, since no other has been asked." Truth 7-980 pins it, in both launches, and before anything is said of the brief (the table of changed copies has its row: the sentence taken out, the truth fails). No consent file is touched.

**For a later mend, not this hash** (points 1, 2 and 4 of the lead's note), from the code of this branch:

**1. What the door or the bridge can know.**

- *Established from the code.* The bridge is one process on one stdio connection, started by the agent's program from the launch's settings. Of its client it reads the handshake's name and version, once a connection (`mcp_server._client`), and of each call the tool's name, its arguments and the progress token; the MCP protocol puts no caller's identity on a call. So **if the child's calls come down the parent's connection, the bridge has nothing to tell them apart by**. If instead the program starts a second bridge process for the child, that process carries the same seat's number and key, and **the desk already refuses it**: "An MCP client is already connected to this seat." (`remote.py`; a player's launch the same). So a second connection is closed today, and the first is blind.
- *The door reads no event stream.* The launch does not ask for `--json`; the pane shows the program's plain output. Whether the stream carries a child's start is not known here.
- *The probe to ask for, in words to relay:* "With the door's own command and all six switches, against a throw-away game, with the event stream on: (i) have the child agent CALL one harmless tool of the game's (`state`), not only list them, and say whether the call returned the game's answer; (ii) say whether a second process of the bridge was started for the child (the process list while the child runs) or the child's call went down the first one's connection, and if a second was started what it printed; (iii) give the events of the stream, as printed, from the child's start to its end, with the names of their fields, and say whether an event names the child before the child's first request; (iv) say whether any field of the MCP call the bridge received for the child's call differs from a parent's (the request's `_meta`, a client name): the bridge can be run with its input logged for this."

**2. Candidates for switching it off at the agent's side** (for the author's session to try one at a time; none added to the launch):

- The feature names the lead has from the listing whose words fit: `runtime_agent_instances`, `subagent_thread_environments`, `multi_agent_v2_dynamic_tools`. The last is the likeliest by its name (the six tools are declared dynamically although `multi_agent_v2` reads false); the first, if a child is an "instance".
- Any feature in the listing with `collab` or `collaboration` in its name: the tools' namespace is `collaboration`, and a feature of that name would be their switch. I have not seen the listing and name none.
- A setting, if the build has one, that bounds agents' depth or number (a table for agents with a greatest depth or a greatest count of threads): a depth of nothing would refuse the first child. I do not know that this build has such keys; it is a thing to look for in the program's own list of settings, not a name to try from me.
- The test of each: the first request's tool list no longer holds the six `collaboration.*` names, and the seat still starts (exit 0, the bridge loaded).

**3. The other doors.**

- *The API door and the local runner:* the game's own loop holds the conversation and offers the game's tools and no others (`freesail/agents/`, the loop's tool list is the station's); the model has no tool to start anything. Known from the code; no probe needed.
- *A chat client the owner opens by hand over MCP* (sections 3 and 4 of `Harness.md`: the desktop app, and the code tab of the same app): these are whole agent programs of their own with their own tools, which the project configures nothing of. Whether one can start a sub-agent that reaches the bridge's tools is **not known and was never probed**; where the client has sub-agents and files, the same is to be expected in kind: one connection, and a bridge that cannot tell callers apart. `Harness.md` asks the owner to tell such a chat to use the game's tools alone; that is words.
- *No other command-line door exists* on this branch or the trunk: the only door at which the harbour starts a command-line agent, and the only opening words the game gives a session, are this one's. So there is no second opening to give the sentence to; a chat client's first words are the owner's own (the prompts `Harness.md` suggests for them say nothing of handing on, and are not changed here).

**4. What this report claims.** Nowhere that a seat through this door is confined to its station or to the model asked. On the one build probed, by three live probes relayed through the lead: no command tool with the six switches; no writing by the file patcher; pictures under the game's folder can be opened; another agent can be started and is offered the bridge's tools. Open: whether the child's calls are answered; one connection or two; what the event stream shows; which switch, if any, removes the six tools.

## 15. Numbers, and what is not built

**The truths' numbers.** This package's are 7-980 to 7-989 and, by the lead's extension of 18 December 2026, 7-996 (7-997 to 7-999 given and not used). On the day of this report the trunk also held three truths of the chart's coast step under 7-980, 7-981 and 7-983 (`tests/test_coast.py`), a collision the lead has ruled: those numbers are this package's, the chart's session renumbers its three to 7-990, 7-991 and 7-993 in its next hash, and nothing was renumbered or touched here.

**Not built, and why, in one place:**

- *The check for a build that accepts `-c` and ignores it* (section 12, B2): it needs the form of the program's own answers, and built blind it would pass what it should refuse or refuse every seat.
- *The check of a session's tool list from its event stream* (section 13, point 6): it needs the stream's form and a ruling on the pane.
- *Anything that notices a station handed on* (sections 14 and 16): the setting found on 18 December takes the tools away on the build probed and the words stand beside it; nothing notices a build that ignores the setting or offers such tools under another name. A known possible shortcoming, carried fault 136.
- *Item 11's mend* (a process group or job object for a child that does not read its input; section 7) and *item 12's proposal* (section 8), as before.

## 16. The setting that takes the agent tools away (the lead's note of 18 December 2026, 06:58 UTC)

After section 14 was written and the owner had decided for the words alone, the door's author's session found the setting, by live probes on the owner's machine relayed through the lead (the same build; each probe with the six switches, the read-only sandbox and the other settings; a throw-away game, a consent record already there; the station's brief asked for and nothing played; the tools read from the session's requests and its nested catalogue). **So that nobody tries these again:**

| Tried, beside the door's own switches | The program | The six *collaboration* tools declared |
|---|---|---|
| nothing more (the baseline) | exit 0 | 6 |
| `-c agents.enabled=false` | exit 0; the game admitted the seat; `get_brief` completed; the bridge's nineteen tools still offered (a second run) | **0** (and the list of agents' models gone too) |
| `--disable multi_agent_v2_dynamic_tools` | exit 0 | 6: no effect |
| `--disable runtime_agent_instances` | exit 0 | 6: no effect |
| `--disable subagent_thread_environments` | exit 0 | 6: no effect |
| `-c agents.max_depth=0` | exit 0 | 6: no effect |
| `-c agents.max_concurrent_threads_per_session=1` | exit 0 | 6: no effect |
| `-c agents.max_threads=0`, `-c agents.max_concurrent_threads_per_session=0` | exit 1 before any request: the setting "must be at least 1" | the seat refused whole |

With `agents.enabled=false` the agent is left, beside the bridge's nineteen: directly a sleep, a wait, the code host and the two tools to message or ask the user; nested, the file patcher (refused by the sandbox, section 14), the clock, the three goals tools, the image maker, the three resource tools, the tool to ask the user, and the image viewer.

**Built:**

- `agents.enabled` = `false` is in the door's confining settings (`codex.CONFINING_OVERRIDES`), written as the TOML boolean `false`, not a string. Truth 7-981's own copy of the set has it as a boolean read back from the command line by the test's own TOML reading, and fails with it removed and with it written as the string `"false"` (two rows of the table in section 5).
- The launcher now reads back every setting it gives, not only the strings and lists it writes from names: each `key=value` is read as TOML before it goes on the command line, and a launch with one that does not read is refused in words (`ValueError`, said by the harbour as "The door could not be started: ..."). The fixed settings are constants and cannot fail it today; the check is there for the one who adds the next.
- The setting's name is a dotted name in the code, and the lead's guard on the log's kinds (`tests/test_knowledge.py`; truth 7-380) reads every such name as a kind of log line to be placed. It is no line of the log, so its family `agents` is in `knowledge.NOT_KINDS` beside the module's name, with its reason. The log's own family for an agent's lines is `agent`, which the guard still holds. This was found by the fast tier on 841abd9b, not before it (section 10). **Narrowed since (section 17, item 1):** the family is no longer left out, only the one name.
- The sentence in the seat's words stays, as the owner decided: the setting does not replace it.

**The shortcoming's words, as they now stand** (`Harness.md` 19c has them): on the build probed a seat is no longer offered the tools to start or message another agent. It stays a known possible shortcoming that this is one build's answer; that the setting goes by the switch the program calls deprecated; that a build which accepts the setting and ignores it, or which offers such tools under another name, is not noticed by the door; and that a chat client opened by hand is as section 14 says. Section 14's first paragraphs describe the door before this setting and are kept as the record of why it is there.

## 17. After the readers: the hash that follows 45450b85 (the lead's list of 18 December 2026, 17:06 UTC)

Both of the lead's readers passed 45450b85 with findings and no must. This section is what was built on their findings, on the branch, in the commits after 45450b85.

**What ran on 45450b85, truly (section 10 was written under the rule before it).** By the owner's word of 18 December 2026 ("Adopt stage 1"; `docs/gates/README.md`, "What gates a merge, a night and a gate") a builder no longer runs the slow tier whole. On 45450b85: lint and format clean; the fast tier whole here in four shards (10,840 tests, none failing, 1 skipped); the slow tests of the code the package changed (86 in the files of the director, the harbour, the bridge, the knowledge guard, the API door, the agents, the doors that follow, the server, the local runner, the Python door, the browser probe, the observer, the visitor's name and the captains; 17 slow truths of `tests/test_known_truths.py` chosen by the words seat, door, harbour, mcp, director, brief, station, bridge, consent and settings), none failing; slow shards 0 and 1 of 6 whole, none failing, before the whole run was stopped by the new rule; the rest of the slow tier (the sailing, the physics, the charts, the ships, the rendering) left out. The push check was green on the second attempt: the first failed two tests of `tests/test_pictures.py`, which is carried fault 139 and not the door's.

**The items, each with its changed copy caught** (the table's manner, section 5: the file changed, the test run, the file put back):

| Item | What was built | The changed copy, and the test that fails on it |
|---|---|---|
| 1. The guard on the log's kinds had a hole | `knowledge.NOT_KINDS` no longer holds the family `agents`. A new set `knowledge.NOT_KIND_NAMES` holds the one name `agents.enabled`, and the guard (`tests/test_knowledge.py`, `code_kinds`) leaves out a name only when it is exactly in that set. The guard also asks that every name in the set is still written in the code, is placed nowhere, and is of no family that is left out whole. **The guard's file is changed by this:** old beside new, the old guard passes the reader's plant and the new one fails it | the reader's own plant, `"agents.closed"` written in `remote.py`: the guard fails and names it. The family put back beside the name: the guard fails |
| 2. The sign-in asked before every session | no code changed: the rule held and no test held it. A test with a stub whose answer is read anew from a file: a first session, the program signed out, the second refused and nothing started, signed in again and the third started; and the same for a director's two seats | the answer kept for the harbour's life after the first asking: the test fails |
| 3. A director's seat refused at the desk when no consent is on record | no code changed. A test: the seat given with consent on record, the record gone before the session comes, the desk's refusal in its words, nobody seated and no consent conversation begun, the seat not admitted | the desk's check removed: the test fails |
| 4. The read-back of the fixed settings | no code changed. A test: three fixed settings each written so as not to read (a string without its quotes, another language's boolean, a string never closed), each stopping the launch in words that name it | the read-back removed: the test fails |
| 5. The settings are text | no code changed. A test: a number, a list, nothing, a mapping and a boolean in place of the model and of the program's path, each refused in words; text kept with its blanks taken off | the check removed: the test fails |
| 6b. A line to a director's seat's session | **what is served changed:** such a session is started with nothing to read, and a line sent to it was answered "... is not running" while it ran. It is now answered "... takes no line from the harbour." (status 409 as before). A session that has ended is answered as before | the old words put back: the test fails |
| 8. A released station reads "stopped" for every door | a test with a bridge joined by hand, stationed, stood down | the phase's line removed: the test fails |
| 8. A director's API seat whose start fails in any way | a test: the start made to raise something that is no refusal of the harbour's own; the director told once, the seat not tried again in three tendings | only the harbour's own refusal caught: the test fails |
| 8. A value the platform will not carry, for the API door and the local runner | a test: the launch made to raise as the platform does for a NUL; said in words for both doors, no door listed | ValueError no longer said in words: the test fails |

**Item 6a (a player's pane saying "released" while its state says "running", inside the read-out window of package 128).** **What is served changed:** a session whose process is gone and which is not yet read out is said to be "ending" in the pane's words, never "starting", "released", "seated" or in its consent conversation. The test was written after the trunk was merged at 2dcb5725 (the window is package 128's): the reader held as package 128's own tests hold it, the state "running", the words "ending", and after the read-out the state "ended" with its code. The changed copy (the living session's words put back): the test fails. The merge met one conflict, in `Door.say`: both sides kept, so a session that is gone is answered "has ended" (package 128's words) and one that runs and takes no line is answered so (item 6b).

**Item 7:** section 11 now says "one independent reader".

**A small thing mended beside item 3, and served:** the desk's refusal there read "... no consent is on record for them Complete the consent step ...", two sentences with no full stop between them. It now begins with a capital and has its full stop: "No consent is on record for them. Complete the consent step at a regular game door before joining the director's MCP seat." The test of item 3 reads the join of the two sentences.

**Not in this hash, by the lead's word:** the session's processes ended as a group, and its environment built from a list.

**Item 9 (the lead's note of 17:18 UTC): on Windows no test started even a stand-in through the launcher.** The tests that start a stand-in skipped there, because the stand-in was a script with the interpreter on its first line, which Windows does not start by its path. The stand-in is now made by one function of the test file (`write_stub`): elsewhere than Windows the script as before; on Windows a native `.exe`, the small launcher that the packaging tools put before a console script, made in the test's own folder by the installer's own maker of them (`pip`'s copy of `distlib`), which starts the test's interpreter on the script it carries. The skip is taken out, so every test of the file that starts a stand-in runs on Windows (the six the lead named and those added since). The launcher's rule is not touched: `codex.executable` takes a native `.exe` alone on Windows, and the stand-in is one. Where the installer's tool is not to be found on a Windows machine the tests skip and say why.

*What Windows showed.* This machine is not Windows, so here only the making of the launcher's file could be tried. The check was therefore dispatched on this branch with Windows ticked, on 25f2adad (the commit before this paragraph was written; the two differ in this file alone): all six jobs green, and on the three Windows shards every test of `tests/test_outside_door.py` ran, 38 test cases, **none skipped** (12, 13 and 13 by shard; read from each shard's junit file). The lead's count of the skips on the trunk was fifteen test cases; with the tests this hash adds, nineteen tests of the file start or hold a stand-in, and all nineteen ran on Windows, by name and shard: `test_a_player_seats_a_model_from_the_harbours_controls_with_a_stub_for_the_program` (shard 0); `test_a_director_seats_a_model_through_the_door_with_a_stub_for_the_program` (shard 1); `test_truth_7_982_the_directors_brief_says_the_door_only_where_the_harbour_has_it_enabled` (shard 0); `test_truth_7_982_the_seats_form_and_its_refusals_are_as_before_and_name_no_maker` (shard 1); `test_truth_7_985_a_control_character_in_a_typed_name_is_refused_before_the_launch` (shard 2); `test_truth_7_985_a_launch_the_platform_refuses_gives_its_reservation_up` (shard 2); `test_truth_7_986_the_sign_in_check_of_a_directors_seat_is_never_made_on_the_clock` (shard 1); `test_truth_7_986_a_seat_whose_program_is_signed_out_is_told_to_the_director` (shard 0); `test_truth_7_987_a_seat_a_save_holds_starts_no_session_and_is_said_to_be_unseated` (shard 2); `test_truth_7_989_the_harbours_list_of_doors_names_all_it_starts` (shard 1); `test_the_argv_a_seat_is_started_with_is_what_the_launcher_built_and_json_is_toml` (shard 1); `test_a_program_that_refuses_what_it_is_started_with_seats_nobody_and_its_exit_is_told` (shard 2); `test_the_sign_in_is_asked_before_every_session_and_an_old_answer_is_never_used_again` (shard 0); `test_a_directors_seat_whose_model_has_no_consent_on_record_is_refused_at_the_desk` (shard 0); `test_a_line_sent_to_a_directors_seats_session_is_answered_truly` (shard 2); `test_a_released_station_reads_stopped_in_the_harbour_whatever_door_held_it` (shard 0); `test_a_directors_api_seat_whose_start_fails_in_any_way_is_told_once_and_not_tried_again` (shard 2); `test_a_value_the_platform_will_not_carry_is_said_in_words_for_the_other_doors_too` (shard 1); `test_a_players_session_gone_and_not_yet_read_out_is_not_said_to_be_a_session_still` (shard 1). The sign-in's five-second limit was met by the launcher on all three shards in this one run; a launcher that starts an interpreter is slower than a native program, so if one of these ever fails on a loaded Windows runner with the seat refused as signed out, that limit is where to look.

**The page and `freesail/ui/harbour.py` are changed by this hash** (items 6a and 6b), so `tests/test_harbour.py` was run here, where a browser is, with its in-browser tests (carried fault 145: the cloud's fast tier has none); on 25f2adad the file ran whole here with its in-browser tests, none skipped and none failing (the lead's correction of 18:42 UTC: thirteen of them skip in the cloud).

## 18. One small hash more: 092552c1 (the lead's note of 18 December 2026, 21:30 UTC)

Built on the trunk at 422d781a (the branch was wholly in it, so the merge moved the branch forward and made no commit). Four things.

**1. The exemption pinned.** A name added to `knowledge.NOT_KIND_NAMES` hid a kind the code really writes. The guard's test (`tests/test_knowledge.py`) now holds the set equal to the one name, so a new exemption is a change to the test. Old: the test read each name of the set and asked that it be written and unplaced. New: the same, and before it `assert frozenset({"agents.enabled"}) == K.NOT_KIND_NAMES`. The guard's file is changed by its mover again: it wants passing by another. Changed copy (the readers' plant: "boatswain.piped" written and added to the set): caught.

**2. The Windows stand-in skips where it would have raised.** Where the installer's tool carries no launcher for the interpreter's kind of machine it raises a ValueError beginning "Unable to find resource"; `make_launcher` in `tests/test_outside_door.py` turns that one into a skip with the reason in words, and lets any other refusal of the tool through as a failure. `test_where_the_tool_has_no_launcher_for_the_machine_the_stand_in_is_skipped_in_words` holds both, with stand-ins for the tool, on every system. Changed copy (the refusal raised again): caught.

**3. (a) A session's own processes are ended with it.** Only for a command-line agent's session; the API door and the local runner are the game's own programs and are as they were.

- *Elsewhere than Windows:* the session is started as the leader of a process group of its own. A stop signals the group (the program and what it started get the same Ctrl-C the program got before), and at the end of every stop whatever is left in the group is killed, also where the program itself had gone already.
- *On Windows: a job, not the process group's break.* The break reaches only console programs that share a console and listen for it, and the harbour's stop on Windows was already an ending and not a break; a job holds every child of a process in it whatever kind of program it is, and can be ended whole when the program itself has gone. The session's process is put in a job of its own straight after it starts; at every stop the job is ended.
- *Chosen so that the owner's working door cannot be stopped by it.* If the platform refuses any step of the job (made, given its limit, the process put in it), the session runs as before, with no job. The job is made with leave to break away, since without it the platform refuses a program that starts a child outside any job on purpose; such a child is then not ended. The job has no limit that ends anything when the harbour itself dies: that was not asked.
- *What a test cannot show, said plainly.* (i) On Windows the process is put in the job a moment after it starts and not before: a child the program starts in that moment is outside the job. The cure is to start the process held, put it in the job and let it go; I did not build it: a door whose held process was never let go would hang, on a machine I cannot try. (This sentence first said the platform does not document the call. That was wrong: starting a process held and letting it go is documented, and so is naming the job in the start's own attributes; see section 19.) (ii) Elsewhere, a child that makes a group or a session of its own has left the group and is not ended. (iii) Elsewhere, the session no longer shares the terminal's group, so a Ctrl-C at the server's terminal reaches it through the server's own closing (`Harbour.close`, called as the server stops) and not directly; a server killed outright leaves the session running, as it already did on Windows. (As first built this was true of one Ctrl-C only: a second made the runner leave without closing the harbour. Mended in section 19.)
- *The test:* `test_a_session_stopped_leaves_nothing_its_program_started_running`, two cases, on both systems: the stand-in starts a child that holds a line open to the test; the session is stopped from the harbour, in one case while the stand-in runs and in the other after it has ended of itself and left the child (as when the game has released its station: that path ends in the same `Door.stop`); the test reads the line closed, within a limit, and asks nothing of the code under test. Changed copies, here on Linux: the sweep at the stop removed; the sweep removed and the signal sent to the program alone; the session given no group: each caught. On Windows both cases ran and passed (shards 0 and 2); no changed copy was run there, so that the test would fail on Windows without the job is not shown (the stand-in's launcher may itself end what it started).

**4. (b) The environment, by taking out.** For the owner, in one line: *the outside program is started with everything the harbour's environment has, except the four names in which the game's own API door reads a key (`FREESAIL_API_KEY`, `ANTHROPIC_API_KEY`, `FREESAIL_OPENROUTER_KEY`, `OPENROUTER_API_KEY`); the program's own sign-in is not touched by this hash.*

- The one list is `api.OTHER_DOORS_KEY_ENV` (`freesail/agents/api.py`: the API door's two dialects; the local runner reads no key from the environment), read by the launch (`Harbour.agent_ready`) and held by a test against the names written out.
- `test_a_session_is_started_without_the_keys_of_the_games_other_doors_and_with_all_else`: the difference between the harbour's environment and the session's is exactly the names taken out, at the launch and at the sign-in check alike; every other variable arrives with its value. Changed copies: the keys left in; one dialect dropped from the list; a variable that is no key taken out as well; the session started on a list of what is let in: each caught.
- **To be read by the lead: three of the program's own maker's variables were taken out before this hash and still are.** Since the package's main hash (merged), `codex.WITHHELD_ENV` keeps `OPENAI_API_KEY`, `CODEX_API_KEY` and `OPENAI_BASE_URL` from the session, so that it runs on the owner's sign-in and never on a key. The note of 21:30 says the program's own maker's variables stay, every one. I changed nothing there: the owner's door works today with those three taken out, and putting them back would change how it signs in. It is the lead's or the owner's to rule.
- *In doubt, and left in:* `ANTHROPIC_AUTH_TOKEN` (the game reads it nowhere by name; a client library might of itself), `ANTHROPIC_BASE_URL`, `ANTHROPIC_LOG`, and every other variable of any maker.
- *Could this stop a working door?* I judge not: none of the four names is the outside program's own, and the game's bridge, which that program starts, reads no key.

**No served sentence changes in this hash.**

**What ran on 092552c1** (Python 3.11). Lint and format clean. The tests added or changed and the fast tests of the files changed (`tests/test_outside_door.py`, `tests/test_harbour.py` whole with a browser, `test_knowledge`, `test_token_doors`, `test_director`, `test_mcp_server`, `test_door_follows`, `test_settings`, `test_api_door`): 322 tests, none failing, none skipped. The slow tests of the code changed: the same 86 and 17 as in section 17 (`tests/test_outside_door.py` and `tests/test_token_doors.py` have none), none failing, none skipped; the rest of the slow tier left out. The check dispatched on this branch with Windows ticked: all six jobs green; on Windows 4,168, 3,597 and 3,330 tests by shard, none failing, and 42 test cases of `tests/test_outside_door.py`, none skipped. All nine changed copies of this hash fail their tests. The commit that adds this section changes this file alone.

## 19. After the reader of the small hash: 3fba6495 (the lead's list of 19 December 2026, 00:45 UTC)

One must of the reader's and two ruled musts by the lead, all elsewhere than Windows, and the mays. The lead's ruling on section 18's question is taken: the three variables of the program's own maker that the door already withheld stay withheld.

**1. A later stop never signals a group that is not the session's.** `Harbour.close` stops every door ever started, hours after some ended, and by then an ended session's number may have been given to an unrelated process. Before any signal to the group, `Door._group_left` now asks whose the number is: once the session's own process is reaped, a living process holding the number is another's and nothing is signalled (also where this process may not signal it); where no process holds it, a group of that number can only be what the session left, since a number is not given out again while a member of its group lives. `test_a_later_stop_never_ends_a_process_that_holds_an_ended_sessions_old_number`: a bystander leading its own group is given an ended session's number (put there by the test: the platform cannot be asked to give it out), the session is stopped again and the harbour closed, and the bystander then answers on its line. That a child the session left behind is still ended is held by the "ended of itself" case of section 18's test, which passes with the guard in. Changed copy (the number no longer asked about): caught. What stays open: the moment between the asking and the signal, in which the number could change hands; I know no way to close it from outside the platform.

**2. The doors are stopped however the server ends.** Both mains (`freesail/__main__.py`, `freesail/ui/server.py`) now run the server through `server.run_server`, which closes the harbour on the way out whatever ended the run (the runner returning, a second Ctrl-C, any exception) and takes the terminal's hang-up, where the platform has one, as the ask to end that the runner already answers in an orderly way. So: one Ctrl-C, two Ctrl-C, the terminal closed, and a signal to the server's whole group all stop the sessions. A server killed outright stops nothing, as before and as on Windows; and a third Ctrl-C during the closing itself can cut it short. Tests: `test_the_harbours_doors_are_stopped_however_the_server_is_ended` (the runner stood in for, ending four ways; both mains read to run the server through `run_server` and nothing else) and `test_the_terminal_closed_is_taken_as_the_ask_to_end`. These hold the wrapper with a stand-in for the runner; no test starts the real server and presses Ctrl-C twice. Changed copies (the harbour not closed on the way out; the harbour's main running the server itself; the hang-up not taken): each caught.

**3. What the program started is given time to leave.** After the program's own process has ended, the harbour asks whether anything of the session's is left and gives it `GROUP_GRACE_S`, two seconds, to go of itself before ending it; on Windows the same, asked of the job. `test_what_the_program_started_is_given_time_to_leave_before_it_is_ended`, on both systems: a child that finishes its leaving in three steps, one each time the harbour asks, is not cut off. Changed copies (ended at once; a grace of no length): each caught. *Whether a save can be left half-written by this:* not by the bridge's ending. The bridge writes no save. Its release is one request to the game, and the save that a release can bring is written by the server's own process (`Desk._saver`), which finishes it whether or not the bridge that asked still lives. So for the bridge's being ended the save is whole or not there. The save file itself is not put in place in one move (`replay.save_to_file` writes it where it stands), so the server's own death in mid-write can leave half a file; that is the trunk's and not changed here.

**The mays.**
- *Built:* the group or the job is ended before the session's last lines are waited for, so a child holding the pipe no longer adds the six seconds. Where the program has left the group it was started in, the interrupt goes to the program's own process. On Windows the job, its limit and all the library's set-up are made before the process is started; only the opening of the process and its putting in the job lie between the start and its being held.
- *Corrected:* section 18's reason for not starting the process held (above).
- *Not done, and why:* whether the SDK's versions 1.13 to 1.16 read a token variable of their own was not checked, since those versions are not on this machine and this work reaches no network; no name was added. The version here, 1.17.0, reads `ANTHROPIC_AUTH_TOKEN` of itself only where no key is passed to it, and the door always passes one.
- *Said, as asked:* taking the four names out of the session's environment is a courtesy and not a wall. A process of the same user can read the harbour's own environment from the platform (the reader did, on Linux), and the credential store is open to any process of that user.

**No served sentence changes.**

**What ran on 3fba6495** (Python 3.11; the trunk merged first at eb4ff728, and again at 2351e89e after the runs, documents only). Lint and format clean. The tests added or changed and the fast tests of the files changed (`tests/test_outside_door.py`, `tests/test_harbour.py` whole with a browser, `test_knowledge`, `test_token_doors`, `test_director`, `test_mcp_server`, `test_door_follows`, `test_settings`, `test_api_door`, `test_server`): 386 tests, none failing, none skipped. The slow tests of the code changed: the same 86 and 17 as in section 17, none failing, none skipped; the rest of the slow tier left out. The check dispatched on this branch with Windows ticked (run 50427264321): all six jobs green; on Windows 3,336, 3,651 and 4,119 tests by shard, none failing, and 46 test cases of `tests/test_outside_door.py`, none skipped, the five new tests and both cases of section 18's among them. All six changed copies of these mends fail their tests, and section 18's nine still do, here on Linux; none was run on Windows.

**Not in this hash:** the reasoning effort of the outside program's seat (the owner's notes of 19 December) and the reading of the reviewer's pending wait (the lead's note of 21 December). They follow in a hash of their own, so that these mends are not held by them.

## 20. Part A of the lead's list of 21 December 2026, 21:41 UTC: aa6c7220

One must of the reader's on 3fba6495, two more ruled built, and the two mays. This hash is Part A alone: the reasoning effort, which I had already built and pushed (1fe3ba77) when the lead's order of work arrived, is taken out again by a revert (7db4a6cb, nothing rewritten) and comes back in its own hash.

**The must: a group is done with once, when the session's program ends.** Section 19's guard asked whose the number was only of a living process; a group whose leader had gone (a process that takes the old number, makes its own group, starts children and exits) was still taken for what the session left, and ended. Built as ruled, both halves:
- *The flag.* `Door._group_done` is set once the session's own process has been reaped and its group has been found empty or has been sent the kill; after that the group is never asked about nor signalled, by any later stop or by the harbour's close. `_end_group` does the whole of it under a lock and sets the flag whatever happens within.
- *The waiter.* A small thread (`Door._waiter`, `_wait_out`) waits on the program's own process and then runs the group's ending, with the same grace. It does not depend on the reader of the session's output: a child holding the pipe open keeps the reader and not the waiter. So what a session leaves is ended when its program ends, not at whatever stop comes later; a stop joins the waiter (bounded) and, where the program is known to have ended, runs the ending itself, which the flag makes harmless a second time.

Tests, none needing root: `test_a_later_stop_never_ends_a_group_that_took_the_number_after_its_leader_left` (a stand-in makes a session of its own, starts a child and exits; an ended door's number is pointed at that group by the test; the door is stopped again and the harbour closed; the child then answers on its line) and `test_what_a_session_leaves_is_ended_when_its_program_ends_with_no_stop_asked` (the program exits leaving a child; nothing is stopped; the child's line is read closed). Section 19's test of the old number now also reads that the door asks nothing of the group again. Changed copies (the group asked about again after it is done; no waiter): each caught.

*What stays open.* Between the program's end and the waiter's ending of its group lie the grace (two seconds, asked every twentieth of a second) and, at the last, the moment between the asking and the signal. In that window the group's number is still held by what the session left, if anything is left, so it cannot be given out again; where nothing is left the group is found empty and nothing is signalled. The one case left is a group that empties and whose number is taken again by a new group between one asking and the kill: microseconds, and I know no way to close it from outside the platform.

**Ruled built, 1: the closing is not cut short.** `server._close_unbroken`, in the main thread, sets the interrupt, the terminate and, where the platform has one, the hang-up to be ignored before the harbour's closing, and puts the handlers back after it; an interrupt that lands while they are being set is taken and the setting done again. *What bounds the closing while the signals are ignored* (the lead's question of 22 December): the harbour waits for its doors' stops for `CLOSE_WAIT_S`, twenty-two seconds, in all and not for each, and then goes on whatever they have done; each stop runs on a thread of its own that the closing leaves behind if it has not ended (a daemon thread, which does not keep the process). A stop itself asks (the interrupt; on Windows the terminate), waits six seconds, kills, and waits six more, then ends what the session left within its grace and waits six for the last lines, so a program that only a kill ends is ended within the bound; one that even the kill does not end (not seen, and not a thing a test here can make) costs the closing its twenty-two seconds and no more. After the wait come the releases of the stations a player's sessions held: calls within this process to the game's own desk, each writing a save, with no outside program and no network waited for; they are not timed, and are as long as a save is. So the terminal is deaf to Ctrl-C for at most about twenty-two seconds and a save or two. `test_the_closing_of_the_harbour_is_not_cut_short_by_a_further_signal` raises each of the signals from a stand-in harbour's close and reads the close finished and the handlers back. Changed copies (the signals not ignored; the handlers not put back): each caught. *The console line, mine to choose:* where a door is still running, the closing says once, before it starts, "FreeSail: stopping the doors still open; a moment." Nothing is printed where no door is open.

**Ruled built, 2: the doors are stopped together.** `Harbour.close` stops every door on a thread of its own and joins them within `CLOSE_WAIT_S` (three of the stop's waits, the grace and two seconds: the longest a single stop can take, with room), then lets go the seats in order as before. `test_the_harbour_stops_its_doors_together_when_it_closes`: three stand-in doors whose stops meet at a barrier of three, which no one-after-another closing can pass. Changed copy (stopped one after another): caught.

**The mays.** *The grace waited twice:* cured by the flag; the second caller finds the group done. *On Windows a job made before a start that fails was never closed:* the start is now wrapped, the job ended and the error raised again.

**What held, not disturbed:** a stranger with a living leader is left alone; a child left is ended; the doors are stopped for one, two and three Ctrl-C, the hang-up, the terminate, an unhandled error and a program that ignores Ctrl-C; the waits are bounded; the grace; the Windows job's asking; the bridge writes no save. The tests of sections 18 and 19 pass unchanged but for the one added line above.

**No served sentence changes.** One line is new on the console (above); it is not served to a page or a model.

**What ran on aa6c7220** (Python 3.11; the trunk merged first at fa5b756f). Lint and format clean. The tests added or changed and the fast tests of the files changed (`tests/test_outside_door.py`, `tests/test_harbour.py` whole with a browser, `test_page_keys`, `test_knowledge`, `test_token_doors`, `test_director`, `test_mcp_server`, `test_door_follows`, `test_settings`, `test_api_door`, `test_server`): 399 tests, none failing, none skipped. The slow tests of the code changed: 90 and 17, none failing, none skipped; the rest of the slow tier left out. The check dispatched on this branch with Windows ticked (run 50907515161): all six jobs green; on Windows 3,341, 3,656 and 4,124 tests by shard, none failing, and 50 test cases of `tests/test_outside_door.py`, none skipped, the four new tests among them. On Windows the question of what a session left is asked of the job and no number is used, so the two tests of the number pass there without proving the guard, which is the other platforms'; the waiter, the unbroken closing (interrupt and terminate; Windows has no hang-up) and the doors stopped together are proved on both. All five changed copies of this hash fail their tests, the six of section 19 still do and those of section 18 that still apply do, here on Linux; none was run on Windows. One row of section 18's (the sweep removed together with the stop's signal sent to the program alone) is dropped: after the waiter it is no longer one change with one meaning; its two halves are each still caught by rows of their own.

**Not run:** the whole fast tier here, the rest of the slow tier, any real program of any maker, any real server with Ctrl-C pressed at it (the wrapper is held with stand-ins, as in section 19).
