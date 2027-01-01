PASS

Package 151, `f37c9b7773b76f555bf4c018770bd16895e6a870` on `claude/pkg-151-people-and-boats`, the delta above 3451ec99d. Player B, 1 January 2027. Read by my own play (`reader/play/boats151/`). Player A reads 9b07c774f; I did not.

## My two musts are closed

1. **The errand's boat home clears what her record keeps.** New game, the long-boat astern and the jolly boat on an errand (`two-boats.py`): when the jolly boat is home the record names the long-boat again. `cut the long-boat adrift` and `cut the boat adrift` each lose the long-boat and nothing tows after; `hoist in the boat` gets her in.
2. **The tow is her largest boat's.** In a calm (`tow-which.py`) the long-boat is hoisted out and manned for the tow, with 6 oars, and the ship is moved by her.

## Must A is not broken

On my saves of the merchant brig made on the trunk (`reached.py`): the boat is hoisted in, cut adrift and said to be towing rightly; cut adrift before the save, the long-boat is lost and nothing tows.

## The moved pin: PASS, it is the tow's boat and nothing else

On both trees the boat is manned at the same tick (425), lies the same 49.4 m from the ship and on the same bearing. Only the pull differs: jolly boat 211 N, long-boat 316 N. On the OLD tree, with the tow's boat changed to the long-boat and nothing else, the ship is at (49.51097713672143, -5.502713054417939) at 825 s: the new pin to the last digit (`pin-tow.py`). What the test protects (no `manned_tick`; the same game by both roads) is asserted as before. Run: `-k 7_1137` in `tests/test_boat_command.py` and `tests/test_the_boat_is_one.py`, with `--slow`, 3 passed.

## Edge (holds nothing)

- `tow her with the long-boat` is not understood, as before.

Not played: 9b07c774f; the whole suite.
