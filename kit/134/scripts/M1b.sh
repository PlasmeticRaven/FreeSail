S=/scratch; cd $S/w1
printf 'first-passage\ngate-4c-day\ngate-5a-day\nthe-channel-observed\n' | xargs -P 2 -I{} bash -c "O=$S/day/w1_{}.json; [ -e \$O ] || nice -n 3 $S/venv311/bin/python $S/str24b.py \$O {} 24 plain 2>&1 | tail -n 1 >> $S/day/log_w1.txt"
date -u > $S/M1b.done
