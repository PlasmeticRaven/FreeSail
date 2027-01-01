"""The Windows tests on any version of the game, by one command, on a person's own PC.

    py tools\\windows_tests.py                     this folder as it stands
    py tools\\windows_tests.py BRANCH-OR-COMMIT    another version, in a copy of its own
    add --whole for the whole suite in place of the fast tests
    add --at-once 4 for four test files at a time, or another number

**What is run is GitHub's own line.** The options are read out of the workflow files of the
version under test (`fast-tier.yml`; `whole-suite.yml` with `--whole`), worked as a Windows
runner works them, and stand nowhere here: an option changed there is changed here. A line
that this file cannot read is refused in words, and never guessed at. What is not GitHub's is
how the tests are dealt out: there to the workers of one run (`SPREAD`, the options left out
here), here each file to a process of its own, half as many together as the PC has cores, a
file that takes long in several parts, dealt by the shards' own means. GitHub's pace tests,
which are informative there, are left out.

**A process that dies is not a test that fails** (the lead, 2026-12-26: the owner's PC loses test
processes, whatever they are running, and one that dies must not spoil its neighbours). Every
test is written down as it ends (`JOURNAL`). A process that died is run once more, by itself,
for the tests it had not ended; a test that failed is run once more alone. Each of these is
said by name in the result, with both its outcomes: nothing is tried again unsaid.

**What is touched.** One folder beside the checkout, `NAME-windows-tests`, which holds the copy
of the other version (a git worktree) and the tests' own temporary files, and is removed at
the end; and `windows-tests` in the checkout, which git ignores, for the results. Nothing is
installed: where the PC's Python wants a tool, the line that brings it is printed.

**What may be sent on.** The short result alone: it is built of counts and tests' names, and
goes through `Scrubber` besides, so no folder of the PC's and no user name is in it. The whole
log has both, and stays where it is.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import contextlib
import importlib.metadata
import json
import math
import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import threading
import time
import tomllib
import traceback
import unicodedata
import urllib.parse
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_NAME = "windows-tests"  # in the checkout, and in .gitignore
MARK = "made-by-windows-tests.txt"  # in the folder beside it: only one so marked is removed
WORKFLOWS = ".github/workflows"
# the job that runs the tests, by the workflow that has it: (file, job)
FAST = ("fast-tier.yml", "test")
WHOLE = ("whole-suite.yml", "slow")
# what a Windows runner has for the names the lines use; a shard's number is only in the names
# of files that are written elsewhere here
ON_WINDOWS = {"runner.os": "Windows", "inputs.slow": "", "matrix.shard": "0"}
SPARE_CORES = 2
AT_ONCE = 4  # test processes together at the least, where the cores allow it: half of them if
# that is more (the lead, 2026-12-26: a judgement, no measure; the owner's PC has lost none with
# four and has lost some with eleven beside a game)
PART_S = 1200.0  # a file dearer than this, by the timing table, is run in parts of about it
ALONE_AT_MOST = 60  # failed tests run once more alone; with more, the version is broken
# GitHub's options that deal the tests to workers, and name its result file: each with a value
SPREAD = ("-n", "--dist", "--max-worker-restart", "--junitxml")
# The tests that can pass on GitHub's Python alone, by their own word: (the test, what it says).
# Only a failure in those words is the Python's; any other of the same test is a failure.
PYTHONS_OWN = {
    "tests/test_known_truths.py::test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge": (
        "bounds are counts of CPython 3.11's instructions and calls"
    ),
}
# What each test process writes down, a line as each thing happens: a test begun, a test ended
# with its outcome, a file that could not be loaded, and the end. So a process that dies leaves
# what it had done and what it was doing. Given to pytest as a plugin (`-p`).
JOURNAL_NAME = "windows_tests_journal"
JOURNAL = """
import json, os, pathlib, pytest

PATH = pathlib.Path(os.environ["WINDOWS_TESTS_JOURNAL"])
DONE = PATH.with_suffix(".done")
SEEN = {}


def put(**what):
    with open(PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(what) + "\\n")


@pytest.hookimpl(wrapper=True)
def pytest_collection_modifyitems(config, items):
    yield
    done = set(json.loads(DONE.read_text(encoding="utf-8"))) if DONE.exists() else set()
    if done:
        config.hook.pytest_deselected(items=[i for i in items if i.nodeid in done])
        items[:] = [i for i in items if i.nodeid not in done]
    put(collected=[i.nodeid for i in items])


def pytest_collectreport(report):
    if report.failed:
        put(test=report.nodeid, did="failed", why=str(report.longrepr)[-2000:], whole=True)


def pytest_runtest_logstart(nodeid, location):
    put(begun=nodeid)


