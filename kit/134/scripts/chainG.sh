S=/scratch; P=$S/venv311/bin/python
for t in g5 t5; do sed "s/^/$t /" $S/gf_list.txt; done > $S/gf5_list.txt
xargs -P 2 -L1 $P $S/probe/inbound.py < $S/gf5_list.txt > $S/out/inbound_5.log 2>&1
date -u > $S/G1.done
for t in g5 t5; do cd $S/$t; NPROC=2 $P $S/nearport.py $S/np_$t.jsonl > $S/np_$t.log 2>&1; done
date -u > $S/G2.done
cd $S/g5; $P $S/smack.py > $S/smack_g5.log 2>&1; FROM="Falmouth,Plymouth,Dartmouth,Torbay,St Mary's,Brest,Roscoff,Morlaix" $P $S/common3.py > $S/common_g5.log 2>&1; $P $S/reg170b.py channel-west channel-east strait biscay-north > $S/reg170b_g5.log 2>&1
date -u > $S/G3.done
$P -m pytest -q --slow -n 2 --durations=15 tests/test_captains.py tests/test_brains.py tests/test_squadrons.py tests/test_business.py tests/test_weigh_signals_checkpoint.py tests/test_world_orders.py tests/test_captain.py tests/test_captain_rules.py tests/test_captain_trials.py tests/test_hull_smack.py > $S/st_g5.txt 2>&1
date -u > $S/G4.done
for t in t5 g5; do cd $S/$t; NPROC=2 $P $S/dig6.py $S/d6_$t 6 > $S/d6_$t.log 2>&1; NPROC=1 $P $S/dig6.py $S/d48_$t 48 blockade > $S/d48_$t.log 2>&1; done
date -u > $S/G5.done
