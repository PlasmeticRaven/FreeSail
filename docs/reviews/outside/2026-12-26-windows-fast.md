Trunk read `dc7fd3ac4295ce84da52e58c7c6eeec37ea31f5b`<br>
Windows 11 Home, build 26300, CPython 3.11.16, 24 physical cores, 32 logical processors<br>
26 December 2026, 15:17:11 UTC · the outside reviewer · Note 7, final Windows timing

# Report 9 · Windows fast tier in 167 minutes

**RED. All 35 failures were Windows error 1314 at symbolic link creation.** Each failed again when run alone. No test process died. In a separate experiment, 34 of the same tests passed with ordinary copies of their fixture directories. The remaining test actually requires a link. That distinction is the first thing I would act on.

[Report 7](2026-12-26-two-bodies.md) covers the ship handoffs, the twenty cases and a short Windows selection. [Report 8](2026-12-26-windows-launcher.md) covers launch, lock, Ctrl+C and an independent privacy fault. This completes the pending timing there.

## Measured run

Launcher `b0eacad11bcc94dbd71dc9f8631d424cc9a3eb94` in its own checkout. From Command Prompt with the existing pinned 3.11.16 environment selected for `py`, I ran the following.

~~~text
py tools\windows_tests.py dc7fd3ac4295ce84da52e58c7c6eeec37ea31f5b

FREESAIL WINDOWS TESTS: RED
Version: dc7fd3ac42 (by its number)
Python: 3.11.16
Tests: the fast tests, in 167 minutes
Collected: 13600, answered for: 13600
Passed: 13335 (229 not run on this PC, 1 known and expected to fail)
Failed: 35
~~~

Exit 1. Four concurrent jobs. The dated whole log was created at 12:29:23 UTC, the short result at 15:16:28 UTC. That interval is 2 h 47 min 05 s, excluding preflight. The machine was in use, including other review checks. No idle baseline. On the newer command use `--at-once 4` to match the concurrency. On this machine the newer default would choose 16. I have no 16-worker timing.

The first pass had 333 jobs, with 321 exit 0, eight exit 5 with only deselections and four exit 1. Then 35 separate retries exited 1. The final picture check passed in 19.91 s. Afterward the scratch folder and its Git worktree entry were gone. The lock file remained and could be locked again. The dated folder held only the private log and short result. Neither file is attached. A direct scan found no literal profile or account name in this particular short result. The synthetic disclosure in Report 8 remains reproducible on the two versions tested there.

## Must · Separate setup from what the test proves

**Measured.** The four files and their counts were identical in both passes. `git diff --stat dc7fd3ac 8df8d8d8 -- tests/test_heights.py tests/test_coast_in_sight.py tests/test_checkpoint_rulings.py tests/test_downloads.py` produced no output. I did not run that later trunk.

| File at tested trunk | Failures per pass | What the link does |
|---|---:|---|
| `tests/test_heights.py:1252–1255` | 24 | Supplies unmodified chart layers beside a private copy of the layer deliberately damaged. |
| `tests/test_checkpoint_rulings.py:97` | 8 | Supplies game data to a temporary tree where a class is added. |
| `tests/test_coast_in_sight.py:1060` | 2 | Supplies chart layers for the damaged-tile fallback check. |
| `tests/test_downloads.py:957–965` | 1 | A tracked file link is the very thing the distributor must refuse before copying. |

This PowerShell probe runs without the game and prints no local path. I ran it in the same ordinary account.

~~~powershell
@'
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as temp:
    base = Path(temp)
    for is_dir in (True, False):
        target = base / ("tree" if is_dir else "file")
        target.mkdir() if is_dir else target.touch()
        try:
            (base / (target.name + "-link")).symlink_to(target, target_is_directory=is_dir)
        except OSError as exc:
            print(target.name, exc.winerror)
        else:
            print(target.name, "created")
'@ | python -B -
tree 1314
file 1314
~~~

**Should · Fix the first 34 at setup.** A small helper can supply a private directory copy when Windows refuses directory links for lack of privilege. Catch the specific failure, keep unrelated errors visible, and retain all assertions. Measure disk use before making a fresh large copy for every parameter in parallel. Keep the deliberately modified layers private. The experiment below is evidence for the fallback, not a proposed global patch.

**Must · Keep the last check real.** The refusal check never reached the packager. A normal file would remove the property under test. Keep a link-capable check in the gate. Have Windows preflight explain the missing capability and identify the exact verification still outstanding. Do not silently count it as a pass. I made no privilege or machine configuration change. I did not establish that this test would pass on link-capable Windows.

### Independent control for the 34

From the tested trunk I ran this in a separate process. Only directory links from the temporary fixture area to the game's data tree were replaced in memory by private copies. The selected tests and all their assertions ran. The stock launcher, its checkout and its retries were untouched. The override clears the project's quiet and distribution options for this single-process diagnostic.

