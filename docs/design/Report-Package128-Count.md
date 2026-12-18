# Package 128, the count outside pytest and the nightly: the report

The lead's ask of 2026-12-18 (14:55), a small hash of its own built on part A and on the gaps hash (branch `claude/pkg-128-count`). It changes the shared core: two workflows, the census tool, the workflows' guard, one new test file. No line of the game. Python 3.11.

## Why

Carried fault 140's last road: `--collect-only` (or a `-k`, an `--ignore`, a `--deselect`) written into `pyproject.toml`'s `addopts` or into `PYTEST_ADDOPTS` stops tests running, the guards among them, and the run is green. Nothing inside pytest can hold the options against the word that stops tests reading anything. Since the owner's word of the same day a merge leans on the fast tier having truly run.

## (a) The count

**The tool.** `python tools/test_census.py ran --tier fast|whole|slow|pace --junit FILE...` collects the tier's tests itself, in its own process, by the tier's own words, with the project's `addopts` set aside (`-o addopts=`) and `PYTEST_ADDOPTS` and `PYTEST_PLUGINS` taken out of the environment; with `FREESAIL_SHARD` as the job has it, the shard's share. It then fails unless the junit file holds those tests, every one and no other, and at least one. With `--together` it takes several files against the whole tier and fails also on a test in two files. Collection takes about 35 seconds here for a tier.

