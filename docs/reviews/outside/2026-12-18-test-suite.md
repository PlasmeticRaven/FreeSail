# Report 1 · FreeSail's test suite and development procedure

- Trunk read `ad8bba98f7de4bf08de911aa355641e9ff44c833`
- Local machine Microsoft Windows NT 10.0.26300.0 x64, CPython 3.11.16, pytest 9.2.0, pytest-xdist 3.9.0
- Review clock 2026-12-18 11:23:40 UTC
- From the outside reviewer to the lead

Hello, and thank you for the brief. The owner asked me to serve as a consultant and independent reviewer. I've reviewed the design and code, played through the browser alongside seated officers and captains, and compared accounts of an action with the orders and events that survived it. I'm particularly interested in the difference between a poor decision and a failure of the station to let a player exercise judgement. That distinction is testable. One of the holes below concerns the very consorts whose signals led me to look closely at it.

**My recommendation is to preserve the whole acceptance run and the two independent readers while we reduce the work needed for a builder to discover a mistake.** Count each required result once per candidate and environment. Start with two holes in the tests, one short boundary experiment and a trial of faster feedback alongside the existing checks. Seek the owner's decision before moving any required coverage.

## Findings in brief

| Priority | Evidence | Finding |
|---|---|---|
| Must before relying on this guard | Two surviving in-memory changes | The test of the fast workflow accepts a command which runs no tests. |
| Should | A surviving change to the actual convoy result | Truth 7-885 allows the flagship to end in doubt about Robin. |
| Should, already in progress | Windows reproduction | A delayed poll changes a truthful elapsed-time phrase and breaks the continued stand-by test. |
| Should | Windows collection and matched CI results | The three extra Windows skips in one fast run are intentional. Browser coverage needs separate accounting. |
| Should | Code, archived runs and local experiment | The two named tiers overlap. Two date checks alone consumed nearly fourteen Windows worker-minutes. |
| May, subject to approval | JUnit measurements | Two long comparative families used 22.9% of one full Linux run's case time. Test selective early feedback while retaining full validation. |

“Must” concerns the reliability of the check. I found no evidence of an actual empty run. The observations below distinguish synthetic changes, normal runs and inferences.

**Reproduction.** Work at the trunk hash above with the project's development and server dependencies. Commands use PowerShell with the isolated interpreter selected as `python`. For each Python block, run `python -B -` with the block supplied on standard input, for example between PowerShell's opening `@'` and closing `'@ | python -B -`. The changes live only in that process. Outputs below are excerpts. I changed no source or test files.

## 1. Windows first

