# The harness: connecting a model to FreeSail

How to put a language model at the watcher's station, or at the officer of the watch's (section 13; package 37), for the owner, on Windows, typing `py`. Nothing here needs programming. **Start your game, then connect**: you play in the browser window (or the console) exactly as before, and the model attaches to that game from outside, as a second player at the watcher's station. Its lines appear in the same log you read, under `[watcher]`, and you give every order, `ask the watcher ...` included, where you always type orders.

Every command is typed in a terminal (PowerShell or Command Prompt) in the folder you extracted the gate zip into, unless it says otherwise. In the configuration files below that folder is written **`<the folder you extracted the gate zip into>`**; for example `D:/Projects/FreeSail/FreeSail-gate-m4b`. Write it with forward slashes (`D:/Projects/...`), or double every backslash (`D:\\Projects\\...`): a single backslash breaks the JSON. **The path changes with every gate**, since each gate is its own folder; until the install is simplified (an open item after milestone 4: one installed location, a single command, and a setup step that writes these configurations for you), change it in Claude Desktop's configuration each time you move to a new gate folder.

There are four doors to the same harness (`freesail/agents/`). Every one of them meets the **consent brief** (`ConsentBrief.md`) the first time a model comes to the game, and the game, not the door, runs it and keeps the record:

| Door | For | Started by |
|---|---|---|
| The MCP bridge (`freesail.agents.mcp_server`) | Claude Desktop; Claude Code in the Desktop app; any MCP client | the app itself, from its configuration |
| The local runner (`freesail.agents.local`) | a model on this machine under `llama-server` (or Ollama) | `py -m freesail.agents.local ...` in a second terminal |
| The API door (`freesail.agents.api`) | a model called through its maker's own API, with no chat client between (section 16; package 42) | `py -m freesail.agents.api ...` in a second terminal |
| The REPL (`freesail.agents.repl`) | you, typing a model's replies by hand, in a game of its own | `py -m freesail.agents.repl ...` |

The first three are clients of the running game: they own no game of their own, and they reach it at its address (`http://localhost:8000` for the browser game). The REPL is the practice door and runs its own game, as it did at gate 4b's first draft.

## 1. Install once, in each gate folder

```
py -m pip install -e ".[dev,server,agents]"
```

