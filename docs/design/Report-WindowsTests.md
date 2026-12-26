# The Windows tests by themselves: on GitHub, and on the owner's PC

*Package 152's builder, 26 December 2026, on the lead's briefs of 11:09, 11:17, 11:40 and 11:52 UTC that day, and after its reader's first verdict (`reader/VERDICT-24.md` on `claude/reader-chart-2bii`) and the owner's word in rule 11 of `docs/gates/README.md`.*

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
- **Each test file is a process of its own**, half as many at once as the PC has cores, four at the least, and two cores always left free (sixteen on thirty-two cores). `--at-once N` asks for another number, from one to the cores less two. **Half is the lead's judgement and not a measure:** the ships session lost test processes on the owner's PC with eleven going beside a game, and none with four. The first run there will tell. The dearest are first. A file that the timing table puts over twenty minutes is run in parts, dealt by `FREESAIL_SHARD`, which is how GitHub's shards are dealt: `test_known_truths.py` is eight hours by that table, and would be one process.
- **A process that died is told apart from a test that failed.** Each test is written down as it begins and as it ends. A process that died is run once more, by itself, for the tests it had not ended; the lead's words were that its file is run once more, and running again only what was left is the ships session's own way and shorter. A test that failed is run once more alone. A test whose hour ran out ends its process too, and is told as a test that failed.
- **The result's three lists:** failed twice (RED); failed once and passed alone (GREEN WITH NOTES); the process died and the rest passed (said as the machine's, and GREEN WITH NOTES too). With more than sixty failed tests, the rest are not tried again, and are RED and said so.
- **What was never run is counted.** Each process writes down which tests it collected, and the result has them beside those it can answer for. A difference is said ("66 tests were never run") and the whole is NOT FINISHED, neither green nor red; with a test failed twice beside it, RED, AND NOT FINISHED. That is what a process that dies twice comes to, and the test it died in is named as that and not as a failure.
- **The PC's Python is said**, at the start and in the result, and where it is not GitHub's a line says that the game is made for 3.11, that test processes have died under 3.12 on the owner's PC (the ships session: three of seven in ninety seconds, none so far under 3.11.9 beside them; not yet certain), and that one that dies is run again. It goes on under the Python it has.
- **Another version** is GitHub's as it is at that minute, in a git worktree in one folder beside the checkout, `NAME-windows-tests`, which also has the tests' temporary files. It is removed at the end, and one left by a run that was cut off is cleared by the next. A folder of that name that the tool did not make is refused and left. No branch or remote-tracking name of the checkout moves.
- **It has that version's own game.** The owner's Python has the game installed from the checkout; a program that a test starts would have had that one. The tool asks which it gets, and puts the copy first where it must.
- **It installs nothing.** A package that is missing, or a test tool that is not at the version's pin, is said before anything is run, with the one line that brings it.
- **The tests are given** none of the PC's `FREESAIL_` variables and no variable that is named as a key, a token, a secret or a password.
- **The result** is the colour, the version, the Python, the counts, and by name every test that did not simply pass. With no browser for the picture's test, that is said and is not held against the version.
- **What may be sent** is built of counts and names alone, and is cleaned besides: the checkout's paths made relative, the home folder `~`, any `Users` folder taken out, and the user's name, with an accent in it too, however Python writes that.
- **The name inside a longer word** is taken out of the parts that come of the PC: a branch's name, and what a test was given (the part of its name in brackets). It is left in a test's file and function, which are the repository's own words: a user named Mark would spoil `test_a_mark_is_seen`, and the gap would tell the name. A name of one or two letters is taken out only where no letter touches it.
- **A fault of the tool's own** is one line, with no folder in it, that says it may be sent. The traceback goes into `windows-tests`.

### Truth 7-284 and the PC's Python

It is marked nowhere: no skip and no expected failure. Its own helper asserts Python 3.11, because its bounds are counts of that Python's own steps (carried fault 146, where the choice between a skip, a failure and new figures is the owner's). The test is not touched. The tool knows it by name and by those words: a failure in those words is listed as "Fails on this PC's Python only" and makes the result GREEN WITH NOTES; the same test failing for any other reason is RED. What it checks after that assertion is not checked on such a PC.

