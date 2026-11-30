# Package 128, section E by reading: what a reader found

> **Corrected by the census (2026-11-30).** The loops the scan missed are 2 sure and 4 of low risk, as the list in section 2 shows, not "4 sure + 3 low" as the table below says. The lead's checker found one more, `tests/test_server.py:305`. The report counts 26 sure.

Commit read: as checked out in /home/user/FreeSail (scan.csv names 82053599). Read only: nothing was run but
grep/sed and small `python3 -I` syntax-tree scripts over tests/*.py. No pytest.
Scripts and their raw outputs (for repeating): .../scratchpad/readers/E/
(noassert2.py/.out, whiles.py/.out, guarded3.py/.out, exc.py/.out, justset.py, show.py).

## Counts

| category | candidates | real | harmless |
|---|---|---|---|
| no-assert (scan) | 109 | 2 (weak: check by "no exception" only) | 107 (check through a delegated test) |
| unbounded-while (scan) | 32 | 23 | 9 |
| unbounded-while missed by scan (of 66 more while loops) | 66 | 4 sure + 3 low | 59 |
| swallowing-except (own scan; scan.csv had none) | 10 handlers | 1 weak + 1 platform-silent | 8 |
| constant-assert (own scan; scan.csv had none) | 4 | 1 | 3 |
| assert on a value just set (own scan) | 19 narrowed (from 142 crude) | 0 wholly; 2 partial conjuncts | 17 |
| asserts only under for/if (own scan) | 3,736 asserts; 1,204 with no prior non-empty check; 76 tests where EVERY assert is so | about 20 of the ~30 read (list below) | ~10 of those read |

## 1. no-assert (109)

Method: for each candidate, resolve every call and every name reference to a function imported from
`tests.*` (function-local and module-level `from tests.X import f [as g]`, and `from tests import X as T; T.f()`),
recursively, and look for assert / raise / pytest.raises in the delegate. Required positional args were
compared with the args given (all 166 calls match: 148 none, 15 one, 3 two).

- **107 harmless**: 105 are known truths in tests/test_known_truths.py (14892 to 19037) that restate tests of
  other files by calling them; each delegate asserts. 3 of them (18067, 18078, 18088) call by `T.f()` and were
  checked by hand (test_ship_changed.py:182, 207, 215, 226; test_company_moved.py:535, 590, 626, each with 2 to 15 asserts).
  Caveats, not faults of these tests themselves:
  - A delegate's own marks (`@needs_node`, `skipif`, `parametrize`) do not apply when it is called directly; the truth must
    do its own skip (7-450 at 17093 does; the others were not each checked).
  - Truth 7-437 (test_known_truths.py:16178) delegates to test_view_action.py:168, whose every assert is inside
    `for g in over` with no check that `over` is non-empty (see §5): the truth inherits the vacuity.
  - Truths 7-450/7-451/7-452 (17093, 17111, 17128) loop over data-derived lists (PORT_ARMED, ENSIGNS, ARMED_PROFILED,
    test_view_action.py:33, 367, 433) with no non-empty check: a glob or filter giving nothing would pass them.
- **2 real (weak)**: they check only that `orders.handle` does not raise, and throw away its returned (kind, text, data):
  - tests/test_studding.py:252 `test_setting_studding_sails_on_a_wind_is_not_refused`: ought to assert the
    returned kind is an acceptance and the studding sail's work is started (or its state moves).
  - tests/test_studding.py:350 `test_the_ringtail_boom_is_never_fouled_by_a_brace`: ought to assert the
    ringtail boom is `rigged_out` (or its work started) after "rig out the ringtail boom".
  An order silently ignored would pass both.

## 2. unbounded-while (32 from the scan)

**Harmless (9)** — bounded in the body or a walk over a finite structure:
tests/conftest.py:715 (union-find `find`); tests/test_determinism.py:16 (inner pop of a finite list; outer is `tick < ticks`);
tests/test_facade_readers.py:214 (stack walk with a `seen` set); tests/test_hands.py:1097 (`assert w.clock.tick - t0 < 1200` inside);
tests/test_harbour.py:1076 (deadline assert inside); tests/test_pictures.py:105 (deadline raise inside);
tests/test_known_truths.py:6790 (deadline assert inside); tests/test_rig_classing.py:455 and tests/test_view_geometry.py:8627
(parent-chain walks over a ship file's spars: only a cycle in the data could hang them).

**Real (23)** — nothing in the loop bounds it; if the awaited state never comes the test spins until the CI job's timeout
(cloud job timeout; locally for ever; under xdist the worker hangs, the rest finish, the run never ends):

| file:line | waits for | body |
|---|---|---|
| test_agents.py:3060 | `h.agent.released` (the 10-minute welfare stand-down) | `driver._tick_owed`, fake clock += 0.1 (the band is asserted only after) |
| test_driver.py:427 | `runner.in_progress()` false (shift of the mizen ends) | `runner.step` |
| test_driver.py:753 | `script.phase == phase` | `runner.step` |
| test_driver.py:774 (`_belayed_at`) | `script.phase == phase` | `runner.step` |
| test_driver.py:827 | phase "bend" | `runner.step` |
| test_driver.py:850 | phase "bend" | `runner.step` |
| test_driver.py:963 | phase "rig_out_boom" | `world.tick` |
| test_evolutions.py:611 | all but the spanker's trim instances finished | `runner.step` |
| test_evolutions.py:684 | brace evolution ends (asserted 45 steps only after) | `runner.step` |
| test_fishing.py:312 | `w.fishery.out` not None (seine shot) | `w.run(60)` |
| test_flag_drawings.py:492 | `light_now(w) == "night"` | `w.run(600)` (time advances, so only a broken light reading hangs it) |
| test_flag_drawings.py:590 | the same | `w.run(900)` |
| test_hands.py:768 | fore topsail leaves FURLED | `w.tick` |
| test_hands.py:791 | jib SET | `w.tick` |
| test_known_truths.py:6535 (`_one_shot_of_the_seine`) | seine out | `world.run(60)` |
| test_known_truths.py:6540 | seine hauled (`out is None`) | `world.run(60)` |
| test_known_truths.py:6626 (truth 7b-106) | the far smack's intent leaves "fish" | `far.run(60)` |
| test_known_truths.py:10040 (truth 7-167) | an `ordnance.stowed` line | `w.run(60)` |
| test_known_truths.py:10057 (truth 7-167) | a `guns.filled` line | `w.run(600)` |
| test_replay.py:616 (`_stood_down_by_the_door`) | `h.open_sample` set | `world.tick` |
| test_server.py:742 | a websocket message of type "marks" | `ws.receive_json()` (blocks; no timeout) |
| test_strain.py:289 | `mast.wrecked` (random draw per tick) | `apply_strain` |
| test_strain.py:303 | `mast.wrecked` | `apply_strain` |

Beyond the scan (66 other `while` loops in tests/, whiles.out): most carry a bound in the condition (`ticks < max_ticks`,
`time.monotonic() < deadline`, `clock.tick < ...`) or advance a clock to a fixed hour. Unbounded ones the scan missed:
- tests/test_known_truths.py:6537 `while world.fishery.out.fished_s < 3600: world.run(60)` (real; same helper as 6535).
- tests/test_local_runner.py:1402 `while len(asked) < len(settings)`: grows a transcript until each reserve setting crosses
  `h.handover_threshold()`; a threshold that is never reached loops for ever with memory growing (real).
- tests/test_known_truths.py:2035 `script_implies`: minute by minute until the scripted wind exceeds `knots_` (real if the
  script never does; data-bound, low).
- tests/test_strain.py:261 and :308: RNG oracle `while oracle.random() >= p` (ends with probability 1 if p > 0; a
  `failure_probability` of 0 hangs it; low).
- tests/test_fight.py:124 `while ship_time.second != 57: w.run(1)` (ends within a minute at one-second ticks; low).

## 3. swallowing-except (10 handlers without raise/assert/skip)

- **Weak (1)**: tests/test_chart.py:2785 (`test_every_port_legs_least_is_at_or_under_a_reading_every_metre`): a track word
  that is neither a feature nor a parsable position is dropped (`except ValueError: continue`), so a misspelt mark in a
  port's track silently removes its legs from the check. Ought to collect and assert none dropped.
- **Platform-silent (1)**: tests/test_known_truths.py:21951 `_link` returns False where symlinks cannot be made; truth 7-613
  (test_known_truths.py:21988 `if links:`) then skips its link assertions with no skip or note. Harmless on Linux.
- **Harmless (8)**: test_api_door.py:570 (unreadable/binary files not scanned for keys, by design); test_director_limits.py:670
  (`j = None`, asserted on after); test_downloads.py:50; test_driver.py:1072 (the refusal's words recorded and compared);
  test_hull_brig.py:526 and test_hull_lugger.py:609 (no git history: the caller `pytest.skip`s — note for section A: in a
  shallow clone these tests skip); test_pictures.py:390 (error recorded, then asserted absent).

## 4. constant-assert and value-just-set

- **Real (1)**: tests/test_longitude.py:587 (`test_the_lookouts_estimate_is_drawn_once_and_held_while_she_makes_no_way`):
  `assert look.reading(0.0)["items"][0]["estimate"] == w.log[-1].data["estimate"] or True` cannot fail (only an exception in
  evaluating it could). Ought to drop `or True` (or say why the two may differ).
- Harmless (3): `play() == play()` (test_evolutions.py:1344), `drive(5) == drive(5)` (test_strain.py:323), `run() == run()`
  (test_studding.py:529): determinism checks, two runs compared.
- Value just set: crude scan 142 (mostly a constant used as the expected value: legitimate); narrowed to an attribute set to a
  literal and asserted within three statements: 19. All but two have a game call between that could change it, so they test
  that the call left it (legitimate). Partial tautology only: tests/test_people.py:852 and :854 (`mate.aboard = False; assert
  ... not mate.aboard ...`): that conjunct restates the set; the others (`hull`, `home`) are derived and real.

## 5. Asserts that may never be reached (only under for/if)

Method (guarded3.py): for each assert in a `test*` function whose enclosing compounds within it are only `for`/`if`:
risky if a `for` iterates something that is not a literal, a constant `range`, or a module-level literal list/dict, and no
earlier assert in the function names the iterated thing; or an `if` with no assert in its other branch.
Result: 3,736 such asserts; 1,204 risky (921 under a `for`, 413 under an `if`, some both); **76 tests where every assert is risky**
(list: guarded3.out). Of these I read about 30. Harmless on reading (the iterable a local literal the heuristic did not
resolve, or exhaustive): test_known_truths.py:20017, 21553, 20186 (`assert tried >= 5`), 17805, 16023 (S.roots() data);
test_neufchatel.py:1130; test_units.py:9; test_sails.py:295; test_chart.py:262.

The ~20 most consequential (the iterable is the game's own output, so a game that produced nothing would pass):

1. tests/test_gale.py:129 `for _, sid, params in runner.started` — "brace sharp up" starting no evolution passes. Assert the
   started set equals the yards.
2. tests/test_view_action.py:168 `for g in over` (and truth 7-437, test_known_truths.py:16178) — no gun served "over the rail" passes.
3. tests/test_view_action.py:295 `for f in figs` (viewer JS output) — no figures drawn passes.
4. tests/test_view_geometry.py:740 `for sail in graph["sails"]: if class != "square": continue` — none square (or a renamed
   class) passes; the `pairs` asserts are also behind `if ... in got`.
5. tests/test_view_geometry.py:5842 `for view in run_js(...)` — an empty sweep passes.
6. tests/test_view_geometry.py:8478 `for deck, said in _port_words(...)` — no port words passes; `said <= allowed` also passes on an empty set.
7. tests/test_view_geometry.py:1543 `for view, seen in got.items()` (JS output).
8. tests/test_view_geometry.py:5757, 5792, 5818 `for view in sweep_of(...)` — `assert stern` is inside; the sweep itself unchecked.
9. tests/test_view_geometry.py:8241, 8275, 8336 `for k, figs in enumerate(run_js(...))` — outer list unchecked (8241 has `assert figs` inside).
10. tests/test_view_geometry.py:2427, 2835, 3143, 3715, 3824, 5274, 7099 `for ... in got.items()` / `for view` (frames across states, JS output).
11. tests/test_view_geometry.py:7872 `for ships`, 3095 `zip(drawn, corners, strict=True)` (strict, so only an empty `drawn` with empty corners passes).
12. tests/test_facade_readers.py:239 `for hull in w.hulls.values()` (twice, before and after the checkpoint) — an empty hulls map passes (low).
13. tests/test_company_moved.py:1239 `for s in ...crew.sailors: if s.id in persons: continue` — no muster row outside the persons passes.
14. tests/test_viewer_action.py:35 `for name, fit in _fits(path): for g in fit.guns`.
15. tests/test_subtypes.py:90 `for key, words in file_descriptions(...)`, `if "fit" in words`.
16. tests/test_director_limits.py:253 and tests/test_in_world.py:279 `for name in D.starter_briefs()` — no brief found passes.
17. tests/test_director_limits.py:437 and :650 `for f in WORLD_ORDER_FORMS: for x in f.examples`.
18. tests/test_grammar_book.py:68, 86, 170 `for row in R.REGISTRY` / `R.EVENTS` / `WORLD_ORDER_FORMS` — an emptied registry passes.
19. tests/test_tide.py:1218 `for centre, level in cells(box)` (10 asserts, a generator over a built grid; an empty grid passes).
20. tests/test_known_truths.py:21654 (truth 7-607) `for save in saves.glob("*.json")` — the fixtures folder emptied or moved passes;
    tests/test_server.py:225 `for path in CLIENT_DIR.iterdir()` likewise.
Lesser, data sweeps (vacuous only if a loader returns nothing): test_bellerophon.py:617, test_bill_by_fit.py:97,
test_bill_marines_and_flag.py:171, test_hull_cutter.py:166, test_magazine.py:578 (`fits.values()`); test_canvas.py:153
(`ship.sails`); test_hands.py:163 (EVOLUTIONS); test_rig_geometry.py:162 (SAIL_CLASSES); test_profiles.py:748, 762.

## What I did not read

- Of the 1,204 risky guarded asserts, only those in the 76 all-guarded tests were considered, and of those about 30 read;
  tests with some unguarded assert but an important guarded one were not read.
- The 107 delegating truths were checked mechanically (delegate asserts, args match), not read line by line.
- Unbounded loops inside helpers in freesail/ or tools/ called by tests; while loops in JS strings run through Node.
- Swallowing excepts in conftest fixtures were included (tests/**), but not `contextlib.suppress` or `pytest.raises(Exception)`
  breadth (not scanned).
- The brief's "truth that pins a digest where the rule is to pin states" was not examined.
