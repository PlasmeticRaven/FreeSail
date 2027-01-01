#!/bin/bash
# all.sh S: the mend (wt/m) beside the trunk (wt/u)
S=$1; K=$(cd $(dirname $0); pwd); export PYTHONDONTWRITEBYTECODE=1; ulimit -v 6000000; mkdir -p $S/we/m $S/we/u
for a in "falmouth 0 10" "falmouth 270 10" "falmouth 170 10" "falmouth 45 14" "plymouth 0 10" "plymouth 90 10" "plymouth 200 10" "brest 90 10" "brest 0 10" "brest 250 10" "portsmouth 300 10" "portsmouth 30 10" "portsmouth 120 10"; do
 for v in m u; do (cd $S/wt/$v; timeout 1500 /tmp/venv311/bin/python $K/impatient.py $K/../pilot $a $S/we/$v > "$S/we/$v-${a// /-}" 2>&1) & done; wait; done; echo DONE > $S/we/DONE
