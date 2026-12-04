# Package 128, step 2: the harness

This step builds the census's step 2 (docs/design/Report-Package128-Census.md, section G) in the harness alone: `tests/conftest.py`, the two test workflows, `pyproject.toml`, a timing table, `tools/test_census.py`, and the slow marks moved out of seventeen test files. No line under `freesail/`, `data/` or `client/` changed, and no test's body. The same tests have the same outcomes before and after (section "The proof"). The tables behind every figure are in `docs/dev/census/step2/`.

## What was measured, on what

- **Before.** The branch's start, `2e06c38f` (the trunk then), before any change. Its tables and junit files are in `docs/dev/census/step2/before/`.
- **After.** The hash reported, `[PENDING: hash]`: my work with the trunk merged at `[PENDING: trunk hash]`. Its tables are in `docs/dev/census/step2/after/`.
- **The machine.** A cloud container of 4 cores, Linux, Python 3.11.18 in a virtual environment outside the checkout, pytest 9.2.0, pytest-xdist 3.8.0. The container's own Python is 3.13; it was not used for any run reported. A second environment with pytest 9.1.1 served the checks across pytest versions.
- **How the tiers were run here.** Always `python -m pytest -n 4 -p no:cacheprovider -rfEs --durations=0 --junitxml=…`, as the census did. The fast tier was run in two halves, `FREESAIL_SHARD=0/2` and `1/2`, because one whole run is longer than the two hours a tracked task may last. The halves' ids together are the whole tier, checked by id. The slow tier was run as the cloud runs it, six shards one after another (`FREESAIL_SHARD=i/6 --slow -m "not pace"`), each holding its share of the fast tests too.
- **The cloud.** Two runs of "whole suite" on this branch, dispatched by me (`[PENDING: run ids]`), and the runs of "checks" on its pushes. No workflow on any other branch was started, re-run or cancelled.

[PENDING: who read what]

## The ten things that matter most

[PENDING]

## Section G, step 2: each line

### Line 1: the shard filter after the groups are made

**Built**, in `tests/conftest.py`, `pytest_collection_modifyitems`. The groups are made first (`_group_by_shared_fixtures`), then the shards are dealt from units: a group whole, or a test of no group. A group is never in two shards. Proof: the six shards' collections (`FREESAIL_SHARD=i/6`, collect only) hold every test of the unsharded collection once and only once, and every group's tests in one shard (`[PENDING: table]`).

### Line 2: the shards dealt by measured time

