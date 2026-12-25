S=/scratch; cd $S/sm3
$S/venv311/bin/python $S/wait312.py merchant-brig st-malo 48.80 -2.20 160 1805-06-12T05:00 315 40 > $S/w312_malo.txt 2>&1
$S/venv311/bin/python $S/wait312.py merchant-brig brest 48.25 -5.0 90 1805-06-12T08:00 270 40 > $S/w312_brest.txt 2>&1
touch $S/w312.done
