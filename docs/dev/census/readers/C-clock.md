# Reader C: the clock, luck and order (census, sections C and D)

Read at `e08fb95` (branch `claude/pkg-128`), 2026-11-29, by reading only: no test was run
and no file of the checkout was touched. A small timing probe of truth 7-284 was refused by
the session's guard, because a timed run held the machine. So the probe is written and not
run (below). Tiers come from `tests/conftest.py`'s own rules: `DAY_FIXTURES`, `SLOW_TESTS`
and `_is_pace`. I worked them out by loading `conftest.py`'s tables and reading each test's
arguments and marks.

## 1. The scan's candidates, classified

The scan (`census/scan.csv`) has 168 clock and wait rows. The pace tier is
`@pytest.mark.pace`, or a name that ends `holds_truth_51s_floor` or
`ticks_at_the_build_machines_floor`. These rows are pace tier and so are out of (a):
- truths 51, 7-138, 7-151, 7-159, 7-160, 7-196, 7-334, 7-361 and 7-386
- the four `the_pace_..._holds_truth_51s_floor`
- test_crews truth 88
- test_knowledge `test_the_filters_cost_measured_with_three_stations_seated`

### (a) Asserts on wall time and is not pace tier (the prime flake candidates)

| tier | node id | what it asserts | margin |
|---|---|---|---|
| fast | `tests/test_known_truths.py::test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge` | `now < 1.25*then` (best of 5 x 300 fresh tide cells, the blocks' tide then the eleven's), and a cached lookup `< 20 us` mean over 10,000 | about 15-20% (section 2) |
| fast | `tests/test_known_truths.py::test_truth_7_441_the_frame_holds_every_state_and_the_view_writes_nothing` | `part < 0.25*whole`: 50 calls of `queries._action_entries` against 50 of `queries.snapshot`, each timed once, one after the other (not best-of). Needs Node (`/opt/node22/bin/node` is here) | one stall in `part` fails it |
| fast | `tests/test_chart.py::test_the_tiles_minimum_depth_short_circuits_the_grounding_check_at_sea` | mean of 2000 `chart.aground` at sea `< 100 us`, one run (tests/test_chart.py:305-308) | absolute, so it depends on the machine's speed |
| fast | `tests/test_chart.py::test_nearest_coast_from_the_distance_field_with_a_name_from_the_index` | `coast_distance` mean `< 150 us` (1000 calls); `coast_at` mean `< 2 ms` (200 calls) (tests/test_chart.py:342-349) | absolute |
| fast | `tests/test_replay.py::test_the_fingerprint_is_of_the_code_and_the_data_and_not_of_the_line_endings` | `rules_fingerprint()` afresh `< 0.5 s` (tests/test_replay.py:310-313; hashes code and data, so it is bound by the disk) | M7-WorkPackages.md:12035 calls it one of "the two wall-clock bounds" that fail beside four workers |
| fast | `tests/test_mcp_server.py::test_a_say_that_waits_in_vain_returns_the_sentence_and_never_hangs` | `lines[3].startswith("Still waiting: this call waited 0 seconds")`. The bridge's wait is 0.3 s, and `_seconds_words` is `int(round(s))` (freesail/agents/mcp_server.py:250-256), so the real wait must stay under 0.5 s | **0.2 s** of overrun fails it |
| fast | `tests/test_mcp_server.py::test_a_call_the_client_cuts_off_loses_no_turn_and_the_model_sees_it_once` | `"cut off after 0 seconds"`. The cut is made by the SDK's `read_timeout_seconds=0.3`, and the time is measured from `begin_call` (mcp_server.py:552, 565), so it must land under 0.5 s. The captain's question (`ask_later`, 0.8 s) must also come after the cut | **0.2 s**, and a 0.5 s race |
| fast | `tests/test_mcp_server.py::test_the_bridges_wait_adapts_when_the_client_cuts_a_waiting_call_short` | `abs(b.wait - 50.0) < 0.01`. `_started[cid]` is set to now-60 and then `b.cut_off(cid)` is called, while thread `t` polls the bridge. Any delay over 10 ms between those two statements fails it: a GIL hand-over is 5 ms (sys.getswitchinterval), and the OS can preempt the thread under load (tests/test_mcp_server.py:1215-1228) | **10 ms** |
| fast | `tests/test_known_truths.py::test_truth_7_412_a_box_of_the_files_words_cannot_hold_the_server_and_keeps_the_ports` | three refusals `< 2.0 s` (monotonic) | wide |
| fast | `tests/test_harbour.py::test_a_box_of_the_files_words_takes_no_anchor_no_alias_and_no_more_than_its_length` | four requests `< 5.0 s` | wide |
| slow | `tests/test_mcp_server.py::test_a_held_call_sends_progress_until_the_turn_opens` | `seen[0][1].startswith("Waiting for the next turn: 0 seconds so far")`. Slices are 0.2 s and `progress_every=0.3`, so the first report comes at the end of the second slice (about 0.4 s) and must be under 0.5 s to round to 0. Also `len(seen) >= 2` before the glass at 1.5 s (`time.sleep(1.5)`) | **about 0.1 s** |
| slow | `tests/test_mcp_server.py::test_a_read_beside_a_held_call_is_answered_at_once` | a read beside a held call `took < 2` s (after `anyio.sleep(0.6)`) | wide |
| slow | `tests/test_agent_api.py::test_a_whole_session_through_the_routes` | a released station's poll returns `< 1.0` s (tests/test_agent_api.py:220-222) | moderate |
| slow | `tests/test_agent_api.py::test_the_long_poll_waits_without_holding_the_worlds_lock` | `took < 20 and ticked < 20`; `0.25 <= poll(0.3) < 2`; `time.sleep(0.3)` "the poll is waiting now" | wide (made loose on purpose) |
| slow | `tests/test_checkpoint.py::test_a_world_loaded_from_the_checkpoint_carries_on_to_the_replays_digest` | `load_s < replay_s / 5` (tests/test_checkpoint.py:70-93) | a ratio of two single timings |

