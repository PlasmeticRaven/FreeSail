# usage: E1.sh OUT TREE... : err374's scenes (his account wrong, a cable of sight) on each tree
S=/scratch; cd $S; O=$1; shift; rm -rf e_$O $O.done; mkdir -p e_$O; n=0
for c in "palma 300 0.4" "palma 120 0.4" "palma 210 0.5" "palma 300 0.8" "gib 45 0.6" "gib 225 0.6" "gib 315 0.6" "tarifa 0 0.6" "tarifa 90 0.8" "tarifa 180 0.6"; do for t in "$@"; do n=$((n+1)); echo "$n $t $c"; done; done > e_$O/list
export O
xargs -P 4 -L 1 sh -c 'n=$0; t=$1; shift; cd /scratch/$t; LOG=1 PYTHONPATH=.:tests timeout 900 ../venv311/bin/python ../keep/err374.py $1 $2 $3 300 > ../e_$O/$n 2>&1' < e_$O/list
date -u > $O.done
