S=/scratch; P=$S/venv311/bin/python; cd $S/g5
[ -e $S/roadsc.done ] || { NPROC=1 $P $S/f198_roadsc.py > $S/f198_roadsc.txt 2>&1; date -u > $S/roadsc.done; }
NPROC=1 HOURS=96 $P $S/intent5.py $S/i5_g5.jsonl > $S/i5_g5.log 2>&1; date -u > $S/i5.done
