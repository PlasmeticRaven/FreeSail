# Bounded loops and timed socket reads: each one bites

Tree: "pre" means run before the trunk merge (working tree at 8a6b2af). "post" means run on the merged tree (HEAD 6b13e45b Merge, later 77e94b02), with the scratch tree's data/, client/ and docs/ brought up to the merged tree's. Every row marked post* was run on merged freesail/ and tests/ but with the scratch tree's older data/, client/ and docs/ (see note 1). Every pre row was run again post, with the same verdict and message; the seconds shown are the post run's.
All rows are in `docs/dev/census/step3/changed-copies-loops.tsv` (`loop-*`, `sock-*`, `merged-*`, `measure-*`, `base-*`, `final-base-*`), made by a reader other than the builder, in a scratch tree that is not committed.

After this table the builder brought four bounds nearer their normal count, since they took minutes to fire: tests/test_flag_drawings.py 288 passes to 144 and 192 to 48; truth 7-167's filling 1,008 to 432; tests/test_local_runner.py 2,000 turns to 400; tests/test_server.py's snapshot loop 200 messages to 30. The messages name the new figures; the changed copies are the same.

## Sites (30 loops)

| # | file:line (merged tree) | test | changed copy: file, old, new | verdict | failing message as printed | s | tree |
|---|---|---|---|---|---|---|---|
| 1 | test_agents.py:3062 | test_a_paused_watcher_is_stood_down_by_ten_real_minutes_only_on_the_servers_clock | freesail/agents/harness.py `if now - self._paused_real >= WELFARE_UNATTENDED_REAL_S:` -> `if False:` | KILLED | AssertionError: the paused watcher was not stood down in twenty minutes of the server's clock | 29 | post |
| 2 | test_driver.py:427 | test_the_boom_goes_out_before_the_bend_and_comes_in_after_the_unbend | freesail/evolutions/scripts.py (PhasedScript.phase_s) `return self.timing_value(f"{name}_s", self.DEFAULTS.get(name, 60.0))` -> `return float("inf") if name == "unbend" else self.timing_value(f"{name}_s", self.DEFAULTS.get(name, 60.0))` | KILLED | AssertionError: the shift was still in hand after 3000 ticks | 3 | post |
| 3 | test_driver.py:757 | test_a_boom_carried_away_in_its_own_phase_is_passed_over[going-out] | same as #2 (unbend never ends) | KILLED | AssertionError: the shift never reached the phase 'rig_out_boom' in 3000 ticks | 2 | post |
| 3b | test_driver.py:757 | ...[coming-in] | same as #2 | KILLED | AssertionError: the shift never reached the phase 'rig_in_boom' in 3000 ticks | 2 | post |
| 4 | test_driver.py:782 (`_belayed_at`) | test_belayed_the_boom_does_not_stand_out_over_no_driver[False-None-shift the mizen for the driver-send_up-False] | same as #2 | KILLED | AssertionError: the shift never reached the phase 'send_up' in 3000 ticks | 2 | post |
| 5 | test_driver.py:839 | test_belayed_the_course_bends_again_with_no_boom_beside_it | same as #2 | KILLED | AssertionError: the shift never reached its bend in 3000 ticks | 2 | post |
| 6 | test_driver.py:866 | test_belayed_the_key_absent_stands_as_it_stood_and_a_boom_carried_away_is_passed_over | same line, `name == "rig_out_boom"` instead of `"unbend"` (the key-absent ship has no rig_out_boom phase, so its `_belayed_at` at 860 still reaches its bend; the frigate's shift stops before its bend) | KILLED | AssertionError: the shift never reached its bend in 3000 ticks | 2 | post |
| 7 | test_driver.py:983 | test_the_boom_and_its_key_come_through_a_checkpoint_at_rest_and_in_its_own_phase | same as #2 | KILLED | AssertionError: the shift never reached the rigging out of the boom in 3000 ticks | 13 | post |
| 8 | test_evolutions.py:611 | test_a_trims_sheets_line_names_only_the_sails_still_set[taken_in0-...] | freesail/evolutions/scripts.py (TrimSheetScript.tick) `self._aim(yard_trim.sheet_geometry(self.ship, self.sail))\n        self.progress = min(1.0, self.progress + dt / (self.duration_s * factor))` -> same with `+ 0.0 * dt / ...` | KILLED | AssertionError: the staysail's and the jib's sheets were not trimmed in 3000 ticks | 2 | post |
| 9 | test_evolutions.py:688 | test_brace_ramps_the_yard_over_the_step | freesail/evolutions/runner.py (`_tick_steps`) `inst.progress = min(1.0, inst.progress + dt / pace)` -> `inst.progress = min(1.0, inst.progress + 0.0 * dt / pace)` | KILLED | AssertionError: the brace was still in hand after 3000 ticks | 1 | post |
| 10 | test_fishing.py:312 | test_a_checkpoint_keeps_the_gear_in_the_water_and_the_catch_and_goes_on_the_same | freesail/evolutions/scripts.py (fishing script tick) `if self.phase_t < self._duration() * factor:` -> `if self.phase_t < self._duration() * factor or self.action == "shoot":` | KILLED | AssertionError: the seine was not shot in two hours | 18 | post |
| 11 | test_flag_drawings.py:492 | test_dress_ship_hangs_her_flags_until_undress_ship_sunset_or_the_colours_coming_down | freesail/world/signals.py (light_now) `return "night" if daylight == "night" else "day"` -> `return "day"` | KILLED | AssertionError: no night came in two days | 272 | post* |
| 12 | test_flag_drawings.py:594 | test_a_fleet_in_harbour_dresses_on_its_nations_day_and_not_on_another | same as #11 | KILLED | AssertionError: no night came in two days | 866 (34 s short of the 900 s timeout) | post* |
| 13 | test_hands.py:783 | test_a_sail_half_set_is_left_as_its_last_finished_step_left_it | same as #9 (no step of a file's evolution makes progress) | KILLED | AssertionError: the fore topsail was not loosed in 3000 ticks | 4 | post |
| 14 | test_hands.py:810 | test_belay_that_is_the_last_order_whose_work_is_still_in_hand_or_waiting | same as #9 | KILLED | AssertionError: the jib was not set in 3000 ticks | 7 | post |
| 15 | test_known_truths.py:2049 (`script_implies`) | test_truth_48_the_gates_day_under_the_standing_orders | freesail/world/scenarios.py (ScenarioFile.script, which the World does not read: it builds its own script from scenario.weather) `return WeatherScript.from_list(self.scenario.weather) if self.scenario.weather else None` -> `return WeatherScript.from_list([dict(e, knots=min(float(e["knots"]), 40.0)) for e in self.scenario.weather]) if self.scenario.weather else None` | KILLED | AssertionError: the script's wind never exceeded 40.0 kn in a fortnight | 240 (the gate day itself; the 20,160 passes take well under a second) | post |
| 16 | test_known_truths.py:6609 (`_one_shot_of_the_seine`, shot) | test_truth_7b_105_... (fixture gerrans_seine: shows as "1 error") | same as #10 | KILLED | AssertionError: the seine was not shot in two hours | 16 | post |
| 17 | test_known_truths.py:6615 (fished an hour) | test_truth_7b_105_... (fixture) | freesail/world/fishing.py (Fishery minute) `out.fished_s += 60.0` -> `out.fished_s += 0.0` | KILLED | AssertionError: the seine had not fished an hour in ten | 38 | post |
| 18 | test_known_truths.py:6622 (hauled) | test_truth_7b_105_... (fixture) | freesail/evolutions/scripts.py `if self.phase_t < self._duration() * factor:` -> `if self.phase_t < self._duration() * factor or self.action == "haul":` | KILLED | AssertionError: the seine was not hauled in ten hours | 45 | post |
| 19 | test_known_truths.py:6712 (7b-106) | test_truth_7b_106_the_business_fisherman_on_the_same_ground_brings_home_the_same_catch | freesail/world/brains.py (`_fishing`) `if b["fishing_s"] < float(intent.hours or 0.0) * 3600.0:` -> `if True:` | KILLED | AssertionError: the far smack was still fishing after a day | 149 | post |
| 20 | test_known_truths.py:10184 (7-167, stowed) | test_truth_7_167_in_the_sound_the_kings_cutter_completes_her_magazine_from_the_ordnance_free | freesail/world/ordnance.py (apply_job) `elif stage == STOWED:` -> `elif False:` | KILLED | AssertionError: the powder was not stowed in a day | 99 | post |
| 21 | test_known_truths.py:10205 (7-167, filled) | same test | freesail/combat/filling.py (`_report_filled`) `    if not mag.report_due:` -> `    if True:` | KILLED | AssertionError: the cartridges were not filled in a week | 591 | post |
| 22 | test_local_runner.py:1402 | test_the_two_stopgap_settings_on_the_fake_server | freesail/agents/harness.py (handover_threshold) `        budget = self.budget_tokens\n` -> `        budget = self.budget_tokens * 1000\n` | KILLED | AssertionError: not every setting asked for the handover in 2000 turns: {} | 397 | post |
| 23 | test_replay.py:638 (`_stood_down_by_the_door`) | test_a_stand_down_by_the_door_replays_with_every_line_in_its_place | freesail/agents/harness.py (Harness step) `ended = self._waiting_reason() if a.word is not None else self._stand_by_ended(new)` -> `ended = None` | KILLED | AssertionError: no sample opened in 20000 ticks | 36 | post |
| 24 | test_strain.py:261 | test_probability_at_a_fixed_seed_gives_a_known_tick | freesail/physics/strain.py (failure_probability) `if ratio <= CARRY_AWAY_RATIO:` -> `if True:` | KILLED | AssertionError: the oracle never drew under the probability in a million draws | 1 | post |
| 25 | test_strain.py:293 | test_mean_time_to_failure_matches_the_rule | freesail/physics/strain.py `def _fails(part: Part, ratio: float, dt: float, stream: random.Random \| None) -> bool:\n` -> same + `    return False\n` (nothing ever fails) | KILLED | AssertionError: the mast (seed 0) was not carried away in 100000 ticks | 2 | post |
| 26 | test_strain.py:311 | test_the_ship_rng_stream_is_used_when_present | same as #25 | KILLED | AssertionError: the mast was not carried away in 100000 ticks | 3 | post |
| 27 | test_strain.py:320 | test_the_ship_rng_stream_is_used_when_present | same as #24 (probability 0: the mast still goes, by `part.condition <= 0`, so its loop ends and the oracle's loop fires) | KILLED | AssertionError: the oracle never drew under the probability in a million draws | 1 | post |
| 27b | test_strain.py:320 | same | freesail/physics/strain.py: default `dt: float = 1.0` -> `dt: float = -1.0` and `if ratio <= CARRY_AWAY_RATIO:` -> `if ratio <= CARRY_AWAY_RATIO or dt < 0:` (one OLD over the def line, docstring and if; only the one-argument call, which is the test's, gets zero) | KILLED | AssertionError: the oracle never drew under the probability in a million draws | 1 | post |
| 28 | test_fight.py:124 (`_laid_aboard`) | test_between_hulls.py::test_the_boarders_officer_stands_on_the_deck_won_and_his_station_follows_him | freesail/core/clock.py `return self.start + timedelta(seconds=self.tick)` -> `return self.start + timedelta(seconds=self.tick - self.tick % 60)` | KILLED | AssertionError: the clock's seconds never read 57 in a minute | 9 | post |
| 28b | test_fight.py:124 | test_between_hulls.py::test_the_boarders_officer_killed_in_the_round_leaves_the_deck_carried_and_the_party_leads_on | same as #28 | KILLED | AssertionError: the clock's seconds never read 57 in a minute | 9 | post |
| 29 | test_server.py:305 | test_websocket_streams_events_and_snapshots[frigate-36] | freesail/ui/server.py (Driver.tick) `self.running = False\n            self._run_ticks` -> `self.running = True\n            self._run_ticks` | KILLED | AssertionError: no snapshot of tick 3 at rest in 200 messages: [1, 2, 3, 3, 4, 5, 6, ... | 199 | post |
| 30 | test_server.py:743 | test_the_marks_are_laid_listed_and_rubbed_out | freesail/ui/server.py (emit_marks) `self._emit({"type": "marks", "marks": marks})` -> `[self._emit({"type": "snapshot", "snapshot": {}}) for _ in range(300)]` | KILLED | AssertionError: the marks were not pushed in 200 messages | 3 | post |

## Socket reads through `receive_json` (8 call sites found: 7 in tests/test_server.py, 1 in tests/test_rollup.py)

| read | test | changed copy (freesail/ui/server.py): old -> new | verdict | message | s |
|---|---|---|---|---|---|
| test_server.py:287 (hello) | test_websocket_streams_events_and_snapshots[frigate-36] | `await websocket.send_json(hello)` -> `await asyncio.Event().wait()` | KILLED | AssertionError: the socket sent nothing in 60 seconds: the awaited message never came | 63 |
| test_server.py:740 (hello) | test_the_marks_are_laid_listed_and_rubbed_out | same | KILLED | same | 63 |
| test_rollup.py:248 (hello) | test_the_server_takes_speed_to_a_thousand_and_serves_the_store_by_ticks | same | KILLED | same | 76 |
| test_server.py:756 (second hello) | test_the_marks_are_laid_listed_and_rubbed_out | `await websocket.send_json(hello)` -> `await websocket.send_json(hello) if not hello["marks"] else None` (no hello once marks exist) | KILLED | same | 63 |
| test_server.py:296 (after "set the jib") | test_websocket_streams... | `for fn in list(self._listeners):` -> `for fn in []:` (the driver sends nothing to any page) | KILLED | same | 64 |
| test_server.py:306 (snapshot after tick 3) | test_websocket_streams... | `self._run_ticks(max(0, int(n)))` -> `self._run_ticks(max(0, int(n) - 1))` (no tick 3, no snapshot of it) | KILLED | same | 64 |
| test_server.py:322 (fore topsail event) | test_websocket_streams... | `if not self.hears(e):` -> `if not self.hears(e) or e.tick > 0:` (no event after tick 0) | KILLED | same | 65 |
| test_server.py:744 (marks push) | test_the_marks_are_laid_listed_and_rubbed_out | `self._emit({"type": "marks", "marks": marks})` -> `None` | KILLED | same | 63 |

The read each failure came from is by argument, not by traceback: the tool keeps only the first `E` line. Each mutant leaves every earlier read's message intact (the hello is sent directly, not through the listeners; snapshots go through `emit_snapshot`, not `_on_event`), and the timeout message can come only from a read.

## Where the bound is not what fails first

- test_known_truths.py:2049 `script_implies`: any change to the wind the World sails by fails an earlier assertion of truth 48 first. Capping `WeatherScript.at` at 40 kn fails at `[t for t, _ in heavy] == [GATE_DAY_HEAVY_WEATHER_TICK] * 2`: `assert [76453, 76453] == [74336, 74336]` (251 s). Capping it only on whole minutes fails at the same assertion, `[76320, 76320]` (258 s). The bound fires only with the change in `ScenarioFile.script` (row 15), which the World never reads.
- test_strain.py:293 with probability 0 (row `loop-strain-293-probability-zero`): the mast still carries away by fatigue (`_fails`: `part.condition <= 0.0`), so the loop ends and the test fails after it at `1 / p`: `ZeroDivisionError: float division by zero`. With `_fails` returning False (row 25), the bound fires.
- test_strain.py:311 with probability 0: the mast loop ends by fatigue in the same way, and the next loop's bound (line 320) fires. So that change proves site 27, not 26. Row 26 uses `_fails` returning False.
- test_known_truths.py:10205: the first change I tried (`if False:` on the second `if mag.report_filled:` in `fill_tick`) LIVED in 106 s, because the report is also made on the first branch. Row 21 uses `_report_filled` itself.
- Every other site: the bound's own message is the first failure.

## Bounds that take too long to fire (none is too small: every touched test passes on the unchanged copy, post-merge)

| site | bound | measured normal passes | time for the bound to fire |
|---|---|---|---|
| test_flag_drawings.py:594 | 192 x run(900) (two days) | 8 | 866 s, 34 s short of the 900 s `--timeout`; on a slower or busier machine the timeout would end it first |
| test_flag_drawings.py:492 | 288 x run(600) | 65 | 272 s |
| test_known_truths.py:10205 | 1008 x run(600) (a week) | 135 | 591 s |
| test_local_runner.py:1402 | 2000 turns | 85 | 397 s (each turn re-counts the whole conversation, so the cost grows with the square of the number of turns) |
| test_known_truths.py:6712 | 1440 x run(60) | 121 | 149 s |
| test_known_truths.py:10184 | 1440 x run(60) | 60 | 99 s |
| test_server.py:305 | 200 messages | 4 (ticks 1, 2, 3) | 199 s (at 1x, one snapshot a real second) |
| test_replay.py:638 | 20000 ticks | 1800 | 36 s |
| test_agents.py:3062 | 12000 x 0.1 s | 3121 | 29 s |
| test_strain.py:261/293/311/320, script_implies | 10^5 to 10^6 | n/a | 1 to 3 s; under 1 s for script_implies |

The passes were counted by a test-only copy that added `assert False, ("passes", _)` after each loop (`measure-*` rows). The test_server.py:305 count is from the ticks list printed with the mutant.

## Unchanged copy, post-merge (`final-base-*`)
agents 1 passed (53 s); driver 18 passed (16 s); evolutions 5 passed (3 s); fishing 1 passed (9 s); hands 2 passed (3 s); between_hulls (the `_laid_aboard` callers) 2 passed (13 s); replay 1 passed (17 s); strain 3 passed (1 s); local_runner 1 passed (3 s); server 3 passed (both websocket params and marks; 8 s); rollup 1 passed (18 s); flag_drawings 2 passed (106 s, --slow); known_truths 7b-105, 7b-106, 7-167, 48 4 passed (518 s, --slow). The pre-merge baselines (`base-*`) also all passed.

## Notes
1. The mutant tool copies only freesail/, tests/ and tools/ into the scratch tree. After the merge, its data/, client/ and docs/ were still the pre-merge ones (new tartane files, data/vocabulary.yaml and data/evolutions/clear_for_action.yaml differed). I copied the working tree's data/, client/ and docs/ into the scratch tree after row `loop-kt-10205-filled-never-reported`. Rows marked post* (flags 492 and 594) were run before that copy. The haul and powder rows were run again after it.
2. Line numbers are the merged tree's (HEAD 77e94b02), and they are the line of each `for`. The brief's "test_strain ~261-320" are 261, 293, 311 and 320. The brief's "test_agents ~3060" is now 3062.
