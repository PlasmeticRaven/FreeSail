S=/scratch; mkdir -p $S/dl
for k in squadron encounter convoy-six dispatches-falmouth; do for t in t5 w1; do echo $t $k; done; done | xargs -P 2 -L1 bash -c "cd $S/\$0 && nice -n 2 $S/venv311/bin/python $S/dumplog.py $S/dl/\$0_\$1.gz \$1 24"
date -u > $S/DL.done
