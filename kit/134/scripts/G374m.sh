S=/tmp/claude-0/s/216819874483/scratchpad
rm -f $S/G374.done
while [ ! -e $S/G404t.done ]; do sleep 5; done
cd $S/lay2
PT="../venv311/bin/python -m pytest -q --slow -n 4 -p no:cacheprovider"
$PT --durations=12 tests/test_road_too_deep.py tests/test_trials_144.py tests/test_prize_home.py tests/test_ports.py tests/test_reckoning.py > $S/g374a.txt 2>&1; echo "exit $?" >> $S/g374a.txt
$PT tests/test_captains.py tests/test_captain_trials.py tests/test_anchor_first.py tests/test_chart.py tests/test_chart_audit.py tests/test_company_left_asleep.py tests/test_mends_75.py tests/test_squadrons.py tests/test_brains.py tests/test_crews.py > $S/g374b.txt 2>&1; echo "exit $?" >> $S/g374b.txt
date -u > $S/G374.done
