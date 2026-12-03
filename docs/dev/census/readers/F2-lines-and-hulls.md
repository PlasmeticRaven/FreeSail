# F2: lines and hulls (reader's findings)

Commits read: the checkout at 82053599 ("old") and origin/claude/dreamy-darwin-d77nty at bb3b68b8 ("new", fetched; read with `git show`).
Line numbers are given for both where they differ. `tests/test_mends_126.py` differs between the two only by truth 7-778's drift pin (+19 lines before 7-779 in new). The 7-774 and 7-779 code is otherwise the same.
`tests/test_take_up_at_anchor.py` and `tests/conftest.py` are the same in both.

## 1. Truth 7-779: counts sitting at a whole-number line

Verdict: confirmed as the project's own record (new only). The individual counts are not recorded, so the zero margin cannot be checked by reading.

- **The bounds, truth 7-779 b** (the passage truth):
  - `PASSAGE_ASTERN_MIN = 5` and `PASSAGE_ABACK = 1`: old 1212-1213, new 1231-1232.
  - Applied in `_worse`, old 1328/1330, new 1347/1349: `a["astern"] > b["astern"] + 5` and `a["aback"] > b["aback"] + 1` count as worse. So "at the line" means mine = yardstick + 5 minutes astern, or + 1 time aback, which still passes.
  - The verdict is the set equality `assert set(outside) == declared`, old 1388, new 1407. `PASSAGE_DECLARED` (old 1223, new 1242) has 18 entries.
- **The record:** new `docs/design/Report-Package126.md` section 14, lines 880-892 (not in old). It says that "six cell-seeds sit exactly at a whole-number line (no minute astern or time aback to spare)":
  - minutes astern: the bilander in 12-heading seed 7, and in 25 seed 3;
  - times aback: brig 20-38 seed 11, merchant brig 25 seed 8, topsail schooner 12-heading seeds 3 and 8.
  - Also: brig 12-heading seed 3 has 0.16 nm of way to spare.
  - Outside, three cell-seeds are one minute astern beyond the line, and the cutter in 20-38 is 0.14 to 0.77 nm beyond.
  - "The yardstick's own choice ... sits at its line on eight cell-seeds."
  - It "runs in the whole suite, pinned to ubuntu-24.04; on another system's arithmetic any of these could cross."
- **No per-cell counts are written down** for those six, neither in the test, nor in section 9 (new 512+, old the same), nor in `docs/dev/TuningNotes.md`. So "recorded value = bound" exists only as the report's sentence. It is a zero-margin pin by the report's own words. The figures themselves cannot be checked by reading.
- **The 74's aback line, truth 7-779 proper** (`test_truth_7_779_her_spar_shifted_...`, old 1037, new 1056, slow by the in-file mark):
  - The assert is `on["aback"] <= off["aback"]`, old 1051, new 1070.
  - Recorded at new `Report-Package126.md`:879: "aback 0, 0 and 1 against 0, 0 and 1, at the line".
  - The 74 is 1 against 1, a zero margin. The cutter and brig are 0 against 0, also at equality.
  - Confirmed as recorded (new only).

## 2. The stand-in's rule D exact pin

`test_truth_7_779_b_the_stand_in_carries_rule_d_where_it_acts`, old 1392, new 1411. The exact tuple is at old 1398-1403, new 1417-1422.

