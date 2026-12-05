# Package 128, step 2: the harness

This step builds the census's step 2 (docs/design/Report-Package128-Census.md, section G) in the harness alone: `tests/conftest.py`, the two test workflows, `pyproject.toml`, a timing table, `tools/test_census.py`, and the slow marks moved out of eighteen test files. No line under `freesail/`, `data/` or `client/` changed, and no test's body. The same tests have the same outcomes before and after (section "The proof"). The tables behind every figure are in `docs/dev/census/step2/`.

## What was measured, on what

- **Before.** The branch's start, `2e06c38f` (the trunk then), before any change. Its tables and junit files are in `docs/dev/census/step2/before/`.
- **After, first.** 36e56e9f: my work with the trunk merged at 42ed850f. Both tiers whole here, compared test by test, read by the checking reader, and the ground for cloud run 2 under the lead's ruling A (`docs/dev/census/step2/after/`).
- **After, second.** 04fd343c: the same with the trunk merged again at 6e5039c3 (the Purisima Concepcion, game code and 32 files), and the one slow mark it brought moved. Both tiers whole here, compared test by test, read by the checking reader (`docs/dev/census/step2/merged/`). These are the local runs the report stands on.
- **The hash reported** merges the trunk once more, at d014fa8c (merge e3fa84f1, the ships' engine's list of four and the fifth), on the lead's ruling of 4 December (option C): not run whole here again, but tried as that ruling asks and run whole in the cloud's "checks" ("The hash reported"; its census: `docs/dev/census/step2/reported/`). It then merges the trunk at 0e5c8834 for the cap on opentelemetry-api ("A break from outside").
- **The machine.** A cloud container of 4 cores, Linux, Python 3.11.18 in a virtual environment outside the checkout, pytest 9.2.0, pytest-xdist 3.8.0. The container's own Python is 3.13; it was not used for any run reported. A second environment with pytest 9.1.1 served the checks across pytest versions.
- **How the tiers were run here.** Always `python -m pytest -n 4 -p no:cacheprovider -rfEs --durations=0 --junitxml=…`, as the census did. The fast tier was run in two halves, `FREESAIL_SHARD=0/2` and `1/2`, because one whole run is longer than the two hours a tracked task may last. The halves' ids together are the whole tier, checked by id. The slow tier was run as the cloud runs it, six shards one after another (`FREESAIL_SHARD=i/6 --slow -m "not pace"`), each holding its share of the fast tests too.
- **The cloud.** Two runs of "whole suite" on this branch, dispatched by me (47236987086 and 47315498038; the third allowed was not used), and the runs of "checks" on its pushes. No workflow on any other branch was started, re-run or cancelled.

**Who read what.**
- *The checking reader*, an agent of its own, read the before-and-after proof from the raw files twice: for 36e56e9 (both inventories, every junit file of both sides, the union lists, the pytest 9.1.1 inventory and the diff of the test files) and again for 04fd343. It recomputed each figure with its own scripts, without the census tool, and found no discrepancy; on 04fd343 the one outcome that differs is truth 7-284's, as reported. It noted five small points of record, each mended before this report: the union table did not name its hash; the 9.1.1 inventory did not name its pytest; `after/walls.txt` holds a set-aside run, now explained in `after/README.md`; the order of the fast halves on the two hashes cannot be read from a junit file (it is now in `fast-halves-ed22f55-36e56e9.csv`, from the collections); and the comparison tables cut a message at 200 characters (the full messages are the same). Its notes: `docs/dev/census/step2/readers/proof-check.md`.
- I ran every measurement myself; the reader ran no test and changed no file.

## The ten things that matter most

1. **The same tests, the same outcomes.** On 36e56e9 every one of the baseline's 10,764 tests keeps its tier and its outcome, a skip's reason included, in the fast tier and in the whole suite but pace. On 04fd343, after the Concepcion's merge, the same holds for the 10,755 tests both sides hold (9 were renamed by that merge), with one exception: truth 7-284, the brief's clock test, failed once under four workers and passed alone five times of five on each tree. Every test the trunk brought that ran here passes. A second reader recomputed both from the raw files.
2. **The shards are dealt whole and by time.** No group is ever in two shards (it was 81 of 97 at the census). The shards' union is the whole at 6 shards, at 3 and at 2. The deal does not move under pytest 9.1.1 or 9.2.0.
3. **A fault the census could not see: since 27 October no group ran whole on a worker.** pytest 9.2.0 silently dropped xdist's group names. The harness gives them back now (the lead's ruling, option A), and every run prints `xdist groups: N whole on one worker, M split`. In the cloud the grouped tests went from 295 to 191 test-minutes a run, about 1.7 core-hours of worlds no longer built twice.
4. **That line found a second fault the same day.** Two groups whose names ended in "]" were never kept whole, under any pytest. They are renamed.
5. **The figure is not yet promised.** Run 2's shards took 44 to 76 min, against the census's model of 35 or more and today's medians of 37 to 65. Its median shard is better than today's; its slowest is not. Two causes are measured: the table was timed with the groups spread, so it overcosts them; and the cloud times one long test differently from run to run (0.63 to 1.52 times, tenth to ninetieth percentile). A refreshed table is proposed, and one more timed run is owed.
6. **"Checks" runs in six jobs of 31 to 69 min**, where one job took two to three hours, and its jobs have new names. It is green on both systems on 04fd343; the hash reported's run is named in the report's message.
7. **A test past an hour ends**, on Linux by failing alone. On Windows xdist cannot replace the dead worker under loadgroup without waiting for ever, so the shard ends with it, red, the test named.
8. **The slow marks are in one place.** 57 decorators in 18 files are now entries in `SLOW_TESTS`: the census's 54, 2 from a newer file on the lead's word, and 1 the trunk brought with the Concepcion. Two `import pytest` lines went with them, for the lint.
9. **The process's state is put back** for each module and after each test, keeping the stations the game builds at import. No outcome changed with it in. The fast tier here took 12% longer after; tests timed alone show no change, so contention among the dearest tests started together is the likely cause, not proven.
10. **Nothing under `freesail/`, `data/` or `client/` changed**, no test's body, and neither `release.yml` nor `downloads.yml`. A weekly Windows run starts once this is merged into the trunk.

