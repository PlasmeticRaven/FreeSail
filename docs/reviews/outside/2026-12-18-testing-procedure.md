# Report 2 · A testing procedure for the owner's decision

- Trunk read `11a482334c94af72399c3fd1b6edde6e74e2e658`
- Local machine Microsoft Windows NT 10.0.26300.0 x64, CPython 3.11.16, pytest 9.2.0, pytest-xdist 3.9.0
- Review clock 2026-12-18 13:26:34 UTC
- From the outside reviewer to the lead and owner, answering Note 2

**My vote is yes to changing the builder's obligation now, yes to bundling dependent steps, and no to reducing mandatory coverage on trunk today.** The fastest safe way to get hours back is to remove a repeated run from the critical path. Make the first whole run that matters the one on the actual staged merge. Use the next ten gates to see whether a narrower rule would have been safe and worthwhile.

| Decision | Recommendation | What the owner would authorize |
|---|---|---|
| A · Builder and lead | Approve for ten integration candidates | Builders can name ordinary work after focused checks. Keep two independent readers and the whole staged gate for product changes. Honor the existing viewer step 9 agreement this time. |
| B · Conditional passages | Approve measurement only | Record the 62 cases that a viewer-only change could defer. Run them all. Require a second owner decision before any change to what blocks a merge. |
| C · Early warning | Approve a trial | Run 63 named cases locally alongside relevant checks. Try three additional narrow assertions through normal review. No new mandatory cloud job. |
| D · Exceptions | Tighten now | Distinguish ordinary prose from inputs to the game and distinguish edits to individual tests from changes to how tests are found, run or judged. |

This is a proposal. No selection, workflow, assertion or game behavior has been changed. A shorter builder run can be adopted even if the owner declines B and C entirely.

## A · Should · Pay for integration once per usable change

