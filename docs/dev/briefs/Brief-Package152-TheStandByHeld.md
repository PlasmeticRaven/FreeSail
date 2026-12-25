# Brief, package 152: the stand-by held for hours (carried fault 376)

*Written by the lead, 25 December 2026. Branch: `claude/pkg-152-door-stand-by`, from the trunk. You are a builder of the FreeSail project; read `docs/gates/README.md` (what gates a merge), the head of `docs/dev/CarriedForward-M7.md` (the owner's intention), carried fault 376 in that file (the whole entry), and `docs/agents/Harness.md` before anything else.*

## What the owner asks, word for word

25 December 2026, bringing the notes of a model that had held a captain's station for an evening through the MCP door at the desktop end: "we should look at changing the stand-by for the desktop door to return a job ID immediately so the client polls until something actually happens, rather than the tool call timing out."

The same day, later: "I'm really interested in the possibility of the job-ID form for the MCP stand bys on the desktop app, as it would bring the desktop app up to the same usability standard I have for the others if it is possible to use 1x compression or pause for a time, and the session not be interrupted in their wait, at least for a substantial amount of time (hours, preferably)."

## The measure

A model seated at a station through the desktop app stands by, with the clock at 1x or held, **for hours**, and:

1. no call of its stand-by is cut by the client;
2. its station is never let go and seated again by a cut, and its brief is never sent again because of one;
3. it is not woken until what it stands by for has come (or the bound the game sets on a wait), so that a quiet watch costs it nothing;
4. when that comes, it is brought back to it without the player having to prompt it, wherever the client can do that; where the client cannot, the page says plainly that the captain is wanted;
5. nothing the game sent is lost, and what happened meanwhile comes with the sample, as today;
6. **no client that works today works worse.** The game is to become less brittle, not more.

## What is known (read each yourself and cite what you read; write nothing from memory)

**What happened that evening** is in carried fault 376, from the door's own log on the owner's machine as the ships session read it: the client cut a held call at 180 seconds, four times of four; each cut started the bridge's program anew; the new program knew nothing of what the old had learned; at two of the four cuts the old program let the station go on its way out; after one the next program was seated as new. The door's programs had been started with a hold of almost four hours.

**The desktop app's own timeout is a setting.** Its configuration changelog (`https://claude.com/docs/third-party/claude-desktop/configuration-changelog`), as the lead had it read on 25 December: a key `mcpToolTimeoutSec` (JSON path `mcp.toolTimeoutSec` for users without managed configuration), "MCP tool call timeout"; with the key unset a local call can run "for up to 3 minutes by default" (the app's own changelog, 24 November 2026); a per-server `toolTimeoutSec` of a managed server has the range "5 to 3,600" seconds. The pages do not say whether an ordinary install reads the key, whether progress notifications extend the time, or what the ceiling of the global key is. **That is to be found, not assumed.**

**The job-ID form is the MCP tasks extension** (`https://modelcontextprotocol.io/extensions/tasks/overview.md`; identifier `io.modelcontextprotocol/tasks`): the server answers a call at once with a task (a `taskId`, a status, `ttlMs`, `pollIntervalMs`); the client asks after it with `tasks/get` until its status is final, and the result is "what the original request would have returned synchronously"; `tasks/update` and `tasks/cancel` beside it. The client declares the extension with each request; "Never return a task to a client that did not declare support." An older, experimental form of tasks is in the protocol's revision of 2025-11-25 with other method names; the two are not the same. Read both pages and say which the library the game pins (`mcp>=2.2,<3`) speaks, on the server's side, over stdio.

**Which clients take tasks,** by their maker's own pages on 25 December (`https://code.claude.com/docs/en/mcp`, `https://code.claude.com/docs/en/changelog`, `https://claude.com/changelog/claude-code-mcp-tasks`, `https://claude.com/changelog/background-mcp-tasks-come-to-claude-code-on-the-web`): the command-line program does, from its version 2.1.304, for a server "connected on protocol revision 2026-07-28", stdio among them; there a call run as a task "moves to the background right away" and the model "gets the result when it finishes", and "a task in the background has no ... time limit by default". Of the desktop app the pages say, at different dates, that it does not have them yet (6 November), that "new chats in the unified ... experience" can start a long-running task in the background (24 November), and that they are added "in subagents in VS Code and" the desktop app (14 December). **So whether the owner's desktop app takes a task from a local stdio server in its main conversation, and brings the model back when it ends, is NOT KNOWN from the pages. It is found by trying it once on the owner's machine, with a program that says what it saw.** That is step 1.

**What the bridge does today** (`freesail/agents/mcp_server.py`; its own long account is at the head of the file): a hold of fifty seconds after which the call comes back "Still waiting ..." and the model calls again; a cancelled call's result kept for the next call; the wait shortened after a cut; the brief sent first only where the game holds no station for the door or the bridge is started anew; a way out never waits for a held call (carried fault 169).

## The steps, in this order

**Step 0, a first report before anything is built** (a page, `docs/design/Report-Package152.md`, and a message to the lead): what the pinned library can do of each form of tasks on the server's side over stdio, and which protocol revisions it speaks; how a server reads what a client declares, at connection and with each call; every road in the bridge by which a station is let go or a brief sent again after a call is cut, and why the evening's four cuts ended three ways; and your design for steps 1 to 4 in a page. Cite each page and each file you read.

