# The mended test of truth 7-999, read at 059b89f2

`tests/test_checkpoint_rulings.py`, the one commit above 7deb8803. Python 3.11, Linux.

**PASS by 059b89f2. No must, no should.**

**(a) It protects what it protected.** The two old assertions stand, letter for letter in what they compare: the words asked for, exactly those and no others, and the return code. Only their order is changed and a third is put before them. All three must hold, so whatever failed before fails now. SYSTEMROOT alone is added to the tool's environment, and only where the system has it: on Linux the environment is as it was.

**(b) A crash is told from the tool's own answer**, where 1 is wanted and where 0 is. Could a tool that fell over after its first line still pass? No, by five trials below: a Python crash leaves its traceback on the error stream; one with no traceback (a silent exit with 1) lacks the words; one killed has another code. A crash with no traceback, after every word, ending in exactly 1, would pass; nothing in the tool can end so (read).

**(c) On Linux all eight cases pass**, and each fails when it should:

| the tool made to | cases that fail, of 8 |
|---|---|
| name nobody | the 6 that want a name |
| name another class | the same 6 |
| ask after errors too | all 8 |
| fall over before its first line | all 8 |
| fall over just after it | all 8 |
| fall over after the words | the 6 |
| fall over at the end, where 0 is wanted | the 2 |
| end with 1, silent, after its first line | all 8 |
| be killed after the words | the 6 |
| name the class and end with 0 | the 6 |

(Where 6 or 2 fail, the others never reach the planted line, or are right to pass.)

What ran: the file's cases by `-k 7_999_a`, 17 passed, the eight among them.

**Not checked:** Windows itself (the cause and the cure there are the ships session's finding); the tool; the branch's head.
