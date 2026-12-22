"""The test suite's census (package 128, step 1): what it holds, what it costs, where it runs.

A reading tool and nothing else: it collects the suite, reads the files a run left behind
(pytest's `--durations=0` text and its junit file) and the cloud's public record of the
"whole suite" workflow, and writes plain tables. It changes no test and no game file, starts
no workflow, and writes only into the folder it is given (`--out`).

    python tools/test_census.py inventory --out docs/dev/census
        every test id as collected with `--slow`: file, tier, xdist group, cloud shard, and
        its skip and xfail marks with their reasons, evaluated on this machine; with
        `--verify-shards` it also collects the six shards as the cloud does
        (`FREESAIL_SHARD=i/6`) and checks the shard column against them, and that no
        test is in two shards or in none; since step 2 it also gives each test's timing
        key and the marks the conftest puts on by rule
    python tools/test_census.py times --inventory INV.csv --durations RUN.txt \\
            [--junit RUN.xml] --label fast --out DIR
        one run's per-test setup, call and teardown times and outcomes, tabulated by test,
        file, xdist group and shard, with the forty dearest tests and files
    python tools/test_census.py cloud --runs 10 --out DIR [--logs]
        the last runs of the workflow "whole suite": each job's wall from its start and end,
        and (with `--logs`) the slowest tests and the counts each shard's log prints
    python tools/test_census.py shards --inventory INV.csv --times T.csv [T.csv ...] \\
            --out DIR [--shards 6] [--workers 4]
        the shards' expected walls under today's split and under the splits proposed, from
        the measured times (a model: said how in the table's header)
    python tools/test_census.py scan --out DIR
        a reading of the test files for what can pass with the game broken or hang: tests
        with no assert, sleeps and waits, wall-clock asserts, unbounded `while` loops
    python tools/test_census.py timings --junit RUN.xml [RUN.xml ...] [--what TEXT] \\
            [--out tests/timings.csv]
        (step 2) the table the conftest deals the shards by: each collected test's seconds
        from the junit files (a later file wins), keyed by tests/conftest.py's timing_key;
        an old value is kept for a test still collected that no file timed, and a test no
        longer collected is dropped
    python tools/test_census.py compare --label L --before-inventory A.csv \\
            --after-inventory B.csv --before-junit A.xml [...] --after-junit B.xml [...] \\
            --out DIR
        (step 2) the same tests with the same outcomes, before and after: every id with its
        tier and outcome on each side and a verdict (same, new, gone, tier differs, outcome
        differs; a skip's reason is compared too)
    python tools/test_census.py mask FILE [FILE ...]
        (step 2) a junit file made fit to keep in the repository: its key-shaped runs (some
        test ids hold one on purpose) masked as the tables' are; `timings` and `compare`
        read it as they read the run's own

Run it again after the later steps of package 128 and compare the tables.
"""

from __future__ import annotations

import argparse
import ast
import csv
import datetime as _dt
import glob
import json
import os
import platform
import re
import signal
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from collections import defaultdict
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REPO_API = "https://api.github.com/repos/PlasmeticRaven/FreeSail"
WORKFLOW = "whole-suite.yml"
CLOUD_SHARDS = 6
BROWSER_FILES = frozenset({"test_browser_probe.py"})


# ---------------------------------------------------------------------------
# What every table says of itself
# ---------------------------------------------------------------------------


def _commit() -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        )
        return out.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _machine() -> str:
    return (
        f"{platform.system()} {platform.machine()}, {os.cpu_count()} cores, "
        f"Python {platform.python_version()}"
    )


def write_table(path: Path, what: str, header: list[str], rows: list[list]) -> None:
    """A CSV whose first line, behind a `#`, says what it is, from which commit and where."""
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = _dt.datetime.now(_dt.UTC).strftime("%Y-%m-%d %H:%M UTC")
    with path.open("w", newline="", encoding="utf-8") as f:
        f.write(f"# {what} | commit {_commit()} | written {stamp} | tool run on {_machine()}\n")
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows([[_masked(v) for v in r] for r in rows])


# Some tests carry a made-up key as a parameter, so their ids have a key's shape; the
# repository's own sweep (tests/test_api_door.py) refuses any file that holds one.
_KEYLIKE = (
    re.compile(r"(sk-(?:ant|or)-)[A-Za-z0-9_\-]{8,}"),
    re.compile(r"(?i)(\bbear" + r"er\s+)[A-Za-z0-9._~+/=\-]{16,}"),
    re.compile(r"(?i)(x-api-" + r"key\s*[:=]\s*['\"]?)[A-Za-z0-9_\-]{16,}"),
)


def _masked(value):
    """A cell with any key-shaped run replaced by words saying so."""
    if not isinstance(value, str):
        return value
    for shape in _KEYLIKE:
        value = shape.sub(r"\1<masked: a key's shape>", value)
    return value


def read_table(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as f:
        lines = [ln for ln in f if not ln.startswith("#")]
    return list(csv.DictReader(lines))


# ---------------------------------------------------------------------------
# A. The inventory
# ---------------------------------------------------------------------------


def _shard_key_as_conftest(item) -> str:
    """The key tests/conftest.py hashes for `FREESAIL_SHARD`, read as it is when the
    conftest reads it: the hook filters the shards before it adds the groups' marks, so only
    a group marked by hand in a test file is there to be read."""
    for mark in getattr(item, "_census_marks_before", []):
        if mark.name == "xdist_group" and mark.args:
            return f"group:{mark.args[0]}"
    return item.nodeid


class _Recorder:
    """A pytest plugin that writes down every item after the conftest has marked it."""

    def __init__(self) -> None:
        self.rows: list[dict] = []
        # (node id, the mark's reason, whether it has a condition, whether it is strict) of
        # every mark of an expected failure
        self.xfails: list[tuple[str, str, bool, bool]] = []

    @pytest.hookimpl(wrapper=True)
    def pytest_collection_modifyitems(self, session, config, items):  # noqa: ARG002
        # a wrapper runs around every plugin's hook, the conftest's included: the marks a
        # test file put on the item by hand, before the conftest adds any
        for item in items:
            item._census_marks_before = list(item.iter_markers())
        return (yield)

    def pytest_collection_finish(self, session):
        from _pytest.skipping import evaluate_skip_marks, evaluate_xfail_marks

        dealt = _shards_as_conftest(session)
        for item in session.items:
            marks = {m.name for m in item.iter_markers()}
            # the group as xdist names it: every `xdist_group` mark's name, sorted, by "_"
            group_name = "_".join(
                sorted(
                    {
                        str(m.args[0] if m.args else m.kwargs.get("name", "default"))
                        for m in item.iter_markers("xdist_group")
                    }
                )
            )
            if item.path.name in BROWSER_FILES:
                tier = "browser"
            elif "pace" in marks:
                tier = "pace"
            elif "slow" in marks:
                tier = "slow"
            else:
                tier = "fast"
            skip_reasons = [
                str(m.kwargs.get("reason", m.args[1] if len(m.args) > 1 else ""))
                for m in item.iter_markers()
                if m.name in ("skip", "skipif")
            ]
            xfail_reasons = [
                str(m.kwargs.get("reason", "")) for m in item.iter_markers() if m.name == "xfail"
            ]
            self.xfails += [
                (
                    item.nodeid,
                    str(m.kwargs.get("reason", "")),
                    bool(m.args) or "condition" in m.kwargs,
                    bool(m.kwargs.get("strict", False)),
                )
                for m in item.iter_markers()
                if m.name == "xfail"
            ]
            try:
                skipped_here = evaluate_skip_marks(item)
                skipped_here = skipped_here.reason if skipped_here is not None else ""
            except Exception as e:  # a condition that cannot be read here is written down
                skipped_here = f"(condition raised {type(e).__name__})"
            try:
                xfail_here = evaluate_xfail_marks(item)
                xfail_here = f"strict={xfail_here.strict} {xfail_here.reason}" if xfail_here else ""
            except Exception as e:
                xfail_here = f"(condition raised {type(e).__name__})"
            key_now = _shard_key_as_conftest(item)
            key_meant = f"group:{group_name}" if group_name else item.nodeid
            if dealt is not None:
                shard = dealt[id(item)]
            else:
                shard = zlib.crc32(key_now.encode()) % CLOUD_SHARDS
            self.rows.append(
                {
                    "nodeid": item.nodeid,
                    "file": item.path.name,
                    "tier": tier,
                    "xdist_group": group_name,
                    "shard": shard,
                    "shard_if_by_group": zlib.crc32(key_meant.encode()) % CLOUD_SHARDS,
                    "skip_marks": " | ".join(skip_reasons),
                    "skips_here": skipped_here,
                    "xfail_marks": " | ".join(xfail_reasons),
                    "xfail_here": xfail_here,
                    "params": len(getattr(getattr(item, "callspec", None), "params", {}) or {}),
                    "timing_key": _timing_key(session, item),
                    "marks": " ".join(sorted(marks & HARNESS_MARKS)),
                }
            )


# The marks the conftest puts on by its lists besides the tiers (package 128, step 2).
HARNESS_MARKS = frozenset({"every_hull", "every_scenario"})


def _conftest(session):
    """The suite's own conftest module, as pytest loaded it."""
    want = (ROOT / "tests" / "conftest.py").resolve()
    for plugin in session.config.pluginmanager.get_plugins():
        f = getattr(plugin, "__file__", None)
        if f and Path(f).resolve() == want:
            return plugin
    return None


def _shards_as_conftest(session) -> dict[int, int] | None:
    """Each item's shard of `CLOUD_SHARDS` as tests/conftest.py deals them (package 128,
    step 2: the groups whole, by measured time), from the conftest's own functions; None on
    a tree whose conftest shards by the crc32 of the id (step 1's rule, read by
    `_shard_key_as_conftest`)."""
    c = _conftest(session)
    if c is None or not hasattr(c, "_deal"):
        return None
    units = c._units(session.items, c._read_timings())
    where = c._deal(units, CLOUD_SHARDS)
    return {id(i): where[name] for _, name, its in units for i in its}


def _timing_key(session, item) -> str:
    c = _conftest(session)
    return c.timing_key(item) if c is not None and hasattr(c, "timing_key") else ""


INVENTORY_HEADER = [
    "nodeid",
    "file",
    "tier",
    "xdist_group",
    "shard",
    "shard_if_by_group",
    "skip_marks",
    "skips_here",
    "xfail_marks",
    "xfail_here",
    "params",
    "timing_key",
    "marks",
]


def collect_inventory() -> list[dict]:
    rec = _Recorder()
    if str(ROOT) not in sys.path:  # as `python -m pytest` from the root has it
        sys.path.insert(0, str(ROOT))
    env_shard = os.environ.pop("FREESAIL_SHARD", None)
    try:
        code = pytest.main(
            ["--collect-only", "-q", "--slow", "-p", "no:cacheprovider"],
            plugins=[rec],
        )
    finally:
        if env_shard is not None:
            os.environ["FREESAIL_SHARD"] = env_shard
    if code not in (0, 5):
        raise SystemExit(f"collection failed ({code})")
    return rec.rows


def collect_shard(index: int, total: int) -> set[str]:
    """The node ids pytest keeps under `FREESAIL_SHARD=index/total`, collected in a process
    of its own as the cloud's job collects them."""
    env = dict(os.environ, FREESAIL_SHARD=f"{index}/{total}")
    out = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-o",
            "addopts=",  # the project's own -q beside this one would print counts, not ids
            "-q",
            "--slow",
            "-p",
            "no:cacheprovider",
        ],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    return {
        ln.rstrip("\n") for ln in out.stdout.splitlines() if ln.startswith("tests/") and "::" in ln
    }


def cmd_inventory(args) -> None:
    os.chdir(ROOT)
    rows = collect_inventory()
    out = Path(args.out)
    write_table(
        out / "inventory.csv",
        "every test id collected with --slow; tier, xdist group, cloud shard (FREESAIL_SHARD "
        "of 6 as tests/conftest.py computes it, and as it would be by group), skip/xfail marks "
        "and whether they hold on this machine",
        INVENTORY_HEADER,
        [[r[h] for h in INVENTORY_HEADER] for r in rows],
    )
    by_file: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    by_shard: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    tiers = ("fast", "slow", "pace", "browser")
    for r in rows:
        by_file[r["file"]][r["tier"]] += 1
        by_shard[r["shard"]][r["tier"]] += 1
    write_table(
        out / "counts-by-file.csv",
        "tests per file and tier (collected with --slow)",
        ["file", *tiers, "total"],
        [
            [f, *(c[t] for t in tiers), sum(c.values())]
            for f, c in sorted(by_file.items(), key=lambda kv: -sum(kv[1].values()))
        ],
    )
    write_table(
        out / "counts-by-shard.csv",
        "tests per cloud shard (FREESAIL_SHARD i/6, today's key) and tier",
        ["shard", *tiers, "total"],
        [[s, *(c[t] for t in tiers), sum(c.values())] for s, c in sorted(by_shard.items())],
    )
    totals = defaultdict(int)
    for r in rows:
        totals[r["tier"]] += 1
    groups = {r["xdist_group"] for r in rows if r["xdist_group"]}
    print(
        f"{len(rows)} tests in {len(by_file)} files; by tier {dict(totals)}; {len(groups)} groups"
    )
    if args.verify_shards:
        mismatched = 0
        seen: set[str] = set()
        twice: set[str] = set()
        mine = {r["nodeid"]: r["shard"] for r in rows}
        for i in range(CLOUD_SHARDS):
            got = collect_shard(i, CLOUD_SHARDS)
            twice |= seen & got
            seen |= got
            wrong = [n for n in got if mine.get(n) != i]
            mismatched += len(wrong)
            print(f"shard {i}: {len(got)} collected, {len(wrong)} not where the table says")
        missing = set(mine) - seen
        extra = seen - set(mine)
        print(
            f"verify: {mismatched} misplaced, {len(missing)} in no shard, {len(twice)} in two, "
            f"{len(extra)} not in the unsharded collection"
        )


