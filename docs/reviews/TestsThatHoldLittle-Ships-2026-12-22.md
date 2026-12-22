# The ships' part of the list of tests that hold little or nothing now (22 December 2026)

For the owner, through the lead, who joins it with the lead's reader's part (nudges 346 and 347). **Nothing has been changed, removed or marked. The owner says which go.**

**The aim is the owner's, to the lead, 22 December:** "I get the sense that we can retain basically everything tested for, or what is actually important to test for, by consolidating or improving tests by ensuring they both correctly and efficiently test for their actual claim." So each test that would go has a column saying what holds its claim after.

*This is the second writing. The first, of the same morning at 73eff8fa, had the same 16 + 28 + 23 + 11 + 3 tests without that column, and without "Correct, and cheaper".*

## In short

| | Tests | Seconds a run, on one core |
|---|---|---|
| A. The test holds nothing | 16 | 16 |
| B. Another test holds the same thing as well or better: fold together | 28 | 394 |
| C. The claim is worth holding and the test is too weak: mend | 23 | 2,668 |
| D. The owner's choice | 11 | 11 |
| E. Go once the xebec is in | 3 | 5 |

- **Nearly everything tested for is kept.** Of the 44 tests in A and B, eight hold nothing that anyone would miss: two counts of a table's rows, two lists of files, two figures nothing uses, and three cases no game can reach. Seven more give up a part, and the rest are held whole by a test that is named.
- **The time is in reading files, not in the tests that would go.** Those 44 are about seven minutes on one core, of about 25 hours for the whole suite. Every world on a chart reads all 127 port files again, and that is most of what many tests do ("Correct, and cheaper").
- **Two faults of the game were hidden by tests on this list:** hands aloft tire at the deck's rate (carried fault 219), and a manned boat is never swamped (new, below).

## How it was read

- **The tree:** the trunk at about 3aa8f9fb, in a checkout of its own. Files read: the 82 at the foot, and the ships' truths by number as sent on 22 December. The view's twelve files wait for step 9 and the gate.
- **OBSERVED** means a run on that tree, by the ships session or one of its three readers: the fault planted, or the same thing asked of the real game. **INFERRED** means from reading, and in B from reading the two tests side by side.
- **Seconds** are from `tests/timings.csv`. The dates are the first commit that holds the test's name, and the newest line in it.
- **A test is not here for being old.** One that still catches a planted fault is here only where another, named, holds the same thing.

## A. The test holds nothing

