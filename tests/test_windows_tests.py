"""The owner's one command for the Windows tests on any version (`tools/windows_tests.py`; the
owner, 2026-12-26): what it runs is GitHub's own line, what it says to send has no folder and no
name of the PC's in it, and a version that does not exist is refused in words. Tried here on
Linux, on a small checkout made for it: the command itself is for Windows, and is tried there by
hand."""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "windows_tests.py"


def _tool():
    spec = importlib.util.spec_from_file_location("windows_tests_tool", TOOL)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # (its dataclasses look themselves up)
    spec.loader.exec_module(module)
    return module


W = _tool()

# -- GitHub's line ------------------------------------------------------------------------


@pytest.mark.parametrize(
    "whole, wanted",
    [
        (False, ["-rfEs", "--timeout", "3600", "--timeout-method", "thread"]),
        (
            True,
            ["--slow", "-m", "not pace", "-rfEs", "-p", "no:cacheprovider", "--durations=40"]
            + ["--durations-min=20", "--timeout", "3600", "--timeout-method", "thread"],
        ),
    ],
)
def test_the_line_is_githubs_windows_shards(whole, wanted):
    """Option for option, as the workflow stands today, but for those that spread one run's tests
    over workers: here each file has a process of its own (the lead, 2026-12-26)."""
    tests, picture = W.github_lines(ROOT, whole)
    theirs = [*tests.options]
    for spread in ("-n auto", "--dist loadgroup", "--max-worker-restart 0"):
        name, value = spread.split()
        at = theirs.index(name)
        assert theirs[at + 1] == value
        del theirs[at : at + 2]
    assert theirs == [*wanted, "--junitxml", "junit-shard-0.xml"]
    head = [sys.executable, "-m", "pytest", "-p", W.JOURNAL_NAME]
    cache = [] if whole else ["-p", "no:cacheprovider"]
    assert tests.command("tests/test_x.py") == [*head, *wanted, *cache, "tests/test_x.py"]
    assert tests.env == {"PYTHONUTF8": "1"} and tests.shards
    assert (
        picture.command("tests/test_picture_gl.py")[5:]
        == (
            "--slow -m pace -rfEs -p no:cacheprovider --timeout 600 tests/test_picture_gl.py"
        ).split()
    )
    assert not any(w.startswith("tests/") for w in picture.command())
    assert W.github_python(ROOT) == "3.11"


def test_every_test_file_is_run_and_a_dear_one_in_parts():
    line = W.github_lines(ROOT, False)[0]
    jobs = W.jobs_of(ROOT, line)
    files = {p.relative_to(ROOT).as_posix() for p in (ROOT / "tests").rglob("*.py")}
    assert {j.what for j in jobs} == {
        f for f in files if f.split("/")[-1].startswith("test_") or f.endswith("_test.py")
    }
    truths = [j for j in jobs if j.what == "tests/test_known_truths.py"]
    assert len(truths) > 2 and jobs[0] is truths[0]  # the dearest first
    assert [(j.part, j.parts) for j in truths] == [(n, len(truths)) for n in range(len(truths))]
    line.shards = False  # a version from before the shards
    assert all(j.parts == 1 for j in W.jobs_of(ROOT, line))


def test_a_files_parts_are_the_whole_of_it(tmp_path):
    """Dealt by the game's own `tests/conftest.py`, as GitHub's shards are."""
    (tmp_path / "tmp").mkdir()
    line = W.github_lines(ROOT, False)[0]
    line.options += ["--collect-only"]
    env = W.environment(ROOT, tmp_path, line)
    with open(tmp_path / "log", "w+", encoding="utf-8") as log:
        runner = W.Runner(ROOT, tmp_path, env, log)
        for parts in (1, 3):
            for part in range(parts):
                assert not runner.run(W.Job(line, "tests/test_workflows.py", part, parts)).died
        log.seek(0)
        whole, *dealt = log.read().split("\n> ")[1:]
    ids = [{row for row in text.splitlines() if "::" in row} for text in (whole, *dealt)]
    assert len(ids[0]) > 10 and all(ids[1:]) and set.union(*ids[1:]) == ids[0]
    assert sum(map(len, ids[1:])) == len(ids[0])


