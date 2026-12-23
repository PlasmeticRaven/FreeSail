PASS WITH FINDINGS

Read: 1027d147 against its parent. OBSERVED: nothing under freesail/, client/ or data/; fifteen files, all tests, their notes and whole-suite.yml.

## MUST

None. The limit stands, the new step cannot pass having measured nothing, and no fault of the game's was found hidden.

## SHOULD

**1. The budget has left the release and every push check. The lead must know this, and decide.** OBSERVED in the files and by collection: before, the test was in the *fast* tier, so it was collected by the push check (Linux on each checked push; Windows on the trunk, gates and pull requests), by the whole suite's Windows fast tier, and by the release (`--slow -m "not pace"`). Now none of these runs it. INFERRED: it truly measured there, since those jobs install no browser but the painter falls back to the machine's own Chrome or Edge; had there been none, it skipped quietly.
It now runs only in the whole suite, started by hand or on Saturdays. "On both systems" is true only when `windows` is ticked: a default dispatch measures Linux alone, Saturday's run Windows alone. I do not call this a catch given up, because a gating run remains. But a release can now go out with the budget unmeasured. Least mend: the same step in release.yml with a browser installed, or a written rule that a gate's hash has a green whole run with `windows` ticked.

**2. Tell package 128's builder.** Its unmerged list of meant skips (fault 159) holds two lines for these same download skips; the guard no longer counts that file, so the lines are moot. The owner's "Allow, then fix" is still owed: the three cases still never run on Windows, and the red that recalled it is gone.

## MAY

- `ci.yml` dispatched with `slow` ticked runs `--slow` with no `-m`, so it still times the picture beside other workers and can go red for the old reason.
- The workflow test misses a `shell: bash +e {0}` on the step, which would swallow a failed measure (planted: 5 passed). Hold that the step has no `shell` of its own.
- A passing median is neither printed nor kept (`junit-budget.xml` is not uploaded), so a slow drift towards 1.5 s is unseen.
- `close_served` says nothing if its 10 s run out. `tools/browser_probe.py` still stops its server at once, so the same noise can come from the browser plans.
- pyproject.toml and conftest.py say the release runs the pace tests alone. It does not (older than this commit).

## The five questions

**1. Budget.** OBSERVED: 1500 ms and the median of three unchanged. The step runs on shard 0 unless cancelled, after a red shard too. I ran its two commands as the workflow's shell does:

| Case | Step's exit |
|---|---|
| clean | 0 |
| limit set to 1 ms | 1 |
| 0.8 s more spent in the page | 1 |
| test skipped | 1, by the skips' line |
| mark removed, none collected | 5 |
| module skipped at import | 5 |

`-m pace` takes this one test of the file's 13; the other 12 stay in the shards. The workflow test fails if the step is deleted, its `if:` made false, `continue-on-error` or `|| true` added, or the skips' line dropped (each planted).

**2. Guard.** The guard is put right; no catch is given up. OBSERVED: the file imports and drives no browser, its games start with `--no-browser`, and the word entered it only on 11 December with package 135's comment. The skips still show by name in the shard's log (`-rfEs`). Putting the word back fails the new assertion.
The rule is brittle and will misfire again: any comment counts a file, and the guard's own test file is counted today though it drives none. Better least rule: count a file whose *code* imports Playwright or calls `importorskip` on it, with an explicit marker for a file that borrows another's browser. A scan of today's tests by that rule gives the same list less the guard's own file. The test that a comment alone counts would have to change with it.

