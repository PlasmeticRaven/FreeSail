S=/scratch; mkdir -p $S/day; cd $S/g5; ls data/scenarios/*.yaml | xargs -n1 basename | sed 's/.yaml//' | xargs -P 2 -I{} bash -c "O=$S/day/g5_{}.json; [ -e \$O ] || nice -n 3 $S/venv311/bin/python $S/str24b.py \$O {} 24 plain 2>&1 | tail -1 >> $S/day/log_g5.txt"
date -u > $S/M.done
