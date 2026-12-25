S=/scratch; P=$S/venv311/bin/python; cd $S/m341
$P -m pytest -v -v --slow -n 3 --durations=25 $(cat $S/kt_sel3.txt) > $S/kt_341b.txt 2>&1; date -u > $S/M341a.done
$P -m pytest -v -v --slow -m slow -n 3 --durations=25 tests/test_business.py tests/test_brains.py tests/test_captains.py tests/test_captain_trials.py tests/test_crews.py tests/test_fishing.py tests/test_ports.py tests/test_prizes.py tests/test_prize_court.py tests/test_prize_scenarios.py tests/test_squadrons.py > $S/st_341b.txt 2>&1; date -u > $S/M341.done
