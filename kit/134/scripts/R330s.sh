S=/scratch; P=$S/venv311/bin/python; cd $S/w341
PYTHONPATH=$S REACH_OUT=$S/day/reach_st $P -m pytest -p reach330p -q -n 2 tests/test_ground.py tests/test_ports.py tests/test_chart.py tests/test_islands.py tests/test_heights.py tests/test_laid_afloat.py tests/test_captains.py tests/test_crews.py tests/test_lookout.py tests/test_reckoning.py > $S/st_r330.txt 2>&1; date -u > $S/R330s.done
