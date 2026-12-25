S=/scratch; P=$S/venv311/bin/python
for t in t5 g5; do cd $S/$t; NPROC=2 $P $S/dig6.py $S/d6_$t 6 >> $S/d6_$t.log 2>&1; NPROC=1 $P $S/dig6.py $S/d48_$t 48 blockade >> $S/d48_$t.log 2>&1; done
date -u > $S/G5.done
( for t in p6 t5; do for s in 101 31 1805 9001 19 23 53 64 77 88 123 314 500 777 2024 7 11 42 1 2 3 4 5 6 8 9 10 12 13 14 15 16 17 18; do grep -q "\"seed\": $s," $S/pha_$t.jsonl 2>/dev/null || echo "$t $t $s 0"; done; done
) | xargs -P 2 -L1 bash -c 'cd /scratch/$0 && /scratch/venv311/bin/python /scratch/ph_all.py $1 $2 $3 >> /scratch/ph_batch5.log 2>&1'
date -u > $S/P1.done
cd $S/p6; $P -m pytest -v -v --slow -n 2 --durations=15 tests/test_prize_home.py tests/test_captive.py tests/test_prizes.py tests/test_prize_scenarios.py tests/test_prize_court.py tests/test_squadrons.py tests/test_captain.py tests/test_captain_rules.py tests/test_captain_trials.py tests/test_captains.py tests/test_water.py > $S/st_p6.txt 2>&1; date -u > $S/K2.done
NPROC=2 $P $S/dig6.py $S/d6_p6 6 >> $S/d6_p6.log 2>&1; date -u > $S/K3.done
while [ ! -e $S/K1.done ]; do sleep 10; done
$P -m pytest -v -v --slow -n 4 --durations=25 tests/test_known_truths.py > $S/kt_p6.txt 2>&1; date -u > $S/K4.done
