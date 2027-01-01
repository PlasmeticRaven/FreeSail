cd SCRATCH
for d in merchant cruise intent fake; do for t in b1 b0; do echo "$t $d"; done; done | xargs -P 4 -L1 sh -c 'timeout 5000 v311b/bin/python day39.py $0 $1 > out39/$0-$1.txt 2>&1'; touch out39/days.done
