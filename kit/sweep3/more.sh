# more.sh PORT.. : the second twelve at both marks
S=/KIT; python3 $S/sweep3/more.py "$@" > $S/sweep3/more-runs.txt
for t in new:wt-sweep3 old:wt-352; do cd /home/user/${t#*:}; xargs -P 4 -I{} sh -c 'python3 '$S'/sweep3/cap.py {} 2>&1 | grep -E "^##|Error"' < $S/sweep3/more-runs.txt >> $S/sweep3/more-${t%%:*}.txt; done; echo END >> $S/sweep3/more-old.txt