## Section G, step 2: each line

### Line 1: the shard filter after the groups are made

**Built**, in `tests/conftest.py`, `pytest_collection_modifyitems`. The groups are made first (`_group_by_shared_fixtures`), then the shards are dealt from units: a group whole, or a test of no group. A group is never in two shards. Proof, on the hash reported:
- the six shards' collections (`FREESAIL_SHARD=i/6 --slow`, the whole suite) hold every test of the unsharded collection once and only once: `python tools/test_census.py inventory --verify-shards`, 0 misplaced, 0 in no shard, 0 in two, 0 not in the unsharded collection, on 36e56e9 (10,773 tests), on 04fd343 (10,897) and on the hash reported (10,912; `reported/inventory.csv`, `reported/counts-by-shard.csv`);
- each group lies in one shard: 99 of 99 on 36e56e9, 101 of 101 on 04fd343 and on the hash reported;
- the fast tier alone, in the 3 shards of "checks" and the 2 halves run here, likewise, on 36e56e9: 10,033 tests, 3,164 + 3,157 + 3,712 and 5,642 + 4,391, none in two shards and none in neither (`union-fast.csv`); and in the "checks" runs on c38690a and on 04fd343 the three jobs' counts add to the tier (10,033 and 10,149).

### Line 2: the shards dealt by measured time

