# Package 128, step 2: independent check of "the same tests have the same outcomes, before and after"

Reader: an independent checking reader (read and compute only; no test run, no edit in the repository).
Checkout read: /root/p128/wt at HEAD c38690a6. Data: /root/p128/wt/docs/dev/census/step2/ and /root/p128/proof/union/.
Method: Python scripts of my own (/root/venv311/bin/python; ElementTree for junit, csv for the inventories).
Every junit testcase was mapped to an inventory id by building, for each inventory id, the junit
(classname, name) pytest would write for it (pytest's `mangle_test_address`: split at the first "[",
path "/" to ".", ".py" dropped, "::" to "."), and for an AFTER id with an xdist group the address
`<id>@<group>` plus "]" when the id is parametrised. Outcome of a case: no child = passed;
`<skipped type="pytest.xfail">` = xfailed; other `<skipped>` = skipped (with its message);
`<failure>` = failed; `<error>` = error; more than one child would have been flagged (none was).
Skip/xfail messages were compared in full. The author's tables were not used for any figure below;
they were checked against these figures afterwards. The scripts are at
/tmp/claude-0/-home-user-FreeSail/acde37cd-f8dd-5b89-879e-e040babde136/scratchpad/ (census_check.py, map1.py, analyse*.py).

**Result: no discrepancy found in the claim.** Every figure the author gives was reproduced. The
notes at the end are about what the files cannot show, and small points of presentation.

## 1. Inventories (before/inventory.csv, 2e06c38; after/inventory.csv, 36e56e9)

| | before | after |
|---|---|---|
| ids | 10,764 | 10,773 |
| fast / slow / pace / browser | 10,023 / 713 / 15 / 13 | 10,032 / 713 / 15 / 13 |
| xdist groups | 99 | 99 |

- Ids gone: **0**. Ids new: **9**, all in tests/test_lateen_whole.py, all tier fast:
  - `test_drifting_astern_near_the_wind_she_is_told_fill_away_and_it_fills_her[by-day-30kn]`, `[by-night-15kn-shifted-ten-points]`, `[by-night-20kn-shifted-six-back]`
  - `test_past_the_far_point_with_sternway_the_wear_that_will_not_answer_says_so_truly`
  - `test_a_wear_given_up_by_a_ship_of_today_says_what_it_said` (group test_lateen_whole.py::polacre)
  - `test_hove_to_in_her_air_and_the_wind_risen_she_forereaches_and_is_hove_to_no_longer` (group test_lateen_whole.py::polacre)
  - `test_said_hove_to_at_her_near_point_she_is_kept_so_lying_to_a_point_inside_it`
  - `test_hove_to_no_longer_with_her_topsail_to_the_mast_fill_away_is_named_taken_and_fills_her[by-night]`, `[by-day]`
- Over the 10,764 common ids: tier differs **0**; skip_marks text differs **0**; xfail_marks text differs **0**;
  skips_here / xfail_here / params / file differ 0.
- Columns that do differ, both expected from the change:
  - `shard` differs for 9,014 ids (the new sharding);
  - `xdist_group` differs for 4 ids, a rename only, membership unchanged: tests/test_studding.py
    `test_studding_sails_draw_at_nine_points[frigate]` and `test_brought_up_to_six_points_they_shake_strain_and_carry_away[frigate]`
    `test_studding.py::brought_up[0]` → `test_studding.py::brought_up#0`; the same two `[schooner]` `brought_up[1]` → `brought_up#1`
    (commit 36e56e9). `shard_if_by_group` differs for the same 4.
- The before inventory has no `timing_key` or `marks` column (those exist only from the after tool), so
  "marks" other than skip/xfail cannot be compared before/after from these files.
- The skip/xfail mark columns agree with the runs on both sides: the 12 xfail-marked ids (all strict=True)
  are xfailed in the slow runs (1 of them, tests/test_agents.py, also in the fast halves); the 1,357 ids
  with a "Node is not installed" skip mark and the 3 with "the trial's launcher is bash" all passed (their
  conditions do not hold here, as skips_here says).

