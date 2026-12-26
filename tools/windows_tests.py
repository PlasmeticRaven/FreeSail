"""The Windows tests on any version of the game, by one command, on a person's own PC.

    py tools\\windows_tests.py                     this folder as it stands
    py tools\\windows_tests.py BRANCH-OR-COMMIT    another version, in a copy of its own
    add --whole for the whole suite in place of the fast tests

**What is run is GitHub's own line.** The options are read out of the workflow files of the
version under test (`fast-tier.yml`; `whole-suite.yml` with `--whole`), worked as a Windows
runner works them, and stand nowhere here: an option changed there is changed here. Three
things differ, and no more: every shard is run in one go, the number of workers (the PC's
cores less two, so that a game beside it is not starved), and where the results are written.
A line that this file cannot read is refused in words, and never guessed at. GitHub's pace
tests, which are informative there, are left out.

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
import contextlib
import importlib.metadata
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import time
import tomllib
import urllib.parse
import xml.etree.ElementTree as ET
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
    """One pytest line of GitHub's: its options as written there, and its environment."""

    options: list[str]
    env: dict[str, str]

    def command(self, junit: Path, workers: int) -> list[str]:
        """The line as it is run here: this Python, these workers, this junit file."""
        out = list(self.options)
        if "-n" in out:
            out[out.index("-n") + 1] = str(workers)
        out[out.index("--junitxml") + 1] = str(junit)
        return [sys.executable, "-m", "pytest", *out]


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
            line = Line(words[3:], env)
            if line.options.count("--junitxml") != 1:
                raise Refused(f"GitHub's line in {name} names no one result file.")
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


def find_version(asked: str, root: Path = ROOT) -> tuple[str, str]:
    """(the commit, what is to be said of it) of a branch, a tag or a commit: GitHub's as it is
    now where GitHub has the name, else this PC's. The PC's own branches are not moved."""
    name = asked.strip().removeprefix("origin/")
    if not name or name.startswith("-") or re.search(r"[\s~^:?*\[\\]|\.\.", name):
        raise Refused(f"'{asked}' is not the name of a branch or a commit.")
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


def _remove(folder: Path) -> bool:
    """The folder gone, a file that is read-only too (git's own are, on Windows), with a few
    tries for one that a program just ended has not let go."""

    def writable(remove: Callable[..., Any], path: str, _why: Any) -> None:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD | stat.S_IEXEC)
        remove(path)

    how: dict[str, Any] = {"onexc" if sys.version_info >= (3, 12) else "onerror": writable}
    for wait in (0, 1, 2, 4):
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
class Result:
    passed: int = 0
    skipped: int = 0
    expected: int = 0  # known failures, marked so in the tests
    failed: list[str] = field(default_factory=list)
    finished: bool = True

    @property
    def green(self) -> bool:
        return self.finished and not self.failed and self.passed > 0


def _name(case: ET.Element, tree: Path) -> str:
    """A test as pytest names it, `tests/test_x.py::test_y`, out of a junit case."""
    name = re.sub(r"@[^\]]*$", "", case.get("name") or "")
    where = (case.get("classname") or "").split("@")[0]
    if not where:  # a file that could not be read at all: its dotted name stands alone
        where, name = name, "(the whole file: it could not be loaded)"
    dotted = where.split(".")
    for n in range(len(dotted), 0, -1):
        if (tree.joinpath(*dotted[:n]).with_suffix(".py")).is_file():
            return "::".join(["/".join(dotted[:n]) + ".py", *dotted[n:], name])
    return "::".join([".".join(dotted), name]).strip(":")


def read_result(junit: Path, code: int, tree: Path) -> Result:
    """What a run did, by its result file and pytest's own last word: 0 all passed, 1 some
    failed, 5 none run; any other is a run that did not come to its end."""
    out = Result(finished=code in (0, 1, 5))
    try:
        cases = list(ET.parse(junit).getroot().iter("testcase"))
    except (OSError, ET.ParseError):
        out.finished = False
        return out
    for case in cases:
        skipped = case.find("skipped")
        if case.find("failure") is not None or case.find("error") is not None:
            name = _name(case, tree)
            if name not in out.failed:
                out.failed.append(name)
        elif skipped is None:
            out.passed += 1
        elif skipped.get("type") == "pytest.xfail":
            out.expected += 1
        else:
            out.skipped += 1
    if code == 1 and not out.failed:
        out.finished = False  # red for a reason that is no test's: the log has it
    return out


class Scrubber:
    """The PC's folders and its user's name taken out of a text that may be sent on: the
    checkout's and the copy's paths are made relative, the home folder is `~`, and so is any
    other user's folder and the name wherever it stands as a word."""

    def __init__(self, trees: Sequence[Path], home: Path, user: str = ""):
        self.rules: list[tuple[re.Pattern[str], str]] = []
        for tree in trees:
            self._folder(str(tree), "")
        self._folder(str(home), "~")
        # any person's folder, however the drive is written, and short names (`NAME~1`)
        self.rules.append(
            (
                re.compile(
                    r"""(?:[A-Za-z]:|/mnt/\w|/\w)?[\\/]+(?:Users|home)[\\/]+[^\\/:*?"'<>|\r\n]+""",
                    re.I,
                ),
                "~",
            )
        )
        self.rules.append((re.compile(r"pytest-of-[^\\/\s\"']+", re.I), "pytest-of-~"))
        for name in {home.name, user} - {""}:
            for form in {name, urllib.parse.quote(name)}:
                self.rules.append((re.compile(rf"(?<!\w){re.escape(form)}(?!\w)", re.I), "~"))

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