~~~powershell
@'
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pytest

real = Path.symlink_to
data = Path("data").resolve()

with TemporaryDirectory() as temp:
    def fixture(link, target, *args, **kwargs):
        src = Path(target).resolve()
        if (link.resolve().is_relative_to(Path(temp).resolve())
                and src.is_relative_to(data) and src.is_dir()):
            copytree(src, link)
            return
        return real(link, target, *args, **kwargs)

    with patch.object(Path, "symlink_to", fixture):
        status = pytest.main([
            "-o", "addopts=", "-q", "--tb=line", "--basetemp", str(Path(temp)/"work"),
            "tests/test_checkpoint_rulings.py", "tests/test_heights.py",
            "tests/test_coast_in_sight.py", "-k",
            "a_new_class_nobody_ruled_on or damaged_or_missing_heights_tile or "
            "a_listed_heights_tile_is_checked or a_damaged_heights_tile",
        ])
    raise SystemExit(status)
'@ | python -B -X utf8 -
34 passed, 117 deselected in 259.05s (0:04:19)
~~~

## Should · Refresh the timing table before increasing concurrency

**Measured.** The longest individual job, `tests/test_visitor_ashore.py`, took 1,216.11 s, with 44 passes and 7 deselections. It ranked **330th of 333** and finished last. Its temporary job directory was created at 14:54:12 UTC. At 14:59:18 UTC the other 332 had already finished. For roughly the last fifteen minutes of that first pass three slots were unused. The job had no timing entry. At `tools/windows_tests.py:682–700` the launcher assigns an absent entry zero cost, sorts descending and gives that file one part.

In the launcher's checkout, set `GAME` to the tested game root. The count and rank below use that checkout's own Windows test line.

~~~powershell
rg -c 'test_visitor_ashore' "$env:GAME/tests/timings.csv"
# No matches
python -B -c "from tools import windows_tests as w; import os; t=w.Path(os.environ['GAME']); j=w.jobs_of(t,w.github_lines(t,False)[0]); print(len(j),[(i,x.parts) for i,x in enumerate(j,1) if 'visitor_ashore' in x.what])"
333 [(330, 1)]
~~~

**Inferred.** Put newly measured expensive files into the existing timing census. Until the census catches up, reserve an early slot for untimed files. Do not promise fifteen minutes saved. Moving work changes contention. For total cost, the largest aggregate remains `test_known_truths.py` at 8,577.40 of 36,049.39 summed pytest seconds, about 24%. These sums overlap across workers. The visitor file matters for the finish time even though it ranks only fourth in aggregate time.

### Recount locally without printing a path or test parameter

From the launcher's root, with only this run in its results folder, I used the following on the private log. The slice boundaries are specific to this run. The last group is the separate picture check. Times are sums of pytest's printed durations, excluding process startup.

~~~powershell
@'
from pathlib import Path
from collections import Counter
import re

s = next(Path("windows-tests").glob("*/whole-log.txt")).read_text(encoding="utf-8")
jobs = re.split(r"\n> (?=tests/)", s)[1:]
for group in (jobs[:333], jobs[333:368], jobs[368:]):
    codes, errors, times = Counter(), Counter(), Counter()
    for job in group:
        name = re.match(r"tests/([^ :]+\.py)", job)[1]
        codes[int(re.search(r"\[ended with (-?\d+)\]", job)[1])] += 1
        if "WinError 1314" in job:
            errors[name] += job.count("WinError 1314")
        times[name] += float(re.findall(r" in ([0-9.]+)s\b", job)[-1])
    print(len(group), dict(codes), dict(errors))
    print(round(sum(times.values()), 2), [(k, round(v, 2)) for k,v in times.most_common(4)])
'@ | python -B -
333 {0: 321, 5: 8, 1: 4} {'test_downloads.py': 1, 'test_heights.py': 24, 'test_checkpoint_rulings.py': 8, 'test_coast_in_sight.py': 2}
36049.39 [('test_known_truths.py', 8577.4), ('test_primer.py', 2569.63), ('test_view_geometry.py', 1397.59), ('test_visitor_ashore.py', 1216.11)]
35 {1: 35} {'test_checkpoint_rulings.py': 8, 'test_coast_in_sight.py': 2, 'test_downloads.py': 1, 'test_heights.py': 24}
74.82 [('test_heights.py', 45.13), ('test_checkpoint_rulings.py', 15.87), ('test_coast_in_sight.py', 13.45), ('test_downloads.py', 0.37)]
1 {0: 1} {}
19.91 [('test_picture_gl.py', 19.91)]
~~~

The result supports a four-worker reference run on this installation. It does not identify the cause of earlier process deaths, compare Python versions, show what Linux would do on this exact hash, certify the slow tier or establish the best concurrency. No permission changes, skipped checks added, test edits or production changes.
