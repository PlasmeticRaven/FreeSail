S=/tmp/claude-0/s/268865888708/scratchpad; cd $S; ulimit -v 8000000
while ! grep -q ^exit $S/c.txt; do sleep 5; done
NEW=$S/succ/tests/test_clock_fault.py; git -C /home/user/FreeSail show 92c07ef62:tests/test_clock_fault.py > $S/old_cf.py
one() { # tree scene plant
  git -C $1 checkout -q -f; [ $2 = new ] && cp $NEW $1/tests/ || cp $S/old_cf.py $1/tests/test_clock_fault.py
  (cd $1; [ $3 = none ] || python3 $S/plants.py $3; echo "### $1 $(git rev-parse --short HEAD) scene=$2 plant=$3"; PYTHONPATH=$S/$1 timeout 900 $S/venv/bin/python -m pytest --slow -q -p no:cacheprovider tests/test_clock_fault.py -k 'station_moved_in_the_broken_second and hoisted' 2>&1 | grep -E '^E  |passed|failed|^tests.*Error' | head -8)
}
one plc old none; one plc new none; one pla old none; one pla new none
for k in hulls stations all; do one pla new $k; one plc old $k; done
echo done
