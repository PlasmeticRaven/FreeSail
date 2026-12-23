# ae8ad4f6739bd66bf7fe684f58164a441ef3922b: FAIL

One must. The new line in `tests/conftest.py` is sound and does what is claimed. The new test beside it fails in the cloud's sharded runs, the fast tier among them. The mend is one line in `tests/test_settings.py`.

## MUST

**M1. `test_the_suite_takes_the_machines_settings_variable_out_before_any_test` fails in the cloud's shards. OBSERVED here with the shard variable set as the workflows set it; not seen in the cloud itself.**

- The test starts an inner pytest with `{**os.environ, ...}`, so the inner run inherits `FREESAIL_SHARD`. `fast-tier.yml` sets it to i/3; `whole-suite.yml` and `release.yml` set it to i/6.
- The inner run collects one test. One unit is always dealt to shard 0. On every other shard the inner run deselects it and exits 5, and the outer test fails.
- I collected the whole staged tree under each shard to see where the two cases fall, then ran each case with its own shard's value:

| Run | Case | Shard | Result |
|---|---|---|---|
| fast tier, i/3 | `[0]` | 0 | passed (by luck of the deal) |
| fast tier, i/3 | `[2]` | 1 | FAILED |
| slow run, i/6 | `[0]` | 2 | FAILED |
| slow run, i/6 | `[2]` | 3 | FAILED |

- The failing output for shard 1/3, case `[2]`:

      +  where 5 = CompletedProcess(args=[... '-n', '2', '--junitxm..._settings_file_the_machine_names'], returncode=5, stdout='bringing up nodes...\nbringing up nodes...\n\n\n', stderr='').returncode
      tests/test_settings.py:608: AssertionError
      FAILED tests/test_settings.py::test_the_suite_takes_the_machines_settings_variable_out_before_any_test[2]

- Mend tried in my own worktree: `env.pop("FREESAIL_SHARD", None)` after `env` is made. `tests/test_settings.py` then passed under 0/3, 1/3 and 2/3 (17, 17 and 30 passed). Without it, 1/3 and 2/3 each had one failure when that file was run alone.
- The deal moves as tests are added, so a green shard today is not safe tomorrow.

## SHOULD

**S1. The test does not hold "before any test is collected". OBSERVED.** With the pop moved from `pytest_configure` to a session-wide autouse fixture, all three cases passed. The name, the docstring and the report all say "before any test", and the comment says "before any test is collected". Nothing reads the variable at collection today, so no fault is hidden now. A later import-time reader would not be caught. An assertion at the import of a test module, or a look at the variable from a collection hook in the inner run, would hold it.

## MAY

- **Y1. The worker's own pop is not tested. OBSERVED.** With the pop made in the controller only, all three cases still passed, because workers inherit the controller's cleaned environment. The two-worker case therefore proves that workers are clean, not that the line runs in them.
- **Y2. The inner run does not assert that two workers ran. OBSERVED that it does use them:** run by hand it says "created: 2/2 workers".
- **Y3. The last assertion (nothing made beside the profile) is weak. BY READING.** The inner test makes no harbour and writes nothing, so it could hardly fail.
- **Y4. After the pop the default place is read. OBSERVED.** On a machine with a settings file at the default place, a default harbour's settings come from that file (I read a port from one). If the machine's variable named a harmless second profile, the suite now reads the main one. The programs it names are not taken under a test run (`Harbour._program_set`, BY READING); its other fields are. This was already so on a machine without the variable. The comment "never run under a settings file the machine's own environment names" stays true.
- **Y5. The inner run also inherits `PYTEST_ADDOPTS`. BY READING.** A person's `-m` or `-k` there could deselect the one test. No workflow I searched sets it.

## The six questions

1. **Is the variable gone? Yes. OBSERVED.** I put a spy on every read of it. With the variable set in the shell, the only read before configuration ended was the pop itself, in the main process. In both workers it was already absent when they reached the pop. A child process started by a test did not have it, with no workers and with two. A spied collection of the whole tree found no read at collection. Readers:
   - `freesail/settings.py` `settings_path`: inside a function; so are its callers in `settings.py`, `ui/harbour.py`, `agents/consent.py` and `__main__.py`. None runs at import (OBSERVED for all that collection imports).
   - `tests/`: every use is inside a test or a helper.
   - There is one conftest. A plugin named with `-p`, or one installed, could read it earlier. None in use here did.
2. **Does an existing test rely on the shell's variable? None found. BY READING of every use, and OBSERVED** for `test_settings`, `test_server`, `test_view_payload`, `test_ship_gl_frame` and `test_downloads`, with no workers and with two. `monkeypatch.setenv` still works, and the spy saw the game read the values tests set. `own_page.py` passes its own value to what it starts (BY READING).
3. **Do the new tests prove the claim? Mostly.** OBSERVED:
   - Line out, variable set in the shell: all three fail, as the builder says. Variable not set in the shell: two fail, and the first passes, as it must.
   - Pop in a fixture: not noticed (S1).
   - Pop in workers only: case `[0]` fails.
   - A vacuous pass by collecting nothing is caught: that run exits 5. That same strictness is what M1 trips on.
4. **Does the pop hide a fault? None found. BY READING.** No test's purpose is a machine-set variable, except the new one, which sets it itself. Nothing in `freesail/` imports the conftest.
5. **Finding, dealing, judging.** The rest of `pytest_configure` reads nothing from the environment (BY READING). Collection, OBSERVED: 12565 of 14044 collected (1479 deselected) with the variable unset and with it set; the same ids in the same order; the path was not created.
6. **Run under a machine's variable. OBSERVED.** `test_settings.py`, `test_conftest_lists.py` and `test_harbour.py`: 133 passed, 4 deselected, in 366 s. The path was not created.

## What I ran

- Staged worktree: the two collections above; collections for shards 0-2 of 3 and, with `--slow -m "not pace"`, 0-5 of 6; question 6's run; `tests/test_settings.py` alone, 64 passed, and with `-n 2`, 64 passed; the same file under shards i/4: 0, 1 and 2 passed, 3 had one failure (M1).
- Own worktree at d987a232: the five files under the spy, 160 passed with no workers and 160 passed with `-n 2` (27 slow deselected); four plants (line out; fixture; controller only; workers only); the M1 runs and mend; a spied whole collection; a temporary test for the child process and the default place.
- During question 6's run, stand-ins that record a call lay first on the path under the agent programs' names. None was called. They were not on the path in the other runs.
- My own worktree is removed.

## What I did not check

- The whole suite was collected, not run. No slow test was run.
- The cloud itself, and Windows. M1 follows from code that is the same on both.
- The report's own counts for the twenty-five files, and `ruff`.
- The other test files that start a child with the whole environment were read by search, not run (except `test_harbour.py` and `test_downloads.py`).
