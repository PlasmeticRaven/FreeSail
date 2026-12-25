S=/scratch; cd $S/sm2; P=$S/venv311/bin/python
for a in "merchant-brig 14 0" "merchant-brig 3 315" "seventy-four 14 0"; do set -- $a; $P $S/malo313.py $1 $2 $3 > $S/malob_$1_$2_$3.txt 2>&1; done; date -u > $S/malob.done
