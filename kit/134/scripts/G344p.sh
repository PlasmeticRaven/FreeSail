S=/scratch; cd $S/pl; P="../venv311/bin/python -m pytest -q -n 4 -p no:cacheprovider"; rm -f $S/G344p*.done
timeout 7200 $P --slow --durations=12 --junitxml=$S/G344p1.xml tests/test_captains.py tests/test_ports.py tests/test_road_too_deep.py tests/test_anchor_first.py tests/test_prize_home.py tests/test_company_left_asleep.py tests/test_captain_trials.py > $S/G344p1.txt 2>&1; echo "exit $?" >> $S/G344p1.txt; date -u > $S/G344p1.done
timeout 7200 $P --junitxml=$S/G344p2.xml tests/test_brains.py tests/test_business.py tests/test_crews.py tests/test_far_action.py tests/test_squadrons.py tests/test_mends_75.py tests/test_chart.py tests/test_chart_audit.py tests/test_practice.py > $S/G344p2.txt 2>&1; echo "exit $?" >> $S/G344p2.txt; date -u > $S/G344p2.done
timeout 7200 sh $S/guards.sh $S/pl $S/G344p3.txt; date -u > $S/G344p3.done
sh $S/F344b.sh
