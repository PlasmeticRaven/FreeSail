# Package 128, step 1: a census of the test suite

This report counts the tests and times them. It also tries them for luck, for order and for the faults they would miss. It changes nothing. No test, no game file and no workflow was touched. Every figure here comes from a run or a reading that a later step can repeat with `tools/test_census.py`. The tables behind it are in `docs/dev/census/`, and the whole runs' walls and counts are in `runs.csv`.

## What was measured, on what

- **The tree measured.** The trunk at `82053599` ("Package 128, step 1 launched"), checked out on the branch `claude/pkg-128`. My own commits on the branch add only `tools/test_census.py` and these documents. The game, the tests and the data are those of `82053599` throughout. The trunk has moved on since (to `d190376b` and later). It was merged into the branch before the report, and the fast tier was run whole on the merged hash (see the end).
- **The machine.** A cloud container of 4 cores (Intel Xeon, 2.1 GHz), 15 GB of memory, Linux on a Firecracker virtual machine. Every timed figure is on Python 3.11.18 with pytest 9.2.0, in a virtual environment outside the checkout. That is the lead's ruling: the game's own version. The container's own Python is 3.13; it was used only to read and write tables, never to time.
- **How the tiers were run.** Always as the project runs them: `python -m pytest -n 4 -p no:cacheprovider` for the fast tier, with per-test times (`--durations=0` and a junit file). The slow tier was run as the cloud runs it, as six shards one after another (`FREESAIL_SHARD=i/6 … --slow -m "not pace"`), because a tracked task here may last two hours at most.
- **The cloud's figures** were read from GitHub's public pages for the workflows: 44 runs of "whole suite" (runs 149 to 197), the logs of 12 of them, and the runs of "checks" on this branch. No workflow was started, re-run or cancelled.
- **Readers.** Three readers, each a separate agent, read the tests for sections C, D, E and F. They did so by reading only, and their notes are folded in here. A fourth checked this report's counts against the suite before it was sent (see "Who read what").

**Who read what.**
- *Reader C/D* read the tests for the clock, luck and order: the 168 scan rows, truth 7-284's code, and the process-wide state (`readers/C-clock.md`).
- *Reader E* read for tests that cannot fail (`readers/E-reading.md`), and then the trial's 28 survivors and the 12 copies lost under 5 s (`readers/E-survivors.md`).
- *Reader F* read the truths' bands, digests and platform pins (`readers/F-pins.md`), and then the lead's items of 2026-11-29 (`readers/F2-lines-and-hulls.md`).
- *The checking reader* compared this report's counts with the suite, by collecting it itself (10,358 tests with `--slow`, the same ids as the inventory; 9,664 without; shards 1 and 4 by `FREESAIL_SHARD`), and with every table. It found the following, all corrected before this report was sent:
  - three figures wrong: the skip marks' split, the split groups' mean number of shards, and the pytest-version shard moves;
  - one unit wrong (core-hours);
  - two paths or sources missing;
  - several walls and counts with no table behind them, now in `runs.csv`.
  Its notes are kept with the readers' notes.
- *A second checking reader*, after the lead's checker's list of 2026-11-30, checked every changed figure against the tables and the tests of `82053599` (`readers/check-counts-2.md`). It found nine errors, among them the cost of the split groups under-described, the timeout's margin overstated, the shard model's floor not settled, and three sentences left unchanged or reversed. All were corrected before the final run.

None of the readers ran a test or changed a file. I ran every measurement myself.

## The ten things that matter most

1. **The fast tier takes 89 minutes here on 4 workers, and two thirds of that is 673 tests of 5 seconds or more.** They are over the tier's own threshold. Moving them to the slow tier would bring it to about 30 minutes, but would lose 12 of the 72 breakages the fast tier catches. A line at 60 s would lose about 3, and sharding the tier would lose none (B, E; G step 3, line 1).
2. **No shard takes two hours. The run does, by queueing.** In 44 cloud runs the longest shard took 105 minutes, while a run's wall reached 177, with shards waiting up to 83 minutes for a machine (B).
3. **Sharding by measured time, with each module-scoped world kept whole, would level the six shards at about 35 minutes each by the model, or somewhat more,** against 35 to 59 minutes measured here today. That holds only if each shard runs its dearest tests first, which is not yet shown to be possible under xdist; without it the model gives 51 minutes. The key today is a test's name, which splits 81 of 97 shared worlds and builds them again: 1.2 core-hours a run (A, B; G step 2, lines 1 and 2).
4. **Of 100 deliberate breakages of the game, the fast tier caught 72, each kill confirmed by a second run.** 9 more change nothing, so 72 of the 91 that can change anything were caught (79%). Of the 17 real gaps, 8 are ones a player would see and 9 are gaps of the tests alone; 2 more are unsure. Two of the gaps are caught only by slow tests, confirmed by a run. The first report's 74 counted three false kills by the timing truth 7-284 (E).
5. **26 test loops can run for ever** if what they wait for never comes, and 9 socket reads wait with no timeout. Under four workers one such loop hangs the run until the cloud's six-hour limit, instead of failing (E; G step 2, line 9).
6. **Two tests fail by a fifth of a second of real time:**
   - an MCP test fails 10 runs in 20 alone;
   - another fails 7 in 10 on a busy machine.

   Both expect a wait of 0.3 s to read as "0 seconds" (C).
7. **Truth 7-284 fails 1 run in 50 idle, 3 in 50 loaded, 5 in 20 beside a busy thread,** by timing two windows one after the other, each the best of five runs of about 12 ms. It is not luck in the game. It is the measurement (C).
8. **16 tests run in no cloud job,** because no shard installs a browser: the harbour's in-browser tests, truth 7-448, `test_pictures.py`. **The slow tier has not run on Windows since 2026-10-23** (and then only by hand, through "checks"), so package 69's five Windows pins are five weeks stale (A, F).
9. **One hidden order-and-clock dependence was found:** `test_pictures.py`'s two tests share a game whose clock runs in real seconds. Run the other way round, the first fails 3 tries in 4. Each of the 198 files alone, and the tier reversed, found nothing else (D).
10. **67 of 252 measurable bands in the truths are wide** (more than half their centre). 4 of those read have neither a source nor a measure. Truths 77 and 78 still pin digests against decision 26. Truth 7-778, found red by this census on the newer Linux and on Windows, is since mended on the trunk at `738eb939` (F).

## A. The inventory

**Counts.** 10,358 tests in 198 files (`docs/dev/census/inventory.csv`, one row per test):

| tier | tests | what it is |
|---|---|---|
| fast | 9,663 | the fast tier, run by `pytest` with no flag (which also collects one browser plan: 9,664) |
| slow | 667 | added by `--slow`: the module-scoped days and passages (`DAY_FIXTURES`) and the named `SLOW_TESTS` |
| pace | 15 | ticks a second against a floor: the cloud's "informative" pace job |
| browser | 13 | the browser plans of `tests/test_browser_probe.py`: the cloud's browser job |

One browser plan is in the fast tier. So the fast tier's own footer says "694 slow left out" (667 + 15 + 12).

97 xdist groups (a module-scoped world and the tests that share it) hold 909 tests. The counts by file and by shard are in `counts-by-file.csv` and `counts-by-shard.csv`.

**Shards.** Today's key is `crc32(node id) % 6`, which gives:

| shard | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| tests | 1,750 | 1,757 | 1,769 | 1,680 | 1,690 | 1,712 |

Each shard was collected by pytest itself with `FREESAIL_SHARD` set. Every test fell where the table says, and none fell in no shard (`inventory --verify-shards`).

