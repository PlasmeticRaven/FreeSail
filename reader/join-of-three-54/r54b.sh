cd $(dirname $0); P=v311b/bin/python; mv out54/days.txt out54/days-err.txt 2>/dev/null
for d in trial-trade-thick trial-station-gale trial-station-lee-shore cruise merchant intent; do for t in b0 gm; do echo "d54.py $t $d"; done; done | xargs -P2 -I{} sh -c "timeout 6900 $P {} >> out54/daysb.txt 2>&1"
touch out54/rb.done
