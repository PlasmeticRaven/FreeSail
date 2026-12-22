# The one stage's join: how it is settled and its days sailed (scratch, for the gate of milestone 8a)

- `settle.py ROOT VALUES.json`: run on a merge of the ships' join and package 135's step 9 that has stopped at its clashes. It settles the four files:
  - `docs/dev/TuningNotes.md` and `tests/conftest.py`: both sides' words, the ships' first.
  - `tests/test_captain_trials.py` and `tests/test_known_truths.py`: both sides' notes over each pin, then the join's own note and figure from VALUES.json. Step 9's `TRIAL_STATION_LEE_SHORE_DIGEST`, asserted nowhere, is left out (nudge 372).
- `v0.json`: the values before the days are sailed. A pin not yet sailed says PENDING and 0000000000000000, so that it can pass for no figure.
- `day.py ROOT NAME OUT`: one pinned day by the tests' own functions, its log one JSON line an event, its count, digest and last tick on the last line of what it prints.
- `sail.sh OUTDIR ROOT DAY...`: several, each in its own process.
- `moved.py JOIN A B [DAY...]`: each day of the join against its two sides, line by line, from the logs `sail.sh` left.
- `mkv.py OUT`: writes the values, each pin's note among them; `v1.json` is its last (2ac37cd8's days as sailed on Windows; the pins judged on Linux alone still 0000000000000000).
