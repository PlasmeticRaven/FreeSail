S=/scratch; P=$S/venv311/bin/python
while [ ! -e $S/K4.done ]; do sleep 20; done
cd $S/g7; $P -m pytest -v -v --slow -n 4 --durations=25 tests/test_known_truths.py > $S/kt_g7.txt 2>&1; date -u > $S/G7a.done
$P -m pytest -v -v --slow -n 4 --durations=15 tests/test_captains.py tests/test_brains.py tests/test_squadrons.py tests/test_business.py tests/test_weigh_signals_checkpoint.py tests/test_world_orders.py tests/test_captain.py tests/test_captain_rules.py tests/test_captain_trials.py tests/test_hull_smack.py > $S/st_g7.txt 2>&1; date -u > $S/G7.done
