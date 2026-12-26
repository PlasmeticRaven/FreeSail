# usage: K1.sh TAG : the La Palma runs and the roads on $S/top, with what he knows beside the truth
S=/scratch; cd $S; T=$1; rm -f $T.done; mkdir -p k_$T; rm -f k_$T/*
( sed 's/^/a /' K4a.list; sed 's/^/r /' K4r.list ) | awk '{print NR, $0}' > k_$T/list
export T
xargs -P 4 -L 1 sh -c 'n=$0; k=$1; shift; cd /scratch/$1; if [ $k = a ]; then HOUR=$2 PYTHONPATH=.:tests ../venv311/bin/python ../keep/know374.py ../keep/ashore374.py $3 $4 $5 $6 2>&1 | tail -2 | sed "1s/^/$1 [$6] /" > ../k_$T/a_$n; else PYTHONPATH=.:tests ../venv311/bin/python ../keep/know374.py ../keep/roads374.py $2 $3 $4 $5 2>&1 | tail -2 | sed "1s/^/$1 [$5] /" > ../k_$T/r_$n; fi' < k_$T/list
cat $(ls k_$T/a_* | sort -t_ -k3 -n) > $T.ash.txt; cat $(ls k_$T/r_* | sort -t_ -k3 -n) > $T.road.txt; date -u > $T.done
