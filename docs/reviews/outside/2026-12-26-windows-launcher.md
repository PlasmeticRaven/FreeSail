Trunk read `dc7fd3ac4295ce84da52e58c7c6eeec37ea31f5b`<br>
Windows 11 Home, build 26300, CPython 3.11.16, 24 physical cores, 32 logical processors<br>
26 December 2026, 12:48:01 UTC · the outside reviewer · Note 7, question 2

# Report 8 · Windows launcher on the owner's machine

**The short result can disclose the home folder name.** I recovered a synthetic name on both launcher revisions. Please withdraw the promise that the short result can always be forwarded until that is fixed. The normal Windows lock, interruption and cleanup behaved well. No private log, profile, path, save or game transcript is included here.

| What ran | Launcher revision | Game |
|---|---|---|
| Real fast command, no worker option | `b0eacad11bcc94dbd71dc9f8631d424cc9a3eb94` | Trunk at the head of this report, four concurrent jobs |
| Isolated console, lock, failed tests, cleanup, privacy, launcher's own tests | That revision and `42f79bc5dabfc86fb083b582cc3d328b9aec5665` | Disposable fixture from each revision |

The second launcher arrived after the long run started. The trunk advanced to `7c6b3c1779acfd7de95b075d4a86ec02759bf45f` with the same ship folds and Note 7. All launcher line numbers below are for `42f79bc5`. Measurements for the first revision are labelled. I am sending the privacy finding while the real tier runs. At 12:47:17 UTC ten jobs had ended, each with exit 0. This is progress only.

## Must · Keep arbitrary parameter text out of the shareable result

**Measured.** The failure requires a test id containing a transformed local name. This is evidence of a route into the file. I have no evidence that a real name went out. The tiny check below also runs without a Windows console. From the launcher root, in PowerShell:

~~~powershell
@'
from pathlib import Path
from tools.windows_tests import Scrubber
s = Scrubber([], Path("\u00c5land"))
for x in ["\u00c5land", "\u00e5land"]:
    escaped = x.encode("unicode_escape").decode()
    print(escaped in s(s.test("tests/test_a.py::test_b[" + escaped + "]")))
'@ | python -B -
False
True
~~~

These are invented inputs. The first spelling was removed. The lowercased spelling survived. The full check below actually passes a planted home through Windows path normalisation, two failing parameterised tests, retry and the written short result. It prints only whether the strings can be recovered.

**Read.** `tools/windows_tests.py:586–633` expands Unicode normal forms and escaped forms, then matches without regard to case. Lowercasing an accented capital *before* encoding produces different hexadecimal digits. Case-insensitive matching after encoding cannot reverse that change. Lines 649–680 include the test id and 954–957 scrub the result again with the same rules. On `b0eacad1` see 583–630 and 932–936.

**Recommendation.** For the lines intended for forwarding, emit the tested commit, verdict, counts, Python, worker count, elapsed time and a repository-relative test location with a parameter ordinal. Keep raw ids, arbitrary text, local branch labels and failure output in the private log. For generated names where the static location cannot be established, give a file and case number. The ordinal must be stable through the retry. Pin the original, normalised and escaped variants in a test. Adding lower and upper spellings before escape is a useful immediate patch. It does not guarantee that every possible representation of a name is safe.

## Should · Keep the interruption and lock checks native

**Measured.** Run [windows_checks.py](windows_checks.py) from each launcher checkout in its test environment. Set `REVIEW` to this report's folder. It uses the existing local fixture (`tests/test_windows_tests.py:271` on the second revision). Its remote is a temporary repository. It puts a controller in a fresh hidden Windows console, checks that it is alone before starting the test, starts the actual command through `cmd.exe /d /c py tools\windows_tests.py HEAD`, tries a second copy and delivers the console's Ctrl+C event while a test is in progress. It never addresses a shared console. A following run uses the current folder and a synthetic profile.

