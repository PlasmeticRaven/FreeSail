## Run A: the fast tier

- commit: 7d2556aef1cca35e9c66e30afa692aa2bcfcbf6b
- exit code: 0
- summary line: `13613 passed, 8 skipped, 1 xfailed in 7576.24s (2:06:16)`
- FAILED / ERROR lines: none
- lines beginning SKIPPED: 6 (8 tests skipped)
- distinct skip reasons, each with its count of tests:
  - 1: no f5be9110 in this clone: the pins above hold her figures (tests/test_hull_smack.py:613)
  - 1: git has no f5be9110 here (tests/test_hull_frigate.py:529)
  - 1: the base commit f5be9110 cannot be read here (tests/test_hull_cutter.py:437)
  - 1: no git history for f5be9110 here; HULL_AS_FILED holds the hull's figures (tests/test_hull_lugger.py:619)
  - 2: git has no f5be9110 here: the hull's figures above still hold (tests/test_hull_schooner.py:497)
  - 2: f5be9110 is not in this checkout (tests/test_hull_brig.py:612)
- nproc: 4

## Run B: the ten named files, with their slow tests

- commit: 7d2556aef1cca35e9c66e30afa692aa2bcfcbf6b
- exit code: 0
- summary line: `312 passed in 705.54s (0:11:45)`
- FAILED / ERROR lines: none
- lines beginning SKIPPED: 0
- distinct skip reasons: none
- nproc: 4

## How it was run (differences from what the instructions expected)

- The machine's default `python3` is 3.13.18. Both runs used Python 3.11.18 (already on the machine) in a virtual environment outside the repository, with `.[dev,server]` installed in it. The pytest commands are unchanged.
- The machine has a Chromium preinstalled, and during run A the tests launched it headless (seen in the process list). No browser was installed or started by hand.
