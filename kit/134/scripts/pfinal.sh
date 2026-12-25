S=/scratch; P=$S/venv311/bin/python
while pgrep -f "g3w.*test_known_truths|--slow -n 3 --durations=25 tests/test_known_truths.py" >/dev/null; do sleep 10; done
cd $S/p5
$P -m pytest -q --slow -n 3 --durations=15 tests/test_prize_home.py tests/test_captive.py tests/test_prizes.py tests/test_prize_scenarios.py tests/test_prize_court.py tests/test_squadrons.py tests/test_captain.py tests/test_captain_rules.py tests/test_captain_trials.py tests/test_captains.py tests/test_water.py > $S/st_p5.txt 2>&1
date -u > $S/pfinal1.done
NPROC=3 $P $S/dig6.py $S/d6_p5 6 > $S/d6_p5.log 2>&1
date -u > $S/pfinal2.done
$P -m pytest -q --slow -n 3 --durations=25 tests/test_known_truths.py > $S/kt_p5.txt 2>&1
date -u > $S/pfinal3.done