# ---------------------------------------------------------------------------
# B. The times of one run
# ---------------------------------------------------------------------------

_DURATION = re.compile(r"^\s*(\d+(?:\.\d+)?)s\s+(setup|call|teardown)\s+(\S.*)$")


def parse_durations(text: str) -> dict[str, dict[str, float]]:
    """pytest's `--durations=0 --durations-min=0` lines: node id -> phase -> seconds."""
    times: dict[str, dict[str, float]] = defaultdict(dict)
    for line in text.splitlines():
        line = re.sub(r"^\d{4}-\d\d-\d\dT[\d:.]+Z ", "", line)  # a cloud log's stamp
        m = _DURATION.match(line)
        if m:
            times[m.group(3).strip()][m.group(2)] = float(m.group(1))
    return times


def _junit_nodeid(classname: str, name: str, known: dict[tuple[str, str], str]) -> str:
    return known.get((classname, name), f"{classname}::{name}")


def parse_junit(path: Path, nodeids: list[str]) -> dict[str, tuple[str, str]]:
    """The junit file's outcome and message for each test: passed, failed, error, skipped."""
    known: dict[tuple[str, str], str] = {}
    for n in nodeids:
        file_part, _, rest = n.partition("::")
        parts = rest.split("::")
        cls = file_part.removesuffix(".py").replace("/", ".")
        if len(parts) > 1:
            cls += "." + ".".join(parts[:-1])
        known[(cls, parts[-1])] = n
    out: dict[str, tuple[str, str]] = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        nid = _junit_nodeid(case.get("classname", ""), case.get("name", ""), known)
        outcome, msg = "passed", ""
        for child in case:
            if child.tag in ("failure", "error", "skipped"):
                outcome = {"failure": "failed", "error": "error", "skipped": "skipped"}[child.tag]
                msg = (child.get("message") or "")[:300].replace("\n", " ")
                if child.tag == "skipped" and child.get("type") == "pytest.xfail":
                    outcome = "xfailed"
                break
        out[nid] = (outcome, msg)
    return out


def cmd_times(args) -> None:
    inv = {r["nodeid"]: r for r in read_table(Path(args.inventory))}
    times: dict[str, dict[str, float]] = {}
    for d in args.durations:  # several runs (the six shards) make one table
        times.update(parse_durations(Path(d).read_text(encoding="utf-8", errors="replace")))
    outcomes: dict[str, tuple[str, str]] = {}
    for j in args.junit:
        outcomes.update(parse_junit(Path(j), list(inv)))
    out = Path(args.out)
    label = args.label
    rows = []
    for nid, ph in times.items():
        r = inv.get(nid, {})
        s, c, t = ph.get("setup", 0.0), ph.get("call", 0.0), ph.get("teardown", 0.0)
        oc, msg = outcomes.get(nid, ("", ""))
        rows.append(
            [
                nid,
                r.get("file", nid.split("::")[0].rsplit("/", 1)[-1]),
                r.get("tier", "?"),
                r.get("xdist_group", ""),
                r.get("shard", ""),
                f"{s:.3f}",
                f"{c:.3f}",
                f"{t:.3f}",
                f"{s + c + t:.3f}",
                oc,
                msg,
            ]
        )
    rows.sort(key=lambda x: -float(x[8]))
    write_table(
        out / f"times-{label}.csv",
        f"per-test seconds of the run '{label}' ({args.what}); setup holds a module fixture's "
        "build when the test was the first of its worker to read it",
        [
            "nodeid",
            "file",
            "tier",
            "xdist_group",
            "shard",
            "setup",
            "call",
            "teardown",
            "total",
            "outcome",
            "message",
        ],
        rows,
    )
    _rollups(out, label, args.what, rows, inv)
    total = sum(float(x[8]) for x in rows)
    print(f"{label}: {len(rows)} tests timed, {total / 3600:.2f} h of test time in all")


def _rollups(out: Path, label: str, what: str, rows: list[list], inv: dict) -> None:
    by_file: dict[str, list[float]] = defaultdict(lambda: [0, 0.0, 0.0])
    by_group: dict[str, list] = defaultdict(lambda: [0, 0.0, 0.0, "", ""])
    by_shard: dict[str, list[float]] = defaultdict(lambda: [0, 0.0])
    for nid, file, _tier, group, shard, s, _c, _t, tot, *_ in rows:
        f = by_file[file]
        f[0] += 1
        f[1] += float(tot)
        f[2] = max(f[2], float(tot))
        if group:
            g = by_group[group]
            g[0] += 1
            g[1] += float(tot)
            if float(s) > g[2]:
                g[2], g[3] = float(s), nid
            g[4] = file
        sh = by_shard[str(shard)]
        sh[0] += 1
        sh[1] += float(tot)
    group_sizes: dict[str, int] = defaultdict(int)
    for r in inv.values():
        if r.get("xdist_group"):
            group_sizes[r["xdist_group"]] += 1
    write_table(
        out / f"times-{label}-by-file.csv",
        f"seconds by file, run '{label}' ({what})",
        ["file", "tests", "seconds", "dearest_test_s"],
        [
            [k, v[0], f"{v[1]:.1f}", f"{v[2]:.1f}"]
            for k, v in sorted(by_file.items(), key=lambda kv: -kv[1][1])
        ],
    )
    write_table(
        out / f"times-{label}-by-group.csv",
        f"seconds by xdist group (a module-scoped world and the tests that share it), run "
        f"'{label}' ({what}); build_s is the dearest setup in the group, the fixture's build "
        "where the group ran whole on one worker",
        ["group", "file", "tests_run", "tests_in_group", "seconds", "build_s", "built_by"],
        [
            [k, v[4], v[0], group_sizes.get(k, ""), f"{v[1]:.1f}", f"{v[2]:.1f}", v[3]]
            for k, v in sorted(by_group.items(), key=lambda kv: -kv[1][1])
        ],
    )
    write_table(
        out / f"times-{label}-by-shard.csv",
        f"seconds by cloud shard (today's key), run '{label}' ({what}); test time summed, "
        "not a wall",
        ["shard", "tests", "seconds"],
        [[k, v[0], f"{v[1]:.1f}"] for k, v in sorted(by_shard.items())],
    )


# ---------------------------------------------------------------------------
# B. The cloud's runs of "whole suite"
# ---------------------------------------------------------------------------


