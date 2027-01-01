# Carried fault 613 pins, Linux, Python 3.11

Commit: 4495653aae92d9febd0b67d4fb4294b6f69a7408
Exit: 1
Summary: 4 failed, 22 passed in 1616.76s (0:26:56)
Selected/deselected as printed: pytest printed none
junit testcases: 26 (22 passed, 4 failed, 0 skipped)

## Failing tests

### test_the_naval_cruise_at_seed_7_has_its_own_constants
```
E       assert [11040] == [10980]
E         
E         At index 0 diff: 11040 != 10980
E         Use -v to get more diff
```

### test_the_naval_cruise_speaks_the_stranger
```
E       AssertionError: assert 107784 == 108093
E        +  where 107784 = Event(tick=107784, ship_time=datetime.datetime(1805, 6, 13, 11, 56, 24), severity=<Severity.NOTABLE: 'notable'>, kind=...tranger, her colours not made out.', actor='sim', subject=None, data={'id': 'ship-13', 'letter': False}, station=False).tick
```

### test_truth_77_the_naval_cruise_sails_under_her_book_with_the_captain_named_and_aside
```
E       AssertionError: cruise
E       assert (2303 == 2194)
E        +  where 2303 = len(<freesail.core.events.Log object at 0x7fbbe0e44790>)
E        +    where <freesail.core.events.Log object at 0x7fbbe0e44790> = <freesail.core.world.World object at 0x7fbbe0e44dd0>.log
```

### test_truth_7_519_bona_anchors_at_seed_7_with_all_hands_called_before_the_mile
```
E       assert 50.7 >= (5 * 10.5)
```

## FAILED / ERROR lines
```
FAILED tests/test_known_truths.py::test_the_naval_cruise_at_seed_7_has_its_own_constants@test_known_truths.py::gate_5c_cruise
FAILED tests/test_known_truths.py::test_the_naval_cruise_speaks_the_stranger@test_known_truths.py::gate_5c_cruise
FAILED tests/test_known_truths.py::test_truth_77_the_naval_cruise_sails_under_her_book_with_the_captain_named_and_aside@test_known_truths.py::gate_5c_cruise
FAILED tests/test_known_truths.py::test_truth_7_519_bona_anchors_at_seed_7_with_all_hands_called_before_the_mile
```

## Passed
tests/test_known_truths.py::test_truth_7_539_the_frigate_sails_from_valletta_through_the_faro_to_palermo
tests/test_known_truths.py::test_truth_7_499_the_frigate_sails_from_port_mahon_to_tarragonas_road_by_her_short_book
tests/test_known_truths.py::test_truth_7_294_the_frigate_sails_from_gibraltar_to_port_mahon_by_her_short_book
tests/test_known_truths.py::test_the_merchant_passage_at_seed_7_has_its_own_constants@test_known_truths.py::gate_5c_cruise
tests/test_known_truths.py::test_the_merchant_passage_casts_the_deep_sea_lead_at_the_iroises_mark@test_known_truths.py::gate_5c_cruise
tests/test_known_truths.py::test_truth_7_200_the_tender_sent_to_plymouth_by_signal_lands_for_a_packet_and_hails_home
tests/test_known_truths.py::test_truth_7_519_the_frigate_sails_from_port_mahon_to_the_fort_genois_by_her_short_book
tests/test_known_truths.py::test_truth_7_279_the_frigate_sails_from_the_downs_to_spithead_by_her_short_book
tests/test_known_truths.py::test_truth_72_the_two_scenarios_replay_to_the_same_digest@test_known_truths.py::gate_5c_cruise
tests/test_known_truths.py::test_the_passage_in_thick_weather_makes_its_landfall_wrong_on_the_reckoning
tests/test_known_truths.py::test_truth_7_498_the_business_carries_the_alfaques_salt_to_barcelona
tests/test_known_truths.py::test_truth_7_274_a_passage_crosses_the_seam_at_1_w_with_the_business_carried
tests/test_known_truths.py::test_truth_7_260_a_ship_in_ordinary_at_brest_is_commissioned_by_the_business_after_the_delay
tests/test_known_truths.py::test_truth_7_519_bona_anchors_by_her_book_once_in_good_water_however_her_hands_stand[as-she-comes]
tests/test_known_truths.py::test_truth_7_519_bona_anchors_by_her_book_once_in_good_water_however_her_hands_stand[all-hands-called]
tests/test_known_truths.py::test_truth_7_519_bona_anchors_by_her_book_once_in_good_water_however_her_hands_stand[short-company]
tests/test_known_truths.py::test_truth_7_519_bona_anchors_by_her_book_once_in_good_water_however_her_hands_stand[short-company-all-hands]
tests/test_known_truths.py::test_the_schooner_on_an_intent_alone_at_seed_7_has_its_own_constants@test_known_truths.py::gate_6a_intent
tests/test_known_truths.py::test_the_schooner_on_an_intent_alone_replays_to_the_same_digest@test_known_truths.py::gate_6a_intent
tests/test_known_truths.py::test_truth_7_168_powder_is_taken_in_at_the_road_not_the_harbour_and_bought_only_of_necessity
tests/test_known_truths.py::test_the_passage_for_gate_5b_at_seed_7_has_its_own_constants@test_known_truths.py::gate_5b_passage
tests/test_known_truths.py::test_truth_78_the_fake_captain_commands_the_merchant_passage_by_its_book_and_six_orders@test_known_truths.py::gate_5c_cruise

nproc: 4
Python 3.11.18
PRETTY_NAME="Ubuntu 24.04.5 LTS"
NAME="Ubuntu"
VERSION_ID="24.04"
