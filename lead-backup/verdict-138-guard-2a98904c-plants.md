##### mend out
bringing up nodes...
bringing up nodes...

........................................................................ [ 77%]
.......F...FFFFFFFF.F                                                    [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['agents[].door_seqs', 'station_acts', 'log_end.digest', 'agent_journals.watcher', 'agents[].transcript', 'log_end.lines']
rd302/new/tests/test_clock_fault.py:793: AssertionError: assert not ['agents[].door_seqs', 'station_acts', 'log_end.digest', 'agent_journals.watcher', 'agents[].transcript', 'log_end.lines']
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard us', how='opted out', tick=181, stamp='Forenoon watch (10:03)', reason='Enough.', final=True, asked='', by='the opt_out tool').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard us', how='stood down', tick=181, stamp='Forenoon watch (10:03)', reason='stood down by the officer of the watch: its own word', final=False, asked='', by='the officer of the watch').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard us', how='stood down', tick=181, stamp='Forenoon watch (10:03)', reason='stood down by the officer of the watch: its own word', final=False, asked='', by='the officer of the watch').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard the X', how='opted out', tick=181, stamp='Forenoon watch (10:03)', reason='Enough.', final=True, asked='', by='the opt_out tool').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard the X', how='opted out', tick=181, stamp='Forenoon watch (10:03)', reason='', final=False, asked='', by='the token').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard the X', how='stood down', tick=181, stamp='Forenoon watch (10:03)', reason='stood down by the officer of the watch: its own word', final=False, asked='', by='the officer of the watch').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard the X', how='stood down', tick=181, stamp='Forenoon watch (10:03)', reason='stood down by the officer of the watch: its own word', final=False, asked='', by='the officer of the watch').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert [('stood down...t', 30, True)] == [('stood down...t', 29, True)]
      
      At index 0 diff: ('stood down', 30, False) != ('stood down', 29, False)
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:134: AssertionError: assert [('stood down...t', 30, True)] == [('stood down...t', 29, True)]
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard us', how='opted out', tick=181, stamp='Forenoon watch (10:03)', reason='', final=False, asked='', by='the token').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-for good]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-a stand-down with a note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-a stand-down and no note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-for good]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-by the token]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-a stand-down with a note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-a stand-down and no note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_with_the_deck_a_stand_down_and_a_leaving_after_it_are_both_kept
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-by the token]
10 failed, 83 passed in 168.07s (0:02:48)

##### state not set back
bringing up nodes...
bringing up nodes...

........................................................................ [ 77%]
.......F...FFFFFFFF.F                                                    [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['agents[].door_seqs', 'agent_journals.watcher', 'log_end.lines', 'agents[].transcript', 'log_end.digest', 'station_acts']
rd302/new/tests/test_clock_fault.py:793: AssertionError: assert not ['agents[].door_seqs', 'agent_journals.watcher', 'log_end.lines', 'agents[].transcript', 'log_end.digest', 'station_acts']
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard us', how='opted out', tick=181, stamp='Forenoon watch (10:03)', reason='Enough.', final=True, asked='', by='the opt_out tool').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard us', how='opted out', tick=181, stamp='Forenoon watch (10:03)', reason='', final=False, asked='', by='the token').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard us', how='stood down', tick=181, stamp='Forenoon watch (10:03)', reason='stood down by the officer of the watch: its own word', final=False, asked='', by='the officer of the watch').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard the X', how='opted out', tick=181, stamp='Forenoon watch (10:03)', reason='Enough.', final=True, asked='', by='the opt_out tool').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard the X', how='opted out', tick=181, stamp='Forenoon watch (10:03)', reason='', final=False, asked='', by='the token').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard the X', how='stood down', tick=181, stamp='Forenoon watch (10:03)', reason='stood down by the officer of the watch: its own word', final=False, asked='', by='the officer of the watch').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard the X', how='stood down', tick=181, stamp='Forenoon watch (10:03)', reason='stood down by the officer of the watch: its own word', final=False, asked='', by='the officer of the watch').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert [('stood down...t', 30, True)] == [('stood down...t', 29, True)]
      
      At index 0 diff: ('stood down', 30, False) != ('stood down', 29, False)
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:134: AssertionError: assert [('stood down...t', 30, True)] == [('stood down...t', 29, True)]
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (181 == 180)
     +  where 181 = Leaving(identity='a model aboard us', how='stood down', tick=181, stamp='Forenoon watch (10:03)', reason='stood down by the officer of the watch: its own word', final=False, asked='', by='the officer of the watch').tick
