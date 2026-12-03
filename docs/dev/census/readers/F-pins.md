# Package 128, section F: pins that do not say why they hold (a reader's findings)

Checkout: /home/user/FreeSail at 82053599 ("Package 128, step 1 launched"). Read only: no test run, nothing in the checkout touched.
Scripts and raw output (scratch, not in the checkout): <scratch>/work/
(bands2.py -> bands2.json, the band survey; sample.py -> sample2.txt, the 60 sampled with their docstrings and nearby comments; dig.py -> dig.txt, the digest asserts).

## Where the truths are

`def test_truth_` occurs in 21 files under tests/, 700 functions in all: test_known_truths.py 570; test_words_and_waits.py 26; test_mends_126.py 17; test_downloads.py 15; test_agents.py 15; test_mends_120.py 12; test_diana.py 11; test_ships_hierarchy.py 8; test_tide.py, test_harbour.py, test_facade_readers.py 4 each; test_crews.py 3; test_neufchatel.py, test_ground.py 2 each; test_python_api.py, test_probes_90.py, test_world_orders.py, test_replay.py, test_regatta.py, test_parity.py, test_canvas.py 1 each.

## 1. Numeric bands

### Method
A Python AST pass over all 21 files (`ast` only, no import of the game). Inside each `test_truth_*` function and only inside `assert` statements, it lists:
- a comparison chain `lo <op> x <op> hi` (both ops `<`/`<=`, or both `>`/`>=`) where lo and hi are numeric literals or literal arithmetic (`3 * 3600`, `2.0 / 60`);
- `abs(x - v) < tol` / `<= tol`, with tol a literal (centre v when v is a literal);
- `pytest.approx(v, abs=..., rel=...)`, and separately approx with the default tolerance.

Width measure: relative width = (hi - lo) / |centre|, centre = (lo + hi) / 2; for `approx(v, rel=r)` it is 2r; for `approx(v, abs=t)` and `abs(x - v) < t`, 2t / |v|. **"Wide" = relative width over 0.5** (the band is more than half its own centre: a quantity could move by a quarter either way and pass). A second flag: the band contains zero.

