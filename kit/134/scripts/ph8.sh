S=/scratch; cd $S/prz2
while [ ! -e $S/P8.done ]; do sleep 5; done
printf '%s\n' 3 53 1805 9001 | xargs -P 2 -I{} $S/venv311/bin/python $S/ph_all.py mrg {} 0 > $S/ph8.log 2>&1
date -u > $S/ph8.done
printf '%s\n' 10 17 4 8 12 77 88 | xargs -P 1 -I{} $S/venv311/bin/python $S/ph_all.py mrg {} 0 >> $S/ph8.log 2>&1
date -u > $S/ph8b.done
