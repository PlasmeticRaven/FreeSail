"""The suite in two tiers, and the days built once a run (package 32c).

**Two tiers.** The slow tier is the tests that sail a day or replay one, and every other
test that took `SLOW_THRESHOLD_S` or more (setup, call and teardown) on the build machine
(`--durations=0`; docs/dev/TuningNotes.md, package 32c, has the measurements). The
`slow` mark is applied here and never in a test file, by two rules:

- the fixtures a test uses (`item.fixturenames`): a test that reads one of `DAY_FIXTURES`,
  the module-scoped fixtures that sail a day, a passage, a gale or a sweep of headings
  and took the threshold or more to build;
- its node id: the other tests over the threshold, named in `SLOW_TESTS`.

`pytest` alone runs the fast tier and ends with a line saying how many slow tests it left
out; `pytest --slow` runs everything; `pytest -m slow` the slow tier alone. Tests chosen
on the command line by node id (`file.py::test_name`) or by `-k` run whatever their tier.

**The days built once.** A module-scoped fixture is built once in each worker that runs a
test using it, and xdist's default distribution spreads a module's tests across the
workers, so `-n 4` could sail the same day four times. Every test that uses a
module-scoped fixture of its own module is put in an `xdist_group` named for the fixture
(tests sharing any such fixture share one group), and `--dist loadgroup` (in
`pyproject.toml`'s `addopts`) sends each group whole to one worker: each fixture is built
once a run and every other test still spreads, one at a time.

A name in these lists that no test bears any more, a test renamed or gone, is caught
twice over: by `tests/test_conftest_lists.py`, which reads each against its file, and at
the collection itself, which fails with the entry named when an entry names no test
collected from a file it did collect, a parameter's id and a day's fixture that no test
reads among them (package 128, step 3). A new long test is not caught by the node ids:
re-measure with `python -m pytest -n 4 --slow --durations=0` and bring `SLOW_TESTS` up to
date when the fast tier grows slow.

**The shards and the order** (package 128, step 2). The groups are made first, and a
shard (`FREESAIL_SHARD=i/n`, the cloud's runs) takes whole groups: the units (a group, or
a test in none) are dealt by their measured seconds (`TIMINGS_PATH`, keyed by
`timing_key`, which no version of pytest spells differently), the dearest first, each onto
the shard with the least so far. Under xdist each worker is handed the dearest units
first. The table is written from a run's junit files by `tools/test_census.py timings`.

**Other marks by rule**: `every_hull` on the tests that run over every hull
(`EVERY_HULL_TESTS`; a ship's builder runs `pytest --slow -m every_hull`) and
`every_scenario` on those over every scenario (`EVERY_SCENARIO_TESTS`). And before each
test the process-wide state the game grows is put back (the fixtures at the end).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

SLOW_THRESHOLD_S = 5.0  # judgement: the fast tier in a few minutes on four loaded cores

# Module-scoped fixtures by the file that defines them: each took over the threshold to
# build, and is charged to whichever of its tests happens to run first, so every test
# that reads one is slow whatever its own time.
DAY_FIXTURES: dict[str, frozenset[str]] = {
    # package 98, step 1: the browser probe's plans, each a game served and played in Chromium
    "test_browser_probe.py": frozenset({"probe_browser"}),
    # carried fault 329: two ships crewed, one of them commanded to the save's end (13 s)
    # and the owner's case, played on for an hour after his own ship was lost (41 s)
    "test_ship_lost_in_the_replay.py": frozenset(
        {"lived_on", "lost_her_and_went_on", "came_home", "visited_her", "watched_and_went"}
    ),
    # carried fault 302: two ships crewed and a model gone for good from one (20 s), and the save
    # loaded to several moments
    "test_leaving_for_good_holds.py": frozenset({"left_for_good"}),
    # package 135, step 1: the WebGL view's page on a game served (Chromium and the game, 7 s),
    # and the view's payload over the encounter and the Channel observed (11 to 14 s each)
    "test_ship_gl.py": frozenset({"gl_game"}),
    # package 135, step 3: the same page for the frame's tests (its own, by the same file's code)
    "test_ship_gl_frame.py": frozenset({"gl_game"}),
    # package 135, step 4: the same page for the rounds' and night signals' tests
    "test_ship_gl_rounds.py": frozenset({"gl_game"}),
    # package 135, step 5: the same page for the flags' check and the cloth's switch
    "test_ship_gl_cloth.py": frozenset({"gl_game"}),
    # package 135, step 6: the encounter served, its sails in sight drawn by the page
    "test_ship_gl_ships.py": frozenset({"gl_game"}),
    # package 135, fault 256: the same page, slowed, held to the present
    "test_page_present.py": frozenset({"gl_game"}),
    # package 135, fault 253: the same page for her boat veered astern
    "test_ship_gl_boat.py": frozenset({"gl_game"}),
    # package 135, the credits: the harbour served on Falmouth's world and opened in Chromium
    # (6 s to build), its tab's two tests on it
    "test_page_credits.py": frozenset({"charted"}),
    "test_view_payload.py": frozenset({"sphere", "observer"}),
    "test_known_truths.py": frozenset(
        {
            "frigate_polar",
            "schooner_polar",
            "frigate_sweep",
            "schooner_sweep",
            "frigate_plain_sail",
            "frigate_yards_alike_sweep",
            "frigate_head_yards_sharper_sweep",
            "frigate_bowlines_sweep",
            "frigate_catharpins_sweep",
            "frigate_lying_a_try",
            "frigate_rising_gale",
            "gate_day",
            "gate_system_day",
            "gate_5a_day",
            "gate_5b_passage",
            "gate_5b_schooner",  # package 37e: the schooner's passage, read by two tests
            "gate_5c_merchant",  # package 36: the merchant passage, 36 hours
            "gate_5c_cruise",  # package 36: the naval cruise, 48 hours
            "gate_6a_intent",  # package 40: the schooner on an intent alone, 36 hours
            "gate_6a_fake_captain",  # package 40: the merchant passage under the fake captain
            "directed_day",  # package 50: a day with the fake director, truths 7b-90 to 94
            "voiced_watch",  # package 52: two hours of the director's voice, truths 7b-95 to 97
            "needs_days",  # package 54: three days of the player's needs, truths 7b-103 and 104
            "gerrans_seine",  # package 56: the smack's seine shot and hauled, truths 105, 106
        }
    ),
    "test_captain_trials.py": frozenset(  # package 40c: the captain's trials, 16 hours each
        {"station_stranger", "station_gale", "station_lee_shore", "trade_stranger", "trade_thick"}
    ),
    "test_via.py": frozenset({"frigate_via"}),  # package 45: the frigate to Finisterre, days
    "test_ships_hierarchy.py": frozenset(
        {
            "frigate_sweep",
            "schooner_sweep",
            "cutter_sweep",
            "brig_sweep",
            "frigate_polar",
            "cutter_polar",
            "brig_polar",
            # package 43b: the lugger and the smack beside them
            "lugger_sweep",
            "smack_sweep",
            "lugger_polar",
            "smack_polar",
        }
    ),
    "test_checkpoint.py": frozenset({"saved"}),
    "test_routine.py": frozenset({"a_day"}),
    "test_staying.py": frozenset({"frigate_by_the_wind"}),
    "test_studding.py": frozenset({"brought_up"}),
    "test_business.py": frozenset({"busy"}),  # package 43b: a region peopled, 8 to 11 s loaded
    "test_regatta.py": frozenset({"first_course_runs"}),  # package 44: truth 90, two passages
    # package 144: the planted fake's two hours and a half (50 s loaded), and the beat's four
    # and a half (42 s), each with the rules-based captain's or the report beside it
    "test_trials_144.py": frozenset({"planted", "planted_report", "beat"}),
    # package 103a: the range's audit on the whole tree (41 s for the sampled sweep's four
    # whole worlds by the pure-Python YAML loader, 20 s by libyaml's)
    "test_range_audit.py": frozenset({"tree", "sampled"}),
    # package 138: truth 7-900's two hours of the first action with three stations, played
    # and loaded (48 s on four loaded cores)
    "test_replies_placed.py": frozenset({"gate"}),
}

# The other tests at or over the threshold: the mean of two whole-suite runs at `-n 4`
# on the build machine with three other suites running beside them (2026-10-01).
SLOW_TESTS: frozenset[str] = frozenset(
    {
        # carried fault 404: a convoy sailed in to the Start after her commodore, and a merchantman
        # of it crewed near the player (12 to 25 s each on four loaded cores)
        "test_company_left_asleep.py::test_fault_404_a_convoy_comes_in_after_her_commodore_and"
        "_none_sails_past",
        "test_company_left_asleep.py::test_fault_404_awake_she_makes_her_own_way_or_her_holder"
        "_is_told",
        "test_company_left_asleep.py::test_fault_404_held_and_asleep_she_lies_to_and_sails_on"
        "_when_she_is_her_captains_again",
        # package 138, carried faults 252 and 281: truth 7-998's games loaded two and three times
        # over, and an observer's world (7 to 27 s each); the others of the file are fast
        *(
            f"test_ship_not_there.py::test_truth_7_998_{t}[{form}]"
            for t in (
                "an_observers_view_goes_on_where_the_ship_followed_is_not_there",
                "a_number_handed_on_twice_puts_no_ship_in_anothers_place",
                "a_ship_with_a_missing_ships_number_is_played_on",
            )
            for form in ("this build's", "another's")
        ),
        *(
            "test_ship_not_there.py::test_truth_7_998_a_final_no_at_the_question_is_held_to_"
            f"whoever_is_followed[{ship}]"
            for ship in ("the launch", "the X")
        ),
        "test_ship_not_there.py::test_truth_7_998_a_no_kept_on_the_game_is_kept_where_the_replay_"
        "has_the_ship",
        "test_ship_not_there.py::test_the_games_first_ship_is_herself_whatever_a_build_calls_her",
        "test_ship_not_there.py::test_truth_7_998_a_seat_left_empty_is_said_by_her_name_where_the_"
        "save_has_it",
        *(
            "test_ship_not_there.py::test_truth_7_998_the_next_at_an_emptied_seat_is_not_given_the_"
            f"last_ones_journal[{w}]"
            for w in ("held", "had left for good")
        ),
        "test_ship_not_there.py::test_a_second_man_of_the_name_at_an_emptied_seat_keeps_his_journal",
        *(
            "test_ship_not_there.py::test_truth_7_998_a_right_seat_is_kept_by_an_older_save_that_"
            f"knows_her_name[{w}]"
            for w in ("followed once", "never followed")
        ),
        *(
            "test_ship_not_there.py::test_a_seat_is_held_to_the_tick_before_she_went_and_not_at_"
            f"it[{w}]"
            for w in ("the tick before", "the tick itself", "the tick itself, an older save")
        ),
        *(
            f"test_ship_not_there.py::test_truth_7_998_{t}[{w}]"
            for t in (
                "a_number_handed_on_twice_and_its_ship_gone_before_the_save",
                "an_officer_of_a_ship_gone_before_the_save_is_put_aboard_no_other",
            )
            for w in ("written down", "as before")
        ),
        *(
            "test_ship_not_there.py::test_truth_7_998_a_seat_that_was_rightly_held_at_that_tick_is_"
            f"not_emptied[{to}]"
            for to in (150, 200, 260)
        ),
        *(
            "test_ship_not_there.py::test_truth_7_998_where_no_name_tells_a_seat_is_left_empty_"
            f"and_said[{to}]"
            for to in ("the end", "a tick before")
        ),
        *(
            "test_ship_not_there.py::test_two_ships_of_one_name_and_the_one_with_an_officer_"
            f"gone[{w}-{written}]"
            for w in ("both there", "the other made later")
            for written in ("written down", "as before")
        ),
        # package 138, carried fault 162: truth 7-998's deaths, each a program of its own that
        # plays and saves twice (8 to 13 s each); the disk that fills stays in the fast tier
        *(
            "test_save_in_place.py::test_truth_7_998_a_save_cut_short_by_the_servers_death_"
            f"leaves_the_old_one_whole[{w}]"
            for w in ("in the save", "in the checkpoint", "before the first is put in place")
        ),
        "test_save_in_place.py::test_truth_7_998_a_death_between_the_two_files_loses_nothing_"
        "of_the_new_save",
        "test_save_in_place.py::test_truth_7_998_a_new_names_save_is_in_before_its_checkpoint_"
        "is_begun[in the writing]",
        "test_save_in_place.py::test_truth_7_998_a_new_names_save_is_in_before_its_checkpoint_"
        "is_begun[in the taking]",
        # package 138, truth 7-997 z: a forenoon of two officers, by four roads and in play
        *(
            "test_replies_placed.py::test_truth_7_997_z_a_station_seated_again_is_its_new_mans"
            f"[{when}]"
            for when in ("before he is seated", "after")
        ),
        "test_replies_placed.py::test_truth_7_997_z_a_game_the_trunk_saved_is_mended_too",
        *(
            "test_replies_placed.py::test_truth_7_997_z_a_station_the_trunk_handed_on_and_held_at_"
            f"the_save_is_mended[{word}]"
            for word in ("a word for him", "no word for him")
        ),
        "test_replies_placed.py::test_truth_7_997_z_an_officers_own_note_is_the_last_one_left",
        "test_replies_placed.py::test_truth_7_997_z_a_station_handed_on_and_empty_at_the_save_is_"
        "as_it_was_left",
        "test_replies_placed.py::test_truth_7_997_z_a_note_from_before_it_was_kept_is_handed_on_"
        "from_the_leaving",
        # package 138, carried fault 226: the greatest of the kept saves
        "test_older_checkpoints.py::test_every_kept_save_answers_the_page_and_sails_a_minute"
        "[m5c-b-harpy-tick602100]",
        *(
            "test_older_checkpoints.py::test_an_older_game_goes_on_with_a_second_ship_crewed_in_it"
            f"[{name}]"
            for name in (
                "m5c-b-harpy-tick602100",
                "m5c-c-37d-officer-tick5400",
                "m5c-cutter-tick34091",
            )
        ),
        "test_station_saves.py::test_truth_7_998_a_save_a_second_short_says_so_at_the_save_and_at_"
        "the_load",
        # package 138, truth 7-998: an older build's game loaded, stopped, and replayed (20 s)
        "test_stopped_saves.py::test_truth_7_998_an_older_builds_game_that_stops_keeps_its_older_"
        "pair",
        # package 138, truth 7-998: an hour and a half of two ships, played and replayed; and a
        # station taken again after a load
        *(
            "test_station_saves.py::test_truth_7_998_a_station_that_stands_down_in_its_own_turn_"
            f"leaves_the_game_played[{a}-{f}]"
            for a in ("the frigate", "the brig")
            for f in ("the frigate", "the brig")
        ),
        *(
            "test_station_saves.py::test_truth_7_998_a_save_in_a_second_keeps_its_checkpoint_where_"
            f"it_has_no_other_road[the brig-{saver}]"
            for saver in ("by a door", "at once")
        ),
        *(
            "test_station_saves.py::test_truth_7_998_a_station_stood_down_and_loaded_is_taken_"
            f"again[{how}]"
            for how in ("in its own turn", "by a door, between two ticks")
        ),
        # nudge 555: a station seated later, saved and loaded by all three roads (8 to 20 s each)
        "test_seated_later.py::test_a_seat_made_later_holds_nothing_before_it_in_play_or_at_a_load",
        "test_seated_later.py::test_what_was_said_before_the_director_sat_is_none_of_its_own_at_a_load",
        "test_seated_later.py::test_another_captains_hail_before_the_director_sat_is_none_of_its_own_at_a_load",
        "test_seated_later.py::test_a_hail_made_with_the_director_seated_is_told_it_at_a_load_as_in_play",
        "test_seated_later.py::test_a_man_sent_aboard_another_ship_before_he_is_seated_carries_no_seat_with_him",
        "test_seated_later.py::test_a_visitor_who_has_stood_down_leaves_his_ship_to_her_book_by_every_road_of_a_load",
        # package 90, the hails (carried fault 346): a game played and replayed by both roads, a
        # pair of ships put on the sea twice over, and nine minutes of three crewed ships
        "test_hails.py::test_a_hail_of_doubt_to_a_ship_nobody_holds_is_told_as_any_other",
        "test_hails.py::test_a_standing_order_at_a_hail_hears_none_between_two_other_ships",
        "test_hails.py::test_a_captain_the_game_holds_is_spoken_for_from_where_he_stands",
        "test_hails.py::test_a_visiting_captain_is_his_holders_in_every_boat_he_goes_in",
        "test_hails.py::test_the_hail_the_word_and_the_answer_are_the_same_by_every_road_of_a_load",
        "test_hails.py::test_two_rules_captains_out_of_sight_wake_a_director_that_stands_by_for_hails",
        # carried fault 300: two ships crewed, saved as a model leaves one of them and replayed by
        # both roads (6.5 to 13 s each on four loaded cores). One of the sixteen is left to the fast
        # tier, over the threshold as it is, or nothing there would hold the mend: the consort's
        # model leaving for good between two seconds
        *(
            "test_consort_leaving_saved.py::test_truth_7_998_the_save_made_at_a_leaving_has_it_"
            f"whichever_ship_was_left[{who}-{way}-{how}-{followed}]"
            for who in ("a model aboard us", "a model aboard the X")
            for way in ("opt_out", "stand_down")
            for how in ("between two seconds", "by its own reply, inside one")
            for followed in ("the ship", "X")
            if (who, way, how, followed)
            != ("a model aboard the X", "opt_out", "between two seconds", "the ship")
        ),
        # carried fault 185 (the lead's nudge 309): the frigate coming to an anchor in 30 kn till
        # she drags (five seconds, built once a worker) and given each order the game names; a
        # save with such an order in hand, loaded and replayed; truth 7-1023, two hours at anchor
        # four ways (24 and 15 s); and nudge 322's, got under way from there, dragging (up to
        # twelve seconds a ship) and in 12 kn not dragging (5 and 6 s), 2026-12-22
        *(
            "test_anchor.py::test_what_a_dragging_ship_is_told_to_do_is_begun_at_once"
            f"[frigate-36-{order}]"
            for order in ("veer cable", "back the anchor", "let go the small bower")
        ),
        "test_anchor.py::test_a_dragging_ship_that_gets_under_way_lets_no_anchor_go_after",
        # carried fault 196: the frigate come to in 40 kn, her cable veered three ways (10 s)
        "test_anchor.py::test_cable_veered_while_her_coming_to_runs_it_out_is_reckoned_from_what_she"
        "_is_given",
        *(
            "test_anchor.py::test_a_ship_that_does_not_drag_is_not_kept_the_orders_of_one_that_does"
            f"[{name}]"
            for name in ("frigate-36", "lugger")
        ),
        # the lead's nudge 335: the frigate in 26 kn of gusts, her anchor held five minutes (9 s)
        "test_anchor.py::test_an_order_she_was_told_to_give_is_begun_at_once_until_she_is_told_that"
        "_it_holds_again",
        "test_anchor.py::test_a_save_with_such_an_order_in_hand_loads_and_finishes_the_same",
        "test_anchor.py::test_truth_7_1023_a_dragging_ship_is_helped_by_what_she_is_told_to_do",
        # package 135, step 9: the lugger at anchor in the stream at Roscoff (23 s, her world's
        # making the most of it)
        "test_coast_in_sight.py::test_at_anchor_in_a_stream_she_goes_nowhere_while_it_runs_by_her",
        # package 135, step 9 (nudge 334): every ship's file drawn as another ship's and as her
        # own, figure by figure (8 s; four of them in the fast tier beside it)
        "test_ships_in_sight.py::"
        "test_a_ship_is_drawn_from_what_is_served_of_her_as_from_her_whole_file[every]",
        # package 135, step 9 (nudge 334): one game sailed twice, watched and not (14 s, two
        # worlds of crewed ships made)
        "test_window_and_never_a_hand.py::"
        "test_a_game_watched_throughout_is_the_game_nobody_looks_at[encounter]",
        # package 135, step 9 (carried fault 205): a crewed ship's part of a tick raises (10 s,
        # her world's making the most of it)
        "test_clock_fault.py::test_a_tick_that_raises_in_another_ships_part_holds_the_whole_game",
        # carried fault 264: an encounter begun twice and replayed twice (12 s)
        *(
            "test_set_from_outside.py::test_truth_7_998_the_crewed_budget_a_driver_set_is_in_the_save"
            f"[{flag}]"
            for flag in ("--crewed-cap-1", "--crewed-range-2")
        ),
        *(
            "test_set_from_outside.py::test_truth_7_998_a_ship_the_harbour_opened_before_her_seat_"
            f"was_taken[{asks}]"
            for asks in ("reserves", "asks the rule", "opens the door")
        ),
        "test_set_from_outside.py::test_truth_7_998_an_older_game_taken_up_from_its_checkpoint_"
        "keeps_its_budget",
        # carried fault 329: a game of two ships played, and replayed with one of them lost (5 to
        # 33 s each under load); the captain's own leaving for good, by the transcripts, is left to
        # the fast tier
        *(
            f"test_ship_lost_in_the_replay.py::test_truth_7_998_{t}[{road}]"
            for t in (
                "a_save_that_says_he_never_left_his_ship_governs_as_well",
                "an_observer_who_followed_a_ship_was_never_aboard_her",
                "a_ship_he_followed_by_choice_is_his_view_and_not_his_place",
                "he_is_held_to_the_save_in_a_ship_he_already_followed",
                "at_the_very_second_of_the_parting_he_is_where_the_save_has_him",
                "one_who_was_lost_in_play_too_and_later_is_said_with_when",
                "one_who_was_lost_in_play_as_in_the_replay_is_not_spoken_of",
                "what_the_player_ordered_aboard_her_is_not_done_aboard_his_own",
                "the_ship_the_player_is_in_is_no_ship_to_go_on_without",
                "the_players_own_ship_lost_in_the_replay_stops_the_load",
                "the_players_own_ship_lost_in_play_as_well_loads_as_it_did",
            )
            for road in ("transcript", "acts")
        ),
        *(
            f"test_ship_lost_in_the_replay.py::test_truth_7_998_{t}"
            for t in (
                "the_players_own_ship_lost_at_another_time_in_play_is_told_by_the_save[transcript]",
                "the_players_own_ship_lost_at_another_time_in_play_is_told_by_the_save[acts]",
                "what_was_done_aboard_her_before_she_was_lost_is_done_again_by_the_next_save",
                "no_moment_is_offered_that_the_load_would_stop_at_too",
                "the_consoles_own_replay_and_the_terminals_stop_so_too",
                "a_ship_lost_with_anothers_number_is_not_said_to_be_her[transcript]",
                "a_ship_lost_with_anothers_number_is_not_said_to_be_her[acts]",
                "the_next_save_goes_by_the_acts_says_what_it_carries_and_is_the_same_game",
                "orders_an_earlier_load_left_out_are_not_counted_again",
                "a_moment_just_after_his_own_ship_is_lost_is_no_moment_to_play_from",
                "a_consort_just_lost_is_said_to_be",
                "seated_as_an_officer_his_going_aboard_is_written_down_too",
                "with_no_station_left_in_it_the_next_save_goes_by_the_acts_too[this build's]",
                "with_no_station_left_in_it_the_next_save_goes_by_the_acts_too[played in part "
                "under another]",
            )
        ),
        # carried faults 433 and 439 in one opening: a captain put aboard another ship, his game
        # saved and opened three times (10 to 20 s); and one sailed on for a day (7 minutes)
        *(
            f"test_captain_away_at_load.py::test_truth_7_1129_an_older_games_marks_are_plays[{s}]"
            for s in (
                "away",
                "away_and_paused",
                "again_and_then_away",
                "again_aboard_us",
                "prizes_captain_away",
                "home_and_again",
            )
        ),
        "test_captain_away_at_load.py::test_truth_7_1129_one_at_home_with_his_deck_is_not_touched",
        *(
            "test_captain_away_at_load.py::test_truth_7_1129_a_prizes_old_captain_our_prisoner_does_"
            f"not_hold_her[{s}]"
            for s in ("nobody commanded her", "he stood in")
        ),
        "test_captain_away_at_load.py::test_truth_7_1129_she_is_sailed_a_day_and_is_not_on_the_"
        "shore",
        # carried fault 434's should: two games from one save, and each opened twice (9 s)
        "test_checkpoint_of_a_ship.py::test_truth_7_1130_nor_one_of_a_game_alike_but_for_the_"
        "consort[ours followed-no digest of the save]",
        "test_checkpoint_of_a_ship.py::test_truth_7_1130_nor_one_of_a_game_alike_but_for_the_"
        "consort[ours followed-with its digest]",
        "test_checkpoint_of_a_ship.py::test_truth_7_1130_nor_one_of_a_game_alike_but_for_the_"
        "consort[the consort followed-no digest of the save]",
        "test_checkpoint_of_a_ship.py::test_truth_7_1130_nor_one_of_a_game_alike_but_for_the_"
        "consort[the consort followed-with its digest]",
        # carried fault 438: a peopled sea begun, saved and sailed on; a boat ashore and home again
        # (24, 11, 16 and 8 s)
        "test_gained_since_october.py::test_truth_7_1132_the_business_knows_the_region_it_was_begun_"
        "in[in her region]",
        "test_gained_since_october.py::test_truth_7_1132_the_business_knows_the_region_it_was_begun_"
        "in[come to another since]",
        "test_gained_since_october.py::test_truth_7_1132_a_boat_away_is_her_ships_still",
        "test_gained_since_october.py::test_truth_7_1132_a_game_of_today_is_given_nothing",
        # carried fault 437: a quarter of an hour of a consort asleep and signalled, and its replay
        # (14 s)
        "test_signal_to_a_sleeper.py::test_truth_7_1131_a_sleeping_consort_is_signalled_and_the_"
        "clock_goes_on",
        # carried fault 433: twenty-five minutes in port, and the game loaded by both roads (17 s)
        "test_captain_not_told.py::test_truth_7_1129_a_captain_seated_again_in_an_older_game_keeps_"
        "his_purse",
        *(
            f"test_captain_not_told.py::test_truth_7_1129_nobody_trades_with_the_purse_of_one_seated_"
            f"again[seated {s}]"
            for s in ("by this build", "before package 152")
        ),
        # carried fault 425: a day at sea beside a ship an older build left uncommanded (5 minutes),
        # and saves of a captain's four ways of leaving her (11 s)
        *(
            f"test_nobody_commanding.py::test_truth_7_1128_{t}"
            for t in (
                "a_ship_an_older_build_left_uncommanded_is_commanded_again",
                "she_goes_on_her_way_and_is_not_on_the_shore_in_a_day",
                "this_build_leaves_no_ship_so",
            )
        ),
        "test_ship_lost_in_the_replay.py::test_truth_7_1127_a_log_that_was_never_marked_is_not_said_"
        "to_have_been_the_plays",
        "test_ship_lost_in_the_replay.py::test_truth_7_998_her_captains_leaving_for_good_after_she_"
        "was_lost_is_held_to[acts]",
        *(
            "test_leaving_for_good_holds.py::test_truth_7_998_nor_where_it_was_seated_again_or_"
            f"relieved_another[ours-{road}]"
            for road in ("transcript", "acts")
        ),
        # carried fault 302: two ships crewed, the game stopped as a model leaves one of them, and
        # replayed by both roads (9 to 28 s each under load)
        *(
            "test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_"
            f"that_breaks_has_left[{who}-{way}]"
            for who in ("a model aboard us", "a model aboard the X")
            for way in (
                "for good",
                "by the token",
                "a stand-down with a note",
                "a stand-down and no note",
            )
        ),
        *(
            "test_leaving_in_a_broken_second.py::test_truth_7_998_no_models_leaving_is_lost_by_the_"
            f"failure_of_anothers[{fails}]"
            for fails in ("a model aboard us", "a model aboard the X")
        ),
        *(
            "test_leaving_in_a_broken_second.py::test_truth_7_998_the_leavings_own_save_is_of_the_"
            f"last_whole_second_and_has_it[{who}]"
            for who in ("a model aboard us", "a model aboard the X")
        ),
        "test_leaving_in_a_broken_second.py::test_truth_7_998_one_carried_to_another_ship_who_then_"
        "stands_down_has_left",
        # carried fault 249: a boat's whole errand sailed twice, the second time to the second
        # that breaks (12 to 42 s)
        *(
            "test_clock_fault.py::test_a_station_moved_in_the_broken_second_leaves_from_where_it_"
            f"was[{who}]"
            for who in (
                "our officer goes across",
                "our officer comes home",
                "the launch is hoisted in",
                "a nobody's journal goes across",
                "her captain's ship is lost",
            )
        ),
        *(
            "test_clock_fault.py::test_the_player_moved_in_the_broken_second_is_shown_where_he_was"
            f"[{who}]"
            for who in ("seated", "the captain")
        ),
        # carried fault 249: a brig crewed, done with in the broken second, saved and loaded
        *(
            "test_clock_fault.py::test_a_ship_done_with_in_the_broken_second_is_in_the_save_as_"
            f"before_it[{who}]"
            for who in (
                "nobody held aboard",
                "her captain",
                "her captain, stood down",
                "our officer aboard her",
                "her people aboard us",
            )
        ),
        # an action of seven minutes twice over, a copy of the game broken and saved at each of
        # some thirty of its seconds (14 s beside four other runs)
        "test_clock_fault.py::"
        "test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it",
        # the captive's scenario as shipped, begun and run to her striking (11 s)
        "test_clock_fault.py::"
        "test_a_station_let_go_a_deck_passed_and_a_directors_sample_are_on_the_list"
        "[her ship strikes]",
        # carried fault 127: every phrase of the vocabulary that is no verb of `orders.sails`,
        # given in two seas alike but for the ships' names (42 s)
        "test_sail_keys_orders.py::test_every_phrase_not_in_the_table_is_deaf_to_a_ships_name",
        "test_sail_keys_pairs.py::test_every_kind_of_ship_is_found_by_her_key_for_every_order",
        "test_sail_keys_pairs.py::"
        "test_the_ship_gone_aboard_and_the_boats_mark_are_named_as_the_deck_names_them",
        "test_sail_keys_pairs.py::test_a_name_a_sail_in_sight_has_given_is_hers_in_the_words_typed",
        # a prize taken in play, with a stranger who says the name is hers (5 to 16 s)
        "test_sail_keys_ours.py::"
        "test_our_prize_keeps_her_name_beside_a_stranger_who_says_it_is_hers[in company]",
        "test_sail_keys_ours.py::"
        "test_our_prize_is_scuttled_by_her_name_with_a_consort_of_it_nearer",
        "test_sail_keys_ours.py::"
        "test_the_guns_and_the_challenge_are_for_the_stranger_and_never_our_consort",
        "test_sail_keys_orders.py::"
        "test_the_serving_cannot_tell_a_true_id_from_a_nonsense_word[every verb]",
        # and a boat's whole errand to a brig never spoken, her reading taken at every half
        # minute of it (25 s)
        "test_sail_keys_named.py::"
        "test_the_boat_sent_to_a_brig_never_spoken_names_her_as_the_deck_makes_her_out",
        # package 134, carried fault 135: the Fly where she lies in Carrick Road, sailed to
        # her anchor in three winds and as test_ship_changed takes her up (10 to 11 s each)
        *(
            "test_captains.py::test_fault_135_a_brig_where_the_fly_lies_comes_to_an_anchor_"
            f"where_she_lies[{w}]"
            for w in ("225.0", "135.0", "0.0")
        ),
        "test_captains.py::test_fault_135_the_fly_does_not_strike_the_lugo_coming_to_her_anchor",
        # truth 7-1105 (carried fault 221): `prize-home` as shipped, ten hours of two whole
        # ships at six seeds
        *(
            "test_prize_home.py::test_truth_7_1105_the_prize_is_afloat_when_the_amazon_has_"
            f"anchored_and_after[{seed}]"
            for seed in (7, 11, 42, 101, 31, 9001)
        ),
        # ...and the prize let go while the Amazon stands out to sea (carried fault 221), two
        # hours of the two of them, the first of it at full detail
        *(
            "test_prize_home.py::test_fault_221_let_go_while_her_captor_stands_out_to_sea_she_"
            f"goes_in[{case}]"
            for case in ("200.0-4", "200.0-22", "250.0-4", "250.0-22")
        ),
        *(
            "test_prize_home.py::test_fault_221_put_to_far_detail_and_back_twice_she_goes_in_"
            f"and_rides_there[{case}]"
            for case in ("4-200.0", "22-250.0")
        ),
        # ...and a merchant let go of a set, asleep: three voyages sailed and sold, by the
        # minute (48 s and 69 s)
        *(
            "test_prize_home.py::test_fault_221_a_merchant_let_go_and_asleep_trades_out_and_"
            f"home_by_the_tracks[{case}]"
            for case in ("Plymouth-100", "Brest-300")
        ),
        # carried fault 142's guard, its slow half: each census world the extra stores'
        # register names played, checkpointed, read back and sailed on (3 s to 86 s a world)
        "test_extra_stores.py::test_each_census_world_holds_its_stores_and_its_checkpoint_reads_back",
        # carried fault 142: a frigate boarded, her checkpoint read back mid-fight and after
        # it, each sailed on ten minutes (19.6 s)
        "test_boarding_checkpoint.py::test_truth_7_908_e_a_boarded_ships_checkpoint_is_read_back_mid_fight_and_after",
        # carried fault 142: the fight's sides whichever hull the drivers follow, the
        # player's ship boarded (18 s) and two far hulls fighting, followed three ways (38 s)
        "test_boarding_checkpoint.py::test_truth_7_908_f_boarded_by_the_hull_the_drivers_follow_the_sides_hold",
        "test_boarding_checkpoint.py::test_truth_7_908_g_two_far_hulls_fight_as_on_the_trunk_whichever_the_drivers_follow",
        # package 138: the strike between two ticks, half an hour of the first action played and
        # loaded (12 s)
        "test_replies_placed.py::test_truth_7_901_a_strike_between_two_ticks_comes_after_the_broadside_of_its_tick",
        # package 138, its second pass: the strike played on to the prize master aboard her,
        # fifty minutes of the first action, replayed by its acts (21 s)
        "test_replies_placed.py::test_truth_7_905_g_a_visitors_notes_are_his_own_in_a_replay_by_his_acts",
        # package 138, its third pass: an hour of each of three shipped scenarios with no
        # station, played and loaded (87 s in the cloud's run 241, the lead's word C3)
        "test_replies_placed.py::test_truth_7_907_a_game_with_no_station_replays_as_it_did",
        # package 138, its third pass, the lead's word of 12 December 07:16 (B8): the truths
        # over the suite's five seconds by the lead's reader's clock (one process); truth
        # 7-905 l keeps in the fast tier a short test of the run on past a tick, the world
        # handed over untouched, the sentence of a save with no marks, and the clock marks
        # 7-905 h, the quiet watch loaded to three ticks and whole (24.9 s)
        "test_replies_placed.py::test_truth_7_905_h_a_load_to_a_tick_checks_the_log_on_to_the_saves_next_mark",
        # 7-905 j, the squadron played and loaded (20.8 s)
        "test_replies_placed.py::test_truth_7_905_j_each_ships_log_is_read_against_her_own_and_a_followed_ones_too",
        # 7-906, a save loaded to earlier ticks by either road (20.5 s)
        "test_replies_placed.py::test_truth_7_906_a_save_loaded_to_an_earlier_tick_is_the_plays_to_it_by_either_road",
        # 7-905, a whole load's partings (18.6 s)
        "test_replies_placed.py::test_truth_7_905_the_loader_says_where_a_replay_parted_and_on_which_system",
        # 7-905 i, a station's notes (16.8 s)
        "test_replies_placed.py::test_truth_7_905_i_a_stations_notes_are_said_in_plain_words_and_a_ship_by_her_name",
        # 7-905 b, a follow (15.4 s)
        "test_replies_placed.py::test_truth_7_905_b_after_a_follow_each_block_is_read_against_its_own_hull",
        # 7-905 a, loads to a tick and the fallback (9.2 s)
        "test_replies_placed.py::test_truth_7_905_a_a_load_to_a_tick_and_a_save_unmarked_are_said_as_far_as_checked",
        # 7-905 e, a seat's admission (6.9 s)
        "test_replies_placed.py::test_truth_7_905_e_the_directors_log_keeps_a_seats_admission_in_the_replay",
        # 7-902, two doors in one tick (5.3 to 6.4 s a case)
        "test_replies_placed.py::test_truth_7_902_replies_come_back_in_the_doors_order_after_the_inputs_before_them",
        # carried fault 148: two visitors aboard, played (16 s, once for the module) and
        # loaded, saved again and loaded again, twice, in each form and build (23 to 25 s a
        # case);
        # a parting by the acts said (17 s)
        "test_replies_placed.py::test_truth_7_997_a_a_game_loaded_and_saved_again_loads_again_as_the_same_game",
        "test_replies_placed.py::test_truth_7_997_d_a_replay_by_acts_that_parts_does_not_say_it_gave_the_log_as_played",
        # carried fault 148, the lead's case (4): the replay that refuses what play did, loaded,
        # saved again and loaded again (8 s a case)
        "test_replies_placed.py::test_truth_7_997_e_a_replay_that_refuses_what_play_did_says_where_and_why_and_keeps",
        # three ships' captains and officers, their journals compared after two replays (a scene
        # of 30 s once for the module; 20 s a case)
        "test_replies_placed.py::test_truth_7_997_g_each_ships_stations_notes_are_in_their_own_journals",
        # a succession of officers, played and loaded three times (10 s)
        "test_replies_placed.py::test_truth_7_997_k_two_journals_begun_at_one_station_of_one_ship_are_told_apart",
        # a visitor from one of two ships of one name, played and loaded (20 s)
        "test_replies_placed.py::test_truth_7_997_l_a_visitors_notes_are_his_when_two_ships_have_his_ships_name",
        # the lead's reader's scenes: a journal nobody's, a station seated after its man changed,
        # an odd note, and what today's notes say, each played and loaded two to six times
        *(
            f"test_replies_placed.py::test_truth_7_997_{name}"
            for name in (
                "q_a_nobodys_journal_is_not_the_named_mans_who_has_its_station_now",
                "r_a_station_seated_after_its_man_changed_writes_in_the_new_mans",
                "s_an_odd_note_of_an_older_save_is_its_writers",
                "t_a_note_the_save_s_own_journal_has_not_is_taken_out_and_said",
                "u_todays_notes_say_whose_they_are_and_that_is_what_is_read",
            )
        ),
        # two men's notes in the same words, played and loaded (21 to 26 s a case)
        "test_replies_placed.py::test_truth_7_997_m_a_note_in_the_words_of_anothers_is_its_writers",
        # notes out of turn, in prose, and by two people at one station in turn (7 to 32 s a case)
        "test_replies_placed.py::test_truth_7_997_n_a_note_is_not_the_next_ones_to_act",
        "test_replies_placed.py::test_truth_7_997_o_two_people_at_one_station_in_a_replay_that_parts",
        # package 147, step 2: channel-west's level 2 every cell, and its six ports' pieces
        # every 1" sample, against the chart's own land above the highest tide
        "test_heights.py::test_truth_7_969_channel_west_holds_every_land_cell_above_the_highest_tide_at_level_2",
        "test_heights.py::test_truth_7_974_every_sample_of_channel_wests_ports_is_held_exactly_where_the_chart_has_land",
        "test_heights.py::test_truth_7_955b_on_channel_west_no_reader_but_the_heights_reads_the_layer",
        # package 147, 2b-i: the marks' ground cell by cell, and the named heads with every
        # region's spike bound
        "test_heights.py::test_truth_7_1000_the_four_marks_stand_on_their_ground_and_the_trims_on_old_ground",
        "test_heights.py::test_truth_7_1002_named_heads_stand_at_their_heights_and_no_spike_or_moved_crown",
        # package 147, step 3: every region's drawn coast against its own tiles
        "test_coast.py::test_truth_7_990_no_drawn_line_crosses_open_water_or_meets_another_in_any_region",
        # package 135, step 1: the WebGL view's pictures by day and by night (the plan puts
        # the pictures in the slow tier), and its depth checked against the ear-clipped
        # figures pose by pose (14 to 62 s a pose)
        "test_ship_gl.py::test_each_pose_by_day_is_over_the_floors_and_by_night_on_its_record",
        "test_ship_gl_depth.py::test_the_webgl_view_shows_the_nearest_figure",
        # package 135, step 2: every ship file's sails held by her masts in six states (nudge
        # 215, items 2 to 4: 0.2 to 12.2 s a file, the 22 files in two minutes)
        "test_ship_gl.py::test_every_sail_of_every_ship_is_held_by_her_masts",
        # package 135, step 3: the clock's audit, a game of its own served and run four seconds
        "test_ship_gl_frame.py::"
        "test_the_sun_drawn_holds_with_the_clock_and_runs_between_the_suns_served",
        # package 135, step 4: a signal's guns fired in a game of its own, and a page opened on it
        "test_ship_gl_rounds.py::test_a_signals_guns_fired_by_the_game_are_drawn_on_a_fresh_page",
        # nudge 427: a served game of its own, stopped (8.6 s, 2026-12-23)
        "test_pictures.py::test_a_served_game_is_stopped_only_once_its_pages_are_gone",
        # package 135, step 2: the server's painter, three hulls' stations against a stand-in
        # for its browser, and two hulls' in the real one (8.2 to 8.5 s each under load)
        "test_painter.py::test_each_hulls_station_painted_from_her_own_hull_and_given_its_own",
        "test_painter.py::test_the_real_painter_draws_two_hulls_stations_with_no_page_open",
        # package 135, step 2's pass (nudge 258): the brig's captain rowed to the frigate and
        # home, his tools asked in each boat (11.2 s beside step 3's tiers on four workers)
        "test_painter.py::test_a_man_in_a_boat_is_drawn_no_chart_going_or_coming_and_sees_the"
        "_boats_own_ship",
        # package 133: the kept jib's two hours (a razee's and a brig's, a module's fixtures)
        "test_handling_133.py::test_truth_7_815_a_kept_jibs_take_in_does_not_wait_behind_lie_a_try",
        "test_handling_133.py::test_truth_7_816_a_kept_jibs_strain_line_does_not_advise_an_order_given",
        "test_handling_133.py::test_truth_7_817_a_jib_in_the_gear_is_not_said_to_have_nothing_to_take_in",
        # package 133: the merchant brig's hour from rest (6 to 7 s alone)
        "test_handling_133.py::test_truth_7_820_the_braces_are_manned_before_the_next_sail_and_she_wears_for_her_course",
        "test_handling_133.py::test_truth_7_820_a_trim_given_while_sail_is_making_keeps_its_turn_behind_the_sail_not_begun",
        "test_handling_133.py::test_truth_7_821_a_wear_refused_at_its_turn_leaves_the_course_held_and_she_is_brought_to_it",
        "test_handling_133.py::test_truth_7_825_heaving_to_stops_the_sail_not_yet_begun_that_she_does_not_lie_to_under",
        # package 133: the sixty-four settled by the wind and followed twenty-five minutes after
        # a missed tack (6 s with its module's fixture)
        "test_handling_133.py::test_truth_7_821_b_a_tack_the_helm_gives_outright_that_misses_stays_is_left_as_it_was",
        "test_handling_133.py::test_truth_7_821_b_after_a_hold_for_her_sail_the_helms_next_tack_that_misses_is_answered_too",
        # package 133: the convoy's commodore to her missed tack, an hour and twenty minutes (39 s);
        # the cruising brig held while her wreck is cleared, an hour (10 s)
        "test_handling_133.py::test_truth_7_821_b_a_failed_tacks_line_names_the_tack_she_lies_on",
        "test_handling_133.py::test_truth_7_820_b_a_course_held_for_her_sail_is_not_given_while_a_wreck_is_cleared",
        # package 133: truth 7-340 on the convoy's day as it now sails, two runs of an hour
        "test_known_truths.py::test_truth_7_340_on_the_convoys_day_as_it_now_sails_a_header_lays_her_aback_and_is_recovered",
        # package 133: the director's acts and the captain's samples, run to eight bells (two
        # hours where it was one: the captain's only sample in the hour was for her sails
        # lifting, which the watch's bracing for the course ends; 13 s where it was 8)
        "test_director.py::test_the_directors_words_and_acts_reach_no_station_and_no_play_log_and_the_effects_do",
        # package 76 (item 8): the flags read by the lookout and the private signals in
        # succession, each a quarter of an hour sailed (7 to 13 s on four loaded cores)
        "test_flags.py::test_the_lookout_reads_the_pendant_and_the_broad_pendant_at_the_colours_range",
        "test_flags.py::test_beating_to_quarters_doubles_the_ensigns_with_the_jack_at_the_fore",
        "test_flags.py::test_the_private_signals_in_succession_unanswered_make_her_an_enemy",
        "test_flags.py::test_a_stranger_answers_the_challenge_made_in_her_own_form_and_no_other",
        "test_known_truths.py::test_truth_7_434_the_flags_of_command_are_worn_by_role_and_read_by_the_lookout",
        "test_known_truths.py::test_truth_7_435_the_private_signals_in_succession_unanswered_make_her_an_enemy",
        # package 76 (step 7): a Spanish chase signalled and read (10 s); three nations' convoys
        "test_known_truths.py::test_truth_7_426_a_spanish_chase_on_mazarredos_numbers_is_read_by_her_consort_alone",
        "test_known_truths.py::test_truth_7_433_a_nations_book_is_added_by_data_alone",
        # package 125 (D, the lead's list of 2026-11-27): an hour in rising wind under the
        # game's own captain, the jib kept at its limit (a minute or two a case)
        *(
            f"test_captains.py::test_a_jib_kept_at_its_limit_is_taken_in_by_the_captain_before_it_goes[{c}]"
            for c in (
                "brig-30.0-11",
                "brig-35.0-7",
                "hermaphrodite-brig-30.0-11",
                "razee-44-28.0-11",
            )
        ),
        # package 125 (D, the lead's ruling of 2026-11-28): the same hour on a player's ship,
        # the kept jib taken in by the hands (a minute or two a case)
        *(
            f"test_captains.py::test_a_jib_kept_at_its_limit_on_a_players_ship_is_taken_in_before_it_goes[{c}]"
            for c in (
                "brig-30.0-11",
                "brig-35.0-7",
                "hermaphrodite-brig-30.0-11",
                "razee-44-28.0-11",
            )
        ),
        # package 125 (truth 7-762): the fleet's tacks shortened by the game's own order, the
        # shortening run to its end before the helm goes down (6 to 8 s a case)
        *(
            f"test_known_truths.py::test_truth_7_762_the_fleet_goes_about_shortened[{s}-{w}-{h}]"
            for s in (
                "brig",
                "cutter",
                "corvette-20",
                "frigate-36",
                "hermaphrodite-brig",
                "lugger",
                "privateer-schooner",
                "razee-44",
                "seventy-four",
                "sixty-four",
                "topsail-schooner",
            )
            for w in (20, 25)
            for h in (290.0, 292.5, 295.0)
        ),
        # package 76 (step 6): the convoy of four under each nation's book, half an hour sailed
        *(
            f"test_signals.py::test_the_convoy_tacks_in_succession_on_one_hoist_of_her_own_book[{r}]"
            for r in ("france", "naples", "spain", "united-states")
        ),
        # package 65 (the place's knowledge): the fakes seated and sent below, the hull slept
        "test_knowledge.py::test_a_captain_in_the_cabin_reads_the_cabins_and_not_the_decks",
        # package 65, step 3: the reports, the call, the command devolved, the boat's report
        "test_knowledge.py::test_the_rules_officer_reports_to_the_captain_below_a_minute_later_and_not_on_deck",
        "test_knowledge.py::test_the_captain_is_called_for_a_danger_once_for_a_thing_and_for_everything_by_night",
        "test_knowledge.py::test_call_the_captain_is_the_officers_order_and_the_call_wakes_the_sleeper_as_all_hands_do",
        "test_knowledge.py::test_the_command_devolves_on_the_held_officer_while_the_captain_is_away",
        "test_knowledge.py::test_the_boats_report_at_the_quay_reaches_the_captain_ashore_and_nothing_else_of_the_ship",
        "test_known_truths.py::test_truth_7_370_a_captain_in_the_cabin_reads_the_cabins_and_not_the_decks",
        "test_known_truths.py::test_truth_7_371_a_captain_ashore_has_nothing_of_the_ship_but_the_boats_report",
        "test_known_truths.py::test_truth_7_372_a_sleeping_station_is_woken_by_the_call_and_not_by_a_notable_line",
        # package 65, step 4: the player's play log by his place, the browser's, the boat road
        "test_knowledge.py::test_the_console_shows_the_captain_what_reaches_him_where_he_is",
        "test_knowledge.py::test_knowledge_all_the_directors_seat_and_follow_of_another_hull_are_the_owners_eye",
        "test_knowledge.py::test_the_browsers_log_and_snapshot_are_the_players_persons",
        "test_knowledge.py::test_the_player_goes_aboard_another_ship_in_his_own_boat_and_the_prompt_follows_him",
        "test_known_truths.py::test_truth_7_382_the_player_at_the_prompt_reads_by_his_place",
        "test_known_truths.py::test_truth_7_420_the_command_devolves_on_the_held_officer_and_is_given_back",
        # package 65, step 6: a model master through the noon's day's work (eighty minutes of
        # the ship's time with a station seated; 13 s under load)
        "test_knowledge.py::test_the_masters_days_work_is_done_in_the_gunroom_by_the_rules_master_and_a_model_alike",
        "test_known_truths.py::test_truth_7_375_the_masters_days_work_is_done_in_the_gunroom",
        # package 65, step 8: the replay by both roads of a two-hull passage with a fake captain
        # (83 s under load), the boat away with the player (7 s)
        "test_knowledge.py::test_a_passage_with_a_captain_below_reported_to_called_and_writing_replays_by_both_roads",
        "test_known_truths.py::test_truth_7_378_the_replay_to_the_same_digest_by_both_roads",
        "test_knowledge.py::test_the_boat_away_with_the_player_reads_the_ship_by_sight_and_hail_alone",
        "test_known_truths.py::test_truth_7_377_the_boat_away_with_the_player_reads_the_ship_by_sight_and_hail_alone",
        "test_knowledge.py::test_a_station_on_a_hull_that_sleeps_and_wakes_reads_by_its_place",
        "test_knowledge.py::test_the_handover_fold_keeps_the_place",
        "test_knowledge.py::test_the_lookouts_station_reads_the_horizon_and_no_instrument",
        "test_knowledge.py::test_knowledge_all_turns_the_rule_off",
        "test_known_truths.py::test_truth_7_373_a_reading_asked_where_it_is_not_to_be_had_is_answered_with_where",
        "test_known_truths.py::test_truth_7_376_the_handover_fold_keeps_the_place",
        "test_known_truths.py::test_truth_7_383_the_mastheads_knowledge_is_the_horizons_and_the_decks_words_by_hail",
        "test_known_truths.py::test_truth_7_385_a_station_reseated_after_a_sleep_and_a_wake_reads_by_its_place",
        # package 65, step 2: the say across hulls (two hulls, a glass's wait), and the truth
        # that calls it
        "test_knowledge.py::test_a_say_is_heard_on_every_hull_within_hearing_and_written_as_heard",
        "test_known_truths.py::test_truth_7_389_a_say_reaches_every_hull_within_hearing_and_a_wake_names_its_speaker",
        # package 67: the seat's door as the harbour's subprocess on a live server, a long
        # seat through the API door, and the seat's forms over a day's minutes
        "test_known_truths.py::test_truth_7b_130_a_seat_starts_the_api_door_admits_it_under_its_budget_and_stands_it_down",
        "test_known_truths.py::test_truth_7b_132_a_seated_api_doors_fold_fires_at_the_default_budget_on_a_long_seat",
        "test_director.py::test_the_seat_is_held_at_every_station_of_a_ship_and_for_a_persons_voice",
        # package 135, the credits: the harbour with no chart in Chromium (3 s alone), placed
        # with the tab's other browser tests by the lead's nudge 230
        "test_page_credits.py::test_a_harbour_whose_world_has_no_chart_says_so_and_asks_for_none",
        # package 59: the maker's proofs (a World made for each) and the harbour in the browser
        "test_harbour.py::test_the_maker_reads_proves_and_saves_in_the_players_place",
        "test_harbour.py::test_in_the_browser_a_game_is_started_and_the_four_scenarios_round_trip",
        "test_harbour.py::test_the_api_door_started_from_the_harbour_seats_its_station_and_is_stopped",
        "test_known_truths.py::test_truth_7b_108_py_m_freesail_opens_the_harbour_and_shows_a_started_game_and_the_doors",
        "test_known_truths.py::test_truth_7b_109_a_scenario_by_the_maker_loads_as_a_hand_made_one_and_reads_back_unchanged",
        # package 57: the lugger through a tack and a wear, and the frigate in the gale trial
        "test_known_truths.py::test_truth_7b_111_the_luggers_lugs_lie_to_leeward_and_none_is_aback_through_a_tack_and_a_wear",
        "test_known_truths.py::test_truth_7b_112_the_frigate_lies_to_under_her_main_staysail_by_the_heavy_weather_book",
        "test_agent_api.py::test_a_game_with_a_remote_agent_replays_to_the_same_digest",
        "test_agent_api.py::test_a_station_the_game_mans_itself_is_refused_and_a_loaded_games_is_taken_over",
        "test_agent_api.py::test_a_whole_session_through_the_routes",
        "test_agent_api.py::test_lockstep_holds_the_clock_while_the_door_has_the_floor",
        "test_agent_api.py::test_the_long_poll_waits_without_holding_the_worlds_lock",
        "test_agent_api.py::test_what_happens_while_the_model_holds_the_floor_is_folded_into_its_turn",
        "test_agents.py::test_a_door_that_leaves_out_old_turns_sends_the_first_kept_with_every_reading",
        "test_agents.py::test_a_game_with_an_agent_replays_to_the_same_digest_with_the_agent_stationed_late",
        "test_agents.py::test_a_live_game_with_late_replies_replays_to_the_same_digest",
        "test_agents.py::test_a_paused_watcher_is_stood_down_by_ten_real_minutes_only_on_the_servers_clock",
        "test_agents.py::test_a_sample_after_the_first_carries_only_what_changed_and_the_sails_in_one_line",
        "test_agents.py::test_live_sampling_folds_what_happens_while_the_model_has_the_floor",
        "test_agents.py::test_samples_bundled_into_an_open_turn_share_one_copy_of_what_is_common",
        "test_agents.py::test_the_agent_log_kinds_are_listed_in_one_place_and_used",
        "test_agents.py::test_the_console_stations_the_scripted_watcher_and_prints_its_lines",
        "test_agents.py::test_the_journal_is_saved_with_the_game_shown_on_request_and_present_in_a_replay",
        "test_agents.py::test_the_sail_line_names_the_ships_groups_and_says_every_sail",
        "test_agents.py::test_truth_43_repeating_after_the_nudge_pauses_with_the_human_asked_then_stands_down",
        "test_agents.py::test_truth_43_the_human_answers_a_pause_with_resume_or_stand_down",
        "test_agents.py::test_truth_45_two_lockstep_runs_with_the_same_fake_and_seed_give_the_same_digest",
        "test_agents.py::test_what_the_captain_has_the_model_can_get_from_its_samples",
        "test_canvas.py::test_the_same_seed_gives_the_same_log_with_canvas_work",
        "test_canvas.py::test_truth_27_with_the_ship_files_ratings",
        "test_canvas.py::test_worn_canvas_goes_before_its_spar_and_new_canvas_holds_until_the_spar_goes",
        "test_catalogue.py::test_backing_and_filling_keeps_her_place_and_leaves_her_lying_to",
        "test_catalogue.py::test_box_hauling_brings_her_round_on_her_heel",
        "test_catalogue.py::test_lying_a_try_in_a_gale_with_the_topgallant_masts_down",
        "test_catalogue.py::test_scudding_puts_the_wind_on_the_quarter",
        "test_catalogue.py::test_sending_down_the_topgallant_masts_at_once_loses_nothing_in_thirty_minutes",
        "test_catalogue.py::test_the_gale_carries_away_the_royals_without_sending_anything_down",
        "test_catalogue.py::test_the_other_three_box_haul_too[data/ships/brig.yaml]",
        "test_catalogue.py::test_the_other_three_wear_and_heave_to[data/ships/brig.yaml]",
        "test_catalogue.py::test_the_other_three_wear_and_heave_to[data/ships/cutter.yaml]",
        "test_catalogue.py::test_the_other_three_wear_and_heave_to[data/ships/topsail-schooner.yaml]",
        "test_chart.py::test_a_save_on_the_chart_replays_to_the_same_digest",
        "test_chart.py::test_she_takes_the_ground_and_the_log_says_so_once_and_comes_off_again",
        # package 38: the frigate sailed two hours across the region's edge (about 15 s)
        "test_chart.py::test_a_fake_sailed_across_the_edge_hails_no_landfall_twice_and_loses_no_depth",
        # package 37d: the kept saves run on a watch (a glass in the fast tier)
        "test_checkpoint.py::test_a_playtest_save_loads_from_its_checkpoint_and_runs_on_a_watch[m5c-b-harpy-tick602100]",
        "test_checkpoint.py::test_a_playtest_save_loads_from_its_checkpoint_and_runs_on_a_watch[m5c-cutter-tick34091]",
        "test_checkpoint.py::test_the_packages_own_save_loads_from_its_checkpoint_and_runs_on_a_watch",
        # package 129: the owner's sea a day (about 300 s), the first action a prisoner saved
        # and taken up, by the driver and from the harbour, every shipped scenario saved and
        # loaded (some 270 s), a planted path named without loading; the Havre's trader out
        # of the Little Road twelve hours, a smack home, a ship sheltering at Torbay thirty
        # hours, a ship riding a day, the Havre's trader to Dover and her sale (some two days
        # of sea)
        "test_weigh_signals_checkpoint.py::test_truth_7_790_a_trader_lying_at_the_little_road_sails_for_dover",
        "test_weigh_signals_checkpoint.py::test_truth_7_790_a_ship_bound_home_to_the_port_she_weighed_from_comes_to_in_it",
        "test_weigh_signals_checkpoint.py::test_truth_7_790_a_ship_sheltering_at_torbay_weighs_by_the_hour_and_sails_on_for_portsmouth",
        "test_weigh_signals_checkpoint.py::test_truth_7_791_a_weigh_that_leaves_her_at_anchor_waits_longer_each_time",
        "test_weigh_signals_checkpoint.py::test_truth_7_793_a_day_of_the_owners_sea_lays_no_passage_again_and_again",
        "test_weigh_signals_checkpoint.py::test_truth_7_793_the_havres_trader_comes_to_in_dover_and_sells_her_cargo",
        "test_weigh_signals_checkpoint.py::test_truth_7_796_the_first_action_saved_a_prisoner_loads_by_its_checkpoint",
        "test_harbour.py::test_truth_7_798_the_first_action_begun_in_the_harbour_and_saved_a_prisoner_holds_no_path",
        "test_checkpoint.py::test_truth_7_797_every_shipped_scenario_saved_loads_by_its_checkpoint_and_holds_no_path",
        "test_checkpoint.py::test_truth_7_799_the_names_of_a_checkpoint_are_read_without_loading_it_and_say_where",
        "test_crew_orders.py::test_close_reef_takes_every_reef_band",
        "test_crew_orders.py::test_pipe_down_is_refused_while_the_hands_are_about_ship",
        "test_evolutions.py::test_a_parted_sheet_is_rove_afresh_from_the_coil_and_the_sail_set_again",
        "test_evolutions.py::test_a_splice_costs_no_cordage_and_leaves_the_line_an_eighth_the_weaker",
        "test_evolutions.py::test_reeving_is_refused_in_words_for_a_sound_line_standing_rigging_and_an_empty_store",
        "test_hands.py::test_a_reef_short_of_its_party_begins_short_and_fills_as_hands_come_free",
        "test_hands.py::test_belaying_a_tack_is_not_the_tacks_belay_and_the_work_it_held_resumes",
        "test_hands.py::test_compatibility_one_evolution_with_the_watch_on_deck[fill_away]",
        "test_hands.py::test_compatibility_one_evolution_with_the_watch_on_deck[heave_to]",
        # package 43: the crewed promotion's long runs (a brig promoted, sailed beyond the
        # range and demoted, an hour's track compared, a checkpoint with a crewed ship)
        "test_crews.py::test_a_vessel_with_a_brain_within_the_range_is_promoted_and_demoted_beyond_it",
        "test_crews.py::test_truth_87_the_brig_promoted_sails_near_the_track_her_polar_gave_her",
        "test_crews.py::test_a_checkpoint_carries_a_crewed_ship_and_ticks_on_alike",
        # carried fault 282: a ship slept an hour and woken, twice (its fast half beside it)
        "test_crews.py::test_fault_282_a_ship_woken_again_believes_herself_where_she_is",
        "test_hands.py::test_compatibility_one_evolution_with_the_watch_on_deck[tack]",
        "test_hands.py::test_compatibility_one_evolution_with_the_watch_on_deck[wear]",
        "test_hands.py::test_tack_ship_belays_the_topgallant_being_set_and_it_resumes_after",
        "test_hands.py::test_the_runner_does_not_pipe_down_when_the_captain_called_all_hands",
        "test_hands.py::test_three_topsails_are_reefed_together_each_up_to_its_party_and_the_surplus_goes_on",
        "test_known_truths.py::test_shorten_sail_takes_in_the_topgallants_while_the_reef_is_taken_and_the_reef_speeds_up",
        "test_known_truths.py::test_the_cutter_and_the_brig_sail_through_the_same_orders[data/ships/brig.yaml]",
        "test_known_truths.py::test_the_cutter_and_the_brig_sail_through_the_same_orders[data/ships/cutter.yaml]",
        # package 103a: the range's audit by the readers' road over the whole tree and the
        # scan of every data file (13 s and 7 s by the pure-Python YAML loader)
        "test_known_truths.py::test_truth_7_590_the_ranges_audit_by_the_readers_road_is_its_known_list",
        "test_known_truths.py::test_truth_7_591_every_dated_key_of_the_data_is_in_the_classing",
        # package 98, step 3: every file's guns and every root's ensign at 48 views each
        "test_known_truths.py::test_truth_7_450_a_port_guns_inboard_figures_are_behind_its_side_and_lid",
        "test_known_truths.py::test_truth_7_451_every_roots_ensign_paints_as_one_flag_in_its_order",
        "test_known_truths.py::test_the_pace_on_the_day_under_systems_holds_truth_51s_floor",
        "test_known_truths.py::test_the_pace_on_the_gates_day_with_the_region_loaded_holds_truth_51s_floor",
        "test_known_truths.py::test_the_passage_in_thick_weather_makes_its_landfall_wrong_on_the_reckoning",
        # package 70: the first action played to the colours (near two hours of two crewed
        # cutters), the frigate's gun crews over twenty minutes twice, three tacks of the
        # frigate at quarters, the merchant brig under a privateer's fire
        "test_known_truths.py::test_truth_7_133_the_first_action_ends_with_the_privateer_struck_and_the_damage_as_state",
        "test_known_truths.py::test_truth_7_135_the_frigates_broadside_every_minute_and_three_quarters_and_slower_short",
        "test_known_truths.py::test_truth_7_136_a_tack_with_the_guns_served_is_slower_by_exactly_the_hands_it_takes",
        # package 71: the encounter's first half hour with two crewed ships, the convoy's
        # half hour with three crewed brigs, the first action to the strike again
        "test_known_truths.py::test_truth_7_144_the_private_signal_answered_wrong_makes_her_a_stranger_and_he_chases",
        "test_known_truths.py::test_truth_7_145_a_convoy_of_four_under_a_commodore_tacks_in_succession_on_one_hoist",
        "test_known_truths.py::test_truth_7_148_the_kings_cutter_engaging_to_leeward_never_puts_her_head_in_the_wind",
        "test_known_truths.py::test_truth_7_143_a_cutter_under_false_colours_is_made_out_as_british_and_lies_to_the_hail",
        "test_known_truths.py::test_truth_7_149_a_shot_under_false_colours_is_a_pirates_act_told_once_and_witnessed",
        "test_known_truths.py::test_truth_7_152_a_convoy_of_six_keeps_its_order_and_the_book_signals_the_straggler",
        "test_known_truths.py::test_truth_7_153_the_privateer_investigates_the_convoy_and_evades_the_escort_at_two_miles",
        "test_known_truths.py::test_truth_7_340_aback_with_no_way_the_captain_eases_the_after_sail_and_she_pays_off",
        "test_known_truths.py::test_truth_7_788_aback_with_no_way_and_headed_the_spanker_in_she_is_boxed_off",
        "test_known_truths.py::test_truth_7_153_the_scenario_as_shipped_shows_the_privateers_exchange_with_the_escort",
        "test_known_truths.py::test_truth_7_342_a_privateers_true_colours_once_shown_before_an_enemy_are_held",
        "test_known_truths.py::test_truth_7_154_the_blockade_is_blown_off_brest_and_the_hortense_slips_out_after_the_gale",
        "test_known_truths.py::test_truth_7_155_the_squadron_keeps_its_line_at_far_detail_and_through_the_promotion",
        "test_known_truths.py::test_truth_7_156_the_succession_is_by_the_wake_each_ship_putting_about_at_the_turning_point",
        "test_known_truths.py::test_truth_7_157_the_business_follows_the_ship_across_the_regions_edge_and_carries_the_convoy",
        # package 79a: the business peopling a region, over the threshold under load
        "test_known_truths.py::test_truth_7_260_a_ship_in_ordinary_at_brest_is_commissioned_by_the_business_after_the_delay",
        "test_known_truths.py::test_truth_7_264_cadiz_is_watched_from_the_last_of_may_and_not_between_orde_and_it",
        "test_known_truths.py::test_truth_7_268_the_commission_is_drawn_from_the_business_stream_and_moves_no_other",
        "test_known_truths.py::test_truth_7_269_a_ship_in_ordinary_with_no_intent_of_her_nations_in_the_waters_stays_laid_up",
        "test_known_truths.py::test_truth_7_137_a_merchant_brig_fired_into_strikes_by_morale_and_the_log_says_why",
        "test_known_truths.py::test_the_schooner_sails_the_passage_with_her_octant_and_the_log_every_two_hours",
        "test_known_truths.py::test_truth_10_she_misses_stays_when_put_about_under_three_knots",
        "test_known_truths.py::test_truth_10_the_frigate_tacks_in_five_to_ten_minutes_and_gains_to_windward",
        "test_known_truths.py::test_truth_11_the_frigate_wears_in_six_to_twelve_minutes",
        "test_known_truths.py::test_truth_11_wearing_loses_a_quarter_to_half_a_mile_to_leeward",
        "test_known_truths.py::test_truth_12_backing_the_main_topsail_stops_the_ship",
        "test_known_truths.py::test_truth_12_she_fills_away_without_hanging_aback",
        "test_known_truths.py::test_truth_13_a_gaff_sail_wants_squaring_off_before_the_wind",
        "test_known_truths.py::test_truth_14_studding_sails_do_not_help_close_hauled",
        "test_known_truths.py::test_truth_14_studding_sails_help_on_a_broad_reach",
        "test_known_truths.py::test_truth_15_the_same_seed_gives_the_same_log",
        "test_known_truths.py::test_truth_16_tactical_diameter_at_eight_knots",
        "test_known_truths.py::test_truth_19_a_tack_belays_the_royals_being_set_and_they_resume_after",
        "test_known_truths.py::test_truth_20_a_night_of_all_hands_slows_the_morning_watch",
        "test_known_truths.py::test_truth_22_same_seed_same_muster_same_log_and_a_replay_reproduces_it",
        "test_known_truths.py::test_truth_23_sending_down_the_topgallant_masts_in_time_saves_the_royals",
        "test_known_truths.py::test_truth_25_pinched_to_five_points_she_makes_less_to_windward_than_kept_full",
        "test_known_truths.py::test_truth_27_a_worn_royal_blows_out_before_its_yard_goes_and_a_new_one_does_not",
        "test_known_truths.py::test_truth_29_studding_sails_flog_and_strain_at_six_points_and_draw_at_nine",
        "test_known_truths.py::test_truth_30_studding_sails_both_sides_running_gain_most_of_a_knot",
        "test_known_truths.py::test_truth_31_the_catharpins_brace_the_main_yard_four_degrees_sharper_and_rate_it_down",
        "test_known_truths.py::test_truth_33_one_yard_braced_away_from_its_neighbours_is_refused_and_the_mast_is_not",
        "test_known_truths.py::test_truth_34_at_sunrise_the_royals_are_set_again_only_under_twenty_knots[15.0-True]",
        "test_known_truths.py::test_truth_34_at_sunrise_the_royals_are_set_again_only_under_twenty_knots[25.0-False]",
        "test_known_truths.py::test_truth_34_at_sunset_the_night_routine_takes_in_the_light_sails_and_nothing_else",
        "test_known_truths.py::test_truth_35_shorten_sail_fires_once_after_two_minutes_over_thirty_and_not_on_a_gust",
        "test_known_truths.py::test_truth_36_keep_her_full_bears_away_a_point_forward_of_fifty_five_and_stops",
        "test_known_truths.py::test_truth_36_over_an_hour_of_a_wandering_wind_it_fires_no_more_than_four_times",
        "test_known_truths.py::test_truth_38_the_captains_standing_order_stands_and_the_masters_is_countermanded",
        "test_known_truths.py::test_truth_51_the_frigate_under_the_starter_routines_ticks_at_the_build_machines_floor",
        "test_known_truths.py::test_truth_53_a_thousand_months_of_the_climatology_give_the_studys_direction_shares",
        "test_known_truths.py::test_truth_54_a_gust_is_within_1_3_of_its_mean_in_any_air_mass_and_a_squall_is_named",
        "test_known_truths.py::test_truth_55_the_weather_replays_tick_for_tick_and_the_pinned_wind_wins",
        "test_known_truths.py::test_truth_5_dead_before_the_wind_is_slower_than_four_points_off",
        "test_known_truths.py::test_truth_6_headsails_and_spanker_set_the_helm",
        "test_known_truths.py::test_truth_9_nothing_carries_away_in_twenty_knots_under_plain_sail[data/ships/frigate-36.yaml]",
        "test_known_truths.py::test_truth_9_nothing_carries_away_in_twenty_knots_under_plain_sail[data/ships/topsail-schooner.yaml]",
        "test_known_truths.py::test_truth_9_royals_and_topgallants_carry_away_in_thirty_five_knots",
        "test_local_runner.py::test_the_runner_asks_consent_through_the_game_then_keeps_watch_for_a_few_glasses",
        "test_mcp_server.py::test_a_game_with_an_mcp_watcher_replays_from_its_save_to_the_same_log",
        "test_mcp_server.py::test_a_held_call_sends_progress_until_the_turn_opens",
        "test_mcp_server.py::test_a_read_beside_a_held_call_is_answered_at_once",
        "test_mcp_server.py::test_a_result_cut_off_after_it_was_made_goes_to_the_next_call",
        "test_mcp_server.py::test_a_scripted_passage_of_three_glasses_with_the_clock_turned_by_the_game",
        "test_mcp_server.py::test_the_bridge_runs_over_stdio_against_a_game_on_a_local_port",
        "test_orders_m4a.py::test_steady_out_the_bowlines_re_hauls_them_after_falling_off_and_coming_up",
        "test_orders_m4a.py::test_the_starter_file_loads_on_the_server_driver",
        "test_python_api.py::test_a_python_rule_saves_as_its_name_and_source_and_loads_listed_but_belayed",
        "test_python_api.py::test_a_when_rule_with_a_duration_fires_as_its_twin_does",
        "test_python_api.py::test_an_at_rule_with_a_condition_is_held_as_its_twin_is",
        "test_python_api.py::test_the_body_runs_once_at_registration_and_is_handed_the_readings",
        "test_python_api.py::test_truth_40_the_night_routine_in_python_and_in_the_dialect_give_one_log",
        "test_readings.py::test_a_reading_replaced_in_the_registry_reaches_rule_and_snapshot_alike",
        "test_readings.py::test_a_sail_shaking_and_aback_read_from_the_physics[frigate-36]",
        "test_readings.py::test_a_sail_shaking_and_aback_read_from_the_physics[topsail-schooner]",
        "test_readings.py::test_course_and_leeway_are_not_readings_with_no_way_on",
        "test_readings.py::test_readings_are_the_physics_own_numbers[frigate-36]",
        "test_readings.py::test_snapshot_reads_its_instruments_from_the_registry[frigate-36]",
        "test_readings.py::test_the_view_is_cached_per_tick_and_per_order",
        "test_reckoning.py::test_the_brig_hove_to_six_hours_of_a_spring_ebb_in_the_iroise_keeps_an_honest_account",
        # package 37j: two scripted runs of a forenoon and of six boards
        "test_reckoning.py::test_the_forenoon_of_16_june_sailed_again_keeps_an_honest_doubt_and_the_noon_is_weighed[True]",
        "test_reckoning.py::test_each_board_is_laid_down_by_itself",
        "test_reckoning.py::test_the_captains_chart_carries_the_account_and_never_the_truth",
        "test_reckoning.py::test_the_hand_lead_and_the_deep_sea_lead_cast_with_their_words_and_the_ground",
        "test_reckoning.py::test_the_log_is_hove_hourly_in_the_frigate_and_two_hourly_in_the_schooner",
        "test_reckoning.py::test_the_noon_the_days_work_and_the_readings_since_noon",
        "test_reckoning.py::test_the_same_seed_gives_the_same_account_and_a_replay_the_same_digest",
        "test_reckoning.py::test_work_up_set_and_allow_and_shape_a_course_read_the_account_not_the_truth",
        "test_replay.py::test_a_crewed_voyage_replays_to_the_same_log_and_the_same_muster",
        "test_replay.py::test_truth_39_a_passage_under_the_starter_routines_replays_with_the_same_firings",
        "test_rig_geometry.py::test_a_mast_swiftered_in_is_rated_down_athwartships[data/ships/brig.yaml]",
        "test_rig_geometry.py::test_a_mast_swiftered_in_is_rated_down_athwartships[data/ships/frigate-36.yaml]",
        "test_rig_geometry.py::test_the_same_orders_give_the_same_log",
        "test_rollup.py::test_at_sixty_and_above_the_samples_carry_the_same_rollup_the_captain_reads",
        "test_rollup.py::test_below_sixty_the_samples_are_as_they_were",
        "test_rollup.py::test_the_console_prints_the_rollup_at_sixty_and_every_line_below",
        "test_rollup.py::test_the_server_sends_rollups_at_sixty_and_events_below",
        "test_routine.py::test_a_crewed_world_through_a_day",
        "test_routine.py::test_same_crew_same_clock_same_calls_same_notes_and_fatigues",
        "test_sea.py::test_a_reef_takes_half_as_long_again_in_a_heavy_sea_as_in_a_smooth_one",
        "test_sea.py::test_a_standing_order_on_the_sea_fires_as_the_sea_gets_up",
        "test_sea.py::test_the_hull_loses_speed_in_a_head_sea_by_a_small_factor",
        "test_sea.py::test_the_log_says_the_sea_when_its_words_change_and_the_rollup_says_it_by_the_hour",
        "test_sea.py::test_the_sea_is_deterministic_and_a_replay_raises_it_again",
        "test_sea.py::test_the_strain_reads_the_motion_as_an_extra_load_and_is_unchanged_in_a_smooth_sea",
        "test_sea.py::test_windage_under_bare_poles_is_measured_and_recorded",
        "test_server.py::test_snapshot_reflects_state_changes[frigate-36]",
        "test_sights.py::test_observe_the_sun_by_order_at_noon_and_refused_before_and_after",
        # standard case 7 played whole by a player's orders: ten hours at Falmouth, three ways out
        "test_standard_case_7.py::test_standard_case_7_whole_by_a_players_orders",
        # the officer's reader's nine games into Falmouth, one to four hours' sailing each
        "test_standard_case_7.py::test_from_the_eastward_she_is_berthed_in_carrick_road",
        "test_standard_case_7.py::test_a_merchant_brig_from_the_south_is_anchored_by_her_captain_when_the_pilot_has_done",
        "test_standing.py::test_every_never_queues_more_than_one",
        "test_standing.py::test_firing_is_deterministic",
        "test_standing.py::test_strike_takes_an_order_out_of_the_book_and_belay_keeps_it",
        "test_standing.py::test_the_book_is_saved_with_the_game_and_restored_by_replay",
        "test_standing.py::test_the_dwell_waits_for_the_evolution_the_firing_started",
        "test_staying.py::test_a_sails_aback_line_waits_out_a_seas_period",
        "test_staying.py::test_tack_truth_the_brig_goes_about_as_a_ship_does",
        "test_staying.py::test_tack_truth_the_cutter_is_quicker_than_the_schooner",
        "test_staying.py::test_the_cutter_swings_twice_as_fast_as_the_frigate",
        "test_staying.py::test_the_frigate_hung_in_stays_is_boxed_through_in_a_light_breeze",
        "test_staying.py::test_the_frigate_misses_stays_under_three_knots_and_squares_the_yards_as_a_brace",
        "test_staying.py::test_the_starter_book_tends_the_sheets_every_glass",
        "test_staying.py::test_turning_truths_the_small_vessels_turn_in_their_own_lengths[brig-band2-fastest_band2]",
        "test_staying.py::test_turning_truths_the_small_vessels_turn_in_their_own_lengths[schooner-band0-fastest_band0]",
        "test_strain.py::test_nothing_carries_away_in_twenty_knots_under_plain_sail[data/ships/frigate-36.yaml]",
        "test_strain.py::test_ratio_of_the_weakest_part_on_the_reference_ships",
        "test_strain.py::test_something_carries_away_in_thirty_five_knots_under_all_sail",
        "test_strain.py::test_the_log_is_deterministic_with_gear_carrying_away",
        "test_studding.py::test_booms_alone_are_rigged_in_first",
        "test_studding.py::test_studding_sails_brought_up_are_deterministic",
        "test_studding.py::test_the_tack_takes_the_studding_sails_in_first[data/ships/frigate-36.yaml]",
        "test_studding.py::test_the_tack_without_studding_sails_is_as_it_was[data/ships/frigate-36.yaml]",
        "test_studding.py::test_the_wear_takes_the_studding_sails_in_first",
        "test_sun.py::test_a_whole_day_raises_each_event_once_and_deterministically",
        "test_sun.py::test_the_frigate_carries_the_same_sun",
        "test_sun.py::test_the_midnight_sun_raises_nothing_and_does_not_crash",
        "test_tell.py::test_a_game_with_a_standing_orders_word_replays_to_the_same_digest",
        "test_tell.py::test_a_game_with_a_tell_replays_to_the_same_digest",
        "test_tell.py::test_a_stand_by_in_answer_to_a_word_ends_the_turn_at_once",
        "test_trim_order.py::test_a_trims_braces_log_one_line_when_the_last_is_done",
        "test_trim_order.py::test_the_trim_line_says_the_yards_on_deck_as_a_clause_and_not_as_a_refusal",
        "test_weather.py::test_a_standing_order_on_the_glass_fires_when_it_falls",
        # package 37d: eighty-three minutes of the Harpy's own weather, a sample a second
        "test_weather.py::test_from_the_harpys_own_weather_the_wind_no_longer_turns_as_the_ship_moves",
        "test_weather.py::test_the_gate_day_file_carries_both_forms_and_the_pinned_wind_wins",
        "test_weather.py::test_the_readings_on_a_ship_with_a_glass_and_on_one_without",
        "test_weather_script.py::test_a_scenario_world_replays_from_its_save",
        "test_weather_script.py::test_a_veering_script_is_logged_as_a_veer_and_a_standing_order_sees_it",
        "test_weather_script.py::test_trim_on_a_shift_fires_at_each_point_of_a_steady_veer_and_not_on_the_gusts",
        "test_weather_script.py::test_trim_on_a_shift_while_a_trim_is_in_hand_is_folded_not_stacked",
        # Packages 33b to 33d's tests, written beside this package and measured on the
        # lead's branch (ed865ca) on a quieter machine, where the bar above is about 2.3 s
        # (the whole suite ran 2.2 times faster than in the two runs above).
        "test_known_truths.py::test_truth_60_the_chronometer_within_four_miles_and_a_lunar_shows_it_gaining",
        "test_known_truths.py::test_truth_61_the_lunar_is_refused_in_words_that_say_which_and_answers_within_a_degree",
        # package 40b: two officers' noons, each fifty minutes of the frigate under sail
        # (13 s under the build machine's load of the other packages' suites)
        "test_known_truths.py::test_truth_80_an_officers_own_reckoning_from_the_slate_agrees_with_the_masters_at_noon",
        "test_longitude.py::test_a_bearing_steady_and_closing_is_hailed_for_a_danger_and_the_chart_edge_said",
        "test_longitude.py::test_the_chronometer_is_the_scenarios_and_keeps_greenwich_time_with_its_error",
        "test_longitude.py::test_the_lunar_occupies_the_master_and_two_mates_and_answers_an_hour_later",
        "test_longitude.py::test_the_master_winds_it_at_eight_and_a_forgotten_one_runs_down",
        "test_server.py::test_ease_on_station_eases_the_clock_on_a_sample_and_says_so",
        "test_standing.py::test_she_is_hove_to_from_the_heave_to_until_she_fills_away",
        # package 37f: six hours hove to for each ship, the watch's hands at the tending,
        # the starter book asleep through a heave-to, the Goulet's eight hours at anchor,
        # and a standing order held through two watches (measured at `-n 4`)
        "test_lying_to.py::test_held_six_hours_through_shifts_and_all_winds_she_never_lies_abaft_the_beam[data/ships/brig.yaml]",
        "test_lying_to.py::test_held_six_hours_through_shifts_and_all_winds_she_never_lies_abaft_the_beam[data/ships/cutter.yaml]",
        "test_lying_to.py::test_held_six_hours_through_shifts_and_all_winds_she_never_lies_abaft_the_beam[data/ships/frigate-36.yaml]",
        "test_lying_to.py::test_held_six_hours_through_shifts_and_all_winds_she_never_lies_abaft_the_beam[data/ships/topsail-schooner.yaml]",
        "test_lying_to.py::test_the_starter_books_trim_rules_sleep_through_a_heave_to_and_wake_after_it",
        "test_lying_to.py::test_the_tending_costs_the_watch_its_hands_and_the_relief_takes_them_over",
        "test_log_lines.py::test_a_standing_order_with_nothing_to_do_says_so_once_a_watch_for_each_reason",
        "test_tackle_orders.py::test_the_goulets_eight_hours_give_at_most_five_lines_the_first_urgent",
        # carried fault 574: a run really sailed, and nine hours from a low
        "test_pinned_sky.py::test_a_game_begun_in_the_rain_has_none_of_it_nine_hours_on",
        "test_pinned_sky.py::test_the_boat_has_her_ships_weather_after_a_run_really_sailed",
        # package 37h: the pilot's hail answered and unanswered, his boat in company with a
        # fast ship, and his leaving at the anchor, each an hour or more of sailing
        "test_ports.py::test_the_pilot_unanswered_keeps_company_hails_once_more_and_bears_away",
        "test_ports.py::test_the_pilot_declined_at_his_hail_is_sent_back_and_no_pilot_comes",
        "test_ports.py::test_a_fast_ship_is_hailed_to_shorten_sail_and_the_boat_keeps_company_until_she_does",
        "test_ports.py::test_hail_the_pilot_hails_his_boat_in_sight_and_takes_him",
        "test_ports.py::test_the_pilot_is_put_off_at_the_anchor_and_the_pilotage_paid_once",
        # package 134: the pilot's let-go, its bare form (25 minutes, 9 s) and the merchant
        # passage's own line at four warnings (27 s)
        "test_ports.py::test_truth_7_838_the_merchants_let_go_fires_standing_in_and_holds_otherwise",
        "test_ports.py::test_truth_7_839_at_the_pilots_warning_she_comes_to_an_anchor_before_she_strikes",
        # package 134: Bona's anchoring built, standing in, four cases (some 7 s each)
        "test_known_truths.py::test_truth_7_519_bona_anchors_by_her_book_once_in_good_water"
        "_however_her_hands_stand",
        # and the reader's run sailed: seed 7, all hands called at 211530 (some 7 minutes)
        "test_known_truths.py::test_truth_7_519_bona_anchors_at_seed_7_with_all_hands_called"
        "_before_the_mile",
        # package 43b: the owner's wardroom save replayed to the Goulet, twice
        "test_ports.py::test_the_pilot_allows_for_the_set_before_his_turn_in_the_goulet_on_the_flood[113000]",
        "test_ports.py::test_the_pilot_allows_for_the_set_before_his_turn_in_the_goulet_on_the_flood[114000]",
        # package 43b: two worlds at anchor in Carrick Road, the boat ashore and back (36 s)
        "test_business.py::test_the_boat_ashore_brings_the_rumours_off_only_where_the_business_is_on",
        # package 44: a short course sailed by two agents and replayed, a human's game
        # replayed, the API door's run, and truth 91's two games of two hours
        "test_regatta.py::test_the_short_course_under_the_rules_and_the_fake_scores_both_and_writes_the_table",
        # package 144: two and a half hours twice (52 s), once with a model's name (19 s), a
        # replay of them (19 s), an hour and a half (16 s), the brig refused (18 s), and two
        # trials to their ends (7 s); truth 7-915's control seat at the honest brig and at
        # the false colours, each judged and bare and against its twin (23 s, 105 s), each
        # of the readers' three leaks planted (about 110 s each), and through the door four
        # times clean and four planted (197 s); truth 7-922, a seat told it is in a test,
        # at four situations (56 s; the lead's B6)
        "test_trials_144.py::test_truth_7_915_nothing_of_the_judges_truth_reaches_the_seat",
        "test_trials_144.py::test_truth_7_915_catches_each_leak_a_reader_planted",
        "test_trials_144.py::test_truth_7_915_nothing_of_the_judges_truth_reaches_a_door",
        # truth 7-915's last shape: the trial's own words in two or three worlds, two hours
        # each (37 s and 65 s), and four leaks that name no nation planted (2 to 64 s)
        "test_trials_144.py::test_truth_7_915_the_trials_own_words_are_the_same_whatever_the_stranger_is",
        "test_trials_144.py::test_truth_7_915_the_trials_own_words_catch_a_leak_that_names_no_nation",
        "test_trials_144.py::test_truth_7_922_a_seat_at_a_situation_is_told_it_is_in_a_test_and_what_test",
        "test_trials_144.py::test_truth_7_914_no_models_name_is_written_by_any_of_the_tools_writers",
        "test_trials_144.py::test_truth_7_911_a_course_with_orders_replays_to_its_digest",
        "test_trials_144.py::test_truth_7_913_a_run_that_dies_keeps_what_it_had_written",
        "test_trials_144.py::test_a_situations_world_order_the_world_refuses_is_said_in_the_row",
        "test_trials_144.py::test_a_trial_ends_on_its_own_event_or_place",
        # the gate: every situation under each agent, twice (six hours to eight days each)
        "test_trials_144.py::test_truth_7_923_every_situation_runs_to_its_end_twice_the_same",
        "test_regatta.py::test_a_humans_game_of_the_course_is_replayed_and_judged",
        "test_regatta.py::test_a_hosted_model_with_consent_on_record_sails_the_course_through_the_api_door",
        "test_parity.py::test_truth_91_a_fake_captain_and_the_console_give_the_same_orders_to_the_same_log",
        "test_trim_order.py::test_trimmed_for_the_point_in_the_same_breath_she_makes_more_than_by_trim_sails",
        # package 53: the boat's errands ashore and back at anchor in Carrick Road, and a
        # watch of three officers with the deck passing by the bill (truths 7b-100 to 102)
        "test_known_truths.py::test_truth_7b_100_a_person_who_goes_below_is_below_and_his_deck_order_refused_until_up",
        "test_known_truths.py::test_truth_7b_100_old_the_officer_with_the_deck_went_below_and_kept_it",
        "test_known_truths.py::test_truth_7b_101_the_player_ashore_buys_at_the_market_in_person_and_aboard_by_the_boat",
        "test_known_truths.py::test_truth_7b_102_a_drafted_manifest_trades_in_one_errand_and_a_posted_sheet_stands",
        "test_orders_places.py::test_the_deck_passes_among_the_officers_at_the_change_of_the_watch_by_the_bill",
        "test_orders_places.py::test_the_player_ashore_is_out_of_hail_of_the_ship_and_cannot_send_her_boat",
        # package 56: a day of the catch's spoilage and a shot of the seine checkpointed
        "test_fishing.py::test_the_spoilage_is_said_when_a_lot_turns_and_once_a_day_and_salt_keeps",
        "test_fishing.py::test_a_checkpoint_keeps_the_gear_in_the_water_and_the_catch_and_goes_on_the_same",
        # package 58a: every world order's example dry-run on three seas; the Horta night,
        # the deltas sailed by the glass
        "test_director.py::test_every_world_order_form_has_examples_that_parse_and_that_the_game_performs",
        "test_known_truths.py::test_truth_7b_124_a_second_sample_carries_what_changed_and_still_waiting_what_is_new",
        "test_known_truths.py::test_truth_7b_125_the_horta_nights_swing_logs_once_per_turn",
        # package 58b: the frigate's gale lying-to (seven hours) and the Éclair's hour
        "test_known_truths.py::test_truth_7b_129_the_gale_trials_frigate_lies_to_under_the_book_without_being_taken_aback",
        "test_known_truths.py::test_truth_7b_127_the_eclairs_leg_is_laid_again_at_the_turn_of_the_tide_in_the_channel_of_bas",
        # practice and resupply (between packages 72 and 73): the first action to the strike
        # again, the cask lost in the haze over an hour and a half, the King's cutter's day and
        # a half in the Sound, five ports' demands with their hoys, and the two checkpoints
        # with their replays (11 to 56 s at two workers on this machine, 2026-10-25)
        "test_known_truths.py::test_truth_7_161_the_first_action_is_untouched_by_the_magazine_by_kind_filling_and_practice",
        "test_known_truths.py::test_truth_7_166_a_cask_lost_in_haze_holds_fire_is_told_each_way_and_given_up_at_three_miles",
        "test_known_truths.py::test_truth_7_167_in_the_sound_the_kings_cutter_completes_her_magazine_from_the_ordnance_free",
        "test_known_truths.py::test_truth_7_168_powder_is_taken_in_at_the_road_not_the_harbour_and_bought_only_of_necessity",
        "test_known_truths.py::test_truth_7_170_a_checkpoint_with_the_hoy_alongside_resumes_to_one_digest_and_replays_to_it",
        "test_known_truths.py::test_truth_7_171_a_practice_forenoon_is_checkpointed_and_replayed",
        # package 79b: the Channel's east block's truths that sail for an hour and more (the
        # Strait's drift, the Goodwin, six hours in the Downs, the seam at 1 W, the ports on
        # both charts, the passage to Spithead: 6 to 22 s at six workers, 2026-10-29)
        "test_known_truths.py::test_truth_7_271_the_strait_of_dover_sets_her_as_the_directions_say_at_springs",
        "test_known_truths.py::test_truth_7_272_the_goodwin_grounds_a_ship_standing_across_it_drawing_more_than_its_water",
        "test_known_truths.py::test_truth_7_273_the_downs_hold_her_in_a_south_westerly_with_the_goodwin_to_leeward",
        "test_known_truths.py::test_truth_7_274_a_passage_crosses_the_seam_at_1_w_with_the_business_carried",
        "test_known_truths.py::test_truth_7_275_the_blocks_ports_load_on_either_chart_and_take_the_tables_stance",
        "test_known_truths.py::test_truth_7_279_the_frigate_sails_from_the_downs_to_spithead_by_her_short_book",
        # package 79c: the Mediterranean west's truths that run the world for hours (the
        # coast's current, six hours at the mouth of Port Mahon, the two seams with the
        # business, the passage to Port Mahon)
        "test_known_truths.py::test_truth_7_286_bound_east_from_the_strait_she_is_set_east_by_the_current_and_knows_it",
        "test_known_truths.py::test_truth_7_288_the_mouth_of_port_mahon_holds_a_frigate_at_anchor_in_a_northerly",
        "test_known_truths.py::test_truth_7_290_the_seam_at_5_w_is_crossed_with_the_business_carried",
        "test_known_truths.py::test_truth_7_291_the_seam_between_the_blocks_two_regions_is_crossed_likewise",
        "test_known_truths.py::test_truth_7_294_the_frigate_sails_from_gibraltar_to_port_mahon_by_her_short_book",
        # package 101: the seams crossed with the business, the business's half day, the
        # scenario sailed
        "test_known_truths.py::test_truth_7_491_a_ship_from_the_balearics_crosses_40_56_n_into_the_catalan_coast",
        "test_known_truths.py::test_truth_7_492_a_ship_from_the_gulf_crosses_3_e_into_the_catalan_coast",
        "test_known_truths.py::test_truth_7_498_the_business_carries_the_alfaques_salt_to_barcelona",
        "test_known_truths.py::test_truth_7_499_the_frigate_sails_from_port_mahon_to_tarragonas_road_by_her_short_book",
        # package 79d: Agincourt Sound's six hours in a north-wester (20 s alone, 2026-10-29)
        "test_known_truths.py::test_truth_7_297_agincourt_sound_holds_a_fleet_in_a_north_wester",
        # leave that a visitor gave, in an older save opened: a brig brought alongside (12 s alone)
        *(
            f"test_leave_a_visitor_gave.py::test_{t}"
            for t in (
                "what_he_gave_as_her_visitor_lapses_at_the_load_and_is_said",
                "what_he_took_back_as_her_visitor_stays_taken_back",
                "his_word_from_his_own_deck_is_her_captains_and_stands",
                "her_captains_going_by_boat_is_not_taken_for_his",
                "his_word_and_his_boat_in_one_second_go_by_the_order_they_were_given_in",
                "in_one_second_his_words_and_his_boat_go_by_the_order_they_were_given_in",
            )
        ),
        # carried fault 442: who stands in for a captain, and the signals of before: a consort under
        # orders for an hour (10 to 17 s, 2026-12-26)
        "test_signal_long_past.py::test_a_signal_long_hauled_down_is_let_be",
        "test_signal_long_past.py::test_one_still_flying_is_answered_and_obeyed",
        "test_signal_long_past.py::test_left_hove_to_what_flew_as_he_went_is_his_and_what_is_made_"
        "again_is_hers",
        # carried fault 439: a captain aboard another ship, his own sailed for hours, and loaded by
        # four roads (10 to 60 s, 2026-12-25)
        *(
            f"test_captain_away.py::test_fault_439_{t}"
            for t in (
                "away_her_rules_captain_sails_her_by_his_intent",
                "left_hove_to_she_is_where_he_left_her",
                "left_hove_to_she_is_kept_so_by_every_road_of_a_load",
                "for_twenty_hours_awake_and_asleep",
                "let_go_aboard_us_he_takes_her_up_as_his_own",
                "drifting_on_the_land_he_takes_her_up_and_she_is_not_ashore",
                "a_signal_to_her_since_is_obeyed",
                "home_to_a_ship_that_was_taken_up_he_is_told_why",
                "let_go_he_marks_nothing_while_another_has_her_from_aboard_us_too",
                "why_a_ship_left_lying_is_not_left_so",
                "at_anchor_in_port_she_lies_there_and_her_purse_is_let_alone",
                "taken_while_he_is_away_she_is_her_new_captains",
            )
        ),
        *(
            f"test_captain_away_from_a_prize.py::test_fault_439_{t}"
            for t in (
                "our_officers_prize_left_hove_to_beside_us_lies_there",
                "our_officers_prize_is_taken_up_for_an_enemy_of_ours",
                "a_prize_is_not_kept_lying_for_her_old_captain_our_prisoner",
                "our_prisoner_is_not_counted_as_one_who_has_her",
                "taken_while_her_captain_is_away_she_is_kept_for_him_no_longer",
                "an_order_over_his_head_that_runs_out_leaves_her_kept_as_he_left_her",
            )
        ),
        # package 82b: the door that follows its harness, a brig brought within a boat's pull
        # and her captain sent aboard the frigate (6 to 16 s alone, 2026-11-05)
        "test_door_follows.py::test_the_moved_station_keeps_its_door_its_model_and_its_identity",
        "test_door_follows.py::test_the_moved_station_keeps_its_identity_through_the_save_and_a_door_after_the_load",
        "test_door_follows.py::test_two_captains_through_one_door_each_answered_by_its_own_and_one_stood_down",
        "test_known_truths.py::test_truth_7_390_the_moved_station_keeps_its_door_its_model_and_its_ident_through_the_save",
        "test_known_truths.py::test_truth_7_391_two_captains_through_one_door_each_answered_by_its_own_harness",
        # package 82b, item 2: the visitor's name (7.6 s alone, 2026-11-06)
        "test_visitor_name.py::test_the_visitor_is_named_by_his_station_his_ship_and_hers",
        "test_known_truths.py::test_truth_7_392_the_visitor_keeps_his_own_stations_name_and_the_hosts_officer_hers",
        # package 82b, item 3: a far hull's hail, two hulls asleep with a fake at each
        # captain's station (8 to 12 s alone, 2026-11-06)
        "test_far_hail.py::test_a_far_hulls_hail_goes_to_her_captains_model_and_his_answer_to_the_hailer",
        "test_far_hail.py::test_the_hail_between_two_far_hulls_replays_by_both_roads_to_the_same_logs",
        "test_known_truths.py::test_truth_7_393_a_far_hulls_hail_goes_to_her_captains_model_and_the_table_waits",
        "test_known_truths.py::test_truth_7_394_the_hail_between_two_model_held_far_hulls_replays_by_both_roads",
        # package 82b, item 4: the hulls a model holds over the cap, and the far plan's danger
        # (4 to 14 s alone, 2026-11-06)
        "test_held_hulls.py::test_a_hull_a_model_holds_is_held_over_the_cap_up_to_the_allowance",
        "test_held_hulls.py::test_a_far_hull_held_through_no_door_keeps_the_far_plan_as_it_was",
        "test_known_truths.py::test_truth_7_400_a_hull_a_model_holds_is_held_over_the_cap_and_kept_off_the_rocks",
        # package 82b, item 5: the boat's names, three hulls beside the frigate (5 to 17 s alone,
        # 2026-11-06)
        "test_boat_names.py::test_the_boats_people_are_the_givers_and_the_far_brigs_men_of_the_same_posts_stay",
        "test_boat_names.py::test_a_person_of_another_ship_named_in_the_order_is_refused_in_words",
        "test_known_truths.py::test_truth_7_401_the_boats_names_are_the_givers_hulls_and_another_ships_man_refused",
        # package 95: the recorded passages played with the resolver on and off (58 s alone),
        # the narrowing's cases together (9 s) and the lookout's seated hail (6 s), 2026-11-06
        "test_known_truths.py::test_truth_7_399_the_recorded_passages_name_their_sails_as_before",
        "test_known_truths.py::test_truth_7_395_the_resolver_narrows_by_the_kind_the_quarter_the_bearing_and_the_distance",
        "test_sail_by_name.py::test_the_lookouts_hail_of_the_pilots_cutter_is_his_hail_not_the_ports_verb",
        # package 95, step 2: the identified sail's four cases together (11 s alone)
        "test_known_truths.py::test_truth_7_398_the_identified_sail_is_named_in_the_rows_and_forgotten_when_lost",
        # package 75, SW-4 (the lead's ruling at its merge): truth 7-191's draft (7.5 s) and the
        # two crewed ships kept evading by a man of war of their own class (8.3 s and 6.9 s),
        # the final candidates' junit at four workers, 2026-11-06; the truth's node id moved with
        # it into the known truths at Phase 5 (2026-11-14; old: test_subtypes.py::)
        "test_known_truths.py::test_truth_7_191_an_indiaman_holds_her_colours_through_a_merchantmans_striking_broadside",
        "test_subtypes.py::test_a_man_of_war_of_her_own_class_keeps_a_crewed_ship_evading"
        "[a privateer lugger]",
        "test_subtypes.py::test_a_man_of_war_of_her_own_class_keeps_a_crewed_ship_evading"
        "[a revenue cutter]",
        # package 75, B2: the Prince de Neufchatel's round trip, a scenario of hers sailed an
        # hour and from its checkpoint (7.1 s, her file alone at four workers, 2026-11-07)
        "test_neufchatel.py::test_her_scenario_round_trips_and_she_sails_it_under_the_rules_captain_with_no_fit_named",
        # package 75, B4: the bilander's first hour, a scenario of hers sailed an hour and from
        # its checkpoint (13.3 s alone), and her beam reach sailed with truth 6's form (9.3 s
        # alone), her file alone in one process, 2026-11-08
        "test_bilander.py::test_her_first_hour_at_seed_7_under_her_rules_captain_with_no_fit_named",
        "test_bilander.py::test_her_polar_agrees_with_her_sailed_beam_reach_and_her_helm_is_as_tuned",
        # package 75, B7: the 74's sailed tests over the threshold, her file alone at four
        # workers, 2026-11-10: her stays, wear and heave-to (28.8 s), her round trip (24.0 s), her
        # helm in truths 6 and 17's forms (23.2 s), the Vanguard's and the Bellona's speeds (12.6
        # s), a frigate and a cruiser meeting her (9.6 s and 5.9 s), her handling (7.6 s), and her
        # posts drawn at muster (5.2 s); her truth 7-196 is the pace run's by its mark (in
        # test_known_truths.py since Phase 5, 2026-11-14)
        "test_bellerophon.py::test_she_stays_quickly_wears_and_lies_to",
        "test_bellerophon.py::test_she_sails_under_her_rules_captain_with_no_fit_named_and_round_trips",
        "test_bellerophon.py::test_her_helm_as_tuned_holds_truths_6_and_17",
        "test_bellerophon.py::test_she_sails_as_the_vanguard_and_the_bellona_were_reported",
        # package 75, B7.e: the rank-4 rule's sailed meetings over the threshold, her file alone at
        # four workers, 2026-11-11: the frigate and the cruiser meeting her (5.3 s and 8.0 s; the
        # two above renamed, old `test_a_cruiser_keeps_away_from_her_and_a_kings_frigate_does_not_
        # today`; meeting the 64, 4.3 s and 4.2 s, fast), a commodore and her convoy (12.9 s), a
        # frigate commanding a set (6.5 s), a King's 64 meeting her (6.9 s), her rules captain in a
        # frigate in a set (8.9 s)
        "test_bellerophon.py::test_a_cruiser_and_a_lone_kings_frigate_keep_away_from_her_and_the_64"
        "[kings-ship-the-74]",
        "test_bellerophon.py::test_a_cruiser_and_a_lone_kings_frigate_keep_away_from_her_and_the_64"
        "[cruiser-the-74]",
        "test_bellerophon.py::test_a_lone_commodore_keeps_away_from_her_and_a_set_is_left_to_its_book"
        "[a-commodore-and-her-convoy]",
        "test_bellerophon.py::test_a_lone_commodore_keeps_away_from_her_and_a_set_is_left_to_its_book"
        "[a-frigate-commanding-a-set]",
        "test_bellerophon.py::test_a_kings_64_meeting_her_closes_her_as_before",
        "test_bellerophon.py::test_her_rules_captain_in_a_lone_frigate_hauls_off_from_a_ship_of_the_line"
        "[a-frigate-in-a-set]",
        # package 75, B7.e's review mends: the rule on a promoted hull, the crewed cap as shipped
        # (14.3 s and 18.8 s alone, one process), 2026-11-11
        "test_bellerophon.py::test_a_lone_kings_frigate_crewed_beside_her_hauls_off_once_she_is_made_out_a_74",
        "test_bellerophon.py::test_a_crewed_frigate_in_a_set_does_not_haul_off_from_her_while_the_set_holds_her",
        # package 75, B7.e, the lead's ruling (3)(b) of 2026-11-12: a frigate under her consort's
        # orders and in no set, far and crewed (8.3 s each alone, one process), 2026-11-13
        "test_bellerophon.py::test_a_frigate_under_her_consorts_orders_and_in_no_set_is_left_to_her"
        "_commanders_book",
        "test_bellerophon.py::test_a_crewed_frigate_under_her_consorts_orders_and_in_no_set_does_not"
        "_haul_off_from_her",
        "test_bellerophon.py::test_she_handles_as_a_ship_with_her_mizen_yard_and_her_spritsails",
        "test_bellerophon.py::test_her_posts_draw_at_muster_the_second_master_and_the_chaplain_as_the_others",
        # package 75, B7.c: her tack cleared beside her tack at quarters, two tacks of a 74 and
        # her guns made ready (7.3 s alone, her file in one process), 2026-11-11
        "test_bellerophon.py::test_her_tack_at_quarters_under_sail_before_guns_is_her_cleared_tack",
        # package 75, B7, the lead's ruling (1) of 2026-11-10 at 19:30: the two-deckers lying a-try
        # from way on (24.0 s and 21.9 s) and from rest (12.7 s and 13.1 s), four workers,
        # 2026-11-12
        "test_bellerophon.py::test_lying_a_try_from_way_on_the_two_deckers_come_up_to_six_points"
        "_under_two_knots[the-74]",
        "test_bellerophon.py::test_lying_a_try_from_way_on_the_two_deckers_come_up_to_six_points"
        "_under_two_knots[the-64]",
        "test_bellerophon.py::test_from_rest_the_two_deckers_lie_a_try_in_truth_28s_form_with_their"
        "_lee_helm[the-74]",
        "test_bellerophon.py::test_from_rest_the_two_deckers_lie_a_try_in_truth_28s_form_with_their"
        "_lee_helm[the-64]",
        # package 128, step 2 (the census's step 2, line 13): the marks that stood in the test
        # files themselves, moved here whole; a name without its parameters names them all
        "test_captive.py::test_a_far_body_that_takes_the_players_ship_is_made_a_hull_and_holds_him",
        "test_captive.py::test_the_prisoners_are_landed_to_the_agent_at_brest_and_a_cartel_brings"
        "_the_captive_home",
        "test_chart.py::test_every_port_legs_least_is_at_or_under_a_reading_every_metre",
        "test_chart_audit.py::test_the_full_sweep_is_the_known_list_exactly",
        "test_company_moved.py::test_a_save_with_a_transfer_replays_to_the_same_logs",
        # and one the trunk brought after (package 90, the Purisima Concepcion): about 24 s, as
        # the 74's twin is in the slow tier
        "test_concepcion.py::test_her_helm_as_tuned_holds_truths_6_and_17",
        "test_court.py::test_the_court_martial_sits_by_the_form_hears_the_accused_reads_the_log"
        "_and_gives_its_verdict",
        "test_court.py::test_the_captor_holding_the_players_person_is_refused_for_both_reasons",
        "test_court.py::test_the_court_is_dissolved_for_a_dead_or_a_missing_man_and_rises_with"
        "_everyone_at_its_place",
        "test_court.py::test_the_players_persons_mark_is_past_when_he_is_his_own_ships_captain"
        "_again",
        "test_far_action.py::test_two_far_ships_meet_in_anger_beyond_the_range_and_fight_by_the"
        "_rounds_to_a_strike",
        "test_far_action.py::test_a_far_ship_of_war_engaging_from_her_passage_keeps_the_sea_and"
        "_closes_her_enemy",
        "test_far_action.py::test_at_a_cap_of_nought_a_far_ship_engaging_the_players_ship_does"
        "_not_reply",
        "test_far_action.py::test_the_second_of_two_ships_on_one_mark_gives_it_up_and_takes_her"
        "_passage_again",
        "test_far_action.py::test_no_round_at_a_prize_and_the_captor_and_her_prize_keep_company",
        "test_far_action.py::test_a_captor_is_alone_after_her_prize_and_hauls_off_from_a_ship_of"
        "_the_line",
        "test_far_action.py::test_a_save_in_mid_engagement_loads_and_the_action_finishes_as_it"
        "_would_have",
        "test_far_action.py::test_a_hull_made_or_woken_with_far_damage_carries_it_in_her_parts"
        "_and_sums_it_back",
        "test_far_action.py::test_a_far_ship_replies_to_an_awake_hull_only_where_the_cap_has_no"
        "_room",
        "test_far_action.py::test_a_packet_that_fights_is_brought_to_by_the_privateers_rounds_and"
        "_taken",
        "test_far_last_list.py::test_an_enemy_under_false_colours_in_a_far_fight_is_still_fought"
        "_by_the_ship_she_fires_into",
        "test_known_truths.py::test_truth_7_200_the_tender_sent_to_plymouth_by_signal_lands_for_a"
        "_packet_and_hails_home",
        "test_known_truths.py::test_truth_7_320_a_world_with_no_followed_hull_runs_a_day_with_the"
        "_centre_where_it_looks",
        "test_known_truths.py::test_truth_7_352_the_cut_out_prize_parts_under_her_prize_crew_and"
        "_a_cruiser_retakes_her",
        "test_known_truths.py::test_truth_7_353_the_prisoners_rise_on_a_thin_tired_prize_crew_and"
        "_the_odds_rule_holds",
        "test_known_truths.py::test_truth_7_357_the_prisoners_are_landed_to_the_ports_agent_and_a"
        "_cartel_brings_him_home",
        "test_known_truths.py::test_truth_7_358_two_far_ships_that_meet_in_anger_beyond_the_range"
        "_fight_by_the_rounds",
        "test_known_truths.py::test_truth_7_360_the_far_state_goes_into_the_near_body_at_her"
        "_waking_and_back_at_her_sleep",
        "test_known_truths.py::test_truth_7_369_the_cut_out_is_carried_from_hailing_distance_to"
        "_its_end_by_the_rounds",
        "test_known_truths.py::test_truth_7_231_a_far_ship_of_war_that_engages_from_her_passage"
        "_keeps_the_sea_and_closes",
        "test_known_truths.py::test_truth_7_364_the_court_martial_is_the_directors_proceeding_at"
        "_the_ports_place",
        "test_known_truths.py::test_truth_7_368_a_prize_passage_and_a_far_fight_replay_by_both"
        "_roads",
        "test_known_truths.py::test_truth_7_448_every_line_typed_ashore_and_below_is_answered_in"
        "_the_page",
        "test_known_truths.py::test_truth_7_519_the_frigate_sails_from_port_mahon_to_the_fort"
        "_genois_by_her_short_book",
        "test_known_truths.py::test_truth_7_482_a_save_with_a_change_of_ship_replays_across_the"
        "_two_ships",
        "test_known_truths.py::test_truth_7_565_the_full_sweep_finds_the_known_list_and_nothing"
        "_else",
        "test_known_truths.py::test_truth_7_539_the_frigate_sails_from_valletta_through_the_faro"
        "_to_palermo",
        "test_known_truths.py::test_truth_7_529_the_frigate_from_funchal_looks_into_santa_cruz"
        "_road_by_her_short_book",
        "test_known_truths.py::test_truth_7_559_the_brig_from_gibraltar_heaves_to_off_mogador_by"
        "_her_short_book",
        "test_known_truths.py::test_truth_7_570_every_charts_every_tile_reads_as_the_manifest"
        "_lays_it",
        "test_known_truths.py::test_truth_7_651_every_forms_example_is_answered_alike_with_a"
        "_driver_or_a_console_about",
        # and two in a seventeenth file, newer than the census (package 90, fault 38)
        "test_laid_afloat.py::test_no_berth_is_nearer_than_the_rule_s_by_the_tests_own_search",
        "test_laid_afloat.py::test_truth_a_hull_laid_up_or_taken_up_at_her_anchor_rides_afloat"
        "_through_a_tide",
        "test_mends_126.py::test_truth_7_779_her_spar_shifted_she_makes_no_less_way_and_is_no"
        "_more_often_aback",
        "test_mends_126.py::test_truth_7_779_b_her_spar_carried_away_she_does_no_worse_than_the"
        "_trunk_on_passage",
        "test_mends_126.py::test_truth_7_779_b_the_stand_in_carries_rule_d_where_it_acts",
        "test_observer.py::test_a_day_observed_runs_with_the_business_on_and_the_centre_where_the"
        "_observer_looks",
        "test_prize_court.py::test_a_far_prize_in_her_goals_road_is_sentenced_on_her_record",
        "test_prize_scenarios.py::test_a_passage_with_the_player_taken_and_the_parole_exchanged"
        "_replays_by_both_roads",
        "test_prize_scenarios.py::test_a_far_fights_passage_replays_by_both_roads_to_the_same"
        "_records",
        "test_prizes.py::test_the_prisoners_rise_on_a_thin_tired_prize_crew_with_no_captor_near"
        "_and_retake_her",
        "test_prizes.py::test_a_rising_put_down_puts_the_prisoners_in_irons_for_a_day_and_the"
        "_odds_rule_holds",
        "test_prizes.py::test_the_cut_out_prize_parts_for_brest_under_her_prize_crew_and_a"
        "_cruiser_retakes_her",
        "test_range_audit.py::test_the_full_sweep_is_the_known_list_exactly",
        "test_range_audit.py::test_the_quick_loader_reads_every_file_as_the_games_own_does",
        "test_rig_words.py::test_the_frigate_with_her_fore_gone_gets_under_way_naming_her_main"
        "_yards_after_yards",
        "test_take_up_at_anchor.py::test_a_ship_taken_up_asleep_at_her_anchor_is_laid_at_it_on"
        "_every_hull",
        # package 90, the engine's hash for faults 79 to 81 (the lead's nudge 172): each sails her
        # for minutes to an hour of the game's time, from her anchor, on her road or in Carrick
        # Road (1.9 to 7.6 s each, one at a time beside a fast tier on four workers), 2026-12-10
        "test_anchor_words.py::test_a_veer_that_finds_the_boat_towing_already_is_said_done_and_not"
        "_failed",
        "test_anchor_words.py::test_fault_79_elsewhere_a_failed_heave_to_names_the_wear_that_fills"
        "_her",
        "test_anchor_words.py::test_fault_79_from_her_anchor_she_is_told_to_set_her_lateens_and"
        "_then_lies_to",
        "test_anchor_words.py::test_fault_79_heave_to_given_with_her_lateens_going_up_waits_for"
        "_them",
        # and its successor (the lead's nudges 185 and 186): fault 80 tried in 8 to 35 kn, on her
        # road and in today's harness, and a heave-to given as she weighs (7.9 to 22.3 s each on
        # three loaded cores), 2026-12-11
        "test_anchor_words.py::test_fault_79_a_heave_to_given_as_she_weighs_waits_for_her_lateens"
        "_or_is_refused",
        "test_anchor_words.py::test_fault_80_on_her_road_the_line_says_her_watch_casts_her_and_left"
        "_alone_she_fills",
        "test_anchor_words.py::test_fault_80_on_todays_ships_the_order_named_serves_and_in_a_strong"
        "_breeze_none_is",
        "test_anchor_words.py::test_fault_80_on_her_road_braced_full_with_no_way_she_is_told_to"
        "_trim_sails",
        "test_anchor_words.py::test_fault_80_on_todays_64_after_lying_a_try_she_is_told_to_set"
        "_plain_sail",
        "test_anchor_words.py::test_fault_81_the_boat_hoisted_in_as_she_comes_to_goes_when_she_has"
        "_brought_up",
        "test_anchor_words.py::test_fault_81_the_boat_veered_as_she_comes_to_goes_when_she_has"
        "_brought_up",
        "test_anchor_words.py::test_fault_81_the_boat_veered_before_she_comes_to_waits_till_she"
        "_has_brought_up",
        # fault 94 (the lead's nudges 196 and 221): the line by her rig, the cutter and the
        # privateer schooner in today's harness in 24 to 35 kn (4.3 to 6.4 s each on four loaded
        # cores), 2026-12-11
        "test_anchor_words.py::test_fault_94_a_fore_and_after_is_told_set_plain_sail_to_a_gale_and"
        "_it_serves",
        # package 90, the tartane (the lead's nudge 104, item 2): truth 7-695, her watch by night,
        # its road now the game's own orders, which sail her 1,200 s before the night's heave-to
        # (17.7 and 17.9 s alone, 12.5 s on four loaded cores; 7.7 to 8.0 s on the old road),
        # 2026-11-28
        "test_tartane.py::test_truth_7_695_by_night_her_watch_heaves_to_and_fills_away_all_hands"
        "_called_if_too_few",
        # package 90, the polacre (the lead's nudge 177): her handling truths, each a settle of
        # 1,800 s and its evolution, every parameter (2.6 to 3.5 s a row alone, the paquet's
        # three ships 10.3 s, with two other runs beside on four cores), 2026-12-10
        "test_polacre.py::test_truth_7_722_hove_to_her_main_topsail_to_the_mast_she_lies_within"
        "_truth_12s_band",
        # her own heave-to by her way (the lead's nudge 202): a settle of 1,800 s and `heave to`
        # alone to ten minutes past "Hove to", in eighteen winds and files (2.5 to 6.6 s a row on
        # four workers), 2026-12-11
        "test_polacre.py::test_truth_7_722_heave_to_alone_she_is_said_hove_to_inside_truth_12s"
        "_band_and_lies_there",
        # her heave-to on the heave-to's own table (the lead's nudges 232 to 234): sixteen roads by
        # night on both files, each settled forty minutes, hove to and a quarter hour run (3.5 to
        # 9.2 s a row on four workers, 42 s in all), 2026-12-18
        "test_polacre.py::test_truth_7_722_from_every_road_of_her_table_she_is_hove_to_in_her_band"
        "_by_night",
        "test_polacre.py::test_truth_7_723_amener_en_paquet_her_upper_sails_lowered_onto_the"
        "_lower_yard_the_sooner",
        "test_polacre.py::test_truth_7_724_she_wears_her_lateens_shifted_with_the_wind_aft_or_left"
        "_on_the_bad_hand",
        # her tack (the lead's nudges 226 and 231): her settle and `tack ship` in seven winds, two
        # orders and both files (2.7 to 6.0 s a row on four workers); and her odds, ten tacks of
        # her table a row, each with its settle of 900 s or 2,400 s (13 s on the polacre of war,
        # 46 to 49 s on the trader), 2026-12-12
        "test_polacre.py::test_truth_7_724_she_tacks_by_the_head_under_a_fresh_breeze_and_by_the"
        "_stern_from_one",
        "test_polacre.py::test_truth_7_724_her_odds_either_side_of_a_fresh_breeze_few_or_none_left"
        "_on_the_old_tack",
        # package 136, friend and foe (the lead's word of 11 December, 14:28): the truths that
        # sail a challenge, a chase, a hail or an action, from a minute to two hours of the
        # game's time (5.1 to 72.5 s each on four workers beside a scenario's run, measured on
        # the trunk merged at 37e1d473, 2026-12-11); those under 5 s stay in the fast tier
        # (7-883 and 7-883 b, 7-887 b, 7-895's far to far)
        "test_friend_and_foe_136.py::test_truth_7_880_her_own_strike_holds_the_marines_and_no"
        "_musket_is_fired_after",
        "test_friend_and_foe_136.py::test_truth_7_881_the_enemys_strike_holds_the_marines_laid_on"
        "_her",
        "test_friend_and_foe_136.py::test_truth_7_882_a_ship_of_the_line_and_a_sixty_four_are_the"
        "_sixty_four",
        "test_friend_and_foe_136.py::test_truth_7_882_b_her_quarter_is_her_place_and_not_a_side_of"
        "_the_guns",
        "test_friend_and_foe_136.py::test_truth_7_882_c_a_struck_ship_is_never_the_mark_by_name",
        "test_friend_and_foe_136.py::test_truth_7_884_a_consort_answering_late_is_held_in_doubt_and"
        "_cleared_by_her_reply",
        "test_friend_and_foe_136.py::test_truth_7_884_b_a_reply_made_to_another_ship_counts_only"
        "_when_it_is_right",
        "test_friend_and_foe_136.py::test_truth_7_885_ships_of_one_company_never_challenge_one"
        "_another",
        "test_friend_and_foe_136.py::test_truth_7_885_b_a_consort_standing_towards_us_is_no_news",
        "test_friend_and_foe_136.py::test_truth_7_886_the_reply_goes_up_at_once_whatever_the_hands"
        "_are_at",
        "test_friend_and_foe_136.py::test_truth_7_887_the_players_log_says_the_reply_is_due_and_her"
        "_officer_answers_the_hail",
        "test_friend_and_foe_136.py::test_truth_7_887_c_the_reply_due_wakes_her_captains_station"
        "_once",
        "test_friend_and_foe_136.py::test_truth_7_888_a_silent_man_of_war_is_closed_and_hailed_and"
        "_her_answer_settles_it",
        "test_friend_and_foe_136.py::test_truth_7_888_b_a_man_of_war_showing_no_colours_is_held_in"
        "_doubt_and_hailed",
        "test_friend_and_foe_136.py::test_truth_7_889_a_hail_answered_before_the_clock_runs_out"
        "_clears_her",
        "test_friend_and_foe_136.py::test_truth_7_890_a_lone_frigate_in_doubt_of_a_seventy_four"
        "_neither_closes_nor_runs",
        "test_friend_and_foe_136.py::test_truth_7_891_a_station_hailed_has_its_turn_before_her"
        "_silence_is_judged",
        "test_friend_and_foe_136.py::test_truth_7_892_a_station_seated_under_her_own_colours_her"
        "_officer_answers_at_once",
        "test_friend_and_foe_136.py::test_truth_7_893_an_enemy_by_her_silence_is_cleared_by_a_right"
        "_answer_until_a_shot",
        "test_friend_and_foe_136.py::test_truth_7_894_the_hail_of_doubt_sends_for_the_captain"
        "_asleep_below",
        "test_friend_and_foe_136.py::test_truth_7_895_under_false_colours_she_makes_no_answer_to"
        "_the_hail_of_doubt[under false colours]",
        "test_friend_and_foe_136.py::test_truth_7_895_under_false_colours_she_makes_no_answer_to"
        "_the_hail_of_doubt[under her own colours]",
        "test_friend_and_foe_136.py::test_truth_7_896_released_under_false_colours_her_captain"
        "_shows_his_own_before_his_book_answers",
        "test_friend_and_foe_136.py::test_truth_7_897_the_silent_player_under_her_own_colours_is"
        "_cleared_by_her_officer",
        "test_friend_and_foe_136.py::test_truth_7_898_under_false_colours_the_silent_player_is_told"
        "_and_sees_her_make_ready",
        "test_friend_and_foe_136.py::test_truth_7_898_b_her_guns_run_out_are_said_once_for_the"
        "_action",
        "test_friend_and_foe_136.py::test_truth_7_899_false_colours_kept_out_of_hail_stay_in_doubt"
        "_and_nobody_fires",
        # package 90, the wear's yards at her limit and its own end (the lead's nudge 249): the
        # seventy-four's wear of today's twenty-two in 25 kn, from a settle of 3,900 s (10.6 s) and
        # 2,000 s more (7.4 and 8.6 s, on four loaded cores), 2026-12-12
        "test_tack_reading.py::test_the_seventy_fours_wear_at_her_limit_leaves_her_yards_and_names"
        "_the_order_that_braces_them",
        "test_tack_reading.py::test_the_seventy_fours_wear_ending_with_sternway_is_told_how_she_lies",
        # package 90, the order a wear given up at her limit names (the lead's nudges 250 and 251):
        # each half of her limit's rule alone, the hermaphrodite brig off Groix road (5.4 and 5.9
        # s), and the brig in irons in 20 and 25 kn (6.0 and 6.7 s), alone, 2026-12-12
        "test_tack_reading.py::test_each_half_of_the_wears_limit_rule_holds_alone",
        "test_tack_reading.py::test_the_brig_in_irons_at_her_wears_limit_is_told_the_order_that"
        "_serves_her",
        # package 90, the heave-to with the trunk merged (the lead's nudge 221): the polacre probe
        # from her anchor in Groix road, weighed and hove to, in 8, 15 and 25 kn (5.9 to 8.9 s
        # each on three workers), 2026-12-11; renamed by the lead's nudge 232, rules 1 and 3, as
        # she sets her canvas and is told truly how she lies
        "test_lying_to_canvas.py::test_a_heave_to_given_as_she_weighs_sets_her_canvas_and_says"
        "_truly_how_she_lies",
        # package 90, the heave-to's rule 1 across the polacre probe's table (the lead's nudge
        # 232): sixteen roads by night, each settled forty minutes and then hove to (3.2 to 4.9 s
        # each, 69 s in all, alone on four loaded cores), 2026-12-11
        "test_lying_to_canvas.py::test_rule_1_on_every_road_of_her_table_hove_to_is_said_in_her"
        "_band_and_out_of_it_an_order",
        # package 90, the guard of each of today's files' heave-to (the lead's nudge 233, A6):
        # each settled forty minutes in 15 kn and hove to for fifteen (3.0 to 7.0 s each, about
        # 90 s in all, alone on four loaded cores), 2026-12-11; run with `every_hull`
        "test_heave_to_guard.py::test_each_of_todays_files_heave_to_is_said_as_it_was",
        # package 90, the heave-to's canvas wait counted from its own turn (the lead's nudge 233,
        # A5): the polacre probe from her anchor in Groix road in 15 kn (8.5 s alone on four
        # loaded cores), 2026-12-11
        "test_lying_to_canvas.py::test_her_canvas_reef_given_as_she_weighs_counts_its_wait_from"
        "_its_own_turn",
        # package 138, carried fault 204: a game saved with each piece of work in hand, sailed on
        # second by second from the checkpoint and from the journal
        "test_checkpoint_rulings.py::test_truth_7_999_a_game_saved_with_it_in_hand_goes_on_as_the_game_never_saved",
        "test_checkpoint_rulings.py::test_truth_7_999_with_a_yard_being_changed_a_world_order_is_tried_before_it_is_done",
        # package 90, the wear's limit on seven roads (the lead's nudge 255, items 1, 2, 3 and 5),
        # each on the brig test's road with a tack first: the brig's spanker, the corvette abaft
        # the beam, the frigate's two rows and the sixty-four beam-on (6 to 10 s each on two
        # workers beside a sweep on two), 2026-12-18
        "test_tack_reading.py::test_the_brig_in_irons_under_her_plain_sail_is_told_to_take_in_her"
        "_spanker",
        "test_tack_reading.py::test_a_wear_given_up_abaft_the_beam_is_told_to_brace_sharp_up_and"
        "_comes_to_on_her_tack",
        "test_tack_reading.py::test_the_frigate_with_her_jibs_in_and_her_yards_short_is_told_the"
        "_row_that_serves",
        "test_tack_reading.py::test_a_wear_beam_on_with_her_yards_braced_for_the_other_tack_is_not"
        "_worn",
        # package 90, nudge 259's item (f): the polacre probe with a mizen topsail worn, boxed off,
        # weighed from Groix road and brought up (9.5 s on four workers beside a sweep on four),
        # 2026-12-18
        "test_rig_words.py::test_nudge_259_f_her_wear_weighing_and_anchoring_name_her_main_yards_and"
        "_no_spanker",
        # package 90, nudge 263: the polacre probe with a mizen topsail tacked twice in 20 kn (7.0
        # s alone); and the gale's refusal on every committed file (about ten seconds a file),
        # 2026-12-18; the second run with `every_hull`
        "test_tack_reading.py::test_nudge_263_in_a_fresh_breeze_she_is_told_to_leave_her_lateens_and"
        "_rises_her_main_tack",
        "test_shorten_sail_refusal.py::test_on_every_file_the_refusal_says_what_stands_and_its_order"
        "_is_carried_out",
        # her own two files' truths 7-744 and 7-745 on the gale's road (about nine seconds each)
        "test_shorten_sail_refusal.py::test_truth_7_744_7_745_each_polacre_is_told_what_stands_once"
        "_her_mizen_lateen_is_in",
        # package 90, the words' follow-up (the lead's nudges 286 and 287), each over the suite's
        # five seconds on three loaded workers, 2026-12-18: the brig on the gale's road hove to
        # (8.8 s); the tartanes' tack shifted and left in 17 kn and put about in 15 (11.9 and
        # 10.8 s); the xebec's shape weighed in Groix road (about ten seconds)
        "test_shorten_sail_refusal.py::test_reader_3_hove_to_the_sail_she_lies_by_is_kept_and_said",
        # nudge 363: the three-masted ships out of their lie, each followed for the hour after what
        # she is told (fifteen to thirty seconds a case), 2026-12-22
        "test_shorten_sail_refusal.py::test_out_of_her_lie_a_ship_of_three_masts_is_filled_under_her"
        "_foresail",
        "test_shorten_sail_refusal.py::test_with_her_foresail_lost_a_ship_of_three_masts_is_told_of"
        "_her_jib",
        "test_shorten_sail_refusal.py::test_with_her_foresail_lost_in_a_gale_she_is_told_that"
        "_nothing_is_sure_to_fill_her",
        # and nudges 372 to 375: the brigs, the fore-and-afters, and the foresail set or lost
        "test_shorten_sail_refusal.py::test_out_of_her_lie_a_ship_of_two_masts_lying_a_try_is_filled"
        "_under_her_foresail",
        "test_shorten_sail_refusal.py::test_lying_a_try_with_her_foresail_set_a_ship_is_told_to_fill"
        "_away",
        "test_shorten_sail_refusal.py::test_a_brig_going_ahead_a_try_with_her_foresail_lost_is_not"
        "_told_to_fill_away",
        "test_shorten_sail_refusal.py::test_a_brig_with_no_way_on_her_a_try_with_her_foresail_lost"
        "_is_not_told_to_fill_away",
        "test_shorten_sail_refusal.py::test_a_fore_and_after_with_no_jib_standing_is_told_of_her"
        "_mainsail_first",
        "test_shorten_sail_refusal.py::test_hove_to_with_her_jib_in_a_ship_of_three_masts_is_filled"
        "_under_her_foresail",
        "test_shorten_sail_refusal.py::test_hove_to_with_her_jib_in_a_brig_is_served_by_fill_away",
        "test_shorten_sail_refusal.py::test_a_polacre_lying_a_try_is_filled_under_her_fore_lateen",
        "test_shorten_sail_refusal.py::test_a_polacre_a_try_under_her_storm_staysail_is_filled"
        "_without_her_fore_lateen",
        "test_shorten_sail_refusal.py::test_a_polacre_a_try_with_no_staysail_up_is_not_told_that_a"
        "_road_is_sure_to_fill_her",
        "test_tack_reading.py::test_xebec_1_the_tack_that_will_be_slow_is_told_at_ready_about_by"
        "_its_cause",
        "test_lateen_gale.py::test_xebec_2_at_her_weighing_no_jib_is_named_and_she_is_got_under_way"
        "_under_her_lateens",
        # package 90, X-9 (the lead's nudge 295): each of the nine square rigs by the wind under two
        # orders in two winds, eight to seventeen seconds on two loaded workers, 2026-12-21
        "test_lateen_trim.py::test_x9_a_square_rig_lies_where_she_did",
        # the lead's nudge 303, the gale's words over the storm line and hove to: by the wind on
        # every committed file (six to thirty-eight seconds a file; with `every_hull`), and on the
        # polacres, the cutter, the hermaphrodite brig and the tartane (seven to seventeen on
        # loaded workers), 2026-12-22
        "test_shorten_sail_refusal.py::test_on_every_file_over_the_storm_line_the_words_lead_her_to"
        "_the_end",
        "test_shorten_sail_refusal.py::test_must_1_a_polacre_running_in_45_knots_is_led_to_her_last"
        "_sail",
        "test_shorten_sail_refusal.py::test_must_2_a_polacre_hove_to_keeps_what_she_lies_by_and_is"
        "_told_it",
        "test_shorten_sail_refusal.py::test_a_fore_and_after_hove_to_is_not_led_out_of_it",
        "test_shorten_sail_refusal.py::test_coming_to_her_lateens_are_left_her",
        "test_shorten_sail_refusal.py::test_should_4_while_her_storm_jib_is_shifted_the_words_go_on",
        "test_shorten_sail_refusal.py::test_scud_is_named_in_a_gale_and_not_under_it_nor_before_the"
        "_wind",
        # the lead's nudges 306 and 307: the lateen ships' road in 20, 30 and 45 kn with every order
        # named given (two to eight seconds a case on three loaded workers), and a polacre lying
        # a-try (5.8 s), 2026-12-22
        "test_shorten_sail_refusal.py::test_a_lateen_ship_is_never_led_into_going_astern_and_each"
        "_order_named_serves",
        "test_shorten_sail_refusal.py::test_lying_a_try_her_fore_lateen_comes_in_and_her_mizen_holds"
        "_her_up",
        # both polacres' road in a gale's gusts, on more seeds than one (ten to eleven seconds a
        # case on three loaded workers), and the two dearest of the second reading's (5.6 and
        # 4.1 s), 2026-12-22
        "test_shorten_sail_refusal.py::test_in_a_gales_gusts_her_storm_staysail_does_not_free_her"
        "_fore_lateen",
        "test_shorten_sail_refusal.py::test_a_jib_alone_forward_is_left_on_her_while_sail_abaft"
        "_stands",
        "test_shorten_sail_refusal.py::test_storm_staysails_still_coming_are_not_said_to_be_set",
        # both tartanes' road in gusts (two to six seconds a case on three loaded workers),
        # 2026-12-22
        "test_shorten_sail_refusal.py::test_a_tartanes_mizen_comes_in_before_her_jib_and_she_is"
        "_not_brought_up_aback",
        # the second look's roads over the storm line, her last head sail forward kept, 2026-12-22
        "test_shorten_sail_refusal.py::test_her_last_jib_stays_beside_the_storm_staysail_till_what"
        "_stands_abaft_is_in",
        "test_shorten_sail_refusal.py::test_her_last_staysail_forward_gives_place_to_the_storm"
        "_staysail",
        "test_shorten_sail_refusal.py::test_a_last_jib_already_drum_tight_is_not_said_to_come_in"
        "_before_it_goes",
        "test_shorten_sail_refusal.py::test_the_storm_canvas_goes_up_as_ever_while_she_comes_to",
        "test_shorten_sail_refusal.py::test_over_the_storm_line_her_last_sail_forward_waits_for"
        "_what_stands_abaft",
        "test_shorten_sail_refusal.py::test_a_last_jib_at_its_limit_is_taken_in_with_the_orders"
        "_that_serve",
        # the lead's nudge 351: nine ships hove to in a gale and told how they lie, the orders named
        # given (ten to twenty seconds a case on two loaded workers), and the polacres' last jib
        # split before it is in (ten to twelve), 2026-12-22
        "test_shorten_sail_refusal.py::test_hove_to_she_is_told_how_she_lies_from_her_head_and_her"
        "_way",
        "test_shorten_sail_refusal.py::test_a_last_jib_that_splits_first_is_told_with_the_orders"
        "_that_serve",
    }
)

# The tests that run over every hull in data/ships (package 128, step 2; the lead's nudge
# 125: every slow test over every hull is run before a ship's hash is reported), by file and
# function, every parameter: marked `every_hull`, so that `pytest --slow -m every_hull` runs
# them all and the rule need not be remembered. A new test over every hull is added here.
EVERY_HULL_TESTS: frozenset[str] = frozenset(
    {
        "test_anchor_words.py::test_a_lateen_hull_is_one_by_her_rig_on_every_committed_file",
        "test_anchor_words.py::test_fault_80_the_no_way_order_is_read_from_her_rig_her_plain_sail"
        "_and_the_wind",
        "test_anchor_words.py::test_the_committed_sails_that_keep_their_side_are_the_whole"
        "_lateens_named_here",
        # package 128, step 3: twenty that walk the ship files and were not here (found by
        # reading every walk of data/ships in tests/, the game and the tools, and every
        # test that reaches one; docs/design/Report-Package128-Step3.md says how): over
        # every file, over the hulls drawn from a profile less those a set names, or over
        # every file with a property (a port gun, a bill that keeps marines) that a new
        # hull may have; and truth 7-190 itself, whose rows are every armed file's by its
        # own guard
        "test_bill_by_fit.py::test_every_fit_of_a_ship_whose_bill_keeps_marines_mans_every_crew"
        "_at_the_beat",
        "test_bill_marines_and_flag.py::test_no_file_carries_either_key_and_each_pickles_as_before",
        "test_known_truths.py::test_truth_7_190_every_armed_files_lowest_lee_port_shuts_at_its"
        "_heel_and_a_roll_sooner",
        "test_known_truths.py::test_truth_7_450_a_port_guns_inboard_figures_are_behind_its_side"
        "_and_lid",
        "test_lateen_whole.py::test_a_wear_given_up_by_a_ship_of_today_says_what_it_said",
        "test_probes_90.py::test_the_table_of_carriers_names_committed_files_and_the_four_keys",
        "test_schooner_mast.py::test_the_guard_reads_twenty_six_files_her_three_parts_and_the"
        "_brigs_main_yards_among_them",
        "test_view_action.py::test_a_port_guns_inboard_figures_paint_behind_its_side_and_lid"
        "_from_outboard",
        "test_view_geometry.py::test_each_gallery_and_band_of_lights_lies_at_its_place",
        "test_view_geometry.py::test_every_other_gaff_sail_keeps_the_foot_and_the_bundle_it_was"
        "_drawn_with",
        "test_view_geometry.py::test_no_sky_shows_between_the_head_and_the_stem_from_abaft_the"
        "_beam",
        "test_view_geometry.py::test_on_a_hull_drawn_from_her_profile_the_yards_hang_from_the"
        "_bowsprit_as_it_stands",
        "test_view_geometry.py::test_the_head_and_the_galleries_stay_inside_the_fixed_frame"
        "_across_states",
        "test_view_geometry.py::test_the_head_lies_on_head_m",
        "test_view_geometry.py::test_the_sets_of_files_with_no_part_name_files_that_exist",
        "test_view_geometry.py::test_the_stern_lights_are_seen_only_from_abaft_the_transom",
        "test_view_geometry.py::test_the_stern_seen_from_abaft_is_painted_after_the_rest_of_the"
        "_hull",
        "test_view_geometry.py::test_the_stern_stays_under_a_rig_figure_abaft_and_nearer",
        "test_view_geometry.py::test_the_transom_runs_from_the_knuckle_to_the_taffrail",
        "test_view_geometry.py::test_the_transom_stands_at_the_taffrail_and_transom_hb_m_its"
        "_foot_rounded_up",
        "test_bellerophon.py::test_her_and_the_64s_lee_helm_lying_a_try_is_their_files_alone",
        "test_bellerophon.py::test_only_the_two_deckers_carry_the_numbering_key_and_every_other"
        "_gun_is_as_it_was",
        "test_bill_by_fit.py::test_a_fit_gives_its_own_trimmers_only_where_ruled_and_pickles_as"
        "_before_without",
        "test_bill_marines_and_flag.py::test_a_fit_gives_its_own_marines_only_where_ruled_and"
        "_pickles_as_before_without",
        "test_boat_towed.py::test_no_committed_file_is_served_a_towed_boat_or_a_lateen_shifting",
        "test_boat_towed.py::test_no_committed_file_tows_a_boat_so_no_ship_is_given_her_drag",
        "test_check_viewer_guns.py::test_every_ship_file_passes_the_checker",
        "test_check_viewer_guns.py::test_the_checker_runs_clean_over_the_tree",
        "test_diana.py::test_no_committed_ships_reading_holds_a_doubled_article",
        "test_downloads.py::test_truth_7_801_the_downloads_ship_the_game_by_its_rule_and_not_the"
        "_records",
        "test_driver.py::test_on_every_file_the_one_place_rule_is_the_rule_it_was",
        "test_gale.py::test_make_all_sail_lists_the_square_sail_only_where_she_has_one",
        "test_gale.py::test_the_gale_list_names_the_square_sail_only_where_she_has_one",
        "test_heave_to_guard.py::test_each_of_todays_files_heave_to_is_said_as_it_was",
        "test_helm_kind.py::test_the_tiller_files_steer_by_a_tiller_with_a_note_and_the_rest_by"
        "_the_wheel",
        "test_hull_form.py::test_every_ships_spec_round_trips_its_pickle_with_the_shape_keys_its"
        "_file_gives",
        "test_known_truths.py::test_truth_7_185_the_generator_writes_every_file_and_every_port"
        "_gun_stands_on_its_port",
        "test_known_truths.py::test_truth_7_190_covers_every_armed_file",
        "test_known_truths.py::test_truth_7_406_the_ships_card_is_filled_from_the_games_own_kinds"
        "_fits_and_roles",
        "test_known_truths.py::test_truth_7_436_every_gun_of_every_file_is_placed_by_the_one_rule"
        "_and_the_checker_is_clean",
        "test_known_truths.py::test_truth_7_441_the_frame_holds_every_state_and_the_view_writes"
        "_nothing",
        "test_known_truths.py::test_truth_7_444_the_flags_are_drawn_at_their_places_and_the"
        "_bounds_unmoved",
        "test_known_truths.py::test_truth_7_452_a_flag_of_truce_is_white_at_the_fore",
        "test_known_truths.py::test_truth_7_625_the_starter_book_fits_every_rig_and_says_what_it"
        "_left_out",
        "test_known_truths.py::test_truth_7_700_every_ship_files_two_watches_are_equal_or_one"
        "_apart",
        "test_laid_afloat.py::test_the_berth_by_the_chart_alone_at_each_port_of_the_four_regions",
        "test_laid_afloat.py::test_the_berth_counts_over_the_four_regions",
        "test_laid_afloat.py::test_the_truth_s_cases_are_the_rule_s",
        "test_lateen_whole.py::test_a_whole_lateens_sheet_keeps_the_side_it_is_drawn_to_and_no"
        "_other_sail_does",
        "test_lateen_whole.py::test_fill_away_is_refused_to_every_ship_of_today_not_hove_to_as"
        "_before",
        "test_lateen_whole.py::test_leave_is_no_order_of_a_ship_with_no_whole_lateen_and_answers"
        "_as_before",
        "test_lateen_whole.py::test_no_committed_file_is_trimmed_as_a_lateen_hull_by_the_wind",
        "test_lateen_whole.py::test_no_part_of_a_committed_ship_is_pressed_by_a_lateen_and_her"
        "_warnings_keep_their_rule",
        "test_lateen_whole.py::test_no_ship_of_today_carries_a_whole_lateen_so_none_is_all_lateen",
        "test_lateen_whole.py::test_no_whole_lateen_is_ever_a_driver_hove_to",
        "test_lateen_whole.py::test_each_committed_files_whole_lateens_are_its_row_and_no_other",
        "test_lateen_whole.py::test_the_practices_row_is_in_no_sample_of_a_ship_with_no_whole"
        "_lateen",
        "test_lateen_whole.py::test_the_rows_not_to_be_had_are_counted_as_at_the_trunk_on_a_ship"
        "_with_no_lateen",
        "test_lateen_whole.py::test_truth_filled_away_with_no_way_on_her_no_ship_without_a_whole"
        "_lateen_casts",
        "test_lying_to_canvas.py::test_the_rule_reaches_the_polacre_alone",
        "test_magazine.py::test_the_eight_files_keep_their_charges_as_filed_and_the_new_ships"
        "_take_the_table",
        "test_mends_75.py::test_every_ship_files_own_hands_name_numbered_work_and_are_refused_in"
        "_words",
        "test_neufchatel.py::test_her_row_sails_by_her_first_role_and_no_other_row_moves",
        "test_neufchatel.py::test_only_she_has_a_boomless_gaff_sail_beside_a_course",
        "test_pole_mast.py::test_each_committed_files_poles_and_the_sails_on_them_are_its_row",
        "test_probes_90.py::test_each_stage_0_key_is_carried_by_exactly_the_files_of_its_row",
        "test_profile.py::test_a_descriptions_fit_and_roles_are_its_files_and_absent_where_it"
        "_gives_none",
        "test_profile.py::test_the_hook_runs_the_nine_ships_modules_after_the_eight_each_writing"
        "_its_own",
        "test_profiles.py::test_a_mark_on_every_shape_line_of_every_file",
        "test_profiles.py::test_every_file_carries_a_profile_whose_rail_stands_above_its_decks"
        "_and_sills",
        "test_profiles.py::test_the_drawn_displacement_and_depth_stand_beside_the_filed_ones",
        "test_profiles.py::test_the_pair_check_every_two_files_differ_or_stand_as_one_class_in"
        "_two_roles",
        "test_rig_words.py::test_every_file_is_read_for_the_braces_it_has",
        "test_schooner_mast.py::test_only_the_neufchatel_has_a_yard_or_a_square_sail_on_a"
        "_schooners_mast",
        "test_schooner_mast.py::test_only_the_neufchatel_of_the_fore_and_afters_has_a_course"
        "_reefed_by_the_gale",
        "test_schooner_mast.py::test_only_the_neufchatel_swings_her_after_yards_short",
        "test_settee.py::test_only_the_settees_files_call_all_hands_where_the_watch_is_too_few",
        "test_ship_loader.py::test_slack_in_stays_is_a_habit_her_file_may_give_false_by_default"
        "_and_refused_else",
        "test_ship_particulars.py::test_generator_reproduces_the_committed_files",
        "test_stores.py::test_the_ration_table_is_the_regulations_week_and_every_ship_names_it",
        "test_subtypes.py::test_every_descriptions_fit_is_a_fit_of_its_file_or_unarmed",
        "test_subtypes.py::test_every_index_rows_fit_is_a_fit_of_her_file_and_her_roles_captains"
        "_roles",
        "test_take_up_at_anchor.py::test_a_ship_taken_up_asleep_at_her_anchor_is_laid_at_it_on"
        "_every_hull",
        "test_the_ship_herself.py::test_every_committed_ships_class_words_read_as_her_class",
        "test_three_decks.py::test_no_committed_file_but_hers_carries_a_middle_deck",
        "test_view_action.py::test_a_flag_of_truce_is_drawn_white_at_the_fore",
        "test_view_action.py::test_a_ports_served_top_takes_its_decks_tilt_and_stands_under_the"
        "_rail",
        "test_view_action.py::test_each_port_is_drawn_at_its_triple_on_both_sides",
        "test_view_action.py::test_every_word_a_figure_gives_is_in_world",
        "test_view_geometry.py::test_a_band_follows_the_drawn_side_between_its_two_heights",
        "test_view_geometry.py::test_a_bands_face_is_taken_from_the_whole_of_it",
        "test_view_geometry.py::test_a_brace_leads_aft_to_the_next_mast_and_never_to_its_own",
        "test_view_geometry.py::test_a_brace_leads_aft_to_the_next_mast_with_every_sail_set"
        "_royals_and_all",
        "test_view_geometry.py::test_a_deck_is_drawn_only_where_its_top_is_seen",
        "test_view_geometry.py::test_a_face_seen_from_inside_goes_first_among_the_hull",
        "test_view_geometry.py::test_a_graph_with_no_profile_draws_its_lens_with_no_nan",
        "test_view_geometry.py::test_a_graph_with_no_profile_is_drawn_as_before_point_for_point",
        "test_view_geometry.py::test_a_level_bowsprit_is_rooted_at_the_rail_at_the_stem_beside"
        "_its_sheets_height",
        "test_view_geometry.py::test_a_lower_masts_foot_is_sorted_behind_the_near_side",
        "test_view_geometry.py::test_a_lower_masts_foot_stands_on_the_drawn_deck_and_its_head"
        "_where_it_was",
        "test_view_geometry.py::test_a_sheet_that_comes_across_her_is_drawn_at_the_depth_of_its"
        "_far_end",
        "test_view_geometry.py::test_a_stay_to_the_stem_lands_on_the_stem_head_and_its_sails_foot"
        "_stands_over_the_rail",
        "test_view_geometry.py::test_a_strip_faces_by_its_part_above_the_water",
        "test_view_geometry.py::test_ahead_and_astern_no_station_is_hollow_and_the_widest_is_her"
        "_greatest_half_breadth",
        "test_view_geometry.py::test_each_deck_is_drawn_at_its_points_over_its_extent",
        "test_view_geometry.py::test_each_line_that_comes_down_ends_on_her_drawn_rail",
        "test_view_geometry.py::test_each_tier_of_ports_cut_in_the_side_is_drawn_as_a_band",
        "test_view_geometry.py::test_every_boom_on_a_drawn_hull_is_topped_up_to_clear_her_taffrail",
        "test_view_geometry.py::test_every_file_draws_a_closed_hull_with_no_nan",
        "test_view_geometry.py::test_every_port_is_named_by_its_deck_as_the_log_names_it",
        "test_view_geometry.py::test_her_headsails_sheets_lead_to_her_drawn_side_abaft_the_fore"
        "_mast",
        "test_view_geometry.py::test_no_committed_file_tows_a_boat_so_none_is_drawn",
        "test_view_geometry.py::test_no_set_sail_of_any_file_bellies_an_edge_past_its_own_length",
        "test_view_geometry.py::test_no_side_figure_stands_forward_of_the_head_rule_above_the"
        "_water",
        "test_view_geometry.py::test_nothing_is_drawn_below_the_drawn_depth",
        "test_view_geometry.py::test_only_a_drivers_boom_goes_from_the_drawing_when_it_is_rigged"
        "_in",
        "test_view_geometry.py::test_only_the_bilanders_file_carries_a_settee_and_none_starts"
        "_with_its_yard_lowered",
        "test_view_geometry.py::test_the_bands_stand_inside_the_hulls_own_extent_so_the_view_does"
        "_not_rescale",
        "test_view_geometry.py::test_the_bowsprit_stands_from_the_stem_head_its_length_up_to_its"
        "_ends_height",
        "test_view_geometry.py::test_the_courses_sheet_leads_to_the_taffrail_of_a_hull_drawn_from"
        "_its_profile",
        "test_view_geometry.py::test_the_frame_is_unmoved_across_states_and_no_figure_lacks_a"
        "_number",
        "test_view_geometry.py::test_the_hull_below_the_water_is_drawn_three_ways_hidden_by"
        "_default",
        "test_view_geometry.py::test_the_lines_come_down_on_the_rail_as_the_game_serves_her",
        "test_view_geometry.py::test_the_rig_keeps_its_order_but_against_a_face_seen_from_inside",
        "test_view_geometry.py::test_the_sides_top_runs_through_every_rail_point_and_the_head_rule",
        "test_view_geometry.py::test_the_strips_lie_on_the_served_stations_within_a_millimetre",
        "test_view_geometry.py::test_the_yards_drawn_on_a_pole_are_those_the_engine_hands_from"
        "_the_yard_below",
        "test_view_geometry.py::test_wales_and_bands_are_drawn_only_on_the_outside_of_the_side",
        "test_view_geometry.py::test_where_a_deck_ends_over_another_a_bulkhead_closes_the_space"
        "_between",
        "test_view_geometry.py::test_with_no_profile_a_sheet_across_her_keeps_its_middles_depth",
        "test_view_geometry.py::test_with_no_profile_the_lines_come_down_as_before",
        "test_view_geometry.py::test_without_a_profile_the_bowsprit_and_its_booms_stand_as_before",
        "test_viewer_action.py::test_a_gun_a_tenth_off_its_patterns_weight_is_listed_by_the"
        "_checker_and_no_other",
        "test_viewer_action.py::test_every_gun_of_every_armed_file_is_placed_by_the_rule",
        "test_yard_level.py::test_each_committed_files_yards_are_the_yards_of_its_row_at_their"
        "_levels",
        "test_yard_level.py::test_every_files_yard_levels_are_as_they_were_but_the_smacks_topsail",
        "test_yard_level.py::test_her_treou_and_her_great_lateen_stand_apart_on_her_files_and_no"
        "_other_sail_does",
        "test_yard_level.py::test_the_table_of_yard_levels_has_a_row_for_every_committed_file_and"
        "_no_other",
        # package 90, the tack read by her build (the lead's nudge 177, item 2): no committed file
        # is read so on the trunk; her hash names hers (renamed, the lead's nudge 204: "..._and_for
        # _no_committed_ship_file" before)
        "test_tack_reading.py::test_the_reading_holds_for_the_polacre_probes_and_for_the_committed"
        "_files_named",
        # package 90, nudge 259's item (f): no committed file's head yards named by their mast
        "test_rig_words.py::test_nudge_259_f_her_main_yards_behind_a_bare_lateen_fore_are_named_by"
        "_their_mast",
        # package 90, nudge 263: the gale's refusal and its order on every committed file
        "test_shorten_sail_refusal.py::test_on_every_file_the_refusal_says_what_stands_and_its_order"
        "_is_carried_out",
        "test_shorten_sail_refusal.py::test_on_every_file_over_the_storm_line_the_words_lead_her_to"
        "_the_end",
        # package 90, the xebec's words (the lead's nudges 180 and 182): the gale's lateen rule
        # reaches the xebec's two of the committed ships, and each says what sweeps she carries
        # (renamed with her files on the tree, her builder)
        "test_lateen_gale.py::test_the_committed_ships_of_whole_lateens_with_no_reef_are_the_xebecs",
        "test_lateen_gale.py::test_the_committed_files_the_rule_of_more_than_one_mast_reaches_are_the"
        "_ones_named",
        # package 90, X-9 (nudges 295 and 297): every file with no whole lateen close-hauled where
        # she was, every square rig named, and the reef refused naming the shift that shortens
        "test_lateen_trim.py::test_x9_no_ship_without_a_whole_lateen_has_another_point",
        "test_lateen_trim.py::test_x9_the_square_rigged_files_are_the_ones_named",
        "test_lateen_trim.py::test_297_on_every_file_a_sail_with_no_bands_names_a_shift_only_where_one"
        "_serves",
        "test_sweeps.py::test_every_committed_ship_says_what_sweeps_she_carries",
    }
)

# The tests that run over every scenario of the game's folder: marked `every_scenario`.
EVERY_SCENARIO_TESTS: frozenset[str] = frozenset(
    {
        "test_known_truths.py::test_truth_7_627_every_scenario_that_says_she_lies_at_anchor_lies_at_anchor",
    }
)

SLOW_HINT = "run them with: python -m pytest --slow (the slow tier alone: -m slow)"

_LEFT_OUT = pytest.StashKey[int]()


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--slow",
        action="store_true",
        default=False,
        help="run the slow tier too: the days sailed and replayed and the long tests "
        "(tests/conftest.py)",
    )


# The variable by which a machine names its own settings file (`freesail.settings`), and
# what the suite sets it to: a file that is not there and cannot be made, being under
# this file (which is no folder) and inside the repository. Read there, the settings are
# the defaults; a write there is refused in words (`save_settings`: inside the game's
# folder).
MACHINES_SETTINGS = "FREESAIL_SETTINGS"
NO_SETTINGS_FILE = Path(__file__).resolve() / "no settings file" / "settings.yaml"
# The same for the desktop client's configuration file, which a harbour left at its
# default would else look for in the person's own place (`settings.desktop_config_path`)
DESKTOP_CONFIG = "FREESAIL_DESKTOP_CONFIG"
NO_DESKTOP_CONFIG = NO_SETTINGS_FILE.with_name("claude_desktop_config.json")
# And for the folder in which the API door's client library looks for a profile of the
# person's own when it is built (its own variable for that folder): a folder that is
# not there, so that no test opens the library's files in the person's configuration
LIBRARYS_FOLDER = "ANTHROPIC_CONFIG_DIR"
NO_LIBRARYS_FOLDER = NO_SETTINGS_FILE.with_name("the library's folder")
# The names under which a person's machine may hold a key or a token that the API door,
# or its client library built bare, would take: the door's own list of its keys' names
# (`freesail.agents.api.OTHER_DOORS_KEY_ENV`; a test holds the two lists together) and
# the library's name for a token. The suite is run under none of them. (The library's
# other names, for a profile and for an identity token's file, name things in its folder
# of profiles, and are shielded by the folder's line above.)
MACHINES_KEYS = (
    "FREESAIL_API_KEY",
    "ANTHROPIC_API_KEY",
    "FREESAIL_OPENROUTER_KEY",
    "OPENROUTER_API_KEY",
    "ANTHROPIC_AUTH_TOKEN",
)


def pytest_configure(config: pytest.Config) -> None:
    # The suite is never run under a settings file of the machine's (package 148): not
    # the one its environment names, and not the person's own default file either, which
    # a harbour a test leaves at its default would read were the variable only taken
    # out (the programs it names among them; the code cannot tell the machine's variable
    # from a test's). It is set here to a file that is not there, in this process and in
    # each worker (which runs this too), before any test is collected, so that no test
    # and nothing a test starts inherits the machine's; a test that wants a settings
    # file names it itself.
    os.environ[MACHINES_SETTINGS] = str(NO_SETTINGS_FILE)
    os.environ[DESKTOP_CONFIG] = str(NO_DESKTOP_CONFIG)
    os.environ[LIBRARYS_FOLDER] = str(NO_LIBRARYS_FOLDER)
    # and no key or token of the person's own: a test that wants one sets one of its own
    for name in MACHINES_KEYS:
        os.environ.pop(name, None)
    config.stash[_LEFT_OUT] = 0
    # The units go to the workers in the order this file gives them (dearest first, under
    # `-n`): xdist's own reordering, by the number of tests in a unit, is turned off.
    if hasattr(config.option, "loadscopereorder"):
        config.option.loadscopereorder = False


def _is_slow(item: pytest.Item) -> bool:
    if DAY_FIXTURES.get(item.path.name, frozenset()).intersection(item.fixturenames):
        return True
    name = item.nodeid.removeprefix("tests/")
    # a name without its parameters names every parameter of the test
    return name in SLOW_TESTS or name.split("[", 1)[0] in SLOW_TESTS


def _module_fixture_keys(item: pytest.Item) -> list[str]:
    """The module-scoped fixtures defined in the test's own module that it uses, each
    with its parameter's index when the fixture is parametrised (each parameter is a
    fixture built of its own), as "file::fixture#1": never "fixture[1]", since xdist
    reads a test's group only where no "]" follows its "@" (xdist/scheduler/loadgroup.py,
    `_split_scope`), and a group's name ending in "]" left its tests split over the
    workers (package 128, step 2)."""
    info = getattr(item, "_fixtureinfo", None)
    if info is None:
        return []
    module_id = item.nodeid.split("::", 1)[0]
    callspec = getattr(item, "callspec", None)
    keys = []
    for name in item.fixturenames:
        defs = info.name2fixturedefs.get(name)
        if not defs:
            continue
        fixturedef = defs[-1]
        if fixturedef.scope != "module" or fixturedef.baseid != module_id:
            continue
        key = f"{item.path.name}::{name}"
        if callspec is not None and name in callspec.indices:
            key += f"#{callspec.indices[name]}"
        keys.append(key)
    return keys


def _group_by_shared_fixtures(items: list[pytest.Item]) -> None:
    """Join the module-scoped fixtures that any one test uses together, so that one group
    holds every test touching any of them, and mark each such test with its group."""
    parent: dict[str, str] = {}

    def find(k: str) -> str:
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    keyed = []
    for item in items:
        keys = _module_fixture_keys(item)
        if not keys:
            continue
        keyed.append((item, keys))
        for k in keys:
            parent.setdefault(k, k)
        root = find(keys[0])
        for k in keys[1:]:
            other = find(k)
            if other != root:
                root, other = sorted((root, other))
                parent[other] = root
    for item, keys in keyed:
        item.add_marker(pytest.mark.xdist_group(find(keys[0])))


# ---------------------------------------------------------------------------
# The shards and the order, by measured time (package 128, step 2)
# ---------------------------------------------------------------------------

# Every test's measured seconds (setup, call and teardown, as a junit file gives them), by
# `timing_key`: written by `python tools/test_census.py timings`, from the junit files of a
# whole-suite run's six shards (each shard's artifact), and refreshed the same way when the
# suite has grown or moved (docs/design/Report-Package128-Step2.md says how).
TIMINGS_PATH = Path(__file__).with_name("timings.csv")
# A test not in the table is dealt as this many hundredths of a second: it goes to the
# shortest shard of the moment, and is never left out.
UNTIMED_CS = 100


def timing_key(item: pytest.Item) -> str:
    """The test's name in the timing table, the same under any version of pytest: its file,
    class and function as written, and the index of each parameter it takes. pytest has
    changed how it spells a parameter's value in an id (24 ids differ between 9.1.1 and
    9.2.0; package 128's census) but never which of a list's values a test takes."""
    base = item.nodeid.split("[", 1)[0]
    callspec = getattr(item, "callspec", None)
    if callspec is None or not callspec.indices:
        return base
    return base + "[" + ",".join(f"{k}={v}" for k, v in sorted(callspec.indices.items())) + "]"


def _read_timings() -> dict[str, int]:
    """The table: one line a test, its seconds and its key (`seconds,key`), in hundredths
    of a second so that every machine adds them alike."""
    try:
        text = TIMINGS_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}
    out: dict[str, int] = {}
    for line in text.splitlines():
        if not line or line.startswith("#") or line.startswith("seconds,"):
            continue
        secs, _, key = line.partition(",")
        out[key] = round(float(secs) * 100)
    return out


def _unit_name(item: pytest.Item) -> str:
    """What `--dist loadgroup` hands to one worker whole: the item's groups, named as xdist
    names them, or the test alone."""
    names = {
        str(m.args[0] if m.args else m.kwargs.get("name", "default"))
        for m in item.iter_markers("xdist_group")
    }
    return "group:" + "_".join(sorted(names)) if names else timing_key(item)


def _units(items: list[pytest.Item], timings: dict[str, int]) -> list[tuple[int, str, list]]:
    """The units of the run with their cost (the sum of their tests' measured times), the
    dearest first; each unit's tests in the order they were collected."""
    units: dict[str, list[pytest.Item]] = {}
    for item in items:
        units.setdefault(_unit_name(item), []).append(item)
    costed = [
        (sum(timings.get(timing_key(i), UNTIMED_CS) for i in its), name, its)
        for name, its in units.items()
    ]
    costed.sort(key=lambda u: (-u[0], u[1]))
    return costed


def _deal(units: list[tuple[int, str, list]], total: int) -> dict[str, int]:
    """Deal the units, dearest first, each whole onto the shard with the least so far (the
    lowest-numbered of equals): every machine deals the same from the same collection."""
    loads = [0] * total
    where: dict[str, int] = {}
    for cost, name, _ in units:
        s = min(range(total), key=lambda i: (loads[i], i))
        loads[s] += cost
        where[name] = s
    return where


def _is_pace(item: pytest.Item) -> bool:
    """The pace measurements (truth 51 and its kin: the best of three thousands of ticks
    against BUILD_MACHINE_FLOOR). Under `-n` they share the machine with the other workers'
    days and read the load, not the tick: the release workflow runs the suite without them
    and then them alone (`-m "not pace"`, then `--slow -m pace`), and so should anyone who
    wants the figure. Any marked `pace` by name or by hand belongs here."""
    if item.get_closest_marker("pace") is not None:
        return True  # marked by hand (truth 88 in test_crews.py; 58a's finding)
    name = item.name
    return name.endswith(("holds_truth_51s_floor", "ticks_at_the_build_machines_floor"))


def _chosen_on_the_command_line(config: pytest.Config) -> bool:
    """Tests picked by node id or by `-k` run whatever their tier: whoever names a test
    wants it run (the gate reports name truths so)."""
    return bool(config.getoption("keyword")) or any("::" in str(a) for a in config.args)


# ---------------------------------------------------------------------------
# The lists above name tests that exist (package 128, step 3)
# ---------------------------------------------------------------------------

# An entry of `SLOW_TESTS`, `EVERY_HULL_TESTS` or `EVERY_SCENARIO_TESTS` that names no
# test, or a fixture of `DAY_FIXTURES` that no test of its file reads, fails the
# collection with the entry named. Before it a test renamed left its entry behind without
# a word and ran in the other tier: four entries of `SLOW_TESTS` named nothing (two of
# tests/test_orders_m4a.py and one each of tests/test_rollup.py and tests/test_standing.py,
# their tests renamed when the well's order left the starter book and the server's speed
# went to a thousand; the tests have run in the fast tier since, and the entries are gone).
#
# An entry is judged only against a file that gave tests to this collection, and only
# when no test was named by its id and the run is not of the tests that failed last
# (`--lf` cuts a file's tests down to those at its collection): a file collected is then
# collected whole, whatever `-k`, `-m`, `--slow` or a shard leave out afterwards (this runs
# before any of them), and a file not collected (a run of one file, a module skipped whole
# for want of a package) says nothing of its entries either way.


def _entries_that_name_nothing(config: pytest.Config, items: list[pytest.Item]) -> list[str]:
    if any("::" in str(a) for a in config.args) or config.getoption("lf", False):
        return []
    by_file: dict[str, list[pytest.Item]] = {}
    for item in items:
        by_file.setdefault(item.path.name, []).append(item)
    names = {item.nodeid.removeprefix("tests/") for item in items}
    functions = {name.split("[", 1)[0] for name in names}
    nothing = [
        f"SLOW_TESTS: {entry}"
        for entry in SLOW_TESTS
        if entry.split("::", 1)[0] in by_file and entry not in names and entry not in functions
    ]
    for which, entries in (
        ("EVERY_HULL_TESTS", EVERY_HULL_TESTS),
        ("EVERY_SCENARIO_TESTS", EVERY_SCENARIO_TESTS),
    ):
        nothing += [
            f"{which}: {entry}"
            for entry in entries
            if entry.split("::", 1)[0] in by_file and entry not in functions
        ]
    for file, fixtures in DAY_FIXTURES.items():
        if file in by_file:
            read = {name for item in by_file[file] for name in item.fixturenames}
            nothing += [f"DAY_FIXTURES: {file}: {name}" for name in fixtures - read]
    return sorted(nothing)


def _names_nothing_words(nothing: list[str]) -> str:
    return (
        "tests/conftest.py: these entries of its lists name no test collected (a test "
        "renamed or gone: mend the entry):\n  " + "\n  ".join(nothing)
    )


_NAMES_NOTHING = pytest.StashKey[list]()

# The share of the collected tests with no row in the timing table above which the run
# says so (a word, never a failure: an untimed test is dealt as a second and is never left
# out, so a table that lags only unbalances the shards). At the step's start 167 of 11,000
# had none, a share of one and a half in a hundred.
UNTIMED_SHARE_SAID = 0.02

_TIMINGS_WORD = pytest.StashKey[str]()


def _the_timing_tables_word(config: pytest.Config, items: list[pytest.Item]) -> str:
    """What is wrong with the timing table for this collection, in a line, or nothing: the
    file missing, or, when the whole of tests/ was collected (no argument on the command
    line names a part of it), rows for tests no longer collected or more than
    `UNTIMED_SHARE_SAID` of the collected tests without a row."""
    if not TIMINGS_PATH.exists():
        return (
            f"timing table: {TIMINGS_PATH.name} is missing: every test is dealt as a second, "
            "the shards and the order by no measure (python tools/test_census.py timings)"
        )
    timings = _read_timings()
    keys = {timing_key(item) for item in items}
    words = []
    whole = config.args_source == pytest.Config.ArgsSource.TESTPATHS
    stale = sorted(set(timings) - keys) if whole else []
    if stale:
        rows = "row" if len(stale) == 1 else "rows"
        words.append(f"{len(stale)} {rows} for tests no longer collected (the first: {stale[0]})")
    untimed = [k for k in keys if k not in timings]
    if whole and len(untimed) > UNTIMED_SHARE_SAID * len(keys):
        words.append(
            f"no row for {len(untimed)} of {len(keys)} tests collected, more than "
            f"{UNTIMED_SHARE_SAID:.0%}"
        )
    if not words:
        return ""
    return (
        f"timing table: {TIMINGS_PATH.name} has "
        + " and ".join(words)
        + "; refresh it: python tools/test_census.py timings"
    )


# First, so that the marks are in place before `-m` selects and before xdist's worker
# writes the groups into the node ids.
@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    nothing = _entries_that_name_nothing(config, items)
    if nothing and hasattr(config, "workerinput"):
        # an xdist worker cannot end the run in words (an error raised here reaches the
        # controller as a difference between the workers' collections): it runs nothing
        # and sends the entries back, and the controller says them and fails the run
        config.workeroutput["freesail_names_nothing"] = nothing
        config.hook.pytest_deselected(items=list(items))
        items[:] = []
        return
    if nothing:
        raise pytest.UsageError(_names_nothing_words(nothing))
    word = _the_timing_tables_word(config, items)
    config.stash[_TIMINGS_WORD] = word
    if hasattr(config, "workerinput"):  # an xdist worker: the controller says it
        config.workeroutput["freesail_timings_word"] = word
    for item in items:
        if _is_slow(item):
            item.add_marker(pytest.mark.slow)
        function = item.nodeid.removeprefix("tests/").split("[", 1)[0]
        if function in EVERY_HULL_TESTS:
            item.add_marker(pytest.mark.every_hull)
        if function in EVERY_SCENARIO_TESTS:
            item.add_marker(pytest.mark.every_scenario)
        if _is_pace(item):
            # a pace measurement is never the fast tier's: under `-n` beside the other
            # workers it reads the load (package 43's finding on the merchant passages'
            # floor); the release runs them alone, after the rest
            item.add_marker(pytest.mark.pace)
            item.add_marker(pytest.mark.slow)
    run_slow = (
        config.getoption("--slow")
        or "slow" in (config.getoption("markexpr") or "")
        or _chosen_on_the_command_line(config)
    )
    if not run_slow:
        left_out = [i for i in items if i.get_closest_marker("slow") is not None]
        if left_out:
            items[:] = [i for i in items if i.get_closest_marker("slow") is None]
            config.hook.pytest_deselected(items=left_out)
            config.stash[_LEFT_OUT] = len(left_out)
            if hasattr(config, "workerinput"):  # an xdist worker: the controller says it
                config.workeroutput["freesail_slow_left_out"] = len(left_out)
    # The groups first, over every test this run keeps, and only then the shard: a group's
    # world is built once, on one machine (package 128, step 2; before it the shard was
    # chosen first, by each test's own id, and 81 of 97 groups were split and their worlds
    # built again on each machine that held a piece).
    _group_by_shared_fixtures(items)
    # A shard of the suite for a run spread over several machines (the whole-suite and
    # release workflows, and the checks): `FREESAIL_SHARD=i/n` keeps the units dealt to
    # shard i of n by measured time (`_deal`). Unset, nothing is left out; the shards
    # together are the whole run, each unit in exactly one.
    shard = os.environ.get("FREESAIL_SHARD", "").strip()
    in_worker = hasattr(config, "workerinput")
    if not shard and not in_worker:
        return
    units = _units(items, _read_timings())
    if shard:
        try:
            index, total = (int(x) for x in shard.split("/"))
        except ValueError as e:
            raise pytest.UsageError(f"FREESAIL_SHARD wants i/n, not {shard!r}") from e
        if total < 1 or not 0 <= index < total:
            raise pytest.UsageError(f"FREESAIL_SHARD {shard!r}: i must be 0 to n-1")
        where = _deal(units, total)
        others = [i for _, key, its in units if where[key] != index for i in its]
        units = [u for u in units if where[u[1]] == index]
        if others:
            kept = {id(i) for _, _, its in units for i in its}
            items[:] = [i for i in items if id(i) in kept]
            config.hook.pytest_deselected(items=others)
    # Under xdist, the dearest units first (`_units`' order): a long test started last
    # makes the run's tail. Each group's tests keep their own order among themselves, and
    # `pytest_configure` turns off xdist's own reordering, which would put the units in
    # order of their number of tests instead. Without workers the order is the files'.
    if in_worker:
        items[:] = [i for _, _, its in units for i in its]


# ---------------------------------------------------------------------------
# The process-wide state the game grows, put back (package 128, step 2)
# ---------------------------------------------------------------------------

# One thing the game keeps for the life of the process and never empties: the readings'
# state by a world's id (`world.reports._STATE_CACHE_BY_ID`). Each test begins with it as the
# game's imports left it, with only what its own module's module-scoped fixtures (its day,
# its passage) added in building their worlds: it is put back at each module's start and
# end, and after each test to what it was at its start. No test reads what another built.
# (The stations' actors were a second, until each World answered for its own: carried fault
# 148, `World.is_station`.)


def _put_back(cache_keys: frozenset[int]) -> None:
    reports = sys.modules.get("freesail.world.reports")
    cache = reports._STATE_CACHE_BY_ID if reports is not None else {}
    for k in [k for k in cache if k not in cache_keys]:
        del cache[k]


@pytest.fixture(autouse=True, scope="module")
def _the_process_put_back_for_each_module():
    _put_back(frozenset())
    yield
    _put_back(frozenset())


@pytest.fixture(autouse=True)
def _the_process_put_back_after_each_test():
    reports = sys.modules.get("freesail.world.reports")
    cache_keys = frozenset(reports._STATE_CACHE_BY_ID) if reports is not None else frozenset()
    yield
    _put_back(cache_keys)


# ---------------------------------------------------------------------------
# A group whole on one worker, under pytest 9.2 (package 128, step 2)
# ---------------------------------------------------------------------------

# `--dist loadgroup` sends the tests of one `xdist_group` to one worker by a suffix its
# workers give their ids ("tests/x.py::test_y[3]@group"). pytest-xdist 3.8.0 gives it by
# assigning `item._nodeid` (xdist/remote.py, `WorkerInteractor.pytest_collection_modifyitems`,
# line 254), a name pytest 9.2.0 no longer reads: an item's id is its structured `_id`
# (_pytest/nodes.py, `Node.nodeid`, line 290; _pytest/nodeid.py). From pytest 9.2.0
# (2026-10-27) the suffix was lost without a word, and every group was dealt over the
# workers, each building the group's worlds again. The mend below gives the suffix xdist
# meant to give, the same names joined the same way, and only where it is missing; it
# never fails a collection: where the names it needs are not there it leaves the item as
# it is. The run's summary says how many groups ran whole on one worker, how many were
# split, and how many ids the mend gave the suffix: the day that line reads "mended 0"
# with every group whole, a later xdist or pytest carries the suffix itself, and the mend
# can go. A test named with its suffix in a `-rf` or `-rs` line is run alone without it.


def _xdist_group_name(item: pytest.Item) -> str | None:
    """The group xdist names a test's ids by: its `xdist_group` marks' names, sorted, joined
    by "_" (as xdist/remote.py does), or None for a test of no group."""
    names = {
        str(mark.args[0] if mark.args else mark.kwargs.get("name", "default"))
        for mark in item.iter_markers("xdist_group")
    }
    return "_".join(sorted(names)) if names else None


def _give_the_suffix(item: pytest.Item, suffix: str) -> bool:
    try:
        from _pytest.nodeid import NodeId

        before = item._id
        item._id = NodeId.parse(item.nodeid + suffix)
        if item.nodeid.endswith(suffix):
            return True
        item._id = before
    except Exception:  # another pytest: the item as it is, as before the mend
        pass
    return False


class _GroupsOnTheirWorker:
    """On an xdist worker under loadgroup: the mend, and the groups this worker ran."""

    def __init__(self, config: pytest.Config) -> None:
        self.config = config
        self.group_of: dict[str, str] = {}

    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, items: list[pytest.Item]) -> None:
        mended = 0
        for item in items:
            group = _xdist_group_name(item)
            if group is None:
                continue
            suffix = "@" + group
            if not item.nodeid.endswith(suffix) and _give_the_suffix(item, suffix):
                mended += 1
            self.group_of[item.nodeid] = group
        self.config.workeroutput["freesail_suffix_mended"] = mended

    def pytest_runtest_logstart(self, nodeid: str, location) -> None:
        group = self.group_of.get(nodeid)
        if group is not None:
            ran = self.config.workeroutput.setdefault("freesail_groups_ran", {})
            ran[group] = ran.get(group, 0) + 1


