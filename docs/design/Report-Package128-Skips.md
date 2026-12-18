# Package 128, the skips counted by the machine: the report

The lead's ask of 2026-12-18, 18:41 (carried faults 145 and 146), a small hash of its own on the count's hash (branch `claude/pkg-128-skips`), which was named two minutes after the ask was sent. It changes the shared core: three workflows, the census tool, a list, and the tests that hold them. No line of the game. Python 3.11.

## What was wrong

The lead read one job of three by eye and counted eleven fast tests skipped for want of a browser; on every job it is thirty a system, in three files (the harbour's page, the page's keys, the ship's view). Eight more skip on every cloud run, whole suite and fast tier, because the checkout is shallow and has not the commit the six hulls' tests read their files at. On Windows alone, three of the downloads' tests and fifteen of the outside door's skip by their own marks.

## What this hash does

1. **The browser on the fast tier** is the count's hash's (carried fault 145), by the rule "the files that name Playwright", which finds all three files: `tests/test_page_keys.py` is among the ten the rule finds today. Measured there; on run 50346758103 no test of those files skipped on either system but the downloads' three on Windows.
2. **The hulls' eight.** Each test job (the fast tier's shards, the whole suite's slow shards, the release's) fetches the one commit, `git fetch --no-tags --depth 1 origin f5be9110...`, after its install: the commit and not the history. A test holds that the commit fetched is the one base all six hulls' files name. What it adds is measured on the branch's run, below.
3. **The skips counted by the machine.** `tools/test_census.py ran` now prints, for the files it is given, every skip by test file and reason with its count, and marks each that is not meant. The job that adds a run's shards together (`together`, in all three workflows) **fails on a skip that is not meant**; a shard's own count prints the same table and does not fail on it (the browser's guard fails a shard for a skip in a browser's file, as before).
4. **The list of skips that are meant**, kept in the repository: `tests/skips-meant.tsv`, one line a skip: the system, the test's file, the function (or `*`, until the next hash, which refuses it), the skip's exact words, and why. It replaces the two names written into the tool in the count's hash. Three lines today, all Windows': the downloads' two tests and the outside door's file. A test holds the list whole, that no line of it is a skip for want of a browser, and that the files still carry those marks.

## The lead's question on the downloads' three

"The trial's launcher is bash": not a limit of the system as the cloud has it. The two tests build a trial download whose launcher is a script of the test's own beginning `#!/bin/bash`, and the smoke test starts it as it would a person's launcher; Windows starts no shebang script. It is the same kind as the outside door's stand-in: with a stand-in Windows can start (a `.cmd` beside the bash one) the tests could run there. Whether they should is the downloads' builder's; the list's line says so.

## Changed copies

`docs/dev/census/step3/changed-copies-skips.tsv`: ten, all killed (the shards together not failing on an unmeant skip; every skip meant; meant on any system, whatever the words, for any test of the file; a browser's skip written into the list; the fetch gone from the fast tier and from the release, another commit fetched on the slow shards; a hull's test naming another base).

## Shown on a runner

Run 50365353632: the push check's workflow started by hand on this branch at c237f0e2 with Windows on. All six shards green: 11,104 cases on each system, none failed.

**The hulls' base.** The fetch's step took 2 to 3 seconds on every shard of both systems. The six hulls' files' 290 cases ran on each system, none skipped, none failed: the eight that skipped on every cloud run before ran and passed on both.

**The skips, as the closing job printed them.** Windows (the job on a runner):

```
the fast tier, whole: 11104 tests chosen; 11104 cases in 3 junit file(s)
18 skipped on win32, by file and reason:
     3  tests.test_downloads: the trial's launcher is bash
    15  tests.test_outside_door: the stub is a script with a shebang, which this platform does not run
every test chosen was run, once, and no other
```

Linux (the same command, run here on the three Linux shards' junit files of that run, because the runner's job did not get so far: see below):

```
the fast tier, whole: 11104 tests chosen; 11104 cases in 3 junit file(s)
0 skipped on linux, by file and reason:
every test chosen was run, once, and no other
```

So the lead's 38 on Linux are none (thirty for want of a browser, eight for want of the base commit, all running now), and the 56 on Windows are 18, each of them on the list.

**The Linux closing job on the runner failed before it began**: its checkout could not reach the repository ("Failed to connect to github.com port 443", then "RPC failed ... bad pack header", three tries), so no step of this hash ran in it. The failed job was asked to run again; its reading is in the message that names the hash, or follows it.

**Other seconds of the run**, for the count's report beside its own: the count's step 27 to 42 s on Linux and 33 to 76 s on Windows; the Windows closing job 217 s, its collection and reading 137 s; the shards' tests' steps 2,227 to 3,895 s on Linux and 2,178 to 4,403 s on Windows (the deal is uneven on both: the timing table wants its refresh).

## What of the count's hash this one changed underneath

For a reader of the difference: `tools/test_census.py`: the two names written into the tool (`MEANT_SKIPS_ON_WINDOWS`) are gone, and in their place `MEANT_SKIPS` (the list's path), `meant_skips`, `_module_and_names`, `_meant` reading the list, `skips_by_file_and_reason`, and in `cmd_ran` the table and the closing job's failure; `browser_skips` lets by what the list says, as it let by the two names, and its log line names the list. `tests/test_browser_skips.py`: the test of the two names is rewritten for the list (the list whole; no line for want of a browser; the files still carry the marks). `tests/test_ran.py`: two tests added (the table by file and reason; a real run with one skip nobody listed). `tests/test_workflows.py`: `THE_HULLS_BASE` and its place in three jobs (the steps after it one place later), one new test (the commit fetched is the hulls' one base). The three workflows: one step each. Nothing else of the count's is touched.

## Not in this hash, by the lead's word of 19:19 (named as it stands)

The lead's rulings of 18:55 on the list go in the next small hash with the reader's four findings on the count, since a change to the list would have started this check again: the outside door's line by its twelve functions' names and not `*` (so that a thirteenth skipping by the same words fails); each line's why saying what would end it; the rule written at the list's head that no line is added without the owner's word, and held as far as a test can, with "nor for want of the base commit" beside "nor for want of a browser".

## Open

- The outside door's line in the list is there so that Windows is not red on the trunk today; it goes when package 148's builder sends a stand-in Windows can start.
- A skip added inside a test's body under a reason already on the list, in the same file and function, is let by: the list is as narrow as a function and its words, no narrower.
- Not read by a reader other than me.
