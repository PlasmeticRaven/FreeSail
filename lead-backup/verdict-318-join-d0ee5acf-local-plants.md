##### a1 director, another ship's man
E   AssertionError: assert ('ship-1' == 'ship-1'
tests/test_visitor_ashore.py:388: AssertionError: assert ('ship-1' == 'ship-1'
FAILED tests/test_visitor_ashore.py::test_a_seat_held_is_alive_at_home_when_the_director_brings_its_man_off_the_shore
1 failed, 14 passed in 284.89s (0:04:44)
##### a2 director, the player's own ship's man
15 passed in 254.69s (0:04:14)
##### b his own ship's boat
E   AssertionError: assert (Hull('Amazon') is Hull('Lynx'))
tests/test_visitor_ashore.py:375: AssertionError: assert (Hull('Amazon') is Hull('Lynx'))
FAILED tests/test_visitor_ashore.py::test_a_station_let_go_ashore_comes_home_in_his_own_ships_boat
1 failed, 14 passed in 242.92s (0:04:02)
##### c the act not recorded
E   AssertionError: acts
tests/test_visitor_ashore.py:359: AssertionError: acts
FAILED tests/test_visitor_ashore.py::test_a_station_let_go_ashore_is_his_again_at_home_by_every_road[one of before]
1 failed, 14 passed in 363.56s (0:06:03)
##### c2 the state of the station gone to another hull not kept
15 passed in 214.69s (0:03:34)
##### post: both clauses out
E   assert (<freesail.agents.harness.Harness object at 0x7f126939de50> is <freesail.agents.harness.Harness object at 0x7f126939de50> and not True)
E   AssertionError: assert (Hull('X') is Hull('Amazon') or Hull('X') is <freesail.core.world.World object at 0x7f12676c3250>)
tests/test_between_hulls.py:338: AssertionError: assert (Hull('X') is Hull('Amazon') or Hull('X') is <freesail.core.world.World object at 0x7f12676c3250>)
FAILED tests/test_between_hulls.py::test_a_post_another_man_is_bound_to_is_his_and_not_the_visitors
FAILED tests/test_between_hulls.py::test_the_watch_is_manned_in_her_when_her_officer_has_gone_into_a_prize[let go, then sent]
2 failed, 13 passed in 224.03s (0:03:44)
##### post: his company not asked
15 passed in 261.15s (0:04:21)
##### post: who is bound to it not asked
E   assert (<freesail.agents.harness.Harness object at 0x7f44ac072290> is <freesail.agents.harness.Harness object at 0x7f44ac072290> and not True)
FAILED tests/test_between_hulls.py::test_a_post_another_man_is_bound_to_is_his_and_not_the_visitors
1 failed, 14 passed in 242.94s (0:04:02)
copy clean: ''