**3. Opening.** Each wait goes from 30 s to 120 s (also in test_harbour, test_page_keys, test_clock_fault, and the settings' wait in test_ship_gl_frame). It measures the machine; the lead may allow it. OBSERVED, planted:

| Page | Result |
|---|---|
| messages 40 s late | opened at 42 s (the old wait would fail) |
| messages never handled | failed at 120 s |
| script never returns | failed at 130 s |

So a hang still fails. The words tell connected or not, message come or not, read or not, and page errors: enough to say which stage held, not why. Each of the three waits has its own 120 s. The other files' waits fail with the plain time-out. A page that merely became slow, 30 to 120 s, now passes unseen; that is the price. Run 301's cause remains unfound.

**4. Shutdown.** OBSERVED: freesail/ui/server.py is unchanged. With the wait removed, the new test fails with InvalidState, so the test has teeth. The fault is in uvicorn 0.54. INFERRED: the game uses the same uvicorn, so a player who closes the page and stops the game in the same instant can see that traceback. OBSERVED in the tests' server: the painter was still closed in that case, so the game's own cleaning-up ran. Untidy, not harmful; worth a line in the carried faults.

**5. Other files.** OBSERVED: no assertion or test removed. Collected in the eleven files: 278 before, 280 after; the two added are the new shutdown and workflow tests. Without pace: 278 and 279, the budget being the one that left.

## What I ran (Linux, 4 cores)

- test_workflows and test_browser_skips: 9 passed.
- The budget alone, twice: 1 passed each.
- test_picture_gl, test_ship_gl_frame, test_pictures, `--slow -n 3`, without pace: 34 passed.
- On an unaltered copy of the commit: test_page_keys, test_page_credits, test_clock_fault: 88 passed; test_downloads: 21 passed.
- The plants above, in a copy since removed.

## Not checked

Windows; the cloud (run 302 not read); test_harbour, test_ship_gl and the other view files run whole; whether a cloud runner alone meets 1.5 s; whether the release's runners did measure the budget before.

# The commit on top, bf528fc7

PASS WITH FINDINGS

Six files: three workflows, two test files, TuningNotes. OBSERVED: no code of the game.

**MUST:** none. **SHOULD:** none. My first SHOULD above (the budget gone from the release and the push check) is answered.

**MAY**

- The workflows' test still passes if shard 0 is excluded from the matrix (whole suite, release), or if the release no longer waits for its `checks` job. Hold that the matrix is `shard` (and `os`) with no `exclude`, and that `release` needs `checks`.
- The other page tests' waits (test_page_keys, test_harbour, test_clock_fault, the settings' wait in test_ship_gl_frame) still look at animation frames only, so they keep the weakness mended in `open_page`.
- The first section's smaller notes on printing or keeping a passing median, on `close_served` and on `tools/browser_probe.py` still stand.

**1. Where the budget is measured.** OBSERVED in the files: the same commands stand in all three, on shard 0's machine, after the shard, red or not.

- *fast-tier.yml:* on every system it is called for. That is Linux on each checked push; Windows on the trunk, gates, pull requests and when asked; and Windows in the whole suite's default dispatch.
- *release.yml:* Linux.

I ran the commands under both shells (the job's bash, and the release's plain `bash -e`), with the same results:

| Case | Exit |
|---|---|
| clean | 0 |
| limit set to 1 ms | 1 |
| 0.8 s more in the page | 1 |
| skip | 1 |
| none collected | 5 |

The browser's install follows the shard in fast-tier.yml and release.yml. In whole-suite.yml it comes before the shard, whose own tests want it. INFERRED for the cloud: the budget draws with that browser, since the painter tries Playwright's Chromium before the machine's Chrome or Edge, unless one is named by the environment. Here one is named, so I could not see that order at work. A new cost: a failed browser download now turns shard 0 of a push check red.

**2. The `--deselect` by name.** The caution is right about pytest: a name that matches nothing is passed over in silence. But a rename already fails the workflows' test, which looks in the test's file for the pace mark directly above that very name. OBSERVED: test renamed, 1 failed; mark removed, 1 failed. So it is safe and nothing more is needed. With the line as written, two workers and `--slow`, the file's other 12 tests ran and passed and the budget did not run.

**3. The workflows' test.** OBSERVED, each planted in each of the three files, and each failing it: step gone; `if: false`; a shell of its own with `+e` (my earlier MAY, now held); `continue-on-error` on the step or on the job; `|| true`; the skips' line gone; the browser gone. 24 of 24 caught. A job-level `if: false` is caught in two files and not in release.yml; there the release would be skipped with it, so nothing goes out (INFERRED).

**4. ci.yml.** The two lines are comment only. They change nothing that runs, and they are true.

**5. `open_page`.** OBSERVED: no wait shortened (120 s each), no assertion dropped, two tests added (14 to 16 functions).

| Page | Result |
|---|---|
| never draws | fails at 122 s, "was not drawn", with what it had |
| draws 33 s late | opens, with a warning in the run |
| no animation frames, new way | opens |
| no animation frames, old way of looking | fails, and says she is drawn and no frames come |
| script hangs while loading | fails by itself, 4 of 4 |
| script hangs after connecting | **holds until the run's time limit, 2 of 2** |

The last row corrects my first section, where I said a hang still fails: I had tried only a hang while loading. A hang after connecting ends only at the hour's limit in the shards, and on Windows that ends the worker. TuningNotes says so, and says it was so before; I did not try the older code. It is still a failure, not a pass.

**6. TuningNotes.** It agrees with what I inferred and goes further: the push check's results show the budget ran and passed on both systems, on the runner's own browser. For the release it says it cannot tell, which is also where I stood. I did not read that run's results myself.

**What I ran** (Linux, at most two workers; other work was running on the machine for part of it): test_ship_gl, test_workflows and test_browser_skips with `--slow`: 71 passed. The plants above, in a worktree since removed.

**Not checked:** Windows; the cloud (run 305 not read); the browser's install itself.
