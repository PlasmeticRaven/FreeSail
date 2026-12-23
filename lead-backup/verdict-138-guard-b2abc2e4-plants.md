##### nothing
bringing up nodes...
bringing up nodes...

..............                                                           [100%]
14 passed in 77.69s (0:01:17)

##### one outer try
bringing up nodes...
bringing up nodes...

..........FF..                                                           [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert [181] == [180]
      
      At index 0 diff: 181 != 180
      Use -v to get more diff
rd302z/run/tests/test_leaving_in_a_broken_second.py:166: assert [181] == [180]
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert ('the leaving would not be written' in 'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...broken_second.py", line 79, in cannot\n    raise RuntimeError(FAILS)\nRuntimeError: the leaving would not be written\n' and 'a model aboard the X' in 'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...broken_second.py", line 79, in cannot\n    raise RuntimeError(FAILS)\nRuntimeError: the leaving would not be written\n')
     +  where 'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...broken_second.py", line 79, in cannot\n    raise RuntimeError(FAILS)\nRuntimeError: the leaving would not be written\n' = Fault(tick=181, kept=180, when='Forenoon watch (10:03), 12 June 1805', error='Broken: the water would not hold still',...ion, and the station stays open to another. A withdrawal: the game is saved and the station is released.'), asks=False).trace
     +    where Fault(tick=181, kept=180, when='Forenoon watch (10:03), 12 June 1805', error='Broken: the water would not hold still',...ion, and the station stays open to another. A withdrawal: the game is saved and the station is released.'), asks=False) = <freesail.core.world.World object at 0x7f4b8fc54ed0>.fault
     +  and   'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...broken_second.py", line 79, in cannot\n    raise RuntimeError(FAILS)\nRuntimeError: the leaving would not be written\n' = Fault(tick=181, kept=180, when='Forenoon watch (10:03), 12 June 1805', error='Broken: the water would not hold still',...ion, and the station stays open to another. A withdrawal: the game is saved and the station is released.'), asks=False).trace
     +    where Fault(tick=181, kept=180, when='Forenoon watch (10:03), 12 June 1805', error='Broken: the water would not hold still',...ion, and the station stays open to another. A withdrawal: the game is saved and the station is released.'), asks=False) = <freesail.core.world.World object at 0x7f4b8fc54ed0>.fault
rd302z/run/tests/test_leaving_in_a_broken_second.py:167: assert ('the leaving would not be written' in 'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...broken_second.py", line 79, in cannot\n    raise RuntimeError(FAILS)\nRuntimeError: the leaving would not be written\n' and 'a model aboard the X' in 'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...broken_second.py", line 79, in cannot\n    raise RuntimeError(FAILS)\nRuntimeError: the leaving would not be written\n')
=========================== short test summary info ============================
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_no_models_leaving_is_lost_by_the_failure_of_anothers[a model aboard us]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_no_models_leaving_is_lost_by_the_failure_of_anothers[a model aboard the X]
2 failed, 12 passed in 87.70s (0:01:27)

##### the station's name put back alone
bringing up nodes...
bringing up nodes...

.............F                                                           [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert ('second officer' == 'second officer'
      
        second officer and [1004] == [1003]
      
      At index 0 diff: 1004 != 1003
      Use -v to get more diff)
rd302z/run/tests/test_leaving_in_a_broken_second.py:219: AssertionError: assert ('second officer' == 'second officer'
=========================== short test summary info ============================
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_one_carried_to_another_ship_who_then_stands_down_has_left
1 failed, 13 passed in 98.02s (0:01:38)

##### the second's name alone
bringing up nodes...
bringing up nodes...

..............                                                           [100%]
14 passed in 90.10s (0:01:30)

##### the reason by its end only
bringing up nodes...
bringing up nodes...

........FF....                                                           [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert not True
     +  where True = AgentState(station=Station(name='second officer', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, policy=Sa...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False).released
     +    where AgentState(station=Station(name='second officer', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, policy=Sa...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False) = <freesail.agents.harness.Harness object at 0x7f74a2b7fe90>.agent
rd302z/run/tests/test_leaving_in_a_broken_second.py:197: AssertionError: transcript
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert not True
     +  where True = AgentState(station=Station(name='second officer', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, policy=Sa...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False).released
     +    where AgentState(station=Station(name='second officer', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, policy=Sa...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False) = <freesail.agents.harness.Harness object at 0x7ff5a64ecf50>.agent
rd302z/run/tests/test_leaving_in_a_broken_second.py:197: AssertionError: transcript
=========================== short test summary info ============================
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_anothers_stand_down_is_undone_whatever_reason_it_gives[the captain]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_anothers_stand_down_is_undone_whatever_reason_it_gives[the ship]
2 failed, 12 passed in 105.05s (0:01:45)

##### whoever stood it down
bringing up nodes...
bringing up nodes...

........FF....                                                           [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert not True
     +  where True = AgentState(station=Station(name='second officer', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, policy=Sa...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False).released
     +    where AgentState(station=Station(name='second officer', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, policy=Sa...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False) = <freesail.agents.harness.Harness object at 0x7f8067cc8590>.agent
rd302z/run/tests/test_leaving_in_a_broken_second.py:197: AssertionError: transcript
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert not True
     +  where True = AgentState(station=Station(name='second officer', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, policy=Sa...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False).released
     +    where AgentState(station=Station(name='second officer', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, policy=Sa...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False) = <freesail.agents.harness.Harness object at 0x7f0d1d931c50>.agent
rd302z/run/tests/test_leaving_in_a_broken_second.py:197: AssertionError: transcript
=========================== short test summary info ============================
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_anothers_stand_down_is_undone_whatever_reason_it_gives[the captain]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_anothers_stand_down_is_undone_whatever_reason_it_gives[the ship]
2 failed, 12 passed in 97.49s (0:01:37)

##### names gathered after the putting back
bringing up nodes...
bringing up nodes...

.............F                                                           [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert ('second officer' == 'second officer'
      
        second officer and [1004] == [1003]
      
      At index 0 diff: 1004 != 1003
      Use -v to get more diff)
rd302z/run/tests/test_leaving_in_a_broken_second.py:219: AssertionError: assert ('second officer' == 'second officer'
=========================== short test summary info ============================
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_one_carried_to_another_ship_who_then_stands_down_has_left
1 failed, 13 passed in 95.39s (0:01:35)

##### nothing said in the trace
bringing up nodes...
bringing up nodes...

..........FF..                                                           [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert ('the leaving would not be written' in 'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...e 76, in breaks_as_they_leave\n    raise Broken(SAID)\ntests.test_clock_fault.Broken: the water would not hold still\n')
     +  where 'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...e 76, in breaks_as_they_leave\n    raise Broken(SAID)\ntests.test_clock_fault.Broken: the water would not hold still\n' = Fault(tick=181, kept=180, when='Forenoon watch (10:03), 12 June 1805', error='Broken: the water would not hold still',...ion, and the station stays open to another. A withdrawal: the game is saved and the station is released.'), asks=False).trace
     +    where Fault(tick=181, kept=180, when='Forenoon watch (10:03), 12 June 1805', error='Broken: the water would not hold still',...ion, and the station stays open to another. A withdrawal: the game is saved and the station is released.'), asks=False) = <freesail.core.world.World object at 0x7f35d6bd7550>.fault
rd302z/run/tests/test_leaving_in_a_broken_second.py:167: assert ('the leaving would not be written' in 'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...e 76, in breaks_as_they_leave\n    raise Broken(SAID)\ntests.test_clock_fault.Broken: the water would not hold still\n')
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert ('the leaving would not be written' in 'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...e 76, in breaks_as_they_leave\n    raise Broken(SAID)\ntests.test_clock_fault.Broken: the water would not hold still\n')
     +  where 'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...e 76, in breaks_as_they_leave\n    raise Broken(SAID)\ntests.test_clock_fault.Broken: the water would not hold still\n' = Fault(tick=181, kept=180, when='Forenoon watch (10:03), 12 June 1805', error='Broken: the water would not hold still',...ion, and the station stays open to another. A withdrawal: the game is saved and the station is released.'), asks=False).trace
     +    where Fault(tick=181, kept=180, when='Forenoon watch (10:03), 12 June 1805', error='Broken: the water would not hold still',...ion, and the station stays open to another. A withdrawal: the game is saved and the station is released.'), asks=False) = <freesail.core.world.World object at 0x7fe872726810>.fault
rd302z/run/tests/test_leaving_in_a_broken_second.py:167: assert ('the leaving would not be written' in 'Traceback (most recent call last):\n  File "/tmp/claude-0/-home-user-FreeSail/e2d459f1-79d4-50d6-9285-0413fe7ccd0b/sc...e 76, in breaks_as_they_leave\n    raise Broken(SAID)\ntests.test_clock_fault.Broken: the water would not hold still\n')
=========================== short test summary info ============================
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_no_models_leaving_is_lost_by_the_failure_of_anothers[a model aboard us]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_no_models_leaving_is_lost_by_the_failure_of_anothers[a model aboard the X]
2 failed, 12 passed in 83.44s (0:01:23)

##### held again where it fails
bringing up nodes...
bringing up nodes...

..........FF..                                                           [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (False)
     +  where False = AgentState(station=Station(name='officer of the watch', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, pol...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False).released
     +    where AgentState(station=Station(name='officer of the watch', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, pol...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False) = <freesail.agents.harness.Harness object at 0x7f25ce91ae50>.agent
rd302z/run/tests/test_leaving_in_a_broken_second.py:169: AssertionError: assert (False)
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (False)
     +  where False = AgentState(station=Station(name='officer of the watch', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, pol...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False).released
     +    where AgentState(station=Station(name='officer of the watch', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, pol...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False) = <freesail.agents.harness.Harness object at 0x7f25cea7c4d0>.agent
rd302z/run/tests/test_leaving_in_a_broken_second.py:169: AssertionError: assert (False)
=========================== short test summary info ============================
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_no_models_leaving_is_lost_by_the_failure_of_anothers[a model aboard us]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_no_models_leaving_is_lost_by_the_failure_of_anothers[a model aboard the X]
2 failed, 12 passed in 86.63s (0:01:26)

##### one leaving made to fail, at six places
== officer of the watch for good | fails at door_act | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released False seatable True other's True seatable False None
    acts logs [True, True] failed's released True seatable False other's True seatable False None
   file has it True | player's, station's words have it False
   any turn or save has it False False
== officer of the watch for good | fails at note | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [False, True] failed's released True seatable False other's True seatable False None
    acts logs [True, True] failed's released True seatable False other's True seatable False None
== officer of the watch for good | fails at record | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [False, True] failed's released True seatable False other's True seatable False None
    acts logs [True, True] failed's released True seatable False other's True seatable False None
== officer of the watch for good | fails at _release | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable False other's True seatable False None
    acts logs [True, True] failed's released True seatable False other's True seatable False None
== officer of the watch for good | fails at _has_left | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable False other's True seatable False None
    acts logs [True, True] failed's released True seatable False other's True seatable False None
== officer of the watch for good | fails at after | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable False other's True seatable False None
    acts logs [True, True] failed's released True seatable False other's True seatable False None
== officer of the watch down+note | fails at door_act | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released False seatable True other's True seatable False None
    acts logs [True, True] failed's released True seatable True other's True seatable False None
== officer of the watch down+note | fails at note | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [False, True] failed's released True seatable True other's True seatable False None
    acts logs [True, True] failed's released True seatable True other's True seatable False None
== officer of the watch down+note | fails at record | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [False, True] failed's released True seatable True other's True seatable False None
    acts logs [True, True] failed's released True seatable True other's True seatable False None
== officer of the watch down+note | fails at _release | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable True other's True seatable False None
    acts logs [True, True] failed's released True seatable True other's True seatable False None
== officer of the watch down+note | fails at _has_left | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable True other's True seatable False None
    acts logs [True, True] failed's released True seatable True other's True seatable False None
== officer of the watch down+note | fails at after | trace line ["and the leaving of ours at the officer of the watch's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable True other's True seatable False None
    acts logs [True, True] failed's released True seatable True other's True seatable False None
== captain for good | fails at door_act | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released False seatable True other's True seatable False None
    acts logs [True, True] failed's released False seatable True other's True seatable False None
   file has it True | player's, station's words have it False
   any turn or save has it False False
== captain for good | fails at note | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [True, False] failed's released True seatable False other's True seatable False None
    acts logs [True, True] failed's released False seatable True other's True seatable False None
== captain for good | fails at record | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [True, False] failed's released True seatable False other's True seatable False None
    acts logs [True, True] failed's released False seatable True other's True seatable False None
== captain for good | fails at _release | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable False other's True seatable False None
    acts logs [True, True] failed's released False seatable True other's True seatable False None
== captain for good | fails at _has_left | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable False other's True seatable False None
    acts logs [True, True] failed's released True seatable True other's True seatable False None
== captain for good | fails at after | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('opted out', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable False other's True seatable False None
    acts logs [True, True] failed's released True seatable False other's True seatable False None
== captain down+note | fails at door_act | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released False seatable True other's True seatable False None
    acts logs [True, True] failed's released False seatable True other's True seatable False None
== captain down+note | fails at note | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [True, False] failed's released True seatable True other's True seatable False None
    acts logs [True, True] failed's released False seatable True other's True seatable False None
== captain down+note | fails at record | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [True, False] failed's released True seatable True other's True seatable False None
    acts logs [True, True] failed's released False seatable True other's True seatable False None
== captain down+note | fails at _release | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable True other's True seatable False None
    acts logs [True, True] failed's released False seatable True other's True seatable False None
== captain down+note | fails at _has_left | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable True other's True seatable False None
    acts logs [True, True] failed's released True seatable True other's True seatable False None
== captain down+note | fails at after | trace line ["and the leaving of hers at the captain's station could not be made again:"] | failed released True [('stood down', 1)] | other [('opted out', 0, True)]
    transcript logs [True, True] failed's released True seatable True other's True seatable False None
    acts logs [True, True] failed's released True seatable True other's True seatable False None