**Built.** The units are dealt dearest first, each onto the shard with the least time so far (ties by the unit's name, then the lowest shard), from a committed table, `tests/timings.csv`. A unit's cost is the sum of its tests' seconds, in whole centiseconds. A test not in the table costs 1 s and is dealt like any other: it is never left out. Under xdist each worker then runs its units dearest first (line 4).

- *The table.* One line a test: `seconds,key`, with a header saying what run it came from. 10,749 rows (every test but the 15 pace tests), 1.08 MB, as made from cloud run 1; on the hash reported, brought up to the merges by `timings`, 10,834 rows, 1.09 MB. Written by `python tools/test_census.py timings --junit <the six shards' junit files>`, which keeps an old value for a test still collected that no file timed and drops a test no longer collected.
- *What a missing or stale row costs.* Nothing but balance. A test missing from the table counts as 1 s; a stale row counts its old time. Either can only make one shard longer than the others; neither can leave a test out or put it in two shards.
- *The version.* v0 came from my baseline's junit files on this machine, and had no times for the slow tests of shards 3 to 5 that were still running then. v1 is from the cloud's run 47236987086 (the six shards' junit artifacts, ubuntu-24.04), and times every test but the 15 pace tests. It is the table reported.
- *The figure*, from the timed cloud run (run 2, 47315498038, table v1, groups whole): the six shards took 43.7, 45.9, 76.1, 57.9, 48.5 and 50.7 min, against the census's model of 35 min or more here (about 39 in the cloud) and today's medians of 40, 65, 63, 44, 38 and 37 (maxima to 105). The median shard is better than today's; the slowest is not, and the model's figure is not reached. Why, as measured ("The cloud runs"): v1 was timed with the groups spread, so it overcosts them; and the cloud times one long test very differently from run to run. The figure is not promised: a table refreshed from run 2 is proposed, and its run is owed.

### Line 4: the fast tier dearest first

**Built**, by the same rule: on an xdist worker the items are put in the units' order (dearest first), and `pytest_configure` turns off xdist's own reordering (`--loadscope-reorder`, which sorts the units by their number of tests). Without workers the order is the files' as before.

- *The xdist option.* `--loadscope-reorder` and its `--no-` form came with pytest-xdist 3.8.0. In 3.5.0, 3.6.0, 3.6.1 and 3.7.0, `LoadScopeScheduling.schedule` always sorts the units by their number of tests. The dev extras now say `pytest-xdist>=3.8`, so the cloud (which installs `.[dev,server]`) and the owner's computer get it. With an older xdist the conftest does not fail: it sets the option only where it exists. Every test still runs; only the dearest-first order is lost.

### Line 5: a key independent of pytest's version

**Built.** A test's key (`timing_key`) is its node id up to the parameters, then the index of each parameter it takes, by name, sorted (`[a=0,b=2]`). It does not use pytest's spelling of parameter ids. Proof, collected under pytest 9.1.1 and 9.2.0 with the table: 24 ids are spelt differently, the keys are the same set, and no test moves shard, tier, group or marks (`pytest-versions.csv`, from `after/inventory.csv` and `pytest-9.1.1/inventory.csv`, both of the hash reported).

### Line 6: the skipped tests named

**Built**: `-rfEs` in every test job of `whole-suite.yml` and `ci.yml`. pytest's `-r` keeps only the last one given, so a separate `-rs` after `-rfE` would have lost the failures' lines.

### Line 9: a test past an hour ended

**Built**: `pytest-timeout>=2.3` in the dev extras, and `--timeout 3600` in every test job of both workflows. On Windows: `--timeout-method thread --max-worker-restart 0`.

What it looks like, shown once on a scratch test of my own (not committed), with 3 s in place of 3,600 s, `-n 2 --dist loadgroup`:

- *Linux (signal).* The test fails: `Failed: Timeout (>3.0s) from pytest-timeout.`, with its stack. The run goes on and the shard's other tests run.
- *Windows (thread).* The thread ends the worker's process. xdist reports `[gw0] node down: Not properly terminated`, `replacing crashed worker gw0`, and the test fails as `worker 'gw0' crashed while running '<id>'`. **Under `--dist loadgroup` the run then waits for ever.** xdist 3.8.0's `LoadScopeScheduling.remove_node` puts back all of the dead worker's units, finished ones too. The replacement worker is given a finished unit, has nothing to report, and is never given more. Two tries each, with and without a group: the same. So on Windows the shard ends with the worker (`--max-worker-restart 0`): in 4 s here, exit 1, the test named as failed. The tests not yet run in that shard are not run; the job is red within minutes of the hour, not after six hours.

### Line 10: durations kept, a junit file for each shard

**Built.** `--durations=40 --durations-min=20` stays in the slow shards' logs. Every test job writes `--junitxml junit-shard-<n>.xml` and uploads it as the artifact `junit-<os>-shard-<n>` (also when the job fails). These artifacts are what `timings` reads.

### Line 11: a weekly Windows run

**Built**, in `whole-suite.yml`: `schedule: cron "41 2 * * 6"` (Saturday 02:41 UTC). On the schedule only the six slow shards and the pace tests run, on Windows alone; lint and the browser plans are skipped. The concurrency group holds the event's name, so the weekly run and a gate run never cancel each other.

- *Which branch.* A schedule runs on the repository's default branch, the trunk `claude/dreamy-darwin-d77nty`. It starts once this work is merged there; on this branch it does nothing.
- *Where its result is read.* The Actions tab, workflow "whole suite", runs whose event is "schedule"; or `gh api "repos/PlasmeticRaven/FreeSail/actions/workflows/whole-suite.yml/runs?event=schedule"`.
- *How to turn it off.* Delete the two lines `schedule:` and `- cron: "41 2 * * 6"` in `.github/workflows/whole-suite.yml`, or disable the workflow in the Actions tab (which stops the gate runs too).
- *Cost.* The repository is public, so the minutes are not the owner's.

### Line 12: the `every_hull` and `every_scenario` marks

**Built.** Both are put on by name lists in `tests/conftest.py` (`EVERY_HULL_TESTS`, `EVERY_SCENARIO_TESTS`), registered in `pyproject.toml`. On the hash reported: `every_hull`, 115 functions, 1,379 tests (1,304 before the Concepcion: the twentieth hull adds a parameter to each); `every_scenario`, 1 function (truth 7-627, every scenario that says she lies at anchor), 1 test. Each function and its count is in `docs/dev/census/step2/marks.csv`. The marks change no test's tier, shard or outcome; they let a later step choose the tests that run over every hull or scenario (`-m every_hull`).

### Line 13: the slow marks moved into the conftest

**Built.** 57 `@pytest.mark.slow` decorators in 18 files moved into `SLOW_TESTS`, one entry a function (a name without its parameters names them all):

- the census's 54 in 16 files: test_captive (2), test_chart (1), test_chart_audit (1), test_company_moved (1), test_court (4), test_far_action (10), test_far_last_list (1), test_known_truths (20), test_mends_126 (3), test_observer (1), test_prize_court (1), test_prize_scenarios (2), test_prizes (3), test_range_audit (2), test_rig_words (1), test_take_up_at_anchor (1);
- and 2 in a seventeenth file newer than the census, tests/test_laid_afloat.py (package 90, fault 38), on the lead's word of 4 December;
- and 1 the trunk brought on 4 December with the Purisima Concepcion, `tests/test_concepcion.py::test_her_helm_as_tuned_holds_truths_6_and_17` ("about 24 s, as the 74's twin is in the slow tier": its reason is kept beside its entry), moved by the same rule, so that the conftest's rule is true of the hash reported. Nothing else in that file changed.

Taking the decorator off left `import pytest` unused in two files, and the lint fails on that (F401). Those two lines went too, the lead accepting it. The two files' whole diffs:

```diff
--- a/tests/test_prize_court.py
+++ b/tests/test_prize_court.py
@@ -9,8 +9,6 @@ from __future__ import annotations
 
 from datetime import date
 
-import pytest
-
 from freesail import units
 from freesail.combat import action
 from freesail.world import prize_court as PC
@@ -346,7 +344,6 @@ def test_a_ship_retaken_by_her_own_nations_cruiser_is_restored_with_salvage_to_t
 # -- the far court ---------------------------------------------------------------------------------
 
 
-@pytest.mark.slow
 def test_a_far_prize_in_her_goals_road_is_sentenced_on_her_record():
--- a/tests/test_prize_scenarios.py
+++ b/tests/test_prize_scenarios.py
@@ -11,8 +11,6 @@ from __future__ import annotations
 import json
 from pathlib import Path
 
-import pytest
-
 from freesail import units
 from freesail.api.readings import director_readings
 from freesail.world import captive as C
@@ -139,7 +137,6 @@ def _by_order(w, description: str, nation: str, position, goal: str, intent: str
-@pytest.mark.slow
 def test_a_passage_with_the_player_taken_and_the_parole_exchanged_replays_by_both_roads():
@@ -179,7 +176,6 @@ def test_a_passage_with_the_player_taken_and_the_parole_exchanged_replays_by_bot
-@pytest.mark.slow
 def test_a_far_fights_passage_replays_by_both_roads_to_the_same_records():
```

In each file the `import pytest` line and the blank line after it went (the formatter wants none left between the two blocks of imports), and the decorators; nothing else. The reader counted every changed line of the test files but the conftest: on 04fd343, 61 removed and 0 added in 18 files (57 decorators, and the two lines in each of these two files).

Proof: the inventory before and after holds the same 10,764 ids with the same tier (and the 9 the trunk brought, fast), and no skip or xfail mark changed (`compare-fast.csv`, `compare-slow.csv`, column `tier_before`, `tier_after`).

### Line 14, the harness half: the process's state put back

**Built.** Two autouse fixtures in `tests/conftest.py` put back the two things the game keeps for the life of the process: the stations' actors (`core.events.STATION_ACTORS`) and the readings' state by a world's id (`world.reports._STATE_CACHE_BY_ID`).

- *Module scope.* At each module's start and end, the stations go back to the import state and the cache is emptied.
- *Per test.* After each test, both go back to what they were at the test's start. A module-scoped fixture's world is built before a function-scoped autouse fixture runs, so its stations and cache are in that snapshot and are kept.
- *Why not a clear before each test.* That would take away the stations of worlds that module fixtures had already built.

The lead's three questions:

- **(a) What "import state" is.** At the conftest's import the set is empty: no test module has been imported yet. But a game module may build a station at its own import: `freesail/agents/consent.py:178`, `CONSENT_STATION = Station("consent", …)`, adds "the consent". Its import came in the collection, through `tests/test_agent_api.py:27`. My first form took a snapshot at the conftest's import, and so took "the consent" away at every module's start. That was found by tracing every `Station.__post_init__` during a collection, and mended before any "after" run. The import state is now read from the game's modules themselves: every `Station` held at module level by an imported `freesail.*` module, read again whenever the process has imported more. Those stations are never taken away, whether their module was imported in the collection or in a test. A test module that registers stations at its own import would lose them at each module's start; there is none (the trace above found only consent.py).
- **(b) No fixture wider than a module.** There is no session- or package-scoped fixture anywhere in `tests/` (no `scope="session"` or `"package"`), and no `pytest_plugins`. The installed plugins (xdist, timeout, anyio) give no fixture that builds a world. One test asks for a module-scoped fixture by name inside its body: `tests/test_lateen_whole.py:3206`, `request.getfixturevalue(fixture)`. Those fixtures return a save's bytes, and the test builds its world from them in its own body, so the stations it needs are added in the test.
- **(c) The fast tier's wall, and the outcomes with the fixture in.** The outcomes: the fixture was in every "after" run, and no outcome differs from the baseline in either tier ("The proof"). The wall here, the fast tier in its two halves: 2,616 + 2,287 = 4,903 s before, 2,800 + 2,710 = 5,510 s after (+12%). Summed over the tests both sides ran, the junit times rose from 18,993 to 21,668 test-seconds. The rise is in the long tests of no group (18,053 to 20,895 s; truth 69, 392 to 491 s). The grouped tests fell, from 940 to 773 s, their worlds now built once. An emptied cache would cost a test its first readings again; but the tests that rose are tests of no group, whose worlds are not shared with another test, so there is little for the put-back to take from them. Two of them were timed alone on three trees (the baseline, the trunk's own tip 42ed850f, and the hash reported): 165, 180 and 174 s; 224, 218 and 244 s, within about 10% and in no order. So neither the fixture nor the trunk's engine is shown to slow a test alone. The rise comes with four workers, where the dearest tests now start together (line 4); that it is their contention for the machine is likely and not proven. In the cloud the "checks" shards ran 31 to 66 min ("The cloud runs").

### Line 15: the fast tier sharded in "checks"

**Built**, in `ci.yml`: a matrix of shards 0, 1, 2 on each system (`FREESAIL_SHARD: n/3`). The lint runs once, in the Linux shard 0. With the `slow` input ticked, each shard runs its third of the whole suite (`--slow`), as before but sharded.

The jobs' names change, from `fast tier (ubuntu-latest)` and `fast tier (windows-latest)` to:
- `fast tier, shard 0 of 3 (ubuntu-latest)`, `… shard 1 of 3 …`, `… shard 2 of 3 …`;
- the same three for `windows-latest`;
- `whole suite, shard n of 3 (<os>)` when the `slow` input is ticked.

### A finding inside lines 1 and 2: groups were not whole on a worker

**Found, and mended in the harness on the lead's ruling (option A, 4 December).** Under pytest 9.2.0, `--dist loadgroup` did not keep a group on one worker. Every group's tests were dealt over the workers, and each worker built the group's module worlds again.

- *The cause.* xdist 3.8.0 (the latest) names a grouped test by assigning `item._nodeid = f"{item.nodeid}@{group}"` on its worker (`xdist/remote.py`, `WorkerInteractor.pytest_collection_modifyitems`, line 254). pytest 9.2.0 no longer reads that name: an item's id is its structured `_id` (`_pytest/nodes.py`, `Node.nodeid`, line 290; `_pytest/nodeid.py`). The assignment did nothing, without a word, and the scheduler saw every test as a unit of its own.
- *Since when.* pytest 9.2.0 came out on 2026-10-27, and the cloud installs the latest. Every cloud run since then had its groups spread, the census's step-1 measurements and my baseline among them. Shown on a scratch file of six tests in one group (`-n 2 --dist loadgroup`): under pytest 9.1.1 the ids carry "@one" and all six run on one worker; under 9.2.0 they have no suffix and go to both.
- *The mend* (`tests/conftest.py`, "A group whole on one worker, under pytest 9.2"). It acts only on an xdist worker, only under loadgroup, and only on a test with an `xdist_group` mark whose id lacks the suffix. It gives exactly the suffix xdist would have given (every mark's name, sorted, joined by "_"). It never fails a collection: if the private names it needs are not there, the item stays as it is, which is the behaviour before the mend.
- *The check.* At the end of every run under xdist with loadgroup, the controller prints one line: `xdist groups: N whole on one worker, M split (…); ids given their group's suffix by tests/conftest.py: K`. That line found a second fault the same day, below.
- *A second fault, under any pytest.* The conftest named a group made by a parametrised module fixture `file::fixture[1]`. xdist reads a test's group only where no "]" follows its "@" (`xdist/scheduler/loadgroup.py`, `_split_scope`), so those groups ran split under pytest 9.1.1 as well. Two groups had such names, `test_studding.py::brought_up[0]` and `[1]` (two slow tests each). They are now named `…brought_up#0` and `#1`.
- *Ids in the logs and junit files.* Under xdist a grouped test's id again carries its group: `tests/test_x.py::test_y[2]@test_x.py::day`, as before 27 October. A `-rf` or `-rs` line names it so. To run that one test alone, drop everything from the "@": `python -m pytest "tests/test_x.py::test_y[2]"`. The timing table's keys, the inventories, and `tools/test_census.py`'s `timings` and `compare` all read an id without its suffix; the junit reader knows both pytest 9.1's and 9.2's spelling of a suffixed id (9.2 writes `test_y[2]@g]`, with a "]" of its own).
- *Proof, under both pytests the census names*, on one shard of the real suite (`FREESAIL_SHARD=0/12`, the fast tier, 4 groups), `-n 4 --dist loadgroup` (`mend-proof.csv`), each run's own summary line:
  - pytest 9.2.0, the mend switched off in a scratch copy: `0 whole on one worker, 4 split (test_anchor.py::brought_up, test_bellerophon.py::her, test_bilander.py::her, test_in_world.py::kings_ship); … by tests/conftest.py: 0` (651 s);
  - pytest 9.1.1, the mend in: `4 whole on one worker, 0 split; … 0` (the mend does nothing; 611 s);
  - pytest 9.2.0, the mend in: `4 whole on one worker, 0 split; … 37` (591 s).
  Every run here and in the cloud since the mend printed `0 split`, but the one that found the second fault below.
- *Could a split group fail the cloud job?* Yes, without a new test and without touching a test's verdict. The controller's summary hook could set the session's exit status to failed when any group is split, as `pytest_sessionfinish` may (`session.exitstatus`). Not built: step 3 decides.

What it does to the census's figures:

- "81 of 97 groups split across shards": a shard-level count under the old shard rule, read from the collection. It does not depend on xdist and was measured correctly. Under the new rule it is 0.
- "1.2 to 1.6 core-hours of worlds built again": the pieces of a group in other shards, each charged its builds. It does not count the further builds inside a shard, where the group was also spread over the workers, so the waste was greater than the census said, by an amount not measured. The cloud run before the mend and the one after it give one measure: the grouped tests cost 295 test-minutes in run 1 (groups whole by shard, spread over workers) and 191 in run 2 (whole on a worker), so about 1.7 core-hours a run were spent on worlds built again inside the shards, beyond the census's figure. `gate_5c_cruise` alone went from 65.2 to 25.1 min, `gate_5a_day` from 35.6 to 9.7.
- The shard model's "35 min or more" and its floor (`range_audit::sampled` 27.3 min, `gate_5c_cruise` up to 32.4 min) assumed a group runs whole on one worker. Measured with groups spread, its inputs (each test's time with its builds) are each worker's builds, not one.

### Not built (as the brief says)

Lines 3, 7 and 8, and line 14's game half.

## release.yml and downloads.yml

Neither file is edited. `release.yml` runs the suite in 6 shards (`the suite, shard n of 6`) with `FREESAIL_SHARD`, so it takes the new rule through the conftest. Its shards' union is still the whole: it runs `FREESAIL_SHARD=i/6` with `--slow -m "not pace"`, the six shards of `inventory --verify-shards` on the hash reported (10,912 tests, 0 in no shard, 0 in two; the pace tests are in the shards' collections and left out by `-m` in both workflows alike). It does not get `-rfEs`, the timeout or the junit artifacts. `downloads.yml` runs no tests. The bundle locks (`tools/bundle/locks/`) leave out the dev extras, so neither new floor changes a lock.

