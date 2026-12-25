S=/scratch; cd $S/w1; rm -f $S/M1.done
( echo dispatches-falmouth; ls data/scenarios/*.yaml | xargs -n1 basename | sed 's/.yaml//' | grep -v '^dispatches-falmouth$' ) | xargs -P 2 -I{} bash -c "O=$S/day/w1_{}.json; [ -e \$O ] || nice -n 3 $S/venv311/bin/python $S/str24b.py \$O {} 24 plain 2>&1 | tail -n 1 >> $S/day/log_w1.txt"
date -u > $S/M1.done