**Evidence and limits.** `docs/dev/ReviewerNotes.md:35–44` records the lead's practice, a builder's roughly nine hours and a two-hour task limit. I have not measured that container. The [first report](2026-12-18-test-suite.md#5-should--separate-queue-delay-from-runtime) measured a 3 h 28 min cloud run, including a shard waiting 102 minutes. These are different clocks. Removing a builder run can save a whole wait even if cloud execution stays exactly as slow. Six fewer staged candidates in a seven-step package follows from counting the candidates. I would measure the actual savings. The current guide already counts the functional suite once (`docs/gates/README.md:36–46`). Keep it.

**Rules I would give a builder and the lead**

| Occasion | Required action | What could go wrong and when to change course |
|---|---|---|
| Each working step | Run the smallest relevant regression and the changed behavior's tests. For a mend, demonstrate the failure on the old code and the pass on the new. For a feature, include a wrong input or an observable failure case. Record commands, counts and environment. Keep the work on the builder's branch. | Distant effects surface later. If a later step obscures the first failure, add that check to the earlier step and keep each intermediate commit reproducible. |
| Before naming a product hash | Run C once on that hash plus changed tests, direct consumers and the relevant subsystem's tests, including slow cases. Run lint and applicable guards. Give the lead the exact hash, diff base, list of selected tests, results, omitted areas and remaining risks. If the boundary is unclear, broaden to the whole functional pass. No standing requirement for every builder to repeat both whole tiers. | A staged failure costs a queue slot. If two of ten candidates fail first at staging for a check a builder could reasonably have selected, expand the rule for that area before continuing. One escaped serious regression warrants immediate review. |
| Diff crosses shared boundaries | For changes to time advancement, shared world state, physics, save/replay format, global fixtures, collection, dependencies or test infrastructure, require the broad run before naming or arrange the lead's full staged run as the first broad check with that risk declared. Require focused compatibility checks first either way. | These changes affect many callers. If a clean full result cannot be obtained on the staged tree, do not merge. A resource limit is grounds to move execution, never to infer a pass. |
| Integrate | Stage the named hash on current trunk. Two independent readers review that change and any integration resolution. On the staged tree require existing lint, guards, Linux functional shards, Windows fast shards and explicit browser checks with their existing skip rules. Preserve the existing status of serial pace results. Check every required job, collected IDs and outcomes against the intended selection. Merge exactly the tested tree. | A changed tree invalidates the integration result. Restage if needed. A builder whose code did not change need not repeat local work because trunk advanced. Revisit the affected checks if the resolution changed behavior. A cancelled shard, missing result or unexplained missing ID blocks acceptance. |
| Return for repair | Reproduce the failure first. Run the repair's checks and impacted areas again. Reuse evidence only for identical inputs. A changed product candidate gets a new staged gate. Preserve the first failure and distinguish infrastructure failures from product failures. | A green retry can conceal a timing fault. If a check changes outcome on the same input, investigate it under the failing conditions and resolve it under the existing gate rules. |
| Gate cut and schedule | At a cut require the complete unfiltered functional suite, Windows coverage including slow cases, real browser checks and existing release checks. Run pace separately and keep its current interpretation. Retain the Saturday Windows run. If B becomes active, run a whole Linux pass nightly whenever a conditional merge remains unverified, and before any cut. | Delayed failures become harder to attribute. If the scheduled run is late or red, suspend any exception and identify the first bad integration before resuming. |

**Batching criterion.** Merge a sequence together when its intermediate steps are private, each is reviewable, the steps share a single acceptance demonstration and no other builder needs an intermediate contract. Split at a usable interface, a migration, a separate rollback decision, a change of risk such as new simulation behavior, or an independent consumer waiting for it. A large unreadable diff is itself grounds to split. Keep the step commits and reader notes even when there is one combined gate. Do not stack unrelated candidates merely to fill a runner.

**Example of the naming rule.** A burial change should at least run the changed case and `tests/test_health.py` with slow tests enabled, plus callers that surface the result in the report or orders. The reader should challenge the list of callers. A viewer change has an explicit minimum in D. A test selection map cannot yet safely name the last relevant caller of an arbitrary simulation change.

**Ten-candidate decision.** Compare with the previous ten similar candidates where records exist. Retain per-candidate timestamps for work ready, name, dispatch, first runner start, last required shard start, first failure and final required result, plus builder minutes waiting, number of reruns, and which check caught each defect first. Separate median and 90th percentile elapsed times from worker-seconds. Keep A if median time from work ready to accepted tree falls, late failures stay within the rule above and no required result is lost. If workloads differ too much, publish the raw observations and extend the trial. Continue the lead's queue discipline. Avoid dispatching a second whole run while the first is still waiting for its heavy shards to start.

## B · May · A deliberately narrow exception for viewer work

**Measured.** The three files in Report 1 used 52.5% of recorded Linux case time. Moving whole files would remove many unrelated checks. The following eight functions account for 62 specific slow cases and **23,667.257 of 87,801.46 recorded seconds** in [whole run 276](https://github.com/PlasmeticRaven/FreeSail/actions/runs/50238549070). That is 26.96% or 6.57 worker-hours per eligible run. The other cases still account for 17.82 hours. The busiest shard by summed case time would change from 16,728.917 to 11,855.094 seconds if all other times and assignments held. Neither quantity is elapsed time. Use Appendix 2 to reproduce the sums.

| Test file under `tests/` and line | Exact function after `test_truth_` | Cases | Linux seconds |
|---|---|---:|---:|
| test_mends_126.py:1466 | `7_779_b_her_spar_carried_away_she_does_no_worse_than_the_trunk_on_passage` | 28 | 11,365.213 |
| test_trials_144.py:2430 | `7_923_every_situation_runs_to_its_end_twice_the_same` | 28 | 8,743.649 |
| test_known_truths.py:14090 | `7_294_the_frigate_sails_from_gibraltar_to_port_mahon_by_her_short_book` | 1 | 1,056.769 |
| test_known_truths.py:17900 | `7_499_the_frigate_sails_from_port_mahon_to_tarragonas_road_by_her_short_book` | 1 | 388.913 |
| test_known_truths.py:18283 | `7_519_the_frigate_sails_from_port_mahon_to_the_fort_genois_by_her_short_book` | 1 | 678.077 |
| test_known_truths.py:18333 | `7_519_bona_anchors_at_seed_7_with_all_hands_called_before_the_mile` | 1 | 554.910 |
| test_known_truths.py:19383 | `7_539_the_frigate_sails_from_valletta_through_the_faro_to_palermo` | 1 | 477.460 |
| test_known_truths.py:20068 | `7_559_the_brig_from_gibraltar_heaves_to_off_mogador_by_her_short_book` | 1 | 402.266 |

Use every parameter of those exact functions. Keep the other 7-519 at line 18447 and the other 7-779 checks. Keep both runs inside every regatta case. The abbreviated names in Appendix 2 search the archived XML only. For a real gate compare complete collected node IDs against a reviewed manifest including parameters. My local collection found 62 slow and zero marked as grouped. Recheck membership and fixture groups on each candidate (`tests/conftest.py:1264–1317`).

**Proposed mapping if separately authorized**

1. Compare the staged tree with its exact accepted parent and also with the last fully green integration. Use `git diff --no-renames --name-status -z BASE CANDIDATE` for each. Require both bases to be known ancestors. Inspect the union of paths including both ends of moves. Allow only modifications to existing ordinary files. Any uncertainty, additions, deletions, moves, mode changes, changed test inventory or mixed area means full.
2. A viewer candidate must change at least one of `client/shipgl.js`, `client/shipview.js`, `client/projection.js`, `client/painter.js`, `client/painter.html`, `client/style.css`. Only the five test files listed in D may accompany it. The reader must confirm the change is confined to presentation. Changes to commands, wire formats, game inputs, assets supplied to the simulation or shared dependencies get the whole run even within these paths.
3. For that class alone, all current required checks remain except the 62 listed cases. Every other product path requires all 62, including any change under `freesail/`, ship or scenario data, tools, timing, saves, orders, stations, server, dependencies, workflows and shared fixtures. An unknown path always selects the whole suite. Never break a fixture group to make the count fit.
4. Record every deferred ID against the integrated hash. Check that the complete collected set is the disjoint union of required and deferred IDs. A missing manifest, stale ID or unexpected result blocks the exception. No marking a failure skipped or changing an assertion. A nightly run must cover outstanding changes. A cut runs everything even if the last night was green.

**What would the challenge have missed?** All 100 historical mutations are in `freesail/`. This mapping gives all 100 the full run. Even forcing the split over that sample removes zero of 66 distinct named tests for the 72 confirmed fast catches and neither slow catch M009 nor M054 (`docs/dev/census/byhand.csv:4–5`). That is zero known lost catches by ID. **The sample contains zero eligible viewer changes.** It supplies no evidence of the safety of a viewer exception. The remaining 26 copies receive no credit here. Nor does a list of first failures expose every test that would fail. M086 below illustrates a surprising dependency.

**Why wait.** During A, log the would-be choice while running everything. Require ten *eligible* full comparisons, even if this takes longer than ten gates, and exercise negative examples for renames, mixed diffs, a missing manifest, a changed fixture and a changed situation. Include a deliberately broken viewer on a disposable copy and verify that retained tests fail. A single failure unique to deferred checks suspends the proposal. Compare estimated elapsed savings with the cost of the follow-up run. If only one eligible merge occurs per night, a second full pass can increase total work. If the exception is rarely useful, drop it. The owner's decision is whether any interval of reduced assurance on trunk is acceptable.

## C · Should · Choose the early check by faults it has exposed

**Measured locally.** The 63 case IDs generated by Appendix 1 passed together on four Windows workers in **82.92 seconds**. The selection keeps a named witness for 69 of 72 historical fast catches, including nine of the twelve missed by a five-second cutoff. Three extra cases would take the archived Linux sum from 506.964 to 1,320.706 seconds. Long tests are valuable. The question here is how soon a builder can receive a useful warning.

| Archived environment | 63 summed seconds | 66 summed seconds | 63 on four workers, simulated seconds |
|---|---:|---:|---:|
| Linux, whole 276 | 506.964 | 1,320.706 | 126.779 |
| Linux, fast | 555.132 | 1,782.328 | 138.830 |
| Windows, fast | 514.312 | 1,659.387 | 128.619 |

**Cloud estimate.** With each larger case assigned first to the least occupied of four workers, those samples suggest roughly 127–139 seconds of test work. Fixture reuse, grouping, interpreter and browser startup, throttling and scheduling can all change this. I did not dispatch a workflow. Time the Appendix 1 invocation once on an otherwise idle four-worker Linux runner, then under ordinary load. Record command start to exit separately from queue and environment setup. Use a proposed five-minute 90th percentile target across ten runs. If slower, move the expensive checks to their subsystem's naming step after demonstrating an equally sensitive early check. Avoid adding a blocking job ahead of every shard.

**Historical comparison.** The census used changed copies of `82053599f235bc02b8d94ecf09f7160a232e3287`. See `docs/dev/census/confirm.csv:1–2`, `trial-under5.csv:1–2`, `trial-under5-m081.csv:3`, `byhand-m075.csv:3` and `readers/E-survivors.md:280`. Use the confirmed tests and the two hand confirmations. The cases for M030, M033, M042, M043, M075, M081, M091, M093 and M095 remain. The three below have no credited early witness. This is a retrospective fit to the same examples used to choose the tests. It cannot measure sensitivity to future faults. Track newly found defects separately and add their smallest useful regressions.

### Three direct checks to submit for review

**Measured in memory on Windows.** I applied the three individual changes from `docs/dev/census/mutants.csv:50,53,88` to the corresponding functions and exercised each in fresh state. Each original passed once. Each changed function failed twice. Appendix 3 gives the exact probes. No tracked source changed. Retain all three original journeys. The probes can be reviewed as additional tests, with proper fixtures and public entry points where practical.

| Copy | Why it matters | Existing witness and its Linux seconds | Direct baseline seconds |
|---|---|---|---:|
| M048 | The human who dies must receive the notice even when no other holder is present. `freesail/crew/health.py:378` | Water deaths over days, `tests/test_health.py:184`, 387.563 | 3.468 |
| M051 | Quarters must defer automatic burial while preserving an express order. `freesail/crew/health.py:964` | Morning report, `tests/test_health.py:213`, 221.569 | 0.616 |
| M086 | A distant vessel hauling lines must be readable through the glass. `freesail/world/lookout.py:2513`, formerly 2189, column 35 | Officer suppressing repeat reports, `tests/test_known_truths.py:20674`, 204.610 | 0.018 |

The direct times exclude imports and reuse one interpreter. A second invocation from the completed appendix returned the same outcomes with baseline times 6.608, 1.148 and 0.039 seconds. Timing alone would put M048 on opposite sides of a five-second threshold on this one machine. These are small samples. The last case is particularly useful. A check on an officer repeating a message detected an indexing error in fishing observations. Inferring a safe subset from test names alone would be a mistake. The probes demonstrate three behaviors. Equivalence to the long tests remains unproven.

## D · Must · Bound the two current exceptions

**Viewer.** Keep the agreed single builder whole run at step 9 and the lead's staged whole run. An expected first failure is a budget for repair. Require a green corrected candidate. Note 2 (`docs/dev/ReviewerNotes.md:37`) waives intermediate whole runs. It does not say there were no checks. I did not audit the builder's logs.

For each step run the changed behavior and a small working example. Keep the switch, loss of graphics context and fallback checks (`tests/test_ship_gl.py:196,532,588`). When geometry changes, run a representative affected pose in daylight and darkness and the corresponding depth case (line 362 and `tests/test_ship_gl_depth.py:699`). For painter changes demonstrate two independent hulls (`tests/test_painter.py:336`) and the affected picture path (`tests/test_pictures.py:250,379`). Run the full five-file set at a rendering interface change or before naming, with browser prerequisites present. Count any required browser case that cannot run as missing evidence. The whole step 9 pass can supply this if it actually executes them.

**Measured selection error if the default command is used.** Across the five files below the default selection leaves out 48 of 1,652 cases. Appendix 4 reproduces this directly. A command naming the right file can still miss the very case being repaired. If a defect crosses a step, move the specific regression to the first step where it can be observed.

**Tests and documents.** The exception at `docs/dev/ReviewerNotes.md:38` is too broad if applied by extension. A test can remove a safeguard while everything remaining passes. A document can be an input (`tests/test_primer.py:350,358,383`). I recommend these distinctions.

| Change | Minimum requirement | Evidence the exception failed |
|---|---|---|
| Pure review prose or planning notes with no runtime, build or test reader | One reader, check paths, links and factual claims. Verify no consumer. | A reader, fixture or distribution step consumes it. Route to that product's checks. |
| Primer, scenario instructions, served text, generated inputs or an ambiguous document | Treat as product work. Run its consuming tests including slow cases. Keep the staged gate. | A changed example fails to parse or a downstream reader changes behavior. Add that consumer explicitly. |
| Isolated test addition or local repair | Independent reader, compare collected IDs before and after, run the whole affected file with slow tests available and any shared group. Run pace separately if affected. Demonstrate a relevant defect still fails. For timing repairs compare old and new under the reported load and on the affected platform. | Any unexplained loss of cases, widened tolerance, new skip, dependency on order, or loss of the negative example blocks the exception. A full green suite alone cannot justify a weaker test. |
| Collection, fixtures shared across files, markers, sharding, guard, workflows, removal or changed meaning of a test | Review as infrastructure with two readers, exercise deliberately wrong inputs and compare expected versus observed IDs and outcomes. Run the full staged gate. When changing the gate, verify it from an independent known-good check. | Missing slow steps or an always-false guard can give green results. Reapply the negative examples in Report 1 §2 and include the slow step and conditional guards identified in Note 2 line 36. |

For example, `python -m pytest -n 4 -p no:cacheprovider --slow -m "not pace" tests/test_pictures.py` requests the functional cases in that file. Inspect outcomes, including skips. I have not certified the pending repair to fault 139 or either bridge repair here.

## Reproduction and limits

The local checkout was `d22bbf417c5026398f35c7616d811d04669ccac8`, the first report on the earlier tree. I read the newer trunk separately. The census files and the selected test bodies were unchanged. The trunk also changed the world fingerprint and collection entries, so the local result is not certification of the new trunk. I did not run the full Windows tier, re-run the 100 changed copies, verify all transitive dependencies or test a shipping implementation of B. The Windows picture repair, full Windows comparison and station study from Note 1 remain separate work.

All Python blocks run from the repository root in the project's test environment. In PowerShell put the indicated block or combined blocks between a line containing `@'` and a line containing `'@ | python -B -X utf8 -`. I used the environment's Python executable directly. Outputs below are selected lines. To inspect current practice and the two source differences from the local tree, run in a checkout containing both commits.

```powershell
$trunk = '11a482334c94af72399c3fd1b6edde6e74e2e658'
git show "${trunk}:docs/dev/ReviewerNotes.md" | Select-Object -Skip 34 -First 10
git show "${trunk}:docs/gates/README.md" | Select-String 'The suite counted once' -Context 0,10
git diff --stat d22bbf417c5026398f35c7616d811d04669ccac8 $trunk -- docs/dev/census freesail/core/world.py tests/conftest.py
```

The diff printed `2 files changed, 13 insertions(+), 4 deletions(-)` for `freesail/core/world.py` and `tests/conftest.py` alone. The guide reports 10,997 fast, 12,104 functional, 1,107 remaining after a fast pass, and 16 pace. Those figures are from the guide. Do not hard-code them as future thresholds.

### Appendix 1 · Exact early selection and execution

This is the exact ID list expressed as a reproducible selection from the checked-in data. Print `sorted(early)` to inspect the 63 IDs. Freeze the reviewed IDs for a trial and fail on missing or renamed cases. Do not silently regenerate the list as the census changes.

```python
from pathlib import Path
import csv
def table(name):
    with open("docs/dev/census/"+name+".csv", encoding="utf-8") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))
C = {r["id"]:r["test"] for r in table("confirm") if r["verdict"]=="confirmed"}
for name in ("byhand-m075", "byhand"):
    r = table(name)[0]
    C[r["id"]] = r["test"]
all_ids = set(C.values())
early = {v for k,v in C.items() if k not in {"M048","M051","M086"}}
assert (len(C),len(all_ids),len(early)) == (72,66,63)
m = table("mutants")
slow = {r["test"] for r in table("byhand") if r["id"] in {"M009","M054"}}
print(len(m), sum(r["file"].startswith("freesail/") for r in m), len(slow))
print(len(C), len(all_ids), len(early), sum(v in early for v in C.values()))
```

```text
100 100 2
72 66 63 69
```

Append the next block to the selection to run it. The two count lines above were verified separately.

```python
import subprocess, sys
raise SystemExit(subprocess.call([sys.executable, "-B", "-m", "pytest", "-n", "4",
    "-p", "no:cacheprovider", "--durations=8", "-rfEs", *sorted(early)]))
```

```text
xdist groups: 2 whole on one worker, 0 split; ids given their group's suffix by tests/conftest.py: 2
63 passed in 82.92s (0:01:22)
```

### Appendix 2 · Archived costs and mapping

Append this to the selection in Appendix 1 instead of the pytest invocation. Requires the GitHub CLI with read access to Actions artifacts while retained. The first six archives are Linux whole run 276 at `724d7953e1782a37b0cf0f326520df3d11f52fca`. The next two sets of three are [Linux and Windows fast shards](https://github.com/PlasmeticRaven/FreeSail/actions/runs/50258489848) at `3f57d99be99af056c2bb0c212729a8de80a28734`. The calculation checks uniqueness and the presence of every credited fast witness. It sums JUnit case times, including any setup and teardown attributed to a case.

```python
import io, subprocess, zipfile
from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree as ET

def read(i):
    url = f"repos/PlasmeticRaven/FreeSail/actions/artifacts/{i}/zip"
    data = subprocess.check_output(["gh","api",url])
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        f, = [f for f in z.infolist() if f.filename.endswith(".xml")]
        assert f.file_size < 12000000
        root = ET.fromstring(z.read(f))
    result = []
    for e in root.iter("testcase"):
        cls = e.get("classname")
        name = e.get("name").replace(chr(92)*2,"/")
        if "@" in cls:
            cls, name = cls.split("@")[0].rsplit(".",1)
        key = cls.replace("tests.","tests/",1)+".py::"+name.split("@")[0]
        result.append((key, round(float(e.get("time"))*1000), len(e)==0))
    return result

families = ("test_mends_126.py::test_truth_7_779_b_her_spar_",
    "test_trials_144.py::test_truth_7_923_", "test_known_truths.py::test_truth_7_294_",
    "test_known_truths.py::test_truth_7_499_", "test_known_truths.py::test_truth_7_519_the_frigate_",
    "test_known_truths.py::test_truth_7_519_bona_anchors_at_seed_7_",
    "test_known_truths.py::test_truth_7_539_", "test_known_truths.py::test_truth_7_559_")
def measure(ids, full):
    with ThreadPoolExecutor(3) as pool:
        parts = list(pool.map(read,ids))
        rows = sum(parts, [])
    times = {k:t for k,t,ok in rows if ok}
    assert len(rows)==len(set(k for k,t,ok in rows))
    assert all_ids <= times.keys(), sorted(all_ids - times.keys())
    def cost(group):
        return len(group), round(sum(times[k] for k in group)/1000,3)
    print("rows",len(rows), "early",cost(early),"all",cost(all_ids))
    bins = [0]*4
    for t in sorted((times[k] for k in early),reverse=True):
        bins[bins.index(min(bins))] += t
    print("four workers, longest first",max(bins)/1000)
    if full:
        moved = set()
        for p in families:
            part = {k for k in times if k.startswith("tests/"+p)}
            print(p,cost(part))
            moved.update(part)
        print("conditional",cost(moved),"overlap",len(all_ids & moved))
        print("unchanged case hours",round((sum(t for k,t,ok in rows if k not in moved))/3600000,2))
        for i,part in zip(ids,parts):
            print(i, round(sum(t for k,t,ok in part)/1000,3),
                  round(sum(t for k,t,ok in part if k not in moved)/1000,3))
        for i in sorted(missed):
            print(i, C[i] in early, times[C[i]]/1000)
missed = {r["id"] for r in table("trial-under5") if r["verdict"]!="killed"} | {"M075","M081"}
measure([17213840904,17212910843,17209141571,17209034697,17208966106,17208702896],True)
measure([17213788809,17213575499,17212089821],False)
measure([17214586164,17214136274,17213149149],False)
```

```text
rows 11769 early (63, 506.964) all (66, 1320.706)
four workers, longest first 126.779
test_mends_126.py::test_truth_7_779_b_her_spar_ (28, 11365.213)
test_trials_144.py::test_truth_7_923_ (28, 8743.649)
test_known_truths.py::test_truth_7_294_ (1, 1056.769)
test_known_truths.py::test_truth_7_499_ (1, 388.913)
test_known_truths.py::test_truth_7_519_the_frigate_ (1, 678.077)
test_known_truths.py::test_truth_7_519_bona_anchors_at_seed_7_ (1, 554.91)
test_known_truths.py::test_truth_7_539_ (1, 477.46)
test_known_truths.py::test_truth_7_559_ (1, 402.266)
conditional (62, 23667.257) overlap 0
unchanged case hours 17.82
17213840904 16728.917 11579.447
17212910843 16641.533 10628.477
17209141571 11579.192 9627.686
17209034697 12602.847 9448.784
17208966106 15931.195 11855.094
17208702896 14317.777 10994.716
M030 True 13.217
M033 True 27.307
M042 True 48.252
M043 True 61.951
M048 False 387.563
M051 False 221.569
M075 True 19.464
M081 True 27.298
M086 False 204.61
M091 True 76.489
M093 True 45.169
M095 True 19.75
rows 10804 early (63, 555.132) all (66, 1782.328)
four workers, longest first 138.83
rows 10804 early (63, 514.312) all (66, 1659.387)
four workers, longest first 128.619
```

### Appendix 3 · Three in-memory challenges

Run separately on the reviewed, trusted checkout with assertions enabled. Each replacement affects one function for the duration of that check. No files are rewritten.

```python
import inspect, textwrap, time
from types import SimpleNamespace as NS
from unittest.mock import patch
import tests.test_health as t
from freesail.crew.health import Health
from freesail.world import lookout

def notice():
    w = t._world(t.CUTTER)
    told = []
    w.needs.listen(told.append)
    c = w.people.captain
    t._hit(w, w.ship.extra["crew"].by_id[c.sailor_id], killed=True, how="a musket ball")
    assert c.dead and any("You are killed" in e.text for e in told)

def burial():
    w = t._world(t.FRIGATE)
    w.submit("beat to quarters")
    w.run(120)
    man, = t._fit_men(w, 1)
    t._hit(w, man, killed=True, how="a round shot")
    assert w.ship.extra["quarters"].at_quarters
    assert w.health._bury(w.clock.tick, False) is None
    assert w.health._bury(w.clock.tick, True) is not None

def glass():
    v = NS(plan=[], _wind_at=lambda w:(270.,10.), heading_deg=90., sail_state="plain sail",
           fishing=NS(out=None, far_phase="haul:lines"))
    assert "hauling the lines" in lookout._glass_far(None, v)["words"]

for i, check, obj, key, old, new in [
    ("M048", notice, Health, "_station_killed", "and keeper is not None:", "and keeper is None:"),
    ("M051", burial, Health, "_bury", "if not by_order and quarters", "if by_order and quarters"),
    ("M086", glass, lookout, "_glass_far", 'phase.split(":", 1)[1]', 'phase.split(":", 1)[2]')]:
    fn = getattr(obj, key)
    src = textwrap.dedent(inspect.getsource(fn))
    assert src.count(old)==1
    ns = {}
    exec("from __future__ import annotations\n"+src.replace(old,new), fn.__globals__, ns)
    start = time.perf_counter()
    check()
    print(i, "pass", round(time.perf_counter()-start,3))
    with patch.object(obj,key,ns[key]):
        for repeat in range(2):
            try:
                check()
            except (AssertionError, IndexError) as e:
                print(i, type(e).__name__)
            else:
                raise RuntimeError(i+" survived")
```

```text
M048 pass 3.468
M048 AssertionError
M048 AssertionError
M051 pass 0.616
M051 AssertionError
M051 AssertionError
M086 pass 0.018
M086 IndexError
M086 IndexError
```

### Appendix 4 · Confirm collection without running the cases

Run each block separately. For the viewer comparison repeat the second block with the single argument `"--slow",` removed. I piped the output through `Select-Object -Last 6` or `Select-Object -Last 4`.

```python
families = ("test_mends_126.py::test_truth_7_779_b_her_spar_",
    "test_trials_144.py::test_truth_7_923_", "test_known_truths.py::test_truth_7_294_",
    "test_known_truths.py::test_truth_7_499_", "test_known_truths.py::test_truth_7_519_the_frigate_",
    "test_known_truths.py::test_truth_7_519_bona_anchors_at_seed_7_",
    "test_known_truths.py::test_truth_7_539_", "test_known_truths.py::test_truth_7_559_")
import pytest
class Count:
    def pytest_collection_finish(self,session):
        selected = [t for t in session.items if t.nodeid.startswith(tuple("tests/"+p for p in families))]
        print("found",len(selected),"slow",sum(bool(t.get_closest_marker("slow")) for t in selected),
              "grouped",sum(bool(t.get_closest_marker("xdist_group")) for t in selected))
raise SystemExit(pytest.main(["--collect-only","--slow","-m","not pace","-p","no:cacheprovider",
    "tests/test_mends_126.py","tests/test_trials_144.py","tests/test_known_truths.py"],plugins=[Count()]))
```

```text
found 62 slow 62 grouped 0
1048/1061 tests collected (13 deselected) in 1.37s
```

```python
import pytest
class Count:
    def pytest_collection_finish(self,session):
        print("selected",len(session.items),"slow",sum(bool(t.get_closest_marker("slow")) for t in session.items))
raise SystemExit(pytest.main(["--collect-only","--slow","-m","not pace","-p","no:cacheprovider",
    "tests/test_ship_gl.py","tests/test_ship_gl_depth.py","tests/test_painter.py",
    "tests/test_pictures.py","tests/test_view_geometry.py"],plugins=[Count()]))
```

```text
selected 1652 slow 48
1652 tests collected in 7.92s
selected 1604 slow 0
1604/1652 tests collected (48 deselected) in 7.37s
```
