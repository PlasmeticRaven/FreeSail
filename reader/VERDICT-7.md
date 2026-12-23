PASS WITH FINDINGS: 1027d147. No must. One should: the page's opening is waited for by the browser's animation frames, which could be what held run 301's page, and the new failure could not tell it.

Read at 1027d147 beside 1ab24fd5; Linux, Python 3.13, 4 cores, no Windows. The commit touches nothing in `freesail/`, `client/` or `data/` (an empty diff). I did not run the whole suite.

## 1. The page's opening: the cause is not proven; here is the one road I found that fits

**Does a page that never shows its view still fail, and say why? Yes, but for one kind.** I planted each in the page or the server, with the wait cut to 8 s (OBSERVED):

| Planted | Result | What the failure says |
|---|---|---|
| the canvas never shown, no drawing | fails | connected, snapshot and ship had, 1 message, no errors |
| the drawing throws | fails | the same, and the error |
| the game's first message never comes | fails | connected, no snapshot, 0 messages |
| the game's lock held by another thread | fails | the same as the line above |
| the page's script never returns, from her first drawing on | **mostly never ends** | see below |
| the settings, the coast, the ships' drawings or all of `/api/` never answered | opens, in 2 to 3 s | |

So nothing the page asks for by itself can hold the view. Between "connected" and the view there are only the game's first message and the drawing.

**The road that fits run 301.** `wait_for_function` looks once in each animation frame of the page, unless told otherwise. The page draws her at once when the message comes, and needs no frame for it. So if the browser gives no frames, the view is there and the test never sees it.
- I took the page's animation frames away. The test failed with "connected, snapshot, ship, 1 message, no errors", and **the canvas was shown** (OBSERVED).
- With `polling=100` on the two waits, the same page opened in 3.2 s (OBSERVED).
- That run 301's browser gave no frames for 30 s is INFERRED only: its log cannot say. It was one page alone: connected at about 5 s, never seen drawn, and the next page of the same browser and the same game passed, its whole test in 5.6 s.

The other road, the game's lock held for 30 s, I could not find a holder for. That game was held, and its first message takes under 50 ms to make. While that lock is held the server answers nobody, since `/ws` takes it on the server's own loop. That is the game's and older than this commit.

- **SHOULD:** put `polling=100` on the two waits in `open_page`, and add to `PAGE_HAS` whether she is drawn. As it is, "never drawn" and "drawn, but no frames given" fail in the same words, so the next failure would not settle it.
- **Does the longer wait hide a fault of the page?** None that I found. But a page that takes 30 to 120 s now passes in silence. **MAY:** say so in the test's output when an opening takes over 30 s.
- **MAY:** a page whose script never returns held the test for good in most tries: 4 of 6 here at 1027d147, and 3 of 3 with the old code, so it is not new. Playwright's own time-out does not end it, polled or not. The comment on `_page_has` promises more than it gives. Only the run's own time-out ends such a test.

## 2. The shutdown: PASS

- **What changed:** `close_served` waits, 10 s at most, until the server holds no page's socket, and then asks it to stop as before. Five files use it. The game's own `freesail/ui/server.py` is untouched.
- **Planted back** (the wait taken out): the new test fails, with `InvalidState('connection is closing')`. As committed it passes. OBSERVED.
- It hides nothing of the game's that I can see: a page left open is waited for 10 s, then stopped as before.

## 3. The budget's test: PASS

- The limit (1,500 ms) and the median of three are the same lines as before.
- Alone, by the command given: 1 passed. With 0.9 s planted in `client/painter.js`: failed, 1,647, 1,650 and 1,676 ms. OBSERVED.
- `-m pace` takes that one test of the file, and `-m "not pace"` the other 12. Nothing is swept up or dropped.
- **The workflow step, by reading only:** it runs on shard 0 of both systems, after a red shard too, and nothing lets it fail unseen. I saw no run of it finished: run 302 was still going.

## 4. The other test files: PASS

