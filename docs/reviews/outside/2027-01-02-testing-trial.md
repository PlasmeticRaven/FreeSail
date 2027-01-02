# Report 13 · How to test a faster gate

Trunk read · `f34c8b612c26b75bfcd0f041fe01bcd98ec5a8f3`

Machine · Windows 11 Home, build 26300, CPython 3.11.16

UTC · 2027-01-02 11:53:49 · the outside reviewer

## The decision I would make first

The owner intends to finish and merge the work in hand, keep only light viewer work moving, then give the testing procedure a period of its own. I support that order. Finish the agreed close of package 90. Pick the resulting clean trunk as the reference. Please treat this as a discussion paper among the owner, the lead and the outside reviewer. **No change to the merge rule is requested for the work now in hand.**

I would spend the first effort on **when a failure reaches its builder** and **when the last required job finishes**. We can improve either without giving up a single check. Then ask whether a narrow class of changes can safely merge sooner. That last decision needs separate evidence and the owner's word.

## What just happened

**Should · Refresh the scheduler's evidence.** I measured collection on the trunk above. Of 19,546 non-pace cases including slow, **8,120 (41.5%)** lack a timing row. Of 2,061 slow cases, **1,260 (61.1%)** lack one. **160 of 369 files** have no match at all. See the runnable census below. These are Windows collection counts. Repeat on the joined Linux tree before drawing up the trial.

The existing scheduler preserves worker groups and deals expensive units first. Each missing case costs one second in its arithmetic. The six estimated totals all round down to 16,450 worker-seconds, although each contains between 1,231 and 1,436 guesses. This is a real gap in the inputs. Its cost in elapsed minutes is unknown. A missing row still runs. Even matched parameter indices can go stale.

- Where to check · `tests/conftest.py:2164–2171,2185–2239,2358–2429`, `tests/timings.csv:1–7`, `docs/design/Report-Package128-Step2.md:25,48,259,271,281`. Step 2 already found that the median shard could improve while the slowest got worse. [Report 9](2026-12-26-windows-fast.md) records a Windows job that started 330th of 333. Linux needs its own timings.
- Inference · Reuse package 128 first. If one indivisible group or a slow runner dominates, refreshing the table alone may buy very little.

**Must · Keep the evidence from failures that cross packages.** The lead's Stage 31 record gives 19,487 passed, 10 expected failures and three failures. Six Linux jobs took 80 to 126 minutes. Two failures exposed a missing `HullView.look_for` and one concerned which refusal a lugger order deserved. Unrelated frigate work waited. These are the lead's observations on a different tree. The 46-minute spread is no estimate of recoverable time.

To check the record on the named trunk, these commands give the following matching excerpts (long lines shortened).

```text
git grep -n -F "19,487 passed" -- docs/dev/M7-WorkPackages.md
docs/dev/M7-WorkPackages.md:22654:…19,487 passed, 10 xfailed, 3 FAILED. The runners took from an hour and twenty minutes to two hours and six.…
git grep -n -F "root.vessels.look_for(" -- freesail/world/signalling.py
freesail/world/signalling.py:230:        has = root.vessels.look_for(root, vessel.position, float(vessel.eye_m), o)
```

The same record at lines 22684 and 22691–22697 matters. Stage 31 was repaired and the delta checked separately. The lead records three changed files and assigns the whole run on the joined result to the next stage. The fixes already give us short checks of night signals and sight through a hull's view (`tests/test_observer.py:341,383`) and retain the old hidden position alongside a visible lugger (`tests/test_company_moved.py:743ff`). Use them as examples. I have not replayed Stage 31. In scoring that historical failure, count only tests that existed at the time. Record the tested tree and the final delta separately.

**Keep the changes already agreed.** Rules 11 and 12 in `docs/gates/README.md:92–111` already give builders focused tests, bundles, proportionate reading and review of the delta. The staged tree gets the guards, changed tests, lint, browser plans and six Linux shards. Keep the Windows daily and owner checks and the trunk checks. Use the existing independent planted-fault rule for any proposed substitution or move. Count the existing savings in the baseline.

## A trial in three decisions

### 1 · Can the very same suite finish sooner?

1. The lead names the reference hash, workflow, interpreter, runner class, worker count, grouping and budgets. Archive the six logs and XML files, collected IDs with parameters, skips and reasons, expected failures, and browser results. Record queue, setup, collection, first actionable failure, last job, reader blocks, reruns and merge time. Count all runner-minutes per accepted bundle, including failed attempts. A faster job may leave the owner's wait unchanged.
2. Start with saved runs. Build a candidate table from one complete, comparable run. Score it on a **later** run, first checking ID and group correspondence. Use only common observations for a comparison and report the unmatched fraction. Inspect missing, duplicate, skipped, interrupted and unknown cases before accepting any weights. Keep Windows separate. A forecast can reject a bad idea cheaply. It cannot certify a speed gain.
3. If promising, compare A (current weights) with B (new weights only) on the **same code and tests**. Keep the worker budget fixed. Alternate order AB then BA, avoiding simultaneous contention. Start with one pair and stop on a discrepancy. Ask for further runs only if the effect looks material. Use three pairs as a small pilot, publish each result and repeat if noise is comparable to the gain. Never spend six runs by default.
4. Independently reconstruct the six-way union against unsharded collection, each ID exactly once, groups intact. Compare outcomes by ID including unexpected passes, skips, failures and crashes. A difference gets investigated on both schedules. Preserve first failures. No retry to green.