## The proof: the same tests, the same outcomes

Before: 2e06c38f. After: 36e56e9f (the trunk merged at 42ed850f) and 04fd343c (merged again at 6e5039c3, the Purisima Concepcion). Every run here, as "What was measured" says.

| | before, 2e06c38f | after, 36e56e9f | after, 04fd343c |
|---|---|---|---|
| tests collected with `--slow` | 10,764 | 10,773 | 10,897 |
| fast tier, two halves | 10,015 passed, 8 skipped, 1 xfailed | 10,024 passed, 8 skipped, 1 xfailed | 10,139 passed, 8 skipped, 1 xfailed, **1 failed** (truth 7-284) |
| its walls | 2,616 + 2,287 s | 2,800 + 2,710 s | 3,215 + 3,374 s |
| the whole suite but pace, six shards | 10,729 passed, 8 skipped, 12 xfailed | 10,738 passed, 8 skipped, 12 xfailed | 10,861 passed, 8 skipped, 12 xfailed |
| its walls | 2,088, 2,730, 3,843, 3,016, 2,049, 3,087 s | 2,304, 2,303, 2,468, 2,794, 2,652, 2,594 s | 2,539, 2,652, 2,802, 2,781, 2,681, 2,818 s |

- **Test by test** (`compare-fast.csv` and `compare-slow.csv` at the root of `docs/dev/census/step2/` for 36e56e9f, `merged/compare-*.csv` for 04fd343c, written by `tools/test_census.py compare` from the inventories and the junit files):
  - On 36e56e9f, every one of the 10,764 tests has the same tier and the same outcome, a skip's reason the same.
  - On 04fd343c, the same for the 10,755 tests both sides hold, in both tiers, but one: truth 7-284 in the fast tier (below). It passed in the slow shards.
  - 9 ids were renamed by the Concepcion's merge: 3 of `test_laid_afloat.py`'s parameters, taken from the ships' data; 5 of `test_primer.py`'s, line numbers in a page that merge changed; and `test_schooner_mast.py`'s guard, "nineteen files" become "twenty".
  - Every new id that ran passed: 9 the first merge brought (9a877dd, the ships' engine's list of five), 133 the Concepcion's (9e116df), 141 of the 142 run here. The one not run is the Concepcion's pace test (`test_concepcion.py::test_truth_7_739_three_of_her_crewed_hold_the_crewed_floor`), the pace tests being run in the cloud's own job alone. Each id is in `merged/ids-by-merge.csv` with its merge. Of the Concepcion's 7 new `test_laid_afloat.py` ids, 3 are the renamed ones and 4 are new cases (Lorient and Rochefort).
