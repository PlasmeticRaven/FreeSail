PASS for `fd9e24e2820a8f01cbbccd59782f83df6154e23f` (package 152: the kept seat's must, its telling, the harbour's own ending, carried fault 551). No must. Three shoulds.

First reader, 1 January 2027, above `debcf0115`, on which I had found the must. Scripts, the small mend and the plants' output: `reader/kept-seat-56/`; the older four scenes: `reader/kept-seat-55/`. Stand-ins and made-up models only; no real command-line program started, no model's API called.

**The must of `debcf0115` is cured.** With nobody at the station "I have the deck", "you may not work the ship", "you may not tack ship", "stand down the officer of the watch" and "tell the officer: do not tack ship on any account" are heard, each ends its own part, and the same model has only the rest again. My own mend (it cleared all in `_deck`) is not what was built, and the built one is better: it is not blunt.

## What was asked

**1. One place, or two?** One. The leaves and the general authority live on the station, seated or not; `held_over` has only whose it was and since when it had the deck. I made nine scenes of the captain's words twice, once to the seated officer and once to the empty station (`words.py`), and read the leave by the function his orders are judged by: where a word takes leave back the two end alike; where it gives leave, the empty station has none, as the report says. A save of the older shape: should 1.

**2. The four scenes, and the brief after each.** Each right (`held.py`). The brief no longer allows by name what a telling forbade. Seated again by the desk, the brief, the readings and the log's line agree.

**3. "Another officer given the deck ends the deck alone".** What he was allowed stands as it does for an officer seated and off watch. With a second officer on deck, a word with no name ("you may not tack ship") goes to the officer of the watch's station, empty as seated, and the second officer keeps his leave: the same in both, and not this hash's. `Harness.md` says the new rule. I found no other sentence, in the guide or the code, that still says all of it ends.

**4. Plants of my own**, eight, against `test_session_kept.py`: seven red, one green (should 2).

**5. The two new answers and the telling's two lines.** True in every case I made: said once and twice; with a second officer seated, with and without the deck; after a save between; after six hours; after all was stood down (then refused, as before). One hollow case, in the edges.

**6. The saves.** The comparison left out is the only one I find. By `test_end563.py`, after the harbour's own ending, with the word said before the first tick and then replayed by the acts, the log has the seated officer's sentence; for "I have the deck", "stand down" and the telling. What is held is the same even there. One second later, or by the other two roads, all is the same; and after a closing whose save is not written inside the stand-down it is the same at once (24 scenes, `acts563.py`). The test leaves out more than it need: that second closing could be compared too.

## SHOULDS

1. **A save of the older shape opens, and then the station raises.** A save written by `debcf0115` with a station held over (`oldshape.py`), opened by the checkpoint or by the acts: "I have the deck", "stand down the officer of the watch" and the seating of the same model each end in a `KeyError`, and the leave is not there to take back. By the transcript it is right. That shape was never on the trunk, so no save of the owner's from the trunk can have it: whether any stands from a play of the branch is yours to know. Least mend: a `held_over` without `deck` is read as nothing held over (or turned into the new shape) where the save is read.
2. **No test holds that an empty station is given no leave.** With the line in `take_back_held_over` that drops what is newly given taken out, "tell the officer: shorten sail" gives the absent model leave to shorten sail, and the file stays green. Least mend: the telling "shorten sail" alone, and what is held after it.
3. **A model that stands down as another game is begun is seated in the new one** (`replaced.py`). Its `opt_out`, by the tool or the token, ends the session. Its `stand_down` "was not run": the bridge asks for the station in the new game, the model is seated there and must say it again. On `debcf0115` it was let go in the old game. I do not call it a must: it is told plainly, a stand-down is no withdrawal, and the same bridge has answered so at a restart since package 37g. Yours to rule. Least mend, tried: `stand_down` beside `opt_out` in that one line of `mcp_server.py`; `test_game_replaced.py` green on it.

## EDGES (hold nothing)

- After "you may not ..." twice and "I have the deck", "stand down the officer of the watch" is still answered "What was held over for its model is ended", with nothing left to end.
- "Who has the deck" says that the officer stood down and the captain has the deck, and not that it goes back to the model when it returns; the captain learns that from the seating's line.

## WHAT RAN

Two workers, a time and a memory limit, `--slow` set.
- `test_session_kept.py`, `test_game_replaced.py`, `test_kept_seat.py`, `test_mcp_server.py`, `test_checkpoint_rulings.py`, `test_extra_stores.py`: 407 run, 405 passed, 2 failed. The two are `test_kept_seat.py::test_the_memory_of_the_flag_never_outranks_consent` (both cases); they fail the same on `debcf0115`, and package 148's report lays them to the turn of the year. I did not look for the cause myself.
- My scenes, all by the checkpoint, the transcript and the acts where a save is made: the second officer, a game saved twice with part taken back between, six hours on, the officer's person hurt while nobody is there (the same as seated).
- Ruff on the changed files: clean.

## NOT CHECKED

- The whole suite, and the builder's 23 plants.
- The last word's exit (07fe70af) joined with this: its act has not the note, as the report says.
- The new refusal at the API's door and the runner: read, and held by the builder's test; not tried by me.
- A real client, a browser, a long game; a captain's station, or one on another ship, held over.
