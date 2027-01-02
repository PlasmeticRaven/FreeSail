# Verdict 53: a ship of lateens in a gale (package 90, A8), at 91861ba66: PASS, and its ten pins by name

No must. "The trunk" is aa2c68df7, the merge it stands on. OBSERVED means I ran it and saw it; READ means read from the code. My probes read and print; nothing of the tree was changed.

## By play: the same gale on both

OBSERVED: a wind rising from 15 knots to 45 in two hours and a half, held an hour, and down again in two. A player's `shorten sail` at 22, 28, 33, 37, 41 and 44 knots and `set plain sail` at 24 as it falls; and the rules' captain. Mean knots at the height of it, the day's greatest heel, and its minutes with no sail set:

| | the trunk | here |
|---|---|---|
| King's xebec, beam wind, a player | 8.9, 37°, **82 bare, and an hour astern** | 8.6, 25°, none |
| the same, her captain by the rules | **2.5, 36°, 207 bare: under none from the height to the end** | 8.9, 28°, none |
| the trader, beam wind, a player | 3.1, 33°, 139 bare | 8.6, 25°, none |
| the trader, her captain | 3.0, 37°, 109 bare, and astern to the end | 9.1, 27°, none |
| King's xebec, 70° off | 8.3, 31°, none | 7.5, 28°, 97 bare (below) |
| the trader, 70° off | astern 102 in the day | astern 75, 98 bare (below) |
| either, before the wind, a player | 11.0, 5°, none | 9.8, 4°, none |

- **She shortens by her small ones,** mainsail first, then foresail and mizen, and they come in after. A captain by the rules does it with nothing new in his book, and has plain sail on her again after.
- **She is kept full while her foresail is off her.** OBSERVED full and by, both xebecs, 12, 20, 28 and 35 knots, her foresail taken in, or shifted, or she under her mizen alone: 24 cases, **never astern here**; on the trunk she lay astern in 22 of them, for twelve to twenty-three minutes of the twenty-five.
- **The two bare at 70 degrees** are her small foresail, her last, splitting at 42 knots with nobody giving an order after. The trunk's ships split theirs so too, on the other course.
- **Before the wind** she shortens in the same way and runs a knot slower under her small ones; nothing goes wrong. The report's "before the wind nothing is changed" is of how the sail draws, and not of `shorten sail`.
- **The polacre, the tartane, the brig and the frigate are not changed:** fifteen of their days in the same gale, a player's and a captain's, the log the same to the last line.

**The rough games.** OBSERVED: the report's 72: **66 clean, as it says, and 21 on the trunk** (the same games by the same tool). Forty-eight that nobody had seen, seeds 400 to 447: **33 clean here, 13 on the trunk;** and no two sails in one place, which the trunk has in eleven. So two in three, and not eleven in twelve, is what fresh play finds. All fifteen come of orders at odds, or of a shift with one sail left; none lost her.

## The ten moved pins: each passed, by name

OBSERVED: the four files as they stand on the trunk, run on this hash: seventeen cases red, and they are these ten tests and the two that the report's helper moves, all of the xebecs and their shape. Every other passes unmoved.

| Test | |
|---|---|
| `test_lateen_gale.py::test_a_ship_with_no_head_yards_is_not_told_to_box_her_off` | **PASS.** Under her mizen alone she no longer comes into irons by herself; I saw that in four winds. What she is told there is still asked |
| `::test_38_7_a_lateen_is_shifted_in_its_own_words` | **PASS.** The old order named, `bear away two points`, did not keep her from going astern; the mizen brailed up does |
| `::test_38_7_her_storm_canvas_is_called_by_its_name_and_its_set_names_the_shift` | **PASS.** An order that was refused is carried out |
| `::test_xebec_4_storm_staysails_refused_names_her_sail_room_and_the_shift_that_serves` | **PASS.** The same words at the same place, come to by the two sails' own orders |
| `::test_38_7_the_gales_road_offers_her_storm_canvas_at_her_last_lateen` | **PASS.** The same |
| `::test_reader_2_2_a_shift_in_hand_is_never_named_again` | **PASS.** The same, and the whole suit by one order |
| `test_xebec.py::test_truth_7_1020_7_1021_each_xebec_is_told_her_last_lateen_and_the_order_that_serves` | **PASS.** Every word and figure as it was, by another road to it |
| `::test_scud_named_at_her_last_lateen_runs_her_before_the_gale` | **PASS.** The same |
| `test_lateen_trim.py::test_x9_the_wind_risen_she_is_reduced_with_her_sheets_still_being_trimmed` | **PASS.** Her mainsail comes in as soon, to be shifted |
| `::test_x9_short_of_a_sail_of_her_plain_sail_she_is_a_six_point_ship` | **PASS.** Eight points with her foremost in, where at six she went astern: the 24 cases above |

## Saved in the midst of it

OBSERVED: both xebecs in 30 knots, eight roads of shifting (`shorten sail` once and twice, the suit by either order, plain sail back, plain sail called off, the foresail alone, two taken in as they waited), two courses, five moments each: **320 openings, by checkpoint and by orders; every one the play's own after an hour more, in log, way, head, heel, sails, sheets and work in hand.** Twenty-four saves made on the trunk with one shift or three in hand: all open here, finish what was begun, and take `shorten sail` after.

## Shoulds, holding nothing

- **The bare quarter of an hour with one sail left:** `shift the foresail` when it is all she has (seeds 430, 445 and 446: ten to sixteen minutes under none, and astern after). She is told that she lies under bare poles till it is done; a captain would rather set another first.
- **Two shifted at once, all the same:** seed 409, her mainsail and her foresail both in hand at 9,698 s and nothing set for seventeen minutes. Her mainsail was not standing, so the foresail did not wait for it.
- The trader on a course 70 degrees off goes astern before any of this (the report says so).

**What ran:** the above, and the five test files of the change with their slow ones, 514 passed. **Not sailed by me:** a fight in a gale, a lee shore in one, night, the xebec with her sweeps out in a squall, the lateens hove to and lying to, other ships' files but the seven named, the 27 long days, Windows. The scripts are in `reader/lateen-gale-53/`.