### (b) Waits with a timeout on a port, a thread, a subprocess or a browser (could fail under load)

- **Threads with in-process doors, 10-30 s bounds.** Each uses `Game.wait_for` (tests/messages_api.py:421-429, 15 s; tests/test_local_runner.py:377-384, 10 s) and `finished()` (20 s and 15 s):
  - fast: `test_known_truths.py::test_truth_86_...`
  - fast: `test_local_runner.py`: `test_a_second_run_...`, `test_a_timed_out_request_...` (join 15), `test_a_shelved_book_...`, `test_a_reply_cut_off_twice_...`
  - fast: `test_api_door.py`: `test_the_door_asks_consent_...` and `test_the_openrouter_door_...[True]/[False]` (120 s)
  - slow: `test_local_runner.py::test_the_runner_asks_consent_...`
  - slow: `test_known_truths.py::test_truth_7b_132_...` (30 s). Note its `game.wait_for(lambda: h.open_sample is None, 30)` right after a `tick(600)` may be met before the door has even opened the next sample, so how many requests are made between the six ticks depends on scheduling.
- **mcp helper threads that give up silently after 10-30 s.** They return without ticking, and the test then fails somewhere else:
  - `advance_when_the_floor_is_the_games` (tests/test_mcp_server.py:94-118)
  - `ask_when_ready` (:471-488)
  - `turn_the_glass` (:1037-1046)

  Tests: fast `test_the_captain_asks_from_the_game_and_the_answer_is_heard` and `test_a_wait_cut_off_with_no_turn_in_it_is_only_noted_and_the_next_call_runs` (sleep 0.3, then cut, join 5); slow `test_a_result_cut_off_after_it_was_made_goes_to_the_next_call` and `test_a_scripted_passage_of_three_glasses_with_the_clock_turned_by_the_game`.
- **A port chosen by binding 0, closed, then bound again (a TOCTOU race under `-n 4`)**, with a subprocess or a uvicorn thread and a 10-90 s deadline:
  - slow `test_mcp_server.py::test_the_bridge_runs_over_stdio_against_a_game_on_a_local_port`: a child process over stdio; `runner.join(timeout=10)`; `_free_port` at :990.
  - slow `test_known_truths.py::test_truth_7b_108_...`: `Popen python -m freesail`, 60 s deadlines.
  - slow `test_known_truths.py::test_truth_7b_130_...`: `Live`, `_until` 60/90 s.
  - the `own_page.LiveGame` subprocess-server truths, fast (tests/own_page.py:107, 132-149, a 90 s deadline): 7-600 (websockets, 30 s), 7-601, 7-602, 7-603, 7-604, 7-610, 7-611, 7-612, 7-613.
  - fast `test_downloads.py::test_truth_7_806_main_says_the_port_sentence_only_when_the_port_is_taken`: it binds a port, closes it, and asserts that "seems to be running already" is NOT said. Another worker taking that port in between fails it.
  - `test_harbour.py`'s `Live`, a uvicorn thread with a 20 s start and `_until` of 60/90 s: fast `test_a_door_that_dies_is_said_so_in_its_pane`, `test_truth_7_773_...`, `test_a_door_is_started_for_a_station_with_a_model_chosen_from_the_settings_list`; slow `test_the_api_door_started_from_the_harbour_seats_its_station_and_is_stopped`.
