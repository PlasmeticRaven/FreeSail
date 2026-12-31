# The reader's memo let go: 19fae307

**PASS.** No must.

Read on 19fae307, which is 7f32bd1da and one test. Runs on Python 3.11.18; where I say so, also on 3.12.0 (the owner's), 3.12.3 and 3.13.18, built with `uv` beside it. My own worlds; no save of the owner's. Scripts: `scripts/leak/`.

## 1. The mend

**It does what it says.** `squadron` with four ships, an hour and a half in, 41 world orders (each refused on its copy), on Python 3.12.0:

| | without the mend | with it |
|---|---|---|
| Worlds alive afterwards | 44 | 1 |
| memory over the start | 1,295 MB, 32 MB an order | 81 MB, level from the 21st order |

**Nothing is read from the memo after `load`.**
- `load` is called in two places in the game: `trial_copy`, and `game()` for `read_checkpoint`. Each reader is used once.
- `game()` takes the kept states from `_kept`, a tuple of its own, as the ships session says. There is no `persistent_load`.
- The harbour, the server and the console take a save up through `load_report`, and so through `read_checkpoint`. The replay by acts reads no checkpoint. A consort's own checkpoint goes through `game()`, and is read right.

**The `finally` is right for a failed read.** The error goes through untouched. A checkpoint cut in half, one spoiled in the middle, and one with a refused name each load by replay, with the same reason in words with and without the mend.

## 2. Other readers

One: `_replay_copy` uses plain `pickle.loads`. It leaves nothing on any of the three Pythons I tried it on (3.11.18, 3.12.0, 3.12.3), nor do the picklers. `copy.deepcopy` is used of settings, the weather, the sea and a replay's small notes, never of a World. `tools/checkpoint_names.py` has a reader of its own, for the census only.

## 3. The tests

| | 3.11.18 | 3.12.0 | 3.13.18 |
|---|---|---|---|
| as it is | 3 green | 3 green | 3 green |
| the mend taken out | both new cases red | all three red | both new cases red |
| a plain statement in place of the `finally` | "broken off" red | the same | the same |

**By a road the game uses?** Nearly. The new test makes the reader by hand, with the very call `trial_copy` makes. The test before it goes by `trial_copy` itself, but tells only on 3.12.0. Together they hold it.

On 3.11: `test_checkpoint_of_a_ship` 21 passed, `test_checkpoint_rulings` 23, `test_replay` 22, on 19fae307. `test_ship_lost_in_the_replay`, `test_checkpoint`, `test_older_checkpoints`, `test_boarding_checkpoint`, `test_weigh_signals_checkpoint`: green on 7f32bd1da, the same code.

## 4. What is not mended: the causes

**The cost of an order: most of a copy is a table of words.** Each ship keeps the order parser's noun table in `ship.extra["orders.nouns"]` (`orders/resolve.py:503`), and it is pickled with her. In `squadron` that is 25,092 `Noun` objects, with a dict and a list or so to each, of some 89,000 things in a copy. It is built from the ship on first use, and built again when it is not there.

| One copy, `squadron` | as it is | the tables left out |
|---|---|---|
| written | 4.19 MB | 1.68 MB |
| `trial_copy`, 3.11.18 | 210 ms | 77 ms |
| `trial_copy`, 3.12.0 | 137 ms | 47 ms |

Every checkpoint carries it too. I only took it out of a world of my own to measure. Whether a save may be without it (`core/extra_stores.py:264` lists it as state) is for the builder.

Next after it, on 3.11 the collector doubles the reading: 215 ms, and 103 with it held off. On 3.12.0 it is 91 and 70.

**The small growth is not things kept.** On 3.12.0 no World and no reader is left. Memory rises by some copies' worth in the first twenty orders and then stays level: heap the system has not had back. What is truly kept is each order's record and its line in the log, some hundreds of bytes. I have not seen the owner's game, so whether its 223 MB is the same I cannot say; it fits.

## Edges, one line each

- The reason given is not quite the cause: 3.12.0 does collect the reader once the memo is empty. The memo holds the reader's own `_made`, a ring back to the reader, and 3.12.0 does not look inside the memo. The mend cuts the ring. The words "the reader itself is never collected" stand in the docstring, in both tests and in the commit.
- A read refused at a class just as the thing is being made leaves its reader and the part read behind, on every Python, with the mend and without: the ring is then on the reader's stack. It was too small to show in memory in my trial, and needs a world that cannot be copied.
- After `game()` has read a consort's checkpoint, `_kept` still names its Worlds; the reader goes, so nothing stays.

## Not done

- The owner's game, and its 138 MB and 71 GB.
- Windows.
- A long real game: my largest world had 1,166 lines of log, so I have not seen what two days of log add to a copy.
