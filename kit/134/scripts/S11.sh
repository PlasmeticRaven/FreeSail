S=/scratch; mkdir -p $S/s11; while [ ! -e $S/T.done ]; do sleep 20; done
for s in 2 4 8 1 3 5 6 7 9 11 42; do for t in t5 g6; do echo $t $s; done; done | xargs -P 2 -L1 bash -c "O=$S/s11/\$0_\$1.json; [ -e \$O ] || { cd $S/\$0 && SEED=\$1 nice -n 3 $S/venv311/bin/python $S/str24b.py \$O dispatches-falmouth 14 plain 2>&1 | tail -n 1 | sed \"s/^/\$0 seed \$1 /\" >> $S/s11/log.txt; }"
date -u > $S/S11.done
