# Package 138: a saved game with stations aboard replays to its own end

You are the builder of one package of FreeSail, a text-first simulation of the age of sail (Python 3.11, the package `freesail`). The lead of the project wrote this brief and gates your work; the owner of the project decides what is the owner's. Read `docs/playtests/2026-12-10-owner-notes-and-saves/TRIAGE.md`, section 2's item 2 and section 4 (the replays), and `docs/dev/CarriedForward-M7.md` section 3 ("A game with a model seated loads by replay").

Your branch is `claude/pkg-138`, made from the trunk `claude/dreamy-darwin-d77nty` as it stands when you begin. New truths are numbered **7-900 to 7-909**; use no other number. Your report is `docs/design/Report-Package138.md`.

## What this is

A save is the game's journal: the seed, the scenario, the player's orders with their ticks, the stations' journals. It is loaded by sailing it again. **A save of a game with model stations aboard does not sail again into the same game.** One of the owner's saves, loaded on the very build that made it, follows the play to the word for about fifty-five minutes of the game and then parts from it: broadsides the play had are not fired, the ship that struck her colours in play never strikes, and an officer's reply that came at one tick in play is said forty minutes later in the replay. The loader says nothing of it. Whoever loads such a save is given another story, and nobody can reproduce from it what the owner saw.

**The cause as a reader read it, for you to show or correct:** a station's replies are given back in the replay where the replay's own sampling opens that station's turn (`freesail/core/replay.py`, `road_of`, "the transcript road"), not at the tick they took effect in play; a reply's timing moves, an order lands at another tick, and the game diverges. A game with no station held replays faithfully.

## Your scope, and it does not grow

1. **Find the cause and show it:** a game with stations held by the scripted fake (you seat and question no real model), whose replies come at awkward times (during an evolution, between two samples, two stations in one tick, a reply after its station was stood down, a station re-seated after a failure), saved and loaded: the first tick at which the replay's log parts from the play's, and why.
2. **Mend it:** a save holds what is needed for every reply to take effect at the tick it did in play, and the loader puts it there. A replay of a game with stations is the play's, line for line, to its end.
3. **The saves that exist** (format 1, the owner's among them): say whether what they hold is enough to replay them faithfully. If it is, they do. If it is not, they load as they do today and **the loader says so in plain words** ("this save was made before ...: from such a tick its replay may part from what was played"); nothing is guessed silently.
4. **The loader knows when a replay has parted:** if the save holds anything of the play to check against (a line's count, a state at its end tick, the stations' own records of what they saw), it checks and says where it parted. Propose what is cheap and true; do not build a second journal.

Not yours: the speed of loading (a checkpoint beside the save is another work); what a station may see or be woken by; the harness's prompts; the player's journal (it replays faithfully: do not move it); a save's format beyond what item 2 needs, and then by a number the loader reads, old saves still loading.

## The steps

**Step 0, a ground report in ONE message, before the mend is built:** the divergence reproduced by a scene of your own with fake stations, with the first parting tick and the two logs' lines there; the cause by file and function; your proposed mend in a page (what is written into a save that is not there now, where the loader applies it, what happens to format 1); what it costs in a save's size; and which pinned tests replay a game with stations (`tests/test_replay.py`, the saves' tests, the harness's). **Wait for the lead's word,** which comes as one message; it may narrow what you proposed.

**Step 1, the build, reported as ONE hash.** Each new truth fails with its mend taken out: show it by a changed copy for each, in a table in your report.

## The gate

- **The truth that would have caught it:** a game of at least two hours with three fake stations on two hulls, replies at the awkward times of item 1, a fight in it; saved, loaded, and the replay's whole log equal to the play's, line for line, and the world's state at the end equal. It fails on the trunk.
- **Every existing test that saves and loads still passes untouched;** a save made on the trunk (make them by the game's own save call, with and without stations) loads on your hash as item 3 says.
- **A game with no station held** replays as on the trunk, byte for byte (show it on three shipped scenarios).
- **The loader's words** for a format 1 save with stations, as served to a player in the harbour and at the prompt: quoted in your report.
- **Declare first, in your report, every difference in what a player or a model's seat is served,** and every change to what a save holds.
- **Both tiers whole on the hash you report;** a section "what was measured on which tree".

## How the tests are written

- A test does not check a rule with the function that chose the answer: it reads the ship's state or the log by itself.
- No test asserts on the wall clock, sleeps to wait for something, or loops without a bound.
- A band has its source or its measure beside it (old beside new where it moved), and is no wider than the measure needs.
- The slow mark is given in `tests/conftest.py`'s lists, never by a decorator in a test file.

## How you work

- **Python 3.11 for every run you report** (say which interpreter you used). Lint: `python3 -m ruff check .` and `python3 -m ruff format --check .`. The fast tier: `python3 -m pytest -n 4 -q -p no:cacheprovider`. The slow tier adds `--slow -m "not pace"`.
- **Before you report your hash, both tiers have passed WHOLE on that hash,** counts and times in your report. Run long tiers in shards (`FREESAIL_SHARD=i/n` in the environment) as tracked background tasks, never as `cmd &`, never with a limit they cannot meet. Commit your tables as you go.
- Some tests are known to fail now and then by the clock and are another package's to mend: truth 7-284; truth 7-441; in `tests/test_mcp_server.py` "a say that waits in vain", "a held call sends progress" and "a continued stand-by shows since when"; `tests/test_replay.py`'s fingerprint timed under half a second. If one fails in a whole run, run it alone five times and say what you saw; do not mend it. Any other failure is yours to explain.
- **Merge the trunk in before you report** (`git fetch origin claude/dreamy-darwin-d77nty && git merge --no-edit FETCH_HEAD`; never a rebase). `docs/dev/TuningNotes.md` conflicts are resolved by keeping both sides' sections whole. A generated file is regenerated by its tool, never merged by hand.
- Any subagent you use to read or review your work runs on the tier the lead's launch message names. Say who read each moved pin.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/DesignProposal.md`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`.
- Text the game serves is in the world's own words, as a seaman of 1800 would say or be told it. Period sources are cited by author, year and page; their text is not copied.
- In anything you write into the repository, use no gendered pronoun for the owner or for a reader. A ship is "she".

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 138:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` fails once with a passing error, try it again.

Each report is one message. **The lead gates the hash you have reported, never one you have merely pushed.** A few passes are fine where the work needs them; each is one gathered list from the lead. Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change: code, tests, data, documents, commit bodies. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- Never skip, disable, quarantine or weaken a test. A pin is re-measured only where it moved, old beside new, with the reason in `docs/dev/TuningNotes.md`, and is passed by someone other than the one who moved it.
- **Nothing under `freesail/physics/` changes in this package.** Ship files only through `tools/gen_ships.py`, and none is changed here.
- API keys never in the repository, a save or a log. You seat and question no real model: a held station in a test is the scripted fake's. The owner's saved games are not handed to builders: what this brief quotes of them is all you have of them, and you reproduce by scenes of your own.
- Push only to your own branch. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request. You start, re-run or cancel no workflow on any branch but your own.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.
