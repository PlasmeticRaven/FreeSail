# The reader's eighteenth verdict: the mended tests, 8bacdca5 on ac5d20f5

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
