"""The cloud's two test workflows, read as written ("the checks trimmed", package 128, on the
owner's word of 2026-12-17): which pushes start the push check and on which systems, the
whole suite's Windows fast tier, and that the fast tier's job is defined once.

What a workflow does on the runners cannot be run here; what is held here is what the files
say: the filter a push is tried against, the condition the Windows job is started under
(worked for each case by the workflow's own words, not copied), and the one definition both
files call. The runs that showed them on the runners are named in the package's report."""

from __future__ import annotations

import fnmatch
import re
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


def _a_push_is_checked(branch: str) -> bool:
    ignored = _workflow("ci.yml")["on"]["push"]["branches-ignore"]
    return not any(fnmatch.fnmatchcase(branch, pattern) for pattern in ignored)


def test_a_push_to_the_leads_scratch_branches_starts_no_check_and_every_other_branch_does():
    push = _workflow("ci.yml")["on"]["push"]
    assert push["branches-ignore"] == ["claude/trial", "claude/trial-*"]
    assert "branches" not in push
    for scratch in ("claude/trial", "claude/trial-3", "claude/trial-136-pass-2"):
        assert not _a_push_is_checked(scratch), scratch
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
    (tests,) = [run for run in runs if "pytest" in run]
    assert tests.startswith("python -m pytest -n auto --dist loadgroup ")
    assert "--timeout 3600" in tests and "--junitxml junit-shard-${{ matrix.shard }}.xml" in tests
    chosen = tests.split("pytest", 1)[1].split()  # nothing chosen or left out by a flag
    assert not {"-k", "-m", "--deselect", "--ignore"} & set(chosen)
    assert not any("continue-on-error" in step for step in job["steps"])
    assert "continue-on-error" not in job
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
    assert not _holds(condition, "schedule")  # the Saturday run is as it was
    # what was there is untouched: the slow shards' Windows switch, off by default, the
    # schedule, and the six shards' systems by the event
    assert asked["windows"]["type"] == "boolean" and asked["windows"]["default"] is False
    assert whole["on"]["schedule"] == [{"cron": "41 2 * * 6"}]
    slow = whole["jobs"]["slow"]
    assert slow["strategy"]["matrix"]["shard"] == [0, 1, 2, 3, 4, 5]
    assert slow["strategy"]["matrix"]["os"] == (
        "${{ github.event_name == 'schedule' && fromJSON('[\"windows-latest\"]') || "
        'inputs.windows && fromJSON(\'["ubuntu-24.04", "windows-latest"]\') || '
        "fromJSON('[\"ubuntu-24.04\"]') }}"
    )
    assert "if" not in slow
