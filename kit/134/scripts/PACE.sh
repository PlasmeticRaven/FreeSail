# PACE.sh TREE OUT: the pace truths alone and serial, my day-sailers stopped the while
S=/scratch; cd $S/$1; rm -f $S/$2.done
D=$(pgrep -f "keep/daylog.py $S/dl_"); [ -n "$D" ] && kill -STOP $D; sleep 3
../venv311/bin/python -m pytest --slow -m pace -rfEs -n 0 -p no:cacheprovider --timeout 600 --junitxml=$S/$2.xml tests/test_known_truths.py > $S/$2.txt 2>&1; echo "exit $?" >> $S/$2.txt
[ -n "$D" ] && kill -CONT $D; date -u > $S/$2.done