_GROUP_WORKERS = pytest.StashKey[dict]()
_SUFFIX_MENDED = pytest.StashKey[int]()
# the workers that went down without their report (crashed, or ended by a timeout): what
# groups they ran, and whether whole, is not known
_WORKERS_UNHEARD = pytest.StashKey[list]()


@pytest.hookimpl(trylast=True)
def pytest_sessionstart(session: pytest.Session) -> None:
    config = session.config
    if hasattr(config, "workerinput") and config.getvalue("loadgroup"):
        config.pluginmanager.register(_GroupsOnTheirWorker(config), "freesail-groups-whole")


def _groups_split(config: pytest.Config) -> list[str]:
    workers: dict[str, set[str]] = config.stash.get(_GROUP_WORKERS, {})
    return sorted(g for g, w in workers.items() if len(w) > 1)


def pytest_terminal_summary(terminalreporter, exitstatus, config: pytest.Config) -> None:
    """Under xdist with loadgroup, on the controller: the groups whole and split, and the
    workers not heard from, whose groups are counted as neither."""
    if hasattr(config, "workerinput"):
        return
    _say_what_names_nothing(terminalreporter, config)
    if getattr(config.option, "dist", "no") != "loadgroup":
        return
    workers: dict[str, set[str]] = config.stash.get(_GROUP_WORKERS, {})
    unheard = sorted(config.stash.get(_WORKERS_UNHEARD, []))
    if not workers and not config.stash.get(_SUFFIX_MENDED, 0) and not unheard:
        return
    split = _groups_split(config)
    named = ", ".join(split[:5]) + (f" and {len(split) - 5} more" if len(split) > 5 else "")
    terminalreporter.write_line(
        f"xdist groups: {len(workers) - len(split)} whole on one worker, {len(split)} split"
        + (f" ({named})" if split else "")
        + (
            f", unknown for {len(unheard)} worker{'' if len(unheard) == 1 else 's'} that "
            f"went down without a report ({', '.join(unheard)})"
            if unheard
            else ""
        )
        + f"; ids given their group's suffix by tests/conftest.py: "
        f"{config.stash.get(_SUFFIX_MENDED, 0)}"
    )
    if split:
        terminalreporter.write_line(
            "xdist groups: a group split over workers builds its worlds again on each: the "
            "run fails for it (tests/conftest.py, package 128, step 3)"
        )


