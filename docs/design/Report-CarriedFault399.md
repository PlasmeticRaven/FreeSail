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

**Run on `1d6a3639`** with the slow tests, on Windows: the guards by name and the files that put ships in the world and out of it (`test_crews`, `test_brains`, `test_business`, `test_consort_leaving_saved`, `test_far_action`, `test_far_hail`, `test_far_last_list`, `test_ships`, `test_squadrons`, `test_captains`, `test_between_hulls`, `test_prizes`): **266 passed, none failed.** Lint and format clean.

## Said, and not built

- A game saved under an older build in which a ship was lost so is replayed under this rule with the ship kept, so its log parts there.
- An officer alone in a ship whose voyage is done lies in port with her until he lets go; nobody tells him that her voyage is over.

## The play reader's must, and its should: `97cbabfb` (nudge 609)

One commit above `3f0a1d37` (the far brain's test of nudge 607, which stands above `1d6a3639`).

**The must.** A trader ended her voyage in port with a model officer aboard, no cargo there worth the carrying and no home port in the world. Kept for him, she sold her cargo again every minute: 197 times in some three hours, by the reader. The test of `1d6a3639` had put in the place of the sale one that sells nothing.

**The rule.** A voyage over is over once. `Vessel.end_her_voyage()` puts her out, or, where she is kept for a station, marks her captain's intent as over (`Intent.over`). By an intent so marked no more business is done in port, and she is put out as soon as the last station in her is let go. Another intent is another voyage, and has no such mark. Where it is her captain's own station that is held, nothing is marked: the voyage is his to end.

**The should, by the same rule.** An officer's ship whose course ended at sea inside the region lay to for ever once he had let go. She is put out then, as she would have been without him.

**Found beside it, and put right.** An old ship with no far brain rides at the anchor she lies at (package 60). `c60ee3da` had put the held station first, so that she was hove to off her anchor where her captain was paused; `1d6a3639` had made it so for any station.

**The tests.** The voyage done in port with the real sale, in a world whose only port is Brest: sold once, then woken, asleep again, and let go. The course ended at sea: let go; and given another intent first. The old ship at her anchor. With the mark never read, 800 tons are sold in twenty minutes, and three of the five fail; the old ship's fails with the order of `1d6a3639`.

**Run on `97cbabfb`** with the slow tests, on Windows: the guards by name and the twelve files above: **271 passed, none failed.**

## The boats' reader's must: `4fb3889f` (nudge 610)

One commit above `97cbabfb` and its report. **It brings all that is above.**

**The must.** The player, seated as our officer of the watch, was sent over with the boat; she sailed home, and at her voyage's end, or at the region's edge, she was put out of the world with him in her. A model on the same visit was kept: `kept_by_a_station` read the harnesses, and the player's seat is not one.

**The mend.** His seat is counted with them. And so is he himself, by his person, since he may be in her with no seat: our captain goes over by the boat, the page is turned back to follow his own ship, and the ship he is in sleeps far off. She was put out then as well.

**The tests.** A trader the business drew; the boat; seated as our officer, and as our captain with no seat; the voyage's end, and the edge. All four fail without it.

**Run on `4fb3889f`** with the slow tests, on Windows: the guards by name, the twelve files and `test_company_moved`: 360 passed; two failed, `test_company_moved` [xebec], which fail on this machine on the trunk as well.

**Of `c60ee3da` by itself (the second stage):** the old ship hove to off her anchor was not to be met in play. No door seats a captain in a ship with no far brain, and her plan there is not empty. Forced by hand, she had moved a third of a cable in an hour.

**Not played:** a man of ours who holds no station and is nobody's, aboard a ship that ends her voyage.

## The play reader's third must, and carried fault 408: `c92bbc9d` (nudges 611, 615 and 619)

Two commits above `4fb3889f` and its report, `0534493d` and `c92bbc9d`. **`c92bbc9d` brings all that is above.**

**The must (`0534493d`).** Her passage over, a brig was kept at Brest for the officer in her; a captain took his station and shaped a course for Falmouth; both let go, and she was gone from the world under way. That her voyage was over was kept with her intent alone. It is kept with the plan she lay with as well (`Vessel.kept_with`): under another plan, whoever gave it, she sails on, and wherever she comes to an anchor in a port by it she has gone in, and sells nothing again. The test is the reader's scene, in port and at sea; both fail without it.

**408 (`c92bbc9d`).** Our master, sent over with the boat, was gone from the world with a brig whose voyage ended: our log said only that she was out of sight, "where is the master" had him on the quarterdeck, and no order brought him home; the same on the trunk. A ship is kept for a person whose home is the player's ship as for the player (`_has_one_of_ours`), and goes when he has left her. A man turned over to another ship has another home and does not keep her. A man of ours whose station is let go aboard her is covered: played.

**The boats' reader's should (nudge 619)** is no line of its own any more: our captain, whom nobody plays, a visitor in a second ship, keeps her because he is ours, by design. The player's own person is asked for beside the home, for the one whose home is another ship than the player's.

**Run on `c92bbc9d`** with the slow tests, on Windows: the guards by name and fourteen files (`test_captive` and `test_prize_court` with the twelve above): **299 passed, none failed.**

## The dead man: `d6b103b6` (nudges 624 and 629)

One condition in `_has_one_of_ours`: a man of ours who is dead keeps no ship. Two cases of the test, at the voyage's end and at the region's edge, fail without it. The living master and a living officer keep her as before.

**Run on `d6b103b6`** with the slow tests, on Windows: the crews, the business, the brains, between hulls and the captive, 104 passed; the guards, 14. Its check 51804167612 was green, and stands for `c92bbc9d`, whose own the push had cancelled. The play reader passed it. It is in the joined line as `a8fe9fc6`.