**Step 1, THE PROBE, first and small** (it is what tells us which road the desktop app allows; aim to name it within your first hours): `tools/door_probe.py`, a stand-alone stdio MCP server that needs no game. It (a) writes to a log file of its own, beside it, what the client declares at connection and with each call: the protocol revision, the client's name and version, its capabilities and extensions (tasks among them), and the times of each call, its end and any cancellation; no words of anybody's; (b) offers `hold(minutes)`: one call held open that long, with progress notifications at a stated interval, so that the client's cut is measured; (c) offers `wait_as_task(minutes)`: a task, if and only if the client declared tasks, else a plain sentence that it did not; its result says how long it waited. With it, in your report: the three lines the ships session needs to add it to the owner's desktop app, and the one sentence the owner types in a new conversation to try each tool. **The program proves its own conduct: the owner counts nothing and reads nothing but its last line.** It has tests against a stand-in client that you write (one that declares tasks and one that does not; one that cuts a call).

**Step 2, a cut is not a leaving** (the brittle part; it helps every client whatever step 1 shows): (a) what the bridge learns of a client's cut is kept with the game, under the seating, so that the program that follows has it; (b) a bridge on its way out because the client cut a call or went away does not let the station go, and the program that follows within a stated time takes the seat up where it was, the brief not sent again; a station is let go by its holder's word, the captain's, the owner's, or that time running out; (c) a hold set longer than the client has been seen to allow is said plainly at the seating and capped once a cut has been seen. **(b) changes WHEN a station is let go and WHEN the brief is owed. That is the owner's. Put what you would do on the page, with the stated time and what the player is shown, and build (b) only when the lead has brought you the owner's word.** (a) and (c) need no such word.

**Step 3, the task form in the bridge:** `stand_by`, and the wait after `say`, answered as a task to a client that declares tasks, and as today to every other; ONE code path for what a wait is and two for how its result is carried. The sample is the task's result, in today's shape, with the "added to your open turn" block; a way out (a withdrawal, `stand_down`, `hand_over`) never waits for a task in flight; the token scan reads what it reads today; a task whose client has gone is kept for its `ttlMs` and its result given to the next call, as a cut call's is today. Say what the game's own bound on a wait is (carried fault 383 (b), the ships session's, makes a wait without the deck end at eight bells: do not build that; do not undo it).

**Step 4, the long hold, for a client without tasks:** if step 1 shows that the desktop app honours its timeout setting, the harbour's page that writes a door's entry says which value to set and writes the door's own hold to match, and `docs/agents/Harness.md` says it in a paragraph. You change nothing on the owner's machine.

**Not yours:** a clock time for `until`, the list of events in the library, and the events that cannot fire (carried fault 383: the ships session's and the hails' builder's). The key's door and the names (`freesail/api/sail_keys.py`, `door_order`, carried fault 175: package 148's). For this package the bridge's waiting and seating in `freesail/agents/mcp_server.py` is yours; package 148's builder has held that file, so before your first commit to it, say in your first report which functions you will change, and the lead agrees the line with package 148. `freesail/agents/harness.py` and `freesail/agents/tools.py` only where a task's wait needs a line, each said first.

## How you work

- **Python 3.11 for every run you report.** Lint: `python3 -m ruff check .` and `python3 -m ruff format --check .`.
- **No real command-line agent program and no real desktop client of any maker is started by you, by a reader of yours, or by a test.** A stand-in client that speaks the protocol is the way. The one trial with a real client is the owner's, by step 1's probe.
- Your gate before you name a hash: lint and format; the tests you added or changed; the slow tests of the code you changed. A push check where the queue gives one; where it does not, say which checks ran and which did not (a green whole run of the lead's stage stands in for a queued check; a red one is never stood in for).
- Merge the trunk in before you report a hash (never a rebase). `docs/dev/TuningNotes.md` conflicts are resolved by keeping both sides' sections whole.
- Push when you have a state worth keeping; say in each report which hash is the one you name. The lead gates the hash you have reported, never one you have merely pushed. Each step is a hash of its own; step 1 is named alone.
- Any subagent you use to read or review your work runs on Opus 5.6.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/DesignProposal.md`, `docs/gates/`, `docs/playtests/`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`. `docs/agents/Harness.md` is yours where a sentence becomes untrue or step 4 adds a paragraph, each change quoted old beside new in your report.
- Text the game serves inside the world is in the world's own words; a door's own answer is plain and says what is so. In anything you write into the repository, use no gendered pronoun for the owner, a reader or a player.
- Ask the lead for truth numbers and fault numbers before you allot any. A truth states a state, a count or a band, never a digest.

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 152:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` is refused, say so in your branch's report and go on; do not look for another road.

Each report is one message, stamped by the clock as you read it (`date -u`). Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue. The lead manages this session and may rule a named change in by message; a word of the owner's reaches you only through the lead.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change, and no path or user name of the owner's machine; the probe's log is written beside the probe and names no folder of anyone's. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- What a test protects is not given up: no test is skipped, disabled or marked as expected to fail, and no catch is dropped, without the owner's word through the lead. How a test protects it may change, old beside new, read by someone other than you.
- The consent conversation's own words are the owner's and no builder's: `CONSENT_REMINDER`, `consent.TOLD` and everything under `docs/agents/consent/` are not touched. Consent records are not committed.
- API keys, tokens and sign-ins never in the repository, a save or a log.
- Push only to your own branch, `claude/pkg-152-door-stand-by`. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request. You start, re-run or cancel no workflow on any branch but your own, and you never start the downloads workflow by hand.
- If your session refuses an edit or a command, you do not work round it and you ask no other session to do it for you: you report it.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.
