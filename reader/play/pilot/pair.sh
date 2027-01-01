#!/bin/bash
# pair.sh S NAME SCRIPT ARGS..: the same on the hash and the trunk
S=$1; n=$2; shift 2; K=$(cd $(dirname $0); pwd); s=$1; shift; export PYTHONDONTWRITEBYTECODE=1; ulimit -v 6000000; mkdir -p $S/pi
for v in h t; do (cd $S/wt/$v; timeout 1500 /tmp/venv311/bin/python $K/$s $K "$@" > $S/pi/$n.$v 2>&1) & done; wait
echo "$n | NEW $(tail -1 $S/pi/$n.h | cut -c1-150) | TRUNK $(tail -1 $S/pi/$n.t | cut -c1-150) | $(cmp -s $S/pi/$n.h $S/pi/$n.t && echo SAME)"