def short_result(
    version: str, whole: bool, tests: Result, picture: Result | None, minutes: float
) -> str:
    """The few lines for the person, and for whoever they send them to."""
    failed = tests.failed + [
        f for f in (picture.failed if picture else []) if f not in tests.failed
    ]
    unfinished = not tests.finished or bool(picture and not picture.finished)
    unmeasured = (
        picture is not None and picture.finished and not picture.passed + len(picture.failed)
    )
    # a PC with no browser for it is no fault of the version's: said, and not held against it
    green = tests.green and (picture is None or picture.green or unmeasured)
    more = [f"{tests.skipped} not run on this PC"] if tests.skipped else []
    more += [f"{tests.expected} known and expected to fail"] if tests.expected else []
    lines = [
        "FREESAIL WINDOWS TESTS: " + ("GREEN" if green else "RED"),
        f"Version: {version}",
        f"Tests: {'the whole suite' if whole else 'the fast tests'}, in {minutes:.0f} minutes",
        f"Passed: {tests.passed + (picture.passed if picture else 0)}"
        + (f" ({', '.join(more)})" if more else ""),
        f"Failed: {len(failed)}",
        *(f"  {name}" for name in failed),
    ]
    if unfinished:
        lines.append("The run did not come to its end, so some tests may not have been run.")
    elif not green and not failed:
        lines.append("No test passed: nothing was run.")
    if unmeasured:
        lines.append("The picture's speed was not measured: the tests found no browser for it.")
    return "\n".join(lines)


def _run(
    command: list[str], tree: Path, env: dict[str, str], log: Any, say: Callable[[str], None]
) -> int:
    """One line of GitHub's run in the tree, all it says written to the log, and how far it has
    come said at each tenth."""
    log.write("\n> " + " ".join(command) + "\n")
    tenth = 0
    with subprocess.Popen(
        command,
        cwd=tree,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    ) as going:
        try:
            for text in going.stdout or ():
                log.write(text)
                log.flush()
                done = re.search(r"\[\s*(\d+)%\]\s*$", text)
                if done and int(done[1]) // 10 > tenth:
                    tenth = int(done[1]) // 10
                    say(f"  {tenth * 10}% done, {time.strftime('%H:%M')}")
        except BaseException:
            _end(going)
            raise
        return going.wait()


def _end(going: subprocess.Popen[str]) -> None:
    """The run stopped, with its workers: the programs this tool started, and no other."""
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(going.pid)], capture_output=True)
    else:
        going.terminate()
    with contextlib.suppress(subprocess.TimeoutExpired):
        going.wait(20)
    going.kill()


def workers(cores: int | None) -> int:
    return max(1, (cores or 1) - SPARE_CORES)


def run_version(asked: str, whole: bool, say: Callable[[str], None], root: Path = ROOT) -> int:
    """The whole of it: 0 for green, 1 for red."""
    out = root / OUT_NAME
    with one_at_a_time(out), own_folder(root, say) as own:
        tree = root
        version = this_version(root)
        if asked:
            sha, how = find_version(asked, root)
            version, tree = f"{sha[:10]} ({how})", own / "copy"
            say("Making a copy of that version...")
            made = git("worktree", "add", "--force", "--detach", str(tree), sha, root=root)
            if made.returncode:
                raise Refused("The copy of that version could not be made. Is the disk full?")
        tests, picture = github_lines(tree, whole)
        if needs := missing(tree, _installed):
            raise Refused(_wants(needs))
        env = reads_its_own_game(tree, environment(tree, own / "tmp", tests))
        n = workers(os.cpu_count())
        into = out / time.strftime("%Y-%m-%d-%H%M%S")
        into.mkdir()
        user = os.environ.get("USERNAME") or os.environ.get("USER") or ""
        scrub = Scrubber([tree, own, root], Path.home(), user)
        say(scrub(f"Testing {version}."))
        say(
            f"{'The whole suite takes many hours' if whole else 'The fast tests take hours'} on a "
            f"small machine, less on a big one; {n} are run at a time here. Ctrl+C stops it."
        )
        began, timed = time.monotonic(), None
        with open(into / "whole-log.txt", "w", encoding="utf-8") as log:
            log.write(f"{version}\nPython {sys.version}\n")
            junit = into / "tests.xml"
            code = _run(tests.command(junit, n), tree, env, log, say)
            done = read_result(junit, code, tree)
            if picture is not None:
                say("  The picture's speed, alone...")
                junit = into / "picture.xml"
                alone = {**env, **picture.env}
                code = _run(picture.command(junit, n), tree, alone, log, say)
                timed = read_result(junit, code, tree)
        minutes = (time.monotonic() - began) / 60
        short = scrub(short_result(version, whole, done, timed, minutes))
        (into / "short-result.txt").write_text(short + "\n", encoding="utf-8")
        rule = "-" * 64
        say(f"\n{rule}\n{short}\n{rule}\n")
        say(
            "The lines between the rules may be sent on: no folder and no name of this PC's is in "
            f"them.\nThe whole log is in {OUT_NAME}\\{into.name}. It has this PC's folders in it: "
            "keep it here, and do not send it."
        )
        return 0 if "TESTS: GREEN" in short.splitlines()[0] else 1


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="windows_tests.py", description="The Windows tests on any version of FreeSail."
    )
    p.add_argument("version", nargs="?", default="", help="a branch or a commit; none: this folder")
    p.add_argument("--whole", action="store_true", help="the whole suite, which takes longer still")
    asked = p.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")

    def say(words: str) -> None:
        print(words, flush=True)

    try:
        return run_version(asked.version, asked.whole, say)
    except Refused as why:
        say(str(why))
        return 2
    except KeyboardInterrupt:
        say("Stopped, at your word. Nothing is left running.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
