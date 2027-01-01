#!/bin/bash
S=$1; K=$(cd $(dirname $0); pwd); export PYTHONDONTWRITEBYTECODE=1; P=/tmp/venv311/bin/python; mkdir -p $S/ps/h $S/ps/t
cd $S/wt/h; for k in out wait in; do timeout 300 $P $K/saves.py $K $S/ps/h $k | grep saved; done
cd $S/wt/t; echo TRUNK; timeout 300 $P $K/saves.py $K $S/ps/t in | grep saved
cd $S/wt/h; for s in weighing out wait in-falmouth in-lisbon; do for r in checkpoint transcript acts; do echo "h's on h: $(timeout 300 $P $K/../sight/open-save.py $S/ps/h/$s.json $r 3600 2>&1 | tail -1)"; done; done
for s in in-falmouth in-lisbon; do for r in checkpoint transcript acts; do echo "TRUNK's on h: $(timeout 300 $P $K/../sight/open-save.py $S/ps/t/$s.json $r 3600 2>&1 | tail -1)"; done; done; echo DONE