def _get(url: str, raw: bool = False):
    req = urllib.request.Request(
        url, headers={"Accept": "application/vnd.github+json", "User-Agent": "test-census"}
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = resp.read()
    return body.decode("utf-8", errors="replace") if raw else json.loads(body)


def _secs(a: str | None, b: str | None) -> float | None:
    if not a or not b:
        return None
    f = "%Y-%m-%dT%H:%M:%SZ"
    return (_dt.datetime.strptime(b, f) - _dt.datetime.strptime(a, f)).total_seconds()


_SUMMARY = re.compile(r"^(\S+Z) =*\s*(\d+ (?:passed|failed|error).*?) in ([\d.]+)s", re.M)
_START = re.compile(r"^(\S+Z) bringing up nodes", re.M)


def cmd_cloud(args) -> None:
    out = Path(args.out)
    runs = _get(f"{REPO_API}/actions/workflows/{WORKFLOW}/runs?per_page=50&status=completed")
    chosen = [r for r in runs["workflow_runs"] if r["conclusion"] in ("success", "failure")]
    chosen = chosen[: args.runs]
    job_rows, slow_rows, flaky_rows = [], [], []
    by_sha: dict[str, list[tuple[int, str, str]]] = defaultdict(list)
    for run in runs["workflow_runs"]:
        by_sha[run["head_sha"]].append((run["run_number"], run["conclusion"] or "", run["id"]))
    for run in chosen:
        jobs = _get(f"{run['jobs_url']}?per_page=100")["jobs"]
        for j in jobs:
            wall = _secs(j["started_at"], j["completed_at"])
            queued = _secs(run["created_at"], j["started_at"])
            row = [
                run["run_number"],
                run["id"],
                run["head_sha"][:10],
                run["head_branch"],
                j["name"],
                j["conclusion"],
                j["started_at"],
                j["completed_at"],
                f"{wall / 60:.1f}" if wall is not None else "",
                f"{queued / 60:.1f}" if queued is not None else "",
                "",
                "",
                "",
            ]
            if args.logs and "shard" in j["name"]:
                try:
                    log = _get(f"{REPO_API}/actions/jobs/{j['id']}/logs", raw=True)
                except OSError as e:
                    log = ""
                    row[10] = f"log unread: {e}"
                if log:
                    if args.keep_logs:
                        keep = Path(args.keep_logs)
                        keep.mkdir(parents=True, exist_ok=True)
                        (keep / f"run{run['run_number']}-job{j['id']}.log").write_text(
                            log, encoding="utf-8"
                        )
                    m = _START.search(log)
                    sm = list(_SUMMARY.finditer(log))
                    row[10] = sm[-1].group(2) if sm else ""
                    row[11] = sm[-1].group(3) if sm else ""
                    row[12] = m.group(1)[:19] + "Z" if m else ""
                    for nid, ph in parse_durations(log).items():
                        for phase, sec in ph.items():
                            slow_rows.append([run["run_number"], j["name"], nid, phase, sec])
            job_rows.append(row)
    for sha, rs in by_sha.items():
        verdicts = {c for _, c, _ in rs}
        if "failure" in verdicts and "success" in verdicts:
            flaky_rows.append([sha[:10], " ".join(f"#{n}:{c}" for n, c, _ in sorted(rs))])
    write_table(
        out / "cloud-jobs.csv",
        f"the jobs of the last {len(chosen)} completed runs of the workflow 'whole suite' "
        "(public API); wall = completed - started, queued = started - run created",
        [
            "run",
            "run_id",
            "sha",
            "branch",
            "job",
            "conclusion",
            "started",
            "completed",
            "wall_min",
            "queued_min",
            "summary",
            "pytest_s",
            "items",
        ],
        job_rows,
    )
    write_table(
        out / "cloud-slowest.csv",
        "the slowest tests each shard's log prints (--durations=40 --durations-min=20)",
        ["run", "job", "nodeid", "phase", "seconds"],
        slow_rows,
    )
    write_table(
        out / "cloud-same-tree-verdicts.csv",
        "commits run more than once by 'whole suite' with a failure and a success on the same "
        "tree (of the last 50 runs)",
        ["sha", "runs"],
        flaky_rows,
    )
    print(f"{len(chosen)} runs, {len(job_rows)} jobs, {len(slow_rows)} slow lines")


# ---------------------------------------------------------------------------
# B and G. The shards modelled
# ---------------------------------------------------------------------------


def _schedule(units: list[tuple[str, float]], workers: int) -> float:
    """A shard's wall on `workers` workers by list scheduling in the given order (xdist's
    loadgroup hands out groups and tests as workers free up): the last worker's finish."""
    loads = [0.0] * workers
    for _, cost in units:
        i = loads.index(min(loads))
        loads[i] += cost
    return max(loads) if loads else 0.0


def _units(nodeids: list[str], inv: dict, cost: dict[str, tuple[float, float]]):
    """The units one shard hands to its workers: each group whole (its build paid once in
    this shard, the dearest setup of its tests here) and every other test alone."""
    groups: dict[str, list[str]] = defaultdict(list)
    units: list[tuple[str, float]] = []
    for n in nodeids:
        g = inv[n]["xdist_group"]
        if g:
            if g not in groups:
                units.append((f"group:{g}", 0.0))
            groups[g].append(n)
        else:
            units.append((n, sum(cost.get(n, (0.0, 0.0)))))
    out = []
    for name, c in units:
        if name.startswith("group:"):
            members = groups[name[6:]]
            build = max(cost.get(n, (0.0, 0.0))[0] for n in members)
            c = build + sum(cost.get(n, (0.0, 0.0))[1] for n in members)
        out.append((name, c))
    return out


def cmd_shards(args) -> None:
    inv = {r["nodeid"]: r for r in read_table(Path(args.inventory))}
    # (setup, call+teardown); a group's build is its dearest setup, other setups are cheap
    cost: dict[str, tuple[float, float]] = {}
    for t in args.times:
        for r in read_table(Path(t)):
            cost[r["nodeid"]] = (float(r["setup"]), float(r["call"]) + float(r["teardown"]))
    selected = [n for n, r in inv.items() if r["tier"] in ("fast", "slow", "browser")]
    n, w = args.shards, args.workers
    rows = []

    def report(name: str, assign: dict[str, int], shards: int, dearest_first=False) -> None:
        per: dict[int, list[str]] = defaultdict(list)
        for nid in selected:
            per[assign[nid]].append(nid)
        walls = []
        for s in range(shards):
            units = _units(per[s], inv, cost)
            if dearest_first:  # the shard's own items sorted dearest first before xdist
                units.sort(key=lambda u: -u[1])
            walls.append(_schedule(units, w))
            rows.append(
                [
                    name,
                    s,
                    len(per[s]),
                    f"{sum(c for _, c in units) / 60:.1f}",
                    f"{walls[-1] / 60:.1f}",
                ]
            )
        rows.append([name, "max/min", "", "", f"{max(walls) / 60:.1f}/{min(walls) / 60:.1f}"])

    def by_key(key, shards: int) -> dict[str, int]:
        return {nid: zlib.crc32(key(nid).encode()) % shards for nid in selected}

    def grp(nid: str) -> str:
        g = inv[nid]["xdist_group"]
        return f"group:{g}" if g else nid

    # today's split is the shard the inventory recorded from the true id at collection; a
    # written id may be masked (`_masked`), and its hash would put it in another shard
    today = (
        {nid: int(inv[nid]["shard"]) for nid in selected}
        if n == CLOUD_SHARDS
        else by_key(lambda x: x, n)
    )
    report(f"today: crc32(node id) % {n}", today, n)
    report(f"by group: crc32(group or node id) % {n}", by_key(grp, n), n)
    report(f"by file: crc32(file) % {n}", by_key(lambda x: inv[x]["file"], n), n)
    for shards in sorted({n, *args.also}):
        # measured: the units (groups whole, other tests alone) dealt dearest first to the
        # shard with the least so far
        whole = _units(selected, inv, cost)
        loads = [0.0] * shards
        assign_unit: dict[str, int] = {}
        for name, c in sorted(whole, key=lambda u: -u[1]):
            i = loads.index(min(loads))
            loads[i] += c
            assign_unit[name] = i
        assign = {nid: assign_unit[grp(nid)] for nid in selected}
        report(
            f"by measured time: groups whole, dealt dearest first, {shards} shards", assign, shards
        )
        report(
            f"by measured time, and each shard run dearest first: {shards} shards",
            assign,
            shards,
            dearest_first=True,
        )
    report(f"today's split, each shard run dearest first: {n}", today, n, True)
    write_table(
        Path(args.out) / "shard-model.csv",
        f"the shards' expected walls (minutes) on {w} workers each, modelled from measured "
        "per-test times: a group's build paid once in each shard holding any of its tests, "
        "units list-scheduled in collection order; test time at this machine's speed, not the "
        "cloud's",
        ["split", "shard", "tests", "test_minutes", "expected_wall_minutes"],
        rows,
    )
    for r in rows:
        if r[1] == "max/min":
            print(f"{r[0]}: wall max/min {r[4]} min")


# ---------------------------------------------------------------------------
# C and E. A reading of the test files
# ---------------------------------------------------------------------------

_CLOCK_CALLS = {"perf_counter", "monotonic", "time", "process_time", "perf_counter_ns"}
_WAIT_CALLS = {
    "sleep",
    "wait",
    "wait_for",
    "wait_for_timeout",
    "wait_for_selector",
    "join",
    "connect",
    "create_connection",
    "urlopen",
    "Popen",
    "launch",
}


def _call_name(node: ast.Call) -> str:
    f = node.func
    return f.id if isinstance(f, ast.Name) else getattr(f, "attr", "")


def _asserts_in(fn: ast.AST) -> int:
    n = 0
    for node in ast.walk(fn):
        if isinstance(node, ast.Assert):
            n += 1
        elif isinstance(node, ast.Call):
            name = _call_name(node)
            if name in ("raises", "warns", "fail", "approx") or name.startswith("assert"):
                n += 1
            elif name.startswith(("_assert", "check", "_check", "expect", "_expect")):
                n += 1
    return n


def _const_assert(node: ast.Assert) -> bool:
    t = node.test
    return isinstance(t, ast.Constant) or (
        isinstance(t, ast.Compare)
        and isinstance(t.left, ast.Constant)
        and all(isinstance(c, ast.Constant) for c in t.comparators)
    )


def _while_unbounded(node: ast.While) -> bool:
    """A `while` with no `break` that counts, no bound in its test and no `for` beside: a loop
    that waits for a state and runs for ever when the state never comes."""
    t = node.test
    bound_words = {"deadline", "limit", "budget", "tries", "attempts", "max_ticks", "end", "until"}
    if isinstance(t, ast.Constant) and t.value is True:
        # `while True` ends only at its `break`: bounded if the body reads a bound (a
        # deadline, the clock, a count compared with a number), else it waits on a state
        body = [n for stmt in node.body for n in ast.walk(stmt)]
        if not any(isinstance(n, ast.Break) for n in body):
            return True
        read = {n.id for n in body if isinstance(n, ast.Name)}
        read |= {n.attr for n in body if isinstance(n, ast.Attribute)}
        if read & (bound_words | {"monotonic", "perf_counter", "time"}):
            return False
        return not any(
            isinstance(n, ast.Compare)
            and any(isinstance(c, ast.Constant) and isinstance(c.value, int) for c in n.comparators)
            and any(isinstance(op, (ast.Lt, ast.LtE, ast.Gt, ast.GtE)) for op in n.ops)
            for n in body
        )
    names = {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}
    attrs = {n.attr for n in ast.walk(t) if isinstance(n, ast.Attribute)}
    compares_number = any(
        isinstance(n, ast.Compare)
        and any(
            isinstance(c, ast.Constant) and isinstance(c.value, (int, float)) for c in n.comparators
        )
        for n in ast.walk(t)
    )
    if compares_number or names & bound_words or attrs & bound_words:
        return False
    for n in ast.walk(t):
        if isinstance(n, ast.Compare) and any(
            isinstance(op, (ast.Lt, ast.LtE, ast.Gt, ast.GtE)) for op in n.ops
        ):
            return False
    return True


def cmd_scan(args) -> None:
    rows = []
    root = Path(args.root).resolve() if args.root else ROOT
    for path in sorted((root / "tests").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        rel = path.relative_to(root).as_posix()
        helpers_assert = {
            fn.name
            for fn in ast.walk(tree)
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))
            and not fn.name.startswith("test_")
            and _asserts_in(fn)
        }
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            is_test = fn.name.startswith("test_")
            if is_test:
                calls_helper = any(
                    isinstance(n, ast.Call) and _call_name(n) in helpers_assert
                    for n in ast.walk(fn)
                )
                if not _asserts_in(fn) and not calls_helper:
                    rows.append(
                        [
                            rel,
                            fn.lineno,
                            fn.name,
                            "no-assert",
                            "no assert, no pytest.raises, no helper of the file that asserts",
                        ]
                    )
            for node in ast.walk(fn):
                if isinstance(node, ast.Assert) and _const_assert(node):
                    rows.append(
                        [rel, node.lineno, fn.name, "constant-assert", ast.unparse(node.test)[:120]]
                    )
                elif isinstance(node, ast.While) and _while_unbounded(node):
                    rows.append(
                        [rel, node.lineno, fn.name, "unbounded-while", ast.unparse(node.test)[:120]]
                    )
                elif (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr in ("receive_json", "receive_text", "receive_bytes")
                    and not any(k.arg == "timeout" for k in node.keywords)
                ):
                    # a socket read with no timeout waits for ever for a message never sent
                    rows.append([rel, node.lineno, fn.name, "blocking-receive", ast.unparse(node)])
                elif isinstance(node, ast.Try):
                    for h in node.handlers:
                        swallow = all(isinstance(b, (ast.Pass, ast.Continue)) for b in h.body)
                        broad = h.type is None or (
                            isinstance(h.type, ast.Name)
                            and h.type.id in ("Exception", "BaseException", "AssertionError")
                        )
                        if swallow and broad:
                            rows.append(
                                [
                                    rel,
                                    h.lineno,
                                    fn.name,
                                    "swallowing-except",
                                    ast.unparse(h.type) if h.type else "bare except",
                                ]
                            )
                elif isinstance(node, ast.Call):
                    name = _call_name(node)
                    if name in _WAIT_CALLS and name != "join" or (name == "join" and not node.args):
                        rows.append(
                            [rel, node.lineno, fn.name, f"wait:{name}", ast.unparse(node)[:120]]
                        )
                    elif (
                        name in _CLOCK_CALLS
                        and isinstance(node.func, ast.Attribute)
                        and (getattr(node.func.value, "id", "") == "time")
                    ):
                        rows.append(
                            [rel, node.lineno, fn.name, f"clock:{name}", ast.unparse(node)[:120]]
                        )
    seen = set()
    unique = []
    for r in rows:
        k = (r[0], r[1], r[3])
        if k not in seen:
            seen.add(k)
            unique.append(r)
    write_table(
        Path(args.out) / "scan.csv",
        "a reading of tests/*.py by the syntax tree (tools/test_census.py scan): candidates, "
        "each to be read by a person before it is called a fault",
        ["file", "line", "function", "kind", "text"],
        unique,
    )
    kinds: dict[str, int] = defaultdict(int)
    for r in unique:
        kinds[r[3].split(":")[0]] += 1
    print(dict(kinds))


# ---------------------------------------------------------------------------
# E. Changed copies of the game, by trial
# ---------------------------------------------------------------------------

# The areas and their modules, and how many changed copies each gets: chosen from the game's
# own files before the tests were read (package 128's brief: the core of the simulation,
# the orders, the captains, the crew, the combat, the served readings and the saves).
MUTANT_AREAS: dict[str, tuple[int, tuple[str, ...]]] = {
    "core": (
        16,
        (
            "freesail/core/world.py",
            "freesail/physics/hull.py",
            "freesail/physics/sails.py",
            "freesail/physics/motion.py",
            "freesail/physics/integrate.py",
            "freesail/physics/wind.py",
            "freesail/world/weather.py",
            "freesail/world/tide.py",
        ),
    ),
    "orders": (
        14,
        (
            "freesail/orders/verbs.py",
            "freesail/orders/navigation.py",
            "freesail/orders/grammar.py",
            "freesail/world/orders.py",
        ),
    ),
    "captains": (14, ("freesail/world/captains.py", "freesail/world/brains.py")),
    "crew": (
        14,
        (
            "freesail/world/crews.py",
            "freesail/crew/health.py",
            "freesail/crew/bill.py",
            "freesail/crew/hands.py",
            "freesail/orders/stations.py",
        ),
    ),
    "combat": (
        14,
        (
            "freesail/combat/guns.py",
            "freesail/combat/hits.py",
            "freesail/combat/shot.py",
            "freesail/combat/morale.py",
            "freesail/orders/gunnery.py",
            "freesail/world/prizes.py",
        ),
    ),
    "readings": (
        14,
        ("freesail/api/readings.py", "freesail/ui/server.py", "freesail/world/lookout.py"),
    ),
    "saves": (
        14,
        (
            "freesail/core/replay.py",
            "freesail/core/checkpoint_names.py",
            "freesail/core/rng.py",
            "freesail/core/clock.py",
        ),
    ),
}
MUTANT_SEED = 128

_SWAP_CMP = {
    ast.Lt: ast.LtE,
    ast.LtE: ast.Lt,
    ast.Gt: ast.GtE,
    ast.GtE: ast.Gt,
    ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq,
    ast.In: ast.NotIn,
    ast.NotIn: ast.In,
    ast.Is: ast.IsNot,
    ast.IsNot: ast.Is,
}
_SWAP_BIN = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult}


def _mutation_points(src: str) -> list[tuple[ast.AST, str, str]]:
    """Every place in a module a single small change can be made: (node, kind, new text).
    Docstrings, f-strings, annotations and type-checking blocks are passed over."""
    import copy as _copy

    tree = ast.parse(src)
    skip: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr | ast.arg):
            skip.update(id(n) for n in ast.walk(node))
        if isinstance(node, ast.AnnAssign | ast.FunctionDef | ast.AsyncFunctionDef):
            ann = [node.annotation] if isinstance(node, ast.AnnAssign) else [node.returns]
            for a in ann:
                if a is not None:
                    skip.update(id(n) for n in ast.walk(a))
        if isinstance(node, ast.If) and "TYPE_CHECKING" in ast.unparse(node.test):
            skip.update(id(n) for n in ast.walk(node))
    points = []
    for node in ast.walk(tree):
        if id(node) in skip or not hasattr(node, "lineno"):
            continue
        if isinstance(node, ast.Compare) and type(node.ops[0]) in _SWAP_CMP:
            m = _copy.deepcopy(node)
            m.ops[0] = _SWAP_CMP[type(node.ops[0])]()
            points.append((node, "compare", f"({ast.unparse(m)})"))
        elif isinstance(node, ast.BinOp) and type(node.op) in _SWAP_BIN:
            m = _copy.deepcopy(node)
            m.op = _SWAP_BIN[type(node.op)]()
            points.append((node, "arith", f"({ast.unparse(m)})"))
        elif isinstance(node, ast.BoolOp):
            m = _copy.deepcopy(node)
            m.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
            points.append((node, "bool", f"({ast.unparse(m)})"))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            points.append((node, "not", f"({ast.unparse(node.operand)})"))
        elif (
            isinstance(node, ast.Constant)
            and isinstance(node.value, int | float)
            and not isinstance(node.value, bool)
        ):
            v = node.value
            new = v + 1 if isinstance(v, int) else (v * 1.1 if v else 0.1)
            points.append((node, "constant", repr(new)))
    return points


