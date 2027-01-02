cd $(dirname $0); P=v311b/bin/python
for d in merchant cruise intent fake trial-station-stranger trial-trade-stranger; do for t in b0 b1; do echo "d52.py $t $d"; done; done | xargs -P4 -I{} sh -c "timeout 3400 $P {} >> out52/days.txt 2>&1"
touch out52/r.done
