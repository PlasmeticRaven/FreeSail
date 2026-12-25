S=/scratch; P=$S/venv311/bin/python; cd $S/p7
PYTHONPATH=$S PART1=$S/keep/kt_p7_part1.txt $P -m pytest -p skipdone -v -v --slow -n 3 --durations=25 tests/test_known_truths.py > $S/kt_p7b.txt 2>&1; date -u > $S/P7b.done
$P -m pytest -v -v --slow -n 3 --durations=15 tests/test_prize_home.py tests/test_prizes.py tests/test_prize_scenarios.py tests/test_squadrons.py > $S/st_p7.txt 2>&1; date -u > $S/K4.done
