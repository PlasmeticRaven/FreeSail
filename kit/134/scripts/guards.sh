#!/bin/sh
# the guards that read the whole tree, by name: guards.sh TREE OUT
S=/scratch; cd "$1" && ../venv311/bin/python -m pytest -q --slow -n 2 -p no:cacheprovider $(cat $S/guards.txt) > "$2" 2>&1; echo "exit $?" >> "$2"
