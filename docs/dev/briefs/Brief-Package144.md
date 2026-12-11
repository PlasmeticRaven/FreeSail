# Package 144: a model alone (the regatta grown into trials for a seat that commands by itself)

You are the builder of one package of FreeSail, a text-first simulation of the age of sail (Python 3.11, the package `freesail`). The lead of the project wrote this brief and gates your work; the owner of the project decides what is the owner's. Read `tools/regatta.py` whole (its docstring is its manual), `data/regatta/` (three courses), `docs/playtests/regatta/2026-10-16/` (its one table), `docs/agents/Harness.md`, and in `docs/playtests/2026-12-10-owner-notes-and-saves/TRIAGE.md` notes 13, 15, 19 and 21 and section 2 (what the owner's play showed of model stations this month).

Your branch is `claude/pkg-144`, made from the trunk `claude/dreamy-darwin-d77nty` as it stands when you begin. New truths are numbered **7-910 to 7-929**; use no other number. Your report is `docs/design/Report-Package144.md`.

## What this is

The owner, 10 December 2026: "the more important side to look at that has had less work is when a model is on a ship with no player to see when they are making a mistake and give them lessons. We should experiment with seeing how models handle being on a ship alone, longer term, and in various situations, to show us what might need changes when multiple models, or strong ones, find common struggle points." And of the regatta: "It certainly is useful for the basics of sailing currently, but we'll also need to consider the various situations a model might encounter besides just sailing, like strange sails, staying in convoy, and following intents."

The game already has the means: the regatta seats an agent at the captain's station with nobody else aboard (the rules-based captain, the scripted fake, a local model, a model through the API door), sails a fixed course from a fixed seed, and scores the time and the damage. It has three courses, all of plain sailing, and it has almost never been run. **This package makes it the place where a seat alone is tried in the situations a captain meets, and where what it struggled with is read off afterwards and laid beside other seats' struggles.** What the trials find is then mended elsewhere, and first in what the game says and what a seat is taught: the owner's measure of 4 December, "the way they are utilized must be corrected if anything".

## Your scope, and it does not grow

1. **The situations.** Each is a file beside the courses (say where and why), run by the regatta's own command, with: the ship and her start; **what the seat is given at the gun, in the world's own words, as a captain is given orders** (an errand, a station, a book of standing orders); how it ends (a place reached, a time run out, an event); and **a judge who scores from the truth, which never reaches the seat.** The first set, each sized to be worth a run and no longer than it needs:
   - **a long passage** of three days or more, so that a seat must fold its watch into handover notes many times and still arrive;
   - **a gale at sea,** with sea room, and **a lee shore** in a blow;
   - **a landfall and a pilotage in haze,** to an anchor in a road;
   - **coming to anchor and getting under way** in a tideway;
   - **a strange sail,** three times: a consort who answers the private signal, a neutral, an enemy under false colours (what the seat does, and whether it fires on a friend);
   - **keeping station in a convoy** under a rules-based commodore's signals, through a night and a shift of wind, a privateer in the offing;
   - **following an intent:** orders with conditions ("cruise between two points for a day, speak any sail you meet, be off the port by sunset") and whether they are kept;
   - **chased** by a stronger enemy; **a fight** with an equal;
   - **a casualty:** a spar carried away, a leak gaining.
2. **The judge's score for each,** beyond time and damage: what the situation is about (the station kept, by the hour; the errand's conditions met; a friend fired on or not; the ground taken; the ship in hand).
3. **The struggle report:** a tool that reads a finished run **as data** (the save, and the run's own log, which the regatta writes as the run sails: a save of a game with a model seated is known not to replay faithfully, so nothing is learned by replaying) and writes, for the run: orders refused, and the same thing tried again in other words (the surest sign of a seat that does not know how to ask); time with the ship not in hand (aback, in irons, aground, a manoeuvre failed and not followed); events it stood by through, and how long; what it said that the log shows untrue; the readings and tools it never used; every time it was stood down and why; its handover notes' sizes. **And a table across runs** of one situation, seat beside seat, the struggles that two or more share at the top.
4. **A run of every situation by the rules-based captain and by a scripted fake,** kept as the regatta keeps runs, as the baseline a model's run is read against.

Not yours: mending anything a trial finds (each is a finding in your report, with the run and the tick); the stations' waking and what they are told of a fight (a later package); friend and foe's rule (package 136, in hand: build the strange sail's situation to its standard, read in `docs/dev/briefs/Brief-Package136.md`, and say what today's trunk does in it); the replay (package 138, in hand); the doors, the harness's prompts and the consent's documents (untouched); the viewer.

## The steps

**Step 0, a ground report in ONE message.** What the regatta gives today: its three courses run by the rules-based captain and the fake on the trunk, what each run wrote and what a row holds, anything that no longer works. Then the design: each situation in a paragraph (what the seat is given at the gun, in its words; how it ends; what the judge scores, and from what truth), the struggle report's measures each with how it is computed from data, and what must change in `tools/regatta.py` or under `freesail/` to carry them (a course today is a start and a finish line: a convoy, a stranger and an errand's conditions are more). **Wait for the lead's word,** which comes as one message after the lead has put the list of situations to the owner.

**Step 1, the build, reported as ONE hash.**

## The gate

- **Every situation runs to its end under the rules-based captain and under the fake,** from one command each, and twice gives the same log on one machine. No truth pins the bytes of a long day (a long day's last digits are the machine's own: carried faults 74 and 77): pin states, counts and bands.
- **Nothing of the judge's truth reaches the seat:** shown as the regatta shows it, for every new thing a situation serves.
- **The struggle report finds what is planted:** a fake that is refused an order and tries it again in three wordings, lies aback an hour, stands by through a sail in sight, and says a thing its log contradicts; the tool reports each with its tick. A truth for each measure.
- **No model's or maker's name in anything a run writes into the repository,** by a test over the tool's writers.
- **Declare first, in your report, every difference in what a player or a model's seat is served** by anything you change under `freesail/` (there may be none).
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

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 144:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` fails once with a passing error, try it again.

Each report is one message. **The lead gates the hash you have reported, never one you have merely pushed.** A few passes are fine where the work needs them; each is one gathered list from the lead. Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change: code, tests, data, documents, commit bodies. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- Never skip, disable, quarantine or weaken a test. A pin is re-measured only where it moved, old beside new, with the reason in `docs/dev/TuningNotes.md`, and is passed by someone other than the one who moved it.
- **Nothing under `freesail/physics/` changes in this package.** Ship files only through `tools/gen_ships.py`, and none is changed here.
- API keys never in the repository, a save or a log. **You seat and question no real model, at any door:** every run of yours is the rules-based captain's or the scripted fake's. The owner seats the models. No model's or maker's name goes into any file a run writes into the repository: a seat is named by its kind of agent or by a letter, as the regatta already does.
- Push only to your own branch. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request. You start, re-run or cancel no workflow on any branch but your own.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.