- **Truth 7-284**, `tests/test_known_truths.py::test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge`, failed once in 04fd343's first fast half: `assert now < 1.25 * then`, with now 0.0170 s and then 0.0122 s. Run alone five times on each tree as the brief says, it passed five of five on 2e06c38f and five of five on 04fd343c. It is the census's clock test; not mended (found and not mended, below).
- **The halves and the shards.** On each side every test of the fast tier is in one of the two halves and one only, and the six shards together are the whole suite but the pace tests. The halves were cut by the old rule before and by the new one after, so a test kept different company in its process; none changed its outcome for that.
- **The other clock-and-order tests** (the brief's and the lead's of 4 December, seven in all): truth 7-284 as above; in `tests/test_mcp_server.py` "a say that waits in vain", "a held call sends progress" (slow) and `test_a_continued_stand_by_shows_since_when_and_the_notable_lines_and_a_say_ends_it`; `tests/test_pictures.py`'s two; `tests/test_replay.py::test_the_fingerprint_is_of_the_code_and_the_data_and_not_of_the_line_endings`. Each of the other six passed in every run here.
- **The pace tests** were run in neither tier here, as the census ran them: they run in the cloud's own job, green in both cloud runs.
- **The scope.** `git diff` from each trunk merged to the work on it, under `freesail/`, `data/` and `client/`, is empty. In the test files only the 57 decorators and the two files' two import lines were removed (the reader's count).

