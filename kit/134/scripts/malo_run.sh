S=/scratch
one(){ (cd $S/$1; $S/venv311/bin/python $S/malo313.py $2 $3 $4 7 8 > $S/malo_$1_$2_$3_$4.txt 2>&1); }
for t in sm sm2; do one $t seventy-four 14 0; done &
for t in sm sm2; do one $t merchant-brig 14 0; done &
wait; touch $S/malo.done
