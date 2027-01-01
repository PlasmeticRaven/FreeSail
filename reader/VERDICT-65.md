NOT YET for `8044b600fc106e2e6efb6718be3cd4c6abb68fa8` (package 152, two commits above 25efbcff9): ONE MUST, from the officer's side, new with d3103c72c.

Second reader, 1 January 2027. VERDICT-64 (25efbcff9 and its pair: PASS) stands for what is below these two commits. Scripts and the tried mend: `reader/relief-65/`.

## MUST. An officer's stand-down takes from him what an EARLIER closing holds over

Seen (`ended_once.py`), all in one run of the program. An officer has the deck, the general authority and "you may tack ship". The game is ended at the harbour with him at his station; it is opened from that save, he sits again and has all again. He stands his watch, and stands down with his note. The owner opens the save of the FIRST ending again:

- **at 8044b600f** the log of that game is given the line "The officer of the watch's model, its station let go as the game was closed, has stood down by its own word: nothing is held over for it.", and he is seated with no deck, no authority and no leave;
- **at 25efbcff9** "It has again what it held: the deck; the general authority; tack ship."

The same whether another program or the same chat goes on with the game. He never stood down at that closing; the line is untrue, and stays in every save made after it.

Why: `_remember` lays each word on every earlier key that the same model had at the station. That is right for a withdrawal. The package's own rule is that a stand-down is of its moment.

**Least mend, tried** (`first-ending-mend.diff`, one line): a stand-down is remembered for the key it was said with alone. With it both scenes are as at 25efbcff9, and `test_game_replaced.py`, `test_session_kept.py` and `test_last_word.py` pass, 370 tests. Test wanted: ended, opened, gone on with, stood down, the first ending's save opened: he has again what he held.

## What was asked

- **A relief at the station** (`relief.py`: the first model leaves, a second is seated and given the deck and a leave, and leaves; nine pairs of ways; a save made with each, opened after, and asked for by each of the two): the second's leaving is never laid to the first, nor the first's to the second. The first's for good refuses the first and seats the second. Where the one that held the deck has withdrawn since, the deck is the captain's when either asks; where it has stood down, the save opens with it at its station and with the deck, as ruled. All 36 saved and opened by the three roads: one log.
- **The officer's station and the captain's held by one model** (`two_stations.py`: each leaves by each of three ways; an earlier save, and the ending's, opened after; the stations asked for in both orders): the leaving is written at its own station alone. The other is held with its deck, or has its deck held over for it. All by the three roads: one log.
- **The pair with 99d215732 at this tip:** git joins them with no conflict; the five test files: 655 passed (the must is in the pair too, and no test sees it). My scenes of VERDICT-64 were not played again on it.

## EDGE

One model at both stations withdraws for good at one: an earlier save opened then shows the other station held, with the deck, and the model is refused when it asks for it. So the deck is with a station that nobody will come to, until the captain takes it.

## NOT CHECKED

The whole suite; the door's side and consent; plants in these two commits; a desk run for hours with many keys.
