# 7bc346cc (carried fault 352): four changed tests and one list

| under reading | verdict by 7bc346cc |
|---|---|
| (a) `tests/test_laid_afloat.py` | **PASS** |
| (b) `tests/test_captains.py`, the test of 135 | **PASS**, with one should (words only) |
| (c) `tests/test_known_truths.py`, 7-494 and 7-513 | **PASS**, both |
| (d) `tools/audit_chart_known.yaml` | **PASS** |

**No must.** No catch given up, no test skipped, no failure marked as expected.

## MUST
None.

## SHOULD
- **S1, `test_captains.py`, the docstring of `test_fault_135_land_between_...`:** "At Dartmouth, in the Range below the river's
  bend" is not where she lies. The chart's Range is outside, 1,662 m from her. She is in the river's mouth: 245 m from
  Dartmouth Castle and 554 m from Kingswear Old Castle. *Least mend:* "in the river's mouth, below the bend".

## FOR LATER (the trunk's)
- The docstring of `test_no_berth_is_nearer_than_the_rule_s_by_the_tests_own_search` says a coarse search fails "at Dartmouth and
  Morlaix"; since Dartmouth's step it fails at Morlaix alone.

## NOT UNDER READING
The marks and their sources, 7-1123 to 7-1125, captains going ashore, the join commit.

## ONLY Rochefort's or Aix's (not to be counted against the next hash)
No finding rests on them. These facts do, and change when Aix goes back:
- `KEPT_AT_THE_MOVED_MARK` and the seven cases it keeps. With Rochefort's old line the rule gives those seven itself.
- The counts. With Rochefort's three moved again (razee, 64, 74) and Lisbon's as here, I expect by arithmetic, not tried:
  `BERTH_COUNTS` 268 at the mark, 48 moved, 6 refused; `THREE_DECKER_COUNTS` 13, 7, 3; the tartane's, xebec's and polacre's
  as they are here; 409 at the mark and 65 moved in all (413 and 61 here). `len(TRUTH_CASES) == 31` stands.

## (a) The table of berths and the slow truth
- **31 cases, the same 31 name by name** as on 3f89f4e3: both lists built and compared, no doubles.
- The test of the cases gained `len(TRUTH_CASES) == 31`; the seven are held in the set as `KEPT_BY_NAME` is.
- **The rule is untouched:** nothing under `freesail/` differs. The ride's own assertions are not in the diff.
- **Rochefort's ten cases ride their tide at the new mark:** all passed.
- The counts are the rule's own: `test_the_berth_counts_over_the_four_regions` passes.
- *One thing the report does not say:* the tests' own search for a nearer berth takes only ports where a hull is moved or
  refused, so it goes from 11 ports to 9 (Lisbon and Rochefort drop out). No catch is lost by the plant its docstring names: with
  the rule's fine search taken out it fails at Morlaix, and only there, on both trees.

## (b) The test of 135
- Every assertion is as it was; only the place, region, port and the comment beside the shore's line changed.
- **It fails without the land check.** The plant: a pytest plugin of mine took the source of `Planner.arrived`, cut the two lines
  `if shore is not None and shore[2]: return False`, compiled the rest and put it on the class in memory. No file was
  touched. The test then fails at `assert not planner.arrived(port, at, brig)`.
- **The scene is a true one.** She is 860 m (0.465 miles) from the mark, bearing 320. The line crosses land from about 340 to
  640 m on, 5 to 6 m high, on `channel-mid` and on `atlantic-east`. The brig has 10.7 m under her over her whole circle at the lowest
  tide, so the land alone refuses her.

## (c) The two truths
No assertion changed; only the figures of the place, and comments. Both pass.
- **7-494** catches a frigate dragging, taking the ground, or lying out of Rosas's shelter in six hours of a northerly of
  twenty knots. *Plant:* the anchor's holding cut to 0.6 fails it (she drags); to 0.4 and less she is never brought up. The same
  plants fail it in the same places on 3f89f4e3: the deeper water has not made it easier.
- **7-513** catches Bougie's road off its ground: depth, the cape near, the land close, open sea eastward, the pilot's words, soft
  mud. *Plants, each failing it:* the ground "rock"; a strip of land to the east; the pilot's "sheltered from the west" altered.

## (d) The known list
- `tests/test_chart_audit.py`, fast and slow: **26 passed**, the full sweep's exact test among them. Nothing is struck off that
  stands, nothing stands that is not listed.
- The full sweep's checks of ports (f and k) on both trees: on 3f89f4e3 `f-shallow:bougie` is found (2 of 7 legs, drying 0.4 m); on
  7bc346cc no finding names Bougie. No listed finding of the changed ports has slack in its ceiling.

## What I ran
Python 3.11, at most two workers. On the worktree: `test_laid_afloat.py` with `--slow`, 76 of its 83 in one run, the last seven
(those kept by name) in a second run with Rochefort's other three and the 19 tests of 135: all passed. I stopped the first run
there, its last seven being already passed. `test_chart_audit.py` with `--slow`; 7-494 and 7-513. The plants, in memory. A copy of
3f89f4e3 for old beside new, now removed. The worktree is unchanged.

## Not checked
The rest of `test_captains.py` and of the known truths; `tests/test_ports.py` and `tests/test_chart.py`; anything above 7bc346cc.
