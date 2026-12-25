S=/scratch; cd $S/sm2
$S/venv311/bin/python $S/wait312.py merchant-brig st-malo 48.80 -2.20 160 1805-06-12T05:00 315 16 > $S/w312g_malo.txt 2>&1 &
$S/venv311/bin/python $S/wait312.py merchant-brig brest 48.25 -5.0 90 1805-06-12T14:00 270 30 > $S/w312g_brest.txt 2>&1
wait; date -u > $S/w312g.done