- **Chromium (Playwright, present here: `/opt/pw-browsers`).**
  - `test_harbour.py`'s `browser_page` tests use `wait_for_selector` and `wait_for_function` with bounds of 10-60 s, and several with the 30 s default. Fast: `the_list_is_by_shelf`, `the_page_opens_on_begin`, `a_game_says_what_it_is`, `the_sheet_is_folded`, `every_ship_is_set_up`, `a_convoy_is_built`, `a_chronometer_and_a_supercargo`, `the_day_the_weather_and_the_ports`, `the_stations_are_one_table`, `each_setting_says`, `the_final_lists_small_things`, `truth_7_772`. Slow: `a_game_is_started_and_the_four_scenarios_round_trip`.
  - A race the other way round in the same tests: `wait_for_function("window.freesailHarbour.busy === true", timeout=10_000)` followed by waiting for `false` (tests/test_harbour.py:1497, 1509, 1740, 1827, 1927, 2027, 2105, 2133). A busy spell shorter than the page's polling is missed, and the wait for `true` then times out.
  - `test_pictures.py` (fast, both tests) runs a module-scoped `LiveGame` whose `driver.go()` leaves the clock running in real time (tests/test_pictures.py:110). It also has a fixed `pg.wait_for_timeout(500)` "the coast drawn at the next frame" (:168), a 30 s `wait_for`, and joins of 30 and 90 s. What the door sees depends on how many ticks pass in real seconds, and the second test inherits the first one's world.
  - Slow: `tests/test_browser_probe.py::test_the_plan_is_played_and_every_line_is_as_the_plan_expects[<plan>]`, one per plan in `tests/browser_plans/` (stems listed at the end; `is_plan` may drop some).
- **Thread interleavings by tracer** (`join(0.05)` per traced line, then `join(5)`): fast `test_harbour.py::test_truth_7_771_a_page_that_asks_while_a_game_ends_finds_one_whole_game_or_none` and the start twin at tests/test_harbour.py:578-595. Also fast `test_the_doors_of_the_directors_seats_are_marked_in_the_pane` (`proc.wait(30)`, `_reader.join(30)`). The `Door("d10", ...)` at :2550 is started and never waited for.

### (c) Waits with no timeout

- `tests/test_server.py::test_the_marks_are_laid_listed_and_rubbed_out` (fast). In `while pushed["type"] != "marks": pushed = ws.receive_json()` (tests/test_server.py:742), `receive_json` has no timeout and the loop has no bound. A marks message that never comes hangs the worker for ever.
- 25 `subprocess.run` calls with no `timeout=` (git, and the ship generators). They hang only if the child hangs; under load they are slow, not failing. The list:
  - test_api_door.py:553
  - test_bellerophon.py:960
  - test_bilander.py:133, 632
  - test_chart.py:203, 1107
  - test_diana.py:132, 336
  - test_downloads.py:825, 826, 830
  - test_hull_cutter.py:431
  - test_hull_frigate.py:525, 640
  - test_hull_lugger.py:603
  - test_hull_schooner.py:405, 489
  - test_hull_smack.py:115, 606
  - test_indefatigable.py:816, 2675
  - test_known_truths.py:10930
  - test_neufchatel.py:566
  - test_profile.py:526
  - test_ship_particulars.py:560
- The scan's 32 `unbounded-while` rows are tick loops (`while x: w.tick()`) and belong to section E. Only test_server.py:742 above waits on another thread. tests/test_agents.py:3060 drives a monkeypatched clock, so it is deterministic.

### (d) Harmless

- The deadline guards inside helpers: `own_page.py:140-148`, `messages_api.py:424-429`, `test_pictures.py:104-125`, `test_harbour.py:1075-1096`, `test_known_truths.py:6756-6792`.
- `test_agents.py::test_a_paused_watcher_is_stood_down_by_ten_real_minutes_only_on_the_servers_clock` patches `harness_mod.time.monotonic`, so it is deterministic.
- `test_harbour.py:829-837`: `join(1.0)` while the lock is held, then `assert t.is_alive()`. That holds under any load.

### The game's own wall clock, which tests reach without reading the clock

1. **The drivers' clock threads.**
   - Where: `freesail/ui/server.py:916-922` and `freesail/ui/console.py:850, 925-929`, which `sleep(0.1)` and tick `rate*period` per loop.
   - Effect: any test with a running driver (uvicorn lifespan `driver.start()` at server.py:1541, then `go()`) ticks by real time. That covers `test_pictures.py`'s `LiveGame` and every subprocess server (7b-108, 7-600 and the rest, `Live` with a started game).
   - Not affected: `DoorClient` and `PageClient` without `with` never start the lifespan. `with PageClient(...)` (test_server) starts the thread with the clock held.