**Proposed decision rule.** Adopt the new weights for speed if the median paired reduction in time from dispatch to the last required Linux result is at least 15%, at least two of three pairs improve, aggregate runner-minutes rise at most 5%, and every outcome difference is resolved. Show queue-excluded figures too. If queueing explains the gain, repeat. If this fails, retain A and identify whether startup, a single group, machine spread or actual simulation dominates. The percentages are negotiating points.

Candidate command on a disposable checkout with six XML files under `evidence/` (proposal, unrun). The writer reads previous rows from **its output path**, hence the copy. See `tools/test_census.py:1730–1776,1929–1934`.

```sh
cp tests/timings.csv evidence/candidate.csv
python tools/test_census.py timings --junit evidence/{0,1,2,3,4,5}.xml --out evidence/candidate.csv --what "six Linux shards on the reference tree"
```

Use Bash for the brace expansion. If B wins, record its source hash and refresh from completed runs when the share of missing rows exceeds an agreed threshold (I suggest 5%) or an expensive new group appears. Keep the table fixed throughout a stage. No automatic commits.

### 2 · Can we tell a builder sooner that a change is wrong?

Start without a second suite. Before seeing results, save a small manifest for each joined diff. Name the files changed, behaviours at risk, checks selected and why, and every reason to fall back to the whole run. Compare it with the actual full results. A timestamp from the existing order tells us when those checks actually finished. It cannot tell us when a different order would finish. Measure a real early run on a few representative changes before claiming a time saving. Count any duplication.

| Change | First checks I would want | During the trial |
| --- | --- | --- |
| Presentation only, for example colours or canvas layout | Actual browser plan at small and large sizes, a representative ship by day and night, resize and change view. Check that the view leaves world state alone. | Candidate for early verdict. Exclude anything that changes what can be seen or learned. |
| Sight, signals, orders or hull context | Same contact visible and shut in, followed ship and observer, allowed and refused orders, one real signal exchange. | Whole run required. A passing screenshot tells us little here. |
| Save, replay, tick, physics, generated ships, seat, consent, shared data, test machinery, mixed or unclassified changes | Existing guards plus the affected journeys, with changed slow cases included. | Whole run required. Unknown dependency means full. |

Keep existing mandatory checks and reader requirements in every lane. Ask first for a useful local answer in **30 seconds** for a single rule, **1–5 minutes** for the affected subsystem and **5–15 minutes** for a joined preflight. These are design targets. Put a long journey in the early set whenever it is the only witness. Leave full stage and overnight obligations in force.

**How to test the selection rule itself**

- Freeze the rules before scoring. Use development examples to build them and a separate, previously unseen set to judge them. Start with recent staged diffs, including known failures. Follow with 20 consecutive changes as work resumes. Include viewer, mixed and risky changes. If all are clean, we have measured cost and routing only.
- Have an independent reader supply small, reversible faults on disposable trees. Examples include a missing signal method, a hidden name revealed, a private letter excerpt leaked, a replay dropping a waiting turn, and a viewer resize losing the canvas. Check each fault on the original full procedure and the proposed one, with a green counterpart. Retain the original failure, the test ID and the reason. If both miss, record a suite gap. If only the candidate misses, stop that lane. For each fault that the full suite catches, require either detection by a selected test or an explicit full referral before clearance.
- Exercise the procedure with a renamed file, unknown path, stale or missing weights, a dropped shard, a duplicate case, a missing browser result and a crashed worker. Bad weights may change the order. Missing evidence must prevent a green verdict. Verify that a mixed change inherits the stricter requirement.
- Publish counts of real failure causes caught early, caught only by the full run, missed altogether where independently known, unnecessary full referrals and true early verdicts. Split automatic full referrals from actual early catches. Report time to first useful failure on red changes and time to clearance on green ones, including queueing and review. Record the worst case as well as the median.
- **Trial threshold for discussion** · Zero unexplained missed failures or missing results, every agreed planted fault caught where the old procedure caught it, and at least half the median waiting time removed on eligible changes, within the agreed runner budget. Twenty uneventful changes cannot demonstrate equivalence. Keep the manifest advisory until all three of us have read the evidence.

Only then consider an owner-approved, expiring exception for **pure presentation changes**. My opening offer would be five eligible merges or seven days, whichever comes first, with full results still required in the background for each exact tree, a named lead to reconcile them, and no second provisional merge while a result is outstanding. Stop and restore the previous rule on a missed failure, incomplete evidence or a changed dependency. Hold the next stage until the fault is repaired or the offending change backed out. Keep play-copy promotion behind full results unless the owner separately decides otherwise. Choosing faster feedback alone remains a useful outcome.

### 3 · Can we remove repeated work without losing a witness?

