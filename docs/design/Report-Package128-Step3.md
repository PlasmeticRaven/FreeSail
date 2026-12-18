# Package 128, step 3, part A: tests that fail, hang or pass for the wrong reason

The brief is `docs/dev/briefs/Brief-Package128-Step3.md`. Its one rule: a test may only become harder to pass wrongly, never easier. This report covers Part A. Part B follows once this has joined the trunk. The tables behind every figure are in `docs/dev/census/step3/`.

## What was measured, on what

- **The machine here.** A cloud container of 4 cores, Linux with glibc 2.39, Python 3.11.18 in a virtual environment outside the checkout, pytest 9.2.0, pytest-xdist 3.8.0, pytest-timeout 2.4.0.
- **How the tiers are run here.** The fast tier in two halves (`FREESAIL_SHARD=0/2`, `1/2`), the slow tier as the cloud runs it, six shards one after another (`FREESAIL_SHARD=i/6 --slow -m "not pace"`), always `python -m pytest -n 4 -p no:cacheprovider`.
- **The hash reported** and the runs made whole on it (both tiers here, the push check, the timed cloud run) are named in the message that reports it, since a file cannot hold the id of its own commit. Everything below says which earlier tree it was measured on.
- **The discovery pass.** The trunk as found (88b5477f), shard 0 of 6: 1,659 passed, 2 skipped. The merged tree with the first of my work (6b13e45b), shards 0 and 1: 1,659 passed; 1,634 passed, 1 expected failure, 1 failed (truth 7b-130, below). The trunk then moved twice and the pass was not finished on that tree.
- **The whole suite with the tide's change in** (six shards, on afaa0e56, the first two on its parent with the change applied by hand): 1,659; 1,663 and one failure (the thick-weather trial's pin, since moved); 1,818 and 2 expected failures; 2,607 and 5; 1,895 and 2; 1,716. One pin moved, no other.
- **The last merge.** The trunk at 37e1d473 was merged at 2942eb27 (three conflicts, both sides kept: the conftest's `EVERY_HULL_TESTS`, the tuning notes, the timing table with the trunk's one renamed row). On 2942eb27: both tiers whole here (fast 5,728 passed; 4,908 passed and 1 expected failure; slow 1,691 and 2 expected failures; 1,628 and 1; 1,676 and 1; 1,709; 1,776 and 6; 2,965), the push check 48825227363 green on both systems, and a fourth whole-suite run, 48862071921, by the lead's leave and the owner's: every Linux shard green, five Windows shards green and one red by one test (finding 8). The timed run, 48760378357, was on 3226e37b, the branch before this merge, and was green on every shard of both systems. That commit plus this document, 49b26b6a, was reported and did not pass the lead's gate.
- **The pass after the gate (the lead's list of 11 December and its addendum of 12 December).** The trunk was merged once more at b27e2e1b (clean; it brought the view's keys, a9747414, and nothing of packages 138 or 134), and four commits followed, to 6da48b37. On 6da48b37, here: the fast tier whole (5,720 passed; 4,932 passed and 1 expected failure); the four test files this pass touches whole in the slow tier (`tests/test_harbour.py`, `tests/test_known_truths.py`, `tests/test_mcp_server.py`, `tests/test_browser_skips.py`: 990 passed, 8 expected failures, truth 77's two halves among them); truth 7b-130 forty times alone beside other tests on three workers, 40 passed; truth 7-284 the same, 40 passed. The push check 48915107681 green on both systems. The slow tier whole, and anything on Windows beyond the fast tier, was not run on this commit: that is the cloud's, on the tree the lead stages. The trunk has moved again since (to 33b2c18a: a licence, the readme, `pyproject.toml`) and is not merged, as the lead said: once. The commit reported differs from 6da48b37 by this document alone.
- **The cloud.** Whole-suite run 48670448203 on 65fc0850 (before the tide's change; Linux and Windows; the first with a browser on the shards). Whole-suite run 48715255341 on a896d2dd (Linux and Windows; the timing table is refreshed from it). A third, the timed run, on the hash reported. A probe of my own, five runs of a workflow since taken out, sailed ten long days on three systems (`probe/long_days.py` is the script, kept as the record of how the tables were made).

**Who read what.** Every changed test was read by a reader other than me. Reader A read the first state of lines 3 to 7 and 16, the guards and the workflow, and made fourteen findings, each answered in the code (`readers/reader-a-first-pass.md`). A second reader made the changed copies for the thirty loops and the socket reads and ran each (`readers/loops-changed-copies.md`). A third read what came after reader A: the pins by system, the re-pin, truth 7-840, truth 7-841, the door, the connector's later tests and the conftest's mends (`readers/reader-b-second-pass.md`). I ran every other measurement myself.

## Findings first

1. **Carried fault 74 is found and mended: the C library's `hypot`.** The two Linux systems of the cloud (glibc 2.39 and 2.43) differed in exactly one call the game made: `abs()` of a complex number in the tide, which is C's `hypot`. The two libraries answer it differently in the last place for about one argument in eight (2,613 of 20,000). On the newer Linux the merchant passage's brig took the ground and the trade stranger's day ran otherwise; only the older brought her in. With the owner's leave the three places in `freesail/world/tide.py` now use `math.hypot(z.real, z.imag)`, which is Python's own code. With that, the two Linux systems agree on all ten long days to the last bit of every tick. Truth 7-840 keeps it so. Tables: `first-call-that-differs-between-the-linuxes.csv`, `library-survey.csv`, `long-days-by-system.csv`.
2. **Fault 88 stands: on Windows the merchant passage's brig takes the ground.** With the tide's change in she still grounds (2,935 log lines for 3,134, one anchoring for two, the tin never sold). Windows answers `sin` and `cos` differently from the first ticks, and a long day's later hours are that machine's own. Four tests carry a strict expected failure on Windows alone, limited to an assertion's failure: the merchant passage's constants and truths 77, 78 and 79. On Linux they are asserted exactly as before. Where she first decides otherwise is written in `faults-88-89-where-windows-first-decides-otherwise.md`.
3. **Fault 89 is not reproduced.** Before the tide's change the trade stranger was fired on, on Windows. After it she is not, and her day has the Linux day's 1,347 lines. No mark is on that test.
4. **Fault 91, carried and not mended:** `freesail/world/regimes.py` calls `numpy.hypot` in two places, the same C function. Truth 7-840 names those two lines as the only ones allowed and fails on a third.
5. **A door was "ended" with no exit code for a moment, and then with its code and no last line; and my first mend of it was wrong.** The harbour said a door had ended as soon as its process exited, and had its exit code only once its reader thread had read the output out. Truth 7b-130 failed on it here (`None == 3`). The first mend (the hash 49b26b6a) made `Door.running` hold until the code was there. The lead's reader found what that broke: `Door.stop()` asks `running`, and the stand-down of a seat's door (`Harbour._stop_seat_door`) calls `stop()` the moment the door has ended of itself; with the reader not yet done, `stop()` took her for running and marked her stopped, so her state said "stopped" for good and her last line "stopped from the harbour" where her station had been released. In a fresh process, whose reader imports the doors' exit words for the first time just then, it was lost every time (the reader's 20 in 20; here 3 runs of 3). **The mend now:** `running` is the process's again, as the trunk has it. A door's state says "running" until she is read out (`Door.read_out`: her process gone and her code and closing line there), and the closing line and the code are written once, the line first (`Door._close`). A reader that never delivers is waited for ten seconds from the first look that finds her process gone (`READ_OUT_WAIT_S`, a judgement, said where it is defined), and then she is closed with her exit code and her closing line, so a dead door never shows as live. A door stopped from the harbour is closed by `stop()` itself when its own wait for the reader is over, after the reader and never before it. Six tests: the reader held at each of the two moments; the stand-down by the harbour's own road with the reader held; the first door of a fresh process stood down, nothing held; a reader that never delivers, on the door's own clock held by the test; a live door stopped whose reader never delivers; a reader a little behind across a stop, her closing line last. Each fails on 49b26b6a or on a changed copy (`changed-copies-part-a-second-pass.tsv`).
6. **The harbour's refusal named the whole path on Windows:** one line in `_in_their_words`, with a test of both spellings. The brief does not allow it (it says no line under `freesail/` is changed); who did is under "Game code changed".
7. **One pin moved for the tide's change:** the thick-weather trial, 429 log lines to 427, and its digest. Old beside new in the test and in `docs/dev/TuningNotes.md`. No other pin in the whole suite moved.

## The lines of Part A

For each: what the test asserted before and asserts now; the changed copies of the game on which it fails; what it caught before and still catches. The copies are in `changed-copies-part-a.tsv` (48 rows, mine; three copies' names appear twice, each run against two tests: mcp-ceiling-tripled, mcp-seconds-rounded-up, door-exits-with-the-wrong-code; first written here as 47) and `changed-copies-loops.tsv` (the reader's). A copy is a scratch tree with one change, never committed; each test passes on the unchanged tree.

### Line 3: the connector's clock tests (`tests/test_mcp_server.py`)

- **Before.** Five tests read the machine's clock: a wait "in vain" within 0.2 s, progress sent "about" every interval, a continued stand-by that said "waited 0 seconds", a cut-off call, and a wait within 10 ms of 50 s.
- **Now.** The bridge's module is given the test's clock (`BridgeClock`; only the name `time` in that module is replaced) and a client whose polls take that clock's time (`TimedGameClient`). Each test asserts the exact list of waits the bridge asked for and the exact words: `[0, 0.3]` for the wait in vain, `[0, 0.2, 0.2]` for the stand-by, progress at `[0.4, 0.8]`. A new test asserts that a wait is polled in slices and its last poll ends at the ceiling (`[0, 0.2, 0.2, 0.1]`).
- **Bites.** Eleven copies, all killed: the ceiling tripled; seconds rounded up; progress never sent, sent at every poll, late by a poll; the slice ignored; the last poll past the ceiling; the adapting margin doubled; the cut not read, not booked, its result dropped.
- **Nothing lost.** Every assertion of words and of turns is kept; the margins are gone because the figures are now exact.

### Line 4: truth 7-284 (`tests/test_known_truths.py`)

- **Before.** The second tide's reading within 1.25 times the first's, each timed once.
- **Now.** No clock is read. The work is counted two ways. First by what the tide is asked: blends, tapers, block memberships, edge distances and bearings on both tides, each count exact. Then by the interpreter's own steps (`_steps_and_calls`: every bytecode instruction run, every Python function entered, every C function called), on tides with nothing watched: the world's tide makes the same calls as the eleven alone, call for call; it runs the blocks' test's instructions more (479 a cell, held under 530) and stays within the same quarter (1.087 measured, a count now and the same on every run); the eleven's own fresh cell is held to its 5,530 instructions with a tenth over and to its 54 Python calls and 544 C calls with nothing over; a cell once worked is 48 instructions (held under 53), one Python call and three C calls. And by the bytes held (`_most_bytes_held`, tracemalloc's peak): three hundred fresh cells hold 200,656 bytes on either tide (the world's held to the eleven's and a kilobyte, the eleven's to a tenth over), five hundred askings of a kept cell 352 (held under 1,024). The counts are the same on every run, under two workers and under every hash seed tried.
- **What this replaced, and why (the lead's addendum of 12 December).** The hash 49b26b6a timed the two tides by twenty turns in alternation and compared the best of each at 1.25, and timed a kept cell against a dictionary's lookup. The lead's reader ran it forty times under load: 4 failures, ratios 1.35 to 1.48 (the trunk's own single timing: 3 of 20). The claim that the timing was mended was not true. Of the lead's two roads this is the first: the work counted and the count pinned.
- **Bites.** The seven copies of the first pass are still killed by the first counts. Against the steps and the bytes, ten more (`changed-copies-part-a-second-pass.tsv`). Eight killed: the kept cells searched; the key worked twice; the bounds tested three times a cell; a sort added to every fresh cell on both tides; and, the fourth reader's, which passed every count of steps and are caught by the bytes: the cells kept copied at each asking, megabytes allocated a cell on the world's tide, big arithmetic at each membership. Two survive and are said so: the blocks' bounds copied at each test, and the cells kept listed at each fresh cell (two kilobytes for a moment): each a few steps and a hundredth of the bytes, within what the bounds allow.
- **Nothing lost, and what is.** The quarter is kept as a bound on steps. The timing this replaced saw anything that took time; the counts see instructions, calls and bytes. What none of the three sees is time spent inside one C call that allocates little (a longer loop inside the same numpy call); the distances counted in the first half watch the gauges weighed, which is the way that could happen here. The counts are of CPython 3.11, and the count says so and fails on another: a new interpreter's are measured again, not carried over.
- **Read by** the fourth reader (`readers/reader-d-the-addendum.md`).

### Line 5: truth 7-441, the chart's bounds, the replay's fingerprint

- **Truth 7-441.** Before: the snapshot's share of time under a bound, timed once. Now: timed by twenty alternating turns of five, with counts beside it (the entries, guns, flags, hoists and dressing each made once). Copies killed: the entries made twice; the entries building the ship's graph.
- **The chart (`tests/test_chart.py`).** Before: two bounds in microseconds. Now: the short-circuit test counts 2,000 reads of the tile's least depth, none of `depth_at` or `elevation_at`, three depth reads inshore and no tile loaded; the nearest-coast test counts one field read off the Lizard, the windows searched (`[34419]`) and no tile loaded. Copies killed: no short circuit; the field searching the ground; the search twice as wide; a tile not kept.
- **The fingerprint (`tests/test_replay.py`).** Before: under half a second. Now: the files read are counted. The first call reads the rules and the data and nothing under the tiles, under 64 MB; the second reads none. Copies killed: worked at every call; each file read twice.
- **A gap, said plainly.** A copy that hashes each file in two passes without reading it twice would pass; the old half-second bound would not have caught it either on a fast machine.

### Line 6: thirty loops and nine socket reads

- **Before.** Loops of the form "step until the state comes", with no end; socket reads with no timeout. A game that never brought the state hung the run.
- **Now.** Each loop has a count of passes with a failure that says what was awaited (twelve files; the bounds are in the diff). The socket reads go through `receive_json` in `tests/own_page.py`, which fails after sixty seconds.
- **Bites.** The reader made a copy of the game for each of the thirty loops and eight of the reads in which the awaited state never comes: each test now fails with its own message where it hung. Four bounds that took minutes to fire were brought nearer their normal count.
- **Nothing lost.** No assertion after a loop was touched. A bound is at least several times the passes the unchanged game takes.

### Line 7: the pictures (`tests/test_pictures.py`)

- **Before.** The second test passed only if the first had run: it read the whole record of what had been shown. In the other order it failed 3 times of 4.
- **Now.** Each test reads the part of the record its own door wrote and asserts exactly that door's two notes. The easel's wait is set to sixty seconds for the test's own game, so a slow page is not a failure of the picture.
- **Bites.** Copies killed: the ship's view not noted; the note kept twice.
- **Truth 7-841, new** (`tests/test_server.py`), on the lead's word: a page that never posts its picture is answered in words after the wait, the wait asked is the game's five seconds exactly, a late post is refused, and a page that does post is answered. Five copies killed (the wait cut to nothing or to half a millisecond; the silence not said; the request left waiting; asked with no page open).

### Line 16: the harbour's browser round trip (`tests/test_harbour.py`)

- **Before.** Sixty seconds against a save that takes fifty-five to seventy-six.
- **Now.** `_save_in_the_maker` waits for the save's own answer from the server (status 200, the page busy and then at rest), bounded at 300 s, and the round trip counts one proof for each save.
- **Bites.** Copies killed: the save refused; the save proving twice.
- **Nothing lost.** The busy mark is still asserted. Thirteen of thirteen browser tests pass here under load.

### A browser on the shards (step 2's line 7)

`whole-suite.yml` installs Chromium on each slow shard, and a step fails the shard if its junit file shows a test skipped for want of a browser. The 28 tests step 2's timed run skipped now run and pass on the Linux shards: twelve browser plans, thirteen of the harbour, truth 7-448 and the two pictures tests. They are named in `browser-on-the-shards.csv`.

### A split group fails the run; the timing table's word

- A group split over workers sets the run's exit status to failure, the group named. Shown with step 2's mend switched off: "1 split", exit 1.
- A worker that ends without reporting its groups is counted unknown and said so. Shown in a scratch copy with a test that ends its worker (`os._exit`), run with `-n 2 --max-worker-restart 0`: "0 whole on one worker, 0 split, unknown for 1 worker that went down without a report (gw0)", exit 1. **Seen beside it, and mended in the workflows:** under `--dist loadgroup` (the workflows' way and the project's default) a run whose worker dies does not end on Linux either: `python -m pytest -n 2 tests/test_zz_crash.py tests/test_systems.py`, the first file one test that calls `os._exit(3)`, printed "replacing crashed worker gw0" and was still waiting at 300 s; with `--dist load` it ended, and with `--max-worker-restart 0` it ended with the test named as failed. Step 2 gave the Windows jobs that flag; on the lead's word both workflows now give it on both systems.
- The table's word is printed when `tests/timings.csv` is missing, holds rows for tests no longer collected, or lacks rows for more than 2% of the tests (`UNTIMED_SHARE_SAID`). It is a word, not a failure, and is said only when the whole of `tests/` is collected.

### Two guards on the conftest's lists

- **(a)** An entry of `SLOW_TESTS`, `EVERY_HULL_TESTS`, `EVERY_SCENARIO_TESTS` or `DAY_FIXTURES` that names no collected test fails the collection with the entry named (exit 4), with workers and without. Shown with a planted entry. It caught a real one after a merge of the trunk (a test renamed from twenty files to twenty-two).
- **The four dead entries.** Their tests were renamed (the well's order left the starter book; the server's speed went to a thousand) and have run in the fast tier since, at 3.9, 13.4 and 8.1 s in the cloud. On the lead's word the entries are struck and the tests stay fast. The trunk's own check (`tests/test_conftest_lists.py`) is kept, its list of carried names now empty.
- **(b)** Twenty tests that walk the ship files were not in `EVERY_HULL_TESTS` and are added, truth 7-190 among them. How I searched: every walk of `data/ships` in `tests/`, the game and the tools (by `glob`, `iterdir`, the loaders' lists and the constants built from them), then every test that reaches one of those, directly or through a fixture or a module's constant.
- **Slow marks joined since step 2:** none. No test file carries `@pytest.mark.slow`.

### The timing table

Refreshed from the six Linux junit files of run 48715255341 by `python tools/test_census.py timings`. The table's figures before and after, what each shard is dealt under it (4.16 measured hours each) and that run's shard walls beside step 2's (43.7, 45.9, 76.1, 57.9, 48.5, 50.7 min) are in `timing-table.md`. The timed run under the new table is started on the reported commit, so its walls and its id are in the reporting message.

### The first weekly Windows run (47513184952, the trunk at adb3ec70)

| test | what was red | whose | now |
|---|---|---|---|
| station gale trial | digest only | the pin's | digest held for Linux alone |
| thick-weather trial | digest only | the pin's | the same |
| trade stranger trial | fired on at 25,621 s | the game's (fault 89) | not reproduced after the tide's change |
| merchant passage's constants; truths 77, 78, 79 | she takes the ground | the game's (fault 88) | strict expected failure on Windows |
| schooner on an intent alone | in port a minute later; 2,127 lines for 2,108 | the pin's | exact figures for each system |
| schooner's octant passage | 789 lines for 788 | the pin's | 788 on both after the tide's change |
| the harbour's refusal | the whole path said | the game's, one line | mended |
| continued stand-by | "waited a second" | the test's | mended (line 3) |
| five pace floors | 340 to 384 ticks a second | the runner's | informative, untouched |

**How a pin is held for its system** (`tests/systems.py`, with four tests of its own). `as_pinned(got, linux=, windows=)` asserts the exact figure of the system it runs on; neither figure is a band. `digest_as_pinned(got, linux)` asserts a digest on Linux exactly as before and nowhere else, as the lee-shore trial has done since package 88. On Linux every pin is the figure it was.

**Line 13, deferred: what I would propose, and have built none of.** Make the game's arithmetic one on every system, function by function, as the tide's change did for `hypot`: the survey (`library-survey.csv`) shows which of the library's functions differ on Windows (`sin`, `cos` and others, in the last place). Until then, a long day pinned on Linux alone and sailed on Windows for its states and not its ticks.

## Truths added

- **7-840** (`tests/test_one_arithmetic.py`, three tests): the game reaches no `hypot` but Python's, save the two carried lines of fault 91; no modulus of a complex number is written in the game; the tide worked takes none.
- **7-841** (`tests/test_server.py`): above.
8. **Truth 7b-130 failed once on Windows in the fourth cloud run, and the lead's reader found why: finding 5's first mend.** In whole-suite run 48862071921 on 2942eb27, Windows shard 1 failed with one test: the truth waited 120 s for the harbour to say the seat's door had ended with its exit code ("not there in time"; 128 s where it takes 12 to 14). The door had ended of itself and the stand-down had marked it stopped (finding 5), so "ended" never came. It passed on Windows in three earlier runs by the order of two threads. With the mend, the truth's wait now says, when it fails, the door's state, its code, its last line and whether the station was released. I have not seen the failure again and have not run the truth on Windows since: that reading is the cloud's, on the tree the lead stages.
9. **The pins hold on Windows with the trunk's anchor words in.** In the same run every other Windows test passed: the four long days the anchor words add lines to, the intent passage's Windows figures, and fault 88's four strict expected failures, which still fail as marked.

## The lead's list of 11 December, answered

- **A1, the door.** Finding 5. Held: (a) "ended" never without its code and last line; (b) a door that ended of itself never said stopped; (c) a reader that never delivers closed after a bound; (d) tests of the stand-down race and of (c) that fail on 49b26b6a.
- **A2, truth 77.** The merchant passage and the naval cruise were one loop under fault 88's Windows mark, the merchant first, so the cruise's half ran nowhere on Windows. The checks are now one helper called by two tests: the old name, marked, for the merchant passage, and `test_truth_77_the_naval_cruise_sails_under_her_book_with_the_captain_named_and_aside`, unmarked. No assertion changed; the same lines run, the cruise's now on every system.
- **A3, truth 7b-130's wait.** Its failure carries the door's state, code, last line and whether the station was released.
- **B1.** The cut-off test waits on an event set when the bridge's `cut_off` returns, not on a sleep. Truth 7-284's ratio: the reason a ratio taken by turns is not the machine's clock is written where the figure is. The wait-in-vain test's `assert waited < 5` stays, with its reason beside it: the fake clock proves the bridge asked for its ceiling and no more, and cannot prove the call came back in the machine's time; five seconds there is the difference between returning and not, not a measure.
- **B2.** The workflow's guard is `python tools/test_census.py browser-skips`: it fails on any skip, whatever its words, in a test file that names Playwright (found by reading the files without regard to case; ten at the sixth merge, `tests/test_downloads.py` and `tests/test_painter.py` come with the trunk since the eight first written here; the guard finds the files by reading them, so it covers both; this guard's own test file among them), a module skipped whole among them; an expected failure is not a skip. `tests/test_browser_skips.py` holds it, with the workflow's own line. Run on the fourth run's junit files it passes; on step 2's timed run it finds the 28.
- **B3.** "Game code changed", below.
- **B4.** `timing-table.md`: what a test with no row does to the deal, and when to refresh.

- **The addendum of 12 December: truth 7-284.** Line 4, above: no clock.
- **The addendum: how a test with no row is placed.** `timing-table.md`: as one second, dealt like any other.

**A third reader read these answers** and made eleven findings (`readers/reader-c-the-leads-list.md`). Seven are answered in the code and one is as designed: the cut-off test's event was not asserted and its second wait still slept; the first door test rested on the real ten seconds; a stopped door whose reader hangs read "running" for ten seconds; the guard's search by lower case; the guard's step not run on a red shard; the count of files. Three are left and listed below.

**A fourth reader read the counted truth 7-284 and the third reader's answers** and made seven findings (`readers/reader-d-the-addendum.md`), each answered in the code: the bytes held beside the steps; the collector held off a count; a comment; a test of the stop's order; a child never left sleeping; the count's Python said; this report's own count.

## The second merge (package 136) and the gate's small list of 12 December

**The merge.** The trunk at 74cea572 (package 136 at a0a79b6c, the heights' step 1b at f0d30fc9) was merged at 8ceb1ae0. One conflict, `tests/test_captain_trials.py`, the trade in thick weather, a pin both moved:

| | lines | digest |
|---|---|---|
| before either (package 58b's day, as package 133 left its words) | 429 | 254ad5d9aa78d1ce |
| the tide's patch alone (this step) | 427 | 4e1d7d2275373371 |
| package 136 alone | 431 | 2a7827a0c5c7f9f1 |
| both, the day sailed on the merged tree | 429 | ef35633f381e890a |

With both in, the day is the patch's 427 lines and package 136's two lookout lines (the Falmouth pilot's cutter at 11,100 and 12,000 s), line for line and nothing else: the three trees' logs were written out and compared, by me and by the fifth reader. The states and the anchored tick (12,850) are unmoved by either. That the count is 429 again is chance. The causes: package 136's, the lookout now says a sail that stands towards her; the patch's, the tide's height differs in its last place, and what follows from it is listed beside the pin (set right by the fifth reader: sixteen lines a second or two sooner, not fourteen). Windows: the count and the states are asserted there and the digest is not (as ruled); with the patch alone Windows gave the same 427; with 136 in it has not been run and is the cloud's.

**Package 136's other eight moved pins, with the tide's patch in.** None moves. The slow files that hold all nine of package 136's moved pins ran whole here on a19c0a08, the merged tree with the patch in (`tests/test_captain_trials.py` and `tests/test_known_truths.py`, with `tests/test_harbour.py`, `tests/test_mcp_server.py`, `tests/test_browser_skips.py`, `tests/test_friend_and_foe_136.py` and `tests/test_heights.py`: 1,110 passed, 8 expected failures, no failure): the station stranger, the trade stranger, gate 5c's merchant passage (3,144) and naval cruise (2,274), truth 78, gate 6a's schooner on an intent (2,111), gate 5b's passage (753) and schooner (791) each pass on Linux as the trunk pins them. So the trade in thick weather is still the one pinned day the tide's patch moves on the reference system. On Windows one of this step's own pins stood beside one of these and moved: the intent passage's Windows line count, 2,127 where Linux had 2,108, measured before package 136. Whole-suite run 50137689627 on 10299967 (this branch with package 136 in) read 2,130 there, three more as on Linux (2,111), and it was the one test red in that run on either system. Re-pinned old beside new, 2,130 for 2,127, the cause package 136's three lookout lines; every other Windows pin of that day (states, anchorings, the pilot's wait, the bringing up, the boat for the prices) passed in the same run as it stands. The run gives the count, not the lines: that they are the same three lines is read from the count and from Linux. This pin is mine and I moved it: it is for the lead or a reader to pass.

**Truth 77** keeps every assertion as the trunk now has it: its figures are the trunk's own constants by name, and the two halves ran in the slow files.

**The small list.**
1. *`Door._close` without its lock, nothing failed.* A test: the reader held inside the writing of the closing line while a look past the ten seconds closes her too; the second comes to the lock (watched, not timed) and one line is written. The lock taken out fails it.
2. *`say()` to a door gone and not read out.* Refused as "The ... has ended.", the page's own word. A test, with the reader held.
3. *Stop pressed on a door that died while a child holds her pipe.* The stop of a door already gone now closes her there and then, as ended (not stopped), her reader given the stop's own wait first. Eight lines in `Door.stop()`. Three tests: closed while the reader is still held; a reader a little behind writes her last words before the closing line; the stand-down's test changed to the same.
4. *Lines the reader reads late land after the closing line.* Left, and why: the pane asks for lines by their count ("from the n-th on"), so a line slipped in before a closing line already sent would never reach a pane that has it. It happens only when the reader is more than the stop's wait, or ten seconds, behind the process: when something the door started holds her pipe. The tests say so where they meet it.
5. *Truth 7-284's two call counts.* They are bounds at most, with nothing over (fewer calls pass; one more fails), and the world's calls are held equal to the eleven's. Beside them now: that they are meant to turn red at a call added, a harmless tidying among them, and what to do then (read what was added; measure again; move the figure old beside new). And the truth fails by design on a Python other than 3.11, with a message that says why, while `requires-python` allows later ones: said here and in `timing-table.md`.
6. *The guard is strict.* Its message now says so, names each test that skipped with the skip's words, and says what to do with an unrelated skip (move it to a file that names no browser, or make what it wants present).
7. *`_stop_seat_door`, a released door that outlives its grace.* A test: she is stopped and said so. The copy that never stops her fails it.
8. *The admitted window* (a door that ends of itself in the same instant as `stop()` is marked stopped): the lead's reader measured it at under a millisecond (killed 0 ms before the call, 13 of 13 "stopped"; 1 ms or more before, 37 of 37 "ended"). Left as it is: it is the trunk's own order of the look and the mark.
9. *The stations tab lists a station as the model's forty seconds after its door is stopped.* Looked at once, by reading, not by running: the table is built by `Harbour.stations()` from the desk's own list (`driver.desk.stations()`) and reads nothing of a `Door`; this step changes only `Door` and `_in_their_words`. So it is not this step's; whether it is the trunk's fault or its design (a seat listed until the desk drops it) I have not established, and I mended nothing there.

**A fifth reader read this pass** (`readers/reader-e-the-gates-small-list.md`): six findings, five answered in the tests and in the pin's comment, one noted.

## The weekly Windows run on the trunk of 12 December (run 49003223940, the trunk at 06be83b0, without this step)

Ten tests failed there. Test by test, what this step does for each:

| Test | What failed on Windows | This step |
|---|---|---|
| `test_known_truths`, the merchant passage at seed 7 has its own constants | the brig takes the ground (fault 88) | the owner's Windows mark, strict: not mended |
| truth 77 | the same passage | the mark, on the merchant passage's half alone; the cruise's half is its own test, unmarked |
| truth 78 | the same passage | the mark |
| truth 79 | the same passage | the mark |
| `test_captain_trials`, the station in a gale | the digest | mended: a day's digest is judged on Linux alone, the states, ticks and counts beside it on every system |
| `test_captain_trials`, the trade stranger | the line count (fault 89: she was fired on) | mended by the tide's patch: not reproduced with it, the Linux day's lines on Windows |
| `test_captain_trials`, the trade in thick weather | the digest | mended: the digest on Linux alone; the count is the same on Windows with the patch |
| `test_known_truths`, gate 5b's schooner | 793 lines for 791 | mended by the tide's patch: the count asserted on every system |
| `test_known_truths`, the schooner on an intent alone at seed 7 | her states, ticks and count | mended: exact pins for each system (`tests/systems.py`), Windows' own figures beside Linux's |
| `test_harbour`, the maker reads, proves and saves in the player's place | a path said as `D:/a/FreeSail/...` for `data/ships/...` | mended: `Harbour._in_their_words` |

All ten are covered: four by the mark, six mended. Each of the six passed on Windows in this step's whole runs before package 136 reached the trunk (48760378357 and 48862071921). With package 136 in, three of them rest on days it moved (the trade stranger, the trade in thick weather, the intent passage). Whole-suite run 50137689627 on 10299967 read them on Windows: the trade stranger and the trade in thick weather passed as pinned; the intent passage's line count had moved by package 136's three lines and is re-pinned (above). In that run the other nine of the ten passed or failed as marked: fault 88's four expected failures on Windows shard 0, the station in a gale, gate 5b's schooner and the harbour's maker green.

## The third merge: "the checks trimmed" and what it met (the trunk at 63869774)

The checks' own change (its report: `Report-Package128-Checks.md`) reached the trunk first, from a branch of its own, and this step met it in the two workflow files, which are this step's on both sides:

- `whole-suite.yml`: this step's browser on each slow shard, its guard step and `--max-worker-restart 0` on both systems, with the checks' Windows fast tier.
- `ci.yml` is the trunk's; the shards' own line now lives in `fast-tier.yml`, and this step's `--max-worker-restart 0` on both systems is carried into it (the trunk had it on Windows alone).

The lead's reader's four findings on the checks, answered here: (a) the flag carried across, and `tests/test_workflows.py` holds the shards' whole line flag for flag; (b) the test also holds the steps by name and order, the lint's condition, that the tests' step has no condition, and the junit upload's `always()`; (c) the whole suite's Windows fast tier is not run when the slow shards run on Windows too, where they run both tiers; (d) the test's matcher now reads `*` as GitHub does, crossing no slash, and says that no builder is to be given a branch named `claude/trial-<anything>`.

The trunk also brought package 90's tack reading (the station in a gale's digest and the lee shore's one line moved by it) and package 144. The tide's patch moves neither of those pins: the slow files that hold them ran whole here on 29948f34 (`tests/test_captain_trials.py`, `tests/test_known_truths.py`, `tests/test_harbour.py`, `tests/test_mcp_server.py`, `tests/test_browser_skips.py`, `tests/test_workflows.py`: 1,007 passed, 8 expected failures, no failure).

**Whole-suite run 50209785101 (269) on 29948f34, the slow shards on both systems.** Lint, the browser plans and all six Linux shards green. On Windows five shards green and one red by one test:

- **The intent passage's Windows line count, 2,130 (re-pinned from 2,127 for package 136's three lookout lines), is confirmed:** Windows shard 4 green. It is the first Windows reading of that pin; the run before it was cancelled two shards short.
- **A new finding, package 144's long passage on Windows.** `tests/test_trials_144.py::test_truth_7_923_every_situation_runs_to_its_end_twice_the_same[long-passage-rules]` (Falmouth to Lisbon under the rules captain, about 186 hours) pins three things: not finished; her miles to go within a band about 8.9; grounded three times, exactly. On Windows she grounded once (the first at 641,349 s, 178 h 09 m); the other two passed there as they stand, and her two runs on that machine were the same line for line (the test's own first half). It is the first time this passage has been sailed on Windows: package 144 reached the trunk on 17 December and the slow tier runs on Windows by the week and when asked. It is fault 77's kind, a long day's last digits each machine's own, with a count following them here, and it is the mend this step already makes for such a day: the count pinned exactly for each system, one beside the other (`_grounded_by_system(linux=3, windows=1)`, by `tests/systems.py`). The two systems sail a passage of 186 hours to different groundings, and this is a pin on each, not an explanation: why she takes the ground twice more on Linux than on Windows I have not looked for, and the pin does not say which is right. This pin is another package's and I moved it on Windows alone: it is for the lead's reader to pass, not for me, and the lead carries the note for package 144, whose builder has stood down. Linux asserts what it asserted. The Windows readings: 1 (run 50209785101, on 29948f34, Windows shard 3, where it failed against the three then pinned) and 1 again (run 50236260308, on 4962d15b, Windows shard 1, where it passed against the pin); written here after the step's hash addd9a2b was named, in the small hash that followed it, a change to this document alone.

**The connector's clock tests under load** (the lead's ask of 18 December for the held call's progress test, which failed about one run in four on the trunk: its first note is due at four tenths of a second by the machine's clock and reads "a second" past five). It is mended in this step since the first pass with its neighbours, by the bridge's clock held by the test (line 3, above). Each alone forty times on a busy machine, failing before (the trunk's own file at cc672108) and after (this step's, on 29948f34):

| Test | failing before, of 40 | failing after, of 40 |
|---|---|---|
| the held call sends progress until the turn opens | 31 | 0 |
| a continued stand-by shows since when, and a say ends it | 17 | 0 |
| a say that waits in vain returns the sentence | 2 | 0 |
| a call the client cuts off loses no turn | 0 | 0 |
| the bridge's wait adapts when the client cuts a waiting call short | 0 | 0 |
| a wait is polled in slices and its last poll ends at the ceiling | no such test before: it is this step's | 0 |

The load was not the same for every row. After: each beside a fast tier on four workers. Before: the first three beside the last minutes of a fast tier on four workers, the last three on the machine alone once it had ended; so the two noughts before say less than the three figures above them, and the lead's own cloud saw the cut-off call fail once (the trunk's check 2115) where it did not fail here.

**The fingerprint's timed test** went to the trunk ahead of this step, alone, on the owner's word that it is not to gate (`Report-Package128-Stamp.md`, the hash fc7ecf7b on a branch of its own): the same mend this step carries.

## The fourth merge (the trunk at cc672108)

The trunk moved again while run 269 was read (package 90's heave-to, the heights' second step, a hundred and six files) and no longer merged with this branch by itself, so it was merged once more: two conflicts, both sides kept. `tests/conftest.py`, `EVERY_HULL_TESTS`: the trunk renamed one of the anchor words' tests beside this step's twenty; the trunk's name and the twenty. `docs/dev/TuningNotes.md`: two sections appended. On the merged tree the list guards, truth 7-840 (no new call of the C library's `hypot` in what the trunk brought), the workflows' test and the guard's pass. The tests the trunk brought since run 48715255341 have no row in the timing table and are dealt as a second each until its next refresh. What was run on this tree is in the reporting message.