~~~text
python -B -X utf8 "$env:REVIEW/windows_checks.py"
second exit 2 busy True
cmd exit 130 stop message True seconds 0.5
console empty except controller True
relocked True scratch False trees 1
whole 1 short 0
original recoverable False
normalised recoverable True
normal scratch False
~~~

That is the second launcher. The first gave the same answers with 0.6 s. I also tried a second invocation from the active long run's checkout. It refused with “The tests are running already, in another window: one run at a time.”

**Read.** `tools/windows_tests.py:369–420,760–797,988–996`. The byte lock releases. A remaining `running.lock` is normal. The interrupted run left its dated private log, no short verdict, one original worktree and no sibling scratch folder. The subsequent ordinary failure also removed its scratch folder. The empty-console observation covers attached processes. It cannot exclude detached descendants. This did not test a power loss, terminal window closure, or lock contention between two different checkout roots.

## Should · State the Python prerequisite and the actual number of workers

**Measured.** A normal Command Prompt can start it. The default interpreter on this PC cannot run the pinned suite as installed. In the launcher checkout:

~~~text
py -V
Python 3.12.0
py -B -c "from tools import windows_tests as w; print(w.missing(w.ROOT, w._installed))"
['pytest==9.2.0', 'pytest-xdist==3.9.0', 'pytest-timeout==2.4.0', 'pluggy==1.7.0']
~~~

The same check in the existing 3.11.16 environment returned `[]`. No packages installed. This checks the packages, not the suitability of all Python 3.12 installations. See `tools/windows_tests.py:435–456,912–920`. I selected that virtual environment for `py` and ran the following through Command Prompt on the first launcher. Its detached copy resolved to the exact hash below.

~~~text
py tools\windows_tests.py dc7fd3ac4295ce84da52e58c7c6eeec37ea31f5b
~~~

On the newer launcher the matching configuration needs `--at-once 4`. To see the difference:

~~~text
python -B -c "from tools import windows_tests as w;import os;print(os.cpu_count(),w.at_once(os.cpu_count()),w.at_once(os.cpu_count(),4))"
32 16 4
~~~

**Read and inferred.** `tools/windows_tests.py:70–75,800–812,894–895` now uses half the **logical** processors on this machine, up from four at lines 70 and 797–798 in the first version. A cap on jobs does not reserve two CPU cores. Four jobs remain my starting recommendation on a PC in active use. I would retain the override and compare four and eight on the same named revision at idle before adopting sixteen. I did not run sixteen jobs or isolate a cause of earlier process deaths. A second whole suite on this PC would confound the first.

**May · report jobs and time since last completion.** `tools/windows_tests.py:685–702,760–779` splits large files before reporting each tenth. On this run there were 333 jobs for 285 files, the first 25 all for one file. The first progress line needs 34 completions. The initial long silence can look like a hang. Print an early “working” line, then elapsed minutes, completed jobs and active count. Keep private test names in the private log.

~~~text
python -B -c "from tools import windows_tests as w; t=w.ROOT.parent/(w.ROOT.name+'-windows-tests')/'copy'; j=w.jobs_of(t,w.github_lines(t,False)[0]); print(len(j),len({x.what for x in j}),j[0].parts)"
333 285 25
~~~

That count is for the named game during the run. The temporary copy is removed at the end. For a later reproduction substitute the root of the same game revision for `t`.

## Controls and limits

~~~text
python -B -m pytest -q tests/test_windows_tests.py --tb=line
python -B -m pytest tests/test_windows_tests.py --collect-only -o addopts="" -q
~~~

Both test runs reached 100% with dots only and exited 0. Collection reported 72 tests in 0.39 s on the first and 78 in 0.37 s on the second. An initial sandbox attempt on the first revision had 50 passes and 22 setup errors when Git could not read the fixture's local remote. The ordinary Windows run outside that sandbox passed unchanged. I did not run `--whole`, change any game or test file in the repository, or upload either result file.
