# sail.sh OUTDIR ROOT DAY... : each day in its own process, ten at once at most
S=$(dirname "$0"); O=$1; R=$2; shift 2; mkdir -p $S/logs/$O; export PYTHONDONTWRITEBYTECODE=1; unset PYTHONIOENCODING
for d in "$@"; do (py -3 $S/day.py $R $d $S/logs/$O/$d.log > $S/logs/$O/$d.out 2>&1 || echo "$O $d DIED: $(tail -1 $S/logs/$O/$d.out | cut -c1-120)") & done; wait
for d in "$@"; do tail -1 $S/logs/$O/$d.out | cut -c1-200; done