def _say_what_names_nothing(terminalreporter, config: pytest.Config) -> None:
    nothing = config.stash.get(_NAMES_NOTHING, [])
    if nothing:
        terminalreporter.write_line("ERROR: " + _names_nothing_words(nothing), red=True)


# A split group fails the run (package 128, step 3; step 2 printed it and went on): a group
# on two workers has had its module's worlds built twice, which is the fault that went
# unseen from pytest 9.2.0's release to step 2. After xdist's own end of the session, by
# which every worker's report is in.
@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session: pytest.Session, exitstatus) -> None:
    config = session.config
    if hasattr(config, "workerinput"):
        return
    quiet = (pytest.ExitCode.OK, pytest.ExitCode.NO_TESTS_COLLECTED)
    if config.stash.get(_NAMES_NOTHING, []) and session.exitstatus in quiet:
        session.exitstatus = pytest.ExitCode.USAGE_ERROR  # never over an interrupt or an error
    elif _groups_split(config) and session.exitstatus == pytest.ExitCode.OK:
        session.exitstatus = pytest.ExitCode.TESTS_FAILED


# Under xdist the controller collects nothing: the workers' count comes back with them.
@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error) -> None:
    output = getattr(node, "workeroutput", None) or {}
    left_out = output.get("freesail_slow_left_out", 0)
    stash = node.config.stash
    if output.get("freesail_names_nothing"):
        stash[_NAMES_NOTHING] = output["freesail_names_nothing"]
    if "freesail_timings_word" in output or "freesail_names_nothing" in output:
        stash[_TIMINGS_WORD] = output.get("freesail_timings_word", "")
    elif getattr(node.config.option, "dist", "no") == "loadgroup":
        # no report at all: every worker writes the word at its collection
        stash.setdefault(_WORKERS_UNHEARD, []).append(str(node.gateway.id))
    stash[_LEFT_OUT] = max(stash.get(_LEFT_OUT, 0), left_out)
    workers = stash.setdefault(_GROUP_WORKERS, {})
    for group in output.get("freesail_groups_ran", {}):
        workers.setdefault(group, set()).add(node.gateway.id)
    stash[_SUFFIX_MENDED] = max(
        stash.get(_SUFFIX_MENDED, 0), output.get("freesail_suffix_mended", 0)
    )


def pytest_unconfigure(config: pytest.Config) -> None:
    """The fast tier's last line, after pytest's own summary (on the controller only), and
    the timing table's word where it has one."""
    if hasattr(config, "workerinput"):
        return
    reporter = config.pluginmanager.get_plugin("terminalreporter")
    if reporter is None:
        return
    word = config.stash.get(_TIMINGS_WORD, "")
    if word:
        reporter.write_line(word)
    left_out = config.stash.get(_LEFT_OUT, 0)
    if not left_out:
        return
    tests = "test" if left_out == 1 else "tests"
    reporter.write_line(f"fast tier: {left_out} slow {tests} left out; {SLOW_HINT}")
