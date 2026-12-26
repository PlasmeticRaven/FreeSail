P="timeout 1500 $S/venv/bin/python $S/pl/play2.py"; ulimit -v 4000000
cd $S/m1; grep -v zzz $S/verdict/reader/scripts/play/tender.sh > /dev/null
$P data/scenarios/tender.yaml $S/pl/tender.m1 -- 1800 "a sail in sight" 1800 "a sail in sight" "make the signal to weigh" 900 "a sail in sight" "weigh" 1800 "a sail in sight" "make the signal to anchor" 900 "a sail in sight"
cd $S/m2; $P data/scenarios/convoy.yaml $S/pl/convoy.m2 -- 60 "make the signal to anchor" 900 "a sail in sight" "log 10"
cd $S/m3; $P data/scenarios/first-action.yaml $S/pl/first.m3 -- 300 "a sail in sight" 1500 "log 12"
echo done > $S/pl/last.done
