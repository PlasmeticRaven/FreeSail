S=/scratch; P=$S/venv311/bin/python; cd $S/m341
$P -m pytest -v -v --slow -n 3 --durations=25 tests/test_known_truths.py > $S/kt_341.txt 2>&1; date -u > $S/M341a.done
$P -m pytest -v -v --slow -m slow -n 3 --durations=25 $(cat $S/m341files.txt) > $S/st_341.txt 2>&1; date -u > $S/M341.done
