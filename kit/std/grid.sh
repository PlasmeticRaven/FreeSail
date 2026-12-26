# grid.sh TREE OUTFILE "V" : the pilot out and in, over winds, tides and ways of weighing
S=/KIT; cd /home/user/$1; export V=$3; PY=python3.11
{ for p in ${PL:-road carrick}; do for w in 270 225 315 0 180; do for h in 10 16.5; do for d in ${DR:--2 -1 0 20}; do echo "out $p $w $h $d"; done; done; done; done
  [ -z "$NOIN" ] && for w in 270 225 315 180 90; do for h in 10 14 17; do echo "in south $w $h 0"; done; done; } | xargs -P 4 -L 1 timeout 200 $PY -B $S/std/pout.py > $S/std/$2 2>&1; echo "DONE $(date -u)" >> $S/std/$2
