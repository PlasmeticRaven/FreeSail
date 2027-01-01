NOT YET for `b7f250f64a0867b87a860ecb765d7096f486d082` (package 153's bundle): TWO SMALL MUSTS in the captain's no, both mended and tried (`two-mends.diff`, a line and five). No ship, save or seat is lost by anything I found.

One reading of the whole, 1 January 2027. Scripts: `reader/captains-no-73/`.

**MUST 1. A made-up danger does go past a no.** Any hail of a seated lookout within the half hour is taken for a danger, "All is well aloft, sir" too (`false.py`): the officer, told not to heave to, heaves to for "breakers" in open water. `agent.hail` is added to `DANGER_LINES` farther down `readings.py`; the report's list has it not. Mend: "agent.hail" among `_NO_DANGER`.

**MUST 2. A no to coming to an anchor is not obeyed.** "May I come to an anchor, sir?", "no", and "let go the anchor" or "let go the best bower" is carried: ten minutes later she is at anchor (`anchor.py`). The other way about too. Mend: the two orders one thing in `is_forbidden`.

With both, `test_captains_no_153.py` and `test_captains_leave_153.py` pass.

## What holds

- **The no** is kept through the captain's going below and sleep, a pause, the deck taken and given, "carry on", five hours, and a save by all three roads; not got round by the order's other names or by a standing order.
- **A true danger:** standing in for the Lizard and Ushant by day and by night, his own word opens 12 to 54 minutes before she strikes. Off Falmouth's west side she began a minute from the rocks, and it was open at once. He has the helm, shortening sail and the captain's call besides. The thresholds serve.
- **Two officers and the deck** (`deck.py`): 28 random watches of 22 orders, over 24 ways to move it, pauses, doors gone and sleep among them: never two; never nobody where an officer could take it; each by both replays and the checkpoint.
- **Who hears:** talk in the cabin is in the log of those who were there and of no other; on the trunk everybody read it. "Aye" at the prompt goes to the last who asked.
- **`may_give`** and the officer's own tool: 1,477 of 1,477 again.
- **Plants,** the builder's gap first: 15, on 572, 621, 622 and the no (`plants.py`, `plants.out.txt`): 14 red, one green: that the next officer is asked as the captain goes below where the first's door is gone.
- **The three changed tests:** `_say_as`, the visitor in `test_a_captains_notes`, and the turning in from the gunroom: PASS, each; each protects what it did, by the new rule.

## Shoulds, a line each

- "Furl the topgallants" goes past a no to taking them in; "back the main topsail" past a no to heaving to, and her sails aback are then a danger of his own making.
- "May I call the captain?", "no": he may not call him, whatever the danger. That call should never be shut.
- A test for the green plant.

## What ran

Nine files, `--slow`, two workers: 470 passed. NOT CHECKED: the whole suite; thick weather; 587, 323, 512 and 515 by play (read, and their tests run); an older save with two holders by play; another ship's officers.