**In each test job**, a step after the tests, run whatever the tests' step did unless the run was cancelled, its failure the job's (the pace tests' job is informative, so its count is too): the fast tier's shards (`fast-tier.yml`, so the push check on both systems and the whole suite's Windows fast job), the whole suite's slow shards, the pace tests (which now write a junit file) and the browser plans (the one file).

**A closing job for the shards together** (`together`), in both files: after the shards, unless the run was cancelled, on the shards' own system, the shards' junit files fetched and the whole tier asked of them: every test of one whole collection of the tree in exactly one shard's file. It is not the larger half: one job of a checkout, an install and one collection per system, some two minutes beside shards of forty to a hundred and forty.

**The release too** (the lead's word of 15:22: a gate cut is where "the tests truly ran" matters most). `release.yml`'s shape took the same step: its six shards now write a junit file each, count it, and keep it as an artifact named `suite-junit-shard-N` (apart from `download-*`, which the release gathers and publishes); a closing job asks the suite whole of the six; and the release waits on that job as well as on the shards. Its actions are pinned by commit as that file's are, with the pins the repository already uses.

**Shown here.** On the tree the fast tier's first half ran on (266483b7): its junit file against its collection, 5,950 chosen, 5,950 cases, every one once (the grouped tests' names among them). One shard of one long test, right shard: passes; the same file against another shard: fails, naming thirty chosen and not run and one run and not chosen. **Not shown here:** the steps on a runner. The push check on this branch runs the fast tier's steps and its closing job on Linux; the whole suite's steps and the Windows side are first run by the lead's whole run on the stage.

## (b) The nightly

`whole-suite.yml` on the schedule every night at 05:17 UTC, the trunk alone (a schedule runs on the default branch), in place of the Saturday run: the six slow shards on Linux and on Windows, each running both tiers without the pace tests, the pace tests on both, the closing job on both. The fast tier's Windows job is not run beside them: the Windows slow shards already run those tests. The lint and the browser plans' own job stay a dispatch's (every shard has a browser; a push is linted). The night's concurrency group is its own (the event's name is in the group's), so it neither cancels a dispatch nor is cancelled by one.

**Left out, as allowed:** a night skipping itself when the trunk has not moved since the last green night. It is not a line or two: the last green night's commit asked of the API, five trees compared, in a job of its own that every other job then waits on.

## Held

- `tests/test_workflows.py`: the count step whole in each job (its name, `always()`, its command as the runner is given it for each tier and shard, changed copies refused), each closing job whole (its `needs`, condition, system, steps, the artifacts' pattern, the command), the jobs' sets, the pace tests' and browser plans' commands with their junit files, the schedule, the systems by the event, the concurrency group.
- `tests/test_ran.py`, new: what the tool compares, by files written for it (a test left out, none run, one not chosen, one in two files, twice in one file is one, a grouped test's spelling); that its own collection sets both kinds of options aside and puts the environment back; the tiers' words; and the whole road by real runs of one small file: the run as it should be passes the count, and by five roads that leave tests out (`--collect-only` in each kind of options, a `-k` matching nothing, a `--deselect` of one test in each kind) pytest is green and the count fails and says why. A junit file never written fails the count.
- Changed copies, `docs/dev/census/step3/changed-copies-count.tsv`: forty: twenty-one of the first form, six of the release's file, seven after the reader, three of the browser on the fast tier, three of the skips meant on Windows. Thirty-nine killed. One survives and is the same in effect (a file of no cases is already failed as "chosen and not run" or as "the collection chose no test").

## A reader other than the builder (on e67a2501, the first form)

The reader ran the tool on a made-up file of thirty-seven odd tests (parameters holding `::`, brackets, a backslash, a quote, `@`; classes; skips and expected failures; a setup error; a teardown error) under two workers, and on a real shard of forty-six: the names matched every time. It changed twenty-four copies of the workflows, twenty-three killed. What it found, and what was done:

- **A run whose tests' bodies never ran passed the count** (must): `--setup-only` and `--setup-plan` write a case for every test and run none; pytest says "no tests ran" and exits 0. Mended: the junit file's own count of tests run (`<testsuite tests="...">`) must equal its cases. In every real file here the two agree (the fast half of 5,950; run 278's nine files, Windows' three among them); under those two options it says 0. Two real runs added to the roads.
- **A hidden options file beats the project's and nobody saw it** (must): `.pytest.ini`, `pytest.toml` and `.pytest.toml` are read before `pyproject.toml`; the guard forbade only three other names. Mended: all six names forbidden at the root, and a conftest above the tests' own, and the tests' folder has the one conftest.
- **Only two keys of the project's options were pinned** (should): `python_files` there shrank the suite to ten tests and passed. Mended: the table's keys are exactly three.
- `PYTEST_PLUGINS` is taken out of the tool's environment too. The count steps run after a failed tests' step and not on a cancelled run (`!cancelled()` for `always()`: a push overtaken by the next no longer spends a collection). A junit file named from another directory is found. The lint's and the browser plans' "not on the schedule" are held. One stale comment corrected.
- Left as it is: a module skipped whole at its import (`importorskip`) is written to the junit file under the module's name, and the count fails it as "run and not chosen" with the module's name: failing is right, since its tests ran nowhere, and the words name the wrong thing. Every such package is in the workflows' install today.

## A browser on the fast tier's shards (carried fault 145, the lead's of 18 December, 17:12)

The cloud's fast tier installed no browser, and eleven fast tests of the harbour's page and the ship's view skipped on each system, aloud and failing nothing; since the owner's word of the same day the fast tier is what gates a merge. `fast-tier.yml`'s shards now install one as the whole suite's do, and the same guard runs after the tests: no test skipped in a file that names Playwright.

**Measured**, run 50346758103 (the push check's workflow started by hand on this branch at ec21ffef with Windows on; six shards and the two closing jobs):

| | Linux (ubuntu-latest) | Windows (windows-latest) |
|---|---|---|
| the browser's install, each shard | 17, 18, 20 s | 208, 209, 211 s |
| the guard's step | 0 to 1 s | 0 to 1 s |
| the ship's view's tests and the harbour's in-browser tests, eighteen cases over the three shards (the eleven that skipped among them), summed | 171 s | 299 s |
| the count's step, each shard | 26, 31, 39 s | 52, 53, 54 s |
| the closing job, whole (its collection) | 106 s (57 s) | 204 s (106 s) |
| a shard's tests' step | 2,143 to 3,545 s | 4,221 to 4,489 s |

So a browser costs a Linux shard some twenty seconds and its share of three minutes of tests; a Windows shard three and a half minutes of install and its share of five minutes of tests, on shards of seventy-five minutes: about a twentieth. It is in on both systems; the lead rules on Windows with these figures.

**All of the tests that skipped ran and passed on both systems**: none failed on Windows, where none had run on the cloud before.

**What the run found besides, both mended in this hash and neither re-run on Windows** (the lead's whole run on the stage is the next Windows run):
- *A test of mine failed on Windows*: `test_every_run_is_given_the_same_two_words_by_the_projects_own_options` compared `tests\\conftest.py` with `tests/conftest.py`. My mistake, a path written with the system's separator; it compares the path in its one spelling now. It was the only failure of the run (Windows shard 2: 1 failed, 4,600 passed).
- *The guard met skips that are meant.* On Windows shards 1 and 2 it failed on three cases of `tests/test_downloads.py` (two tests, one with two parameters): the downloads' tests of the smoke trial, which drive a bash launcher and are skipped on Windows by their own mark, "the trial's launcher is bash". Their file names Playwright for another test's sake and came to the trunk after the guard was written; the whole suite's Windows shards would have met the same. The guard's own rule is "any skip in such a file fails, whatever its words; a test that skips for a reason of its own belongs in another file". That file is another package's, so instead: those two tests, by their function and their exact words, on Windows alone, are let by and named in the log (`MEANT_SKIPS_ON_WINDOWS` in the tool); a test holds that the list is exactly the file's two marks, and that the same skip on Linux, under other words, of another test or in another file still fails. On the run's own three Windows files the guard now finds nothing unexplained and names the three. **This lets something by that the guard did not, and it is the lead's to rule**: the other course is to move the two tests to a file that names no browser.

**Seen besides, not this hash's:** the three Linux shards' tests' steps were 2,143, 3,545 and 2,681 s: the fast tier is dealt unevenly (the cases' seconds sum to 8,209, 13,673 and 10,343). The timing table's rows are the slow shards' of run 278 and the trunk's newer tests have none; a refresh from a run of the merged tree evens it. The dearest "fast" tests in it: truth 69 at 870 s, truth 7-623 at 675 s, truth 7-178 at 502 s.

**The closing job ran for the first time on a runner, on both systems, and passed**: the three shards' files against the whole fast tier.

## What the count cannot see, said plainly

The tool's own collection shares with the run everything but the two kinds of options and the plugins' variable. So it does not see: a change to `tests/conftest.py` (its lists, what is slow or pace, the deal, a deselection of its own) or a new conftest; a skip or an expected failure added by any road (a skipped test is in the file and counts as run); a plugin installed with a dependency; a plugin that makes a test's call do nothing. The first is held by the lists' guard and the conftest's own tests, the deal by the closing job (a bad deal leaves a test in no shard or in two); the rest by reading.

## Open

- The slow shards' steps, the pace tests', the browser plans' and the release's have not run on a runner until the lead's whole run; the fast tier's have, on both systems.
- A night is never skipped.
- The count costs each test job one more collection (about 35 s here; more on a Windows runner).