Not counted: bounds held in a named constant (`lo <= x <= HI`), bands in helpers outside the `test_truth_*` body, comparisons outside an `assert` (13 such chains were dropped by the assert-only rule, e.g. kt:515 `abs(off_wind(world) - 67.5) <= 10.0` and kt:14067's depth count, which are real pins read indirectly), and the 279 one-sided bounds (`x < c`) inside asserts, listed but not classified.

### Counts
- 348 banded assertions in 165 truth functions: 161 chains, 101 `abs(...) < tol` (57 with a literal centre, 44 comparing two measured values), 55 approx with a tolerance (34 with a literal centre), 31 approx with the default tolerance (rel 1e-6: equality pins, not bands).
- By file: test_known_truths.py 299; test_diana.py 15; test_mends_126.py 11; test_tide.py 11; test_ships_hierarchy.py 10; test_crews.py 1; test_ground.py 1.
- 252 have a computable width. Median relative width 0.22. Distribution: up to 0.05: 61; 0.05-0.2: 57; 0.2-0.5: 67; 0.5-1: 44; over 1: 23. **Wide (over 0.5): 67 of 252.**
- Containing zero: 10 (kt:1444, 7004, 8085, 10062, 14638, 14719, 18754, 22863; mends_126:123, 179). Two of them are `approx(0.0, abs=...)` (equal to nought; infinite relative width by the measure, not a band) and were left out of the sample. The other eight are differences, fractions or a level that may legitimately be near zero; none is a band containing zero for a quantity the ship produces and should be clearly positive.

### Sample: the 40 widest, and 20 at random (seed 128) from the rest
Classified by reading each truth's docstring, the comments within eight lines above the assert, and grepping docs/dev/TuningNotes.md for the truth's number. "Sourced" = the band, or the figure it brackets, is tied to a spec clause, brief, period source or design rule; "measured" = the ship's value is recorded beside it (docstring, comment, or TuningNotes); "none" = neither found.

**Widest 40: 17 sourced only, 4 measured only, 15 sourced and measured, 4 none.**
**Random 20: 5 sourced only, 3 measured only, 12 sourced and measured, 0 none.**

The four with neither (all among the widest):
| file:line | truth | assert | note |
|---|---|---|---|
| tests/test_known_truths.py:8085 | 7b-127 | `0 <= relaid[0].tick - turned[0].tick <= 11 * 60` | the docstring says "at once"; why eleven minutes is not said; the TuningNotes entry (l.8843) gives no measured lag |
| tests/test_mends_126.py:123 | 7-775 | `0.0 < w.conditions.fog < 1.0` | the fog's whole open range: "neither clear nor thick" is all it pins |
| tests/test_known_truths.py:14428 | 7-306 | Naples `10.0 < median < 30.0` | the brief's 15-35 m is Mahón's (kt:14425); Naples' 10-30 has no source or measure |
| tests/test_known_truths.py:19476 | 7-552 | `1.5 < depth < 3.5` (the bar of El Araiche) | Purdy is cited for what crosses, not for the bar's depth; no figure, no TuningNotes entry |

Wide against what the ship does (the measured value recorded, and the band around it):
| file:line | truth | band | measured (where recorded) |
|---|---|---|---|
| kt:9737 | 7-162 | 1 to 60 rounds | 15 (comment) |
| kt:8397, 9665, 10843 | 7-133, 7-161, 7-183 | 2,700 to 10,800 s to the strike | 3,539 s, then 5,399 s with package 73 (comments): a 53% move passed without a re-pin |
| kt:10525 | 7-176 | 12 to 30 hurt | 20 |
| kt:10069 | 7-167 | 06:00 to 20:00 | 11:04 |
| kt:9314 | 7-153 | 1.5 to 3.0 nm at 3600 | 1.98 |
| diana:658 | 7-663 | 1 to 3 deg of helm | 1.54 |
| kt:3242 | 59 | 0.5 to 7.0 nm | 6 (near the top, the opposite case) |
| kt:635 | 16 | 4 to 6 lengths | 4.9 (TuningNotes:933, "judgement, kept"; nothing in the test itself) |

Other sourced but wide: depths at roads against the pilots' fathoms (7-513 kt:17857 5-25 m for "seven fathoms", about 12.8 m; 7-288 kt:13728 25-60 m; 7-494 kt:17514 6-25 m, measured 7.7 m), the commission's 48-120 h (7-266/268: the band is the draw's own range by design).

## 2. Digest pins

### The rule's wording
- docs/design/Build-Ships.md:32: "Truths pin states, counts, ticks and bands, never digests (decision 26)."
- docs/dev/M7-WorkPackages.md:10856-10857: "the owner's machine gives different digests from the build machine's (decision 26), so its truths pin states, counts, ticks and bands, never digests."
- Decision 26 itself: docs/design/Build-PracticeAndResupply.md:53 ("Truth 7-161 pins state and kinds, not a digest ... digests differ on this Windows machine"); TuningNotes.md:10324.
- In the test file: tests/test_known_truths.py:9561-9564 ("states, kinds, counts and bands are pinned ... two digests are compared only when both are made in the same run").
- The same words in the ship designs (Design-Ship-Bilander.md:1584, Design-Ship-Bellerophon.md:2035, Design-Ship-Indefatigable.md:1238, Design-ShipsEngineExtensions.md:1327, Plan-Package90.md:143, ships-design/shared-design.md:869).
The rule dates from package 72/75 (late October); the passage pins below are older (packages 36 to 40).

What the digest is: `EventLog.digest()` (freesail/core/events.py:108-137): SHA-256 over every event, floats rounded to nine significant digits (`_canonical`, added for gate 5a's Windows difference). It digests the log, not the world's state; the rounding absorbs a last-bit difference in a printed float but not a moved tick or line.

### Counts
- **Truths pinning a digest literal: 2 functions, 3 digests.**
  - truth 77, tests/test_known_truths.py:4867 (loop over GATE_5C_MERCHANT_DIGEST kt:4345 and GATE_5C_CRUISE_DIGEST kt:4194). Since package 127 the end states are pinned beside it (kt:4846-4866: tick, position to 1e-6 deg, heading, way).
  - truth 78, kt:5096 (GATE_6A_FAKE_CAPTAIN_DIGEST, kt:5029), with line count and ticks beside it.
- **Non-truth tests in the same file that pin a digest literal: 7**, the passages' "own constants" tests: kt:2659 (gate 5a day), 3499 (5b passage), 3569 (5b thick), 3628 (5b schooner octant), 4557 (5c merchant), 4652 (5c cruise), 4927 (6a intent). Each also pins line count, ticks and states. There are 8 module digest constants at kt:2556, 3010, 3090, 3111, 4194, 4345, 4818, 5029, each with its history of old values in comments.
- **Truths comparing two runs' digests (replay equality, not a pin of a value): 38 asserts in 29 truth functions**, 35 equal and 3 unequal (another seed gives another log: test_agents.py:1089, kt:2434, kt:5493). Examples: truth 15 (kt:606, 611), 22 (kt:918, 925), 49 (kt:2135), 72 (kt:4687), 85 (kt:5435, 5488), 7b-94 to 7b-131, 7-170/171 (kt:10281-10347), 7-441 (kt:16335), 7-605/608 (kt:21598, 21734), 7-653/654 (kt:23293, 23329); test_agents.py:1085-1092 (truth 45), test_regatta.py:444 (truth 90), test_replay.py:161 (truth 39).
- Outside the truth files, for the record and not classified: tests/test_captain_trials.py has 5 digest constants (90, 178, 271, 375, 474), 4 asserted (118, 215, 438, 498). The lee shore's is dropped (line 291-296: "a digest is the machine's") and replaced by `assert len(w.log.digest()) >= 16`, an assert that cannot fail (section E's kind). test_letters.py:473-474 and test_officer.py:1727-1728 pin digests of files or documents (save bytes, the consent brief's watched sections); test_downloads.py:182-184 pins third-party downloads' SHA-256 (supply chain). These are a different thing from a world's log.

## 3. Platform pins

### Branches on the platform in tests
Only tests/test_downloads.py:680 and :718, `skipif(sys.platform.startswith("win"))` ("the trial's launcher is bash"). test_settings.py passes "win32" as an argument (lines 31-70, 167): no branch on the host. Path tests use PureWindowsPath (kt:19966-19971, kt:21360-21375): host-independent. **No pin branches on the platform; no test holds two platform values.**

### Package 69's five (correction to the brief)
Package 69's record is **docs/dev/M7b-WorkPackages.md:46**, not M7-WorkPackages.md (which names it only at :164 and :2143). The finding is in TuningNotes.md:7633-7671 (CI run 228 on a67c965, 2026-10-23: Linux 3,833 passed, 2 failed; Windows 3,821 passed, 14 failed), with the owner's machine's figures at TuningNotes.md:10587-10601 (2026-10-25). Carried forward unbuilt: docs/dev/CarriedForward-M7.md:159 ("Milestone 8's structural work: the test suite's package, since the owner plays on Windows").

| # | what is pinned (now) | Linux / Windows as recorded (Oct 2026) |
|---|---|---|
| 1 | merchant passage's constants: Le Floch aboard, GATE_5C_MERCHANT_PILOT_ABOARD_TICKS kt:4264-4267 `[16200, 96540]`, asserted in kt:4409's test | 96540 / 96480 |
| 2 | schooner on an intent alone (gate 6a): digest kt:4818/4927; states kt:4775 `(110340, "in port")` | digest differs (run 228); in port 110340 / 110400 (owner's) |
| 3 | truths 77, 78, 79: truth 77's digest (kt:4867); 78/79's anchored ticks GATE_5C_MERCHANT_ANCHORED_TICKS kt:4285 (now `[57, 100616, 115907]`), asserted kt:5087, 5122 | 77: 6abbbff4d7fa1a57 / ea265e4704a06726; 78/79: [57, 100616, 115547] / [57, 100918] ("two moments for three") |
| 4 | Ushant captain trial (trial-station-lee-shore), tests/test_captain_trials.py:270-296 | digest ed48ca3d61e52f20 / eb06bd7b36cbeff8. **No longer asserted since package 88** (line 291); states and the line count (1591) are the pins. It also differed between the build container and the cloud's Linux (6e88e97c / 1ecbc08a) |
| 5 | schooner's octant passage, GATE_5B_SCHOONER_LINES kt:3069-3071 (now 788), asserted kt:3628 | 766 / 767 lines |

Why they differ, as recorded: "cross-platform determinism, not drift: the same code gives another passage on Windows" (TuningNotes.md:7666-7671). The suspected source is a last-place difference in the system's libm (Windows' and glibc's exp/atan2: events.py:125-129), or an iteration order in the reckoning or the business; **never found**. The same kind of cause moved nine passages when ubuntu-latest went from 24.04 to 26.04, glibc 2.39 to 2.43 (TuningNotes.md:28790-28803; M7-WorkPackages.md:2135-2150). The workflows are now pinned to ubuntu-24.04 (whole-suite.yml:20-22: "the pins are the 24.04 machine's"). "Until then the Linux runner is the reference for every pin" (TuningNotes.md:7671).

Current state: unknown on Windows. Every figure above is a month old, and all five pins have moved since (e.g. 766 to 788 lines). All five are slow tier (DAY_FIXTURES tests/conftest.py:63-66, 74; SLOW_TESTS :323), so ci.yml's Windows fast tier (ci.yml:52) never runs them. **None of the 198 "whole suite" runs had a Windows job** (I checked every run's jobs through the public API; the `windows` input, whole-suite.yml:27, has never been set). The last 100 of ci.yml's 1,396 runs held no manual dispatch, so no `slow` Windows run there either. Older ci.yml runs were not checked.

What it would take to settle, cheapest first:
1. Measure today: one whole-suite run with `windows: true` on the trunk (six Windows shards' minutes; the lead's call, since the brief forbids me starting one). This gives which of the five still differ and by how much.
2. Find the source: the Windows run's log of one differing passage, saved as an artifact, diffed against Linux at the first diverging event.
3. Then one of:
   - a game-side rounding at the reading where a decision is taken from a transcendental result (position, bearing, heading quantised before a threshold);
   - a deterministic maths path for those functions;
   - test-side tolerances on ticks and line counts. That is a weakening, so it is the owner's to rule on (step 3), not a mend.
   Ushant's case (4) shows the test-side route already taken once: digest dropped, states kept.

### Truth 7-153's pin
Two functions:
- tests/test_known_truths.py:9259 pins exact ticks of the convoy-six exchange at seed 7: private signal shown 2940, up 3011, judged 3240, No. 8 up 3371 (kt:9274-9277).
- kt:9280 pins the privateer's evasion: evading by 600-3600 with `took_up <= 2.0` nm (kt:9311), `1.5 <= d_at_1h <= 3.0` (kt:9314), `>= 15` nm at 3h.

What is recorded (TuningNotes.md:40285-40303; CarriedForward-M7.md:66, item 19; the docstring kt:9281-9301):
- It is **not a recorded platform difference**: no Windows value of 7-153 exists anywhere in docs/dev.
- It is a narrow window, "a fault carried by the lead (E2)". The scenario places the schooner a cable nearer so that the day happens at all. It passes only 0.05 to 0.15 mile nearer than her old place: at 0.2 and 0.25 she ends outside the band at 3600; at 0.35 and 0.5 she never evades. Seeds 8 and 11 fail other clauses.
- Measured evasion at 1.98 nm against the 2.0 bound: **a margin of 0.02 nm (about 37 m)**, of the size a libm last-bit drift over an hour could plausibly cross.
- Cause, found and not mended: a promoted privateer's near lookout makes out colours at two miles without the glass (`COLOURS_MADE_OUT_NM`, `GLASS_FACTOR`), and her near "investigating" never closes the stranger (`captains._keep_stranger`).

What would settle it:
- the game's mend of the near lookout's reading (carried forward; it moves every near rules captain);
- or, for the test (step 3, the owner's), pin the behaviour over a declared spread of placements and seeds rather than one placement at one seed;
- a Windows run (as above) would at least say whether the 37 m margin holds there.

## Not checked
- Bands bounded by named constants, bands in helper functions, the 279 one-sided bounds, and the 44 + 21 two-measured-value comparisons were counted where listed but not classified.
- The source classification covers the 60 sampled only, by reading docstrings and nearby comments and grepping TuningNotes by truth number. A note filed under a range ("truths 24 to 33") or under another name could be missed.
- No value was measured; every measured figure is as recorded in the docs or the test.
- The other truth files' digest asserts were found by name pattern (`digest|sha|crc|md5|blake`). A digest under another name would be missed; truth 77's loop was caught by hand.
- I did not check whether the eight digest constants' history comments are consistent with TuningNotes.
- I did not check ci.yml runs older than its last 100 for a Windows `slow` dispatch.