**Built.** The units are dealt dearest first, each onto the shard with the least time so far (ties by the unit's name, then the lowest shard), from a committed table, `tests/timings.csv`. A unit's cost is the sum of its tests' seconds, in whole centiseconds. A test not in the table costs 1 s and is dealt like any other: it is never left out. Under xdist each worker then runs its units dearest first (line 4).

- *The table.* One line a test: `seconds,key`, with a header saying what run it came from. `[PENDING: rows]` rows, `[PENDING: size]`. Written by `python tools/test_census.py timings --junit <the six shards' junit files>`, which keeps an old value for a test still collected that no file timed and drops a test no longer collected.
- *What a missing or stale row costs.* Nothing but balance. A test missing from the table counts as 1 s; a stale row counts its old time. Either can only make one shard longer than the others; neither can leave a test out or put it in two shards.
- *The version.* v0 came from my baseline's junit files on this machine, and had no times for the slow tests of shards 3 to 5 that were still running then. v1 is from the cloud's run 47236987086 (the six shards' junit artifacts, ubuntu-24.04), and times every test but the 15 pace tests. It is the table reported.
- *The figure.* `[PENDING: cloud run 2 walls beside the model and today's]`.

### Line 4: the fast tier dearest first

**Built**, by the same rule: on an xdist worker the items are put in the units' order (dearest first), and `pytest_configure` turns off xdist's own reordering (`--loadscope-reorder`, which sorts the units by their number of tests). Without workers the order is the files' as before.

- *The xdist option.* `--loadscope-reorder` and its `--no-` form came with pytest-xdist 3.8.0. In 3.5.0, 3.6.0, 3.6.1 and 3.7.0, `LoadScopeScheduling.schedule` always sorts the units by their number of tests. The dev extras now say `pytest-xdist>=3.8`, so the cloud (which installs `.[dev,server]`) and the owner's computer get it. With an older xdist the conftest does not fail: it sets the option only where it exists. Every test still runs; only the dearest-first order is lost.

### Line 5: a key independent of pytest's version

**Built.** A test's key (`timing_key`) is its node id up to the parameters, then the index of each parameter it takes, by name, sorted (`[a=0,b=2]`). It does not use pytest's spelling of parameter ids. Proof, collected under pytest 9.1.1 and 9.2.0 with the table: 24 ids are spelt differently, the keys are the same set, and no test moves shard, tier or group (`[PENDING: table]`).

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

**Built.** Both are put on by name lists in `tests/conftest.py` (`EVERY_HULL_TESTS`, `EVERY_SCENARIO_TESTS`), registered in `pyproject.toml`. `every_hull`: `[PENDING]` functions, `[PENDING]` tests. `every_scenario`: 1 function, 1 test. The lists are in `docs/dev/census/step2/marks.csv`. `[PENDING: check counts on final]`

### Line 13: the slow marks moved into the conftest

**Built.** 56 `@pytest.mark.slow` decorators in 17 files moved into `SLOW_TESTS`, one entry a function (a name without its parameters names them all):

- the census's 54 in 16 files: test_captive (2), test_chart (1), test_chart_audit (1), test_company_moved (1), test_court (4), test_far_action (10), test_far_last_list (1), test_known_truths (20), test_mends_126 (3), test_observer (1), test_prize_court (1), test_prize_scenarios (2), test_prizes (3), test_range_audit (2), test_rig_words (1), test_take_up_at_anchor (1);
- and 2 in a seventeenth file newer than the census, tests/test_laid_afloat.py (package 90, fault 38), on the lead's word of 4 December.

Taking the decorator off left `import pytest` unused in two files, and the lint fails on that (F401). Those two lines went too, the lead accepting it. The two files' whole diffs:

[PENDING: diffs]

Proof: the inventory before and after has the same ids and no test in another tier (`[PENDING]`).

### Line 14, the harness half: the process's state put back

**Built.** Two autouse fixtures in `tests/conftest.py` put back the two things the game keeps for the life of the process: the stations' actors (`core.events.STATION_ACTORS`) and the readings' state by a world's id (`world.reports._STATE_CACHE_BY_ID`).

- *Module scope.* At each module's start and end, the stations go back to the import state and the cache is emptied.
- *Per test.* After each test, both go back to what they were at the test's start. A module-scoped fixture's world is built before a function-scoped autouse fixture runs, so its stations and cache are in that snapshot and are kept.
- *Why not a clear before each test.* That would take away the stations of worlds that module fixtures had already built.

The lead's three questions:

- **(a) What "import state" is.** At the conftest's import the set is empty: no test module has been imported yet. But a game module may build a station at its own import: `freesail/agents/consent.py:178`, `CONSENT_STATION = Station("consent", …)`, adds "the consent". Its import came in the collection, through `tests/test_agent_api.py:27`. My first form took a snapshot at the conftest's import, and so took "the consent" away at every module's start. That was found by tracing every `Station.__post_init__` during a collection, and mended before any "after" run. The import state is now read from the game's modules themselves: every `Station` held at module level by an imported `freesail.*` module, read again whenever the process has imported more. Those stations are never taken away, whether their module was imported in the collection or in a test. A test module that registers stations at its own import would lose them at each module's start; there is none (the trace above found only consent.py).
- **(b) No fixture wider than a module.** There is no session- or package-scoped fixture anywhere in `tests/` (no `scope="session"` or `"package"`), and no `pytest_plugins`. The installed plugins (xdist, timeout, anyio) give no fixture that builds a world. One test asks for a module-scoped fixture by name inside its body: `tests/test_lateen_whole.py:3206`, `request.getfixturevalue(fixture)`. Those fixtures return a save's bytes, and the test builds its world from them in its own body, so the stations it needs are added in the test.
- **(c) The fast tier's wall, and the outcomes with the fixture in.** `[PENDING]`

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
- *Proof, under both pytests the census names* (`[PENDING: table]`).
- *Could a split group fail the cloud job?* Yes, without a new test and without touching a test's verdict. The controller's summary hook could set the session's exit status to failed when any group is split, as `pytest_sessionfinish` may (`session.exitstatus`). Not built: step 3 decides.

What it does to the census's figures:

- "81 of 97 groups split across shards": a shard-level count under the old shard rule, read from the collection. It does not depend on xdist and was measured correctly. Under the new rule it is 0.
- "1.2 to 1.6 core-hours of worlds built again": the pieces of a group in other shards, each charged its builds. It does not count the further builds inside a shard, where the group was also spread over the workers, so the waste was greater than the census said, by an amount not measured. The cloud run before the mend and the one after it give one measure, `[PENDING]`.
- The shard model's "35 min or more" and its floor (`range_audit::sampled` 27.3 min, `gate_5c_cruise` up to 32.4 min) assumed a group runs whole on one worker. Measured with groups spread, its inputs (each test's time with its builds) are each worker's builds, not one.

### Not built (as the brief says)

Lines 3, 7 and 8, and line 14's game half.

## release.yml and downloads.yml

Neither file is edited. `release.yml` runs the suite in 6 shards (`the suite, shard n of 6`) with `FREESAIL_SHARD`, so it takes the new rule through the conftest. Its shards' union is still the whole: `[PENDING: collect-only proof]`. It does not get `-rfEs`, the timeout or the junit artifacts. `downloads.yml` runs no tests. The bundle locks (`tools/bundle/locks/`) leave out the dev extras, so neither new floor changes a lock.

## The proof: the same tests, the same outcomes

[PENDING]

## The cloud runs

[PENDING]

## The packages in flight

[PENDING]

## For whoever keeps the harness

- **The upstream fault.** pytest-xdist 3.8.0 names a grouped test by assigning `item._nodeid` (`xdist/remote.py`, line 254), which pytest 9.2.0 no longer reads (`_pytest/nodes.py`, line 290: `nodeid` is `str(self._id)`). The mend in `tests/conftest.py` ("A group whole on one worker, under pytest 9.2") steps round it. When a later xdist or pytest gives the suffix itself, every run's summary line will read `ids given their group's suffix by tests/conftest.py: 0` with every group whole. From that day the mend can be taken out.
- **A group's name must not end in "]"** (xdist's `_split_scope`). The conftest names a parametrised fixture's group `file::fixture#n` for that reason.
- **The summary line is the check.** `xdist groups: N whole on one worker, M split`: anything but `0 split` in a cloud log is a fault of the harness.
- **The timing table.** Refresh it from a whole-suite run's six junit artifacts with `python tools/test_census.py timings --junit …`. Untimed or stale rows cost balance only.
- **On Windows a timed-out test ends its shard** (`--max-worker-restart 0`), because xdist's replacement worker waits for ever under loadgroup (`xdist/scheduler/loadscope.py`, `remove_node` puts back finished units).

## The hash reported

[PENDING]
