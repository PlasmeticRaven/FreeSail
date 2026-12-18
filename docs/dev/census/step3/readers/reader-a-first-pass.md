READER A: package 128 step 3, test changes 4fd1ccd0..41de9091 (read only; no test run)

Changed files: conftest.py, own_page.py, test_agents, test_chart, test_conftest_lists, test_driver, test_evolutions, test_fight, test_fishing, test_flag_drawings, test_hands, test_harbour, test_known_truths, test_local_runner, test_mcp_server, test_one_arithmetic (new), test_pictures, test_replay, test_rollup (import only; not in the brief's list), test_server, test_strain, whole-suite.yml, freesail/ui/harbour.py (_in_their_words).

FINDINGS, most serious first

1. F | tests/test_harbour.py:1547 (SAVE_ANSWERED_MS = 600_000) and _save_in_the_maker, used in 8 places
   What: the 60 s bound on a save was replaced with 10 minutes, so the test only has more room. Nothing measures the save any more. A save made truly slow lives: the proof run twice or three times takes 2 to 4 min per save, which is under 10 min, and the round trip's 5 saves still fit inside --timeout 3600. The old 60 s wait failed that copy. This breaks the brief's rule for time margins.
   Do: measure the work instead of the time. Count the worlds made, or the calls to Harbour.prove, per save; it must be exactly 1, on the server through the port. Or drop the bound back near the measured cost.

2. F | tests/test_harbour.py, the 8 replaced click/busy sequences
   Removed assertion: `wait_for_function("window.freesailHarbour.busy === true", timeout=10_000)`, in all 8 places. Nothing in tests/ asserts busy===true any more. Low impact: harbour.busy is a test hook only (client/harbour.js:1720,1734), and the POST answer still proves the click started a save. But it is a removed assert, and it should be listed as one.

3. G | tests/conftest.py:1254 (_entries_that_name_nothing)
   What: the guard misfires under `pytest --lf`. pytest's LFPluginCollWrapper.pytest_make_collect_report (pytest 9.1.1, read) filters a File's items down to the last-failed node ids. The file is then in by_file with most of its functions missing, and every SLOW_TESTS / EVERY_HULL / DAY_FIXTURES entry of that file is reported as naming nothing. Result: UsageError, or a run of nothing under xdist. The comment at conftest.py:1248 ("a file collected is collected whole, whatever -k, -m ...") is untrue for --lf. CI is safe only because it uses -p no:cacheprovider.
   Do: return [] when config.getoption("lf") (and probably "--sw"). Or judge an entry only when its file's whole function set was collected.

4. H | tests/test_one_arithmetic.py:126 and :160, xfail(strict=True) with no raises=
   What: the whole of each test is xfail. The parts that would pass today are idle until the patch lands: `hypots == CARRIED_HYPOT`, `complex_files == ["world/tide.py"]` and `real <= set(absolutes)`. A new np.hypot or cmath.polar added tomorrow is hidden by the xfail. And `assert unread == {}` (line ~150) runs before `hypots == CARRIED_HYPOT`, so the hypot inventory is never evaluated. Any exception at all (a renamed band_nm, high_waters, _taper or Door) also reads as XFAIL.
   Do: split the hypot/cmath inventory into an ordinary passing test, and xfail only the abs lines. Add raises=AssertionError. The same raises= gap is in test_harbour.py:1122 (the Door.running xfail). There is no changed copy for family H at all, so nothing shows that the patched game makes both tests XPASS.

5. C | tests/test_chart.py:312-341 (short circuit) and :376-393 (nearest coast)
   What: the counts see only calls to tile_min_depth, depth_at, elevation_at, dist_at, nearest_shore, land_window and nearby. A slowdown inside those calls is invisible. Example: the Level tile cache broken (chart.py:727 `self._cache[key] = t` dropped). Every check at sea then reloads an .npz, milliseconds against the old 100 us bound, and still makes exactly 2000 tile_min_depth calls with no depths, so it LIVES. The old timing caught it.
   Pinned too exactly: WINDOWS_OFF_THE_LIZARD = [34419] fails on any regeneration of the tiles or the distance field, or a change of the 1.05/+2 margin, even when the search is no wider than the field says.
   Do: bound the window by the field's own reading (cells <= (1.05*d/cell+2+1)^2-ish) rather than an exact constant. Add one count of Tile.load (or of Level.tile misses) to the short-circuit test: 0 during the 2000 checks.

6. B | tests/test_known_truths.py:13734-13824 (truth 7-284)
   What: the counts see only bearing_and_distance and the instance's _blend, taper_at and blocks_at. Work added in gauges_at, blocks_at or constants_about by any other road is invisible, for example open_edge_nm (math.hypot), a sort, or a copy of the constants. The old "within a quarter" timing caught that. The lookup half has the same gap: a cache lookup made slow without a blend (linear scan, deepcopy-then-is fails, but a scan does not) lives, where the old 20 us bound caught it.
   Do: also count open_edge_nm and _eleven_level. Count the cache's reads or misses rather than only `is first`. Or keep an alternation timing beside the counts, as 7-441 does.

7. F/B | tests/test_known_truths.py:6879 (7b-108), :7964 (7b-130); tests/test_harbour.py:1182 (door that dies)
   What: these waits now accept the game's inconsistent window, where the state reads "ended" while code is None. Before, the truths failed on it now and then. That window is now caught only by the strict-xfail Door test, i.e. by nothing that fails a run. This is allowed (a reported finding), but it should be said in the report.
   Evidence gap: row door-exits-with-the-wrong-code reports "1 failed, 961 deselected" for a -k naming three tests. Its first assertion line matches 7b-130 or 7b-108, which means only one test ran, presumably under -x. So 7b-108 is not shown to bite with a wrong code. By reading it would fail at `code == ...`, but no row proves it. Re-run that row without -x, or one test per row.

8. G | tests/conftest.py:1600-1614 (pytest_sessionfinish)
   What: with _NAMES_NOTHING set, exitstatus is forced to USAGE_ERROR (4) unconditionally. That masks INTERRUPTED (2) and INTERNAL_ERROR (3).
   Do: set it only when exitstatus is OK or NO_TESTS_COLLECTED. The split-group branch is fine: it changes OK only.
   No evidence: there is no changed copy for the guard (a renamed test in a SLOW_TESTS entry, under -n and without), for a split group failing the run, or for an unheard worker.

9. G | tests/conftest.py:459 (test_rollup three_hundred entry removed)
   What: the dead entry was struck, not renamed. The renamed test, test_the_server_takes_speed_to_a_thousand_and_serves_the_store_by_ticks, is 13.38 s in tests/timings.csv (17-18 s in the reader's base runs) and now runs in the fast tier. The others are test_standing well 8.13 s and test_orders_m4a starter 3.92 s.
   Do: decide whether the renamed tests belong in SLOW_TESTS under their new names.

10. D | tests/own_page.py:60-82 (receive_json)
    What: it relies on starlette's private WebSocketTestSession._send_rx, .portal and ._raise_on_close. These are present in the installed starlette. pyproject allows fastapi>=0.110, whose starlette (about 0.36) had `_send_queue` (queue.Queue) and no `_send_rx`, so an old resolver result is an AttributeError in 8 tests.
    Do: pin a starlette floor, or fall back on hasattr.

11. I | .github/workflows/whole-suite.yml:93-97 and :118-124
    What: shards now have Chromium. The browser job's comment still says "The pictures' test and the truths that read pixels stay the build machines' (their pins are the pre-installed browser's)", which is now untrue. If those pins are build-machine-only, the shards will fail or flake on the Playwright Chromium. Only a CI run of the slow shards carrying test_pictures / 7-448 decides this. Unlike the browser job, the shards have no check that a browser test was skipped, so a broken install brings back the silent skips.

12. A | tests/test_mcp_server.py:84-99 (TimedGameClient) and :530 (`assert waited < 5`)
    What: with the client always polling wait=0, `waited < 5` can no longer fail, because no real wait happens. The game-side seat.held_at (remote.py:922, set only when wait>0) is never set in the five tests. Not lost overall: the real long poll is covered by test_agent_api (turns(wait=1/5), `< 1.0` after release) and by the other bridge tests at real waits (lines 290, 576, 644, 793, 823, 853, 938, 973).
    Gap: none of the three timed tests has a ceiling that is not a whole number of slices (0.3 with slice 2.0, 0.4 with slice 0.2, 30 with slice 0.2). A last poll that overshoots the deadline (min(slice, self.wait) in place of min(slice, deadline-now)) lives. The old tests did not catch it either.
    Private attributes relied on: b._cut, b._lost, b._waiting, b._started, b._book, b._take_lost, driver._tick_owed (test_agents). There is still a real 30 s spin on b._cut on the bridge's thread (line 722). It is bounded and only meaningful as a failure.

13. Comments untrue of the code beside them (minor):
    - test_known_truths.py:7965-7970 names `_Door.running` and `_Door._read`. The class is `Door` (harbour.py:241).
    - test_known_truths.py truth 7-441: "each of its three makers once". Five counts are asserted (entries, guns, flags, hoists, dressed).
    - test_harbour.py _in_their_words test: "a path found as the player wrote it is left alone". There is no case with path == given.
    - test_replay.py fingerprint docstring still says "well under a tenth of a second". Nothing times it now.
    - The brief's xfail reasons say a game patch "waits for leave to change the game's code", while this step changed freesail/ui/harbour.py itself. That should be reconciled in the report.

14. E | tests/test_pictures.py:271 and :317-318
    No changed copy at all (neither a "none" row nor a biting row). If a new Harness replaced the old one, slicing [shown_before:] of the new transcript would cut its head. The new `sorted(...) == [False, True]` assert does catch that loudly, so it does not pass wrongly. A copy to try: harness record not kept across seating (a new transcript), which should FAIL at line 318.

No secrets, model names, home paths or host names found in added lines. "D:/a/FreeSail/FreeSail" is the GitHub Windows runner path (a CI path, not a person's home). 127.0.0.1 and localhost appear only in test code.

PASS (test or harness change, verdict PASS):
A: test_a_say_that_waits_in_vain_returns_the_sentence_and_never_hangs (polls pinned [0,0.3]; see 12); test_a_continued_stand_by_shows_since_when_and_the_notable_lines_and_a_say_ends_it; test_a_held_call_sends_progress_until_the_turn_opens (was len>=2 and monotone; now exact [0.4, 0.8] and both words, which is stronger); test_a_call_the_client_cuts_off_loses_no_turn_and_the_model_sees_it_once; test_the_bridges_wait_adapts_when_the_client_cuts_a_waiting_call_short (abs<0.01 is now ==50.0, stronger); ask_later is unused anywhere, so removing it is fine. BridgeClock is patched through monkeypatch on M.time, so it does not leak. mcp_server.py uses only time.monotonic (lines 552, 565, 1128, 1137, 1143, 1153).
B: truth 7-284 is PASS with the gap in finding 6. Instance patches go through monkeypatch; the Tide objects are fresh (load_tide and _the_eleven_alone build new ones); `_about_cache = {}` is set on fresh objects only.
C: fingerprint test PASS. Path.read_bytes and _BUILD_RULES are patched via monkeypatch, which is better than the old direct `_BUILD_RULES = None`. The expected set mirrors fingerprint_of's rule exactly. The count does not see the hash's own cost. Truth 7-441 PASS: the alternation of 20 turns of 5, best of each, is allowed by the brief, plus the five counts (killed by both rows). monkeypatch.undo() mid-test undoes only that test's patches.
D: all 30 bounded loops; each negation checked against the original while:
 test_agents 3062 released; test_driver changes() in_progress, 757/782 phase==, 839/866 "bend", 983 "rig_out_boom"; test_evolutions 611 any(!=)->all(==) (correct De Morgan; empty list consistent); 688 in_progress; test_fight 124 second==57 (60 checks cover the worst case of 59 runs); test_fishing 312; test_flag_drawings 492 (144x600=1 day; 65 measured) and 594 (48x900=12 h; 8 measured); test_hands 783, 810; test_known_truths script_implies (20160 min = 14 days), seine shot/fished/hauled, 7b-106, 7-167 stowed (1440; 60 measured) and filled (432; 135 measured); test_local_runner 400 (85 measured; == is safe because asked is a subset of settings); test_replay 638 (20000; 1800 measured); test_strain x4 (draw-per-check preserved, so expected is unchanged; 1/p=125 against 100000); test_server snapshot loop (30; while True->for, inner break kept) and marks do-while (translated correctly). All margins are >= 3x the measured passes. Each `else:` is reachable (the copies show it).
 Common to all: in `for: if cond: break; body; else: raise`, the condition is not re-checked after the N-th body. This is harmless at these margins.
 receive_json: 8 sites, all bitten (sock-* rows); a cancelled receive on an anyio memory stream loses no message. tests/test_rollup.py import change PASS.
F: test_a_refusal_names_a_file_in_the_players_words_however_the_path_is_spelt PASS (killed by harbour-path-unmended; the longest-first case would fail if the order were reversed). test_a_door_is_running_until_the_harbour_has_its_exit_code_and_its_last_line: strict xfail for a reported finding is allowed; the MENDED row passes with --runxfail (raises= gap in finding 4). The game change `.replace(path.replace("\\","/"), given)` is a no-op on POSIX paths.
G: CARRIED_DEAD emptied (stricter) PASS; the four SLOW_TESTS removals confirmed dead (no function of those names in their files); EVERY_HULL additions are marks only (selection by -m every_hull), harmless; split group -> TESTS_FAILED only from OK, PASS; unheard workers is a word only. Timing word under xdist: workers get the invocation args (xdist 3.8 workermanage:333), so args_source is right; PASS.
H: see finding 4. builtins.abs, cmath.rect and T._taper are patched through monkeypatch and restored. Under xdist another thread in the worker could feed abs(complex) during the test; unlikely.
I: see finding 11.

PROPOSED CHANGED COPIES (likely to LIVE), most dangerous first

F (save wait):
 1. freesail/ui/harbour.py:1914  old `        proved = self.prove(fields, source)`  new `        self.prove(fields, source)\n        proved = self.prove(fields, source)`  (a save twice as slow; the old 60 s wait failed it; lives under the 600 s wait). Run: --slow tests/test_harbour.py -k four_scenarios_round_trip.
 2. Same line, with three proves: 3x, still under 10 min a save.
 3. client/harbour.js:1720  old `    harbour.busy = true;`  new `` (deleted). The first save's busy stays undefined and `busy === false` waits 10 min and fails, so this one may be KILLED but slowly. After the first save, busy is already false, so later saves see no hold. Worth running to see.
C (chart):
 1. freesail/world/chart.py:727  old `        self._cache[key] = t`  new `        pass`  (no tile cache; every check reloads an .npz). Expected LIVED for short_circuits and nearest_coast.
 2. freesail/world/chart.py:1436  old `            floor = t.min_depth_m`  new `            floor = float(np.nanmin(np.where(t.elevation == t.nodata, np.nan, -t.elevation * t.unit_m))) if True else t.min_depth_m`  (the floor recomputed over the whole tile each call; adjust to Tile's real field names). Expected LIVED.
 3. freesail/world/chart.py:790  old `        centre = self._dist_cell(r, c)`  new `        [self._dist_cell(r, c) for _ in range(50)]\n        centre = self._dist_cell(r, c)`  (the field read 50x inside one dist_at). Expected LIVED for nearest_coast.
B (tide):
 1. freesail/world/tide.py:596  old `        blocks = self.blocks_at(pos)`  new `        [self.open_edge_nm(pos) for _ in range(20)]\n        blocks = self.blocks_at(pos)`  (fresh-cell cost up 20 edge measures, none counted). Expected LIVED for truth_7_284.
 2. freesail/world/tide.py:480  old `        found = cache.get(key)`  new `        found = next((v for k, v in list(cache.items()) if k == key), None)`  (a linear lookup). Expected LIVED.
 3. freesail/world/tide.py:598  old `            return self.gauges`  new `            sorted(self.block_gauges, key=lambda g: abs(g.position.lat_deg - pos.lat_deg))\n            return self.gauges`  (work outside every block not through bearing_and_distance). Expected LIVED.
C (fingerprint):
 1. freesail/core/world.py:74  old `        h.update(path.read_bytes().replace(b"\r\n", b"\n") + b"\0")`  new `        data_ = path.read_bytes().replace(b"\r\n", b"\n") + b"\0"\n        for i in range(0, len(data_), 64):\n            h.update(data_[i:i+64])`  (same digest, hashing 30x slower). Expected LIVED; the old 0.5 s might have caught it.
A (mcp):
 1. freesail/agents/mcp_server.py:1138  old `min(self.slice_s, deadline - now)`  new `min(self.slice_s, self.wait)`  (the last poll overshoots the ceiling). LIVES in all three timed tests. The old tests also missed it; add a test whose wait is not a multiple of the slice (e.g. wait 0.5, slice 0.2: expect [0, 0.2, 0.2, 0.1]).
 2. freesail/agents/mcp_server.py:1146  old `now - last_report >= self.progress_every`  new `now - last_report > self.progress_every`. Probably LIVES: 0.4 > 0.3 and 0.8-0.4 > 0.3 are unchanged.
G (guard):
 1. tests/conftest.py: rename a SLOW_TESTS entry by one letter, then run `pytest -n 2 tests/test_rollup.py` and `pytest tests/test_rollup.py`. Expect exit 4 and the entry named. Untested so far.
 2. `pytest --lf` after one failure in test_known_truths.py with no other change: expect a false UsageError (finding 3).
H:
 1. Apply the patch (abs(z) -> math.hypot(z.real, z.imag) at tide.py:511, 647, 754) and run without --runxfail. Both should XPASS(strict) and fail, showing the tests are sound. Not done.
 2. Add `x = np.hypot(1.0, 2.0)` to any game file. Today it is hidden by the xfail (finding 4).
