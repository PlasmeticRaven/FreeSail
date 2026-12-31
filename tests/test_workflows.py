"""The cloud's two test workflows, read as written ("the checks trimmed", package 128, on the
owner's word of 2026-12-17): which pushes start the push check and on which systems, the
whole suite's Windows fast tier, and that the fast tier's job is defined once.

What a workflow does on the runners cannot be run here; what is held here is what the files
say: the filter a push is tried against, the condition the Windows job is started under
(worked for each case by the workflow's own words, not copied), and the one definition both
files call. The runs that showed them on the runners are named in the package's report."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"
TRUNK = "claude/dreamy-darwin-d77nty"
FAST_TIER = "./.github/workflows/fast-tier.yml"
DOCUMENTS = ["docs/**", "**.md", ".gitignore", ".mcp.json"]
THE_BUDGET = "tests/test_picture_gl.py::test_the_picture_is_drawn_within_its_budget"


def _workflow(name: str) -> dict:
    doc = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    # YAML reads the key `on` as the boolean true
    doc["on"] = doc.pop(True) if True in doc else doc["on"]
    return doc


def _holds(condition: str, event: str, ref: str = "", **inputs: bool) -> bool:
    """A job's `if:` worked for one event, by the expression's own words: `&&`, `||`, `!`,
    `==`, `!=`, `startsWith`, and the names `github.event_name`, `github.ref`, `inputs.<name>`
    (an input not given at the event is empty, which is false)."""
    words = " ".join(condition.split())
    words = re.sub(r"inputs\.(\w+)", lambda m: repr(bool(inputs.get(m.group(1), False))), words)
    words = words.replace("github.event_name", repr(event)).replace("github.ref", repr(ref))
    words = words.replace("&&", " and ").replace("||", " or ")
    words = re.sub(r"!(?!=)", " not ", words)
    assert re.fullmatch(r"[\w\s'\"()/.,=!-]+", words), words  # nothing else is in it
    return bool(eval(words, {"__builtins__": {}}, {"startsWith": str.startswith}))  # noqa: S307


def _systems(expression: str, event: str, **inputs: bool) -> list[str]:
    """The systems of a matrix whose `os` is `<condition> && fromJSON('[...]')`, one after
    another with `||`, the last without a condition: the first whose condition holds."""
    inside = expression.strip().removeprefix("${{").removesuffix("}}")
    for m in re.finditer(r"(?:(.*?) && )?fromJSON\('(\[.*?\])'\)(?: \|\| |\s*$)", inside):
        if m[1] is None or _holds(m[1], event, **inputs):
            return json.loads(m[2])
    raise AssertionError(expression)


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
    (job,) = fast["jobs"].values()
    assert job["strategy"] == {"fail-fast": False, "matrix": {"shard": [0, 1, 2]}}
    assert job["runs-on"] == "${{ inputs.os }}"
    assert job["env"] == {"PYTHONUTF8": "1", "FREESAIL_SHARD": "${{ matrix.shard }}/3"}
    runs = [step.get("run", "") for step in job["steps"]]
    (tests,) = [run for run in runs if "pytest -n auto" in run]
    # the shard's whole line, flag for flag, for each system (the lead's reader: a flag
    # dropped or added passed this test). On both: every core, a fixture's tests on one
    # worker, the skips and failures named, a test past an hour ended, a worker that dies
    # not replaced (package 128, step 3: it was Windows' alone), the junit file. On Windows
    # besides: the hour kept by a thread. The whole suite only when asked.
    assert " ".join(tests.split()) == (
        "python -m pytest -n auto --dist loadgroup "
        f"${{{{ inputs.slow && '--slow --deselect {THE_BUDGET}' || '' }}}} "
        "-rfEs --timeout 3600 --max-worker-restart 0 "
        "${{ runner.os == 'Windows' && '--timeout-method thread' || '' }} "
        "--junitxml junit-shard-${{ matrix.shard }}.xml"
    )
    names = [step.get("name", step.get("uses", step.get("run", ""))) for step in job["steps"]]
    assert names == [
        "actions/checkout@v4",
        "actions/setup-python@v5",
        'python -m pip install -e ".[dev,server]"',
        "Lint (once, in the first shard of the system asked to)",
        "The fast tier, this shard (the whole suite when asked for)",
        "A browser for the picture's budget",
        "The picture's budget, alone on the first shard's machine",
        "The shard's junit file",
    ]
    lint, test, junit = job["steps"][3], job["steps"][4], job["steps"][7]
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


@pytest.mark.parametrize(
    "name, job",
    [("whole-suite.yml", "slow"), ("fast-tier.yml", "test"), ("release.yml", "checks")],
)
def test_the_pictures_budget_is_measured_alone_and_gates_wherever_the_suite_is_run(name, job):
    """The owner's limit for a model's picture (nudges 427 and 430): a pace test, so that no
    shard's workers run beside it, measured in a step of the first shard's job once they have
    ended, with a browser installed before it. The job is the shards' own, so it is measured on
    each system they run on, and it gates: in the whole suite, in the push check (the fast tier's
    one job, called for Linux and for Windows), and in the release, which measured it no more once
    it was a pace test."""
    workflow = _workflow(name)
    shards = workflow["jobs"][job]
    steps = shards["steps"]
    assert shards["strategy"]["matrix"]["shard"][0] == 0
    names = [step.get("name", "") for step in steps]
    at = names.index("The picture's budget, alone on the first shard's machine")
    shard = next(i for i, s in enumerate(steps) if "pytest -n auto" in s.get("run", ""))
    assert at > shard  # the shard's workers have ended
    step = steps[at]
    first_shard = "!cancelled() && matrix.shard == 0"  # after a red shard too
    assert step["if"] == first_shard
    assert step["env"] == {"FREESAIL_SHARD": ""}  # dealt to no shard: this machine has it
    lines = step["run"].replace("\\\n", " ").splitlines()
    assert [" ".join(line.split()) for line in lines] == [
        "python -m pytest --slow -m pace -rfEs -p no:cacheprovider --timeout 600 "
        "--junitxml junit-budget.xml tests/test_picture_gl.py",
        "python tools/test_census.py browser-skips --junit junit-budget.xml",
    ]
    # its lines are run by a shell that ends at the first that fails: the runner's own, or the
    # job's bash, and no other named for the step (`bash +e {0}` would let a failure by)
    assert "shell" not in step
    assert shards.get("defaults", {"run": {"shell": "bash"}}) == {"run": {"shell": "bash"}}
    assert "defaults" not in workflow
    assert not any("continue-on-error" in s for s in steps) and "continue-on-error" not in shards
    # a browser on that machine by then
    (browser,) = [i for i, s in enumerate(steps) if "playwright install" in s.get("run", "")]
    assert browser < at
    assert steps[browser]["run"] == "python -m playwright install --with-deps chromium"
    assert steps[browser].get("if", first_shard) == first_shard


def test_the_pictures_budget_is_never_timed_beside_a_shards_workers():
    """No shard's own step takes it: the whole suite's and the release's leave the pace tests out,
    the fast tier leaves out what is slow (tests/conftest.py: a pace test is), and with `slow`
    ticked it leaves this one out by its name."""
    for name, job in (("whole-suite.yml", "slow"), ("release.yml", "checks")):
        steps = _workflow(name)["jobs"][job]["steps"]
        (run,) = [s["run"] for s in steps if "pytest -n auto" in s.get("run", "")]
        assert '-m "not pace"' in run, name
    file, test = THE_BUDGET.split("::")
    source = (WORKFLOWS.parents[1] / file).read_text(encoding="utf-8")
    assert f"@pytest.mark.pace\ndef {test}(" in source  # the name `slow` leaves out is its own
    jobs = _workflow("whole-suite.yml")["jobs"]
    # the pace job has no browser and gates nothing: it leaves the picture's to the shard's step
    (pace,) = [s["run"] for s in jobs["pace"]["steps"] if "pytest" in s.get("run", "")]
    assert "--ignore tests/test_picture_gl.py" in pace and jobs["pace"]["continue-on-error"] is True


def test_the_whole_suite_runs_the_windows_fast_tier_at_a_dispatch_unless_switched_off():
    whole = _workflow("whole-suite.yml")
    asked = whole["on"]["workflow_dispatch"]["inputs"]
    assert asked["windows_fast"]["type"] == "boolean" and asked["windows_fast"]["default"] is True
    condition = whole["jobs"]["windows-fast"]["if"]
    assert _holds(condition, "workflow_dispatch", windows_fast=True)
    assert not _holds(condition, "workflow_dispatch", windows_fast=False)
    assert not _holds(condition, "schedule")  # the daily run is the slow shards'
    # with the slow shards on Windows too, they run both tiers there: the fast tier is
    # not run a second time
    assert not _holds(condition, "workflow_dispatch", windows_fast=True, windows=True)
    assert not _holds(condition, "workflow_dispatch", windows_fast=False, windows=True)
    assert asked["windows"]["type"] == "boolean" and asked["windows"]["default"] is False
    slow = whole["jobs"]["slow"]
    assert slow["strategy"]["matrix"]["shard"] == [0, 1, 2, 3, 4, 5]


LINUX, WINDOWS = "ubuntu-24.04", "windows-latest"


@pytest.mark.parametrize(
    "event, inputs, systems, linux_jobs, windows_fast",
    [
        # as it was: a dispatch as the boxes stand, with the Windows shards, without any Windows
        ("workflow_dispatch", {"windows_fast": True}, [LINUX], True, True),
        (
            "workflow_dispatch",
            {"windows": True, "windows_fast": True},
            [LINUX, WINDOWS],
            True,
            False,
        ),
        ("workflow_dispatch", {}, [LINUX], True, False),
        # Windows alone, on any version: its six shards and its pace tests, and nothing of Linux
        ("workflow_dispatch", {"linux": False, "windows": True}, [WINDOWS], False, False),
        (
            "workflow_dispatch",
            {"linux": False, "windows": True, "windows_fast": True},
            [WINDOWS],
            False,
            False,
        ),
        # and its fast tier alone; and nothing at all
        ("workflow_dispatch", {"linux": False, "windows_fast": True}, [], False, True),
        ("workflow_dispatch", {"linux": False}, [], False, False),
        # the schedule, which gives no input
        ("schedule", {"linux": False}, [WINDOWS], False, False),
    ],
)
def test_the_whole_suite_runs_on_the_systems_it_is_asked_for(
    event, inputs, systems, linux_jobs, windows_fast
):
    """The owner's word of 2026-12-26 (docs/gates/README.md, rule 11): the Windows shards by
    themselves at a dispatch, and every day."""
    jobs = _workflow("whole-suite.yml")["jobs"]
    assert set(jobs) == {"lint", "windows-fast", "slow", "browser", "pace"}
    inputs = {"linux": True, **inputs}
    for name in ("lint", "browser"):
        assert jobs[name]["runs-on"] == LINUX
        assert _holds(jobs[name]["if"], event, **inputs) is linux_jobs, name
    assert _holds(jobs["windows-fast"]["if"], event, **inputs) is windows_fast
    for name in ("slow", "pace"):
        # (`always()`: the pace tests run after a red shard too, and not where no shard was asked)
        condition = jobs[name]["if"].replace("always() && ", "")
        assert _holds(condition, event, **inputs) is bool(systems), name
        if systems:
            assert _systems(jobs[name]["strategy"]["matrix"]["os"], event, **inputs) == systems
    assert "always()" in jobs["pace"]["if"] and "always()" not in jobs["slow"]["if"]


def test_the_whole_suites_schedule_is_daily_and_its_linux_switch_is_on():
    whole = _workflow("whole-suite.yml")
    assert whole["on"]["schedule"] == [{"cron": "41 2 * * *"}]
    linux = whole["on"]["workflow_dispatch"]["inputs"]["linux"]
    assert linux["type"] == "boolean" and linux["default"] is True
    # a run of Windows alone and a stage's own run on one branch: neither ends the other
    group = whole["concurrency"]["group"]
    apart = group.split("${{")[-1].split("}}")[0].removesuffix("&& '-windows' || '' ")
    assert _holds(apart, "workflow_dispatch", linux=False)
    assert not _holds(apart, "workflow_dispatch", linux=True) and not _holds(apart, "schedule")