- **What it pins:** `_spar_passage("frigate-36", "20-38", 3, "trunk")` must give exactly:
  - `(round(made_good, 2), astern, aback, brought_to) == (12.56, 17, 5, 5291)`.
  - That is one passage in the default gusts, with the stand-in trunk captain (package 126's spar work patched out, rule D in).
  - The docstring gives the pre-D figure as 12.34, 17, 5, 5293 at e3d50aac.
- **Tier:** slow, by `@pytest.mark.slow` in the test file (old 1391, new 1410).
  - It is not in `SLOW_TESTS` or `DAY_FIXTURES`. The conftest header (tests/conftest.py:6) says the mark is "applied here and never in a test file". `test_mends_126.py` carries three in-file slow marks, so this contradicts the conftest's own rule.
  - It is not pace.
- **CI coverage:**
  - `ci.yml` runs the fast tier on push and pull request on ubuntu-latest and windows-latest (ci.yml:52, 73), so it does not run there. It would run only on a hand dispatch with `slow` ticked (ci.yml:35-40).
  - `whole-suite.yml` (dispatch only, ubuntu-24.04, Windows optional: whole-suite.yml:24-29, matrix at line ~58) and `release.yml` (:62-81, ubuntu-24.04) run it.
- **Its fast companion:** `..._the_trunk_in_this_tree_is_the_trunk` (old 1408, new 1427) pins bilander 20-38 seed 7 at (8.9, 21, 1, 6123). It is fast, so it runs in ci.yml on both systems. New report :893-896 says it "passed on 26.04 and Windows in run 1405".

## 3. Truth 7-774's fog times

The test is `test_truth_7_774_...`, old line 55, new line 56. It is fast: not in `SLOW_TESTS`, with no mark and no day fixture. It runs in ci.yml on ubuntu-latest and windows-latest.

- **Asserts:** old 91-94, new 92-95.
  - `abs(settle-1800)<=120`
  - `abs(clear-3600)<=120`
  - `abs(thickening-settling-900)<=120`
  - `abs(thinning-clearing-1800)<=120`
- **Recorded values:** `docs/dev/TuningNotes.md`:40343-40347 (the same in both commits) gives them only to the minute: "thickening 15 min on", "shut in thick 30 min on", "thinning 30 min on", "lifted an hour on".
  - `Report-Package126.md`:217-219 restates the bounds, not the measurements.
  - The test comment (:30-31) says only that it "settles from 07:42 and clears to 11:45".
  - These are equal to the targets at minute resolution, so the margin is about 120 s each. It cannot be read to the second. The test reads `e.tick` but steps by `w.run(60)`.
  - The fog degree is linear over `FOG_SETTLE_S=1800` and `FOG_CLEAR_S=3600` (`freesail/world/weather.py`:357-358, 1712-1742). The thinning by wind and coast (`FOG_WIND_THIN_KN`, `FOG_COAST_THIN_KM`) could shift the crossings. Not measured here.

## 4. Every-hull tests and the tide at one instant

**test_take_up_at_anchor.py::test_a_ship_taken_up_asleep_at_her_anchor_is_laid_at_it_on_every_hull** (:97-112; slow by the in-file mark at :97; over `RIGS`, one description a hull file, :27-30, x `PLACES` "an anchorage"/"ordinary"; in Carrick Road, `at_anchor_in(CARRICK_ROAD)` :44)

- **What it reads:**
  - `_laid` once at the take-up.
  - The anchor's ground position at 1,800 s.
  - `_laid` again at 3,600 s (:110-112): one anchor DOWN, brought up, hawse within scope + 1 m, nothing set, ground speed < 0.1 m/s (:93-94), and the ground unmoved and not dragging.
- A hull aground at 3,600 s satisfies every one of these. A hull just floated and drifting at 0.18-0.24 m/s fails the ground-speed assert.
- **Verdict: confirmed.** The reading of the test shows the mechanism. The claim is the project's record at new `docs/dev/CarriedForward-M7.md` item 38 (line 94) and new `docs/dev/M7-WorkPackages.md`:12483 (commit eab4a41, an ancestor of bb3b68b, not in old): "the 74 and the razee on the very tick".
- The record's figures cannot be checked by reading.

**Other tests over every hull** (found by an AST scan of every `tests/test_*.py`, old and new, for tests over a `data/ships/*.yaml` glob, `DESCRIPTIONS` or `RIGS`; about 60 found):

- Almost all are static file or graph checks with no world run, and are not at risk. Among them:
  - `test_view_geometry.py`, `test_yard_level.py`, `test_profiles.py`, `test_hull_form.py`, `test_subtypes.py`
  - `test_schooner_mast.py`, `test_bill_*.py`, `test_check_viewer_guns.py`, `test_viewer_action.py`, `test_driver.py`:301
  - `test_known_truths.py` 7-190 (:11352), 7-545 (:19659), 7-700 (:22842)
  - `test_mends_75.py`:454, `test_stores.py`:42, `test_neufchatel.py`, `test_probes_90.py`, `test_lateen_whole.py` (:376, 1135, 1706, 1767, 1922), `test_boat_towed.py`:63
- The ones that run a world, with judgement (no tide means no chart and no position: `make_world` builds a `Scenario()` with no chart, `freesail/api/session.py`:64):

| test | file:line (old / new) | tier | world | one instant? | judgement |
|---|---|---|---|---|---|
| take-up every hull (above) | test_take_up_at_anchor.py:100 | slow | Carrick Road, tidal | yes, 3,600 s | AT RISK (confirmed) |
| towed boat / no lateen shifting | test_boat_towed.py:633 (same in new) | fast | `_at_sea` make_world, no chart | yes, 30 s | not at risk (no tide) |
| no part pressed by a lateen | test_lateen_whole.py:3031 / new 3032 | fast | make_world, no chart | every tick | not at risk |
| filled away, no cast | new test_lateen_whole.py:3989 (new only) | fast | `_at_sea`, no chart | every tick | not at risk |
| gale list / make all sail | test_gale.py:341, 371 | fast | static over every file; the world runs are three named ships, no chart | - | not at risk |
| 7-625 starter book every rig | test_known_truths.py:20532 | fast | `prepare_game` per file, seed 7 | reads the book's entry, not her state | not at risk |
| flag of truce | test_view_action.py:485 | fast | make_world, 1 s | yes | not at risk |
| every person / every hand of every company | test_company_moved.py:430, 1239 (over data/people) | fast | make_world, no run | - | not at risk |

- **Related, over every scenario (not every hull):** 7-627 `test_truth_7_627_every_scenario_that_says_she_lies_at_anchor_lies_at_anchor` (test_known_truths.py:20682; fast).
  - It reads `w.dealings.anchored` and `in_port()` once at 120 s, in tidal ports.
  - Those are a state flag, not ground speed. Low risk, but it is a one-instant read in a tidal place.
- **Same mechanism, one hull (the cutter):** `test_take_up_at_anchor.py::test_between_his_boarding_and_his_order_she_rides_at_her_anchor` (:195; fast; PLACES).
  - It reads `_laid` at one instant (600 s) in Carrick Road.
  - The cutter is shallow, so it is low risk now. It would be at risk if made every-hull.
- **Conclusion:** no other every-hull test reads a hull's physical state at one instant in a tidal place. The take-up test is the only one at risk.

## 5. A marker for the every-hull slow tests

Yes, this is feasible. `pyproject.toml`:44-47 registers `slow` and `pace` only. conftest already adds marks by rule (`pytest_collection_modifyitems`, :759), so an `every_hull` mark could be added the same way: by name list, or by detecting parametrization over the ship-file glob, `DESCRIPTIONS` or `RIGS`. A ship's builder could then run `pytest --slow -m every_hull`, so the rule (new `docs/dev/ShipsNudge.md` nudge 125: "Every slow test over every hull before any ship's hash is reported") need not be remembered.

Tests that would carry it:
- **Slow:** only `test_take_up_at_anchor.py::test_a_ship_taken_up_asleep_at_her_anchor_is_laid_at_it_on_every_hull`. No other every-hull test is slow in either commit.
  - Truth 7-779 and 7-779 b are over 3 and 7 named ships, not every hull.
- **Fast,** if the mark should cover every-hull tests that sail:
  - `test_boat_towed.py:633`
  - `test_lateen_whole.py:3031` (new 3032) and new :3989
  - `test_view_action.py:485`
  - `test_known_truths.py` 7-625 (:20532)
- **Static every-file checks** (the list in item 4) could carry it as well. They are fast and cheap.
- 7-627 (every scenario) would want a sibling mark (`every_scenario`), not this one.

## Not checked

- No test was run, so none of the recorded figures (the six at-line counts, the 74's 1 against 1, the 12.56/17/5/5291 tuple, the fog ticks, the large hulls aground at 3,600 s) is verified by measurement.
- Helpers called by the "static" every-file tests were not all read one by one. The scan flagged runs only inside the test body, and the decorators were included.
- Not read: tests over hull lists named explicitly (e.g. four or seven named ships), `test_harbour.py` browser tests, and whether `prepare_game` (7-625) places the ship in a tidal place.
- Whether `ci.yml` has been dispatched with `slow` for any run.
- Section 9 per-cell figures beyond the declared list.
