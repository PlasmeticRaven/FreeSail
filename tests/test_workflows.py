"""The cloud's two test workflows, read as written ("the checks trimmed", package 128, on the
owner's word of 2026-12-17): which pushes start the push check and on which systems, the
whole suite's Windows fast tier, and that the fast tier's job is defined once.

What a workflow does on the runners cannot be run here; what is held here is what the files
say: the filter a push is tried against, the condition the Windows job is started under
(worked for each case by the workflow's own words, not copied), and the one definition both
files call. The runs that showed them on the runners are named in the package's report."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import yaml

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"
TRUNK = "claude/dreamy-darwin-d77nty"
FAST_TIER = "./.github/workflows/fast-tier.yml"
DOCUMENTS = ["docs/**", "**.md", ".gitignore", ".mcp.json"]


def _workflow(name: str) -> dict:
    doc = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    # YAML reads the key `on` as the boolean true
    doc["on"] = doc.pop(True) if True in doc else doc["on"]
    return doc


def _holds(condition: str, event: str, ref: str = "", **inputs: bool) -> bool:
    """A job's `if:` worked for one event, by the expression's own words: `&&`, `||`, `!`,
    `==`, `startsWith`, and the names `github.event_name`, `github.ref`, `inputs.<name>`
    (an input not given at the event is empty, which is false)."""
    words = " ".join(condition.split())
    words = re.sub(r"inputs\.(\w+)", lambda m: repr(bool(inputs.get(m.group(1), False))), words)
    words = words.replace("github.event_name", repr(event)).replace("github.ref", repr(ref))
    words = words.replace("&&", " and ").replace("||", " or ")
    words = re.sub(r"!(?!=)", " not ", words)
    assert re.fullmatch(r"[\w\s'\"()/.,=-]+", words), words  # nothing else is in it
    return bool(eval(words, {"__builtins__": {}}, {"startsWith": str.startswith}))  # noqa: S307


def _as_run(run: str, *, system: str, shard: int = 1, **inputs: bool) -> str:
    """A step's `run` as the runner is given it on one system for one shard: each
    `${{ ... }}` worked by its own words (`a && 'x' || ''` gives 'x' or nothing, as GitHub's
    `&&` and `||` give their operands), and the white space between words made one space,
    as bash reads a folded line. Whatever else is in the step's text stays in it."""

    def worked(expression: re.Match[str]) -> str:
        words = " ".join(expression.group(1).split())
        words = re.sub(r"inputs\.(\w+)", lambda m: repr(bool(inputs.get(m.group(1), False))), words)
        words = words.replace("runner.os", repr(system)).replace("matrix.shard", repr(shard))
        words = words.replace("&&", " and ").replace("||", " or ")
        assert re.fullmatch(r"[\w\s'\"=-]+", words), words  # nothing else is in it
        return str(eval(words, {"__builtins__": {}}, {}))  # noqa: S307

    return " ".join(re.sub(r"\$\{\{(.*?)\}\}", worked, run).split())


# What each test step is to run, word for word, on each system (carried fault 140, the
# outside reviewer's of 2026-12-18: the trunk's guard looked for words in the command, and
# a command that ran no test, ` --collect-only` after it, or left a file out,
# ` --ignore=tests/test_agents.py`, passed all four tests here).
FAST = "python -m pytest -n auto --dist loadgroup{slow} -rfEs --timeout 3600 --max-worker-restart 0"
SLOW = (
    'python -m pytest -n auto --dist loadgroup --slow -m "not pace" -rfEs -p no:cacheprovider '
    "--durations=40 --durations-min=20 --timeout 3600 --max-worker-restart 0"
)
PACE = (
    "python -m pytest --slow -m pace -rfEs -p no:cacheprovider --timeout 3600 "
    "--max-worker-restart 0"
)
# a passed test's output kept in the result file: the two bands' paces are printed by
# their tests, and the summary's record of a band that held is read from there (the lead's
# second ruling of 2026-12-22: the edge below which a band missed is red is set from the
# record, and no run had kept one)
PACE_JUNIT = " --junitxml junit-pace.xml -o junit_logging=system-out"
# The step outside pytest that every test job ends its tests with (the lead's ask of
# 2026-12-18): the junit file holds the tests the tier's own collection chooses, every one
# and no other, and at least one. What the tool does is held in tests/test_ran.py.
COUNTED = "python tools/test_census.py ran --tier {tier} --junit {junit}"
TOGETHER = (
    'python tools/test_census.py ran --together --tier {tier} --junit "junit/junit-shard-*.xml"'
)
BY_A_THREAD = " --timeout-method thread"
JUNIT = " --junitxml junit-shard-{shard}.xml"
SYSTEMS = (("Linux", ""), ("Windows", BY_A_THREAD))
# changed copies of a command, each of which must be refused: no test run, a file left out,
# a name that matches nothing, one file alone, the first failure ending the shard, the
# command's failure forgiven
CHANGED = (
    " --collect-only",
    " --co",
    " --ignore=tests/test_agents.py",
    " --deselect tests/test_agents.py",
    " -k nothing_is_named_so",
    " tests/test_one_arithmetic.py",
    " -x",
    " || true",
    "\nexit 0",
)


def _is_the_fast_tier(run: str) -> bool:
    return all(
        _as_run(run, system=system, shard=shard, slow=slow)
        == FAST.format(slow=" --slow" if slow else "") + thread + JUNIT.format(shard=shard)
        for system, thread in SYSTEMS
        for slow in (False, True)
        for shard in (0, 1, 2)
    )


