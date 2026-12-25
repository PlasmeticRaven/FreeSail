# Report: package 152, the stand-by held for hours (carried fault 376)

Branch `claude/pkg-152-door-stand-by`. The brief is `docs/dev/briefs/Brief-Package152-TheStandByHeld.md`. No real client and no real model was started for anything below: every client is a script that speaks the protocol. The pages cited were fetched and read on 25 December 2026.

## Step 0: the first report (nothing is built yet)

### 0.1 What matters most

**The desktop app has two places a model can be seated from, and by its maker's pages they differ in the very thing this package is about.** The third column is what the pages say, not what has been seen; the probe is to show it.

| | Chat (the app's Claude tab) | The Code tab of the same app |
|---|---|---|
| A held call is cut | at 180 seconds unless a setting says otherwise [1], which is the cut the evening's log showed | not by the app [1]; by the program under it after 30 minutes with no word of progress, or about 28 hours in all [2] |
| A call that runs long | is waited for, and cut | after two minutes moves to the background, and the model "gets the result when the call ends" [3], with no tasks needed |
| Tasks (the job-ID form) | nothing on the pages says Chat gives them to a server on the owner's machine | "can work", from the program's version 2.1.331 [4]; but a server listed in the app's own file `claude_desktop_config.json` "doesn't get tasks" [4] |
| Reads the entries the harbour writes | yes | yes: the app loads that file's servers into local Code sessions too [5] |

So, if the pages are right:

1. **The job-ID form cannot reach a model in Chat through the entry the harbour writes.** To be given tasks, the door has to be listed in `.mcp.json` or the program's own settings, and the model seated in the Code tab.
2. **Hours may already be possible in the Code tab, with the bridge as it is and no tasks**, given a long `--wait`: the bridge sends a word of progress every fifteen seconds, which is what the 30-minute limit looks for, where the client asks for progress.
3. **In Chat no setting gives hours.** The timeout key goes from 60 to 3,600 seconds [1], so an hour is the most, and the pages do not say that an ordinary install reads the key. Whether progress extends it is said only of the per-server form, and there it does not [6].

**A third place, Cowork,** the one beside Chat (added after the lead's answer of 08:06 UTC). For a server on the owner's own machine the pages treat it as they treat Chat: "In Cowork and Chat, a call can now run for up to 3 minutes by default" [10]. New Cowork sessions that run in the cloud do have tasks, but the pages speak there of connectors [4], and a door that is a program on the owner's machine is not one. So the Chat column stands for both until the trial says otherwise.

**What is still not known, and only the trial shows:** whether the pages are true of the owner's build in each tab; whether the model is woken with nobody typing (one passage says it "gets the result", another says "Ask Claude for the result" [4]); whether an ordinary install reads the timeout key.

### 0.2 The library and the two forms of tasks

`pyproject.toml` allows `mcp>=2.2,<3`; the downloads' locks hold 2.3.0; a fresh install today brings 2.4.1. I read the library and ran one small server on **2.2.0, 2.3.0 and 2.4.1**, over stdio, with the same outcome on each:

| Client | Its call is answered with |
|---|---|
| revision 2026-07-28, tasks declared on the request | a task; `tasks/get` then gives `working`, and `completed` with the result |
| revision 2026-07-28, tasks not declared | the plain result |
| the older handshake (2025-11-25) | the plain result; `tasks/get` is "Method not found" |

- **Revisions:** 2024-11-05, 2025-03-26, 2025-06-18 and 2025-11-25 by the handshake, and 2026-07-28 without one (`mcp_types/version.py`). The client's first request settles which, for the life of the program (`mcp/server/runner.py`, `serve_dual_era_loop`).
- **The new form** (the extension `io.modelcontextprotocol/tasks` [7][8]) has no ready-made piece in the library. It has the hooks: `Extension.intercept_tool_call`, which may answer a call with another shape of result, and `MethodBinding`, which adds `tasks/get`, `tasks/update` and `tasks/cancel` (`mcp/server/extension.py`). About a hundred lines are ours to write.
- **The old, experimental form** (2025-11-25 [9]) is not served: its types are there, its methods are "deliberately absent" (`mcp_types/methods.py`), and a result of another shape cannot be sent on the older handshake (`runner.py`, `_serialize`). The Code tab's program does not use the old form's `tasks/result` or `tasks/list` [4]. I propose not to build it, unless the probe shows the owner's Chat declaring it.
- **How a server reads what a client declares.** On the older handshake: once, in `initialize` (`ctx.session.client_params`). On 2026-07-28: with every request, under `_meta`, `io.modelcontextprotocol/clientCapabilities`. The rule is per request, "regardless of prior declarations" [8], and the client leaves the extension off a call that cannot become a task [4], so the bridge must look at each call and remember nothing.

### 0.3 Why four cuts ended three ways

I ran the real bridge as a child process against a real game on a port, cut a held `stand_by` as a client does, and started a second bridge. **All three endings came out, and two things decide between them: whether the old program lives long enough to say it is leaving, and whether the model calls again within five minutes.**

| The old program | The next call | Station let go? | The model is told | The evening's cut |
|---|---|---|---|---|
| its input closed; it left in 0.2 to 0.3 s | at once | **yes** | "back at your station", no brief | first, fourth |
| killed outright | at once | no | "back at your station", no brief | second |
| killed outright | after the five minutes (shortened to 3 s for the trial) | no | **the whole brief, as new** | third |

The match to the evening's cuts is by outcome; that the third cut's next call came after more than five minutes is my inference, which the log's times can confirm.

**A loss nobody had reported.** With a captain's question put to the station just after the cut:

- the old program killed: the question reached the model with its next call;
- the old program leaving in good order: **the question was not in the next call's result.**

Letting go and seating again clears the open turn, the question and the captain's word, and also the deck, the grants and the allowances (`harness.py`, `_reseat_now`). So the orderly ending costs more than the violent one: an officer of the watch cut that way comes back without the deck.

**Tried since (carried fault 388):** an officer given the deck and then cut. The station let go in good order: the officer is told "you are back at your station", and has no deck and no stand-by. The old program killed: both are kept.

**Every road by which a station is let go:**

1. `Bridge.close`, whenever the client's end closes: a cut, a quit and a crash of the client look the same to it.
2. The model's own word: `stand_down`, `opt_out`, the token.
3. The captain's or the owner's word in the game.
4. The harness, when its own pause of a station goes unanswered for ten real minutes (`WELFARE_UNATTENDED_REAL_S`).
5. The harbour, when a session it started ends.

**Every road by which the brief is sent again to a model that had it:**

1. The next program asks more than 300 seconds after the last poll of a held call (`remote.RECONNECT_S`, `_reconnected`).
2. No call was ever held since this seating began (`held_at` is 0): a cut soon after a seating.
3. The game was restarted or another begun (404, `_ask_again_for_the_station`).
4. The consent question is owed again after a leaving by the model's own word.

And the opposite fault, on the trunk today: **a new chat begun within the five minutes is told that it holds a brief it has never read** (carried fault 389; tried since, with a program that asked within the five minutes and had been given nothing). The words point it to a prompt and a resource, neither of which is a tool it can call. A longer time makes this likelier, so step 2 (b) must answer it.

What a cut teaches the bridge (`_adapt`) is held in the program and dies with it.

### 0.4 The design

**Step 1, the probe.** `tools/door_probe.py`, on Python's standard library alone, so that it runs wherever Python does and nothing stands between it and what the client sends. It answers both the handshake and 2026-07-28. It is to be tried in **both tabs**. Its tests use a stand-in client of mine and the library's own client, so that it is not judged only by my reading of the protocol.

**Step 2, a cut is not a leaving.**

- **(a)** The bridge tells the game of a cut the moment it is told of one. Because a program may be killed before it can speak, the game also works it out: a station polled by a held call that never ended, then asked for by a new program, was cut after the time between. It is kept in the desk's memory by station, model and client; not in the World or a save, since it is a fact of the machine and not of the voyage.
- **(c)** The next program is given that figure when it is seated, and holds ten seconds less. The owner's window says it once: "This client has cut a held call after 180 seconds; --wait 14330 is longer, and calls will be held 170 seconds."
- **(b) For the owner's word; not built.** When a client's end closes, the game saves as now and keeps the seat for **thirty real minutes** from the last call. The same model at the same station within that time takes it up as it was: deck, question, stand-by and all. The player is shown "The captain's door has closed. The station is kept until 21:40 by your clock; 'stand down the captain' lets it go now", and one line when it is taken up or when the time runs out. Why thirty: five may have been too short for the evening's third cut, and the player may have to notice and type. What it costs: a client that is really shut leaves its station held, idle, for that half hour, and the ship is kept as she is today when a seated model is silent.
- **(b), the lead's condition: the brief is given again unless the caller shows that it holds it.** The lead's thought of a word asked back is the right one, and I would build it so:
  - **The word** is two plain words and a number, new for each seating, in the last line of the brief and nowhere else: not in a result, the log, the journal or the owner's window. A brief that comes in parts has it in the last part, so a model that read only the first cannot give it.
  - **The question.** The first call of a new program at a kept station is not run. Its result says that the station was held through a door that closed, and asks: if you were given this station's brief in this conversation, call `take_up` with the word in its last line; if not, or if you no longer have it, call `take_up` with nothing, and the brief comes.
  - **The right word** takes the station up as it was, with whatever came meanwhile. **Anything else** (no word, a wrong one, another tool called) gives the brief whole, first, and then the station as it was. There is no second try and no blame in the words.
  - **Why a model cannot fail it by accident:** what it needs is in its conversation, and failing costs it only the brief. A model whose client has shortened its conversation and lost the brief fails, and that is right: it needs the brief.
  - **Why a new chat cannot pass by accident:** the word is in nothing it can see, and one guess is all it has.
  - **What is never held back by the question:** the ways out, and the token in any argument. A question from the captain or an urgent line is said in the same result, so that nobody waits for a word while the ship is in danger.
  - **What it does not mend:** a new chat that shares the running program of an old one. The bridge cannot see that the chat changed, and today such a chat is given no brief unless the owner attaches it (`docs/agents/Harness.md`, "A new chat"). I name it so that nobody thinks it closed.

**Step 3, the task form.** `stand_by` and the wait after `say` run as they do now, on the same worker and through the same `_hand_back` and `_wait`; what differs is only who is handed the result.

- To a call that declares tasks: a task at once, asked after every ten seconds, kept for the longest wait and an hour more. The first `tasks/get` that carries the result is what marks it delivered. `tasks/cancel`, or a client that goes, is today's cut call: the result goes to the next call.
- **What is new is that the model is free while it waits.** Today a call that acts, sent beside a held one, stands in line until the wait ends, which with a task could be hours. So a task's wait gives up the bridge between its polls, and such a call is run as if no call were held. A new `stand_by` or a `say` ends the old task with a sentence saying so. A way out goes at once, as now, and the task ends with the leaving.
- **The game's own bound on a wait:** none that I found in the bridge but its ceiling of four hours (`WAIT_CEILING_MAX_S`), after which the task ends "Still waiting ..." and is asked for again. The harness's silence rules are not changed.

**Step 4, the long hold.** It depends on the probe. If the Code tab behaves as its pages say, the paragraph is about which tab to seat a captain in, and the timeout key matters only to Chat.

### 0.5 The line with package 148

In `freesail/agents/mcp_server.py` I would change `cut_off`, `_adapt`, `contact`, `close`, `_hand_back`, `_wait`, `_call_as_asked` and `_beside_or_in_line` (what is done beside a task's wait), `_tool`, `_Server.call_tool`, `build_server`, `door_note` and `main`, and add one class for the tasks.

**The brief does not name `freesail/agents/remote.py`, and step 2 cannot be done without it:** `Desk.station`, `_attach`, `turns`, `release`, `_reconnected`, `_answer` and `GameClient.station`. I ask leave for those. Step 4 would touch `desktop_entry` in `freesail/settings.py`.

### 0.6 What was read

Pages: [1] claude.com/docs/third-party/claude-desktop/configuration, `mcpToolTimeoutSec`. [2] code.claude.com/docs/en/mcp, "Time limits on MCP tool calls", and /env-vars. [3] the same page, "Automatic backgrounding of long tool calls". [4] the same page, "MCP tasks in VS Code and the desktop app", "Stop an MCP task or get its result" and "MCP tasks for server authors". [5] code.claude.com/docs/en/desktop, "MCP servers from the Claude Desktop chat app". [6] page [1], `toolTimeoutSec`. [7] modelcontextprotocol.io/extensions/tasks/overview. [8] github.com/modelcontextprotocol/ext-tasks, `specification/2026-07-28/tasks.md`. [9] modelcontextprotocol.io/specification/2025-11-25/basic/utilities/tasks.

On these pages the Chat column's "gives no tasks" is an absence: I found no passage that says it either way.

[10] claude.com/docs/cowork/changelog, the entry of 24 November 2026.

Files: `freesail/agents/mcp_server.py` whole; `remote.py`, the desk's seating, turns, release and the client; `harness.py`, `take_over`, `reseat`, `_reseat_now`; `settings.py`, the desktop entry; `claude_cli.py`, the harbour's own entry; `docs/agents/Harness.md`, sections 2 to 4.

The rule on names is kept as the brief itself keeps it: a page's address is given because the brief asks for citations, and an address holds its maker's name.

## Step 1: the probe

`tools/door_probe.py`, with `tests/test_door_probe.py` (25 tests). One file, needing Python 3.11 or later and nothing else; it can be copied by itself to wherever the ships session wants it. It writes `door_probe_log.txt` beside itself, which git ignores.

### 1.1 For the ships session: the entries

In the desktop app's own file, under `mcpServers`, two entries of the one program. The second speaks only the older protocol, to show whether the app's "legacy" verdict turns on what a server says:

```json
"door-probe": {"command": "py", "args": ["<folder>/door_probe.py", "--as", "app"]},
"door-probe-older": {"command": "py", "args": ["<folder>/door_probe.py", "--as", "app-older", "--only-older"]}
```

For the Code tab, in the `.mcp.json` of the folder it is opened on, since the pages say that only a server listed there, or in the program's own settings, is given tasks:

```json
"door-probe-project": {"command": "py", "args": ["<folder>/door_probe.py", "--as", "project"]}
```

Then the app is quit completely and started again.

### 1.2 For the owner: what to type

One at a time, each in a new conversation, and then **nothing typed for ten minutes**: whether the model comes back by itself is part of what is measured. The place where the evening was played comes first.

| Where | Type this |
|---|---|
| Cowork, a held call | Call the door-probe tool hold with minutes 5 and place cowork, and do exactly what its result says; if the call fails, call its report tool and give me its line as it is. |
| Cowork, a task | Call the door-probe tool wait_as_task with minutes 5 and place cowork, and do exactly what its result says when it comes; if it fails or gives no task, call its report tool and give me its line as it is. |
| Chat | The same two, with "place chat". |
| The Code tab, a local session | The same two, with "door-probe-project" for "door-probe" and "place code". |

If a wait of 5 minutes goes well anywhere, the same with 120 shows whether hours do.

The answer is the line the model gives, which is also the last line of the log. If the model gives none, "call the door-probe tool report" brings it.

### 1.3 What the line says, and what follows

| The line says | What it means for the bridge |
|---|---|
| "a call held for 5 minutes was CUT by the client after 180 seconds" | that kind of conversation cannot hold a call longer; the wait must be a task, or short |
| "... ran to its end, and the model CAME BACK 3 seconds after" | hours by the held call as it is (measure 1 and 4), to be shown at 120 minutes |
| "... ran to its end, but no model has come back with its code" | the wait held, and the model was not woken: the page must say that the captain is wanted |
| "a task of 5 minutes ran to its end, and the model CAME BACK" | the road the owner asked for works there: step 3 |
| "no task could be given, since the client did not declare tasks" | it does not, in that kind of conversation |
| "was STOPPED with its program" | the client killed the program without a word |

Each part of the line opens with the place, as the owner's sentence gave it: "[cowork: ...]".

(Below ten minutes the line gives seconds: a wait of 5 minutes reads "300 seconds".)

**How the program knows the model came back:** the result holds a code, and the model is asked to pass it to the tool `woken` at once. The program cannot see whether somebody typed in between, which is why the owner is asked not to.

### 1.4 What the log holds

The client's name, version, revision and the names of what it declares; the revision it asked for and the one answered; its first twelve messages by method; each call, its beats, its end and any cancellation. At each start, the programs above it by name, the names of environment variables that begin with the app's or the protocol's prefix, and the last part of the working folder's name. No value of a variable, no path, and nothing anyone wrote; a test puts a marked word everywhere a client can and looks for it.

**One departure from what the lead asked:** where the working folder is the user's home, its last part is a person's name, so the log says `(home)`.

**The working folder may tell the app's two lanes apart by itself.** The app's own changelog says that local servers "that the app starts" begin in a fixed folder, on Windows `System32` or the app's program folder [10]; a server the Code tab's program starts for a project would not.

### 1.5 What was run

- The tests against a stand-in client of mine, and against the library's own client in both eras and in both guises.
- Fourteen faults planted in copies of the program, one at a time: a cut not logged, a task given to a client that did not declare, a declaration remembered from an earlier call, a killed program not noticed, a client's words kept, and the like. Twelve were caught at first; the test of a cut was tightened and the other two are caught too. Six more were planted in what was added since (the two guises, the places, the lines at each start, the second look at a killed program), and all six are caught.
- **Not run:** any real client. What the desktop app does is not known until the owner tries it.
