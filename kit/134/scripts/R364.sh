S=/scratch; while [ ! -e $S/D312.done ] || [ ! -e $S/D313.done ]; do sleep 10; done
for k in encounter convoy-six squadron dispatches-falmouth first-action merchant-schooner-plymouth the-channel-observed; do for t in m341 m316 m315; do echo $t $k; done; done | xargs -P 2 -L1 bash -c "cd /scratch/\$0 && nice -n 5 /scratch/venv311/bin/python /scratch/dumplog.py /scratch/r316/\$0_\$1.gz \$1 24" > $S/R364.txt 2>&1
date -u > $S/R364.done
