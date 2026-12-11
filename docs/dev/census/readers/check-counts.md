# Checking reader: the counts of Report-Package128-Census.md

I checked the report at `docs/design/Report-Package128-Census.md` against `docs/dev/census/*.csv`, `docs/dev/census/README.md`, `docs/dev/census/readers/*.md` and my own pytest collection, which collected tests and ran none. The tree is HEAD 71b22d0. `git diff 82053599 HEAD -- freesail tests` is empty. I also diffed every commit named in a table header against 82053599 over `freesail tests data client`, and each diff is empty, so the README's statement about the tree holds.

My own collection, all with `-p no:cacheprovider -o addopts=`, on Python 3.11 with pytest 9.2.0:
- `--collect-only --slow` gives 10,358 tests. The set of ids equals `inventory.csv` exactly: none missing, none extra.
- `--collect-only` with no flag gives 9,664 tests, with "694 deselected" and the footer "694 slow tests left out". That is the 9,663 fast-tier tests plus one browser plan, `test_browser_probe.py::test_the_plans_are_found_and_each_names_its_game`.
- `FREESAIL_SHARD=1/6 --slow` gives 1,757 tests and `FREESAIL_SHARD=4/6 --slow` gives 1,690. Both sets of ids equal the inventory's `shard` column.

## Errors and unsupported figures

Each entry gives the report line, the figure, what I found, and the source.

1. **Line 66 and the table at lines 74-75: "1,355 skip when Node is not installed, and 5 when the machine is Windows", and "Node tests (1,355)" and "bash launcher (5)".** This is wrong. In `inventory.csv`, 1,357 tests carry the Node skip mark. Two of them carry it twice: `test_map_view.py::test_old_bearing_lines_fade_and_are_dropped_from_the_drawing` and `test_view_geometry.py::test_the_cutter_is_drawn_from_her_file`. Only 3 tests carry "the trial's launcher is bash": the truth 7-807 test and the two ids of its parametrized sibling. `tests/test_downloads.py:680` and `:718` hold the only two such marks. The total of 1,360 is right, but the split is 1,357 and 3. Source: `inventory.csv` `skip_marks`, and `grep` of `tests/`.

2. **Line 62: "81 of the 97 groups are split across shards, over 3.3 shards on average."** This is wrong or misleading. The 81 split groups average 3.72 shards. 3.27 is the average over all 97 groups, and 3.27 is not "over 3.3". Source: `inventory.csv`, `xdist_group` by `shard`.

3. **Line 63 and step 2, line 5 (line 442): "24 … spelt differently, and 20 of those fell in another shard."** The table does not support the 20. `inventory-ids-by-pytest-version.csv` has 24 rows. It has a `shard_here` column, and every value in it matches crc32(id) % 6. It has no column for the shard under pytest 9.1.1. Only 3 rows give the 9.1.1 spelling: `test_agents`, `test_subtypes` and `test_weather_script`. All 3 change shard (2→5, 5→1, 0→4). The other 21 rows say only "2 / 4 / 7 ids of the same test", so their 9.1.1 shard cannot be computed. Those 21 cells also contradict the header, which promises "the 3.13 spellings of the same test". The table also does not support "the same 10,358 tests were collected" on 3.13, because it holds no 3.13 count. Source: `inventory-ids-by-pytest-version.csv`, and crc32 as in `tests/conftest.py:797-803`.

4. **Line 25, item 3: "1.2 machine-hours a run".** The units disagree with the body. Line 62 says "4,166 seconds of machine time … 1.2 core-hours", and step 2, line 1 (line 426) says "1.2 core-hours". 4,166 s is summed test time, so it is core time. On a 4-worker machine it is about 0.3 machine-hours of wall. The 4,166 s figure itself checks: in `times-slow.csv`, take each group's largest setup in each shard and subtract the one build per group that would be paid anyway, and the sum is 4,166.07 s. Source: `times-slow.csv`.

5. **Lines 80 and 84: "none of 198 runs had a Windows job" and "none of the 198 whole-suite runs set `windows`".** No table supports this. `cloud-jobs.csv` covers 44 runs, 149 to 197, and every job there is ubuntu-24.04. The numbering also suggests at most 197 runs up to run 197. Line 199 names runs 202 and 203, which are outside the table. The figure 198 is the same as the file count and may be a slip. Source: `cloud-jobs.csv`.

6. **Line 281: "The list with lines is in `docs/dev/census/E-reading.md`".** The path is wrong. The file is `docs/dev/census/readers/E-reading.md`, as line 15 of the report says. This is an internal inconsistency.

7. **Line 265: "`test_captain_trials.py:296` … a digest is always that long".** The reader's notes do not support this item. `readers/E-reading.md` counts one real constant assertion, `test_longitude.py:587`, and does not mention `test_captain_trials.py:296` at all. Source: `readers/E-reading.md`, "constant-assert … 1".

8. **README.md, the `repeat-rest-*` row: "the other 56 candidates".** The tables contradict this. `repeat-rest-a.csv` holds 28 ids and `repeat-rest-b.csv` holds 24, which is 52. Rest-b's own header says four lines of pairs were dropped. The report's 52 (lines 172 and 180) is right, and the README is wrong.