| Test | Written, last changed | What it claims | Runs against | Why it is here | How known | What holds the claim after | What I would do | Seconds |
|---|---|---|---|---|---|---|---|---|
| `test_rig_geometry.py::test_close_hauled_forces_are_unchanged_without_bowlines` | 2026-09-26, 2026-09-30 | milestone 2's close-hauled forces "to the last newton" | the game's own force sums | it compares a function with itself at its default argument and never uses the ship it is given; with every sail's lift halved it passes on all four ships, and ten tests of `test_sails.py` fail | OBSERVED | ten tests of `test_sails.py` | strike | under 0.1 |
| `test_studding.py::test_the_ringtail_boom_is_never_fouled_by_a_brace` | 2026-09-26 | the ringtail boom is never fouled by a brace | the ship file, through the game | it passes with the guard it is about taken out; the order itself is given in `test_canvas.py::test_the_ringtail_and_water_sail_draw_running` | OBSERVED | nothing need: she runs out on a boom that is never braced, so no brace can foul her | strike | 0.9 |
| `test_canvas.py::test_new_parts_do_not_change_the_ratings_of_the_old_spars` | 2026-09-26, 2026-09-30 | new parts change no old spar's rating | the ship file, through the game | it checks one boom rated at least 1.0; with the frigate's main topmast at a tenth of its strength it passes, and `test_generator_reproduces_the_committed_files` and `test_no_figure_the_physics_or_the_gunnery_reads_moved` fail | OBSERVED | the two tests named | strike | 0.4 |
| `test_orders.py::test_table_is_large_enough` | 2026-09-25, 2026-09-30 | the orders' table is large enough | the table itself | it counts the table's rows; no change to the game can fail it | INFERRED | **given up:** a count of rows | strike | under 0.1 |
| `test_orders.py::test_the_playtests_refusals_are_forty_nine` | 2026-10-01 | the playtests' refusals are forty-nine | its own list | it counts its own rows; three of them are twins of others | INFERRED | **given up:** a count of rows. The refusals are each held by `test_the_playtests_refusals_now` | strike | under 0.1 |
| `test_orders.py::test_ship_evolutions_use_the_ship_as_subject` | 2026-09-25 | `heave to on the larboard tack` starts it for the ship | a stand-in runner that takes every order | she is on the starboard tack, where the game refuses that order; the table's rows hold the tack she is on. Rows 345 and 346 of the table have the same flaw | OBSERVED | the table's own rows. Better still, a row for the refusal ("She is on the starboard tack; tack or wear first..."), which no test holds | strike | under 0.1 |
| `test_orders.py::test_shift_of_a_spar_starts_shift_spar_and_the_runner_refuses_in_its_words` | 2026-09-29 | shifting a sprung boom for a spare, and the refusal's words | a stand-in runner that takes every order | the game refuses the first order ("still hangs aloft"); the second half reads back words the test typed in. The real refusal is held in `test_evolutions.py` | OBSERVED | `test_evolutions.py`, in play | strike | 0.1 |
| `test_three_decks.py::test_no_committed_file_but_hers_carries_a_middle_deck` | 2026-11-28 | no file but the three-decker's carries a middle deck | the ship files' text | a list to be added to with each new three-decker; no fault of the game can fail it | INFERRED | **given up:** a list of which files have three decks | strike | 7.5 |
| `test_lateen_whole.py::test_no_ship_of_today_carries_a_whole_lateen_so_none_is_all_lateen` | 2026-11-29, 2026-12-10 | no ship but the lateeners carries a whole lateen | the ship files | it runs over "every file not in its own list", so it can only repeat the list | INFERRED | **given up:** a list of which files have no whole lateen | strike | 6.4 |
| `test_sea.py::test_the_hooks_for_5b_are_numbers_that_nothing_reads_yet` | 2026-09-29 | two figures kept ready for milestone 5b | code nothing calls | nothing in the engine, the tools or the page reads `Sea.horizon_nm` or `Motion.sight_error_factor` | OBSERVED | **given up:** two figures nothing uses, unless the effect is built | strike with the code, or build the effect (a seaway shortening the horizon and spoiling sights): the owner's choice | under 0.1 |
| `test_hull_brig.py::test_no_figure_the_physics_or_the_gunnery_reads_moved` | 2026-10-31, 2026-11-19 | her file is as it was on 31 October but for the hull's lines | an old commit of the file | it compares the file with commit f5be9110 of 31 October. In a shallow checkout like the cloud's it skips, so it never runs there; each approved change since is written in as an exception. The cutter's mainsail planted 7 square metres too big is caught by five other tests | OBSERVED | `test_generator_reproduces_the_committed_files` and the ship's own tests; **given up:** "as it was on 31 October", which has been untrue on purpose since | strike | under 0.1 |
| `test_hull_cutter.py::test_a_diff_of_her_physics_keys_against_git_shows_none` | 2026-10-31, 2026-11-20 | the same, for the cutter | an old commit of the file | it compares the file with commit f5be9110 of 31 October. In a shallow checkout like the cloud's it skips, so it never runs there; each approved change since is written in as an exception. The cutter's mainsail planted 7 square metres too big is caught by five other tests | OBSERVED | `test_generator_reproduces_the_committed_files` and the ship's own tests; **given up:** "as it was on 31 October", which has been untrue on purpose since | strike | under 0.1 |
| `test_hull_lugger.py::test_a_diff_of_her_files_physics_keys_against_git_shows_none` | 2026-10-31, 2026-11-20 | the same, for the lugger | an old commit of the file | it compares the file with commit f5be9110 of 31 October. In a shallow checkout like the cloud's it skips, so it never runs there; each approved change since is written in as an exception. The cutter's mainsail planted 7 square metres too big is caught by five other tests | OBSERVED | `test_generator_reproduces_the_committed_files` and the ship's own tests; **given up:** "as it was on 31 October", which has been untrue on purpose since | strike | under 0.1 |
| `test_hull_smack.py::test_her_file_but_for_her_lines_is_what_it_was_against_git` | 2026-10-31, 2026-11-20 | the same, for the smack | an old commit of the file | it compares the file with commit f5be9110 of 31 October. In a shallow checkout like the cloud's it skips, so it never runs there; each approved change since is written in as an exception. The cutter's mainsail planted 7 square metres too big is caught by five other tests | OBSERVED | `test_generator_reproduces_the_committed_files` and the ship's own tests; **given up:** "as it was on 31 October", which has been untrue on purpose since | strike | under 0.1 |
| `test_hull_frigate.py::test_no_figure_the_physics_or_the_gunnery_reads_moved` | 2026-10-31, 2026-11-19 | the same, for the frigate | its first half the file, its second an old commit | it compares the file with commit f5be9110 of 31 October. In a shallow checkout like the cloud's it skips, so it never runs there; each approved change since is written in as an exception. The cutter's mainsail planted 7 square metres too big is caught by five other tests | OBSERVED | `test_generator_reproduces_the_committed_files` and the ship's own tests; **given up:** "as it was on 31 October", which has been untrue on purpose since | strike the second half; keep the first, which caught the planted topmast | under 0.1 |
| `test_hull_schooner.py::test_no_figure_the_physics_reads_moved` | 2026-10-31, 2026-11-20 | the same, for the schooner | its first half the file, its second an old commit | it compares the file with commit f5be9110 of 31 October. In a shallow checkout like the cloud's it skips, so it never runs there; each approved change since is written in as an exception. The cutter's mainsail planted 7 square metres too big is caught by five other tests | OBSERVED | `test_generator_reproduces_the_committed_files` and the ship's own tests; **given up:** "as it was on 31 October", which has been untrue on purpose since | strike the second half; keep the first | 0.2 |

