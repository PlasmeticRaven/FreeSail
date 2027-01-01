# Result: three trial test files run whole (reported as shard 0)

Commit: 5effe82272643397e248d7b7bc2922cc982de08b
Shard: not a shard of the whole suite; tests/test_trials_144.py tests/test_mends_126.py tests/test_captain_trials.py run whole (no FREESAIL_SHARD), -n 4, --slow, -m "not pace"
Exit code: 1
Summary: 1 failed, 151 passed in 5939.81s (1:38:59)

FAILED / ERROR lines:
FAILED tests/test_trials_144.py::test_truth_7_923_every_situation_runs_to_its_end_twice_the_same[long-passage-rules]

SKIPPED lines: 0 (no skip reasons)

nproc: 4
Python: Python 3.11.18

Every 'E ' line of the log under the one failing test, tests/test_trials_144.py::test_truth_7_923_every_situation_runs_to_its_end_twice_the_same[long-passage-rules] (tests/test_trials_144.py:2212: AssertionError). The '...' inside them is in the log itself:
```
E           AssertionError: ('miles_to_go 8.9 within [8.7, 9.1]', [{'name': 'her nearest to Cape Finisterre', 'least_nm': 3.18, 'tick': 392580, 'w...fathoms at 186 h 28 m'}, {'name': 'aground', 'n': 3, 'first_tick': 639380, 'words': '3, the first at 177 h 36 m'}], '')
E           assert False
E            +  where False = <function _row_figure.<locals>.check at 0x7fec670ee840>({'course': 'long-passage', 'course_name': 'A long passage, Falmouth to Lisbon', 'agent': 'rules', 'label': 'rules', ...})
```
