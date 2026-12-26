cd $S/$1; ulimit -v 4000000; P="timeout 280 $S/venv/bin/python $S/pl/play2.py"; D=data/scenarios
$P $D/encounter.yaml $S/pl/L-encounter.$1 60 "who has the ship" "steer north" 60 "captain: carry on" 60 "log 6"
$P $D/convoy.yaml $S/pl/L-convoy.$1 60 "steer south" 60 "captain: carry on" 60 "log 6"
$P $D/prize-home.yaml $S/pl/L-prize.$1 60 "steer north-east" 60 "captain: carry on" 60 "log 6"
$P $D/encounter.yaml $S/pl/L-officer.$1 --seat officer -- 60 "steer north" 60 "captain: carry on" 60 "log 6"
