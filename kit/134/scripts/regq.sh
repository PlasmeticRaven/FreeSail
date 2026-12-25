S=/scratch
while [ ! -e $S/gfinal.done ]; do sleep 10; done
cd $S/g4 && $S/venv311/bin/python $S/reg170b.py channel-west channel-east strait biscay-north > $S/reg170b.log 2>&1
date -u > $S/regq.done
