S=/scratch; P=$S/venv311/bin/python
cd $S/g5; $P -m pytest -v -v --slow -n 2 --durations=25 tests/test_known_truths.py > $S/kt_g5.txt 2>&1; date -u > $S/K1.done