2. **The unattended bound.**
   - Where: `freesail/agents/harness.py:3436-3461`. `check_unattended()` reads `time.monotonic()` and stands the agent down after `WELFARE_UNATTENDED_REAL_S = 600` real seconds paused. It is called every 0.1 s from both drivers' loops (server.py:913-917; console.py:332, 881-884).
   - Effect: a paused agent under a running driver for 10 real minutes is stood down and a log line is written.
3. **The pace rule's line.**
   - Where: `freesail/ui/console.py:370-399` (`PaceRule.rate`, read at server.py:901).
   - Effect: a sample held open for `PACE_HELD_SAID_S = 120` real seconds writes a `driver.pace` line into the log, so the digest moves with wall time.
4. **The agent doors' long poll.**
   - The poll's deadline: `freesail/agents/remote.py:917-929` (`POLL_RECHECK_S` 0.25, `TURNS_WAIT_MAX_S` 120).
   - The reconnect window: `_reconnected` (remote.py:1547-1559) decides "a cut call, the same conversation" by `time.monotonic() - held_at <= RECONNECT_S` (300 s). This covers `test_a_quick_reconnect_after_a_held_call_is_a_cut_call_and_the_brief_is_not_sent_again`, safe unless the test stalls 5 minutes.
5. **The MCP bridge** (`freesail/agents/mcp_server.py`).
   - `begin_call` and `cut_off` (552, 565) and `_wait` (1128-1153) put real seconds into words via `_seconds_words` (`int(round())`, 250-256).
   - `_adapt` (574-587) changes `self.wait` by the real time a cut call took.
   - This is the mechanism behind the four mcp rows in (a).
6. Of no effect on tests:
   - `harbour.py:271` (`Door.started = time.time()`)
   - `harbour.py:348-351, 1477` (`proc.wait` 6 s and 20 s)
   - `__main__.py:185` (`threading.Timer(1.5, webbrowser.open)`, skipped by `--no-browser`)

## 2. Truth 7-284: why it fails by timing

**The test** (tests/test_known_truths.py:13562-13593; fast tier, no mark, not in `SLOW_TESTS`): `fresh(t)` times, five times, 300 `constants_about` calls on fresh cells. Each time it empties `t._about_cache`, and it keeps the best of the five. Then `now, then = fresh(tide), fresh(eleven)` and `assert now < 1.25 * then`. Last, 10,000 cached lookups must average under 20 us.

**What it calls** (`freesail/world/tide.py`):
- `constants_about` (467-524) keys a cell of 0.01 deg, so all 300 cells are fresh.
- It calls `gauges_at` (592-599), which calls `blocks_at` (582-590). That is a generator over `block_bounds`: about 27 regions for the real tide, none for the eleven.
- Then `_blend` (526-560) over the 11 gauges: `bearing_and_distance` twice per gauge, plus the constituents. No position of the grid (49.0-49.32 N, 6.5-6.39 W) lies in a block, so both tides do the same blend.
- The real tide pays only the `blocks_at` scan more per cell: about 27 tuple tests against a blend of about 22 haversines plus 11 x N complex sums. I estimate the intrinsic ratio at about 1.05-1.10, which leaves about 15-20% of headroom under the 1.25 bound. The headroom shrinks with every block a chart package adds: the count was a handful at package 89 and is about 27 now.
- Nothing in the path touches threads, I/O or the clock. The measurement is pure CPU, about 12 ms per run (the recorded `then` is 0.0115-0.0125 s, so about 39 us a cell).

**The mechanism.** These are two wall-clock windows of about 60 ms each (5 x 12 ms), one after the other, never interleaved. A best-of-five protects against a single stall shorter than one run. It does not protect against contention that lasts through one whole window and not the other. When the CPU, or the GIL, is shared at about 50% during the `now` window and not during the `then` window, every one of the five `now` runs is about 2x, and the ratio is about 2.

That is the signature in every recorded failure: `now` about twice `then`, and `then` always the steady figure.
- 0.0226 vs 0.0116 and 0.0226 vs 0.0121 (docs/design/Report-Package90-Engine.md:2460, 2489-2491)
- 0.0240 vs 0.0115 (docs/reviews/ColdReview-M7-evidence/faults-1.md:452-461)
- 0.0200/0.0125, 0.0174/0.0118, 0.0149/0.0119 and 0.0145/0.0116 (Report-Package90-Engine.md:2461-2464)

The same contention falling on the `then` window makes the test pass, so only one side is ever seen in the failures.