def _is_the_slow_tier(run: str) -> bool:
    # the same command whatever the dispatch's switches: they choose systems, not words
    return all(
        _as_run(run, system=system, shard=shard, windows=asked, windows_fast=asked)
        == SLOW + thread + JUNIT.format(shard=shard)
        for system, thread in SYSTEMS
        for shard in range(6)
        for asked in (False, True)
    )


def _is_the_pace_tests(run: str) -> bool:
    return all(
        _as_run(run, system=system) == PACE + thread + PACE_JUNIT for system, thread in SYSTEMS
    )


# The steps every test job begins with, each whole: the reader's of 2026-12-18 gave a step
# its old command for a name and another command to run (a line written to `$GITHUB_ENV`
# that told pytest to run nothing), and a list of the steps' names passed it.
SETUP = [
    {"uses": "actions/checkout@v4"},
    {"uses": "actions/setup-python@v5", "with": {"python-version": "3.11"}},
    {"run": 'python -m pip install -e ".[dev,server]"'},
]
A_BROWSER = {"run": "python -m playwright install --with-deps chromium"}
# the one commit the six hulls' tests read their files at, which a shallow checkout has not
# (eight tests skipped on every cloud run: the lead's count of 2026-12-18)
THE_HULLS_BASE = {
    "run": "git fetch --no-tags --depth 1 origin f5be91100802a791f8bb8625201dfbe17c3b8a29"
}
BASH = {"run": {"shell": "bash"}}
THREAD_ON_WINDOWS = "${{ runner.os == 'Windows' && '--timeout-method thread' || '' }}"
# both systems on the schedule (the nightly, the owner's word of 2026-12-18) and when asked
SYSTEMS_BY_THE_EVENT = (
    "${{ (github.event_name == 'schedule' || inputs.windows) && "
    'fromJSON(\'["ubuntu-24.04", "windows-latest"]\') || '
    "fromJSON('[\"ubuntu-24.04\"]') }}"
)


def _is_counted(step: dict, tier_when: dict, junit: str) -> bool:
    """The step that counts a job's tests: run whatever came before it (a failed tests'
    step too; not on a cancelled run), its failure the job's, its command the tool's for
    the job's tier and the job's own junit file."""
    return (
        set(step) == {"name", "if", "run"}
        and step["if"] == "${{ !cancelled() }}"
        and all(
            _as_run(step["run"], system=system, shard=shard, **inputs)
            == COUNTED.format(tier=tier, junit=junit.format(shard=shard))
            for system, _ in SYSTEMS
            for shard in (0, 3)
            for tier, inputs in tier_when.items()
        )
    )


def _together(job: dict, needs: str, on: str, artifacts: str) -> None:
    """A closing job: after the shards, unless the run was cancelled, on the shards' own
    system, their junit files fetched and the whole tier asked of them together."""
    assert job["needs"] == needs and job["if"] == "${{ !cancelled() }}"
    assert job["runs-on"] == on and job["env"] == {"PYTHONUTF8": "1"} and job["defaults"] == BASH
    assert "continue-on-error" not in job
    assert job["steps"][:3] == SETUP and len(job["steps"]) == 5
    fetch = job["steps"][3]
    assert set(fetch) == {"name", "uses", "with"}
    assert fetch["uses"] == "actions/download-artifact@v4"
    assert fetch["with"] == {"pattern": artifacts, "path": "junit", "merge-multiple": True}
    assert set(job["steps"][4]) == {"name", "run"}


def _the_tests_step(job: dict) -> dict:
    (step,) = [step for step in job["steps"] if "pytest" in step.get("run", "")]
    return step


def _matches(pattern: str, branch: str) -> bool:
    """A branch against one of GitHub's filter patterns: `*` is any run of characters but
    a `/`, `**` any run at all. (Python's `fnmatch` lets `*` cross a `/`, which GitHub
    does not: `claude/trial-*` takes `claude/trial-3` and not `claude/trial-3/again`. The
    lead's reader. No builder is to be given a branch named `claude/trial-<anything>`:
    its pushes would start no check.)"""
    as_regex = "".join(
        ".*" if part == "**" else "[^/]*" if part == "*" else re.escape(part)
        for part in re.split(r"(\*\*|\*)", pattern)
    )
    return re.fullmatch(as_regex, branch) is not None


def _a_push_is_checked(branch: str) -> bool:
    ignored = _workflow("ci.yml")["on"]["push"]["branches-ignore"]
    return not any(_matches(pattern, branch) for pattern in ignored)


def test_a_push_to_the_leads_scratch_branches_starts_no_check_and_every_other_branch_does():
    push = _workflow("ci.yml")["on"]["push"]
    assert push["branches-ignore"] == ["claude/trial", "claude/trial-*"]
    assert "branches" not in push
    for scratch in ("claude/trial", "claude/trial-3", "claude/trial-136-pass-2"):
        assert not _a_push_is_checked(scratch), scratch
    assert _matches("claude/trial-*", "claude/trial-5") and _matches("**", "a/b")
    assert not _matches("claude/trial-*", "claude/trial-5/again")  # `*` crosses no slash
    for checked in (
        TRUNK,
        "gates/5c",
        "gates/m7/b",
        "claude/pkg-128-step3",
        "claude/pkg-128-checks",
        "claude/trials-of-the-captain",  # a builder's branch that only begins alike
        "main",
    ):
        assert _a_push_is_checked(checked), checked
    # a pushed tag starts the check as it did: a filter on branches alone would stop it
    assert push["tags"] == ["**"]
    # documents alone start nothing, on a push or a pull request, as before
    on = _workflow("ci.yml")["on"]
    assert push["paths-ignore"] == DOCUMENTS and on["pull_request"]["paths-ignore"] == DOCUMENTS


