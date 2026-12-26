PASS for package 152's Windows tests, by 42f79bc5 over d8a3bed9. The two musts and the privacy fault of VERDICT-24 are closed, and the lead's four are in it and work. I found no new must and no should.

The twenty-fifth reading, 26 December 2026: the delta alone. OBSERVED means I ran it and saw it; READ means I read it. On Linux, by Python 3.12.3 (the owner's is a 3.12) with GitHub's named as 3.11. I could not try it on Windows. I started no workflow.

## 1. The privacy of what is printed. OBSERVED.

- **A fault of the tool's own** is one line, with the kind of error and a line's number, and no folder. The traceback goes into the ignored folder.
- **The made-up user's name** was in a branch's name glued to other letters, in the checkout's own folder's name, in what five failing tests were given, in the words of a `pytest.exit`, and in a refused argument. It reached neither the short result nor the screen, the reruns' lines among them.
- An accent is taken out however Python or an address writes it.
- Still through, on the scrubber alone: a name of two words written as one (`PlantedName`), and an accented name in capitals in Python's escaped form. Both would have to be in a test's own bracket: edges.

## 2. No test run twice and called once, none skipped and called GREEN. OBSERVED.

Every planted test left a mark each time it ran, so I counted the runs and did not trust the result's word. In these trees `test_picture_gl.py` failed too, as I had cut out a file it reads; its RED is left out of the table.

| planted | what the result said | what the marks say |
|---|---|---|
| a process that dies once (with code 0) | "The test process died", by file and test; what was left passed | the test before it ran once, the dying one twice, the one after it once |
| a process that dies twice | NOT FINISHED, "3 tests were never run", by name | the one before ran once, the ones after never |
| a test that fails once | "Failed once, and passed when run again alone", by name | twice |
| tests that fail twice | RED, by name | not marked |
| a file in 23 parts | all nine tests passed | each ran once |
| the same, one part dying as it is loaded | NOT FINISHED, "(part 12 of 23)" by name | the nine ran once each, in the other parts |
| `pytest.exit` in the middle of a file | NOT FINISHED, "2 tests were never run" | not marked |

## 3. The other claims

- **The bare command is no longer RED by its own doing. OBSERVED:** I ran the tool on this folder as it stands with 82 of the game's real test files, its own among them. 2,069 collected, 2,069 answered for, 2,049 passed, in 18 minutes, two files at a time.
- **The 17 that failed there were all in `test_picture_gl.py`, and that was my folder's depth.** The browser does not start on Linux where the temporary folder's path is long: the same test passes with 7, 35 and 43 letters and fails with 65. In a short folder the tool runs that file GREEN, 31 of 31. The report says so of Linux. Whether a deep folder matters on Windows is not known.
- **Truth 7-284 on Python 3.12, OBSERVED on the real one:** listed as "Fails on this PC's Python only". That it is RED for any other reason is held by a test, which caught my plant.
- **The Python is said** on the screen at the start and in the short result, with GitHub's beside it.
- **`--at-once`:** a number outside the PC's cores is refused, and the range said.
- **Ctrl+C:** the test process and the child it had started were gone in a fifth of a second, and the copy with them.
- **The person's `post-checkout` hook** is no longer run.
- **Its tests:** 95 pass, with the workflows'. Eighteen plants of mine, eighteen caught (one by a test that no longer ended). They hold the four that passed last time.

## 4. The owner's words. READ, as a person who is no programmer.

They can be followed from the page alone: it says how to open a Command Prompt in the folder, what each colour means, what to send and what never to send. It owns that the time is not known.

## EDGES

- Where a process died once and one of the tests left in it then fails twice, the result is RED and names the test, but still says "what was left passed when run again".
- Where a process dies twice before it has told its tests, the count reads as whole ("Collected: 40, answered for: 40") beside NOT FINISHED.
- The page's `--at-once 4` is refused on a PC of fewer than six cores. The owner's has more.
- An option of GitHub's whose value is a test's path (`--deselect tests/...`) would lose its value here. There is none today.

## NOT CHECKED

- Windows, in any part: the lock, `taskkill`, a file still in use, a long path.
- The whole fast tier from end to end, and how long it takes.
- The builder's own trial, which had not ended at this hash.

The scripts are in `reader/windows-tests-25/`.
