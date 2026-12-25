FAIL

(One must, in the mended test's case [3]. The new test, and the mended test's case [2], are sound.)

## MUSTS

**M1. `test_long_results_asked_for_side_by_side_all_come_whole[3]` can still fail by the machine's speed, with the very words of fault 348 (`assert (2 == 1)`).** Seen: planted, and read.

- Why. The test's account says the other calls "stand in line behind" the held one. They do not. `library` is one of the game's `ASIDE_TOOLS` (`freesail/agents/remote.py`), so a library call that finds the bridge held at a station is answered BESIDE it (`_beside_or_in_line`, `_aside`). The test holds only the first library reply (`and not held`). With three together: call 1 is held, call 2 is answered aside and served its Part 1, and if call 3 comes to `part_for` only then, it finds parts unread and is rightly answered "Part 2 of 5 ... was not run". `part_for` says `passed` for it, so the test's count is met and nothing warns. With two together there is no such third call; [2] is sound.
- Planted: `await anyio.sleep(d)` at the top of `part_for`, for one library call only.
  - Third call late, d = 8 s: [3] FAILS (Part 1 of 5 and Part 2 of 5), [2] and the new test pass. d = 0.5 s: [3] FAILS. d = 0.1 s and 0.02 s: passes.
  - Second call late, d = 8 s: [3] FAILS (past the gate's 5 s, call 3 goes on and is served first), [2] and the new test pass.
  - So the margin is somewhere between a tenth and half a second on this machine. It did not show in the 25 loaded runs below.
- Least mend, tried: hold EVERY library reply of the batch until all have had their try, not only the first: in `reply_held_until_the_rest_are_in_line`, `if base and not held and any(` becomes `if base and any(` (`held` can then go; once the event is set, nobody waits). With it both 8 s plants pass, 3 of 3 each; the runs under load pass, 5 of 5; and two of the original faults still fail both [2] and [3] (a second long result written over the first; one not kept).
- The words "stand in line behind it" in the docstring, the comment and section 63 of the report should be put right with it: the others are answered beside it.

## THE NEW TEST: what it protects, and the plants

In plain words: when a long result still has parts unread, another long call is not run. It is given the next part, and told so on that part's first line. The first result then comes whole, and its last part says calls are run again, so nothing was kept behind it. Asked again, the second result comes whole, and the game's own record shows it was asked for once.

| Plant in `mcp_server.py` | New test | What it printed |
|---|---|---|
| (a) `next_part` lets a library call through, so it is run and its result kept | FAILS | `TypeError: 'NoneType' object is not subscriptable`, at `part_of(tools_page[-1])[0]` |
| (a2) the call is run at the game, but still answered with the next part | FAILS | `['tools', 'primer', 'primer'] == ['tools', 'primer']` |
| (b) `PART_NOT_RUN` emptied | FAILS | the "(your call to library was not run ...)" words not in `== Part 2 of 5 of the result of library ==` |
| (c) the part after the one given is dropped | FAILS | `put_together`: `(1, 5) == (1, 4)` |

The mended test passes under all four; that is not its business. The new test asks its calls one after another, so its order rests on no speed.

## CAN THE HOLD HANG?

There is a limit: `BARRIER_S`, 600 s. A passing run waits only for the other calls to arrive; an honest slow runner would not hit it.

- A call that never arrives (planted, limit cut to 20 s): the test fails after the limit, and "the other calls never came to the bridge" is in the log. No thread left; the next test passed.
- A call of the batch that raises (planted, limit cut to 20 s): the test fails at once, but its held worker thread stays until the limit. The next test passed beside it, and the process did not end until the limit had run (31 s for a run reported as 14.6 s). At 600 s that is up to ten minutes at the end of a worker, only after a failure.
- When they pass: the new test and both mended cases ran with their neighbours in one process, 15 passed. No held lock and no thread waiting at the hold. A worker thread of the library's own is sometimes seen ending, as after the neighbours too.

## SHOULDS

None beyond M1's wording.

## MAYS

- A `finally: in_line.set()` round the batch would spare the ten minutes after a failure.
- Under plant (a) the new test fails by a `TypeError`, not in words. Asserting on `second` before the loop would say what happened.

## WINDOWS (read only)

Nothing found that would behave otherwise: a `threading.Event` with a long bound, no short timing, in-process client (no pipes, no line endings), paths only under `tmp_path`. Its coarser thread and sleep timing could only make M1 more or less likely; the mend takes that away.

## WHAT RAN

- Quiet, as staged: 3 passed.
- Under load (two busy loops and the tests all on core 0): 25 of 25 repeats, 3 passed each, 24 to 82 s. No failure to keep. My other runs shared the machine's other cores for part of it.
- The OLD test with the second library call 8 s late: [2] and [3] both fail with `assert (2 == 1)`, so the builder's reproduction holds. The mended [2] passes there.
- With the least mend: 5 of 5 under the same load, plus the plants above.
- Outputs: `run.N.txt`, `mrun/`, `mut/*.txt` in this folder. The stage is unchanged; the busy loops are stopped.

## NOT CHECKED

Windows itself; the whole suite and slow tier; the mended test read against the old for all it protects (the other reader's part); several workers at once; the exact delay at which M1 begins.
