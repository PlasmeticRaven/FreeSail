cd $S/$1; ulimit -v 4000000; P="timeout 500 $S/venv/bin/python $S/pl/play.py"; sed 's/^crewed: {cap: 0}/crewed: {cap: 2, range_nm: 4}/; s#data/#'$PWD'/data/#' data/scenarios/tender.yaml > $S/pl/tender-full.$1.yaml
for x in "data/scenarios/tender.yaml far" "$S/pl/tender-full.$1.yaml full"; do set -- $1 $x
$P $2 $S/pl/tender-$3.$1 60 "where is the Raven" 7200 "the Raven" "where is the Raven" "send the boat to the Raven with Mr Pearce" 1800 "where is Mr Pearce" "send the boat to the Raven for Mr Pearce" 1800 "where is Mr Pearce" "make the signal to weigh" 1800 "the Raven" 1800 "the Raven"
done; echo done > $S/pl/t.$1.done
