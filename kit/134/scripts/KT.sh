# KT.sh TREE OUT: the whole of the known truths with --slow: all but the pace truths four at a time, then those alone
S=/scratch; cd $S/$1; rm -f $S/$2.done
../venv311/bin/python -m pytest -q --slow -n 4 -m "not pace" -p no:cacheprovider -rfEsx --durations=25 --junitxml=$S/$2.xml tests/test_known_truths.py > $S/$2.txt 2>&1; echo "exit $?" >> $S/$2.txt
../venv311/bin/python -m pytest -q --slow -n 0 -m pace -p no:cacheprovider -rfEs --junitxml=$S/$2p.xml tests/test_known_truths.py > $S/$2p.txt 2>&1; echo "exit $?" >> $S/$2p.txt; date -u > $S/$2.done
