"""Package 128, step 2, as merged at fc86e33a: the record, row 128, the carried list for step 3.

Run from the repository's root: python3 -I record_step2.py
"""

import io

MERGE = "fc86e33a"

p = "docs/dev/M7-WorkPackages.md"
s = io.open(p, encoding="utf-8").read()
head = "\n## Package 70: the combat core ("
assert s.count(head) == 1
record = f"""
### Package 128, step 2: the suite dealt into shards by measured time, its groups whole, as merged (2026-12-05)

**Merged at {MERGE} by the hash its builder reported, 070e0e59**, on the trunk as it stood (0e5c8834, the cap on opentelemetry-api its last change): `tests/conftest.py`, `.github/workflows/ci.yml` and `whole-suite.yml`, `pyproject.toml`, `tests/timings.csv` (new), `tools/test_census.py`, eighteen test files, the report `docs/design/Report-Package128-Step2.md` and its tables under `docs/dev/census/step2/`. **Nothing under `freesail/`, `data/` or `client/`.** In the eighteen test files sixty-one lines are removed and none added: fifty-seven `@pytest.mark.slow` decorators, two `import pytest` lines the lint then wanted gone, two blank lines (the lead read each).

**What it changes: how the suite runs, not what it tests** (the census's section G, step 2, as the owner approved it on 30 November).
1. **The shards are dealt after the groups are made, by measured time.** A run under `FREESAIL_SHARD=i/n` takes its share from `tests/timings.csv` (10,834 rows from the cloud's own runs), the dearest first, a group of tests that share a day never in two shards; a test with no row costs a second and is never left out. Before, the filter ran before the groups were made and 81 of 97 groups were split across shards, each rebuilding its day.
2. **Each worker runs its dearest tests first**, so a long test does not start last.
3. **Found inside the work, and mended with the lead's word:** under pytest 9.2 the group's suffix that pytest-xdist puts on a grouped test's id had been lost since 27 October, so no group was whole on a worker in any run since. A guarded mend in the conftest gives back exactly the suffix xdist would have given and does nothing under an older pytest; every run now prints "xdist groups: N whole on one worker, M split; ids given their group's suffix by tests/conftest.py: K". That line found a second fault the same day: xdist ignores a group whose name has "]" after its "@", so two groups of `tests/test_studding.py` were never whole; they are renamed. Every run since reads "0 split".
4. **The slow marks live in one list** (`SLOW_TESTS` in the conftest): fifty-seven decorators moved there from eighteen files; a `@pytest.mark.slow` written in a test file still works. Two new marks, `every_hull` (115 functions, 1,379 tests) and `every_scenario`, given by name.
5. **A test that runs past an hour is ended** (`pytest-timeout`, `--timeout 3600` in the cloud's test jobs); on Windows, where a timed-out test kills its worker and xdist would then wait for ever, the shard ends red at once with the test named.
6. **The push check runs the fast tier in three shards on each of Linux and Windows** (six jobs of half an hour to an hour, where one job took two to three hours); the jobs are named "fast tier, shard N of 3 (ubuntu-latest)" and "(windows-latest)". Lint runs once, on Linux's first shard.
7. **A weekly whole suite on Windows**, Saturdays at 02:41 UTC, on the trunk: the six slow shards and the pace tests. It is turned off by deleting the two `schedule` lines of `whole-suite.yml`.
8. **The process's state is put back between test modules** (two caches the game keeps), so a test's outcome does not hang on which tests ran before it in its worker.

**The proof its builder gave:** both tiers run whole on its own machine before and after, compared test by test (10,764 tests on the first merge of the trunk, every tier and outcome the same, skip reasons with them; 10,755 on the second, all the same but one clock test, below), recomputed from the raw files by a second reader with scripts of its own.

**The gate.** Staged on the trunk as tree fd7a227a, which is the reported hash's own tree: lint clean; the cloud's whole run 220, under the package's own workflow, green on every job, the pace job with it; the push check, six jobs, green on Linux and Windows. The merged tree is the gated tree. **A rule of the lead's was narrowed for this package alone, and it is said here:** a builder runs the fast tier whole on its own machine on the hash it reports; this builder ran both tiers whole twice on earlier hashes, and for the reported hash, the trunk having moved under each six-and-a-half-hour run, the six-job push check on both systems stood for the third. The package's subject is that very machinery.

**The reader, verdict PASS**, by collections and runs of the reader's own, not the builder's tool. **No test lost, gained or moved between the tiers:** 10,161 in the fast tier on trunk and on the staged tree, 10,912 in the whole suite, 751 slow, 16 pace, not one id on one side only; each of the fifty-seven moved marks traced to its test and found slow on both. **The shards are a partition and the groups whole** for two, three, six and twelve shards in both tiers, and for the release workflow's six, which the package did not edit; the builder's own check agrees. **The deal degrades safely:** with half the table's rows gone, with the table gone, with new and renamed tests, every test still in exactly one shard. **The same outcomes:** 1,848 tests chosen where the change could bite (every file with a group, files that lost a mark, the tests that touch the state now put back, and a random sample), run on both trees: one difference, the clock test of truth 7-284, which passes five times of five alone on both. **The workflows read as text:** every fast test run once on each system, lint kept, nothing that makes a red job read green, a scheduled run and a dispatched one unable to cancel each other. **The committed tables:** no address, key or token; the junit files' ids with a key's shape are masked.

**Found, for the suite's third step (none holds this one):** a split group is printed and does not fail the run; nothing is printed when the table is missing or stale, the only cost being uneven shards; sixty-two tests have no row yet; the table is made from Linux runs only (Windows spells a path's parameters otherwise); `EVERY_HULL_TESTS` is a list by name and truth 7-190 is not on it; four entries of `SLOW_TESTS` match no test, all four the trunk's already; truth 7-284 is a seventh test that compares clock times and failed once under four workers; the conftest now imports the game when it loads, so a broken import fails a run before any test is collected; a worker that crashes does not report its groups; ids under xdist carry "@group", to be dropped when a test is run alone by its printed id; `pytest-timeout` could not be run by the reader, whose machine did not have it, and its Windows half rests on the builder's showing and the reader's reading of xdist's source and a simulated crash.

**For builders with work in flight:** `pip install -e ".[dev]"` now brings `pytest-xdist>=3.8` and `pytest-timeout`; new slow tests go in `SLOW_TESTS`; a new test over every hull needs its name in `EVERY_HULL_TESTS`; a new test is dealt as one second until the table is refreshed by `tools/test_census.py timings`.
"""
s = s.replace(head, record + head)

