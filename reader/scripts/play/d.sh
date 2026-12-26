cd $S/a2; ulimit -v 4000000; P="timeout 200 $S/venv/bin/python $S/pl/play.py"
$P data/scenarios/encounter.yaml $S/pl/before.a2 "steer north" 30 "captain: carry on" 330
$P data/scenarios/convoy.yaml $S/pl/carryfirst.a2 60 "captain: carry on" 60 "the glass" "heave the log" 330
for f in $(grep -lE "^intent:|^free_intent:" data/scenarios/*.yaml); do n=$(basename $f .yaml); timeout 120 $S/venv/bin/python $S/pl/play.py $f $S/pl/open-$n.a2 40; done
echo done > $S/pl/d.done
