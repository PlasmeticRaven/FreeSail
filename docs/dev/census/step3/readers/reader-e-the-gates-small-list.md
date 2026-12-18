# The fifth reader: the merge with package 136 and the gate's small list (package 128, step 3, part A)

A reader other than the builder read the commit that pins the thick-weather trial with package
136 in and answers the lead's small list of 12 December, made nine changed copies of
`freesail/ui/harbour.py`, ran each new door test five times, and compared the three logs of the
thick-weather day (the tide's patch alone, package 136 alone, both). Its findings, and what was
done with each:

| # | Finding | Done |
|---|---|---|
| 1 | Nothing held the reader's wait in the stop of a door already gone: the wait taken out, a door's last words came after her closing line and every test passed | a test: a reader a little behind such a stop, her closing line last; the copy fails it |
| 2 | Nothing held that such a stop returns while the reader is still held: a wait with no bound passed, slowly, the reader closing her itself | both tests assert the reader is still alive when the stop has returned; the copy fails them |
| 3 | The comment above the thick-weather pin listed the tide's patch's effects inexactly: sixteen lines sooner, not fourteen; the helm's "steady" now before the leeway's line at 5,584; a leeway of 4 degrees for 5 at 5,464; "a quarter sixteen" for "a half sixteen" in the sounding | the comment set right, line by line |
| 4 | In the two-closers test a failure before the second thread started was reported as a thread never started | the `finally` joins it only if it started |
| 5 | In the same test the lock was wrapped after the door's reader had started (it could only fail, never pass wrongly) | the reader wraps the lock itself before it reads |
| 6 | A stop of a door gone and not read out now waits up to six seconds for her reader, one door after another when the harbour closes; no lock is held there | noted; the bound is the stop's own, as for a running door |

Found sound by the same reader: one closing line whoever closes her and however many at once; a
door gone and stopped keeps `stopped` false and her exit's own words; no lock held across the
new wait that her reader or a request needs; the refusal of a line said to a gone door shown by
the page as given; the grace test; the merge's claim, line for line from the three logs: the day
with both in is the patch's 427 lines and the lookout's two, and nothing else. Not checked by
it: the digest, the states and the anchored tick of that day (the builder's run and the test's);
any run on Windows; truth 7-284 run.
