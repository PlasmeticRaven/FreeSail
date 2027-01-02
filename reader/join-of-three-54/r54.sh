cd $(dirname $0); P=v311b/bin/python
while ! [ -e lg53/p.done ]; do sleep 5; done
(for t in b0 gm; do for d in trial-station-gale trial-station-lee-shore trial-trade-thick cruise merchant intent; do echo "d54.py $t $d"; done; done
for t in b0 gm; do for x in "rules anchor-tideway" "fake errand" "rules fight-equal" "rules landfall-haze" "rules gale-sea-room" "rules long-passage"; do echo "err54.py $t $x"; done; done) | xargs -P4 -I{} sh -c "timeout 6900 $P {} >> out54/days.txt 2>&1"
touch out54/r.done