9. **README.md, `order-reversed-*`: "in three parts plus one file", and report line 221: "plus `test_magazine.py`, which a split left out".** No table exists for the `test_magazine.py` run. Only the three part files exist: 0/2 at 5,691 s, 2/4 at 5,967 s and 3/4 at 2,493 s. So "passed whole, in every part" is unsupported for that file.

10. **`trial-pass1.csv` header: "killed, lived, or timed out".** The header contradicts the table. The verdicts are only "lived" (65) and "exit 2" (35, each with a FAILED line). There is no "killed" and no "timed out". The report's count of 35 caught is right once "exit 2" is read as caught.

11. **Measured walls not in any table (unsupported, not wrong).** These are line 23 "89 minutes", line 90 "88 min 57 s", and the "wall here" column at lines 123-128 (38.5, 55.6, 59.3, 38.5, 34.6, 34.6 min). They also feed line 25 "35 to 59" and line 153 "measured here: 59.3 / 34.6". No CSV records a wall for the runs made here. `times-*-by-shard.csv` says "test time summed, not a wall". The same applies to these figures, which have no table:
    - the "checks" walls of 2 h 8 min and 2 h 51 min (line 93);
    - the pace result "2 of 15" (lines 79 and 523);
    - "28 skipped by name" (line 82);
    - the `test_pictures` pair "2 runs of 3" (lines 35 and 234);
    - the suspect-pair table (lines 229-234);
    - runs 202 and 203 (lines 199-201);
    - the "checks" run numbers (line 209).

12. **Minor: line 49 against the tier table at line 44.** The tier table calls fast 9,663 "the default run, `pytest` with no flag". The default run actually collects 9,664 tests, because it includes one browser plan. Line 49 explains this, and B's 9,655 + 8 + 1 = 9,664 agrees. Consider wording the table row as "the fast tier" rather than "the default run".

13. **Minor: the headers and README of `times-fast*.csv` and `times-slow*.csv`.** The README says "Every timed figure is on Python 3.11.18". The `times-fast*.csv` headers end "Python 3.13.18", which is the writer's interpreter, while their description says "python3.11 -m pytest". This reads as a contradiction unless the header names which Python wrote the table. The `repeat-7284.csv` header says "written 2026-11-29 07:5x UTC", which is a time that is not filled in.

## Confirmed

### Section A
- 10,358 tests in 198 files, with unique ids. My `--slow` collection gives the same count and the same set.
- The tiers: fast 9,663, slow 667, pace 15, browser 13. "694 slow left out" (667 + 15 + 12) matches my default collection.
- 97 groups hold 909 tests, and 81 of them are split.
- `gate_5c_cruise` is in 5 shards with a 666 s build.
- The shards: 1,750, 1,757, 1,769, 1,680, 1,690 and 1,712, in `inventory.csv` and `counts-by-shard.csv`. Shards 1 and 4 match my pytest collection.
- `counts-by-file.csv` has 198 files summing to 10,358.
- The 1,360 skip-marked tests in total (the split is wrong; see error 1).
- There are 12 strict xfails, and the list matches: truths 3, 11, 18, 24, 26, 28 and 31, truth 7b-100 (old), the backing and filling, the two schooner studding tests, and the empty reply. `times-slow.csv` shows all 12 as xfailed. `times-fast.csv` shows 1, the empty reply.
- 8 tests skip here, and all 8 are hull git-history tests in both runs. The inventory's `skips_here` and `xfail_here` columns are empty for every row, so this support comes from the times tables only.
- 24 ids differ by pytest version.
- 16 = 13 + 1 + 2, and 8 + 16 + 12 = 36, as arithmetic only.

### Section B
- `times-fast.csv` has 9,664 rows: 9,655 passed, 8 skipped and 1 xfailed.
- Test time is 21,079 s, which is 5.86 h.
- The share of test time by duration:
  - ≥ 5 s: 673 tests, 66.3%;
  - ≥ 20 s: 140 tests, 43.1%;
  - ≥ 60 s: 35 tests, 27.2%;
  - ≥ 1 s: 3,586 tests, which is pass 1's exclusion.
- The dearest tests are 663.2 s, 498.1 s, 299.9 s and 297.8 s.
- The dearest files are 6,542.1 s, 1,514.1 s, 1,133.6 s, 639.1 s and 503.6 s, with test counts 622, 1,108, 1,277, 12 and 50.
- `dup-fast.csv` has 109 rows, and 68 of them are fast-fast, with 1,025 to 1,153 s.
- The slow tier: `times-slow.csv` has 10,343 rows (10,358 − 15 pace), all passed or xfailed or skipped, for 57,061 s = 15.85 h.
- Per shard, the tests are 1,748, 1,755, 1,766, 1,678, 1,689 and 1,707. The test time is 2.53, 3.25, 3.09, 2.45, 2.27 and 2.27 h.
- The group table matches: gate_5c 8 tests, 666 s build, 3,756 s; sampled 10, 49 s, 1,691 s; directed_day 4, 240 s, 1,363 s; gate_5a 4, 196 s, 1,030 s; gate_day 3, 196 s, 832 s; frigate_via 674 s; truth 7-294 811 s.
- Cloud shard medians and maxima from `cloud-jobs.csv`, over 44 runs:
  - medians: 39.95, 64.8, 63.05, 43.5, 37.95, 37.3;
  - maxima: 71.3, 105.2, 96.6, 67.7, 61.0, 67.7.
