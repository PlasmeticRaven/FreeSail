cd $S/$1; ulimit -v 4000000; P="timeout 500 $S/venv/bin/python $S/pl/play.py"; F=data/scenarios/first-action.yaml
$P $F $S/pl/A.$1 660 "steer south" 180 "the signals" "the guns" 600 "the guns"
$P $F $S/pl/B.$1 60 "steer south-east" 540 "make the private signal" 600 "the signals" 300 "the guns"
$P $F $S/pl/C.$1 6600 "where am I" "the enemy" 1200 "where am I" "the enemy" "the prize" 900 "where am I" "the enemy" "go below" "the enemy" "come on deck" "the enemy"
$P $F $S/pl/D.$1 30 "captain: stand aside" "captain: stand aside" 330 "captain: carry on" 90 "captain: stand aside" 60
$P data/scenarios/tender.yaml $S/pl/E.$1 30 "captain: stand aside"
$P data/scenarios/encounter.yaml $S/pl/F.$1 330 "steer north" 1200 "a sail in sight" "the guns"
echo done > $S/pl/h.$1.done