def pytest_runtest_logreport(report):
    did, why = SEEN.get(report.nodeid, ("passed", ""))
    if report.failed:
        crash = getattr(report.longrepr, "reprcrash", None)  # the error's own words, no source
        did, why = "failed", why + (crash.message if crash else report.longreprtext)[-4000:]
    elif report.skipped and did != "failed":
        did = "expected" if hasattr(report, "wasxfail") else "skipped"
    SEEN[report.nodeid] = did, why
    if report.when == "teardown":
        put(test=report.nodeid, did=did, why=why)
        del SEEN[report.nodeid]


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    put(end=int(session.exitstatus))
"""


class Refused(Exception):
    """Nothing can be run, or no more: the words are for the person at the prompt."""


# -- GitHub's line ------------------------------------------------------------------------


def _worked(expression: str) -> str:
    """One `${{ ... }}` of a workflow, for a Windows runner: a name, a quoted word, `==`, `&&`
    and `||`, which are all that these lines use. Anything else is refused."""

    def atom(text: str) -> str:
        text = text.strip()
        if re.fullmatch(r"'[^']*'", text):
            return text[1:-1]
        if text in ON_WINDOWS:
            return ON_WINDOWS[text]
        raise Refused(f"GitHub's line has a part this tool cannot read: {expression.strip()}")

    def side(text: str) -> str:
        both = _split(text, "==")
        if len(both) == 1:
            return atom(text)
        if len(both) != 2:
            raise Refused(f"GitHub's line has a part this tool cannot read: {expression.strip()}")
        return "true" if atom(both[0]).lower() == atom(both[1]).lower() else ""

    value = ""
    for choice in _split(expression, "||"):
        for part in _split(choice, "&&"):
            value = side(part)
            if not value:
                break
        if value:
            break
    return value


def _split(text: str, mark: str) -> list[str]:
    """Split at a mark that stands outside quotes."""
    parts, quoted, start, i = [], False, 0, 0
    while i < len(text):
        if text[i] == "'":
            quoted = not quoted
        elif not quoted and text.startswith(mark, i):
            parts.append(text[start:i])
            i += len(mark)
            start = i
            continue
        i += 1
    return [*parts, text[start:]]


def _plain(text: str) -> str:
    return re.sub(r"\$\{\{(.*?)\}\}", lambda m: _worked(m.group(1)), text, flags=re.S)


@dataclass
class Line:
    """One pytest line of GitHub's: its options as written there, its environment, and whether
    its tests may be dealt out in shards."""

    options: list[str]
    env: dict[str, str]
    shards: bool

    def command(self, *what: str) -> list[str]:
        """The line as it is run here, for a file or for one test: every option of GitHub's but
        those that spread the tests over workers."""
        kept, words = [], iter(self.options)
        for word in words:
            if word in SPREAD:
                next(words, None)
            elif word.split("=")[0] not in SPREAD and not word.startswith("tests/"):
                kept.append(word)
        if "no:cacheprovider" not in kept:  # (several processes would write one cache)
            kept += ["-p", "no:cacheprovider"]
        return [sys.executable, "-m", "pytest", "-p", JOURNAL_NAME, *kept, *what]


def github_python(tree: Path) -> str:
    """The Python that GitHub's Windows job runs the version's tests on, as `3.11`."""
    try:
        text = (tree / WORKFLOWS / FAST[0]).read_text(encoding="utf-8")
    except OSError:
        return ""
    found = re.search(r"python-version:\s*[\"']?([\d.]+)", text)
    return found[1] if found else ""


def github_lines(tree: Path, whole: bool) -> tuple[Line, Line | None]:
    """The version's own Windows job: its tests' line, and the line that measures the picture's
    time alone afterwards (None in a version from before there was one)."""
    try:
        import yaml
    except ImportError:
        raise Refused(_wants(["pyyaml"])) from None

    name, job_name = WHOLE if whole else FAST
    path = tree / WORKFLOWS / name
    try:
        job = yaml.safe_load(path.read_text(encoding="utf-8"))["jobs"][job_name]
        steps = [s for s in job["steps"] if "-m pytest " in s.get("run", "")]
    except (OSError, KeyError, TypeError, yaml.YAMLError):
        raise Refused(
            f"This version does not say how GitHub tests it ({name} is missing or is written "
            "otherwise): it is too old, or too new, for this tool."
        ) from None
    tests, picture = [], []
    for step in steps:
        env = {**(job.get("env") or {}), **(step.get("env") or {})}
        env = {k: _plain(str(v)) for k, v in env.items() if k != "FREESAIL_SHARD"}
        for text in _plain(step["run"]).replace("\\\n", " ").splitlines():
            words = shlex.split(text)
            if words[:3] != ["python", "-m", "pytest"]:
                continue
            line = Line(words[3:], env, "FREESAIL_SHARD" in (job.get("env") or {}))
            (tests if "-n" in words else picture).append(line)
    if len(tests) != 1 or len(picture) > 1:
        raise Refused(f"GitHub's line for the tests was not found in {name}, or not once.")
    return tests[0], picture[0] if picture else None


# -- the version --------------------------------------------------------------------------


def git(*words: str, root: Path = ROOT) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            ["git", "-C", str(root), *words],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError:
        raise Refused("Git was not found on this PC, and this needs it.") from None


def _commit(name: str, root: Path) -> str:
    found = git(
        "rev-parse", "--verify", "--quiet", "--end-of-options", f"{name}^{{commit}}", root=root
    )
    return found.stdout.strip() if found.returncode == 0 else ""


def _named(asked: str) -> str:
    name = asked.strip().removeprefix("origin/")
    if not name or name.startswith("-") or re.search(r"[\s~^:?*\[\\]|\.\.", name):
        raise Refused(f"'{asked}' is not the name of a branch or a commit.")
    return name


def find_version(asked: str, root: Path = ROOT) -> tuple[str, str]:
    """(the commit, what is to be said of it) of a branch, a tag or a commit: GitHub's as it is
    now where GitHub has the name, else this PC's. The PC's own branches are not moved."""
    name = _named(asked)
    said = git("ls-remote", "origin", f"refs/heads/{name}", f"refs/tags/{name}", root=root)
    theirs = {ref: sha for sha, ref in (row.split("\t") for row in said.stdout.splitlines())}
    whole = re.fullmatch(r"[0-9a-fA-F]{40}", name)
    sha = theirs.get(f"refs/heads/{name}") or theirs.get(f"refs/tags/{name}") or ""
    if sha or (whole and not _commit(name, root)):
        wanted = sha or name
        # (by its number, and no FETCH_HEAD: the version is brought, and no name here is moved)
        git("fetch", "--no-tags", "--no-write-fetch-head", "origin", wanted, root=root)
        if found := _commit(wanted, root):
            return found, f"{name}, as GitHub has it" if sha else "by its number"
    for here in (name, f"refs/remotes/origin/{name}"):
        if found := _commit(here, root):
            if re.fullmatch(r"[0-9a-fA-F]{4,40}", name) and found.startswith(name.lower()):
                return found, "by its number"
            why = (
                "GitHub has none of that name" if not said.returncode else "GitHub was not reached"
            )
            return found, f"{name}, as this PC has it: {why}"
    if said.returncode:
        raise Refused(
            f"There is no version '{asked}' on this PC, and GitHub was not reached to ask for it. "
            "Is the PC on the internet?"
        )
    hint = ""
    if re.fullmatch(r"[0-9a-fA-F]{4,39}", name):
        hint = " If it is a commit's number, give all forty letters and figures of it."
    raise Refused(f"There is no version '{asked}', on GitHub or on this PC.{hint}")


def this_version(root: Path = ROOT) -> str:
    sha = _commit("HEAD", root)
    if not sha:
        return "this folder as it stands (its version is not known)"
    branch = git("rev-parse", "--abbrev-ref", "HEAD", root=root).stdout.strip()
    changed = git("status", "--porcelain", root=root).stdout.strip()
    named = f" ({branch})" if branch and branch != "HEAD" else ""
    return f"{sha[:10]}{named}, this folder as it stands" + (
        ", WITH CHANGES THAT ARE NOT COMMITTED" if changed else ""
    )


# -- the folder of its own ----------------------------------------------------------------


def _remove(folder: Path, waits: Sequence[float] = (0, 1, 2, 4)) -> bool:
    """The folder gone, a file that is read-only too (git's own are, on Windows), with a few
    tries for one that a program just ended has not let go."""

    def writable(remove: Callable[..., Any], path: str, _why: Any) -> None:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD | stat.S_IEXEC)
        remove(path)

    how: dict[str, Any] = {"onexc" if sys.version_info >= (3, 12) else "onerror": writable}
    for wait in waits:
        time.sleep(wait)
        with contextlib.suppress(OSError):
            shutil.rmtree(folder, **how)
        if not folder.exists():
            return True
    return False


def _clear(own: Path, root: Path) -> bool:
    git("worktree", "remove", "--force", "--force", str(own / "copy"), root=root)
    gone = _remove(own)
    # once more, for a copy that was not to be removed while a file of it was in use: git's
    # note of it goes, and no other worktree's
    git("worktree", "remove", "--force", "--force", str(own / "copy"), root=root)
    return gone


@contextlib.contextmanager
def one_at_a_time(out: Path) -> Iterator[None]:
    """A second run of this tool is refused. The lock is the system's own, which goes with the
    program that holds it, however it ends."""
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "running.lock", "a+b") as held:
        held.seek(0)
        try:
            if sys.platform == "win32":
                import msvcrt

                msvcrt.locking(held.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Refused(
                "The tests are running already, in another window: one run at a time."
            ) from None
        yield


@contextlib.contextmanager
def own_folder(root: Path, say: Callable[[str], None]) -> Iterator[Path]:
    """The one folder beside the checkout, made new and removed after. One left by a run that
    was cut off is cleared first; one that this tool did not make is left alone."""
    own = root.parent / f"{root.name}-{OUT_NAME}"
    if own.exists():
        if not (own / MARK).is_file():
            raise Refused(
                f"There is a folder named {own.name} beside this one which this tool did not "
                "make. Move it or give it another name, and try again."
            )
        if not _clear(own, root):
            raise Refused(
                f"The folder {own.name}, left by an earlier run, is in use and cannot be "
                "removed. Close what is using it, or restart the PC, and try again."
            )
    try:
        own.mkdir()
        (own / MARK).write_text("Made by tools/windows_tests.py, and removed by it.\n")
        (own / "tmp").mkdir()
    except OSError:
        raise Refused(f"The folder {own.name} could not be made beside this one.") from None
    try:
        yield own
    finally:
        if not _clear(own, root):
            say(
                f"The folder {own.name}, beside this one, could not be removed yet: a program "
                "still has a file of it open. The next run removes it, or you may."
            )


# -- the PC's Python ----------------------------------------------------------------------


def _wants(needs: Sequence[str]) -> str:
    return (
        "This PC's Python has not what this version's tests want, and this tool installs "
        "nothing. Type this line, and then try again:\n\n    "
        f"{'py' if sys.platform == 'win32' else 'python3'} -m pip install "
        + " ".join(f'"{n}"' for n in needs)
    )


def missing(tree: Path, installed: Callable[[str], str | None]) -> list[str]:
    """What the version asks for that this Python has not: a package that is not there, or a
    test tool of another version than its pin (which a test of the game's own would fail for)."""
    project = tomllib.loads((tree / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    extras = project.get("optional-dependencies", {})
    asked = [*project.get("dependencies", [])]
    for extra in ("dev", "server", "agents"):
        asked += extras.get(extra, [])
    out = []
    for need in asked:
        found = re.match(r"([A-Za-z0-9._-]+)(?:\[[^\]]*\])?\s*(?:==\s*([^,;\s]+))?", need)
        if found is None or found[1].lower() == "freesail":
            continue
        has = installed(found[1])
        if has is None or (found[2] and has != found[2]):
            out.append(need)
    return out


def _installed(name: str) -> str | None:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def environment(
    tree: Path, tmp: Path, line: Line, base: dict[str, str] | None = None
) -> dict[str, str]:
    """GitHub's environment as near as a person's PC has it: none of the game's own variables
    and no key or token of the person's, the temporary files in the tool's own folder."""
    env = dict(os.environ if base is None else base)
    for name in list(env):
        if re.match(r"FREESAIL_|PYTEST_|PYTHONPATH$", name, re.I) or re.search(
            r"API_?KEY|TOKEN|SECRET|PASSWORD", name, re.I
        ):
            del env[name]
    env.update(line.env)
    env.update({name: str(tmp) for name in ("TMP", "TEMP", "TMPDIR")})
    return env


def reads_its_own_game(tree: Path, env: dict[str, str]) -> dict[str, str]:
    """The environment in which a program started from any folder has this tree's game, and not
    the one that the PC's Python was installed with, which is the person's own checkout."""
    ask = [sys.executable, "-c", "import freesail; print(freesail.__file__)"]
    for more in ({}, {"PYTHONPATH": str(tree)}):
        tried = {**env, **more}
        got = subprocess.run(ask, cwd=env["TMP"], env=tried, capture_output=True, text=True)
        where = got.stdout.strip()
        if where and Path(where).resolve().is_relative_to(tree.resolve()):
            return tried
    raise Refused("The version's own game could not be loaded, so its tests cannot be run.")


# -- the run and its result ---------------------------------------------------------------


@dataclass
class Job:
    """One test process's work: a file, or a part of it, or one test."""

    line: Line
    what: str
    part: int = 0
    parts: int = 1

    @property
    def said(self) -> str:
        return self.what + (f" (part {self.part + 1} of {self.parts})" if self.parts > 1 else "")


@dataclass
class Ran:
    """What one test process did, out of what it wrote down."""

    tests: dict[str, tuple[str, str]] = field(default_factory=dict)  # id: (outcome, why)
    whole: set[str] = field(default_factory=set)  # of those, the files that did not load
    collected: set[str] | None = None  # the tests it had to run; None where it died before that
    during: str = ""  # the test it was running when it went
    died: bool = False


def read_journal(path: Path, code: int, log: str, said: str) -> Ran:
    out, end = Ran(), None
    try:
        rows = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        rows = []
    for row in rows:
        try:
            told = json.loads(row)
        except ValueError:  # cut in the writing
            continue
        if "begun" in told:
            out.during = told["begun"]
        elif "collected" in told:
            out.collected = set(told["collected"])
        elif "end" in told:
            end = told["end"]
        else:
            out.tests[told["test"]] = (told["did"], told["why"])
            out.during = ""
            if told.get("whole"):
                out.whole.add(told["test"])
    failed = any(did == "failed" for did, _why in out.tests.values())
    if end is None or code not in range(6):
        out.died = True
        if out.during and re.search(r"^\++ Timeout \++\s*$", log, re.M):
            # its time ran out, and pytest-timeout ends the process with it: a test that failed
            out.tests[out.during] = ("failed", "its time ran out")
            out.during, out.died = "", False
            out.tests[f"{said}, after that test"] = ("cut", "")
    elif code not in (0, 5) and not failed:
        # red for a reason that is no test's own: the log has it
        out.tests[said] = ("failed", "the run ended in an error")
        out.whole.add(said)
    return out


@dataclass
class Result:
    """The tests of one run by what became of them."""

    passed: int = 0
    skipped: int = 0
    expected: int = 0  # known failures, marked so in the tests
    failed: list[str] = field(default_factory=list)  # and not passed when tried again
    once: list[str] = field(default_factory=list)  # failed, and passed when run again alone
    pythons: list[str] = field(default_factory=list)  # GitHub's Python alone can pass it
    died: list[str] = field(default_factory=list)  # the process died, and the rest passed
    unended: list[str] = field(default_factory=list)  # the process died twice
    collected: set[str] = field(default_factory=set)
    answered: set[str] = field(default_factory=set)
    unmeasured: bool = False  # the picture's speed, for want of a browser

    @property
    def never(self) -> int:
        """The tests that were to be run and have no outcome."""
        return len(self.collected - self.answered)

    @property
    def word(self) -> str:
        cut = bool(self.never or self.unended)
        if self.failed:
            return "RED, AND NOT FINISHED" if cut else "RED"
        if cut or not self.passed:
            return "NOT FINISHED"
        return "GREEN WITH NOTES" if self.once or self.pythons or self.died else "GREEN"


class Scrubber:
    """The PC's folders and its user's name taken out of a text that may be sent on: the
    checkout's and the copy's paths are made relative, the home folder is `~`, and so is any
    other user's folder and the name wherever it stands as a word.

    `within` takes the name out wherever it stands, inside a longer word too: for the parts that
    come of the PC, a branch's name and what a test was given (`test`). Not for a test's file and
    function, which are the repository's own words: a user named Mark would spoil
    `test_a_mark_is_seen`, and the gap would tell the name."""

    def __init__(self, trees: Sequence[Path], home: Path, user: str = ""):
        self.rules: list[tuple[re.Pattern[str], str]] = []
        names = {home.name, user} - {""}
        forms = {unicodedata.normalize(f, n) for n in names for f in ("NFC", "NFD")}
        # as Python writes a letter that is not plain, once and twice over, and as an address does
        escaped = {n.encode("unicode_escape").decode() for n in forms}
        escaped |= {n.replace("\\", "\\\\") for n in escaped} | {
            urllib.parse.quote(n) for n in forms
        }
        for form in sorted(escaped - forms, key=len, reverse=True):
            self.rules.append((re.compile(re.escape(form), re.I), "~"))
        for tree in trees:
            self._folder(str(tree), "")
        self._folder(str(home), "~")
        # any person's folder, however the drive is written, and short names (`NAME~1`)
        folder = r"""(?:[A-Za-z]:|/mnt/\w|/\w)?[\\/]+(?:Users|home)[\\/]+[^\\/:*?"'<>|\r\n]+"""
        self.rules.append((re.compile(folder, re.I), "~"))
        self.rules.append((re.compile(r"pytest-of-[^\\/\s\"']+", re.I), "pytest-of-~"))
        for name in forms:
            self.rules.append((re.compile(rf"(?<!\w){re.escape(name)}(?!\w)", re.I), "~"))
        self.anywhere = [
            # (a name of one or two letters is in half the words there are: ended by no letter)
            re.compile(
                re.escape(n) if len(n) > 2 else rf"(?<![^\W\d_]){re.escape(n)}(?![^\W\d_])", re.I
            )
            for n in forms
        ]

    def within(self, text: str) -> str:
        text = self(text)
        for pattern in self.anywhere:
            text = pattern.sub("~", text)
        return text

    def test(self, name: str) -> str:
        own, bracket, given = name.partition("[")
        return own + bracket + self.within(given)

    def _folder(self, path: str, to: str) -> None:
        parts = [re.escape(p) for p in re.split(r"[\\/]+", path.rstrip("\\/"))]
        found = r"[\\/]+".join(parts)
        if to:
            self.rules.append((re.compile(rf"{found}(?![\w.-])", re.I), to))
        else:
            self.rules.append((re.compile(rf"{found}[\\/]+", re.I), ""))
            self.rules.append((re.compile(rf"{found}(?![\w.-])", re.I), "."))

    def __call__(self, text: str) -> str:
        for pattern, to in self.rules:
            text = pattern.sub(lambda _m, to=to: to, text)
        return text


def short_result(version: str, whole: bool, python: str, done: Result, minutes: float) -> str:
    """The few lines for the person, and for whoever they send them to."""
    more = [f"{done.skipped} not run on this PC"] if done.skipped else []
    more += [f"{done.expected} known and expected to fail"] if done.expected else []
    lines = [
        f"FREESAIL WINDOWS TESTS: {done.word}",
        f"Version: {version}",
        f"Python: {python}",
        f"Tests: {'the whole suite' if whole else 'the fast tests'}, in {minutes:.0f} minutes",
        f"Collected: {len(done.collected)}, answered for: {len(done.collected & done.answered)}"
        + (
            f". {done.never} {'test was' if done.never == 1 else 'tests were'} never run"
            * bool(done.never)
        ),
        f"Passed: {done.passed}" + (f" ({', '.join(more)})" if more else ""),
        f"Failed: {len(done.failed)}",
        *(f"  {name}" for name in done.failed),
    ]
    for names, words in (
        (done.once, "Failed once, and passed when run again alone"),
        (done.pythons, "Fails on this PC's Python only, by the test's own words"),
        (done.unended, "The test process died twice, so the tests left in it were never run"),
        (
            done.died,
            "The test process died, and what was left passed when run again (the machine's)",
        ),
    ):
        if names:
            lines += [f"{words}: {len(names)}", *(f"  {name}" for name in names)]
    if not done.passed:
        lines.append("No test passed.")
    if done.unmeasured:
        lines.append("The picture's speed was not measured: the tests found no browser for it.")
    return "\n".join(lines)


def jobs_of(tree: Path, line: Line) -> list[Job]:
    """A job for each test file, the dearest first by the version's own table of times; one
    that takes long in parts, which `tests/conftest.py` deals as it deals GitHub's shards."""
    cost: dict[str, float] = {}
    with contextlib.suppress(OSError):
        for row in (tree / "tests" / "timings.csv").read_text(encoding="utf-8").splitlines():
            seconds, _, key = row.partition(",")
            with contextlib.suppress(ValueError):
                file = key.split("::")[0]
                cost[file] = cost.get(file, 0.0) + float(seconds)
    here = tree / "tests"
    files = {p for pattern in ("test_*.py", "*_test.py") for p in here.rglob(pattern)}
    names = sorted(p.relative_to(tree).as_posix() for p in files)
    out = []
    for name in sorted(names, key=lambda n: -cost.get(n, 0.0)):
        parts = max(1, math.ceil(cost.get(name, 0.0) / PART_S)) if line.shards else 1
        out += [Job(line, name, part, parts) for part in range(parts)]
    return out


class Runner:
    """The test processes of one run: started, listened to, ended, and written to the log."""

    def __init__(self, tree: Path, own: Path, env: dict[str, str], log: Any):
        self.tree, self.own, self.env, self.log = tree, own, env, log
        self.lock, self.live = threading.Lock(), set[subprocess.Popen[str]]()
        self.stopped, self.count = False, 0
        plug = own / "plug"
        plug.mkdir()
        (plug / f"{JOURNAL_NAME}.py").write_text(JOURNAL, encoding="utf-8")
        self.path = os.pathsep.join(filter(None, [env.get("PYTHONPATH", ""), str(plug)]))

    def run(self, job: Job, done: Sequence[str] = ()) -> Ran:
        """One job in a process of its own, but for the tests that are `done` already."""
        with self.lock:
            if self.stopped:
                return Ran(died=True)
            self.count += 1
            place = self.own / "tmp" / str(self.count)
        place.mkdir()
        journal, out = place / "journal.txt", place / "out.txt"
        if done:
            journal.with_suffix(".done").write_text(json.dumps(list(done)), encoding="utf-8")
        temp = place / "t"
        temp.mkdir()
        env = {**self.env, **job.line.env, "PYTHONPATH": self.path}
        env.update({name: str(temp) for name in ("TMP", "TEMP", "TMPDIR")})
        env["WINDOWS_TESTS_JOURNAL"] = str(journal)
        if job.parts > 1:
            env["FREESAIL_SHARD"] = f"{job.part}/{job.parts}"
        command = job.line.command(job.what)
        with open(out, "wb") as into:
            going = subprocess.Popen(
                command,
                cwd=self.tree,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=into,
                stderr=subprocess.STDOUT,
                start_new_session=sys.platform != "win32",
            )
            with self.lock:
                self.live.add(going)
                if self.stopped:
                    _end(going)
            code = going.wait()
        text = out.read_text(encoding="utf-8", errors="replace")
        ran = read_journal(journal, code, text, job.said)
        with self.lock:
            self.live.discard(going)
            self.log.write(f"\n> {job.said}: {' '.join(command)}\n{text}\n[ended with {code}]\n")
            self.log.flush()
        _remove(place, (0,))  # (what is still in use goes with the folder, at the end)
        return ran

    def all(self, jobs: Sequence[Job], at_once: int, say: Callable[[str], None]) -> list[Ran]:
        """Several at once, and how far they have come said at each tenth."""
        out: dict[int, Ran] = {}
        with concurrent.futures.ThreadPoolExecutor(at_once) as pool:
            waiting = {pool.submit(self.run, job): n for n, job in enumerate(jobs)}
            try:
                while waiting:
                    # (by the second, so that Ctrl+C is heard on Windows)
                    ended, _ = concurrent.futures.wait(
                        waiting, 1.0, return_when=concurrent.futures.FIRST_COMPLETED
                    )
                    before = len(out) * 10 // len(jobs)
                    for one in ended:
                        out[waiting.pop(one)] = one.result()
                    if (now := len(out) * 10 // len(jobs)) > before:
                        say(f"  {now * 10}% of the test files done, {time.strftime('%H:%M')}")
            except BaseException:
                self.stop()
                pool.shutdown(wait=True, cancel_futures=True)
                raise
        return [out[n] for n in range(len(jobs))]

    def stop(self) -> None:
        with self.lock:
            self.stopped = True
            for going in self.live:
                _end(going)


def _end(going: subprocess.Popen[Any]) -> None:
    """A test process stopped, with what it started: this tool's own, and no other."""
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(going.pid)], capture_output=True)
    else:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(going.pid, signal.SIGKILL)
    with contextlib.suppress(OSError):
        going.kill()


def at_once(cores: int | None, asked: int | None = None) -> int:
    """How many test processes together: half the cores and four at the least, two cores left
    free whatever comes of that; or the number asked for, within those two."""
    most = max(1, (cores or 1) - SPARE_CORES)
    if asked is None:
        return min(most, max(AT_ONCE, (cores or 1) // 2))
    if not 1 <= asked <= most:
        raise Refused(
            f"--at-once takes a number from 1 to {most} on this PC: it has {cores or 1} cores, and "
            f"{SPARE_CORES} are left free."
        )
    return asked


def run_tests(
    runner: Runner, jobs: Sequence[Job], many: int, other_python: bool, say: Callable[[str], None]
) -> Result:
    """The jobs, then what died once more for what it had not ended, then what failed once more
    alone; and what became of each."""
    done = Result()
    failed: dict[str, tuple[Line, bool]] = {}  # (its line, and whether it can be named to pytest)

    def take(job: Job, ran: Ran) -> list[str]:
        """What it did, counted; its tests that have ended."""
        done.collected |= ran.collected or set()
        done.answered |= {name for name, (did, _why) in ran.tests.items() if did != "cut"}
        for name, (did, why) in ran.tests.items():
            if did == "failed" and other_python and PYTHONS_OWN.get(name, "\0") in why:
                done.pythons.append(name)
            elif did == "failed":
                failed[name] = (job.line, name not in ran.whole)
            elif did != "cut":
                setattr(done, did, getattr(done, did) + 1)
        return [name for name, (did, _why) in ran.tests.items() if did != "cut"]

    again: list[tuple[Job, list[str], str, bool]] = []
    for job, ran in zip(jobs, runner.all(jobs, many, say), strict=True):
        ended = take(job, ran)
        cut = any(did == "cut" for did, _why in ran.tests.values())
        if ran.died or cut:
            again.append((job, ended, ran.during, cut))
    if again:
        say(f"  {len(again)} broken off: once more, one at a time, for what was left...")
    for job, ended, during, cut in again:
        name = job.said + (f", in {during.split('::', 1)[-1]}" if during else "")
        ran = runner.run(job, ended)
        ended = take(job, ran)
        if ran.died or any(did == "cut" for did, _why in ran.tests.values()):
            done.unended.append(name)
        elif not cut:
            done.died.append(name)
    if failed:
        say(f"  {len(failed)} failed: once more, each alone...")
    # (run again alone, a test is no other test: what was collected and answered for stands)
    for n, (name, (line, one_test)) in enumerate(sorted(failed.items())):
        if n >= ALONE_AT_MOST:
            done.failed.append(f"{name} (not tried again: too many failed)")
            continue
        job = next((j for j in jobs if j.said == name), None) if not one_test else None
        ran = runner.run(job or Job(line, name))
        did = {d for d, _why in ran.tests.values()}
        if ran.died:
            done.failed.append(f"{name} (and the test process died when it was run again alone)")
        elif "passed" in did and did <= {"passed", "skipped", "expected"}:
            done.once.append(name)
        elif "failed" in did:
            done.failed.append(name)
        else:
            done.failed.append(f"{name} (and could not be run again alone)")
    return done


def _user() -> str:
    return os.environ.get("USERNAME") or os.environ.get("USER") or ""


def python_note(theirs: str) -> str:
    """The line for a PC whose Python is not the game's. It blames no Python for the processes that
    died on the owner's PC: they died there under 3.11 too, and the cause is not known."""
    return (
        f"The game is made for Python {theirs}. Test processes have died on the owner's PC, under "
        "more Pythons than one and for no cause yet known; one that dies is run again once, and "
        "is said."
    )


def _python_words(tree: Path) -> tuple[str, bool]:
    """This PC's Python, and whether GitHub's is another."""
    mine, theirs = ".".join(map(str, sys.version_info[:3])), github_python(tree)
    other = bool(theirs) and theirs.split(".")[:2] != mine.split(".")[:2]
    return mine + (f", where GitHub's is {theirs}" if other else ""), other


def run_version(
    asked: str,
    whole: bool,
    say: Callable[[str], None],
    root: Path = ROOT,
    number: int | None = None,
) -> int:
    """The whole of it: 0 for green, with notes or without; 1 for any other."""
    if asked:
        _named(asked)  # (before the lock: a name that is none is refused whatever else is running)
    cores = os.cpu_count()
    many = at_once(cores, number)
    out = root / OUT_NAME
    with one_at_a_time(out), own_folder(root, say) as own:
        tree = root
        version = this_version(root)
        if asked:
            sha, how = find_version(asked, root)
            version, tree = f"{sha[:10]} ({how})", own / "copy"
            say("Making a copy of that version...")
            made = git(
                # (an empty folder for its hooks: the person's own are not run)
                *("-c", f"core.hooksPath={own / 'tmp'}"),
                *("worktree", "add", "--force", "--detach", str(tree), sha),
                root=root,
            )
            if made.returncode:
                raise Refused(
                    "The copy of that version could not be made. The disk may be full, or this "
                    "folder too many folders down for Windows, which limits a path's length."
                )
        tests, picture = github_lines(tree, whole)
        if needs := missing(tree, _installed):
            raise Refused(_wants(needs))
        env = reads_its_own_game(tree, environment(tree, own / "tmp", tests))
        python, other_python = _python_words(tree)
        if other_python:
            python += "\n  " + python_note(github_python(tree))
        into = out / time.strftime("%Y-%m-%d-%H%M%S")
        into.mkdir()
        scrub = Scrubber([tree, own, root], Path.home(), _user())
        say(scrub(f"Testing {scrub.within(version)}.\nPython: {python}"))
        say(
            f"{'The whole suite takes many hours' if whole else 'The fast tests may take hours'}. "
            f"{many} test files are run at a time, on {cores or 1} cores. Ctrl+C stops it."
        )
        began = time.monotonic()
        with open(into / "whole-log.txt", "w", encoding="utf-8") as log:
            log.write(f"{version}\nPython {sys.version}\n")
            runner = Runner(tree, own, env, log)
            try:
                done = run_tests(runner, jobs_of(tree, tests), many, other_python, say)
                if picture is not None:
                    say("  The picture's speed, alone...")
                    file = next(w for w in picture.options if w.startswith("tests/"))
                    drawn = run_tests(
                        runner, [Job(picture, file)], 1, other_python, lambda _t: None
                    )
                    # a PC with no browser for it is no fault of the version's: said, and not
                    # held against it
                    done.unmeasured = not (
                        drawn.passed or drawn.failed or drawn.once or drawn.unended
                    )
                    done.passed += drawn.passed
                    done.collected |= drawn.collected
                    done.answered |= drawn.answered
                    for kind in ("failed", "once", "died", "unended"):
                        mine = getattr(done, kind)
                        mine += [name for name in getattr(drawn, kind) if name not in mine]
            except BaseException:
                runner.stop()
                raise
        minutes = (time.monotonic() - began) / 60
        for kind in ("failed", "once", "pythons", "died", "unended"):
            setattr(done, kind, [scrub.test(name) for name in getattr(done, kind)])
        short = scrub(short_result(scrub.within(version), whole, python, done, minutes))
        (into / "short-result.txt").write_text(short + "\n", encoding="utf-8")
        rule = "-" * 64
        say(f"\n{rule}\n{short}\n{rule}\n")
        say(
            "The lines between the rules may be sent on: no folder and no name of this PC's is in "
            f"them.\nThe whole log is in {OUT_NAME}\\{into.name}. It has this PC's folders in it: "
            "keep it here, and do not send it."
        )
        return 0 if done.word.startswith("GREEN") else 1


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="windows_tests.py", description="The Windows tests on any version of FreeSail."
    )
    p.add_argument("version", nargs="?", default="", help="a branch or a commit; none: this folder")
    p.add_argument("--whole", action="store_true", help="the whole suite, which takes longer still")
    p.add_argument("--at-once", type=int, metavar="N", help="how many test files at a time")
    asked = p.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")

    scrub = Scrubber([ROOT], Path.home(), _user())

    def say(words: str) -> None:
        print(scrub(words), flush=True)

    try:
        return run_version(asked.version, asked.whole, say, number=asked.at_once)
    except Refused as why:
        say(str(why))
        return 2
    except KeyboardInterrupt:
        say("Stopped, at your word.")
        return 130
    except Exception as wrong:  # a fault of this tool's own: its traceback has the PC's folders
        at = [f.lineno for f in traceback.extract_tb(wrong.__traceback__) if f.filename == __file__]
        name = f"tool-fault-{time.strftime('%Y-%m-%d-%H%M%S')}.txt"
        kept = (
            f" All of it is in {OUT_NAME}\\{name}, which has this PC's folders in it: keep it here."
        )
        try:
            (ROOT / OUT_NAME).mkdir(exist_ok=True)
            (ROOT / OUT_NAME / name).write_text(traceback.format_exc(), encoding="utf-8")
        except OSError:
            kept = ""
        say(
            f"This tool itself went wrong ({type(wrong).__name__}, line {at[-1]}), and there "
            f"is no result. This line may be sent on.{kept}"
        )
        return 3


if __name__ == "__main__":
    sys.exit(main())
