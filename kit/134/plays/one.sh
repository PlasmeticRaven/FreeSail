#!/bin/sh
# one.sh TREE CASE TAG : play player B's CASE on TREE, transcript in sc/TAG.CASE.txt
S=/tmp/claude-0/s/216819874483/scratchpad
cd $S/$1 || exit 1
PATH=$S/venv311/bin:$PATH PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 PLAY_OUT=$S/sc/out/$3.$2 PLAY_SAVES=$S/sc/saves/$3 nice -n -12 python3 $S/rb/reader/play/play.py run $S/rb/reader/play/$2.play > $S/sc/$3.$2.txt 2>&1
echo "exit $?" >> $S/sc/$3.$2.txt; date -u >> $S/sc/$3.$2.txt
