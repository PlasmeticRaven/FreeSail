# The reader's eighteenth verdict: the mended tests, 8bacdca5 and 3fedde01 on ac5d20f5

**Both PASS.** 8bacdca5 is first; 3fedde01, which was named to me after I had pushed this, is the second part below.

# 8bacdca5

**PASS. No must, no should, one may.** OBSERVED unless I say READ. Only tests, a comment and the report are changed. No consent file is touched, and no real agent program was started.

My should of the seventeenth, and the second stop I saw missed, are both mended.

## Planted, each in a copy of its own

| planted | the test should | it did |
|---|---|---|
| **the refused session** (`test_claude_door.py`) | | |
| the refusal's stop 2 s late (`harbour.py:796`) | pass | passed |
| that stop never made | fail | **caught**, after 65 s |
| a later report admits the refused session | fail | **caught** |
| **the seat's door** (`test_harbour.py`) | | |
| a second stop from the same tending, 0.5 s after the first: missed before | fail | **caught** |
| the stop never made | fail | **caught**, after 71 s |
| the stop made twice at once | fail | **caught** |
| a further tending stops it again | fail | **caught** |
| the stop 2 s late | pass | passed |
| **the token's name** struck from both lists (`test_settings.py`) | fail | **caught** |

## What was asked

**Is anything given up or loosened? No.**
- In the seat's test one line is gone, the first `stopped == ["d1"]`. The same question is asked a few lines later, and a stop once on the list stays there, so the later look sees all the first one did.
- In the refused session's test the wait replaces a look, and "not admitted" is now asked after the stop was asked for, which is no weaker.

**Can either wait long for nothing?** I did not see it. I ran the seat's test 8 times with the threads it waits for printed. There was none in any run, and each run took 10 to 11 s. An unrelated thread begun after the look, and still running, could hold it for up to a minute; the span in which one could begin is a little longer than before. A real fault does cost its minute before the test fails, which is right.

**Can either pass for a wrong reason?** I found no way. The look at the threads now comes before the seat is given up, so no stop can have begun before it, by the test's tending or by the driver's clock. A second stop begun by the clock after the last look would still be missed (READ). That would take a fault that stops the door again some time later.

## MAY

1. **The new comment in `tests/conftest.py` is right that the library's other names are shielded, but half wrong about why.** It says that the name for an identity token's file names a thing in the library's folder of profiles. It does not: it can hold any path. It is shielded because the library looks at a folder that is set first, and stops there (READ, in the library's `_chain.py`, version 1.17.0). A few words would put it right: "are not reached while the folder is set".

## Tests run

`test_claude_door`, `test_harbour` and `test_settings`, whole, at 8bacdca5: **246 passed**, none failed, in 2 min 15 s. Python 3.13.

## Not checked

Python 3.11, Windows and macOS, and the whole suite. The three things the report describes and leaves unbuilt are the lead's to rule on; I read them, and they agree with what I found.

# 3fedde01, the stopped door's sixty seconds

**PASS. No must, no should, one may.**

**Is the figure put back, whatever way the test ends? Yes.** In a copy I made the test end by a failed assertion, by an exception, by an exit of the program and by a skip. Each time the figure was 60 inside the test, and 6 again when the next test began.

**Does what the test protects still fail it? Yes.**

| planted | the test should | it did |
|---|---|---|
| the stop no longer waits for the door's reader | fail | **caught** |
| the door ended at once, with no Ctrl-C | fail | **caught** |
| the door's answer to the stop 7 s late | pass | passed |

**Does anything else test the six seconds themselves? No, nothing does.** I set the game's figure to 0.05 s, to 1 s and to ten minutes, and ran `test_harbour`, `test_outside_door` and `test_claude_door` whole on each: 240 passed, each time. So yes, this test can pass where the game's six seconds would cut a real door's last words.

But this commit gives nothing up there. The test as it was, at 8bacdca5, also passed with the game's figure at 0.01, 0.05, 0.2 and 1 s, three times each. It never held the figure; it only failed when the machine was slow. Other tests do shorten the figure for themselves and see a door that does not answer ended (READ).

## MAY

2. **Nothing would notice if the six seconds were changed by mistake.** With ten minutes, a door that ignores the stop would hold it for ten minutes, and every test would pass. If the figure matters, one line can hold it, with no clock: that it is no less than a few seconds and no more than, say, ten.

## Tests run

`test_harbour`, whole, at 3fedde01: **72 passed**.
