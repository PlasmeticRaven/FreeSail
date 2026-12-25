S=/scratch; P=$S/venv311/bin/python; cd $S/err3
while [ ! -e $S/K4.done ]; do sleep 30; done
$P -m pytest -v -v --slow -n 3 --durations=10 tests/test_errands.py tests/test_ports.py tests/test_ordnance.py tests/test_letters.py tests/test_people.py tests/test_between_hulls.py tests/test_hulls.py tests/test_squadrons.py tests/test_ships.py tests/test_world_orders.py tests/test_crews.py tests/test_director.py tests/test_magazine.py tests/test_company_moved.py tests/test_far_action.py tests/test_prize_court.py tests/test_prizes.py > $S/st_e3.txt 2>&1; date -u > $S/E1.done
NPROC=3 $P $S/dig6.py $S/d6_e3 6 >> $S/d6_e3.log 2>&1; date -u > $S/E2.done