old = "step 3 is launched when step 2 has joined, since both touch the suite's own files |"
assert s.count(old) == 1
s = s.replace(
    old,
    f"**STEP 2 MERGED 2026-12-05 at {MERGE}** by 070e0e59 (the cloud's run 220 green on every job, its own six-job push check green on both systems; a fresh reader's PASS: by its own collection no test lost, gained or moved between the tiers, the shards a partition, the groups whole): the record is \"Package 128, step 2: the suite dealt into shards by measured time\"; step 3 is written and launched next, on the Fable tier as the owner approved, the owner told of the usage flag first |",
)
io.open(p, "w", encoding="utf-8").write(s)

p = "docs/dev/CarriedForward-M7.md"
s = io.open(p, encoding="utf-8").read()
a = "\n\n## 6. Package 90, the ships, in hand across the gate"
assert s.count(a) == 1
line = (
    f"\n- **Package 128's third step, the list as it stands on 5 December** (step 2 merged at {MERGE}): the census's section G, step 3, as approved (the fast tier kept whole; the flaky and unbounded tests mended; a test for each of the seventeen gaps; the unsourced bands and the digest pins; two open searches as bounded readings), and with it what has been found since: seven tests that compare clock times (the four of the census; `tests/test_replay.py`'s fingerprint timing; `tests/test_mcp_server.py`'s continued stand-by; truth 7-284); the take-up test that would pass for a hull aground (fault 49); the gale trials pinned over several seeds, with package 133's table of twenty-seven as their ground (fault 56); a split group to fail the run; the gate's passage counts to take rigging parted and a sail lost by flogging; `EVERY_HULL_TESTS` and truth 7-190; a guard that no test file carries a slow mark; a word printed when the timing table is missing or stale."
)
s = s.replace(a, line + a)
io.open(p, "w", encoding="utf-8").write(s)
print("written")
