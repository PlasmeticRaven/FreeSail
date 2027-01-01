# ports.sh TREE MODE OUT [every]: every port's pilot out, two winds, three at once
S=/KIT/p147; export S PY=/KIT/venv311/bin/python TREE=$1 MODE=$2 OUT=$S/std/$3 N=$(ls $1/data/ports/*.yaml | wc -l); rm -f $OUT
one() { cd $TREE; timeout 900 $PY -B $S/std/allout.py $1 $N $MODE >> $OUT 2>&1; }; export -f one
seq 0 ${4:-1} $((N-1)) | xargs -P 3 -L 1 bash -c 'one $0'; echo "DONE $(date -u)" >> $OUT
