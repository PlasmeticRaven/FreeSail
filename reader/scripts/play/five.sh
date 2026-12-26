cd $S/$1; ulimit -v 4000000; P="timeout 280 $S/venv/bin/python $S/pl/play.py"
$P data/scenarios/convoy.yaml $S/pl/convoy.$1 40 "steer south" 400 "where are we" "captain: carry on" 30 "steer south" 400
$P data/scenarios/prize-home.yaml $S/pl/prize-home.$1 40 "steer north-east" 400 "captain: carry on" 30 "steer east" 400
$P data/scenarios/dispatches-falmouth.yaml $S/pl/dispatches.$1 20 "set the mainsail" 5 "steer south" 400 1200 "captain: carry on" 30 "steer south" 300
$P data/scenarios/encounter.yaml $S/pl/typo.$1 30 "make tea" "the range" "what ship is that" 330
$P data/scenarios/dispatches-falmouth.yaml $S/pl/untouched.$1 1800
echo done > $S/pl/$1.done
