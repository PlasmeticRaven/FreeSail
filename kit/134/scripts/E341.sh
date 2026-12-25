S=/scratch; cd $S/m341
cat $S/scen341.txt | xargs -P 2 -I{} sh -c "[ -s $S/day/n1_{}.json ] || $S/venv311/bin/python $S/e341.py $S/day/n1_{}.json {} 24 plain" > $S/E341.txt 2>&1; date -u > $S/E341.done
