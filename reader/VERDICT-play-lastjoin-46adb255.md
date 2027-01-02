# PASS: the ships session's last join rejoined, 46adb2554. No must, and nothing new.

Python 3.11.18. Read for what the rejoin itself changed since c47ac22b8, by its five merges made over again: only one of them was changed by hand, aac4bd93d (package 151's tip), in `dealings.py`, `stands.py` and two test files. The trunk's own work that came in with it I did not read.

**1. `dealings.py`, one rule for a lost boat.** The frigate and a British brig-sloop under her orders, four cables off:

| her boats | the lost one named | "the boat", with ten hands and with the purser | another by name |
|---|---|---|---|
| all six | | the launch goes | goes |
| the launch lost | refused, "The launch is lost: stove on the 12th; a new one is the yard's." | the barge goes | goes |
| the launch and the barge lost | refused the same | the pinnace goes | goes |
| all six lost | refused | refused | each refused by her own name |

After four boats out and home, those lost are lost still.

**2. `stands.bulkheads_down`.** The view has the walls down in the second of the log's line, and up again in the second of the other. Belayed half way, the walls stay down; saved there, by checkpoint and by replay, they are down still; secured from that, they are up at the log's line.

**3. `test_whose_books.py::test_a_lost_boat_is_not_sent_to_another_ship_and_does_not_sail_again`: passes, and what package 151's test protected is kept.** With each boat stove the launch is named and refused, and at the end, with none left, both of the old orders are refused in the old words, she is lost still, none is away, and the officer is aboard. It no longer asks that a lost boat stays lost when *another* goes and comes home; I played that (above), and it holds.

**Run here:** `test_secure_from_action` 20, `test_each_boat` 11, `test_whose_books` 22: all passed.

Scripts: `reader/scripts/boatlost/l.py rejoin`, `walls`.
