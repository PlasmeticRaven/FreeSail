# VERDICT-46: 5c4cd8f2 (`claude/ships-probe-waits`), the browser probe waits on the page itself

**PASS on 5c4cd8f280ec8770b4bd7ec1ec4af3bda776ec16. No must.** Read 31 December 2026, on Python 3.11.18, Linux, headless Chromium. `tools/browser_probe.py` alone (READ).

## Run as it stands (TRIED)
`tests/test_browser_probe.py`, its thirteen (twelve plans and the finding of them), with `tests/test_browser_skips.py`: 17 passed, none skipped, two workers. Truth 7-448: passed.

## Faults planted in the page (TRIED), the new probe beside the old
Four plans (dressed, signals, seated officer, asleep) for the first two; a plan of one line for the others.

| The page | New probe | Old probe |
|---|---|---|
| empties the box and posts nothing | all 4 red: "sent to none", the answer not shown | the same |
| posts the line half a second late | all 4 red | not run |
| takes 3.3 s to send it (the slow runner's fault) | **green, as it should be** | red: "sent to none" |
| never takes the line | an error after 60 s | not run |
| keeps `library` to itself, as it should, and also posts it half a second late | **passes, 3 of 3** | red, 3 of 3 |

## Can a plan now pass that should fail? Yes, of one kind, and no plan here is of it
**A plan that expects `sent: none`.** The probe asks once, as the box empties, what the page has posted. A page that posts the line afterwards is written down as having sent nothing, and such a plan passes. The old probe watched 1.5 s and caught it. None of the twelve plans says `sent: none` or types a line the page keeps, so nothing is lost today.

A plan that expects the line to be sent, or its answer shown, cannot pass wrongly by this change: a dropped or late line is red.

## EDGES (hold nothing)
- The above: for a `sent: none` step, look at `window.__sent` again once the socket is quiet; one line, before such a plan is written.
- A page that takes up to 60 s to take a line now passes. That is meant, but the probe is no longer any check that the page is quick.
- A page that never takes a line stops its plan with Playwright's own error and not in the probe's words of which line.
- Lines marked `setup` with no expectation are judged by neither probe, as before (17 in the twelve plans).

**Not checked:** GitHub's Windows, where the fault was seen; four plans at once on a machine without a graphics card; the whole suite.

Probes: `reader/probes/p48/`.
