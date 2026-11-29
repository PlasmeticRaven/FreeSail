# The census tables (package 128, step 1)

These are the tables behind `docs/design/Report-Package128-Census.md`. Each is plain CSV (or text) with one header line starting `#` that says what it holds and from which commit.

**The tree measured.** In every table it is the trunk at `82053599`. A header that names another commit names the branch's head when the table was written. Those commits differ from `82053599` only in `tools/test_census.py` and these documents, never in `freesail/`, `tests/`, `data/` or `client/`.

`<scratch>` in a header stands for a working folder outside the checkout. Every timed figure is on Python 3.11.18, pytest 9.2.0, with 4 workers on a 4-core container.

Every table but the hand-made ones below was written by `tools/test_census.py`. Its subcommands are named in brackets.

| file | what it holds |
|---|---|
| `inventory.csv` | every test as collected with `--slow`: its file, tier, xdist group, cloud shard, the shard its group would give, skip and expected-failure marks with their reasons, and its parameters (`inventory`; `--verify-shards` checked each shard against pytest's own collection) |
| `inventory-ids-by-pytest-version.csv` | the 24 test ids spelt differently by pytest 9.2.0 and 9.1.1 (hand-made from two inventories) |
| `counts-by-file.csv`, `counts-by-shard.csv` | tests by file, by shard and by tier (`inventory`) |
| `times-fast.csv` and `-by-file`, `-by-group`, `-by-shard` | the fast tier whole, timed per test: setup, call, teardown (`times`) |
| `times-slow.csv` and roll-ups | the whole suite as the cloud's six shards, `--slow -m "not pace"`, timed per test (`times`) |
| `shard-model.csv` | each shard's expected wall under several keys and counts of shards, modelled from those times (`shards`) |
| `cloud-jobs.csv` | the jobs of 44 runs of the workflow "whole suite" (149 to 197): wall and queueing (`cloud`) |
| `cloud-slowest.csv` | the slowest tests each shard's log printed, for 12 runs (`cloud --logs`) |
| `cloud-same-tree-verdicts.csv` | commits run more than once with a failure and a success (`cloud`). It compares runs, not re-run attempts of one run (see the report, C) |
| `scan.csv` | the reading scan: no assertion, waits with no bound, wall clocks, sleeps, ports (`scan`) |
| `dup-fast.csv` | tests that call another file's test, with both sides' seconds (hand-made from the syntax tree and `times-fast.csv`) |
| `repeat-prime.csv` | the 12 prime clock candidates, each run alone 20 times idle and 10 beside four busy cores (`repeat`) |
| `repeat-rest-a.csv`, `repeat-rest-b.csv` | the other 56 candidates, 6 idle and 4 loaded (`repeat`) |
| `repeat-7284.csv` | truth 7-284 under four conditions (a script around the readers' plugin) |
| `order-alone.csv` | each test file alone, `-n 4` (`order --mode alone`) |
| `order-reversed-*.csv` | the fast tier with its files in reversed order, in three parts plus one file, with coverage switched on (`order --mode reversed --part`) |
| `mutants.csv` | the 100 changed copies of the game, drawn with seed 128 before any test was read (`mutants`) |
| `trial-pass1.csv`, `trial-pass2.csv` | the trial's two passes (`trial`; pass 2 with `--cover`) |
| `readers/` | the readers' notes for C and D, E (by reading, and the trial's survivors) and F |
