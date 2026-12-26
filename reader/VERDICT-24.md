NOT YET for package 152's Windows tests, by d8a3bed9 over e6c9b3d4. Two musts, both on the ordinary road of the owner's command. The workflow and the mended test hold, and so does the promise that nothing else on the machine is changed.

The twenty-fourth reading, 26 December 2026: the delta alone. Python 3.11, on Linux. OBSERVED means I ran it and saw it; READ means I read it; INFERRED means I reasoned it from the code. I could not try it on Windows. I started no workflow.

## MUST

**1. `py tools\windows_tests.py`, "this folder as it stands", can never be GREEN. OBSERVED.** I ran the first command of the owner's page on a clone of the hash, with its test files cut to four: RED, one failed, `tests/test_windows_tests.py::test_its_results_are_never_committed_and_its_command_line_answers`. That test starts the tool in the same checkout, where the run it is part of holds the lock. So it is told "The tests are running already, in another window" and not "is not the name of a branch". The same tree tested as another version is GREEN, since its copy has a lock of its own; the builder's trial was of that kind. The owner would wait hours for a RED that is no fault of the game's.
*Least mend (tried):* refuse a bad name before the lock is taken. With that, the same run is GREEN, 70 passed. A test that runs the tool inside a run of itself should hold it.

**2. A test process that dies is told as one failed test, and the tests that were never run are not told. OBSERVED.** I planted a test that ends its own process. With two workers, 73 tests were collected and 7 answered for. The short result says "Passed: 5 (1 not run on this PC)", "Failed: 1" and that test's name, and nothing more. The README promises that a run which "did not come to its end" says so. The cause: `--max-worker-restart 0` ends the run there, pytest's last word is 1, and `read_result` takes 1 for a run that ended. This PC is known to lose test processes. It is RED, so it is not a false green; but the few lines sent to the lead would name an innocent test and hide 66 that never ran.
*Least mend:* where a case's error says that a worker "crashed while running" it, name it apart, as a process that died, and count the run as not finished.

## THE LEAD's OWN, told at 11:17: NOT IN THIS HASH

None of the four is there, and this is no fault of the builder's.
- **Which Python it runs on:** only in the whole log, which must not be sent.
- **A process that died, told from a test that failed:** no (must 2).
- **A file run again once by itself:** no.
- **"Failed once and passed alone", by name and not GREEN:** no.

## 1. Privacy

- **The short result is built of counts and tests' names alone.** No message, traceback, option or path goes into it (READ). OBSERVED, with twelve failing tests: the made-up home's name in a traceback, an exception's message and the printed output never reached it. In a test's id, as a path with either slash, in capitals, as `pytest-of-NAME` or in a branch's name, it was taken out.
- **It gets through where the name is glued to a letter, a figure or `_`:** `test_path[a_NAME_b]` and `[NAME2]` reached the short result (OBSERVED). So does a name with an accent, where pytest writes it as `Jos\xe9` (OBSERVED, on the scrubber alone). It wants a test with the name in its id, and I know of none in the game: an edge. *Least mend:* count `_` and figures as the end of a name, and add the escaped form.
- **The checkout's own folder's name** does not reach the short result, wherever the checkout stands (OBSERVED, on the scrubber alone, for one on another drive).
- **SHOULD: an exception that the tool does not expect prints a bare traceback, with the home folder in it** (OBSERVED, by a version whose `pyproject.toml` cannot be read: four lines with the name). Nothing beside it says not to send it, and it is just what a person would paste. *Least mend:* in `main`, catch it, put it in the log, and print one scrubbed line.
- **The whole log** goes only into `windows-tests/`, which git ignores, and the script and the README both say that it must not be sent (OBSERVED).

## 2. It changes nothing else on the machine

- **Removing:** only the folder beside the checkout, whose path is built from the checkout's own name and never from an argument, and only with the tool's mark in it. `..\x`, `C:\x`, `../../etc` and `a/../../b` are refused, and `/etc` is no version (OBSERVED).
- **Programs:** git, the same Python, pytest, and `taskkill` at a stop on Windows, as the report says (READ).
- **Testing another version:** the checkout's index, branches, settings and files were the same after as before (OBSERVED).
- **Ctrl+C:** the workers ended, the copy and git's note of it went, and the folder of that run stayed with its log and no short result (OBSERVED on Linux; `taskkill` READ only).
- A test that leaves a child running does not hold the run up (OBSERVED on Linux).

## 3. The mended test

- What the old one protected is still protected: the schedule is Windows alone, a stage's dispatch runs Linux, the Windows shards are off by default, there are six shards, and the fast tier does not run twice.
- I worked the nine true cases by hand (the schedule, and the eight of the three switches). The eight in the test are all right. The ninth, `linux` and `windows` on with `windows_fast` off, is not among them; it gives both systems, as it should.
- The dispatch the lead made shows six Windows shards queued, and lint, the browser plans and the fast Windows job skipped (READ, on GitHub).

## 4. The owner's words

- They can be followed from the page alone, by someone who knows how to open a Command Prompt in the game's folder. The page does not say how.
- They say how long to expect: "about three" hours on one of GitHub's, which is the sum of the three shards. For `--whole` they say only "longer still".
- Untrue as it stands: RED means a test failed "or the run did not come to its end" (must 2), and GREEN cannot be had by the first command (must 1).

## 5. What I ran

- 57 tests pass: the tool's and the workflows'.
- Fourteen plants in the tool and the workflow: ten caught. The four that pass: `..` let into a name (git refuses it as well), a misspelt `taskkill` (Windows' alone), the workers not stopped at Ctrl+C, and the "Testing ..." line on the screen not scrubbed.
- The tool reads GitHub's line rightly from five versions, the trunk's tip and one 399 commits back among them.
- The whole command nine times in the clone, for this folder, another version, a dead process, a child left, Ctrl+C and an unreadable version.

## EDGES

- `git worktree add` runs the person's own `post-checkout` hook, if there is one (OBSERVED).
- "The copy could not be made. Is the disk full?" is also what a path too long for Windows would say (INFERRED).
- "Nothing is left running" is said at Ctrl+C without looking (READ).

## NOT CHECKED

- Windows, in any part. The real suite from end to end: the tests were cut to four files. The browser. Python 3.12, but for the removing of a read-only folder, which works.

The scripts are in `reader/windows-tests-24/`.
