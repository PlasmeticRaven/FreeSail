S=/scratch; P=$S/venv311/bin/python
while [ ! -e $S/D344.done ]; do sleep 10; done
for d in smack-falmouth prize-home dispatches-falmouth merchant-cutter merchant-ship merchant-brig merchant-passage spithead merchant-schooner-plymouth; do echo "trunktree $d"; echo "reach $d"; done | xargs -P 2 -L 1 sh -c 'cd '$S'/$0 && '$P' '$S'/e330.py '$S'/day/d330_$0_$1.json $1 24' >> $S/D330.txt 2>&1
date -u > $S/D330.done
