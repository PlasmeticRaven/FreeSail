#!/bin/bash
# sweep.sh SCRATCH: each shipped scenario with a pinned sky on the hash (wt/h) and the trunk (wt/t)
S=$1; K=$(cd $(dirname $0); pwd); export PYTHONDONTWRITEBYTECODE=1; ulimit -v 8000000; mkdir -p $S/sw
for f in $(cd $S/wt/h; grep -l "  sky: {" data/scenarios/*.yaml); do b=$(basename $f .yaml); for v in h t; do (cd $S/wt/$v; timeout 300 /tmp/venv311/bin/python $K/shipped.py $f > $S/sw/$b.$v 2>&1) & done; wait
echo "$b $(tail -1 $S/sw/$b.h) | trunk $(tail -1 $S/sw/$b.t) | lines that differ: $(diff $S/sw/$b.h $S/sw/$b.t | grep -c '^[<>]'), other than SEES: $(diff <(grep -v ^SEES $S/sw/$b.h) <(grep -v ^SEES $S/sw/$b.t) | grep -c '^[<>]')"; done
echo DONE