### A Python of its own: proposed, not built

`py -3.11` does not start on the owner's PC, which has 3.12.0 and a bare 3.11 that the launcher does not reach (the ships session, 26 December). The lead puts this to the owner:

- **What it would do.** Once, at the first run: fetch a whole Python 3.11 into a folder of the command's own beside the checkout, install the tests' packages into it, and start itself again under it. Every later run would use the same folder, and make it anew when the pinned packages change. `py tools\windows_tests.py` stays the owner's command.
- **Where from.** The game's Mac download already carries such a Python, python-build-standalone's, pinned by version and checksum in `tools/bundle.py`; its makers publish one for Windows. The Windows download's own (python.org's embeddable one) will not do: it ignores `PYTHONPATH`, by which the tests of another version have that version's game.
- **The packages** would be `dev`, `server` and `agents`, by a lock file with a checksum for each, as the downloads have. Their Windows lock leaves out `dev`, so a second one is wanted.
- **What it needs of the owner's PC:** the internet at the first run, room on the disk (not measured; some hundreds of megabytes by my guess), and the owner's leave, since it downloads and installs programs. It would touch no setting, no registry key and no other Python, and removing the folder removes it all.
- **What it would settle:** whether the processes die by 3.12; and truth 7-284 would be checked there.

## C. The owner's page

A section of `README.md`, "The Windows tests, on any version": there is no `docs/play/`, and the README has the owner's other commands.

## D. The tests

`tests/test_windows_tests.py` (new) and `tests/test_workflows.py` (mended). They run the whole command on a small checkout made for them, with a GitHub of its own beside it.

In `test_workflows.py` one test held the Saturday schedule, the old matrix and that the slow job had no condition: the three things the brief changes. What it protected, which systems a dispatch and the schedule run on, is now worked out for eight cases, old and new, for all five jobs.

**Planted faults:** in all that is above, each planted alone; every one that changes what the tool does is caught, the reader's four among them. (One did not: a file that cannot be loaded is caught by two parts of the tool, and with either taken out the other says it.)

**A trial of the first command, "this folder as it stands"**, on Linux with Python 3.11, on the checkout itself at b0eacad1, the commit before the number at once was worked out from the machine: 19 of the real test files, `test_known_truths.py` in its twenty-five parts among them, and the tool's own tests, in 44 processes, four at a time on four cores, with an empty home folder. GREEN in 40 minutes: 1,590 collected, 1,590 answered for, 1,589 passed and one known and expected to fail. The home folder was still empty, the folder beside the checkout was gone, and git saw no change. A trial before it was stopped as Ctrl+C stops it: every process ended and the folder went.

**The longest path the command made** in that trial was 169 characters after the checkout's own (the tool's own tests make it). A checkout at `C:\Users\NAME\FreeSail`, with a name of twelve letters, has 30 of its own: 199, where Windows' limit is 260 at its strictest. The copy of another version comes to less, its longest file being 126 characters in the game. Test files outside the trial may make longer ones.

## What was not tried

- **The command has not been run on Windows.** All its trials were on Linux. What is Windows' alone in it: the lock (`msvcrt`), the stopping of the workers at Ctrl+C (`taskkill`), and the removing of files that are read-only or in use.
- **The new switch's run was not read by me.** The lead dispatched it at d8a3bed9 (run 51942096793): six Windows shards were made, and nothing on Linux.
- **A checkout in a deep folder.** By the figures above, one whose own path is longer than about ninety characters would meet Windows' limit. And on Linux truth 7-996 fails where the temporary folder's path is long (70 characters did it), since the browser does not start there.
- **How long it takes on the owner's PC is not known.** The three Linux shards of the fast tier took 51, 45 and 86 minutes on GitHub on 26 December, about four tests at a time (3.8 by one shard's result file). Here all of them are run by one command.
- **The whole of the fast tests, or `--whole`, by this command.** The trials were on some of the files.
- **More than four at once.**
- **Python 3.12, but for the tool's own tests.** They pass on 3.12.3, on Linux, by themselves and by the command; the long trials were on 3.11; the tests of the version's words use a made-up pair of versions.
