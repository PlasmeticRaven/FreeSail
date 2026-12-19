# The nightly whole runs on the trunk

Kept by the lead from 18 December 2026, when the owner's word changed what gates a merge (`docs/gates/README.md`, "What gates a merge, a night and a gate"). One row a night: the trunk's commit, the run, and every failure. The column that matters is the fourth: **a failure the fast tier did not catch**, that is, a real fault that reached the trunk because the whole suite no longer runs before a merge. The count of those goes to the owner after two weeks (about 1 January 2027), and is the evidence for or against the change. A known load-sensitive test (one that fails by the machine's clock and is carried as a fault of its own) is listed in the fifth column and is not such a failure.

| Night (UTC) | The trunk at | Run | Failures the fast tier did not catch | Known load-sensitive failures | Placed with, and mended at |
|---|---|---|---|---|---|
| 19 December | 6a78f36e (package 138's two hashes in) | whole suite 286, started by hand at 00:04 UTC, Linux (the trunk's shape: the slow shards run both tiers); the Windows fast tier is the trunk's own check 2213 on the same commit | *running; written when it ends* | | |
