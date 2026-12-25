S=/scratch; P=$S/venv311/bin/python; cd $S/m315
until [ -e $S/M315.done ] && [ -e $S/E315.done ]; do sleep 30; done
for x in captive prize-home dispatches-falmouth; do $P $S/e315.py $S/day/r3_$x.json $x 24 plain; done > $S/R330days.txt 2>&1; date -u > $S/R330a.done
PYTHONPATH=$S REACH_OUT=$S/day/reach_kt $P -m pytest -p reach330p -v --slow -n 3 tests/test_known_truths.py > $S/kt_r330.txt 2>&1; date -u > $S/R330b.done
PYTHONPATH=$S REACH_OUT=$S/day/reach_st $P -m pytest -p reach330p -v --slow -n 3 tests/test_ground.py tests/test_anchor*.py tests/test_ports.py tests/test_chart.py tests/test_islands.py tests/test_laid_afloat.py tests/test_captains.py tests/test_crews.py tests/test_lookout.py > $S/st_r330.txt 2>&1; date -u > $S/R330.done
