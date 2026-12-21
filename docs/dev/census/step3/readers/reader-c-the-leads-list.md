# The third reader: the answers to the lead's list (package 128, step 3, part A)

A reader other than the builder read the commit that answers the lead's list of 11 December
(the door, truth 77, truth 7b-130's wait, the cut-off test, the browser guard), made nine
changed copies of `freesail/ui/harbour.py` of its own and one of the bridge, and built junit
files from probe tests to try the guard. Its findings, and what was done with each:

| # | Finding | Done |
|---|---|---|
| 1 | The cut-off test ignored the result of its event's wait: with the bridge calling `cut_off` past the wrapper the test still passed, in 33 s for 4 | the wait's result is what `asked` holds; the reader's copy now fails the test |
| 2 | The same test still waited by a sleep in a loop for the cut-off call's result to be kept | an event, set when the bridge keeps the result (`_finished`, or `cut_off` if the call had ended), and its wait asserted |
| 3 | The first door test rested on the real ten seconds: more than that between two of its looks and it would stall and fail (never pass wrongly) | the door's own clock is held in that test |
| 4 | `say()` refuses a door whose process is gone ("is not running") while `state()` still says "running", until she is read out | left, and listed as open: before this step `say()` refused the same door and the state said "ended" without its code; no test calls `say` on such a door |
| 5 | A live door stopped from the harbour whose reader does not come back within the stop's wait read "running" for ten seconds more | `stop()` closes her with what is known when its own wait is over; a test, and a changed copy killed |
| 6 | A door that ends of itself between `stop()`'s look and its setting of `stopped` is still marked stopped: only at the very end of the seat's twenty seconds of grace, or for a seat not released | left, and listed as open: it is the trunk's own order of those two lines |
| 7 | `_stop_seat_door` is tested only for a released door already gone; a copy that never stops a released door that outlives its grace survives every test | left, and listed as open: the gap is older than this step |
| 8a | The guard found the browser's files by the lower-case word alone | read without regard to case; a test |
| 8b | An expected failure raised in a test's body passes the guard | by design: an expected failure is not a skip; no browser file does it |
| 8c | The guard's step did not run when the tests' step failed | it runs always, when the shard wrote a junit file |
| 8d | The report said six files where the tool finds eight; the WebGL view's two files had not been seen on a cloud shard | the report says eight; the guard run over the twelve junit files of run 48862071921 (Linux and Windows) finds no skip in them, the WebGL view's among them |

Found sound by the same reader: "ended" never without its code and its one closing line; the two
locks taken in one order; every caller of a door's `running` in the harbour right with the
process's own word; truth 77's every assertion kept for both scenarios, the merchant's under its
mark and the cruise's under none; truth 7b-130's wait unable to turn a failure into a pass; the
guard catching a module skipped at its import, a skip in a fixture's setup, a class's test and
parametrized names in junit files it built. Not read by it: the two halves of truth 77 run
whole (they sail whole days), any run on Windows, the documents.
