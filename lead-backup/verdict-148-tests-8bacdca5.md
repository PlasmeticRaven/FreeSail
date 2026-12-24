# Verdict: 8bacdca5 and 3fedde01 (mended tests, tests only), second reader

**PASS WITH FINDINGS, both commits. No must, no should; two mays.**

8bacdca5 read on stage `wt148x`, head d66a9f73, unchanged at the end. 3fedde01 (its parent is 8bacdca5) was read from the
repository and its change to `tests/test_harbour.py` put on my copy, `rd10`. "Old" below is the test as it stood before the commit named.

## A correction to my own verdict of today on ac5d20f5

I wrote there that I found no other test of the same shape. That was wrong. `test_a_session_once_refused_is_never_admitted_by_a_later_report`
in `tests/test_claude_door.py` asked `asked.is_set()` at once, of a stop asked for on a thread (`freesail/ui/harbour.py`, line 796).
I had the test's file open, and wrote that every look there was safe because the stand-in runs an hour. In this test the stand-in
ends of itself, and the stop is held. The door's reader was right; my part c should not be leaned on as proof that there is no other.

## 8bacdca5

### a. The plants (observed; made in the game's own code, in my copy)

| Plant | Old test | Mended test |
|---|---|---|
| my missed plant: two stops at the first tending, the second 1 s late | 1 of 1 passes, missed | **3 of 3 fail**, `['d1', 'd1'] == ['d1']` |
| the refusal's stop 0.3 s late (line 796) | 2 of 2 fail | **3 of 3 pass** |
| the refusal's stop 1 s late | 2 of 2 fail | **3 of 3 pass** |
| the refusal's stop never asked | not run | fails, after its 60 s bound |
| the seat's stop 0.3 s late | (fault 311 itself) | passes |
| two stops at once at the first tending | caught before | fails |
| a further tending stops again, at once and 1 s late | caught before | fails, both |
| the token's name struck from both hand-written lists | 1 of 1 passes, missed | fails |

### b. Given up or loosened: nothing (by reading, with the plants above)

- `test_harbour.py`: the middle `stopped == ["d1"]` is gone, and nothing with it. The list only grows and the
  same equality is asked at the end, after every new thread has been waited out.
- `test_claude_door.py`: the stop must still be asked. `not s.admitted.is_set()` is now looked at after the wait, so later than before: if anything stricter.
- `test_settings.py`: one line added, none changed.

### c. Waiting for nothing, or passing for a wrong reason

Ten runs of each, unplanted, load about 3. **20 passed.** Call times in seconds:

- the seat's test: 13.9, 14.7, 11.5, 16.2, 15.3, 16.0, 14.7, 14.6, 14.0, 19.0
- the refusal's test: 2.3, 1.8, 3.0, 3.8, 3.8, 1.5, 3.4, 4.0, 1.6, 4.5

In a run that recorded them, no new thread was alive at the second look, so nothing was joined; the driver's clock and the test
client's threads were there before the first look. The wider window takes in no request of the page. I found no wrong reason to pass.

### d. `tests/conftest.py`: comment only (observed)

The file's syntax tree is the same before and after the commit.

## 3fedde01: the stopped door's own sixty seconds

- **The builder's plant holds (observed).** Her answer seven seconds late: mended passes (7.1 s), old fails with
  `['up'] == ['up', 'released the station']`. Unplanted: 5 of 5 pass, under 0.1 s each; none of the sixty is waited.
- **Is the figure put back? Yes (observed).** I forced the test to end three ways: a failed assertion after the stop, an
  exception in place of the stop, and an exception just after the figure is set. Each time a planted test set next in the file found
  `STOP_WAIT_S == 6.0`, and five of the file's other door tests passed after it: 1 failed (the forced one), 6 passed.
- **What it protects still fails it (observed).** The stop's wait for the reader taken out of the game: fails, old and mended
  alike. (That wait cut to zero but still made passes in both: neither ever held its length.)
- **Is a catch lost? One that was incidental, and it is held elsewhere (observed).** With the game's figure at 0, the old test failed 3 of 3 and the mended
  passes 3 of 3. Other tests still catch that: 5 in `test_harbour.py` and 2 in `test_outside_door.py` fail.
- **Does anything test the six seconds themselves? No.** With the figure at 0.01 and at 60, all 20 door tests I
  chose from `test_harbour.py` pass (observed). By reading, no test names the figure; those that touch it set their own. `docs/agents/Harness.md`
  (line 719) tells the owner six seconds, and nothing holds it to that. It was so before this commit.

## Findings

- MUST: none. SHOULD: none.
- MAY 1. One line asserting the game's `STOP_WAIT_S` is 6.0, beside this test, would hold the figure the guide states, as
  `test_claude_door.py` does for `REPORT_WAIT_S`.
- MAY 2. The new comment in `conftest.py` says the library's other names "name things in its folder of profiles". An identity
  token's file may lie anywhere, and the token itself has a name too. What shields them is that the folder's variable, being
  set, is read before them. The conclusion is right; only the reason is loose.

## What ran, and what was not checked

- `python3 -m pytest -p no:cacheprovider -o addopts= --tb=short --durations=2 --durations-min=0`, on the tests named; `tests/test_settings.py` whole: **82 passed, exit 0**.
- One plant of mine did not bite and is not counted (a refusal made not final in the harbour: the watch itself still refuses).
- Not checked: the whole suite, Windows, xdist; the rest of the trunk and stack in the stage; 3fedde01 on a stage of its own.

No agent program was started, no real model called, nothing of a key's shape written by me, nothing pushed. `rd10` was removed at the end with its outputs.
