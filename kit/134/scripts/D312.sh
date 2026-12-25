S=/scratch; while [ ! -e $S/D330.done ]; do sleep 10; done
for k in the-channel-observed captive directed-passage merchant-intent; do for t in trunktree wait; do echo $t $k; done; done | xargs -P 2 -L 1 sh -c 'cd /scratch/$0 && /scratch/venv311/bin/python /scratch/e330.py /scratch/day/d312_$0_$1.json $1 42' >> $S/D312.txt 2>&1
date -u > $S/D312.done
