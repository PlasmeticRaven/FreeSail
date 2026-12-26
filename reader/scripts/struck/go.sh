cd $S/$1; ulimit -v 4000000; timeout 900 $S/venv/bin/python $S/pl/play2.py data/scenarios/first-action.yaml $S/st/$2.$1 "${@:3}" >/dev/null 2>&1
