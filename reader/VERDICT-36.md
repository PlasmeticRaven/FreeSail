# Verdict 36: package 152's mended test, at d046eeee

**PASS, by the hash d046eeee.** No must, no should. Read: `last_line` in `tests/test_door_probe.py`, and the probe's own `write`. Python 3.11.18. All below was TRIED unless marked READ.

The file at d046eeee: 25 passed, five runs of five, about 5 seconds each.

I spoiled the probe in eight ways and ran the file with the old reading and with the new. For speed the test's patience was 3 seconds, not 60, in this table:

| the probe | old reading | new reading |
|---|---|---|
| never writes the owner's line | 9 failed | 9 failed |
| begins the line with other words | 9 failed | 9 failed |
| begins it right, then says the wrong thing | 9 failed | 9 failed |
| writes no newline after it | 17 failed | 17 failed |
| writes another event after it | 9 failed | 9 failed |
| leaves it out only after a wait's end | 5 failed | 5 failed |
| leaves it out only after the model comes back | 2 failed | 2 failed |
| writes it 0.3 seconds late | **2 failed** | **25 passed** |

The last row is the fault the builder describes, and the mend cures it.

- **(a) The line never comes, or comes wrong: the test still fails.** With the file's own patience of 60 seconds and the line never written: 9 failed, 16 passed, in 5 minutes. So such a break is now slow to show, but it shows.
- **(b) A log whose last line is not the owner's cannot pass,** unless that last line is a beat, which was passed over before too. The reading returns only when the log ends in a newline and its last line that is no beat begins with the owner's words (READ, and the fifth row).
- **(c) Nothing the old reading caught is given up but lateness.** An owner's line that comes late, within 60 seconds, now passes. That is the mend's purpose, and no test here promises how soon it comes.

**Not checked:** the rest of package 152's line; the file on Windows; the file on a heavily loaded machine (the delay of 0.3 seconds stood for it).

Script: `reader/scripts/k36.py`.
