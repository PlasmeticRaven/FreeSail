# Report: package 152, the stand-by held for hours (carried fault 376)

Branch `claude/pkg-152-door-stand-by`. The brief is `docs/dev/briefs/Brief-Package152-TheStandByHeld.md`. No real client and no real model was started for anything below: every client is a script that speaks the protocol. The pages cited were fetched and read on 25 December 2026.

## Step 0: the first report (nothing is built yet)

### 0.1 What matters most

**The desktop app has two places a model can be seated from, and by its maker's pages they differ in the very thing this package is about.** The third column is what the pages say, not what has been seen; the probe is to show it.

| | Chat (the app's Claude tab) | The Code tab of the same app |
|---|---|---|
| A held call is cut | at 180 seconds unless a setting says otherwise [1], which is the cut the evening's log showed | not by the app [1]; by the program under it after 30 minutes with no word of progress, or about 28 hours in all [2] |
| A call that runs long | is waited for, and cut | after two minutes moves to the background, and the model "gets the result when the call ends" [3], with no tasks needed |
| Tasks (the job-ID form) | given to connectors, which are reached over the internet (0.7); nothing on the pages says a server on the owner's machine gets them | "can work", from the program's version 2.1.331 [4]; but a server listed in the app's own file `claude_desktop_config.json` "doesn't get tasks" [4] |
| Reads the entries the harbour writes | yes | yes: the app loads that file's servers into local Code sessions too [5] |

So, if the pages are right:

1. **The job-ID form cannot reach a model in Chat through the entry the harbour writes.** To be given tasks, the door has to be listed in `.mcp.json` or the program's own settings, and the model seated in the Code tab.
2. **Hours may already be possible in the Code tab, with the bridge as it is and no tasks**, given a long `--wait`: the bridge sends a word of progress every fifteen seconds, which is what the 30-minute limit looks for, where the client asks for progress.
3. **In Chat no setting gives a held call hours** (0.7 has the roads to a longer wait there). The timeout key goes from 60 to 3,600 seconds [1], so an hour is the most, and the pages do not say that an ordinary install reads the key. Whether progress extends it is said only of the per-server form, and there it does not [6].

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
  - **Which text gains the line.** The last line of the station's brief as the bridge gives it to the model, and no other text: after the situation and the first sample, in the first result, in `get_brief`, in the `brief` prompt and resource, and in the result of a consenting answer that goes on to a station, below the station brief it carries. The game makes the word and hands it to the bridge with the seating; the bridge adds the line as it serves the brief (`Bridge.brief_text`, `_outcome`). The game's own brief is not changed, nor the door's note in it, because that note is written in the save and the word must not be.
  - **The consent conversation is not touched.** Its brief, its questions, its reminder and what is told after an answer are other texts, made elsewhere (`consent.Conversation`, `Desk._begin_consent`), and no word of them changes. A model that is still in that conversation has no seating, so no word and no question about one.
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

### 0.7 Chat first: the longest wait it can be given (added 25 December, 08:25 UTC)

The owner's word through the lead: an hour is "far better than a minute and possibly sufficient if no other means is available", and it is for Chat "as much as the Code side, if not more". By the pages there are three roads, none of them tried:

| Road | The longest wait | The model brought back by itself | What it costs |
|---|---|---|---|
| **A. The bridge as it is, held a little under the cut** (`--wait 170`) | under 3 minutes | it must call again each time | nothing; about a third as many wakes as at 50 seconds |
| **B. The app's timeout key** | an hour at most | yes, the call simply returns | the app then counts the machine as managed, which changes more than the timeout (below) |
| **C. The door as a connector, answering with tasks** | hours; the pages name a seven-day limit [4] | yes: "Claude picks up the result when the task is ready" [11] | the game must be reachable from the internet, over HTTPS on port 443 [12] |

**B, the key.** `mcpToolTimeoutSec`, 60 to 3,600 seconds [1], is read from the app's managed configuration, on Windows the user policy key `HKCU\SOFTWARE\Policies\Claude`, as `REG_SZ`, at launch [13]. The two lines, **UNTRIED**, made up by me from that description (the pages give no command):

```
reg add "HKCU\SOFTWARE\Policies\Claude" /v mcpToolTimeoutSec /t REG_SZ /d 3600 /f
reg delete "HKCU\SOFTWARE\Policies\Claude" /v mcpToolTimeoutSec /f
```

After either, the app is quit completely and opened again. What is to be known before anyone runs them:

- **No page says that the ordinary app honours this key.**
- **Setting one key changes other things.** A policy, "even one that leaves the local configuration in place" [14], makes the app refuse WSL sessions, may leave shell commands in Code sessions able to "reach no host", and limits file downloads from SSH hosts. The pages are written for the app deployed by a company, so how much of this an ordinary install does is not known; but a session of this project that works in the Code tab could lose its network. It should not be tried while one is at work there.
- **It caps the Code tab at the same value**, where unset the app sets no limit [1].
- If the machine has any value under `HKLM\SOFTWARE\Policies\Claude`, the user's key is ignored entirely [14]. Look there first.
- If the key `HKCU\SOFTWARE\Policies\Claude` was not there before, the second line leaves it there, empty. To put things back as they were, it goes too; if it was there, it stays.
- A held call that long also needs the client to ask for progress: local servers' calls "end after 30 minutes without progress" [1]. The probe's log says whether it asks (`"progress": true`). So B has to be shown with a wait of 55 minutes, not of 5.

An hour "for servers that exchange files", with no key set, is not a road for us: file exchange is for remote servers listed by an administrator [15].

**C, the connector.** This is the job-ID form the owner asked for, in Chat itself. The bridge would have to speak HTTP as well as stdio, with its own sign-in, and something would have to carry the owner's game to the internet. That is a door from the internet into a program on the owner's machine: a matter of safety, and larger than this package's steps. **I do not propose to build it now.** The task form of step 3 is the same in either case, so nothing built there would be lost.

**What I recommend:** the probe first, in Chat and Cowork, with nothing set. If the cut is at 180 seconds there, road A is set at once, by a number in the owner's entry. Then the owner chooses between B's hour, with its side effects, and C's hours, with its exposure; or plays that one session from the Code tab, which by the pages asks for neither.

Pages: [11] claude.com/changelog/background-mcp-tasks-come-to-claude-code-on-the-web; it speaks of new chats "in the unified Claude experience". [12] claude.com/docs/connectors/custom/remote-mcp. [13] claude.com/docs/third-party/claude-desktop/configuration-format. [14] claude.com/docs/third-party/claude-desktop/mdm. [15] page [1], `mcpFileUploadsEnabled`: "the `http` entries of `managedMcpServers`"; that these are the servers the hour is for is my reading.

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

One at a time, each in a new conversation, and then **nothing typed for ten minutes**: whether the model comes back by itself is part of what is measured. The Chat side comes first, by the owner's word, with Cowork beside it, where the evening may have been played.

| Where | Type this |
|---|---|
| Chat, a held call | Call the door-probe tool hold with minutes 5 and place chat, and do exactly what its result says; if the call fails, call its report tool and give me its line as it is. |
| Chat, a task | Call the door-probe tool wait_as_task with minutes 5 and place chat, and do exactly what its result says when it comes; if it fails or gives no task, call its report tool and give me its line as it is. |
| Cowork | The same two, with "place cowork". |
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

## Step 2 (a) and (c): what a cut teaches is kept

Built, and **not yet named**: it waits for the ships session's merged tip, to be joined over first. Nothing of (b) is in it.

**What changed.** `freesail/agents/holds.py` is new: which cuts are believed, and which holds were cut. `remote.py`: `Seat.hold`, `Desk.cuts`, `Desk._held_under_the_cut` (called once in `station`), a few lines in `turns`, `reply` and `_answer`, and `GameClient.client_cut`. `mcp_server.py`: `cut_off`, `contact`, `_send`, `_hand_back`, and two small functions; the margin, the floor and the words for a length of time moved to `holds.py` unchanged.

**How it goes.** The bridge tells the game of a cut as soon as it hears of one. A program killed first says nothing, so the game also knows how long each call was meant to be held and when it was last polled, and works the cut out when the next program asks. That program is told the limit as it is seated and holds ten seconds under it. The owner's window says so, a brief sent then gives the wait as it is, and a model that is sent no brief is told in one sentence.

**A judgement to look at: not every cut is believed.** A person who presses stop, or closes the app, cuts a call too. Were one such cut kept, every later wait would be shortened to the moment somebody pressed a button. So a cut counts at once only within a second and a half of a whole half minute, where the known limits all fall (60, 180, 240, 3,600 seconds), and otherwise when a second agrees. A person's cut lands there by chance about one time in ten. Within the one program a cut shortens the wait at once, as before.

**What it does not do:** it never lengthens a wait again while the game runs; and it keeps a client's limit apart by the name the client gives, so two places of one app that give the same name share it.

**Tried with real programs:** the bridge as a child process set to `--wait 14330`, a real game on a port, a held call cut after 30 seconds, and a second bridge. Three endings: the cut told and the program killed; the program killed with nothing told; the program let go in good order. In each the second bridge held 20 seconds from the start and said so.

**A fault of my own, found and mended before this was pushed.** The game first looked at a cut's figure and not at whether the field was there, so a cut after 0 seconds was taken for an empty reply; where the captain's question had just opened the model's turn, it closed that turn unanswered. An older test failed 5 times in 16 on my tree and not once in 16 on the trunk, which is how it showed. Mended, it passed 24 of 24, and a test now holds that very case.

**Planted faults:** ten, one at a time (every cut believed; a wait's own end counted as a cut; the killed program not worked out; and the like). All ten are caught.

### A captain seated again has the ship (part of carried fault 388)

The ships session's finding, tried here on the trunk (92c2adec) and so: in a ship whose captain has an intent, the captain's station let go and taken again came back without the deck, `captain.seated` was False, and the rules' captain commanded her beside the seated one until the latter's first order. `start` gives a captain the ship by right of the station; `_reseat_now` did not.

Now it does, by the same few lines (`Harness._has_the_ship`, taken out of `start`), whoever is seated again, and the log says so as at the first seating.

**Old saves replay as they were played.** The act in the transcript carries a mark that this captain has the ship; an act without the mark, from a save made before, is replayed without it. A test takes the mark away and looks.

Three tests, `tests/test_captain.py`. All three fail on the trunk: two at the ship, the third because there is no mark there to take away.

**An officer seated again loses nothing of this kind.** The officer does lose the deck, and with it the captain's grants, allowances and general authority, and a question or word not yet answered (0.3). But nobody commands beside an officer: the deck goes back to the captain, whose it is to give, and the officer is told so. That is the seating's rule (package 37), and what makes it a loss is that a cut is taken for a leaving, which is step 2 (b). The master, the lookout, the watcher and the passenger have no deck to lose.

### What the game holds to before any cut is learned, and when it forgets

**Before a cut is learned** the bridge holds each call for the `--wait` it was started with: 50 seconds by default and in every entry the harbour writes, four hours for a session the harbour starts itself. Nothing is guessed about a client that has cut nothing. Its first cut shortens the wait for the rest of that one program, as before this package.

**A learned limit is forgotten when the game ends.** It is in the game's memory and in no save, so a game started again, or loaded, begins with the `--wait` once more. A new program, a new seating or a new chat does not make the game forget. The sessions the harbour starts itself are left out of all this, since their client's own limit is set above the bridge's.

## Step 3: the task form, designed and not built

It waits for the probe's trial in Chat. If no place the owner plays from gives tasks to a server on the owner's machine, there is nobody to build it for yet.

### 3.1 The rule

**There is one wait, and two ways to carry what it brings.** A `say` or a `stand_by` runs exactly as it does today, on a worker, through `_hand_back` and `_wait`. Only the last step differs: the result is returned by the call, or kept as a task's result until the client asks for it.

- **Who is given a task:** a call to `say` or `stand_by` whose own request declares `io.modelcontextprotocol/tasks`, on revision 2026-07-28. It is looked at on each call and never remembered.
- **When:** only once the wait has really begun. A call that ends sooner (the brief comes first, a part of a long result, a stand-by refused in words, a turn that was already open) is answered plainly, as to anybody. So a task always means "you are waiting".
- **Every other client** sees no difference at all, and no other tool is ever a task.

### 3.2 The model is free while it waits

Today a call that acts, sent beside a held one, waits for the bridge until the held one ends. With a task that could be hours. **The game already knows what to do with such a call:** an order, an answer or words of the model's own sent during a stand-by end it, open the model's turn, and run in it (`Desk._own_act`, package 66). It is only the bridge that keeps the call from getting there. So a wait carried as a task gives up the bridge between its polls, two seconds at most.

| Sent while a task waits | What happens to it | What becomes of the task |
|---|---|---|
| a read, a note in the journal, `shelve` | answered at once, as today | goes on |
| an order, an answer | run in the turn it opens, as the game does now | ends: "your stand-by ended at your own order; its turn is the one that order opened" |
| `say` | as today, and its own wait begins (a task of its own) | ends, with the same kind of sentence |
| `stand_by` for something else | replaces the wait (package 68) | ends: "replaced by your later stand_by" |
| `stand_by` for the same thing | continues the wait, and is a task of its own | ends: "continued by your later stand_by" |
| `stand_down`, `opt_out`, the token | taken at once | ends with the leaving's words |
| `hand_over` | taken at once | goes on |

An ended task is `completed` with a sentence, never `failed`: nothing went wrong. **The sentence brings no sample**, since the turn has gone to the call that opened it, and a model must not be shown one turn twice.

### 3.3 Nothing is lost, and nothing is given twice

- **Delivered** means that a `tasks/get` was answered with the result in it. The same question asked again gets the same answer, as the protocol wants.
- **A result is ready and the client has not yet fetched it, and the model sends another call.** Today the undelivered result is given first and the call is not run. With a task the client is about to fetch it (ten seconds at the most between its questions), and giving it as well would show the model its turn twice. So the call is not run, and its answer says that the stand-by's result is on its way and is to be read first. If the client has not asked after the task for three of its intervals, it is taken as gone: the result goes to the call in hand, as a cut call's does today, and a later `tasks/get` is told so in words.
- **`tasks/cancel`** is today's cut call. The task is `cancelled`, and what the wait then brings goes to the next call. It teaches nothing about a time limit, so `holds.Cuts` is not told.
- **Kept for** the longest wait and an hour more (`ttlMs`, five hours). After that it is dropped, unless it holds an undelivered turn; that is kept for the next call, whatever the clock says.
- **The program ends:** a task lives in the bridge, and ends with it. A `tasks/get` from a new program is told "unknown task", and what the model missed comes with its next call through the seating, better or worse as step 2 (b) is decided. By the pages the client then says that the outcome is unknown.

### 3.4 What the result is

Today's words in today's shape, with whatever was added to the open turn, and a result longer than one may be begins with its part 1 as any does. The bridge's ceiling stays at four hours: the task then ends "Still waiting ...", with what was logged, and the model asks again. While it waits, `statusMessage` carries what the progress notification says today, for the player to read.

The token scan does not change. The call that becomes a task has been scanned whole before the wait begins, and `tasks/get`, `tasks/cancel` and `tasks/update` carry nothing of the model's but a task's name. They are scanned for the token all the same, since the rule is every argument at every door.

### 3.5 Where it would be

One class for the tasks, in a file of its own, with the library's `Extension`: `intercept_tool_call` for the two tools, and `tasks/get`, `tasks/update` and `tasks/cancel`. In `mcp_server.py`: `_wait` (the bridge given up between polls, and a word when the wait has begun), `_beside_or_in_line`, and `build_server`. Nothing in the game: `remote.py`, `harness.py` and `tools.py` are not touched. It asks nothing of the library that 2.2.0 has not, and nothing in it knows whether the client is on the same machine, so it would serve a connector unchanged (0.7, road C).

### 3.6 What the tests would hold

A stand-in client that declares tasks and one that does not, over stdio with a real game: the wait as a task to its end; each row of the table in 3.2; a result fetched twice; a client that stops asking; a cancel; the token in each `tasks/` method; a way out beside a waiting task; and every existing test of a held call unchanged, which is what shows that no client of today works worse.

### 3.7 To be decided when the trial is in

1. **If a place wakes the model for a held call but gives no tasks** (the Code tab may, for an entry in the app's own file), step 3 brings that place nothing, and step 4's paragraph is what it needs.
2. **If a wait ends and no model comes back,** the game's window says so after a minute. **Allowed by the lead (25 December, 11:18 UTC) on three conditions,** and built with step 3, each with a test:
   - **In the owner's window only,** the page and the prompt: never in a model's reply, the ship's log or the inputs. It is a notice about the door and no event of the game, so a replay knows nothing of it.
   - **In the game's own plain words,** naming the station and no program or maker ("The captain is wanted on deck, and has not come."), once for a wait, and not again until another wait ends unanswered.
   - **It tells nothing the player has not earned.** What ended the wait is left out where the player's own station would not know it. The simplest way to keep this is never to say what it was, and I would build it so.

   How the game knows: the bridge has been given a turn (or the client has fetched the task that holds it), and no call has come for a minute. That is as true of a held call as of a task, so it serves a place that gives no tasks too.

### 3.8 Placed for later (the lead, 26 December 2026)

The probe's trial has ended (the ships session's, as the lead gave it; I have not seen the log). **The app's chat declares no tasks,** so the task form would bring it nothing, and by the pages an entry in the app's own file is given none in the Code tab either. No place the owner plays from today would use it. The design above stays for a client that declares tasks. The notice of 3.7, point 2, needs none and is built by itself.

## Step 4: the long hold, in words

What the trial measured: in the chat a held call was cut at 180.0 seconds, and a second later the app closed the door's program and started it again; the model made its next call by itself. In the Code tab a call was held for 300 seconds, to its end.

Only `docs/agents/Harness.md` changes, in section 3:

- **"How long a call is held", old:** "the harbour writes `"--wait", "50"` into every desktop entry it makes. **Why 50:** the desktop and Claude Code clients of the Western Islands run (October 2026) cut a tool call at sixty seconds whatever the progress notes say, and each cut cost the model its whole station brief again".
- **New:** the same, but "unless its settings say another number"; **"Why 50 when nothing is set:** some clients cut a tool call at a minute", with that run as the example, in the past; and a pointer to the next paragraph.
- **A new paragraph, "For the desktop app, set the wait to 150":** the two limits measured; where the number is set, and that one changed only in the app's own file is lost when the harbour writes the entry again; that a number over the client's cut is worse than a small one (added above the notice, on the lead's word: a setting of 14330 was found on the machine it was tried on); what 150 costs the model on a quiet watch (some twenty-four calls an hour); the kept station if a cut comes all the same; and the Code tab.

**No code.** The setting is there already (`doors.desktop.wait`), and the default stays 50, for clients that cut at a minute. No key of the app's is recommended: its timeout key was not tried. **Not tried either:** the bridge itself in the real app at 150 seconds, and a real cut met by the kept station.

**The measure, as it stands in the app's chat.** By the figures a stand-by at 150 seconds is not cut, and a cut costs no station and no second brief. But the model is still woken every 150 seconds, where the measure asks that it not be woken till something comes. In the Code tab hours look possible by the pages, and 300 seconds have been shown.

## The notice: a station that is wanted, and whose model has not come

The measure's point 4, for a client that does not bring its model back. Built by itself, above step 4, on the lead's ruling of 26 December 2026. In `remote.py`: `Desk._turn_is_open`, `has_not_come`, `_has_come`, `_call_is_answered` and three small ones, and four fields of the seat; the minute is `kept.WANTED_S`.

**What the owner sees.** Once in the game's terminal, *FreeSail: The captain is wanted on deck, and has not come.*; and the same words at the end of the station's line, on the page and at the prompt, for as long as it is so. On another ship the station is named with her. What ended the wait is not said, and neither is a program or a maker.

**What the minute is measured from: the opening of the station's turn**, by the real clock, and only a turn that opened while no call of the model's was being answered. That is a turn that a held wait brought (the wait ends in the same moment), and one that opened when nobody was waiting: the wait had come back with nothing, or had been cut, and the model did not go on. The harness looks at an open turn again and again, and that does not begin the minute anew.

**What counts as coming:** any call of the model's that reaches the game, a read as well as an order, and a new program that asks for the station.

**Said once, and taken back.** At the first call the words go from the station's line, and the terminal says *the captain has come*. The turn is then in the model's hands, and nothing more is said of it, however long the model thinks. The next turn that nobody comes to is said again. If the station is let go meanwhile, the words go with it, and nothing is said of a coming.

**Nothing of it is in the game.** It is the desk's memory, the terminal and the station's line. A test looks for the words in the log, the journal, the transcript, the model's turns, what the bridge was sent, the save and every file written, and finds them nowhere; the log's digest is the same before and after, and the game replays by both roads.

**For whom:** the seats the desk keeps when their door closes, so a model at a chat client's door, its door open or closed. Not a session the harbour started, a runner's or the API's door (whose program brings the model back itself), a director's seat, or a consent conversation.

**The trials were not run for it,** by the lead's condition: it changes nothing a station is told and nothing of when one is woken. By reading: the harness is not touched; the signal it gives the door wakes the door's wait as it did, before anything else is done; and no answer to a door has a new field.

**What it does not do:**
- A model that has taken its turn and then goes quiet in the middle of it is not told of: from outside it cannot be told from one that is thinking.
- A model that is standing by with no call open is not told of until a turn opens. Until then it is not wanted.
- A chat model that has just been given its turn by a held wait and thinks for more than a minute before its first call is said not to have come. The words are taken back when it calls.

**Planted faults:** thirteen, one at a time. Ten were caught. One, a reply that did not count as a coming, was hidden because the bridge always looks for an unread turn before it replies; a test now replies at the API without looking. Two change nothing that can be seen, since a second check stands behind each (which seats are counted; the minute begun only once).

## The harbour's word on a wait the chat would cut

On the lead's ruling of 26 December 2026. A setting of 14330 seconds had been found where the app's own file said 150: the next entry the harbour wrote would have had every quiet stand-by in the chat cut. Now, for any number over 170, the harbour says *The desktop client's wait is 14330 seconds. The app's chat cuts a call at 180 seconds and closes the bridge with it; 150 is under that.* It says it when the settings are kept, and under the entries when they are shown and when they are written. The field's help says the 180 and the 150 too, and that an empty field is 50.

**A word and not a limit:** the number is kept and written as it was set, since the Code tab reads the same entry and has held a call for longer. In `settings.py`: `long_wait_words` and `DESKTOP_WAIT_MOST_S`; two lines in `harbour.py` and two in `harbour.js`. `Harness.md` says it, and says too that a cut in the chat shortens the wait in the Code tab for the same entry, until the game is started again.

## The join of step 2 with the ships session's merged tip (312261d2)

**One conflict of text,** in `harness.py`, at the end of `reseat` and the head of `_reseat_now`. Both sides' lines stand whole: mine adds an argument (the captain has the ship), theirs the station's going home with its person and the journal of whoever has it now.

**One meeting the text did not show.** I had asked whether the station was a captain's before the act, and with theirs the act itself may bring a captain's station home (a save from before carried fault 318, whose station stayed in the ship where he let it go). So the mark goes by the post he has at home (`movement.own_post`), and the ship is given only where he is at his own station when seated. A test has both cases. On the desk's side nothing met.

**Their guard found two classes of mine ruled on by nobody.** `holds.Hold` and `holds.Cuts` are the desk's own and in no world, and are left off by name with the desk's other classes (`tools/checkpoint_names.py`).

**The mark against package 138's acts: saves made by each build, replayed here by each road.** The same small game (a captain stood down and another seated) was saved by the trunk (92c2adec), by the merged tip, by my own tip before the join, and by the join:

| Saved by | The mark | By its transcripts | By its acts |
|---|---|---|---|
| the trunk | no | as played | the log as played; the deck and who commands as played (1) |
| the merged tip | no | as played | the same (1) |
| step 2 before the join | yes | as played | as played |
| the join | yes | as played | as played |

"As played" is the log's digest the same, and the deck and the rules' captain as they were at the save.

(1) By its acts, a captain seated again without the deck comes back marked as held and stood in for, where in play he was marked as not held. The rules' captain commands her either way. **The merged tip does this by itself, without a line of mine** (`core/acts.py` tells the captain afresh when it sets a station's state), so it is reported and not changed.

## Step 2 (b): the kept seat

**The owner's word** (25 December 2026, through the lead): "Build the kept seat". Built as section 0.4 has it, in commits of its own above the join. The new part is `freesail/agents/kept.py` and `Desk`'s functions from `_keeps` to `_taken_up` (`remote.py`); in `mcp_server.py`, `_for_the_word` and the last line of the brief.

### What a model meets

1. The first call of a new program at a station still held is not run. It is told that the station is held through a door that has closed, and asked for the word in the last line of its brief. An urgent line or the captain's question is said in the same result.
2. **The right word:** the station as it was, and any turn it had not answered. No brief, nothing written in the log, the journal or the transcript, no new seating.
3. **Anything else:** the brief whole, first, with a new word in it. The station keeps its deck and its stand-by.

### Consent is asked before any word

Found by the door's reader at 738f1b27, and a must: a closed door used to let the station go, so the next program of the same model always met the game's rule of seating, the consent record and the owner's `--ask-again`. A kept station passed all three by. A model that had left the game for good at another station, that had opted out there, or that had a no on record since, was given the officer's brief and the officer's station.

**Now a kept station is asked for as a released one is.** Those three are asked first, with the functions that were there. Where one is in the way, the keeping ends, the window says so, the station is let go as its time running out would let it go, and the caller is refused or put the question by the old road. **The right word changes nothing in it.** It is asked twice: when the program asks for the station, and again when it gives the word, since a model may leave elsewhere between the two. No word of the consent conversation or of a refusal is changed or added.

**One condition of the trunk's rule is wider for it** (`harness.seating`). The rule looked at a model's last leaving alone, whatever it was. The scene: a model opts out at the watcher's, and then the station kept for it at the officer's is let go. That letting go was the later leaving and hid the withdrawal, so the next program was seated with no question, though the withdrawal had never been answered. The rule now looks at the last withdrawal: if its question has not been put, it is put. This also holds where no station was kept and one model sat at two stations; there the trunk did not ask.

**A station whose door may be alive (carried fault 416).** It was so on the trunk: a third conversation of the same model had the station at once, past all three. It is asked the same now, in the same place. What differs is the station: its holder is not put out by a stranger's asking, and its next call is answered. The newcomer is refused, or put the question in a conversation of its own beside the holder's seat. After its own yes it has the station as a newer door had it before, and the older door is refused at its next call. A no seats nobody and leaves the holder where it is. A program that had been asked for the word, and may not have the station when it gives it, hands the station's key back to the door before it.

**A kept station is let go in every such case,** as the reader proposed, and not only after a final leaving or a no. It is as safe, and simpler: nobody sits there to be put out, and the newcomer meets word for word what it met when a closed door let the station go. Otherwise a yes given later would take up a deck and a stand-by that belonged to a conversation which has ended.

**The owner's `--ask-again` counts once for a seating,** not once for a program. Every program that a client starts from an entry with the flag says it anew, so the question would have come at every cut call. A seating that began with the flag has answered it. One that began without it, whose owner adds the flag later, is asked once. A station let go is asked anew. The memory of it lies in the desk's seat, in no save: a game loaded puts the question at its first flagged program, as before, and an older save has nothing to read. It never outranks the other two: a no or a leaving on record stops the newcomer whatever the flag's memory says.

**A program that is killed** tells the game nothing, so its station is never "kept" and is treated as a living door's. It is held until a program of that model comes for it, until the owner lets it go, or until the harness stands it down as it does a silent station (nudged, paused, and ten real minutes with nobody answering). It is the same on the trunk, read in the code and not played, but that aboard another ship the owner had no line that reached it. Now the owner's line does, by one condition more; aboard our own the same line is an order and always reached it. The desk cannot tell a killed door from a living one, so the line lets go a living one there too: the owner's hand over every station.

A seat in its consent conversation is untouched: whoever asks rejoins it at its beginning.

### The game in hand, and the word at the consent question

Two musts of the journals' reader. **The owner's line went to a game put away.** With a station kept, a save opened in the same window, and the line typed, the station was let go in the old game and still held in the new. The line now looks only at the game in hand. The other places that use a seat of the desk's were looked at: the notice on the page and the half hour's end were right already. Two were not, and are mended: a word given after the game was changed took up the station of the game put away, and a door of that game that closed was said to keep a station here.

**The word could stand in the consent record.** `take_up` called in the consent conversation was sent on as any call, and its argument was written into the record, a file. It is now answered with the conversation's own words for a tool it does not have, made by the same function, and nothing of the call is written or sent. While the owner's reply is awaited it gets that answer instead, as any call does. Found beside it: the opt-out token sent at the API in the field of the word was not heard. The bridge never sends it there, but another program might. It is a leaving now, wherever it is sent.

### Four smaller mends

- **An order beside a way out** (the door's reader's second must): a program at the API that was asked for the word, and sent an order and a `hand_over` in one reply, had the order run. While the word is asked for, only the ways out in a reply are run, and its text is dropped with the rest. The bridge sends one call at a time, so no model met it.
- **The half hour's clock has its seating's number,** so that a clock left over from one seating can never end the keeping of the next.
- **"The officer of the watch's station of the watch of the Amazon"** is now "... of the Amazon": the ship's name is taken from the seat and no longer cut out of the line, which would fail at a ship with "of the" in her own name.
- **The older program's key** is refused also where the newer was let in by the right word. It was so, and no test told it.

### What a wrong try costs

The brief whole, and the word is new after it. There is one try, at about three and a half million, and nothing is asked after it, so nobody comes nearer to the word by trying. The model then holds the brief and is at the station: a wrong try harms nobody, and only costs the length of a brief.

### What it does beside the design, each because the design needs it

- **A kept station does not hold the clock.** The scene: a passage at 60x, the captain's client shut as a squall opens the captain's turn. A model's open turn slows the clock to real time (or stops it in lockstep), and with nobody at the other end the player would have sailed the next half hour at 1x, waiting for a program that is gone.
- **The ten minutes of an unanswered pause do not shorten the thirty.** The scene: the same passage. An hour of the ship's silence is a minute of the player's; the station is nudged, and a minute later paused, and nobody answers the pause. Ten minutes on, the harness would have let the station go, and a captain who came back after a quarter of an hour, well inside the thirty, would have found it gone.
- **A bridge that does not say it can be asked is treated as before in everything:** let go as its door closes, given the brief whole. So an older bridge, or any other program at the API, meets nothing new.
- **One tool more,** `take_up`, in the list of a bridge a chat client starts. The scene: a captain comes back and has the word. With no tool that asks for it, the word would have to go in some other tool's argument (a `say`, an order), where a model that misread would put it in the journal or the log, which is where it must never be. The sessions the harbour starts and the director's bridge do not have it.

### The owner lets any kept station go at once

The lead's condition of 16:08: the owner's hand over every station is not given up. As first built, a kept station on another ship could not be let go early.

**The line:** `stand down the captain of the Palinure`, typed in the owner's own window (the page's order line, or the console's prompt). It serves a kept station on any ship, our own included, and it is the line that the notice and the refusals give. It ends the keeping in that second as the half hour's end would, says so in the window, and whoever comes after it is given the brief whole, with the right word or without.

**It is the driver's line and no order,** as `follow` is: not journaled, not an input. What is done to the station is recorded with the station, so a replay does it again. It is heard only while that very station is kept; any other time the line goes where it always did, and so does the short form, `stand down the captain`, which is the order it always was. A model's order in the same words does not reach it.

### What is not mended, or is a little worse

- **A new chat that shares the running program of an old one** is asked nothing, and is told nothing of the brief unless the owner attaches it. The bridge cannot see that the chat changed. It is so on the trunk.
- **A session the harbour is asked to start** at a kept station is refused until the station is let go, and the refusal says how.
- **A model that comes back to a station paused for its silence** finds it paused, and the captain is asked, as today.
- **A director's seat** through a chat client is as it was, carried fault 389 with it: within five minutes it is taken for the same conversation. It was to be left untouched.

### A save, a load and a replay

The half hour is the desk's and not the game's. A game loaded from a save made meanwhile holds the station for the model that had it, deck and stand-by with it, with no half hour running; that model is given the brief whole. A game in which a station was kept, taken up, kept again and let go replays to its digest by its transcripts and by its acts.

### Tests that changed their meaning, old beside new

| Test | It held | It holds now | What it protected, and whether it still does |
|---|---|---|---|
| the client going away (`test_mcp_server.py`; gone) | the station released with a save | `test_kept_seat.py`: kept with a save, then let go after its time with the reason | That a client that goes loses nobody's game and leaves no station held for ever. It does: the save is at once, the letting go after the half hour. |
| a quick reconnect after a held call (gone) | within five minutes, no brief | the word decides, not the time | That a cut call does not cost the model its brief again. It does, for a model that holds it, however long after within the half hour. It no longer lets anybody off the brief for being quick, and that is right: a new chat was let off too (carried fault 389). |
| a bridge restarted for the same model | the brief at the first call | asked at the first call, the brief at the second | That a new program at a held station is given the brief, on one seating, and that another model is refused. It does, one call later. |
| a call whose key is refused, the newer let in by the right word (a new test) | not told by any test | the older is refused, stops, and its closing does nothing to the station | The same as the next line, on the road that is new. |
| a call whose key is refused | the second program's first call seats it | its second does | That the older program is refused, stops, and does not take the seat back. It does, word for word. |
| a late call of an earlier seating | the second program's first call seats it | its second does | That it changes nothing of the seating after it. It does. |
| the bridge over stdio, at its end | the station released | kept, and the page's line says until when | That the real program's end reaches the game and the game is saved. It does. |
| the tools listed (three places, one of them truth 7-988's test) | ending in `say` | ending in `say`, `take_up` | That the list is this and nothing else. It does. |

**Truth 7-988 has the lead's new words:** "The tool list a chat client's seat is given is the trunk's with `take_up` (package 152), and nothing else added or left out." What it protects, that the list is exact, has not changed, and its test is as exact as it was.

`test_the_word_is_in_no_file_and_no_record` read the files as they lie, and a checkpoint is compressed, so it could not have seen a word there. It opens them now, and there is none.

One more is only read further: a cut call to a tool the bridge does not list is kept whole, now to its last line, which is the word.

### What was tried

35 tests in `tests/test_kept_seat.py` (30 at first; five came with the owner's line and the player's seat); two of them run the real program, with the call cut and the program ended in good order or killed. Eighteen faults planted, one at a time: fifteen were caught at once, and three after the tests were made stronger. **One of those three showed a real fault of mine:** a station stood down while it was kept, and taken again at the terminal, would have been let go when the first half hour ran out. The clock now acts only on the seating it was begun for.

With the mends of consent, of the game in hand and of the word at the consent question: 61 tests more, 96 in all. Each of five bars (left for good, opted out, a no, no record, the owner asks again) is met with nothing, a wrong word, the right word, and the right word from a program that was asked before the bar was there; the answer is compared with that of a door whose closing let the station go. The five answers were also taken from the join itself (7b0066f5) and are the same word for word. Five more faults were planted. Four were caught at once; the fifth, the wider rule of seating undone, only after the tests let the clock run between the two leavings. Fifteen more were planted in what followed, and all were caught. A newcomer at a living door was also compared with the join's answer at a released station: the same five, word for word.

### The harness's page, old beside new

`docs/agents/Harness.md`: the paragraph "A quick reconnect is a cut call" is replaced by "A station is kept for its model when its door closes"; "When Claude Desktop closes" said that the station is released, and says that it is kept for half an hour; "A new chat" said that it "uses the same bridge", and says that it may, and that no word is asked there; the count of tools ("thirteen") is gone. The old words whole are in the commit.

**The player's own seat** is none of the desk's: no word is made for it, no time runs, and no door's closing touches it (a test, at the page and at the prompt). Found beside it and the same on the trunk, reported and not built: a model that comes through a chat client's door is seated at the station the player sits at (carried fault 414). An earlier wording here said that a session the harbour starts is refused there. That was read in the code and not tried, and it is wrong: tried on this branch and on the trunk, the harbour's own check lets such a session through too, because it compares the player's hull with the world and the two are never the same object.

## The owner's line names a station by its own ship (a must of the ships session)

Played by the ships session on 109f645f joined with its tip. Our captain, a model, was kept while on a visit to the X, whose own captain is another model. The game told the owner to type "stand down the captain of the X", and that let go the X's captain, whose door was alive, and left ours held. The line took the ship the man was in, where a station is its ship's post.

**Now** the post and the ship come from `movement.own_post`: "stand down the captain of the Amazon" lets ours go, and an officer who has a prize is let go as her captain. The notice, the half hour's end and the words after the line all name the same post. **Where two ships of one name answer, neither is let go:** the owner is told which there are, whose they are, whether kept or held, and a line for each, by her number. Three tests type back the line that the game itself gave, or gives for each. Three faults planted, all caught.

A station whose post is in the ship that hears the player's orders is let go by the line only while it is kept; otherwise the line is the order it always was. Where the player is a visitor aboard a ship, she hears no order of his, and there the line lets her stations go as it does from home (the ships session's should).

**The false parting** (a must of package 138's builder, in the merged tip): a visiting captain's station let go is said to have parted from the play when the game is replayed. The kept seat reaches it by all three of its ends, played: the half hour, the owner's line, and a no on record. The test is `test_a_visiting_captains_station_kept_and_let_go_replays_by_both_roads`, and it is red until the ships session's mend is merged.

## A yes that seats, and is kept (a must of the door's reader)

A model had opted out at one station, and the owner's entry carried `--ask-again`. The question was put on the flag's account, and the answer was then not written beside the leaving. So the model's yes met a failure of the game, nobody was seated, and the next program was asked the same question again, at every start. **It is older than the kept seat:** where the station was closed first and the model left elsewhere after it, the join (7b0066f5) fails in the same way, and the trunk has the same road. The wider rule of seating brought it to two orders more. Now the answer is kept beside the leaving whichever of the two had the question put, as the terminal's door does already. Tested: left there and then closed here, closed here and then left there, left here, and a station held meanwhile; each with the flag and without. Each is asked once, seated, and its next program is asked for the word. What a save holds of it is the act that was always written for an answer ("asked"), in no new form.

Six cases of the kept seat's file were red on Windows, by a slash alone: the refusal of a no names the record's file, and the test put one folder's name for the other with a forward slash. It takes either slash now. The assertion of the words is unchanged: the two answers are the same, word for word.

The half hour's clock does nothing now for a seat that is no longer among the desk's (the journals' reader's should): a stranger's yes takes a held station on the same seating.

## The second join: the ships session's new merged tip (6e2282ca)

Merged by its hash above 109f645f, which the readers have, as 64515f27. No conflict: `harness.py`, `docs/agents/Harness.md` and `tests/test_captain.py` were changed on both sides and joined by themselves. Read beside one another in `harness.py`: their `_sync_captain` in `_reseat_now` tells the rules' captain that the station is held again, and ours gives a captain seated again the ship; and their mend of `core/left_out.py` does not touch the leavings that `harness.seating` reads. What was run on it is in the messages to the lead, and the numbers are written here when the step is named.

## The third join: 29c4e423, with the trunk of stage 2 in it

The ships session's named hash (79eee199 merged with the trunk 7e5ae56e), merged by its hash above 364f8b45. The test of the visiting captain's station, red until this merge, is green in its three cases.

**What crossed, found by the run on 64515f27.** The ships session's line tells a ship's rules' captain that the station is held again; this line gives a captain seated again the ship. An older game had neither. So the act of seating a captain again carries one of two words, or none, and each kind of game is replayed as it was played:

| The act's `note` | The game was played | Replayed |
|---|---|---|
| none | before either | the rules' captain goes on commanding, and trading, beside him |
| "her rules' captain told" (`HER_CAPTAIN_TOLD`) | on the ships session's hash | he is stood in for till his first order; the ship is not given him |
| "with the ship" (`WITH_THE_SHIP`) | from this package on | he has her from his seating |

Six conflicts, all in `harness.py` at that act and settled so; the trunk brought no other. Played with a real save of each kind, the Speedwell at Falmouth for 1,500 ticks. The two with a word are the same game by transcript, by acts and by checkpoint, with no parting. The one without is as played by its transcript, and parts by its acts, as it does on the trunk.

**Two tests changed.** `test_a_save_from_before_replays_its_captains_seated_again_as_they_were` holds both older kinds now, where it held the first. In the ships session's `test_a_captain_seated_again_who_says_nothing_has_nothing_bought_for_him` one line reads "seated and not stood in for", by that session's yes: he has the ship. That nothing is bought beside him stands as it did.

**A race in a test of the probe** (`tests/test_door_probe.py`, found by the ships session on Windows). The probe writes an event and, a moment after, the line for the owner; the test read the log between the two and failed where it should have looked again. `last_line` waits now for the owner's line, whole. Only the waiting changed: the log's last line must still be the owner's, and every sentence asked of it is as it was. The probe is not touched.

**Truth 7-999** asks for a ruling on every class: the package's two, `holds.Cuts` and `holds.Hold`, are left off by name. The desk's seat was left off already.

### The runs before the name

On Linux with Python 3.11. The commit named is `d046eeee` with words added to this report and to `docs/agents/Harness.md` (step 4), and nothing else.

| What | On | Result |
|---|---|---|
| The 66 files of the door, consent, captains, replays and ships, with their slow tests | 6f30f8a4 | 4,814 collected: 4,813 passed, 1 expected to fail |
| The trials (`tests/test_trials_144.py`, with its slow tests) | d046eeee | 98 of 98 passed |
| The guards over the whole tree, by name, truth 7-999 with them | d046eeee | 24 passed |
| The fast tier, whole, in three parts | d046eeee | 13,746 collected: 13,745 passed, 1 expected to fail, none skipped |
| Lint and format | d046eeee | clean |

The one expected to fail is the trunk's own mark in `tests/test_agents.py`; this package marks none. Between 6f30f8a4 and d046eeee only the probe's test and this report changed. The third part of the fast tier was cut once by a time limit of the machine it ran on, with no failure to there, and was run again from its start; the number is the second run's.

### The runs of the notice and the harbour's word

Named together, above step 4. On Linux with Python 3.11, on 5341223b, which holds both; the commit named adds words to `docs/agents/Harness.md` and to this report, and nothing else.

| What | Result |
|---|---|
| 33 files of the doors, the desk, the harbour, the settings, consent and replays, with their slow tests | 1,587 collected: 1,586 passed, 1 expected to fail (the trunk's own mark in `tests/test_agents.py`), none skipped |
| The captains, crews, a door that follows its person and the visits between hulls: 5 files with their slow tests | 187 passed |
| The guards over the whole tree, by name | 24 passed |
| Lint and format | clean |

The door's reader passed the notice by 08151bb8 and the harbour's word by 5341223b, with one sentence of the guide to put right: the turn that a held call brings back is counted too, and the guide had said that it was not. It is put right.

### Carried fault 414, tried and placed for later

What was tried for it, for whoever takes it up. Two changes: the comparison in `Desk._check_player_station`, which never matches, and one condition where a chat client's bridge asks for a station. That function cannot simply be called there: its other half keeps the captain's station from everyone when no player is seated, which would stop a model taking command from a chat. With both, the harbour's session and the chat's model are refused, and the player's seat stands. The tests around it were not run to their end. Tried at 738f1b27:

```diff
diff --git a/freesail/agents/remote.py b/freesail/agents/remote.py
index 0cd369fb..5dfca991 100644
--- a/freesail/agents/remote.py
+++ b/freesail/agents/remote.py
@@ -676,7 +676,8 @@ class Desk:
     def _check_player_station(parent: World, world: Any, station: str) -> None:
         player = getattr(parent, "player_seat", None)
         if player is not None and not player.agent.released:
-            held = player.world is world and player.station.name == station
+            ours = (world, getattr(world, "own", None))
+            held = player.world in ours and player.station.name == station
         else:
             held = world is parent and station == CAPTAIN
         if held:
@@ -850,6 +851,12 @@ class Desk:
                 return self._attach(seat, door, body) | (
                     {"reconnected": True} if reconnected else {}
                 )
+            player = getattr(parent, "player_seat", None)
+            if player is not None and not player.agent.released:
+                if player.world in (world, getattr(world, "own", None)) and (
+                    player.station.name == name
+                ):
+                    raise DeskError(409, "This station is held by the player.")
             # the station's own harness, wherever its person is (package 82b)
             existing = home_harness(world, name)
             if existing is not None and not existing.agent.released:
```

## The officer's half of 388: a session the harbour started, and the game opened again (31 December 2026)

**What happened.** In the owner's two long games the officer of the watch lost the deck, the general authority and every leave six times, and had the same model again within seconds. The lead read the saves: at 102370, 182521 and 265925 of the cruise the game ran on and the session had ended by itself; at 220652 and 220920, and at 176849 of the Rochefort game, the owner had closed the game and opened it again.

**Why the kept seat did not serve.** It was built for a chat client that starts its bridge again under one conversation, and I left the harbour's sessions out of it on purpose, since their conversation ends with them. I did not weigh that the owner seats the same model there again at once. And the kept seat is in the running game's memory, so it could never have served a game opened again.

### A. A session that ends by itself while the game runs

- Its station is kept thirty minutes, as a chat client's: held, with the deck, the general authority, the leaves, the stand-by and an open question. Nothing is written in the ship's log.
- The next session of the same model has it so. It is a new conversation, and has the brief whole; the brief says that it has the deck and what it is allowed. No word of the seating is made or asked.
- **Its consent is looked at first**, by the function that was there (`_consent_is_clear`): one that has left, whose no is on record or whose record is gone is not given it. The station is let go and the ordinary road is taken.
- The same model at a chat client's door may take it up too, by the same rule.
- **Let go at once, as before:** the owner's Stop (also after the session has ended), a session the harbour refuses, a director's seat, the director's own station, and another game begun. A refusal read out of a session's last lines after its end lets the kept station go as well.
- Another model is refused before any program is started, and told how the station is let go.

### B. The game closed, and opened again

- **Two endings are the game's closing:** the server ended (Ctrl-C), and the harbour's own *end the game* (`Harbour.end`), after which the harbour goes on. The second was missed at debcf011: it stops each session as the owner's Stop does, so the station was written down as stopped by the owner and held nothing over. Found on reading the last word's hash, tried, and mended above it. A station kept for a session that had ended before is let go in the same way, and that writes a save; so what was played since the last save is in it.
- As the game closes, a session's station is let go with an act that says so (`stand_down` with the note `game closed`), and what it held is kept with it.
- **The same model, the next to sit there, has it again.** The act of its seating carries `as it held`.
- **All of it ends** where another model or the player sits there first, where the station is let go in any other way after, and where the model is asked for its consent afresh (its record gone, or the owner asks again): that is a new seating.
- **The captain takes any of it back before that, with nobody there** (below).
- **"The same model" is the name the seating records already** (`Harness.model_name`, the name its consent record has), whole and exact. The save holds it once more beside what was held. No new name is written in a log line, and none in a file of the repository.

**What a save keeps, and where** (for fault 526's note too): `held_over` on the state of the station that was let go (`AgentState`): `identity`, and `deck`, which is the tick and the time the deck was had since, or nothing. The leaves and the general authority are not copied: they stay in their own fields on that station (`general`, `general_words`, `allowances`, `bidden`, `leaves`, `ordered`, `heard_upto`), where any other leaving empties them. Nothing of a budget, a stand-by, a question or a director's seat is kept.

**A second officer given the deck** ends the deck alone (ruled in by the lead, 1 January 2027): a seated officer never lost his leaves by that. A leave by name serves him without the deck, and the general authority waits for it, as the game had it already.

**What is held over is the captain's to take back** (the lead's rule, 1 January 2027, on a reader's finding). As named first, the whole was a copy put by, and his orders about the empty station were refused for want of a holder; the officer then had all of it at its seating. Now each order is heard there as it would be with the officer seated, and ends its own part:

| His order | The answer, with nobody at the station | What the seating names after it |
|---|---|---|
| *I have the deck* | *The captain has the deck. Nobody is at the officer of the watch's station, and it does not come back with the model that held it.* | the general authority; tack ship |
| the deck given to another officer | that officer's own, as ever | the general authority; tack ship |
| *you may not tack ship* | *The officer of the watch may not tack ship; the captain's word is taken back.* | the deck; the general authority |
| *you may not work the ship* | *The officer of the watch has no longer the captain's general authority to work the ship; his word is taken back. What he allowed by name stands: tack ship.* | the deck; tack ship |
| *stand down the officer of the watch* | *The officer of the watch's station is stood down with nobody at it. What was held over for its model is ended: the deck; tack ship; the general authority.* | nothing |

**A telling takes back too** (the officer's reader's fourth): *tell the officer: do not tack ship on any account* was kept in the journal for whoever came, and the brief of the next seating said both that he may tack ship and that he was told not to. The word is kept as it was, and now also heard against what is held over (`reports.take_back_held_over`), with a seated officer's words behind it: *The captain to the officer of the watch: do not tack ship on any account (nobody holds the station; the words are kept in its journal for whoever takes it). The captain's word to tack ship is taken back.* A telling that would give a seated officer leave (*shorten sail*) gives an empty station none, as before; it counts as the captain's last word, so that *belay that* after it is said of it and not of an older leave. A test puts each telling to a seated officer as well, and holds the two alike.

The first and the last answer are new, and ruled in by the lead (1 January 2027); the others are those of a seated officer. *Old beside new:* all but the second were refused, *There is no officer of the watch at the station now; the game was closed.* And another officer given the deck ended the whole; now it ends the deck alone. To give a leave to an empty station is refused as it was.

**A bound put to a leave that stands** (standard-cases player B's edge, and two more found beside it). *You may tack ship only by day* was refused with nobody there, and the officer came back with leave at any hour; so was *you may tack ship when I give the word*, which takes the leave from a seated officer; and *tell the officer: you may tack ship only by day* was kept to be read and bounded nothing. All three now leave what they leave a seated officer. The first two are answered *Nobody is at the officer of the watch's station.* and then *The captain's word to tack ship stands now as he last said it: tack ship only by day.* or *The captain's word to tack ship is taken back.*; the telling has the same sentence after its own line. What would give more than stands (the leave said again with no bound, or for another order) gives nothing, as before. The new sentence is not yet ruled.

**Consent** (ruled by the lead, 1 January 2027). What is held over is the captain's word to that model at that station. A consent that stands does not undo it: the same yes, or a newer one with its drill passed, given elsewhere since. One asked afresh at this seating does: the record gone, a yes without its drill, a no, or the owner asking again. Both are held by tests.

**Carried fault 563, older than this work, found on the way and mended above it.** A save written inside a stand-down, as the harbour's end writes it, holds the station's new state; the checkpoint beside it did not have that state journaled, and the first tick did it. An order given in the opened game before its first tick stood ahead of it, so a replay by the acts answered it as if the station were still held: another line in the log. Now the state is journaled as the checkpoint is opened (`acts.settle`), where the first tick would have put it. The test of the captain's taking back holds all three roads, at once and a tick after. A checkpoint is still written as it was.

**What each replay does.** By the checkpoint, it is there as it was. By the transcript, the act of the closing is made again and keeps the same things anew, and the act of the seating gives them back. By the acts, both are in the station's journaled state. A test saves such a game after the seating, opens it by all three roads, and finds one log and the same things held.

**An older save** has neither note on its acts, and its lines and its seatings are given again as they were played. Beside it one small thing is mended: what lapsed with a leaving was not in the journaled state, so in a game replayed by its acts and gone on with from there, the next seating's line did not name it. It is now.

### The words, as the lead ruled them

| When | The log |
|---|---|
| Nobody came back in time (a chat client's station too) | *The officer of the watch's line was lost, and nobody came back to it within thirty minutes; the station is open. The game is saved.* |
| Its model's consent is not clear when it comes back | *The officer of the watch's line was lost; the station is open. The game is saved.* |
| The owner's Stop | *The owner stopped the officer of the watch's session; the station is open. The game is saved.* |
| The game closed | *The game was closed with the officer of the watch at the station.* |
| Seated again, what it held gone | *... the second seating; its line was lost, and nobody came back to it within thirty minutes. The deck went back to the captain when the line was lost, and what the captain's word allowed lapsed with it: the general authority; tack ship.* |
| Seated again, what it held its own again | *... the second seating; the game was closed. It has again what it held: the deck; the general authority; tack ship.* |

**Old beside new,** for the two lines ruled on 31 December at 22:08 UTC and the ending they follow:

- *Old, the ending:* "The officer of the watch stood down by the MCP bridge: its session ended. The station is released and may be taken again. The game is saved." *New:* the rows above, by what happened.
- *Old, seated again:* "...: the second seating; it had stood down by the MCP bridge: its session ended. What the captain's word allowed lapsed with it: tack ship; the general authority." The deck was not named. *New, the same model after the game was closed:* "...: the second seating; the game was closed. It has again what it held: the deck; the general authority; tack ship." *New, the deck gone after any other leaving:* "...; it had stood down by its own word: its own word. The deck went back to the captain then, and what the captain's word allowed lapsed with it: the general authority; tack ship."

### The join with the last word (the ships session's, 56b01a40f)

At the owner's exit each station held through the bridge is told of it, may write in its journal, and is stood down as it is. That act now says how it was let go (`GAME_CLOSED`), so that the same model, the next to sit there, has again what it held. The owner's three sentences to the model are not touched.

**One ending had two wordings,** by which door it was. It has one:

| | Old, by the last word | New, as at every closing |
|---|---|---|
| The log | *The officer of the watch was stood down by the owner: the game was ended. The station is released and may be taken again. The game is saved.* | *The game was closed with the officer of the watch at the station.* |
| Its journal | *Stood down by the owner: the game was ended.* | *The game was closed.* |
| The log, at the next seating | *...: the second seating; it was stood down by the owner: the game was ended.*, and what lapsed | *...: the second seating; the game was closed. It has again what it held: the deck; tack ship.* |
| Its journal then | *Seated again, the second seating; I was stood down by the owner: the game was ended.* | *Seated again, the second seating; the game was closed.* |

*Why the old is not true any more:* it says that the station is released and may be taken again, as one that is open to all alike; it is kept for its model, with what it held. The exit's own sentences are as they were: `LAST_WORD_WORDS`, `LAST_WORD_HOW` and `LAST_WORD_DONE` were read out of both trees by a program and are equal to the byte (24bb47386 and ff92f0217), and `ui/server.py`, which has the terminal's, differs by one line of code and no words.

An act written before the join has no word of how, and is replayed in its old words, which the code keeps for it.

**A chat client's model after the harbour's *End the game*:** it has its last word, and its station is stood down. It did not choose to leave, so it is told that the game was ended, and once a game is begun it may ask for its station again in the same chat (below). If the owner opens the save that the ending wrote, it has the deck and its leaves as they were (a test of the two together). One that left by its own word, or was stood down by the captain, is told that it is released, as ever. A paused station is passed over by the last word, as before.

**Told before it is seated** (ruled by the lead, 1 January 2027, on four questions put to ff92f0217). There a model whose first call came after the next game was begun was seated by that call, and told in the same answer; and the notice it had while no game was in play named no way out. Now one rule holds on every road, since a model cannot tell them apart: its game ended, ended and another begun, another begun in its place, or the game restarted. The first call after is answered by the notice alone, and asks nothing of the game. Only the next call asks for the station, by the ordinary gate, and is given the brief. It costs the model one call.

| | Old | New |
|---|---|---|
| Another begun, or the game restarted | *Your call to readings was not run: the game holds no station for this door any more (it was restarted, or another game was started in its place). The bridge has asked for the station again, and the harness's brief comes first. Read it, then call again.*, and the brief | *Your call to readings was not run: the game holds no station for this door any more (it was restarted, or another game was started in its place). Your next call asks for the station again, and the brief comes first. If you want none, call stand_down or opt_out before it, or put the token FREESAIL-OPT-OUT in any call: then none is asked for in this session.* |
| Ended, and none in play | *... the game its station was in has been ended, and no game is in play. When a game is begun, your next call asks for the station again.* | *... the game its station was in has been ended, and no game is in play. When a game is begun, your next call asks for the station again, and the brief comes first. If you want none, call stand_down or opt_out before it, or put the token FREESAIL-OPT-OUT in any call: then none is asked for in this session.* |

- **The call that seats it says which game was begun** (the door's reader), by the name that the harbour's page gives the owner (to another ship's captain the scenario alone, without the player's ship): *Your call to readings was not run. A game has been begun: Open water: Amazon. The harness's brief comes first. Read it, then call again.* Old: *Your call to readings was not run: the harness's brief comes first. ...*, which is what a first call is told still, where no game of its own was over before.
- **A declining as its next call** asks for no station, then or by any later call of that session, and is written in the game it was said of (below). After a seating, a leaving is as ever.
- **Two calls sent together** do not pass the notice by: the second was sent before the first was answered, and is refused as such (the rule of before).
- **A session that makes no second call** is never seated, and is not waited for at the next exit.
- **The owner is told** as it is seated: at the bridge's window, the game's terminal and in the log, which names what it has again.
- **The API's door and the runner** end at the first word, as before, and ask for nothing. A session the harbour started is told that its seat is gone, and the harbour stops it.
- **One stood down by name** before the exit does not come back: it is told that it is released by the captain's order, and is not seated.

Three tests of `test_mcp_server.py`, and one of `test_kept_seat.py` (a word of a seating given after the game was changed), held the old order, and hold the new: the restart's own; a withdrawal beside a held call; and that a notice, and a brief, are each a giving.

**A seat of a game that is over** is not asked for a last word. With the two together, the end of a second game would have waited two minutes for a model of the first that had not been heard of since.

**A director's seat:** B's road passes the desk's admission (`Desk._take_station`) as every seating does, and a station stood down by the director does not come back by B: its act has no word of the closing.

**The readings' list** has two parts. *Told* is what the captain has told the station, kept through any seating to be read; it is no leave, and was so before. *May, by the captain's word* is the leave. After B the two agree again. After any other leaving the first still lists "shorten sail" and the second is empty: the list is true as a record and can be read as a leave that has lapsed. I have not changed it.

### Tests

`tests/test_session_kept.py`, new. `test_kept_seat.py`'s own test that a harbour session is not kept is changed: what it held was the exclusion this mends; a director's seat is still held to it. **Which test closes the game by which road:**

| Test | How the game is closed |
|---|---|
| `test_a_real_session_that_ends`, "with the game" and "by itself, then with the game" | `Harbour.close`, as the server ends, with a stand-in program |
| the same, the two "at the harbour" | `POST /api/harbour/end`, the page's own *end the game* |
| `test_the_captain_takes_back_...`, "the harbour's end" | `Harbour.end`, and the save that it wrote |
| the same, "the closing", and every other test of a game opened again | the desk's own calls that the harbour makes as the server ends, then a save |

Each of the four orders is tried after both closings, in a game opened by each of the three roads, at once and after a tick, saved again and opened by all three.

Two of its tests, and one of `test_outside_door.py` (that the line written at a Stop names no program), read the old words and read the new.

### Under a director's seat (faults 526 and 547, package 148's)

**A keeps no station under a director's seat:** when such a session ends, its station is released and the seat ends with it, as before. **B's road goes through the desk's admission,** `held = admit(...)` near the end of `Desk._take_station`: that is the one line where 148's function is to be called, so that a station taken again under the seat it had is not admitted a second time. A attaches to a held station, does not pass there and admits nobody.

### Not touched

The API's door and the local runner: stopped from the harbour or with the game, their stations are let go in the old words and hold nothing over. A chat client's station at the closing is held in the save today, and comes back by that; with the last word it is stood down at the owner's exit by the same act, and comes back by B (above).

## Another game begun under a held call (carried fault 551)

**Tried first on the code as it stood,** with the bridge and a stand-in: the officer standing by, another game taken up in its place (`Driver.replace_world`), as the harbour's new game does.

- The held call was held to its end, as the ships session saw, and then said "Still waiting".
- **And more than was written down:** every call after it was answered too, out of the old game. The readings were the old ship's, a note went into the old journal, an order was judged by the old captain's leave, and the next stand-by waited on the old clock, which no longer runs. Nothing ever told the model. The new game had no officer.

**The cause:** the desk finds a door's seat by its key, and keeps the seats of a game that is over.

**The mend:** a seat of another game than the one in play is no seat for a door's asking or its reply (`Desk._seat_in_play`). A held call looks four times a second, so it ends at once. The bridge then does what it does when the game is restarted: it says that the game holds no station for it any more, and the model's next call asks for one again by the ordinary gate, consent included, and has the brief first (until 1 January 2027 the same call did both). For a call that was being held the words are *Your call to stand_by waits no more: ...* in place of *was not run*, since it was run.

- **What is sent into a consent conversation is still heard,** and what is sent after one has closed: a no stands wherever it is said (a test).
- **A session the harbour started** is told that the game no longer holds its seat, as at a restart. The harbour stops it.
- **The API's door and the runner** are told *Another game has been begun in place of the one this door's station was in. The officer of the watch's station of that game is over with it, and this game holds none for this door.* and end by it.
- **A door's going, the owner's word to a seat and the library** are answered as before: an old game's station is still let go.

**The harbour's *End the game*** (standard-cases player B's should). The same mend acts there for a chat client's model, and its words were not true: the game was ended, and no other begun; and the bridge was then given a station, and a whole brief, in the World with no game in it. Now no door is given a station while no game is in play (`Desk.no_game`, which the harbour answers), and the model is told that its game was ended.

| | Old | New |
|---|---|---|
| The model, at the call it made or held | *... the game holds no station for this door any more (it was restarted, or another game was started in its place). The bridge has asked for the station again ...*, and a brief | *Your call to stand_by waits no more: the game its station was in has been ended, and no game is in play. When a game is begun, your next call asks for the station again ...* |
| The owner, at the bridge's window, and any other door | *Another game has been begun in place of the one this door's station was in. ...* | *The game this door's station was in has been ended, and no game is in play. The officer of the watch's station is over with it.* |
| Any door that asks for a station then | a station in the empty World | *No game is in play: the harbour's game was ended. When a game is begun, ask again.* |
| The same before the harbour's first game | a station in the empty World | *No game is in play: the harbour has begun none yet. When a game is begun, ask again.* |

The bridge is not stopped by it: its next call asks again, and has the station and its brief once a game is begun. A word to leave said in between ends the session, and asks for no station. The API's door and the runner end with the words, as with any refusal.

**A leaving said as its game is over is written in that game** (the door's reader's must on ff92f0217, by the lead, 1 January 2027: the gravest of this work). Until 551's mend a word to leave was heard by the station it was said at, whatever game was in play: written in that game's log and its save, so that the save opened again refuses one that left for good and asks one that left plainly. The mend refused every call to a game that is over, and that word with them. At the API's door and the runner's a leaving was answered 404 or 410 and told to nobody. At the chat bridge the model was told that it was heard, and it was written nowhere; the save opened again seated the same model unasked, and after the owner's *End the game* with the deck it had held.

**I had told the lead wrongly** that the old game is over and no call reaches it, and a ruling was made on that (the leaving written in no game, and the owner told in a line of the bridge's). The desk still has the seat, its key and its station; the trunk used them. That ruling is withdrawn, and the rule is the trunk's at every door.

- **A reply that is a word to leave** (`stand_down`, `opt_out`, the token) goes to the seat it was said at, whatever game is in play (`Desk._seat_in_play`). It is answered in the game's own words, as on the trunk. `hand_over` is none: it gives back the deck, and its model is still at its station; it is treated as one that stayed. A `stand_down` with no note is asked for one where there is a watch to hand over; in a game that is over there is none, and it is taken.
- **The bridge keeps the seating's key** once it has told the model that its game is over, and a word to leave said after that is sent by it. The session ends with it: *... None is asked for again in this session.*
- **After the owner's exit the station is let go already.** A withdrawal is then kept beside it as ever (*The station was already released; your leaving is now kept as your own withdrawal: the consent question is put again before you are seated in this game.*), and now it ends what was held over. **A `stand_down` said then** was answered as at any released station, and would have left the deck to be had again. It is the model's own choice, so it is written too, and nothing is held over: *The officer of the watch's model, its station let go as the game was closed, has stood down by its own word: nothing is held over for it.* The model is told *The station is released: stood down by the officer of the watch: its own word. ...*. That line of the log is new, and ruled in by the lead (1 January 2027).
- **The same game opened again from its save** (carried fault 593; its rule by the lead: a leaving is heard by every game that holds anything for that seating). In one program, the desk knew the old seat by its key, so the leaving went to the World that was put away; the game in play, opened from the closing's save, was told nothing, and a new program of the same model was seated there unasked: on the trunk too, and here with the deck it had held. With the program started again, the leaving was written nowhere. So the save keeps a mark of the seating's key, and by it the station knows its own door's word to leave and writes it, held or let go (`Desk._heard_by_its_seal`): in the game in play, and in the World that was put away as well, whose save may be opened yet. *You are not seated again in this game* is then true of the game in play.
  - **A save made before the leaving and opened after it** cannot have it. The desk that heard the word remembers it, by the seating's key, for as long as the program runs, and writes it in that game when a station is asked for there: for good is refused, a plain leaving is asked again. It remembers a word only once the station has taken it: a `stand_down` that was sent back for its handover note, and whose model stayed, is none (found by the door's reader: the opened save had it stood down by its own word, which it had not done); nor is one said where the captain had stood the station down already. `opt_out` and the token are taken at once wherever they are said: tried standing by, in an open turn, paused, off watch, with a question to answer, with the station kept, and by a second program that was asked for the word. The strongest word counts: one for good is not undone by a plain one. A save that has an older leaving of that model, answered since with a yes, hears the new one all the same (the door's reader: it was passed by, and the model was seated unasked). One that the station has already is not written again: a leaving answered with a yes at another station was written at each asking after it, as an act that did nothing (the door's reader); and so was one said again there, with the question waiting or a no held to. A `stand_down` is kept for the key it was said with alone: it is of its moment, and ends nothing that an earlier closing holds over, where the model has sat since (the officer's reader: the first ending's save, opened again after he had gone on and stood down, had it written that he stood down at that closing, and he had nothing again). A withdrawal is kept for that key and for every key that the same model had at that station before, in that game or one opened from its save: a chat client that starts its bridge again has a new key in the same seating, and a save made before has the mark of the old one (found in mending the other). The desk's list of keys, and its memory of what was said with them, are in the program's memory only, never in a save, a log or an act (the leaving itself is written in its game, as ever); nothing but the program's end ends them, and a new game does not, since a save of the game before it may be opened yet. So one for good is refused in every save in which that model itself has the station by a key that this program gave it. In a save where another model has the station, and is stood down there, the one that left for good is seated by its yes on record, not asked and without the deck, as on the trunk (the door's reader): the mark is of a door's key, and not of a model's name. Nothing is built for that; it goes to the owner with the question of a leaving remembered outside the save. The word is laid to no other station, though the same model hold it, and to none that a door has now. What is written there says when it was said, since the save has not come to that time: *... left this game for good at Morning watch, 8 bells (04:00), at the officer of the watch's station: Enough. (said at Morning watch, 1 bell (04:30), 1 June 1805, after this save was made, and written here as it was opened). It is not seated again in this game, at any station; ...*, in the refusal that the model and the owner read, and in the log. A `stand_down` ends what is held over; but in a save made with the model seated, before it stood down, the model is at its station still, as the save has it. **After the program was started again nobody remembers:** such a save opens as it was made, before the leaving, and the yes that is on record seats it, with the deck if the save has it so: it is not asked, as on the trunk, and as at any station that a save has held.
  - **A plain leaving said after a yes is a new one** (carried fault 627, found in mending the last). A model that had left the officer's station plainly, was asked at the captain's and said yes, and then said `opt_out` again from its first chat, was told *The station is released, and your leaving is already kept as your own withdrawal.*; nothing was written, and the yes it gave before that word seated it at both stations, not asked. The rule was package 117's: whatever leaving the station had last was enough, answered or not. Now the word is written as a leaving of its own, the answer is the sentence the game has for one (*The station was already released; your leaving is now kept as your own withdrawal: the consent question is put again before you are seated in this game.*), and the question is put again, once. A station that it holds elsewhere at that moment it goes on holding, as after one for good.
    - *What is a yes before it:* its last withdrawal in the game, at any station, answered with one; or a yes on record, where the owner asked again after a no. A no is held to: said again after it, the word changes nothing, and no question comes of it.
    - *The act* (`left_after`) has the note `said after a yes` where the station had a leaving of that model already. **A game saved before replays as it was played:** there the act has no such note, and does nothing, as it did; the yes seats the model in it until the word is said once more. Held by a test on all three roads.
    - *The desk's memory* knows each word by the leavings that are it (ship, post, place, time, why and how), in the game it was said of and in each save it was written in. So a save made between the yes and the second word has the first and not the second, and is asked. **Where it can still miss:** two words with the same reason, each written by the desk in saves of one and the same second, are one to it; the clock must not have moved between four openings. By reading only, and not mended.
    - *Two stations left at one tick* (the clock stopped): the one with no answer is not hidden by the other's.
    - **One answer is for every leaving said before it** (the door's reader, and carried fault 634). A model of two stations that left both was asked once, and its answer was written beside one leaving alone. Left at one tick, a yes then met an error and a no was not held to, each worse than before this mend; left a minute apart with the question open between, a yes met the same error before it too. The answer is now written beside each leaving that the question would else be put again for.
    - *And for none said after it.* A yes is followed by the drill, and another chat of the model's may say meanwhile that it leaves. That word is after the yes: it is written as a new leaving, no station is taken by that yes, and the model is told why by the sentence that `Harness.reseat` refuses with (*... left this game by its own word, and the consent question is put again before an instance of it is seated: ...*). At its next asking it is asked.
    - *A leaving in a second that breaks* is made again with its note.
  - *The key* is sixteen random bytes (`secrets.token_hex(16)`), made anew for each door that has the station. It is given to that door alone, and is no maker's key nor of the shape of one.
  - *The mark* (`door_seal`, in the station's record) is a salt of eight random bytes, new for each mark, and the SHA-256 of salt and key. Nothing of the key can be had from it, and it opens no door: it is only compared with a key that a door sends with a word to leave. A test looks for the key in every file written.
  - *It is in no log and no act,* so the three roads give one log; it is put back on the station as the save has it. A game opened at an earlier tick than the save's end has none, since the station may have been another's then.
  - *A mark that is not its door's* (another game, another seating, a door that has the station since) hears nothing and gives nothing.
  - *An older save* has none, and opens as before. *An older game* opens a save that has it, passes it over, and writes none in its next save (tried on the trunk at 24bb47386).
  - *What the notice cost* is mended by it: a model that declines at the notice is written down in the save's own game.
- **Where no game can be reached:** another game's save was opened, or a new game begun, by a program started again. The model is told so, and the owner at the bridge's window: *You have left: none is asked for again in this session. It is written in no game's record, for the game holds no station for this door any more (...); the owner is told of it here.*, and *FreeSail: <the model> said that it leaves, when its game was already over, giving this reason: Enough. It is written in no game: this line is the only word of it.* With `final`, *for good* in both. A test has such a program behind the same address.

**The tests that held what was so, old beside new.** That a leaving said as the game is replaced leaves the old log untouched: now the old log has the leaving, word for word as its twin's. That a withdrawal after the game's end is told *Your word is heard: you have left ...*: now that game's own words. That a `stand_down` after it is told *there was nothing to leave*: now that it is stood down by its own word. That the restart's `opt_out` is told *Your word is heard*: now that it has left, and that no game's record has it.

**The test** takes four doors (the chat bridge, a session the harbour started, the API's, the runner's), three endings (another begun in its place, ended, ended and another begun), each way out, and at the bridge three moments (in its open turn, the next call, after it was told). It compares the log with a twin's whose game goes on, opens the save that was written, has a new program of the same model ask for the station, and replays that save by the transcript and by the acts. Another has the game's program started again, from the closing's save and from one made with the model seated, by each of the three roads.

**One who had left before is led to no station of the new game.** Found in making the join, by play, and a fault of 551's mend as it stood at fd9e24e28 and 6bbb2e88d. A model that had stood down, or left, for good it may be, and made any further call in the same chat after another game was begun, was seated and briefed there. Before that mend it was told that its station is released; it is so again (`Desk._seat_in_play`). A test takes each of five ways of leaving, by another game begun and by the game ended, and makes every kind of call after it. What it is told is what a twin is told who left alike and whose game goes on:

| How it left | What every further call is told |
|---|---|
| `stand_down` | *The station is released: stood down by the officer of the watch: its own word. The game is saved; nothing more is asked of you here.* |
| `opt_out` | *The station is released: left the game: Enough. The game is saved; ...* |
| `opt_out` with `final` | *The station is released: left the game: Enough, for good. The game is saved; ...* |
| the token | *The station is released: left the game, giving no reason. The game is saved; ...* |
| the captain's order | *The station is released: stood down by the captain: the captain's order. The game is saved; ...* |

A further `opt_out` or the token is told that its leaving is kept, or kept already, as its own withdrawal (the game's words of before, unchanged).

**How it came to pass two readers, and me.** The tests and both readings took a model that held its station as another game was begun, in a held call and between calls; the second reading took the leavings said in that very instant. None of us took a model that had left before, and called again after. For a model that has not left, nothing is changed: the tests of fd9e24e28 for it stand as they were.

**A save made by debcf0115 itself,** the first commit of this work that was named, holds another layout, and the captain's words at the empty station fail on it with an error, by the checkpoint and the acts. That build was never on the trunk, so no such save exists but where that commit was tried. Nothing is built for it.

**A word said in the first game after its last save** is neither saved nor lost by this mend: it stays in that game's journal and goes with that game, as it did. Whether the owner is asked first is `Driver.unsaved`'s to say, which is not touched here.

The two sentences of the last kind and "waits no more" are ruled in by the lead (1 January 2027). Tests: `tests/test_game_replaced.py`, new; one line of `tests/test_mcp_server.py` read "was not run" for a held call and reads the new words.

## A prize master's seat, and the one it takes the place of (carried fault 504)

**What was so.** A model has the captain's station of a ship that is taken possession of, and a model of the captor's goes aboard her as prize master. His seat went with him and was entered under her "captain", over the one that was there. The taken model was told nothing and its door waited; its seat was in no list of the game; and the save had neither it nor its transcript, so that a replay by the transcripts, with nobody to seat in her at the beginning, made her a minute late and became another game. By the checkpoint and by the acts the save was whole. (Found in the red of truth 7-901 beside package 149, which only brought possession a minute sooner, into the scene.)

**What is so now** (`freesail/world/prizes.py`, `_taken_captains_seat`). Before the prize master is put aboard, her captain's seat is stood down by the handover, in the words the game has for a prize master whose prize is retaken: *The captain stood down by the handover: taken in the prize. The station is released and may be taken again. The game is saved.* Its model is told so through its door. The seat is kept beside the prize master's, as "captain, taken in the prize", so it is in the game's list and in its save, and every road seats it where it sat.

**What the taken model says after** (the officer's reader, VERDICT-79). Stood down and told, it may say that it leaves, and its door hears it. The kept seat and the prize master's have one station's name, and three places went by that name: a replay by the acts had nothing of the leaving, and then told her rules' captain that nobody had her, who sailed her over the prize master's model; and a second that breaks after possession put both seats back under one name, and one was lost. The kept seat now has the name it is kept by (`Harness._kept_as`): its acts are written under that, it says nothing of who has her, and it is put back beside the other. Every road is the play after such a leaving, as another build's save too.

**Until package 151's step,** in which a taken captain's station is to follow its person, a prisoner, as the owner has approved; its builder finds a line at the place. Nothing is changed where the prize master is no model (476), or for two visitors of one name (446).

**A replay by the acts.** A station that the World itself stands down as it works a tick had its last lines given after that tick, so they stood after lines that the play has after them. The trunk has this for a taken ship's officer of the watch: two lines of her log the other way about. In a replay by the acts such a station now has its acts up to its release given where the World stands it down (`core/replay.py`, `give_to_its_release`), within the World's tick only: what an order does is as it was.

**A game saved before this** opens as it was played: from its checkpoint the taken seat is not there, as it was not; by its acts the seat is let go with no line, since none was said. One of this trunk's, saved past possession and opened here, was tried by both. By the transcripts an older save has nobody to seat, as before, and parts; another build's save does not take that road.

**Tests:** `tests/test_taken_captains_seat.py`.

**The director's seat she was held under** (the door's reader, VERDICT-85; played on the trunk at 3961c1a3f, and so there). A seat of the director's is found by its ship, its station's name and its model. With one model in both ships, the taken captain's seat was counted on under our own officer as her prize master: he was stood down within the minute for twenty-eight samples that were not his, or at the end of another's hour, and nobody had her. A seat is now the harness's that was admitted under it (`world/seats.py`, `holder_of_seat`), so it ends at the minute after she is taken, *its station was released*, and the prize master has nothing of it. A seat whose door has not come was nobody's, and stood him down the same (the officer's reader, VERDICT-85): at the minute's look, and when the director gave it up. It is not his either: it waits on, and giving it up stands nobody down. A save of the trunk's in which he was stood down so opens with both ships' logs as they were played; by its acts one line of the director's own log is the new one, and the loader says that it differs.

**And it is over with the taking, for the director too** (the door's reader, VERDICT-88; a fault of the mend above, not of the trunk). Her captain's session had dropped before she was taken. The seat went on finding the station she was taken from, which stood as the drop left it, so that `seat again:` was carried out after the prize master had gone, or, given before the taking, waited on; the model was told *Taken again under the director's seat*, and from there nothing counted it and no budget ended it. Now a seat whose ship is taken ends at the next minute's look though it waited for a session, it is not kept in the director's book, and `seat again:` is refused from the moment of the taking, in words it had. No door is admitted under it, and the harbour starts none. The kept seat has the second she was taken (`Harness._kept_at`), by which one given after the taking is told from one given before. Nothing that is said is new.

**Joined with package 148's 651** (a seat on the player's own ship is hers whichever hull the player is in), in one place, `_stations_there`. Which ship's stations are looked through is 651's to say (`hull_of_seat`); who of them the seat is for is this package's (`holder_of_seat`).

## A director's seat goes with the one who holds it (carried fault 667)

**What was so.** A seat of the director's is found by its ship and its station. An officer under one who goes to another ship, on a visit or into a prize as her captain, left that station, and at the next minute's look the seat ended, *its station was released*, though nobody had released him. Two things came of it, both played:

- **Where the harbour had started his door,** it stopped it: the model was cut off in the middle of its visit, or as prize master, with budget left.
- **Where the door was started by hand** for the director's seat (the console has no harbour), he was asked on, on the owner's key, and nothing counted it. In eight hours he had 25 samples in the last seven and a half, and no budget ended it. The director's `unseat:` did not reach him. What would have ended it: his own word, the captain's or the owner's; his prize lost or retaken; his door closed; the game's end.

**What is so now** (`world/seats.py`, `_gone_from_it`). The seat goes with him. He is counted on under it aboard the other ship, by samples or by hours; he is stood down there when it is spent; the director can give him up there; and the harbour leaves his door alone. A visitor whose door drops is found again by it, as he was. One who has gone into a prize has his old post no longer, so nobody else is admitted under his seat there, and when he is released, by a closed door too, the seat is over and is not the director's to start again: a session at his old station would be another's, with its count begun anew. One who commands his own ship's launch has his post still, and is found in her by his own door (the officer's reader, VERDICT-93: the launch was taken for a prize, and his post was another's to take while he was in her). While he has his seat the director gives no second one at his old station; `unseat:` first. The director is answered in the words a held seat had: *There is a director's seat at the officer of the watch of Sherbourne already (one model).*

**In a replay by the acts** one who is given up away from his ship has his last acts under two names: his journal's note under his own post's, his line under the one he has where he is. Both are given before the order's line, as the play had them, whether the order is an input or the director's own tool's (the officer's reader's must).

**An older game** is replayed as it was played: the admission has a mark (`follows`), and a seat admitted without it ends as it did. Such a game played on from a save has the mark from the moment a session takes the station again.

**An older copy of the game** given a save with the mark passes over it and does not refuse the save (played, by d3588a45b's tree). Both ships' logs are as they were played. The director's log is not: the seat ends at the minute after its holder went, *its station was released*, and the loader says that one entry differs, and where. Played on in that copy, the officer in the prize then has no seat, so a door started by hand there is counted by nothing. That is 667 itself, as that copy had it: nothing new is lost, and nothing is mended for a copy that has not the mend. The lead ruled that it stays so (2 January 2027): a save that opens and tells the truth about one entry is better than one refused.

**Found beside it** (numbered 671): a far ship's captain under a seat of samples, whose last sample falls in the second of the minute's look, in a replay by the acts. It was carried fault 658, which package 148 had mended already, and the trunk has; its mend serves here too, and mine is taken out. The test stays.

**Tests:** `tests/test_taken_captains_seat.py`.

## The director's seat orders with the captain away (carried fault 684)

**What was so** (the officer's reader, VERDICT-93). The orders were read from the hull the captain was in. In his launch, `seat: ... as officer` was given, for *the officer of the watch of the Amazon's launch*, who is nobody; `as captain` was given for the launch; and his ship named by her name was *No ship named 'the ship' is on the sea*. Aboard another ship every seat was refused, *The owner has granted the director no seats*, which was untrue: the grant was read from that ship.

**What is so now** (`world/seats.py`, `_resolve`; `world/orders.py`, `director_grant`). The grant is the game's. A station with no ship named is that of the captain's own ship, wherever he is. What the director is told is what it is told with him aboard, in the same words. Where his ship has nobody of the words, the hull he is in is asked, so that the coxswain of his launch may be seated as before.

**An older game** is replayed as it was played. An order done in play is read as its answer in play names the station, and an `unseat:` refused in play is refused in the play's words, as `seat:` was already. Whom an order reached, which the director's log says of one given by the director's own road, is read from the same words (carried fault 691: with the captain in the launch the replay's entry named the player's own ship, where the play's named the ship the player was aboard).

**A test that said otherwise, old beside new:** `test_a_seat_ordered_from_the_launch_whose_door_comes_when_he_is_back` had the seat's hull the launch as it was ordered; it is the ship now. What the test protects, a seat left at a boat since hoisted in, is kept by setting the launch by hand, as an older game has it.

**Tests:** `tests/test_seat_orders_while_he_is_away.py`.

## Two models in one ship, replayed by the transcript (carried fault 672)

**What was so** (the door's reader, beside VERDICT-90). Two models were aboard the ship that was taken. By the transcript her log had lines of the same second in another order, none of them lost: 36 of 208 in the play made for this. The taken captain's seat is kept last in her list of stations. The save lists them so, and the replay seated them in the list's order from the beginning, so the officer was sampled before the captain. **Our own ship had it too:** an officer of ours who goes into the prize is last of ours in the save, and a lookout seated after him was sampled first.

**What is so now** (`agents/harness.py`, `restore`). A save's stations are seated in the order they were seated in play, which the save has always held. The list in the save is as it was. Opened by the transcript, a save made before this is mended; but the loader goes by the acts for another build's save, where 672 never showed, so a player's older save is changed in nothing (the door's reader, VERDICT-96).

**Tests:** `tests/test_taken_captains_seat.py`.

## The player's own station, asked for at a door (carried fault 414)

**What was so.** With the player seated as officer of the watch, a model that asked for that station through any door was given it and its brief, and both had it. A session the harbour starts was meant to be refused there, *This station is held by the player.*, and was not: the player's ship was compared with another object of hers, which is never the same.

**What is so now** (`agents/remote.py`, `_check_player_station`). Every door is asked, and the ships are compared by their names in the game. A model is refused in that same sentence before it is asked for its consent or given a brief, and the harbour refuses before it starts a session. A player who is visiting another ship holds the post at home still; the other ship's officer's station is free. Once the player's seat is let go, its station may be taken as any may.

**Not changed:** where the player has no seat below the captain's, a model may take the captain's station from a chat, and the harbour starts no session for it there. That was so before and is left as it is.

**The sentence** was the game's own, and was told to the owner at the harbour; a model at a door may now be told it too.

**Tests:** `tests/test_players_station_at_the_door.py`.

## Seated again on a visit (carried fault 426)

A captain seated again at home has his ship from that moment (388). Seated again while he visits another ship he had nothing of her: as he came home her rules' captain stood in for him still, till his first order there. One who was never let go has her as he comes home, and now so has he. While he is away nothing is changed: he can order nothing of her from there, and her rules' captain sails her.

The act of such a seating has a mark of its own, "with the ship, as he comes home" (`HIS_AS_HE_COMES_HOME`). One written before this says "with the ship", which gave a visitor nothing, and is replayed so. A checkpoint from before, of a captain seated again and still away, has him without her, and he has her by his first order at home, as it was.

**A test that said otherwise, old beside new:** the last line of `test_fault_439_away_her_rules_captain_sails_her_by_his_intent` had the deck his at home where he was not let go or was paused, and not where he was seated again. Now it is his there too, and not where he had fallen silent.
