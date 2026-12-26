# The door probe's mended test, read at d046eeee

`tests/test_door_probe.py`, the one function `last_line`; the parent is 6f30f8a4. Python 3.11, Linux. The probe was driven by the file's own stand-in clients, nothing else.

**PASS by d046eeee. No must, no should.**

I put seven faults into a copy of `tools/door_probe.py`, under the old test and under the new.

| the owner's line | old test | new test |
|---|---|---|
| never written | 9 of 25 fail | the same 9 |
| begins with other words | 9 | the same 9 |
| begins rightly, says the wrong thing | 9 | the same 9 |
| has no newline | 17 | 17 |
| is followed by another line | 9 | the same 9 |
| is always the one before | 8 | 8 |
| comes 0.6 s after its event | 2 fail | **none: the mend, shown** |

- **(a) It still fails when the line never comes or comes wrong.** `last_line` has one road, `until(written)`, and `until` asserts at the end of its 60 seconds. It can return only after a read that ended with a newline and whose last line, beats left out, began with the owner's words. What the line then says is the caller's to assert, as before.
- **(b) No earlier read is carried over.** `last` is set anew at each read, and what is returned is the last line of the very read that succeeded. A log whose last line is another's at that read is read again, and fails if it stays so (the fifth row).
- **(c) Given up: only the timing.** An owner's line that comes late, within a minute, passes now. No test here promises how soon it comes, and the probe writes it in the same opening of the log as its event. A line half written is now read again, where the old read could have taken it.

A failure now costs a minute a test: nine minutes where the line never comes. That is the price of the file's own patience, and no fault.

What ran: the whole file, 25 passed in 5.5 seconds.

**Not checked:** Windows; the probe itself; the rest of the branch.
