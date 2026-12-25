PASS WITH FINDINGS

The delta on 8580bc94: 8db883f08 and 3547e0c0e, read and tried at stage 24426d45. My must is mended. No must remains.

## MUSTS

None.

## SHOULDS

**1. Section 63 of the report still says the two untrue things where they stand.** "The others standing in line behind it" and the last sentence ("the test no longer depends on the runner's speed for the calls' order") are unchanged there. So is "the first call to reach the game is held there", which is no longer how the test works. The correction is true, but it stands at the end of section 64, on another fault, and nothing in 63 points to it: one who reads 63 alone is told the old story. Least mend: one line at the end of 63 ("Corrected: see the note at the end of section 64"), or move the two notes up to it. Read.

## MAYS

**1. The report may now claim the second reader's line as proven.** I reproduced the wait it cures (question 3 below). It is not in the test's own time but after it: the test fails in seconds either way, and without the line the pytest process then sits on the held worker thread until the hold's limit. The builder's timing was near alike with and without, which fits a failure on the server's side, where the line plays no part.

## THE QUESTIONS

**1. The must.** The delays on call 3 (0.1, 1 and 7 s on its worker thread, 1 s on the event loop): all pass. So do call 2 delayed 1 s on its thread and 7 s on the loop, and call 1 delayed 7 s (past the bridge's own five-second gate). Control: 8580bc94's test under the same script, call 3 late by 1 s, fails. The six plants are all caught, in both cases:

| Plant | `[2]` | `[3]` |
|---|---|---|
| a: the later result replaces the list, its own Part 1 given | `2 == 1` | `3 == 1` |
| a2: it replaces the list, the call told "kept" | `3 == 5` | `1 == 3` |
| b: appended, its own Part 1 given at once | `2 == 1` | `3 == 1` |
| c: kept results dropped at the first's last part | `1 == 2` | `1 == 3` |
| c2: the same, the next still promised | `1 == 2` | `1 == 3` |
| d: told it is kept, and not kept | `1 == 2` | `1 == 3` |

**2. The runner's speed.** I find nothing of it left in the order of the calls in either test.
- *The mark before the batch* is read on the event loop before any call of the batch is started, and every earlier call has been answered by then. A late second `passed` of an earlier call has a number not above the mark and is not counted.
- *The count* is a set of numbers, so a call that passes twice counts once. In the batch a call passes the gate only after it has asked for a part and found none; no part can be pending, since the first result was read to its end and nothing is served while all are held. So "all passed" means all are beyond the point where the race was.
- *A slow call* keeps the others held. *A very fast one* counts itself alone and is held as the rest are. If the bridge's five-second gate gives way, only which call has the bridge changes, and the test does not ask that.
- *The second test* sends each call after the last one's answer is in hand; there is nothing to race.

**3. The may as built.** Every plant was on the three-call case, with the hold's limit cut from 600 s to 40 s in my copy.

| The call that fails | With the line | Without it |
|---|---|---|
| 2nd, in the client, 1 s after the others were sent | failed in 7.6 s, process over in 11 s | failed in 6.8 s, **process over in 47 s** |
| 3rd, the same | 8.3 s, over in 12 s | 6.6 s, **over in 47 s** |
| 1st or 2nd, in the client, at once | over in 6 to 7 s | over in 8 to 9 s |
| 2nd, on the server, before its try | over in 10 s | over in 10 s |
| those answered beside the held one, on the server | over in 11 s | over in 9 s |

At the real limit the 47 s would be about ten minutes. *The words:* a failure in the client is shown as itself. One on the server comes to the client as a result, "Error executing tool library"; the assertion shows that, and the cause is in the captured log. A server failure does not go through the line at all: the bridge's own `finally` passes its number, which counts it as come, so nobody waits.

*Can a call that ends well let the others go early?* No, by reading: the line is in the `except` alone. A failure on the server counts only itself, and the others are still held until all have come. When the line does fire the exception goes on out of the batch, so the test cannot then pass.

**4. The message.** Yes: with three results each is on a line of its own, numbered, 160 characters, heading whole. Seen in plants a and b.

**5. The words.** The test's docstring and comments are true now: every call held, none served before all have come, answered beside and not in line, any may be first. The report's correction is true in itself; its place is should 1.

## WHAT RAN

One worker, `ulimit -v 4000000`, each run under `timeout`, in one copy, now removed.
- As built: 3 passed in 14.74 s.
- Seven delays: 3 passed each.
- Control on the test of 8580bc94, `[3]`: 1 failed.
- Six plants: 2 failed, 1 passed each. The one passed is the second test, which has no result kept behind another.
- Twelve runs with a call that fails: 1 failed each, as meant.

Outputs beside this file: `go.txt`, `go2.txt`, `d_*.txt`, `p_*.txt`, `f_*.txt`; scripts `plug.py`, `plant.py`, `go.sh`, `go2.sh`. My first verdict's folder had been cleared from the disk, so the delays and plants were written again to the same description.

## NOT CHECKED

- 107109047 (the name with an accent), as told, and the rest of section 64.
- The tests on a loaded machine again, on Windows or on the cloud; the rest of the test file; the suite.
- The builder's own twenty-second timing.
