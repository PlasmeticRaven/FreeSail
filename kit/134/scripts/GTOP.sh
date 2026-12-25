#!/bin/sh
S=/scratch; P=$S/venv311/bin/python
cd $S/gin
$P -m pytest -q --slow -n 4 tests/test_prize_home.py tests/test_anchor_first.py tests/test_squadrons.py tests/test_company_moved.py > $S/gtop1.txt 2>&1; echo "exit $?" >> $S/gtop1.txt; date -u > $S/GTOP1.done
$P -m pytest -v --slow -n 4 --durations=10 tests/test_prizes.py tests/test_prize_court.py tests/test_prize_scenarios.py tests/test_crews.py tests/test_brains.py tests/test_far_action.py tests/test_captains.py tests/test_captain_rules.py tests/test_water.py tests/test_business.py tests/test_court.py tests/test_captive.py tests/test_ports.py tests/test_primer.py tests/test_knowledge.py tests/test_anchor.py tests/test_anchor_words.py tests/test_tackle_orders.py tests/test_officer.py tests/test_held_work.py tests/test_orders.py tests/test_reckoning.py tests/test_standing.py tests/test_lying_to.py tests/test_captain_trials.py tests/test_harbour.py tests/test_evolutions.py tests/test_take_up_at_anchor.py tests/test_hands.py tests/test_words_and_waits.py tests/test_weigh_signals_checkpoint.py tests/test_log_lines.py tests/test_settee.py tests/test_orders_places.py tests/test_conftest_lists.py tests/test_fishing.py > $S/gtop2.txt 2>&1; echo "exit $?" >> $S/gtop2.txt
date -u > $S/GTOP2.done
$P -m pytest -v --slow -n 4 --durations=5 tests/test_known_truths.py -k "7b_105 or 7b_120 or 7b_122 or 7b_125 or truth_67_ or 7_200_ or 7_273 or 7_288 or 7_297 or 7_494 or 7_514 or 7_542 or 7_544 or 7_630 or 7_703" > $S/gtopt.txt 2>&1; echo "exit $?" >> $S/gtopt.txt
date -u > $S/GTOPt.done