def test_linux_checks_every_push_and_windows_the_trunk_the_gates_a_pull_request_and_when_asked():
    ci = _workflow("ci.yml")
    jobs = ci["jobs"]
    assert set(jobs) == {"linux", "windows"}
    assert "if" not in jobs["linux"]  # Linux, whenever the workflow runs at all
    windows = jobs["windows"]["if"]
    heads = "refs/heads/"
    # a builder's own push: Linux alone
    for branch in ("claude/pkg-128-step3", "claude/pkg-128-checks", "claude/charts-147"):
        assert not _holds(windows, "push", heads + branch), branch
    # the trunk (a `claude/**` branch by its name), the gates, any other branch, a tag
    for ref in (heads + TRUNK, heads + "gates/5c", heads + "main", "refs/tags/gate-5c"):
        assert _holds(windows, "push", ref), ref
    assert _holds(windows, "pull_request", "refs/pull/7/merge")
    # by hand: Windows when its box is ticked, and not otherwise, whatever the branch
    for ref in (heads + "claude/pkg-128-step3", heads + TRUNK):
        assert _holds(windows, "workflow_dispatch", ref, windows=True)
        assert not _holds(windows, "workflow_dispatch", ref)
        assert not _holds(windows, "workflow_dispatch", ref, slow=True)
    asked = ci["on"]["workflow_dispatch"]["inputs"]
    assert asked["windows"] == {
        "description": "Also run the shards on Windows",
        "type": "boolean",
        "default": False,
    }
    assert asked["slow"]["type"] == "boolean" and asked["slow"]["default"] is False
    assert ci["concurrency"] == {"group": "checks-${{ github.ref }}", "cancel-in-progress": True}


def test_the_fast_tier_is_one_job_called_by_both_workflows():
    ci, whole = _workflow("ci.yml")["jobs"], _workflow("whole-suite.yml")["jobs"]
    assert (
        ci["linux"]["uses"] == ci["windows"]["uses"] == whole["windows-fast"]["uses"] == FAST_TIER
    )
    assert ci["linux"]["with"]["os"] == "ubuntu-latest" and ci["linux"]["with"]["lint"] is True
    assert ci["windows"]["with"]["os"] == "windows-latest"
    assert ci["windows"]["with"]["lint"] is False
    assert whole["windows-fast"]["with"] == {"os": "windows-latest", "artifact": "junit-fast"}
    fast = _workflow("fast-tier.yml")
    assert set(fast["on"]) == {"workflow_call"}  # started by a call and by nothing else
    assert set(fast["jobs"]) == {"test", "together"}
    job = fast["jobs"]["test"]
    assert job["strategy"] == {"fail-fast": False, "matrix": {"shard": [0, 1, 2]}}
    assert job["runs-on"] == "${{ inputs.os }}"
    assert job["env"] == {"PYTHONUTF8": "1", "FREESAIL_SHARD": "${{ matrix.shard }}/3"}
    runs = [step.get("run", "") for step in job["steps"]]
    (tests,) = [run for run in runs if "pytest" in run]
    # the shard's whole line, flag for flag, for each system (the lead's reader: a flag
    # dropped or added passed this test). On both: every core, a fixture's tests on one
    # worker, the skips and failures named, a test past an hour ended, a worker that dies
    # not replaced (package 128, step 3: it was Windows' alone), the junit file. On Windows
    # besides: the hour kept by a thread. The whole suite only when asked.
    assert " ".join(tests.split()) == (
        "python -m pytest -n auto --dist loadgroup ${{ inputs.slow && '--slow' || '' }} "
        "-rfEs --timeout 3600 --max-worker-restart 0 "
        "${{ runner.os == 'Windows' && '--timeout-method thread' || '' }} "
        "--junitxml junit-shard-${{ matrix.shard }}.xml"
    )
    # and as the runner is given it, for each system, shard and tier asked: that command and
    # no word more (carried fault 140)
    assert _is_the_fast_tier(tests)
    for changed in CHANGED:
        assert not _is_the_fast_tier(tests + changed), changed
        within = tests.replace("--junitxml", changed.strip() + " --junitxml")
        assert not _is_the_fast_tier(within), changed
    assert not _is_the_fast_tier(tests.replace(" -n auto", ""))
    # nothing beside the command gives pytest other words: the step is its name and its
    # command, and no `env` but the job's two (PYTEST_ADDOPTS would be read from one)
    assert set(_the_tests_step(job)) == {"name", "run"} and "env" not in fast
    for caller in (ci["linux"], ci["windows"], whole["windows-fast"]):
        assert "env" not in caller
    assert "env" not in _workflow("ci.yml")
    # the whole suite of the push check only when asked, on both systems
    asked = "${{ inputs.slow || false }}"
    assert ci["linux"]["with"] == {"os": "ubuntu-latest", "lint": True, "slow": asked}
    assert ci["windows"]["with"] == {"os": "windows-latest", "lint": False, "slow": asked}
    # the job is these things and no other, and each step before and after the tests whole:
    # a step is not known by its name (the reader's)
    assert set(job) == {"name", "strategy", "runs-on", "env", "defaults", "steps"}
    assert job["steps"][:3] == SETUP and len(job["steps"]) == 10
    # a browser on every shard, and no test of the files that want one skipped there
    # (carried fault 145: eleven fast tests skipped on each system, and failed nothing)
    assert job["steps"][3] == THE_HULLS_BASE and job["steps"][4] == A_BROWSER
    guard = job["steps"][7]
    assert set(guard) == {"name", "if", "run"}
    assert guard["if"] == "always() && hashFiles('junit-shard-*.xml') != ''"
    assert _as_run(guard["run"], system="Windows", shard=2) == (
        "python tools/test_census.py browser-skips --junit junit-shard-2.xml"
    )
    assert set(job["steps"][5]) == {"name", "if", "run"}
    # the tests counted outside pytest, in every shard, whatever the tests' step did
    tiers = {"fast": {"slow": False}, "whole": {"slow": True}}
    assert _is_counted(job["steps"][8], tiers, "junit-shard-{shard}.xml")
    for changed in (" || true", " --only tests/test_one_arithmetic.py", " --together"):
        step = dict(job["steps"][8], run=job["steps"][8]["run"] + changed)
        assert not _is_counted(step, tiers, "junit-shard-{shard}.xml"), changed
    # and the three shards together the tier whole, on each system it is called for
    closing = fast["jobs"]["together"]
    _together(
        closing, "test", "${{ inputs.os }}", "${{ inputs.artifact }}-${{ inputs.os }}-shard-*"
    )
    assert set(closing) == {"name", "needs", "if", "runs-on", "env", "defaults", "steps"}
    for slow_asked, tier in ((False, "fast"), (True, "whole")):
        said = _as_run(closing["steps"][4]["run"], system="Linux", slow=slow_asked)
        assert said == TOGETHER.format(tier=tier)
    assert job["steps"][9] == {
        "name": "The shard's junit file",
        "if": "always()",
        "uses": "actions/upload-artifact@v4",
        "with": {
            "name": "${{ inputs.artifact }}-${{ inputs.os }}-shard-${{ matrix.shard }}",
            "path": "junit-shard-${{ matrix.shard }}.xml",
            "if-no-files-found": "warn",
        },
    }
    names = [step.get("name", step.get("uses", step.get("run", ""))) for step in job["steps"]]
    assert names == [
        "actions/checkout@v4",
        "actions/setup-python@v5",
        'python -m pip install -e ".[dev,server]"',
        THE_HULLS_BASE["run"],
        "python -m playwright install --with-deps chromium",
        "Lint (once, in the first shard of the system asked to)",
        "The fast tier, this shard (the whole suite when asked for)",
        "No test of the shard skipped in the files that want a browser",
        "The shard ran the tests its own collection chooses, every one and no other",
        "The shard's junit file",
    ]
    lint, test, junit = job["steps"][5], job["steps"][6], job["steps"][9]
    assert lint["if"] == "inputs.lint && matrix.shard == 0"
    assert lint["run"].split() == "python -m ruff check . python -m ruff format --check .".split()
    assert "if" not in test  # the tests run in every shard, whatever came before
    assert junit["if"] == "always()" and junit["uses"] == "actions/upload-artifact@v4"
    assert junit["with"]["path"] == "junit-shard-${{ matrix.shard }}.xml"
    assert junit["with"]["name"] == (
        "${{ inputs.artifact }}-${{ inputs.os }}-shard-${{ matrix.shard }}"
    )
    assert not any("continue-on-error" in step for step in job["steps"])
    assert "continue-on-error" not in job and "if" not in job
    assert job["defaults"] == {"run": {"shell": "bash"}}
    # and it is written nowhere else: no other workflow deals the suite in three
    for other in WORKFLOWS.glob("*.yml"):
        if other.name != "fast-tier.yml":
            assert "matrix.shard }}/3" not in other.read_text(encoding="utf-8"), other.name


