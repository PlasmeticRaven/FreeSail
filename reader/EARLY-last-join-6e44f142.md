An early word, and no verdict: the ships session's last join, read and played at 6e44f142a before it is named. One must, in 682. 680's two musts are closed.

Python 3.11.18. Script: `reader/scripts/boatlost/l.py prize3`, beside the trunk at 587809b65.

**The must. With one boat lost a ship that has struck is not taken possession of, though five boats are on the booms.** The frigate off the Lizard, her launch cut adrift, a French merchant brig struck some four cables off:

- `the boat`: "the launch lost: cut adrift on the 12th; a new one is the yard's; the barge at the booms."
- `take possession of the Ariel`: refused, "The boat is lost; nothing crosses to her without one."
- `take the prisoners aboard`, from a prize taken before the launch was lost: refused in the same words.

The trunk says the same. But the hash's claim is "One boat lost is that boat and no other ... the rest are sent and manned as before", and here it is untrue, and the prize is the one that is lost by it. The captain who goes down into the barge and comes back at once can then take the brig: her record of the launch is gone from the one `BoatState`, and it is that record alone that is asked.

**Where:** `freesail/orders/prize.py:215`, `_boat_ready`, which asks `dealings.boat.lost` by `getattr` (so a search for `boat.lost` does not find it). It stands before `take possession`, `take the prisoners aboard` and burning a prize (the last by reading). I searched the package for others that ask that record to refuse work, and found none.

**To close it:** ask there whether she has a boat left (`boats_she_has`), as `_lacks_boat` in `world/orders.py` does now.

**680:** closed by play. The enemy back after 4 minutes: our first gun at 140 s, 92 rounds and 66, as on cd3b74682 (0 rounds at 891eb7bc5). `tack`, `wear`, `heave to`, `let go the best bower` each begin within a second.

The rest of 682, and its eighteen tests, in the verdict.
