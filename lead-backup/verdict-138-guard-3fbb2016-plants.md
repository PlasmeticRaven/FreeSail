##### journal must out
bringing up nodes...
bringing up nodes...

..F...........FF......                                                   [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert 2 == 0
     +  where 2 = len(<freesail.agents.journal.Journal object at 0x7fc4010566d0>)
     +    where <freesail.agents.journal.Journal object at 0x7fc4010566d0> = <function person_journal at 0x7fc40ef499e0>(<freesail.core.world.World object at 0x7fc402283490>, Person(id='mate', name='Mr Cannon', role='mate', skill=0.878, place='quarterdeck', hull='ship-1', home='ship-1', sick=... asleep='', by_hand=True, told={}, turned_in_from=''), ashore_at='', dead=False, confined_to='', liberty=(), cartel=''))
tests/test_ship_not_there.py:1223: AssertionError: assert 2 == 0
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert 'Aboard the X.' not in '[{"tick": 6..."the fake"}]'
      
      'Aboard the X.' is contained here:
      ?           ^^
         "text": "Aboard the X.", "by": "the fake"}, {"tick": 121, "stamp": "Forenoon watch (10:02)", "kind": "note", "text": "Aboard the X.", "by": "the fake"}, {"tick": 181, "stamp": "Forenoon watch (10:03)", "kind": "note", "text": "Aboard the X.", "by": "the fake"}, {"tick": 241, "stamp": "Forenoon watch (10:04)", "kind": "note", "text": "Aboard the X.", "by": "the fake"}, {"tick": 360, "stamp": "Forenoon watch (10:06)", "kind": "agent.deck", "text": "Took the deck from Mr Bradley.", "by": "the fake"}, {"tick": 383, "stamp": "Forenoon wa...
      
      ...Full output truncated, use '-vv' to show
tests/test_ship_not_there.py:1180: assert 'Aboard the X.' not in '[{"tick": 6..."the fake"}]'
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert 'Aboard the X.' not in '[{"tick": 6..."the fake"}]'
      
      'Aboard the X.' is contained here:
      ?           ^^^^^^^^^^^^^                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  ...
      
      ...Full output truncated, use '-vv' to show
tests/test_ship_not_there.py:1180: assert 'Aboard the X.' not in '[{"tick": 6..."the fake"}]'
=========================== short test summary info ============================
FAILED tests/test_ship_not_there.py::test_a_second_man_of_the_name_at_an_emptied_seat_keeps_his_journal
FAILED tests/test_ship_not_there.py::test_truth_7_998_the_next_at_an_emptied_seat_is_not_given_the_last_ones_journal[held]
FAILED tests/test_ship_not_there.py::test_truth_7_998_the_next_at_an_emptied_seat_is_not_given_the_last_ones_journal[had left for good]
3 failed, 19 passed in 212.81s (0:03:32)

##### deleted, not replaced
bringing up nodes...
bringing up nodes...

..F...................                                                   [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (<freesail.agents.journal.Journal object at 0x7f29b135b850> is <freesail.agents.journal.Journal object at 0x7f29b094c1d0>)
     +  where <freesail.agents.journal.Journal object at 0x7f29b135b850> = <function person_journal at 0x7f29bf0699e0>(<freesail.core.world.World object at 0x7f29b189be90>, Person(id='mate', name='Mr Cannon', role='mate', skill=0.904, place='quarterdeck', hull='ship-2', home='ship-2', sick=... asleep='', by_hand=True, told={}, turned_in_from=''), ashore_at='', dead=False, confined_to='', liberty=(), cartel=''))
tests/test_ship_not_there.py:1222: AssertionError: assert (<freesail.agents.journal.Journal object at 0x7f29b135b850> is <freesail.agents.journal.Journal object at 0x7f29b094c1d0>)
=========================== short test summary info ============================
FAILED tests/test_ship_not_there.py::test_a_second_man_of_the_name_at_an_emptied_seat_keeps_his_journal
1 failed, 21 passed in 157.34s (0:02:37)

##### S1 out
bringing up nodes...
bringing up nodes...

..............F.......                                                   [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: ["It was written by another build, and is replayed from its orders under this one's rules, by its stations' acts (writ...), tick 0, and Forenoon watch (10:00), tick 1. From there the Amazon's log is another game's from the same beginning."]
    assert False
     +  where False = any(<generator object test_truth_7_998_the_next_at_an_emptied_seat_is_not_given_the_last_ones_journal.<locals>.<genexpr> at 0x7f5c0ab34790>)
tests/test_ship_not_there.py:1172: AssertionError: ["It was written by another build, and is replayed from its orders under this one's rules, by its stations' acts (writ...), tick 0, and Forenoon watch (10:00), tick 1. From there the Amazon's log is another game's from the same beginning."]
=========================== short test summary info ============================
FAILED tests/test_ship_not_there.py::test_truth_7_998_the_next_at_an_emptied_seat_is_not_given_the_last_ones_journal[had left for good]
1 failed, 21 passed in 164.50s (0:02:44)

##### S8 out
bringing up nodes...
bringing up nodes...

.....F................                                                   [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert ([] == ['officer of ...tch of the X']
      
      Right contains one more item: 'officer of the watch of the X'
      Use -v to get more diff)
tests/test_ship_not_there.py:1271: AssertionError: assert ([] == ['officer of ...tch of the X']
=========================== short test summary info ============================
FAILED tests/test_ship_not_there.py::test_truth_7_998_a_right_seat_is_kept_by_an_older_save_that_knows_her_name[followed once]
1 failed, 21 passed in 157.46s (0:02:37)

##### S8 without the later act
bringing up nodes...
bringing up nodes...

...F..................                                                   [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert ['officer of ...tch of the X'] == []
      
      Left contains one more item: 'officer of the watch of the X'
      Use -v to get more diff
tests/test_ship_not_there.py:1293: AssertionError: assert ['officer of ...tch of the X'] == []
=========================== short test summary info ============================
FAILED tests/test_ship_not_there.py::test_a_seat_is_held_to_the_tick_before_she_went_and_not_at_it[the tick itself, an older save]
1 failed, 21 passed in 162.72s (0:02:42)

##### S8 without the name
bringing up nodes...
bringing up nodes...

.......F........F.....                                                   [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (['officer of ...tch of the X'] == []
      
      Left contains one more item: 'officer of the watch of the X'
      Use -v to get more diff)
tests/test_ship_not_there.py:1274: AssertionError: assert (['officer of ...tch of the X'] == []
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   ValueError: not enough values to unpack (expected 1, got 0)
tests/test_ship_not_there.py:1149: ValueError: not enough values to unpack (expected 1, got 0)
=========================== short test summary info ============================
FAILED tests/test_ship_not_there.py::test_truth_7_998_a_right_seat_is_kept_by_an_older_save_that_knows_her_name[never followed]
FAILED tests/test_ship_not_there.py::test_truth_7_998_where_no_name_tells_a_seat_is_left_empty_and_said[a tick before]
2 failed, 20 passed in 162.66s (0:02:42)

##### gone at or later
bringing up nodes...
bringing up nodes...

.F....................                                                   [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert ['officer of ...tch of the X'] == []
      
      Left contains one more item: 'officer of the watch of the X'
      Use -v to get more diff
tests/test_ship_not_there.py:1293: AssertionError: assert ['officer of ...tch of the X'] == []
=========================== short test summary info ============================
FAILED tests/test_ship_not_there.py::test_a_seat_is_held_to_the_tick_before_she_went_and_not_at_it[the tick itself]
1 failed, 21 passed in 170.41s (0:02:50)

##### opening not written
bringing up nodes...
bringing up nodes...

....FFF...                                                               [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert [] == ['consort', 'lynx']
      
      Right contains 2 more items, first extra item: 'consort'
      Use -v to get more diff
tests/test_set_from_outside.py:121: AssertionError: assert [] == ['consort', 'lynx']
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert [] == ['consort', 'lynx']
      
      Right contains 2 more items, first extra item: 'consort'
      Use -v to get more diff
tests/test_set_from_outside.py:121: AssertionError: assert [] == ['consort', 'lynx']
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert [] == ['consort', 'lynx']
      
      Right contains 2 more items, first extra item: 'consort'
      Use -v to get more diff
tests/test_set_from_outside.py:121: AssertionError: assert [] == ['consort', 'lynx']
=========================== short test summary info ============================
FAILED tests/test_set_from_outside.py::test_truth_7_998_a_ship_the_harbour_opened_before_her_seat_was_taken[reserves]
FAILED tests/test_set_from_outside.py::test_truth_7_998_a_ship_the_harbour_opened_before_her_seat_was_taken[asks the rule]
FAILED tests/test_set_from_outside.py::test_truth_7_998_a_ship_the_harbour_opened_before_her_seat_was_taken[opens the door]
3 failed, 7 passed in 51.19s

##### budget not given again
bringing up nodes...
bringing up nodes...

.......FFF                                                               [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 9652ddfa0f52...rewed as a ship of her own in the game as it was played; its replay never crewed her: the game is not the one played.']
    assert {'the ship': ...c375462eb3d8'} == {'the ship': ...d1294cd84204'}
      
      Omitting 2 identical items, use -vv to show
      Right contains 1 more item:
      {'two-brothers': 'e1f823f398451a82694e023fda918744d479b56bf6c440b24a47d1294cd84204'}
      Use -v to get more diff
tests/test_set_from_outside.py:31: AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 9652ddfa0f52...rewed as a ship of her own in the game as it was played; its replay never crewed her: the game is not the one played.']
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 9652ddfa0f52...tick 60, and Forenoon watch (10:02), tick 130. From there the Renard's log is another game's from the same beginning."]
    assert {'the ship': ...f77ce82d40de'} == {'the ship': ...c375462eb3d8'}
      
      Omitting 1 identical items, use -vv to show
      Differing items:
      {'renard': '69fd72bceb932a527e3c643dd92bfdaf9c3dc828aecb9f24e24492cf8eb2fde2'} != {'renard': '77f99a5dcd9b0baf8a67b5988a5e6973ba9047939731476ffee6c375462eb3d8'}
      Left contains 1 more item:
      {'two-brothers': '8b6f2c1aeec457a0f6bd48f7d78140d79214b24c00d556063c10f77ce82d40de'}
      Use -v to get more diff
tests/test_set_from_outside.py:31: AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 9652ddfa0f52...tick 60, and Forenoon watch (10:02), tick 130. From there the Renard's log is another game's from the same beginning."]
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 9652ddfa0f52...tick 74, and Forenoon watch (10:02), tick 130. From there the Amazon's log is another game's from the same beginning."]
    assert {'the ship': ...f77ce82d40de'} == {'the ship': ...a64ec80acedb'}
      
      Differing items:
      {'the ship': '9aed4b48097c73dfb222ca784f9effd447ab623acb4f0a8d5efb28bc2b96cadf'} != {'the ship': 'a999e3deae0ca97a086229481e671c4878178e7080aaa7606df9a64ec80acedb'}
      Left contains 2 more items:
      {'renard': '69fd72bceb932a527e3c643dd92bfdaf9c3dc828aecb9f24e24492cf8eb2fde2',
       'two-brothers': '8b6f2c1aeec457a0f6bd48f7d78140d79214b24c00d556063c10f77ce82d40de'}
      Use -v to get more diff
tests/test_set_from_outside.py:31: AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 9652ddfa0f52...tick 74, and Forenoon watch (10:02), tick 130. From there the Amazon's log is another game's from the same beginning."]
=========================== short test summary info ============================
FAILED tests/test_set_from_outside.py::test_truth_7_998_an_older_game_taken_up_from_its_checkpoint_keeps_its_budget
FAILED tests/test_set_from_outside.py::test_truth_7_998_the_crewed_budget_a_driver_set_is_in_the_save[--crewed-cap-1]
FAILED tests/test_set_from_outside.py::test_truth_7_998_the_crewed_budget_a_driver_set_is_in_the_save[--crewed-range-2]
3 failed, 7 passed in 59.54s

##### what it began with not kept
bringing up nodes...
bringing up nodes...

.......F..                                                               [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules f2b72e2a365c...0, and Forenoon watch (10:03), tick 180. From there the Two Brothers's log is another game's from the same beginning."]
    assert {'the ship': ...f77ce82d40de'} == {'the ship': ...d1294cd84204'}
      
      Omitting 1 identical items, use -vv to show
      Differing items:
      {'two-brothers': '8b6f2c1aeec457a0f6bd48f7d78140d79214b24c00d556063c10f77ce82d40de'} != {'two-brothers': 'e1f823f398451a82694e023fda918744d479b56bf6c440b24a47d1294cd84204'}
      {'renard': '69fd72bceb932a527e3c643dd92bfdaf9c3dc828aecb9f24e24492cf8eb2fde2'} != {'renard': '77f99a5dcd9b0baf8a67b5988a5e6973ba9047939731476ffee6c375462eb3d8'}
      Use -v to get more diff
tests/test_set_from_outside.py:31: AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules f2b72e2a365c...0, and Forenoon watch (10:03), tick 180. From there the Two Brothers's log is another game's from the same beginning."]
=========================== short test summary info ============================
FAILED tests/test_set_from_outside.py::test_truth_7_998_an_older_game_taken_up_from_its_checkpoint_keeps_its_budget
1 failed, 9 passed in 75.06s (0:01:15)

##### never reached not asked
bringing up nodes...
bringing up nodes...

.FF.......                                                               [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 84c67fac7ca4...noon watch, 4 bells (10:00), tick 0, that the Amazon's director's notes differ; the parting may have begun before it."]
    assert {'the ship': ...091363c2eee4'} == {'the ship': ...b06fb2e77c5c'}
      
      Differing items:
      {'the ship': 'a38426f8260f1c2fd5e6674f919d38984c0ab149287ff3580c62091363c2eee4'} != {'the ship': 'a7a912d35f84c6eb6b81f4f33ab4a46262e84d081c5474e7021cb06fb2e77c5c'}
      Use -v to get more diff
tests/test_set_from_outside.py:31: AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 84c67fac7ca4...noon watch, 4 bells (10:00), tick 0, that the Amazon's director's notes differ; the parting may have begun before it."]
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 84c67fac7ca4...noon watch, 4 bells (10:00), tick 0, that the Amazon's director's notes differ; the parting may have begun before it."]
    assert {'the ship': ...4561077d12ba'} == {'the ship': ...b06fb2e77c5c'}
      
      Differing items:
      {'the ship': '7181ebb02492b548c4fbe64f30c3f799fb4fac97615f1f1467564561077d12ba'} != {'the ship': 'a7a912d35f84c6eb6b81f4f33ab4a46262e84d081c5474e7021cb06fb2e77c5c'}
      Use -v to get more diff
tests/test_set_from_outside.py:31: AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 84c67fac7ca4...noon watch, 4 bells (10:00), tick 0, that the Amazon's director's notes differ; the parting may have begun before it."]
=========================== short test summary info ============================
FAILED tests/test_set_from_outside.py::test_truth_7_998_a_replay_gives_the_harbours_answer_to_a_directors_seat_again[through one the harbour refused]
FAILED tests/test_set_from_outside.py::test_truth_7_998_a_replay_gives_the_harbours_answer_to_a_directors_seat_again[a model they do not]
2 failed, 8 passed in 65.77s (0:01:05)

##### harbour asked in a replay
bringing up nodes...
bringing up nodes...

F.........                                                               [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 60a2bbfd445f...noon watch, 4 bells (10:00), tick 0, that the Amazon's director's notes differ; the parting may have begun before it."]
    assert {'the ship': ...b06fb2e77c5c'} == {'the ship': ...adf183bc3eac'}
      
      Differing items:
      {'the ship': 'a7a912d35f84c6eb6b81f4f33ab4a46262e84d081c5474e7021cb06fb2e77c5c'} != {'the ship': '812ebd8a2305f57c6d869d289c6fcd8b95943a664510aa7da551adf183bc3eac'}
      Use -v to get more diff
tests/test_set_from_outside.py:31: AssertionError: ["Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m8a, rules 60a2bbfd445f...noon watch, 4 bells (10:00), tick 0, that the Amazon's director's notes differ; the parting may have begun before it."]
=========================== short test summary info ============================
FAILED tests/test_set_from_outside.py::test_truth_7_998_a_replay_gives_the_harbours_answer_to_a_directors_seat_again[through a command-line agent]
1 failed, 9 passed in 63.79s (0:01:03)

##### journals not put back
bringing up nodes...
bringing up nodes...

.....F..F..F                                                             [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: {'hull_logs', 'hulls'}
    assert not ['hulls', 'hull_logs']
tests/test_clock_fault.py:676: AssertionError: {'hull_logs', 'hulls'}
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: {'hull_logs', 'hulls'}
    assert not ['hulls', 'hull_logs']
tests/test_clock_fault.py:738: AssertionError: {'hull_logs', 'hulls'}
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: {'hull_logs', 'hulls'}
    assert not ['hull_logs', 'hulls']
tests/test_clock_fault.py:676: AssertionError: {'hull_logs', 'hulls'}
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_a_station_moved_in_the_broken_second_leaves_from_where_it_was[our officer goes across]
FAILED tests/test_clock_fault.py::test_the_player_moved_in_the_broken_second_is_shown_where_he_was[seated]
FAILED tests/test_clock_fault.py::test_a_station_moved_in_the_broken_second_leaves_from_where_it_was[a nobody's journal goes across]
3 failed, 9 passed in 132.73s (0:02:12)

##### seat not put back
bringing up nodes...
bringing up nodes...

..........F.                                                             [100%]
=================================== FAILURES ===================================
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert ((Hull('X'), ...fa1d0895610>]) == ((Hull('Amazo...95610>, None])
      
      At index 0 diff: (Hull('X'), Station(name='second officer, of the amazon, aboard the x', authority=<Authority.PASSENGER: 'passenger, no order'>, policy=SamplingPolicy(every_s=1800, events=frozenset({'urgent', 'notable'}), lockstep=False, kinds=frozenset()), patience_s=14400, brief="You are the person the situation names, aboard another ship as a visitor: your station has gone with you from your own ship, and here you have a passenger's reach and no more. You read every reading and every query of the ship you are aboard ('where am I' says where you stand), speak and ask ...
      
      ...Full output truncated, use '-vv' to show
tests/test_clock_fault.py:736: assert ((Hull('X'), ...fa1d0895610>]) == ((Hull('Amazo...95610>, None])
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_the_player_moved_in_the_broken_second_is_shown_where_he_was[seated]
1 failed, 11 passed in 146.33s (0:02:26)

##### followed not put back
bringing up nodes...
bringing up nodes...

..........F.                                                             [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert (None, 'ship-... [None, None]) == (None, 'the s... [None, None])
      
      At index 1 diff: 'ship-1' != 'the ship'
      Use -v to get more diff
tests/test_clock_fault.py:736: AssertionError: assert (None, 'ship-... [None, None]) == (None, 'the s... [None, None])
=========================== short test summary info ============================
FAILED tests/test_clock_fault.py::test_the_player_moved_in_the_broken_second_is_shown_where_he_was[the captain]
1 failed, 11 passed in 146.05s (0:02:26)