def test_the_whole_suite_runs_the_windows_fast_tier_at_a_dispatch_unless_switched_off():
    whole = _workflow("whole-suite.yml")
    asked = whole["on"]["workflow_dispatch"]["inputs"]
    assert asked["windows_fast"]["type"] == "boolean" and asked["windows_fast"]["default"] is True
    condition = whole["jobs"]["windows-fast"]["if"]
    assert _holds(condition, "workflow_dispatch", windows_fast=True)
    assert not _holds(condition, "workflow_dispatch", windows_fast=False)
    assert not _holds(condition, "schedule")  # never on the night's run
    # nor the lint, nor the browser plans' own job: a night is the shards and the pace tests
    for job in ("lint", "browser"):
        assert whole["jobs"][job]["if"] == "github.event_name != 'schedule'", job
    # with the slow shards on Windows too, they run both tiers there: the fast tier is
    # not run a second time
    assert not _holds(condition, "workflow_dispatch", windows_fast=True, windows=True)
    assert not _holds(condition, "workflow_dispatch", windows_fast=False, windows=True)
    # what was there is untouched: the slow shards' Windows switch, off by default, the
    # schedule, and the six shards' systems by the event
    assert asked["windows"]["type"] == "boolean" and asked["windows"]["default"] is False
    # every night at 05:17 UTC (the owner's word of 2026-12-18; the Saturday run before it),
    # and nothing else on a schedule
    assert whole["on"]["schedule"] == [{"cron": "17 5 * * *"}]
    # in a group of its own: a night neither cancels a dispatch on the trunk nor is
    # cancelled by one (the event's name is in the group's)
    assert whole["concurrency"] == {
        "group": "whole-suite-${{ github.ref }}-${{ github.event_name }}",
        "cancel-in-progress": True,
    }
    slow = whole["jobs"]["slow"]
    assert slow["strategy"]["matrix"]["shard"] == [0, 1, 2, 3, 4, 5]
    assert slow["strategy"]["matrix"]["os"] == SYSTEMS_BY_THE_EVENT
    assert "if" not in slow