## 2. Outcomes, fast tier (before/junit-fast-0of2.xml + 1of2; after/junit-fast-0of2.xml + 1of2)

- junit cases: before 5,053 + 4,971 = 10,024; after 5,642 + 4,391 = 10,033. Every case maps to an
  inventory id (**0 unmatched**, before and after); in the after files 704 + 325 cases carry the "@group"
  suffix; no grouped id appears without it. No id appears twice within a file or in both halves (**0**).
- The ids run = every tier-fast id (0 missing, before and after) plus one more:
  `tests/test_browser_probe.py::test_the_plans_are_found_and_each_names_its_game` (tier browser, no slow mark), on both sides.
- Before vs after, per id: 10,024 ids in both; **10,024 the same outcome** (skip and xfail messages
  identical in full); **0 differ, 0 gone; 9 new, all passed**. Failed 0, error 0 on both sides.
- Non-passed (identical before and after): 1 xfailed
  `tests/test_agents.py::test_an_empty_reply_at_an_urgent_event_counts_and_words_end_the_count`; 8 skipped,
  each a runtime skip for the missing commit f5be9110: test_hull_brig.py (2, [data/ships/brig.yaml],
  [data/ships/merchant-brig.yaml]), test_hull_cutter.py (1), test_hull_frigate.py (1), test_hull_lugger.py (1),
  test_hull_schooner.py (2, [privateer-schooner], [topsail-schooner]), test_hull_smack.py (1).
- Groups: before, 52 of the 67 groups with fast-half tests had tests in both halves; after, 0 of 67.

## 3. Outcomes, slow tier (junit-slow-0of6 … 5of6, --slow -m "not pace")

- junit cases: before 1,828 + 1,811 + 1,824 + 1,756 + 1,756 + 1,774 = 10,749; after 1,674 + 1,589 + 1,615
  + 2,734 + 1,578 + 1,568 = 10,758. **0 unmatched**; no id in two shards; ids run = every non-pace
  inventory id (0 missing) and no pace id, on both sides (10,764 − 15 = 10,749; 10,773 − 15 = 10,758).
- Each id ran in the shard its own side's inventory `shard` column names (0 exceptions before, 0 after).
- Per id: **10,749 the same outcome** (messages identical in full), **0 differ, 0 gone, 9 new all passed**;
  failed 0, error 0.
- Non-passed (identical before and after): the 8 skips of §2 and 12 xfailed: test_agents.py (the one of §2),
  test_catalogue.py::test_backing_and_filling_keeps_her_place_and_leaves_her_lying_to, test_known_truths.py
  truths 3, 11, 18, 24, 26, 28, 31 and 7b_100_old, test_studding.py `[schooner]` (2).
- The 15 pace tests ran in none of these runs, before or after; their outcomes are not covered by these files.

## 4. Counts (mine; author's figures in brackets)

| run | passed | skipped | xfailed | failed | error | total |
|---|---|---|---|---|---|---|
| fast before | 10,015 [10,015] | 8 [8] | 1 [1] | 0 | 0 | 10,024 |
| fast after | 10,024 [10,024] | 8 [8] | 1 [1] | 0 | 0 | 10,033 |
| slow before | 10,729 [10,729] | 8 [8] | 12 [12] | 0 | 0 | 10,749 |
| slow after | 10,738 [10,738] | 8 [8] | 12 [12] | 0 | 0 | 10,758 |

