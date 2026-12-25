#!/bin/bash
# The guards that read the whole tree (the ships session's list, 25 Dec 09:2x UTC). Usage: guards.sh <worktree> <logfile>
cd "$1" || exit 2
G="tests/test_extra_stores.py::test_every_store_into_an_extra_is_in_the_register
tests/test_conftest_lists.py
tests/test_lateen_whole.py::test_every_test_gives_a_wind_its_speed_through_the_units_function
tests/test_knowledge.py::test_every_kind_the_code_writes_is_placed_or_falls_to_the_deck_by_design
tests/test_token_doors.py::test_every_door_that_builds_a_reply_is_on_the_list_this_file_goes_in_through
tests/test_one_arithmetic.py::test_truth_7_840_the_game_reaches_no_hypot_but_pythons_save_the_berth_searchs_two
tests/test_one_arithmetic.py::test_truth_7_840_a_no_modulus_of_a_complex_number_is_written_in_the_game
tests/test_driver.py::test_nothing_in_the_physics_or_the_gunnery_reads_the_boom_rigged_in
tests/test_hull_form.py::test_nothing_but_the_schema_the_form_and_the_server_reads_the_shape_keys
tests/test_profile.py::test_the_lee_ports_events_are_registered_and_said_by_the_rule
tests/test_range_audit.py::test_the_reference_is_marked_small_and_read_by_nothing_in_the_game
tests/test_replay.py::test_the_fingerprint_is_of_the_code_and_the_data_and_not_of_the_line_endings"
if [ -f tests/test_checkpoint_rulings.py ]; then G="$G
tests/test_checkpoint_rulings.py::test_truth_7_999_the_reading_finds_every_class_an_import_finds
tests/test_checkpoint_rulings.py::test_truth_7_999_every_class_of_the_game_is_on_the_list_or_left_off_by_name"; fi
timeout 1500 python3 -B -m pytest $G -p no:cacheprovider > "$2" 2>&1; echo "exit $?" >> "$2"; tail -3 "$2"