**One row of the orders' table goes with these:** `test_orders.py` line 801 has the brig's `reef the bowsprit` as taken. The game always refuses it, and `test_catalogue.py` holds the refusal. The other 324 rows marked as taken were each given to a crewed ship: all are true with the ship in the right state, but for the four `shorten sail` rows, mended in 1945f697.

## B. Another test holds the same thing

| Test | Written, last changed | What it claims | Runs against | Why it is here | How known | What holds the claim after | What I would do | Seconds |
|---|---|---|---|---|---|---|---|---|
| `test_canvas.py::test_worn_canvas_goes_before_its_spar_and_new_canvas_holds_until_the_spar_goes` | 2026-09-26 | worn royals blow out, new ones lose the yard first | the physics alone | word for word the next row's two assertions, and the same two voyages truth 27 sails in play | OBSERVED | truth 27 | strike | 19.1 |
| `test_canvas.py::test_truth_27_with_the_ship_files_ratings` | 2026-09-26 | the same | the physics alone | as the row above; the same logs, digest for digest, as truth 27 | OBSERVED | truth 27 | strike | 39.7 |
| `test_canvas.py::test_orders_still_reach_the_square_sail_scripts` | 2026-09-26 | `shift the fore royal` starts the shift | the ship file, through the game | `test_catalogue.py::test_sail_orders_for_bending_on_both_ships` opens with the same sail, state, order and assertion, and goes on | OBSERVED | the test named | strike | 1.8 |
| `test_ship_loader.py::test_frigate_particulars_stay_in_period` | 2026-09-25 | the frigate's sizes stay in period | the ship file, through the game | all five limits stand with the same numbers in `test_ship_particulars.py`, as its own docstring says | OBSERVED | the frigate's three tests in `test_ship_particulars.py` | strike | 1.1 |
| `test_ship_loader.py::test_schooner_is_mostly_fore_and_aft` | 2026-09-25 | the schooner is mostly fore-and-aft | the ship file, through the game | it follows from the order of areas in `test_schooner_sail_plan_follows_fincham` | INFERRED | the test named | strike | 0.1 |
| `test_strain.py::test_ratio_of_the_weakest_part_on_the_reference_ships` | 2026-09-25 | "documents where the draft ratings put" the ships | the ship file, through the game | `test_nothing_carries_away` sails the first half twice as long and truth 8 holds the second: faults planted in each half fail both | OBSERVED | `test_nothing_carries_away` and truth 8 | strike | 6.3 |
| `test_studding.py::test_setting_studding_sails_on_a_wind_is_not_refused` | 2026-09-26 | studdingsails may be set on a wind | the ship file, through the game | truth 14 sets five of them at six points in play; both fail when the order is refused | OBSERVED | truth 14 | strike | 0.4 |
| `test_studding.py::test_the_water_sail_needs_no_boom_rigged_out` | 2026-09-26 | the water sail needs no boom rigged out | the ship file, through the game | it reads one flag and sets no sail; `test_booms_start_rigged_in` holds the flag and `test_the_ringtail_and_water_sail_draw_running` sets the sail | INFERRED | the two tests named | strike | 0.2 |
| `test_trim_order.py::test_backing_a_topsail_lays_the_whole_masts_yards_aback` | 2026-09-25 | backing a topsail backs the whole mast | a stand-in runner that takes every order | `test_orders.py::test_back_braces_the_whole_mast_for_the_other_tack` asserts the same yards and tack, with the angles and words besides | INFERRED | the test named | strike | 0.7 |
| `test_trim_order.py::test_trim_sails_does_both_and_logs_a_sentence` | 2026-09-25 | `trim sails` trims yards and sheets | a stand-in runner that takes every order | `test_orders_m4a.py::test_tend_the_sheets_touches_no_brace_and_trim_sails_does_both` counts them, twelve yards and three sheets | INFERRED | the test named | strike | 0.8 |
| `test_evolutions.py::test_nominal_durations_are_realistic` | 2026-09-25 | a topsail, a jib and a reef take realistic times | the evolutions' files | `test_catalogue.py::test_milestone_2_timings_are_unchanged` pins every one of those times | INFERRED | the test named | strike | under 0.1 |
| `test_evolutions.py::test_same_orders_give_the_same_log` | 2026-09-25 | the same orders give the same log | the runner alone | truth 22 holds it for whole voyages in play | INFERRED | truth 22 | strike | 0.6 |
| `test_routine.py::test_same_crew_same_clock_same_calls_same_notes_and_fatigues` | 2026-09-26 | the same crew and clock give the same tiredness | the routine alone | as the row above | INFERRED | truth 22 | strike | 2.0 |
| `test_hands.py::test_a_ship_without_a_crew_takes_every_order_at_once` | 2026-09-26 | a ship with no crew takes every order at once | a ship with her crew taken out | no ship in the game is without a crew; `test_evolutions.py::test_different_subjects_run_together` runs four orders on one | INFERRED | `test_different_subjects_run_together`; **given up:** her hands counted as none | strike | 0.4 |
| `test_hands.py::test_the_runner_reads_the_bill_at_the_default_time_without_a_clock` | 2026-09-26 | the runner reads the bill at a default time with no clock | a runner with no clock | no game runs without a clock | INFERRED | **given up:** a case no game can reach | strike | 0.5 |
| `test_orders.py::test_missing_runner_is_a_sentence` | 2026-09-25 | an order with no runner is refused in a sentence | a ship with no runner | no game makes such a ship | INFERRED | **given up:** a case no game can reach | strike | 0.1 |
| `test_orders.py::test_belaying_with_no_runner_that_keeps_work_is_refused_in_words` | 2026-09-29 | belaying with no runner | a ship with no runner | as the row above | INFERRED | **given up:** a case no game can reach | strike | under 0.1 |
| `test_catalogue.py::test_the_gale_carries_away_the_royals_without_sending_anything_down` | 2026-09-26 | a gale takes the royals and sends nothing down | the ship file, through the game | truth 8 and truth 27 sail it | INFERRED | truths 8 and 27 | strike, the least sure of these | 9.2 |
| `test_known_truths.py::test_truth_7_198_the_settee_in_stays_is_kept_drawing_its_ourse_to_leeward_and_dipped_last` | 2026-11-14 | the settee in stays | a brig given a settee, made before the bilander existed | `7_198_her_settee...` asserts the same and more on the bilander, the one ship file with a settee; both fail together when the settee is hidden or the dip's time doubled | OBSERVED | `7_198_her_settee...`, on the bilander | strike | 19.6 |
| `test_known_truths.py::test_truth_7_199_in_wearing_the_settee_is_lowered_as_she_bears_up_and_hoisted_past_the_wind` | 2026-11-14 | the settee in wearing | the same made-up brig | `7_199_in_wearing_her_settee...`, as the row above | OBSERVED | `7_199_in_wearing_her_settee...`, on the bilander | strike | 11.1 |
| `test_known_truths.py::test_truth_7_190_the_frigates_lee_ports_stand_open_at_the_seventy_fours_shut_heel` | 2026-11-14 | the frigate's lee ports stand open at the seventy-four's heel | the ship file, through the game | a guard for while the seventy-four was built; the frigate's own row of `7_190_every_armed_files...` holds her heel | INFERRED | `7_190_every_armed_files...` | strike | 0.7 |
| `test_known_truths.py::test_truth_7_230_the_driver_is_the_spanker_to_the_physics_and_shifts_in_about_15_minutes` | 2026-11-14 | the driver is the spanker to the physics, and its shift | a frigate given a driver | `test_driver.py` holds the filing, the shift, the times and the sheet, and `7_230_the_64s_clauses...` sails the real sixty-four | INFERRED | `test_driver.py` and `7_230_the_64s_clauses...` | strike | 7.5 |
| `test_known_truths.py::test_truth_7_327_go_to_the_boat_mans_her_as_a_hull_and_come_alongside_brings_him_home` | 2026-10-31 | go to the boat, and come alongside | the ship file, through the game | it only calls the tests of `test_boat_hull.py`, so each is sailed twice | OBSERVED | the tests it calls, with the truth's number written at each | fold into the tests it calls | 37.5 |
| `test_known_truths.py::test_truth_7_328_the_boats_errands_run_as_before_with_nobody_in_her_and_the_hoy_is_a_vessel` | 2026-10-31 | the boat's errands, and the hoy | the ship file, through the game | it only calls the tests of `test_boat_hull.py`, so each is sailed twice | OBSERVED | the tests it calls, with the truth's number written at each | fold into the tests it calls | 9.4 |
| `test_known_truths.py::test_truth_7_329_the_boat_lost_is_sent_nowhere_manned_by_nobody_and_replaced_at_the_yard` | 2026-10-31 | the boat lost, and replaced at the yard | the ship file, through the game | it only calls the tests of `test_boat_hull.py`, so each is sailed twice | OBSERVED | the tests it calls, with the truth's number written at each | fold into the tests it calls | 165.3 |
| `test_known_truths.py::test_truth_7b_114_the_players_boat_pulls_ashore_at_falmouth_and_sails_back_under_her_lug` | 2026-10-31 | the boat ashore at Falmouth and back under her lug | the ship file, through the game | it only calls the tests of `test_boat_hull.py`, so each is sailed twice | OBSERVED | the test it calls, with the truth's number written at it | fold into the tests it calls | 23.4 |
| `test_known_truths.py::test_truth_7_330_the_cutter_becalmed_is_towed_at_about_a_knot_by_her_boat_and_the_men_tire` | 2026-10-31 | the cutter towed by her boat | the ship file, through the game | it only calls the tests of `test_tow.py`, so each is sailed twice | OBSERVED | the tests it calls, with the truth's number written at each | fold into the tests it calls | 29.2 |
| `test_known_truths.py::test_truth_7_331_lay_out_a_kedge_runs_to_its_end_with_the_boat_said_away_and_no_denial` | 2026-10-31 | laying out a kedge | the ship file, through the game | it only calls the tests of `test_tow.py`, so each is sailed twice | OBSERVED | the tests it calls, with the truth's number written at each | fold into the tests it calls | 7.2 |

