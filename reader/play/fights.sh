S=/tmp/claude-0/s/268865888708/scratchpad; mkdir -p $S/fo; rm -f $S/fo/*
for sc in fa fb fc fd fe ff fg; do for st in kind quarter line "old+line" colours her enemy ship; do for t in hash trunk; do echo "$t $sc $st"; done; done; done | xargs -P4 -L1 sh -c 'st=$(echo $2 | tr + " "); cd '$S'/$0; ulimit -v 4000000; PYTHONPATH='$S'/$0 MIN=40 timeout 400 '$S'/venv/bin/python reader/play/fight.py $1 "$st" > '$S'/fo/$1-$2-$0.txt 2>&1'
echo done > $S/fo/done