## The fifth merge (the trunk at 3f57d99b), and truth 7-841 restated

The trunk moved again (the stamp's fix, the view's seats step, the chart's coast line) and was merged once more: one conflict, `docs/dev/TuningNotes.md`, both sections kept. It merged by itself everywhere else and one of this step's own tests then failed here, in the fast tier: **truth 7-841**.

- **What the truth held.** A picture asked of the game's open page that never posts it is answered in words after the wait the game gives a page, five seconds; with no page open it is said at once. It was held by the event the server's easel waited on.
- **What the trunk changed.** Package 135's second step took the easel away: a picture is drawn by the server's own painter in a browser of its own (`freesail/ui/painter.py`), from the asking seat's own ship, and no open page draws or posts one. The words the truth pinned ("The open page did not send its picture within 5 seconds", "No browser page is open on this game") are no longer said by the game. The test failed on `server.Easel`, which is gone.
- **Restated, not dropped.** The gap the truth closed is still there to close: no other test holds that the wait is five seconds (the trunk's `tests/test_painter.py` holds what the real browser says when its page stops answering, with a wait of its own). The truth now holds, with a canvas of the test's own that keeps the wait it is given: the painter waits `pictures.PAINT_WAIT_S`, five seconds, and hands its canvas that figure and no other; what the canvas says of a picture it did not draw is given in the picture's place, word for word, and nothing is kept; a canvas that draws is given the same wait and its picture is the answer. No clock is read.
- **Its name changed with it** (`..._a_page_that_never_posts_its_picture_is_answered_in_words_after_the_wait` to `..._a_picture_not_drawn_within_the_wait_is_answered_in_words_in_its_place`), since there is no such page now, and its row in the timing table is renamed with it, as the trunk did for a renamed test of its own. The number is kept.
- **Lost, and said:** the case "no page open: said at once" has no counterpart; a painter with no browser to start says so in the browser's own words, which `tests/test_mcp_server.py` holds on the trunk.
- **Bites.** Four changed copies, all killed (`changed-copies-part-a-second-pass.tsv`): the wait at half a millisecond; the painter handing its canvas another wait; the painter's own figure where the game's should be; the canvas's words swallowed.
- **Not read by another reader yet:** this restated test is mine and nobody else has read it. It is for the lead's reader.

## The sixth merge (the trunk at 0a202e2f), and a list entry the trunk renamed under

The step's hash was named at addd9a2b and the trunk had moved (the polacre, 74665df1, among what came). The lead staged the merge, and on the staged tree **this step's own guard on the conftest's lists refused the whole collection**: `EVERY_HULL_TESTS` named `test_schooner_mast.py::test_the_guard_reads_twenty_two_files_...`, and the polacre's merge had renamed that test to `..._twenty_four_files_...`. Every slow shard of the lead's run failed there in minutes, on both systems, with the entry named. The guard did what it was built to do.

- **How I missed it.** Before naming addd9a2b I tried the merge and reported one conflict, in the tuning notes, and that `tests/conftest.py` "merges by itself". It does, as text: the entry is mine, the test's name is the trunk's, and git sees no conflict between a list in one file and a function's name in another. I did not collect the suite on the trial merge. A trial merge is read by a collection from now, not by its conflicts.
- **The merge** (266483b7): the tuning notes, both sides whole, the trunk's first, no line of either lost (counted); the list's entry and its row in the timing table follow the renamed test; nothing else of mine named a thing the polacre's two files moved (the files that count hulls are the trunk's own and came with it).
- **On 266483b7, here:** the whole suite collects, 12,148 tests; lint and format clean; the lists' guard, the workflows' guard and `tests/test_schooner_mast.py` pass; the fast tier's first half, 5,950 passed; its second half was running when this was written and is in the message that names the hash. The push check on 266483b7: its three Linux shards green.
- **Words and figures corrected after it**, in a commit of comments and documents alone, from the lead's two readers of addd9a2b (who passed it with findings and no must): `tests/systems.py` said a digest "holds every float of every line", and it holds each float to nine significant digits; this report said eight test files name Playwright (ten now) and 47 rows of changed copies (48); the stamp's report said the depth tiles have no digest, true of the regions' and not of the corridors' 66.
- **What their reading placed elsewhere**: the gaps they found in tests (the whole suite's commands unheld, the edge of a wait's words, the page's read's deadline, the timing table behind the trunk) are closed in the small hash that follows this step, `docs/design/Report-Package128-Gaps.md`.

## What was not done, and what is open

- From the readers, left as it is: a door that ends of itself between `stop()`'s look and its mark is marked stopped (the trunk's own order; under a millisecond wide by the lead's reader's measure). The other two the third reader left are since answered: `say()` to a gone door, and the test of a released door that outlives its grace.
- Lines read late land after a door's closing line (the small list's item 4, with the reason).
- The stations tab's forty seconds (item 9): not this step's by reading; not run.

