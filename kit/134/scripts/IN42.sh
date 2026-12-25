# the chart session's 42 captains: IN42.sh TREE OUT PROCS [LIST]
S=/scratch; cd $S/$1; export S
xargs -P $3 -I{} sh -c 'PYTHONPATH=. ../venv311/bin/python ../f352/bound.py {} | grep "^##"' < ${4:-$S/f352/runs3.txt} > $S/$2.part 2>$S/$2.err
mv $S/$2.part $S/$2; date -u > $S/$2.done
