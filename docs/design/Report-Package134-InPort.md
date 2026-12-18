# Package 134, the planner in port: carried fault 135 (report)

The lead's list of 18 December, 06:31 UTC: a small hash of its own, apart from the road and the cable, off the trunk at 07a99408. The fault is number 135 of `docs/dev/CarriedForward-M7.md`, found by the chart session building the marks' ground (step 2b-i). Every run here is on Python 3.11.

## 1. The fault

`Planner.legs_for` (`freesail/world/captains.py`) sails a destination port's `from_sea` track whole, wherever the ship lies. `tests/test_ports.py::test_a_crewed_stranger_in_carrick_road_deals_with_the_port_by_her_own_boat` places a merchant brig in the west side of Carrick Road (50 09.5 N 5 02.5 W), bound for Falmouth. The trunk plans her:

- out past Pendennis Point to 50 03.6 N 4 58.9 W and 50 02.4 N 4 58.0 W (the sea route to the track's first mark);
- 49 52 N 5 06 W, then 50 00 N 4 57 W;
- the outer road, then Carrick Road.

On the trunk's chart the point is drowned and the plan is made. With the point given its ground, her first leg crosses it and her making is refused.

## 2. The rule

**A ship already within the port she is bound for does not go to sea to come in.**

- **Within the port** means within the port's own reach (`reach_nm`, two miles by default, the measure by which a ship at anchor there is in port) of the anchorage her plan ends at. She must also be given no departure.
- **What she sails.** She joins the arrival (the `from_sea` track, the outer road, the `in` track) at its first mark that lies no farther from the anchorage than she does. Every mark before it is behind her and is dropped, and the anchorage is never behind her. The sea route takes her from where she lies to that mark, as it always took a ship to the first mark of the track.
- **Unchanged.** A ship outside the reach sails the `from_sea` track whole, as before. So does a ship given `departing`. Nothing else in the planner is touched: `via`, stations, fishing, and places that are not ports are as they were.

This is the lead's shape (ii), with (i) as the case where every mark but the anchorage is behind her. Every measure comes from the port's own data: its reach and the distances of its own marks from its own anchorage. There is no new number.

For Falmouth the outer road lies 1.80 miles from Carrick Road, inside the two-mile reach. So a ship lying at the outer road is planned to the road (where the tide is waited for) and in, and a ship between the road and the anchorage goes to the anchorage alone.

**Code.** `freesail/world/captains.py` only: `legs_for`, the class's docstring, and two helpers, `_within_port` and `_ahead_of`.

## 3. The truths (`tests/test_captains.py`)

| Test | What it holds | On the trunk's planner |
|---|---|---|
| `test_fault_135_a_ship_lying_in_carrick_road_bound_for_falmouth_plans_no_leg_to_seaward` | The stranger's position: her plan is Carrick Road alone, no leg farther from the anchorage than she lies, none south of her. Asserted on her legs, so it holds on a chart where the point is land. | fails |
| `..._the_edge_of_the_rule_is_the_ports_reach_of_its_anchorage[within]` | 1.95 miles out on the line through the outer road: road and anchorage alone. | fails |
| `..._the_edge_of_the_rule_is_the_ports_reach_of_its_anchorage[without]` | 2.05 miles out: the `from_sea` track whole. | passes (unchanged) |
| `..._between_the_outer_road_and_the_anchorage_the_road_is_behind_her` | Midway between road and anchorage: the anchorage alone. | fails |
| `..._in_the_goulet_bound_for_brest_she_joins_the_inner_track_where_she_lies` | A quarter mile short of the Goulet's last mark, within Brest's reach: that mark and the Bay; no Bertheaume, no Iroise. | fails |
| `..._a_ship_a_mile_outside_the_outer_road_sails_the_from_sea_track_as_before` | A mile to seaward of the outer road: the `from_sea` track whole. | passes (unchanged) |
| `..._a_ship_given_her_departure_is_planned_as_before` | The stranger's position with `departing` Falmouth: out by `to_sea` and back by `from_sea`, as on the trunk. | passes (unchanged) |

Plants: all four tests of the new rule fail on the trunk's planner (`captains.py` as on the trunk, the tests as here). The three guards of what is unchanged pass on both.

**The stranger's test** (`tests/test_ports.py::test_a_crewed_stranger_in_carrick_road_deals_with_the_port_by_her_own_boat`). It rested on the fault:
- **On the trunk:** in her first 361 s the rules captain steers her south toward 50 05.8 N, the first leg of the to-sea-and-back plan. She anchors 1.15 miles from the quay, her boat's pull is 5,100 s, it is back at 11:37:01, and her captain's `go ashore` is taken.
- **With the mend:** she steers for Carrick Road, 0.60 miles off, and anchors 1.40 miles from the quay. Her boat's pull is 5,520 s and it is back at 11:44:01, one second inside the master's noon-sight window (fifteen minutes before the sun's transit). `go ashore` is refused: "You are at the sight."
- **The lead's ruling of 18 December, 10:37 UTC, (a):** the test gives `go ashore` once her captain is no longer at the sight. It waits on that state, not on a count of seconds, with a comment saying why. Every assertion it held stays as it was. A captain at anchor in port held by the sight is carried fault 138, for the captains' pass. The engine is not changed here.

## 4. Old beside new, measured

Every call of `legs_for` was recorded, giving the trunk's plan (the rule switched off) beside the new one at each call. The runs cover:

- every shipped scenario (all 49), at its own seed, from its start for six hours;
- every regatta course (the three courses and the fourteen situations), with the rules captain on the course's intent, for six hours or the course's limit if shorter.

The script is outside the repository.

- **66 runs, 35 of which call the planner: 328 calls, 252 distinct plans.**
- **No plan changes.** No ship in any shipped scenario or regatta course is planned from within her destination port's reach without a departure. This includes `anchor-tideway`, which starts under way at 50 07.5 N 5 01.2 W, 2.5 miles from Carrick Road, outside the reach.
- **No pinned long day moves.** The plans these days are made from are the same, so no pin was re-measured and none is declared moved.
- **Re-measured on the merged tree** (the trunk at `c6edf0d5`, with the polacre, merged in): the same 66 runs, 35 calling the planner, 328 calls and 252 distinct plans, none changed and no run in error. Each run's calls and plans are the same as the first measure's, file by file. No shipped scenario or regatta course sails the polacre, so the count is unchanged.

## 5. The tests run on the hash

By the lead's message of 18 December, 13:36 UTC (stage 1, `docs/gates/README.md`, "What gates a merge, a night and a gate"), the slow tier is not run whole. On the merged tree:

- **Lint and format:** `ruff check .` and `ruff format --check .` are clean.
- **The tests added or changed:** the seven truths in `tests/test_captains.py` and the stranger's test in `tests/test_ports.py` pass.
- **The planner's own slow tests, with `--slow`:** 389 passed, none failed. They cover:
  - the planner and its captains: `test_captains.py`, `test_captain.py`, `test_captain_rules.py`, `test_captain_trials.py`, `test_via.py`, `test_weigh_signals_checkpoint.py`;
  - the ports: `test_ports.py`, `test_lee_ports.py`;
  - the scenarios and the regatta: `test_scenarios.py`, `test_scenario_nations.py`, `test_prize_scenarios.py`, `test_regatta.py`;
  - the consumers `brains.py` and `business.py`: `test_brains.py`, `test_business.py`.
- **Left out:** the tests of `dealings.py` and `ships.py`, which call the planner among much else. They were not run as whole files. The mend changes a plan only for a ship within her destination's reach with no departure. The measure in section 4 finds no such call in any shipped scenario or course, and the one case that makes one, the stranger's, is `test_ports.py`'s, run above.
- **The push check** (the fast tier on Linux) is on the named hash.

The whole slow tier was begun on this tree before the lead's message. It had reached about a quarter of each of its four shards, with no failure, when it was stopped as the message allows.
