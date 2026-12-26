cd $S/$1; ulimit -v 4000000; P="timeout 200 $S/venv/bin/python $S/pl/play.py"
$P data/scenarios/convoy.yaml $S/pl/book.$1 --standing-orders data/standing_orders/starter.orders -- 360
$P data/scenarios/encounter.yaml $S/pl/officer.$1 --seat officer -- 40 "trim the sheets" 330
$P data/scenarios/encounter.yaml $S/pl/watcher.$1 --watcher fake -- 40 330
$P data/scenarios/encounter.yaml $S/pl/standing.$1 40 "read the standing orders from data/standing_orders/starter.orders" 5 'standing order "mine": every glass then heave the log' 330
echo done > $S/pl/e.$1.done