## The cloud runs

Every job's wall is in `docs/dev/census/step2/cloud-runs.csv`. All on this branch; no other branch's workflow was started, re-run or cancelled.

**"Whole suite", dispatched twice of the three allowed.**

| shard | run 1 (47236987086, 8d9667d: table v0, groups spread) | run 2 (47315498038, c38690a: table v1, groups whole) | the census's model | today's median (max) |
|---|---|---|---|---|
| 0 | 54.0 min | 43.7 min | 35 or more | 40 (71) |
| 1 | 63.1 | 45.9 | | 65 (105) |
| 2 | 52.6 | 76.1 | | 63 (97) |
| 3 | 79.8 | 57.9 | | 44 (68) |
| 4 | 50.6 | 48.5 | | 38 (61) |
| 5 | 59.6 | 50.7 | | 37 (68) |
| pace, alone | 7.1 | 7.0 | | |

Both runs green: lint, the six shards, the browser plans and the pace tests (15 passed). In run 2 every shard printed `0 split`. A shard is not the same tests from one column to the next: the rule changed.

- *Run 1* had table v0, made here while the baseline still ran: it had no times for the dearest slow tests of baseline shards 3 to 5, and dealt them at 1 s each. Shard 3 got them (299 test-minutes against 188 to 241).
- *Run 2* had table v1, made from run 1's junit artifacts. Its shard 2 measured 295 test-minutes where the table said 221; shards 0 and 1, 166 and 176. Two causes, measured:
  1. *v1 overcosts the groups.* It was timed with the groups spread over workers, each worker building their worlds. Whole on a worker they cost far less (`gate_5c_cruise` 65.2 to 25.1 min), so the shards that took the dearest groups (0 and 1) were dealt too little else.
  2. *The cloud times one test differently from run to run.* Of the 159 tests of no group that took a minute or more in both runs, run 2's time over run 1's was 0.63 at the tenth percentile and 1.52 at the ninetieth (0.56 to 2.39). In run 2's shard 2, one parameter of truth 7-779 b took 804 s against its table's 335, and truth 7-519 929 s against 591.
