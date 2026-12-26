# the days that have a set, on 404's tree with every ship; the tree under it only where a set was let go
S=/tmp/claude-0/s/216819874483/scratchpad; cd $S; rm -f F12.done; export S
for d in blockade dispatches-falmouth lugger-roscoff merchant-brig merchant-cutter merchant-schooner-plymouth merchant-ship prize-home smack-falmouth; do echo "c404n far_new $d"; done | xargs -P 1 -L1 sh -c 'cd $S/$0 && PYTHONPATH=. $S/venv311/bin/python $S/keep/far404.py $S/$1 $2 36' >> F12.txt 2>&1
while pgrep -f "keep/far404.py" > /dev/null; do sleep 5; done
for j in far_new/*.json; do d=$(basename $j .json); [ -s far_old/$d.json ] || venv311/bin/python -c "import json,sys; sys.exit(0 if json.load(open('$j'))['let'] else 1)" && [ ! -s far_old/$d.json ] && echo "one2 far_old $d"; done | xargs -r -P 2 -L1 sh -c 'cd $S/$0 && PYTHONPATH=. $S/venv311/bin/python $S/keep/far404.py $S/$1 $2 36' >> F12.txt 2>&1
date -u > F12.done
