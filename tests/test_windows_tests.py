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
        (
            False,
            "-n 6 --dist loadgroup -rfEs --timeout 3600 --max-worker-restart 0 "
            "--timeout-method thread --junitxml HERE",
        ),
        (
            True,
            "-n 6 --dist loadgroup --slow -m|not pace|-rfEs -p no:cacheprovider --durations=40 "
            "--durations-min=20 --timeout 3600 --max-worker-restart 0 --timeout-method thread "
            "--junitxml HERE",
        ),
    ],
)
def test_the_line_is_githubs_windows_shards(whole, wanted):
    """Word for word, as the workflow stands today (`test_workflows.py` holds the fast tier's)."""
    tests, picture = W.github_lines(ROOT, whole)
    words = [
        w for part in wanted.split("|") for w in ([part] if part == "not pace" else part.split())
    ]
    assert tests.command(Path("HERE"), 6) == [sys.executable, "-m", "pytest", *words]
    assert tests.env == {"PYTHONUTF8": "1"}  # and no shard: all of them are run
    assert (
        picture.command(Path("HERE"), 6)[3:]
        == (
            "--slow -m pace -rfEs -p no:cacheprovider --timeout 600 --junitxml HERE "
            "tests/test_picture_gl.py"
        ).split()
    )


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
    options = W.github_lines(tree, whole)[0].command(Path("j"), 3)
    assert options[3:9] == ["-n", "3", "--dist", "load", "--planted", "7"]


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


@pytest.mark.parametrize("cores, wanted", [(None, 1), (1, 1), (2, 1), (4, 2), (16, 14)])
def test_two_cores_are_left_to_the_game(cores, wanted):
    assert W.workers(cores) == wanted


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


def test_a_home_that_is_in_no_users_folder():
    from pathlib import PureWindowsPath as P

    said = W.Scrubber([], P(r"D:\Planted Name"), "")(r"D:\Planted Name\x")
    assert said == r"~\x"


def _git(where: Path, *words: str) -> str:
    who = ["-c", "user.name=nobody", "-c", "user.email=nobody@example.invalid"]
    done = subprocess.run(["git", "-C", str(where), *who, *words], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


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
        f"import pytest\n@pytest.mark.parametrize('at', [{str(home / 'x')!r}])\n"
        "def test_bad(at): assert not at, __file__\n"
    )
    _git(work, "add", "-A")
    _git(work, "commit", "-q", "-m", "two")
    _git(work, "push", "-q", "origin", "broken")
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
    assert "Passed: 1 " in short and "\nFailed: 1\n  tests/test_b.py::test_bad[" in short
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


def test_a_run_that_did_not_come_to_its_end_is_red(tmp_path):
    junit = tmp_path / "j.xml"
    ok = '<testsuites><testsuite><testcase classname="tests.t" name="a"/></testsuite></testsuites>'
    junit.write_text(ok)
    good = W.read_result(junit, 0, ROOT)
    assert good.green
    for code, there in ((2, True), (3, True), (1, True), (0, False)):
        done = W.read_result(junit if there else tmp_path / "none.xml", code, ROOT)
        short = W.short_result("v", False, done, None, 1.0)
        assert "TESTS: RED" in short and "did not come to its end" in short, code
    # the picture's time counts where it was measured, and a miss of it is named once
    late = W.Result(failed=["tests/test_picture_gl.py::test_budget"])
    short = W.short_result("v", False, good, late, 1.0)
    assert "TESTS: RED" in short and "Failed: 1\n  tests/test_picture_gl.py::test_budget" in short


def test_a_failed_tests_name_is_pytests_own(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_x.py").write_text("")
    junit = tmp_path / "j.xml"
    junit.write_text(
        '<testsuites><testsuite><testcase classname="tests.test_x.TestY" name="test_z[a.b]">'
        '<failure/></testcase><testcase classname="tests.test_x@group" name="test_q"><error/>'
        "</testcase><testcase classname='' name='tests.test_x'><error/></testcase>"
        "</testsuite></testsuites>"
    )
    assert W.read_result(junit, 1, tmp_path).failed == [
        "tests/test_x.py::TestY::test_z[a.b]",
        "tests/test_x.py::test_q",
        "tests/test_x.py::(the whole file: it could not be loaded)",
    ]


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
