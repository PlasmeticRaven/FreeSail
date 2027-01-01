S=/KIT/p147; P=$S/../venv311/bin/python; export PYTHONPATH=$PWD
for p in strait gibraltar tarifa ceuta tangier; do $P tools/build_heights.py --piece $p --cache $S/../dem-cache $1 > $S/strait/h-$p.log 2>&1 || { echo "$p FAILED"; tail -5 $S/strait/h-$p.log; exit 1; }; echo "$p done"; done
