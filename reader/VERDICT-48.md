# VERDICT-48: 43264fd5 (`claude/ships-boat-lost`): a test for a consort's boat lost

**PASS on 43264fd5af7bb1bf4b9fd77348780bffd8ab538c. No must.** Read 1 January 2027, Python 3.11.18, Linux.

- **A test alone (READ):** eighteen lines added to `tests/test_tow.py`, nothing else.
- **The `lose_boat` half put back as the trunk has it (TRIED):** this test red, at "the boat is off the World's list"; the other nine of the file green, as player A found.
- **What it asserts:** the boat off the World's list and nobody aboard her, at once; the list still clear and her vessel gone after the next minute's look; the boat marked swamped and not away.
- **What it does not assert: her people lost by name, or each on one muster.** In its scene only her coxswain is in her, one of the boat's own company, and the code counts those as gone with the boat and names nobody. So with "the person is dead" taken out of `lose_boat` it stays green.
- **The game is right there today (TRIED beside it):** with a lieutenant of the ship's put in the boat as well, he is dead, aboard nothing, on no muster, and named in the ship's log ("Mr Newton lost with her"), at once and a minute on. For the player's own boat that is held already, by `tests/test_boat_hull.py::test_the_boat_swamped_loses_her_people_and_the_ship_says_so` (red with the same line out). The line is the same one for both.
- **Counts:** `tests/test_tow.py` and `tests/test_boat_towed.py` whole, slow in, two workers: 153 passed.

**EDGE, older and not this commit's:** a consort's boat lost with her oarsmen alone is told in the ship's log as "The launch swamped in a heavy sea. A new one is the yard's.", with no word of the coxswain and eight men in her; only the boat's own log says her people were lost.

**Not checked:** whether the ship's count of hands falls by the oarsmen lost; the whole suite.

Probe: `reader/probes/p52/who.py`.
