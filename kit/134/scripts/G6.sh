S=/scratch; while [ ! -e $S/T.done ] || [ ! -e $S/S11.done ]; do sleep 20; done; cd $S/g6
ls data/scenarios/*.yaml | xargs -n1 basename | sed 's/.yaml//' | xargs -P 2 -I{} bash -c "O=$S/day/g6_{}.json; [ -e \$O ] || nice -n 4 $S/venv311/bin/python $S/str24b.py \$O {} 24 plain 2>&1 | tail -n 1 >> $S/day/log_g6.txt"
date -u > $S/G6.done
