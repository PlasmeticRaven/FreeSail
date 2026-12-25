S=/scratch; P=$S/venv311/bin/python
cd $S/t5 && $P $S/save282.py write $S/save282 13.3 > $S/save282_w.txt 2>&1
cd $S/t5 && $P $S/save282.py load $S/save282 > $S/save282_same.txt 2>&1
cd $S/w1 && $P $S/save282.py load $S/save282 > $S/save282_l.txt 2>&1
date -u > $S/V.done
