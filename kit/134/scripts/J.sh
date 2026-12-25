S=/scratch; P=$S/venv311/bin/python; mkdir -p $S/strb
printf '%s\n' "g5 merchant-brig 17 0" "g5 merchant-brig 17 1" "g5 dispatches-falmouth 24 1" "t5 dispatches-falmouth 24 1" "g5 dispatches-falmouth 24 0" "g5 merchant-cutter 17 1" "t5 merchant-brig 17 1" | xargs -P 2 -L1 bash -c 'S=/scratch; O=$S/strb/$0_$1_fix$3.json; [ -e $O ] || { cd $S/$0; [ $3 = 1 ] && export ACCTFIX=1; echo "$0 fix$3 $($S/venv311/bin/python $S/str24b.py $O $1 $2 plain 2>&1 | tail -1)" >> $S/strb/log.txt; }'
date -u > $S/J.done