All agree. Each file's `<testsuite>` attributes (tests, skipped = skips + xfails, failures 0, errors 0)
agree with my per-case counts, per file.
compare-fast.csv and compare-slow.csv (10,773 rows each, one per id of either inventory): tier_before,
tier_after, outcome_before, outcome_after and verdict agree with my recomputation on **every row**
(verdicts 10,764 same, 9 new; blanks = not run: fast 749 before / 740 after, slow 24 / 15).
One presentational point: the `message` column is cut at 200 characters (9 xfail reasons in
compare-slow.csv are longer, up to 557); my full-length comparison finds them identical, so no verdict changes.

## 5. Shards

- after/inventory.csv: every one of the 10,773 rows has exactly one shard, 0–5 (1,677 / 1,591 / 1,618 /
  2,736 / 1,580 / 1,571; counts-by-shard.csv agrees, before and after). Every one of the 99 groups lies in
  one shard (0 groups in more than one). Confirmed in the runs too: 0 groups across the after slow shards,
  0 across the after fast halves. (Before: 81 of 99 groups had tests in more than one slow shard.)
- union files (/root/p128/proof/union/; the one key-shaped id masked as the inventories mask it):
  fast-whole.txt 10,033 distinct ids; 2-split 5,642 + 4,391, 0 in two, 0 in none, 0 outside the whole;
  3-split 3,164 + 3,157 + 3,712, 0 in two, 0 in none, 0 outside the whole. **union-fast.csv is right.**
  fast-whole.txt = the after inventory's 10,032 tier-fast ids + the browser probe test above, in the
  inventory's order.
- The two halves' lists equal, as sets, the after fast junit halves (fast-0-of-2.txt = ids of
  after/junit-fast-0of2.xml; fast-1-of-2.txt = after/junit-fast-1of2.xml; 0 differences each way).

## 6. pytest 9.1.1 (pytest-9.1.1/inventory.csv vs after/inventory.csv, both 36e56e9)

10,773 / 10,773 rows; timing keys distinct in each; the same set of keys (and the same order). Matched
by timing key: nodeid spelt differently **24** (test_agents 1, test_bill_by_fit 2, test_lateen_whole 4,
test_observer 7, test_officer 2, test_orders 2, test_subtypes 1, test_three_decks 2, test_weather 2,
test_weather_script 1: 9.2 writes `textN`/`wordsN`-style ids where 9.1.1 writes the long values);
shard, tier, xdist_group, marks (and skip/xfail columns) differ **0**; 99 groups, 0 in more than one shard,
under either. **pytest-versions.csv is right.** Not in its table: `shard_if_by_group` differs for 17 of the
24 respelt ids; that column is a crc32 of the id (tools/test_census.py:217), a diagnostic of the old
scheme, not the shard the harness uses, so this is expected.

## 7. Scope of the change (git, in /root/p128/wt)

- `git diff 42ed850 36e56e9 -- freesail data client`: **empty**. Between 2e06c38 and 36e56e9 the only
  change under freesail/, data/, client/ is freesail/evolutions/scripts.py, and it came with the trunk
  (2e06c38..42ed850 touches freesail/evolutions/scripts.py and tests/test_lateen_whole.py, 6 new test
  functions = the 9 new ids; test_lateen_whole.py is the same at 42ed850 and 36e56e9). 2e06c38 and
  42ed850 are both ancestors of 36e56e9.
