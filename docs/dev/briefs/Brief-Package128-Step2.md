# Package 128, step 2: the suite's harness (no test's verdict changes)

You are the builder of the second step of one package of FreeSail (a deterministic, ticked, text-first age-of-sail simulation in Python 3.11). The repository is checked out at the trunk, `claude/dreamy-darwin-d77nty`. You work on the branch `claude/pkg-128-step2` and push only there. The lead (`session_01DTAvj6mwzAZMm2fER1Bi3U`) gates what you report. The owner approved this step on 2026-11-30 ("Agreed, and ruled on step 2 and 3 of Package 128: Step 2 on Opus, 3 on Fable, and approved as recommended."), having warned of the whole package: "we should be careful as it is a package that is sure to change the results, at least superficially, of every other package, as every package relies on the test suite."

## What this is

Step 1 measured the suite and changed nothing: read `docs/design/Report-Package128-Census.md` whole before you begin, and its tables under `docs/dev/census/`. Its section G proposes changes in two steps. **You build step 2 only: the harness.** How the tests are grouped onto machines, ordered, timed out, logged and marked. **No test's verdict changes, no test changes tier, no test is added, removed, renamed, skipped or loosened.** Step 3 (the tests themselves) is another builder's, launched after yours has joined.

## The one rule everything is measured by

**The same tests, with the same outcomes, before and after.** You prove it, and the proof is most of your report:

- **Before you change anything**, on the commit you start from: the inventory of test ids as collected, without `--slow` and with it (the census tool does this: `tools/test_census.py`), and both tiers run whole on Python 3.11 with every test's outcome recorded (passed, skipped with its reason, expected failure), by a junit file or the tool's own table. That is your baseline; name its commit.
- **After**, on the hash you report: the same ids as sets, each in the same tier, each with the same outcome; and for the sharded run, the six shards' collections together are exactly the whole, no test twice and none missing (`FREESAIL_SHARD=i/6` with `--collect-only` for each i, compared as sets with the unsharded collection).
- Four tests are known to fail by the clock or by order (the census names them: truth 7-284; the connector's two, "a say that waits in vain" and "a held call sends progress"; `tests/test_pictures.py`'s two by order). If one of them differs between your two runs, run it alone five times on each tree and say what you see; do not mend it (step 3 does).
- **If any other test's outcome differs, stop and report it. Do not adjust the test, and do not adjust the harness until it happens to pass.** A difference is a finding.

## The lines of section G that are yours (the owner approved these, as the lead recommended)

Numbers are section G's, step 2.