- The longest shard is shard 1 at 105 min. The longest shard queue is 83.4 min.
- Run wall, from the run's creation to its last shard's end: median 88.7, 3 runs over 120, maximum 177.5. If the pace job is counted, these become 97 / 8 / 185, but the report says "last shard's end", so the report is right. Note that the pace job queued up to 177.5 min.
- `cloud-slowest.csv`, 12 runs: the full sweep's median is 1,317.5 s and truth 7-294's is 987.5 s.
- `shard-model.csv`: every max/min row matches: 56.6/33.3, 62.4/24.8, 89.8/13.6, 45.9/33.3, 35.2/35.2, 52.8/52.8, 42.2/42.2, 27.3/26.4, and 27.3 for 10 and 12 shards.
- The cloud is about 1.1 times slower, and about 39 min in the cloud. Both check against the "wall here" column, which is itself unsupported (error 11).

### Section C
- `scan.csv`: 168 clock and wait rows, plus 109 no-assert rows and 32 unbounded-while rows.
- The candidates: 12 prime plus 52 others is 64.
- MCP "say" (fast): 10/20 idle and 1/10 loaded.
- MCP "held call" (slow): 1/20 and 7/10.
- 7-284: 0/20 and 1/10 in `repeat-prime.csv`. In `repeat-7284.csv`: 1/50, 3/50, 0/20 and 5/20.
- The other 9 prime candidates and all 52 others have 0 failures.
- The round trip: 6/6 and 4/4, at 55.2-61.0 s and 71.4-76.4 s.

### Section D
- `order-alone.csv`: 198 files, 195 passed and 3 "no tests" (boat_names, door_follows, ships_hierarchy), 131.5 min.
- The reversed parts took 95, 99 and 42 min, all passed.

### Section E
- E-reading: 109 no-assert candidates (107 + 2), and 3,736 / 1,204 / 76.
- The unbounded loops: 32 from the scan, 23 sure and 9 bounded, plus 4 sure and 3 low found by reading, which makes 27.
- `mutants.csv`: 100 mutants. By area, 16/14/14/14/14/14/14. By kind, compare 49, constant 16, arith 15, bool 15, not 5.
- Pass 1: 35 caught, all "exit 2" with a FAILED line.
- Pass 2: 65 rows, exactly the 65 that lived pass 1. 38 killed, 13 lived, 11 timed out and 3 not reached (M010, M066, M081). M081 was settled by hand, as `E-survivors.md` says.
- 74 = 35 + 38 + 1, and 26 = 13 + 11 + 2.
- The split is 9/15/2. The 9 are M010, M013, M014, M032, M039, M084, M085, M034 and M015. The 15 gap ids at lines 340-353 match the reader's list, and the 2 unsure are M035 and M036.
- 74/91 = 81%.
- Each gap's verdict agrees with its source. M066 was not reached; M009, M007, M012, M057, M076 and M001 timed out; the rest lived.

### Section F (item 10 only)
- 700 truth functions in 21 files, 570 of them in `test_known_truths.py`, by grep.
- 348 bands, 165 truths, 252 computable, 67 wide, median 0.22, and 4 with neither source nor measure, per `F-pins.md`.

### The "ten things"
- Each number matches the body: 89 / 673 / 66% / 30, 44 / 105 / 177 / 83, 35 / 35-59 / 81 of 97, 74 / 9 / 15 / 2, 27, 10 in 20 / 7 in 10, 1/50 / 3/50 / 5/20, 16, 198 / 2 in 3, and 67 / 252 / 4.
- The exceptions are item 3's "machine-hours" (error 4) and the walls with no table behind them (error 11).
- On "about 30" minutes: 89 × (1 − 0.663) ≈ 30, and for "or 50", 89 × 0.569 ≈ 51. This is a crude proportional check and agrees.

### Table headers
- Every CSV starts with a `#` line that says what the table holds and names a commit or tree.

## Not checked

- The browser-dependent counts: the 13 harbour in-browser tests, 12 fast and 1 slow; truth 7-448; and the 28 skipped when the browser is hidden. No table holds them.
- The shard collection for shards 0, 2, 3 and 5 by pytest. I checked only 1/6 and 4/6.
- How the queueing and run walls are defined, beyond reproducing them from `cloud-jobs.csv`.
- Anything in `C-clock.md` beyond the 168, and the figures in F beyond item 10.
- The "checks" workflow figures (line 209), runs 202 and 203, and the doc line references in F.
- Whether the gaps are what "a player would see". I checked counts only, not the readers' reasoning.
- The E-reading line numbers (`test_studding.py:252` and `:350`, `test_chart.py:2785`, `:21951`).
