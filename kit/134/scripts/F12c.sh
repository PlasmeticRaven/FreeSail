# the trunk's own twelve days with every ship, to set beside 404's (its far ships are 854cb795's but for a set let go)
S=/tmp/claude-0/s/216819874483/scratchpad; cd $S; rm -f F12c.done; export S; mkdir -p far_top
until [ -f F12.done ]; do sleep 20; done
for d in $(cat days12.lst); do echo "topold far_top $d"; done | xargs -P 2 -L1 sh -c 'cd $S/$0 && PYTHONPATH=. $S/venv311/bin/python $S/keep/far404.py $S/$1 $2 36' > F12c.txt 2>&1
date -u > F12c.done
