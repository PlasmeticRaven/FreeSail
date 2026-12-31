# VERDICT-44: 465097482 (`claude/pkg-148-outside-door`), the second read of a mended test

**PASS on 465097482. No must.** Read 31 December 2026, on Python 3.11.18, Linux. Stand-in sessions only; no real client started.

1. **The diff is the waiting and nothing else (READ).** Nine lines in, five out, in one test. No assertion, case, skip or expected-failure mark changed. `first.proc.wait` went out, which would itself have failed had the process not ended; that is still caught (fault 7 below). The helper `Ended` also shortens the harbour's grace for a session to end (`SEAT_DOOR_GRACE_S`) to 0.2 s and names the same model for the player's own door; neither touches what is asserted. The four cases take about 9 s, against 88 s before. The commit also adds section 78 to `docs/design/Report-Package148.md`.

2. **Twenty runs of the four cases as they stand: 20 of 20, 80 cases passed (TRIED).** With two seconds slept in `_stop_seat_door` before the release: the trunk's test red in all four, at its last assertion but one, the director told; the mended green in all four.

3. **Faults in the game's code, one at a time, in a scratch copy (TRIED).** How many of the mended test's four cases went red:

| Fault | Red |
|---|---|
| 1. `NO_YES_WORDS` not told | 4 |
| 2. the record not read at the start, so seat 2's session is started for that model | 4 |
| 3. the record not written | 4 |
| 4. a no and a leaving closed unheard | 4 |
| 5. the leaving alone unheard; the no alone unheard | 3; 1, the cases they concern |
| 6. the launch never given up at the desk | 4 |
| 7. the session's process never ended by the stop | 4 |
| 8. the old session never handed to its stop | red in the one case run to its end (the token), at the 60 s wait |
| 9. seat 2's start does not wait for the old session | 0; the trunk's test passes it too, so nothing is lost by the mend |

**Not checked:** GitHub's Windows, where the fault was seen; the file's other tests; the whole suite; the door's own code, which is the first reader's.
