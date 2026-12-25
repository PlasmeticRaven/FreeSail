S=/scratch; P=$S/venv311/bin/python
while [ ! -e $S/A313.done ]; do sleep 10; done
for d in anc:prize-home anc:dispatches-falmouth prz2:prize-home prz2:captive anc:captive anc:leak anc:strait anc:channel-east anc:gate-5b-passage anc:gate-5b-passage-schooner anc:the-channel-observed anc:merchant-ship anc:merchant-schooner-plymouth m341:gate-5b-passage; do
t=${d%%:*}; k=${d##*:}; echo "$t $k"; done | xargs -P 2 -L 1 sh -c 'cd /scratch/$0 && /scratch/venv311/bin/python /scratch/e330.py /scratch/day/d313_$0_$1.json $1 24' >> $S/D313.txt 2>&1
date -u > $S/D313.done