- **Two of the tow's own tests** (`..._the_lugger_is_towed_clear_of_the_lavandiere_at_half_a_knot` and `..._the_frigates_head_is_brought_round_by_her_launch...`) are called again by truth 7b-113, which then sails three hours more. Keep the truth, and fold those two into it, 21 seconds. The first one's name says half a knot, and it asserts 0.8 to 1.3.
- **Two strikes are named in `SLOW_TESTS`** in `tests/conftest.py` (the canvas pair and `test_strain.py`'s), and the names must go with them.

## C. Worth holding, and too weak: mend

| Test | Written, last changed | What it claims | Runs against | Why it is here | How known | What I would do | Seconds |
|---|---|---|---|---|---|---|---|
| `test_routine.py::test_the_rates_of_the_table` | 2026-09-26 | a hand aloft tires at 0.10 an hour, on deck at 0.06 | the routine, the hands marked aloft by the test itself | nothing in the game ever marks a hand aloft: the frigate's topmen, 90 seconds at a step aloft, tired at 0.06. A fault of the game, sent to the lead | OBSERVED | mend the game, then set real hands to work aloft here | 1.7 |
| `test_routine.py::test_three_calls_in_the_middle_watch_leave_the_morning_watch_tired` | 2026-09-26 | three calls in the middle watch leave the morning watch tired | the same | the same: its topmen are marked aloft by hand | OBSERVED | as the row above | 2.3 |
| `test_gale.py::test_headed_full_and_by_the_helm_keeps_her_away_and_says_so_once` | 2026-10-10 | headed, the helm keeps her away "and says so once" | the ship file, through the game | it asserts at most once, and passes with the line never said; the game says it once. No other test reads the line | OBSERVED | mend: exactly once | 3.1 |
| `test_gale.py::test_heave_to_with_sternway_lies_to_drifting_and_says_so` | 2026-10-10 | heaving to with sternway, she lies to | the ship file, through the game | it sets three knots astern by hand and never waits for the end; the frigate in 30 knots does heave to with "two knots of sternway, and drifts" | OBSERVED | mend: use that run | 0.9 |
| `test_hull.py::test_leeway_change_is_noted_at_most_once_a_minute` | 2026-09-25 | leeway is noted at most once a minute | the ship file, through the game | it never reads the interval, and passes with the minute taken out | OBSERVED | mend: read the ticks between the notes | 0.9 |
| `test_trim_order.py::test_the_points_other_words_are_taken` | 2026-10-16 | three wordings each name their own point of sailing | a stand-in runner that takes every order | any of the three points passes for any wording; with the points swapped it still passes | OBSERVED | mend: each wording against its own point | 2.5 |
| `test_orders_m4a.py::test_the_starter_file_names_a_source_for_every_order` | 2026-09-27, 2026-10-23 | each order in the starter file names its source | the starter file's text | with the source and reason struck from six of its seven parts it still passes | OBSERVED | mend: ask it of each part | under 0.1 |
| `test_hands.py::test_tack_ship_belays_the_topgallant_being_set_and_it_resumes_after` | 2026-09-26 | tacking belays the topgallant being set, and it resumes | a stand-in watch routine | with the game's own routine it fails: the stand-in never pipes the hands up | OBSERVED | mend: the real routine, and read what it says | 11.2 |
| `test_hands.py::test_the_runner_does_not_pipe_down_when_the_captain_called_all_hands` | 2026-09-26 | the runner does not pipe down hands called by order | a stand-in watch routine | with the game's own routine it passes, so the stand-in is not needed | OBSERVED | mend: drop the stand-in | 7.6 |
| `test_orders.py::test_make_all_sail_skips_what_the_ship_lacks_and_reports_what_fails` | 2026-09-25 | `make all sail` skips what she lacks | a stand-in runner that takes every order | on a real schooner the studdingsails it expects do not start | OBSERVED | mend: run it in play | 0.1 |
| `test_orders.py::test_the_phrasings_of_g17_on_a_ship` | 2026-10-09, 2026-11-10 | older wordings of several orders | a stand-in runner that takes every order | `man the pumps` is held in play by `test_damage_control.py` and `test_water.py`; the two colours rows run on the stand-in alone | INFERRED | strike the pumps' row, mend the colours' | 0.6 |
| `test_catalogue.py::test_backing_and_filling_keeps_her_place_and_leaves_her_lying_to` | 2026-09-26, 2026-10-10 | backing and filling keeps her place | the ship file, through the game | it is marked as expected to fail for one claim, which hides three others that hold | INFERRED | mend: part the one from the three | 3.4 |
| `test_crew_model.py::test_a_company_is_drawn_from_the_spanish_list_in_full` | 2026-11-20 | a company is drawn from the Spanish list in full | the seventy-four, given a Spanish company | five ship files are Spanish now | INFERRED | mend: use one of them | 1.1 |
| `test_catalogue.py::test_spare_sails_come_from_the_crew_section_when_the_ship_has_one` | 2026-09-26 | spare sails come from the crew section | the ship file, through the game | half of it tests a form no ship file uses | INFERRED | mend, of little weight | 1.4 |
| `test_lug.py::test_she_heaves_to_with_her_lugs_lowered` | 2026-10-16 | she heaves to with her lugs lowered | the ship file, through the game | its last line asks that a speed, sign removed, be zero or more; the rest is sound | OBSERVED | mend: that line | 1.9 |
| `test_sea.py::test_the_log_says_the_sea_when_its_words_change_and_the_rollup_says_it_by_the_hour` | 2026-09-29 | the log says the sea hourly | the ship file, through the game | one line compares a value with itself; the rest is sound | OBSERVED | mend: that line | 7.0 |
| `test_canvas.py::test_no_2_canvas_is_the_anchor_of_the_derivation` | 2026-09-26, 2026-09-30 | No. 2 canvas is the anchor of the ratings | the ship files | the cutter's and the brig's cases have no rows and check one constant | OBSERVED | mend: drop those two cases | 1.0 |
| `test_boat_hull.py::test_a_sea_above_her_weather_swamps_her_by_the_sea_states` | 2026-10-31 | a sea above her weather swamps a manned boat | two lists of words | it passes with the swamping taken out of the game. And in play no manned boat is ever swamped: a second fault of the game, below | OBSERVED | mend the game, then leave a real boat in a real sea here | under 0.1 |
| `test_anchor.py::test_a_dragging_anchor_is_an_urgent_line_and_holding_again_a_routine_one` | 2026-10-08 | a dragging anchor is urgent, and holding again is routine | the ship file, through the game | in its 900 seconds she never holds again, so its second half reads an empty list; the first comes at 1,600 seconds, and is routine | OBSERVED | mend: run it to 1,700 seconds and ask for one | 2.9 |
| `test_grammar_book.py::test_every_world_order_form_is_named_in_the_primer` | 2026-10-30 | every world order is named in the director's chapter | the primer's text | it looks for each form's first word in any chapter, and passes with the director's chapter gone | OBSERVED | mend: look in that chapter, for the whole form | under 0.1 |
| `test_known_truths.py::test_truth_7_185_the_generator_writes_every_file_and_every_port_gun_stands_on_its_port` | 2026-11-14 | the generator writes every ship's file, guns on their ports | the ship files | its generator half repeats `test_ship_particulars.py::test_generator_reproduces_the_committed_files` | INFERRED | mend: drop that half, keep the guns' half | 8.2 |
| `test_primer.py::test_every_form_in_the_forms_tables_is_taken` | 2026-10-01 | every form in the primer's tables is taken | a stand-in runner on a real ship and world | a refusal passes unless it is for an unknown verb or noun: 201 of the 904 pass by being refused, and nearly half of a sample pass with their last word made nonsense | OBSERVED | mend: say which forms are meant to be refused, and hold the rest to being taken. Keep it: nothing else reads the primer's tables | 2,211.3 |
| `test_primer.py::test_orders_block` | 2026-09-25 | the primer's examples are taken as printed | a stand-in runner on a real ship and world | put to the real game, 17 of 657 lines are refused; some may be the reader's setting, some look like faults of the primer (below) | OBSERVED | mend: the real runner. Keep it | 398.6 |

## D. The owner's choice

| Test | Written, last changed | What it claims | Runs against | Why it is here | How known | What I would do | Seconds |
|---|---|---|---|---|---|---|---|
| `test_sails.py::test_gaff_sail_on_a_run_wants_squaring_off` | 2026-09-25 | truth 13 at the level of forces | the force sums | it fails together with its truth | OBSERVED | the owner's choice: a quick alarm, or one test fewer | under 0.1 |
| `test_sails.py::test_dead_before_the_wind_is_slower_than_four_points_off` | 2026-09-25 | truth 5 at the level of forces | the force sums | it fails together with its truth | OBSERVED | as above | 0.3 |
| `test_sails.py::test_schooner_points_higher_than_the_frigate` | 2026-09-25 | truth 2 at the level of forces | the force sums | it passes a fault truth 2 catches | OBSERVED | as above; strike the more readily | 0.7 |
| `test_sails.py::test_frigate_beam_reach_in_15_knots_gives_kilonewtons_of_thrust` | 2026-09-26 | truth 4 at the level of forces | the force sums | it passes a fault truth 4 catches | OBSERVED | as above; strike the more readily | 0.3 |
| `test_canvas.py::test_a_ship_file_with_only_a_count_has_made_up_sails` | 2026-09-26 | a file giving only a count of sails has them made up | a file made for the test | no ship file gives a count alone | OBSERVED | strike only with that branch of the code | 0.7 |
| `test_hull.py::test_all_four_ships_run_under_bare_poles` | 2026-09-30 | the ships run under bare poles | the ship file, through the game | it passes with no windage; `test_sea.py::test_windage_under_bare_poles` catches that | OBSERVED | the owner's choice | 1.5 |
| `test_bill_marines_and_flag.py::test_no_file_carries_either_key_and_each_pickles_as_before` | 2026-11-10, 2026-11-12 | package 29b's keys change nothing for a ship without them | the ship files | a guard for the day it was built | INFERRED | less sure; the owner's choice | 2.9 |
| `test_lateen_whole.py::test_the_rules_captains_lateen_keys_are_in_no_committed_book` | 2026-11-20 | keys in no committed book | the books | a guard for the day it was built | INFERRED | less sure; the owner's choice | under 0.1 |
| `test_probes_90.py::test_every_descriptions_words_rank_as_they_do_without_package_90s_words` | 2026-11-19 | the words rank as they did without package 90's | the word lists | a guard for the package while it is open | INFERRED | less sure; look again when package 90 closes | under 0.1 |
| `test_primer.py::test_instant_runner_applies_end_states` | 2026-09-25 | the file's own stand-in sets the sail it is told to | the stand-in itself | it tests the test's helper, not the game | INFERRED | goes with the stand-in, if `test_orders_block` is mended | 1.9 |
| `test_primer.py::test_a_rejected_line_that_parses_fails_the_test` | 2026-09-25 | a line marked refused that is taken fails | the file's own helper | as the row above | INFERRED | keep while the helper stands | 3.1 |

**Two whole kinds are the owner's choice too.** They cost seconds, and each protects something other than play:
- **"Her notes carry no figure a rule computes"** (nine tests, one a ship): holds how the comments in the ships' files are written.
- **"She pickles as before"** (about eight): holds the shape of a saved ship, against saves no longer opening.

## E. Go once the xebec is in

| Test | Written, last changed | What it claims | Runs against | Why it is here | How known | What I would do | Seconds |
|---|---|---|---|---|---|---|---|
| `test_probes_90.py::test_the_five_modules_follow_the_four_and_each_stub_writes_nothing` | 2026-11-19, 2026-12-10 | five modules' placeholders write nothing | package 90's placeholders | no placeholder is left once the xebec is in | INFERRED | strike once she is on the trunk | 0.2 |
| `test_probes_90.py::test_the_lateens_cut_filled_by_the_tartanes_builder_has_no_build_and_no_modules_row` | 2026-11-20 | one placeholder has no build | package 90's placeholders | as the row above | INFERRED | strike once she is on the trunk | 0.1 |
| `test_rig_classing.py::test_no_file_of_the_eight_carries_a_new_key_a_lateen_yard_or_a_yard_under_the_bowsprit` | 2026-10-28, 2026-10-30 | no file of the eight carries a new key | the ship files | a guard for one stage of package 90, long past | INFERRED | strike | 4.4 |

## Correct, and cheaper

My 82 files take 11,604 seconds a run, of about 90,700 for the whole suite. These are the ways I found to make them cheaper with nothing lost:

| What | Seconds now | After | How known |
|---|---|---|---|
| **1. The data files parsed once a process,** each reader given its own copy | see below | see below | OBSERVED on samples |
| **2. The boat's and the tow's truths** sailed once and not twice (the wrappers in B) | 272 more than needed | 0 | OBSERVED for one, read for the rest |
| **3. `test_the_boat_cut_adrift_is_lost_until_the_yard_replaces_her`** lies at anchor 48 hours to see the yard send a boat. With the yard's time set to two hours in the test, and the words "48 hours" read where they are said, it holds the same thing | 124 | about 10 | OBSERVED: she is still lost a minute before, and has her boat a minute after |

**1. Each world on a chart parses all 127 files of `data/ports/` again** (`Ports._load`, `freesail/world/ports.py`): 0.72 of the 0.81 seconds the primer's ship and world take. The ship's own file is another 0.13. It is so in play as well: every new game on a chart waits for it.

*The port files alone parsed once. The same tests passed both ways:*

| Tests | As it is | Parsed once |
|---|---|---|
| 30 of the primer's forms | 59 s | 21 s |
| `test_longitude.py` | 51 s | 25 s |
| `test_regatta.py` | 32 s | 26 s |

*The share of a run spent parsing data files of every kind:*

| Tests | Share |
|---|---|
| The playtests' refusals in `test_orders.py`, on a chart | 79% |
| The boats' names in `test_boat_towed.py`, on a chart | 68% |
| `test_ground.py`, on a chart, sailing for hours | 30% |
| `test_hands.py`'s compatibility cases, no chart | 27% |
| `test_ship_particulars.py`, no chart | 24% |
| `test_studding.py`, no chart | 15% |
| `test_lateen_whole.py`'s casts and heave-to, no chart | 7 to 11% |

- **The primer's file is where it tells most:** 2,723 seconds, nearly all of it 902 forms and 161 blocks that each make a world. By the sample above it would take about a third.
- **Not measured:** the whole suite, and the long truths, where the sailing itself is most of the time.
- **What to mind:** a port and a ship are changed in play, so what is kept must be the file's text as parsed, never the port or the ship; and a file edited between two worlds must be read again.

## Two faults of the game found on the way

1. **Hands aloft tire at the deck's rate:** carried fault 219, already with the lead.
2. **A manned boat is never swamped.** `tick_boat` (`freesail/world/boats.py`) asks the sea of the hull the player is in, and a boat's hull has none (`world.sea` is None there).
   - The frigate's launch lay two hours in a heavy sea with 30 knots of wind, and the cutter's boat two hours in a short sea with 22. Neither was lost, and in 7,200 checks each the sea was never read.
   - By the game's own table both should have been swamped at the first minute.
   - The mend looks small: ask the ship's sea. But it makes play harder for anyone away in a boat, so it wants the owner's word on how much warning is given first.

## The primer's examples

Seventeen of 657 lines marked as taken are refused by the real game. In the six I looked at, the words are understood and the moment is wrong: `strike the topmast` with her topgallant masts still up; `bend the jib` and `bend a new mizzen royal`, both bent already; `bend the storm trysail`, `bend the storm jib` and `bend the taille-vent`, each with another sail in its place. They are poor examples and not faults of the game. The other eleven have not been looked at.

## Looked at, and to keep

`test_boat_towed.py` (the towing refusals), `test_lateen_whole.py` at 5045, `test_bowsprit_yards.py` at 661, `test_driver.py` at 929, `test_hull_form.py` at 1007, and the heave-to guard. Nothing was found in `test_ground.py`, `test_tackle_orders.py`, `test_log_lines.py`, `test_lying_to.py`, `test_damage_control.py`, `test_water.py`, `test_staying.py`, `test_ship_particulars.py`, `test_crew_orders.py` and `test_complete.py`.

## The 82 files read

`orders`, `orders_m4a`, `trim_order`, `complete`, `crew_orders`, `grammar_book`, `found_on_the_way_85`, `rig_words`, `words_and_waits`, `anchor_words`, `sail_by_name`, `heave_to_guard`, `tack_reading`, `tackle_orders`, `primer`, `log_lines`, `far_last_list`, `mends_75`, `evolutions`, `catalogue`, `hands`, `crew_model`, `routine`, `held_work`, `canvas`, `staying`, `handling_133`, `gale`, `lying_to`, `lying_to_canvas`, `pole_mast`, `studding`, `driver`, `strain`, `damage_control`, `bill_by_fit`, `hull`, `hull_brig`, `hull_cutter`, `hull_form`, `hull_frigate`, `hull_lugger`, `hull_schooner`, `hull_smack`, `profile`, `profiles`, `probes_90`, `sails`, `sea`, `rig_classing`, `rig_geometry`, `lateen`, `lateen_whole`, `lug`, `settee`, `schooner_mast`, `bowsprit_yards`, `yard_level`, `helm_kind`, `lee_ports`, `three_decks`, `subtypes`, `peak_coeff`, `ship_loader`, `ship_particulars`, `ships_hierarchy`, `bill_marines_and_flag`, `bellerophon`, `bilander`, `concepcion`, `diana`, `indefatigable`, `neufchatel`, `polacre`, `tartane`, `anchor`, `ground`, `boat_hull`, `boat_towed`, `boat_drawing`, `tow`, `water`
