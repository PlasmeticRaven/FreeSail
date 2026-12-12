# The second reader's pass, and what was done with each finding

Read on a896d2dd against the trunk, by a reader other than the builder, read only; its changed copies were made in a scratch tree that is not committed. Its ground was what came after the first reader: the pins by system, the thick-weather re-pin, truth 7-840, the marks for fault 88, truth 7-841, the door, the connector's fake clock, the conftest's guards and the workflow.

## Findings

| # | finding | how shown | what was done |
|---|---|---|---|
| 1 | Truth 7-840's reading was slipped past by seven spellings of a modulus in the tide (`z.__abs__()`, `_abs = abs`, `operator.abs`, `from numpy import hypot as nh`, `from numpy.linalg import norm`, `import cmath as cm`, `import numpy as N` with `N.absolute`), and its docstrings claimed more than it read. | by running each | The reading now takes each name by what the file's imports and assignments say it stands for, reads `__abs__`, `operator.abs`, and `abs` given another name or passed on uncalled, and takes `dtype=complex`, numpy's complex types and an imaginary part as signs of complex numbers. Twelve spellings, all killed: `changed-copies-truth-7-840.tsv`. The docstrings say what is not read (a modulus by hand, `getattr`, a complex number handed to a file that shows no sign of them). |
| 2 | The door's new test cannot see the moment between the exit code kept and the closing line added: `Door._read` sets the code first. With a second's sleep there the new test passes and the pane's test fails. | by running | The game's, two statements to swap. Asked of the lead; see the report. |
| 3 | The fake clock moves only by the wait asked, so a bridge that asks for none at every poll never reaches its ceiling and the test runs until the timeout. | by running | `TimedGameClient` fails past 1,000 polls with the last waits named. The same copy now fails both tests it reaches in seconds. |
| 4 | The thick-weather re-pin's comment understated what moved: fourteen lines one or two seconds sooner, a yard's angle, a sounding's words, three changes of motion. | by running both tides | The comment and the tuning note list them as the reader measured. The pin itself was confirmed: 429 and `254ad5d9aa78d1ce` on the trunk's tide, 427 and `4e1d7d2275373371` on the branch's. |
| 5 | Fault 88's mark and comment gave the grounding's second from before the tide's change (101,155). | by the table | 101,158, with the old figure beside it. |

## Found sound

- `tests/systems.py`: on Linux each pin is the figure and digest it was; the Windows side is an exact figure; only a system that is neither gets the span, and no wider.
- Fault 88's mark: Windows only, strict, an assertion's failure only, on the four tests and no other.
- Truth 7-841: a wait of half a millisecond, no wait, and a request left waiting each fail it. `receive_json` reads as before and falls back.
- `_in_their_words` and its test; `_save_in_the_maker` (busy asserted, 300 s, the proofs counted).
- The slice test: the first reader's overshooting copy fails it.
- The first reader's findings 3, 4, 6, 8, 10, 11, 12 and 13 answered in the code; finding 1 in part (five minutes, and a proof counted in the round trip only).
- The workflow's check for a browser matches every skip message in `tests/`.
- No model's or maker's name, no person's path, host or key in the added lines or the commit bodies.

## Not read

- That the thick-weather trial is the one pinned day of the whole suite that moves: the reader checked the probe's ten days only. The builder's six shards are the ground for it.
- Any Windows figure by running. Three Windows figures of the intent passage (the pilot's wait, brought up, the boat for the prices) are not in the committed table; they are from the probe's run and the whole run's log.
- The first reader's findings 5, 7 and 9 again; the timing table's word under a run that names `tests/`; the browser shards in the cloud.
