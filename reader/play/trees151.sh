#!/bin/bash
# go.sh "trees" kind names...
S=/tmp/claude-0/s/268865888708/scratchpad; export PATH=$S/venv/bin:$PATH; T=$1; k=$2; shift 2
[ $k = play ] && P=play.py || P=station.py
for d in $T; do mkdir -p $S/$d/reader/play/out; [ $d = top ] || cp $S/top/reader/play/*.yaml $S/top/reader/play/$P $S/$d/reader/play/; for c in "$@"; do [ $d = top ] || cp $S/top/reader/play/$c.txt $S/$d/reader/play/; echo "$d $c"; done; done | xargs -P3 -L1 sh -c 'cd '$S'/$0; export PYTHONPATH='$S'/$0; ulimit -v 6000000; timeout ${LIM:-400} python3 reader/play/'$P' reader/play/$1.txt > reader/play/out/$1.log 2>&1'
