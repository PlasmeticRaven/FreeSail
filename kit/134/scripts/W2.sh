# the wider mend of 147: the files that order a cast and a turn, and the captains' pinned trials
S=/tmp/claude-0/s/216819874483/scratchpad; cd $S/w147; rm -f $S/W2.done; P="$S/venv311/bin/python -m pytest -q -n 3 -p no:cacheprovider -rf"
$P --slow tests/test_captain_trials.py tests/test_anchor_first.py tests/test_captains.py tests/test_road_too_deep.py tests/test_prize_home.py > $S/W2a.txt 2>&1; date -u > $S/W2a.done
$P tests/test_evolutions.py tests/test_orders.py tests/test_held_work.py tests/test_standing.py tests/test_log_lines.py tests/test_officer.py tests/test_visitor_ashore.py tests/test_wardroom_doors.py tests/test_knowledge.py tests/test_brains.py tests/test_words_and_waits.py > $S/W2b.txt 2>&1; date -u > $S/W2.done
