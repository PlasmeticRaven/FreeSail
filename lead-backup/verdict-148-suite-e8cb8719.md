# e8cb8719: PASS WITH FINDINGS

No must. The earlier must and should are both met. No test I ran reads or writes a person's default settings file any more. I found no test that now passes for a worse reason. There is one should, on what is still open and named only in part, and four mays.

## MUST

None.

## SHOULD

**S1. Tests still read the person's desktop client file, and section 48 does not say how many or name the shortcut beside it. OBSERVED (the reads); BY READING (the shortcut).**

- With a decoy in the platform's place, 18 tests opened `claude_desktop_config.json` there, most through the harbour's state page. They are in `test_downloads`, `test_view_payload`, `test_claude_door`, `test_harbour`, `test_mcp_server` and truth 7-609. None wrote it; its hash was unchanged.
- `settings.shortcut_path()` is a third place of the same kind: the desktop, or the applications folder. No test I found writes there today. Truth 7-609 posts `write: true` for both the desktop file and the shortcut to a default harbour. Only the refusal it is testing stands between that post and the person's real files.
- This was so before the commit and need not hold it. If the seam in section 48 item (3) is built, it should cover the shortcut too.

## MAY

- **Y1. The worker's own setting of the variable is still not held. OBSERVED.** With the line run in the controller only, all 65 tests passed, since workers inherit the environment. Nothing is wrong today.
- **Y2. The inner run does not assert that two workers ran. BY READING.**
- **Y3. `settings_path(environ={})`, or a child started with a cleaned environment, still finds the person's default file. OBSERVED for the first by a probe.** I found no test that then opens it. The one test that removes the variable (`test_under_a_test_run_the_persons_own_settings_name_no_program`) puts the person's place in its own folder first.
- **Y4. The API door's library opens the person's own profile pointer (`active_config`) when its client is built. OBSERVED** in `test_api_door` and `test_token_doors`, among others, and in one slow test of `test_harbour`. Section 48 names this as open.

## (a) The must: met. OBSERVED

`tests/test_settings.py` with `FREESAIL_SETTINGS` naming a profile that is not there. No failure in any shard:

| Shard | Passed | Inner-run case dealt here |
|---|---|---|
| 0/3 | 18 | `[2]` |
| 1/3 | 30 | none |
| 2/3 | 17 | `[0]` |
| 0/6 | 9 | none |
| 1/6 | 9 | none |
| 2/6 | 9 | `[0]` |
| 3/6 | 9 | `[2]` |
| 4/6 | 21 | none |
| 5/6 | 8 | none |

With two workers as well, shards 0/3, 1/3, 2/3, 1/6 and 5/6 passed (18, 30, 17, 9, 8). These deals are of the one file, not of the whole suite. The cause is gone whatever the deal: the inner run no longer inherits the shard, and a test holds that.

## (b) The should: met. OBSERVED

With the line moved to a session fixture, or to the end of collection, all three tests fail. On the last commit the fixture went unnoticed.

## (c) What the new setting changes

I ran the same tests on two trees: this commit, and the same tree with the parent's `conftest.py` (variable taken out). Both had a decoy settings file and a decoy desktop file in the platform's place. A spy logged opens, looks and writes, in child processes too.

- **Before:** 15 tests opened the default settings file. They are in `test_page_keys` (9), `test_seat_hook` (2), `test_clock_fault` (1), `test_mcp_server` (2) and truth 7-609.
- **Now:** none opens it or looks at it. Those tests look at the file that is not there and get the defaults, as on a machine that has never run the game.
- **Results are the same.** Every test passed on both trees. No test wrote at the default place on either, so none passed because a write there succeeded.
- **Truth 7-609 is safe.** It asks for 403 and for the refusal's own words. A default write that got past the guard would now be refused with other words, so the test would still fail.
- **A default harbour's saves and scenarios places now lie under a file.** Making a folder there fails with "Not a directory" (OBSERVED by a probe). No test I ran tries to.
- **Windows, BY READING.** A path under a file gives "path not found" there, which Python treats as not there. `exists`, `is_dir` and `resolve` all accept it, and the save's refusal is by the path, before anything is opened. Making folders fails there too, with another `OSError`.
- **A stand-in for that error kind, OBSERVED on Linux.** With the setting naming a path whose folders are missing, 21 tests, among them those that use the default, passed, and nothing was made.

## (d) Plants in `tests/test_settings.py`. OBSERVED

| Plant | Result |
|---|---|
| taken out and not set | 3 fail |
| set in a session fixture | 3 fail |
| set when collection ends | 3 fail |
| a makeable path outside the game | 3 fail |
| a makeable path inside `tests/` | 3 fail |
| set in the workers only | 2 fail |
| the machine's value left if there is one | 2 fail |
| the inner run keeps the shard | 1 fails |
| the inner run keeps pytest's own | 1 fails |
| the save's refusal inside the game taken out | 4 fail |
| the inner test renamed, so nothing is collected | 2 fail |
| set in the controller only | **not caught** (Y1) |

## What I ran

All in copies of my own, with a decoy configuration folder.

- This commit, fast tests, no workers: 19 files, 468 passed; then `test_harbour`, `test_claude_door`, `test_outside_door`, `test_mcp_server`, `test_local_runner` and 16 named known truths, 372 passed.
- The parent's `conftest.py`, the same tests less `test_settings.py`: 403 passed and 372 passed.
- Slow tests of `test_harbour`, `test_downloads`, `test_mcp_server`, `test_server`, `test_seat_hook` and `test_clock_fault`: 15 passed.
- The shards, the plants and the stand-in above.
- One failure, of my own making: a first run of the 19 files was struck by my time limit and gave `SystemExit: 143` in `test_the_harbours_load_of_a_broken_save_keeps_the_game_in_hand`. That test passed in the repeat, and alone on both trees.
- A wider run (42 files and all the known truths, two workers) reached its two-hour limit at about 7 per cent with no failure shown. It counts for little.
- Stand-ins that record a call lay first on the path under the agent programs' names in the spied runs. None was called. In the plants and the stand-in run they were not on the path.

## What I did not check

- The whole fast tier, and most slow tests. A default harbour in a file I did not run would not be seen here.
- Windows and macOS, except by reading. The cloud.
- `ruff`, and the builder's own counts.
- The spy did not watch the desktop or the applications folder.
