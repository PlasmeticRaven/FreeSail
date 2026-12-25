S=/scratch
for k in captive prize-home dispatches-falmouth; do echo $k; done | xargs -P 1 -I{} sh -c 'cd /scratch/gin && nice -n 5 ../venv311/bin/python ../e330.py ../day/dtop_{}.json {} 24' > $S/DTOP.txt 2>&1
date -u > $S/DTOP.done