def test_the_whole_suites_shards_run_the_slow_tier_whole_and_no_other_command():
    """Carried fault 140, asked of the whole suite too: its slow shards' command, the pace
    tests' and the browser plans' were held by no test at all (the Windows fast shards are
    fast-tier.yml's, held above). Each is its whole intended command on each system, and a
    changed copy that runs no test, or fewer, is refused."""
    whole = _workflow("whole-suite.yml")
    assert whole["env"] == {"SHARDS": "6"}
    jobs = whole["jobs"]
    assert set(jobs) == {"lint", "windows-fast", "slow", "together", "browser", "pace"}
    slow, pace, browser = jobs["slow"], jobs["pace"], jobs["browser"]

    tests = _the_tests_step(slow)
    assert set(tests) == {"name", "run"}  # no `if`, no `env`, no failure forgiven
    assert _is_the_slow_tier(tests["run"])
    # and as written: `_as_run` reads `==` as Python does, to the letter, where GitHub's
    # takes `'LINUX'` for `'Linux'`; the words of the one condition are held here
    assert " ".join(tests["run"].split()) == (
        f"{SLOW} {THREAD_ON_WINDOWS} --junitxml junit-shard-${{{{ matrix.shard }}}}.xml"
    )
    for changed in CHANGED:
        assert not _is_the_slow_tier(tests["run"] + changed), changed
        assert not _is_the_slow_tier(
            tests["run"].replace("--junitxml", changed.strip() + " --junitxml")
        ), changed
    assert not _is_the_slow_tier(tests["run"].replace(" --slow", ""))
    assert not _is_the_slow_tier(tests["run"].replace('"not pace"', '"pace"'))
    assert slow["env"] == {"PYTHONUTF8": "1", "FREESAIL_SHARD": "${{ matrix.shard }}/6"}
    assert slow["defaults"] == BASH
    assert "continue-on-error" not in slow
    # every shard of the six on every system asked: no shard left out, none added, none
    # held back (the reader's `exclude: [{shard: 5}]` passed), and each on its own system
    assert set(slow) == {"name", "strategy", "runs-on", "env", "defaults", "steps"}
    assert slow["strategy"] == {
        "fail-fast": False,
        "matrix": {"os": SYSTEMS_BY_THE_EVENT, "shard": [0, 1, 2, 3, 4, 5]},
    }
    assert slow["runs-on"] == "${{ matrix.os }}"
    assert slow["steps"][:3] == SETUP and slow["steps"][3] == THE_HULLS_BASE
    assert slow["steps"][4] == A_BROWSER
    assert not any("continue-on-error" in step for step in slow["steps"])
    names = [step.get("name", step.get("uses", step.get("run", ""))) for step in slow["steps"]]
    assert names == [
        "actions/checkout@v4",
        "actions/setup-python@v5",
        'python -m pip install -e ".[dev,server]"',
        THE_HULLS_BASE["run"],
        "python -m playwright install --with-deps chromium",
        "The slow tier, this shard, without the pace tests",
        "No test of the shard skipped in the files that want a browser",
        "The shard ran the tests its own collection chooses, every one and no other",
        "The shard's junit file",
    ]
    guard, junit = slow["steps"][6], slow["steps"][8]
    assert len(slow["steps"]) == 9
    assert _is_counted(slow["steps"][7], {"slow": {}}, "junit-shard-{shard}.xml")
    for changed in (" || true", " --only tests/test_one_arithmetic.py"):
        step = dict(slow["steps"][7], run=slow["steps"][7]["run"] + changed)
        assert not _is_counted(step, {"slow": {}}, "junit-shard-{shard}.xml"), changed
    # the six together the tier whole, on each system the shards ran on
    closing = jobs["together"]
    _together(closing, "slow", "${{ matrix.os }}", "junit-${{ matrix.os }}-shard-*")
    assert set(closing) == {
        "name",
        "needs",
        "if",
        "strategy",
        "runs-on",
        "env",
        "defaults",
        "steps",
    }
    assert closing["strategy"] == {"fail-fast": False, "matrix": {"os": SYSTEMS_BY_THE_EVENT}}
    assert closing["steps"][4]["run"] == TOGETHER.format(tier="slow")
    assert guard["if"] == "always() && hashFiles('junit-shard-*.xml') != ''"
    assert _as_run(guard["run"], system="Linux", shard=4) == (
        "python tools/test_census.py browser-skips --junit junit-shard-4.xml"
    )
    assert set(guard) == {"name", "if", "run"}
    assert junit == {
        "name": "The shard's junit file",
        "if": "always()",
        "uses": "actions/upload-artifact@v4",
        "with": {
            "name": "junit-${{ matrix.os }}-shard-${{ matrix.shard }}",
            "path": "junit-shard-${{ matrix.shard }}.xml",
            "if-no-files-found": "warn",
        },
    }

    # the pace tests: informative (the one job whose failure is forgiven, and it says so),
    # serial, the whole of that mark. A floor missed does not turn the job red (the lead,
    # 2026-12-21: a job red in every run taught the eye to pass over red): the tests' step
    # alone is let fail; the step after it says the floors missed in the job's summary and
    # fails for anything else that is not a pass (the lead, 2026-12-22; what the tool does
    # is held in tests/test_ran.py), and the count after that fails for a test not run.
    tests = _the_tests_step(pace)
    assert set(tests) == {"name", "run", "continue-on-error"}
    assert tests["continue-on-error"] is True
    said = pace["steps"][4]
    assert said == {
        "name": "The floors missed, said in the summary; anything else is red",
        "if": "${{ !cancelled() }}",
        "run": "python tools/test_census.py pace-summary --junit junit-pace.xml",
    }
    forgiven = [s.get("name") for s in pace["steps"] if "continue-on-error" in s]
    assert forgiven == ["The pace tests, serial"]  # and no other step of the job
    assert _is_the_pace_tests(tests["run"])
    assert " ".join(tests["run"].split()) == f"{PACE} {THREAD_ON_WINDOWS}{PACE_JUNIT}"
    assert set(pace) == {
        "name",
        "needs",
        "if",
        "continue-on-error",
        "strategy",
        "runs-on",
        "env",
        "defaults",
        "steps",
    }
    assert pace["steps"][:3] == SETUP and len(pace["steps"]) == 6
    assert _is_counted(pace["steps"][5], {"pace": {}}, "junit-pace.xml")
    # after the shards whatever they did, and not on a cancelled run
    assert pace["needs"] == "slow" and pace["if"] == "${{ !cancelled() }}"
    assert pace["strategy"] == {"fail-fast": False, "matrix": {"os": SYSTEMS_BY_THE_EVENT}}
    assert pace["runs-on"] == "${{ matrix.os }}" and pace["defaults"] == BASH
    for changed in CHANGED:
        assert not _is_the_pace_tests(tests["run"] + changed), changed
    assert pace["continue-on-error"] is True and pace["env"] == {"PYTHONUTF8": "1"}
    assert [job for job in jobs if jobs[job].get("continue-on-error")] == ["pace"]
    # and no step of any other job is let fail
    for name, job in jobs.items():
        if name != "pace" and "steps" in job:
            assert not [s for s in job["steps"] if "continue-on-error" in s], name

    # the browser plans: the one file, and a plan skipped is a failure
    tests = _the_tests_step(browser)
    assert set(tests) == {"name", "run"} and browser["env"] == {"PYTHONUTF8": "1"}
    # under bash as the runner starts it when it is named (`-eo pipefail`): without the
    # name a failure before the `| tee` is forgiven (the reader's)
    assert set(browser) == {"name", "if", "runs-on", "env", "defaults", "steps"}
    assert browser["defaults"] == BASH and browser["runs-on"] == "ubuntu-24.04"
    assert browser["if"] == "github.event_name != 'schedule'"
    assert browser["steps"][:3] == SETUP and browser["steps"][3] == A_BROWSER
    assert len(browser["steps"]) == 6
    counted = browser["steps"][5]
    assert set(counted) == {"name", "if", "run"} and counted["if"] == "${{ !cancelled() }}"
    assert counted["run"] == (
        "python tools/test_census.py ran --tier slow --only tests/test_browser_probe.py "
        "--junit junit-browser.xml"
    )
    assert [" ".join(line.split()) for line in tests["run"].strip().splitlines()] == [
        'python -m pytest --slow -m "not pace" -rfEs -p no:cacheprovider --timeout 3600 '
        "--junitxml junit-browser.xml tests/test_browser_probe.py | tee browser.txt",
        'if grep -q "SKIPPED" browser.txt; then echo "a browser plan was skipped"; exit 1; fi',
    ]


