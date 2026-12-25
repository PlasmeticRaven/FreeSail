S=/scratch; echo 15 > /proc/$$/autogroup; rm -f $S/F.done
for s in 2 4 8 1 3 5 6 7 9 11 42; do for t in f287 g6; do echo "$t dispatches-falmouth $s 3"; done; done > $S/f287r/jobs
for s in 1 2 3 4 5 6; do for k in merchant-intent directed-passage; do for t in f287 g6; do echo "$t $k $s 3"; done; done; done >> $S/f287r/jobs
xargs -P 3 -L1 bash -c "cd $S/\$0 && $S/venv311/bin/python $S/f287s.py \$1 \$2 \$3 > $S/f287r/3h_\$0_\$1_\$2.txt 2>&1" < $S/f287r/jobs
date -u > $S/F.done