- *Proposed, not built:* a table refreshed from run 2's artifacts, with the groups costed whole (`tools/test_census.py timings --junit <run 2's six files>`). Scored by run 2's own times it deals six shards of 206 test-minutes each; that is in sample and says nothing of the run-to-run spread. One more timed run is owed before any figure is promised. The third dispatch was kept: a new table now would change the shards under which the proof above was run.

**"Checks" on each push.** Six jobs a push (three shards on each system):

| run | commit | Linux, shards 0, 1, 2 | Windows, shards 0, 1, 2 |
|---|---|---|---|
| 47237098350 | 8d9667d | 61.4, 40.6, 60.5 | 45.7, 64.6, 36.0 |
| 47255328324 | 54b57ec | failed, 32.1, 52.6 | failed, 46.3, 45.7 |
| 47262338617 | ed22f55 | 61.1, 42.4, 58.7 | 66.2, 66.1, 64.4 |
| 47278693848 | 36e56e9 | 60.0, 31.4, 59.9 | 58.3, 34.8, 64.8 |
| **47315499012** | **c38690a** | **42.8, 38.9, 37.6** | **66.1, 61.6, 63.8** |

The failure on 54b57ec was of my own making: my baseline's junit files, committed to keep them, held a test id with a key's shape, and `test_api_door.py`'s scan of the repository failed on them, rightly. They are masked since (`tools/test_census.py mask`). The same shards took 31 to 60 min on Linux at 36e56e9 and 38 to 43 at c38690a, with the same tests: the spread is the runners', not the deal's. Every "checks" job since the mend printed `0 split`.

## The packages in flight

Today: package 90 (the ships' engine, its list of three owed before the tartane's file), package 133 (the handling of today's ships, launched 4 December), package 134 (the anchor's cable, approved, not launched), and the ships' branches that add rows to `tests/test_laid_afloat.py`'s tables. What changes for each when this merges:

- **A slow test is still marked as before.** `@pytest.mark.slow` in a test file still makes a test slow (the conftest reads the mark wherever it comes from); `SLOW_TESTS` in `tests/conftest.py` is the one list the census asked for, and a new slow test belongs there. A branch that touches one of the 18 files near a removed decorator may meet a conflict of one line; `tests/test_laid_afloat.py` lost two decorators and `tests/test_concepcion.py` one, and nothing else.
- **A new test is untimed** and costs 1 s in the deal until the table is refreshed. It can make a shard longer, never leave a test out.
- **A new test over every hull** gets the `every_hull` mark only when its name is added to `EVERY_HULL_TESTS`. Nothing fails if it is not.
- **Grouped tests' ids carry "@group"** in the logs and junit files under xdist again. To run one alone, drop the suffix.
- **The jobs of "checks" have new names** (line 15), and each push runs six jobs where it ran two: 31 to 66 min each in the runs on this branch, where one job took two to three hours (the census).
- **pytest-xdist 3.8 or later and pytest-timeout** come with `pip install -e ".[dev]"`. A computer with an older xdist runs every test as before, without the dearest-first order.
- **A conflict in `tests/conftest.py`** is likely for a branch that adds to `SLOW_TESTS` or `DAY_FIXTURES`: those lists are where they were, and the new code is below them.

## Found, and not mended

- **Truth 7-284 fails under load** (`tests/test_known_truths.py::test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge`): once in 04fd343c's fast tier under four workers, `assert now < 1.25 * then` with now 0.0170 s and then 0.0122 s; alone, five of five on each tree. The lead has put it to the third step as its seventh clock test.
- **The fast tier took 12% longer here after the change** (4,903 to 5,510 s on 36e56e9f), the long tests of no group 16% longer in their summed junit times; timed alone on three trees they did not change (line 14, (c)). The dearest tests now start together on the four workers (line 4); that they slow one another is likely and not proven. In the cloud, "checks" shards on one deal ran from 31 to 60 min on one push and 38 to 43 on another.
- **Table v1 overcosts the groups**, timed while they were spread over workers; a table from run 2 is proposed ("The cloud runs").
- **A timing key is by parameter index**, so a test whose parameters are reordered or inserted among (a new ship in a sorted list of files) keeps a row that belongs to its neighbour until the table is refreshed. It costs balance only.
- **Windows spells some ids differently**: a parameter that is a file path is written with `\` there where Linux has `/` (`data\ships\seventy-four.yaml`). `tools/test_census.py` reads the Linux artifacts, and 41 to 60 cases a Windows shard do not map by name; the table is made from Linux runs only.
- **`EVERY_HULL_TESTS` is a list by name.** The twentieth hull added its parameter to the 115 functions, 1,379 tests now; a function over every file that is not on the list is not marked (truth 7-190, "every armed file's lowest lee port", is one).
- **A split group does not fail a run**; it is printed. How it could, without a new test, is in "A finding inside lines 1 and 2". Not built: step 3 decides.

## For whoever keeps the harness

- **The upstream fault.** pytest-xdist 3.8.0 names a grouped test by assigning `item._nodeid` (`xdist/remote.py`, line 254), which pytest 9.2.0 no longer reads (`_pytest/nodes.py`, line 290: `nodeid` is `str(self._id)`). The mend in `tests/conftest.py` ("A group whole on one worker, under pytest 9.2") steps round it. When a later xdist or pytest gives the suffix itself, every run's summary line will read `ids given their group's suffix by tests/conftest.py: 0` with every group whole. From that day the mend can be taken out.
- **A group's name must not end in "]"** (xdist's `_split_scope`). The conftest names a parametrised fixture's group `file::fixture#n` for that reason.
- **The summary line is the check.** `xdist groups: N whole on one worker, M split`: anything but `0 split` in a cloud log is a fault of the harness.
- **The timing table.** Refresh it from a whole-suite run's six junit artifacts with `python tools/test_census.py timings --junit …`. Untimed or stale rows cost balance only.
- **On Windows a timed-out test ends its shard** (`--max-worker-restart 0`), because xdist's replacement worker waits for ever under loadgroup (`xdist/scheduler/loadscope.py`, `remove_node` puts back finished units).