- tests/*.py other than tests/conftest.py, 42ed850..36e56e9: 17 files, **60 lines removed, 0 added**:
  56 × `@pytest.mark.slow` (test_captive 2, test_chart 1, test_chart_audit 1, test_company_moved 1,
  test_court 4, test_far_action 10, test_far_last_list 1, test_known_truths 20, test_laid_afloat 2,
  test_mends_126 3, test_observer 1, test_prize_court 1, test_prize_scenarios 2, test_prizes 3,
  test_range_audit 2, test_rig_words 1, test_take_up_at_anchor 1), and in test_prize_court.py and
  test_prize_scenarios.py each `import pytest` with the blank line after it. **Nothing else.**
  (Neither prize file names `pytest` any more.) The 713 slow-tier ids are unchanged, so these tests'
  tier now comes from tests/conftest.py and tests/timings.csv.
- Changed outside tests/*.py in the same range, for the record: tests/conftest.py, tests/timings.csv
  (new), pyproject.toml (pytest-xdist>=3.8, pytest-timeout>=2.3 added, markers every_hull and
  every_scenario registered), .github/workflows/ci.yml and whole-suite.yml, tools/test_census.py, docs.
  c38690a adds to 36e56e9 only docs and 3 lines in tools/test_census.py (nothing under freesail, data,
  client, tests or pyproject.toml).

## 8. The clock- or order-dependent tests

The brief names "six" but lists seven; all seven are here. Every run in which each ran: **passed**.

| test | tier | fast before | fast after | slow before | slow after |
|---|---|---|---|---|---|
| tests/test_known_truths.py::test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge | fast | passed (0of2) | passed (0of2) | passed (2of6) | passed (1of6) |
| tests/test_mcp_server.py::test_a_say_that_waits_in_vain_returns_the_sentence_and_never_hangs | fast | passed (1of2) | passed (0of2) | passed (5of6) | passed (5of6) |
| tests/test_mcp_server.py::test_a_held_call_sends_progress_until_the_turn_opens | slow | not run (slow tier) | not run | passed (3of6) | passed (5of6) |
| tests/test_mcp_server.py::test_a_continued_stand_by_shows_since_when_and_the_notable_lines_and_a_say_ends_it | fast | passed (1of2) | passed (0of2) | passed (5of6) | passed (0of6) |
| tests/test_pictures.py::test_the_api_door_shows_the_model_the_chart_and_the_ships_view_and_the_stub_says_what_it_saw | fast | passed (0of2) | passed (1of2) | passed (2of6) | passed (4of6) |
| tests/test_pictures.py::test_the_mcp_bridge_returns_the_chart_and_the_ships_view_as_images_that_are_not_blank | fast | passed (0of2) | passed (1of2) | passed (0of6) | passed (4of6) |
| tests/test_replay.py::test_the_fingerprint_is_of_the_code_and_the_data_and_not_of_the_line_endings | fast | passed (1of2) | passed (1of2) | passed (1of6) | passed (0of6) |

(The two test_pictures.py tests, group test_pictures.py::game, were in different slow shards before, 2 and
0; after, both in shard 4.)

## What these files cannot show, and small points

1. **The hash of the after fast halves.** after/walls.txt says ed22f55; the junit files hold no hash.
   That ed22f55's halves are 36e56e9's cannot be proved from the junit files alone. What can be checked:
   the after fast junit halves equal (as sets) /root/p128/proof/union/fast-{0,1}-of-2.txt, which are
   byte-identical to /root/p128/proof/fast-wt-{0,1}.txt and fast-rt-{0,1}.txt; nothing in those files
   says which hash each was collected on. "Same order" cannot be checked from junit, whose order is the
   order of execution. The only change ed22f55..36e56e9 is tests/conftest.py (the group key `[i]` →
   `#i`), which touches 4 ids, all tier slow, none in the fast halves.
2. **union-fast.csv names no hash.** Its header says "on the hash reported" but no hash is in the file
   (the other CSVs carry `| commit … |`); the union lists carry none either.
3. **Untracked:** union-fast.csv, pytest-versions.csv and marks.csv are not committed (git status shows
   them `??`); they are not in c38690a.
4. **The pytest version** of pytest-9.1.1/inventory.csv is not written in that file or in
   /root/p128/proof/inv-911.log; the 24 respelt ids are consistent with another pytest's id generation.
5. **after/walls.txt** has two slow-0of6 lines: ed22f55 (start 05:24 UTC, wall 2,198 s) and 36e56e9
   (06:05:56 UTC, wall 2,304 s). The committed after/junit-slow-0of6.xml is the 36e56e9 run (its timestamp
   is 06:05:56); the ed22f55 run's junit is not among the files. Every walls line has exit=0, and every
   committed junit's timestamp matches its walls line's start.
6. compare-*.csv messages are cut at 200 characters (see §4); no effect on any verdict.
7. No key-shaped string is left unmasked in the step2 files (each `sk-ant-` is followed by the mask).

---

# Second check: 04fd343

Same method as above, recomputed from the raw files with my own scripts (same scratchpad folder:
m_map.py, m_inv.py, m_out.py and the inline checks). Before = before/ (2e06c38). After =
docs/dev/census/step2/merged/ (04fd343c4bb0). after/inventory.csv (36e56e9) is used only to tell the
two merges' new ids apart. I read the checkout at HEAD eae3fd1. I ran no tests and changed nothing in /root/p128/wt.

**Result: every claim holds. The one difference in outcome is the one the author names (truth 7-284,
fast tier). I found no other discrepancy.** The notes at the end cover what the files cannot show.

Ancestry (git): 2e06c38, 36e56e9 and 6e5039c are ancestors of 04fd343. 9a877dd is an ancestor of
42ed850 and not of 2e06c38. 9e116df is an ancestor of 6e5039c and not of 42ed850. On the trunk's first-parent line, the only
commits that touch tests/, freesail/, data/, client/ or docs/primer/ are 9a877dd (2e06c38..42ed850) and
9e116df (42ed850..6e5039c). The Concepcion range 42ed850..6e5039c changes 32 files.

## S1. Ids (claim 1): holds

- merged/inventory.csv has 10,897 ids: fast 10,148, slow 720, pace 16, browser 13, in 101 groups.
- Of the baseline's 10,764 ids, **10,755 are in 04fd343, with the same tier for all 10,755**. Skip-mark
  and xfail-mark text is unchanged for all of them. xdist_group differs for the 4 test_studding.py ids only,
  the `[0]`→`#0` rename found in the first check.
- **9 gone.** All 9 are still in 36e56e9, so the Concepcion merge removed them:
  - test_laid_afloat.py (slow): `test_truth_a_hull_laid_up_or_taken_up_at_her_anchor_rides_afloat_through_a_tide[seventy-four-{brest,cadiz,ferrol}-ordinary]`.
    In 04fd343 the same three appear as `[three-decker-{brest,cadiz,ferrol}-ordinary]`. The parameters
    are data-driven: the deepest hull at each port, from the ship files. test_laid_afloat.py is the same
    at 42ed850 and 6e5039c, so the change came from the new data/ships/three-decker.yaml.
  - test_primer.py (fast): `test_orders_block[28-the-ships.md:{42,50,62,71,83}]` → `:{43,51,63,72,84}`.
    The Concepcion merge inserts one table row at line 29 of docs/primer/28-the-ships.md, so each line
    number moves by one.
  - test_schooner_mast.py (fast): `test_the_guard_reads_nineteen_files_…` → `test_the_guard_reads_twenty_files_…`
    (renamed in that merge's diff of tests/test_schooner_mast.py).
- **142 new.**
  - 9 are in 36e56e9 already. These are the first merge's, all in test_lateen_whole.py.
  - 133 are in 04fd343 only, the Concepcion merge's: 122 fast, 10 slow, 1 pace. By file: test_view_geometry 58,
    test_concepcion 24, test_laid_afloat 7, test_lateen_whole 6, test_view_action 6, test_primer 5,
    test_bill_by_fit 3, test_schooner_mast 3, and 2 or 1 in each of 15 more files.
  - The pace one is `tests/test_concepcion.py::test_truth_7_739_three_of_her_crewed_hold_the_crewed_floor`.
- ids-by-merge.csv (151 rows): its change, merge and tier columns agree with mine on every row. Its
  9 + 133 split is right. It labels the gone ids "gone (renamed)". By my reading 4 of the 7 new
  test_laid_afloat ids (lorient ×2, rochefort ×2) are new cases, not renames; only brest, cadiz and ferrol
  replace gone ids. The total of 9 gone is unaffected.

## S2. Fast tier (claim 2): holds

- merged/junit-fast-0of2.xml has 5,652 cases and 1of2 has 4,497, 10,149 in all.
  - Every case maps to an inventory id: 0 unmatched, and no grouped id appears without its "@group".
  - No id is in both halves.
  - The ids run are every tier-fast id (0 missing) plus the same browser probe test as before.
- Ids run on both sides: 10,018. That is 10,024 − 6, since the 5 test_primer and 1 test_schooner_mast gone ids were fast.
  **10,017 have the same outcome**, and the skip and xfail messages are identical in full. **1 differs**:
  `tests/test_known_truths.py::test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge`.
  It passed before (fast-0of2, 0.389 s) and **failed** on 04fd343 (fast-0of2, 0.684 s). The junit message is
  `AssertionError: (0.017001528998662252, 0.012176104006357491)` / `assert 0.017001528998662252 < (1.25 * 0.012176104006357491)`.
  That is a ratio of 1.40 against a limit of 1.25.
- New ids run in the fast halves: 131 (9 + 122). **All passed.**
- **Totals after: 10,139 passed, 8 skipped, 1 xfailed, 1 failed, 0 error.** These are the author's figures. The
  8 skips (the f5be9110 hull tests) and the xfail (test_agents.py) are the same ids and messages as before.
  walls.txt gives fast-0of2 exit=1 and every other run exit=0, which matches.

## S3. Slow tier, six shards (claim 3): holds

- Cases: 1,765 + 2,471 + 1,643 + 1,800 + 1,612 + 1,590 = 10,881.
  - 0 unmatched, and no id is in two shards.
  - The ids run are every non-pace id (10,897 − 16) and no pace id.
- Ids run on both sides: 10,740 (10,749 − 9 gone). **All 10,740 have the same outcome**, messages
  identical in full. This includes truth 7-284, which **passed** in slow-1of6 (0.994 s).
- New ids run: 141 (9 + 132). **All passed.** The 142nd new id is the pace test above. Pace is excluded
  from every run, so it ran in none and its outcome is not in these files.
- **Totals after: 10,861 passed, 8 skipped, 12 xfailed, 0 failed, 0 error.** These are the author's figures. The 12
  xfailed are the same 12 ids as before.
- merged/compare-fast.csv and compare-slow.csv have 10,906 rows each, one per id of either inventory.
  Tiers, outcomes and verdicts agree with my recomputation on **every row**:
  - fast: 10,754 same, 142 new, 9 gone, 1 outcome differs (truth 7-284);
  - slow: 10,755 same, 142 new, 9 gone.

  One small point: the `message` column is empty on the truth 7-284 row. The failure text is only in the junit file.

## S4. Shards (claim 4): holds

- Every one of the 10,897 rows has exactly one shard, 0–5: 1,768, 2,474, 1,647, 1,803, 1,614 and 1,591.
  counts-by-shard.csv agrees.
- All 101 groups each lie in one shard (0 split). Two groups are new since 36e56e9:
  `test_concepcion.py::her` and `test_concepcion.py::spec`.
- **Each id ran in the shard its inventory names: 0 exceptions** among 10,881.
- No group has tests in more than one slow shard (0 of 101), and none has tests in both fast halves (0 of 69).
- The two fast halves are disjoint and together hold every tier-fast id, plus the browser probe test.
- The one key-shaped id is masked in every merged/ file.

## S5. Scope (claim 5): holds

- `git diff 6e5039c 04fd343 -- freesail data client` is **empty**.
- tests/*.py other than conftest.py, 6e5039c..04fd343: 18 files, **61 lines removed and 0 added**:
  - 56 × `@pytest.mark.slow` and the two `import pytest` lines, each with its blank line, in
    test_prize_court.py and test_prize_scenarios.py. These are the same files and the same counts as in the first check.
  - **plus** test_concepcion.py's one line, `@pytest.mark.slow  # about 24 s, as the 74's twin is in the
    slow tier (tests/conftest.py)`. At 6e5039c it is line 665, above `test_her_helm_as_tuned_holds_truths_6_and_17`.

  Nothing else changed. In 04fd343 that test is named in tests/conftest.py (SLOW_TESTS, line 698). Its
  tier in the inventory is slow, and it passed in the slow shards.
- Changed since the baseline under freesail/, data/ and client/: data/people/three-decker.yaml,
  data/ships/three-decker.yaml, freesail/crew/quarters.py, freesail/orders/gunnery.py and
  freesail/world/ships.py (all from the Concepcion merge), and freesail/evolutions/scripts.py (from the first merge). Nothing else.

## S6. The seven clock-and-order tests on 04fd343 (claim 6)

| test | tier | fast halves | slow shards |
|---|---|---|---|
| test_known_truths.py::test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge | fast | **failed** (0of2) | passed (1of6) |
| test_mcp_server.py::test_a_say_that_waits_in_vain_returns_the_sentence_and_never_hangs | fast | passed (0of2) | passed (1of6) |
| test_mcp_server.py::test_a_held_call_sends_progress_until_the_turn_opens | slow | not run (slow tier) | passed (5of6) |
| test_mcp_server.py::test_a_continued_stand_by_shows_since_when_and_the_notable_lines_and_a_say_ends_it | fast | passed (0of2) | passed (4of6) |
| test_pictures.py::test_the_api_door_shows_the_model_the_chart_and_the_ships_view_and_the_stub_says_what_it_saw | fast | passed (0of2) | passed (2of6) |
| test_pictures.py::test_the_mcp_bridge_returns_the_chart_and_the_ships_view_as_images_that_are_not_blank | fast | passed (0of2) | passed (2of6) |
| test_replay.py::test_the_fingerprint_is_of_the_code_and_the_data_and_not_of_the_line_endings | fast | passed (0of2) | passed (5of6) |

On truth 7-284, the files show three things:
- The test function and its helper `_the_eleven_alone` are byte-identical at 2e06c38 and 04fd343.
- freesail/world/tide.py and geo.py are unchanged, and no tide data changed.
- The same test passed on the same hash in slow-1of6.

The failure is a timing assertion. Nothing these files show changed the code it measures. The author's five-runs-alone record
(/root/p128/proof/t7284.txt: 5 × exit=0 on 2e06c38 and 5 × exit=0 on 04fd343) is exit codes only. I could
not check it further and did not re-run it.

## What these files cannot show (second check)

1. **The hash run.** As in the first check, the junit files carry no hash. That the merged/ runs are
   04fd343 rests on walls.txt (commit=04fd343 on all 8 lines; each junit timestamp matches its walls start).
   What the files do confirm is that the ids match merged/inventory.csv, which is 04fd343, exactly: 0
   unmatched, 0 missing. By ids alone, 04fd343 cannot be told from its parent 4ae65ca. The only
   difference between them is the test_concepcion.py decorator moved into SLOW_TESTS, and that test's tier is slow either way.
2. **Truth 7-284's cause.** One failure under load against passes everywhere else is consistent with a clock
   test. The files cannot prove the cause.
3. **The new pace test** (`test_truth_7_739_three_of_her_crewed_hold_the_crewed_floor`) ran in no
   run. "The new ids all passed" covers 141 of the 142.
4. Outside the claims, for the harness: 227 ids keep their nodeid from 36e56e9 to 04fd343 but have a different
   `timing_key`. 168 of them are in test_view_geometry.py. These keys carry an index (for example `[path=18]` → `[path=19]`), so a new ship file shifts them. That can affect only how the shards are dealt. It
   does not affect the outcomes checked here.
