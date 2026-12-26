# Shard 4 of 6: DID NOT FINISH

- Commit: 96493a7bd5285a13c3ea2e874e050b3cbbede066
- Shard: 4/6
- Exit code: none. The log has no `exit` line.
- Summary line of pytest: none.
- Lines beginning FAILED or ERROR: none in the log (the run stopped before pytest wrote its short summary).
- Lines beginning SKIPPED: 0 (same reason).
- JUnit file: not written.
- nproc: 4
- Python: 3.11.18, in a virtual environment outside the repository (the machine's `python3` is 3.13.18).

## What was seen
- `shardout/` was created 2026-12-26 10:59:34 UTC and the run was started then.
- The last write to `shard-4.log` was 11:49:24 UTC. Its last progress line is partial, after the line marked 54%.
- The session then reported that the container had been restarted; `uptime -s` gives 11:49:33 UTC. No pytest process was running afterwards.
- The progress lines in the log show `.` and `x` characters only, no `F` and no `E`.
- pytest was not started a second time.
