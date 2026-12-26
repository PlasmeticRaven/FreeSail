# Package 134, the planner in port: carried fault 135 (report)

This work follows the lead's list of 18 December, 06:31 UTC. The rule is the one the lead ruled at 16:28 UTC the same day. It is a small hash of its own, apart from the road and the cable. The fault is number 135 of `docs/dev/CarriedForward-M7.md`. The chart session found it while building the marks' ground (step 2b-i). Every run here is on Python 3.11. The measures ran on the tree merged with the trunk at `2f411455`. The first hash (f93bb29d) was merged with the trunk at `1b67a536`, which records carried fault 147. This second hash adds the lead's list of 18 December, 22:46 UTC, as ruled at 23:55 UTC: the far order, the let-go's pin, the land between, the arrived finding read once, and the work-round's words. The must is carried (section 10). It is merged with the trunk at `74abd6f6`.

## 1. The fault

`Planner.legs_for` (`freesail/world/captains.py`) sails a destination port's `from_sea` track whole, wherever the ship lies. The crewed stranger of `tests/test_ports.py` lies in Carrick Road, bound for Falmouth. The trunk plans her:

- out past Pendennis Point to 50 03.6 N 4 58.9 W and 50 02.4 N 4 58.0 W;
- to 49 52 N 5 06 W, then 50 00 N 4 57 W;
- to the outer road, then Carrick Road.

The Fly of `tests/test_ship_changed.py` (`fly_given_at_falmouth`) is placed where she lies in Carrick Road. The trunk plans her the same way.

## 2. The rule as ruled: A, arrived where she lies

**A ship bound for a port, given no departure, that has already arrived is planned the anchorage alone.** She comes to an anchor where she lies, with no leg sailed.

"Arrived" has two conditions, and both are the game's own:

1. **Within the anchorage's own ground.** She is no farther from the anchorage than the anchorage leg's `reached_nm`, the distance at which the captain already counts that leg reached. In `Planner._port_track` the anchorage leg is given **0.5 nm**. The other figures there are 0.4 for the in-marks, 1.5 for the road and 0.6 for the out-marks. This is confirmed in the code (`captains.py`, the anchorage leg at `reached = 0.5`). The new `Planner._anchorage_leg` uses the same leg, or a leg of 0.5 nm at the anchorage where a port has no in-track.
2. **In water fit for her where she lies, by the berth rule.** This is `regimes.floats_on_her_circle(chart, tide, at, figures, BERTH_UNDER_KEEL_M)`: a fathom under her keel at the lowest tide on her whole swinging circle. Her figures come from `regimes.figures_of_ship` for the player's ship and `figures_of_file` for a far vessel. Without her figures, or without a chart, her water is unknown and she has not arrived.

