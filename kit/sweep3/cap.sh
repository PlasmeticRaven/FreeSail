# the captains bound in to the 31: the new marks first, all; then the old marks of every port where any was lost on the new; then the old marks of the rest
S=/KIT
until grep -q END $S/aix/wt-352m.txt 2>/dev/null; do sleep 5; done
go(){ cd /home/user/$1; xargs -P 4 -I{} sh -c 'nice -n 5 python3 '$S'/sweep3/cap.py {} 2>&1 | grep -E "^##|Error"' < $2 >> $3; }
: > $S/sweep3/cap-new.txt; : > $S/sweep3/cap-old.txt
go wt-sweep3 $S/sweep3/cap-runs.txt $S/sweep3/cap-new.txt; echo END >> $S/sweep3/cap-new.txt
for k in $(grep AGROUND $S/sweep3/cap-new.txt | awk '{print $4}' | sort -u); do grep "^in $k " $S/sweep3/cap-runs.txt; done > $S/sweep3/cap-runs-a.txt; go wt-352 $S/sweep3/cap-runs-a.txt $S/sweep3/cap-old.txt; echo HALF >> $S/sweep3/cap-old.txt
grep -v -x -F -f $S/sweep3/cap-runs-a.txt $S/sweep3/cap-runs.txt > $S/sweep3/cap-runs-b.txt; go wt-352 $S/sweep3/cap-runs-b.txt $S/sweep3/cap-old.txt; echo END >> $S/sweep3/cap-old.txt
