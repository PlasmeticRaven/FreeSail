# The timing table, refreshed (package 128, step 3, part A)

`tests/timings.csv` was rewritten by `python tools/test_census.py timings --junit` from the six
Linux junit files of whole-suite run 48715255341 (commit a896d2dd).

| | before | after |
|---|---|---|
| rows | 10,834 | 11,348 |
| rows for tests no longer collected | 46 | 0 |
| tests collected with no row | 576 of 11,364 | 16 of 11,364 |
| the table's word at the end of a run | printed (more than 2% without a row) | not printed |
| measured time in all | | 24.96 h |

The 16 without a row are outside what the shards run: summed over the six shards' own
selections (below), no test is without a row.

## What each shard is dealt under the new table

`FREESAIL_SHARD=i/6 python -m pytest --collect-only --slow -m "not pace"`, each test's row summed:

| shard | tests | measured hours |
|---|---|---|
| 0 | 1,722 | 4.16 |
| 1 | 1,754 | 4.16 |
| 2 | 1,711 | 4.16 |
| 3 | 2,505 | 4.16 |
| 4 | 1,660 | 4.16 |
| 5 | 1,996 | 4.16 |

These are sums of tests' own seconds over four workers, not walls.

## Shard walls, in minutes

Run 48715255341 was dealt by the old table (step 2's), so its walls show the table gone stale,
not the new deal. Its shards also ran browser tests that step 2's timed run skipped.

| Linux shard | step 2's timed run (47315498038) | run 48715255341, old table |
|---|---|---|
| 0 | 43.7 | 71.4 |
| 1 | 45.9 | 52.6 |
| 2 | 76.1 | 42.2 |
| 3 | 57.9 | 55.0 |
| 4 | 48.5 | 83.9 |
| 5 | 50.7 | 86.9 |

The timed run under the new table is started on the reported commit, so its walls cannot be
written in that commit: they are in the reporting message, with the run's id.

## One row renamed at the merge of the trunk at 37e1d473

The trunk renamed a test of `tests/test_boat_towed.py` (`..._is_said_to_sheer_and_ship_water` to
`..._is_said_to_sheer_about`) and renamed its row in the table to match. This branch's refreshed
table held the old name, so the same rename is made in it, the row's measured seconds (8.53) kept.
The trunk's tests newer than run 48715255341 (the WebGL view's, the anchor words', the heights')
have no row until the next refresh.

## A test with no row, and when the table is refreshed

A test with no row is dealt as one second (`UNTIMED_CS` in `tests/conftest.py`). The deal is the
dearest unit first, each onto the shard with the least so far, so any change in the costs moves
units between shards, and a handful of new tests can move many others: the lead's reader counted
the fast tier's first shard of three going from 3,102 tests to 4,044 when eight tests joined.
Nothing is lost by it: the shards stay complete and disjoint whatever the table holds (the same
collection is dealt the same on every machine), and only the walls change. But a new file of
slow tests is dealt as if it cost nothing, and its shard runs long by what it truly costs.

When to refresh, by `python tools/test_census.py timings --junit` from a whole run's six Linux
junit files:

- when a run's last lines say so: `tests/conftest.py` prints the table's word when more than 2%
  of the tests collected have no row or the table holds rows for tests that are gone;
- after a package that adds a slow test file or a day fixture, before its whole run is timed;
- at each step of this package, from the step's own timed run.

## One test here is of one Python

Truth 7-284 counts CPython 3.11's bytecode instructions and calls. On another Python it fails
by design, with a message that says its bounds are to be measured again and not carried over,
though `requires-python` allows later ones. A contributor on 3.12 meets one red test in the
slow tier for that reason and no other.
