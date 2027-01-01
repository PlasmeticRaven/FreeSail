#!/bin/bash
S=$1; K=$(cd $(dirname $0); pwd)
for h in 08 14; do for pw in falmouth:225 plymouth:225 rochefort:300 lisbon:300 brest:270 falmouth:330 plymouth:330 rochefort:180; do p=${pw%:*}; w=${pw#*:}; $K/pair.sh $S in-$p-$w-$h inward.py $p $w $h; done; done; echo DONE
