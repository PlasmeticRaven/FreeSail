S=/scratch
# DL.sh TREE OUTDIR PROCS HOURS [LIST]: a day already written is not sailed again
export T=$1 O=$S/$2 H=$4 S; mkdir -p $O
cat ${5:-$S/days49.lst} | xargs -P $3 -I{} sh -c '[ -s $O/{}.json ] || { cd $S/$T && ../venv311/bin/python ../keep/daylog.py $O {} $H; }' >> $O.txt 2>&1
date -u > $O.done
