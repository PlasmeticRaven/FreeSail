#!/bin/bash
S=$1; K=$(cd $(dirname $0); pwd)
while read p i o h t; do $K/pair.sh $S out-$p-$o-$h outward.py $p $i $o $h $t; done <<L
falmouth 225 315 08 09:20
falmouth 225 180 08 09:20
falmouth 225 315 14 15:20
falmouth 225 180 14 15:20
plymouth 225 0 08 09:25
plymouth 225 200 08 09:25
plymouth 225 0 14 15:25
plymouth 225 200 14 15:25
lisbon 300 60 08 10:55
lisbon 300 250 08 10:55
lisbon 300 60 14 16:55
brest 270 90 08 11:20
brest 270 250 08 11:20
brest 270 90 14 17:20
L
echo DONE
