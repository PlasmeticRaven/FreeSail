# Package 128, step 1: the test suite measured (a census, and no change)

You are the builder of the first step of one package of FreeSail (a deterministic, ticked, text-first age-of-sail simulation in Python 3.11). The repository is checked out at the trunk, `claude/dreamy-darwin-d77nty`. You work on the branch `claude/pkg-128` and push only there. The lead (`session_01DTAvj6mwzAZMm2fER1Bi3U`) gates what you report. The owner approved this package on 2026-11-28, with a warning that is the whole spirit of this brief: "we should be careful as it is a package that is sure to change the results, at least superficially, of every other package, as every package relies on the test suite."

## What this is

The suite (about 200 test files, some 9,600 fast tests and a slow tier on top) is the measure every other package is gated by. It has grown for a year and nobody has looked at it whole. The package has three steps, each its own hash, read and gated apart, and **you build the first only**:

1. **Measure only (this step).** A census of the suite as it stands. Nothing of the suite, the game or the workflows changes.
2. Plumbing only: the cloud's shards balanced by measured time, timing tests moved to the pace job; the same tests with the same outcomes. *Not yours. Launched, if at all, at the owner's word after he has read your census.*
3. The tests that change, each on a declared list. *Not yours.*

Your census is what the owner and the lead decide steps 2 and 3 from. Its worth is in being true, complete and readable by a man who is not a programmer: say what you measured, how, and what you did not.

## Your scope, and it does not grow

**You change no file under `tests/`, `freesail/`, `data/`, `client/`, `.github/`, nor `pyproject.toml`.** Not one line, not a comment, not a renamed test, not a mended flake, however plain the mend. What you find is written down for the later steps.

You may add:
- `tools/test_census.py` (and no other tool): what gathers and tabulates the census, so that it can be run again after steps 2 and 3 and the two compared. It reads; it writes only where it is told to.
- `docs/design/Report-Package128-Census.md`: the report.
- `docs/dev/census/`: the tables behind it, as plain CSV or text a person can open (the inventory, the times), each with a header line saying what it is and from which commit.

Mutants and other experiments are made in a scratch copy outside the checkout, never committed, and cleared away.

## What the census holds

**A. The inventory.** Every test id as collected, fast and with `--slow`: its file, its tier (fast, slow, pace, browser plan), its xdist group if it has one, and the cloud shard it falls in (`tests/conftest.py`, `FREESAIL_SHARD`, six shards). The counts by file, tier and shard. Every skip and every expected failure, each with its reason as written and whether the reason still holds (run it: does an xfail now pass?). Every test that skips by itself when something is missing from the machine (Node, a browser, an optional package): on which machines of ours (your container; the cloud's `whole-suite.yml` and `ci.yml` jobs; the release's) does it actually run, and is there any test that runs nowhere?

**B. The time.** Run both tiers whole with per-test times recorded (`--durations=0` or a junit file), four workers, and say on what machine. Then: the time by test, by file, by xdist group and by shard; what the module-scoped worlds (a day, a passage) cost to build and how many tests share each; the forty dearest tests and the forty dearest files. Beside your own figures put the cloud's: for the last ten or so runs of the workflow "whole suite" (the public API: `https://api.github.com/repos/PlasmeticRaven/FreeSail/actions/workflows/whole-suite.yml/runs` and each run's `/jobs`), each shard's wall time from its job's start and end, and the forty slowest tests each shard's log prints. **The question to answer: why does one shard take over two hours where others take forty minutes, and what split would level them** (by what key, into how many shards, with what expected walls). And the fast tier's own wall, which builders report at 65 to 100 minutes on four workers: what it is made of, and what would shorten it without dropping a test.

**C. Tests that depend on the clock or on luck.** Every test that asserts on wall time, ticks a second or a pace floor and is not in the pace tier; every test that sleeps or waits on a port, a thread or a browser. Each candidate run twenty times alone and ten times beside a loaded machine (four workers busy): its failures counted. Truth 7-284 is known to fail by timing now and then: find why. Scan the same ten cloud runs for any job that failed on a tree where it later passed unchanged.

