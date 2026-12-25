S=/scratch; P=$S/venv311/bin/python; rm -f $S/V.done
( cd $S/t5 && $P $S/save282.py load $S/save282 > $S/save282_same.txt 2>&1 ) &
( cd $S/w1 && $P $S/save282.py load $S/save282 > $S/save282_l.txt 2>&1 ) &
wait
date -u > $S/V.done