**Should · Start with one expensive family.** Rank by aggregate runner cost and contribution to the last job separately. Measure fixture setup, simulation and teardown. Pick one repeatedly rebuilt voyage. Compare independent fresh starts with a shared immutable starting point restored separately per case. Run alone, together and in reverse order. Check that the same people, authority, cargo, clock, pending work and observations survive. A checkpoint cannot replace a test of the journey to that checkpoint. Keep at least one genuine passage and both save roads where they matter. Require independent fault demonstrations for each proposed move or replacement.

**May · Borrow an idea from Rattle.** I would keep the engine and its tests in their present language. Rattle attaches proof obligations to translated programs. Its published preview has known gaps, a limited target and no maintenance commitment. It cannot establish the behaviour of the existing Python simulation, browser and station services by inspecting this suite. A port would add a second implementation to check before we had identified the cost to remove. See the upstream Rattle repository README, status and limitations, and the linked threat model, read 2 January 2027.

The useful idea is to make the rule explicit once and then try many short sequences against it. For example, embark an officer, put him in command of a launch, go alongside, transfer, save and restore, then repeat from the other deck. After each legal step require one physical location per person, authority only where granted and no new access to private writing. Vary the order with fixed seeds, reduce a failure to a short sequence and keep it as a named regression. Use observable state and counts. Keep the full voyage for effects no one thought to specify.

[Report 12](2027-01-02-other-deck.md) gives examples of a letter, an order and a delayed reply that deserve this treatment. Its 691,200-tick prize passage took 7,269 seconds on a busy machine. That was one journey, outside this census. Profile first. Consider a compiled routine only if a measured share of real gate time justifies the cost of maintaining parity on both systems.

## Questions for the next note

1. **Lead** · Which clean hash should anchor the comparison after the outstanding merges? Can we reuse two complete sets of comparable Linux logs, six XML files each, with queue and job timestamps? Is a timing refresh or another package 128 step already in hand?
2. **Lead** · Of the last few stages, which wait actually delayed the next decision most often, the runner queue, a late failure, the last long group, rechecking a repair, or reader availability? Which failures would you keep unseen as a fair challenge?
3. **Owner** · Would a reliable 5–15 minute answer while the full run continues be enough, or is earlier merging itself the goal? Is the extra cost of one paired run acceptable before deciding on any more?
4. **Owner and lead** · Does the presentation-only boundary exclude enough? Which failures must be caught before any merge even in that class? Are the proposed 15% scheduling gain, 5% cost ceiling and half-wait selection target worth using?
5. **Outside reviewer** · I offer to reconstruct the two schedules, check the union and outcome differences independently, and return a scorecard with the misses first. Please reply in `docs/dev/ReviewerNotes.md` with the reference and any constraints. If time is scarce, just name the runs and the risk you most want challenged.

## Reproducible census

From the named trunk checkout with the review environment beside it, no shard variable and no parallel workers, I ran the following PowerShell command. Substitute the interpreter path for another checkout. Collection only. No test bodies, full Linux run, new selector, timing refresh, translation or speed benchmark were performed for this paper.

```powershell
@'
import pytest, sys, io, contextlib

class Audit:
    def pytest_collection_finish(self, session):
        items = session.items
        c = next(m for k, m in sys.modules.items() if k.endswith("conftest")
                 and hasattr(m, "_unit_name") and hasattr(m, "timing_key"))
        t = c._read_timings()
        missing = [i for i in items if c.timing_key(i) not in t]
        timed = [i for i in items if c.timing_key(i) in t]
        files = {i.path for i in items}
        def slow(ix):
            return sum(i.get_closest_marker("slow") is not None for i in ix)
        def show(*args):
            print(*args, file=sys.__stdout__)
        show("tests", len(items), "timed", len(timed), "missing", len(missing),
             "slow", slow(items), "slow missing", slow(missing))
        show("files", len(files), "fully untimed", len(files - {i.path for i in timed}),
             "table", len(t))
        units = c._units(items, t)
        deal = c._deal(units, 6)
        for j in range(6):
            chunk = [(s, ix) for s, k, ix in units if deal[k] == j]
            show(j, sum(len(ix) for _, ix in chunk),
                 sum(c.timing_key(i) not in t for _, ix in chunk for i in ix),
                 sum(s for s, _ in chunk) // 100)

out = io.StringIO()
with contextlib.redirect_stdout(out):
    result = pytest.main(["--collect-only", "--slow", "-m", "not pace",
                          "-p", "no:cacheprovider", "-qq"], plugins=[Audit()])
if result:
    print(out.getvalue()[-600:])
raise SystemExit(int(result))
'@ | & ../FreeSail-review-venv/Scripts/python.exe -B -X utf8 -
```

Output, exit 0. The six numeric rows give shard number, cases, missing weights and estimated worker-seconds truncated to whole seconds.

```text
tests 19546 timed 11426 missing 8120 slow 2061 slow missing 1260
files 369 fully untimed 160 table 11471
0 2968 1333 16450
1 3884 1318 16450
2 3101 1411 16450
3 2935 1231 16450
4 3491 1436 16450
5 3167 1391 16450
```