rd302/new/tests/test_leaving_in_a_broken_second.py:82: AssertionError: assert (181 == 180)
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-for good]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-by the token]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-a stand-down and no note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-for good]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-by the token]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-a stand-down with a note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-a stand-down and no note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_with_the_deck_a_stand_down_and_a_leaving_after_it_are_both_kept
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-a stand-down with a note]
10 failed, 83 passed in 170.78s (0:02:50)

##### last act's state not put back
bringing up nodes...
bringing up nodes...

........................................................................ [ 77%]
.......F...FF.FFFFFFF                                                    [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['station_acts[].state._left_note', 'station_acts[].state.agent.samples', 'station_acts[].state.agent.released_reason'...state.agent.last_sample_tick', 'station_acts[].state.agent.last_heard_tick', 'station_acts[].state.agent.left_by', ...]
rd302/new/tests/test_clock_fault.py:793: AssertionError: assert not ['station_acts[].state._left_note', 'station_acts[].state.agent.samples', 'station_acts[].state.agent.released_reason'...state.agent.last_sample_tick', 'station_acts[].state.agent.last_heard_tick', 'station_acts[].state.agent.left_by', ...]
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (False)
     +  where False = AgentState(station=Station(name='second officer', authority=<Authority.OFFICER_2: 'officer, levels 0 to 2'>, policy=Sa...by='', question_text='', asked=[], heard=[], word_reason='', question_reason='', empty_noted=0, report_duty_told=False).released
rd302/new/tests/test_leaving_in_a_broken_second.py:138: AssertionError: assert (False)
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-for good]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-by the token]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-a stand-down and no note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-a stand-down with a note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-for good]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-by the token]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-a stand-down with a note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_with_the_deck_a_stand_down_and_a_leaving_after_it_are_both_kept
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-a stand-down and no note]
10 failed, 83 passed in 199.82s (0:03:19)

##### saves not turned off
bringing up nodes...
bringing up nodes...

........................................................................ [ 77%]
.....................                                                    [100%]
93 passed in 185.94s (0:03:05)

##### saver not put back
bringing up nodes...
bringing up nodes...

........................................................................ [ 77%]
.....................                                                    [100%]
93 passed in 198.88s (0:03:18)

##### left_after not used
bringing up nodes...
bringing up nodes...