The sources of such contention:
- (i) Under `-n 4` on 4 cores, the 4 workers, the xdist controller and any other process make more runnable threads than cores. CFS time-slices (a few ms) are much shorter than a 12 ms run, so the share is smooth within a window, and the other workers' load changes on the scale of 100 ms.
- (ii) In the same worker, any live background thread from an earlier test takes the GIL in 5 ms turns. That gives exactly 2x for two runnable threads. Candidates are daemon threads left running: a door thread whose `finished()` failed, a uvicorn server not yet shut, a `Harbour.fits` reader (harbour.py:428), a running driver clock.
- (iii) This kernel is a Firecracker microVM (`6.18.44-fc`), so host steal time is invisible to the load average. That explains the 1-in-10 failure "on the idle machine" (Report-Package90-Engine.md:2491).

The 20 us lookup bound (200 ms for 10,000 calls) is far looser and is not what fails: every record is of the ratio.

**What has been written of it:**
- M7-WorkPackages.md:5406 says "fails when the machine is loaded (met twice today); it may want the pace mark". See also :5743, :5787 and :5915.
- TuningNotes.md:30164 says "a ratio of two wall-clock times and failed under four workers beside the long truths; it passes alone and in every later run".
- The cold review found 1 failure in 15 serial runs at a load of 1.9-5.2 (faults-1.md:445-461; ColdReview-M7.md:369).
- At M7-WorkPackages.md:12035 the lead kept it where it is, because the pace tier is not a gate.

**How to provoke it** (not run by me). Both helper files are in `<scratch>/readers/`.
1. **In-process GIL hog, closest to cause (ii).** Run it twenty times:
   ```
   PYTHONPATH=<scratch>/readers HOG_ON_MS=60 HOG_OFF_MS=60 \
     python -m pytest -p freesail_hog -p no:cacheprovider -q \
     "tests/test_known_truths.py::test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge"
   ```
   The thread spins 60 ms and sleeps 60 ms, about one measurement window each. The expected failure rate is high (tens of percent). With `HOG_OFF_MS=0` (a steady hog) both windows are slowed alike and it should mostly pass, which shows that the failure needs *changing* load, not load.
2. **OS-level, the same core.** Run `taskset -c 0` on both pytest and a duty-cycled busy loop, for example `python3 -c "import time\nwhile 1:\n t=time.perf_counter()\n while time.perf_counter()-t<0.06: pass\n time.sleep(0.06)"`. Or, more loosely, 5-8 plain `python3 -c 'while 1: pass'` hogs on 4 cores, started and stopped irregularly.
3. **The ratio's distribution.** Run `python3 -I probe_7284.py 30` idle and beside a hog. It prints the test-order ratio beside the ratio with the runs interleaved. The interleaved ratio should stay near the intrinsic 1.05-1.1 under the same hog.

A test that would hold, for step 3 and not done here: interleave the two tides' runs (best of `now` against best of `then` taken in turns), or give it the pace mark.

## 3. Order dependence (section D)

**The case of this week.**
- What it was: `freesail/ui/console.py`'s `Console.__init__` took `out=sys.stdout` as a default argument, bound when the module was first imported. It was mended at `23b5f06` (default `None`, resolved at construction; docs/design/Report-Package130.md:81).
- The first importer under capture was `freesail/__main__.py`'s `main()`, which imports `freesail.ui.console` (`DEFAULT_SEED`, __main__.py:133) while capsys is active.
- **Mutator:** `tests/test_downloads.py::test_truth_7_806_main_says_the_port_sentence_only_when_the_port_is_taken` (capsys, tests/test_downloads.py:475). Its sibling `test_truth_7_806_a_port_taken_is_said_in_a_plain_sentence_and_the_game_stops_as_before` (:433) is the other possible first importer.
- **Victim:** `tests/test_seat_hook.py::test_the_live_world_order_at_the_console_and_the_browser_and_the_bare_order_refused` (`Console(w, compression=1.0)` with no `out`, tests/test_seat_hook.py:147). It wrote to a closed capture file.
- Now there is no default stream argument left: there is no `= sys.stdout`/`sys.stderr` default, no logging handler and no `sys.stdout =` anywhere in `freesail/`. `__main__.py:91` `sys.stdout.reconfigure(line_buffering=True)` acts on whatever stream is current, which is the capture's during 7-806. `__main__.py:128` `os.chdir(ROOT)` is undone by that test's `monkeypatch.chdir`.

**Process-wide state that the game grows, and that tests' outcomes can read (suspects, not proven).**

