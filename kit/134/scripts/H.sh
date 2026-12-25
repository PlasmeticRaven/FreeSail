S=/scratch
xargs -P 2 -L1 bash -c 'S=/scratch; O=$S/str/$0_$1_$3.json; [ -e $O ] || { cd $S/$0 && $S/venv311/bin/python $S/str24.py $O $1 $2 $3 >> $S/str/log_$0.txt 2>&1; }' < $S/str_list.txt
date -u > $S/H.done
