#!/bin/bash
S=$1; K=$(cd $(dirname $0); pwd)
$K/pair.sh $S dark dark.py
$K/pair.sh $S out-falmouth-0-08 outward.py falmouth 225 0 08 09:20
$K/pair.sh $S out-falmouth-0-12 outward.py falmouth 225 0 12 13:20
$K/pair.sh $S bare-falmouth-225 nextday.py falmouth 225 225 1805-06-15T13:00 bare
$K/pair.sh $S bare-falmouth-270 nextday.py falmouth 225 270 1805-06-15T08:00 bare
$K/pair.sh $S next-falmouth-225 nextday.py falmouth 225 225 1805-06-15T16:30
echo DONE
