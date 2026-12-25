S=/scratch; P=$S/venv311/bin/python; cd $S/w2
export PYTHONPATH=/scratch WAKE_OUT=/scratch/wakes_w2.tsv
$P -m pytest -p wakeplug -v -v --slow -n 4 --durations=15 tests/test_known_truths.py > $S/kt_w2.txt 2>&1; date -u > $S/X1.done
$P -m pytest -p wakeplug -v -v --slow -n 4 --durations=15 tests/test_crews.py tests/test_hulls.py tests/test_squadrons.py tests/test_prizes.py tests/test_between_hulls.py tests/test_aboard_another.py tests/test_reckoning.py tests/test_world_orders.py tests/test_ships.py tests/test_brains.py tests/test_captains.py tests/test_far_action.py tests/test_knowledge.py tests/test_bellerophon.py tests/test_business.py > $S/st_w2.txt 2>&1; date -u > $S/X2.done
