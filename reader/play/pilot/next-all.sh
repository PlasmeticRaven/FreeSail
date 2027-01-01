#!/bin/bash
S=$1; K=$(cd $(dirname $0); pwd)
while read p i o t; do $K/pair.sh $S next-$p-$o-$t nextday.py $p $i $o 1805-06-15T$t; done <<L
falmouth 225 315 07:30
falmouth 225 180 07:30
falmouth 225 315 13:00
falmouth 225 90 13:00
plymouth 225 0 07:30
plymouth 225 200 13:00
lisbon 300 60 10:00
lisbon 300 250 16:00
brest 270 90 11:00
brest 270 250 07:30
L
for a in "0 14 15:25" "200 14 15:25"; do set -- $a; rm -f $S/pi/out-plymouth-$1-14.*; $K/pair.sh $S out-plymouth-$1-14 outward.py plymouth 225 $1 $2 $3; done; echo DONE
