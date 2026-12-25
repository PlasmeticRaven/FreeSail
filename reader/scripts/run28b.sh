(cd $1; PYTHONPATH=$PWD:$PWD/tests:.. timeout 570 ../venv/bin/python ../s28.py $2 $3 > ../s28_$1_$2${3:+_$3}.log 2>&1)