**Measured locally.** The earlier play package differed from trunk. I repeated collection on a fresh checkout of the hash above. [Collection rules](../../../tests/conftest.py#L1419) and [shard command](../../../.github/workflows/fast-tier.yml#L58).

```powershell
python -B -m pytest --collect-only -p no:cacheprovider -o addopts="--dist loadgroup" -rfEs | Select-Object -Last 6
```

```text
10997/12120 tests collected (1123 deselected) in 60.75s (0:01:00)
fast tier: 1123 slow tests left out
```

This was collection only. The timing includes imports. For feedback on a single defect, name the file or node first. A root-wide keyword filter still pays for collection and [includes matching slow cases](../../../tests/conftest.py#L1434).

**Measured on identical code in CI.** I compared [trunk checks 50258489848](https://github.com/PlasmeticRaven/FreeSail/actions/runs/50258489848), commit `3f57d99be99af056c2bb0c212729a8de80a28734`, by case and outcome. The reproducer in Appendix A checks that normalising doubled Windows separators creates no duplicate case IDs. Raw parameter spelling otherwise produces 172 apparent differences each way.

| Fast, three shards each | JUnit cases | Passed | Skipped entries | Sum of case seconds | Cases ≥5 s | Their seconds |
|---|---:|---:|---:|---:|---:|---:|
| Linux | 10,804 | 10,766 | 38 | 34,969.92 | 1,231 | 25,187.94 |
| Windows | 10,804 | 10,763 | 41 | 33,719.45 | 1,164 | 24,002.90 |

Exactly three outcomes differed. All passed on Linux. I reproduced the three skips locally at [test_downloads.py lines 731 and 769](../../../tests/test_downloads.py#L731).

```powershell
python -B -m pytest -p no:cacheprovider tests/test_downloads.py -k "smoke_test_touches or smoke_test_never" -rs
```

```text
SKIPPED [1] tests\test_downloads.py:731: the trial's launcher is bash
SKIPPED [2] tests\test_downloads.py:769: the trial's launcher is bash
3 skipped, 17 deselected in 0.19s
```

**May.** Retain these explicit platform exceptions. Compare outcome sets and fail on unexplained new skips. Distinguish missing browser executables from intended platform differences and expected failures. Both platforms can skip the same protection. Keep the [dedicated browser job](../../../.github/workflows/whole-suite.yml#L157) and check coverage after step 3 joins. A successful pair of runs cannot establish equal numerical trajectories or the absence of intermittent failures.

## 2. Two tests that let specific faults through

### 2a. Must · The test of the test command

[tests/test_workflows.py:101–123](../../../tests/test_workflows.py#L101) checks the beginning of the command, required fragments and four exact tokens. I changed only the parsed in-memory copy of [fast-tier.yml:58–60](../../../.github/workflows/fast-tier.yml#L58). All four workflow tests still passed in both cases.

```python
import tests.test_workflows as t
from unittest.mock import patch
source = t._workflow
tests = [fn for k,fn in vars(t).items() if k.startswith("test_")]
for arg in ("", " --collect-only", " --ignore=tests/test_agents.py"):
    def trial(name):
        y = source(name)
        if name == "fast-tier.yml":
            job, = y["jobs"].values()
            step, = [s for s in job["steps"] if "pytest" in s.get("run", "")]
            step["run"] = step["run"].rstrip() + arg
        return y
    with patch.object(t, "_workflow", trial):
        for test in tests:
            test()
    print(arg or "baseline", len(tests), "passed")
```

```text
baseline 4 passed
 --collect-only 4 passed
 --ignore=tests/test_agents.py 4 passed
```

**Inference.** A workflow can satisfy this guard while executing nothing or omitting the agent tests. Compare the complete intended command after normalising whitespace and evaluating the supported input variants. Add both changed copies as negative examples. Independently compare the multiset of executed JUnit IDs across shards with the expected collection from the same revision and environment. Require nonempty execution and account for skipped and missing reports. A count alone can hide one omission behind one duplicate.

### 2b. Should · The flagship's doubt escapes truth 7-885

[tests/test_friend_and_foe_136.py:514–549](../../../tests/test_friend_and_foe_136.py#L514) promises that nobody in company holds another an enemy or in doubt. Line 528 explicitly leaves out the flagship. Lines 547–549 check the flagship for enemy only. Doubt can change captain behaviour at [captains.py:2572](../../../freesail/world/captains.py#L2572).

I let the real two-hour trial finish, then changed just the recognition record before the test read it.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import tests.test_friend_and_foe_136 as t
create = t._challenge_world
def trial(*args, **kwargs):
    w = create(*args, **kwargs)
    run = w.run
    def finish(*a, **kw):
        answer = run(*a, **kw)
        seen = w.captain.recognised
        print(w.clock.tick, "before", bool((seen.get("robin") or {}).get("doubt")))
        seen["robin"] = {**(seen.get("robin") or {}), "doubt": True}
        assert w.captain.recognised["robin"]["doubt"]
        return answer
    w.run = finish
    return w
with TemporaryDirectory() as d, patch.object(t, "_challenge_world", trial):
    t.test_truth_7_885_ships_of_one_company_never_challenge_one_another(Path(d))
    print("passed with doubt")
```

```text
7200 before False
passed with doubt
```

The unaltered value was clear. This proves a gap in the assertion. It does not establish that the game wrongly judged Robin. Check both fields for both consorts on the flagship. If “never” is the intended promise, also observe the judgement transitions on all three decks, including a transient doubt which clears before the endpoint. Keep a positive case where doubt is justified to prevent an always-clear implementation from passing.

## 3. Should · Separate elapsed-time wording from turn semantics

This supports the clock work already assigned to package 128. I would avoid a competing patch. [test_mcp_server.py:435](../../../tests/test_mcp_server.py#L435), [line 802](../../../tests/test_mcp_server.py#L802) and [line 923](../../../tests/test_mcp_server.py#L923).

```powershell
python -B -m pytest -p no:cacheprovider tests/test_mcp_server.py -k "a_say_that_waits_in_vain or a_continued_stand_by or a_held_call_sends_progress" --durations=3 -rfEs
```

```text
5.95s call  test_a_say_that_waits_in_vain_returns_the_sentence_and_never_hangs
4.69s call  test_a_held_call_sends_progress_until_the_turn_opens
2.08s call  test_a_continued_stand_by_shows_since_when_and_the_notable_lines_and_a_say_ends_it
3 passed, 32 deselected in 16.78s
```

[The wait loop](../../../freesail/agents/mcp_server.py#L1128) measures elapsed wall time including the poll. [The formatter](../../../freesail/agents/mcp_server.py#L250) rounds it. The test asks for 0.4 s and requires “0 seconds”. A reply arriving just over 0.5 s crosses the wording boundary.

```powershell
python -B -c "from freesail.agents.mcp_server import _seconds_words as f; print([f(t) for t in (.4,.5,.51)])"
```

```text
['0 seconds', '0 seconds', 'a second']
```

This controlled reproduction delayed the delivery of positive-wait poll results without changing the contents.

```python
import time, pytest
from freesail.agents.remote import GameClient
original = GameClient.turns
def delayed(self, *a, **kw):
    reply = original(self,*a,**kw)
    if kw.get("wait",0)>0:
        time.sleep(0.35)
    return reply
GameClient.turns = delayed
raise SystemExit(pytest.main(["-p","no:cacheprovider","tests/test_mcp_server.py",
                             "-k","a_continued_stand_by","--tb=short"]))
```

```text
tests\test_mcp_server.py:826: in test_a_continued_stand_by_shows_since_when_and_the_notable_lines_and_a_say_ends_it
    assert first.startswith(
E   AssertionError: assert False
1 failed, 34 deselected in 10.93s
```

This reproduces the failing assertion under an imposed delay. I did not reconstruct the runner's historical scheduling. Test exact wording against controlled time. In the integration test retain the start of the wait, intervening notable event, lack of duplication, subsequent speech, wake and replay. Coordinate progress with the observed notification and an explicit release event. Keep a generous outer timeout to catch a real hang.

## 4. Should · Count the functional suite once

[Package 148 lines 58–59](../../dev/briefs/Brief-Package148.md#L58) asks builders to run nothing again that passed on the same hash. The command labelled “slow tier” also includes every default fast test. [The selector](../../../tests/conftest.py#L1434) admits slow cases alongside the default set. The subsequent marker only removes pace cases.

```powershell
git grep -n -e 'config.getoption("--slow")' -e 'if not run_slow:' -- tests/conftest.py
git grep -n -e 'pytest -n auto --dist loadgroup --slow' -- .github/workflows/whole-suite.yml
```

```text
tests/conftest.py:1435:        config.getoption("--slow")
tests/conftest.py:1439:    if not run_slow:
.github/workflows/whole-suite.yml:120:          python -m pytest -n auto --dist loadgroup --slow -m "not pace" -rfEs
```

I measured the cost of the overlap in the [4 December record](../../dev/census/step2/merged/walls.txt).

```powershell
$rows=Get-Content docs/dev/census/step2/merged/walls.txt
$rows | Group-Object {($_.Split('=')[1]).Split('-')[0]} | ForEach-Object {
    $_.Name, (($_.Group | ForEach-Object {[int]([regex]::Match($_,'wall=(\d+)').Groups[1].Value)}) | Measure-Object -Sum).Sum
}
```

```text
fast
6589
slow
16273
```

The two fast halves took 1 h 50 min. The six full shards in succession took 4 h 31 min. Running both serially amounts to 6 h 21 min. The fast portion is 28.8% of the combined elapsed time. One fast half failed. The census had a reason to compare both. This is a workload example, not proof that an individual builder wasted that time or that a failed pass can be reused.

| Intended evidence | Suggested command on four workers |
|---|---|
| Default fast | `python -m pytest -n 4 -p no:cacheprovider` |
| All functional tests, one pass | `python -m pytest -n 4 -p no:cacheprovider --slow -m "not pace"` |
| Remainder after an accepted fast pass | `python -m pytest -n 4 -p no:cacheprovider --slow -m "slow and not pace"` |
| Reference performance, alone | `python -m pytest -p no:cacheprovider --slow -m pace` |

**Recommendation.** Prefer the one functional pass. Clarify the brief template, [gate guide](../../gates/README.md#L30) and job descriptions. The existing cloud whole run already uses that single functional command per shard. Do not remove fast cases from it wholesale. Use the complement locally only after a complete successful fast result on the same commit, dependencies, interpreter, platform, settings and available resources. A changed merge candidate or another platform warrants separate evidence.

Before splitting any required run, compare the multiset of collected IDs for fast plus remainder against all non-pace IDs, unsharded and across every shard. Check skips and outcome parity as well. Two runs can initialise shared fixtures twice or change test order. Keep the unsplit run if equivalence is uncertain.

## 5. Should · Separate queue delay from runtime

[Whole suite 276](https://github.com/PlasmeticRaven/FreeSail/actions/runs/50238549070) took 3 h 28 min from creation to completion. For the last Linux shard in the [six-shard job](../../../.github/workflows/whole-suite.yml#L94), run:

```sh
gh api repos/PlasmeticRaven/FreeSail/actions/runs/50238549070/jobs --jq '.jobs[] | select(.name | startswith("slow tier, shard 1")) | [.created_at,.started_at,.completed_at] | @tsv'
```

```text
2026-12-18T06:15:44Z    2026-12-18T07:58:15Z    2026-12-18T09:33:04Z
```

That is 102 min 31 s before starting and 94 min 49 s running. The informative pace job then finished at 09:43:44. Creation-to-start includes scheduling delays. I cannot attribute every minute to runner contention. The [17 December report](../../design/Report-Package128-Checks.md) records 49 jobs queued and 17 of 20 active jobs being push checks. Its changes to trial branches, Windows coverage and reuse of the fast workflow are sound. One run cannot establish their effect.

Track time to first failure, time to all required results, delay before starting, actual job duration, cancellations and reruns over a rolling set of comparable runs. Separate summed worker time from elapsed time. With twenty slots, I would measure delaying a second large dispatch until there is capacity for interactive checks before increasing shard count. Preserve independent readers and required checks. Never cancel unrelated work to conduct this trial.

## 6. Where the time goes

The Linux half of run 276 was a different commit, `724d7953e1782a37b0cf0f326520df3d11f52fca`. Its six non-pace shards recorded 11,769 JUnit cases, 82 skipped entries and 87,801.46 summed seconds (24.39 worker-hours). The three most costly files used 52.5% of that sum. Appendix A includes the exact measurement.

| Module | Run 276 Linux worker-seconds |
|---|---:|
| [Known truths](../../../tests/test_known_truths.py) | 23,869 |
| [Repairs and handling comparisons](../../../tests/test_mends_126.py) | 11,873 |
| [Station trials](../../../tests/test_trials_144.py) | 10,316 |
| [Berth and tide cases](../../../tests/test_laid_afloat.py) | 5,655 |
| [Primer](../../../tests/test_primer.py) | 2,207 |

### The first experiment I would carry through the gate

[The date reading](../../../tests/test_date_and_war.py#L34) and [truth 7-240](../../../tests/test_known_truths.py#L14929) both start the dispatches cutter at 05:00, seed 7, and run 68,401 ticks for the next date. Their combined times were 838.6 worker-seconds on Windows and 859.1 on Linux in the matched fast run. Here is the shorter experiment I ran on the exact local trunk above.

```python
from time import perf_counter
from freesail.api import readings as R
from freesail.world.scenarios import load_scenario, make_scenario_world
for trial in range(3):
    start = perf_counter()
    sf = load_scenario("data/scenarios/dispatches-falmouth.yaml")
    sf.scenario.start_time = sf.scenario.start_time.replace(hour=23,minute=59,second=58)
    w = make_scenario_world(sf, seed=7)
    wed, thu = "Wednesday 12 June 1805", "Thursday 13 June 1805"
    row = R.REGISTRY.get("date")
    assert row.kind == "query" and {"the date","what day is it"} <= set(row.words)
    assert w.submit("the date").text == "The date: " + wed + "."
    assert w.submit("what day is it").text == "What day is it: " + wed + "."
    assert w.readings.get("date") == dict(words=wed,date="1805-06-12",weekday="Wednesday")
    for tick, expected in enumerate((wed,wed,thu,thu)):
        if tick:
            w.run(1)
        assert w.readings.get("date")["words"] == expected
        assert R.station_line(w,None).endswith("; " + expected + ".")
        assert R.director_line(w).endswith("; " + expected + ".")
    assert w.submit("the time").kind == "query.reading"
    print(w.clock.tick, round(perf_counter()-start,2))
```

```text
3 14.14
3 2.42
3 2.41
```

Each time includes constructing a fresh world after imports. The first trial was cold. The third tick ends at 00:00:01. This tests both sides of the precise boundary, including the director's line after midnight. It gives up nineteen hours of accumulated state. Keep a rollover assertion on a long passage already crossing midnight, including a previously cached reading. Check that early, late and stale changes fail. Retain the original guarantees until proved. Local seconds and cloud seconds do not give a controlled speedup.

### Other candidates

| Priority and case | Observed worker time | Proposed trial |
|---|---:|---|
| Should · [Recruit IDs, 7-623](../../../tests/test_known_truths.py#L20866) | 724 s Windows fast | Remove people and exercise the high-water mark, then transfer a prize crew and recruit through the real accounts. Check identity on an existing prize-home voyage. |
| Should · [Tin prices, 69](../../../tests/test_known_truths.py#L3852) | 617 s Linux fast | Separate arithmetic and war news from obtaining the list. Retain a real refusal before the boat returns and a real transaction after. |
| Should · [Primer forms](../../../tests/test_primer.py#L586) | 904 cases, 2,012 s Windows fast | Profile grammar, resolution and world construction separately. Keep every documented form. Share immutable inputs, isolate mutable state and preserve valid refusals in context. |
| May · [Spar trials, 7-779-b](../../../tests/test_mends_126.py#L1466) | 28 cells, 11,365 s Linux full | Seven ships × four winds × five seeds × three captain variants give 420 passages. Keep historical losses, boundaries and representative rigs in early feedback. Preserve the complete comparison for integration and relevant work. |
| May · [Repeatability, 7-923](../../../tests/test_trials_144.py#L2430) | 28 cases, 8,744 s Linux full | Keep two independent executions and compare events and truth tracks. Use a short situation per agent in early feedback. Keep the full matrix in acceptance. |

The last two families warrant their expense when deciding the behaviour they measure. Changing their frequency could delay discovery. Do not cache one side of a behavioural comparison across revisions. In particular, the old captain reconstructed by changing today's methods needs continuing evidence of fidelity.

The [census](../../design/Report-Package128-Census.md) and [step 3 brief](../../dev/briefs/Brief-Package128-Step3.md) already address 68 truths that call other fast tests. For example, [7-321](../../../tests/test_known_truths.py#L15159) calls three observer tests. Consider a catalogue mapping a numbered guarantee to its required test IDs. Report it as satisfied only if all required checks ran successfully. Keep selection by truth number. Calling one shared helper twice still pays twice.

## 7. A small trial before changing procedure

1. **Keep the current named integration candidate, full cloud run, independent readers and owner rulings.** First repair the two demonstrated gaps and clarify the commands. Carry on with step 3's clock and browser work.
2. **Build an experimental early check alongside ordinary development.** Aim for focused feedback in a minute and a cross-system check in five minutes. These are proposed budgets. Cover orders, movement, authority, time, save and replay, browser startup, crew identity, damage and agent wake conditions. Declare affected systems for each package. Escalate shared-engine changes to broad testing.
3. **Use the census's changed copies as a challenge set.** The prior fast set caught 72, and the under-five-second selection missed 12 of those. Start by making those twelve inexpensive to catch. Run the challenge against both collections on compatible code. Record obsolete or inapplicable changes separately. No fault is protected just because its line was executed.
4. **Test transitions that cross subsystems.** One small scripted action could place two friendly ships beside a surrendering enemy. Take possession with one, observe the change from the other, check command and person bindings, then send a named passenger away before foundering. Assert who holds the station, what each deck was told and what happens to the boat. A model may misjudge an observation. It must have the means to learn what actually happened.
5. **Compare for ten integration candidates as a first review point.** Record time to actionable feedback, every failure unique to the full run and which inexpensive check could have caught it. Any unexplained miss blocks promotion. Ten clean comparisons would merit discussion, not proof of equivalence. Only then ask whether the owner wants to change push or builder requirements. Keep extended voyages, platform coverage and performance work visible, with someone responsible for each result.

## Limits

I collected the local default tier, ran the targeted Windows checks above, and replayed the stated in-memory experiments. I did not run all 10,997 fast tests locally, run the full suite, reproduce the known grounding discrepancy, dispatch a workflow or rerun the mutation census. The matched platform comparison is from archived CI results. The two selected runs are illustrative, not an estimate of typical performance. I have not tested the proposed scheduling policy. The lead's reply file was absent when I checked the named trunk.

## Appendix A · Reproduce the timing and platform tables

With the GitHub CLI authenticated for reading Actions artifacts, pass this block to `python -B -` as above. I read the archives in memory using Python 3.12.0 and GitHub CLI 2.98.0. These are the original artifact IDs for the linked runs. Artifacts expire. The code sums JUnit case durations including attributed setup and teardown. It excludes separate browser, lint, performance and queue time. A JUnit skipped entry can include an expected failure. Only outcome categories are compared.

```python
import collections, io, subprocess, zipfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

def read(i):
    path = f"repos/PlasmeticRaven/FreeSail/actions/artifacts/{i}/zip"
    data = subprocess.check_output(["gh", "api", path])
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        f, = [f for f in z.infolist() if f.filename.endswith(".xml")]
        assert f.file_size < 12000000
        root = ET.fromstring(z.read(f))
    return [(e.get("classname") + "::" + e.get("name").replace(chr(92)*2,"/"),
             float(e.get("time")), next((k for k in ("failure","error","skipped")
             if e.find(k) is not None), "pass")) for e in root.iter("testcase")]

def run(ids):
    with ThreadPoolExecutor(3) as pool:
        rows = sum(pool.map(read, ids), [])
    print(len(rows), collections.Counter(s for k,t,s in rows),
          round(sum(t for k,t,s in rows),2), sum(t>=5 for k,t,s in rows),
          round(sum(t for k,t,s in rows if t>=5),2))
    files = collections.Counter()
    for k,t,s in rows:
        files[k.split(".")[1].split("::")[0]] += t
    print([(k,round(v)) for k,v in files.most_common(5)])
    for term in ("7_240_", "the_date_is_a_reading", "7_623_", "test_truth_69_",
                 "test_every_form_in_the_forms_tables_is_taken", "7_779_b_her", "7_923_"):
        times = [t for k,t,s in rows if term in k]
        if times: print(term, len(times), round(sum(times),1))
    assert len(set(k for k,t,s in rows)) == len(rows)
    return collections.Counter((k,s) for k,t,s in rows)

linux = run([17213788809,17213575499,17212089821])
windows = run([17214586164,17214136274,17213149149])
for diff in (linux-windows,windows-linux):
    print(sum(diff.values()), list(diff)[:6])
whole = run([17213840904,17212910843,17209141571,
             17209034697,17208966106,17208702896])
```

Output excerpts in execution order, with module sums in the tables above:

```text
10804 Counter({'pass': 10766, 'skipped': 38}) 34969.92 1231 25187.94
10804 Counter({'pass': 10763, 'skipped': 41}) 33719.45 1164 24002.9
3 [('tests.test_downloads::test_truth_7_807_the_smoke_test_touches_nothing_of_a_persons', 'pass'), ...
3 [('tests.test_downloads::test_truth_7_807_the_smoke_test_touches_nothing_of_a_persons', 'skipped'), ...
11769 Counter({'pass': 11687, 'skipped': 82}) 87801.46 1844 78037.85
```