## A break from outside: opentelemetry-api 1.46.0

- **What.** "checks" run 47401542388 on 02685ab5, the hash first reported, was red in all six jobs: the same 198 tests on Linux and on Windows (59, 65 and 74 by shard), and every job's summary line still read `0 split`. opentelemetry-api 1.46.0, published to PyPI at 17:20 UTC on 4 December, made every argument of `opentelemetry._logs.get_logger` after the name keyword-only. fastapi 0.165.1, the latest, passes them by position (`fastapi/telemetry/_asgi.py`, line 332), so every request to any FastAPI app failed with a `TypeError`.
- **The evidence.**
  - The packages installed by the last green "checks" run (47329065045, on 04fd343c, 11:52 UTC) and by the red run (18:48 UTC) differ in that one line, 1.45.3 to 1.46.0, on both systems.
  - Here, with Python 3.11.18, the 198 ids on 02685ab5: 198 passed under 1.45.3 and 198 failed under 1.46.0. Nine of them (truths 7-600 to 7-613) start the game in a process of its own, and `tests/own_page.py` sets that process's `PYTHONPATH`, so they were run in an environment with 1.46.0 installed.
  - The baseline 2e06c38f fails the same way under 1.46.0. So does a bare FastAPI app of one route.
  - The bundles were not touched: `tools/bundle/locks/*.txt` pin opentelemetry-api 1.45.2.
- **What I did not do.** I did not re-run the jobs: it is not a clock test, and a re-run installs 1.46.0 again. I mended nothing on this branch and pushed nothing.
- **The cap.** The lead put `opentelemetry-api<1.46` in the `server` extra of `pyproject.toml` on the trunk (ed1ddf13). This branch took it by merging the trunk at 0e5c8834 (merge e4c4b27; `pyproject.toml` keeps both sides whole). On that merge, here:
  - pip's resolution of `.[dev,server]` picks opentelemetry-api 1.45.3, where on 02685ab5 it picked 1.46.0;
  - a fresh environment installed from it (Python 3.11.18, fastapi 0.165.1, opentelemetry-api 1.45.3) ran the 198 ids that failed in the cloud: 198 passed;
  - `tools/test_census.py inventory --verify-shards`: 10,912 tests, 0 misplaced, 0 in no shard, 0 in two, 101 groups; every row is that of `reported/inventory.csv` but the header's commit and time;
  - the lint (`ruff check .`, `ruff format --check .`) is clean.

## The hash reported

The commit that carries this report, on the branch `claude/pkg-128-step2` (its hash is in the report's message to the lead, as is its "checks" run, which a document cannot name of itself). It is 04fd343c with the trunk merged once more at d014fa8c (merge ec6ef31: e3fa84f1, the ships' engine's list of four and the fifth, and documents), the timing table and the census brought up to it by `tools/test_census.py`, and documents; then the trunk merged at 0e5c8834 (merge e4c4b27: the cap on opentelemetry-api, ed1ddf13, and documents; no test and no ship), and this report's two slips and its section "A break from outside" written in.

What ran on which hash:

- **Both tiers whole, here: on 04fd343c** (and on 36e56e9f before it): the fast tier in two halves, the whole suite but pace in six shards, compared test by test with the baseline and read by the checking reader ("The proof").
- **On the hash reported, here** (the lead's ruling of 4 December, option C), run on its tree before the cap's merge, which changed only `pyproject.toml`'s `server` extra and documents; what ran on the merge itself is in "A break from outside":
  - the lint (`ruff check .`, `ruff format --check .`), clean;
  - the three test files the last merge changed (`test_lateen_whole.py`, `test_laid_afloat.py`, `test_yard_level.py`), fast and with `--slow`, `-n 4 --dist loadgroup`: fast, 733 passed in 271 s; with `--slow`, 776 passed in 1,315 s; each run's summary line `xdist groups: 6 whole on one worker, 0 split; ids given their group's suffix by tests/conftest.py: 399`, the mend acting;
  - the machinery: `tools/test_census.py inventory --verify-shards` (10,912 tests; 0 misplaced, 0 in no shard, 0 in two, 0 not in the unsharded collection; 101 groups, each in one shard; `reported/`), `timings` (the table brought up to the merge), and the summary line of the runs above;
  - `python -m pytest tests/test_api_door.py -q -p no:cacheprovider` (Python 3.11.18): 19 passed, on the tree with this report in it (its scan of every file of the repository included).
- **On the hash reported, in the cloud:** "checks", the fast tier whole in three shards on Linux and on Windows: named in the report's message.
- **The whole suite in the cloud:** run 2 (47315498038) on c38690a5, green; the lead's run on the staged tree is the proof for the hash reported.

The merge e3fa84f1 brought 15 new ids (12 in `test_lateen_whole.py`, 3 in `test_laid_afloat.py`, the seventy-four's three cases back under their names) and no slow mark; `reported/ids-by-merge.csv` lists them. The ids of the two merges before are in `merged/ids-by-merge.csv`.
