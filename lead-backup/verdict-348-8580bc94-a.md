FAIL

The case that failed on the cloud, `[2]`, is mended and sound. The other case of the same test, `[3]`, still has the same race: it fails on a game with no fault if one worker thread is slow. The mend is two words in the test.

## MUSTS

**1. `[3]` can still fail by the machine's speed, in the very way of fault 348.**
- *Where:* `tests/test_mcp_server.py`, `reply_held_until_the_rest_are_in_line`: `if base and not held and any(...)`. Only the FIRST library call to reach `game.reply` is held.
- *Why:* `library` is one of the bridge's aside tools (`ASIDE_TOOLS`). A second library call that finds the bridge held does not wait behind it; `_beside_or_in_line` answers it beside the held call, through the same `game.reply`. With `held` already set it is not stopped there. It is served its Part 1 while the third call may not yet have asked for a part, and the third is then rightly answered "Part 2 of 5 ... (your call to library was not run ...)".
- *Seen (run, game unchanged):* the third call's `next_part` was made slow from outside by a sleep on its worker thread, as a thread slow to begin would be. Delays of 0.1 s, 1 s and 7 s: `[3]` failed each time with `assert (2 == 1)`, the cloud's words. A sleep of 1 s on the event loop before `part_for`: failed too. A delay of 1 s on call 1 or on call 2 did not fail it.
- *Not seen by chance:* ten runs of both cases on one processor with four busy loops beside: 10 of 10 passed. The window is narrow, as it was before.
- *Least mend:* hold every library call of the batch, not the first alone: take out `not held and` (and then `held`, which nothing else uses). The event stays set once every call has had its try. Tried in my copy: both cases pass with call 3 delayed 0.1, 1 and 7 s on its thread and 1 s on the loop, call 2 delayed 1 s, call 1 delayed 7 s.
- The docstring and the report should then say it so (should 2).

## SHOULDS

**1. The failure's message does not say what each result was.** It is given as a list, and pytest shortens anything that is not a string to about 240 characters, cutting the middle. For two results the second's own heading ("Part 2 of 5 of the result of library") was cut away; for three, the middle result was not shown at all. Seen in every failing run here. Least mend: a string, `"\n".join(x[:160] for x in at_once)`, on both assertions. Tried: all three results are then shown with their headings.

**2. The docstring, the comments and the report say the other calls "stand in line behind" the held one. They do not.** Traced: the second and third are "answered aside", beside the call that holds the bridge, and any of the calls may be the one served first (in the clean run of `[3]` the catalogue was served before the tools, which held the bridge). What the hold ensures is that each has asked for a part, and found none, before any is served. Say that.

**3. The report's closing sentence is not true as it stands:** "the test no longer depends on the runner's speed for the calls' order". True of `[2]`, not of `[3]` (must 1). True of both with the mend.

## MAYS

1. If a call never came, the limit is reached inside the game call, so the test fails with "Error executing tool library" and not with "the other calls never came to the bridge" (planted, with the limit cut to 2 s). It does fail, and does not hang.

## THE QUESTIONS

**1. Old beside new.** Old: of two or three long results asked for together, one begins, each other call is told its result is kept whole, each is served to its last part before the next one's first, every page comes once and whole, and `state` runs after the last. New: the same; all the assertions stand, only messages are added. I found nothing the old one caught that the new one does not: every plant below was tried on both and failed both.

**2. Planted in `served` / `next_part`** (mended test; the old test failed on every one too):

| Plant | `[2]` | `[3]` |
|---|---|---|
| (a) the later long result replaces the list and gives its own Part 1 (the original fault) | fails, `assert (2 == 1)` | fails, `assert (3 == 1)` |
| (a2) it replaces the list, but its call is told "kept whole" | fails, `assert 5 == 3` | fails, `assert 1 == 3` |
| (b) appended, its own Part 1 given at once | fails, `assert (2 == 1)` | fails, `assert (3 == 1)` |
| (c) kept results dropped at the first's last part, that part saying all is read | fails, `assert 1 == 2` | fails, `assert 1 == 3` |
| (c2) the same, that part still promising the next | fails, `assert 1 == 2` | fails, `assert 1 == 3` |
| (d) told it is kept, and not kept | fails, `assert 1 == 2` | fails, `assert 1 == 3` |

The new second test passed on all six, as it should: it has no result kept behind another.

**3. The hold.** It wraps `Bridge.passed` (the real one is run first) and the game client's `reply` (the real one is run after the wait). Every call still goes through the real gate, the real `part_for`/`next_part` and the real `served` under `_parts_lock`. It cannot hang for ever: the wait ends at `BARRIER_S`, 600 s, a bound for the failing case alone, which a good run does not come near. A call cut or answered with a part also counts as having had its try. In `[2]` the order needed does not rest on speed: nothing can be served until a `reply` returns, and the first `reply` waits for both tries. That held with call 1 delayed 7 s, past the bridge's own five-second gate. In `[3]` it does rest on speed (must 1).

**4. The message:** no (should 1).

**5. The report's section 63.** True: tests only; which case it was and how it comes about; what the test protects; the plants of a result written over and of one not kept. Not true: "standing in line behind it" (should 2), "its message says what each result was" (should 1), the last sentence (should 3).

## WHAT RAN

Python 3.11 in a copy of the stage; one worker; `ulimit -v 4000000`; each run under `timeout`.
- The two tests as built: 3 passed in 10.89 s.
- Six plants, on the mended file: 2 failed, 1 passed each. On the old file: 2 failed each.
- Delays, as built: `[2]` 4 runs, 4 passed; `[3]` 6 runs, 4 failed (every one with call 3 late), 2 passed.
- Delays, with the mend: 6 runs, 2 passed each.
- Loaded processor: 10 runs, 2 passed each (14 were meant; my time limit ended the rest).
- A call that never comes, limit cut to 2 s: 2 failed.
- The message as a string, call 3 late: `[3]` failed as meant, all three results shown.

Outputs are beside this file: `delay3_*.txt`, `plant_*.txt`, `load_*.txt`, `mend.txt`, `never.txt`. The delays are in `plug.py`, the plants in `plant.py`.

## NOT CHECKED

- The new second test beyond its passing (the other reader's), and the report's third plant, which is for it.
- The report's "ten times over on three workers".
- The commit named in the report as its base; the cloud run's own log.
- Windows; the rest of the test file; the suite.