**Two faults of the shard key:**
- *Groups are split.* The shard filter in `tests/conftest.py` runs before the groups are made, so the key is the test's id and never its group. 81 of the 97 groups are split across shards, over 3.7 shards each on average. Each piece builds the group's world again. The extra builds cost about 1.2 to 1.6 core-hours per whole-suite run, by how they are counted: 4,166 s if each extra piece is charged its own largest measured setup; 4,745 s if all of each piece's measured setups are summed (the lead's checker); 5,837 s if each extra piece is charged the group's dearest build. The dearest case is `gate_5c_cruise`, a world of 666 seconds built in 5 shards.
- *A test's shard moves with pytest's version.* On Python 3.13 with pytest 9.1.1 the same 10,358 tests were collected (a second inventory, not published: only its differences are, in `inventory-ids-by-pytest-version.csv`). 24 of them, those whose parameters are long strings, were spelt differently, and 13 of those fall in another shard.

**Skips and expected failures.**
- 1,360 tests carry a skip mark. 1,357 skip when Node is not installed (two of them carry the mark twice), and 3 when the machine is Windows ("the trial's launcher is bash").
- 12 carry a strict expected failure (`xfail(strict=True)`). Every reason is written, all twelve still fail as expected, and none now passes. Each is an owner's ruling or a lead's note on a truth not yet met: truths 3, 11, 18, 24, 26, 28 and 31, truth 7b-100 (old), the frigate backing and filling, the schooner's two studding sails, and an empty reply at an urgent event.
- *Here*, only 8 tests skip by themselves. They are the hull tests that read the git history, and this container's clone is shallow.

**Where each machine-bound test runs:**

| test | here | cloud "whole suite" (ubuntu-24.04) | cloud "checks" (ubuntu-latest, windows-latest) | the release |
|---|---|---|---|---|
| Node tests (1,357) | run | run | run on both | run |
| bash launcher (3) | run | run | skipped on Windows | run |
| git history (8) | skipped (shallow clone) | skipped (shallow) | skipped (shallow) | skipped (shallow) |
| the harbour's 13 in-browser tests, truth 7-448, `test_pictures.py`'s 2 (16 in all) | run (Chromium here) | **skipped**: the shard jobs install no browser | skipped | skipped |
| the 12 browser plans | run | the browser job only (they skip in the shards) | not run | skipped (no browser) |
| pace tier | run (2 of 15 fail the floor here) | the pace job, informative | not run | not run |
| slow tier on Windows | not run | never: none of its 210 runs to date had a Windows job (every run's jobs read) | on a push, the fast tier only. By hand (`slow`), the whole suite: 6 times, all in October; 3 ran to the end, all failing, the last on 2026-10-23 (run 228, package 69's) | Linux only (`release.yml`) |

The cloud skips about 36 tests a run against the 8 skipped here. The logs print only the count, but the difference is accounted for. A run here with the browser hidden (`PLAYWRIGHT_BROWSERS_PATH` pointed at nothing) skipped exactly 28 tests by name, all for "no browser for Playwright": the 16 tests above and the 12 browser plans. 8 + 16 + 12 = 36. Section G proposes printing the names in the cloud (`-rs`).

**Tests that run nowhere.** **16 tests run on no machine of ours but a builder's container:** the harbour's 13 in-browser tests (12 fast, 1 slow), truth 7-448, and `test_pictures.py`'s two. Every cloud job but the browser job lacks a browser, and the browser job runs only the plans. The fast ones pass here. On Windows the slow tier has run only by hand, through "checks", 6 times, the last on 2026-10-23 (run 228): not since, so not package 69's five pins as they now stand, nor any day or passage added after. The last 100 "checks" runs held no manual slow dispatch, and none of the 198 whole-suite runs set `windows`.

## B. The time

**The fast tier, whole, here:**
- exit 0: 9,655 passed, 8 skipped, 1 expected failure;
- **88 min 57 s** of wall time on 4 workers;
- 5.86 hours of test time (`times-fast.csv`, with roll-ups by file, by group and by shard).

That is within the 65 to 100 minutes builders report. The cloud's "checks" jobs on this branch ran the same tier in 2 h 8 min (Windows) and 2 h 51 min (ubuntu-latest).

What the fast tier's wall is made of:
- **A few long tests.** 673 tests of 5 s or more make 66% of the tier's time; 140 of 20 s or more make 43%; 35 of 60 s or more make 27%.
- **The dearest single tests:**
  - truth 7-623, recruits numbered (663 s);
  - truth 69 (498 s);
  - `test_health`'s water (300 s);
  - truth 7-178 (298 s).

  One test of 663 s on one worker is 11 minutes of the wall by itself.
- **The dearest files:**
  - `test_known_truths.py`: 622 fast tests, 6,542 s;
  - `test_primer.py`: 1,108 tests, 1,514 s;
  - `test_view_geometry.py`: 1,277 tests, 1,134 s;
  - `test_health.py`: 12 tests, 639 s;
  - `test_ports.py`: 50 tests, 504 s.

  The forty dearest tests and files are the top rows of `times-fast.csv` and `times-fast-by-file.csv`.
- **Repeated work.** 109 tests call other files' tests by name (most are truths that restate a test). In 68 of them both sides are in the fast tier, so the same work runs twice, about 1,000 to 1,150 s of test time (`dup-fast.csv`).

What would shorten it without dropping a test:
1. Move to the slow tier the fast tests over the tier's own threshold. `SLOW_THRESHOLD_S` is 5 s, and 673 tests are over it, for 66% of the time. Or keep them and shard the fast tier as the slow one is.
2. Let the 68 delegating truths stop re-running fast tests that run anyway. Call the shared check, not the test.
3. Start the dearest tests first (see the model below). A 663 s test started last makes the tail of the run.

**The slow tier, whole, here** (as the six cloud shards, each `-n 4`, each a whole-suite shard as the cloud runs it; all passed):

| shard | tests | wall here | test time | the cloud's median wall (44 runs) | the cloud's maximum |
|---|---|---|---|---|---|
| 0 | 1,748 | 38.5 min | 2.53 h | 40 min | 71 |
| 1 | 1,755 | 55.6 min | 3.25 h | 65 min | 105 |
| 2 | 1,766 | 59.3 min | 3.09 h | 63 min | 97 |
| 3 | 1,678 | 38.5 min | 2.45 h | 44 min | 68 |
| 4 | 1,689 | 34.6 min | 2.27 h | 38 min | 61 |
| 5 | 1,707 | 34.6 min | 2.27 h | 37 min | 68 |

15.85 hours of test time in all (`times-slow.csv` and its roll-ups). The cloud's runners are about 1.1 times slower than this container.

The dearest worlds (module-scoped groups; the build is the dearest setup in the group; `times-slow-by-group.csv`):