def _branch_starts(patterns: list[str], branch: str) -> bool:
    """A push's `branches` filter as GitHub reads it: `**` any run of characters, `*` any
    run without a "/", the rest by the letter."""
    for pattern in patterns:
        parts = re.split(r"(\*\*|\*)", pattern)
        as_re = "".join({"**": ".*", "*": "[^/]*"}.get(part, re.escape(part)) for part in parts)
        if re.fullmatch(as_re, branch):
            return True
    return False


def test_the_downloads_start_on_the_trunk_and_a_branch_that_asks_and_not_by_a_merge_of_it():
    """Carried fault 195 (the lead, 2026-12-22): `downloads.yml` started on any branch's
    push that brought the downloads' files in by merging the trunk, proved nothing of that
    branch, and its four jobs, two on the Macs, stood in the queue ahead of checks a gate
    waited on. A push starts it on the trunk and on a branch that asks by its name, where
    the downloads' own files changed; a builder's branch of another name, a gate's branch
    (whose release calls it) and a tag start nothing by a push."""
    on = _workflow("downloads.yml")["on"]
    assert set(on) == {"workflow_dispatch", "workflow_call", "push"}
    trunk = "claude/dreamy-darwin-d77nty"
    assert f"github.ref == 'refs/heads/{trunk}'" in (WORKFLOWS / "ci.yml").read_text("utf-8")
    assert on["push"] == {
        "branches": [trunk, "**downloads**"],
        "paths": [
            "tools/bundle.py",
            "tools/bundle/**",
            "tools/bundle_smoke.py",
            ".github/workflows/downloads.yml",
            "tests/test_downloads.py",
            "pyproject.toml",
        ],
    }
    # the gate's release is the one road by which a gate's branch gets its downloads now:
    # the call says it is a call, and gives the gate's name (the builder's reader: either
    # taken away failed no test)
    assert on["workflow_call"]["inputs"]["called"]["default"] is True
    assert on["workflow_call"]["inputs"]["called"]["type"] == "boolean"
    assert _workflow("release.yml")["jobs"]["downloads"] == {
        "name": "the downloads",
        "permissions": {"contents": "write"},
        "uses": "./.github/workflows/downloads.yml",
        "with": {"name": "gate-${{ github.event.inputs.gate || github.ref_name }}"},
    }
    branches = on["push"]["branches"]
    for branch in (trunk, "claude/pkg-130-downloads", "downloads-for-james", "x/downloads/y"):
        assert _branch_starts(branches, branch), branch
    for branch in (
        "claude/pkg-128-tool",
        "claude/stage-128-tool",
        "gates/m8",
        trunk + "-2",
        "claude/dreamy-darwin",
        "main",
    ):
        assert not _branch_starts(branches, branch), branch
    # the filter's reader here, held on patterns of both kinds
    assert _branch_starts(["gates/**"], "gates/m8/b") and not _branch_starts(["gates/*"], "a/b")
    assert _branch_starts(["claude/*"], "claude/x") and not _branch_starts(
        ["claude/*"], "claude/x/y"
    )


