#!/bin/bash
# runner.sh OUT < lines "NAME|SCENARIO|PLAY|EXTRA": each game on the hash (../h) and the trunk (../t) at once; prints SAME or PARTS
H=$1/wt/h; T=$1/wt/t; O=$1/sight; K=$(cd $(dirname $0); pwd); mkdir -p $O; export PYTHONDONTWRITEBYTECODE=1; ulimit -v 8000000
while IFS='|' read -r n s p x; do
 mkdir $O/.$n 2>/dev/null || continue   # another runner has it
 [ -f $K/$s ] && s=$K/$s
 for v in h t; do D=$H; [ $v = t ] && D=$T; (cd $D; eval timeout 900 /tmp/venv311/bin/python $K/play-sight.py $s $K/$p $x  > $O/$n.$v 2> $O/$n.$v.err) & done; wait
 if cmp -s $O/$n.h $O/$n.t && grep -q ^END $O/$n.h; then r=SAME; else r="PARTS at line $(cmp $O/$n.h $O/$n.t 2>&1|tail -c 60) $(tail -1 $O/$n.h.err)"; fi
 echo "$n $r | $(tail -1 $O/$n.h | sed -E 's/digest (.{16})\S*/digest \1/;s/eyes (.{12})\S*/eyes \1/') | cpu h $(tail -1 $O/$n.h.err) t $(tail -1 $O/$n.t.err)" | tee -a $O/RESULTS
done
