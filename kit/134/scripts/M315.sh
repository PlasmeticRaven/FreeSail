S=/scratch; P=$S/venv311/bin/python; cd $S/m315
$P -m pytest -v -v --slow -n 3 --durations=25 tests/test_known_truths.py > $S/kt_m1.txt 2>&1; date -u > $S/M315a.done
$P -m pytest -v -v --slow -m slow -n 3 --durations=25 $(cat $S/m315files.txt) > $S/st_m1.txt 2>&1; date -u > $S/M315.done
