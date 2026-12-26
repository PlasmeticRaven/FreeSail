S=/KIT; cd /home/user/$1; PY=python3.11; export MINS=${MINS:-240}
{ for w in 270 225 315 180 90 0; do for h in 10 14 17; do echo "in south $w $h 0"; done; done; } | xargs -P 4 -L 1 timeout 300 $PY -B $S/std/pout.py > $S/std/$2 2>&1
