# Package 128, the count outside pytest and the nightly: the report

The lead's ask of 2026-12-18 (14:55), a small hash of its own built on part A and on the gaps hash (branch `claude/pkg-128-count`). It changes the shared core: two workflows, the census tool, the workflows' guard, one new test file. No line of the game. Python 3.11.

## Why

Carried fault 140's last road: `--collect-only` (or a `-k`, an `--ignore`, a `--deselect`) written into `pyproject.toml`'s `addopts` or into `PYTEST_ADDOPTS` stops tests running, the guards among them, and the run is green. Nothing inside pytest can hold the options against the word that stops tests reading anything. Since the owner's word of the same day a merge leans on the fast tier having truly run.

## (a) The count

**The tool.** `python tools/test_census.py ran --tier fast|whole|slow|pace --junit FILE...` collects the tier's tests itself, in its own process, by the tier's own words, with the project's `addopts` set aside (`-o addopts=`) and `PYTEST_ADDOPTS` taken out of the environment; with `FREESAIL_SHARD` as the job has it, the shard's share. It then fails unless the junit file holds those tests, every one and no other, and at least one. With `--together` it takes several files against the whole tier and fails also on a test in two files. Collection takes about 35 seconds here for a tier.

**In each test job**, a step after the tests, run whatever the tests' step did (`if: always()`), its failure the job's: the fast tier's shards (`fast-tier.yml`, so the push check on both systems and the whole suite's Windows fast job), the whole suite's slow shards, the pace tests (which now write a junit file) and the browser plans (the one file).

**A closing job for the shards together** (`together`), in both files: after the shards, unless the run was cancelled, on the shards' own system, the shards' junit files fetched and the whole tier asked of them: every test of one whole collection of the tree in exactly one shard's file. It is not the larger half: one job of a checkout, an install and one collection per system, some two minutes beside shards of forty to a hundred and forty.

**Not changed:** `release.yml` (the lead's earlier word: read, not changed). Its six shards have no count; it is listed open.

**Shown here.** On the tree the fast tier's first half ran on (266483b7): its junit file against its collection, 5,950 chosen, 5,950 cases, every one once (the grouped tests' names among them). One shard of one long test, right shard: passes; the same file against another shard: fails, naming thirty chosen and not run and one run and not chosen. **Not shown here:** the steps on a runner. The push check on this branch runs the fast tier's steps and its closing job on Linux; the whole suite's steps and the Windows side are first run by the lead's whole run on the stage.

## (b) The nightly

`whole-suite.yml` on the schedule every night at 05:17 UTC, the trunk alone (a schedule runs on the default branch), in place of the Saturday run: the six slow shards on Linux and on Windows, each running both tiers without the pace tests, the pace tests on both, the closing job on both. The fast tier's Windows job is not run beside them: the Windows slow shards already run those tests. The lint and the browser plans' own job stay a dispatch's (every shard has a browser; a push is linted). The night's concurrency group is its own (the event's name is in the group's), so it neither cancels a dispatch nor is cancelled by one.

**Left out, as allowed:** a night skipping itself when the trunk has not moved since the last green night. It is not a line or two: the last green night's commit asked of the API, five trees compared, in a job of its own that every other job then waits on.

## Held

- `tests/test_workflows.py`: the count step whole in each job (its name, `always()`, its command as the runner is given it for each tier and shard, changed copies refused), each closing job whole (its `needs`, condition, system, steps, the artifacts' pattern, the command), the jobs' sets, the pace tests' and browser plans' commands with their junit files, the schedule, the systems by the event, the concurrency group.
- `tests/test_ran.py`, new: what the tool compares, by files written for it (a test left out, none run, one not chosen, one in two files, twice in one file is one, a grouped test's spelling); that its own collection sets both kinds of options aside and puts the environment back; the tiers' words; and the whole road by real runs of one small file: the run as it should be passes the count, and by five roads that leave tests out (`--collect-only` in each kind of options, a `-k` matching nothing, a `--deselect` of one test in each kind) pytest is green and the count fails and says why. A junit file never written fails the count.
- Changed copies, `docs/dev/census/step3/changed-copies-count.tsv`: twenty-one. Twenty killed. One survives and is the same in effect (a file of no cases is already failed as "chosen and not run" or as "the collection chose no test").

## Open

- `release.yml` has no count.
- The steps have not run on Windows or on the slow shards until the lead's whole run.
- A night is never skipped.
- The count costs each test job one more collection (about 35 s here; more on a Windows runner).
