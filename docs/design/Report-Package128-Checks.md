# Package 128, "the checks trimmed": the report

On the owner's word of 2026-12-17 ("Trim the push checks"), by the lead's ruling of that day. The
cloud runs twenty jobs at once; forty-nine were queued and seventeen of the twenty running were
push checks. Three things, in the two test workflows and a third file that both call. No code
and no test of the game is touched.

## What changed

1. **A push to the lead's scratch branches starts nothing.** `ci.yml`, `on.push.branches-ignore`:
   `claude/trial` and `claude/trial-*`. With it `tags: ["**"]`: a filter on branches alone would
   have stopped a pushed tag from starting the check, which it did before. The documents'
   `paths-ignore` and the concurrency group are as they were.
2. **The whole suite runs the Windows fast tier at a dispatch.** `whole-suite.yml`, a boolean
   input `windows_fast`, on by default, and a job `windows-fast` that runs under a dispatch with
   it on and never on the schedule. The `windows` input (the slow shards on Windows), the
   Saturday schedule and the slow shards' matrix are untouched.
3. **A builder's push is checked on Linux alone; Windows when asked.** `ci.yml` has two jobs,
   `linux` (whenever the workflow runs) and `windows`, which runs on a pull request, on a
   dispatch with the new input `windows` ticked (off by default), and on a push to the trunk or
   to any ref that is not a `claude/**` branch (the gates, any other branch, a tag).

**One definition of the fast tier.** The three shards of one system are a reusable workflow,
`.github/workflows/fast-tier.yml` (inputs: the runner, the lint, the whole suite, the first word
of the artifact's name). `ci.yml` calls it for each system and `whole-suite.yml` for Windows; it
has no trigger but a call. Its steps are `ci.yml`'s as they were, word for word.

## Three things that read differently now

- **Job names.** A called workflow's jobs are shown under the caller's job: "linux / fast tier,
  shard 0 of 3 (ubuntu-latest)", "windows / fast tier, shard 0 of 3 (windows-latest)", where
  they were "fast tier, shard 0 of 3 (ubuntu-latest)".
- **Artifact names in the whole suite.** Its Windows fast shards' junit files are
  `junit-fast-windows-latest-shard-N`. With both Windows switches on, the slow shards already
  use `junit-windows-latest-shard-N`, and a second upload under one name fails. In `ci.yml` the
  names are as they were.
- **A dispatch of `ci.yml` with no box ticked runs Linux alone**, where it ran both systems.
  The whole suite on both systems by that file is both boxes ticked; its head says so.

## Shown by running, on `claude/pkg-128-checks` at 855af00c

| | What was done | Run | What it showed |
|---|---|---|---|
| (a) | the branch pushed | checks 2087 (50175359423) | three jobs "linux / fast tier, shard N of 3 (ubuntu-latest)"; the job `windows` skipped. Cancelled by (b), which is in the same concurrency group, before its Linux jobs ran |
| (b) | `ci.yml` dispatched with `windows` ticked | checks 2088 (50175660623) | six jobs, three on each system; all six green |
| (c) | `whole-suite.yml` dispatched with its defaults | whole suite 262 (50175663761) | lint, the browser plans, six Linux slow shards, and three jobs "windows / fast tier, shard N of 3 (windows-latest)"; every one green, the run green (the Linux pace job, informative, failed as it does on a busy runner); artifacts `junit-ubuntu-24.04-shard-0..5` and `junit-fast-windows-latest-shard-0..2` |
| (c) | the same with `windows_fast` off | whole suite 268 (50208593550) | lint, the browser plans and six Linux slow shards listed; the job `windows` skipped; no Windows job. Cancelled by me once that was read, before its jobs ran |

**(d), the scratch-branch rule,** I cannot push to: it is shown by the workflow's own filter and
by `tests/test_workflows.py`, which tries branch names against it (`claude/trial`,
`claude/trial-3`, `claude/trial-136-pass-2` start nothing; the trunk, `gates/5c`, a builder's
branch and `claude/trials-of-the-captain`, which only begins alike, are checked). The lead's
next stage proves it on the runners.

Not shown by running: a pull request (none may be opened), a push to the trunk or to a gate
(not mine to push), a pushed tag. Each is in the test, worked from the workflow's own `if:`.

## The test

`tests/test_workflows.py`, four tests that read the three files as written:

- the scratch filter, tried against branch names; the tags; the documents' `paths-ignore`;
- the Windows job's `if:` worked for each event and ref by the expression's own words (not a
  copy of it): a builder's push, the trunk, a gate, another branch, a tag, a pull request, a
  dispatch with and without the box;
- the one definition: all three calls go to `fast-tier.yml`, it is started by a call alone, it
  deals three shards and chooses or leaves out no test by a flag, and no other workflow deals
  the suite in three;
- the whole suite's switch, with the old input, the schedule and the slow matrix held as they
  were.

It cannot show what a runner does; the table above does.

## What was run

Lint and format clean. `tests/test_workflows.py`: four passed here. Nothing else of the suite was
run here for this change, which touches no code and no other test; in the cloud, (b) ran the fast
tier whole on both systems and (c) the slow tier whole on Linux and the fast tier on Windows, on
this commit, all green.

## For the merge with package 128's third step

This branch is from the trunk, so its `whole-suite.yml` is the trunk's. The third step changes
the same file (a browser on each slow shard, the guard against a skipped browser test,
`--max-worker-restart 0` on both systems) and `ci.yml`'s test step (the same flag on both
systems): where the two meet, the step's builder resolves them, and `ci.yml`'s flag moves into
`fast-tier.yml`.