RELEASE = (
    'python -m pytest -n auto --dist loadgroup --slow -m "not pace" -rfE -p no:cacheprovider '
    "--timeout 3600 --max-worker-restart 0"
)


def test_a_release_waits_on_the_whole_suite_in_its_six_shards_and_no_other_command():
    """The gate's release (`release.yml`): the job that runs the suite before a release is
    held whole, as the other workflows' are (carried fault 140; it was held by nothing), its
    tests counted outside pytest and its six shards together the suite whole (the lead's
    word of 2026-12-18: a gate is cut on tests that truly ran), and the release waits on
    both."""
    release = _workflow("release.yml")
    assert "env" not in release and "defaults" not in release
    checkout = {"uses": "actions/checkout@11d5960a326750d5838078e36cf38b85af677262"}
    python = {
        "uses": "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065",
        "with": {"python-version": "3.11"},
    }
    install = {"run": 'python -m pip install -e ".[dev,server]"'}
    checks = release["jobs"]["checks"]
    # a browser before the tests (the lead's reader, 2026-12-22: without one the browser
    # tests skipped, the closing job refused the skips, and no release could be cut), and
    # the command with the hour's limit and no worker born again, as the whole suite's has
    tests, counted = checks["steps"][5], checks["steps"][6]
    assert dict(checks, steps=checks["steps"][:5] + checks["steps"][7:]) == {
        "name": "the suite, shard ${{ matrix.shard }} of 6",
        "strategy": {"fail-fast": False, "matrix": {"shard": [0, 1, 2, 3, 4, 5]}},
        "runs-on": "ubuntu-24.04",
        "env": {"PYTHONUTF8": "1", "FREESAIL_SHARD": "${{ matrix.shard }}/6"},
        "steps": [
            checkout,
            python,
            install,
            THE_HULLS_BASE,
            A_BROWSER,
            {
                "name": "The shard's junit file",
                "if": "always()",
                "uses": "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9",
                "with": {
                    # not `download-*`: the release gathers those and publishes them
                    "name": "suite-junit-shard-${{ matrix.shard }}",
                    "path": "junit-shard-${{ matrix.shard }}.xml",
                    "retention-days": 7,
                    "if-no-files-found": "warn",
                },
            },
        ],
    }
    assert set(tests) == {"name", "run"}
    assert tests["name"] == "Both tiers, this shard, without the pace tests"
    for shard in range(6):
        said = _as_run(tests["run"], system="Linux", shard=shard)
        assert said == RELEASE + JUNIT.format(shard=shard)
        for changed in CHANGED:
            assert _as_run(tests["run"] + changed, system="Linux", shard=shard) != said, changed
    assert tests["run"] == RELEASE + " --junitxml junit-shard-${{ matrix.shard }}.xml"
    assert _is_counted(counted, {"slow": {}}, "junit-shard-{shard}.xml")
    assert not _is_counted(dict(counted, run=counted["run"] + " || true"), {"slow": {}}, "x")
    # the six together, and the release waiting on the shards, on their sum, and on no less
    closing = release["jobs"]["together"]
    assert closing == {
        "name": "the suite, every test in one shard",
        "needs": "checks",
        "runs-on": "ubuntu-24.04",
        "env": {"PYTHONUTF8": "1"},
        "steps": [
            checkout,
            python,
            install,
            {
                "name": "The six shards' junit files",
                "uses": "actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333",
                "with": {"pattern": "suite-junit-shard-*", "path": "junit", "merge-multiple": True},
            },
            {
                "name": "Every test of the suite in one shard's file, none in two, none in none",
                "run": TOGETHER.format(tier="slow"),
            },
        ],
    }
    gate = release["jobs"]["release"]
    assert gate["needs"] == ["lint", "checks", "together", "downloads"]
    assert "if" not in gate and "continue-on-error" not in gate
    assert not [job for job in release["jobs"].values() if job.get("continue-on-error")]
    # the release's own gathering takes the downloads and not the junit files
    gathers = [s for s in gate["steps"] if "download-artifact" in s.get("uses", "")]
    assert [g["with"]["pattern"] for g in gathers] == ["download-*"]


def test_every_run_is_given_the_same_two_words_by_the_projects_own_options():
    """`pyproject.toml`'s `addopts` is read by every pytest run, the cloud's and a builder's:
    a word added there (`--collect-only`, `-k`, `--ignore`) would pass every command held
    above. Its exact value."""
    import tomllib

    project = tomllib.loads((WORKFLOWS.parents[1] / "pyproject.toml").read_text("utf-8"))
    options = project["tool"]["pytest"]["ini_options"]
    assert options["addopts"] == "-q --dist loadgroup"
    assert options["testpaths"] == ["tests"]  # the whole folder, and nothing narrower
    # and no other key: `python_files` or `python_functions` there would narrow every run,
    # and the count's own collection with it (the reader's)
    assert set(options) == {"addopts", "markers", "testpaths"}
    assert set(project["tool"]["pytest"]) == {"ini_options"}
    # and no other file of the root gives pytest options over the project's
    root = WORKFLOWS.parents[1]
    # (pytest reads the first four before `pyproject.toml`), and no conftest above the
    # tests' own, which could leave tests out of the run and of the count alike
    others = ("pytest.ini", ".pytest.ini", "pytest.toml", ".pytest.toml", "tox.ini", "setup.cfg")
    assert not [name for name in (*others, "conftest.py") if (root / name).exists()]
    assert [p.relative_to(root).as_posix() for p in root.glob("tests/**/conftest.py")] == [
        "tests/conftest.py"
    ]