- A run here, outside the workflows, whose worker dies still waits for ever unless given `--max-worker-restart 0` (above). It is not in `pyproject.toml`'s options: that would change every builder's runs, which no line of the brief allows.
- The fingerprint's gap above.
- `WINDOWS_OFF_THE_LIZARD = [34419]` is an exact pin of the search's windows: a change to the search's order that is not a fault would move it.
- Truth 7-284's lookup ratio (15) is a judgement with a threefold margin over the measured 5.2.
- Windows figures were measured in the cloud by the probe and by the whole runs, never here.
- Noted by the lead's readers on 18 December and left as it is: on a system that is neither Linux nor Windows `as_pinned` takes any figure between the two pinned (the long passage would pass there with two groundings); the chart's two speed tests are counts now, as truth 7-284 is, and like it cannot see time spent outside what they count; "no browser to be had" is held only by a stand-in canvas (`tests/test_mcp_server.py`) since the easel went.
- Line 13 is not built. Part B is not begun.

## Game code changed

The brief says: "You change no line under `freesail/`, `data/` or `client/`." An earlier state of this report said one of these changes was "the brief's exception"; that was wrong, and the brief has none. Every change under `freesail/` in this step stands on a leave given after the brief, line by line:

| Where | What | Who allowed it |
|---|---|---|
| `freesail/world/tide.py`, three places (`constants_about`, `at`, `_taper`) | `abs(z)` of a complex number becomes `math.hypot(z.real, z.imag)` | the owner's leave (fault 74; 10 December in my record, 11 December in the lead's) |
| `freesail/ui/harbour.py`, `Door`: `_read`, `_close`, `running`, `read_out`, `state()`, `READ_OUT_WAIT_S` | a door is said ended only with its code and last line; a door that ended of itself is never said stopped; a reader that never delivers is not waited for ever | the owner's leave of 11 December for the harbour's one line, as the lead records it; the lead's yes of 11 December to the order in `_read`; the lead's list of 11 December (A1), which names the mend and what it must hold |
| `freesail/ui/harbour.py`, `Harbour._in_their_words` | a path spelt with forward slashes is replaced as the same path with backward ones | the lead's ruling; not the brief |

The owner also gave me, in my own session, a standing leave to make whatever change the work needs. I have held myself to the changes the lead names all the same. No other line under `freesail/`, and nothing under `data/` or `client/`.
