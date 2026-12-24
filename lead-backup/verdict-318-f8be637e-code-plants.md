##### whole mend out
bringing up nodes...
bringing up nodes...

FFFF..                                                                   [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   KeyError: 'captain'
tests/test_between_hulls.py:250: KeyError: 'captain'
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   KeyError: 'captain'
tests/test_between_hulls.py:202: KeyError: 'captain'
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   KeyError: 'officer of the watch'
tests/test_between_hulls.py:202: KeyError: 'officer of the watch'
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   KeyError: 'captain'
tests/test_between_hulls.py:264: KeyError: 'captain'
=========================== short test summary info ============================
FAILED tests/test_between_hulls.py::test_a_station_let_go_abroad_in_a_save_of_before_is_taken_again_at_home
FAILED tests/test_between_hulls.py::test_a_station_let_go_abroad_is_taken_again_at_home_when_its_man_is_home[captain]
FAILED tests/test_between_hulls.py::test_a_station_let_go_abroad_is_taken_again_at_home_when_its_man_is_home[officer of the watch]
FAILED tests/test_between_hulls.py::test_a_station_let_go_abroad_and_taken_again_at_home_replays_by_both_roads
4 failed, 2 passed in 115.78s (0:01:55)

##### not at put_aboard
bringing up nodes...
bringing up nodes...

.FFF..                                                                   [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   KeyError: 'captain'
tests/test_between_hulls.py:202: KeyError: 'captain'
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   KeyError: 'captain'
tests/test_between_hulls.py:264: KeyError: 'captain'
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   KeyError: 'officer of the watch'
tests/test_between_hulls.py:202: KeyError: 'officer of the watch'
=========================== short test summary info ============================
FAILED tests/test_between_hulls.py::test_a_station_let_go_abroad_is_taken_again_at_home_when_its_man_is_home[captain]
FAILED tests/test_between_hulls.py::test_a_station_let_go_abroad_and_taken_again_at_home_replays_by_both_roads
FAILED tests/test_between_hulls.py::test_a_station_let_go_abroad_is_taken_again_at_home_when_its_man_is_home[officer of the watch]
3 failed, 3 passed in 93.35s (0:01:33)

##### not at the reseating
bringing up nodes...
bringing up nodes...

F.....                                                                   [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   KeyError: 'captain'
tests/test_between_hulls.py:250: KeyError: 'captain'
=========================== short test summary info ============================
FAILED tests/test_between_hulls.py::test_a_station_let_go_abroad_in_a_save_of_before_is_taken_again_at_home
1 failed, 5 passed in 78.43s (0:01:18)

##### held by another not asked
bringing up nodes...
bringing up nodes...

......                                                                   [100%]
6 passed in 67.28s (0:01:07)

##### the voice not unbound
bringing up nodes...
bringing up nodes...

.FF...                                                                   [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert ('captain, of the x, aboard the amazon' not in {} and not True)
     +  where {} = Hull('Amazon').agents
     +    where Hull('Amazon') = <freesail.core.world.World object at 0x7f64bf34db50>.own
     +  and   True = aboard('captain, of the x, aboard the amazon')
     +    where aboard = <freesail.world.stations.Stations object at 0x7f64be44c0d0>.aboard
     +      where <freesail.world.stations.Stations object at 0x7f64be44c0d0> = Hull('Amazon').stations
     +        where Hull('Amazon') = <freesail.core.world.World object at 0x7f64bf34db50>.own
tests/test_between_hulls.py:206: AssertionError: assert ('captain, of the x, aboard the amazon' not in {} and not True)
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   AssertionError: assert ('officer of the watch, of the x, aboard the amazon' not in {} and not True)
     +  where {} = Hull('Amazon').agents
     +    where Hull('Amazon') = <freesail.core.world.World object at 0x7f64bf853f50>.own
     +  and   True = aboard('officer of the watch, of the x, aboard the amazon')
     +    where aboard = <freesail.world.stations.Stations object at 0x7f64be99af90>.aboard
     +      where <freesail.world.stations.Stations object at 0x7f64be99af90> = Hull('Amazon').stations
     +        where Hull('Amazon') = <freesail.core.world.World object at 0x7f64bf853f50>.own
tests/test_between_hulls.py:206: AssertionError: assert ('officer of the watch, of the x, aboard the amazon' not in {} and not True)
=========================== short test summary info ============================
FAILED tests/test_between_hulls.py::test_a_station_let_go_abroad_is_taken_again_at_home_when_its_man_is_home[captain]
FAILED tests/test_between_hulls.py::test_a_station_let_go_abroad_is_taken_again_at_home_when_its_man_is_home[officer of the watch]
2 failed, 4 passed in 64.55s (0:01:04)

##### whether he is home not asked
bringing up nodes...
bringing up nodes...

...F.F                                                                   [100%]
=================================== FAILURES ===================================
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert (<freesail.agents.harness.Harness object at 0x7f9572aed450> is <freesail.agents.harness.Harness object at 0x7f9572aed450> and False)
     +  where False = <freesail.agents.harness.Harness object at 0x7f9572aed450>.visiting
tests/test_between_hulls.py:234: assert (<freesail.agents.harness.Harness object at 0x7f9572aed450> is <freesail.agents.harness.Harness object at 0x7f9572aed450> and False)
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3
E   assert (<freesail.agents.harness.Harness object at 0x7f66121149d0> is <freesail.agents.harness.Harness object at 0x7f66121149d0> and False)
     +  where False = <freesail.agents.harness.Harness object at 0x7f66121149d0>.visiting
tests/test_between_hulls.py:223: assert (<freesail.agents.harness.Harness object at 0x7f66121149d0> is <freesail.agents.harness.Harness object at 0x7f66121149d0> and False)
=========================== short test summary info ============================
FAILED tests/test_between_hulls.py::test_a_station_taken_again_while_its_man_is_in_the_boat_is_his_when_she_lands_him
FAILED tests/test_between_hulls.py::test_a_station_let_go_abroad_is_a_visitors_while_its_man_is_abroad
2 failed, 4 passed in 62.97s (0:01:02)

