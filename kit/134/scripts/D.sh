S=/scratch; P=$S/venv311/bin/python; cd $S/g5
while [ ! -e $S/i5.done ]; do sleep 30; done
ONLY=channel-east NPROC=1 HOURS=96 $P $S/intent5b.py $S/i5b_g5.jsonl > $S/i5b_g5.log 2>&1; date -u > $S/i5b.done
