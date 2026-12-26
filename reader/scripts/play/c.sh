cd $S/$1; ulimit -v 4000000; P="timeout 280 $S/venv/bin/python $S/pl/play.py"
$P data/scenarios/tender.yaml $S/pl/visit.$1 120 "send the boat to the Raven with the captain" 1500 "where am I" "the people" "say to the captain: good morning, sir; what do you lie here for?" 120 "ask the captain: where are you bound?" 120 "come aboard" 2400 "where am I" 60
$P data/scenarios/tender.yaml $S/pl/receive.$1 120 "send the boat to the Raven for her captain" "send the boat to the Raven for the master" 2400 "the people" "say to the master of the Raven: good morning" 60 "send the boat to the Raven with the master" 1500 
$P data/scenarios/tender.yaml $S/pl/two.$1 120 "send the boat to the Raven with Mr Pearce" 30 "make the signal for a boat" 60 "hail the Raven: send a boat" 2400 "where is Mr Pearce" "send the boat to the Raven for Mr Pearce" 1800 "where is Mr Pearce"
echo done > $S/pl/c.$1.done