def choose_mutants(seed: int = MUTANT_SEED) -> list[dict]:
    """The declared sample: in each area, every mutation point of its modules numbered in
    file and source order, and the area's count drawn from them by a seeded generator."""
    import random

    rng = random.Random(seed)
    chosen = []
    for area, (count, files) in MUTANT_AREAS.items():
        pool = []
        for rel in files:
            src = (ROOT / rel).read_text(encoding="utf-8")
            for node, kind, new in _mutation_points(src):
                pool.append((rel, node, kind, new, src))
        pool.sort(key=lambda p: (p[0], p[1].lineno, p[1].col_offset, p[2]))
        for rel, node, kind, new, src in sorted(
            rng.sample(pool, count), key=lambda p: (p[0], p[1].lineno)
        ):
            before = ast.get_source_segment(src, node) or ""
            chosen.append(
                {
                    "id": f"M{len(chosen) + 1:03d}",
                    "area": area,
                    "file": rel,
                    "line": node.lineno,
                    "col": node.col_offset,
                    "end_line": node.end_lineno,
                    "end_col": node.end_col_offset,
                    "kind": kind,
                    "before": before.replace("\n", " ")[:200],
                    "after": new.replace("\n", " ")[:200],
                }
            )
    return chosen


MUTANT_HEADER = [
    "id",
    "area",
    "file",
    "line",
    "col",
    "end_line",
    "end_col",
    "kind",
    "before",
    "after",
]


def cmd_mutants(args) -> None:
    rows = choose_mutants(args.seed)
    write_table(
        Path(args.out) / "mutants.csv",
        f"the declared sample of changed copies of the game (seed {args.seed}; areas and counts "
        "in tools/test_census.py MUTANT_AREAS; one change each: a comparison, an arithmetic "
        "operator, an and/or, a not, or a number)",
        MUTANT_HEADER,
        [[r[h] for h in MUTANT_HEADER] for r in rows],
    )
    print(f"{len(rows)} mutants written")


def _apply(src: str, m: dict) -> str:
    lines = src.splitlines(keepends=True)
    start = sum(len(x) for x in lines[: int(m["line"]) - 1]) + _byte_col(lines, m, "line", "col")
    end = sum(len(x) for x in lines[: int(m["end_line"]) - 1]) + _byte_col(
        lines, m, "end_line", "end_col"
    )
    for node, _kind, new in _mutation_points(src):
        if (node.lineno, node.col_offset, node.end_lineno, node.end_col_offset) == (
            int(m["line"]),
            int(m["col"]),
            int(m["end_line"]),
            int(m["end_col"]),
        ) and new.replace("\n", " ")[:200] == m["after"]:
            out = src[:start] + new + src[end:]
            ast.parse(out)
            return out
    raise ValueError(f"{m['id']}: the point is not in {m['file']} as it was chosen")


def _byte_col(lines: list[str], m: dict, line_key: str, col_key: str) -> int:
    """ast's columns are UTF-8 byte offsets; the text's are characters."""
    line = lines[int(m[line_key]) - 1]
    return len(line.encode("utf-8")[: int(m[col_key])].decode("utf-8", errors="ignore"))


_IMPORTS: dict[Path, list[tuple[str, list[ast.AST]]]] = {}


def _imports_of(tests_dir: Path) -> list[tuple[str, list[ast.AST]]]:
    if tests_dir not in _IMPORTS:
        _IMPORTS[tests_dir] = [
            (
                path.name,
                [
                    n
                    for n in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
                    if isinstance(n, ast.Import | ast.ImportFrom)
                ],
            )
            for path in sorted(tests_dir.glob("test_*.py"))
        ]
    return _IMPORTS[tests_dir]


def tests_importing(module_rel: str, tests_dir: Path) -> list[str]:
    """The test files that import the changed module by name."""
    dotted = module_rel.removesuffix(".py").replace("/", ".")
    parent, _, leaf = dotted.rpartition(".")
    found = []
    for name, imports in _imports_of(tests_dir):
        for node in imports:
            if (
                isinstance(node, ast.ImportFrom)
                and node.module
                and (
                    node.module == dotted
                    or node.module.startswith(dotted + ".")
                    or (node.module == parent and any(a.name == leaf for a in node.names))
                )
            ):
                found.append(name)
                break
            if isinstance(node, ast.Import) and any(
                a.name == dotted or a.name.startswith(dotted + ".") for a in node.names
            ):
                found.append(name)
                break
    return found


_LEFT_OUT_PLUGIN = '''"""Leaves out of a census trial the tests named in census_left_out.txt."""

from pathlib import Path

_NAMES = set(Path(__file__).with_name("census_left_out.txt").read_text().split("\\n"))


def pytest_collection_modifyitems(config, items):
    gone = [i for i in items if i.nodeid in _NAMES]
    if gone:
        items[:] = [i for i in items if i.nodeid not in _NAMES]
        config.hook.pytest_deselected(items=gone)
'''


_ONLY_PLUGIN = '''"""Keeps in a census trial only the tests named in census_only.txt."""

from pathlib import Path

_NAMES = set(Path(__file__).with_name("census_only.txt").read_text().split("\\n"))


def pytest_collection_modifyitems(config, items):
    gone = [i for i in items if i.nodeid not in _NAMES]
    if gone:
        items[:] = [i for i in items if i.nodeid in _NAMES]
        config.hook.pytest_deselected(items=gone)
'''


def _tests_reaching(data_files: list[str], mutants: list[dict]) -> dict[str, set[str]]:
    """For each changed copy, the test ids whose context ran a line it changes."""
    import coverage  # only the covered trial needs it

    want: dict[str, list[dict]] = {}
    for m in mutants:
        want.setdefault(m["file"], []).append(m)
    found: dict[str, set[str]] = {m["id"]: set() for m in mutants}
    for path in data_files:
        data = coverage.CoverageData(path)
        data.read()
        for measured in data.measured_files():
            rel = measured.replace("\\", "/")
            for name, ms in want.items():
                if not rel.endswith(name):
                    continue
                by_line = data.contexts_by_lineno(measured)
                for m in ms:
                    for ln in range(int(m["line"]), int(m.get("end_line") or m["line"]) + 1):
                        for ctx in by_line.get(ln, []):
                            if ctx:
                                found[m["id"]].add(ctx.rsplit("|", 1)[0])
    return found


def cmd_confirm(args) -> None:
    """Each kill of a trial checked: the killing test alone, with the change and without."""
    signal.signal(signal.SIGTERM, _stop_on_term)
    copy = Path(args.copy).resolve()
    if copy == ROOT or ROOT in copy.parents:
        raise SystemExit("the changed copies are made outside the checkout")
    mutants = {m["id"]: m for m in read_table(Path(args.mutants))}
    out = Path(args.out)
    done = {r["id"] for r in read_table(out)} if out.exists() else set()
    if not out.exists():
        write_table(
            out,
            "each kill of the trial checked by its killing test run alone in the copy, twice "
            "with the change (both must fail) and once without (it must pass): confirmed, or "
            "not (the kill was the test's own luck or order)",
            ["id", "test", "with_change_1", "with_change_2", "without", "verdict"],
            [],
        )
    for table in args.trials:
        for r in read_table(Path(table)):
            first = r.get("first_failure", "")
            if r["id"] in done or not first.startswith("FAILED ") or r["id"] in args.skip:
                continue
            test = first.removeprefix("FAILED ").split(" - ", 1)[0].strip()
            m = mutants[r["id"]]
            target = copy / m["file"]
            original = target.read_text(encoding="utf-8")
            codes = []
            try:
                target.write_text(_apply(original, m), encoding="utf-8")
                for _ in range(2):
                    codes.append(_run_alone(copy, test, args.limit))
            finally:
                target.write_text(original, encoding="utf-8")
            codes.append(_run_alone(copy, test, args.limit))
            verdict = (
                "confirmed"
                if codes[0] != 0 and codes[1] != 0 and codes[2] == 0
                else "not confirmed"
            )
            with out.open("a", newline="", encoding="utf-8") as f:
                csv.writer(f, lineterminator="\n").writerow(
                    [r["id"], _masked(test), *codes, verdict]
                )
            done.add(r["id"])
            print(f"{r['id']} {verdict} {codes} {test[:90]}", flush=True)


def _run_alone(copy: Path, test: str, limit: int) -> int:
    try:
        return subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "addopts=",
             "--slow", test],
            cwd=copy, capture_output=True, text=True, timeout=limit,
        ).returncode  # fmt: skip
    except subprocess.TimeoutExpired:
        return -1


def _stop_on_term(signum, frame):  # a stopped trial still puts the changed file back
    signal.signal(signal.SIGTERM, signal.SIG_IGN)  # and a second signal cannot cut that short
    raise SystemExit(f"stopped by signal {signum}")


def cmd_trial(args) -> None:
    signal.signal(signal.SIGTERM, _stop_on_term)
    copy = Path(args.copy).resolve()
    if copy == ROOT or ROOT in copy.parents:
        raise SystemExit("the changed copies are made outside the checkout")
    mutants = read_table(Path(args.mutants))
    plugin_args: list[str] = []
    selection = "the fast tier of the importers"
    dear: list[str] = []
    if args.under:
        # tests measured at or over the bound in a timed run are left out, by a plugin
        # written into the copy (never into the checkout)
        dear = [
            r["nodeid"]
            for r in read_table(Path(args.times))
            if float(r["total"] or 0) >= args.under
        ]
        selection += f", less the {len(dear)} tests measured at {args.under:g} s or more"
    flaky: list[str] = []
    if args.exclude:
        # tests known to fail by timing or order (section C and D): a failure of one of them
        # says nothing of the change, so they are never run against a changed copy
        flaky = [ln.strip() for ln in Path(args.exclude).read_text().splitlines() if ln.strip()]
        selection += f", less the {len(flaky)} tests known to fail by timing or order"
    if dear or flaky:
        gone = "\n".join(dear + flaky) + "\n"
        (copy / "census_left_out.txt").write_text(gone, encoding="utf-8")
        (copy / "census_left_out.py").write_text(_LEFT_OUT_PLUGIN, encoding="utf-8")
        plugin_args = ["-p", "census_left_out"]
    if args.only:
        mutants = [m for m in mutants if m["id"] in set(args.only)]
    reached = None
    if args.cover:
        # each changed copy is run against exactly the tests that ran its line in a covered
        # run (coverage's per-test contexts), dear ones included, whatever file they are in
        reached = _tests_reaching(args.cover, mutants)
        for ids in reached.values():
            ids.difference_update(dear, flaky)
        # the copies reached by fewest tests first, so that a stopped pass has decided most
        mutants.sort(key=lambda m: len(reached[m["id"]]))
        (copy / "census_only.py").write_text(_ONLY_PLUGIN, encoding="utf-8")
        plugin_args = ["-p", "census_only"]
        selection = "the tests that ran the changed line in the covered fast tier" + (
            selection.split("importers", 1)[1] if (dear or flaky) else ""
        )
    out = Path(args.out)
    done = set()
    if out.exists():
        done = {r["id"] for r in read_table(out)}
    else:
        write_table(
            out,
            f"each changed copy run against {selection} (pytest -x -n {args.workers}, a limit "
            f"of {args.limit} s): killed, lived, or timed out",
            [
                "id",
                "area",
                "file",
                "line",
                "kind",
                "before",
                "after",
                "files",
                "verdict",
                "seconds",
                "first_failure",
            ],
            [],
        )
    for m in mutants:
        if m["id"] in done:
            continue
        target = copy / m["file"]
        original = target.read_text(encoding="utf-8")
        files = tests_importing(m["file"], copy / "tests") + list(args.also)
        files = sorted(set(files))
        if reached is not None:
            ids = reached[m["id"]]
            files = sorted({i.split("::")[0].removeprefix("tests/") for i in ids})
            if not ids:
                with out.open("a", newline="", encoding="utf-8") as f:
                    csv.writer(f).writerow(
                        [m["id"], m["area"], m["file"], m["line"], m["kind"], m["before"],
                         m["after"], "", "not reached", "0", ""]
                    )  # fmt: skip
                print(f"{m['id']} not reached", flush=True)
                continue
            (copy / "census_only.txt").write_text("\n".join(sorted(ids)) + "\n", encoding="utf-8")
        try:
            target.write_text(_apply(original, m), encoding="utf-8")
            t0 = _dt.datetime.now()
            try:
                run = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "pytest",
                        "-x",
                        "-q",
                        "-n",
                        str(args.workers),
                        "-p",
                        "no:cacheprovider",
                        "-o",
                        "addopts=--dist loadgroup",
                        *plugin_args,
                        *(f"tests/{f}" for f in files),
                    ],
                    cwd=copy,
                    capture_output=True,
                    text=True,
                    timeout=args.limit,
                )
                code, text = run.returncode, run.stdout
            except subprocess.TimeoutExpired:
                code, text = -1, ""
            secs = (_dt.datetime.now() - t0).total_seconds()
        finally:
            target.write_text(original, encoding="utf-8")
        verdict = {0: "lived", 1: "killed", -1: "timed out", 5: "no tests"}.get(
            code, f"exit {code}"
        )
        if code == 2 and any(ln.startswith("FAILED ") for ln in text.splitlines()):
            verdict = "killed"  # -x under xdist ends "interrupted" after the first failure
        first = ""
        for ln in text.splitlines():
            if ln.startswith(("FAILED ", "ERROR ")):
                first = ln[:250]
                break
        with out.open("a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(
                [
                    m["id"],
                    m["area"],
                    m["file"],
                    m["line"],
                    m["kind"],
                    m["before"],
                    m["after"],
                    " ".join(files),
                    verdict,
                    f"{secs:.0f}",
                    first,
                ]
            )
        print(f"{m['id']} {verdict} {secs:.0f}s", flush=True)