........................................................................ [ 77%]
...................F.                                                    [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert [('stood down', 29, False)] == [('stood down...t', 29, True)]
      
      Right contains one more item: ('opted out', 29, True)
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:134: AssertionError: assert [('stood down', 29, False)] == [('stood down...t', 29, True)]
=========================== short test summary info ============================
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_with_the_deck_a_stand_down_and_a_leaving_after_it_are_both_kept
1 failed, 92 passed in 182.54s (0:03:02)

##### the note lost
bringing up nodes...
bringing up nodes...

........................................................................ [ 77%]
.......F......F...FF.                                                    [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['agent_journals.watcher', 'station_acts', 'log_end.lines', 'agents[].transcript[].reason', 'log_end.digest']
rd302/new/tests/test_clock_fault.py:793: AssertionError: assert not ['agent_journals.watcher', 'station_acts', 'log_end.lines', 'agents[].transcript[].reason', 'log_end.digest']
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert [] == [True]
      
      Right contains one more item: True
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:84: assert [] == [True]
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert [] == [True]
      
      Right contains one more item: True
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:84: assert [] == [True]
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert [('opted out', 29, True)] == [('stood down...t', 29, True)]
      
      At index 0 diff: ('opted out', 29, True) != ('stood down', 29, False)
      Right contains one more item: ('opted out', 29, True)
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:134: AssertionError: assert [('opted out', 29, True)] == [('stood down...t', 29, True)]
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-a stand-down with a note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-a stand-down with a note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_with_the_deck_a_stand_down_and_a_leaving_after_it_are_both_kept
4 failed, 89 passed in 179.21s (0:02:59)

##### whoever stood it down
bringing up nodes...
bringing up nodes...

..........................F............................................. [ 77%]
.....................                                                    [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['log_end.lines', 'agent_journals.officer of the watch', 'agents[].transcript', 'log_end.digest', 'station_acts', 'agents[].door_seqs']
rd302/new/tests/test_clock_fault.py:440: AssertionError: assert not ['log_end.lines', 'agent_journals.officer of the watch', 'agents[].transcript', 'log_end.digest', 'station_acts', 'agents[].door_seqs']
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_a_station_let_go_a_deck_passed_and_a_directors_sample_are_on_the_list[her ship strikes]
1 failed, 92 passed in 195.80s (0:03:15)

##### the list: door numbers not cut
bringing up nodes...
bringing up nodes...

.................................F...................................... [ 77%]
.....................                                                    [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert 2 == 1
     +  where 2 = len([5, 8])
     +    where [5, 8] = <freesail.agents.harness.Harness object at 0x7f2240694050>._door_seqs
     +  and   1 = sum(<generator object test_a_station_whose_reply_was_in_the_broken_second_is_saved_as_before_it.<locals>.<genexpr> at 0x7f2241a0a9b0>)
rd302/new/tests/test_clock_fault.py:855: assert 2 == 1
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_a_station_whose_reply_was_in_the_broken_second_is_saved_as_before_it
1 failed, 92 passed in 194.06s (0:03:14)

##### journals not struck
bringing up nodes...
bringing up nodes...

........................................................................ [ 77%]
.....................                                                    [100%]
93 passed in 187.75s (0:03:07)

##### transcripts not struck
bringing up nodes...
bringing up nodes...

..........................F.F....F...................................... [ 77%]
.......F...FFF.FFFFFF                                                    [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['agents[].transcript']
rd302/new/tests/test_clock_fault.py:440: AssertionError: assert not ['agents[].transcript']
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['agents[].transcript']
rd302/new/tests/test_clock_fault.py:440: AssertionError: assert not ['agents[].transcript']
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert (59 == 59 and [{'tick': 0, ... 0, ...}, ...] == [{'tick': 0, ...ournal', ...}]
     +  where 59 = Fault(tick=60, kept=59, when='Morning watch (04:00), 1 June 1805', error='Broken: the water would not hold still', tra...ain:, mark:, aboard:, seat:, unseat:, squadron:, convoy:, cartel:, court:, command: or say as <person>:."), asks=False).kept
     +    where Fault(tick=60, kept=59, when='Morning watch (04:00), 1 June 1805', error='Broken: the water would not hold still', tra...ain:, mark:, aboard:, seat:, unseat:, squadron:, convoy:, cartel:, court:, command: or say as <person>:."), asks=False) = <freesail.core.world.World object at 0x7f6f7c5cead0>.fault
      
      Left contains 3 more items, first extra item: {'tick': 60, 'after_orders': 0, 'reply': {'text': '', 'calls': [{'name': 'journal', 'args': {'note': 'note 2'}}], 'raw': None}, 'after_inputs': 0, ...}
      Use -v to get more diff)
rd302/new/tests/test_clock_fault.py:851: assert (59 == 59 and [{'tick': 0, ... 0, ...}, ...] == [{'tick': 0, ...ournal', ...}]
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['agents[].transcript']
rd302/new/tests/test_clock_fault.py:793: AssertionError: assert not ['agents[].transcript']
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: transcript
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: transcript
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: transcript
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: transcript
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: transcript
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: transcript
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: transcript
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: transcript
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: transcript
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert [] == [('stood down...t', 29, True)]
      
      Right contains 2 more items, first extra item: ('stood down', 29, False)
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:134: AssertionError: assert [] == [('stood down...t', 29, True)]
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_a_station_let_go_a_deck_passed_and_a_directors_sample_are_on_the_list[the watch changes]
FAILED tests/test_clock_fault.py::test_a_station_let_go_a_deck_passed_and_a_directors_sample_are_on_the_list[the director samples]
FAILED tests/test_clock_fault.py::test_a_station_whose_reply_was_in_the_broken_second_is_saved_as_before_it
FAILED tests/test_clock_fault.py::test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-for good]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-by the token]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-a stand-down and no note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-for good]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-by the token]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-a stand-down with a note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-a stand-down and no note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-a stand-down with a note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_with_the_deck_a_stand_down_and_a_leaving_after_it_are_both_kept
13 failed, 80 passed in 170.81s (0:02:50)

##### acts not struck
bringing up nodes...
bringing up nodes...

..........................FFF....F...................................... [ 77%]
.......F...FF.FFFFFFF                                                    [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['station_acts']
rd302/new/tests/test_clock_fault.py:440: AssertionError: assert not ['station_acts']
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['station_acts']
rd302/new/tests/test_clock_fault.py:440: AssertionError: assert not ['station_acts']
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['station_acts']
rd302/new/tests/test_clock_fault.py:440: AssertionError: assert not ['station_acts']
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert [0, 0, 0, 20] == [0, 0, 0, 11]
      
      At index 3 diff: 20 != 11
      Use -v to get more diff
rd302/new/tests/test_clock_fault.py:854: assert [0, 0, 0, 20] == [0, 0, 0, 11]
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['station_acts']
rd302/new/tests/test_clock_fault.py:793: AssertionError: assert not ['station_acts']
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard the X']
      
      At index 0 diff: 'a model aboard us' != 'a model aboard the X'
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert [] == [('stood down...t', 29, True)]
      
      Right contains 2 more items, first extra item: ('stood down', 29, False)
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:134: AssertionError: assert [] == [('stood down...t', 29, True)]
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: acts
    assert ['a model abo...aboard the X'] == ['a model aboard us']
      
      Left contains one more item: 'a model aboard the X'
      Use -v to get more diff
rd302/new/tests/test_leaving_in_a_broken_second.py:96: AssertionError: acts
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_a_station_let_go_a_deck_passed_and_a_directors_sample_are_on_the_list[the watch changes]
FAILED tests/test_clock_fault.py::test_a_station_let_go_a_deck_passed_and_a_directors_sample_are_on_the_list[her ship strikes]
FAILED tests/test_clock_fault.py::test_a_station_let_go_a_deck_passed_and_a_directors_sample_are_on_the_list[the director samples]
FAILED tests/test_clock_fault.py::test_a_station_whose_reply_was_in_the_broken_second_is_saved_as_before_it
FAILED tests/test_clock_fault.py::test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-for good]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-by the token]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-a stand-down and no note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard us-a stand-down with a note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-for good]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-by the token]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-a stand-down with a note]
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_with_the_deck_a_stand_down_and_a_leaving_after_it_are_both_kept
FAILED tests/test_leaving_in_a_broken_second.py::test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left[a model aboard the X-a stand-down and no note]
14 failed, 79 passed in 202.62s (0:03:22)

##### the state not taken as journaled
bringing up nodes...
bringing up nodes...

........................................................................ [ 77%]
.........F...........                                                    [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert {'agent.sessi...tick': 0, ...} == {'agent.sessi...tick': 0, ...}
      
      Omitting 54 identical items, use -vv to show
      Differing items:
      {'agent.heard': ['a word within the broken second']} != {'agent.heard': []}
      Use -v to get more diff
rd302/new/tests/test_clock_fault.py:891: AssertionError: assert {'agent.sessi...tick': 0, ...} == {'agent.sessi...tick': 0, ...}
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_what_the_broken_second_told_a_station_is_in_no_save
1 failed, 92 passed in 286.78s (0:04:46)

##### deck's change made in leaving
bringing up nodes...
bringing up nodes...

........................................................................ [ 77%]
.......F.............                                                    [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert not ['agents[].seatings', 'station_acts']
rd302/new/tests/test_clock_fault.py:793: AssertionError: assert not ['agents[].seatings', 'station_acts']
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it
1 failed, 92 passed in 279.02s (0:04:39)