def test_the_commit_fetched_for_the_hulls_tests_is_the_one_they_read():
    """The one commit the test jobs fetch is the base the six hulls' tests name, each in
    its own file: a hull's test that named another would skip again, and the list of meant
    skips has no line for it."""
    fetched = THE_HULLS_BASE["run"].split()[-1]
    assert len(fetched) == 40
    tests = WORKFLOWS.parents[1] / "tests"
    named = {}
    for file in sorted(tests.glob("test_hull_*.py")):
        found = re.findall(r'^(?:BEFORE|BASE) = "([0-9a-f]{7,40})"', file.read_text("utf-8"), re.M)
        if found:
            named[file.name] = found
    assert sorted(named) == [
        "test_hull_brig.py",
        "test_hull_cutter.py",
        "test_hull_frigate.py",
        "test_hull_lugger.py",
        "test_hull_schooner.py",
        "test_hull_smack.py",
    ]
    for file, bases in named.items():
        assert len(bases) == 1 and fetched.startswith(bases[0]), (file, bases)


def test_a_start_of_the_downloads_by_hand_publishes_nothing_unless_asked_by_name(tmp_path):
    """The lead, 2026-12-22: a start by hand published a pre-release of the name typed,
    every time; publishing speaks outside the repository and is the owner's word, so a
    hand's start at a gate, to prove a merge that touched the downloads' files, could not
    be used. The start by hand has a box, `publish`, off unless ticked; the step that
    names the downloads is run here as the runner runs it (its own script, in bash), for
    each way the workflow starts: only a start by hand with the box ticked publishes, as
    `preview-NAME`; unticked it is `trial-NAME`; a push is `trial-` and its commit; the
    gate's call takes the gate's name and publishes nothing itself. The publishing job
    runs on that step's word alone and after the smoke tests."""
    import shutil
    import subprocess

    downloads = _workflow("downloads.yml")
    asked = downloads["on"]["workflow_dispatch"]["inputs"]
    assert set(asked) == {"name", "publish"}
    assert asked["publish"]["type"] == "boolean" and asked["publish"]["default"] is False
    assert set(downloads["on"]["workflow_call"]["inputs"]) == {"name", "called"}
    jobs = downloads["jobs"]
    assert jobs["publish"]["if"] == "needs.build.outputs.publish == 'true'"
    assert jobs["publish"]["needs"] == ["build", "smoke"]
    assert jobs["build"]["outputs"]["publish"] == "${{ steps.name.outputs.publish }}"
    # the only job that may write, and the only words of a release in the file
    assert downloads["permissions"] == {"contents": "read"}
    assert [j for j, job in jobs.items() if "permissions" in job] == ["publish"]
    text = (WORKFLOWS / "downloads.yml").read_text(encoding="utf-8")
    assert text.count("gh release create") == 1 and text.count("publish=true") == 1
    step = next(s for s in jobs["build"]["steps"] if s.get("id") == "name")
    assert step["env"] == {
        "GIVEN": "${{ inputs.name }}",
        "CALLED": "${{ inputs.called }}",
        "PUBLISH": "${{ inputs.publish }}",
        "EVENT": "${{ github.event_name }}",
        "SHA": "${{ github.sha }}",
    }
    assert jobs["build"]["runs-on"] == "ubuntu-24.04"
    if sys.platform == "win32":
        # The step runs on Linux alone (the line above), and so does its script here: on a
        # Windows machine `bash` may be the launcher of a Linux that is not installed. What
        # is read from the file above is held on every system.
        return
    bash = shutil.which("bash")
    assert bash, "bash runs the workflow's own script here, as on the runner"

    def named(**env: str) -> tuple[int, dict[str, str]]:
        out = tmp_path / "output"
        out.write_text("", encoding="utf-8")
        ran = subprocess.run(
            [bash, "-e", "-o", "pipefail", "-c", step["run"]],
            env={
                "PATH": os.environ["PATH"],
                "GITHUB_OUTPUT": str(out),
                "SHA": "0123456789abcdef0123456789abcdef01234567",
                "GIVEN": "",
                "CALLED": "",
                "PUBLISH": "",
                **env,
            },
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        return ran.returncode, dict(
            ln.split("=", 1) for ln in out.read_text(encoding="utf-8").splitlines()
        )

    by_hand = {"EVENT": "workflow_dispatch", "GIVEN": "for-james"}
    # as GitHub gives a box: the words true and false; and nothing, from an older caller
    assert named(**by_hand, PUBLISH="false") == (0, {"name": "trial-for-james", "publish": "false"})
    assert named(**by_hand) == (0, {"name": "trial-for-james", "publish": "false"})
    assert named(**by_hand, PUBLISH="true") == (0, {"name": "preview-for-james", "publish": "true"})
    for word in ("True", "yes", "1", "on", " true"):
        assert named(**by_hand, PUBLISH=word)[1]["publish"] == "false", word
    assert named(EVENT="push") == (0, {"name": "trial-0123456789ab", "publish": "false"})
    assert named(EVENT="push", PUBLISH="true", GIVEN="x")[1]["publish"] == "false"
    # the gate's release calls it: a called workflow sees its caller's event, a start by hand
    for event in ("workflow_dispatch", "push"):
        assert named(EVENT=event, CALLED="true", GIVEN="gate-gates/m7", PUBLISH="true") == (
            0,
            {"name": "gate-m7", "publish": "false"},
        )
    # a name that is not letters, figures, dots and dashes is refused, published or not
    for publish in ("true", "false"):
        code, said = named(**{**by_hand, "GIVEN": "for james; rm"}, PUBLISH=publish)
        assert code == 1 and said == {}
