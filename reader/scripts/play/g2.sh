cd $S/$1; ulimit -v 4000000; P="timeout 280 $S/venv/bin/python $S/pl/play.py"; sed "s#DIR#$PWD#" $S/pl/fly.yaml > $S/pl/fly.$1.yaml
$P $S/pl/fly.$1.yaml $S/pl/fly.$1 2220 "go to the boat" "come alongside the Fly" 900 "where am I" "take command of her" 1800 "the ground tackle" "the position" 3600 "the ground tackle" "the position" "weigh" 2400 "the ground tackle" "set plain sail" 900 "the position"
echo done > $S/pl/g2.$1.done