3. **No land between her and the anchorage** (the lead's list of 18 December, 22:46 UTC, MAY 1). The half mile is a straight line, so a ship within it across a point or a mole has not arrived. This uses the chart's own test of a line against the land (`Chart.line_shore`, one call). That test does not try the first cable for a crossing, so land within a cable of her is not seen.
   - A search over all 127 ports at the arrival's distances found such places at Arrecife and Bougie.
   - The truth: `test_fault_135_land_between_her_and_the_anchorage_is_not_arrived` (Bougie, a third of a mile east of the mark, across the cape). It fails with the test taken out.

Outside these conditions, or with `departing`, the plan is the trunk's, made by the trunk's code. Nothing else in the planner is touched.

**A far body that has arrived** is planned the anchorage leg, and sails up to half a mile to its mark: "comes to an anchor where she lies" is true of the near captain alone (the lead's reader of the code, 18 December). Said here; not mended.

**Code:**
- `freesail/world/captains.py`:
  - `legs_for` gains a `figures` argument. Where it is not given, the plan is the trunk's.
  - the new `Planner.arrived` and `Planner._anchorage_leg`;
  - `Captain._plan`, which hands the ship's figures and tells `_passage` whether she arrived. It reads the planner's own finding (`Planner.found_arrived`, set by `legs_for`), so the circle's depth is read once a planning and not twice (MAY 2);
  - `Captain._passage`, which takes the anchorage leg as reached at once (`_leg_reached`, "come to an anchor"), with no course shaped;
  - the new `Captain._berth_figures`.
- `freesail/world/brains.py`: `FarCaptain._plan` hands the far vessel's figures, through the new `FarCaptain._berth_figures`. The far plan is still made of the legs, so the stranger steers to the anchorage and anchors (section 6).
- `freesail/world/ships.py`: `port_course`, the far order's course for a port, hands the planner the vessel's figures through `brains.berth_figures_of`. `FarCaptain._berth_figures` now reads the same function. Its only caller is `crews.far_order`: a crewed ship at far detail ordered "shape a course for <port>", by the player or a station.
  - **Before:** this hash first named the caller `plan_for` and left it as found. It passed no figures, so a ship lying in Carrick Road ordered for Falmouth by that road was given the port's track from the sea whole.
  - **The ruling:** the lead ruled it in on 18 December, 22:34 UTC.
  - **Its truth:** `tests/test_crews.py::test_fault_135_a_far_course_for_the_port_she_lies_in_comes_to_an_anchor_where_she_lies`. It fails with `ships.py` as at f93bb29d: the plan names "50 03.6 N 4 58.9 W" and on to Carrick Road. It passes with the mend: Carrick Road and the anchor.

## 3. Why B is dropped: the Fly on the 3f1a709e tree, tick by tick

B was "a direct joining only where the leg is clear". The lead's test for B: if a ship sailing a clear leg can still be put on a rock by her own wear or tack, B is dropped and A alone is the mend. **She can, so B is dropped.**

This is the Fly on `3f1a709e`, the B tree, as `tests/test_ship_changed.py` takes her up. It is carried fault 147. The reproduction:
- **The world:** `fly_given_at_falmouth()`. That is `tests/test_ports.py`'s `at_anchor_in(CARRICK_ROAD)`: the frigate at anchor in Carrick Road, `make_world` seed 7, 10 June 1805 at 10:00, wind from 225° at 12 knots, no gusts and no variability, the `channel-west` chart. The director's `ship:` order puts the merchant brig Fly at 50 09.9 N 5 02.3 W, bound for Falmouth. After 120 s the `command:` order gives her to the player.
- **The player's orders:** `go to the boat`, then `come alongside the Fly`.
- **The run:** on, one second at a time. Every line below is her own log (`hull.log`), and the ticks are the world's.

The ticks:
- **720.** Her standing orders in pilot water run: 'pilot water' (a bearing and a fix), then 'the lead in pilot water' ("heaving the lead"). Her captain replans 401 m from the anchorage mark, within 0.5 nm. The plan is Carrick Road alone, and her course is shaped N by E.
  - **Her line** runs from where she lies to the mark. The planner's `clear` returns True on it. Its least depth is 12.99 m against her draught of 3.5 m, and its length is 424 m. The Lugo rock lies 920 m off the line, behind her start.
  - **The leg was clear.**
- **721.** "A hand into the chains with the lead": the sounding's evolution begins.
- **780.** "Steady, full and by". Then three things happen in the same second:
  - the standing order 'trim to the course' begins to brace eight yards to the wind on the starboard bow;
  - the captain's order "steering n by e" is given;
  - the helm answers: "N by E lies across the wind from her head ... she is worn round for it. **'Wear ship' will follow 'heave the lead', which the hands are still at.**"
- **781.** "Only five hands to the fore yard; the rest are heaving the lead." Each of the other six yards waits: "not hands enough ... the watch is heaving the lead and bracing the fore yard". The wear waits behind 'heave the lead'.
- **813.** The cast is made: "Quarter less seventeen; mud". This ends the sounding.
- **834 to 1049.** The yards are braced one at a time, "only seven hands" to each, some 36 s a yard.
- **840.** "Come to an anchor" is ordered and "will follow 'wear ship'".
- **900.** The lookout calls "Land ahead, fine on the larboard bow, nine cables: she is standing into it". Nothing is done:
  - `leg_i` is past the plan's end;
  - she has no pilot aboard;
  - the port gives no `pilot_warns`.
- **1084.** "Braced eight yards to the wind". In the same second, "All hands! (to wear ship)" and "Up helm". The Lugo is 258 m off, bearing 66°. All this while she has stood on to the SSE at about 2.4 knots, some 1.2 km.
- **1138.** "Wind aft." The wear's own run took 54 s.
- **1141.** At heading 56°, the new sounding waits behind the wear. She strikes the Lugo rock "at four knots".

**The lead's question:** is it the sounding's order holding the helm's order, or the wear itself begun late?
- **It is an order held in a queue, not a wear begun late.** The wear's own run was 54 s, from its order to the wind aft.
- **Why the wear was not given in time:** the helm's order was held, 304 s in all (780 to 1084), behind routine evolutions:
  - **First, 33 s behind the sounding (780 to 813).** The log names it: "'Wear ship' will follow 'heave the lead'".
  - **Then 271 s, to 1084, behind the bracing of the 'trim to the course'.** That bracing is ordered in the same second as the helm. It braced the eight yards for the new course one at a time, short-handed, while she still stood on the old.
- **What is read and what is inferred:** the log names only 'heave the lead' as the holder. That the bracing held the wear after 813 is my reading of it: the wear begins in the second the bracing ends. No line of the log says so.
- **"Come to an anchor" (840)** was held behind the wear in the same way.

**Why she left the line:** the order to wear, held behind routine evolutions, and then the wear toward the rock. It is not her plan. **It is not mended here.**

There is a second case of the same family, on the trunk and under A alike:
- The Fly is placed with the wind from 180°. The far brain's departing plan puts her toward Trefusis Point.
- At 720 there is land close ahead, two cables. "Put about" waits behind "heave the lead", which is the same queue.
- She takes the ground on mud at 841.

This is the trunk's own behaviour, and A does not change it.

## 4. The Fly in seven winds, the trunk beside A

The Fly is placed where she lies, with the wind as given, and run to tick 3000.

| Wind | Trunk | A |
|---|---|---|
| 225° | The plan goes to sea and back. Anchored at 1741, brought up at 2597. | Plan "Carrick Road", anchored, brought up, no ground. 561 m from where she planned to where she let go, in 29.1 m. |
| 135° | The plan goes to sea and back. | As 225°: 481 m, in 5.1 m. |
| 0° | The plan goes to sea and back. | As 225°: 694 m. |
| 90° | The plan goes to sea and back. | As 225°: 714 m. |
| 315° | The plan goes to sea and back. | As 225°: 699 m. |
| 45°, 270° | By 720 she has run beyond 0.5 nm on the far brain's departing plan. | Not arrived, so the trunk's plan applies, the same as the trunk. |
| 180° | Aground on mud at 841 (section 3). | The same. |

Under A the distance carried from her plan to her let-go is 0.26 to 0.39 nm.

## 5. The truths (`tests/test_captains.py`, `test_fault_135_*`, 14 cases; and one in `tests/test_crews.py`)

| Test | What it holds |
|---|---|
| `..._a_ship_arrived_in_carrick_road_is_planned_the_anchorage_alone[the stranger, the Fly]` | Both positions, with their figures: the plan is Carrick Road alone. |
| `..._the_anchorage_ground_is_the_anchorage_legs_own_reached_distance` | The rule's distance is the anchorage leg's `reached_nm`, 0.5. |
| `..._the_edge_of_the_rule_is_half_a_mile_from_the_anchorage[within, without]` | 0.49 nm toward the outer road: the anchorage alone. 0.51 nm: the trunk's plan. |
| `..._without_her_figures_her_water_is_unknown_and_the_plan_is_the_trunks` | With no figures, the trunk's plan. |
| `..._water_not_fit_for_her_where_she_lies_is_not_arrived` | A hull of 36.6 m draught where the Fly lies: not arrived, so the trunk's plan. |
| `..._a_ship_given_her_departure_is_planned_as_before` | With `departing`: the trunk's plan. |
| `..._a_ship_a_mile_outside_the_outer_road_sails_the_from_sea_track_as_before` | The `from_sea` track whole. |
| `..._land_between_her_and_the_anchorage_is_not_arrived` | At Bougie, a third of a mile from the mark across the cape: not arrived. |
| `..._a_brig_where_the_fly_lies_comes_to_an_anchor_where_she_lies[225.0, 135.0, 0.0]` | Sailed in three winds, to tick 2400. Her plan is "Carrick Road". The order to come to an anchor is given in the same second as the plan, and no course is shaped for the mark. She is anchored and brought up, never aground, and lets go within 0.5 nm of where she lay at her plan. |
| `..._the_fly_does_not_strike_the_lugo_coming_to_her_anchor` | The Fly as `test_ship_changed` takes her up (`fly_given_at_falmouth`, the boat orders), run to 2400: never aground, and brought up. |

**Plants:**
- On the `3f1a709e` tree (B), all four sailed tests fail. The Lugo test shows her grounding on the Lugo.
- On the trunk, the three sailed tests of A fail on the plan's words. The Lugo test fails too: she is brought up only at 2597, after 2400.
- The planner-level tests use the new `figures` argument, so they error on the older trees.
- **The let-go pinned (the lead's list of 18 December, SHOULD).** With the arrived branch's `_leg_reached` call taken out of `Captain._passage`, the three sailed truths fail. The order to come to an anchor comes at 780, 780 and 840 against the plan at 720: she shapes for the mark and anchors later. Before this, all thirteen passed with the call out.
- **The land test taken out:** the Bougie truth fails (arrived reads True across the cape).

The four sailed tests take 10 to 11 s each, so they are entered in `tests/conftest.py`'s `SLOW_TESTS`. By `docs/gates/README.md` item 5, a change to conftest's lists earns a whole run before merge.

## 6. The tests whose moments move, old beside new

**`tests/test_ship_changed.py::test_his_weigh_anchor_waits_for_the_furling_and_is_not_belayed`** is unchanged and passes.
- Under A the Fly lets go at 1081 in 17 fathoms. The take-up is at 1140, against 2100 on the trunk.
- The player's weigh waits ("she is coming to an anchor") and is begun at 2041, when she is brought up. On the trunk the wait is at 2101 and the weigh begins at 2597.
- The test still protects what it protected: a weigh given while she is coming to an anchor waits for the furling and is not belayed.

**`tests/test_ship_changed.py::test_a_third_ships_boat_alongside_her_waits_on_when_he_takes_command`** passes with one change:
- **What changed:** the launch that brought the player across is found before the command passes, not after the run.
- **Why:**
  - Under A the take-up is at 1200, against 2160 on the trunk.
  - The launch's mark reads "Cast off from the Fly, nobody to wait for; pulling for the Amazon, four cables off". On the trunk it was "a mile off".
  - So she is alongside the Amazon and hoisted in at 1587, and her hull is gone from the world before the old lookup.
- **What is kept:** every assertion, including the jolly boat waiting on and the launch's "nobody to wait for".
- The change passes on the trunk and under A. It is for the lead's reader to pass.

**`tests/test_ports.py::test_a_crewed_stranger_in_carrick_road_deals_with_the_port_by_her_own_boat`** keeps its edit under the lead's ruling (a) of 10:37.
- **On the trunk:** she anchors 1.15 nm from the quay. Her boat's pull is 5,100 s, and it is back at 11:37:01.
- **Under A:** she is planned Carrick Road (`FarCaptain._plan`, with her figures). She steers to the anchorage and anchors 1.40 nm from the quay. Her boat's pull is 5,520 s, and it is back at 11:44:01, inside the noon sight.
- **The edit:** the test gives `go ashore` once her captain is no longer at the sight. That is carried fault 138.
- **Without the `brains.py` change** she was the trunk's exactly, and the fault went unmended.
- **The rejected variant:** a far plan of "anchor" alone was tried and rejected. A far vessel at anchor is not crewed, so the stranger was no longer crewed, which is her test's premise.

## 7. Old beside new, measured

Every call of `legs_for` was recorded with both plans: the trunk's plan (no figures, so A cannot apply) and the new one.

**The shipped runs:** all 49 scenarios and all 17 regatta courses, six hours each (or a course's limit).
- 66 runs. 35 of them call the planner, for **328 calls and 252 distinct plans**.
- Every call was made with her figures, so the rule was live in each one.
- **No plan changes, and no run is in error.** No ship in a shipped scenario or course is bound for a port with no departure while lying within half a mile of its anchorage.
- The figures are the same as the B rule's measure, run for run.

**The test-built worlds:** recorded under a pytest plugin that logs each call with its test.
- **Coverage:**
  - the 15 consumer files whole, with `--slow` (424 tests);
  - the first part of the rest of the fast tier, in two runs: one stopped at 16%, the other at 570 tests (both ordered dearest first).
  - In all, 5,532 calls in the 60 files that called the planner.
- **The lead stopped the run at 21:02 UTC.** **The recorder did not cover the rest; the cloud's whole run does.**
- **The calls that changed**, every one an arrived ship planned the anchorage alone:
  - **The Fly where she lies** (`fly_given_at_falmouth`), in five files:
    - `tests/test_ship_changed.py` (12 tests);
    - `tests/test_known_truths.py` (truths 7.480 and 7.483);
    - `tests/test_director_limits.py` (1);
    - `tests/test_mends_109.py` (1);
    - `tests/test_company_moved.py` (1).
  - **The stranger** (`tests/test_ports.py`, 1).
  - **The trader "bound"** at Torbay's anchorage, bound for Torbay with no departure (`tests/test_weigh_signals_checkpoint.py::test_truth_7_790_the_in_port_rule_is_for_a_ship_who_has_arrived`). The trunk planned her to sea and back ("50 24 N 3 26 W", Brixham road, Torbay, Brixham road). A plans her "Brixham road" alone. The test sets her plan by hand straight after and asserts only her perceived state, so no assertion moves.
  - **The fault 135 truths** of this hash (`tests/test_captains.py`).
- **Every recorded test passed.**

**The second hash:** not re-measured, and nothing in it can change the shipped runs:
- no shipped run was judged arrived, so the land's test, which can only take an arrived reading away, changes none of their plans;
- no shipped run reaches `port_course` (every recorded call carried figures, and it passed none).

**Pins:** no pinned day or passage moved. No shipped scenario or course plan changed (above). The moments that moved are in the three tests of section 6, and none of them is a pin.

The scripts are outside the repository.

## 8. The tests run on the hash

This follows stage 1 (the lead's message of 18 December, 13:36 UTC, `docs/gates/README.md`):

- **Lint and format:** `ruff check .` and `ruff format --check .` are clean.
- **The tests added or changed, with `--slow`:** `tests/test_captains.py`, `tests/test_ports.py` and `tests/test_ship_changed.py`, re-run on the tree merged with the trunk at `1b67a536`: 129 passed, none failed.
- **The second hash, with `--slow`, on the tree merged at `74abd6f6`:** 178 passed, none failed. The files:
  - the added and changed tests: `test_captains.py`, `test_crews.py`, `test_ports.py`;
  - the code changed and its readers: `test_brains.py` (`brains.berth_figures_of`), `test_ship_changed.py`, `test_weigh_signals_checkpoint.py`.
- **Left out of the second hash's run:** the consumers' other slow files of the first hash's run (`test_captain*.py`, `test_via.py`, `test_lee_ports.py`, the scenarios', the regatta's and business's). The second hash changes what is arrived only by the land's test, which can only turn an arrived reading back to the trunk's plan. It also changes `port_course`, which `crews.far_order` alone calls. The cloud's whole run covers them.
- **The slow tests of the code changed and its direct consumers, with `--slow`, on the tree merged at `2f411455`:** 424 passed, none failed, all recorded as in section 7. The files:
  - the planner and its captains: `test_captains.py`, `test_captain.py`, `test_captain_rules.py`, `test_captain_trials.py`, `test_via.py`, `test_weigh_signals_checkpoint.py`;
  - the ports: `test_ports.py`, `test_lee_ports.py`;
  - the far brain: `test_brains.py`;
  - the ship taken up: `test_ship_changed.py`;
  - the scenarios and the regatta: `test_scenarios.py`, `test_scenario_nations.py`, `test_prize_scenarios.py`, `test_regatta.py`;
  - business: `test_business.py`.
- **Left out:** the slow tests of `ships.py` and `dealings.py`, which call the planner among much else. Their fast tests ride the push check. The change reaches a rules captain's plan wherever one is replanned, and where that ends cannot be bounded by reading. So by the guard it is the shared core, and it has the cloud's whole run on the lead's stage before it merges.
- **The push check** (the fast tier on Linux) is on the named hash.
- The change to `SLOW_TESTS` earns a whole run before merge (item 5).

## 9. Left as found, for the lead

- **Carried fault 147**, the pilot-water fault of section 3: the order to wear held in the queue behind the sounding and the trim's bracing. The 180° grounding of section 3 is the same queue ("put about" behind the sounding).
- **The far brain's `_departing`** is set to the port she lies in (the Fly's calls with `departing` 'falmouth'). This is the trunk's behaviour, and it is the remainder of carried fault 135 (section 10).
- **The two cables** (the lead's question of 18 December, 23:55 UTC):
  - **The figures:** `figures_of_file` gives the merchant brig 438.9 m of cable, and `figures_of_ship` gave the near Fly 219.5 m. Both read "the first anchor she could let go". Fresh from her file, that is the best bower, with two cables of 120 fathoms spliced (240 fathoms). On the near Fly, at the moment read, the best bower was not in a let-go state, so the small bower's 120 fathoms was read. Yet the Fly lets go the best bower ("The best bower let go in 17 fathoms").
  - **Which is right:** the anchor she lets go, so the file's 438.9 m here.
  - **Does it change who is arrived?** Not in the water measured. There her swinging circle is set by the scope the depth wants, which is shorter than either cable: the radius is the same with both (120, 185, 118 and 81 m at four places in Carrick Road). Of 480 places within half a mile of the anchorages of Falmouth, Plymouth, Brest and Dartmouth, none reads differently with the one cable and the other. Only water deep enough for the scope wanted to pass the shorter cable could tell them apart.
  - **The fault:** that `figures_of_ship` reads the anchor ready at the moment and not the anchor she will let go is a small fault, reported and not mended here.
- **Carried fault 138:** a captain at anchor in port held by the noon sight. `tests/test_ports.py`'s stranger test waits up to an hour for her captain to leave the sight before "go ashore". The test now says, in its own comment, that this is a work-round of fault 138 which ends when that fault is mended (MAY 3).
- **Carried fault 150** (placed by the lead with the cable step): the let-go reads no berth rule. The place judged by "arrived" keeps a fathom at the lowest tide, but she lets go where she brings to, 0.26 to 0.39 nm on, with 1.52 to 2.69 m under her keel there in three winds. The lead's sailing reader found the mend better than the trunk at the rule's edge.
- **The edge case the lead's reader did not understand** (a brig at 50.17211 N 5.03963 W planned to sea and back, the rule reading 1.85 m when she planned). In this tree's run of that place, two plans are laid:
  - **At +360,** by her far brain, with her departure 'falmouth' and her file's figures. Their cable is 438.9 m, against the 219.5 m the near Fly carries, so her circle is wider: 0.04 m under her keel, not arrived.
  - **At +720,** by her near captain, from her account (50.16631 N 5.03616 W, not where she lies): 1.52 m, not arrived.
  - The plan is not laid at the place and with the figures the reader's 1.85 m was read at. I take it to be the harness, not an edge of `arrived`.
  - The two cables, the file's and the ship's, differ by half. That is for the lead to see.

## 10. The remainder of carried fault 135: a far body already lying in her port, bound for it (carried, the lead's ruling of 18 December, 23:55 UTC)

**The case** (the lead's sailing reader, re-made at the Fly's place):
- **The world:** `at_anchor_in(CARRICK_ROAD)`, seed 7, 10 June 1805 10:00, wind 225 at 12 knots.
- **The ship:** a merchant brig put on the sea by a `ship:` order at 50 09.9 N 5 02.3 W, bound for Falmouth, with no departure given.
- **What happens:** her far brain sets `_departing = 'falmouth'` itself, since she lies in the port. So "given no departure" never holds, and she is planned to sea and back, though `Planner.arrived` reads True for her there (6.97 m under her keel at the lowest tide, 345 m from the mark).
- **On f93bb29d:**
  - she heads south on that plan and is promoted to full detail at +60;
  - her near captain replans her Carrick Road at +360 by rule A;
  - she lets go in 17 fathoms at +721, half a mile off. Safe.
- **The lead's own place** (50 09.784 N 5 02.072 W) is the Carrick Road mark itself (0.0 miles). There her file's figures leave 0.24 m at the lowest tide, so she is not arrived.

**The rule tried** (in `Planner.legs_for`): a ship is not departing the port she is bound for. Arrived there, she is planned the anchorage alone, whoever set the departure. With `FarCaptain._weighed_from` skipped for an arrived plan, the far brain has two roads to sail it, and each fails.

1. **The far plan as legs, [to Carrick Road, anchor]: less safe than the trunk.**
   - She steers ESE for the mark at 6½ knots and is promoted at +60. She crosses the mark at +120, 15 m off, and does not come to an anchor: the hull sails the far plan on, and the near captain has laid no plan yet.
   - She takes the ground on the mud at +259, 462 m past the mark, in 2.2 m at the datum, "in distress".
   - With `--slow` (test_ports, test_brains, test_captains, test_crews, test_ship_changed, test_weigh_signals_checkpoint), 6 fail:
     - the Fly herself takes the same mud: the three sailed truths and the Lugo truth;
     - the weigh test;
     - "a ship given her departure is planned as before", as the rule intends.
2. **The far plan [anchor] alone, anchoring where she lies: safe, but the take-up tests' world is unmade.**
   - The brig lies in port where she was, 345 m from the mark in 26 m.
   - With `--slow` over the same files, 20 fail. The Fly is born a far body whose own brain says she is departing the port she lies in. She now anchors at birth, uncrewed, and is never under way to be taken up. So every `test_ship_changed` test of her take-up fails, and so does `test_ports`'s crewed stranger.
   - Those tests lean on the fault.

**What a mend wants, as the lead wrote it:**
- the handover at promotion: a far plan sailed on by the hull until the near captain has laid one is a fault of its own;
- the take-up tests' world: where a ship is to be when a player takes her up.

Both are with the rules captains' work after the owner's gate.

**Kept in the builder's scratch:** the planner's rule and both far-brain variants (`must_legs_full.patch`, `brains_must_anchor.py`, `captains_must.py`), and the probes (`must.py`, `must2.py`, `must3.py`).