1. **Keep each xdist group whole in one shard**: apply the shard filter after `_group_by_shared_fixtures`, not before (`tests/conftest.py`; today 81 of 97 groups are split and their worlds built again in each piece; the comment there says the opposite of what the code does).
2. **Shard by measured time**: a committed table of per-test seconds; groups dealt whole, dearest first, onto the shortest shard; a test not in the table goes to the shortest shard and is never left out; each shard runs its dearest units first. Say where the table lives, what writes it, and how it is refreshed. **One timed run of the split in the cloud is owed before its figure is promised** (see "The cloud" below): report the six shards' walls beside the census's model (35 minutes or more) and beside today's.
4. **Run the fast tier dearest first**, by the same table.
5. **Make the shard key independent of pytest's version** (thirteen tests change shard between two versions of pytest today), and prove it by collecting under both versions the census names.
6. **Print the skipped tests' names in the cloud's logs** (`-rs`) in `whole-suite.yml` and `ci.yml`.
9. **A per-test timeout of 3,600 s in every cloud test job** (`pytest-timeout`; the census gives the reason for the figure and the thread method on Windows). It is a new development dependency: add it where the project keeps them, and regenerate any lock file by the tool that makes it, never by hand.
10. **Keep the durations in the logs and add a junit file as an artifact of each shard**, so that line 2's table can be refreshed from a run.
11. **The whole suite on Windows once a week**, by the `windows` input of `whole-suite.yml` on a schedule. It will be red at first (the census: it failed each time it ran to its end in October); it is informative and gates nothing. **Check first which branch a scheduled workflow runs on in this repository** (a schedule runs on the repository's default branch): if that is not the trunk, say so in your ground report and build nothing round it.
12. **Mark the tests that run over every hull** (`every_hull`, and `every_scenario` for the one the census names), applied by the conftest's rules as `slow` is, so that `pytest --slow -m every_hull` runs them; register the marks; say how many tests each mark takes and list them in the report.
13. **The 54 `@pytest.mark.slow` marks in 16 test files move to the conftest's lists** (`SLOW_TESTS` or `DAY_FIXTURES`), so that the conftest's own rule ("applied here and never in a test file") is true. In those sixteen files you remove that one decorator line where it stands, and nothing else. No test changes tier: the inventory proves it.
14. **Its harness half only**: an autouse fixture that puts back, before each test, the process-wide state the game grows (`core.events.STATION_ACTORS` to its import-time set; `reports._STATE_CACHE_BY_ID` emptied). The census's reader found by reading that no test depends on it today. **If putting it back changes any test's outcome, stop and report which**: that is a finding for step 3, not something to work round. The other half of that line (reading `consent.RECORDS_DIR` and `places.PAPERS_PATH` at call time) changes the game and is NOT yours.
15. **Shard the fast tier in "checks"** (`ci.yml`): three shards on each system by the same key, so that a check ends well inside the two to three hours it takes today. The lint step still runs once. The `slow` input by hand still runs the whole suite.

**Not yours, and not to be built:** line 3 (eight shards: the owner said not for now); line 7 (a browser on the shards: it goes with step 3, since it would bring two known reds); line 8 (pinning the push check's Linux to the older image: the owner said no; `ci.yml` stays on `ubuntu-latest`); line 14's game half.

## Your scope, and it does not grow

You may change: `tests/conftest.py`; the two workflows `.github/workflows/whole-suite.yml` and `.github/workflows/ci.yml`; `pyproject.toml` and the lock files, for the one new development dependency and the marks' registration; the timing table you add; the sixteen test files, for the one decorator line each of line 13 names; `tools/test_census.py`, where it must learn the new shard rule so that it can compare before and after; and your documents (`docs/design/Report-Package128-Step2.md`; tables under `docs/dev/census/step2/`).

**You change no line under `freesail/`, `data/` or `client/`, and no line of any test's body.** `release.yml` and `downloads.yml` are read: if either runs the suite in a way your change touches, say so in the ground report before changing it.

If something outside this scope blocks you, or a line proves larger than it reads, stop and report it; do not rule on it yourself.

## The cloud

- The repository's own check (`ci.yml`, "checks") runs on every push to your branch, and **a later push to the same branch cancels the running one**. A check takes two to three hours today. Push in steps you mean to have checked, and read each run you let finish: `gh api "repos/PlasmeticRaven/FreeSail/actions/workflows/ci.yml/runs?branch=claude/pkg-128-step2&per_page=5"`, then `gh api "repos/PlasmeticRaven/FreeSail/actions/runs/<id>/jobs?per_page=30"`.
- **You may start the whole-suite workflow on your own branch, and only there, at most three times in all**: `gh api -X POST repos/PlasmeticRaven/FreeSail/actions/workflows/whole-suite.yml/dispatches -f ref=claude/pkg-128-step2`. The lead's gate runs on the same runners, so do not spend a run on something a local collection can show. Give each run's id, each shard's wall and its skip names in the report. You start, re-run or cancel no workflow on any other branch.
- Your final hash's "checks" run must have finished green on both systems, sharded as you built it, before you report; give its run id. (The four clock-and-order tests above are the only failures that may be re-run once and explained.)

## How you work

- Lint with the project's pinned linter: `python3 -m ruff check .` and `python3 -m ruff format --check .`. The fast tier: `python3 -m pytest -n 4 -q -p no:cacheprovider`. The slow tier adds `--slow -m "not pace"`. **Python 3.11 for every run you report** (the container's default `python3` may be newer: say which you used).
- Long runs go as tracked background tasks with a limit of hours, never with a limit they cannot meet, never as `cmd &`. A time limit you set yourself is not a limit of your container. No estimate of yours is a deadline; say how far you are when asked.
- **Before you report your hash, the fast tier WHOLE and the slow tier WHOLE have passed on that hash** (it may be the "after" run of your proof, if it was made on the reported hash): give the counts and the times.
- Merge the trunk in before you report (`git fetch origin claude/dreamy-darwin-d77nty && git merge --no-edit FETCH_HEAD`; never a rebase). Other work lands on it daily (ship files, the engine's evolutions): a new test that joined the trunk after your baseline appears in your "after" inventory and nowhere else; list such tests apart, by the merge that brought them.
- Any subagent you use to read or check your work runs on the stronger tier offered to you on the Agent tool (the lead's launch message names it). Have a reader other than you check the before-and-after proof against the suite before you report: say who read what.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/dev/TuningNotes.md`, `docs/DesignProposal.md`, the census's own report and tables of step 1, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`.

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 128, step 2:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` fails once with a passing error, try it again.

**First, a ground report in ONE message within your first hours:** your baseline (its commit, the counts, the outcomes' totals, how long each tier took); how you will build each line and how you will prove "the same tests, the same outcomes" for it; which branch a schedule runs on; whether `release.yml` or `downloads.yml` is touched; anything in this brief that cannot be done as written. Then go on without waiting.

**Then the work, reported as ONE hash,** with: the before-and-after proof in a form a person can check (the two inventories and where they are; the outcomes compared; the shards' union); the cloud's runs you made, each shard's wall beside the model and beside today's; the "checks" run on the hash, by id, green on both systems; for each line of G, what you built and where; what you did not build and why; the packages in flight and what changes for them (their runs' shape; the timing table and how it is refreshed). **The lead gates the hash you have reported, never one merely pushed.**

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change: code, data, documents, workflow files, commit bodies. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- Never skip, disable, quarantine or weaken a test. In this step you do not change one at all, beyond the one decorator line of line 13.
- Physics equations are read, not changed. Ship files only through `tools/gen_ships.py`. A generated file is regenerated by its tool, never edited by hand.
- API keys never in the repository, a save or a log. You seat and question no real model.
- Push only to your own branch. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request.