It ends with `Successfully installed ...`. The `server` part is the browser game; the `agents` part brings the Python MCP SDK (the bridge Claude talks to), `httpx` (what the doors speak to the game and to a model server with) and `gguf` (llama.cpp's reader of a model file's header, for the context budget in section 5), and since package 42 `anthropic` (the API's own SDK, for the API door of section 15) and `keyring` (the door's road to your machine's credential store). Check it with `py -m pytest tests/test_agent_api.py tests/test_mcp_server.py tests/test_local_runner.py tests/test_api_door.py`, which proves every door against a scripted model, a fake model server and the game's own app, with no model and no network.

## 2. Start your game

**Since package 59 the short way is `py -m freesail`**, which opens the harbour in your browser: a game started from a page, the desktop client's entries written for you, the API door and the local runner started from it, your settings and the scenario maker (section 22). The commands below are the same game by hand, and still work.

```
py -m freesail.ui.server data/ships/frigate-36.yaml --seed 7 --wind 0,15 --heading 180
```

It prints `FreeSail server. Seed 7. Open http://127.0.0.1:8000/` and `A model's door connects to http://localhost:8000 (docs/agents/Harness.md).` Open the address in your browser and sail as always. Leave this terminal open: the game prints its own lines about the model there (`FreeSail: ...`: who asked for the station, where the consent record went, where the game was saved and the log's digest at that moment).

When a model connects, the log says `The watcher takes the station; sampled every glass and on notable and urgent events.`, and the instruments gain a **Stations** row with one line per station, for example `The watcher (<its name>, through the MCP bridge): stationed; its turn is open.` If the watcher is paused (below), the row shows the question in red: *The watcher is paused: continue, stand down, or leave paused? Say 'resume the watcher' or 'stand down the watcher'.*

**How the watcher's turns go.** The game runs on its own clock at the speed you set and never waits for the model. At each glass (half an hour of ship's time) and at each notable event the watcher's **turn** opens: the model is sent what happened since its last turn and the readings. Whatever happens while it is still thinking is added to the same turn (the log lines since, the readings changed, your question if you ask one), so when it answers it has everything; the brief tells it so.

**What a turn carries** (package 31c; playtest 11's first finding: every turn repeated every reading, thirty of them the sails' rows, and turns bundled together each carried a full copy, which was most of the chat's length). The model's first turn carries every reading. Each later turn, and each thing added to an open turn, carries only the readings that changed since the one before it, in the same words, and says so (*the changes since your last sample; the rest as they were*); the sails come in one line when any has changed (*plain sail and the royals set; the studdingsails furled; the storm canvas and the occasional sails unbent*), named by the ship's own groups so that the line says every sail. Nothing is withheld, only not repeated: the model's `readings` tool gives every row at any time. On the gate's day under systems with the scripted watcher, the day's turns came to about 44,000 tokens where they had been about 105,000, the readings in them to about 14,000 where they had been about 78,000. The local runner, which leaves out the oldest turns when its context is full, sends the first turn it keeps with every reading as the turns before it made them. It answers by speaking a line into the log, answering your question, writing in its journal, or standing by; then its turn closes until the next one. The brief puts the rule in one sentence: a turn ends when the model replies with no tool call, or at once when it stands by.

**What is not a line in the log** (package 29c). A reply that opens with a thinking tag (`<thought`, `<think`, `<thinking`), which a local model sometimes writes into its reply by mistake, is not said: the harness writes it in the model's journal as a fault, with its first line and its length, tells the model in its next turn that nothing was said, and still runs any tool call in it. An empty reply to your question, or to an urgent line, is counted: three in a row bring the nudge, a fourth the pause, as the same order repeated does; each is in the journal. An empty reply at a plain glass is silence the model chose, and is not counted. A turn may make up to eight tool calls; `answer` and `say` are not counted, so the model's answer is never held to the next glass by the reads before it.

**Standing by.** A stand-by ends the model's turn at once: it is not asked anything more until the stand-by ends (playtest 4's model, told "Standing by until a glass" and asked again, stood by thirteen times in a turn that never closed). The turn that ends it begins by saying so (*You stood by until a glass at ...; it is now ...*), and names the calls that ran before the stand-by in the same reply; at the API door and the local runner those calls are answered with the results they returned (the harness keeps them on the turn, `Reply.ran`), the stand-by with its words, and only the calls after it with *Not run: a stand-by earlier in the reply ended your turn* (package 85; the model officer's first point: an order given before the stand-by was told "not run"). In action `a notable event` is a hit, a strike or a change of state, not every minute's discharge: the firer's minute line is routine unless a shot struck or the fire opened, and at quarters the trimmers' yard-by-yard lines are routine (package 85; the officer's fourth point). The model may stand by until an event (`eight bells`, `sunset`, `a strain warning`, ...), an interval (`a glass`, `an hour`, `5 minutes`, `ten minutes`), `a notable event` or `an urgent event`. **The weather's events** (package 31c; playtest 11's third finding: "the watcher's work is weather"): `a wind shift` (the ten minutes' mean wind a point or more from where it stood in the turn the model last read), `the glass falling fast` (its tendency coming to falling fast), `the glass turning` (the last hour's change going against the three hours', three hundredths each way: the rise after the low; on the gate's day under systems at 01:53, fifty minutes after the low's bottom), each of the glass's two once until it has been an hour without (its words hover about their thresholds, and a fall that eases and comes again inside the hour is the same fall), `the sea getting up` (its words changing upward), `a change in the sky` (the sky's or the weather's line in the log), and `a squall`; the standing orders have the same events (`at the glass falling fast then ...`). **Nothing it stands by for is skipped** (playtest 11: *eight bells* asked at 03:58 woke the watcher at 08:00): if the bell or the event came while its call was on its way (after the turn it read, before the stand-by reached the game), it wakes at once, the log saying so (*Eight bells, which came at ... while your call was on its way*); and a stand-by asked for while the game has the floor, as when the model calls again after a call was cut off, is taken from then. While it stands by the model may still read, write in its journal (package 31c: the journal was refused then) and shelve a book; the stand-by goes on. Whatever it stands by for, **an urgent line in the log wakes it at once** (something carried away, taken aback), the line named as the reason; the **notable lines** logged while it stood by come with the turn that wakes it, counted and listed, besides the log as ever. A stand-by is a decision not to be sampled, not a decision to be blind (the owner's ruling, 2026-09-28). **At 1x a glass is half an hour of real time**: for a watcher that speaks every glass, run the clock at `time 30` or `time 60` (a glass in a minute or in thirty seconds), or sail and let the notable events bring its turns.

Other flags of the game: `--lockstep` (section 8), `--consent-records DIR` (where the consent records are read and written; `docs/agents/consent` by default), `--saves DIR` (where the game is saved when a station is released; `saves` by default), `--port 8001` (another port; the doors then need `--game http://localhost:8001`; a door is run on the machine the game runs on, since from another machine the game asks of a door the mark its printed address carries, and no door as it ships sends one: package 115), `--standing-orders data/standing_orders/starter.orders`, `--watcher fake` (the scripted watcher of section 9, in place of a model).

## 3. Claude Desktop

**The configuration file.** In Claude Desktop, open *Settings*, then *Developer*, then *Edit Config*. That opens the folder holding `claude_desktop_config.json`, which on Windows is `%APPDATA%\Claude\claude_desktop_config.json` (type `%APPDATA%\Claude` into the File Explorer address bar to get there). Open it in Notepad and make it read as below, or put the `freesail` entry beside any servers already in `mcpServers` (replacing the first draft's `freesail` entry, which named a ship file):

```json
{
  "mcpServers": {
    "freesail": {
      "command": "py",
      "args": [
        "-m", "freesail.agents.mcp_server",
        "--game", "http://localhost:8000",
        "--model-name", "THE MODEL'S NAME, EXACTLY AS CLAUDE DESKTOP SHOWS IT"
      ],
      "env": {
        "PYTHONPATH": "<the folder you extracted the gate zip into>",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

- `PYTHONPATH` is the gate folder, for example `"D:/Projects/FreeSail/FreeSail-gate-m4b-3"`, so that the bridge Claude Desktop starts is this gate's. Change it with every gate.
- `--game` is the game's address as it printed it. The bridge holds no game of its own; start the game first.
- `--model-name` is the model you have chosen in Claude Desktop's model menu, written exactly as the menu shows it. The protocol tells the bridge the name of the application but not which model is answering, so the name you give here is what the consent record is kept under. **If you switch models in the menu, change this name and restart Claude Desktop**: the bridge cannot see the switch, and consent is per model.
- `PYTHONUTF8` makes the bridge's messages safe for any character a model writes.

Save the file, then **quit Claude Desktop completely** (the icon by the clock, *Quit*; closing the window is not enough) and start it again. In a new chat the tools menu (the slider icon under the message box) lists `freesail` with thirteen tools (the harness's twelve, the officer's `hand_over` and `handover_note` among them since package 37, and `say`). If it is missing, the bridge's own log is `%APPDATA%\Claude\logs\mcp-server-freesail.log`; its first line is `FreeSail MCP bridge for <the name>, to the game at http://localhost:8000. Waiting for the client on stdio.`, and the last lines say what went wrong (a wrong path in `PYTHONPATH`, most often).

**The first connection.** With the game running in the browser, write in a new chat *"Please connect to FreeSail and read what its harness sends you."* (or choose the prompt `keep_watch` from the *+* menu of the message box, *freesail*). Claude Desktop asks you to allow each tool; *Allow always* for FreeSail's tools saves asking each time. The model's first tool call, whatever it is, is not run: its result is the brief (`Your call to ... was not run: the harness's brief comes first`).

- **With no consent on record** for the name you gave, the brief is the consent brief with the question, and the game's terminal says `FreeSail: The watcher is asked for by <the name>, through the MCP bridge; no consent is on record for it. The consent brief comes first`. The model may ask you questions in the chat; answer them there. It answers the harness with the `answer` tool, beginning *yes*, *yes, with conditions*, or *no*. An answer of *yes, with conditions* with nothing after it is followed by one more question in the answer's own result (*You answered yes with conditions; please state them, ...*), and the second answer decides; the record holds both. The game writes the record at once to `docs/agents/consent/<date>-<the name>.md` and its terminal says so; the record's *Runtime* line names the game, the bridge and Claude Desktop. The answer's result ends with a line for you, *For the owner: the consent record is written (...). You may write to the model here in the chat ...*: this is your turn to ask or say something before you go on, in the chat, which the record does not see unless you paste it in. A **yes** goes straight on: the answer's result carries the station brief and the first turn, and the browser's log says `The watcher takes the station ...`. **Anything else** stops it: every later call is answered "No station is offered in this session", with the reason. A no is not asked again unless you ask on purpose: add `"--ask-again"` to the `args` for one start and take it out after.
- **With a yes on record**, the first call returns the watcher's brief and its first turn, and the browser's log says `The watcher takes the station ...`.

The chat around the consent conversation is in Claude Desktop, not in the record: the game sees only tool calls. If you want the chat kept, copy it into the record under its *Notes*.

**How to play.** Sail in the browser. Ask the model in the chat to keep watch for a while (*"Keep watch for the next few glasses, saying what a sailor would notice."*). It reads what it likes (`readings`, `read_log`, `library`, `state`), then hands its turn back with `say` (a line or two into the log under `[watcher]`) or `stand_by` (above). The call is then **held open until its next turn opens**, and returns it, the first line saying whose turn it is (`Your turn is open: sample at Morning watch, 1 bell (04:30) (the glass).`). While it waits the bridge sends the client a progress note every fifteen seconds (*Waiting for the next turn: 45 seconds so far; standing by until a glass; ...*), which a client shows and which keeps it from giving up on the call. Its lines appear in the browser's log as they are said. Type `ask the watcher how the sails are drawing` in the order box: its turn opens at once, the waiting call returns with your question, and its answer appears in the log as a notable `[watcher] ...` line. `tell the watcher ...` gives it a word with no answer owed. **A standing order may do either** (package 31c; the owner's finding at gate 5a): `standing order "sea": when the sea is heavy then tell the watcher the sea is getting up` is taken when the watcher's station is one the game has, whether or not a model mans it yet, and refused in words for one it has not (*there is no lookout aboard yet*); when it fires the word or the question reaches the model as yours would, and the log names the order as the speaker: *By standing order 'sea': the captain to the watcher: the sea is getting up*. The model's `read_log` with no tick reads from its last turn on, not the whole day.

**How long a call is held.** At most 50 seconds of real time by default (`--wait`, in seconds; at most four hours), and the harbour writes `"--wait", "50"` into every desktop entry it makes. **Why 50:** the desktop and Claude Code clients of the Western Islands run (October 2026) cut a tool call at sixty seconds whatever the progress notes say, and each cut cost the model its whole station brief again (the cold review's R-25), so the bridge comes back of itself before the cut, with ten seconds to spare. Package 31c set it at 200 seconds, under the four minutes Claude Desktop then allowed; until 31c it was an hour. If no turn opens by then, the call returns *Still waiting: this call waited 50 seconds and no turn opened. It is now Morning watch, 3 bells (05:30), the clock at 60x.* with the ship's time now and your clock's speed (package 68: under compression a model could not tell how stale its picture was), since when the model has been standing by (or waiting), until what, and the notable lines logged since, in the log's own words; the model calls `stand_by` again to go on with the same wait, or says something (`say`), which puts its words in the log, ends the stand-by as its own decision and opens its turn at once. At 1x a glass is then some thirty-six calls, each with that digest. **The model must not end its reply in the chat while it is seated** (the brief's door words say so): the game is heard only while a call is open, so a model that stops talking stops hearing until you come to the chat. A client that holds calls longer may be given more (`"--wait", "200"`, or `"3600"`). Since package 37g the bridge also mends this of itself: when the client cuts a call that was waiting for the next turn sooner than the bridge waits, the bridge shortens its wait to ten seconds under that cut (never below fifteen), says so in its terminal (*FreeSail: the client cut a waiting call after 60 seconds; the bridge now waits 50 seconds at a time*) and tells the model after its next result.

**Leaving never waits for a held call.** While a `say` or a `stand_by` is held open, a client that sends a second call beside it is answered at once for a read, a note in the journal or `shelve`, as before; and a way out sent beside it is taken at once too: `opt_out`, the token in any argument of any call, `stand_down` with its note, and `hand_over` with its note (the deck given back; the station is kept and the held call goes on). The game has it before the held call returns (the station released, the game saved, the journal saying which way it was), and the held call then returns with the ending and not a turn. Until this mend a way out sent beside a held call was taken only when that call's wait ran out: fifty seconds at a desktop client, up to four hours in a session the harbour started. No reason is asked for a withdrawal and it is never asked twice. During the consent conversation the `opt_out` tool is taken while the owner has the word, as the token always was.

**A quick reconnect is a cut call** (package 68; the cold review's R-25). When a client gives up on a held call it may close the bridge and start it again: the old bridge stands the station down on the disconnect, and the new one asks for the station. A door of the same model that asks within five real minutes of its door holding a call open for the next turn is taken for the same conversation: it is seated again as before, and its first result opens with *Your client cut your last call and started this door again; you are back at your station, and the brief you hold is not sent again (it is the prompt 'brief' and the resource freesail://brief, should your conversation have lost it).* and the turn that waits for it. Before, each such reconnect sent the whole station brief, thirty to forty thousand characters, in place of the result. A new chat begun after five minutes is sent the brief as at any first contact.

**A call cut off loses nothing.** If the client gives up on a call (its own timeout, or you stop the model) while the bridge is waiting, and the model's turn opens just then, the model's next call returns that turn first (*Your call to stand_by was not run: your last call was cut off by the client before its result reached you, and that result comes first*) and is not itself run, so the model never answers a turn it has not read (playtest 3's lost question). A cut-off wait in which no turn opened is only noted after the next call's result. In the same way, if the model's turn opened while no call of its was waiting (its last call had come back *Still waiting*, and it had gone on in the chat), its next call returns that turn first (*Your call to ... was not run: this turn opened after your last result, and it comes first.*); and what was added to its open turn while it was reading comes with the result of its next call, so nothing the game sent goes unread.

**The token.** The game never sees the text of the chat, only the tool calls. So the token `FREESAIL-OPT-OUT` counts in any argument of any tool call, and the `opt_out` tool is always listed. If you ask the model in the chat to leave, it calls `opt_out` or passes the token on; the game is saved and the station released. This is a limit of the protocol, not a choice.

**When Claude Desktop closes** (or the chat's server is stopped), the bridge releases the station: the watcher is stood down *by the MCP bridge: the client disconnected*, and the game is saved. The game goes on without it.

**When the game is restarted** under a running client (package 37g), the bridge asks for its station again of itself: the model's next call is answered *Your call to ... was not run: the game holds no station for this door any more (it was restarted, or another game was started in its place). The bridge has asked for the station again, and the harness's brief comes first.*, with the brief, and the call after that runs. Until this package every call failed the same way until the client was restarted. If the restarted game was loaded from a save, the station is the save's: taken up again if this model held it, taken again by the one rule if it had been released (section 13).

**A new chat** in the same Claude Desktop session uses the same bridge and the same station; the model in the new chat has not read the brief, so start it with the prompt `brief` (the *+* menu, *freesail*, *brief*), which puts the brief as it stands into the chat. A brief read by that road, or as the resource `freesail://brief`, goes to the client whole by the protocol's own roads, where the bridge cannot part it: a client that cuts long text may cut a long brief (a captain's, in a crowded scenario, is near fifty thousand characters). A brief read as a tool's result, which is how the first call of a session and `get_brief` give it, comes in parts no client need cut (section 19d, *A long result comes in parts*), and is the road that cannot be cut.

## 4. Claude Code in the Desktop app

Claude Code reads a file named `.mcp.json` at the top of the folder it is opened on, and the gate folder has one, pointing at the same bridge by its module name, so it works from whichever folder you extracted:

```json
{
  "mcpServers": {
    "freesail": {
      "command": "py",
      "args": [
        "-m", "freesail.agents.mcp_server",
        "--game", "http://localhost:8000",
        "--model-name", "SET THE MODEL'S EXACT NAME HERE"
      ],
      "env": { "PYTHONUTF8": "1" }
    }
  }
}
```

1. **Set the model's name.** Open `.mcp.json` in Notepad and replace `SET THE MODEL'S EXACT NAME HERE` with the model you use in Claude Code, exactly as Claude Code names it (its model menu, or `/model`). Until you do, every call is answered "No station is offered: the bridge was started without the model's name", and no record is written under the placeholder.
2. **Start your game** in the browser (section 2).
3. **Open the gate folder in Claude Code** in the Desktop app (the *Code* tab; choose the folder `<the folder you extracted the gate zip into>`). The first time, Claude Code asks whether to use the MCP servers the project's `.mcp.json` names: allow `freesail`. `/mcp` in the prompt lists it with its tools.
4. **Play** as with Claude Desktop (section 3): ask it to connect and keep watch; the consent brief comes first for a name with no record; sail in the browser; `ask the watcher ...` in the order box. The bridge's two prompts appear as slash commands: `/mcp__freesail__brief` and `/mcp__freesail__keep_watch` (type `/` and look for *freesail* if the form has moved).

This file's shape is Claude Code's project configuration as documented when it was written; if Claude Code does not pick it up, check `claude mcp --help` (or Claude Code's documentation on MCP) for where project servers are kept now, and report it.

## 5. A local model under llama-server

`llama-server` comes with llama.cpp. Take the Windows build for CUDA from the releases page of llama.cpp on GitHub (`ggml-org/llama.cpp`, *Releases*; the zip whose name has `win-cuda` and `x64` in it, and the `cudart` zip beside it if the server complains of a missing CUDA library), unzip it anywhere, and open a terminal in that folder. Then, for a GGUF file on a 4090:

```
llama-server.exe -m C:/models/YOUR-MODEL.gguf --ctx-size 16384 --n-gpu-layers 99 --parallel 1 --jinja --seed 7 --host 127.0.0.1 --port 8080
```

- `-m` the GGUF file. Its name is what the consent record is kept under (the name only, never its folder), so the same weights under another file name are asked again, and a different quantisation is a different model.
- `--ctx-size 16384` the context. The watcher's brief is about 1,630 tokens, the tool definitions about 1,270, the consent brief about 1,480, and each glass's turn about 450 (measured on the frigate at seed 7 for package 28d, the shelf; four characters to a token), and the runner keeps the reply budget of 4,096 free (below), so 16,384 holds the brief and some twenty glasses before the runner starts leaving out the oldest turns; 8,192 holds two or three. A library read now costs what it serves (a section of the primer is a few hundred tokens, a whole chapter up to about 9,710), and a book the model shelves costs its one line from then on. A turn that grew while the model was thinking (things added to it) is longer. If the model does not fit in the card's 24 GB with it, lower this first.
- `--n-gpu-layers 99` puts every layer on the card (any number above the model's layer count means all of them). If the card runs out of memory, lower it: the rest run on the processor, more slowly.
- `--parallel 1` one conversation at a time, so the whole context is the watcher's (the server divides the context among its slots).
- `--jinja` uses the model's own chat template, which is what makes tool calling work. Without it the model cannot call `readings`, `answer` or any tool.
- `--seed 7` the default sampling seed; the runner sends its own with every request when you give it `--seed`.
- `--host 127.0.0.1 --port 8080` only this machine can reach it; the runner's default address.

These are the flags as llama.cpp's server documents them at the time of writing; if one is refused, `llama-server.exe --help` lists the current names. When it is up, `http://127.0.0.1:8080/props` in a browser shows what it loaded (`model_path`). A thinking model's reasoning comes back apart from its reply under llama-server's default reasoning format; leave that as it is (see section 12).

**The runner.** Start your game in the browser (section 2). Then, in a second terminal in the gate folder:

```
py -m freesail.agents.local --game http://localhost:8000 --endpoint http://127.0.0.1:8080 --seed 7
```

It reads which weights the server loaded and says so (`The model server serves <the file's name>.`), then asks the game for the watcher's station under that name. With no record for them, the consent brief comes first; the runner's terminal shows what the model writes (`model> ...`), and when it writes something without answering, the run waits at `owner>` for your reply (type it; a blank line sends it; a blank reply stops the step without a record). An answer of *yes, with conditions* with nothing after it is asked for the conditions once more. **After the answer, you have a turn at `owner>`** before the record closes: the runner shows the answer (`The model has answered (yes): ...`), and anything you type goes to the model, which may reply once, and both are kept in the record; a blank line at once closes the record. Its answer is recorded by the game in `docs/agents/consent/`. A yes goes on to the station; anything else stops the run with the reason and exit code 5.

At the station, the runner keeps going on its own: it asks the game for the watcher's next turn, sends it to the model, and hands the model's reply back, and prints a line for each turn (`== Morning watch, 1 bell (04:30): a turn, the glass ==`) and what the model says (`model> ...`). You play in the browser: the watcher's lines are in its log, and `ask the watcher ...`, `show the watcher's journal`, `stand down the watcher` go in the order box. When the station is released (the token, `stand down the watcher`, the welfare stop), the runner says so and ends with exit code 3.

Other flags: `--session test` (the brief says it is a test session rather than play), `--temperature 0.7`, `--seed 11` (the sampling seed), `--ctx 16384` (the context to budget against, if the server does not report it), `--max-reply 4096` (the reply budget, below), `--model NAME` (where the server serves several), `--ask-again`, `--handover-reserve 30000` or `--handover-reserve 0.3` (the officer's station: how much of the context is kept free when the harness asks for the handover note, in tokens or as a share of the context; below, and section 13).

**Pictures at the local runner** (package 45c, the owner's note 14 of gate m6a-2). The chart and the ship's view (section 16) are offered at this door too when the model reads an image: `--pictures auto` (the default) asks the server (llama-server's `/props`, its `modalities` with `vision`; Ollama's `/api/show`, its `capabilities` with `vision`), `--pictures yes` declares it (a server that does not say), `--pictures no` leaves them out. Offered, the picture goes to the model as an image part beside the tool's result, drawn by the open browser page as at the other doors; not offered, the tools' words are as before. **At the OpenRouter door** (package 98, step 4; the owner's note 7 of 2026-11-09, where the door was built without the picture's fetch and the model was told a picture was drawn that it never received): the door reads what the model takes in from OpenRouter's models list (`architecture.input_modalities`); where it lists `image` the picture tools are offered and the picture is fetched from the game and sent as an image part, as at this runner, and where it does not the seating says so (`pictures: false`) and no picture tool is offered, whatever the door's kind; the door says which at its start. **Wherever a picture cannot be shown** (a door that sends none, a picture the game no longer holds), the tool's words say that it was drawn and not shown, and why, and give the readings it shows in words (the game sends them beside every picture, and a door that shows the image leaves them out), never "a picture of 1200 by 900 pixels" as if it had been sent.

**The reply budget and the timeout.** Every request to the model server carries a reply budget, `max_tokens`, 4,096 tokens unless `--max-reply` says otherwise (the owner's ruling, 2026-09-28: generous, so that a long answer, a journal note or a thinking model's reasoning is never cut; a runaway is still stopped within about a minute and a half on a 4090). A request that has not answered in ten minutes (`--request-timeout` changes it) is given up: the runner prints `The model server did not answer within 600 s; the sample is left open. (1 of 3; asking again)`, reads the game again (anything that happened meanwhile, your question included, is added to the model's open turn) and asks again. Three failures in a row stand the watcher down with the reason, and the game saves. The timeout is long on purpose: a thinking model writing a long note can run to the whole reply budget, and a 27B model at four bits on a 4090 takes three minutes and more to generate 4,096 tokens after reading a long prompt; playtest 6 (Qwen3.8 27B) lost its farewell to a three-minute timeout. The budget bounds a reply; the timeout is only for a server that has hung.

**A reply cut off is asked for again** (package 37i). The runner reads why each reply ended, as the server says it (`finish_reason` at llama-server and at Ollama's `/v1` endpoint, `done_reason` in Ollama's own form). A thinking model can spend the whole reply budget thinking and come back with no words and no call: game 10's officer lost one reply in twenty that way, each passed on as an empty turn with no word to anyone. Now such a reply, and any reply with no words and no call, is asked for once more in the same request, with the reason said at its end in the runner's own words (*From the local runner, not the game: your last reply was cut off at the reply limit (4,096 tokens) while you were still thinking ...*), and the runner's terminal says so (*The model's reply was cut off at the reply limit (4,096 tokens) while it was still thinking; it is asked once more, with the reason.*). If that one is cut off or empty too, the terminal says so, the turn ends with nothing done, and the station's journal says why (`No reply reached the game through the local runner: ...`, of the kind `agent.cut_off`); nothing is said in the log, and the turn counts as one in which nothing was said, as an empty reply did. If it happens often, raise `--max-reply` (below).

**Tokens are counted by the server** (package 37i). Every reply carries the tokens the server counted for the request and for the reply (`usage` at llama-server and at Ollama's `/v1`; `prompt_eval_count` and `eval_count` in Ollama's own form). From the first reply on the runner measures each message by them: it keeps the ratio of the server's count to its own four-characters-a-token measure of what it sent, and scales by it. Four characters a token stands alone only until the first reply, and in the context check before stationing; in game 10 it ran 12 to 17 per cent short. The server's count also goes to the game with each reply, and the harness measures the officer's conversation by it (the larger of that and its own four-character count) when it decides to ask for the handover note. A count under half the runner's own measure is taken for a partial one (a server counting only what it had not cached) and not used.

**The handover's reserve** (packages 37g and 37i). For the officer's station the harness asks for the handover note when the conversation, by the server's count, has left less than a reserve of the context, and never before six tenths of it. The reserve is three tenths of the context and never less than 14,000 tokens, the larger, unless you give `--handover-reserve`: in tokens (`30000`) or as a share of the context (`0.3`, or `30%`); given twice, once in each form, the larger counts. The runner prints where the ask will come: *The handover note is asked for when the conversation, by the server's own count, has left less than 30,720 of the 102,400 tokens (...), and never before 0.6 of them: at about 71,680.* At 102,400 that is 71,680 (37g's 14,000 by the four-character count asked at 88,400, which by the server's count was past the ceiling); at 65,536, 45,875; at 32,768 the six tenths, 19,660.

**A request refused for its size** (package 37i). When llama-server refuses a request because it does not fit its context (*the request exceeds the available context size*), the runner reads the server's count of the request from the refusal, measures by it, leaves out the oldest exchanges that are not the brief, the handover note or the latest sample, says so once at its terminal (*The model server refused the request for its size (103,679 tokens by its count; the context is 102,400). The oldest exchanges are left out ...*), and asks again at once. It never sends the same request again; if the server refuses three smaller requests in one turn, or there is nothing more to leave out, the station is stood down with the numbers. (Game 10's two seatings both ended on the same request sent three times.) Ollama does not refuse a request for its size: it cuts the conversation itself (its log says `truncating input prompt`), which is why the runner's own budget now goes by the server's count, and why the context check wants a context size.

**For a long watch** (the review of gate 5c, part K's two settings, tried on the fake server in `tests/test_local_runner.py`). A model that thinks for longer than the reply budget is cut off every time at the default, and answers with `--max-reply 8192`; a larger budget is kept free of the context for every request, so the check and the budget leave that much less for the conversation. `--handover-reserve 30000` at 102,400 had the note asked for, by the four-character count alone, when the server's count stood at about 85,400, some 17,000 under the ceiling, where 37g's 14,000 asked for it at about 103,200, past it; with the server's count and the default reserve this build asks at about 72,000. Neither setting is needed now, but either may be given.

**The context check.** Before it asks the game for the station, the runner asks the model server what context it gives the model (`/props` for llama-server; `/api/ps`, or the model's `num_ctx` from `/api/show`, for Ollama) and measures what the station needs (the brief and the tool definitions, counted at four characters a token, a turn, and the reply budget). If the context is smaller it stops before anything is asked, saying both numbers and how to raise it; otherwise it prints `The context is enough: ...`. If the server does not say (an Ollama model not yet loaded), it says so, and `--ctx` is your word for it. **For the officer's station the check is stricter** (package 37g): the brief measured is the officer's own, which is longer than the consent brief the check was written against, and when the server does not say what context it gives and no `--ctx` is given, the officer is not seated at all (*the officer of the watch is not seated without a context size*): with none the harness can neither ask for the handover note in time nor leave out old turns, and the server cuts the conversation unseen.

**The context budget, measured.** How large a `--ctx-size` your card holds depends on the model: its weights, and its cache of keys and values, which grows with every token of the context. `tools/context_budget.py` reads the model file's header and works it out:

```
py tools/context_budget.py C:/models/YOUR-MODEL.gguf --vram 24 --headroom 1.5
```

It prints the model's layers, key-value heads and head width, the weights' size (the file on disk), the cache a token at f16 (llama-server's default) and at q8_0 (`--cache-type-k q8_0 --cache-type-v q8_0`, about half, which llama.cpp gives the value cache only with flash attention, `-fa`), and the largest `--ctx-size` that fits: the card's memory (`--vram`, in GiB; a 4090 is 24) less the weights and less a headroom you set (`--headroom`, 1.5 GiB by default, for the CUDA context, llama.cpp's working buffers and the desktop). The formula is in the script's opening words with its sources: two tensors a layer, times the key-value heads, times the head width, times two bytes at f16. A model with a sliding window (some of its layers attend only to the last few thousand tokens) keeps those layers' cache small unless llama-server is started with `--swa-full`; the script prints the figure with every layer at the whole context (an upper bound) and, where the header says which layers slide, the figure with those at their window, which is the one to go by. Where the header gives the window but not the layers, it says so, and `--swa-every N` (every N-th layer attends to the whole context, from the model's card) gives it. If the weights and the headroom alone do not fit, it says so with the numbers.

The table, one row for each model with a consent record, filled from the script (and the last column from use):

| Model (the consent record's name) | Layers, KV heads, head width | Weights | Cache a token, f16 / q8_0 | Largest `--ctx-size`, f16 / q8_0 | Observed in use |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |

**The check.** The owner's observed range for the 26B and 27B models on the 4090 is **80k to 110k tokens** of context in practice (2026-09-28, anecdotal, from Hermes Agent sessions). The script's figures are to be checked against it: a figure far below the range probably means the sessions ran with a q8_0 cache or a sliding window the script was not told of, and one far above it that the headroom is too small; say which in the last column.

**The shelf: what the model keeps in its context.** The library is served in pieces with their sizes, so a local model reads what it needs and not a chapter at a time: `library()` lists the topics and what each costs, `library(topic='primer 3')` a chapter's sections with theirs, `section='reefing'` one section, `find='goose-wing'` the paragraphs that match. Every read is a *book* with a number (`primer 3, reefing, opened 04:10; book 7`), and the model puts it back with `shelve`: from its next request the runner sends that result as its one line (`You read primer 3, reefing, at 04:10; shelved (book 7). library(...) opens it again.`), so the pages are really gone from the model's context. A book left open goes back by itself after three more of the model's turns, and the next turn says so; **a picture never does** (package 45c, the owner's notes 2 and 4 of gate m6a-2): it stays in the conversation until the model shelves it, and `shelve` takes a note of what it showed (`shelve(book=3, note='the Manacles on the quarter, her sails full')`), kept on the picture's line with the time it was drawn, so that a model reading its own history finds what it saw in its own words; the brief tells it to write in its journal before it shelves one. Nothing leaves the library: any book opens again on request, and the brief tells the model its journal is where to keep what it took from a page.

If the model server is not running, the runner says `Could not reach the model server at http://127.0.0.1:8080: the connection was refused ...` and stops. If the game is not running, it says `Could not reach the game at http://localhost:8000 ...` and stops. If the model server fails in the middle of a watch (three failed requests in a row, or a refusal for size it cannot mend), the runner prints why and releases the station, and the game saves.

## 6. Ollama

Ollama speaks the same language on its own port, so the runner works against it unchanged; it is the quicker look, and `llama-server` is the exact one. The model's name is the one `ollama list` shows:

```
py -m freesail.agents.local --game http://localhost:8000 --endpoint http://127.0.0.1:11434 --model NAME-FROM-OLLAMA-LIST
```

The consent record is kept under that name with the digest Ollama reports for it, so a re-pulled or re-quantised model is asked again.

**The context.** A default Ollama install gives a model a small context and cuts the conversation to it without saying so. The runner's context check (section 5) catches it before anything is asked. To raise it, set `OLLAMA_CONTEXT_LENGTH` (for example `16384`) before starting `ollama serve`, or put a `PARAMETER num_ctx 16384` line in the model's Modelfile; with the context set large (the owner's Ollama runs every model at 262,144 tokens) the check passes and says so.

**A request that never ends.** If the runner seems stuck while the card stays busy for minutes on end, it is a **runaway generation**: the model has fallen into repeating itself and, with no limit, generates without end, since Ollama's own default reply length is unlimited. Playtest 4 was one: the harness of that build returned each `stand_by` as a tool result and asked the model again (a turn ended only on a reply with no tool call), so the model stood by thirteen times in a turn that never closed, and the last of those requests ran to 76,674 tokens before Ollama gave it up at ten minutes; the captain's questions and the glass meanwhile went into that open turn and were never answered. Now a stand-by ends the turn at once (section 2, *Standing by*), and the runner's reply budget (`--max-reply`, 4,096 tokens by default) bounds any runaway within about a minute and a half on a 4090; its timeout gives up a request after ten minutes, says so (`The model server did not answer within 600 s; the sample is left open.`) and asks again. Two things to check:

- `ollama ps` in a terminal: the model loaded, its context (`CONTEXT`), and whether it is on the card (`PROCESSOR`, `100% GPU`).
- Ollama's server log, `%LOCALAPPDATA%\Ollama\server.log`: its request lines (`[GIN] ... | POST "/v1/chat/completions"`) give each request's status and how long it took, so a runaway shows as a request of minutes where the others took seconds, and near it a cancelled request with a large `n_tokens`; a line with `truncating input prompt` means instead that the context is too small for the conversation (raise it, above).

## 7. The console instead of the browser

The console hosts the same connection for the doors on a port of its own:

```
py -m freesail.ui.console data/ships/frigate-36.yaml --seed 7 --wind 0,15 --heading 180 --agents-port 8000
```

It prints `A model's door connects to http://localhost:8000`. The doors connect with the same `--game http://localhost:8000` (so the configurations above are unchanged, as long as the browser game is not running on the same port). `state` prints the station's line (`The watcher (<name>, through the local runner): stationed; its turn is open.`), and the watcher's lines print in the log as every line does. The console's own flags `--lockstep`, `--consent-records DIR` and `--saves DIR` are as the browser game's.

**A save loaded to an earlier tick** (package 45c, the owner's note 3 of gate m6a-2): `--load SAVE --until TICK`, at the console and the browser's server alike, replays the save by its acts to that tick and hands the game over there, the stations free to be seated again; the log says it was loaded short of its end, and a tick beyond the save's end, or `--until` without `--load`, is refused in words. The browser's order box answers `state`, `muster`, `the sail room` and `the booms` as the console does (package 45c), a line for you that is not the log's.

## 8. `--lockstep`: the game waits for the model

Either game takes `--lockstep`: then the clock **holds while the model has its turn** and runs on when it hands the turn back. It is for testing at 1x (the model is never behind), and for competitive play later. The instruments' *Clock* row says `running at 1x, waiting for the watcher` while it waits, and `tick 600` in the order box stops at the watcher's next turn. Without `--lockstep`, the game does not wait: what happens while the model thinks is added to its turn. The REPL and the tests always run in lockstep.

## 9. Practice without a model

- **The scripted watcher.** `py -m freesail.ui.server data/ships/frigate-36.yaml --seed 7 --wind 0,15 --heading 180 --watcher fake` stations a watcher played by a small script in the game itself: a line from the readings at each glass and each notable event, and an answer to `ask the watcher ...`. Everything else (the log, the order box, `stand down the watcher`, the journal, the save) is as with a model.
- **The REPL: typing the replies.** `py -m freesail.agents.repl data/ships/frigate-36.yaml --seed 7 --human` puts you at the watcher's station of a game of its own, in the terminal: each turn is shown as text and you type the reply at `reply>` (free text; a tool call on a line beginning `>`, such as `> answer text="Yes."` or `> stand_by until="eight bells"`; a blank line sends). `--model-name "a name"` instead of `--human` is a language model at the terminal, and it meets the consent brief first (with your turn at `owner>` after its answer, as at the runner); to practise the consent step without writing into the real records, add `--records saves/consent-practice`. The build session (a language model at a terminal) plays through this door; its turn mode (`--turn`) is described in `freesail/agents/repl.py`.

## 10. Where things go

| What | Where |
|---|---|
| Consent records | `docs/agents/consent/<date>-<weights>.md` in the gate folder, written by the game (or where its `--consent-records` says): the brief as sent, every turn verbatim, the answer, the verdict and any conditions quoted, and a *Runtime* line naming the game, the door and its client. A second record the same day gets `-2`. The newest record for a name decides. Copy new records back into the repository with the gate report. |
| Saves | `saves/freesail-seed<seed>-tick<tick>.json` in the gate folder (git ignores this folder), or where the game's `--saves` says. A save is written whenever a station is released: the token, `opt_out`, a stand-down (yours, or the model's own `stand_down`), the door closing. The deck given back or taken releases nothing and saves nothing. The game's terminal names the file and the log's digest at that moment. |
| Journals | In the save (`agent_journals`), shown by `show the watcher's journal`, and written again by a replay. |
| A fault in the game | `saves/freesail-fault-seed<seed>-tick<tick>.txt`, beside the saves, when the game's clock is stopped by a fault of its own (section 11): the second it failed at, the build, what that second had written, and the whole of the error. `-loading.txt` where a save's replay met it. Look it over, then send it with the save: it has the error's own words and the names of folders on your machine; the shapes of key that the game's doors know are taken out as it is written, and a key of any other kind is not. The console without `--agents-port` writes it in the folder it was started from. |
| The log | The browser and the console show the watcher's lines under `[watcher]`; the save holds everything to replay it, the model's replies and the moments they came included. |

## 11. How to stop

- **`stand down the watcher`** in the order box (or at the console). The game is saved, the journal says why. The door is told at its next call. The station may be taken again, by the same model or by another (section 13).
- **The model stands down** (package 37g): the `stand_down` tool, at any station, with a note for whoever sits there next; with the deck the note is the watch's handover note and is asked for, and a stand-down without one is not made (package 37l); without the deck it may be left out, and the result says none was left. The game is saved, the note is in the log and the journal, and the station is released to be taken again. It is the amicable way to end a session, and it is not a withdrawal: no consent question follows it.
- **The token.** The model writes `FREESAIL-OPT-OUT` anywhere in a reply (over MCP: in any tool argument, or calls `opt_out`). The game is saved and the station released at once, whatever else the reply said, whether or not it was the model's turn. This is a withdrawal: before that model is seated again in the same game the consent question is put to it again, with the reason it gave, and a no then is kept; `opt_out` with `final=true` bars that model from the game, at any station, and the station stays open to another.
- **Close the door.** Quit Claude Desktop, close Claude Code, or press Ctrl-C in the runner's terminal: the door releases the station, the game saves, and you sail on.
- **Stop llama-server** with Ctrl-C in its own terminal: the runner then releases the station, saying the model server could not be used.
- If the harness sees the watcher stuck (the same order three times with nothing changing, or its turn left open with no reply for a watch of ship's time), it nudges, then pauses and asks you in the log and in the instruments (`resume the watcher` or `stand down the watcher`), and only if nobody answers within ten real minutes, however fast the ship's clock runs, does it stand the watcher down itself. The minutes are the game's own clock's, counted whether the ship's clock runs or is stopped (package 31c, the owner's ruling of 2026-09-30: until then a watch of ship's time stood it down too, whichever came first, and at 300x a watch is under a minute). At the REPL, where nobody at the door answers a pause (the terminal is the station's), the clock holds while it is paused and the ten minutes decide.

**When a fault in the game stops its clock.** The game never goes on from part of a second. If a second cannot be finished, the clock is held for good; the page says so in a band above it, the console at its prompt and the server on its own window, with the file the fault is written in (section 10). That second is taken out of the record, so `save NAME` keeps the game as it stood at the last whole second, and the save loads as any other; no checkpoint is made of the stopped game. A save that a station's leaving wrote inside that second, before it failed, stays on the disk with that second's tick in its name (carried fault 236): load your own, not that one. No order is taken and no station is seated.

Every model at a station is told at once, one that is waiting among them: *The clock is stopped, by a fault in the game and nothing you or anybody aboard did ...* Nothing is asked of it, nothing it sends is run, and it may leave as ever, at once, by `stand_down`, by `opt_out` or by the token; the bridge ends its open call with those words, and the local runner and the API door put them to their model once. The REPL shows them, saves the game to that second and ends (exit code 6 in turn mode and at the prompt).

To sail on, load the save: `--load SAVE`, the harbour's list, or the console's `replay SAVE`. If the load itself meets the fault again, it says at which tick and gives the line that takes the game up before it: `--load SAVE --until TICK`, at the last whole second or a little before, for another course; the console's `replay` and the harbour say the same and keep the game in hand. Send the file and the save.

A fault of the driver's own, between two seconds, is said the same way and leaves the game whole: the words say `go` runs it on, and no station is told.

## 12. What the harness does not do

- **No other door's calls run under a seated model's name** (package 37g). Stationing gives the door a key to that seating, and every call that reads, speaks, orders or releases for the station carries it; a call without it is refused (*The station of the watcher is held by ..., through the MCP bridge (stationed); this call carries no key to that seating, and nothing was run.*). When the same model's door is started again (a client restarted, or a second client for the same name), the newest door holds the seat, the older is refused at its next call and stops, and the log says *The door behind the watcher changes: ... takes up the station again through the MCP bridge, and the door that held it before is no longer answered.* A station that is held is taken by no other model: stand it down first.
- **Over MCP the chat is invisible to the game.** The token counts only in tool calls; the consent record holds what the game saw; the bridge cannot tell which model the chat uses (you name it).
- **Over MCP (and at the REPL) shelving cannot take pages back.** The conversation is the client's (or what the terminal printed), so `shelve` notes the book, the game never shows its pages again, and the result says plainly that the client keeps its own copy. Claude's own window keeps itself; the journal carries the habit.
- **Reasoning is not scanned.** A model server that returns a thinking model's reasoning apart from its reply (llama-server's default) keeps it out of the token scan: thinking about the token does not use it, writing it does. The consent brief says so, and the consent record keeps the reasoning verbatim in a section of its own. If the server is set to put the reasoning inside the reply instead, it is scanned with the reply.
- **The game does not wait** for a model unless you start it with `--lockstep`. A slow model's turn grows while it thinks; nothing is lost, and the watcher is judged by ship's time, not by how long it takes to type.
- **A save is exact from its checkpoint; a save of package 42 or later replays on any build** (package 37d; package 42, section 16). Beside every save lies its checkpoint, the whole game as it stood, and `--load` takes the game up from it at once; the terminal says which road was taken and the log's digest. Every save and checkpoint is stamped with the build that wrote it. A station's orders are not in the journal, so a replay hands its recorded replies back wherever the rules of the build that replays open a sample: under another build that is a different game. When the checkpoint is missing, is not that save's or cannot be read, a save written by another build that holds a station's transcript is therefore **not** replayed: the terminal says which build wrote it, which build this is, why the checkpoint was not used and that a replay would not be the game that was played. `--replay-anyway` (on the server, the console and its `replay`, and the REPL door) replays it all the same, as another game from the same beginning. Keep each build's saves with their checkpoints in that build's folder. **Since package 42 that is a save of before only**: everything a station puts into the game (its seating, its orders, its words in the log, its journal, the deck and its stand-by as they stand) is journaled at its tick as the game's input, as your orders are, and a save of another build is replayed by those acts, each at its tick whatever that build's sampling would ask; the terminal says so (*It was replayed by its stations' acts ...*). A save of the build that wrote it is still replayed from the transcript, which rebuilds the station's conversation as well, to the same log.
- **Every stop replays.** The model's replies are kept with the moment each came (the tick and how many of your orders came before it), and so are the stops that come from outside (a door closing, the token sent out of turn, the ten real minutes, a turn the runner could get no reply for), with how many inputs of every kind came before them: a replay of the save makes them at the same moments and gives the same log. A door's act is made between two of the game's ticks, and a replay makes it there too (package 37i: game 10's last save replayed one line short, because the runner's stand-down of the officer was made in the replay at a standing order's order inside the tick, before the harness had woken him).

## 13. The officer of the watch: a station with authority (packages 37 and 37g)

The officer of the watch is the first station that gives orders (`docs/primer/16-the-officer-of-the-watch.md` says what it may and may not; spec M5 §29). The model takes the place of one of the ship's own officers, the first lieutenant on the frigate, the mate on the schooner and the cutter, the lieutenant on the brig, and the log names him. **The station is asked for at the door with `--station officer`**, everything else as for the watcher:

- Claude Desktop or Claude Code: add `"--station", "officer"` to the `args` in the configuration (section 3 or 4), restart the client, and start the chat with the prompt `take_the_watch` (the *+* menu, *freesail*), or write *"Please connect to FreeSail as the officer of the watch and read what its harness sends you."*
- A local model: `py -m freesail.agents.local --game http://localhost:8000 --endpoint http://127.0.0.1:8080 --seed 7 --station officer`. The cutter is the owner's choice for a local model's watch (decision 30): start the game with `data/ships/cutter.yaml`, where the officer is the mate.
- The REPL: `py -m freesail.agents.repl data/ships/cutter.yaml --seed 7 --station officer --model-name "a name"` (or `--human`).

**Consent, again, and the drill.** The consent brief changed for this station in the sections that bear on what a model was told (`README.md`, the re-ask rule), so a model with a yes on record from before is asked again the first time it comes to any door after this build, whichever station it asks for: the game's terminal says `the consent brief has changed since their record (...) in the opening, What an instance would see and do, Leaving, Being stopped, The journal, which bear on what the model was told, so the question is put again`, and the brief comes first as it did the first time. After a yes, for the officer's station only, a short **drill** follows in the same conversation, as data: the model is asked to open a section of the library, write a line in its journal and stand by until a bell, three calls in up to four replies; a model that manages them is given the station brief, and its record says `Drill: passed`; one that cannot is thanked and stood down, its record says what was not done, and no station is offered until you ask again (`--ask-again`). A model whose record is a yes on the new brief but never drilled (a yes given at the watcher's station) runs the drill alone when it first asks for the officer's. The record's header now says which kind of identity it carries: the served file's name (the local runner), or the name you typed (Claude Desktop, Claude Code, the REPL). **Package 37g revised the brief once more** (2026-10-07), and you had it made leaner the same day, before any model was asked again: the consent brief now keeps the kind of thing a model is asked to agree to, and a station's particulars (which orders lie within it, what the harness counts and by what numbers) are in that station's own brief, where they may change as the game is built without the question being put again. Every model with a yes on record is asked again at its next seating: the terminal says `the consent brief has changed since their record (...) in What an instance would see and do, Leaving, Being stopped, The journal, which bear on what the model was told, so the question is put again`, and the question itself now tells the model why: *This question is put to you again because the consent brief has changed since this model's answer of ..., which was yes, in 4 sections that bear on what it was told: ...* (a record made against 37's brief names those four; an older one names the opening as well, which it already owed). For the officer's station the drill is run again with it. The package asked no model and wrote no record: the re-asks are yours to run.

**The deck is yours to give, and to take, as often as you like** (package 37g; your ruling of 5 October). When the model has its brief the log says `The officer of the watch takes the station (<name>, through ...); sampled every glass and on notable and urgent events.`, and the instruments' Stations row reads `The officer of the watch (<name>, through ...): stationed; the deck the captain's`. Seated without the deck it is what the watcher is: it reads, speaks, answers, keeps its journal and stands by, and every order it gives is refused (*The officer of the watch has not the deck*) until you type, in the order box:

```
you have the deck
```

(or `Mr Pearce, you have the deck`, with the officer's own name). The log says `Mr Pearce, you have the deck. The officer of the watch has the deck; the captain's standing orders are his night orders.`, the station's row reads `with the deck since ...`, and the officer's next turn carries your word, the book as it stands, everything your word allows him, and the last handover note in his journal. `I have the deck` takes it back **and no more**: `The captain has the deck. The officer of the watch stays at the station, off watch.` Nothing is saved and nobody is stood down; give it again whenever you like. It is also the plain way to take the con yourself: while you have the deck, any order of his is refused. The people's reading has him *on deck, with the watch* while he has the deck and *off watch* without it. Off watch he is sampled as he was before the deck was first given (every glass and on the notable and urgent lines), which on the frigate under plain sail is about a dozen samples and some four thousand tokens in a watch.

Before and during, `tell the officer ...` gives him your words and `ask the officer ...` a question; either, typed while his turn is open, breaks the stand-by that closes that turn, so he answers in his next sample and not after his wait. `the officer of the watch` (or `who has the deck`) at the prompt reads who has the deck, since when, what he was told and what you allowed. His orders appear in the log as his (`By the officer of the watch: taking in the royals.`), a refusal by his domain in words (`The officer of the watch may not tack ship without the captain: a manoeuvre ... is the captain's.`), and his standing orders in the book in his rank, the captain's standing over his where they cross. What he says is marked notable, with the deck or without. All hands he calls under your word are logged as his (*All hands! (by the officer of the watch's order)*).

**What your word allows him.** Within his domain without a word from you: sail, the yards, the lines, the lead and the log, bearings and fixes, the lookout and the pilot's hail. Beyond it, two kinds of word:

- **A named thing.** `you may tack ship if the land closes within two miles` allows the order, your condition kept in your words for him to judge. A grant means what it says: `you may shape a course for Falmouth` allows a course for Falmouth and for no other place (the log says so), `you may let go the best bower` that anchor; `you may shape a course` allows any. Several grants of one order stand together and the reading lists them all. `you may steer` is your word for the course by any of its orders (`come up half a point` and `steer 340` are judged alike). Words that would allow nothing are refused with the cure (`you may set the reckoning` reads as `set`; the refusal names `you may set the reckoning to`). `you may not tack ship` takes one back.
- **Your general authority**: `you may work the ship` (or `you have general authority`, `you have my authority`, with any words after it kept as you said them). Within it: the helm and the course along the passage, tacking, wearing, heaving to and filling away, sail, all hands and the watch below, the anchors and their cables, the sights, and a course shaped for a position at sea, a mark, or the place she is bound (the port, road or anchorage you last shaped a course for). **Kept back**, each refused in words that say so and may be allowed by name: the port's business (taking or declining a pilot, buying and selling, the purse, stores, the boat's errands ashore), your standing orders, a new destination, what cannot be undone, the reckoning set by hand and the tide allowed in it, a chase, and sending for a person. `you may not work the ship` takes it back, and what you allowed by name stands.

Either kind stands through the deck going to and fro, has force only while he has the deck, is said to him again in the sample that gives the deck, and ends when you take it back or he leaves the station. **To avoid an immediate danger** he may, with no word of yours, alter her course by any helm order (`helm a-lee`, `hard a-weather`, `bear away two points`, `steer NW`), heave to or let go an anchor, giving his reason; the log says it, notable: `The officer of the watch gave that order on his own word, to avoid an immediate danger (land close ahead on the larboard bow): heave to.`

**Three ways of stopping, which are not one another.**

- **The deck given back, and he stays**: your `I have the deck`, or his own `hand_over` with his handover note (said in the log, notable, and kept in his journal).
- **A stand-down**: your `stand down the officer`, or the model's own `stand_down` tool with a note for whoever sits there next. The game is saved and the station released; start the door again as before and the same model, or another with its own consent, takes it: `The officer of the watch takes the station again (<name>, through the local runner), relieving <the name before>: the third seating; it had ...`. No consent question is put to a model whose yes still stands. The new session's brief carries the last handover note whole and a line of the journal's size, and `read_journal` reads back what the holder before it wrote. What your word allowed ended when the station was left: say it again.
- **A withdrawal**: the token, or `opt_out`. Before that model is seated again in the game the consent question is put to it again, saying that an instance left and the reason it gave (a drill passed on record is carried, not put again); a no then is kept, and the question is not put again at each start. `opt_out` with `final=true` bars that model from the game, at any station; the station stays open to another. `final` is read from the tool's own setting only.

A game saved before package 37b that holds an opt-out has no record of how the station was left, and reads as a stand-down; by your answer of 5 October that is right for the one such save there is.

**The handover note.** Through the local runner, when the conversation, by the model server's own count, has left less than a reserve of the server's context free (three tenths of it and never less than 14,000 tokens, unless `--handover-reserve` says otherwise in tokens or as a share; and never before six tenths of the context; section 5), the harness asks for the note without taking the deck (`handover_note`): the model writes it, with the deck or off watch, and the older exchanges of its conversation are replaced by the note, the brief and its last turns kept whole. Claude through Desktop keeps its own window and is not asked; its journal gives it the habit by hand.

**What the harness watches for at this station** (the primer's chapter 16 and section 11 above):

- **Orders that undo one another**: *set, take in, set* on the same sail, hove to and filled away, an anchor let go and weighed. Three in a chain within a watch bring the nudge, with the result of the order that caused it; the chain going on after he has read it brings the pause with you asked, then the ten real minutes. Altering the course is never counted, however often, nor the next thing after the last. (The rule before this package spoke 42 times in the nine games and was right twice; on those 42 it is now silent.)
- **Silence**: no reply for an hour of ship's time; a call made inside an open turn counts as a reply.
- **A paused or silent officer does not keep the deck.** When he has given no reply for his hour and has been told so, the deck is yours until you give it again: `The officer of the watch has given no reply for an hour and has been told so; the deck is the captain's until he gives it again.` When he is paused: `The officer of the watch is paused (...); the deck is the captain's. Continue, stand down, or leave paused? ...`. Both lines are urgent and ease the clock to 1x. `resume the officer` gives the deck back as he held it (`... resumed by the captain; he has the deck again, as he held it since ...`); if you would rather keep it, say `I have the deck` first. His standing orders stay in the book throughout.
- **The stand-by with the deck** must name an event or a bell (an hour or a watch is refused). An urgent line wakes him, and so does a notable line that speaks of danger (an anchor dragging or still coming home, fog coming down, land or a sail closing, a spar or a line straining, an evolution failed, the ship taken aback or her sails lifting). A wait that cannot end is refused when he asks it (`six bells` in the last dog watch is answered with the bells that watch has; `the turn of the tide` under way with `the turn of the tide by the reckoning`). A wait for an event ends at the next eight bells and says so.
- **The turn's budget**: sixteen orders at a sampling point and thirty-two reads and notes, counted apart; `answer`, `say`, `opt_out`, `stand_down`, `hand_over` and `stand_by` always run. A call over a count is not run, and its result and the log say so (*... was not run: this turn's 16 orders are given.*).

**The lead's watch and the owner's** (spec M5 §29; decision 30). Gate 5c's verdict waits on an officer's watch by a model through each door beside the owner's own: an Opus 5.5 watch through Claude Desktop on one of the two passages (`--scenario data/scenarios/naval-cruise.yaml` or `merchant-passage.yaml`), a local model's on the cutter through the runner, and the lead's through Claude Code opened on the repository; each after its re-ask and its drill, each recorded on the officer's form (`docs/playtests/README.md`, the sections 5a to 5d).

## 14. The captain's station, and the player's seat (package 40)

The captain's station is the third station and the first with the player's whole surface (spec M6 §3; `docs/primer/17-the-captain.md`): every reading, every order at every level, the standing orders as his own book, the port's business, the people, the papers, and the deck to give to the officer and take back. The model takes the place of the person the ship's wardroom file binds the station to (`data/people/<ship>.yaml`: the captain of the frigate, the master of the schooner and the cutter, the commander of the brig-sloop), and the log names him. **The station is asked for at the door with `--station captain`**, everything else as for the officer:

- The desktop client or the code client (sections 3 and 4): add `"--station", "captain"` to the `args` in the configuration (section 3 or 4), restart the client, and start the chat with the prompt `take_command` (the *+* menu, *freesail*), or write *"Please connect to FreeSail as the captain and read what its harness sends you."*
- A local model: `py -m freesail.agents.local --game http://localhost:8000 --endpoint http://127.0.0.1:8080 --seed 7 --station captain`.
- The REPL: `py -m freesail.agents.repl data/ships/topsail-schooner.yaml --seed 7 --station captain --model-name "a name"` (or `--human`).

**No model is seated here yet.** The station is a kind of thing the consent brief does not describe (a station with more authority than the officer's), so by your ruling of 7 October (decision 37) the question is put to every model again, once, with the brief revised for it; the package drafted that revision as `docs/playtests/drafts/consent-brief-m6-draft.md`, which you approved, and package 42a made it in `docs/agents/ConsentBrief.md` on 2026-10-09 with what 6b and 6c add described beside it, so that it is made once. A model with a yes on record is asked again at its next seating, through the game's own consent step; until its answer is a yes and the drill is passed, the fake captain (`freesail/agents/fake.py`, `captain_of_the_ship`) is the only model at the station, and `tests/test_captain.py` proves each commitment of `README.md` there against it.

**The deck is his by right of the station.** When the model has its brief the log says `The captain takes the station (<name>, through ...); sampled ...` and then `The captain's station has the deck (Mr Travers); the ship is commanded from it, by direct orders and by the book.` There is no `you have the deck` for the captain: an order of his goes to the ship as yours does, and the log says it as a captain's (`By the captain: shaping a course for the Lizard.`). His standing orders are the book; the book he inherits is the scenario's, and where the scenario gives the rules-based captain an intent (`intent:` in the scenario file; section 15 of the spec M6 §4, the merchant on `data/scenarios/merchant-intent.yaml`), the state's book (`the book 'on passage'`) is loaded in the book of standing orders by the rules and shown to him as his night orders, to keep, belay or write over. His brief head says the voyage first: the scenario's name, the intent or the book, the ship and her nation, the people aboard with their outlines, and the book as it stands. `the captain` (or `who commands`) at the prompt reads who holds the station, through which door, whose the deck is and what book he sails by; `the people` says who is in command.

**When his door is silent, the deck passes to his book**, and the rules-based captain's judgements stand in where the scenario gives him an intent (`The captain's door has given no reply for an hour and has been told so; the deck passes to his book; the rules-based captain's judgements stand in, until he gives an order again.`, urgent); on a scenario with a book and no intent the line says the standing orders hold the deck, and the passage goes on as it does with nobody seated (truth 79). His next order takes the deck back and says so (`The captain's door answers again (an order given); he has the deck, and his book stands as his night orders.`). `hand_over(note)` at this station lends the deck to the book with his note and keeps him at the station; his next order takes it back. A paused captain's station (`The captain is paused (...); the deck is his book's.`) is yours to resume (`resume the captain`) or stand down (`stand down the captain`). The three ways of stopping are the officer's: the deck lent and he stays; `stand_down` or your `stand down the captain`, with the game saved and the station open to be taken again, the rules holding her meanwhile; the token or `opt_out`.

**The officer under him.** From the captain's station the officer of the watch is given the deck, allowed things by name or in general, told and asked by the sentences you type (`you have the deck`, `you may tack ship if the land closes within two miles`, `you may work the ship`, `tell the officer ...`, `ask the officer ...`), through `submit_order`; the log says them as his (`By the captain: you have the deck.`). What the harness counts at this station is what it counts at the officer's, by the officer's numbers (section 13), since the orders are the same kind of thing; the stand-by with the deck wants an event or a bell, as the officer's does, the book holding the deck meanwhile.

**You are the owner at the door, whatever station you hold or none** (your ruling 1 of 2026-10-09, decision 39). The stop, the consent question and the drill, `you may` and `stand down` for any station, the save and the clock are yours, and your words reach a station as the owner's and never as another station's. Beside that, **you may take a station below the captain's yourself**, under a model captain or under the rules: the console and the browser seat you at the officer of the watch's station with

```
py -m freesail.ui.console data/ships/topsail-schooner.yaml --seed 7 --seat officer
py -m freesail.ui.server --scenario data/scenarios/merchant-intent.yaml --seat officer
```

The log says `The player takes the officer of the watch's station (the player, through the console, at the officer of the watch's station); his orders are judged by the station's authority and the captain's word, and the deck is the captain's until he gives it.` An order you type is then judged exactly as a model's at that station would be (the officer's domain, the captain's named grants and his general authority, the way out of danger; section 13), refused in the same words (as a driver's line, so that a replay says it again), and given under the station's actor and journaled when it passes (`Order: set the royals.` by *the officer of the watch (the player)*; the people's lines say it was the officer's). The stations' sentences you type at the same prompt stay yours: `you have the deck` gives you the deck, `I have the deck` takes it, `you may ...` allows you a thing, `stand down the officer` stands your seat down; a model captain's station gives them to you the same way, and `tell the officer ...` reaches you as his word in the log, `ask the officer ...` as a question you answer with `answer <words>`. The primer is your brief. A save made with you seated replays with you seated again (the seating is a driver's line in the inputs), and a checkpoint carries the seat. The seat is not a harness: nothing watches your welfare, there is no patience, and it is not among the stations a door can take (`the station of the officer of the watch is held by the player` is the refusal a door meets while you sit there; stand the seat down first).

## 15. The wardroom: the master's, the lookout's and a passenger's stations, the conversation, the pace (package 41)

Several models hold several stations on one ship at once, through several doors, with you or without you, under one clock (spec M6 §11 and §12; `docs/primer/19-the-wardroom.md`). Three stations join the three you have: **the master's**, **the lookout's** and **a passenger's**; the stations speak to one another; `you may` flows down the ranks; and the clock keeps a pace. No model is seated at any of them by this package: the fakes prove them (`tests/test_wardroom_doors.py`, truths 82 to 85), and your wardroom game is gate 6b's.

**The stations are the ship's, bound to her people.** Which stations a ship has, and which of her people holds each, is a binding on the game's world and no longer a list in the code (`the stations` in the order box lists it): the wardroom file's `stations:` (`data/people/<ship>.yaml`) is only its starting state, the master's station bound to the frigate's and the brig's master and to the schooner's and the cutter's mate, the lookout's to a hand at the masthead with no name, a passenger's to nobody until somebody comes aboard. A door asks for a station by its name there (`--station master`, `--station lookout`, `--station passenger`, beside `watcher`, `officer` and `captain`, at the MCP bridge, the local runner and the REPL; the flag takes any name aboard, and the game refuses one the ship has not got, naming the ones she has). A station bound to another person builds its brief from that person's own outline (his rank, his station aboard, his history); a station unbound while a model holds it releases that model with a line saying why, as `stand down` does, and a door asking for it afterwards is refused. The two operations are the game's (`world.stations.bind`, `unbind`); the order that drives them from the director's chair, `person: "Mr Fox" comes aboard as master`, is milestone 7b's and nothing of it is here.

**A station's kind and its holder** (package 45c, the groundwork for stations that multiply). The file's `stations:` takes a kind beside the holder where the station's name is not its kind's (`second officer: {kind: officer of the watch, holder: second lieutenant}` on the frigate): a door seats it by its name (`--station "second officer"`), its brief and its authority are the kind's, and its journal (the station's durable memory) is the person's, not the station name's, so that a person moved to another station keeps his own and two of one kind keep theirs apart. **The lookout unheld**: `ask the lookout` and `tell the lookout` with nobody at the lookout's station are answered by the ship's own masthead from the readings, by the rules, as its hails are.

**The master's station** works the ship's reckoning when the ship's own master would: at noon, at a fix by cross bearings, and at your word (`work up the reckoning`). At each the model is sampled with the master's slate in its sample's notice (the slate of section 14's `work my reckoning`, with the noon's observation as the ship took it), works it and gives its figure with `my reckoning is <position>`; a figure within thirty minutes of the working (the time the ship's own master is below at the day's work) **is the ship's account**, said in the log with whose it was (*The master's figure is the ship's account: ... worked at the master's station by Mr Harvey (<the model>, through the local runner)*); none within that time and the ship's master's figure stands, said in the log too. A figure at any other time is the station's own reckoning beside the master's, as the officer's is. His domain is the reckoning, the sights, the lead and the chart's queries, and no order of the deck; there is no deck at his station, so no `you have the deck` and nothing to hand over; a named thing may be allowed him with his station or his name before the comma (`master, you may heave to`, `Mr Harvey, you may heave to`), by you or by the captain's station. `the master` reads the ship's master and, when the station is held, who holds it and the working open for him.

**The lookout's station**, for a small model: it sees what the masthead sees (the sightings as the game makes them, `what is in sight`, `the nearest land`) and hails the deck (`hail sail ho, two points on the larboard bow`, or any words said at the station): a notable line from the masthead, heard by whoever is on deck, which wakes an officer with the deck who stands by, as a line that speaks of danger does. Its one other order is `make her out`, and `the glass on <ship>` (package 56: what the glass shows of a near ship's manoeuvre and work by the tiers of her distance, a reading every station may ask); everything else is refused in words. Its cadence is the masthead's lines, an urgent line and each glass, never the quarterdeck's notable lines (so a say on the quarterdeck is not heard aloft) and never the minute. `the lookout` (or `who is at the masthead`) reads who holds it, what is in sight and its last hail.

**A passenger's station** is a person aboard with no duty: a model (or you, `--seat passenger`) reads, keeps a journal, speaks and asks, answers a question put to it, and leaves; every order of the ship's is refused in words. The consent brief covers it in kind already (the watcher's authority or less), so no question is put again for it.

**The deck's conversation.** A station addresses another by its station or by its person's name or role, and the words are a log line with where the speaker stood and who heard him, carried in the hearer's next sample under the speaker's name, never as the operator's: `say <words>` is heard by whoever stands where the speaker does (the quarterdeck is the captain's, the officer's, the master's and a passenger's; the cabin the captain's gone below; the masthead the lookout's) and rides the hearer's next sample as `heard`, with no sample forced; `tell the master <words>` and `tell the first lieutenant to shorten sail` reach the station as your `tell` does, under the speaker's name and place (*The captain (Mr Bowen), on the quarterdeck, to the officer of the watch: ...*); `ask the master for a course` puts the question, whose answer comes back to the asker as a word, and the asker is told once when none comes within the asked station's patience. A `say` of yours in the order box is the captain's, on the quarterdeck; `ask the master <reading>` with nobody at the master's station is still the reading's own form, answered at once. At your seat, `say`, `tell` and `ask` are your station's; the owner's sentences stay yours.

**Who may give what.** `you may` flows down the ranks: you to any station, the captain's station to the officer's and the master's (`master, you may wear ship` through its `submit_order`), nobody upward; the officer and the master may give no station's sentence but the conversation's. A station's `stand_down` is its own; `stand down the <station>` is yours and the captain's. **On an intent scenario with nobody at the captain's station**, a model or you at the officer's station is given the deck by the rules-based captain's own words at his judgement, his book over it (*Mr Pearce, you have the deck. ... (Mr Travers, by his rule, on passage; his standing orders stand over it.)*), and he takes it back, saying so, for a judgement that needs the deck (the gale and the shelter, a stranger investigated, chased or evaded, distress), giving it again in a quiet state. **Your seat** takes the lesser stations too: `--seat master`, `--seat lookout`, `--seat passenger` beside `--seat officer`, each with its station's authority and no deck.

**The stand-by on several conditions.** `stand_by(until='eight bells, or a sail sighted, or the true wind exceeds 30 knots')` takes several conditions joined with *or*, each in the standing dialect's own words (an event, a bell, an interval, or a reading's condition the book could read: `the land is in sight`, `the true wind exceeds 30 knots`); any one of them wakes the station, and the sample that wakes it names which (*The true wind exceeds 30 knots (one of: eight bells, or a sail sighted, or ...)*). A condition the dialect cannot read is refused in its own words, with the cure. The dialect's one *or* inside a condition (`the true wind veers 1 point or backs 1 point`) still reads as one. A wait with the deck for an event still ends at the next eight bells.

**The pace rule, the default** (spec M6 §12; your ruling 2 of 9 October). The clock slows to 1x while any model's sample is open, whoever holds it, at whatever station, and runs at the set compression again when every open sample has been answered or has stood by. It is not lockstep: the ship sails on at her own second while the model thinks, and a slow answer lands late; `--lockstep` holds the clock for a door with the floor and stays the separate option; `--free-running` runs at the set compression with no slowing, the flag for the solo player who wants a model to think while he sails at sixty times. The rule moves no tick of the world, only how many a real second brings, so every recorded passage replays to its digest under any of the three. The instruments' *Clock* row and `state` say the pace; `the pace` in the order box reads the set compression, the rule, which samples are open and since when; the log says once, as a driver's line, when the clock has been held at 1x for a station longer than two real minutes (*The clock has been held at 1x for the captain for 120 real seconds; its sample has been open since ...*), so that a slow door is seen and not suffered. **Each station's cadence** is a setting of its seating, said in its brief: `--cadence glass` (every glass and on the notable and urgent events, the default), `--cadence watch`, or `--cadence events` (on events only), the station's own lines kept whatever it is; so a lookout on a small model is not sampled as often as the captain. The pace truth of M5 §30 measured with three stations sampled at a glass each is in the tuning notes under package 41.

**Three stations through three doors, and the save.** A second door asking for a held station is refused in words, as before; a station is found by its name and its key. A game with three stations seated (two models' and your seat) saves and loads from its checkpoint with all three, each re-seated station reading its own journal and its brief carrying the journal's size; the replay of such a game on a build whose sampling differs is package 42's transcript-driven replay.

## 16. The API door: a model through its own API (package 42)

The fourth door calls the model through its maker's own API, the Anthropic Messages API, with no chat client between: the game is in your browser window as always, and the door runs in a second terminal, asks the API for the model's replies and hands them to the game. The consent brief already names this kind of session (package 42a): you are at the door, the key is yours and in nothing the game sends, writes or saves. Everything else is as at the local runner (section 5): the consent question first with your word at `owner>`, the station's brief, the turns, the three ways of stopping, the journal, the handover note.

**Once: install and put the key in your machine's credential store.**

```
py -m pip install -e ".[dev,server,agents]"
py -m freesail.agents.api --store-key
```

The second asks for the key without showing it as you type and puts it in Windows' own credential store (the Credential Manager, *Windows Credentials*, a generic credential named for `freesail`; on a Mac the Keychain, on Linux the Secret Service), under the service `freesail` and the account `anthropic-api`. Nothing else is written anywhere. Take a key from the API's console page for keys; to change it, run `--store-key` again; to remove it, delete that credential in the Credential Manager. The door reads the key from there first. **For a machine with no store**, set the environment variable `FREESAIL_API_KEY` (or the SDK's own `ANTHROPIC_API_KEY`) in the terminal before starting the door, or name a file with `--key-file C:/somewhere/outside/the-key.txt`, outside the game's folder. The game never reads a key from a file of its own settings, and never writes one.

**Each game: start the game, then the door.**

```
py -m freesail.ui.server data/ships/cutter.yaml --seed 7
py -m freesail.agents.api --game http://localhost:8000 --model "THE MODEL'S NAME, AS THE API NAMES IT" --station officer --effort high
```

- `--model` has no default: the repository names no model, and the choice is yours. The door asks the API what that name is before anything else, and the name the API reports is the one the consent record is kept under (`The API serves ...`), with the context the API gives it, which the game uses for the handover note. If the API ever answers with another model than the one seated (a fallback of the server's), its reply is not passed on and the station is stood down with the reason: consent is per model. The door never asks for a fallback.
- `--station` by its name aboard (`watcher`, `officer`, `captain`, `master`, `lookout`, a passenger's; section 15), and `--cadence glass|watch|events`, as at every door; `--session test` for a test session; `--ask-again`; `--handover-reserve` as at the runner.
- `--effort low|medium|high|xhigh|max` sets how hard the model thinks (the API's effort). Without it the model's own default stands. The current models think as they judge (adaptive thinking) and cannot be told not to think at all, so there is no "off".
- `--max-reply` (16,000 tokens by default, thinking included) bounds one reply; `--request-timeout` (600 seconds) one request. Every request is streamed, so a long reply never times out.
- `--base-url` points the door at another address, a proxy of yours (the tests point it at a small server of their own); `--exchanges FILE` writes every request's body and every reply's, never a header, one line each, to a file of yours, so that you can read exactly what was sent.

**What the door sends each turn.** The station's brief (as the system prompt), the tools' definitions, and the conversation since the brief: each sample as the game made it, the results of the model's calls, and the model's own earlier replies as the API gave them (its thinking with them, so that it keeps its reasoning); the reply budget; the effort if you gave one. The brief and the tools are marked for the API's cache, and so is the conversation up to its last part, so each turn pays in full only for what is new since the last (cache reads are a tenth of the price). Nothing else: no name of yours, no folder, no telemetry. The key goes in the request's header, set by the SDK, and nowhere else.

**What it costs, and how it says so.** Every reply carries the API's own count of what it used, and the door keeps them. At each handover, and when the station is released, the door's terminal says it: *The API reported, in all, for 42 requests: 312,400 tokens in (280,100 read from the cache, 12,600 written to it, 19,700 not cached) and 9,850 tokens out.* Multiply by the API's prices for the model to have the cost; the cached tokens are the cheap ones. The count goes to the game with each reply too, which measures the conversation by it for the handover note.

**A reply cut off at the reply limit**, with a call in it or no words, is asked for once more with the reason said, as at the runner (section 5); cut off again, the turn ends with nothing done and the journal says why. **A reply the API's safeguards decline** is not asked again: the turn ends with nothing done, and the journal says so with the reason the API gave.

**The door will not start** when the key would be written somewhere the game keeps things: a `--key-file` inside the game's folder (where the consent records, the saves and the journals are), the key inside a word the door sends the game (if you pasted it into `--model` by mistake), a `--base-url` carrying a password or a token, or the SDK's own logging switched on (`ANTHROPIC_LOG`), which writes a request's particulars on the terminal. Each refusal says why without the key. A test reads every file of the repository for the shape of a key and fails on any.

**OpenRouter.** `--dialect openrouter` speaks OpenRouter's form of the API (the local runner's chat completions) with OpenRouter's key: `--store-key --dialect openrouter` puts it in the store under the account `openrouter`, or `FREESAIL_OPENROUTER_KEY` (or `OPENROUTER_API_KEY`) in the environment. `--model` is OpenRouter's name for the model (`vendor/model`, as its list has it). The door marks nothing for a cache there and says no running total of what was used (each reply's count still goes to the game, as the runner's does), and it needs `--ctx` for the officer's station, as an Ollama model does. **Its exchanges** (package 45c): `--exchanges FILE` writes there as at the Anthropic dialect, one JSON line per request (`request`, the body sent with no header and no key; `status`; `reply`, the reply as read), appended to the file, which you name outside the game's folder; a reply the door could not read is written whole there and its shape said in the door's terminal. The free models' common shapes are read: the reply's `reasoning` (or `reasoning_content`) field beside empty content, a tool call written in the text (a `<tool_call>` tag, a fenced JSON block, or the reply a call's object alone), and empty content with the finish reason said.

**Pictures: the chart and the ship's view.** At the API door and over MCP (Claude Desktop and Claude Code read a picture in a tool's result), the model has two more tools: `chart`, the chart by the ship's account, and `ship_view`, the ship as the viewer draws her, from any side (`facing`: degrees from the bow, `90` the starboard beam, or `leeward`). The **open browser page draws them**, on canvases of its own and not from your screen (package 45): the chart 1,200 by 900 pixels, centred on the position by account with a scale bar, at the span the model asks (`span`: `harbour`, two miles across; `coast`, twenty; `passage`, a hundred and fifty; `whole`, the chart as built; nothing for the view your page shows), and the ship's view 960 by 720 on its own sky, whatever pane your page has forward and whether or not the tab is in front. With no browser open (the console) the tool says so and gives the readings the picture would have shown. **What a station sees**: the picture itself in the tool's result, with a line saying what it is ("The chart by the ship's account, the ship at the centre, the coast span, twenty miles across, at 05:50: a picture of 1200 by 900 pixels"). A picture is a book (section 5, the shelf): it costs its tokens on every turn until the model shelves it, and it is put back only by the model's own hand (package 45c: it went back by itself after three turns, and the owner's models, finding it gone, doubted they had seen it and then doubted the journal they had written with it open); once put back, its place in the conversation holds a line saying what it was, **that it was shown**, and the model's own note of it ("A picture: put back the chart at 05:50 (the coast span, twenty miles across) (book 3); seen: the Manacles on the quarter, her sails full. It was shown to you here and put back at your word; the picture itself is not sent again. chart(span='coast') draws a fresh one."; with no note it says none was written), so that a model reading its own history does not conclude it never saw one, which the owner's model captain did at gate m6a. The picture itself is kept in the game's memory only; the transcript notes that it was shown, with its size, the span and the side asked, and nothing of it is in the journal, the log or the save. The browser's chart has the same spans as buttons beside *centre* and *fit*.

**The replay.** Everything a station does to the game is the game's input from this package on (section 12), and so is a station bound or unbound by hand (section 15): a game played with the API door, or any other, replays on a later build to the same log. The transcript is kept as the record.

Tested against a small server in the tests that speaks the API's shape (`tests/test_api_door.py`, truth 86): no model is asked and no network used.

## 17. A station on another ship, and the live world order (package 43)

The other sail have captains of their own now (spec M6 §4 and §19; `docs/primer/15-other-sail.md`): a ship put on the sea with an `intent:` (in the scenario file's `ships:` entry, or at the end of the `ship:` world order, `..., bound for Brest, no colours, intent: run home to Brest`) carries a rules-based captain who sees, judges and acts from her own deck, and within four miles of your ship she becomes a full ship beside yours, her company mustered, her sails under the same physics, her captain's orders in her own log. **A model may be seated as the captain of such a ship**: at every door, `--station captain --ship <her name or id>` (the MCP bridge's and the local runner's and the API door's flag; the REPL builds its own world and has no other ship):

```
py -m freesail.agents.local --game http://localhost:8000 --endpoint http://127.0.0.1:8080 --seed 7 --station captain --ship Palinure
py -m freesail.agents.api --game http://localhost:8000 --model "THE MODEL'S NAME, AS THE API NAMES IT" --station captain --ship Palinure
```

The consent step is the same (the game's own records; the station is a kind of thing the brief says since package 42b's revision, decision 48); the brief says her voyage (her intent), her ship, her nation and her people from her own wardroom file; her log is her own, and `the captain` in your order box still reads your ship's. **The station keeps across the far-detail switch** (spec M6 §20; your clarification of 2026-10-09, decision 40): while she is within the range of your ship the model has the whole surface, every reading and every order; sailed beyond six miles she is demoted to far detail and the station is not stood down but moves up a layer, working her in the plan layer's own shape (`shape a course for <place>`, `steer <course>`, `heave to`, `fill away`, `give chase`, `haul off`, `make sail`, `shorten sail`, `come to an anchor`, `weigh`, `keep the station`; the readings, the conversation and the book's listing answered; an order of the deck refused in words naming these), and the sample says which shape she is in; near again, the full surface returns beneath the same station with no reseat, and her log says both (urgent lines, so a station standing by is woken). A ship without a captain of her own is refused (`give her an intent first`); the clock's pace rule, `--lockstep`, the unattended bound and the game's `state` count her station among your ship's (`captain of Palinure`). What follows a meeting (the hail answered, the colours, the chase to a conclusion) is milestone 7's; in this build she trades, cruises, keeps company or evades, and you may play against her from your own deck.

**The live world order** (your interview of 2026-10-15): a world order typed at the console's prompt or in the browser's order box with the prefix `world:` is yours to the world, through the channel the scenario files use, journaled at its tick with the source "the owner", saved and replayed:

```
world: ship: a brig-sloop "Palinure" of France at 48 44 N 5 20 W, bound for the Start, no colours, intent: run home to Brest
world: ship "Palinure": intent keep the station off Ushant within 15 miles
world: message: by a cutter from Plymouth from the port admiral: "Rejoin without delay."
world: weather: waypoint for "the low" at 1805-06-13T16:00 -100 400 988
```

Without the prefix the order is refused as it always was (the captain plays the ship and not the world); with it, it is the owner's word. The order's own line is for the record and not the play log (decision 46, package 45c). **The director's seat hook** (spec M6 §23) is two more orders of the channel, built for the director of milestone 7b and usable now by you: `world: seat: <the model's exact name> as captain of <ship> for 20 samples` (or `for 2 hours`) holds a seat for that model on that ship under your grant and budget, refused in words without a consent record holding its yes, without a grant naming it (the scenario file's `director: {models: [...], seats: 1, seats_in_voyage: 3}`), or with the seats spent; a door that then comes for that model and that ship is admitted under the seat's budget, and the game stands the station down when the budget is spent. `world: unseat: <ship>, <your note>` stands it down at once. Package 67 widened the form to every station of a ship, your own among them, and to a person's voice, and the game starts the API door for a seat itself where it has a harbour: section 19b.

**As built since package 84 (the one-world refactor; `docs/design/Design-OneWorld.md`, its postscripts "As built").** Her World is her hull of the one world (`hulls.Hull`): one clock, her own log, streams and view of the sail, her systems and this station holding the hull as their world; sailed beyond the range she sleeps (her physics off, her state whole) and wakes without being remade, the station keeping across both; a save holds her stations (`hulls`) and a replay gives her orders to her again by either road; the drivers may follow her (`follow "<her name>"`); the director's forms name her (`aboard the <name>: ...`, a person made or come aboard her, a cutter's letter to her), the truth walks every hull and `read_log(ship=)` reads her log; a seat may be at a person aboard her.

**As built since package 82 (the boat as a hull and the person aboard another ship;
`docs/design/Design-BoatAndPersonAboard.md` §2).** A station goes with its person. When the
person a model holds goes into another ship (sent in his ship's boat by `send the boat to the
<ship> with <name>`, put aboard by the director's `person: "<name>" goes aboard the <ship> by
the boat`, carried over as the boarders' officer when a deck is won, or put aboard a captor),
his station is not stood down: the same conversation goes on, and its samples are the ship
he is in from the next tick. In that ship he is **a visitor**: his station there is named by
his own station, his ship and hers ("officer of the watch, of the Raven, aboard the Amazon",
package 82b), of the passenger's kind, with a passenger's reach and no more (the readings of the
ship he is in, the conversation by spot, his journal, a free line, `where am I`, which says
"aboard the <ship>, on the quarterdeck, a visitor, of the <his ship>, standing as the <his
station>, of the <his ship>, aboard the <ship>"); he gives none of her
deck's orders, and none of his own ship's from there (the words say so: hail her, make a
signal or send a letter). His own station on his ship stands bound to him meanwhile (her deck
is nobody's or the book's), and when he comes back aboard, by `come aboard` (her boat takes
him home where his ship lies within a boat's pull), his station is his again with its whole
surface. A captive put aboard a captor is stood down with the reason instead (the handover's
rule, the game saved and the journal kept); that is package 74's. The save keeps the harness
under the hull it was first seated on, and a replay seats it there and moves it as the play
did. The consent brief describes both kinds a visitor passes between, and the particulars of
a station may change without the question being put again, so no new question follows a
visit.

**As built since package 82b (`docs/design/Design-DoorAndVisitor.md` §2 and §3).** The
door follows its harness: a door's seat at the desk is keyed to its harness's identity
(`Harness.ident`, "<the hull first seated on>/<the station>", carried in the save), not to a
station's name and a ship. A door that stations again by its own name and ship after its
person has gone into another ship (a door restarted, or a door after a load) takes up the
same harness where it is now, and no fresh station is made on the ship he left; two doors at
two ships' captains are each answered by their own harness, and a stand-down of one leaves the
other. The desk's listing names a visitor by his own station, his ship and his host, with the
identity beside it. In the host's sentences the visitor is addressed by his station's whole
name, with its commas or without ("tell the officer of the watch, of the Raven, aboard the
Amazon to ..."), by "the officer of the watch of the Raven", or by his person's name; the
host's own officer of the watch keeps her name and is answered by her own harness, whatever
the visitor's words begin with. The name is the station's key, lower-case as every station's
name is.

A hail of a ship whose captain a model holds goes to that model whatever her hull's shape
(package 82b, item 3): a hull asleep at far detail hears it in her log as an awake one does,
her captain's sample carries it, and he answers with his own `hail`; the table answers only a
ship nobody holds, and meanwhile the hailer's log says she has not yet answered.

A hull whose captain a model holds through a door is held over the cap (package 82b, item 4):
she ranks with the ships in dealings, and up to two such hulls are awake beside the cap's three
(`crews.HELD_OVER_CAP`); a cap of nought (`crewed: {cap: 0}`, the tender's day) is a scenario's
word that nobody is promoted, and no allowance is made over it. Asleep beyond the range, her plan keeps her off the land and the
charted rocks by the chart test her rules captain uses awake: a leg that stands into danger is
put about by the plan's own order, and the urgent line in her log calls her captain. On a port's own
track in (its `from_sea` marks after the first, its `in` marks and its anchorage) the check is
not made, as the awake captain makes none in pilot water.

## 17b. The seat on another ship, the boat, and the readings following the person (package 82)

**The player's own seat on another ship.** `--seat captain --ship <name>` at the console and
the browser (and `--seat <station> --ship <name>`): the player's own ship is left as she lies,
her watch kept and her sails as they were, under her rules captain where the scenario gives
her an intent and with no captain's hand on her otherwise, said so in her log; the drivers
follow the ship he is aboard, her prompt is his (her rules captain standing aside at his
hand and taking her back at `captain: carry on`), and `follow "the ship"` brings him home.
The seat is the same contract as a model's there: the consent record read as the seat's
brief reads it, the consent step not put again. A world with no ship of the player's at all
(`ship: none`, `director: observe`) opens at the director's station with the readings of
the sea and the sky; `follow "<name>"` takes the drivers to any ship on the sea and
`follow nobody` gives the view back.

**The readings follow the person.** A station's samples are the hull its person is in from
the next tick: his own ship, the ship he visits (section 17's visitor), or the boat. In the
boat (`go to the boat`, with the ship hove to or at anchor; or sent in her by the tow), his
station's world is her hull: `the ship` says "the Amazon's launch: a ship's boat of the
Amazon's, a hull of the one world, about 31 feet, 10 oars and a standing lug; her coxswain
at the yoke lines and her oarsmen her company", the shape notice says her orders are his
(`give way`, `easy all`, `lie on your oars`, `pull for <a mark>`, `step the mast` and `set
the lug`, `come alongside`), the readings are hers (her way, the wind at her gunwale, what a
man standing in a boat sees, her ship a sail in sight), and `where am I` says "in the
Amazon's launch, 10 oars out, giving way together, the men 0.5 hours at the oars". Alongside,
hoisted in, the station is the ship's again and the boat's log is kept in the ship's under
her name. The reading `the followed ship` says which hull the drivers' readings are; a
station standing by wakes at `the boat manned`, `the boat lost`, `the tow begun`, `the tow
ended` and `aboard another ship` as at any event. The director's forms reach the boat:
`person: "<name>" goes aboard the <ship> by the boat`, `follow "<ship>"` (a driver's line at
the seat, costing no act), `aboard: the boat stove | swamped | gone adrift`, and the truth
shows a manned boat as a vessel with her ship, who is in her and whom she tows.

## 18. The regatta: a course sailed by an agent, and scored (package 44)

The regatta (spec M6 §21) sails a fixed course at a fixed seed under one agent at a time and scores the run: the elapsed time from the gun to the finish line, with the damage, the groundings, the crew's fatigue and the purse beside it. It is your tool for judging the physics and the documentation against the models, and the first competitive mode. One command runs a course; there is no game to start first, since the regatta hosts the game itself and the door runs beside it.

**The courses** are in `data/regatta/`: `ushant-to-falmouth.yaml` (the frigate, gate 5b's passage), `falmouth-to-bertheaume.yaml` (the schooner across the Channel, the merchant passage's crossing) and `falmouth-to-funchal.yaml` (the schooner to Madeira on the whole chart, by way of Ushant and Cape Finisterre, each left to larboard). Each says which scenario gives the ship, the time and the weather, what every agent is given at the gun (plain sail), the finish (a place and a radius) and the limit, and the marks: a mark is rounded when her track crosses the line laid from it to seaward, so a ship that cuts inside it has not rounded it. The judge reads her true position, which no agent ever reads. `--ship data/ships/cutter.yaml` (or `ship:` in a course file) sails the same course in another ship, so that a new hull is tried beside the others.

**The agents**, by `--agent`:

```
py tools/regatta.py data/regatta/ushant-to-falmouth.yaml --agent rules
py tools/regatta.py data/regatta/ushant-to-falmouth.yaml --agent fake
py tools/regatta.py data/regatta/ushant-to-falmouth.yaml --agent local -- --endpoint http://127.0.0.1:8080 --seed 7
py tools/regatta.py data/regatta/ushant-to-falmouth.yaml --agent api -- --model "THE MODEL'S NAME, AS THE API NAMES IT" --effort high
py tools/regatta.py data/regatta/ushant-to-falmouth.yaml --agent replay --save saves/my-run.json
```

- `rules`: the rules-based captain on the course's intent, nobody seated.
- `fake`: the scripted captain at the captain's station (`--fake NAME` runs one of the course's other scripts, as the trims by a point of sail were judged).
- `local`: a model under `llama-server` or Ollama through the local runner (section 5). Start the model server as always; everything after `--` is the runner's own flags (`--endpoint`, `--seed`, `--model`, `--ctx`, `--max-reply`, `--cadence`, `--pictures`, ...). `--station captain` is given for you.
- `api`: a model through the API door (section 16), the key from your credential store as always; after `--` the door's flags (`--model` is required, `--effort`, `--dialect openrouter`, `--max-reply`, ...).
- `replay`: your own game of the course. `py tools/regatta.py <course> --start-save saves/gun.json` writes the course at the gun as a save; load it (`py -m freesail.ui.console --load saves/gun.json`, or the browser's server with `--load`), sail her in, and save; `--agent replay --save` your save replays it by its journal and judges it as it sails. A save that did not start from the course's gun is refused in words.

**Consent.** The regatta runs a model only with its consent on record: a yes that stands for the brief as it is, with the drill passed (the captain's station drills). Without one the door is refused before the gun in words that say why (`The regatta runs no model whose consent is not on record ...`), the runner or the door ends with exit code 5, and nothing is written; no consent question is put at the regatta. Put the question in a game first, at the captain's station (section 14), and come back. The regatta is a kind of session the consent brief names since package 42b's revision (decision 48).

**At lockstep.** The scripted agents answer within the tick. For a model's door the clock holds at the gun until the station is taken, and after that holds for every turn while the door has the floor (section 8), so a slow model loses no time to its thinking: the race is the ship's time, not the machine's. The station is sampled every glass and on the notable and urgent lines (`--cadence` after `--` changes it). When she crosses the line, or the limit is reached, the regatta stands the station down with your own `stand down the captain` and the door ends (exit code 3).

**The orders at the gun** (package 144). Each course says, in the world's words, what the captain is ordered and by whom ("Orders from the Admiral: ..."): the station is given them as a word in its first sample and in its journal, and the log has them once. Until package 144 a seat at a course was told no finish.

**What it writes.** Each run writes, under `docs/playtests/regatta/<date>/<course>/`, its own record as she sails (its log as data with every reply of the station, and the judge's truth track, which no seat is served; flushed by the hour, compressed at the end), its log (the play log as the log has it, `<label>.log.gz`), its stations' journals and acts, and its row (`<agent>.json`), and writes the date's table (`docs/playtests/regatta/<date>/table.md`) again from every row of the date: a course to a section, the finishers first by their time. A model is named in the table and the log by its kind and its door ("a local model through its runner", "a hosted model through the API door"), never by its name, which the regatta puts in place of the name wherever the log has it; `--label` names a run beside its kind (a second run the same day is kept as `local-2`), and `--note` adds a line under the course. The run's save goes to `saves/regatta/`, from which it replays to the digest the row gives; copy the date's folder back into the repository with the gate report as you do the consent records. `--no-write` scores a run and writes nothing; `--table <date folder>` writes a table again from its rows. `py tools/struggles.py <the run's folder>/<label>` says what the seat struggled with (orders refused and tried again in other words, the ship not in hand, events stood by through, what it said that the log shows untrue, the orders kept through its handover notes, what woke it), and `--across` lays every run of a course side by side.

The first table, the rules-based captain and the scripted captain on the three courses at seed 7, is in `docs/playtests/regatta/2026-10-16/` (tuning notes, package 44). No model has been run on a course yet; that is yours.

## 19. The director: a station above the game (packages 50, 52, 62 and 53b)

The director is the station the proposal's §7.6 promised and decision 50 brought forward: a language model (or you) above the game, bound to no person of any ship, which sees the world as it is and shapes the voyage you sail through world orders alone, by plausible causes, within a brief you write, on a budget, with a log you read only when you ask (spec M7b §2 to §6; `docs/primer/20-the-director.md` is the chapter). No model is seated at it by this package: the fake proves it (`tests/test_director.py`, truths 7b-90 to 7b-94), and the first play at it is the lead's (decision 39) and yours.

**Give the game a brief first.** The station exists when a brief is given (and a world with none is exactly as it was). Three ways:

- in the scenario file, beside the grant of section 17: `director: {brief: quiet-passage}` (a starter's name, a file's path, or the brief's mapping itself); the station is bound when the game is made;
- at the prompt, in the console or the browser's order box: `director: brief quiet-passage` (a starter), `director: brief D:/somewhere/mine.yaml` (a file), or `director: brief a quiet passage with a chase on the second day` (your own words: the tone, no limits beyond the channel's doubt); `director: brief` alone prints the brief as it stands;
- by sitting at it yourself (`--seat director`, below).

The starters are under `data/director/briefs/`: `quiet-passage` (the gate's: force 6 at most, no enemy heavier than a cutter, four acts a day), `interesting-passage` (force 7, a brig, six acts), `hard-cruise` (force 9, a frigate, eight acts) and `chase` (force 7, a brig, six acts). A brief is `name`, `tone`, `challenge`, `limits` (`wind_max_kn` or `gale_max_force`, `enemy_heaviest`, `nobody_dies`, `the_war_as_it_is`, `the_chart_as_it_is`), `cadence` (`glass` or `watch`) and `budget` (`samples_a_day`, `acts_a_day`); copy one and change it. **The limits are the game's to enforce, never the model's to remember**: a world order outside them is refused with the reason, whatever the model asked.

**Seat a model through any door**, with `--station director`, everything else as for the other stations (sections 3 to 6 and 16):

```
py -m freesail.ui.server --scenario data/scenarios/merchant-intent.yaml
py -m freesail.agents.local --game http://localhost:8000 --endpoint http://127.0.0.1:8080 --seed 7 --station director
py -m freesail.agents.api --game http://localhost:8000 --model "THE MODEL'S NAME, AS THE API NAMES IT" --station director --effort high
```

For Claude Desktop or Claude Code add `"--station", "director"` to the `args` of section 3 or 4, restart the client, and start the chat with the prompt `direct` (the *+* menu, *freesail*), or write *"Please connect to FreeSail as the director and read what its harness sends you."* Give the brief before the door comes (`director: brief ...` in the order box, or the scenario's block): a door asking for the director of a game that has no brief is refused in words, naming the stations the ship has. The consent step is the same as at every station, through the game's own records; the director is a kind of thing the consent brief says is to come, and package 55's revision names it (the report says what it must say); until then the fake is the only director, and the question is yours to put through the game's step as at the captain's station.

**What the model is given.** The fixed brief head as every station's, then the director's station brief (`freesail/agents/director.py`, `DIRECTOR_BRIEF`): what the station is, the one rule (it acts through plausible causes and gives no order of a ship's own grammar; and what of its hand does reach your own ship, your person and your prompt, that its log says whom each such act reached, and that your brief may forbid them), the world orders **as examples of reasonable orders and never as the list of what is allowed** (your word of 2026-10-17: the model is told to attempt whatever it thinks reasonable within each domain and in domains the examples do not name, so that while we test the record shows what is good, bad, useful or useless), the doubt and the `[reason: ...]`, that nothing it does is shown as done, the log and your reading of it, the stand-by as its clock, the budget, what the harness counts, the two ways of stopping; last, your brief whole, with its limits in words. Its tools: `world_order(text)` and `truth()` (its own, offered at no other station), with the library, the journal (which is the director's log), `read_journal`, `stand_by`, `stand_down`, `opt_out`, `shelve`, `readings`, `read_log`, `state` and `submit_order` for the readings of your ship; no `hand_over` or `handover_note`. At a door that carries pictures it has `chart` and not `ship_view` (it stands on no deck): the chart there is described as what it is, the player's chart as the browser page draws it, his ship by her account and no other ship on it, for planning the coast, the marks and the dangers, with nothing of the truth on it (the truth's positions are in words from `truth`); a director's own chart, every ship drawn where she truly is, is a package to come. Its session kind says it is above the game, you at the prompt of your ship below it.

**The doubt, and the `[reason: ...]`** (decision 50). The channel keeps the one rule with the model: an order the simulation could not have produced on its own from where it is (a sail put inside your lookout's horizon in clear daylight, a low deeper than the season's floor or a deep one out of a steady glass, a letter by a cutter from a port she is far from, a thing found aboard with no cause, a price moved by a third) is **doubted, not refused**: the result says why and that *if you think the action you requested is still reasonable, you may enter it again along with a `[reason: ...]`, and it will be logged and performed*; entered again so, it is done, and the director's log keeps the act, the doubt and the reason together. An order in a form the game has no way to perform (a war declared, words in the mouth of a stranger never made, free words aboard the table does not know) is answered honestly, never as "not allowed": *the game has no way to do this as said; say it another way, or enter it again with a `[reason: ...]` and it will be logged as attempted*, and entered again it is in the log as an attempted act the game could not perform, with the words, for whoever builds the next forms. Only your brief's limits refuse. Your own `world:` order (section 17) is never doubted: it is the owner's.

**The budget and the clock.** The director is sampled every glass (every watch where the brief says `cadence: watch`) and on the notable and urgent lines, under the pace rule like every station: the clock slows to 1x while its sample is open and runs at your compression when it stands by, so a director that stands by for a watch costs you nothing. The brief's budget is in samples a day and acts a day of the ship's time (an act is a world order performed); either spent, the director is held until the next day of the ship's calendar, its log says so, and the next day's sample says the budget is renewed. **The lines of its own acts do not wake it** (package 68; the cold review's R-61: 42% of a day's samples were its own `say as` and `aboard` lines echoing back): what its own world order writes in the log is passed over for its sampling, its stand-by and its open turn, and every station else meets it as before. **The budget in play**: `director: budget 60 samples, 10 acts` at the prompt (either figure alone) sets the day's budget and keeps the rest of the brief; `director: brief <your words>` changes the tone and keeps the limits, the cadence and the budget (a starter's name or a file is a brief whole, as before); and a brief whose budget the day's counts are within lifts a hold the old one made, the log saying so.

**The log, hidden and revealed.** Nothing of the director reaches the play log, a station's sample or its reads (package 68 mended two leaks the cold review found, R-20: with `--ease-on-station` its samples eased the clock and wrote *Compression eased to 1x: the director is sampled* into the play log, and a standing order's refusal listed the director among the stations it may tell; now its samples ease nothing and write nothing, and no refusal names it): not its orders (their effects alone are met, as your own `world:` orders' are since decision 46), not its words (what it writes in a reply is a thought in its log, not a line under `[director]`), not its coming, its stand-bys or its going. The instruments' Stations row and `state` show you it is seated; no station is told. To read what it did and why, at any time:

```
the director's log
```

in the order box or at the console. The log is printed (in the browser, a pane of its own opens beside the play log, in the ship view's place, and is shut until you ask; *close* shuts it again), the asking goes into the record, and **the director is told in its next sample that you asked**. `two stories 40` prints the last forty lines of the play log with the director's log inline, each of its entries marked `D`: the replay view, which reads a saved voyage as two stories (load the save at the console, `two stories` for the whole). `show the director's journal`, `ask the director` and `tell the director` are refused in words.

**Sit at it yourself.** `--seat director` at either driver seats you at the director's station above your own ship (the station bound if it was not):

```
py -m freesail.ui.console --scenario data/scenarios/merchant-intent.yaml --seed 7 --seat director
py -m freesail.ui.server --scenario data/scenarios/merchant-intent.yaml --seat director
```

A bare world order typed there (`ship: a cutter "Lark" of Britain at 49 28 N 5 40 W, bound for Falmouth`) is the director's: doubted with its reason, entered again with a `[reason: ...]`, refused by the brief's limits if a brief is given, and written in the director's log under your name; `the truth` reads the world as the director sees it; an order of the ship's is refused in words. Your `world:` order is still yours as the owner. The seat and its orders are inputs, so a save replays with you seated and the log the same. The player's ship is sailed meanwhile by its rules-based captain (chapter 17) or by a model at the captain's station.

**The director's voice** (package 52; spec M7b §8, §9, §15; `docs/primer/20-the-director.md` has the forms). The director (a model or you at its seat) may now make people and speak for them:

- **A person from words**, who stays in the world: `person: make "Mr Fox", a Guernsey pilot of sixty, ashore at Brest, who knew the captain's father` (who he is, his age, where he is and a line of history, in any order after the name); then `person: "Mr Fox" comes aboard as master` (he comes aboard and the master's station is bound to him, so that a model seated at the master's is in his place, his outline in its brief), `person: "Mr Fox" goes ashore` (at the nearest port), `person: "Mr Fox" leaves the ship at Falmouth` (his station goes back to the ship's own master, or is unbound). A move no boat could make (more than six miles from the port) is doubted, and entered again with a `[reason: ...]` it is done. You may give the same orders yourself as the owner, at the prompt (`world: person: make ...`), to set a scenario's people.
- **Words in a person's mouth**: `say as the cook: "Pease and pork, sir."`, `say as Mr Fox: "I knew your father, sir."`. The words are a line of your play log in his name where he is, heard by the stations within earshot (the quarterdeck, the deck and the galley hear one another; below, each place alone; ashore, the same place of the same port) and written in his own journal, never the order. A man of the ship's company by his trade (the cook, the cooper) is found when he is first spoken for or asked; since package 66 a station by its name (`say as the master`, `say as the officer of the watch`), and the ship's own voices, `say as the lookout` (his hail from the masthead, heard on deck) and `say as the hands`. The director's result says who heard it (*heard by the captain, ashore at Falmouth, at the counting house*; *heard by nobody: the captain is ashore at Falmouth, at the market*).
- **The rule of reach**: nobody, the director or you, speaks as, moves or binds another to the station of a person a model or you hold (your captain at the prompt, a model's officer). Such an order is refused, in the director's log, with the stations held named; the director reads them in its truth too.
- **Questions to people nobody holds**: while a director is seated, `ask the cook what is for dinner` (from you or from a station) is put to the director in its next sample; it may answer as him with `say as` (an answer costs none of its day's acts), and the answer goes back to the station that asked, waking it; unanswered within a glass, the station is told so. With no director seated, such a question is refused in the words it always was. The masthead (an unheld lookout) and the master's reckoning still answer by the rules whoever sits above.
- **A hail to a ship nobody holds**: her book answers it at once, as it always did, and a director seated is told who hailed her, what was said and what her book answered, by a word that wakes it whatever it stands by for; it may speak for her captain with `say as the captain of the Nancy: "From Guernsey, sir."`, heard aboard the ship that hailed her while she lies within hail, and an answer costs none of the day's acts (§21d).

**The director's hand** (package 62; spec M7b §3; `docs/primer/20-the-director.md` has the forms). The director (a model or you at its seat) may give another ship's captain an order of her own grammar as his own, without seating anyone and without a second conversation: `ship "Harpy": order heave to`, `ship "Harpy": order give chase`, `ship "Harpy": order shape a course for Falmouth`. Her log says it as her captain's ("By the captain: heaving to."), never yours or the director's; the director's log keeps it as the director's act, with its doubt and reason as every act; your play log shows only what your lookout sees of her. Her captain holds by it a glass, or until the director's next order to her, then sails by his intent again; `ship "Harpy": order carry on` gives her back sooner. **The hold may be named** (package 66): `ship "Harpy": order heave to for a watch` (`for two glasses`, `for an hour`), or `... until a sail within hail` (`a sail in sight`, `a landfall`, `hove to`, `at anchor`), her own events read from where she is: she holds past the glass until the event comes to her, a day at most, and the result says until when.

- **Crewed** (within four miles of you, the cap allowing), the order goes to her own World as her captain's, under his own domain: what she cannot do is refused in her words, and the director can do nothing through her captain that her captain could not.
- **At far detail** her body is the plan's, and she carries only the far shape's orders (a course shaped or steered, heave to, fill away, give chase, haul off, make or shorten sail, an anchor, weigh, keep the station). Anything else (a sail by name, a boat lowered) is answered honestly as an order the game has no way to perform as said, and logged as attempted when entered again with a reason. Within the promotion's range the answer says the director may ask for her crewed first: `ship "Harpy": crewed` makes her a full ship now if the cap has room, and is refused in words beyond the range or with the cap full (your budget, and the cap's order, stand).
- **The doubt** bites only where the order itself is implausible for her: an anchor let go deeper than thirty fathoms, plain sail in a gale, a merchantman, a fisherman or a packet giving chase. Entered again with a `[reason: ...]`, it is done.
- **The refusal: the rule of reach.** Where a model or you hold her captain's station (a model seated as her captain through a door, `--station captain --ship <id>`, or under the director's `seat:`), the order is refused outright, in words naming who holds him, and logged: *her captain is held by a model: his orders are his holder's own, and nobody gives one through him; write to him instead*. Your own ship is never the hand's, whoever holds her captain.

You may give the same order yourself as the owner (`world: ship "Harpy": order heave to`), undoubted, the rule of reach still standing. A letter to a model captain of another ship has no form yet (`message:` reaches your own ship), so "write to him" is said and is not yet a road; the tuning notes carry it for the lead.

**Things and transactions** (package 53b; spec M7b §17a; `docs/primer/20-the-director.md` has the forms). The director (a model or you at its seat) makes a thing as he makes a person, with a name and where it is and nothing more: `aboard: a sealed packet, on the cabin table, from the Custom House`, `aboard: a cask of brandy, in the hold`, `aboard: a letter, ashore at Plymouth, at the counting house`, `aboard: a sealed packet, in the keeping of Mr Veale`; `aboard: the packet, <where>` moves one known. A thing made is never doubted; a thing moved by no hand that could carry it (from one port to another, or between the ship and a port beyond a boat's reach) is. By the rule of reach he puts nothing into the keeping of a person a model or you hold, and takes nothing out of it: he leaves it where the holder can take it ("on the cabin table") and says so in a person's words. **His words move no money**: a sum, a cargo or a debt changes only by a transaction with its cause, `aboard: twenty guineas paid into the purse by Mr Veale`, `aboard: £6 paid from the purse to the pilot`, `aboard: ten tons of wool freighted by Mr Veale at the quay for Falmouth`, `aboard: a debt of £30 owed to the chandler at Plymouth`: written in the purse's or the hold's own ledger with its payer, payee or freighter, a notable line of the purser's books or the manifest in your play log (the effect, never the order), the director's act in his log. It is **doubted** where implausible (money from nobody, or from a person the world does not know; a payer, payee or freighter neither aboard nor at a port she lies within a boat's reach of; a sum beyond the port's means by the business's figures; a freight to a ship at sea with no lighter), and performed when entered again with a `[reason: ...]`; a payment below nothing, and a freight the hold has no room for, are answered as the game's honest "no way". A held person's own money (the captain's, a model's officer's) is his holder's word, refused by the rule of reach. There is no setting of the purse or of any figure, at the director's station or anywhere in its brief. The free lines are the people's and never the director's; he reads them in his sample as the deck's conversation.

`ask the director`, `tell the director` and `show the director's journal` stay refused: the director's log is read by name, and your word reaches it by the brief (`director: brief ...`) or apart from the game (`director: <words>`, section 19b).

**Who commands, told to the stations below the captain's** (package 52). A model at the officer's, the master's, the lookout's or a passenger's station is told in its session kind who is over it: you, the human captain at the prompt (with the rules-based captain sailing her by his book under you on an intent scenario); a model at the captain's station; or the rules-based captain by his book, when you are seated elsewhere (`--seat director`, `--seat officer`). When that changes while it is seated, its next sample says so once.

## 19b. The director's seats, their doors and their cost; the word between you and the director (package 67)

**A seat, at any station or as a person's voice.** The director (a model, or you at its seat, or you as the owner with `world:`) holds a seat for a model under your grant, the scenario file's `director:` block:

```yaml
director:
  brief: quiet-passage
  models: ["THE MODEL'S NAME, AS THE API NAMES IT"]
  seats: 1                      # at once
  seats_in_voyage: 3
  seats_on_the_players_ship: true   # the default; false keeps the seats off your ship
```

```
seat: <the model's exact name> as captain of Harpy for 20 samples
seat: <the model's exact name> as officer of the watch for 2 hours
seat: <the model's exact name> as lookout of Amazon for 10 samples, within an hour
seat: <the model's exact name> as Mr Veale for 20 samples
unseat: officer of the watch, the passage is quiet
```

A station of another ship (the captain, an officer of the watch, the master, the lookout, a passenger) or of your own ship (no `of`, or her name), never one you or a model holds (the rule of reach: your captain while you are at the prompt); or a person by his name, at the station he is bound to, or, when nobody holds him, as **his voice**: a passenger's station bound to him under his name, its brief his (`world/seats.py`, `VOICE_BRIEF`), heard where he stands (the cabin, the counting house at Falmouth), with `say`, `ask` and `tell`, the journal, the readings and the stand-by, no deck and no order of any ship's; while the model holds him the director's `say as` for him is refused. The binding is for the record, never the play log. A person aboard another ship has no World of hers to be seated in and is refused in words. `, within <a time>` lets the seat lapse if no door comes for it in that time. Each step is in the director's log (`director.seat`: held, admitted, stood down, ended, lapsed), never the play log.

**The desk reads the seat** (`remote.Desk.station`, `world.seats.match`). A door asking for a station a seat is held at, under the seat's model's name, is **admitted under the seat's budget**: its samples or hours are counted from the admission (kept as an input, `seat_admitted`, so that a replay counts from the same point; a station held before counts from where it stood), its brief's door note says so, and its first answer says *Admitted under the director's seat: 20 samples on the owner's key, the handover fold at 80,000 tokens*. A door for another model, or for a station with no seat, is admitted as before. When the samples or the hours are spent the game stands the station down with the reason (*stood down by the director: the director's budget of 20 samples is spent*); a seat whose station is released after its admission (the model's own stand-down, your word, a door stopped) ends with it.

**The game starts the director's door.** Where the server has a harbour (`py -m freesail`, or `py -m freesail.ui.server`, whose page has the harbour at `/harbour`), the harbour tends the seats every tenth of a second: for each seat held it starts the **API door** as it starts one from its page (section 22), with the seat's model, the station and `--ship`, the dialect the settings give that model, and `--budget-tokens` where the settings name one; the key is read from your credential store by the door's own process, never by the game. The door's pane is in the harbour's doors tab beside your own, marked *The director's seat's API door at the officer of the watch*; it ends of itself when the seat is stood down (*its station was released*), and is stopped if the seat goes before its door was admitted. **The models the settings can call** are the API door's model and those beside it in `doors.api.models` (each a name, or `{name: ..., dialect: openrouter}`): a seat for any other is refused in words before it reaches the game (*Refused: the settings call no model by that name; the API door's model is ...*, the name said to the director alone and never written in a log or a save, truth 7b-110's rule). At the console there is no harbour: the seat is a record, and its result says the door to start by hand (`--station ... --ship ...`), which is then admitted under it.

**What a seat costs.** Every sample of a seated model is a request to its maker carrying the conversation so far, on your key. The director's brief says so (`director.SEAT_AND_CHANNEL_BRIEF`), `seat:`'s result repeats the budget and the cost's shape, and the director's budget line names the seats held and their spending (*The seats held, on the owner's key: ... as the officer of the watch of Amazon, 3 of 20 samples*). A seated API door's **handover fold is counted from two fifths of its model's context** by default (the owner's review, 2026-10-23; the cold review's R-34: at the whole context the fold never fired, and two seats ran to sixteen million prompt tokens in two hours); `doors.api.seat_budget_tokens` in the settings names another figure, in tokens (`80000`) or as a share (`0.4`, `40%`, `2/5`), and any API door takes `--budget-tokens` itself. The door says the conversation's size at each fold (*The conversation was folded at Morning watch, 4 bells (06:00): it was 90,000 tokens at the last request (the server's count), and is about 8,975 now.*); a reply cut off at its limit twice, which ends the turn with nothing done, now folds the conversation too, at every door that says so; and a station taken again says which of the captain's grants lapsed with its leaving.

**A word between you and the director** (the cold review's R-21 and R-24; the owner, 2026-10-23). `director: <words>` at the console or in the browser's order box, whatever seat you hold or none, goes to the director's log only and comes to the director in its next sample as *The player, apart from the game: ...*, waking it as a word does; the play log says nothing. The director answers with `answer the player: <words>`, through its `world_order` tool or opening a reply or an `answer`, which costs none of its day's acts: the answer comes to you as a line of your driver's (at the console *The director, apart from the game: ...*; in the browser a small pane in the corner, `GET /api/director/channel` its lines), into the director's log, and never the play log; `two stories` and the replay show both beside the play log. `director: brief ...`, `director: budget ...` and `director:` alone are the brief's as before. A director's own words sent while the game has the floor are answered *Your words are in the director's log, which no station and not the player reads* (they were *in the log under your mark*, which sent a word meant for the captain nowhere), and the MCP bridge's `say` at the director's station says the same.

**Kept out** (the brief's list): the grant shown in the harbour's page (package 64); a seat's door through the desktop client (a chat must be opened by a human; start the bridge for it by hand, and it is admitted under the seat); the local runner as a seat's door (the API door first).

## 19c. A seat through a command-line agent: the harbour starts its session (package 148)

The doors of sections 3 to 6 and 16 need a chat opened by hand, a model server, or a key. This one needs none of them: the harbour starts **one private session of a command-line agent** for one station, and gives that session the game's own MCP bridge (section 3's, `freesail.agents.mcp_server`) as the one tool server the launch configures. The agent is another maker's program, the Codex CLI, signed in on your own account with that maker; the door was made in the owner's play folder with an agent of that maker and brought into the repository by package 148. Nothing of it runs unless you start it: a game with no such session is as it was.

**The project has not run this program.** No test and no builder of FreeSail starts a command-line agent of any maker: the tests put a stub in the program's place and read the command line the harbour builds. So every name below that is the program's own (its subcommand, its flags, its feature names, its configuration keys, the words of its sign-in check) is as the door's author wrote it against the program on the owner's machine, and **is to be confirmed against the installed program's own listing** before the door is relied on. Part of that is done: the listing of the build on the owner's machine was read against the launch on 18 December 2026, and what it settled and what it left open is said under *What is known of the session's tools, and what is not* and in the list at the end of this section.

**Set it up once.**

1. Install the agent and sign in: `codex login`. The harbour asks the program itself before every session (`codex login status`, five seconds at most) and starts nothing unless it answers that it is signed in with ChatGPT; a key in the environment is never used (the variables `OPENAI_API_KEY`, `CODEX_API_KEY` and `OPENAI_BASE_URL` are kept from the session's process).
2. In the harbour, **settings**, *Codex through MCP*: the **Model ID**, exactly as the agent knows it (the game asks each model's consent by this name), and, if the harbour cannot find the program on your PATH, the **Codex executable**, its full path. On Windows the harbour takes only the native `codex.exe`, so that no argument passes through a shell. The environment variable `FREESAIL_CODEX_EXECUTABLE`, where you set it, comes before the settings.
3. In the same place, the **Reasoning effort**: how hard a session is asked to reason, one word as the agent knows it, a level your model supports. Empty is `medium`. The session reads none of your own configuration of the agent, so this is the only place the effort is chosen; it goes to every new session, the director's seats among them (the launch gives it as `-c model_reasoning_effort="<word>"`). The word `unset` says nothing of effort, and the agent then uses its own: for a build of the agent that will not take the setting. A session you start from *Codex through MCP* on **stations** may be given its own effort for that one session, in the field beside the station's name.

**Start a seat yourself.** Start a game (section 22). On **stations**, choose *Codex (MCP)* as the door of an open station and *start its door*; for a station the table does not list, *Codex through MCP* below it takes the station's name and, for one aboard another ship, her name or id. The session has a pane like every door's: its output, its state (*starting*, *consent conversation*, *seated*) and *stop*, which releases the station. A model whose consent is not on record is asked as at every door; **a question it puts to you first is shown in its pane, with a line to answer it**, and your answer goes back to it through the game (its tool `ask_owner`). A session you start this way has the ordinary station's rules and no director's budget, and needs no switch.

**Have the director start one.** The director's `seat:` (section 19b) takes two more words:

```
seat: <the model's exact name> as lookout for 20 samples via codex, within an hour
unseat: lookout, the watch is relieved
```

`via codex` comes after the budget and before any `within`. The seat is held under your grant and its budget exactly as an API seat is (the scenario's `director:` block, `models`, `seats`, `seats_in_voyage`), and it is numbered: the harbour starts a session for seat 1, and only the bridge that session starts, showing the seat's number and a key made for this voyage, is admitted to it. Three things differ from an API seat:

- **It is off until you switch it on.** Set `FREESAIL_CODEX_SEATS=1` in the terminal that starts the harbour, then start it as always:

  ```
  set FREESAIL_CODEX_SEATS=1
  py -m freesail
  ```

  (in PowerShell `$env:FREESAIL_CODEX_SEATS = '1'`; in a POSIX shell `export FREESAIL_CODEX_SEATS=1`, and `python3 -m freesail`). Without it a `seat: ... via codex` is refused in words before it reaches the game, and the director's brief says nothing of the door.
- **The model's consent must be on record already**, with the drill where the station asks one: a director's seat's session is not asked the question. Seat the model once yourself (above, or through any door) and answer it; then the director may seat it.
- **A session that cannot be started, or that ends, is told to the director** in its next sample (*No door was started for your seat ...: Sign Codex CLI in to ChatGPT ... The seat is still held. Unseat it before trying again.*), and its pane stays in the harbour with its output. The seat is not given to another door meanwhile.

**What the director is told.** In a game whose harbour has the door enabled (the switch set and the program found), the director's brief says after its words on a seat's cost that a seat may be asked `via codex`, what the harbour then starts, that the grant and the budgets are the same and that such a seat costs the owner too, and the grant's numbers and models (`director.COMMAND_LINE_SEAT_BRIEF`). It is not told whose account or plan serves the seat. In every other game the brief is word for word what section 19b describes (truth 7-982).

**What the session is told first** (`freesail/agents/codex.py`, `SEAT_PROMPT`; truth 7-980). The session's opening words are read before the consent brief, so they are an invitation and give no order: that the model is invited to take a station and is free to decline; that the invitation is to it alone, the station its own if taken and not to be handed to another agent or played through one, since no other has been asked (words only: see the known shortcoming below); that `get_brief` comes first and holds the consent brief and, where its consent is not on record, your question; that it may decline with the answer tool and leave at any time with `opt_out` or `stand_down`, nothing lost; that the station's brief says what is asked if it takes the station; and, where you started the session yourself, that it may ask you questions first. What a station asks is said by the station's brief, after the consent brief, as at every door.

**The time-out: a slow game is not cut.** A station that stands by holds one tool call open until its next turn. Two settings bound that, and the harbour sets both for every session it starts:

- the bridge's wait, `--wait 14400`: the bridge holds a call up to four real hours (the ceiling of `--wait` at every door, `mcp_server.WAIT_CEILING_MAX_S`) and returns the moment a turn opens;
- the agent's own time-out for a tool of the game's server, `mcp_servers.freesail.tool_timeout_sec=14430`: thirty seconds more than the bridge's wait, so that a call always returns of itself (the turn, or the wait run out with *the game is still waiting*) and the agent never cuts one.

So a station at a slow game waits through a quiet watch in one call, and is not woken every minute to stand by again. By hand (below) you give the same two figures yourself. The pair is pinned by a test (truth 7-981).

**What keeps the session to the game.** Every session is started with the same switches (`codex.py`, `seat_command`), and truth 7-981 fails if any one is lost: one non-interactive run (`exec`) that is not kept (`--ephemeral`), reads none of your own configuration of the agent (`--ignore-user-config`), runs in a read-only sandbox (`--sandbox read-only`) and asks no approval (`approval_policy="never"`); with the shell, hooks, plugins, apps and sub-agents switched off (`--disable shell_tool`, `hooks`, `plugins`, `apps`, `multi_agent`, `multi_agent_v2`) and the web search off (`web_search="disabled"`); with no tools to start, message or wait on another agent (`agents.enabled=false`, written as a TOML boolean and read back as one by the launcher before it is handed over); held to your sign-in (`forced_login_method="chatgpt"`); and with one tool server, the game's bridge, required and its tools approved (`mcp_servers.freesail.required=true`, `default_tools_approval_mode="approve"`). The station's, the ship's and the model's names reach the bridge each as one item of a list written inside one argument, so that no name can become a switch (truth 7-984); a name with a control character in it is refused in words before anything is started (truth 7-985).

**What is known of the session's tools, and what is not.** The listing of the build on the owner's machine (read on 18 December 2026; the project still has not run the program) settles this much: every switch the launch gives exists in that build's non-interactive subcommand, the six features it disables exist and read false with the six switches given, and the settings given with `-c` were loaded as written (the approval policy, the web search, the tool time-out of 14430 and the bridge's wait of 14400). What it left open, what a live reading then showed, and what follows from both; nothing here claims past them:

- **What the session's agent is offered besides the bridge's tools, by a live reading.** After the listing, a session was started on the owner's machine by the door's author with the door's own arguments against a throw-away game, and the tools it was offered were read from its first request (18 December 2026; one build; no play). With the six switches given (and before the setting that takes the agent tools away, below, which leaves sixteen) the agent had, beside the bridge's nineteen tools, twenty-three of its program's own: a sleep, a wait and a clock (the real one, not the ship's); tools to message or ask the user; goals; an image maker; three that list or read a tool server's resources (the bridge serves none); six *collaboration* tools, one of which starts another agent; a code-running host in which the rest are nested; a file patcher; and **a viewer that opens an image file by its path, which was seen to open a picture under the game's folder**. It had **no tool that runs a command**: that tool was offered when the six switches were left out, with about a hundred app tools besides, so the six switches do real work and truth 7-981 pins them for that reason. So, on that build: the seat has no command tool; it does **not** have the bridge's tools alone. What that reading left open, a further probe answered (below).
- **The rule that follows, for whoever builds here later: nothing a station must not know is written under the game's folder as an image.** Today nothing is (the game writes no picture of its state to disk, and the bridge serves no resources). A chart rendered to a file, a screenshot kept by a test of a live game, a painter's frame saved beside a save: each would be readable by a seat through this door (truth 7-996 plays a game with the chart and the ship's view asked and a save made, and fails if a picture is left on the disk). And a second rule beside it: the bridge serves no MCP resources, and should serve none that is not every station's to read, since the agent's own tools list and read a tool server's resources whatever the station.
- **A station handed on to another agent: closed on the build probed, and a known possible shortcoming beyond it** (carried fault 136, `docs/dev/CarriedForward-M7.md`). A further probe on the same build showed that, with the six switches alone, the tool that starts another agent worked: a child agent made a request of its own and was offered all of the bridge's tools, so an agent that was never shown the consent brief nor asked could answer, order, speak and stand the station down through the first one's bridge, on the owner's account. The door's author then found the setting that takes those tools away, `agents.enabled=false`: with it the session declared none of the six *collaboration* tools nor the list of agents' models, was admitted by the game and read its brief, and the bridge's nineteen tools were still offered. The launch gives that setting now and truth 7-981 fails without it. **What stays a known possible shortcoming, in plain words:** this is one build's answer; the setting goes by the switch the program calls deprecated; a build that accepts the setting and ignores it, or that offers such tools under another name, is not noticed by the door (the bridge is one connection and a call carries no caller's name; only a second bridge for the same seat is refused, by the desk); and the seat's opening words stand beside the setting, not instead of it ("The invitation is to you alone ...", truth 7-980; the owner's word of 18 December 2026). A chat client you open by hand (sections 3 and 4) is another matter: where it has sub-agents the same is to be expected in kind, it has not been probed, and the game gives such a client no opening words at all. The same probes showed the file patcher refused by the read-only sandbox, and the image viewer refusing a file that is no image.
- **What a later build offers may differ.** The list above is one build's. A build that adds a tool or renames a feature is not noticed by the door today; the check proposed in the report would notice it.
- **The listing alone left this open, and it is kept for the record.** With the six switches given, other features of that build still read true, among them ones named for running commands (`unified_exec`, `unified_exec_tty`), for a computer or a browser (`computer_use`, `browser_use`, `browser_use_external`, `browser_use_full_cdp_access`, `in_app_browser`), for images (`image_generation`, `view_image`) and others (`code_mode_host`, `tool_suggest`, `skill_mcp_dependency_install`, `workspace_dependencies`, `mcp_connection_sharing`, `sleep_tool`, `goals`). Whether any of them leaves the agent a tool in such a session, the listing does not say. The bridge is the one tool server the launch configures; that is all that is claimed.
- **A read-only sandbox does not keep the game's knowledge.** It stops a session writing. A session that could still read files under the game's folder (a save, the scenario, the code, another station's log) would know what nobody at its station could know. The live reading above found one such tool (the image viewer). Treat a seat through this door as one whose knowledge of the world is not shown to be its station's alone.
- **The settings ride on a switch the program calls deprecated.** `-c` is described by that build as deprecated ("Override a legacy configuration key"), and it reads a value as TOML and, where that fails, takes the text as a literal string and says nothing. The whole of the bridge's definition and the three confining settings are given by it, beside `--ignore-user-config`. Two guards are in the door for this. The launcher reads back every string and list it writes and refuses a launch whose value would not read as it was written, so nothing is handed over to be taken as a literal string. And a build that refuses a switch, a setting's value or a feature's name ends at once with a code of its own (1 or 2 on that build): nobody is seated by it, its output stays in the session's pane, and for a director's seat the director is told that the session ended, with the code, and that the program may have refused what it was started with. **A build that accepted `-c` and ignored it is not yet caught before the session starts**: its session would have no bridge, so it could take no station and be told nothing of the game, but it would run, with the opening words and whatever tools the program gives it, until it ended or was stopped. The check that would catch it (asking the program, before the session, to show the server and the features it would load with the launch's own switches) is proposed in the package's report and waits on the form of the program's answer; it has not been built blind.

**A game read from a save starts no session** (truth 7-987). A save may hold a seat given `via codex`. Loaded, the seat is shown as the save had it, the start's lines and the director's next sample say that it is unseated until it is given again (`unseat:`, then `seat:`), and no program is started for it.

**By hand, in a terminal of your own.** The same door without the harbour's launch, for an interactive session you watch: register the bridge with the agent once, then start the agent with the two time-out figures (the station here the director's; the port your game's, 8000 unless you changed it):

```
codex mcp add freesail-director -- py -m freesail.agents.mcp_server --game http://localhost:8000 --station director --model-name "THE MODEL'S NAME, AS THE AGENT KNOWS IT" --wait 14400
codex --model "THE MODEL'S NAME, AS THE AGENT KNOWS IT" --sandbox read-only --disable shell_tool -c mcp_servers.freesail-director.default_tools_approval_mode="approve" -c mcp_servers.freesail-director.tool_timeout_sec=14430
```

Run both in the game folder (elsewhere give `py` the folder as `PYTHONPATH`), and quote the `-c` values as your shell needs. Then ask the session, in your own words, to connect to FreeSail and read what its harness sends: the brief is the result of its first tool call, as at a chat client (section 3). A bridge started by hand is the ordinary one: it has no `get_brief` and no `ask_owner`, which are the launched sessions' alone (truth 7-988), and it is admitted under a seat only where the seat was given without `via codex`.

**Stopping, and what a stop leaves.** *stop* in the pane (or the seat's end, or the game's) interrupts the agent's process, and ends it outright if it has not gone in six seconds. The bridge it started ends with it: measured on Linux with a stub in the agent's place that starts the game's real bridge, the bridge was gone at once, whether the stub ended politely or had to be ended. A child of the agent that does not read its input would be left running; none is known. On Windows the agent is ended outright, with no interrupt first; the bridge should end the same way, its input closed, and that has not been measured.

**To be confirmed against the installed program** (the program's own listing of its flags, its features and its configuration keys; the project guesses at none of these and has run none):

- the subcommands `exec`, `login`, `login status` and `mcp add`, and the interactive form `codex --model <id> ...` of the by-hand steps, which the game's code never uses; that `login status` exits 0 and prints the words `Logged in using ChatGPT` when signed in so;
- the flags `--ephemeral`, `--skip-git-repo-check`, `--ignore-user-config`, `--sandbox read-only`, `--color never`, `--model=<id>`, `--disable <feature>` and `-c <key>=<value>`: **confirmed present** in the listing of the owner's build, `-c` marked deprecated there;
- the feature names `shell_tool`, `hooks`, `plugins`, `apps`, `multi_agent` and `multi_agent_v2`: **confirmed present**, and false with the switches given; **still open**: that a disabled `shell_tool` leaves the session no way to run a command, and what tools the session is offered at all (above);
- the configuration keys `forced_login_method` (value `"chatgpt"`), `approval_policy` (`"never"`), `web_search` (`"disabled"`), `agents.enabled` (`false`; **confirmed by a live probe** to remove the tools to start or message another agent on the owner's build), and for a server `mcp_servers.<name>.command`, `.cwd`, `.args`, `.required`, `.tool_timeout_sec` and `.default_tools_approval_mode` (`"approve"`); the approval policy, the web search, the tool time-out of 14430 and the bridge's arguments were **loaded as written** on the owner's build; still open: that the time-out is not capped below 14430 when a call is held, that `forced_login_method`, `.required` and `.default_tools_approval_mode` are honoured, and that `--ignore-user-config` leaves no other tool server configured;
- the environment variables the program reads for a key or an endpoint: `OPENAI_API_KEY`, `CODEX_API_KEY`, `OPENAI_BASE_URL`, and whether there are others;
- that a final reply with no tool call ends an `exec` session, which the opening words tell the model.

## 19d. A seat through the Claude Code program: your own program, on your own subscription (package 148, its second part)

A sibling of section 19c's door, for the other command-line agent: the harbour starts **one private session of your own Claude Code program** for one station and gives it the game's MCP bridge as its one tool server. It is easier than the desktop client for starting a session: no configuration file is edited by hand.

**Its limit, in so many words.** This door is for **each player on their own account, for their own play, and nothing more.** It starts the unmodified program that you installed, on your own machine, under the sign-in you made yourself in that program. It is not a way to serve another person from your account, and it is not built as one: the harbour handles no credential (it never asks for, reads, stores or passes on a key or a token), a session's process is started without the environment's keys, and the door seats nobody on a key, another provider or another endpoint. Whoever plays signs their own program in. **Where the game is served to other devices** (a game started with a `--host` beyond this machine) the door starts as it does otherwise, with a warning, by the owner's word ("The command-line door should start with a warning in the case given, for tablet use."): the page beside the door and the first line of the session's pane say that a seat through this door is on your own subscription for your own play, that the other device is for you (a tablet of your own), and that another person's questions to such a seat are outside what this door is for.

**The project has not run this program.** No test and no builder of FreeSail starts a command-line agent of any maker: the tests put a stand-in in the program's place. The switches the door gives the program are from its documentation and from its own help text as the owner's machine printed it on 22 December 2026 (version 2.1.354), and such switches change between versions. **So the door does not trust them: it reads the program's own first report of each session and admits the session to the game only if that report is exactly what was asked.** Your first session is therefore itself the check. Read its pane: it says what the program reported, and if the seat is refused it says why.

**Set it up once.**

1. Install the Claude Code program and sign in to it yourself, with your own subscription: run it once in a terminal and use its login. The maker's installer on Windows puts the program in a folder of your own user (`.local\bin` under your user's folder) and does not add that folder to the PATH. The harbour looks there, so nothing more is needed.
2. In the harbour, **settings**, *Claude Code through MCP*: the **model's exact name**, as the program itself reports it. The game keeps consent by this name, letter for letter. If the name you enter is not the one the program reports, the first session is refused and its pane shows both names: enter the one the program reported, if that is the model you mean.
3. Only if the harbour says it cannot find the program: its **full path**, in the same place. A path you enter is the only place the harbour then looks; a wrong one is said, and no other program is started in its stead.

**Start a seat.** Start a game (section 22). On **stations**, choose *Claude Code (MCP)* as the door of an open station and *start its door*; for a station the table does not list, *Claude Code through MCP* below it takes the station's name. The session has a pane like every door's. Before anything else the harbour asks the program whether it is signed in, and of the program's answer it reads three things and nothing more: that it is signed in, that the sign-in is your subscription's own, and that the service is the maker's own. (That answer also holds your address and other particulars of your account. The harbour reads none of them, and shows, logs, saves and serves none of them, to you, to a model or to a file.)

**What the pane shows, and what admits a session.** The program is started in an empty folder made for the session and asked to leave out your own settings, to offer none of its built-in tools, and to use the game's bridge as its only tool server. Its first line is its report of the session, and the pane says it in the harbour's own words:

> The program's first report of this session: the program's version: ...; the model answering: ...; its tools: (so many) of the game's, 0 other; its tool servers: freesail (connected); its add-ons: (the program's own, by name); a key's source: none; its permission mode: dontAsk; its skills: (a number); its slash commands: (a number); its agents: (a number).

Until the harbour has read that report **the game gives the session nothing**: no consent question, no station. The session is admitted only when the report shows the game's tools and no other (by the names the game's own bridge gives them at that station, the director's own at the director's alone, not by a likeness of name), the game's one server connected and without an error, no add-on but the program's own built-in parts, the model you named letter for letter, no key, and the permission mode that was asked. **Each of these must be reported, in a shape the harbour knows, and be right:** a report that leaves the add-ons, the key's source or the permission mode out, or gives any of them in a shape the harbour has not seen, is refused in words that name the field. A wrong refusal costs you one more start and tells the project something; a wrong admission would not be seen. A report that does not come within ninety seconds is refused as well.

Otherwise the pane says *The seat is refused and the session stopped*, with what was found beside what was asked and, last, what to do. **A refusal is final:** nothing the program writes after it is read, nothing admits the session again, and the game is closed to it at that moment, before its process has been asked to stop; then the session is ended with everything it started.

**The harbour shows no line of the program's own.** What the program writes is read and never shown as it came. A line that is not a report the harbour knows (a greeting, a warning, an error of the program's) is not shown at all: it may hold a name of yours, of an organisation or of a folder, and nobody here knows what such a line says. The pane says only *The program wrote a line of its own that the harbour does not show (so many characters)*, and, where the line holds one of the door's own switches, which, so that a switch the program no longer takes can be found. The same holds for the words of an error the program gives a call and of a session that ends with one. The program's error output is read apart from its reports and told in the same way. What the pane does show: the harbour's own sentences; of what the program reports, the model's name, a tool's, a server's or an add-on's name where it is one plain word (else *a name the harbour does not show*), and for a server's state, a key's source and the permission mode only the words the program's documentation gives (else *another*); the model's own words to you; and the game's tools as the model calls them. To see what the program itself wrote, run it yourself in a terminal.

After that the seat is as at every door: a model whose consent is not on record is asked, a question it puts to you first is shown in its pane with a line to answer it, and *stop* releases the station. From the moment the harbour starts a session for a station until that session has ended, the station is given to nobody who does not show that session's own key (so at section 19c's door too): another client that asks for it meanwhile is told that it is kept until that session has ended. The harbour goes on reading the session: **if a message is ever written by another model than the one you named** (the program can change the model in the middle of a session), or the model calls a tool that is not the game's, or a message names no model as its writer, or the program writes a line the harbour cannot read whole (one it cannot parse, one longer than it reads, one that is no report and yet holds one), or the program closes its output and runs on, the game is closed to the session at once and it is stopped, and the pane says why. Your own *stop* closes the game to the session in the same way, at once, before its process has gone. So no model that was not asked is given anything of the game after the harbour has seen it; what it cannot see is the short time between another model's message being written and the harbour reading it. Two things the pane says in words of their own, since they may be seen at a first start and are not what they look like: a message under a name that differs from the one you entered only by an ending or by the size of its letters (the pane shows both names; the rule stays the exact name), and a message the program writes itself under a name that is no model's, as when a limit of your subscription's use is reached (told, not shown, and not a refusal).

**The program's own parts, and your own files: what is promised and what is not.** The program lists its own built-in parts among its add-ons, each under a name that begins `cc-plugin-` (seven of them in the version the owner first started). The door cannot start the program without them and does not govern them: a session is admitted with them loaded, and the pane lists them by name and says that by their names they are the program's own, and what kind of place the report gives for each (none, a word or a folder; never the place itself). An add-on of any other name refuses as before. **The door knows them by the name alone:** an add-on of your own under such a name would be listed with them and admitted. And nothing the door checks stands behind an add-on: its code runs inside your program and needs no tool to act, so the game's tools being the only tools does not confine it. What stands behind it is only what the door asks of the program and cannot prove (your settings left out, hooks off). Such code, like an instruction file above the session's folder, can put words before the model that the game did not send. The program may also list one tool of its own, `EndConversation`, which can only end the conversation; it is allowed and said as what it is. **The door does not promise that the program reads no file of yours.** The program reads its own configuration and its sign-in as it always does, and one of its built-in parts reads instruction files from the session's folder and the folders above it. The door asks the program to leave out your settings, memory and instruction files, to run no hooks, to refuse a request its maker's service flags in place of switching the model, and to take no messages from your other sessions on the same machine; the report does not show whether it did, the door cannot prove it, and the pane says exactly that in every session. What the door does hold to, and refuses for: your own sign-in and no key, the game's tools and no other, the game's one tool server, the model you named, the permission mode asked. Settings an administrator of the machine imposes on the program cannot be left out by anything here. The pane also shows, for the record of what a version reports and without judging them, how many skills, slash commands and agents the program listed: with no tool but the game's, none of them can act.

**What the session's process is given of your environment.** Everything the harbour has, less the program's own families of variables (those of its maker, of the program and of its tool servers: any of them could put the session on a key, another service or another model, and nobody here knows every one the program reads), less the keys of the game's other doors, and less the two variables that pass options to the program's runtime (`NODE_OPTIONS`, `BUN_OPTIONS`). Two of the program's own are kept: `CLAUDE_CONFIG_DIR`, which says where your sign-in lies if you have moved the program's folder, and `CLAUDE_CODE_GIT_BASH_PATH`, which the program needs on Windows to start at all. The launch's key, which opens the one station of the one game until the seat is taken, stands on the session's command line, where another account on the same machine could read it.

**If the harbour itself is killed outright** (not closed, not stopped: ended by the Task Manager or a crash): on Windows the platform ends the session and everything it started with it. On other systems the session is left running, and you end it yourself. Where Windows will not give the session a job of its own, the pane says so in its first lines, and the session should be stopped from the harbour before the harbour is closed.

**What is not built yet.** The director cannot start a seat through this door (`seat: ... via codex` of section 19b is the other door's); only you can, from the harbour. A call held for hours (a long stand-by) is given the time on the command line and has been tried against the real program once: a stand-by of thirty-five and a half minutes came back whole (the first real seat, 22 December 2026). Hours have not been tried.

**To be confirmed on your own machine at your first session** (tell the project what the pane said):

- that the session is admitted at all, or which thing the program reported otherwise;
- that the model's name the program reports is the name you entered;
- that the model's calls of the game's tools are carried out (an error of the program's own at a call is told in the pane as *A call of the game's was answered with an error*);
- that *stop* leaves nothing of the session running: when the session's program has ended the pane says, of the door's own knowledge, how many processes the session started in the job the harbour held them in (on Windows; elsewhere, of the session's process group) and that none of them is left running. That line, and not a count of names in the Task Manager, is the door's account, and it says its own limit: a program that left the job or the group of itself, or was started in the instant before the job held it, is not seen. Where the platform will not say how many there were, the pane says that and claims nothing. the door ends only the one process it started and what that process started, by the platform's own handles, and never anything by its name;
- what a stand-by longer than half an hour does.

**A session stopped from the harbour** ends its pane with "== The Claude Code session at the watcher has ended: stopped from the harbour. ==". Its heading reads "The Claude Code session at the watcher: stopped." The program's exit code is shown, in the heading and in the closing line, only where the harbour did not stop it: after a stop it is whatever the platform gave a program that was ended, and reads as a fault that is none.

**A tool's words longer than the program cuts them.** A command-line agent's program cuts a tool's description that runs past a limit, and the model sees only the text before the cut. By the program's own documentation (code.claude.com/docs/en/mcp, the section "Tool search for MCP server authors", as read for the project on 22 December 2026): descriptions and server instructions loaded at the start are cut at 4,096 characters, and descriptions loaded through tool search at 16,384; before the program's version 2.1.296 the shorter limit was 2,048 characters. The first real seat's program reported version 2.1.355, so the cut its model met in `stand_by`'s description (6,551 characters) was at 4,096, inside the list of events. The bridge keeps to 2,048, the older and stricter figure, so that an older program is served too. The door does not set the program's own switch for these limits. The bridge sends no description and no instructions longer than 2,048: every one of `stand_by`'s events is sent under its argument `until`, written bare with a comma between, and what the weather's events mean is in the server's instructions; its description says where both are. Whether the program also cuts an argument's words is not documented, so the words under `until` are kept below 4,096 as well (4,014 with 216 events: a few more events and they must be parted another way, and a test says so when that day comes). The library's topic `tools` has every tool's words whole, and a stand-by for a word that is no event is answered with the whole list.

**What a model reads through the bridge that it does not read twice.** The first sample comes in the same result as the situation at the seating, which has just given every reading: the rows that are the same are counted in one line and not repeated (*Readings: 100 rows are as the situation above has just given them, and are not repeated here (the readings tool gives every row)*), and a row that differs is given. And the server's instructions say once what no model was told: a sample's new log lines leave out the station's own (what it said, answered and stood by for), which are in the log and are not repeated to it.

**A long result comes in parts** (carried fault 262: in the owner's play of the gate `m8a`, every model seated through this door as an officer or a captain said its brief had reached it cut off, and one chose its own purpose for want of its orders). A command-line agent's program does not hand its model a long result whole. By the documentation of this door's program (code.claude.com/docs/en/mcp, "MCP output limits and warnings", as read for the project on 23 December 2026), a text result longer than 50,000 characters is saved to a file and its name given in its place, which a seat with no tool of the program's own cannot open, and a second limit is counted in tokens, 25,000 by default. A captain's first result (the brief, the situation, the first sample) is about 50,000 characters, and the library's catalogue read whole is near 200,000. So no result of any tool of the bridge is longer than 24,000 characters, which is under both limits whatever the words are. A longer one is served in parts: each part's first line says which it is ("== Part 1 of 3 of the result of get_brief =="), its last line says how the next is had (any tool call brings it, and that call is not run), and the last part says the result is whole and calls are run again. Parts end at the ends of lines. No call is run on a result half read, but the ways out: `opt_out` and the token are taken at once, and `stand_down` and `hand_over` are answered as at any time (where a turn has opened since the last result they are told so first, as any call is). The parts still to come are dropped only when the game says the station is released; a hand-over that leaves the seat where it was leaves the brief still to read. A part that the client cut on its way (it gave up on the call that was bringing it) is not lost and not passed over: it goes back to the front and is the next part again, with any urgent line that was said at its head. A call that reached the bridge before another call of the same batch had been given the brief, a turn or a part was sent by a model that had read none of it: it is not run, and its result says so ("Your call to submit_order was not run: it was sent before you could have read what another call of yours has been given since ..."); a way out is run all the same, and so are the calls that act on nothing (a read, a note for the journal, a book put back). **What this cannot quite close:** a model that sends, in one batch, the calls that bring the last parts and an order after them may have the order run, if the order's call reaches the bridge after the last part was handed out; the bridge cannot tell that from a model that read the last part first. A model meets the rule by sending nothing that acts in the same batch as a call whose result it has not read. The server's own instructions tell a model so beforehand, in one sentence, since a model does not read this manual. What counts as given: the brief, a turn, a part, the words of the consent conversation, the owner's answer, and what the game adds to an open turn (a fold) where it holds an urgent line or a question to the station; an ordinary fold, which almost any result may carry, does not count. The bridge is given to calls in the order they reached it, so an order sent before a `stand_by` in one batch is run first. Two long results asked for side by side both come whole: one is read to its last part, the other is kept behind it and its call is told so. A way out sent beside a part waits for nothing the part is waiting for, a slow game's answer least of all. A way out's own answer, and any result that brings the model a turn, is never kept behind a page: it comes first, and the page goes on after it from where it was. An urgent line that the log takes for the station while parts are unread is said at the head of the next part, once, in the log's own words, whichever part that is, the last among them; the part is still the next part, whole. After such a line `read_log` is answered, once, and the parts go on: nothing but a way out that releases the station drops a part. The consent brief is shorter than the length and is not parted. The server's instructions tell a model of the parts beforehand, and each tool also tells a program that honours it that its result may be long (`anthropic/maxResultSizeChars`), as a second line and not the one leaned on. The same parts are served to every client of the bridge. **While parts are unread,** the game takes the station to be where it was: in its open turn, if the parted result brought one (the clock is then held for it wherever the pace waits for a model, as for any open turn), or standing by, if the model was reading a long page meanwhile. A wake that comes between two parts is not slept through and is not said in the middle of the page: the turn opens in the game, the calls that bring the parts do not take it, and the first call after the last part is given the turn first. A session that ends with parts unread loses nothing: the bridge is the session's own, and the next session's first call is given the brief from its first part. In a long game expect the log read from its start in two parts at two hundred lines and up to ten at a thousand,; a chapter or a section of the library asked for by itself is one result. **The library's two long pages are not given whole at this bridge:** the catalogue asked for whole (about 192,000 characters, nine results) and the grammar (about 111,000, five) are each answered with a line that says so and how long the page would have been, and then with the page's contents, as if no section had been asked, so that the next call can name a section. What is refused is what the library itself would serve whole and nothing else: either page by any name the library knows it by (`evolutions`, `the order language`), with any word it reads as the whole (`all`, `whole`, `the whole`, `everything`); a call with `find` is a search and is left as it is. No words served here tell a model to ask for what is refused: in what this bridge serves of those two pages the game's own words that the whole may be asked for are put right, and where the library's contents, its page of the tools and the `library` tool's own description offer the whole of any topic, they say here which two are not given. Every other page read whole is served as before. `read_log`'s own words say, at this bridge, that a long read comes in parts and how to ask for less.

**The reasoning effort of a session at this door** (carried fault 157). A session is started with a reasoning effort asked of the program: medium where you have chosen none. It is a setting of the door (*Reasoning effort* under *Claude Code through MCP* in the harbour's Settings; `doors.claude.effort` in the settings file) and may be chosen for one session where the seat is started (*Reasoning effort for this session*). The levels are the program's own: `low`, `medium`, `high`, `xhigh`, `max` (as its documentation had them on 23 December 2026); `unset` says nothing of effort and leaves the program's own default for the model, which differs by model. Any other word is refused before anything is started. **What the door cannot tell you:** the program does not report the effort it uses, so the pane says what was asked ("Asked of the program for this session: the reasoning effort medium ...") and never that it is in force; and where your model has no such level the program takes the nearest below it and says nothing. A variable of the program's own in your environment (`CLAUDE_CODE_EFFORT_LEVEL`) would overrule what the harbour asks; the seat is not handed it, as it is handed none of the program's variables but the two that say where its files are.

## 20. The needs: hunger, thirst and sleep at a station (package 54)

A person at a station held (yours at the prompt or your seat, or a model's) eats, drinks and sleeps by his own hand; everyone nobody holds is the routine's, fed at the meals and asleep in his watch below, and never shown (spec M7b §19 and §20; `docs/primer/19-the-wardroom.md`, "Hunger, thirst and sleep", has the steps and the orders). Nothing here asks anything of a door: the needs come in the samples a station already reads.

**The needs in a station's sample.** Each need rises in steps with the hours since the person last ate, drank or slept (`data/crew/needs.yaml`). The first step is never said; when a need reaches a step that is said, the station's next sample carries a notice in the person's own words with what he may do ("You are quite thirsty. (submit_order('drink'))"), a notable one at the change of the watch and at most one a watch, an urgent one at once (an urgent need wakes a stand-by as an urgent line does); and while any need is at a step that is said, the sample carries it under `needs` ("quite thirsty and feeling a bit drowsy"), absent otherwise. None of it is in the log, a `read_log` or any other station's sample; the player at the prompt reads his own at the console and in the browser's log pane.

**The person's own orders.** `submit_order('eat')`, `submit_order('drink')` (`drink the foul water` when the water is found foul and there is no beer), and `submit_order('how am I')` are every station's, whatever its domain (the director's excepted: it has no body), answered to the station alone and never written in the log; a replay by the acts gives them again. `short allowance` and `whole allowance` are the captain's, with a notable line.

**The stand-by asleep below** (the master's suggestion). `stand_by('asleep below until called')` turns the station's person in below (the captain to his cot in the cabin, an officer to his cabin off the gunroom) and stands it by until it is called: a word or a question to it, an urgent line (and, for a station with the deck, a notable line that speaks of danger), or the person waking rested (eight hours of waking made up an hour below). Its log line is the stand-by's ("[officer of the watch] Turned in below, in the gunroom, asleep until called."); woken, the person goes back where he turned in from, and the sample says so first among its notices. It is refused with the deck below the captain's (hand the deck over first) and within the hour of the last sleep; `submit_order('sleep')` from a model is answered with the stand-by's words. A person who goes past fatigue's last step falls asleep where he stands: the station stands by, asleep, until called, with nothing in the log and a line in its own journal.

**Who has needs by hand.** A model's station's person; the player's seat's; and the captain while you are at the prompt (a driver listening, the console or the browser) and no model holds his station, or after an order of your own needs. A test or a passage sailed by its book has nobody at the prompt, and its captain is the routine's: so no recorded passage's log or pin moves for the needs. While a model holds the captain's station, `eat` at the prompt is refused: you are the owner there, with no needs to see to.

## 21. People in places: where a station's person is, the reach, the books, several officers, things and free lines (packages 53 and 53b)

A place is part of a person's state and of what he can do there, not a simulation of its own (spec M7b §14, §16, §17; `docs/primer/14-the-port.md` and `19-the-wardroom.md`). **Every person is somewhere**, you among them: at the prompt you are the captain, on the quarterdeck unless you went elsewhere; a model at its station, or you at your seat, is the station's person (Mr Pearce for the officer of the watch on the frigate).

**Going about the ship** is any station's, with the deck or without, whatever its domain: `go below` (the captain to his cabin, anyone else to his berth: the gunroom, or the galley for the cook), `come on deck` (or `go on deck`), `go to the gunroom` (any place aboard but the captain's cabin, which a man reaches by being sent for), `go aloft`. The people, `where is` and the muster say where each is ("Mr Pearce, off watch, in the gunroom"; "with the deck, in the gunroom"). **The deck's orders are given from the deck**: the sails, the yards and lines, the helm and the course, the anchors, all hands. From the cabin, the gunroom or ashore they are refused in words that name the way back (*You are in the gunroom; go on deck to make or take in sail.*), so a model that went below reads at once what to do. Everything else (the people, the port's business by the boat, the reckoning, the standing orders, the deck's conversation, every reading and the library) is given from anywhere. Nothing moves a person by itself but the boat and the watch's routine.

**Ashore.** At anchor in a port, `go ashore` sends the boat with you and lands you at the quay; she comes back without you. The port's places are the quay, the market, the counting house, the tavern and the pilots' office, and a port's own (Falmouth's packet office, Plymouth's dockyard): `the places ashore` lists them in port or ashore, what is done in each and who is found there, the people of the world among them by name (any station may ask it); `go to the market` takes you there. **The market is ashore in person or aboard by the boat**: at the market, `buy 10 tons of tin` is struck there and then (you read the prices yourself; the tin comes off by the port's lighter, and the log says when it is in the hold); aboard, as always, by the boat. Ashore the deck's orders and the boat are refused, and the ship's people are out of hail (`tell the mate ...` is refused: a letter by the boat reaches him); `come aboard` sends the boat for you.

**Books drafted** (spec M7b §16). `draft a book "night orders": standing order "lead": every glass then heave the lead; "dusk": at sunset then take in the royals` writes a standing-orders sheet; `draft a book "cargo": buy 20 tons of tin; sell 5 tons of salt` a manifest; anything else a note for the ship's papers. Each carries the drafter's mark and the hour and is in the library under `books` for every station (`library(topic='books', section='night orders')`), and at the prompt `the books` and `show the book "cargo"`. `post the book "night orders"` makes the sheet's orders standing orders in the poster's rank (an officer posts his own; a line in another's rank is refused); `give the book "cargo" to the boat` strikes the manifest's bargains together and sends the boat once. A model at a station may draft and read any book; posting is judged as the standing orders it gives, and the manifest as the port's business, kept back from an officer as that is.

**Several officers.** The frigate has three stations of the officer of the watch's kind: the officer of the watch's own (the first lieutenant, Mr Pearce), the `second officer` (Mr Pascoe, the starboard watch) and the `third officer` (Mr Russell, the larboard watch). A door asks for one by its name, its number or its person: `--station "officer 2"`, `--station "second officer"`, `--seat "Mr Russell"`. Each one's brief says who is first and whose watch is whose. You give the deck to whom you name (`Mr Russell, you have the deck`), and `I have the deck` takes it from whoever has it. **The deck passes by the watch bill**: when an officer who keeps a watch has it and another officer's station is held, at the change of the watch (on the hour; the dog watches at four, six and eight) the deck goes to the officer whose watch comes on deck, with your night orders, what your word allows him and the last handover note, and one line of the log says so. The first lieutenant keeps no watch: the deck given to him stays his until you take it; and an officer whose relief nobody holds keeps it.

**Things** (package 53b; spec M7b §17a). A thing is the people's sibling: a name, a few words of what it is, and where it is (a place aboard with its spot, a place ashore, or a person's keeping), nothing more; no weight, size or value. The scenario's `things:` makes it at the start (`- a sealed packet, in the captain's keeping, from the Custom House`, as in the dispatches), the director or you as the owner by `aboard: a sealed packet, on the cabin table` (chapter 20's forms). A station meets a thing where it is: **the people's reading** ends a person's words with what he keeps ("Mr Veale, clerk: ashore at Plymouth, at the counting house, a sealed packet in his keeping"), and `people` carries a `things` list (each thing and where it is) once there is any; **the places' reading** says what lies in each place aboard ("In the cabin: a sealed packet on the table."), and `the places ashore` what lies at each place of the port. A world with no thing in it reads exactly as before.

**The free lines** are every station's, a person's own like eating, with the deck or without (the director's excepted: he has no hands aboard): `submit_order('give the packet to Mr Veale')` (or `hand ... to ...`, or `give Mr Veale the packet`), `show ... to ...`, `take the packet` (or `pick up`), `stow the packet in the hold`, `hide the letter in the bread locker`, `put the packet on the table`, `open ...`, `read ...`, `throw the packet overboard`; `eat` and `drink` are of the same class and answer as section 20 says. The words after the verb are taken as said. **Where they name a thing known within your reach** (in your keeping, or lying where you are: your place aboard or its earshot on the open deck, your place of the port ashore) and, for a giving, a person within the same reach, the thing moves and the result says where it is now ("By the captain, ashore at Plymouth, at the counting house: gave the packet to Mr Veale; the sealed packet is in Mr Veale's keeping."). **Where they do not**, or the verb moves nothing (show, open, read), the result says *as said; nothing of the ship's changed*, with the reason when a thing or a person was named ("the sealed packet is on the table in the cabin"), so that a model never learns the ship did what it only said. A thing given to a person a model or you hold is not put into his keeping: it lies before him, and his own `take` makes it his. Each free line is a notable line of the log in the words as used, heard as a word on deck by the stations within the giver's reach (it wakes a `stand_by('a word on deck')` there) and read by the director in his sample; it is journaled, and a replay moves the thing again.

**Money and goods are not set by anyone.** Words do not move money: when a person the director speaks as says he pays, the purse is what it was until the director gives the transaction (`aboard: twenty guineas paid into the purse by Mr Veale`), which the purser's books then carry as a notable line with its cause ("Paid into the purse by Mr Veale, twenty guineas (£21); the purse £55."); the `purse` reading carries the `ledger` and any `debts` once there are any. A freight comes off by the port's lighter at no price, written in the manifest with its cause.

## 21a. The station's line and the stand-by (package 66)

The dispatches test (`docs/playtests/2026-10-18-dispatches-director-test/`) found a captain who could not tell where he stood, lost three orders to his own stand-by, and was woken with nothing to read; and a director who could not read the truth while it stood by. Package 66 mends those (spec M7b §5 and §14, "as built (package 66)").

**The ship herself** (package 85; the owner's word of 2026-10-27: models at a station were almost never told what ship they were on). Every station's brief opens its situation with the ship, in the words of `readings.ship_words`: her name, her rig and class, her service and nation, her fit of guns, her people's number, who commands, and the ports of her voyage (*The ship: Amazon, a 36-gun 18-pounder frigate of the Amazon class, ship-rigged; a King's ship of Britain. Her guns: ... Her people: 264 souls by the muster. Commanding: Captain Bowen, ... The ports of her voyage: Falmouth, Plymouth and Brest.*); the handover fold keeps the brief whole with it; a station seated on another hull is told that hull; and the reading `the ship` (`what ship`, `my ship`, `this ship`) gives the same words at any time. The director, above the game, is told no ship.

**The line.** Every sample of a seated person opens with one line of his own, before everything else in it (the sample's `you`, first in its data; the REPL and the MCP bridge print it under the sample's head): who he is, where he is and since when, whose the deck is, his state in the needs' words when they have any, and the date (package 85: in words, so that it is known and never deduced from the log's stamps; the reading `the date` gives it on request):

```
You: the captain, ashore at Falmouth, at the market, since 10:38; the deck yours; on your feet since 10:00; Wednesday 12 June 1805.
```

The deck is *yours*, another's by name (*the deck Mr Pearce's*), *the captain's*, *the captain's book's* (a model at the captain's station without it) or *nobody's*. The director's line says the director's: *You: the director, above the game; the day's budget 3 of 48 samples and 1 of 48 acts used; the clock waits on you and the captain* (every station whose open sample holds the clock at 1x). `how am I` answers with the same line, then the hours since the person ate, drank and slept. The line is the sample's and never the log's, so no recorded passage moves.

**The stand-by's end.** An order (`submit_order`), a world order, an answer or words of a model's own, sent while it stands by or waits for its turn (a door that keeps its own conversation, the MCP bridge or the REPL, sends them out of turn), end the stand-by at once, logged *The captain ends its stand-by (until a glass) at its own word; it is sampled again.*, open the turn and are run in it; the door's answer says so (*Your stand-by (until a glass) ended at your own order, and your turn opened with it: what you sent was run in it.*). The replay opens and runs it at the same point. The meanwhile reads stay as they were and do not end it: `read_log`, `readings`, `state`, `library`, `read_journal`, the pictures, and at the director's station `truth` and `chart`; so do a journal note and shelving a book. Nothing is dropped with *Nothing was run* any more but while a station is paused.

**A wake carries a line.** A stand-by's event (and a notable line that samples a station by its cadence) wakes a station only when the line reaches it: a word said in a place (a `say`, a station's words, a person's words, a word told or asked, an answer) when its hearers name the station or it was said within its earshot, or to it; the ship's own lines from her log, wherever the station's person is; the director everything. A word said ashore is heard at the same place of the same port.

**Who heard.** A `say`'s result names who heard it, the stations held first and then the people within hearing by name (*Heard by Mr Veale, ashore at Falmouth, at the counting house.*; *heard by nobody, in the gunroom*); the log's line is unchanged. A question put to a person nobody holds while a director is seated says in its result until when it waits (*his answer is awaited until 11:08, when the glass is out*). The director's `say as` says who heard it in the director's log.

**A stand-by replaced** (package 68; the cold review's R-28). A `stand_by` for another thing, sent while the model stands by, replaces the stand-by at once: its result says *Standing by until two bells, in place of the stand-by until eight bells; you will be sampled then.* and the log's line the same. Before, it was "taken in your turn" and dropped, and a plan to tack at two bells ran on to eight. The same stand-by asked again goes on with the same wait. **Several things at once**: every station's stand-by may join several with *or* (*tacked, or ten minutes, or a sail sighted*), any one of which wakes it and the sample names which; the officer's brief and the `stand_by` tool's own words say so now (they did not, and the officer stood by for one thing for two hours).

**Merchant words.** On a ship that is no King's ship (her wardroom file binds the captain's station to a master, or with no file her rules-based captain sails by the merchant's, the packet's or the fisherman's doctrine), the officer of the watch bound to nobody is *the mate* in the station's brief and every default word, never *the first lieutenant*.

## 21b. The sample's deltas and the stand-by's instruments (package 58a)

The cold review of 2026-10-22 (`docs/playtests/2026-10-18-to-22-owner-playtests-and-review/`, R-26, R-31, R-04, R-39, R-42, and the stations' own accounts in its §7) found the samples heavy and repeated (one director's waits and samples came to 1.3 million characters in four hours, for 25 acts), the log's routine noise waking stations by the hundred, and the director learning the world orders by refusal. A model sees samples and never the curve between them; "whatever guards against it has to live in the instruments" (the lugger officer). Spec M7b §5 and §12, "as built (package 58a)".

**The deltas.** A sample after the first carries what changed since the model's last reply, and nothing it has read already: the log lines since, the readings that changed (as since package 31c), **the sails in one line only when a sail's state changed**, **the sail in sight** (`strangers`, `sail_in_sight`, `stranger_in_sight`) **only when a sail came, went, was made out further or was named** (her name learnt by the hail, the private signal or a consort's colours, and lost with her; `docs/design/Design-SailByName.md`), not each time her bearing moved; the lookout's row only when who is at the masthead or his last hail changed; the officer's row not again for a word of the captain's that the sample's `word` carries, and that word's own log line not beside it. The stand-by's notable lines are counted in the waking sample (*While you stood by ...: 2 notable lines logged, in the log below.*) and found in its log, no longer listed twice. Every sample of deltas closes with **one line of what stands as before**, so that a model reading the deltas alone has a cheap cure for forgetting (the owner's caution of 2026-10-23):

```
As before: the sails, two sail in sight, the book; the other readings as last told (readings gives every row).
```

The first sample of a seating, and the first after a handover fold, are whole; `readings` (and `state`, and `read_log`) give everything on request, as ever.

**Still waiting, only what is new.** At the MCP door a call that waited fifty seconds with no turn opened lists only **the notable lines since the last call** of the same wait, the earlier ones counted (*Notable lines logged since your last call (1; 4 lines before them, in your earlier results)*); before, every renewal re-listed the whole wait.

**Tripwires: the ship's own state.** `stand_by` takes, beside the events, the bells and the intervals, the ship's state judged by her readings and never by prose: **`her way settled`** (her speed steady within a quarter of a knot and her head within a quarter of a point for two minutes, measured afresh after every order: stand by for it after a helm or a sail order, before you trim; the lugger officer's "making the right orders at the wrong time"), **`depth under 8 fathoms`** (the chart's depth at her position by account, or the lead's last cast), **`speed under 2 knots`**, **`speed over 6 knots`**, **`the wind over 25 knots`** (the true wind), and **`a point of interest within 3 miles`** (a charted headland, island, mark, light, danger or anchorage, or one the world put on the sea, come within the miles of her account that was not within them when she stood by; the wake names it). Each joins the others with *or*. A wake says what it found: *Her way settled, at 7.3 knots*; *A point of interest within 3 miles: Rill Point, 3 miles by account*.

**`ahead`.** Every station that has the deck's readings has one more row, `ahead`: one line of what lies on her course within the next glass at her speed, from her position by account (the land, a charted danger within two cables of her track, the depth by the chart where it shoals under ten fathoms or changes by a third, a sail in sight within two points of her head), nearest first, or *open water, 24 fathoms by the chart*; at anchor, aground or with no way on, nothing. The director's is the truth's: the player's ship's entry in `truth` carries `ahead` from her true place, head and speed (*by the truth*).

**The cost of thinking.** The station's line (section 21a) closes with the ship's time since the model's last reply: *You: the captain, on the quarterdeck, since 10:00; the deck yours; on your feet since 10:00; 30 minutes of the ship's time since your last reply.* The director's line says the same. Nothing before its first reply.

**The noise rules.** A line of a recurring kind (a standing order's trim waiting with "not hands enough", the lead's cast, the carpenter's report, the well sounded) whose words have not changed since the last line of its kind is **routine**, not notable, and wakes nobody standing by for a notable event; light airs take a hysteresis (they fall light under four knots held ten minutes, and settle two knots above it, within a point, held ten); and **the swing at the turn of the tide is said once a turn**: where no tidal stream runs (beyond every stream area) there is neither flood nor ebb and she rides head to wind, so a ship sheering across an area's edge at anchor no longer reads the flood outside and the ebb inside (the Horta night's sixty-six lines in an hour and a half).

**The director's forms reference, dry run and lookups.** The library's grammar topic has six parts (the order language, the readings, the standing dialect, the voice, the stand-by and the world orders); the sixth, **the world orders**: every form with what it does and examples the game's tests perform (`director.WORLD_ORDER_FORMS`; the station brief's examples and the starter briefs' are drawn from it). **`world_order(text, dry_run=true)`** says what an order would do, its doubt or its refusal, in the channel's own order (the budget, the rule of reach, the brief's limits, the form, the doubt), performing nothing, writing nothing and spending no act; it is a read, so a stand-by goes on through it at the MCP door. The doubt it shows is not a doubt on the record: entered, the order is doubted there, and entered again with its `[reason: ...]` it is performed. **The truth's lookups**, each a small read in place of the whole truth: `truth(ports="Brest")` (a port's places and people ashore, its prices and its stance; `"all"`), `truth(grounds="all")` (the fishing grounds, their fish by gear and season), `truth(systems=true)` (every weather system, seeded or appended, its centre and pressure, its track or drift, and the field at the ship: systems add), `truth(at="49 55 N 4 35 W")` (a point or a place: at sea or on the land, its depth by the chart, its stream, how far from her). And a library page, **`the world`**, says how the world behaves: how the systems add and grow, how a ship put on the sea is crewed and her company drawn, what each order logs and to whom, and the doubt's figures, every figure the code's own.

**Weather, the small part.** A system appended in play grows in from nothing at the order's tick, over an hour at the least or until its first point's time; a waypoint appended to a track that had ended runs from where the system stands, reached an hour on at the soonest; and a high is doubted as a low is (above the season's ceiling, or a strong one near her out of a glass that has not been rising). The summed field's seasonal bound and the climatology's drift onto Iberia are not mended here.

## 21c. The stations in action (package 70)

Spec M7 §8a and §12 "as built (package 70)"; the primer's chapter 22. What a station
reads of an action, and what it may do in one.

**The readings.** Every sample carries the action's rows beside the rest, and the deltas
carry them when they change by what they say: `guns` (cast loose or secured; loaded, run
out and primed; the side engaged and at whom; the charge, the aim, the firing's doctrine;
the guns dismounted), `damage` (spars carried away, lines parted, sails holed, shot holes
and where against the waterline, the helm), `bill` (the killed and wounded of the
complement, and the hands' temper), `magazine`, `enemy` (the mark in the lookout's words,
her range in cables by his estimate, 'struck'), `range`, `colours`, `quarter_bill`. The
`enemy` row is keyed by who she is and whether she has struck, the `range` by the whole
cable, so her bearing this minute does not re-send the row. The fall of shot and the hits
are notable lines (`action.fired`, `action.hit`), the casualties urgent ones with the named
people's own lines (`person.hurt`), and the bill's word when hands are robbed for sail work
(`quarters.robbed`: "Tacking ship at quarters: 67 hands taken from the bow chasers and the
guns, Nos. 10 to 13 and 15 to 17; the guns go on short-handed").

**The tripwires and the events.** A stand-by may wait for `a sail within <n> cables`
(judged by the lookout's estimate, never the truth) beside the earlier instruments, and for
the action's events by their words: `she opens fire`, `a warning shot`, `a shot strikes`,
`a man killed`, `a gun dismounted`, `a spar shot away`, `her colours come down`, `the enemy
strikes`, `the colours struck`, `at quarters`, `cleared for action`, `the guns cast loose`,
`the magazine empty`, `the lee ports shut`, `the lee ports opened`; the same words serve a
standing order's `at`. The two ports' words go by the log's line, said once a change of state
for a deck and side ("The lee lower-deck ports are shut, the sea at their sills."; "The lee
upper-deck ports are opened again, their sills clear of the sea."), the lee's alone (or a
port's on the centre line, or one shut while she is upright; a side opening as she comes
upright is said the lee's, as it was while she heeled): since the roll (package 75, L3) the
weather's ports can shut as well, by the roll less the heel, and their line ("The weather
...") answers neither word, standing in the log and in `the guns` (`ports shut`, by side).
A deck's side is shut from the first of its ports to shut until the last has opened, and a
port is opened again only once its sill stands six inches clear of the water's line and the
sea has kept from it a full minute (`ports.PORT_HOLD_S`, the hold), so that `the lee ports
opened` comes a minute at least after the sea last reached a sill, and a port the sea reaches
again within the minute starts its minute afresh. They are silent while the guns are secured:
the line is said at a port's shutting while a gun of that deck's side is cast loose, or at the
casting loose with the port shut already, and a side so said says its opening (package 75;
`combat/ports.py`; registered in `api/practice_readings.py` beside the guns' other lines).

**The cost of thinking against the cycle.** The station's line closes with the ship's time
since the model's last reply (package 58a). Against the cycle's figures (truth 7-135: a
frigate's 18-pounder every 104 s with her full company, a cutter's carronade every minute
or so) a reply that costs a minute of the ship's time costs a broadside; a station in action
should stand by on the action's events and keep its replies short, since the samples' deltas
carry only the rows that changed. The measure: a frigate's broadside is 104 s of the ship's
time; at the owner's pace of sixty the model has under two seconds of its own clock between
broadsides, and a stand-by on `a shot strikes` or `her colours come down` costs it nothing.

**The orders.** The captain's station has the gun deck (object `gunnery`): the standing
intentions (`engage her to starboard`, `load with chain`, `aim at her rigging`, `fire as
they bear`, `fire by divisions`, `hold your fire`, `fire on the up roll`, `run out the
guns`, `guns before sail`) and the one-shot orders (`fire`, `fire the larboard broadside`,
`fire No. 3 gun`, `fire the bow chaser`, `fire a shot across her bows`, `cease firing`,
`strike the colours`, never refused), and the quarters' (`beat to quarters`, `clear for
action`, `cast loose the guns`, `secure the guns`). The officer of the watch reads them all
and gives none: the guns are the captain's to give, and his refusal says so. The boarders
are refused in words as 73's.

**The director.** His truth shows every ship's guns, damage and butcher's bill and a sail's
colours struck. His hand reaches the action's state by the table's plausible causes
(`data/director/aboard.yaml`): `aboard: No. 3 starboard gun found dismounted` (plausible
under fire within ten minutes, else doubted) and `aboard: the cartridges found damp` (a
quarter struck off the gunner's count; plausible with water in the well); `ship "Renard":
order fire the starboard broadside` gives a crewed captain any order of the gun deck as
his own; `say as the gunner` and `say as the captain of No. 3 gun` speak for the gunner
and for the senior hand the quarter bill has at the gun. A station holder hurt is 73's;
this package writes the hit to his person's line and nothing more.

## 21d. Colours, signals and the hail at the stations (package 71)

Spec M7 §1 to §6 "as built (package 71)"; `docs/design/Design-Signals.md`; the primer's
chapter 23. What a station reads of the colours, the signals and the hail, and what it may
do with them.

**The readings.** `colours` (the ship's own: "British colours, the red ensign"; "false:
French colours, the tricolour"; "none"; "struck"; the ensign union down), `signals` (the
hoists flying with who answered them, and the signals seen and read this glass with their
meanings where the book is ours), `private_signal` (this month's challenge and reply, or
"none aboard", and the last stranger's answer), `lights`. The `colours` row rides in a
sample while it is not plainly the ship's own, as the action's rows ride while something is
afoot. The papers "the private signals" and "the signal book" are in the library by handle
(`library(topic='papers', section='the signal book')`: every day signal by number with its
meaning, the night and fog signals, the convoy's instructions).

**The lines.** A sail's colours made out and shifted (`lookout.made_out`, `colours.changed`:
"The brig hoists her colours: French colours, the tricolour"); a signal seen and read
(`signal.seen` routine, `signal.read` notable: "The brig-sloop of war's signal is No. 54,
tack in succession"; "a signal we cannot read: not of our book"); the private signal made,
answered and judged (`signal.private`, `signal.private_reply`, `signal.private_judged`,
urgent when it makes an enemy or holds a man of war in doubt: "The cutter answers the private
signal wrong: a stranger under false colours, an enemy"; package 136: "... held in doubt until
she answers it or our hail", and the clearing lines that may follow it); a challenge made to
us in our own service's form, our reply due (`signal.private_due`, urgent, waking a sleeper,
and no call after it for a station at the captain's place: "The private signal is made to us:
our reply is due by 10:07; ..."); a hail heard (`hail.heard`, urgent: "The frigate, within
hail, hails us: 'What ship is that?'", carried under `heard` in the station's next sample as
the deck's conversation is; at a hail of doubt the captain is sent for (`report.called`, waking
him asleep, wherever he is aboard: "Mr Pearce sends for the captain: ...", or "The captain is
sent for: ..." where a station keeps the officer's watch), and under her own colours, or none,
her officer of the watch answers it at once ("Mr Rees answers the hail: 'His Majesty's ship
Amazon. ...'"), whoever commands her; under colours not her own the hail adds that an answer is
wanted, by when, and what silence ends in, and only her captain gives one) and answered
(`hail.answered`); a light seen at night and a bell or a gun heard in fog (`lookout.sighting`);
a sail making ready to fight (package 136: her drum heard within a mile, `lookout.drum`; her
guns run out, `lookout.guns_out`, urgent; her standing towards us, `lookout.towards`: "The
frigate on the starboard quarter runs out her guns."); a shot under false colours
(`action.false_colours`, urgent). The events for `at` and a stand-by: `her colours change`, `she hoists her colours`,
`she hauls down her colours`, `a signal made`, `a signal seen`, `a signal read`, `a signal
answered`, `the private signal made`, `the private signal made to us` (or `challenged`;
package 136), `the private signal answered`, `the private signal right`, `the private signal
wrong`, `hailed` (a hail to this ship), `a hail` or `a sail spoken` (any hail: made from this
ship, heard on her deck, or heard across the water between two others), `a hail answered`, `a
light seen`, `a gun heard`. A stand-by takes a hail in any natural words (`a ship hails`, `we are
hailed`, `when the captain hails a ship`) and its answer says what it listens for: *Standing by
until a hail (any hail: made from this ship, or heard on her deck)*. A station's own hail does not
end its own stand-by. For a standing order `at a hail` is a hail to the ship: her own fires none of
hers, and a hail between two other ships is not heard by her.

**The orders** (object `signals`, by their words): `hoist the colours`, `hoist French
colours` / `hoist false colours`, `haul down the colours`, `hoist the ensign union down`,
`show the private signal`, `answer the private signal`, `make the signal to chase` /
`make the signal: enemy in sight bearing NW` / `make the signal No. 16`, `make the
telegraphic signal: <the words>`, `answer the signal`, `repeat the signal`, `haul down the
signal`, `hoist the lights` / `hoist the top lights` / `show no lights`, `keep the fog
signals` / `cease the fog signals`, `hail her` / `hail the brig: <words>` / `say to the
Nancy: <words>`. They are the captain's; the officer of the watch reads them and gives
none but by his grant. A model at a flagship gives a signal by the order (§34's
equal-reach rule), and reads the answers in `signals`; a model at the hailed ship's
captain answers a hail with `say to the frigate: ...`, and nothing answers for him by table
while his seat is live.

**The director.** `ship "Harpy": order hoist false colours`, `... order make the signal to
tack in succession`, `... order hail her` are her own grammar through his hand on a far or
a crewed body; `ship "Nancy": under the orders of the ship` (or another ship, or nobody)
names whose signals command her; his truth shows every ship's colours as shown beside her
true nation (`colours_shown`), her hoists flying (`signals`), her lights and whose orders she
is under; a brief's `limits: {false_colours: false}` refuses his ships the ruse, said in the
brief's limits. `say as the captain of the Nancy: "From Guernsey, sir."` (or `the Nancy's
captain`) speaks for a captain nobody holds, near or far, while she lies within hail: his words
are a hail on the deck of the ship that hailed her last within the glass, or of the player's
where none has (*A merchant brig, within hail, hails us: 'From Guernsey, sir.'*). An answer to a
hail costs none of the day's acts; a further word is an act. A captain a model or the player
holds is refused him, by the rule of reach. A captain the game holds who is out of his ship speaks
from where he stands: aboard the ship he is visiting, on her deck and not by his own ship's trumpet.

**Who answers a hail, and who is told (carried fault 320).** A ship nobody holds answers by her
book. Where a model or the player holds her captain, the answer is his while he is awake on her
deck, and nobody speaks for him; so it is for a held officer of the watch awake there. With none of
them on deck awake (asleep, below, ashore, aboard another ship) her officer of the watch answers at
once with her name and no more, as he does a hail of doubt (*Mr Pearce answers the hail: 'His
Majesty's ship Amazon. And what ship is that?'*): neither voyage nor cargo, and no sail moved for
it; her captain is called as for any urgent line, and `say to her: ...` says the rest. Under
colours not her own nobody answers but her captain. A hail that nobody has answered in five minutes
is said so on the log of the ship that made it (`hail.unanswered`, notable: *A frigate makes no
answer to our hail.*), once in the five minutes for one ship, and ends a stand-by for `a hail
answered`, `a hail` or `hailed` (*no answer to a hail*); a standing order's `at a hail answered`
waits on. A King's ship or a cruiser that hails you as she comes within hail is a hail as any
other: `hail.heard`, urgent, after the sail's own line, and answered as above. Her rules captain
makes it: a ship whose captain a model holds makes no hail he did not give.

**A hail and the director (carried fault 346).** A hail to a ship nobody holds is told to the
director as a word, *a hail to the Nancy, whose captain nobody holds*, and wakes it whatever it
stands by for, or joins a word that waits already; her book has answered, and it may say more. So
that one talkative captain does not spend its day, a further hail of his to the same ship within
ten minutes of the one that woke it is only `heard`, and is before the director at its next
waking, in the order they were made, each with its time. A hail that ends a stand-by is marked,
alone in its turn or not (*This hail woke you.*). One that answers words the director gave for her
wakes it, one from the player's own ship always does, and so does any while it stands by for
hails. A hail to a ship somebody holds, and the words two far captains exchange as they meet, are
told only to a director that stands by for hails; and to it *hailed* is any hail, for it is never
hailed itself. **A ship is held** while a live station sits at her captain's: one let go, or
paused, leaves her book to answer.

**The hail as fixed (package 86's fold-in of the owner's fix of 2026-10-27).** A rules
captain's hail of the player's ship with nobody's rules captain commanding her (the player
or a model at her captain's station) waits for `say to her`, where the table had answered
it; a crewed ship whose captain stands aside or holds by the director's hand is answered by
the table. The table's heave-to is obeyed, run from or declined only when the hail demands
it (`heave to, I am sending a boat`); a question moves no sail.

**As built out (package 76).** A station's reading changes in four places. The lookout's
line that makes out a sail's colours adds what she wears beyond her ensign ("British colours,
the red ensign; she wears a pendant at the main: a man-of-war"; "a broad pendant at the main:
a commodore"; in action "her ensign at the peak and another at the main" and the jack), and
the `strangers` reading's words carry the same; a merchantman's ensign alone adds nothing.
The ship's own flags are set by her role and her occasion and changed by `hoist the broad
pendant`, `hoist a second ensign at the main`, `hoist the jack` (`flags.changed`, "A
commodore's broad pendant hoisted at the main"). The private signal may be made in another
nation's form where the ship holds that table (`make the Spanish private signal`, `make the
private signals in succession`; refused in words naming the tables held), and its verdict
names the form ("The frigate answers the Danish private signal rightly: a Danish ship"; "...
makes no answer to the private signals, British, Spanish and Portuguese in succession: a man
of war under false colours, an enemy"). And the books are each nation's own: a Spanish
signal is two flags read as a cell whatever its number ("two flags at the main"), an American
a flag a figure, and every nation's but the reader's is "a signal we cannot read: not of our
book".

## 21e. The squadron, the convoy and the station (package 72)

Spec M7 §21 to §23 "as built (package 72)"; `docs/design/Design-Squadrons.md`; the primer's
chapter 24. What a station reads of the set its ship commands or belongs to, and what it may
do with it. The set is a genuine object of the world (`world.squadrons`): its members in
their order, its formation and interval, its pace the slowest ship's, its commander's book;
the station never sees another set as an object, only its ships and signals, as a captain did.

**The readings.** `squadron` (the set: its name and kind, the commander, the members in
their order with each one's state and whether she straggles, the formation, the pace, the
goal, the prizes, the divisions detached), `convoy` (the same words for a convoy), `order_of_sailing`
(the formation's slots by name: the columns and the intervals), `station` (each ship
against her station with the distance in cables and whether she is in it; for a member, her
own station under the flag with the flag's bearing and distance as the lookout gives it). A
ship in no set reads "The ship is in no squadron" and nothing more. The rows ride in a
sample while something is afoot (a straggler, a ship out of station, an enemy closing the
convoy), as the action's rows ride.

**The lines.** `squadron.straggler` ("The Friendship is a straggler: a mile and a half out
of her station in the Falmouth trade"), `sail.out_of_station` and `sail.in_station` (the near
body's own, routine for the far), `squadron.in_station` (a straggler regaining it),
`squadron.lost` (a ship lost to the convoy beyond the set's distance), `squadron.cut_out` (a
merchantman taken from under the convoy, urgent), `squadron.parted` (a ship parting
company), the commodore's signal (his book's or his own, `signal.made` on his locker and `signal.read`
at every station that holds the book, marked as the commander's), `squadron.detached` and
`squadron.recalled` (a division in chase and back), `regime.sortie` (a ship in ordinary
slipping out). The events for `at` and a stand-by: `a straggler`, `in station`, `out of
station`, `a ship lost to the convoy`, `a ship cut out`, `a ship parts company`, `the
commodore makes a signal`, `a division detached`, `a division recalled`.

**The orders** (object `navigation`, held): `keep station` / `keep your station` (the station
the set gives her), `keep station two cables astern of the Harpy` / `on the larboard beam of
the flagship` / `a cable to windward of the Harpy` (a station of her own naming), worked
every two minutes by the `in company` book of every role and by the player's own word; the
order reads the lookout's bearing and distance of the flag and the set's course, steers for
a point ahead of her station along the flag's course, makes sail astern of it and shortens a
step a glass ahead of it (`freesail/orders/station.py`). The set itself is commanded by the
signals of §21d (`make the signal: the convoy to close round the commodore`, `make the
signal to tack in succession`, `... to chase`, `... discontinue the chase`), which the set
performs: in succession by the wake (each ship at the point where the ship ahead put about;
71's three minutes stand outside a set). A model at the flagship commands so, and the
commander's book (`data/squadrons/*.yaml`) says nothing while his seat is live; with no model
seated the rules captain reads the book. The intent `blockade <port>` keeps the port's
blockade station (`data/ports/<port>.yaml`, `blockade_station`) under the blockade's book.

**The director.** `squadron: "the inshore squadron" of Britain under the Medusa with the
Nimble, keep the station off the Deadman within 8 miles` (a set made whole, its commander's
intent the goal), `squadron "the Channel squadron": join the Harpy` / `detach the Nimble and
the Sparrow in chase` / `recall the division` / `form line abreast` / `the interval three
cables` / `the signal <words>` (the set's own changes and its signals through the commander's
hand), `convoy: six merchant brigs of Britain from Falmouth to the Start under a brig-sloop`
(a convoy drawn whole by the business's tables), `ship "X": in ordinary at Brest` and `ship
"X": commissioned for <intent>` (the regime's two states, the commission after the regime's
delay); the scenario's `squadrons:` and a ship's `squadron:` key the same forms at rest. His
truth shows every ship's set and her regime (`squadron`, `regime` on the row) and the sets
whole (`squadrons`). A world order is never shown as sent to a station. The channels
`squadron` and `convoy` carry the lines to the stations that read them.

**Package 86's fold-in (the owner's fixes of 2026-10-26 and 27).** A captain seated on
another ship may `keep station two cables astern of the Amazon` (the player's ship by her
name) or `... of the frigate` (the nearest sail of that kind in sight, read from what she is
made out to be: 'brig' a merchant brig, 'sloop' a brig-sloop); a kind with no sail of it in
sight is refused in words. **A free intent:** the director's `ship "X": intent <words>` takes
words no form reads as her free intent, said with the warning ("a free intent: the
rules-based captain will not follow it, and lies her to where she is until a model or the
player takes her captain's station") and why; a scenario ship's `free_intent:` takes any
words so. A model seated as her captain is told it as the goal he is given; with nobody at
her captain's station her rules-based captain lies her to, keeping her service's role and
doctrine. PROVISIONAL in form: 82 and 84 rework the free intent, the hail's rule and the
station's name with the person aboard another ship.

## 21f. Water, damage, the wounded and the fight on deck at the stations (package 73)

Spec M7 §11, §11a, §13 to §17 "as built (package 73)"; `docs/design/Design-WaterAndHealth.md`;
the primer's chapter 25. What a station reads and may do of the water in the ship, the damage
control, the surgeon's work and the fight on deck; and what happens to the person a station
holds when he is hit.

**The readings.** `the well` (the carpenter's feet with the tail: rising, the pumps gaining or
losing), `the water` (the tons, the sources by name and their rates), `the leaks`, `the pumps`
(manned or not, by whom, the rate, when spelled), `the hatches`; `the damage` now names
everything (the lines parted, running and standing, with the order that mends each; the sprung
spars; the jury masts; the holed sails; the shot holes by place and plugged; the well), and
`the parted lines`; `the sick list` (by name with each man's hurt, the men at light duty, the
dead to be buried), `the wounded` (each wound, light or dangerous, how many wait), `the
surgeon` (borne or not, in the cockpit or the sick berth, at work or idle, his mates), `the
bill` (the states: killed, wounded with the dangerous apart, hurt and at light duty, sick);
`the marines` (the detachment fit of its number, its officer and kit, where it stands and its
fire), `the small arms` (in the chests or served out, the small-arms men), `the boarders` (the
bill's count with their arms, whom she is grappled to, the fight by rounds and losses, the gun
crews up to repel). The needs' line of a sample carries the person's own state first: `wounded
(a splinter in the hand)`, `hurt and at light duty`, `below with the surgeon`, `dead`.

**The lines and the events.** `well.rising` ("The carpenter reports a foot of water in the
well, and gaining"), `pumps.manned`, `pumps.spelled`, `pumps.gaining`, `pumps.losing`,
`pumps.sucked`, `pumps.secured`, `ship.settling`, `ship.foundered` (urgent; a crewed vessel
sunk is `action.enemy_sunk` in the parent), `hatches.battened`, `leak.stopped`, `hole.plugged`;
`health.sick` (the surgeon's report at eight), `health.died`, `health.invalided`,
`health.returned`, `crew.buried`, `health.morning_report` (routine), `action.bill` (the
butcher's bill ten minutes after the last shot), `person.hurt`, `person.collapsed`,
`person.killed`, `ship.command_passes`; `action.musketry` (the firer's minute), `ship.grappled`,
`ship.cast_off`, `action.boarders`, `action.boarded`, `action.boarding` (a round), `action.carried`,
`action.repulsed`, `action.repel`. The events for `at` and a stand-by: `the well rising`, `the
pumps gaining`, `the pumps losing`, `the pumps suck`, `the leak stopped`, `a hole plugged`,
`settling`, `she founders`, `the hatches battened`, `a man taken ill`, `a man dead`, `the
burial`, `the morning report`, `the butcher's bill`, `a man collapsed`, `an officer killed`,
`the command passes`, `musketry`, `grappled`, `the boarders away`, `the fight on deck`, `the
deck carried`, `the boarders repulsed`.

**The orders** (object `damage`, the deck's): `man the pumps`, `spell the pumps`, `secure the
pumps`, `batten down the hatches`, `open the hatches`, `plug the shot holes`, `stop the leak`,
`fother a sail`, `rig preventer braces`, `rig preventer backstays`, `sling the yards`, `set up
the rigging` (or `set up the larboard main shrouds`), `reeve new lines`, `fish the fore
topmast`, `rig a jury mast`, `cut away the mainmast`, `bury the dead`; (object `fight`):
`marines, fire by volley` / `fire at will` / `hold your fire`, `marines to the tops` / `to the
gangways`, `serve out the small arms`, `small arms, fire at will` / `hold your fire`, `lay her
aboard`, `grapple her`, `cast off the grapnels`, `boarders away`, `repel boarders` (the hail's
comma is the drill's); (object `needs`, the person's own): `go below to the surgeon`. Every
repair is an evolution of the runner's (hands and time, the fighting book's priority); the
pumps a standing work of the hands' pool; the marines' fire a standing intention within
musket shot of a near deck; the grapple an evolution within thirty metres.

**The holder hit (§16a, at parity).** The person a station holds is hit as the men at his part
are. The station is told in an urgent line of its own with the roads: a light wound, "You are
hit: a splinter in the hand. You can keep the deck (your orders go and your words carry, and you
tire the faster), or go below to the surgeon to have it dressed ('go below to the surgeon') and
come on deck again"; a grave one, "... you will collapse within the half hour if the wound is
not dressed". On deck he is not in the surgeon's queue; a light wound is dressed where he
stands after an hour (a mate sent up where one is borne). `go below to the surgeon` gives the
deck (the rules captain carries on by the bill, the officer's deck returns to the captain) and
puts him in the cockpit and the queue; dressed, he is told and may `go on deck`. A grave
wound kept on deck collapses him at the half hour: the harness's **carried-below stand-by**
(`StandBy("carried below to the surgeon, until your wound is dressed")`), which no event, bell
or urgent line ends until the surgeon has dressed him; dressed, a grave wound keeps him under
the surgeon's hands until the judgement at a day, and the station ends with that judgement:
dead, `agent.stopped` "stood down by the world: killed: ..."; an invalid, "stood down by the
world: invalided: ...". A holder killed outright is stood down the same way, the model told
"You are killed: a round shot. Your person is dead and the station ends with him; the deck
passes by the bill", the journal written, the station released and saved. The player at the
prompt as the captain is told the same words through the needs' listeners and loses his
person; the command passes by the wardroom's order (`ship.command_passes`, the people's
captain thereafter), and the scenario goes on under whoever commands. The needs' ends are the
same keeper's: thirst collapses a stationed person at three days (carried below, water and
food bring him round) and kills at four; hunger at a week and three.

**The director.** `aboard: a man taken ill`, `aboard: the fever in the ship`, `aboard: the
first lieutenant is hurt` (or `Mr Pearce is hurt`, `... is badly hurt`), `aboard: the surgeon
taken ill`, each doubted without its cause (two days out for the fevers, a week for the fever in
the ship, a seaway for a fall) and performed with one; `aboard: a seam found working` is a leak
of two tons an hour the keeper runs; `the leak stopped` and `the well pumped out` act through
the keeper and are doubted while the ship's own carpenter and pumps could do it. His truth shows
every ship's well, pumps and muster states. A world order is never shown as sent to a station.
## 21g. Practice at the great guns, and powder and shot taken in (between packages 72 and 73; folded in by package 86)

Spec M7 §8 "as built (practice and resupply)"; `docs/design/Build-PracticeAndResupply.md`;
the tuning notes' section of the same name; the primer's chapters 14 ("Powder and shot") and
22 ("Practice at the great guns"). Built locally between packages 72 and 73 and folded in by package 86 after 73.
What a station reads of the magazine, the gunner's filling, the hoy and practice, and what
it may do with them.

**The readings.** `practice` ("the practice", "the exercise", "the gun drill"; a state):
each gun's rounds in dumb show and live and the pace by kind, the mean and the best from
sponge to point (a swivel's from its cartridge); the falls of shot at the mark by cables,
"struck" at the cask and "on the mark" at the notional mark; the mark, the cask with its
bearing and range by the lookout's estimate and whether it is in sight, or the notional
mark at its stated range; and for a King's ship of Britain the month's live rounds against
the allowance for exercise; "none" when there has been none. It rides a sample only while
she is exercising, a mark is engaged or a cask is in the water. `magazine` now gives the
gunner's count by gun kind ("Filled cartridges: 300 of 330 for the 12-pounder carronades;
the gunner filling for the 12-pounder carronades."), saying when he is not filling and why
("the gunner not filling for the 12-pounder carronades by night", "while the hoy is
alongside", ", the colours struck", ", no man of the powder to spare", "the filling stopped
by order"), the powder below against the barrels established ("Powder below: 1 barrel and
70 pounds, of 2 barrels established."), the shot by calibre and the rounds fired; it rides
in port while she wants powder or shot. `guns` says "exercising the starboard battery in
dumb show" while she is; `stores` says "the galley fire out while the powder comes aboard"
while it is out (and the paper "the purser's books" the meals served cold); `port` says the
hoy coming off, with the hour it will be alongside, and alongside with the powder coming
aboard; `range` gives a notional mark's stated range exactly. `what is in sight` names the
cask "the mark" beside a sail; the lookout never hails it. The paper "the gunner's account"
(`library(topic='papers', section="the gunner's account")`) is the magazine's count with
the receipts and the practice beyond the allowance, kept by the boatswain where there is no
gunner.

**The lines.** The gunner's: `guns.filling` (notable, once an outage: "No more filled
cartridges for the 12-pounder carronades: the gunner is filling, and the guns wait on
him."), `guns.filled` (routine, out of quarters, after a receipt or `fill cartridges`: "The
gunner has the cartridges filled to the allowance: 330 for the 12-pounder carronades; 1
barrel and 70 pounds below."), `guns.powder_out` (notable, when his filling leaves too
little below: "The gunner reports all the powder filled: no loose powder below, and 40
cartridges short of the allowance."), and package 70's `guns.magazine_empty`, said again
once powder has come aboard. The hoy's: `ordnance.alongside` (notable: "The Ordnance's hoy
is alongside with the powder: the galley fire is put out, no light allowed but in the light
room, and no man to smoke (the Regulations, the Gunner, Art. V)."), `ordnance.stowed`
(notable: the powder struck down and stowed, the magazine secured and the keys to the
captain, the galley fire lit again, and at the Ordnance's the gunner's shilling for each
empty barrel), `ordnance.missed` (notable: the hoy gone back, finding her gone from the
road, the purse short, or she weighed before it was struck down), and the gunner's account
written (`paper.written`). Practice's: `practice.mark_over` (notable: "The mark is over the
side from the starboard quarter, an empty cask with a flag on a staff."),
`practice.mark_struck` (notable: "The mark struck by No. 16 starboard gun at two cables and
knocked to staves; the guns hold their fire for want of a mark."), `practice.mark_lost`
(routine: "The mark is lost astern, three miles off.", or given up at a new heave),
`practice.mark_sight` (routine, each change of the masthead's sight once: "The mark is lost
to sight in the haze."; "The mark is made out again, bearing ..."), `practice.exercise`
(routine, each minute of the dumb show: "Exercising the starboard battery in dumb show:
eleven rounds in the minute, the starboard bow chaser the quickest, fifty-six seconds from
sponge to point."), `practice.beyond_allowance` (notable, once a month). A minute's fall of
shot at a mark says "struck the mark" or "on the mark", and a shotted gun with no mark
sends "the shot into the sea". Nothing of practice is an action's: no recognition, no
outlaw, no morale.

**The events** for `at` and a stand-by: `the gunner filling` (`guns.filling`), `the
cartridges filled` (`guns.filled`), `the powder all filled` (`guns.powder_out`), `the hoy
alongside` (`ordnance.alongside`), `the powder stowed` (`ordnance.stowed`), `the hoy turned
back` (`ordnance.missed`), `the mark over the side` (`practice.mark_over`), `the mark
struck` (`practice.mark_struck`), `the mark lost` (`practice.mark_lost`), `the mark lost to
sight` and `the mark in sight again` (`practice.mark_sight`, by its `seen`), `the exercise`
(`practice.exercise`, the dumb show's line each minute), `beyond the allowance`
(`practice.beyond_allowance`).

**The orders.** The gun deck's (object `gunnery`, the captain's as the rest of it; `heave a
cask overboard`, `fill cartridges` and `cease filling` in or out of quarters, the rest at
quarters): `heave a cask overboard` (from the lee quarter, or `from the starboard quarter`;
refused by night and with no chart, where a notional mark serves), `engage the cask to
starboard` (and "the mark", "the target", which mean the cask only while one is in the
water), `engage a mark four cables on the starboard beam` (a notional mark at the bow, the
beam or the quarter where a gun of hers bears, from a cable to the longest random shot of
the guns that bear there; refused in words where none bears, as on the frigate's bow and
quarter), `exercise the guns` (`the starboard battery`, `both batteries`; dumb show, the
guns served without powder and nothing fired but a gun by name, which is served live and
fires; it may be given at quarters before the guns are cast loose, so that every cycle
starts empty), `cease exercising` (the exercise ends too with an `engage`, `secure the
guns`, the strike, and when the hands are piped down from quarters), `fill cartridges` (the
gunner to fill and to report the cartridges filled to the allowance) and `cease filling`.
`fire` at the word is refused while the battery exercises. The port's: `take in powder and
shot` (`take in powder`, `take in shot`, `take in two barrels of powder`, `take in 20
cartridges for the carronades`, `take in 100 round shot for the 12-pounders`, `buy powder`,
`demand powder and shot`, and the rest of its synonyms), issued free and vouched by the
Ordnance at Plymouth (in the Sound or Cawsand Bay) and Gibraltar to a King's ship of
Britain, bought of the merchants elsewhere, paid when the hoy comes alongside and given back
if she weighs before it is struck down; a King's ship of Britain buys of them only `of
necessity` (`buy powder of necessity`), the line keeping the captain's word.

**The director.** `aboard: the cartridges found damp` (a quarter of every kind's filled
cartridges struck off the gunner's count, the barrels below left alone) makes the magazine
short for the gunner to fill.

## 21h. The place's knowledge: what a station's person perceives where he stands (package 65)

The dispatches test found a captain who had the ship's heading, her sails and the frigate's bearing from Plymouth market, and a station that felt like a fixed seat with a view (spec M7b §14, "Brought back and forward"). Package 65 makes a place carry what can be perceived from it, and the harness keeps the rule, not the model (`freesail/world/knowledge.py`; `docs/design/Design-PlaceKnowledge.md` holds the design, the lead's rulings and a postscript a step).

**Your sample carries what your person's place allows.** On deck, the deck's readings and the deck's lines, as every sample did before. Aloft, the horizon's rows and the heading, no instrument, and the deck's words only by hail or addressed to you. In the cabin, the glass and its tendency, the heading by the tell-tale compass over the cot, the chart's and the reckoning's rows, the purser's books, the port, the health rows; of the deck's lines the sounds alone (*Sail handled overhead.*, the hands at the braces; an evolution's lines as written) and the reports made to you; nothing of the speed, the sails, the horizon or the helm until told or until you come up. In the gunroom the slate's and the chart's rows and no heading. In a room below (the hold, the sail room, the magazine, the cockpit) the room's own. Asleep, nothing until you are woken (the call, all hands, a gun, a hit, the ship striking, a spar gone, a word to you), and not by the bell. Ashore, nothing of the ship: the date and the daylight, the war and the news, the port and its places, the weather over the port, your own `where am I` and `how am I`; the ship reaches you by the boat's report at the quay and by a letter. In the boat away, the boat's own rows, the ship a sail in sight and a hail across the water. The sounds and the motion of a wooden ship reach every man awake aboard wherever he is: the bell, the pipes, the drum, a gun, the ship striking or taking the ground, a spar carried away, the pumps. The sample's one line says where the rest is to be had (*Not to be had in the cabin: the true wind, the apparent wind, the speed and 14 more (to be had on deck); the depth (the lead is cast on deck).*), the `readings` tool lists them under `not_here`, and a reading asked where it is not to be had is answered with where (*The depth: the lead is cast on deck; you are in the cabin.*). The handover fold keeps the place; a station reseated after a hull's sleep and wake reads by its person's place throughout. Your brief says the rule in a sentence. `knowledge: all` in the scenario turns it off for everyone; the director sees everything always, every hull.

**Your reply's prose is your own note** (decision 60): what you write outside a tool is written in your journal under your mark and heard by nobody aboard; a thing is heard only when said (`say`, `tell`, `ask`, `answer`). Prose alone where an answer was owed counts with the empty replies, the notice naming the tools.

**The duty to report, the call and the command** (decision 63). When the captain is below the rules' officer of the watch sends down to him each reportable line of the deck a minute after it (a sail sighted or made out, land ahead, a sail closing, the wind's shift, a signal seen or read, a hail, the pilot's word, the boat alongside or away): *Mr Pearce sent down to the captain, in the cabin: a sail sighted, two points on the larboard bow.*, a notable line for him alone. A danger (her sails lifting or aback, the ship standing into danger), an urgent line of the deck's business and, by night, every reportable line call him instead (*Mr Pearce sends for the captain: ...*), once for a thing until he comes on deck or an hour passes; the call wakes a sleeping captain where the bell and a notable line do not. A model at the officer's station has the duty itself: its brief says so when the captain goes below, and `call the captain` (`: <why>`) is its order, refused from the captain's own station and when he is on deck. A sleeping stand-by (`stand by, asleep below until called`) is woken by the call, by all hands, a gun, a hit, the ship striking, a spar gone and a word to it, and by nothing else of the deck's. When the captain is ashore, in the boat, aboard another ship, wounded or sick below or a captive, the command devolves on the held officer of the watch's station first, else the senior rules' person (*the officer of the watch, in command*; `ship.command_devolved`, a notice to the station, every order of its station's judged `By the officer of the watch, in command: ...`), and comes back when the captain is available again and has given an order (`ship.command_resumed`). A told order is the captain's word: an order the captain told the station (`tell the officer of the watch set the royals`) passes the deck's gate, *By the officer of the watch, at the captain's word: ...*. The boat's coxswain reports to a captain ashore when she comes to the quay: her state, whose the deck is, all well or the last urgent line.

**The ship's own things are read where they are kept.** The library serves the player's reference (the primer, the catalogue, the grammar, `the ship`, `tools`, `the world`) from anywhere, and the ship's own where it is kept: each paper in its place, its keeper carrying it while he is at it (*The manifest is kept in the hold, with the purser; go to the hold to read it (or ask the purser).*), the listing saying which are to be had where you stand and where the rest are, `section='all'` the papers here and the rest named, `find` what is here and what it left out; the book of standing orders and the books drafted on the quarterdeck and in the cabin (*...; you are in the hold: come on deck to read it*). `read_log` reads the log board on the quarterdeck and the log books in the cabin and the gunroom, elsewhere says where (ashore: *The ship's log is aboard her.*); `chart` is read in the cabin, the gunroom and at the binnacle on deck; `ship_view` from the deck, aloft and the boat (*She is seen from the deck or the boat; you are in the cabin: come on deck to see her.*). Every refusal is a page with the walk in it, and a book like any page, so you read it again by its stub's call after the walk.

**Work is done in its place.** The master's noon sight is taken on the quarterdeck and his day's work done in the gunroom, by the rules' master and by a model at his station alike: occupied there, the model's sample is the gunroom's, the deck reaching him by what is felt, and he comes on deck when the work is done (`People.occupy` takes the room and keeps it). The captain's writing is done in the cabin: `draft a book` from the deck takes him below first (*The captain went below to his cabin; the deck is the officer of the watch's.*) and occupies him writing for five minutes, the deck's orders refused meanwhile; he stays until he comes on deck, and his writing is his own to leave by his own move. An officer drafting at his station writes where he stands.

**The player at the prompt** (decision 59) is one person (decision 62) and reads as you do: the console's and the browser's play log carry what reaches him where he stands, the browser's readouts grey what is not to be had there and say where it is, and the prompt follows his body into the boat and aboard another ship; the owner's eye (the director's seat, `follow` of a hull he holds no person in, `knowledge: all`) sees everything. A driver's word never shadows an order of the game (`hold` alone is the clock's, `hold water` the ship's).

**The drill's walk** is built behind `consent.DRILL_WALK`, off until package 55 re-briefs: with it on, the fitness drill after a yes gains a walk after its three things (go below, eat or drink there, read one of the ship's papers where it is kept, come on deck), seven things in eight replies, the walk's orders alone, and the record says *passed, with the walk*.

**What moved, and what did not.** No pinned passage's digest moved for the rule itself: the filter reads and writes nothing. The reports and the calls are new lines where the captain is below when a reportable line falls (the merchant passage's master at his day's work: seven lines more, pinned old beside new), and the writing in the cabin writes `captain.below` before a book drafted from the deck; a passage with a captain below, reported to, called and writing replays by both roads to the same digests (truth 7-378). The filter's cost is within the noise of the pace (truth 7-386; the tuning notes, package 65).

## 21i. Prizes, prisoners, the captive and the far fight at the stations (package 74)

Spec M7 §11a, §18 to §20 and §29; the design in `docs/design/Design-Prizes.md`, with a postscript a step, and the primer's chapter 27 in the player's words.

**A prize is a hull of the one world.** When a ship struck within a boat's pull is taken possession of (`take possession of her`), a prize master out of the wardroom and a prize crew out of the muster go aboard her, her people are confined below as prisoners, and she sails for the nearest port open to her captor in his company or parting by his doctrine. A model seated as her captain afterwards is the prize master's station: the ship words say whose she was, the readings `the prize crew`, `the prisoners` and `the prize` are hers, and her doctrine fights nobody and hauls off from everyone. The prisoners may rise when the prize crew is thin and tired and nobody of the captor's is near; a cruiser of her own nation coming up retakes her; the court sits on her where she is brought in, and the prize money is paid into the captor's purse by the eighths with the purse's line saying so, shared among every ship in sight at the strike. `the prize money` reads the account.

**A captive's station is a visitor's.** When the player's ship strikes, his station is stood down and his prompt follows him aboard the captor as a prisoner: his sample is the cabin's (65's filter at his place), his orders of any deck are refused in words that name his state, and he may speak (`say to the captain: I give my parole`), read what his place allows, keep his journal and stand by. The captor's captain asks his parole in his own nation's words a minute after the taking (asked again after a glass, given by rule after a watch); given, the cabin, the gunroom and the quarterdeck by day are his and his sword is returned; refused, the gunroom and a sentry. `all_agents` names such a station "Captain Bowen, a prisoner aboard the Renard, of the Amazon". The prisoners are landed at the port to the agent for prisoners; a cartel under a flag of truce or an exchange brings him home. A model seated at the captor's captain is refused until the consent brief is revised (§29; `docs/design/ConsentRevision-AdversarialSeats.md`): the rules captain and the director's voice serve meanwhile.

**The court martial is the director's proceeding.** Sat by `court: sits on <person> for the loss of the <ship> at <port>` at a place of the port made for it, the accused before it; its questions in the president's mouth (`say as the president of the court: "..."`), the accused's answers his own (`say to the court: ...`, heard at the place), the log of the action read by the judge advocate (`court: read the log of the action`), the verdict by `court: the verdict on <person>: <verdict>`, a world order journaled as every form is; the play log carries the sentence read and never the order. His record keeps it (`the record`), and `command: a new command for <person>: the <description> "<name>" at <port>` writes a scenario under the saves with his name, his followers and a copy of the record in his keeping (a thing with words, read as a letter is), to be started with `--scenario`.

**The far fight is the same fight, coarser.** Two far bodies in anger fire one round of the same tables every three minutes; a station on a sleeping hull is told her action at the rounds' pace (`action.far_round` lines), and the guns are heard at the player's ship within twelve miles (`the sound of guns`). A hull made from a far record, or woken, carries the record's dead, wounded, dismounted guns, shot holes, cut sails and spars gone as state.

**What moved, and what did not.** No recorded passage moved for the far fight's wiring (the toggle `far_action.ENABLED` measured old beside new); the pins that moved are named with their reasons in `docs/dev/TuningNotes.md`, "Package 74" (72's cut-out now a possession on the records, 97's officer killed with the prize crew's leader-on, the hail scene's merchant struck by a round where she yielded at hail).

## 22. The harbour and the settings (package 59)

The terminals, the flags, the desktop client's configuration and the scenarios by hand are now one page: **the harbour**, a page of the game's own server (spec M7b §21d, §21e). In the game folder:

```
py -m freesail
```

It prints `FreeSail harbour. Open http://localhost:8000/harbour`, the settings file it read, and that the clock is held until the driver says go, and opens your browser on the harbour. Leave the terminal open (it is the game's server, and prints its lines about the models as in section 2). `py -m freesail --no-browser` opens nothing; every flag of `freesail.ui.server` is taken too (`py -m freesail --scenario data/scenarios/smack-falmouth.yaml --seat officer` starts that game at once, the harbour beside it), and a flag given wins over the settings for that run. Under *settings* the harbour offers a shortcut: on Windows `FreeSail.cmd` on your desktop, which goes to the game folder and runs `py -m freesail`.

**The headless start.** Every start, from the harbour or by hand, holds the clock at tick 0 until the driver says `go` (the game page's *go*, or `go` at its order line): a door can be seated, a brief given, the settings checked, before anything happens. `time N` (or `speed N`) is a driver command at the console and the game page's order line alike, as `hold`, `go` and `tick N` are.

**The page's four parts.**

- **game**: what is in play (the scenario, the ship, the ship's time, the seed, where you sit, the director's brief, the pace), the stations held and by whom (a model's name and door, or *the player*), and the doors started from the harbour. *A new game* takes the server's flags as controls: a scenario (the game's and your own), a ship file or a save; the seed; your seat (as the scenario says, the captain at the prompt, or the officer, master, lookout, passenger or director); the compression; the pace (the pace rule, lockstep or free-running); the crewed cap and range; the business on or off; a director's brief (a starter, a file or your words); a book of standing orders. *start the game* replaces the game in play with the new one in the same server (every open game page reloads onto it) and prints the scenario's lines; *go to the game* opens the game's page. The harbour stays at `/harbour` while a game runs; the game page's *harbour* link opens it.
- **doors**: tick the stations a door is to ask for (and the other ship, for a station aboard her). *show the entries* shows the desktop client's whole configuration file as it would read with one entry per station ticked, `freesail-captain`, `freesail-officer`, `freesail-director`, ... (below); *write them* writes it on your word, keeping the old file beside it as `.bak` and every other server in it. *start the API door* and *start the local runner* start the door for each station ticked as a process of the game's server, with the model and the flags from the settings; each has a pane with its output as its terminal would show it, a line at the foot to type into its terminal (your word to the model in the consent conversation, the same as at a terminal: a blank line ends it), and *stop*. Stopped, the door releases its station (at Windows, where there is no Ctrl-C to send it, the door is ended and the game releases the station). A door that ends of itself says so in its pane, with its exit code in words (*it could not reach the game or its model, or would not start*: its last lines say why). The doors the game starts for the director's seats (package 67, section 19b) have their panes here too, beside your own, marked *the director's seat's API door*. The credential store's state is shown: whether a key is there, never the key.
- **scenario maker**: read any scenario (the game's or yours) into the form, change what you want, *prove it* (it is loaded as the console would load it, its World made and its first orders given; a refusal is shown in the loader's own words) and *save in my scenarios*. Only the fields you touched are written again: every other line of the file, comments and all, stays as it was, so a scenario read and saved with nothing changed is the same file byte for byte. *a new scenario* starts from a blank cutter in Carrick Road. The start is a port's road, or a place you click on the chart of the region; the weather the month's climatology or the wind pinned by the hour; the other sail with their intents, the world orders by time, the books (a starter, or one you draft there, written beside the scenario), the first orders; **the stations and who holds them** (`stations:` in the file: `player` is your seat, which either driver takes as `--seat`, `model` a model's door, `rules` the game's own); and the director's brief, a starter, a file, your words, or written in the form with its limits (started from a starter if you like). Your scenarios are saved in your scenarios place (the settings), never in the game folder, and listed by the harbour as yours.
- **settings**: the file `%APPDATA%\FreeSail\settings.yaml` (on macOS `~/Library/Application Support/FreeSail/`, elsewhere `~/.config/freesail/`; `FREESAIL_SETTINGS` names another): the game's defaults (seat, compression, pace, crewed budget, port), the places (saves, your scenarios, the consent records, the desktop client's file; where the settings name no desktop client's file, `FREESAIL_DESKTOP_CONFIG` names one, and else it is the client's own in the platform's place. **The desktop client reads only its own file:** entries written anywhere else, by the settings' place or by the variable, do not reach it, and the page says so beside the path and where it would otherwise tell you to start the client again), and for each door the model's name and its flags (the bridge's model name as the client's menu shows it; the API door's model, dialect, effort and flags; the local runner's endpoint, model and flags). **No key is ever in it**: the API door's key stays in the credential store, put there once at a terminal with `py -m freesail.agents.api --store-key` (section 16); the settings refuse a field named for a key, anything of a key's shape and the store's own key, and nothing is written. A section, or a field of one, that this build does not know (another version of the game kept the file) is passed over with a word, and is written back as it was found when you keep the settings. A file that was refused, for any reason, is not written over by "keep the settings": the page says what would be lost and offers "keep these in its place", which first copies the old file beside itself under the date and the hour. A model's name may live in the settings, and the harbour puts it only into the desktop client's file and a door's command line: nowhere in the game folder, a save or a log. (A model seated through a door is in the save and its consent record by its own identity, as it always was.) The consent records' place is read when the server starts: change it, then start the harbour again.

**The desktop client's entries.** The client starts each server in its configuration once and shares it among all its chats; so one bridge is one station, and **one entry per station** is how several chats hold several stations of one game. The entry for the director, as the harbour writes it on Windows (the model's name from the settings, or a placeholder telling you to set it there):

```json
"freesail-director": {
  "command": "py",
  "args": ["-m", "freesail.agents.mcp_server", "--game", "http://localhost:8000",
           "--station", "director", "--model-name", "THE MODEL'S NAME, FROM YOUR SETTINGS"],
  "env": {"PYTHONPATH": "<the game folder>", "PYTHONUTF8": "1"}
}
```

After writing, **quit the client completely** (the icon by the clock, *Quit*) and start it again; each entry's tools are listed under its own name in the tools menu.

### Several stations from several chats

The owner's testing regime (2026-10-18): one game, several stations, each held from a chat of its own.

1. Start the game from the harbour (the scenario, your seat, the director's brief). Tick the stations the models are to hold (say the captain and the director), *show the entries*, *write them*, and restart the desktop client.
2. Open **one chat per station**. Tell each chat which station it is and to use **that entry's tools alone**: *"You are the captain in FreeSail. Use only the freesail-captain tools; connect and read what the harness sends you."* Where the client lets you, switch the other `freesail-*` entries off for that chat in its tools menu. A chat that calls another entry's tools reaches that station's bridge.
3. **Consent is asked once per model name**, at the first station that model takes in the game's records; the record is kept under the name, and the next station the same model takes (the director after the captain) is seated by the record already given, through the game's own step as always.
4. **A second chat reaching for a station already held attaches to it**: the bridge is one process per entry, so a second chat using `freesail-captain` is the same captain, the same conversation, attached by the game as a door that comes back. Hold one station per chat; if you want a fresh conversation at a station, stand it down first.
5. The harbour's *game* part shows which stations are held and by whom while you play.
