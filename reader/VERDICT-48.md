# Verdict 48: carried fault 404's three re-laid tests, b99d9011, 26 December 2026

**PASS**, all three, and a fourth that stands on the same scene.

The scene: a British brig taken by a French frigate that leaves the sea at once, and the British Amethyst near. With 404
the brig is let go of a leader who is gone and sails for Brest. The Amethyst lay to the north of her, out of her way; now she lies to
the south, in it. No assertion is touched: I read the whole change of both files.

| Test | What it protects | That mend out: the new scene | 404's mend out: the new scene |
|---|---|---|---|
| `test_mends_75`: `..._retaken_by_a_cruiser_of_her_nation_never_fights_her_rescuer` | a change of hands makes ships forget what they knew of her, so the two never fight | fails, the two paired | fails, never retaken |
| `test_mends_75`: `test_a_crewed_cruiser_takes_a_far_prize_..._back_by_coming_up` | a crewed cruiser may bring a far prize of her nation to | fails, never retaken | fails, never retaken |
| `test_far_last_list`: `test_a_cruiser_who_spoke_a_ship_or_gave_her_up_retakes_her_...`, two cases | a ship spoken, and a chase given up, are forgotten at the taking | each case fails with its own half out, and the other passes | both fail |
| `test_mends_75`: `test_a_crewed_cruiser_never_engages_an_enemy_held_prize_...` (assertions and body not changed; its scene is) | the near captain asks whether she may be fought, not only whether she has struck | fails, "engaging" | passes; it is not 404's to hold |

- The two mends of the first three rows, taken out on the trunk under the trunk's own scenes, are caught by the same tests there.
- The trunk's old scenes on this hash: the first three tests fail (four cases), so the scene had to change.

That they fail with 404's mend out is because the brig then keeps station on nobody and does not come down to the Amethyst. 404's own
tests are in `tests/test_company_left_asleep.py`; I did not read them for this.

EDGE: the new scene is easier for the cruiser than the old: the brig sails to her. That a cruiser runs down a prize that sails AWAY is
now held by none of these. The report says why: at 7.0 knots after 7.1 she does not come up in three hours.

**Ran:** both files whole with their slow tests, on b99d9011, all passed; six plants there and two on the trunk; ruff clean on both files.
**Not checked:** the code of 404 beyond its diff, and the rest of the hash, which are the view's reader's.