1. **`STATION_ACTORS`**
   - What: a set at `freesail/core/events.py:170`. It grows whenever any `agents.agent.Station` is built (`__post_init__`, `freesail/agents/agent.py:1217`), through the factories `captain()`, `officer()`, `watcher()` and the rest, and `consent.CONSENT_STATION` at import (consent.py:178). It never shrinks.
   - What it decides, by the process's history and not by the test's world:
     - whether an order with actor `"the <station>"` is a station's: it is journaled through `acts.order` and *not* put in `world.inputs` (core/world.py:2144, 2168, 2178-2182)
     - "by the X's order" against "by the captain's order" (`orders/crew.py:98-104`)
     - which refusal `Needs.person_of` gives (`world/needs.py:528-536`: "The X's station holds no person..." against "Eating, drinking and sleeping are a person's own...")
     - whether a routine line is kept or rolled up (`events.kept`, events.py:206-209)
   - Suspect pairs. Any test that submits as a station it never built, run alone against after a test that built that station:
     - `tests/test_knowledge.py::test_the_boats_report_at_the_quay_reaches_the_captain_ashore_and_nothing_else_of_the_ship` (slow). It submits as `"the officer of the watch"` at tests/test_knowledge.py:1094 and 1098 but seats only the captain (:1080). The mutator is any earlier test that built an `officer()`, for example `tests/test_knowledge.py::test_call_the_captain_is_the_officers_order_and_the_call_wakes_the_sleeper_as_all_hands_do` (its `_officer_seated`, :887).
     - `tests/test_director.py`:1280 (`actor="the director"`, `w.submit("take the letter")`).
     - `tests/test_known_truths.py`:2149-2158, truth 50 (`gate_day`, slow). It asserts with the live set (`KEPT_ACTORS | STATION_ACTORS`) that is current when it runs.
   - The assertions read so far pass either way; the inputs and the words differ. Run each alone and after its mutator, and compare `w.inputs` and `w.log.digest()`.
2. **`reports._STATE_CACHE_BY_ID`** (`freesail/world/reports.py:641-653`). This is the fallback for a key that takes no weak reference. It is keyed by `id()`, so a freed fake world's id reused by a new one inherits `seen` and `state`. Only `seen > len(log)` resets it. The risk is latent: it is reached only with a non-weakrefable `world.own`, and I found no test that does so.
3. **Caches emptied by a test.**
   - `tests/test_downloads.py::test_truth_7_800_everything_the_game_opens_lies_in_what_the_downloads_ship` calls `_forget_what_the_game_has_read` (tests/test_downloads.py:66-77), which clears every `functools` cache in `freesail.*`. That is 37 caches, among them `polar_of`, `file_descriptions`, `load_business` and `load_colours`.
   - Any test in the same worker that compares by identity an object loaded before with one loaded after (module-scoped fixtures interleave in a worker under `--dist loadgroup`) would differ. This is a suspect, and I found no pair.
   - The same file's cache-emptying is the reason a later test re-reads data. That costs time, not verdicts.
4. **Module attributes set by hand, not by `monkeypatch`.** All are restored in a `finally`, so they are safe serially. They are unsafe only for a live daemon thread of an earlier test that reads them during the window:
   - `tests/test_far_action.py:147-156` (`FA.ENABLED`)
   - `tests/test_sail_by_name.py:302-311` (`lookout.SAIL_BY_NAME`)
   - `tests/test_business.py:512-523` (`B.load_business`, and `cache_clear` first)
   - `tests/test_company_moved.py:659-663, 838-842, 868-872` (`TR._between_m`, `TR._service`)
   - `tests/test_mends_75.py:169-172` (`FA._pairs`)
   - `tests/test_replay.py:310` (`world_mod._BUILD_RULES = None`, recomputed, so harmless)
5. **Import-time defaults that a monkeypatch would not reach.** These are the same shape as the console case.
   - `consent.RECORDS_DIR = default_records_dir()` (freesail/agents/consent.py:162) is the default of `Record.write`, `records`, `check` and others (680, 713, 770, 940, 1402, 1475). It is fixed at import, so a monkeypatched `RECORDS_DIR` or `FREESAIL_SETTINGS` set later is not seen. No test patches it today.
   - `places.PAPERS_PATH` as `Papers.__init__`'s default (freesail/world/places.py:694): `tests/test_ordnance.py:921` monkeypatches `PL.PAPERS_PATH`, and the default keeps the old path. The test reads through `_merge` (:820), which reads the module attribute, so it holds.
   - The tests' tables are read the same way at import (`EVOLUTIONS = load_directory()`, freesail/evolutions/registry.py:386). I found no test that mutates them.
