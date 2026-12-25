S=/scratch; while [ ! -e $S/M1.done ]; do sleep 15; done
( grep -v 'wakes again \[\]' $S/day/log_w1.txt | cut -d' ' -f1; echo merchant-ship; echo captive ) | sort -u | xargs -P 2 -I{} bash -c "O=$S/day/t5_{}.json; [ -e \$O ] || { cd $S/t5; nice -n 3 $S/venv311/bin/python $S/str24b.py \$O {} 24 plain 2>&1 | tail -n 1 >> $S/day/log_t5.txt; }"
date -u > $S/T.done
