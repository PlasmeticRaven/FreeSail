# The Windows tests by themselves: on GitHub, and on the owner's PC

*Package 152's builder, 26 December 2026, on the lead's briefs of 11:09 and 11:17 UTC that day and the owner's word in rule 11 of `docs/gates/README.md`.*

## A. GitHub: `.github/workflows/whole-suite.yml`

- **A new switch, `linux`, on by default.** With it off and `windows` on, the six Windows slow shards and the Windows pace tests run, and nothing on Linux: no lint, no browser plans, no Linux shard. With both off, `windows_fast` (on by default) is the fast tier on Windows alone. With `linux` on, every dispatch is as it was.
- **The schedule is daily**, 02:41 UTC, Windows alone, as the weekly one was.
- **One thing beyond the brief:** a dispatch without Linux has a concurrency group of its own. Without it, a Windows-only run and a stage's whole run on one branch would each have cancelled the other.
- What any job runs is not changed. The file's head says all of this.

The line that starts the Windows shards alone, on any branch that has this file:

```
gh api -X POST repos/OWNER/REPO/actions/workflows/whole-suite.yml/dispatches -f ref=BRANCH -F 'inputs[linux]=false' -F 'inputs[windows]=true'
```

GitHub reads the switches from the workflow file of the branch it is started on: an older branch has no `linux` switch, and refuses the line.

## B. The owner's PC: `tools/windows_tests.py`

`py tools\windows_tests.py`, with a branch or a commit after it for another version, and `--whole` for the whole suite.

- **The options stand in one place, the workflow.** The tool reads the Windows job's own line out of the version under test and works it as a Windows runner does. A line it cannot read is refused in words. The options that spread one run's tests over workers are left out (`-n`, `--dist`, `--max-worker-restart`), and so is the result file's name; every other goes through, a new one too. The picture's speed is measured alone afterwards, as on GitHub. The informative pace job is left out.
- **Each test file is a process of its own**, four at once at the most, the PC's cores less two at the most. The dearest are first. A file that the timing table puts over twenty minutes is run in parts, dealt by `FREESAIL_SHARD`, which is how GitHub's shards are dealt: `test_known_truths.py` is eight hours by that table, and would be one process.
- **A process that died is told apart from a test that failed.** Each test is written down as it begins and as it ends. A process that died is run once more, by itself, for the tests it had not ended; the lead's words were that its file is run once more, and running again only what was left is the ships session's own way and shorter. A test that failed is run once more alone. A test whose hour ran out ends its process too, and is told as a test that failed.
- **The result's three lists:** failed twice (RED); failed once and passed alone (GREEN WITH NOTES); the process died and the rest passed (said as the machine's, the colour unchanged). A process that died twice is RED and named, since some of its tests were not run. With more than sixty failed tests, the rest are not tried again, and are RED and said so.
- **The PC's Python is said**, at the start and in the result, beside GitHub's where they differ.
- **Another version** is GitHub's as it is at that minute, in a git worktree in one folder beside the checkout, `NAME-windows-tests`, which also has the tests' temporary files. It is removed at the end, and one left by a run that was cut off is cleared by the next. A folder of that name that the tool did not make is refused and left. No branch or remote-tracking name of the checkout moves.
- **It has that version's own game.** The owner's Python has the game installed from the checkout; a program that a test starts would have had that one. The tool asks which it gets, and puts the copy first where it must.
- **It installs nothing.** A package that is missing, or a test tool that is not at the version's pin, is said before anything is run, with the one line that brings it.
- **The tests are given** none of the PC's `FREESAIL_` variables and no variable that is named as a key, a token, a secret or a password.
- **The result** is the colour, the version, the Python, the counts, and by name every test that did not simply pass. With no browser for the picture's test, that is said and is not held against the version.
- **What may be sent** is built of counts and names alone, and is cleaned besides: the checkout's paths made relative, the home folder `~`, any `Users` folder and the user's name taken out. The whole log is in `windows-tests`, which git ignores.

### Truth 7-284 and the PC's Python

It is marked nowhere: no skip and no expected failure. Its own helper asserts Python 3.11, because its bounds are counts of that Python's own steps (carried fault 146, where the choice between a skip, a failure and new figures is the owner's). The test is not touched. The tool knows it by name and by those words: a failure in those words is listed as "Fails on this PC's Python only" and makes the result GREEN WITH NOTES; the same test failing for any other reason is RED. What it checks after that assertion is not checked on such a PC.

## C. The owner's page

A section of `README.md`, "The Windows tests, on any version": there is no `docs/play/`, and the README has the owner's other commands.

## D. The tests

`tests/test_windows_tests.py` (new) and `tests/test_workflows.py` (mended). They run the whole command on a small checkout made for them, with a GitHub of its own beside it.

In `test_workflows.py` one test held the Saturday schedule, the old matrix and that the slow job had no condition: the three things the brief changes. What it protected, which systems a dispatch and the schedule run on, is now worked out for eight cases, old and new, for all five jobs.

**A trial on real test files** is running as this is committed; its result is written here when it ends.

## What was not tried

- **The command has not been run on Windows.** All its trials were on Linux. What is Windows' alone in it: the lock (`msvcrt`), the stopping of the workers at Ctrl+C (`taskkill`), and the removing of files that are read-only or in use.
- **The new switch has not been dispatched.** The conditions are worked by the tests from the file's own words, not by GitHub.
- **A checkout in a deep folder.** Windows has a limit of its own on the length of a path. The tests' temporary files now stand beside the checkout and no longer in the user's own temporary folder, so a checkout many folders down may meet it.
- **How long it takes on the owner's PC is not known.** The brief says minutes for the fast tier. Its three Linux shards took 51, 45 and 86 minutes on GitHub on 26 December, on all of a machine's cores. Here all of them are run, four files at once.
- **Python 3.12.** The tool was tried on 3.11; the tests of the version's words use a made-up pair of versions.
