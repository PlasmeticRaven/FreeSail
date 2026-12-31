#!/bin/bash
# run.sh kind names... : plays each on both trees, 4 at a time
S=/tmp/claude-0/s/268865888708/scratchpad; export PATH=$S/venv/bin:$PATH; k=$1; shift
[ $k = play ] && P=play.py || P=station.py
for d in hash trunk; do for c in "$@"; do echo "$d $c"; done; done | xargs -P4 -L1 sh -c 'cd '$S'/$0; ulimit -v 6000000; timeout ${LIM:-280} python3 reader/play/'$P' reader/play/$1.txt > reader/play/out/$1.log 2>&1'