| group | tests sharing it | build | whole group |
|---|---|---|---|
| `gate_5c_cruise` (truth 77's passage) | 8 | 666 s | 3,756 s, split over 5 shards |
| `range_audit::sampled` | 10 | 49 s | 1,691 s |
| `directed_day` | 4 | 240 s | 1,363 s |
| `gate_5a_day` | 4 | 196 s | 1,030 s |
| `gate_day` | 3 | 196 s | 832 s |
| truth 7-294 (alone) | 1 | | 811 s |
| `frigate_via` | 1 | 674 s | 674 s |

**The question: "why does one shard take over two hours where others take forty minutes?"**
- *No shard took two hours.* In 44 runs no shard reached two hours. The longest was shard 1 at 105 minutes.
- *What did take over two hours was the run.* From the run's start to its last shard's end, the median is 89 minutes, and three runs took over 120 (at most 177). The difference is queueing: a shard waited up to 83 minutes for a runner before it began.
- *Shards 1 and 2 are slow* because the crc32 of the test ids happens to put the longest single tests there. The range audit's full sweep alone takes a median of 1,318 s in the cloud, and truth 7-294 988 s. Some of the split groups' rebuilds land there too.

**What split would level them.** From the measured per-test times, a model of each shard on 4 workers (`shard-model.csv`). A group's build is paid once in each shard that holds any of its tests. Walls are in minutes at this machine's speed, as longest / shortest shard:

| split | longest / shortest shard |
|---|---|
| today: `crc32(node id) % 6` | 56.6 / 33.3 (measured here: 59.3 / 34.6) |
| by group: `crc32(group or id) % 6` | 62.4 / 24.8, worse |
| by file | 89.8 / 13.6, much worse |
| today's split, each shard run dearest first | 45.9 / 33.3 |
| **by measured time, groups whole, dealt dearest first, each shard run dearest first: 6 shards** | **35.2 / 35.2** |
| the same, 4 shards | 52.8 / 52.8 |
| the same, 5 shards | 42.2 / 42.2 |
| the same, 8 shards | 27.3 / 26.4 (a lower bound: see condition 2) |
| the same, 10 or 12 shards | 27.3 at best, as modelled: the dearest single unit as costed, `range_audit::sampled` (1,638 s), sets the floor (but see condition 2) |

So the answer is a key by measured time, not by name, with each group kept whole. Six shards could then end within a minute of one another at about 35 minutes here (about 39 in the cloud), or somewhat more, against today's 37 to 65 median. **That figure holds only under three conditions, none of them shown:**
1. *Each shard must run its dearest units first.* Dealing alone gives 51.4 / 35.2. Whether xdist, under `--dist loadgroup`, starts a shard's units in the order given has not been shown; it hands out work in its own way.
2. *A group is costed as one build, its dearest.* A group whose tests read several module worlds builds each of them. `gate_5c_cruise`'s tests read more than one: its pieces' dearest setups were 666, 532 and 414 s (in shards 5, 3 and 4), and the one shard that held three of its builds (shard 1) had 638, 402 and 245 s. Kept whole, it costs about 332 s of calls and one build of each world, between about 1,620 s (27.0 min) and 1,944 s (32.4 min) by which of those builds are distinct worlds. That is not settled. So the six-shard figure is **35 minutes or more, by an amount not modelled**.
3. *The floor is not settled.* As modelled it is `range_audit::sampled` (1,638 s, 27.3 min); `gate_5c_cruise` kept whole may cost more (up to 32.4 min). The 8-shard figure of 27.3 is a lower bound.

Before the figure is promised, one run of the six shards so split must be made and timed. Beyond eight shards nothing is gained until the dearest world is cheaper. The times would live in a table committed beside the conftest and refreshed now and then, and a new test not yet in the table would go to the shortest shard.

## C. Tests that depend on the clock or on luck

**The candidates.** A scan for wall clocks, sleeps, ports, threads and browsers gave 168 rows (`scan.csv`), and a reader classified them. 15 are the pace tier, by design. That leaves 64 candidates outside it (`repeat-*.csv`):
- 14 assert on wall time;
- the rest wait on a thread, a port, a subprocess or a browser with a timeout;
- one waits on a websocket with no timeout at all (`test_server.py:742`).

**Repeats.** Each candidate was run in a process of its own. The 12 prime candidates (those that assert on wall time, or whose margins a reader measured as thin) ran 20 times idle and 10 times beside four busy cores. The other 52 ran 6 times idle and 4 times loaded. Failures counted:

| test | idle | four cores busy | why |
|---|---|---|---|
| `test_mcp_server.py::test_a_say_that_waits_in_vain_returns_the_sentence_and_never_hangs` (fast) | **10 / 20** | 1 / 10 | the bridge waits 0.3 s, and the words round the real wait to whole seconds. The test wants "0 seconds", so the call must end within 0.5 s: 0.2 s of headroom. When it overruns, the line reads "a second". |
| `test_mcp_server.py::test_a_held_call_sends_progress_until_the_turn_opens` (slow) | 1 / 20 | **7 / 10** | the same rounding: the first progress note, due at about 0.4 s, must read "0 seconds so far" |
| truth 7-284, the blend adds a membership (fast) | 0 / 20 (and 1 / 50) | 1 / 10 (and 3 / 50) | below |
| the other 9 prime candidates | 0 / 20 | 0 / 10 | |
| the other 52 (the doors' threads, the live servers, the harbour's browser tests, the mcp helpers, the subprocess truths 7-600 to 7-613; `repeat-rest-*.csv`) | 0 / 6 each | 0 / 4 each | |

The first of these, failing one run in two idle here, passed in every one of my whole-tier runs: there it runs beside three other workers and the machine's timing differs. Neither failure has been seen in the cloud's 44 runs. Both are timing, not luck: the margin is a fifth of a second of real time.

**Truth 7-284: why it fails now and then.**
- *What it times.* It times the tide's blend at 300 fresh positions, best of five runs, first for the real tide and then for an eleven-gauge one. It asserts the first is under 1.25 times the second. Each side is the best of five runs of about 12 ms, the five taken one after the other, so each side spans about 60 ms.
- *What it ought to give.* The work differs by one scan over about 27 tide blocks. A reader estimates the true ratio at 1.05 to 1.10, which leaves 15 to 20% of headroom. That headroom shrinks with every block a chart package adds.
- *Every recorded failure* has the first window about twice the second, and the second at its steady figure. Something halved the speed for one window and not the other.
- *Trials here:*
  - idle, 1 failure in 50;
  - beside four busy cores, 3 in 50;
  - beside a busy thread in the test's own process that spins 60 ms and rests 60 ms, 0 in 20;
  - beside the same thread spinning without rest, 5 in 20.

  So the reader's guess was wrong: the failure does not need the load to change from one window to the other. A steady thread contending for Python's lock fails it oftener. The likeliest reading is that the eleven-gauge side, run second, is helped by the caches the first side warmed, so the two sides are not slowed alike even under a steady load. This was not proved.
- *What would hold:* time the two sides in turns, interleaved, or give the test the pace mark. Both are for step 2 (see G).

**The cloud.**
- *Whole suite, between runs.* In runs 149 to 197 of "whole suite", no commit failed in one run and then passed in another on the same tree (`cloud-same-tree-verdicts.csv`). That check compared runs, not the re-run attempts of one run.
- *Whole suite, re-run attempts.* The lead pointed to runs 202 and 203 (2026-11-29). There the informative pace job failed on its first attempt and passed on a re-run of the same tree:
  - run 202: four floors under 500 ticks a second, at 374, 431, 420 and 401;
  - run 203: two, at 486 and 451.

  I read both attempts' logs. So the cloud's pace runners vary by up to a quarter between attempts, and the pace tier is luck there as much as here, where 2 of 15 fail.
- *Reported by the lead, not seen here:*
  - truth 7b-130 (the director's door) failed once in a builder's slow tier (`assert None == 3`);
  - the harbour's browser round trip (`…the_four_scenarios_round_trip`, a 60 s wait after a save) failed three times in four on a machine loaded to 12 to 19.

  Here that round trip passed 6 runs of 6 idle and 4 of 4 beside four busy cores, taking 55 to 61 s idle and 71 to 76 s loaded. So it is close to its 60 s wait whenever the machine is busy.
- *Checks.* The "checks" workflow (`ci.yml`) has been red on every run since run 1253 (2026-11-27 22:02, `93cf624c`), on truth 7-778 (see F) on ubuntu-26.04 and windows-2025. Two other failures appear in its last 100 runs: the tartane's bowsprit (run 1367) and the replay fingerprint on Windows (run 1337).

**The game's own clock.** A reader found five places where the game itself reads real time. These are the clock threads of the two drivers, the 600-second unattended stand-down, the pace rule's line after 120 s held, the doors' long poll, and the MCP bridge's words. Any test that starts a driver (the live servers, `test_pictures.py`) ticks by real seconds.

## D. Tests that depend on their order or their neighbours

**Truth 7-800** (`test_downloads.py`) empties every cache the game has read, but not the chart's module dictionaries. A test that runs after it in the same worker can then find stale chart tiles. This is the known fault the lead named; it was found, and has since been mended on the trunk at `8b15d672`. In my runs of `82053599` it was drawn **never**: in the fast tier whole, the six slow shards, the reversed fast tier and each file alone, it failed no other test.

**Each file alone, and the fast tier with its files reversed:**

- **Each of the 198 test files alone** (`-n 4`, its fast tier; `order-alone.csv`): 195 passed and 3 have only slow tests. **None failed alone.** That took 131 minutes in all.
- **The fast tier with its files in reversed order** (`-n 4`): passed whole, in every part, with nothing failing.
  - *How it was run.* It ran in three parts (files `test_yard_level` to `test_map_view`, `test_lying_to` to `test_door_follows`, and `test_director_limits` to `test_aboard_another`), plus `test_magazine.py`, which a split left out. Each part had to stay under two hours. A first try at the second half in one piece stopped at its 6,900 s bound and was not counted.
  - *A caveat.* Coverage was switched on in these runs, to give the trial its map of lines. That slows each test (the parts took 95, 99 and 42 minutes against 89 for the whole tier plain), so this run says nothing about timing, only about order.
- **What fails only in company or only alone: nothing**, in these whole runs. One pair run by hand fails in the other order (below). The order faults known this week, the console's output (mended at `23b5f06`) and 7-800 (mended at `8b15d672` on the trunk), were not drawn.

**Suspect pairs, both orders, one process:**

Each pair was run in one process, without workers, first in one order and then in the other:

| pair | first order | reversed |
|---|---|---|
| truth 7-806 (`test_downloads.py`) and the console's seat hook (`test_seat_hook.py`): this week's case, mended at `23b5f06` | passed | passed |
| `test_knowledge.py`: the officer's call, then the boat's report at the quay (the `STATION_ACTORS` suspect) | passed | passed |
| truth 7-800, then all of `test_chart.py` (the chart caches) | passed | passed |
| `test_pictures.py`'s two tests, which share one live game whose clock runs in real seconds | passed | **failed 3 tries of 4** |

The last is a real dependence, of order and clock together:
- *What fails.* The door's test, run second, finds the chart "put back at Forenoon watch (08:12)" where it expects 08:11. The first test's real seconds have moved the shared game's clock past the minute.
- *Why it never shows in the suite.* In the file's own order the door's test runs first, and under `--dist loadgroup` the two stay together. A reordering, a split of the file, or a slow first test would show it.

No dependence was found for the other suspects. Each passes either way, though `STATION_ACTORS` still decides words and routes by the process's history; the assertions read do not catch the difference.

**Other "start clean" steps that miss a cache.** The lead asked for these. Process-wide state that the game grows and no test empties:
- `core/events.py:170` `STATION_ACTORS` grows with every station ever built in the process and never shrinks. It decides:
  - whether an order from "the <station>" is journaled as a station's act;
  - which refusal words a need gives;
  - whether a routine line is kept.

  So a test that submits as a station it never built behaves by what earlier tests built. The reader's suspect pair is `test_knowledge.py`'s boat report against its officer's call.
- `world/reports.py:641` `_STATE_CACHE_BY_ID` is keyed by `id()`, so a freed world's id reused by a new one inherits its state. It is reached only by a world that takes no weak reference, and no test does so today.
- `agents/consent.py:162` `RECORDS_DIR` and `world/places.py:694` `PAPERS_PATH` are defaults fixed when the module is first read. This is the same shape as the console's `out=sys.stdout` of this week (mended at `23b5f06`). No test patches the first today; the one that patches the second reads past the default.
- `_forget_what_the_game_has_read` in `test_downloads.py` empties 37 `functools` caches. It does not reach module dictionaries filled by hand, which is the 7-800 case.

## E. Tests that would pass with the game broken

### By reading

The reading covered all of `tests/`, by syntax-tree scripts and by eye (the scripts are kept with the scan).

**Tests with no assertion: 109 candidates.**
- 107 are truths that call another file's test, which does assert.
- 2 assert nothing that matters. Both are in `test_studding.py`, at lines 252 and 350: they check only that an order does not raise, and throw away its answer. An order silently ignored would pass both.

**Assertions that cannot fail:**
- `test_longitude.py:587`. It ends `… == … or True`.
- `test_captain_trials.py:296`. `assert len(w.log.digest()) >= 16`: a digest is always that long (found by reader F, `readers/F-pins.md`).

**A failure swallowed:**
- `test_chart.py:2785`. A port's track word that will not parse is dropped (`except ValueError: continue`), so a misspelt mark removes its legs from the check unseen.
- On a machine without symbolic links, truth 7-613 (`test_known_truths.py:21951`) skips its link assertions with no skip and no note.

**Assertions reached only inside a loop or an `if`.**
- *The count.* 3,736 assertions sit only under a `for` or an `if`. For 1,204 of them no earlier assertion checks that the loop has anything to go over. 76 tests have every assertion so placed.
- *The worst of them.* About 20 of those 76 loop over the game's own output, so a game that produced nothing would pass them:
  - `test_gale.py:129`, the evolutions a brace starts;
  - `test_view_action.py:168`, the guns served over the rail (and truth 7-437, which calls it);
  - many of `test_view_geometry.py`'s sweeps of the viewer's output;
  - the grammar book's registries;
  - `test_tide.py:1218`'s grid;
  - truth 7-607's saves folder.

  The list with lines is in `docs/dev/census/readers/E-reading.md`.

**Loops that wait for a state with no bound.**
- *How many.* **26 can truly run for ever** if the awaited thing never comes, and 4 more could in a case of low risk.
  - The first scan found 32 `while` loops with no bound in their condition. 23 of them are real; 9 are bounded in their body or walk a finite structure.
  - The reader found 2 more that are sure (`test_known_truths.py:6537`, `test_local_runner.py:1402`) and 4 of low risk (`test_known_truths.py:2035`, `test_strain.py:261` and 308, `test_fight.py:124`). The first report counted these as "4 sure and 3 low"; the reader's own list says 2 and 4.
  - The lead's checker found one the scan missed: `test_server.py:305`, a `while True` that ends only when a websocket message comes.
  - *The scan's limit, and its widening.* The first scan saw only `while <condition>` and passed every `while True` that had a `break`. It now also flags a `while True` whose body reads no deadline, clock or count, and a socket read (`receive_json`, `receive_text`, `receive_bytes`) with no timeout. Rerun on the tests of `82053599` (`scan.csv`), it finds 34 loops: the 32, `test_server.py:305` (one of the 26), and `test_ship_particulars.py:80` (a walk up a ship's masts, finite, not counted) and **9 socket reads that block with no timeout**, all in `test_server.py` and `test_rollup.py`. Each of those 9 waits for ever if the message never comes. Loops built another way (recursion, a helper in the game) are still not seen.
- *Among them:*
  - the seine at `test_known_truths.py:6535`, 6537 and 6540;
  - the guns at truth 7-167;
  - six of `test_driver.py`'s phases;
  - `test_hands.py`'s topsail and jib;
  - `test_strain.py`'s masts;
  - `test_server.py:305` and 742, websocket reads in loops with no timeout.
- *The cost of one.* Under four workers a loop that never ends holds its worker until the cloud's job timeout. The other workers finish, and the run never does.
- *A related case on an unmerged branch:* the casting loop of `test_lateen_whole.py`.

**Digests where the rule is to pin states.**
- *The rule.* Decision 26 (`docs/design/Build-Ships.md:32`) says truths pin states, counts, ticks and bands, never digests.
- *Truths against it.* Two truths pin digest literals: truth 77 (two digests) and truth 78. Each also pins its states beside the digest, truth 77 since package 127.
- *Other tests.* 7 "own constants" tests in the same file pin a passage's digest, its lines and its ticks. 29 truths compare two runs' digests, which is replay equality and not a pinned value.

**Known, from the lead (added as asked):**
- Package 125 moved `HAUL_WAY_FRACTION` from 0.4 to 0.5, and no test changed its verdict.
- `slack_in_stays` set on the frigate is caught only by the loader's guard, by no test of what she does.

### By trial

**The sample.** 100 changed copies of the game were chosen before any test was read. A seeded draw (seed 128) took them from the points the syntax tree offers in the declared modules of each area:

| area | modules | copies |
|---|---|---|
| core | the world, hull, sails, motion, integration, wind, weather, tide | 16 |
| orders | verbs, navigation, grammar, world orders | 14 |
| captains | captains and their brains | 14 |
| crew | crews, health, the bill, hands, stations | 14 |
| combat | guns, hits, shot, morale, gunnery, prizes | 14 |
| readings | the served readings, the server, the lookout | 14 |
| saves | replay, checkpoint names, the random draws, the clock | 14 |

The changes:
- 49 swap a comparison (`<` for `<=`, `==` for `!=`, `in` for `not in`, `is` for `is not`);
- 16 move a number (an integer by one, a decimal by a tenth; 0.0 becomes 0.1);
- 15 swap arithmetic (`+` for `-`, `*` for `/`);
- 15 swap `and` for `or`;
- 5 remove a `not`.

The sample is in `mutants.csv`, with each change's file, line, before and after.

**The method.** Each copy was made in a scratch folder outside the checkout. The folder was checked to be the one the tests import, its file was changed, and the tests were run with `-x` (stop at the first failure) on 4 workers. Then the file was put back. The folder was deleted at the end. Two passes:

1. *Cheap.* The fast-tier tests of the files that import the changed module, less the 3,586 fast tests that took a second or more, with a limit of 900 s each.
2. *Fuller, for every copy that lived the first pass.* Exactly the tests that ran the changed line in a covered run of the whole fast tier (coverage's per-test record), dear ones included, in whatever file they are, with a limit of 900 s each.
3. *Every kill confirmed* (`confirm.csv`, added after the lead's checker found three false kills). The killing test is run alone in the copy twice with the change, and both must fail, and once without it, when it must pass. A kill by a test known to fail by timing or order (truth 7-284, the two connector tests of C, the two picture tests of D) is not counted. The copy goes through pass 2 again with those five tests left out (`trial-pass2b.csv`).
4. *By hand, where the passes could not decide.* The same confirmation, with a test a reader named (`byhand.csv`, `byhand-m075.csv`).

**The result.** Of the 100 copies:
- **72 were caught**, every one confirmed as above.
  - 32 in the cheap pass, all by tests under 1 s;
  - 38 in the fuller pass;
  - M081, by hand: the server's start-up line made to crash. Truth 7-611 starts that server as a separate program, which coverage does not follow, so the fuller pass had marked the line "not reached".
  - M075, by hand: the anchor reading made never to say "aground". Truth 66 (`test_ground.py`, 12.5 s) catches it; the fuller pass ran out of its 900 s first.
- **3 first counted as caught in the cheap pass were not caught there.** M023, M075 and M094 were "caught" only by truth 7-284, the timing truth of C. Run alone against each change it passes every time. Run again with it left out, M023 and M094 lived and M075 was settled by hand (above). The first report's "74 caught" was wrong by these three; the lead's checker found them.
- **28 were not caught.** A reader read all 28 (`readers/E-survivors.md`):
  - **9 cannot change what the game does.** For example, a guard its only caller already excludes, a tide height computed and never read, or a default every shipped captain file overrides.
  - **17 are real gaps** in the fast tier. Two of them are caught by a slow test, confirmed by a run (`byhand.csv`): M009 by `test_staying.py`'s seas-period test, and M054 by `test_orders_places.py`'s change of the watch. The other 15 are caught by no test the trial ran.
    - **8 that a player would see in play:**
      - powder of about 199.6 lb reported as "1 barrel below" where it is 2 (M066);
      - a reef order's clash quoting "'1'" for "'1 reef'" (M018);
      - a man collapsed from thirst still "fit" in his crew's record, and an existing wound overwritten as "sick" (M052);
      - a garbled refusal when a model is refused an enemy captain's seat while the player's person is in a boat or ashore (M071);
      - closed browser pages never forgotten, so a model's picture request waits out its timeout instead of being told no page is open (M078);
      - "Mr Pascoe, you have the deck" given to the first lieutenant (M054, slow tier only);
      - the fishing smack's hold reading dropping the catch exactly when there is one (M076);
      - "brace the fore yards up a point", with the yards exactly square on the larboard tack, bracing them the wrong way (M023).
    - **9 that are gaps of the tests alone**, which a player would hardly ever meet (the reader's words in brackets):
      - a far prize sentenced one game minute late (M072: "no player would notice");
      - a ship he dealt with let go one tick early (M057: "in practice nothing");
      - a picture of exactly 1,500,000 bytes refused (M080: "almost never");
      - sails going aback a quarter-second late (M009: "almost nothing directly"; slow tier only);
      - a director's high of exactly 12 hPa no longer doubted (M029);
      - a studding sail stalled by up to a tenth keeping its full lift, up to about 10% too much pull (M007);
      - the tide's nodal correction moved, so tides 1 to 4 minutes off in the shipped years, and badly wrong only in a scenario dated near 1811 (M012, borderline);
      - a boat's manifest saying she stows 0.1 t instead of no cargo room (M001);
      - a seated model's first exchange lost from a save made at tick 0 (M094).
  - **2 are unsure**, each likely caught by a slow-tier trial and by nothing in the fast tier:
    - a pilot's course taken back by the captain's hourly line (M035);
    - the captain's "land on the bow" sector shrunk from 45 degrees to 0.36 (M036).

So **72 of the 100 were caught: 72 of the 91 that can change anything (79%)**, with 17 real gaps (8 a player would see) and 2 unsure.

**Would the fast tier still catch them without its dear tests?** (G, step 3, line 1, `trial-under5.csv`.) Each of the 72 was run against only the fast tests under 5 s, with the five flaky tests left out:
- **60 are still caught and 12 are lost.**
  - The 32 of the cheap pass were caught by tests under 1 s, so all are kept.
  - Of the 38 of the fuller pass, 28 are still caught; 5 lived and 5 are run by no test under 5 s.
  - M081 is lost (`trial-under5-m081.csv`). M075 is counted lost by inference, not run: its only catcher found, truth 66, takes 12.5 s, and the fuller pass did not reach it in 900 s.
- **What a player would see in the 12 lost:** all would be seen in play (a reader's reading of the code, `readers/E-survivors.md`, fourth batch):
  - the director's word to the prize court lands on the wrong prize (M030, truth 7-363, 9.8 s);
  - after a wreck is cleared the captain keeps a set sail on his list to set again, and the game errs if one is gone (M043, truth 7-776, 45 s);
  - the game errs when the glass is turned on a far fishing vessel working her gear (M086, truth 7-621, 157 s);
  - a save taken while the player visits another ship fails to load or replays wrongly (M091, 59 s);
  - a save with a model seated on a far ship fails to load (M095, 18 s);
  - after a load every seated station has lost its record of what it said (M093, 31 s);
  - the dead are buried in the middle of an action, and the captain's own order to bury them is refused at quarters (M051, 209 s);
  - a King's captain takes an unknown stranger for a friend without the private signal (M033, 24 s);
  - the player's own person dies unseated and is never told (M048, 300 s);
  - a rules-run merchant in port never makes ready for sea (M042, 26 s);
  - the server crashes at start (M081, 20 s);
  - the anchor reading says "at the bows" with the ship aground (M075, 12.5 s).
- **With a higher line**, judged by the time of each lost copy's first killing test (an inference, not a run):
  - a line at 20 s would keep 4 of the 12 (M030, M095, M081, M075) and lose 8;
  - a line at 60 s would keep 9 and lose 3 (M086, M051, M048, caught by tests of 157 to 300 s).

**What the trial cannot say.**
- It ran the fast tier only, not the slow, except the two copies run by hand against slow tests.
- It is a sample of 100 single changes, not a proof.
- A line that runs only in a separate program shows as "not reached" (M081's case).
- A pass that runs out of its 900 s leaves a copy undecided (M075's case, settled by hand).
- The split of the 17 gaps into "a player would see" and "the tests alone" is a reader's judgement of how often each case comes up, not a measure.

## F. Pins that do not say why they hold

**Where the truths are.** 700 truth functions in 21 files (570 in `test_known_truths.py`).

**Numeric bands.**
- *How many.* 348 banded assertions in 165 truths. 252 of them have a width that can be computed.
- *My measure of "wide":* the band's width against its own centre is over 0.5, so the quantity could move a quarter either way and pass. **67 of the 252 are wide**; the median width is 0.22.
- *The sample read:* the 40 widest and 20 at random.
  - The 40 widest: 17 have a source only, 4 a recorded measure only, 15 both, and **4 neither**.
  - The 20 at random: all 20 have a source or a measure.
- *The four with neither:*
  - truth 7b-127: a relaid line within 0 to 11 minutes of the turn, where the docstring says "at once";
  - truth 7-775: fog strictly between 0 and 1, its whole open range;
  - truth 7-306: Naples' median depth 10 to 30 m (the brief's 15 to 35 m is Mahón's);
  - truth 7-552: the bar of El Araiche 1.5 to 3.5 m, with no figure from the pilot.
- *Wide against what the ship does:*
  - truths 7-133, 7-161 and 7-183 hold the strike within 2,700 to 10,800 s. Package 73 moved it from 3,539 s to 5,399 s, 53%, and they passed without a re-pin;
  - truth 7-162 holds 1 to 60 rounds where she fires 15.

**Digests.** See E. Truths 77 and 78 pin digest literals. So do 7 "own constants" tests, against decision 26's rule.

**Package 69's pins for Windows.** The brief names `docs/dev/M7-WorkPackages.md`, but the record is in `docs/dev/M7b-WorkPackages.md:46`, and the finding in `docs/dev/TuningNotes.md:7633-7671`. There are five:
1. the merchant passage's pilot-aboard ticks;
2. the schooner on an intent alone (its digest and "in port" tick);
3. truths 77, 78 and 79 (a digest and the anchored ticks);
4. the Ushant captain trial, no longer asserted on its digest since package 88;
5. the schooner's octant passage line count.

What is known of them:
- *A month old.* The recorded Linux and Windows values date from October 2026. All five have moved since (the octant passage from 766 lines to 788).
- *Not run on Windows since 2026-10-23.* All five are in the slow tier. Of all 1,501 "checks" runs, the 6 started by hand were read (a push runs the fast tier only): the whole suite has run on Windows only by hand, 6 times, the last on 2026-10-23 (run 228, the run that found them). "Whole suite" has never had a Windows job in its 210 runs.
- *Cause.* Thought to be the system's maths library (Windows' and glibc's `exp`/`atan2` differ in the last place), never found. The same kind of cause moved nine passages when ubuntu-latest went from 24.04 to 26.04, which is why "whole suite" is pinned to ubuntu-24.04.

To settle them, cheapest first:
1. One whole-suite run with `windows: true` (the lead's call: I may not start one).
2. Diff one differing passage's log against Linux at its first diverging event.
3. Then one of three things: round in the game where a decision is taken from a transcendental result, take a deterministic maths path, or give a tolerance on ticks and line counts. A tolerance is a weakening, and the owner's to rule.

**Truth 7-153.**
- *What it pins.* The privateer's evasion of the convoy of six: 1.5 to 3.0 nm at the hour, and taken up within 2.0 nm. She is measured at 1.98 nm, so the margin is 0.02 nm, about 37 m.
- *Not a platform pin.* No Windows value exists. It is a narrow window carried by the lead: it passes only with the schooner placed 0.05 to 0.15 mile nearer than her old place.
- *Its cause is found and not mended:* a promoted privateer's near lookout makes out colours at two miles without the glass.
- *What would settle it.* Either that mend, or pinning the behaviour over a declared spread of placements and seeds rather than one.

**Truth 7-778** (`test_mends_126.py`), as the lead asked.
- *Where it fails.* It fails on the "checks" workflow's machines (ubuntu-26.04, windows-2025) on every run since 2026-11-27. It passes on ubuntu-24.04 and here.
- *What it pins.* It pins on the 24.04 machine's maths: a smack's way under her try in the gale, a band whose edge (2.5 kn) her measured way crosses on the newer library (2.55 to 2.86 kn).
- *Since mended.* Found by this census (an interim note to the lead on 2026-11-29), and mended on the trunk at `738eb939`. The smack's drift is now judged by the median of thirty readings under 2.0 kn and the greatest under 3.5, measured on ubuntu-24.04, ubuntu-26.04 and Windows.
- *What would settle it.* A pin that says which machine it holds for, or a band measured on each.
- *Should `ci.yml`'s Linux job be pinned to ubuntu-24.04 as "whole suite" is?* Yes, while pins are the 24.04 machine's: today the two workflows judge the same tree on two different maths libraries, and only one of them is the reference (TuningNotes.md:7671). The Windows job stays as it is, and its differences are package 69's question.

## G. What I propose

Nothing of this is done. Each line can be said yes or no to alone.

### Step 2 (the harness: no test's verdict changes)

Each line gives the change, why, what it moves, and what it costs packages in flight.

1. **Keep each xdist group whole in one shard.** Make the shard key the test's group when it has one: apply the shard filter after `_group_by_shared_fixtures`, not before.
   - *Why:* 81 groups are split today, and their worlds are built again in each piece, 1.2 core-hours a run.
   - *What it moves:* the shard of every grouped test (909 tests). By itself it makes the walls worse (62.4 / 24.8 min modelled), so it should go with line 2.
   - *Cost to packages in flight:* none to their tests. Their whole-suite runs change shape.
2. **Shard by measured time.** A committed table of per-test seconds, refreshed from the whole-suite logs; groups dealt whole, dearest first, onto the shortest shard; each shard runs its dearest units first. A test not in the table goes to the shortest shard.
   - *Why:* six shards could end together at about 35 min or somewhat more here (about 39 or more in the cloud), against medians of 37 to 65 and maxima to 105 today. That holds only if each shard runs its dearest first (without it, 51.4 / 35.2) and once a group's several worlds are costed; see B. One timed run of the split is wanted before the figure is relied on.
   - *What it moves:* every test's shard, and no verdict.
   - *Cost to packages in flight:* a new table file that later packages may refresh; conflicts in it are mechanical.
3. **Eight shards instead of six** (with line 2).
   - *Why:* 27 min a shard or more, and no gain past eight until the dearest unit is cheaper (`range_audit::sampled` as modelled, or `gate_5c_cruise` kept whole; see B).
   - *What it moves:* shards only.
   - *Cost:* two more runners a run, from the same pool, so more queueing when several branches run at once (the queue is already up to 83 min).
4. **Run the fast tier dearest first** (`-p` a small plugin, or order the items by the same table).
   - *Why:* the long tail is a 663 s test started late.
   - *What it moves:* the order only.
   - *Cost:* none.
5. **Make the shard key independent of pytest's version.** Key on the function's name plus a hash of the parameter set, not on pytest's spelling of the id; or pin pytest in `pyproject.toml`.
   - *Why:* 13 tests change shard between pytest 9.1.1 and 9.2.0.
   - *What it moves:* nothing today.
   - *Cost:* none.
6. **Print the skipped tests' names in the cloud's logs** (`-rs` in `whole-suite.yml` and `ci.yml`).
   - *Why:* the cloud skips about 36 a run against 8 here, and its logs say only how many.
   - *What it moves:* the log only.
   - *Cost:* none.
7. **Install Chromium in the shard jobs**, or move the harbour's in-browser tests and `test_pictures.py` to the browser job.
   - *Why:* 16 tests (the harbour's in-browser tests, truth 7-448, `test_pictures.py`) run in no cloud job, because no shard installs a browser; they pass here.
   - *What it moves:* those tests from "skipped" to run.
   - *Cost:* a minute's install a shard. **Reds are to be expected, not merely possible.** The harbour's round trip took 71 to 76 s on a busy machine against its 60 s wait (C), and `test_pictures.py`'s two tests fail by order (D). So this line and step 3's lines 7 and 16 (the picture tests' shared game, the round trip's margin) should be decided together.
8. **Pin `ci.yml`'s Linux job to ubuntu-24.04**, as `whole-suite.yml` is.
   - *Why:* the pins are the 24.04 machine's. Truth 7-778 was red there on every run from 2026-11-27 until its mend at `738eb939`, because the newer machine's maths library moved a pinned band. The next pin of that kind will do the same.
   - *What it moves:* nothing today. It is a guard for the next one.
   - *Cost:* what is given up is the only early warning on the newer Linux. Today "checks" is the one job that runs on ubuntu-latest (26.04), and it was the 7-778 failure there that showed the maths library moving a pin. Pinned, nothing would run on 26.04 until the pins are moved to it. An informative job on 26.04, not a gate, would keep the warning.
9. **Give every cloud test job a per-test timeout of 3,600 s** (`pytest-timeout`, which counts a test's setup with its call; `--timeout-method=thread` on Windows).
   - *Why 3,600 s.* The greatest single phase measured in the cloud is 1,806 s, the range audit's full sweep. The nearest after it are truth 7-294 (1,532 s), the builds of `gate_5c_cruise` for truths 77 and 72 (1,236 and 1,229 s of setup) and truth 69 (975 s), all from `cloud-slowest.csv`. The greatest whole test measured is truth 72, 1,229 s of setup and 633 s of call, 1,862 s in all (run 191), and pytest-timeout counts both; 3,600 s gives it about 1.9 times its time. A slower runner, or a test that grows, can still pass it, and a hang still ends within the hour, not at six. A figure of 1,800 s, as first written, would have failed the sweep itself.
   - *Why:* 26 test loops can run for ever, and 9 socket reads have no timeout; one that hangs holds its worker until the job's six-hour limit.
   - *What it moves:* a hang becomes a named failure.
   - *Cost:* a new dev dependency.
10. **Keep the durations in the logs**, as now (`--durations=40`), and add a junit file as an artifact of each shard.
    - *Why:* line 2's table is refreshed from it.
    - *What it moves:* nothing.
    - *Cost:* none.
11. **Run the whole suite on Windows once a week** (the `windows` input of `whole-suite.yml`, on a schedule).
    - *Why:* the slow tier has not run on Windows since 2026-10-23, and then only by hand. Package 69's five pins are five weeks stale, and the owner plays on Windows.
    - *What it moves:* nothing on Linux. It will show Windows failures that exist today unseen.
    - *Cost:* six Windows runners a week.
12. **Mark the tests that run over every hull** (an `every_hull` mark added by the conftest's rules, as it adds `slow`), so that a ship's builder can run `pytest --slow -m every_hull` before reporting a hash, and the rule need not be remembered.
    - *Why:* the take-up test (`test_take_up_at_anchor.py:100`, slow) passed three hulls only because they were aground at the one instant it read; a new hull failed it (the lead, 2026-11-29; fault 38).
    - *The other tests.* A reader found about 60 other every-hull tests. Nearly all are static checks of the ship files. Those that sail build a world with no chart, so no tide, and none is at the same risk. Truth 7-627 reads every scenario's anchored flag once at 120 s and wants an `every_scenario` mark.
    - *What it moves:* nothing but a mark.
    - *Cost:* none.
13. **Keep slow marks out of test files, or change the rule.** The conftest says the `slow` mark "is applied here and never in a test file" (`tests/conftest.py:6`). Yet the tests of `82053599` hold **54 `@pytest.mark.slow` marks in 16 files**: 20 in `test_known_truths.py`, 10 in `test_far_action.py`, 4 in `test_court.py`, 3 each in `test_mends_126.py` and `test_prizes.py`, 2 each in `test_captive.py`, `test_prize_scenarios.py` and `test_range_audit.py`, and 1 each in eight more. The stand-in's rule D pin is one of them.
    - *The change:* move them to `SLOW_TESTS` (or `DAY_FIXTURES`), or say in the conftest that a test file may mark itself.
    - *What it moves:* no tier, if moved whole.
    - *Cost:* none.

14. **Start each test with the process-wide state the game grows put back** (an autouse fixture in the conftest that empties `core.events.STATION_ACTORS` back to its import-time set and `reports._STATE_CACHE_BY_ID`), and read `consent.RECORDS_DIR` and `places.PAPERS_PATH` at call time rather than as defaults fixed at import (a game-side change, to be ruled with the game's packages).
    - *Why:* D found these by reading. `STATION_ACTORS` decides words and routes by what earlier tests built; no assertion read catches it today, and the console's `out=sys.stdout` of this week was the same shape.
    - *What it moves:* nothing today, by the pairs run (D). It closes a door to the next order fault.
    - *Cost:* a fixture run before every test (microseconds), and care that a test which needs a station built earlier now builds it.
15. **Shard the fast tier in "checks" as the slow tier is** (three shards on each system, by the same measured key), or run it only where the push touches the game.
    - *Why:* a "checks" job takes 2 h 8 min (Windows) to 2 h 51 min (ubuntu-latest) here measured from its logs, and a later code push to the same branch cancels the running check (`cancel-in-progress`). Merges closer together than that leave no finished check on the trunk (the lead, below).
    - *What it moves:* shards only, no verdict.
    - *Cost:* four more runners a push.

### Step 3 (the tests themselves: verdicts or tiers change)

These change tests, so each moves a verdict, a tier or a name. Each is the owner's to rule.

1. **Make the fast tier shorter, by one of three routes, each with its measured cost.** This is the proposal that most changes what "the fast tier whole" proves at every gate.
   - *Why:* the fast tier is 89 min here and 2 h 8 min to 2 h 51 min in the cloud's "checks".
   - *Route a: move the 673 tests of 5 s or more (`SLOW_THRESHOLD_S`) to the slow tier.* They are 66% of its time, so it falls to about 30 min here. **Cost, measured:** of the 72 changed copies the fast tier catches, the tests under 5 s still catch 60 and **lose 12** (E; `trial-under5.csv`). That is one breakage in six that a push would no longer see, among them the anchor reading never saying "aground", the dead buried in the middle of an action, and the server crashing at start-up.
   - *Route b: a higher line.* At 20 s, 140 tests move (43% of the time; about 51 min left), and by their first catchers 8 of the 12 are still lost. At 60 s, 35 tests move (27%; about 65 min left), and 3 are lost. These two are judged from the killing tests' times, not run.
   - *Route c: keep every test and shard the fast tier* (step 2, line 15). It loses nothing, and costs runners, not coverage.
   - *What it moves:* routes a and b move those tests' tier; route c moves no test.
   - *Cost to packages in flight:* under a or b, a package that relies on a moved test must run `--slow` to see it.
2. **Let the 68 truths that call another fast test stop re-running it.**
   - *Why:* about 1,000 s of the fast tier is the same work done twice.
   - *What it moves:* those truths become a reference to the test, or call a shared check.
   - *Cost:* the truths' numbers stay, and their bodies change.
3. **Give the two mcp_server tests with a 0.2 s margin a margin.** Words for "under a second", or a wait of 0.05 s, or the time read from a fake clock.
   - *Why:* 10 in 20 and 7 in 10 failures here.
   - *Cost:* none to other packages.
4. **Truth 7-284:** time its two tides in turns (interleaved best-of), or give it the pace mark.
   - *Why:* 1 in 50 idle, 3 in 50 loaded, 5 in 20 beside a busy thread.
   - *What it moves:* its tier, if marked.
5. **Truth 7-441, the chart's microsecond bounds and the replay fingerprint's 0.5 s:** the same treatment, or the pace mark.
   - *Why:* they assert on wall time; they passed every repeat here, but the cloud is slower and busier.
6. **Bound the 26 loops that can run for ever, and give the 9 socket reads a timeout** (`for _ in range(N)` with a failure after).
   - *Why:* a game that never brings the awaited state hangs the run instead of failing it.
   - *What it moves:* nothing while the game is right.
7. **Give `test_pictures.py`'s two tests a game each, or a clock held still** (D): the door's test fails 3 tries in 4 when run after the bridge's.
8. **Mend the readings that cannot fail** (`test_longitude.py:587`'s `or True`, `test_captain_trials.py:296`). Make the two studding tests (`test_studding.py:252, 350`) assert the order's answer and its effect, and make `test_chart.py:2785` count the track words it drops.
   - *What it moves:* each may turn red if the game is wrong today.
9. **Add a non-empty check before each loop of assertions over the game's output.** These are the 76 tests whose every assertion is inside such a loop, first the 20 listed in E.
   - *What it moves:* a test that passes on nothing today fails.
10. **For each changed copy that lived in E's trial, add or sharpen the test named for it.**
   - *What:* the 17 gaps of E's trial (8 a player would see first), each with the test the reader names. Among them: the yards braced the wrong way from square (`test_gale.py`), the thirst collapse's record (`test_health.py`), the closed page's removal (the server), the reef clash's words (`test_orders.py:631`), the barrel count of powder near a barrel, the boundaries at 12 hPa and 1,500,000 bytes, and the far prize's minute.
   - *Also:* the fast tier ought to hold one test each for the two gaps the slow tier alone catches (M009, M054).
   - *What it moves:* new tests, and each may find the game wrong today.
11. **Re-pin or source the four bands with neither a source nor a measure** (7b-127, 7-775, 7-306, 7-552), and narrow the strike's band of 7-133/161/183 to what she does.
12. **Truth 7-153:** pin over a spread of placements and seeds rather than one, or wait for the lookout's mend.
13. **Truth 7-778 and package 69's pins:** say for which machine each pin holds, or measure a band on each. Decide after the Windows run of step 2, line 11.
14. **Remove the digest literals from truths 77 and 78** (states are pinned beside them), as decision 26 says.
15. **Give the pins that sit exactly at their line a margin, or a source for the line.** Per the lead and package 126's report, truth 7-779's counts are at a whole-number line on six cell-seeds, and the 74's aback count is "1 against 1". Truth 7-774's fog times are within 120 s of their targets. No per-cell counts are written down, so these are pins with no margin by the record alone, and they were not re-measured here.
16. **Give the harbour's browser round trip a margin** (`test_harbour.py`, `…the_four_scenarios_round_trip`): its wait for `busy === false` after a save is 60 s, and it took 55 to 61 s idle here and 71 to 76 s with four cores busy (C); the lead saw it fail 3 times in 4 under heavy load. A wait drawn from what the page reports, or 180 s.
    - *What it moves:* nothing where it passes; it is one of the reds step 2's line 7 would bring.
17. **Add a non-empty check before the other loops of assertions**, the 1,204 assertions found under a `for` or an `if` with no earlier check that the loop has anything in it, beyond the 76 tests of line 9 where every assertion is so.
    - *Why:* each such assertion passes on nothing. They were counted by a script (E), not read one by one; many will be over a literal the script did not resolve.
    - *What it moves:* each may turn red where the game gives nothing today. Read them first, worst first.
18. **Read for tests that check a rule with the very function that chose it** (a kind E's reading did not look for: the expected value computed by the code under test, so the test passes whatever the rule does). The lead's reader found one new such test on the trunk after this census closed; it is not named here, and the suite at `82053599` was not searched for the kind.
    - *What it moves:* each found becomes a test against a value stated or measured.

## Told by the lead, not measured by this census

These came after the census's tables closed, from the lead (2026-11-30). They are recorded here as told and were not measured here.
- **The pace job's attempts.** The cloud's pace job failed a first attempt and passed a second on runs 202, 203, 205, 208 and 209 of "whole suite", and passed first on runs 206 and 207. (Runs 202 and 203 were read here, see C; the others were not.)
- **The owner's computer.** The fifteen pace tests pass twice over with the machine unloaded (on the trunk at `2af8c7be`), and the four truth-51 floors fail when the machine is in use.
- **The push check is cancelled by the next push.** A code push to a branch cancels that branch's running "checks" (`cancel-in-progress`), and a check takes two to three hours, so merges closer together than that leave no finished check on the trunk. (The two to three hours agree with the 2 h 8 min and 2 h 51 min read here; see step 2, line 15.)
- **Fault 38's new tide truth** (not yet merged) costs about 37 minutes of one worker.
- **A test that checks a rule with the function that chose it** was found by a reader of the lead's on the trunk (step 3, line 18).

## What was not measured, and why

- **The slow tier on Windows, and the release workflow.** Read, not run: the brief forbids starting a workflow, and no Windows machine is here. Package 69's pins are therefore as recorded a month ago.
- **The browser job's plans in the cloud.** Not timed beyond the job's wall (5 minutes median).
- **The fast tier on the cloud's machines per test.** Only the slow shards' logs print durations (the slowest 40 over 20 s). The "checks" logs print none.
- **The repeats of the 52 lesser clock candidates** were 6 idle and 4 loaded, not 20 and 10. The full count would have taken about five hours of this machine. The 12 prime candidates had the full count.
- **The mutant trial** ran against the fast tier only, except two copies run by hand against the slow tests a reader named. The fuller pass left 11 copies undecided at 900 s, and its re-run left M075 so: M009 and M075 were settled by a run of a test a reader named, and the other 10 by reading (2 of them still unsure). The tier at a 20 s or 60 s line, and M075 under 5 s, were judged from the killing tests' times, not run. Lines run only inside a child process escape its coverage map (M081's case).
- **Section D's reversed run** was made with coverage on (see D), so a failure by timing there could not be told apart. None occurred.
- **The pace tier** was run once (2 of 15 under the floor here: the gate's day with the region loaded at 493 ticks a second, and truth 7-159 at 433). It was not repeated: it is informative by design.
- **Figures quoted from the docs and not re-measured**: package 69's Windows values, the band widths' recorded measures (F), and the lead's items of 2026-11-29 (truth 7-779's counts at their lines, 7-774's fog times, the take-up test's aground hulls). The readers confirmed each as recorded; none was re-run.

## The hash reported

The trunk was merged into the branch before the report (`git fetch origin claude/dreamy-darwin-d77nty && git merge --no-edit FETCH_HEAD`; the trunk was then at `75945ff`).

The fast tier was run whole on the merged hash, as the project runs it (`python -m pytest -n 4 -q -p no:cacheprovider`, Python 3.11.18). The hash, its counts and its time cannot be written into a file of that same commit without changing it, so they are given in the report to the lead.

This census's measurements were all made on `82053599`. The trunk's later commits are not measured here; the merge only brings the branch up to date.
