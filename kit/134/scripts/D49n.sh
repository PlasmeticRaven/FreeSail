S=/scratch
# usage: D49n.sh TREE OUTDIR PROCS [LIST]; a day already written is not sailed again
T=$1; O=$S/$2; P=$3; L=${4:-$S/days49.lst}; mkdir -p $O
export T O S
cat $L | xargs -P $P -I{} sh -c '[ -s $O/{}.json ] || { cd $S/$T && ../venv311/bin/python ../keep/day8c.py $O/{}.json {} 24; }' >> $O.txt 2>&1
date -u > $O.done
