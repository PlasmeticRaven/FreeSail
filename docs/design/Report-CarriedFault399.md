# Report: carried fault 399, a ship lost over the region's edge under a seated captain

**The hash: `1d6a3639`, one commit above the further join `f6d6fd3d`.** What stands above it on this branch is this report alone.

## What was wrong, played on the trunk

In the western Channel, with the business on, a model held the captain's station of the brig Anna Maria, which the business had drawn, with her deck, asleep far from the player and just past the region's edge. The captain gave "steer west". Fourteen minutes on she was out of the world, "left at the edge" in the business's record. Nothing was said to the captain nor in the player's log, and the station stood as held in a ship that was not there. A ship awake is safe, since the rule keeps any ship within thirty miles of the player; and for the player's own ship there is no edge, since the region goes with her.

## The mend

`Vessel.put_out()` in `freesail/world/ships.py` is the one way now by which her business puts a ship out of the world, and it does nothing while anybody holds a station in her: her captain's or another, paused or not, or a visitor's (`kept_by_a_station`). It is asked at every road of the business:

| Road | Where |
|---|---|
| the region's edge | `Business.tick` |
| the voyage's end in port: a passage, a letter, a run home | `FarCaptain._in_port` |
| the same: a trader with no cargo home | `FarCaptain._in_port` |
| a course run out, two places | `ships.py` |

There is no cull by number in the business (read). The ends that are not the business's stay as they were: sunk, sentenced as a prize, a cartel come in, a boat hoisted in.

**What becomes of her out there.** She sails on by her plan as any far ship. The chart runs to 32 degrees west, with soundings (133 m at 7.5 west, 952 m at 12), and the look-out for charted dangers is the whole chart's. Where her course runs out she lies to, and so she does if she is told to; played, nearly two hours of each. When the last who holds a station in her stands down for good she is the business's again, and is put out within three minutes if she is still bound away beyond the edge.

## The tests, in `tests/test_crews.py`

- `test_a_ship_with_a_station_held_in_her_is_not_put_out_at_the_regions_edge`: steering on, lying to, paused, and an officer alone aboard under the rules' captain; then her course run out beyond the edge; then let go, and gone.
- `test_a_voyage_done_under_an_officer_puts_no_ship_out_till_he_lets_go`: a passage, and a trader with no cargo home.

All six fail with `put_out` as it was before (done, whoever is in her).

**Run on `1d6a3639`** with the slow tests, on Windows: the guards by name and the files that put ships in the world and out of it (`test_crews`, `test_brains`, `test_business`, `test_consort_leaving_saved`, `test_far_action`, `test_far_hail`, `test_far_last_list`, `test_ships`, `test_squadrons`, `test_captains`, `test_between_hulls`, `test_prizes` and others): **266 passed, none failed.** Lint and format clean.

## Said, and not built

- A game saved under an older build in which a ship was lost so is replayed under this rule with the ship kept, so its log parts there.
- An officer alone in a ship whose voyage is done lies in port with her until he lets go; nobody tells him that her voyage is over.