6. **Already mended, for the list.** `tests/test_harbour.py::test_a_box_of_the_files_words_takes_no_anchor_no_alias_and_no_more_than_its_length` failed when it ran first in its worker (the cloud's run 147): the `Harbour.fits` reader thread, started at construction (harbour.py:428), read ship files through the patched `yaml.safe_load`. It now waits for `fits()` first (tests/test_harbour.py:425-430), and `fits` is a class-level cache under a lock (harbour.py:746-768).
7. **Within a file by a shared world.** `tests/test_pictures.py`'s module-scoped `game` (a live clock) is shared by its two tests in file order, so the second sees the first's door, transcript and real-time ticks.

## Node ids to run alone twenty times (and ten beside four busy workers)

```
tests/test_known_truths.py::test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge
tests/test_known_truths.py::test_truth_7_441_the_frame_holds_every_state_and_the_view_writes_nothing
tests/test_chart.py::test_the_tiles_minimum_depth_short_circuits_the_grounding_check_at_sea
tests/test_chart.py::test_nearest_coast_from_the_distance_field_with_a_name_from_the_index
tests/test_replay.py::test_the_fingerprint_is_of_the_code_and_the_data_and_not_of_the_line_endings
tests/test_mcp_server.py::test_a_say_that_waits_in_vain_returns_the_sentence_and_never_hangs
tests/test_mcp_server.py::test_a_call_the_client_cuts_off_loses_no_turn_and_the_model_sees_it_once
tests/test_mcp_server.py::test_the_bridges_wait_adapts_when_the_client_cuts_a_waiting_call_short
tests/test_known_truths.py::test_truth_7_412_a_box_of_the_files_words_cannot_hold_the_server_and_keeps_the_ports
tests/test_harbour.py::test_a_box_of_the_files_words_takes_no_anchor_no_alias_and_no_more_than_its_length
tests/test_mcp_server.py::test_a_held_call_sends_progress_until_the_turn_opens
tests/test_mcp_server.py::test_a_read_beside_a_held_call_is_answered_at_once
tests/test_agent_api.py::test_a_whole_session_through_the_routes
tests/test_agent_api.py::test_the_long_poll_waits_without_holding_the_worlds_lock
tests/test_checkpoint.py::test_a_world_loaded_from_the_checkpoint_carries_on_to_the_replays_digest
tests/test_mcp_server.py::test_the_captain_asks_from_the_game_and_the_answer_is_heard
tests/test_mcp_server.py::test_a_wait_cut_off_with_no_turn_in_it_is_only_noted_and_the_next_call_runs
tests/test_mcp_server.py::test_a_result_cut_off_after_it_was_made_goes_to_the_next_call
tests/test_mcp_server.py::test_a_scripted_passage_of_three_glasses_with_the_clock_turned_by_the_game
tests/test_mcp_server.py::test_the_bridge_runs_over_stdio_against_a_game_on_a_local_port
tests/test_known_truths.py::test_truth_86_the_api_doors_server_receives_no_key_in_any_body_and_the_game_keeps_none
tests/test_known_truths.py::test_truth_7b_132_a_seated_api_doors_fold_fires_at_the_default_budget_on_a_long_seat
tests/test_known_truths.py::test_truth_7b_108_py_m_freesail_opens_the_harbour_and_shows_a_started_game_and_the_doors
tests/test_known_truths.py::test_truth_7b_130_a_seat_starts_the_api_door_admits_it_under_its_budget_and_stands_it_down
tests/test_known_truths.py::test_truth_7_600_a_socket_from_another_page_or_without_the_mark_gets_nothing_and_moves_nothing
tests/test_known_truths.py::test_truth_7_601_an_order_from_another_page_or_without_the_mark_is_refused_before_the_game
tests/test_known_truths.py::test_truth_7_602_the_agents_doors_still_come_in_by_their_key_and_no_web_page_seats_one
tests/test_known_truths.py::test_truth_7_603_over_the_server_a_save_and_a_book_are_named_and_lie_in_the_games_folders
tests/test_known_truths.py::test_truth_7_604_the_harbours_start_and_maker_open_files_in_the_games_folders_alone
tests/test_known_truths.py::test_truth_7_610_every_name_a_browser_sends_is_a_name_and_finds_its_file_in_its_folder
tests/test_known_truths.py::test_truth_7_611_the_maker_opens_the_file_it_checked_from_whatever_folder_it_was_started
tests/test_known_truths.py::test_truth_7_612_the_guards_small_doors_shut
tests/test_known_truths.py::test_truth_7_613_a_save_and_a_load_open_the_file_they_checked_and_no_link_leads_out
tests/test_local_runner.py::test_the_runner_asks_consent_through_the_game_then_keeps_watch_for_a_few_glasses
tests/test_local_runner.py::test_a_second_run_with_the_same_weights_is_not_asked_again
tests/test_local_runner.py::test_a_timed_out_request_leaves_the_turn_open_and_the_runner_asks_again
tests/test_local_runner.py::test_a_shelved_book_is_its_line_in_the_runners_next_request
tests/test_local_runner.py::test_a_reply_cut_off_twice_ends_the_turn_with_nothing_done_and_the_journal_says_so
tests/test_api_door.py::test_the_door_asks_consent_through_the_game_keeps_watch_and_says_what_it_used
tests/test_api_door.py::test_the_openrouter_door_sends_the_picture_only_where_its_model_reads_one[True]
tests/test_api_door.py::test_the_openrouter_door_sends_the_picture_only_where_its_model_reads_one[False]
tests/test_pictures.py::test_the_api_door_shows_the_model_the_chart_and_the_ships_view_and_the_stub_says_what_it_saw
tests/test_pictures.py::test_the_mcp_bridge_returns_the_chart_and_the_ships_view_as_images_that_are_not_blank
tests/test_downloads.py::test_truth_7_806_main_says_the_port_sentence_only_when_the_port_is_taken
tests/test_harbour.py::test_a_door_that_dies_is_said_so_in_its_pane
tests/test_harbour.py::test_the_api_door_started_from_the_harbour_seats_its_station_and_is_stopped
tests/test_harbour.py::test_truth_7_773_a_game_ended_closes_the_doors_of_its_models_stations
tests/test_harbour.py::test_a_door_is_started_for_a_station_with_a_model_chosen_from_the_settings_list
tests/test_harbour.py::test_the_doors_of_the_directors_seats_are_marked_in_the_pane
tests/test_harbour.py::test_truth_7_771_a_page_that_asks_while_a_game_ends_finds_one_whole_game_or_none
tests/test_harbour.py::test_in_the_browser_a_game_is_started_and_the_four_scenarios_round_trip
tests/test_harbour.py::test_in_the_browser_the_list_is_by_shelf_and_the_tests_scenarios_come_with_the_tick
tests/test_harbour.py::test_in_the_browser_the_page_opens_on_begin_and_the_first_game_is_one_button
tests/test_harbour.py::test_in_the_browser_a_game_says_what_it_is_and_a_save_is_taken_up_from_the_list
tests/test_harbour.py::test_in_the_browser_the_sheet_is_folded_and_each_part_says_what_is_set
tests/test_harbour.py::test_in_the_browser_every_ship_is_set_up_on_her_card_and_the_scenario_made_is_played
tests/test_harbour.py::test_in_the_browser_a_convoy_is_built_from_an_empty_sheet_and_one_read_is_kept
tests/test_harbour.py::test_in_the_browser_a_chronometer_and_a_supercargo_are_added_and_are_in_the_game
tests/test_harbour.py::test_in_the_browser_the_day_the_weather_and_the_ports_are_set_whole
tests/test_harbour.py::test_in_the_browser_the_stations_are_one_table_and_a_planned_door_is_offered
tests/test_harbour.py::test_in_the_browser_each_setting_says_what_it_is_and_a_doors_flags_are_named_choices
tests/test_harbour.py::test_in_the_browser_the_final_lists_small_things_are_so
tests/test_harbour.py::test_truth_7_772_in_the_browser_a_game_is_ended_and_the_next_offers_its_own_stations
tests/test_server.py::test_the_marks_are_laid_listed_and_rubbed_out
```

The browser probe, one per plan (slow; collect with `--collect-only -q tests/test_browser_probe.py --slow` to confirm which pass `is_plan`):
`tests/test_browser_probe.py::test_the_plan_is_played_and_every_line_is_as_the_plan_expects[<stem>]`, with `<stem>` in a-letter, action, ashore, asleep, boat-and-visitor, deck-and-below, dressed, prisoner, seated-officer, seated, signals, under-way.

The order-dependence pairs (run each in both orders, `-p no:randomly`, one process):

```
tests/test_downloads.py::test_truth_7_806_main_says_the_port_sentence_only_when_the_port_is_taken  tests/test_seat_hook.py::test_the_live_world_order_at_the_console_and_the_browser_and_the_bare_order_refused
tests/test_knowledge.py::test_call_the_captain_is_the_officers_order_and_the_call_wakes_the_sleeper_as_all_hands_do  tests/test_knowledge.py::test_the_boats_report_at_the_quay_reaches_the_captain_ashore_and_nothing_else_of_the_ship
tests/test_downloads.py::test_truth_7_800_everything_the_game_opens_lies_in_what_the_downloads_ship  (then any file's tests in the same process)
tests/test_pictures.py::test_the_api_door_shows_the_model_the_chart_and_the_ships_view_and_the_stub_says_what_it_saw  tests/test_pictures.py::test_the_mcp_bridge_returns_the_chart_and_the_ships_view_as_images_that_are_not_blank
```