def _workflows(tmp_path: Path, name: str, old: str, new: str) -> Path:
    folder = tmp_path / ".github" / "workflows"
    shutil.copytree(ROOT / ".github" / "workflows", folder)
    text = (folder / name).read_text(encoding="utf-8")
    assert old in text
    (folder / name).write_text(text.replace(old, new), encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize("name, whole", [("fast-tier.yml", False), ("whole-suite.yml", True)])
def test_an_option_changed_in_the_workflow_is_changed_here(tmp_path, name, whole):
    tree = _workflows(tmp_path, name, "-n auto --dist loadgroup", "-n auto --dist load --planted 7")
    options = W.github_lines(tree, whole)[0].command("tests/test_x.py")
    assert options[5:7] == ["--planted", "7"] and "--dist" not in options


@pytest.mark.parametrize(
    "old, new, said",
    [
        ("runner.os == 'Windows'", "contains(runner.os, 'Win')", "cannot read"),
        ("python -m pytest -n auto", "python -m tox", "not found"),
        ("jobs:", "works:", "too old, or too new"),
    ],
)
def test_a_line_it_cannot_read_is_refused_and_not_guessed_at(tmp_path, old, new, said):
    with pytest.raises(W.Refused, match=said):
        W.github_lines(_workflows(tmp_path, "fast-tier.yml", old, new), False)


@pytest.mark.parametrize(
    "cores, wanted",
    [(None, 1), (1, 1), (2, 1), (4, 2), (5, 3), (6, 4), (8, 4), (10, 5), (16, 8), (32, 16)],
)
def test_half_the_cores_four_at_the_least_and_two_always_left_free(cores, wanted):
    assert W.at_once(cores) == wanted


def test_the_number_at_once_may_be_asked_for_within_the_cores(checkout, monkeypatch, capsys):
    assert [W.at_once(32, n) for n in (1, 4, 30)] == [1, 4, 30] and W.at_once(1, 1) == 1
    # (the made-up checkout throughout: a number let by would start this one's whole suite)
    monkeypatch.setattr(W, "ROOT", checkout)
    monkeypatch.setattr(W.run_version, "__defaults__", (checkout, None))
    for n in ("0", "-1", "31"):
        monkeypatch.setattr(W.os, "cpu_count", lambda: 32)
        assert W.main(["--at-once", n]) == 2
        assert "from 1 to 30 on this PC: it has 32 cores, and 2 are left" in capsys.readouterr().out
    # as typed, it is the number that is run, and it is said
    seen, all_of = [], W.Runner.all
    monkeypatch.setattr(
        W.Runner,
        "all",
        lambda self, jobs, many, say: seen.append(many) or all_of(self, jobs, many, say),
    )
    assert W.main(["--at-once", "3"]) == 0
    assert seen[0] == 3 and "3 test files are run at a time, on 32 cores" in capsys.readouterr().out


# -- what may be sent on ------------------------------------------------------------------

HOME = r"C:\Users\Planted Name"
TREE = HOME + r"\games\FreeSail"


@pytest.mark.parametrize(
    "text, clean",
    [
        (TREE + r"\tests\test_x.py", r"tests\test_x.py"),
        (TREE.replace("\\", "/") + "/tests/test_x.py", "tests/test_x.py"),
        (TREE.replace("\\", "\\\\") + r"\\tests", "tests"),
        (TREE.lower() + r"\tests", "tests"),
        (HOME + r"\AppData\Local\Temp\x", r"~\AppData\Local\Temp\x"),
        ("/c/Users/Planted Name/x", "~/x"),
        (r"D:\Users\Somebody Else\x", r"~\x"),
        (r"C:\Users\PLANTE~1\AppData", r"~\AppData"),
        ("test_y[pytest-of-planted name/a]", None),
        ("test_y[Planted Name]", "test_y[~]"),
        ("file:///C:/Users/Planted%20Name/x", None),
        ("branch planted name/work", "branch ~/work"),
        ("tests/test_planted.py::test_y", "tests/test_planted.py::test_y"),
    ],
)
def test_the_homes_name_is_in_nothing_that_may_be_sent(text, clean):
    from pathlib import PureWindowsPath as P

    said = W.Scrubber([P(TREE)], P(HOME), "Planted Name")(text)
    assert "planted name" not in said.lower() and "planted%20name" not in said.lower()
    assert "plante~1" not in said.lower() and "somebody" not in said.lower()
    if clean is not None:
        assert said == clean


# -- a run, from its beginning to its end -------------------------------------------------


@pytest.mark.parametrize(
    "text, clean",
    [
        ("tests/t.py::test_y[a_mark_b]", "tests/t.py::test_y[a_~_b]"),
        ("tests/t.py::test_y[mark2-xMarkx]", "tests/t.py::test_y[~2-x~x]"),
        # the repository's own words are not the PC's
        ("tests/test_mark.py::test_a_mark_is_seen", "tests/test_mark.py::test_a_mark_is_seen"),
    ],
)
def test_the_name_inside_a_longer_word_of_what_a_test_was_given(text, clean):
    from pathlib import PureWindowsPath as P

    scrub = W.Scrubber([], P(r"C:\Users\Mark"), "mark")
    assert scrub.test(text) == clean and scrub(scrub.test(text)) == clean
    assert scrub.within("work_marks") == "work_~s"


@pytest.mark.parametrize(
    "text", [r"a[Jos\xe9]", r"C:\\Users\\Jos\\xe9\\x", "a José b", "Jose\u0301", "Jos%C3%A9"]
)
def test_a_name_with_an_accent_however_it_is_written(text):
    from pathlib import PureWindowsPath as P

    scrub = W.Scrubber([], P(r"C:\Users\José"), "")
    assert "jos" not in scrub(scrub.test(text)).lower()  # (as the short result is made)


def test_a_home_that_is_in_no_users_folder():
    from pathlib import PureWindowsPath as P

    said = W.Scrubber([], P(r"D:\Planted Name"), "")(r"D:\Planted Name\x")
    assert said == r"~\x"


def _git(where: Path, *words: str) -> str:
    who = ["-c", "user.name=nobody", "-c", "user.email=nobody@example.invalid"]
    done = subprocess.run(["git", "-C", str(where), *who, *words], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


# a file whose tests are what the owner's PC makes of them: each says in its own folder how many
# times it has been run, and one named by SHAKY_TOO does the same thing the second time
SHAKY = """
import os, sys, time
from pathlib import Path
import pytest

def times(name):
    with open(f"runs-{name}", "a") as f:
        f.write("x")
    return len(Path(f"runs-{name}").read_text())

def bad(name):
    return times(name) == 1 or name in Path("too").read_text().split()

"""
DIES = """
def test_1_before(): assert times("before") == 1
def test_2_once(): assert not bad("once")
def test_3_dies():
    if bad("dies"): os._exit(99)
def test_4_after(): assert times("after") == 1
def test_5_python(): assert sys.version_info[0] == 2, Path("words").read_text()
"""
SLOW = """
@pytest.mark.timeout(1)
def test_6_slow():
    if bad("slow"): time.sleep(60)
def test_7_last(): assert times("last") == 1
"""


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    """A small game of its own, in a folder under a planted home, with a GitHub beside it that
    has one branch more: `broken`, whose tests fail."""
    home = tmp_path / "home" / "planted-name"
    root = home / "FreeSail"
    (root / "tests").mkdir(parents=True)
    (root / "freesail").mkdir()
    (root / "freesail" / "__init__.py").write_text("")
    shutil.copytree(ROOT / ".github" / "workflows", root / ".github" / "workflows")
    shutil.copy(ROOT / ".gitignore", root / ".gitignore")
    (root / "pyproject.toml").write_text(
        '[project]\nname = "freesail"\nversion = "0"\ndependencies = ["pyyaml>=6.0"]\n'
        '[project.optional-dependencies]\ndev = ["freesail[agents]"]\n'
    )
    (root / "tests" / "conftest.py").write_text(
        "def pytest_addoption(parser):\n    parser.addoption('--slow', action='store_true')\n"
        "def pytest_configure(config):\n    config.addinivalue_line('markers', 'pace: x')\n"
    )
    (root / "tests" / "test_a.py").write_text(
        "import os, tempfile, freesail, pytest\n"
        "def test_good():\n"
        "    assert os.getcwd() in freesail.__file__\n"
        "    assert 'FREESAIL_SHARD' not in os.environ and 'A_MADE_UP_API_KEY' not in os.environ\n"
        "    assert 'FreeSail-windows-tests' in tempfile.gettempdir()\n"
        "@pytest.mark.skip\ndef test_left(): pass\n"
    )
    (root / "tests" / "test_picture_gl.py").write_text(
        "import pytest\n@pytest.mark.pace\ndef test_budget(): pytest.skip('no browser')\n"
    )
    _git(tmp_path, "init", "-q", "-b", "main", str(root))
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "one")
    theirs = tmp_path / "theirs.git"
    _git(tmp_path, "clone", "-q", "--bare", str(root), str(theirs))
    _git(root, "remote", "add", "origin", str(theirs))
    work = tmp_path / "work"
    _git(tmp_path, "clone", "-q", str(theirs), str(work))
    _git(work, "checkout", "-q", "-b", "broken")
    (work / "tests" / "test_b.py").write_text(
        # (each alone: pytest gives a long one a number for its name, and then neither is in it)
        f"import pytest\n@pytest.mark.parametrize('at', [{str(home)!r}, 'xplanted-name_2'])\n"
        "def test_bad(at): assert not at, __file__\n"
    )
    _git(work, "add", "-A")
    _git(work, "commit", "-q", "-m", "two")
    _git(work, "push", "-q", "origin", "broken")
    _git(work, "checkout", "-q", "-b", "shaky", "main")
    (work / "tests" / "test_c.py").write_text(SHAKY + DIES)
    (work / "tests" / "test_e.py").write_text(SHAKY + SLOW)
    _git(work, "add", "-A")
    _git(work, "commit", "-q", "-m", "three")
    _git(work, "push", "-q", "origin", "shaky")
    monkeypatch.setattr(W.Path, "home", staticmethod(lambda: home))
    monkeypatch.setenv("USERNAME", "planted-name")
    monkeypatch.setenv("FREESAIL_SHARD", "0/3")
    monkeypatch.setenv("A_MADE_UP_API_KEY", "x")
    monkeypatch.setattr(W.os, "cpu_count", lambda: 3)
    return root


def _short(root: Path) -> str:
    (short,) = (root / "windows-tests").glob("*/short-result.txt")
    return short.read_text(encoding="utf-8")


def _nothing_left(root: Path) -> None:
    assert [p.name for p in root.parent.iterdir()] == [root.name]
    assert len(_git(root, "worktree", "list").splitlines()) == 1
    assert _git(root, "status", "--porcelain") == ""  # the results are in an ignored folder


def test_this_folder_as_it_stands(checkout):
    said: list[str] = []
    assert W.run_version("", False, said.append, checkout) == 0
    short = _short(checkout)
    assert short.startswith("FREESAIL WINDOWS TESTS: GREEN\n") and short in "\n".join(said) + "\n"
    assert "(main), this folder as it stands\n" in short and "NOT COMMITTED" not in short
    assert "Passed: 1 (2 not run on this PC)\nFailed: 0\n" in short
    python = ".".join(map(str, sys.version_info[:3]))
    assert f"\nPython: {python}" in short and f"\nPython: {python}" in said[0]
    assert "The picture's speed was not measured" in short
    assert "keep it here, and do not send it" in said[-1]
    _nothing_left(checkout)


def test_another_version_in_a_copy_of_its_own(checkout):
    before = _git(checkout, "for-each-ref")
    said: list[str] = []
    assert W.run_version("broken", False, said.append, checkout) == 1
    short = _short(checkout)
    assert (
        short.startswith("FREESAIL WINDOWS TESTS: RED\n") and "(broken, as GitHub has it)" in short
    )
    assert "Passed: 1 " in short and "\nFailed: 2\n  tests/test_b.py::test_bad[" in short
    assert "  tests/test_b.py::test_bad[x~_2]\n" in short
    # the failed test bears the home folder in its very name, and the log has it: the lines do not
    (log,) = (checkout / "windows-tests").glob("*/whole-log.txt")
    assert "planted-name" in log.read_text(encoding="utf-8")
    assert "planted-name" not in short and "planted-name" not in "\n".join(said)
    assert str(checkout.parent.parent) not in "\n".join(said)
    # the checkout, its branches and what it knows of GitHub's are as they were
    assert not (checkout / ".git" / "FETCH_HEAD").exists()
    assert _git(checkout, "for-each-ref") == before and not (checkout / "tests/test_b.py").exists()
    _nothing_left(checkout)


@pytest.mark.parametrize(
    "asked, said",
    [
        ("no-such-branch", "There is no version 'no-such-branch', on GitHub or on this PC"),
        ("abc1234", "give all forty"),
        ("0" * 40, "There is no version"),
        ("--upload-pack=x", "is not the name of a branch"),
        ("a b", "is not the name of a branch"),
        ("a..b", "is not the name of a branch"),
    ],
)
def test_a_version_that_does_not_exist_is_refused_in_words(checkout, asked, said):
    with pytest.raises(W.Refused, match=said):
        W.run_version(asked, False, lambda _t: None, checkout)
    _nothing_left(checkout)


def test_a_commit_by_its_number_and_a_branch_github_has_not(checkout):
    theirs = _git(checkout, "ls-remote", "origin", "refs/heads/broken").split()[0]
    assert W.find_version(theirs, checkout) == (theirs, "by its number")
    head = _git(checkout, "rev-parse", "HEAD")
    assert W.find_version(head[:8], checkout) == (head, "by its number")
    _git(checkout, "branch", "mine")
    assert "GitHub has none of that name" in W.find_version("mine", checkout)[1]
    _git(checkout, "remote", "set-url", "origin", str(checkout / "nowhere"))
    assert "GitHub was not reached" in W.find_version("mine", checkout)[1]
    with pytest.raises(W.Refused, match="Is the PC on the internet"):
        W.find_version("broken", checkout)


def test_a_branch_with_the_persons_name_in_it_is_said_without(checkout):
    _git(checkout, "branch", "xplanted-name2")
    hook = checkout / ".git" / "hooks" / "post-checkout"
    hook.parent.mkdir(exist_ok=True)
    hooked = checkout / "windows-tests" / "hooked"
    hook.write_text(f"#!/bin/sh\necho x > '{hooked.as_posix()}'\n")
    hook.chmod(0o755)
    said: list[str] = []
    W.run_version("xplanted-name2", False, said.append, checkout)
    assert "(x~2, as this PC has it" in said[1] and "planted" not in "\n".join(said)
    assert not hooked.exists()  # the person's own hook is not run
    _nothing_left(checkout)


def test_ctrl_c_ends_the_test_processes_and_clears_the_folder(checkout, monkeypatch):
    (checkout / "tests" / "test_s.py").write_text(
        "import time\nfrom pathlib import Path\n"
        "def test_s():\n    Path('windows-tests/begun').write_text('x')\n    time.sleep(300)\n"
    )
    wait = W.concurrent.futures.wait

    def at_the_prompt(*a, **k):
        if (checkout / "windows-tests" / "begun").exists():
            raise KeyboardInterrupt
        return wait(*a, **k)

    monkeypatch.setattr(W.concurrent.futures, "wait", at_the_prompt)
    began = W.time.monotonic()
    with pytest.raises(KeyboardInterrupt):
        W.run_version("", False, lambda _t: None, checkout)
    assert W.time.monotonic() - began < 120  # (it waits for its processes: they were ended)
    assert [p.name for p in checkout.parent.iterdir()] == [checkout.name]


def test_on_windows_a_process_is_ended_with_all_it_started(monkeypatch):
    asked = []

    class Going:
        pid = 77

        def kill(self):
            asked.append("kill")

    monkeypatch.setattr(W.subprocess, "run", lambda words, **k: asked.append(words))
    with monkeypatch.context() as m:
        m.setattr(W.sys, "platform", "win32")
        W._end(Going())
    assert asked == [["taskkill", "/T", "/F", "/PID", "77"], "kill"]


def test_a_fault_of_the_tools_own_is_one_line_with_no_folder_in_it(checkout, monkeypatch, capsys):
    """A bare traceback has the home folder in it, and is just what a person would send."""
    (checkout / "pyproject.toml").write_text("this is [no toml")
    monkeypatch.setattr(W, "ROOT", checkout)
    monkeypatch.setattr(W.run_version, "__defaults__", (checkout, None))
    assert W.main([]) == 3
    said = capsys.readouterr()
    assert "TOMLDecodeError, line" in said.out and "may be sent on" in said.out
    assert "Traceback" not in said.out + said.err and "planted" not in said.out + said.err
    (kept,) = (checkout / "windows-tests").glob("tool-fault-*.txt")
    assert "Traceback" in kept.read_text(encoding="utf-8")


def test_a_folder_it_did_not_make_is_left_and_one_it_left_is_cleared(checkout):
    beside = checkout.parent / "FreeSail-windows-tests"
    beside.mkdir()
    (beside / "mine.txt").write_text("a person's own")
    with pytest.raises(W.Refused, match="did not make"):
        W.run_version("", False, lambda _t: None, checkout)
    assert (beside / "mine.txt").read_text() == "a person's own"
    # left by a run that was cut off, with a copy that git has a note of
    (beside / "mine.txt").unlink()
    (beside / W.MARK).write_text("x")
    _git(checkout, "worktree", "add", "-q", "--detach", str(beside / "copy"))
    assert W.run_version("broken", False, lambda _t: None, checkout) == 1
    _nothing_left(checkout)


def test_one_run_at_a_time(checkout):
    with W.one_at_a_time(checkout / "windows-tests"):
        with pytest.raises(W.Refused, match="one run at a time"):
            W.run_version("", False, lambda _t: None, checkout)
        # but a name that is none is refused as itself: the last test here starts the tool in the
        # folder that is being tested, and was told this in its place (its reader, 2026-12-26)
        with pytest.raises(W.Refused, match="is not the name of a branch"):
            W.run_version("a b", False, lambda _t: None, checkout)
    assert W.run_version("", False, lambda _t: None, checkout) == 0


def test_a_python_without_what_the_tests_want_is_told_the_line_and_nothing_is_installed(checkout):
    text = (checkout / "pyproject.toml").read_text()
    (checkout / "pyproject.toml").write_text(
        text.replace('"freesail[agents]"', '"pytest==0.1", "no-such-package-here>=2"')
    )
    with pytest.raises(W.Refused) as why:
        W.run_version("", False, lambda _t: None, checkout)
    assert '-m pip install "pytest==0.1" "no-such-package-here>=2"' in str(why.value)
    assert "installs nothing" in str(why.value) and W.missing(ROOT, lambda n: "1") != []


def _shaky(checkout, monkeypatch, too: str = "", words: str = "counts of Python 2's own") -> str:
    """The shaky version tried: the short result."""
    monkeypatch.setitem(W.PYTHONS_OWN, "tests/test_c.py::test_5_python", "counts of Python 2's own")
    monkeypatch.setattr(W, "github_python", lambda _tree: "2.7")
    made = W.jobs_of

    def jobs_of(tree, line):
        (tree / "too").write_text(too)
        (tree / "words").write_text(words)
        return made(tree, line)

    monkeypatch.setattr(W, "jobs_of", jobs_of)
    W.run_version("shaky", False, lambda _t: None, checkout)
    _nothing_left(checkout)
    return _short(checkout)


def test_a_process_that_died_is_told_apart_from_a_test_that_failed(checkout, monkeypatch):
    """The owner's PC loses test processes, whatever they run (the lead, 2026-12-26): what one had
    not ended is run once more, what failed is run once more alone, and each is said by name. The
    tests it had ended are not run again: `before` and the rest say so themselves."""
    short = _shaky(checkout, monkeypatch)
    assert short.startswith("FREESAIL WINDOWS TESTS: GREEN WITH NOTES\n")
    assert "where GitHub's is 2.7\n  The game is made for Python 2.7. Test processes " in short
    # test_good, before, dies (the second time), after, last
    assert "Passed: 5 (2 not run on this PC)\nFailed: 0\n" in short
    assert (
        "Failed once, and passed when run again alone: 2\n"
        "  tests/test_c.py::test_2_once\n  tests/test_e.py::test_6_slow\n"
        "Fails on this PC's Python only, by the test's own words: 1\n"
        "  tests/test_c.py::test_5_python\n"
        "The test process died, and what was left passed when run again (the machine's): 1\n"
        "  tests/test_c.py, in test_3_dies\n"
    ) in short


@pytest.mark.parametrize(
    "too, said",
    [
        ("once", "Failed: 1\n  tests/test_c.py::test_2_once\n"),
        ("slow", "Failed: 1\n  tests/test_e.py::test_6_slow\n"),
    ],
)
def test_what_fails_twice_is_red(checkout, monkeypatch, too, said):
    short = _shaky(checkout, monkeypatch, too)
    assert short.startswith("FREESAIL WINDOWS TESTS: RED\n") and said in short


def test_a_process_that_dies_twice_leaves_the_run_not_finished_and_the_count_said(
    checkout, monkeypatch
):
    """Neither green nor red (the lead, 2026-12-26): the test it died in is not called a failed
    one, and what was never run is counted, so that no short result hides it."""
    short = _shaky(checkout, monkeypatch, "dies")
    assert short.startswith("FREESAIL WINDOWS TESTS: NOT FINISHED\n")
    # it died in the third of five, and the last two were never come to
    assert "\nCollected: 10, answered for: 7. 3 tests were never run\n" in short
    assert (
        "Failed: 0\n" in short and "were never run: 1\n  tests/test_c.py, in test_3_dies\n" in short
    )


def test_what_fails_twice_beside_a_process_that_dies_twice(checkout, monkeypatch):
    short = _shaky(checkout, monkeypatch, "dies once")
    assert short.startswith("FREESAIL WINDOWS TESTS: RED, AND NOT FINISHED\n")


def test_a_test_known_to_want_githubs_python_is_red_for_any_other_reason(checkout, monkeypatch):
    short = _shaky(checkout, monkeypatch, words="the work is more than it was")
    assert "TESTS: RED\n" in short and "Failed: 1\n  tests/test_c.py::test_5_python\n" in short


def test_another_python_than_the_games_is_said_with_what_it_has_done():
    said = W.python_note("3.11")
    assert said.startswith("The game is made for Python 3.11. Test processes have died on ")
    assert "under more Pythons than one and for no cause yet known" in said and "3.12" not in said
    assert "run again once, and is said" in said


def test_the_tests_that_want_githubs_python_are_there_and_say_so():
    for name, words in W.PYTHONS_OWN.items():
        file, test = name.split("::")
        text = (ROOT / file).read_text(encoding="utf-8")
        assert f"def {test}(" in text and words in text


@pytest.mark.parametrize(
    "more, word",
    [
        ({}, "GREEN"),
        ({"died": ["a"]}, "GREEN WITH NOTES"),  # the machine's, and said
        ({"once": ["a"]}, "GREEN WITH NOTES"),
        ({"pythons": ["a"]}, "GREEN WITH NOTES"),
        ({"failed": ["a"], "once": ["b"]}, "RED"),
        ({"unended": ["a"]}, "NOT FINISHED"),
        ({"collected": {"a", "b"}, "answered": {"a"}}, "NOT FINISHED"),  # however it came about
        ({"collected": {"a", "b"}, "answered": {"b"}, "failed": ["b"]}, "RED, AND NOT FINISHED"),
        ({"passed": 0}, "NOT FINISHED"),
    ],
)
def test_the_colour_and_every_name_said(more, word):
    done = W.Result(**{"passed": 3, **more})
    short = W.short_result("v", False, "3.12.0", done, 1.0).splitlines()
    assert short[0] == f"FREESAIL WINDOWS TESTS: {word}"
    names = [n for names in more.values() if isinstance(names, list) for n in names]
    assert all(f"  {name}" in short for name in names)


def test_a_file_that_cannot_be_loaded_is_red_by_its_name(checkout):
    (checkout / "tests" / "test_d.py").write_text("import no_such_module_here\n")
    assert W.run_version("", False, lambda _t: None, checkout) == 1
    short = _short(checkout)
    assert "Failed: 1\n  tests/test_d.py\n" in short and "NOT COMMITTED" in short


def test_its_results_are_never_committed_and_its_command_line_answers():
    there = f"{W.OUT_NAME}/2026-01-01-000000/whole-log.txt"
    assert subprocess.run(["git", "check-ignore", "-q", there], cwd=ROOT).returncode == 0
    # `py` obeys a first line that names a Python, and would start another than the PC's own
    assert not TOOL.read_text(encoding="utf-8").startswith("#!")
    env = {k: v for k, v in os.environ.items() if k != "FREESAIL_SHARD"}
    got = subprocess.run(
        [sys.executable, str(TOOL), "a b"], capture_output=True, text=True, env=env
    )
    assert got.returncode == 2 and "is not the name of a branch" in got.stdout
    assert "Traceback" not in got.stderr


def test_a_run_that_ended_in_an_error_of_no_tests_is_red_by_its_files_name(tmp_path):
    """The game's `tests/conftest.py` fails a run for reasons of its own: no test is named."""
    journal = tmp_path / "journal.txt"
    journal.write_text('{"test": "tests/t.py::a", "did": "passed", "why": ""}\n{"end": 1}\n{"cut')
    ran = W.read_journal(journal, 1, "", "tests/t.py")
    assert not ran.died and ran.tests["tests/t.py"][0] == "failed" and ran.whole == {"tests/t.py"}
    assert W.read_journal(journal, 0, "", "tests/t.py").tests == {"tests/t.py::a": ("passed", "")}
    # ended, and then lost as it closed: every test of it is known, and it is said all the same
    assert W.read_journal(journal, 3221225477, "", "tests/t.py").died


def test_an_option_that_spreads_tests_is_left_out_however_it_is_written():
    line = W.Line(["--dist=loadgroup", "-n=4", "--timeout=5"], {}, True)
    assert line.command("x")[5:] == ["--timeout=5", "-p", "no:cacheprovider", "x"]