**D. Tests that depend on their order or their neighbours.** Each test file run alone; the fast tier run once in reversed order of files; any pair you have reason to suspect. (A case found this week: a console's default output bound when its module was first read broke a later test by the order of the tests.) List what fails only in company or only alone.

**E. Tests that would pass with the game broken.** Two ways, both reported with their method so that they can be repeated:
- *By reading:* tests with no assertion; assertions that cannot fail (on a constant, on a value just set, inside an `if` or a loop that may never be entered); a `try` that swallows the failure; a loop that waits for a state with no bound (`while not x: tick()`: one was found this week that runs for ever when the thing never comes); a truth that pins a digest of a world where the rule is to pin states, counts and bands.
- *By trial:* a declared sample of changed copies of the game (a hundred or so, spread over the core of the simulation, the orders, the captains, the crew, the combat, the served readings and the saves: say how you chose them, and choose before you look at the tests), each run against the test files that should catch it. For each that lives: what a player would have seen broken, and which test ought to have caught it. Do not mend a test; list it.

**F. Pins that do not say why they hold.** In the truths (`tests/test_known_truths.py` and the files beside it): numeric bands with no source, no measure and no note in `docs/dev/TuningNotes.md`; bands so wide they pin little (say your measure of "wide": the band against what the ship does); pins that differ by platform, and in particular the pins package 69 left for Windows (its record is in `docs/dev/M7-WorkPackages.md`) and truth 7-153's pin: what each is, what it would take to settle it.

**G. What you propose.** For step 2 and for step 3, a list the owner can say yes or no to line by line: the change, why, what it would move (which tests change tier, shard, name or verdict), and what it would cost every package then in flight. Nothing of it done.

## How you work

- Lint with the project's pinned linter: `python3 -m ruff check .` and `python3 -m ruff format --check .`. The fast tier: `python3 -m pytest -n 4 -q -p no:cacheprovider`. The slow tier adds `--slow -m "not pace"`.
- Long runs go as tracked background tasks with a limit of hours, never with a limit they cannot meet, never as `cmd &`. A time limit you set yourself is not a limit of your container. No estimate of yours is a deadline; say how far you are when asked.
- **Before you report your hash, the fast tier WHOLE has passed on that hash** (your tool and your documents are read by tests that sweep the repository): give its counts and its time. It may be the same run your times in B come from, if it was made on the reported hash.
- Merge the trunk in before you report (`git fetch origin claude/dreamy-darwin-d77nty && git merge --no-edit FETCH_HEAD`; never a rebase). Other work lands on it daily (ship files, the engine's evolutions, the viewer); your census names the trunk commit it measured.
- Any subagent you use to read or check your work runs on the stronger tier offered to you on the Agent tool (the lead's launch message names it). Have a reader other than you check the census's counts against the suite before you report: say who read what.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/dev/TuningNotes.md`, `docs/DesignProposal.md`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`.
- You may read the cloud's runs and logs. **Do not start, re-run or cancel a workflow**: the lead's merges are gated on those runners and the account's minutes are finite.

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 128:") and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` fails once with a passing error, try it again.

**First, a ground report in ONE message within your first hours:** the inventory's counts (A), how you will measure B to F and on what, the sample of changed copies you have chosen for E, and anything in this brief that cannot be done as written. Then go on without waiting.

**Then the census, reported as ONE hash,** with: the fast tier's counts and time on that hash; the ten things in the census that matter most, in plain words, each with its number; what you did not measure and why. **The lead gates the hash you have reported, never one merely pushed.**

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change: code, data, documents, commit bodies. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- Never skip, disable, quarantine or weaken a test; in this step you do not touch one at all.
- Physics equations are read, not changed. Ship files only through `tools/gen_ships.py`. A generated file is regenerated by its tool, never edited by hand.
- API keys never in the repository, a save or a log. You seat and question no real model.
- Push only to your own branch. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.