# ---------------------------------------------------------------------------
# C. Repeats, alone and beside a loaded machine
# ---------------------------------------------------------------------------


def _spinners(n: int) -> list[subprocess.Popen]:
    """n processes that keep a core each busy: the loaded machine of section C."""
    return [subprocess.Popen([sys.executable, "-c", "while True: pass"]) for _ in range(n)]


def _pytest_once(python: str, args: list[str], limit: int) -> tuple[str, float, str]:
    t0 = _dt.datetime.now()
    try:
        run = subprocess.run(
            [python, "-m", "pytest", "-q", "-p", "no:cacheprovider", *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=limit,
        )
        code, text = run.returncode, run.stdout
    except subprocess.TimeoutExpired:
        code, text = -1, ""
    secs = (_dt.datetime.now() - t0).total_seconds()
    verdict = {0: "passed", 1: "failed", -1: "timed out", 5: "no tests"}.get(code, f"exit {code}")
    failed = [ln[:250] for ln in text.splitlines() if ln.startswith(("FAILED", "ERROR"))]
    tail = next((ln for ln in reversed(text.splitlines()) if " in " in ln and "passed" in ln), "")
    return verdict, secs, " | ".join(failed or [tail])


def cmd_repeat(args) -> None:
    ids = [ln.strip() for ln in Path(args.nodeids).read_text().splitlines()]
    ids = [i for i in ids if i and not i.startswith("#")]
    out = Path(args.out)
    rows = []
    for nid in ids:
        for load in (0, args.load) if args.load else (0,):
            spin = _spinners(load) if load else []
            try:
                n = args.times if not load else args.loaded_times
                results = [_pytest_once(args.python, [nid], args.limit) for _ in range(n)]
            finally:
                for p in spin:
                    p.kill()
            fails = [r for r in results if r[0] != "passed"]
            rows.append(
                [
                    nid,
                    load,
                    n,
                    len(fails),
                    f"{min(r[1] for r in results):.1f}",
                    f"{max(r[1] for r in results):.1f}",
                    fails[0][2] if fails else "",
                ]
            )
            print(f"{nid} load={load}: {len(fails)}/{n} failed", flush=True)
    write_table(
        out,
        f"each test run alone in its own process, {args.times} times idle and "
        f"{args.loaded_times} times beside {args.load} busy cores ({args.python})",
        ["nodeid", "busy_cores", "runs", "failures", "min_s", "max_s", "first_failure"],
        rows,
    )


# ---------------------------------------------------------------------------
# D. Order and neighbours
# ---------------------------------------------------------------------------


def cmd_order(args) -> None:
    files = sorted(p.name for p in (ROOT / "tests").glob("test_*.py"))
    out = Path(args.out)
    extra = ["--slow"] if args.slow else []
    if args.mode == "alone":
        # one row a file, appended as each ends, so that a stopped run resumes where it was
        done = {r["file"] for r in read_table(out)} if out.exists() else set()
        if not out.exists():
            write_table(
                out,
                f"each test file alone in its own run (-n {args.workers}"
                f"{' --slow' if args.slow else ''}, {Path(args.python).name})",
                ["file", "verdict", "seconds", "failures_or_summary"],
                [],
            )
        for f in files:
            if f in done:
                continue
            verdict, secs, first = _pytest_once(
                args.python, ["-n", str(args.workers), *extra, "-rfE", f"tests/{f}"], args.limit
            )
            with out.open("a", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerow([f, verdict, f"{secs:.0f}", first])
            print(f"{f}: {verdict} {secs:.0f}s", flush=True)
    else:
        backwards = list(reversed(files))
        k, n = (int(x) for x in args.part.split("/"))
        size = -(-len(backwards) // n)
        part = backwards[k * size : (k + 1) * size]
        verdict, secs, first = _pytest_once(
            args.python,
            ["-n", str(args.workers), *extra, "-rfE", *(f"tests/{f}" for f in part)],
            args.limit,
        )
        write_table(
            out,
            f"the tier run with its files in reversed order, part {args.part} of the reversed "
            f"list ({part[0]} to {part[-1]}; -n {args.workers}, {Path(args.python).name}, "
            f"PYTEST_ADDOPTS={os.environ.get('PYTEST_ADDOPTS', '')!r})",
            ["mode", "verdict", "seconds", "failures_or_summary"],
            [[f"reversed {args.part}", verdict, f"{secs:.0f}", first]],
        )
        print(verdict, secs, first)


# ---------------------------------------------------------------------------
# Package 128, step 2: the timing table, and a run compared with another
# ---------------------------------------------------------------------------

TIMINGS = ROOT / "tests" / "timings.csv"


def _junit_addresses(nodeid: str) -> set[tuple[str, str]]:
    """(class name, name) of a node id as pytest's junit file spells it
    (_pytest/junitxml.py, `mangle_test_address`), by both rules this suite meets: up to
    pytest 9.1, split at "::" before the first "[" and the rest kept as it is; from 9.2,
    split at "::" before the first "[" of the part after the file, the bracket's text
    taken without a last "]" and put back between "[" and "]" (for an id with an xdist
    group's suffix after its parameters, "t[1]@g" is spelt "t[1]@g]")."""
    out = set()
    path, bracket, params = nodeid.partition("[")
    names = path.split("::")
    names[0] = re.sub(r"\.py$", "", names[0].replace("/", "."))
    names[-1] += bracket + params
    out.add((".".join(names[:-1]), names[-1]))
    file_part, sep, tail = nodeid.partition("::")
    if sep:
        name_part, bracket, params = tail.partition("[")
        names = [re.sub(r"\.py$", "", file_part.replace("/", ".")), *name_part.split("::")]
        if bracket:
            names[-1] += f"[{params.removesuffix(']')}]"
        out.add((".".join(names[:-1]), names[-1]))
    return out


def _junit_cases(paths: list[str], groups: dict[str, str]):
    """(node id, outcome, message, seconds) of every testcase in the junit files, by the
    node ids collected (`groups`: each id's xdist group, "" for none). A grouped test run
    under `--dist loadgroup` is named in the file with its group's suffix ("...@group",
    which may itself hold "::"): it is read back to its id without it. A case the
    collection does not know keeps its junit spelling."""
    known: dict[tuple[str, str], str] = {}
    for n, group in groups.items():
        for address in _junit_addresses(n) | (_junit_addresses(f"{n}@{group}") if group else set()):
            known[address] = n
            known[(_masked(address[0]), _masked(address[1]))] = n
    for path in paths:
        for case in ET.parse(path).getroot().iter("testcase"):
            # a junit file kept in the repository has its key-shaped runs masked (`mask`)
            cls, name = case.get("classname", ""), case.get("name", "")
            nid = known.get((cls, name)) or known.get(
                (_masked(cls), _masked(name)), f"{cls}::{name}"
            )
            outcome, msg = "passed", ""
            for child in case:
                if child.tag in ("failure", "error", "skipped"):
                    outcome = {"failure": "failed", "error": "error", "skipped": "skipped"}[
                        child.tag
                    ]
                    msg = (child.get("message") or "").replace("\n", " ")
                    if child.tag == "skipped" and child.get("type") == "pytest.xfail":
                        outcome = "xfailed"
                    break
            yield nid, outcome, msg, float(case.get("time") or 0.0)


def read_timings(path: Path = TIMINGS) -> dict[str, float]:
    out: dict[str, float] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#") and not line.startswith("seconds,"):
                secs, _, key = line.partition(",")
                out[key] = float(secs)
    return out


def browser_files(tests_dir: Path) -> list[str]:
    """The test files that name Playwright, by their stems: the files whose tests want a
    browser, found by reading and not by a list kept by hand."""
    return sorted(
        f.stem for f in tests_dir.glob("test_*.py") if "playwright" in f.read_text("utf-8").lower()
    )


# The skips that are meant on the cloud's jobs, kept in the repository and read here
# (tests/skips-meant.tsv says what a line is). Any other skip in a browser test's file
# fails its shard, and any other skip at all fails the job that adds the shards together.
MEANT_SKIPS = ROOT / "tests" / "skips-meant.tsv"


def meant_skips(path: Path = MEANT_SKIPS) -> set[tuple[str, str, str, str]]:
    """(system, module's dotted name, function, the skip's words) of each line."""
    out = set()
    rows = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln and ln[0] != "#"]
    assert rows[0].split("\t") == ["system", "file", "function", "reason", "why"], rows[0]
    for ln in rows[1:]:
        system, file, function, reason, why = ln.split("\t")
        assert system in ("linux", "win32", "darwin") and file.endswith(".py") and why, ln
        # by a function's name, never a whole file: another test of the file skipping by
        # the same words is not meant (the lead's ruling of 2026-12-18)
        assert re.fullmatch(r"test_\w+", function), ln
        assert reason.strip(), ln  # a skip's words, never none
        out.add((system, re.sub(r"\.py$", "", file).replace("/", "."), function, reason))
    return out


def _module_and_function(case) -> tuple[str, str]:
    """A junit case's test file as a dotted name ("tests.test_x") and its test's function,
    or "" for the function where the case is not a plain function of a file of tests/: a
    method of a class, a module skipped whole, a file in a folder below. A test in an xdist
    group is spelt with its function at the end of the class name, before the "@" (see
    `_junit_addresses`); any other with its function as its name."""
    classname, name = case.get("classname") or "", case.get("name") or ""
    grouped = "@" in classname
    parts = classname.split("@")[0].split(".")
    if grouped:
        parts, function = parts[:-1], parts[-1]
    else:
        function = name.split("@")[0]
    module = ".".join(parts[:2]) if parts[0] == "tests" else (parts[0] or name.split("@")[0])
    plain = len(parts) == 2 and parts[0] == "tests"
    return module, function.split("[")[0] if plain else ""


def _test_as_said(case) -> str:
    """A junit case's test by the name a reader knows it by: its function, with its
    parameters where it has them. A test in an xdist group that has no parameters is
    written with its function at the end of the class name and the tail of its group's
    name as its name (`_junit_addresses`): "site" for a test of the group
    "test_page_keys.py::site" (the lead's reader, 2026-12-22: the refusal printed "not
    meant: site")."""
    classname, name = case.get("classname") or "", case.get("name") or ""
    if "@" in classname:
        return classname.split("@")[0].rsplit(".", 1)[-1]
    return name.split("@")[0]


def _meant(case, why: str, system: str, meant: set | None = None) -> bool:
    meant = meant_skips() if meant is None else meant
    module, function = _module_and_function(case)
    return (system, module, function, why) in meant


def skips_by_file_and_reason(junit: list[str], system: str = sys.platform):
    """Every skip of the junit files (an expected failure is not one): how many of each
    (module, the skip's words), and whether each is meant on this system."""
    meant = meant_skips()
    count: dict[tuple[str, str], int] = defaultdict(int)
    is_meant: dict[tuple[str, str], bool] = {}
    unmeant: dict[tuple[str, str], list[str]] = defaultdict(list)
    for path in junit:
        for case in ET.parse(path).getroot().iter("testcase"):
            skipped = case.find("skipped")
            if skipped is None or skipped.get("type") == "pytest.xfail":
                continue
            why = skipped.get("message") or ""
            key = (_module_and_function(case)[0], why)
            count[key] += 1
            this = _meant(case, why, system, meant)
            is_meant[key] = is_meant.get(key, True) and this
            if not this:
                unmeant[key].append(_test_as_said(case))
    UNMEANT_TESTS.clear()
    UNMEANT_TESTS.update(unmeant)
    return [(m, w, n, is_meant[(m, w)]) for (m, w), n in sorted(count.items())]


# the tests of each (file, reason) whose skip was not meant, of the last reading: for the
# closing job's words, which name them
UNMEANT_TESTS: dict[tuple[str, str], list[str]] = {}


# The failures that are expected, kept in the repository as the skips are and read here
# (tests/xfails-meant.tsv says what a line is and by what rule one is added or struck).
MEANT_XFAILS = ROOT / "tests" / "xfails-meant.tsv"
XFAIL_COLUMNS = ["system", "file", "function", "reason", "why", "word"]


def _one_line(words: str) -> str:
    return " ".join(words.split())


def meant_xfails(path: Path = MEANT_XFAILS) -> set[tuple[str, str, str, str]]:
    """(system or "any", module's dotted name, function, the mark's reason) of each line."""
    out = set()
    rows = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln and ln[0] != "#"]
    assert rows[0].split("\t") == XFAIL_COLUMNS, rows[0]
    for ln in rows[1:]:
        system, file, function, reason, why, word = ln.split("\t")
        assert system in ("any", "linux", "win32", "darwin") and file.endswith(".py"), ln
        assert re.fullmatch(r"test_\w+", function), ln  # a function, never a whole file
        assert reason.strip() and why.strip() and word.strip(), ln  # each said, never none
        assert "ends" in why, ln  # what would end it
        out.add((system, re.sub(r"\.py$", "", file).replace("/", "."), function, _one_line(reason)))
    return out


def xfails_by_file_and_reason(junit: list[str], system: str = sys.platform):
    """Every expected failure of the junit files: how many of each (module, the mark's
    reason), whether each is on the list for this system, and the tests of those that are
    not; and the (module, function) of every one, for the lines that want an answer."""
    meant = meant_xfails()
    count: dict[tuple[str, str], int] = defaultdict(int)
    unmeant: dict[tuple[str, str], list[str]] = defaultdict(list)
    failed_as_expected: set[tuple[str, str]] = set()
    for path in junit:
        for case in ET.parse(path).getroot().iter("testcase"):
            skipped = case.find("skipped")
            if skipped is None or skipped.get("type") != "pytest.xfail":
                continue
            why = _one_line(skipped.get("message") or "")
            module, function = _module_and_function(case)
            count[(module, why)] += 1
            if {(system, module, function, why), ("any", module, function, why)} & meant:
                failed_as_expected.add((module, function))
            else:
                unmeant[(module, why)].append(_test_as_said(case))
    rows = [(m, w, n, unmeant.get((m, w), [])) for (m, w), n in sorted(count.items())]
    return rows, failed_as_expected


def xfail_lines_unanswered(
    chosen: dict[str, str],
    whole: dict[str, str] | None,
    failed_as_expected: set[tuple[str, str]],
    system: str = sys.platform,
) -> tuple[list[str], list[str]]:
    """(the list's lines that name no test of the suite, where a whole collection is given;
    the lines of this system whose test was chosen for this run and did not fail as
    expected). The second is how a test marked without `strict` that has come to pass is
    seen: its mark says nothing in the junit file then."""

    def functions(ids) -> set[tuple[str, str]]:
        out = set()
        for nodeid in ids:
            file, _, rest = nodeid.partition("::")
            out.add((re.sub(r"\.py$", "", file).replace("/", "."), rest.split("[")[0]))
        return out

    lines = sorted({(s, m, f) for s, m, f, _ in meant_xfails()})
    in_suite = functions(whole) if whole is not None else None
    ran = functions(chosen)
    names_nothing = [
        f"{m}::{f}" for _, m, f in lines if in_suite is not None and (m, f) not in in_suite
    ]
    did_not_fail = [
        f"{m}::{f}"
        for s, m, f in lines
        if s in ("any", system) and (m, f) in ran and (m, f) not in failed_as_expected
    ]
    return sorted(set(names_nothing)), sorted(set(did_not_fail))


def browser_skips(
    junit: Path, stems: list[str], system: str = sys.platform, meant: list | None = None
) -> list[tuple[str, str]]:
    """Every case of a junit file that was skipped in one of the browser tests' files, by
    its name and the skip's words: whatever the words are (a skip worded anew, a module
    skipped whole at its import). An expected failure is not a skip. On the cloud's shards,
    which install a browser, these files skip nothing, so the count wanted is none; but
    for the skips meant on this system (tests/skips-meant.tsv), which are put in `meant`
    where a list is given, and not returned."""
    import xml.etree.ElementTree as ET

    out = []
    for case in ET.parse(junit).getroot().iter("testcase"):
        skipped = case.find("skipped")
        if skipped is None or skipped.get("type") == "pytest.xfail":
            continue
        # a test's class name is its module's dotted name (with the group's suffix after
        # an @); a module skipped whole has no class name and its dotted name as its name
        where = (case.get("classname") or case.get("name") or "").split("@")[0]
        if any(part in stems for part in re.split(r"[.:/\\]+", where)):
            name = f"{case.get('classname') or ''}::{case.get('name') or ''}".strip(":")
            why = skipped.get("message") or ""
            if _meant(case, why, system):
                if meant is not None:
                    meant.append((name, why))
                continue
            out.append((name, why[:200]))
    return out


def cmd_browser_skips(args) -> None:
    """Fail if a junit file shows any test skipped in a file that wants a browser (the
    whole-suite workflow's guard, package 128, step 3): by the count of skips in those
    files, not by the skips' words."""
    stems = browser_files(ROOT / "tests")
    if not stems:
        raise SystemExit("no test file names Playwright: the guard has nothing to guard")
    meant: list[tuple[str, str]] = []
    found = [row for j in args.junit for row in browser_skips(Path(j), stems, meant=meant)]
    for name, why in meant:
        print(f"skipped as meant here (tests/skips-meant.tsv): {name}: {why}")
    for name, why in found:
        print(f"skipped in a browser test's file: {name}: {why}")
    if found:
        raise SystemExit(
            f"{len(found)} skipped in the files that want a browser, each named above with "
            f"the skip's words. Any skip in a test file that names Playwright ({stems}) "
            "fails the shard, whatever its reason: a test that wants a browser must run "
            "here, and a test that skips for a reason of its own (a package not installed, "
            "a tool not found) belongs in a file that names no browser: move it there, or "
            "make what it wants present on the shard."
        )
    print(f"no test skipped in the files that want a browser ({', '.join(stems)})")


# What each tier's run is to choose, in pytest's own words (the workflows' commands hold the
# same words; tests/test_workflows.py holds both).
TIERS = {
    "fast": [],
    "whole": ["--slow"],
    "slow": ["--slow", "-m", "not pace"],
    "pace": ["--slow", "-m", "pace"],
}


def collect_chosen(tier: str, shard: str, only: list[str]) -> dict[str, str]:
    """The tests a run of `tier` is to run, each id with its xdist group: collected here, in
    this process, by the tier's own words and nothing else. The project's `addopts` are set
    aside (`-o addopts=`) and `PYTEST_ADDOPTS` and `PYTEST_PLUGINS` are taken out of the
    environment, so that a
    word written into either (`--collect-only`, `-k`, `--ignore`, `--deselect`) narrows the
    run and not this collection, and the two then differ. `shard` is `FREESAIL_SHARD`'s
    value, or "" for the whole tier."""
    return {r["nodeid"]: r["xdist_group"] for r in _collected(tier, shard, only).rows}


def marked_as_expected_to_fail(only: list[str]) -> list[tuple[str, str, bool, bool]]:
    """(node id, the mark's reason, whether the mark has a condition, whether it is strict)
    of every mark of an expected failure on the tests of `only` (the whole suite for
    none), by a whole collection: the marks as the files have them, whatever a run shows."""
    return _collected("whole", "", only).xfails


def _collected(tier: str, shard: str, only: list[str]) -> _Recorder:
    rec = _Recorder()
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    aside = ("FREESAIL_SHARD", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")
    before = {k: os.environ.pop(k, None) for k in aside}
    if shard:
        os.environ["FREESAIL_SHARD"] = shard
    try:
        code = pytest.main(
            ["--collect-only", "-qq", "-o", "addopts=", "-p", "no:cacheprovider"]
            + TIERS[tier]
            + only,
            plugins=[rec],
        )
    finally:
        os.environ.pop("FREESAIL_SHARD", None)
        for k, v in before.items():
            if v is not None:
                os.environ[k] = v
    if code not in (0, 5):
        raise SystemExit(f"collection failed ({code})")
    return rec


def ran_against_chosen(
    chosen: dict[str, str], junit: list[str]
) -> tuple[list[str], list[str], list[str], int, list[str]]:
    """(chosen and not run, run and not chosen, run in more than one file, cases in all,
    run more than once in one file). A test in two files was run on two machines. A test
    named twice in one file is one test where the two cases are a failure and an error,
    which is how pytest writes a test whose call failed and whose teardown then failed
    too; any other repeat in a file is a test run more than once (the lead's reader,
    2026-12-22: "every test chosen was run, once" was said of a test run twice)."""
    files_of: dict[str, set[str]] = {}
    repeated: set[str] = set()
    cases = 0
    for path in junit:
        outcomes: dict[str, list[str]] = defaultdict(list)
        for nid, outcome, _msg, _t in _junit_cases([path], chosen):
            cases += 1
            files_of.setdefault(nid, set()).add(path)
            outcomes[nid].append(outcome)
        repeated |= {
            nid
            for nid, said in outcomes.items()
            if len(said) > 1 and sorted(said) != ["error", "failed"]
        }
    missing = sorted(set(chosen) - set(files_of))
    extra = sorted(set(files_of) - set(chosen))
    twice = sorted(n for n, fs in files_of.items() if len(fs) > 1)
    return missing, extra, twice, cases, sorted(repeated)


def junit_tests_said(junit: list[str]) -> int:
    """The tests each file says of itself that it ran (`<testsuite tests="...">`), summed."""
    return sum(
        int(suite.get("tests") or 0)
        for path in junit
        for suite in ET.parse(path).getroot().iter("testsuite")
    )


# The files pytest reads its options from before `pyproject.toml`, or beside it.
OPTIONS_FILES = ("pytest.ini", ".pytest.ini", "pytest.toml", ".pytest.toml", "tox.ini", "setup.cfg")
OPTIONS_KEYS = {"addopts", "markers", "testpaths"}
# folders that are no part of the suite's tree: another's packages, what a build leaves
OUTSIDE_THE_SUITE = {"node_modules", "__pycache__", "build", "dist", "venv"}


def options_that_hide(root: Path = ROOT) -> list[str]:
    """What at the root would give pytest options this tool's own collection shares with
    the run, and so could narrow both alike and unseen (the lead's reader, 2026-12-18: a
    `pytest.ini` with `python_functions = test_the_*` dropped four tests of twenty-five,
    the count said every test chosen was run, and the test that forbids such a file was
    itself not collected). Said here, outside pytest's reach: an options file other than
    `pyproject.toml`, a conftest above the tests' own, or a key of the project's options
    other than the three."""
    import tomllib

    # by their letters whatever their case: Windows does not tell `Pytest.ini` from
    # `pytest.ini`, and pytest reads it there (the reader's, 2026-12-22)
    names = {*OPTIONS_FILES, "conftest.py"}
    found = [
        f"{f.name} at the root"
        for f in sorted(root.iterdir())
        if f.name.lower() in names and f.is_file()
    ]
    # and anywhere below: pytest reads an options file beside a path a run names (the
    # browser plans' job names its file, and so does a builder's run of one file), and a
    # conftest of any folder of tests (the lead's reader, 2026-12-18: `tests/pytest.ini`
    # narrowed a run of one file and its count alike). The one conftest is the tests' own.
    for folder, folders, files in os.walk(root):
        folders[:] = [d for d in folders if d[0] != "." and d not in OUTSIDE_THE_SUITE]
        if Path(folder) == root:
            continue
        where = Path(folder).relative_to(root).as_posix()
        found += [
            f"{where}/{name}"
            for name in sorted(files)
            if name.lower() in names and f"{where}/{name}" != "tests/conftest.py"
        ]
        # a second pyproject.toml that gives pytest options is an options file too (the
        # reader's, 2026-12-22: `tests/pyproject.toml` narrowed a run by path and its count)
        for project in [name for name in files if name.lower() == "pyproject.toml"]:
            try:
                below = tomllib.loads((Path(folder) / project).read_text("utf-8"))
            except (tomllib.TOMLDecodeError, UnicodeDecodeError):
                below = {"tool": {"pytest": "unreadable"}}
            if "pytest" in below.get("tool", {}):
                found.append(f"{where}/pyproject.toml gives pytest options")
    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    pytest_table = project.get("tool", {}).get("pytest", {})
    found += [
        f"[tool.pytest] {key} in pyproject.toml"
        for key in sorted(set(pytest_table) - {"ini_options"})
    ]
    keys = set(pytest_table.get("ini_options", {}))
    found += [
        f"the key {key} in pyproject.toml's pytest options" for key in sorted(keys - OPTIONS_KEYS)
    ]
    found += [f"no {key} in pyproject.toml's pytest options" for key in sorted(OPTIONS_KEYS - keys)]
    # and the one key of the three whose value narrows both alike: the tool's collection
    # sets `addopts` aside and `markers` narrows nothing, but a `testpaths` of one file is
    # read by the run and by this tool, and the test that pins it is then not collected
    # (the reader's, 2026-12-18)
    paths = pytest_table.get("ini_options", {}).get("testpaths")
    if "testpaths" in keys and paths != ["tests"]:
        found.append(f"testpaths is {paths!r} in pyproject.toml's pytest options, not ['tests']")
    return found


def files_that_give_nothing(whole: dict[str, str], root: Path = ROOT) -> list[str]:
    """The files of tests/ that pytest reads as tests (`test_*.py`, `*_test.py`, in any
    folder below) and that give no test to a whole collection (`--slow`): `whole` is that
    collection's ids. The count compares a run with this tool's own collection, and both
    read the one conftest: a file dropped there (`collect_ignore`, a hook that ignores a
    path) leaves both alike and was unseen (the lead's reader, 2026-12-22: `collect_ignore
    = ["test_weather.py"]` took 31 tests from the fast tier without a word). The files on
    the disk are read here by their names, outside pytest."""
    gave = {nodeid.split("::")[0] for nodeid in whole}
    tests = root / "tests"
    found = {
        f.relative_to(root).as_posix()
        for pattern in ("test_*.py", "*_test.py")
        for f in tests.rglob(pattern)
        if "__pycache__" not in f.parts
    }
    return sorted(found - gave)


def cmd_ran(args) -> None:
    """Fail unless the junit files hold the tests the tier's own collection chooses: every
    one, no other, none on two machines, and at least one (the lead's ask of 2026-12-18,
    carried fault 140's last road: a word in the project's own options that stops tests
    running stops the guards too, and a run of nothing is green). For one shard's file
    (`FREESAIL_SHARD` in the environment, as the job has it) or, with `--together`, for all
    the shards' files against the whole tier."""
    # the files as named from where the tool was called, before it goes to the root
    files = [
        str(Path(f).resolve())
        for pattern in args.junit
        for f in sorted(glob.glob(pattern)) or [pattern]
    ]
    os.chdir(ROOT)
    absent = [f for f in files if not Path(f).is_file()]
    if absent:
        raise SystemExit(f"no junit file: {', '.join(absent)} (the tests' step wrote none)")
    for f in files:
        # said in a sentence, not by a traceback (the reader's, 2026-12-22)
        try:
            ET.parse(f)
        except ET.ParseError as e:
            raise SystemExit(
                f"the junit file {f} cannot be read (cut short or empty: {e}): the tests' "
                "step did not end its file, and nothing is known of what it ran"
            ) from None
    hidden = options_that_hide()
    if hidden:
        raise SystemExit(
            "the count is refused: " + "; ".join(hidden) + ". Such options are read by the "
            "run and by this tool's own collection alike, and could leave tests out of both "
            "unseen. The project's pytest options are addopts, markers and testpaths in "
            "pyproject.toml, and no other file gives any."
        )
    shard = "" if args.together else os.environ.get("FREESAIL_SHARD", "").strip()
    chosen = collect_chosen(args.tier, shard, args.only or [])
    missing, extra, twice, cases, repeated = ran_against_chosen(chosen, files)
    what = f"the {args.tier} tier" + (f", shard {shard}" if shard else ", whole")
    if args.only:
        what += f", {' '.join(args.only)}"
    print(f"{what}: {len(chosen)} tests chosen; {cases} cases in {len(files)} junit file(s)")
    bad = False
    if not chosen:
        bad = True
        print("the collection chose no test: nothing is held by a run of nothing")
    if cases == 0:
        bad = True
        print("the junit file holds no case: no test was run")
    said = junit_tests_said(files)
    if said != cases:
        # `--setup-only` and `--setup-plan` write a case for every test and run none: the
        # file's own count of tests run then says 0 beside its cases (the reader's)
        bad = True
        print(
            f"the junit file's own count of tests run is {said} beside its {cases} cases: "
            "cases were written for tests that were not run"
        )
    for name, ids in (
        ("chosen and not run", missing),
        ("run and not chosen", extra),
        ("run on more than one machine", twice),
        ("run more than once on one machine", repeated),
    ):
        if ids:
            bad = True
            print(f"{len(ids)} {name}:")
            for nid in ids[:20]:
                print(f"  {nid}")
            if len(ids) > 20:
                print(f"  ... and {len(ids) - 20} more")
    whole = None
    unlisted_marks: list[str] = []
    if args.together and not args.only:
        # the files of tests on the disk, each giving at least one test to a whole
        # collection: what the one conftest drops from the run and from this tool alike
        # (a count of paths named by `--only` says nothing of the files it did not name)
        collected = _collected("whole", "", [])
        whole = {r["nodeid"]: r["xdist_group"] for r in collected.rows}
        nothing = files_that_give_nothing(whole)
        # and every mark of an expected failure, as the whole collection has it, is a line
        # of the list and strict: a loose mark on a test that passes says nothing in a
        # junit file, whoever put it there (a test's file, the conftest, a plugin; the
        # builder's reader, 2026-12-22)
        lines = {(m, f, r) for _, m, f, r in meant_xfails()}
        for nodeid, reason, _conditional, strict in collected.xfails:
            file, _, rest = nodeid.partition("::")
            module = re.sub(r"\.py$", "", file).replace("/", ".")
            if (module, rest.split("[")[0], _one_line(reason)) not in lines:
                unlisted_marks.append(f"{nodeid}: {_one_line(reason)[:120]}")
            elif not strict:
                unlisted_marks.append(f"{nodeid}: listed, and its mark is not strict")
        if nothing:
            bad = True
            print(
                f"{len(nothing)} file(s) of tests give no test to a whole collection "
                "(`--slow`): a file the conftest ignores, or one whose tests are no longer "
                "found, is left out of the run and of this count alike:"
            )
            for name in nothing:
                print(f"  {name}")
    # the expected failures, by file and reason, held to their list as the skips to theirs
    # (the lead's reader, 2026-12-22: a test newly marked as expected to fail passed the
    # shard's count and the closing job unsaid)
    xfails, failed_as_expected = xfails_by_file_and_reason(files)
    print(
        f"{sum(n for _, _, n, _ in xfails)} failed as expected on {sys.platform}, "
        "by file and reason:"
    )
    for module, why, n, not_listed in xfails:
        print(f"  {n:4d}  {module}: {why[:160]}{'   <-- not on the list' if not_listed else ''}")
        for test in not_listed[:10]:
            print(f"          not on the list: {test}")
    unlisted = sum(len(tests) for _, _, _, tests in xfails)
    names_nothing, did_not_fail = xfail_lines_unanswered(chosen, whole, failed_as_expected)
    for name, ids in (
        ("line(s) of tests/xfails-meant.tsv name no test of the suite", names_nothing),
        (
            "test(s) on tests/xfails-meant.tsv for this system ran and did not fail as "
            "expected, by the listed reason",
            did_not_fail,
        ),
    ):
        if ids:
            print(f"{len(ids)} {name}:")
            for nid in ids:
                print(f"  {nid}")
    if unlisted_marks:
        print(
            f"{len(unlisted_marks)} mark(s) of an expected failure in the whole collection "
            "are not the list's, or are not strict:"
        )
        for line in unlisted_marks[:20]:
            print(f"  {line}")
    if args.together and (unlisted or names_nothing or did_not_fail or unlisted_marks):
        bad = True
        print(
            "the expected failures are not the list's (tests/xfails-meant.tsv): a failure "
            "newly marked as expected wants the owner's word and its line there; a line "
            "whose test passes now, or is gone, is struck in the hash that made it so."
        )
    # the skips, by file and reason, counted by the machine and not read by eye from one
    # job of several (the lead's, 2026-12-18); the shards together fail on one not meant
    skips = skips_by_file_and_reason(files)
    print(f"{sum(n for _, _, n, _ in skips)} skipped on {sys.platform}, by file and reason:")
    for module, why, n, meant in skips:
        print(f"  {n:4d}  {module}: {why}{'' if meant else '   <-- not meant'}")
        for test in UNMEANT_TESTS.get((module, why), [])[:10]:
            print(f"          not meant: {test}")
    unmeant = [(m, w, n) for m, w, n, meant in skips if not meant]
    if unmeant and args.together:
        bad = True
        print(
            f"{sum(n for _, _, n in unmeant)} skipped for {len(unmeant)} reasons that are not "
            "in tests/skips-meant.tsv: a test that should run here did not. Make what it "
            "wants present on the job, or, if the skip is meant on this system, write its "
            "line there with why."
        )
    if bad:
        raise SystemExit(1)
    print("every test chosen was run, once, and no other")


# A floor missed, in a pace test's own words: every floor is asserted as
# `assert best >= FLOOR, f"{best:.0f} ticks a second"` (a cap named after it in one, a
# number or None: the builder's reader raised that test's floors and its first miss, "under
# a cap of None", was read as other words), and
# pytest writes the failure's message as those words and the comparison after them.
A_FLOOR_MISSED = re.compile(
    r"AssertionError: \d+ ticks a second(?: under a cap of (?:\d+|None))?"
    # truth 7-160 measures two caps before it judges either, and names each one missed
    r"(?: and \d+ ticks a second under a cap of (?:\d+|None))?"
    r"\s+assert \d+(?:\.\d+)? >= \S"
)


# A band missed: the two pace tests that compare two paces measured in the one run, each by
# its function and its assertion's own words (the lead's ruling of 2026-12-22: floors of
# their own kind; a band missed there is a miss of pace, said and not red). Each pattern
# takes the two paces, the one judged and the one it is judged against.
A_BAND_MISSED = {
    # `assert ruled >= 0.7 * free, (ruled, free)`
    "the_filters_cost": re.compile(
        r"AssertionError: \((\d+(?:\.\d+)?), (\d+(?:\.\d+)?)\)"
        r"\s+assert \d+(?:\.\d+)? >= \(0\.7 \* \d+(?:\.\d+)?\)"
    ),
    # `assert view >= hers, f"the observer's world {view:.0f} against the frigate's {hers:.0f}"`
    "the_observers_world": re.compile(
        # the two paces are taken from the comparison, not from the words before it, which
        # round them (the builder's reader: 159.6 against 319.9 was said as 160 against 320
        # and judged at the edge)
        r"AssertionError: the observer's world \d+ against the frigate's \d+"
        r"\s+assert (\d+(?:\.\d+)?) >= (\d+(?:\.\d+)?)"
    ),
}
# Below a lower edge a band missed is red (the lead's second ruling of 2026-12-22, on the
# reader's point: both paces of a band come from the one run, so a slow machine slows both,
# and a band far missed more likely means the game changed; a band forced down to a fiftieth
# had left the job green). Each band's own figure and its edge, as the share the first pace
# must be of the second. The edges are HALF THE BAND'S FIGURE, the lowest the ruling
# allows: the cloud's runs kept no figure of a band that held, and none ever missed there,
# so there was no record to set them nearer from (the report says so; the pace job keeps
# the figures from this hash on, `the_bands_as_measured`).
BAND_EDGES = {"the_filters_cost": (0.7, 0.35), "the_observers_world": (1.0, 0.5)}
# The two paces of a band as its test prints them when it holds (kept in the junit file by
# the pace job's `-o junit_logging=system-out`), the one judged first.
A_BAND_MEASURED = {
    "the_filters_cost": re.compile(
        r"three stations seated: knowledge place (\d+) ticks a second; all (\d+)"
    ),
    "the_observers_world": re.compile(
        r"the Channel observed (\d+); the same Channel with the frigate at the view (\d+)"
    ),
}
BAND_TESTS = {
    "test_the_filters_cost_measured_with_three_stations_seated": "the_filters_cost",
    "test_truth_7_386_the_filters_cost_with_three_stations_seated_is_within_a_fifth": (
        "the_filters_cost"
    ),
    "test_truth_7_334_the_observers_world_costs_no_more_than_the_same_world_with_a_frigate_in_it": (
        "the_observers_world"
    ),
}


def _the_band_of(name: str) -> str:
    return BAND_TESTS.get(name.split("[")[0].split("@")[0], "")


def _two_paces(band: str, judged: str, against: str) -> str:
    """A band's two paces in words: each, the share, the band's figure and its edge."""
    figure, edge = BAND_EDGES[band]
    share = float(judged) / float(against) if float(against) else 0.0
    return (
        f"{float(judged):.0f} ticks a second against {float(against):.0f}, {share:.2f} of it "
        f"(the band {figure:g}, red below {edge:g})"
    )


def _a_pace_missed(name: str, whole: str) -> str:
    """ "floor", "band", "band below its edge" or "" for a failure's message in the pace
    test `name`."""
    if A_FLOOR_MISSED.match(whole):
        return "floor"
    band = _the_band_of(name)
    found = A_BAND_MISSED[band].match(whole) if band else None
    if not found:
        return ""
    judged, against = float(found.group(1)), float(found.group(2))
    return (
        "band" if against > 0 and judged >= BAND_EDGES[band][1] * against else "band below its edge"
    )


def pace_summary(
    junit: Path,
) -> tuple[int, list[tuple[str, str]], list[tuple[str, str]], list[tuple[str, str, str]]]:
    """(the cases of a pace run's junit file; the floors missed as (test, the failure's
    first words); the bands missed, the same; whatever else is not a pass as (test, what,
    its words)). A band missed is the same of one of the two tests that compare two paces
    measured in the one run, by its own words in its own test. A floor missed
    is a failure, of the test's call, whose words are a floor's (`A_FLOOR_MISSED`) and
    nothing beside it in the case. Anything else that is not a pass is another matter: a
    skip, an expected failure, an error (a fixture, a teardown, an import), and a failure
    in other words, which is a truth the test holds beside its speed and not the machine's
    pace."""
    cases, floors, bands, other = 0, [], [], []
    for case in ET.parse(junit).getroot().iter("testcase"):
        cases += 1
        name = _test_as_said(case)
        said = [c for c in case if c.tag in ("failure", "error", "skipped")]
        for child in said:
            whole = child.get("message") or child.text or ""
            words = " ".join(whole.split())[:300]
            missed = _a_pace_missed(name, whole.strip()) if child.tag == "failure" else ""
            if missed.startswith("band"):
                found = A_BAND_MISSED[_the_band_of(name)].match(whole.strip())
                words = _two_paces(_the_band_of(name), found.group(1), found.group(2))
            if missed in ("floor", "band") and len(said) == 1:
                (floors if missed == "floor" else bands).append((name, words))
            elif missed == "band below its edge":
                other.append((name, "a band missed below its lower edge", words))
            else:
                what = {"failure": "failed in other words than a floor's", "error": "an error"}
                other.append((name, what.get(child.tag, "skipped"), words))
    return cases, floors, bands, other


def the_bands_as_measured(junit: Path) -> list[tuple[str, str]]:
    """(test, its two paces in words) for each band's test that passed and whose printed
    figures the junit file kept: the record a band's edge is set from."""
    held = []
    for case in ET.parse(junit).getroot().iter("testcase"):
        name = _test_as_said(case)
        band = _the_band_of(name)
        if not band or any(c.tag in ("failure", "error", "skipped") for c in case):
            continue
        found = A_BAND_MEASURED[band].search(case.findtext("system-out") or "")
        if found:
            held.append((name, _two_paces(band, found.group(1), found.group(2))))
    return held


def cmd_pace_summary(args) -> None:
    """Say a pace run's missed floors, in the log and in the job's summary, and fail for
    anything else (the whole-suite workflow's pace job). A floor missed alone fails
    nothing: the floors are the build machine's, and a cloud runner's miss is information
    (the lead's ruling of 2026-12-21). A skip, an error, a failure whose words are not a
    floor's, or no test run fails the step and so turns the job red (the lead's ruling of
    2026-12-22: the pace tests hold more than speed, truths 88 and 7-138 among them, and
    run in no other job; made result files with a crash, with every test dead at its
    import, and with every test skipped had each left the job green)."""
    junit = Path(args.junit)
    cases, floors, bands, other, held = None, [], [], [], []
    if junit.is_file():
        try:
            cases, floors, bands, other = pace_summary(junit)
            held = the_bands_as_measured(junit)
        except ET.ParseError:
            cases = -1
    red = []
    if cases is None:
        red.append("the pace tests wrote no junit file: they were not run")
    elif cases < 0:
        red.append("the pace tests' junit file cannot be read (cut short or empty)")
    elif cases == 0:
        red.append("the pace tests' junit file holds no case: no test was run")
    red += [f"`{name}`: {what}: {words}" for name, what, words in other]
    lines = []
    if cases is not None and cases > 0:
        lines += [
            f"**The pace tests on {platform.system()}: {len(floors)} of {cases} missed "
            "their floor.**",
            "",
            "Informative: the floors are the build machine's; nothing waits on a floor missed.",
            "",
        ]
        lines += [f"- `{name}`: {words}" for name, words in floors]
        if bands:
            lines += [
                "",
                f"**{len(bands)} missed a band between two paces measured in the one run** "
                "(above its lower edge: a miss of pace too, and nothing waits on it):",
                "",
            ]
            lines += [f"- `{name}`: {words}" for name, words in bands]
        if held:
            lines += ["", "The bands that held, as measured:", ""]
            lines += [f"- `{name}`: {words}" for name, words in held]
    if red:
        lines += [
            "",
            f"**Not a floor missed, and the job is red for it ({len(red)}):** a pace test "
            "that was skipped, that ended in an error, that failed in other words than a "
            "floor's, that missed a band below its lower edge, or that was not run is a fault "
            "to look at, not the runner's pace.",
            "",
        ]
        lines += [f"- {line}" for line in red]
    text = "\n".join(lines).strip() + "\n"
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text)
    if red:
        raise SystemExit(1)


def cmd_timings(args) -> None:
    """Write tests/timings.csv from the junit files of a run (the six shards' artifacts of a
    whole-suite run, or a run here): each test's seconds by its timing key. A test still
    collected but in none of the files keeps the seconds the table had for it; a test no
    longer collected leaves the table. Later files win where two time the same test.
    With `--untimed-only` the files give seconds only to tests the table has no row for:
    for a run on another machine than the table's (a builder's, between two whole runs of
    the cloud), so that its seconds are not mixed into rows the cloud measured."""
    os.chdir(ROOT)
    rows = collect_inventory()
    key_of = {r["nodeid"]: r["timing_key"] for r in rows}
    if not any(key_of.values()):
        raise SystemExit("this tree's conftest has no timing_key: nothing to write")
    out = Path(args.out)
    old = read_timings(out)
    secs: dict[str, float] = {}
    unknown = 0
    group_of = {r["nodeid"]: r["xdist_group"] for r in rows}
    for nid, _outcome, _msg, t in _junit_cases(args.junit, group_of):
        if nid not in key_of:
            unknown += 1
        elif args.untimed_only and key_of[nid] in old:
            continue  # the table's own seconds are kept: these files time only the untimed
        else:
            secs[key_of[nid]] = t
    kept = 0
    for key in set(key_of.values()):
        if key not in secs and key in old:
            secs[key] = old[key]
            kept += 1
    lines = [
        "# Each test's measured seconds (setup, call and teardown, from a junit file), read by",
        "# tests/conftest.py to deal the shards and to start the dearest first (package 128,",
        "# step 2). The key is the test's file, class and function and the index of each",
        "# parameter it takes (tests/conftest.py, timing_key): everything after the first comma.",
        f"# Written by: python tools/test_census.py timings, from {args.what or 'junit files'},",
        f"# at {_commit()[:12]}; {kept} tests kept from the table before.",
        "seconds,key",
    ]
    lines += [f"{secs[k]:.2f},{k}" for k in sorted(secs)]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    untimed = len(set(key_of.values()) - set(secs))
    print(
        f"{len(secs)} tests timed ({kept} kept from before), {untimed} collected and untimed, "
        f"{unknown} junit cases not collected here; {sum(secs.values()) / 3600:.2f} h in all"
    )


def cmd_mask(args) -> None:
    """A junit file (or any text) made fit to keep in the repository: every key-shaped run
    replaced by words saying so, as the tables are (`_masked`). Some test ids hold a key's
    shape on purpose, and tests/test_api_door.py refuses any file of the repository that
    holds one. `timings` and `compare` read a masked file as they read the run's own."""
    for name in args.files:
        path = Path(name)
        text = path.read_text(encoding="utf-8")
        masked = _masked(text)
        if path.suffix == ".xml":
            # in XML the words go escaped: a bare "<" would end the file's well-formedness
            masked = masked.replace("<masked: a key's shape>", "&lt;masked: a key's shape&gt;")
        if masked != text:
            path.write_text(masked, encoding="utf-8")
        print(f"{name}: {'masked' if masked != text else 'nothing to mask'}")


def cmd_compare(args) -> None:
    """Two runs of the same tier compared test by test: the ids collected (the inventories)
    and the outcome of each (the junit files), before a change and after it."""
    inv_b = {r["nodeid"]: r for r in read_table(Path(args.before_inventory))}
    inv_a = {r["nodeid"]: r for r in read_table(Path(args.after_inventory))}
    groups_b = {n: r.get("xdist_group", "") for n, r in inv_b.items()}
    groups_a = {n: r.get("xdist_group", "") for n, r in inv_a.items()}
    oc_b = {n: (o, m) for n, o, m, _ in _junit_cases(args.before_junit, groups_b)}
    oc_a = {n: (o, m) for n, o, m, _ in _junit_cases(args.after_junit, groups_a)}
    ids = sorted(set(inv_b) | set(inv_a) | set(oc_b) | set(oc_a))
    rows = []
    tally: dict[str, int] = defaultdict(int)
    for n in ids:
        tb, ta = inv_b.get(n, {}).get("tier", ""), inv_a.get(n, {}).get("tier", "")
        (ob, mb), (oa, ma) = oc_b.get(n, ("", "")), oc_a.get(n, ("", ""))
        if n not in inv_b:
            verdict = "new"
        elif n not in inv_a:
            verdict = "gone"
        elif tb != ta:
            verdict = "tier differs"
        elif ob != oa or (ob == "skipped" and mb != ma):
            verdict = "outcome differs"
        else:
            verdict = "same"
        tally[verdict] += 1
        rows.append([n, tb, ta, ob, oa, mb[:200] if ob != "passed" else "", verdict])
    write_table(
        Path(args.out) / f"compare-{args.label}.csv",
        f"the run '{args.label}' before ({args.before_what}) and after ({args.after_what}), "
        "test by test: tier by the inventories, outcome by the junit files; a skip's reason is "
        "compared too",
        [
            "nodeid",
            "tier_before",
            "tier_after",
            "outcome_before",
            "outcome_after",
            "message",
            "verdict",
        ],
        rows,
    )
    by = defaultdict(int)
    for n in ids:
        if n in oc_b:
            by[("before", oc_b[n][0])] += 1
        if n in oc_a:
            by[("after", oc_a[n][0])] += 1
    print(f"{args.label}: {dict(tally)}")
    print(f"{args.label} outcomes: {dict(sorted(by.items()))}")
    for r in rows:
        if r[-1] not in ("same",):
            print("  ", r[-1], r[0], r[3], "->", r[4])


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("inventory")
    a.add_argument("--out", required=True)
    a.add_argument("--verify-shards", action="store_true")
    a.set_defaults(fn=cmd_inventory)
    t = sub.add_parser("times")
    t.add_argument("--inventory", required=True)
    t.add_argument("--durations", nargs="+", required=True)
    t.add_argument("--junit", nargs="*", default=[])
    t.add_argument("--label", required=True)
    t.add_argument("--what", default="", help="the run: command, machine, date")
    t.add_argument("--out", required=True)
    t.set_defaults(fn=cmd_times)
    c = sub.add_parser("cloud")
    c.add_argument("--runs", type=int, default=10)
    c.add_argument("--logs", action="store_true")
    c.add_argument("--keep-logs", help="a folder to keep each shard's log in (not the repo's)")
    c.add_argument("--out", required=True)
    c.set_defaults(fn=cmd_cloud)
    s = sub.add_parser("shards")
    s.add_argument("--inventory", required=True)
    s.add_argument("--times", nargs="+", required=True)
    s.add_argument("--shards", type=int, default=CLOUD_SHARDS)
    s.add_argument("--also", type=int, nargs="*", default=[])
    s.add_argument("--workers", type=int, default=4)
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_shards)
    sc = sub.add_parser("scan")
    sc.add_argument("--out", required=True)
    sc.add_argument("--root", help="the tree whose tests are read (default: this checkout)")
    sc.set_defaults(fn=cmd_scan)
    mu = sub.add_parser("mutants")
    mu.add_argument("--seed", type=int, default=MUTANT_SEED)
    mu.add_argument("--out", required=True)
    mu.set_defaults(fn=cmd_mutants)
    tr = sub.add_parser("trial")
    tr.add_argument("--mutants", required=True)
    tr.add_argument("--copy", required=True, help="a copy of the checkout, outside it")
    tr.add_argument("--out", required=True, help="the trial's table (appended to, resumable)")
    tr.add_argument("--workers", type=int, default=4)
    tr.add_argument("--limit", type=int, default=1800)
    tr.add_argument("--also", nargs="*", default=[], help="test files run beside the importers")
    tr.add_argument("--only", nargs="*", default=[])
    tr.add_argument("--under", type=float, default=0.0, help="leave out tests this dear or more")
    tr.add_argument("--times", help="a timed run's table, for --under")
    tr.add_argument("--cover", nargs="*", default=[], help="coverage data with per-test contexts")
    tr.add_argument("--exclude", help="a file of test ids never run against a changed copy")
    tr.set_defaults(fn=cmd_trial)
    cf = sub.add_parser("confirm")
    cf.add_argument("--mutants", required=True)
    cf.add_argument("--copy", required=True, help="a copy of the checkout, outside it")
    cf.add_argument("--trials", nargs="+", required=True, help="the trial tables to check")
    cf.add_argument("--skip", nargs="*", default=[], help="copies not to check")
    cf.add_argument("--limit", type=int, default=1800)
    cf.add_argument("--out", required=True)
    cf.set_defaults(fn=cmd_confirm)
    rp = sub.add_parser("repeat")
    rp.add_argument("--nodeids", required=True, help="a file of node ids, one a line")
    rp.add_argument("--python", default=sys.executable)
    rp.add_argument("--times", type=int, default=20)
    rp.add_argument("--loaded-times", type=int, default=10)
    rp.add_argument("--load", type=int, default=4, help="busy cores beside the loaded runs")
    rp.add_argument("--limit", type=int, default=1800)
    rp.add_argument("--out", required=True)
    rp.set_defaults(fn=cmd_repeat)
    od = sub.add_parser("order")
    od.add_argument("--mode", choices=("alone", "reversed"), required=True)
    od.add_argument("--part", default="0/1", help="reversed: the K-th of N slices (K from 0)")
    od.add_argument("--python", default=sys.executable)
    od.add_argument("--workers", type=int, default=4)
    od.add_argument("--slow", action="store_true")
    od.add_argument("--limit", type=int, default=7200)
    od.add_argument("--out", required=True)
    od.set_defaults(fn=cmd_order)

    tm = sub.add_parser("timings")
    tm.add_argument("--junit", nargs="+", required=True)
    tm.add_argument("--what", default="", help="the run: workflow run, shards, machine")
    tm.add_argument("--out", default=str(TIMINGS))
    tm.add_argument(
        "--untimed-only",
        action="store_true",
        help="give seconds only to tests the table has no row for",
    )
    tm.set_defaults(fn=cmd_timings)

    ps = sub.add_parser("pace-summary")
    ps.add_argument("--junit", required=True)
    ps.set_defaults(fn=cmd_pace_summary)
    rn = sub.add_parser("ran")
    rn.add_argument("--junit", nargs="+", required=True)
    rn.add_argument("--tier", choices=sorted(TIERS), required=True)
    rn.add_argument("--together", action="store_true")
    rn.add_argument("--only", nargs="*")
    rn.set_defaults(fn=cmd_ran)
    bs = sub.add_parser("browser-skips")
    bs.add_argument("--junit", nargs="+", required=True)
    bs.set_defaults(fn=cmd_browser_skips)

    cp = sub.add_parser("compare")
    cp.add_argument("--label", required=True)
    cp.add_argument("--before-inventory", required=True)
    cp.add_argument("--after-inventory", required=True)
    cp.add_argument("--before-junit", nargs="+", required=True)
    cp.add_argument("--after-junit", nargs="+", required=True)
    cp.add_argument("--before-what", default="")
    cp.add_argument("--after-what", default="")
    cp.add_argument("--out", required=True)
    cp.set_defaults(fn=cmd_compare)

    mk = sub.add_parser("mask")
    mk.add_argument("files", nargs="+")
    mk.set_defaults(fn=cmd_mask)
    ns = p.parse_args(argv)
    ns.fn(ns)


if __name__ == "__main__":
    main()