- No assertion is taken out or loosened in any of them. The only lines gone are the old waits and stops, each replaced by the longer or the new one, and a comment in `tests/test_downloads.py`.
- **Collected in the touched files:** 278 before, 280 after. The two new ones are the shutdown's and the workflow's. None is gone. The one change of mark is the budget's.
- **Run here, all passed:** the opening test and the two address-switch tests (3), `test_page_keys` with `test_page_credits` (16), `test_clock_fault` (72), the harbour's browser tests (16), and `test_browser_skips`, `test_workflows` and `test_downloads` (30).

## 5. The page that shows the past: it is so, and worse than "falls behind" sounds

The page draws every snapshot in turn and skips none, and nothing bounds the queue. At sixty times about 0.9 snapshots come a second. I slowed each drawing (OBSERVED):

| Added to each drawing | How far behind |
|---|---|
| none, or 0.15 s | under two game minutes, steady |
| 0.4 s | two to three game minutes, steady |
| 0.7 s | **grows: 14 game minutes after 37 s**, and about 20 s to catch up once held |
| 1.2 s | **grows: 24 game minutes after 41 s**, and still 13 behind 20 s after the hold |

- So there is no limit: once a drawing takes longer than the snapshots' spacing, she falls further behind for as long as the clock runs. The Hold button shows late by as much.
- **It is not the catch the sun's test gave up.** That was a sun behind the page's own snapshots. Here the sun agrees with the page's snapshot, and the whole page is late. Neither the old test nor the new one sees it.
- It is older than this commit, so no must. But I would book it as a fault of the game on a slow machine, not as a nicety: a player there gives orders on a ship that was elsewhere. Drawing only the newest snapshot of those waiting would cure the drawing; the chart's track and the log still need each one.

---

# The commit on top, bf528fc7: PASS, PASS and PASS. No must and no should.

Read at bf528fc7, one commit on 1027d147. No code of the game is touched. I did not run the whole suite. Run 51231927141 had not run when I looked, so nothing here rests on it.

## A. `open_page`: PASS

It is my `polling=100` on both waits, and `PAGE_HAS` says whether she is drawn. Each planted by me, the wait cut to 6 to 12 s (OBSERVED):

| Planted | Result |
|---|---|
| no animation frames, as I did it before | **opens**, 2.6 s |
| the builder's harder form (no frames, the message handled late), and the old waits put back | the new test fails: `'drawn': True, 'frames': False` |
| the view never shown | fails: "was not drawn", `'drawn': False, 'frames': True` |
| the drawing throws | fails: the same, and the error |
| the first message never comes | fails: no snapshot, 0 messages |
| the game's lock held | fails: 0 messages, `/api/harbour/view` not answered, and the game gives another asker no answer in 10 s |

- So the roads I could not tell apart before now each read differently, but for a view never shown by some fault that raises no error: that says only "not drawn".
- No other wait in the file is shortened and no assertion is dropped: 84 lines with an assert before, 90 after. The two new tests pass.
- **MAY:** the waits in `test_clock_fault.py` (1039), `test_harbour.py` (2268), `test_page_keys.py` (118) and `test_ship_gl_frame.py` (672) still look by animation frames. The same `polling=100` would close the same road there.

## B. The budget, run as the steps run it: PASS

- With the step's own line and `FREESAIL_SHARD` empty: 1 passed, 12 left out, and the skips' check is content.
- With 0.9 s planted in `client/painter.js` it fails, at 1,725, 1,777 and 1,811 ms, and pytest ends with 1. OBSERVED.
- `tests/test_picture_gl.py`, with its limit and its median, is the same file as at 1027d147.
- Run here on Linux with the browser of this machine. I have not tried the browser the steps install, nor Windows.

## C. The `--deselect` by name: PASS, and it does not go quiet

- **The guard is there already.** I renamed the test: `test_the_pictures_budget_is_never_timed_beside_a_shards_workers` fails, since it looks for that name under its mark in the file. It is a fast test, so the push check itself would say it. OBSERVED.
- The line works beside workers, where conftest adds a group's name to each test's: with `-n 2 --dist loadgroup --slow` and the `--deselect`, the other 12 ran and the budget did not. OBSERVED.
- I see no better least guard. A second mark, or `-m "not pace"` there, would also take out the ticks' own pace tests, which is another choice.
