"""The count outside pytest (`python tools/test_census.py ran`; package 128, the lead's ask of
2026-12-18, carried fault 140's last road). A word in the project's own options or in the
environment that stops tests running (`--collect-only`), or narrows them (`-k`, `--ignore`),
stops or narrows every guard too, and such a run is green; the tool collects the tier's
tests itself with those options set aside, and a junit file must hold those tests, every
one and no other. Held here: what it compares, by files written for the purpose, and the
whole road once, by real runs of one small file."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "test_census.py"
sys.path.insert(0, str(ROOT / "tools"))
import test_census as census  # noqa: E402

ONE = "tests/test_one_arithmetic.py"


def _junit(path: Path, cases: list[tuple], ran: int | None = None) -> str:
    """Each case a (class name, name), passed, or with a third: what the case holds."""
    body = "".join(
        f'<testcase classname="{c[0]}" name="{c[1]}" time="0.1">{"".join(c[2:])}</testcase>'
        for c in cases
    )
    tests = len(cases) if ran is None else ran  # pytest counts a second case of a test too
    path.write_text(
        f'<testsuites><testsuite name="pytest" tests="{tests}">{body}</testsuite></testsuites>'
    )
    return str(path)


def test_the_files_are_held_to_the_tests_chosen_every_one_once_and_no_other(tmp_path):
    chosen = {
        "tests/test_a.py::test_one": "",
        "tests/test_a.py::test_two[x-1]": "",
        "tests/test_b.py::test_of_a_day": "test_b.py::day",  # run under its group's name
    }
    a = ("tests.test_a", "test_one")
    b = ("tests.test_a", "test_two[x-1]")
    # as pytest's junit file spells an id that ends "@test_b.py::day": split at every "::"
    c = ("tests.test_b.test_of_a_day@test_b.py", "day")
    whole = _junit(tmp_path / "whole.xml", [a, b, c])
    assert census.ran_against_chosen(chosen, [whole]) == ([], [], [], 3, [])
    # a test left out, by whatever road
    less = _junit(tmp_path / "less.xml", [a, c])
    assert census.ran_against_chosen(chosen, [less]) == (
        ["tests/test_a.py::test_two[x-1]"],
        [],
        [],
        2,
        [],
    )
    # nothing run at all
    none = _junit(tmp_path / "none.xml", [])
    assert census.ran_against_chosen(chosen, [none]) == (sorted(chosen), [], [], 0, [])
    # a test the collection did not choose
    more = _junit(tmp_path / "more.xml", [a, b, c, ("tests.test_z", "test_other")])
    assert census.ran_against_chosen(chosen, [more])[1] == ["tests.test_z::test_other"]
    # the shards together: each test in one file; one in two files was run twice
    first, second = _junit(tmp_path / "s0.xml", [a, b]), _junit(tmp_path / "s1.xml", [c])
    assert census.ran_against_chosen(chosen, [first, second]) == ([], [], [], 3, [])
    again = _junit(tmp_path / "s2.xml", [b, c])
    assert census.ran_against_chosen(chosen, [first, again])[2] == [
        "tests/test_a.py::test_two[x-1]"
    ]
    # twice in one file is one test where the two cases are a failure and an error, as
    # pytest writes a call that failed and a teardown that then failed too (either order);
    # of a group's test as of any other
    failed, error = '<failure message="assert 0"/>', '<error message="teardown broke"/>'
    for pair in ([(*a, failed), (*a, error)], [(*c, error), (*c, failed)]):
        rest = [x for x in (a, b, c) if x != pair[0][:2]]
        doubled = _junit(tmp_path / "doubled.xml", [*pair, *rest])
        assert census.ran_against_chosen(chosen, [doubled]) == ([], [], [], 4, [])
    # and any other repeat in one file is a test run more than once (the lead's reader,
    # 2026-12-22): passed twice, failed twice, a pass beside an error, a skip beside a
    # failure, and three cases whatever they hold
    skipped = '<skipped type="pytest.skip" message="why"/>'
    for cases_of_a in (
        [a, a],
        [(*a, failed), (*a, failed)],
        [(*a, error), (*a, error)],
        [a, (*a, error)],
        [a, (*a, failed)],
        [(*a, skipped), (*a, failed)],
        [(*a, failed), (*a, error), (*a, error)],
        [(*a, failed), (*a, error), a],
    ):
        again = _junit(tmp_path / "again.xml", [*cases_of_a, b, c])
        assert census.ran_against_chosen(chosen, [again]) == (
            [],
            [],
            [],
            len(cases_of_a) + 2,
            ["tests/test_a.py::test_one"],
        ), cases_of_a
    again = _junit(tmp_path / "again.xml", [a, b, c, c])
    assert census.ran_against_chosen(chosen, [again])[4] == ["tests/test_b.py::test_of_a_day"]
    # a pair in each of two files is still a test on two machines, and no repeat in one
    pair = [(*a, failed), (*a, error)]
    one, two = _junit(tmp_path / "p0.xml", [*pair, b, c]), _junit(tmp_path / "p1.xml", pair)
    assert census.ran_against_chosen(chosen, [one, two])[2:] == (
        ["tests/test_a.py::test_one"],
        6,
        [],
    )
    # what the files say of themselves that they ran, summed
    assert census.junit_tests_said([first, second]) == 3
    assert census.junit_tests_said([_junit(tmp_path / "plan.xml", [a, b, c], ran=0)]) == 0


def _skipping(path: Path, cases: list[tuple[str, str, str | None]]) -> str:
    body = "".join(
        f'<testcase classname="{c}" name="{n}" time="0.1">'
        + (
            ""
            if why is None
            else '<skipped type="pytest.xfail" message="expected"/>'
            if why == "XFAIL"
            else f'<skipped type="pytest.skip" message="{why}"/>'
        )
        + "</testcase>"
        for c, n, why in cases
    )
    path.write_text(
        f'<testsuites><testsuite name="pytest" tests="{len(cases)}">{body}</testsuite></testsuites>'
    )
    return str(path)


def test_the_skips_are_counted_by_file_and_reason_and_each_is_meant_or_not(tmp_path):
    """The lead's ask of 2026-12-18 (a count of skips read by eye from one job of three was
    wrong by nineteen): every skip of every file given, by test file and reason, and
    whether the list kept in the repository says it is meant on this system."""
    bash = "the trial's launcher is bash"
    none = "no browser for Playwright here"
    one = _skipping(
        tmp_path / "s0.xml",
        [
            ("tests.test_a", "test_one", None),
            ("tests.test_a", "test_expected_to_fail", "XFAIL"),  # not a skip
            ("tests.test_harbour", "test_in_the_browser", none),
            (
                "tests.test_downloads",
                "test_truth_7_807_the_smoke_test_touches_nothing_of_a_persons",
                bash,
            ),
        ],
    )
    two = _skipping(
        tmp_path / "s1.xml",
        [
            ("tests.test_harbour", "test_in_the_browser_again", none),
            ("tests.test_harbour.TestPage", "test_in_a_class", none),
            ("tests.test_downloads", "test_another", bash),
        ],
    )
    assert census.skips_by_file_and_reason([one, two], system="win32") == [
        # one of the downloads' two is not the list's test: the reason's line is not meant
        ("tests.test_downloads", bash, 2, False),
        ("tests.test_harbour", none, 3, False),
    ]
    assert census.skips_by_file_and_reason([one], system="win32") == [
        ("tests.test_downloads", bash, 1, True),
        ("tests.test_harbour", none, 1, False),
    ]
    # by the function and the words to the letter, and of a plain function alone: the
    # words with more after them, a method of that name in a class, are not meant; the
    # same test in an xdist group, spelt with its function before the "@", is; a skip
    # with no words is counted
    listed = "test_truth_7_807_the_smoke_test_touches_nothing_of_a_persons"
    for cls, name, why, meant in (
        ("tests.test_downloads", listed, bash, True),
        ("tests.test_downloads", listed + "[a-1]", bash, True),
        (f"tests.test_downloads.{listed}@test_downloads.py", "trial", bash, True),
        ("tests.test_downloads", listed, bash + ", and more", False),
        ("tests.test_downloads.TestTrial", listed, bash, False),
        ("tests.test_downloads", listed + "_again", bash, False),
        ("tests.test_downloads", listed, "", False),
        ("", "tests.test_downloads", bash, False),
    ):
        file = _skipping(tmp_path / "one.xml", [(cls, name, why)])
        assert census.skips_by_file_and_reason([file], system="win32") == [
            ("tests.test_downloads", why, 1, meant)
        ], (cls, name, why)
    # the same skip on another system is not meant
    assert census.skips_by_file_and_reason([one], system="linux")[0] == (
        "tests.test_downloads",
        bash,
        1,
        False,
    )


def test_the_shards_together_fail_on_a_skip_that_is_not_meant_and_a_shard_alone_names_it(
    tmp_path,
):
    """A real run of one small file with one of its tests skipped by the command line
    (`--deselect` would be caught as not run; a skip is in the file and counts as run):
    the shard's own count passes and names the skip as not meant; the shards together fail
    on it, by file and reason."""
    conftest = tmp_path / "skipper.py"
    conftest.write_text(
        "import pytest\n"
        "def pytest_collection_modifyitems(items):\n"
        "    items[0].add_marker(pytest.mark.skip(reason='a reason nobody listed'))\n",
        encoding="utf-8",
    )
    junit = tmp_path / "junit-shard-0.xml"
    env = {"PYTHONPATH": str(tmp_path)}
    assert _run(junit, "-p", "skipper", env=env).returncode == 0
    alone = _counted(junit)
    assert alone.returncode == 0, alone.stdout[-2000:]
    assert (
        "1 skipped on" in alone.stdout and "a reason nobody listed   <-- not meant" in alone.stdout
    )
    together = subprocess.run(
        [sys.executable, str(TOOL), "ran", "--together", "--tier", "fast", "--only", ONE]
        + ["--junit", str(junit)],
        cwd=str(ROOT),
        env=_clean(),
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    assert together.returncode != 0
    assert "1 skipped for 1 reasons that are not in tests/skips-meant.tsv" in together.stdout
    # the skip is found in whichever shard's file it lies, not the first alone: the same
    # tests as two shards, the skipped one in the second, which is named
    names = sorted(census.collect_chosen("fast", "", [ONE]))
    command = [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-o", "addopts=-q"]
    first, second = tmp_path / "junit-shard-a.xml", tmp_path / "junit-shard-b.xml"
    for junit_file, words in (
        (first, [ONE, "--deselect", names[-1]]),
        (second, ["-p", "skipper", names[-1]]),
    ):
        ran = subprocess.run(
            [*command, "--junitxml", str(junit_file), *words],
            cwd=str(ROOT),
            env={**_clean(), **env},
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        )
        assert ran.returncode == 0, ran.stdout[-2000:]
    both = subprocess.run(
        [sys.executable, str(TOOL), "ran", "--together", "--tier", "fast", "--only", ONE]
        + ["--junit", str(first), str(second)],
        cwd=str(ROOT),
        env=_clean(),
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    assert both.returncode != 0
    assert "1 skipped for 1 reasons that are not in tests/skips-meant.tsv" in both.stdout
    assert f"not meant: {names[-1].split('::')[-1]}" in both.stdout
    assert "chosen and not run" not in both.stdout and "more than one machine" not in both.stdout
    # and with nothing skipped the shards together pass, and say that none was
    clean = tmp_path / "clean.xml"
    assert _run(clean).returncode == 0
    whole = subprocess.run(
        [sys.executable, str(TOOL), "ran", "--together", "--tier", "fast", "--only", ONE]
        + ["--junit", str(clean)],
        cwd=str(ROOT),
        env=_clean(),
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    assert whole.returncode == 0, whole.stdout[-2000:]
    assert "0 skipped on" in whole.stdout


def test_the_count_is_refused_where_options_at_the_root_could_hide_tests(tmp_path, monkeypatch):
    """The lead's reader, 2026-12-18: a `pytest.ini` at the root with `python_functions =
    test_the_*` dropped four tests of a file's twenty-five, the count said every test
    chosen was run (its own collection read the same file), and the test that forbids such
    a file was not collected either. The tool itself refuses, before it collects: any
    options file but `pyproject.toml`, a conftest above the tests' own, a key of the
    project's options beside the three, or one of the three gone."""
    assert census.options_that_hide() == []  # this tree's root
    good = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\naddopts = "-q"\nmarkers = []\n'
    (tmp_path / "pyproject.toml").write_text(good, encoding="utf-8")
    assert census.options_that_hide(tmp_path) == []
    for name in (*census.OPTIONS_FILES, "conftest.py"):
        (tmp_path / name).write_text("", encoding="utf-8")
        assert census.options_that_hide(tmp_path) == [f"{name} at the root"], name
        (tmp_path / name).unlink()
    assert set(census.OPTIONS_FILES) == {
        "pytest.ini",
        ".pytest.ini",
        "pytest.toml",
        ".pytest.toml",
        "tox.ini",
        "setup.cfg",
    }
    (tmp_path / "pyproject.toml").write_text(
        good + 'python_functions = ["test_the_*"]\n', encoding="utf-8"
    )
    assert census.options_that_hide(tmp_path) == [
        "the key python_functions in pyproject.toml's pytest options"
    ]
    (tmp_path / "pyproject.toml").write_text(
        '[tool.pytest.ini_options]\naddopts = "-q"\nmarkers = []\n', encoding="utf-8"
    )
    assert census.options_that_hide(tmp_path) == ["no testpaths in pyproject.toml's pytest options"]
    # the one key whose value narrows the run and the tool's collection alike (the
    # reader's: a `testpaths` of one file ran one test, and the count said every test
    # chosen was run): its value is the whole folder or the count is refused
    (tmp_path / "pyproject.toml").write_text(
        good.replace('["tests"]', '["tests/test_own_page.py"]'), encoding="utf-8"
    )
    assert census.options_that_hide(tmp_path) == [
        "testpaths is ['tests/test_own_page.py'] in pyproject.toml's pytest options, not ['tests']"
    ]
    # and a table of pytest's beside the options' own
    (tmp_path / "pyproject.toml").write_text(
        good + "[tool.pytest.other]\nkey = 1\n", encoding="utf-8"
    )
    assert census.options_that_hide(tmp_path) == ["[tool.pytest] other in pyproject.toml"]
    # and below the root: an options file beside a path a run names, or a second conftest
    # (the lead's reader: `tests/pytest.ini` narrowed a run of one file and its count
    # alike); the tests' own conftest is the one that may be, and folders that are no
    # part of the suite are not looked into
    (tmp_path / "pyproject.toml").write_text(good, encoding="utf-8")
    for folder in ("tests/deeper", "tools/tests", "data/charts", "docs", "client"):
        (tmp_path / folder).mkdir(parents=True, exist_ok=True)
    (tmp_path / "tests" / "conftest.py").write_text("", encoding="utf-8")
    assert census.options_that_hide(tmp_path) == []
    # every one of the six, and a conftest, in each kind of folder of the tree: the tests'
    # own, one below it, the tools', the data's, the documents', the client's; and a
    # conftest of another folder named `tests` is not the tests' own
    for folder in (
        "tests",
        "tests/deeper",
        "tools",
        "tools/tests",
        "data/charts",
        "docs",
        "client",
    ):
        for name in (*census.OPTIONS_FILES, "conftest.py"):
            where = f"{folder}/{name}"
            if where == "tests/conftest.py":
                continue
            (tmp_path / where).write_text("", encoding="utf-8")
            assert census.options_that_hide(tmp_path) == [where], where
            (tmp_path / where).unlink()
    # a second pyproject.toml that gives pytest options (the reader's: `tests/pyproject.toml`
    # narrowed a run by path and its count alike); one that gives none is another's affair
    below = tmp_path / "tests" / "pyproject.toml"
    below.write_text('[tool.pytest.ini_options]\npython_functions = "test_the_*"\n', "utf-8")
    assert census.options_that_hide(tmp_path) == ["tests/pyproject.toml gives pytest options"]
    below.write_text("[tool.ruff]\nline-length = 100\n", "utf-8")
    assert census.options_that_hide(tmp_path) == []
    below.unlink()
    capital = tmp_path / "tests" / "deeper" / "Pyproject.toml"
    capital.write_text('[tool.pytest.ini_options]\npython_functions = "test_the_*"\n', "utf-8")
    assert census.options_that_hide(tmp_path) == [
        "tests/deeper/pyproject.toml gives pytest options"
    ]
    capital.unlink()
    # and by their letters whatever their case (the reader's, 2026-12-22: Windows does not
    # tell `Pytest.ini` from `pytest.ini`, and pytest would read it there)
    for where in ("Pytest.ini", "tests/PYTEST.INI", "tests/deeper/Tox.ini", "docs/Setup.cfg"):
        (tmp_path / where).write_text("", encoding="utf-8")
        said = where if "/" in where else f"{where} at the root"
        assert census.options_that_hide(tmp_path) == [said], where
        (tmp_path / where).unlink()
    # folders that are no part of the suite are not looked into, each by its name
    for outside in (*sorted(census.OUTSIDE_THE_SUITE), ".hidden"):
        (tmp_path / outside / "a").mkdir(parents=True)
        (tmp_path / outside / "a" / "setup.cfg").write_text("", encoding="utf-8")
        (tmp_path / outside / "conftest.py").write_text("", encoding="utf-8")
    assert census.OUTSIDE_THE_SUITE == {"node_modules", "__pycache__", "build", "dist", "venv"}
    assert census.options_that_hide(tmp_path) == []
    # each of the three keys must be there, and the paths the whole folder and no less
    for gone in ("addopts", "markers", "testpaths"):
        kept = "\n".join(ln for ln in good.splitlines() if not ln.startswith(gone)) + "\n"
        (tmp_path / "pyproject.toml").write_text(kept, encoding="utf-8")
        assert census.options_that_hide(tmp_path) == [
            f"no {gone} in pyproject.toml's pytest options"
        ]
    (tmp_path / "pyproject.toml").write_text(good.replace('["tests"]', "[]"), encoding="utf-8")
    assert census.options_that_hide(tmp_path) == [
        "testpaths is [] in pyproject.toml's pytest options, not ['tests']"
    ]
    # and the count stops there, before it collects or reads a file
    monkeypatch.setattr(census, "options_that_hide", lambda: ["pytest.ini at the root"])
    monkeypatch.setattr(census, "collect_chosen", lambda *a: pytest.fail("it collected"))
    junit = _junit(tmp_path / "j.xml", [("tests.test_a", "test_one")])
    monkeypatch.chdir(tmp_path)
    # however it is asked: a shard's count, the shards together, one file's, the pace tests'
    for together, only, tier in (
        (False, None, "fast"),
        (True, None, "slow"),
        (False, [ONE], "slow"),
        (False, None, "pace"),
    ):
        args = type(
            "Args", (), {"junit": [junit], "together": together, "tier": tier, "only": only}
        )
        with pytest.raises(SystemExit, match="the count is refused: pytest.ini at the root"):
            census.cmd_ran(args)


def test_each_tier_is_chosen_by_the_words_its_workflow_runs_it_with():
    assert census.TIERS == {
        "fast": [],
        "whole": ["--slow"],
        "slow": ["--slow", "-m", "not pace"],
        "pace": ["--slow", "-m", "pace"],
    }


def test_the_tools_own_collection_sets_the_options_aside(monkeypatch):
    """What the count stands on: the tool's collection is given the tier's words and reads
    neither the project's `addopts` nor `PYTEST_ADDOPTS`, whatever they hold, and puts the
    environment back as it found it."""
    seen: dict = {}

    def main(args, plugins):
        seen["args"] = list(args)
        seen["env"] = {k: os.environ.get(k) for k in ("PYTEST_ADDOPTS", "FREESAIL_SHARD")}
        seen["plugins"] = os.environ.get("PYTEST_PLUGINS")
        return 0

    monkeypatch.setattr(census.pytest, "main", main)
    monkeypatch.setenv("PYTEST_ADDOPTS", "--collect-only -k nothing")
    monkeypatch.setenv("FREESAIL_SHARD", "5/6")
    monkeypatch.setenv("PYTEST_PLUGINS", "a_plugin_that_would_be_loaded")
    assert census.collect_chosen("slow", "2/6", [ONE]) == {}
    assert seen["args"] == [
        "--collect-only",
        "-qq",
        "-o",
        "addopts=",
        "-p",
        "no:cacheprovider",
        "--slow",
        "-m",
        "not pace",
        ONE,
    ]
    assert seen["env"] == {"PYTEST_ADDOPTS": None, "FREESAIL_SHARD": "2/6"}
    assert os.environ["PYTEST_ADDOPTS"] == "--collect-only -k nothing"
    assert os.environ["FREESAIL_SHARD"] == "5/6"
    assert seen["plugins"] is None
    assert os.environ["PYTEST_PLUGINS"] == "a_plugin_that_would_be_loaded"
    census.collect_chosen("fast", "", [])
    assert seen["env"] == {"PYTEST_ADDOPTS": None, "FREESAIL_SHARD": None}  # the whole tier


def _run(junit: Path, *words: str, env: dict | None = None) -> subprocess.CompletedProcess:
    """One small file run as a job runs its tests, in a process of its own."""
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "--junitxml", str(junit)]
        + list(words)
        + [ONE],
        cwd=str(ROOT),
        env={**_clean(), **(env or {})},
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )


def _clean() -> dict:
    return {k: v for k, v in os.environ.items() if k not in ("PYTEST_ADDOPTS", "FREESAIL_SHARD")}


def _counted(junit: Path, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(TOOL), "ran", "--tier", "fast", "--only", ONE, "--junit", str(junit)],
        cwd=str(ROOT),
        env={**_clean(), **(env or {})},
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )


@pytest.mark.parametrize(
    ("road", "words", "env", "says"),
    [
        ("the run as it should be", [], {}, None),
        (
            "--collect-only in the environment's options",
            [],
            {"PYTEST_ADDOPTS": "--collect-only"},
            "no test was run",
        ),
        (
            "--collect-only in the project's options",
            ["-o", "addopts=-q --dist loadgroup --collect-only"],
            {},
            "no test was run",
        ),
        (
            "a -k that matches nothing, in the environment's options",
            [],
            {"PYTEST_ADDOPTS": "-k no_test_is_named_so"},
            "no test was run",
        ),
        (
            "--setup-only in the environment's options: a case for each test, none run",
            [],
            {"PYTEST_ADDOPTS": "--setup-only"},
            "cases were written for tests that were not run",
        ),
        (
            "--setup-plan in the project's options",
            ["-o", "addopts=-q --dist loadgroup --setup-plan"],
            {},
            "cases were written for tests that were not run",
        ),
        (
            "a --deselect of one test, in the environment's options",
            [],
            {"PYTEST_ADDOPTS": "--deselect " + ONE + "::test_truth_7_840_NAME"},
            "1 chosen and not run",
        ),
        (
            "a --deselect of one test, in the project's options",
            ["-o", "addopts=-q --deselect " + ONE + "::test_truth_7_840_NAME"],
            {},
            "1 chosen and not run",
        ),
    ],
    ids=lambda v: v if isinstance(v, str) and " " in v and len(v) < 80 else None,
)
def test_a_run_of_nothing_or_of_less_is_green_and_the_count_is_not(
    tmp_path, road, words, env, says
):
    """The whole road: a real run of one small file, by each road that leaves tests out, is
    green by pytest's own exit, and the count of its junit file fails it and says why; the
    run as it should be passes the count. The count is taken with the same environment the
    run had, as the job's next step has it."""
    names = sorted(census.collect_chosen("fast", "", [ONE]))
    assert len(names) >= 2, names
    words = [w.replace(ONE + "::test_truth_7_840_NAME", names[0]) for w in words]
    env = {k: v.replace(ONE + "::test_truth_7_840_NAME", names[0]) for k, v in env.items()}
    junit = tmp_path / "junit.xml"
    ran = _run(junit, *words, env=env)
    assert ran.returncode in (0, 5), ran.stdout[-2000:]  # green, or "no tests ran"
    counted = _counted(junit, env=env)
    if says is None:
        assert counted.returncode == 0, counted.stdout[-2000:]
        assert "every test chosen was run, once, and no other" in counted.stdout
    else:
        assert counted.returncode != 0, (road, counted.stdout[-2000:])
        assert says in counted.stdout, (road, counted.stdout[-2000:])


def test_the_files_are_found_from_where_the_tool_is_called(tmp_path):
    """A junit file named from another directory than the root is the file there (the
    reader's: the tool went to the root first and said no file was written)."""
    junit = tmp_path / "junit.xml"
    assert _run(junit).returncode == 0
    counted = subprocess.run(
        [sys.executable, str(TOOL), "ran", "--tier", "fast", "--only", ONE, "--junit", junit.name],
        cwd=str(tmp_path),
        env=_clean(),
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    assert counted.returncode == 0, counted.stdout[-2000:] + counted.stderr[-2000:]


def _count(*words: str, cwd: Path = ROOT, tool: Path = TOOL) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(tool), "ran", *words],
        cwd=str(cwd),
        env=_clean(),
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )


def _changed(junit: Path, to: Path, more: str = "", twice: str = "") -> Path:
    """A real run's junit file with cases put in: `more` as it is, and the first case that
    passed again with `twice` inside it; the file's own count of tests run kept true."""
    import re

    text = junit.read_text(encoding="utf-8")
    added = more.count("<testcase")
    if twice:
        first = re.search(r'<testcase classname="([^"]+)" name="([^"]+)"[^>]*/>', text)
        more += f'<testcase classname="{first[1]}" name="{first[2]}" time="0">{twice}</testcase>'
        added += 1
    said = int(re.search(r'tests="(\d+)"', text)[1])
    text = text.replace(f'tests="{said}"', f'tests="{said + added}"', 1)
    to.write_text(text.replace("</testsuite>", more + "</testsuite>", 1), encoding="utf-8")
    return to


def test_the_count_itself_refuses_a_test_not_chosen_one_on_two_machines_and_a_repeat(tmp_path):
    """The lead's reader, 2026-12-22: with "run and not chosen" or "run on more than one
    machine" struck from the count, every test here passed; the functions were held and
    the count that the jobs call was not. A real run of one small file, and its junit file
    changed by hand, each asked of the count as a job asks it."""
    junit = tmp_path / "junit-shard-0.xml"
    assert _run(junit).returncode == 0
    one = ["--tier", "fast", "--only", ONE, "--junit"]
    sound = _count(*one, str(junit))
    assert sound.returncode == 0 and "every test chosen was run, once, and no other" in sound.stdout
    # a test in the file that the collection did not choose
    other = '<testcase classname="tests.test_one_arithmetic" name="test_of_no_file" time="0"/>'
    more = _count(*one, str(_changed(junit, tmp_path / "more.xml", more=other)))
    assert more.returncode != 0, more.stdout[-2000:]
    assert "1 run and not chosen:\n  tests.test_one_arithmetic::test_of_no_file" in more.stdout
    assert "every test chosen" not in more.stdout
    # the same tests in two shards' files
    second = tmp_path / "junit-shard-1.xml"
    second.write_text(junit.read_text(encoding="utf-8"), encoding="utf-8")
    names = sorted(census.collect_chosen("fast", "", [ONE]))
    both = _count("--together", *one, str(junit), str(second))
    assert both.returncode != 0, both.stdout[-2000:]
    assert f"{len(names)} run on more than one machine:\n  {names[0]}" in both.stdout
    assert "every test chosen" not in both.stdout
    # one of them alone in a second file, by a pattern as the closing job names its files
    one_case = _changed(junit, tmp_path / "junit-shard-2.xml")
    text = one_case.read_text(encoding="utf-8")
    head, _, rest = text.partition("<testcase")
    case, _, _ = rest.partition("/>")
    one_case.write_text(
        head.replace(f'tests="{len(names)}"', 'tests="1"')
        + f"<testcase{case}/></testsuite></testsuites>",
        encoding="utf-8",
    )
    second.unlink()
    pattern = _count("--together", *one, str(tmp_path / "junit-shard-*.xml"))
    assert pattern.returncode != 0 and "1 run on more than one machine:" in pattern.stdout
    # a test run twice in one file: passed and passed, and passed beside an error
    for inside in ("", '<error message="teardown broke"/>'):
        again = _count(*one, str(_changed(junit, tmp_path / "again.xml", twice=inside or " ")))
        assert again.returncode != 0, again.stdout[-2000:]
        assert "1 run more than once on one machine:" in again.stdout, again.stdout[-2000:]
        assert "every test chosen" not in again.stdout
    # and the one pair that is one test: its call failed, and then its teardown
    pair = tmp_path / "pair.xml"
    text = junit.read_text(encoding="utf-8")
    head, _, rest = text.partition("<testcase")
    case, _, tail = rest.partition("/>")
    pair.write_text(
        head.replace(f'tests="{len(names)}"', f'tests="{len(names) + 1}"')
        + f'<testcase{case}><failure message="assert 0"/></testcase>'
        + f'<testcase{case}><error message="failed on teardown"/></testcase>'
        + tail,
        encoding="utf-8",
    )
    paired = _count(*one, str(pair))
    assert paired.returncode == 0, paired.stdout[-2000:]
    assert f"{len(names)} tests chosen; {len(names) + 1} cases" in paired.stdout


def test_a_collection_that_ends_in_errors_is_not_taken_for_the_tests_chosen(tmp_path):
    """The reader's third: a collection that ended in errors, taken for whole, left the
    count comparing a run with the part that could be read. A file that cannot be imported
    beside the small one: the count is refused, whatever the junit file holds."""
    junit = tmp_path / "junit.xml"
    assert _run(junit).returncode == 0
    broken = tmp_path / "test_broken.py"
    broken.write_text("def test_never_read(:\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="collection failed"):
        census.collect_chosen("fast", "", [ONE, str(broken)])
    counted = _count("--tier", "fast", "--only", ONE, str(broken), "--junit", str(junit))
    assert counted.returncode != 0
    assert "collection failed" in counted.stdout + counted.stderr
    assert "every test chosen" not in counted.stdout


def test_a_skip_that_is_not_meant_is_named_by_its_function_whatever_its_group(tmp_path):
    """The reader's: for a test in a group and with no parameters the refusal printed "not
    meant: site", the tail of its group's name (`tests/test_page_keys.py`). Each kind of
    case is named by its function, its parameters with it."""
    skipped = '<skipped type="pytest.skip" message="why"/>'
    junit = _junit(
        tmp_path / "junit.xml",
        [
            ("tests.test_page_keys.test_the_keys_of_the_page@test_page_keys.py", "site", skipped),
            ("tests.test_b", "test_two[x-1]@test_b.py::day", skipped),
            ("tests.test_b", "test_plain", skipped),
            ("tests.test_b.TestOf", "test_method", skipped),
        ],
    )
    census.skips_by_file_and_reason([junit], system="linux")
    assert census.UNMEANT_TESTS == {
        ("tests.test_page_keys", "why"): ["test_the_keys_of_the_page"],
        ("tests.test_b", "why"): ["test_two[x-1]", "test_plain", "test_method"],
    }


def test_the_shards_together_refuse_a_file_of_tests_that_gives_no_test(tmp_path):
    """The lead's reader, 2026-12-22: `collect_ignore = ["test_weather.py"]` in the conftest
    failed no test, and the count's own collection fell by the file's tests without a
    word: the run and the count read the one conftest. The closing job reads the files of
    tests on the disk by their names and refuses one that gives nothing to a whole
    collection. A small tree of its own (the game, the conftest, two files of tests that
    read no data, the tool): counted whole; then one file ignored in its conftest, which
    pytest runs green and a shard's own count passes, and the shards together refuse by
    the file's name."""
    import shutil

    tree = tmp_path / "tree"
    skip = shutil.ignore_patterns("__pycache__")
    shutil.copytree(ROOT / "freesail", tree / "freesail", ignore=skip)
    for name in ("tests/conftest.py", "tests/timings.csv", "tests/skips-meant.tsv"):
        (tree / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, tree / name)
    for name in ("tests/test_moon.py", "tools/test_census.py", "pyproject.toml"):
        (tree / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, tree / name)
    # the tree's own list of expected failures: none (the suite's fourteen are not its tests)
    (tree / "tests" / "xfails-meant.tsv").write_text(
        "\t".join(census.XFAIL_COLUMNS) + "\n", encoding="utf-8"
    )
    (tree / "tests" / "test_small.py").write_text(
        "def test_one():\n    assert 1 + 1 == 2\n", encoding="utf-8"
    )
    tool = tree / "tools" / "test_census.py"

    def run_and_count(junit: Path):
        ran = subprocess.run(
            [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "--junitxml", str(junit)],
            cwd=str(tree),
            env=_clean(),
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        )
        assert ran.returncode == 0, ran.stdout[-2000:] + ran.stderr[-2000:]
        words = ["--tier", "fast", "--junit", str(junit)]
        return _count(*words, cwd=tree, tool=tool), _count(
            "--together", *words, cwd=tree, tool=tool
        )

    alone, together = run_and_count(tmp_path / "whole.xml")
    assert alone.returncode == 0, alone.stdout[-2000:] + alone.stderr[-2000:]
    assert together.returncode == 0, together.stdout[-2000:] + together.stderr[-2000:]
    assert "give no test" not in together.stdout
    chosen = int(together.stdout.split(" tests chosen")[0].rsplit(" ", 1)[-1])
    conftest = tree / "tests" / "conftest.py"
    with conftest.open("a", encoding="utf-8") as f:
        f.write('\ncollect_ignore = ["test_moon.py"]\n')
    alone, together = run_and_count(tmp_path / "less.xml")
    assert alone.returncode == 0, alone.stdout[-2000:]  # the run and its count agree, on less
    less = int(alone.stdout.split(" tests chosen")[0].rsplit(" ", 1)[-1])
    assert 0 < less < chosen
    assert together.returncode != 0, together.stdout[-2000:]
    assert "1 file(s) of tests give no test to a whole collection" in together.stdout
    assert "\n  tests/test_moon.py\n" in together.stdout
    assert "every test chosen" not in together.stdout
    # by the tier the whole suite's and the release's closing jobs name, too
    slow = _count(
        "--together", "--tier", "slow", "--junit", str(tmp_path / "less.xml"), cwd=tree, tool=tool
    )
    assert slow.returncode != 0 and "\n  tests/test_moon.py\n" in slow.stdout, slow.stdout[-2000:]
    # The same tree for the list of expected failures, asked of the count itself (the
    # builder's reader: the functions were held and the refusals in the count were not).
    # A line that names no test of the suite:
    sound = conftest.read_text(encoding="utf-8").replace(
        '\ncollect_ignore = ["test_moon.py"]\n', ""
    )
    conftest.write_text(sound, encoding="utf-8")
    listed = tree / "tests" / "xfails-meant.tsv"
    head = "\t".join(census.XFAIL_COLUMNS) + "\n"
    line = ["any", "tests/test_small.py", "test_gone", "a reason", "why; ends when mended", "whose"]
    listed.write_text(head + "\t".join(line) + "\n", encoding="utf-8")
    alone, together = run_and_count(tmp_path / "line.xml")
    assert alone.returncode == 0, alone.stdout[-2000:]
    assert together.returncode != 0, together.stdout[-2000:]
    assert (
        "1 line(s) of tests/xfails-meant.tsv name no test of the suite:\n"
        "  tests.test_small::test_gone" in together.stdout
    ), together.stdout[-2000:]
    # A mark that is not strict, put by the conftest on a test that passes: nothing in the
    # junit file says it, and the whole collection's marks do
    listed.write_text(head, encoding="utf-8")
    loose = (
        "\n\ndef pytest_itemcollected(item):\n"
        "    if item.name == 'test_one':\n"
        "        item.add_marker(pytest.mark.xfail(reason='loose, and passing'))\n"
    )
    conftest.write_text(sound + loose, encoding="utf-8")
    alone, together = run_and_count(tmp_path / "loose.xml")
    assert alone.returncode == 0 and "0 failed as expected" in alone.stdout, alone.stdout[-2000:]
    assert together.returncode != 0, together.stdout[-2000:]
    assert (
        "1 mark(s) of an expected failure in the whole collection are not the list's, or "
        "are not strict:\n  tests/test_small.py::test_one: loose, and passing" in together.stdout
    ), together.stdout[-2000:]
    # and listed by its reason, still loose
    line[2:4] = ["test_one", "loose, and passing"]
    listed.write_text(head + "\t".join(line) + "\n", encoding="utf-8")
    _, together = run_and_count(tmp_path / "loose.xml")
    assert together.returncode != 0
    assert "tests/test_small.py::test_one: listed, and its mark is not strict" in together.stdout
    conftest.write_text(sound, encoding="utf-8")
    # by the names on the disk: a file in a folder below, and one named `*_test.py`
    (tree / "tests" / "below").mkdir()
    (tree / "tests" / "below" / "other_test.py").write_text("X = 1\n", encoding="utf-8")
    (tree / "tests" / "helper.py").write_text("X = 1\n", encoding="utf-8")  # no file of tests
    whole = {"tests/test_small.py::test_one": ""}
    assert census.files_that_give_nothing(whole, tree) == [
        "tests/below/other_test.py",
        "tests/test_moon.py",
    ]


XFAILED = '<skipped type="pytest.xfail" message="{}"/>'
OLD_COUNT = "test_an_empty_reply_at_an_urgent_event_counts_and_words_end_the_count"
THE_LIST = {
    ("any", "tests.test_agents", OLD_COUNT): "decision 60 (package 65, step 2): a reply's",
    (
        "any",
        "tests.test_catalogue",
        "test_backing_and_filling_keeps_her_place_and_leaves_her_lying_to",
    ): "Package 37p, for the lead: backing the main topsail",
    **{
        ("any", "tests.test_known_truths", name): words
        for name, words in (
            (
                "test_truth_3_broad_reach_is_the_schooners_fastest_point",
                "The schooner's polar peaks with the true wind abeam",
            ),
            (
                "test_truth_11_wearing_loses_a_quarter_to_half_a_mile_to_leeward",
                "The wear script comes to as soon as the wind is aft",
            ),
            (
                "test_truth_18_the_watch_and_all_hands_take_the_spec_times",
                "The frigate's watch sets plain sail in 16.4 minutes",
            ),
            (
                "test_truth_24_a_quarter_point_closer_or_a_quarter_knot_more",
                "Owner's ruling (spec 3b §9, truth 24).",
            ),
            ("test_truth_26_about_half_a_point", "Owner's ruling (spec 3b §9, truth 26)."),
            (
                "test_truth_28_lying_a_try_under_a_knot_and_a_half",
                "Owner's ruling (spec 3b §9, truth 28).",
            ),
            ("test_truth_31_a_quarter_point_closer", "Owner's ruling (spec 3b §9, truth 31)."),
            (
                "test_truth_7b_100_old_the_officer_with_the_deck_went_below_and_kept_it",
                "package 65 (the lead's ruling of 2026-10-31, decision 59's rule)",
            ),
        )
    },
    **{
        ("win32", "tests.test_known_truths", name): "carried fault 88: on Windows the merchant"
        for name in (
            "test_the_merchant_passage_at_seed_7_has_its_own_constants",
            "test_truth_77_the_two_scenarios_sail_under_their_books_with_the_captain_named_and_aside",
            "test_truth_78_the_fake_captain_commands_the_merchant_passage_by_its_book_and_six_orders",
            "test_truth_79_a_silent_captains_door_passes_the_deck_to_the_book_and_the_book_"
            "brings_her_in",
        )
    },
}


def test_the_failures_expected_are_the_lists_fourteen_each_with_whose_word_it_stands_on(tmp_path):
    """The lead's ask of 2026-12-22 (S4): the failures that are expected are a list kept in
    the repository (tests/xfails-meant.tsv) as the skips are, each by its system, its file,
    its function and its mark's reason to the letter, with why, what would end it, and by
    whose word. The fourteen, pinned: a line added or struck changes this test in the same
    hash. And the marks in the files are the list's: every test that carries a mark of an
    expected failure, in every file of tests that names one, is a line, by its reason,
    strict, and on every system unless its mark has a condition."""
    import re

    listed = census.meant_xfails()
    assert {(s, m, f) for s, m, f, _ in listed} == set(THE_LIST) and len(listed) == 14
    for system, module, function, reason in listed:
        assert reason.startswith(THE_LIST[(system, module, function)]), function
    text = census.MEANT_XFAILS.read_text(encoding="utf-8")
    assert "A NEW LINE IS A FAILURE MARKED AS EXPECTED AND WANTS\n# THE OWNER'S WORD" in text
    assert "struck in the hash that makes\n# its test pass or takes the old reading away" in text
    assert "never a\n# whole file" in text
    lines = [ln.split("\t") for ln in text.splitlines() if ln and ln[0] != "#"][1:]
    assert len(lines) == 14 and all(len(ln) == 6 for ln in lines)
    # by whose word, in the record's own words, each line held to its kind (the lead's
    # reader, 2026-12-22: six lines said "no ruling found" where the record has the owner's)
    ruled = "the owner's ruling: "
    held = ruled + '"the after-yards trim (24) and lying a-try (28) held until'
    baseline = ruled + '"bowlines (26) and catharpins (31) accepted as baselines"'
    no_ruling = "a known gap marked by its builder for the owner, no ruling of the owner's "
    whose = {
        OLD_COUNT: "the owner's decision: decision 60, \"A reply's prose is the person's own "
        "note, never a word in the world. Owner, 2026-10-30",
        "test_backing_and_filling_keeps_her_place_and_leaves_her_lying_to": "the lead's word "
        "alone, no word of the owner's in the record: ",
        "test_truth_3_broad_reach_is_the_schooners_fastest_point": no_ruling,
        "test_truth_11_wearing_loses_a_quarter_to_half_a_mile_to_leeward": no_ruling,
        "test_truth_18_the_watch_and_all_hands_take_the_spec_times": ruled
        + '"Truth 18: approved on the current tuning, the ratio as the truth"',
        "test_truth_24_a_quarter_point_closer_or_a_quarter_knot_more": held,
        "test_truth_26_about_half_a_point": baseline,
        "test_truth_28_lying_a_try_under_a_knot_and_a_half": held,
        "test_truth_31_a_quarter_point_closer": baseline,
        "test_truth_7b_100_old_the_officer_with_the_deck_went_below_and_kept_it": "the lead's "
        "word alone, no word of the owner's in the record: ",
    }
    for system, _file, function, _reason, why, word in lines:
        assert "ends when" in why, function
        if system == "win32":
            assert word.startswith(
                "the owner's word: \"The owner on 11 December: yes, a strict expected "
                'failure on Windows only, naming this fault, until it is mended"'
            ), function
        else:
            assert word.startswith(whose[function]), function
    # the owner's words quoted are in the records named, to the letter
    for words, record in (
        (
            "bowlines (26) and catharpins (31) accepted as baselines; the after-yards trim "
            "(24) and lying a-try (28) held until the trimming principles and the lying-to "
            "physics have been investigated",
            "docs/gates/gate-m3b.md",
        ),
        (
            "**Truth 18:** approved on the current tuning, the ratio as the truth",
            "docs/TechnicalSpec-M3.md",
        ),
        (
            "60. **A reply's prose is the person's own note, never a word in the world.** Owner,",
            "docs/DesignProposal.md",
        ),
    ):
        assert words in (ROOT / record).read_text(encoding="utf-8"), record
    # EVERY LINE'S WORDS WHOLE (the builder's reader, 2026-12-22: only a line's opening was
    # held, and five falsehoods written after it passed, "the owner rejected" among them):
    # why it is expected and by whose word, to the letter, by a digest of the two columns.
    # A line is changed here in the hash that changes it, on the lead's word.
    import hashlib

    whole = {
        "test_an_empty_reply_at_an_urgent_event_counts_and_words_end_the_count": "60f13a1ad3c35bff",
        "test_backing_and_filling_keeps_her_place_and_leaves_her_lying_to": "4cfb3b66b9621308",
        "test_truth_3_broad_reach_is_the_schooners_fastest_point": "468fe6a08c6c177c",
        "test_truth_11_wearing_loses_a_quarter_to_half_a_mile_to_leeward": "ccf9399a16484d7e",
        "test_truth_18_the_watch_and_all_hands_take_the_spec_times": "2066b47d4844fbbc",
        "test_truth_24_a_quarter_point_closer_or_a_quarter_knot_more": "10c661fb059a2613",
        "test_truth_26_about_half_a_point": "7b12199f60eb0cf0",
        "test_truth_28_lying_a_try_under_a_knot_and_a_half": "02b1d4d6f307a307",
        "test_truth_31_a_quarter_point_closer": "4768dfcf4f26575b",
        "test_truth_7b_100_old_the_officer_with_the_deck_went_below_and_kept_it": (
            "66e56885eb539e8c"
        ),
    }
    for system, _file, function, _reason, why, word in lines:
        digest = hashlib.sha256(f"{why}\t{word}".encode()).hexdigest()[:16]
        assert digest == ("08b7ebe1466f469d" if system == "win32" else whole[function]), function
    # and every quotation a line gives with its record is in that record (bold marks and
    # line breaks apart), read from the line and not from this test
    plain = {}
    for _system, _file, function, _reason, _why, word in lines:
        for quoted, record in re.findall(r'"([^"]+)" \((docs/[A-Za-z0-9_./-]+\.md)', word):
            if record not in plain:
                text = (ROOT / record).read_text(encoding="utf-8")
                plain[record] = " ".join(text.replace("*", "").split())
            assert " ".join(quoted.replace("*", "").split()) in plain[record], (function, quoted)
    assert sum(len(re.findall(r'"[^"]+" \(docs/', ln[5])) for ln in lines) >= 14
    those_named = [ln[2] for ln in lines if "no word of the owner's" in ln[5] or no_ruling in ln[5]]
    assert len(those_named) == 4, those_named  # what the lead names to the owner
    # the marks as the files have them
    files = sorted(
        f"tests/{f.name}"
        for f in (ROOT / "tests").glob("test_*.py")
        if re.search(r"\bxfail\b", f.read_text(encoding="utf-8"))
    )
    assert {"tests/test_agents.py", "tests/test_catalogue.py", "tests/test_known_truths.py"} < set(
        files
    )
    marks = census.marked_as_expected_to_fail(files)
    as_listed = set()
    for nodeid, reason, conditional, strict in marks:
        file, _, rest = nodeid.partition("::")
        module, function = file[:-3].replace("/", "."), rest.split("[")[0]
        assert strict, nodeid  # a failure expected loosely says nothing the day it passes
        system = [s for s, m, f, _ in listed if (m, f) == (module, function)]
        assert len(system) == 1, nodeid  # on the list, once
        assert (system[0] == "any") == (not conditional), nodeid
        as_listed.add((system[0], module, function, " ".join(reason.split())))
    assert as_listed == listed
    # a line with a part left out is refused by the tool that reads the list
    made = tmp_path / "xfails.tsv"
    head = "\t".join(census.XFAIL_COLUMNS) + "\n"
    good = ["any", "tests/test_a.py", "test_one", "a reason", "why; ends when mended", "whose"]
    made.write_text(head + "\t".join(good) + "\n", encoding="utf-8")
    assert census.meant_xfails(made) == {("any", "tests.test_a", "test_one", "a reason")}
    for at, bad in (
        (0, "everywhere"),
        (2, "*"),
        (3, " "),
        (4, "why, with no end said"),
        (4, ""),
        (5, " "),
    ):
        made.write_text(
            head + "\t".join(bad if i == at else part for i, part in enumerate(good)) + "\n",
            encoding="utf-8",
        )
        with pytest.raises(AssertionError):
            census.meant_xfails(made)


def test_the_shards_together_hold_the_expected_failures_to_their_list(tmp_path):
    """A test newly marked as expected to fail passed the shard's count and the closing job
    unsaid (the lead's reader, 2026-12-22). Every expected failure of the files is said by
    file and reason; the shards together refuse one that is not on the list, a listed one
    under other words or in another function, and a listed test of this system that ran
    and did not fail as expected (a loose mark the day its test passes); a shard alone
    says each and fails for none, as with the skips."""
    from xml.sax.saxutils import escape

    reason = next(r for _, m, f, r in census.meant_xfails() if f == OLD_COUNT)
    in_the_file = escape(reason, {'"': "&quot;"})
    agents = "tests/test_agents.py"
    names = sorted(census.collect_chosen("fast", "", [agents]))
    old = f"{agents}::{OLD_COUNT}"
    assert old in names

    def file(name: str, inside: dict[str, str]) -> str:
        cases = [
            ("tests.test_agents", escape(n.split("::")[1], {'"': "&quot;"}), inside.get(n, ""))
            for n in names
        ]
        return _junit(tmp_path / name, cases)

    only = ["--tier", "fast", "--only", agents, "--junit"]
    sound = file("sound.xml", {old: XFAILED.format(in_the_file)})
    # the reason by its words, however a file breaks its lines and spaces
    broken = file("broken.xml", {old: XFAILED.format(in_the_file.replace(" ", "\n  ", 4))})
    for words, made_so in (([], sound), (["--together"], sound), (["--together"], broken)):
        counted = _count(*words, *only, made_so)
        assert counted.returncode == 0, counted.stdout[-3000:] + counted.stderr[-2000:]
        assert "1 failed as expected on" in counted.stdout
        assert f"     1  tests.test_agents: {reason[:60]}" in counted.stdout
        assert "not on the list" not in counted.stdout
    for name, inside, says in (
        (
            "another test marked",
            {old: XFAILED.format(in_the_file), names[0]: XFAILED.format("a fault found today")},
            f"not on the list: {names[0].split('::')[1]}",
        ),
        (
            "another test under the listed test's own words",
            {old: XFAILED.format(in_the_file), names[0]: XFAILED.format(in_the_file)},
            f"not on the list: {names[0].split('::')[1]}",
        ),
        (
            "the listed test under other words",
            {old: XFAILED.format("another reason than the list's")},
            f"not on the list: {OLD_COUNT}",
        ),
        (
            "the listed test passed",
            {},
            "ran and did not fail as expected, by the listed reason:\n  tests.test_agents::"
            + OLD_COUNT,
        ),
        (
            "the listed test skipped",
            {old: '<skipped type="pytest.skip" message="why"/>'},
            "ran and did not fail as expected",
        ),
    ):
        made = file("made.xml", inside)
        together = _count("--together", *only, made)
        assert together.returncode != 0, (name, together.stdout[-3000:])
        assert says in together.stdout, (name, together.stdout[-3000:])
        assert "the expected failures are not the list's" in together.stdout, name
        assert "every test chosen" not in together.stdout, name
        alone = _count(*only, made)
        assert says in alone.stdout, (name, alone.stdout[-3000:])  # said by a shard too
        if "skipped" not in name:
            assert alone.returncode == 0, (name, alone.stdout[-3000:])
    # a line is its own system's: carried fault 88's four are Windows' alone, and the same
    # failure under the same words on another system is not on the list
    brig = "test_the_merchant_passage_at_seed_7_has_its_own_constants"
    words = next(r for _, m, f, r in census.meant_xfails() if f == brig)
    on_windows = _junit(
        tmp_path / "brig.xml", [("tests.test_known_truths", brig, XFAILED.format(words))]
    )
    rows, answered = census.xfails_by_file_and_reason([on_windows], system="win32")
    assert rows == [("tests.test_known_truths", words, 1, [])]
    assert answered == {("tests.test_known_truths", brig)}
    for system in ("linux", "darwin"):
        rows, answered = census.xfails_by_file_and_reason([on_windows], system=system)
        assert rows == [("tests.test_known_truths", words, 1, [brig])] and answered == set()
    # a listed function's name on a method of a class, or in a file of a folder below, is
    # not the listed test
    elsewhere = _junit(
        tmp_path / "elsewhere.xml",
        [
            ("tests.test_agents.TestOf", OLD_COUNT, XFAILED.format(in_the_file)),
            ("tests.below.test_agents", OLD_COUNT, XFAILED.format(in_the_file)),
        ],
    )
    rows, answered = census.xfails_by_file_and_reason([elsewhere], system="linux")
    assert answered == set() and sorted(n for row in rows for n in row[3]) == [OLD_COUNT] * 2
    # a line of another system, or of a test this run did not choose, wants no answer here;
    # a line that names no test of the suite is refused where the suite whole is counted
    rows = [(m, w, n, []) for m, w, n in [("tests.test_agents", reason, 1)]]
    assert rows  # (the shape `xfails_by_file_and_reason` gives)
    chosen = {old: "", "tests/test_known_truths.py::test_truth_77_x": ""}
    other = "linux" if sys.platform == "win32" else "win32"
    listed = {
        ("any", "tests.test_agents", OLD_COUNT, reason),
        (other, "tests.test_known_truths", "test_truth_77_x", "on another system"),
        ("any", "tests.test_catalogue", "test_not_chosen_here", "slow"),
        ("any", "tests.test_gone", "test_gone", "its test renamed"),
    }
    whole = {**chosen, "tests/test_catalogue.py::test_not_chosen_here[a]": ""}
    monkey = pytest.MonkeyPatch()
    try:
        monkey.setattr(census, "meant_xfails", lambda: listed)
        answered = {("tests.test_agents", OLD_COUNT)}
        assert census.xfail_lines_unanswered(chosen, whole, answered) == (
            ["tests.test_gone::test_gone"],
            [],
        )
        assert census.xfail_lines_unanswered(chosen, None, answered) == ([], [])
        assert census.xfail_lines_unanswered(chosen, whole, set()) == (
            ["tests.test_gone::test_gone"],
            [f"tests.test_agents::{OLD_COUNT}"],
        )
        assert census.xfail_lines_unanswered(chosen, whole, answered, system=other)[1] == [
            "tests.test_known_truths::test_truth_77_x"
        ]
    finally:
        monkey.undo()


def test_a_junit_file_that_was_never_written_fails_the_count(tmp_path):
    counted = _counted(tmp_path / "none.xml")
    assert counted.returncode != 0
    assert "no junit file" in (counted.stdout + counted.stderr)


def test_a_junit_file_cut_short_or_empty_is_refused_in_a_sentence(tmp_path):
    """The reader's, 2026-12-22: a cut or empty junit file was refused by a Python
    traceback. It is refused, by its name, in words, alone and among the shards' files."""
    sound = tmp_path / "junit-shard-0.xml"
    assert _run(sound).returncode == 0
    cut = tmp_path / "junit-shard-1.xml"
    for text in ("", sound.read_text(encoding="utf-8")[:400]):
        cut.write_text(text, encoding="utf-8")
        for words in ([str(cut)], ["--together", str(sound), str(cut)]):
            counted = _count("--tier", "fast", "--only", ONE, "--junit", *words[-2:], *words[:-2])
            said = counted.stdout + counted.stderr
            assert counted.returncode != 0, said[-2000:]
            assert "junit-shard-1.xml cannot be read (cut short or empty" in said, said[-2000:]
            assert "Traceback" not in said and "every test chosen" not in said, said[-2000:]


A_FLOOR = "AssertionError: 412 ticks a second\nassert 412.46789711830615 &gt;= 500.0"
A_FLOOR_OF_NO_CAP = (
    "AssertionError: 283 ticks a second under a cap of None\nassert 283.2 &gt;= 60.0"
)
A_CAPPED_FLOOR = (
    "AssertionError: 58 ticks a second under a cap of 12\nassert 58.4 &gt;= 60.0\n"
    " +  where 60.0 = &lt;module 'freesail.world.crews'&gt;.CREWED_FLOOR_TICKS_S"
)


def _pace_file(path, *cases: str) -> None:
    body = "".join(
        f'<testcase classname="tests.test_pace" name="test_{i}" time="1">{inner}</testcase>'
        for i, inner in enumerate(cases)
    )
    path.write_text(
        f'<testsuites><testsuite name="pytest" tests="{len(cases)}">{body}'
        "</testsuite></testsuites>",
        encoding="utf-8",
    )


def _pace_said(file, summary):
    summary.write_text("", encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(TOOL), "pace-summary", "--junit", str(file)],
        cwd=str(ROOT),
        env={**_clean(), "GITHUB_STEP_SUMMARY": str(summary)},
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )


def test_a_pace_runs_missed_floors_are_said_in_the_summary_and_fail_nothing(tmp_path):
    """The whole suite's pace job (the lead's ruling of 2026-12-21): a floor missed on a
    cloud runner is said, each by its test and the failure's words, in the log and in the
    job's summary, and alone it fails nothing: the words are a floor's as the pace tests
    write them (run 291's own, and the one with a cap named)."""
    junit = tmp_path / "junit-pace.xml"
    _pace_file(
        junit,
        "",
        f'<failure message="{A_FLOOR}">long text</failure>',
        f'<failure message="{A_CAPPED_FLOOR}">long text</failure>',
    )
    # truth 7-160's first miss names no cap (the builder's reader, 2026-12-22, by raising
    # its floors and running it: read as other words until the pattern took "None")
    no_cap = tmp_path / "no-cap.xml"
    _pace_file(no_cap, f'<failure message="{A_FLOOR_OF_NO_CAP}">long text</failure>')
    assert census.pace_summary(no_cap) == (
        1,
        [("test_0", "AssertionError: 283 ticks a second under a cap of None assert 283.2 >= 60.0")],
        [],
        [],
    )
    # Truth 7-160 measures both caps before it judges either, and names each one missed
    # (the lead's reader, 2026-12-22: a floor missed under the default cap ended the test
    # and the cap of twelve was never run); both missed is a floor missed, in its words.
    both = tmp_path / "both-caps.xml"
    _pace_file(
        both,
        '<failure message="AssertionError: 41 ticks a second under a cap of None and 58 ticks '
        'a second under a cap of 12\nassert 41.3 &gt;= 60.0">long text</failure>',
        '<failure message="AssertionError: 41 ticks a second under a cap of None and '
        'the convoy lost a ship\nassert 41.3 &gt;= 60.0">long text</failure>',
    )
    cases, floors, bands, other = census.pace_summary(both)
    assert [n for n, _ in floors] == ["test_0"] and [n for n, *_ in other] == ["test_1"]
    # The tests as the files have them: in each pace test the floor is the LAST thing
    # asserted, so that a floor missed hides no other check of the test (truth 51's
    # constants stood after its floor, and were never read on a runner that missed it).
    truths = (ROOT / "tests" / "test_known_truths.py").read_text(encoding="utf-8")
    assert (
        "    assert TICKS_PER_SECOND_HEADLESS / OWNER_TO_BUILD_RATIO > BUILD_MACHINE_MEASURED\n"
        '    assert best >= BUILD_MACHINE_FLOOR, f"{best:.0f} ticks a second"\n\n\n' in truths
    )
    the_160 = truths.split(
        "def test_truth_7_160_the_pace_with_the_convoy_of_six_under_the_cap_holds_truth_51s_floor",
        1,
    )[1].split("\n\n\n", 1)[0]
    assert the_160.count("        paces[cap] = best\n    assert list(paces) == [None, 12]\n") == 1
    # the least of the two paces is the one judged
    assert (
        the_160.count(
            "    best = min(missed.values()) if missed else min(paces.values())\n"
            "    assert best >= K.CREWED"
        )
        == 1
    )
    assert the_160.count("assert ") == 2 and the_160.rstrip().endswith(
        'f"{pace:.0f} ticks a second under a cap of {cap}" for cap, pace in missed.items()\n    )'
    )
    import ast

    # (the builder's reader: the first form read a test's top statements alone, so a floor
    # inside a loop with a check after it, truth 7-160's own old shape, passed; and a check
    # put after a band's assertion passed)
    last_of = {}
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        text = path.read_text(encoding="utf-8")
        if "ticks a second" not in text or path.name == "test_ran.py":
            continue
        for fn in ast.walk(ast.parse(text)):
            if not isinstance(fn, ast.FunctionDef) or not fn.name.startswith("test_"):
                continue
            last_of[fn.name] = ast.unparse(fn.body[-1])
            floors_in = [
                s
                for s in ast.walk(fn)
                if isinstance(s, ast.Assert) and "ticks a second" in ast.unparse(s)
            ]
            if floors_in:  # one floor, the test's own last statement, none nested
                assert floors_in == [fn.body[-1]], (path.name, fn.name)
    assert sum("ticks a second" in last for last in last_of.values()) >= 13
    # the bands' tests end at their band: the assertion, or the one call of the test that has it
    assert last_of[FILTERS] == "assert ruled >= 0.7 * free, (ruled, free)"
    assert last_of[OBSERVER].startswith("assert view >= hers, ")
    assert last_of[FILTERS_TRUTH] == f"{FILTERS}()"
    cases, floors, bands, other = census.pace_summary(junit)
    assert (cases, bands, other) == (3, [], [])
    assert floors == [
        ("test_1", "AssertionError: 412 ticks a second assert 412.46789711830615 >= 500.0"),
        (
            "test_2",
            "AssertionError: 58 ticks a second under a cap of 12 assert 58.4 >= 60.0 + where "
            "60.0 = <module 'freesail.world.crews'>.CREWED_FLOOR_TICKS_S",
        ),
    ]
    summary = tmp_path / "summary.md"
    said = _pace_said(junit, summary)
    assert said.returncode == 0, said.stdout[-1000:] + said.stderr[-1000:]
    for word in (
        "2 of 3 missed their floor",
        "`test_1`: AssertionError: 412 ticks",
        "nothing waits",
    ):
        assert word in said.stdout and word in summary.read_text(encoding="utf-8"), word
    assert "red" not in said.stdout
    # and none missed is green and says so
    _pace_file(junit, "", "")
    said = _pace_said(junit, summary)
    assert said.returncode == 0 and "0 of 2 missed their floor" in said.stdout


A_RATIO = "AssertionError: (412.3456, 700.9876)\nassert 412.3456 &gt;= (0.7 * 700.9876)"
A_VIEW = (
    "AssertionError: the observer's world 300 against the frigate's 320\nassert 300.12 &gt;= 320.5"
)
FILTERS = "test_the_filters_cost_measured_with_three_stations_seated"
FILTERS_TRUTH = "test_truth_7_386_the_filters_cost_with_three_stations_seated_is_within_a_fifth"
OBSERVER = (
    "test_truth_7_334_the_observers_world_costs_no_more_than_the_same_world_with_a_frigate_in_it"
)


def test_a_band_missed_between_two_paces_of_one_run_is_said_and_fails_nothing(tmp_path):
    """The lead's ruling of 2026-12-22: the two pace tests that compare two paces measured
    in the one run are floors of their own kind. A band missed there is a miss of pace:
    said in the summary by name, and not red. It is known by the test's own function and
    its assertion's own words together (as pytest writes them: tried on the two assertions
    as they stand), so that the same words in another test, another's words in these, and
    anything else in these (an error, a skip, a failure in other words) are red."""
    import re

    assert census.BAND_TESTS == {
        FILTERS: "the_filters_cost",
        FILTERS_TRUTH: "the_filters_cost",
        OBSERVER: "the_observers_world",
    }
    # the tests and their assertions as the files have them: a test renamed or an
    # assertion worded anew fails here, in the hash that does it
    knowledge = (ROOT / "tests" / "test_knowledge.py").read_text(encoding="utf-8")
    truths = (ROOT / "tests" / "test_known_truths.py").read_text(encoding="utf-8")
    assert f"@pytest.mark.pace\ndef {FILTERS}():" in knowledge
    assert knowledge.count("    assert ruled >= 0.7 * free, (ruled, free)\n") == 1
    assert re.search(rf"def {FILTERS_TRUTH}\(\):\n(?:    .*\n|\n)*?    {FILTERS}\(\)\n", truths)
    body = truths.split(f"def {OBSERVER}(", 1)[1].split("\ndef test_", 1)[0]
    assert (
        body.count(
            "    assert view >= hers, "
            "f\"the observer's world {view:.0f} against the frigate's {hers:.0f}\"\n"
        )
        == 1
        and body.count("    assert view ") == 1
    )

    def case(name: str, inner: str, classname: str = "tests.test_x") -> str:
        return f'<testcase classname="{classname}" name="{name}" time="1">{inner}</testcase>'

    def said_of(*cases: str):
        junit = tmp_path / "junit-pace.xml"
        junit.write_text(
            f'<testsuites><testsuite name="pytest" tests="{len(cases)}">{"".join(cases)}'
            "</testsuite></testsuites>",
            encoding="utf-8",
        )
        return census.pace_summary(junit), _pace_said(junit, tmp_path / "summary.md")

    ratio, view = (
        f'<failure message="{A_RATIO}">x</failure>',
        f'<failure message="{A_VIEW}">x</failure>',
    )
    floor = f'<failure message="{A_FLOOR}">x</failure>'
    # the three by their names, one of them as a test in a group is written; a floor beside
    (cases, floors, bands, other), said = said_of(
        case(FILTERS, ratio),
        case("day", ratio, f"tests.test_known_truths.{FILTERS_TRUTH}@test_known_truths.py"),
        case(OBSERVER, view),
        case("test_a_floor", floor),
        case("test_passed", ""),
    )
    assert (cases, other) == (5, []) and [n for n, _ in floors] == ["test_a_floor"]
    assert [n for n, _ in bands] == [FILTERS, FILTERS_TRUTH, OBSERVER]
    assert said.returncode == 0, said.stdout[-2000:]
    summary = (tmp_path / "summary.md").read_text(encoding="utf-8")
    for text in (said.stdout, summary):
        assert "1 of 5 missed their floor" in text
        assert "3 missed a band between two paces measured in the one run" in text
        # the two paces of each miss, the share, the band's figure and its lower edge
        assert (
            f"- `{OBSERVER}`: 300 ticks a second against 320, 0.94 of it "
            "(the band 1, red below 0.5)" in text
        )
        assert (
            f"- `{FILTERS}`: 412 ticks a second against 701, 0.59 of it "
            "(the band 0.7, red below 0.35)" in text
        )
        assert "the job is red" not in text
    # BELOW A LOWER EDGE A BAND MISSED IS RED (the lead's second ruling of 2026-12-22: both
    # paces come from the one run, so a band far missed more likely means the game changed;
    # the reader forced one down to a fiftieth and the job stayed green). The edges are half
    # each band's figure; at the edge it is said and green, a hair under it red, by name
    # and with the two paces.
    assert census.BAND_EDGES == {"the_filters_cost": (0.7, 0.35), "the_observers_world": (1.0, 0.5)}

    def a_ratio(ruled: float, free: float) -> str:
        return (
            f'<failure message="AssertionError: ({ruled}, {free})\n'
            f'assert {ruled} &gt;= (0.7 * {free})">x</failure>'
        )

    def a_view(view: int, hers: int) -> str:
        return (
            f"<failure message=\"AssertionError: the observer's world {view} against the "
            f"frigate's {hers}\nassert {view}.2 &gt;= {hers}.4\">x</failure>"
        )

    for name, inner, edge in (
        (FILTERS, a_ratio(350.0, 1000.0), "at"),
        (FILTERS, a_ratio(349.9, 1000.0), "under"),
        (FILTERS, a_ratio(14.0, 700.0), "under"),  # the reader's fiftieth
        (FILTERS_TRUTH, a_ratio(100.0, 700.0), "under"),
        (FILTERS, a_ratio(0.0, 0.0), "under"),
        (OBSERVER, a_view(160, 320), "at"),
        (OBSERVER, a_view(159, 320), "under"),
        # judged on the figures compared, not the rounded ones said: 159.6 against 319.9
        (
            OBSERVER,
            "<failure message=\"AssertionError: the observer's world 160 against the "
            "frigate's 320\nassert 159.6 &gt;= 319.9\">x</failure>",
            "under",
        ),
        (OBSERVER, a_view(6, 320), "under"),
    ):
        (cases, floors, bands, other), said = said_of(case(name, inner), case("test_passed", ""))
        if edge == "at":
            assert [n for n, _ in bands] == [name] and other == [], (name, inner)
            assert said.returncode == 0 and "the job is red" not in said.stdout, (name, inner)
        else:
            assert (floors, bands) == ([], []), (name, inner)
            assert [(n, what) for n, what, _ in other] == [
                (name, "a band missed below its lower edge")
            ], (name, inner)
            assert said.returncode == 1 and "the job is red" in said.stdout, (name, inner)
            assert f"`{name}`: a band missed below its lower edge: " in said.stdout
            assert "ticks a second against" in said.stdout and "red below" in said.stdout
    (_, _, _, other), said = said_of(case(FILTERS, a_ratio(14.0, 700.0)))
    assert "14 ticks a second against 700, 0.02 of it (the band 0.7, red below 0.35)" in said.stdout
    # A BAND THAT HELD IS WRITTEN DOWN WITH ITS TWO PACES, from what its test prints (the
    # pace job keeps a passed test's output in the junit file): the record an edge is set
    # from, which no run kept before. The prints are the tests' own, as the files have them.
    assert (
        knowledge.count(
            '    print(f"three stations seated: knowledge place {ruled:.0f} ticks a second; '
            'all {free:.0f}")\n'
        )
        == 1
    )
    assert (
        body.count(
            'the Channel observed {view:.0f}; "\n'
            '        f"the same Channel with the frigate at the view {hers:.0f}"\n'
        )
        == 1
    )
    (cases, floors, bands, other), said = said_of(
        case(
            FILTERS,
            "<system-out>three stations seated: knowledge place 564 ticks a second; "
            "all 535\n</system-out>",
        ),
        case(
            OBSERVER,
            "<system-out>the frigate alone 526 ticks a second; the Channel observed 670; the "
            "same Channel with the frigate at the view 352\n</system-out>",
        ),
        case(
            "test_another",
            "<system-out>the Channel observed 1; the same Channel with the "
            "frigate at the view 9</system-out>",
        ),
    )
    assert (cases, floors, bands, other) == (3, [], [], []) and said.returncode == 0
    assert "The bands that held, as measured:" in said.stdout
    assert f"- `{FILTERS}`: 564 ticks a second against 535, 1.05 of it (the band 0.7" in said.stdout
    assert f"- `{OBSERVER}`: 670 ticks a second against 352, 1.90 of it (the band 1" in said.stdout
    assert "test_another`: 1 ticks" not in said.stdout
    # a band that failed is not written among those that held, whatever it printed
    (_, _, bands, _), said = said_of(
        case(
            FILTERS,
            a_ratio(400.0, 700.0) + "<system-out>three stations seated: knowledge place 400 "
            "ticks a second; all 700\n</system-out>",
        )
    )
    assert [n for n, _ in bands] == [FILTERS] and "The bands that held" not in said.stdout
    # and red: a band's words in a test that is not its own, the other band's words, other
    # words in a band's test, a floor's comparison of two, and an error or a skip there
    for name, inner in (
        ("test_another", ratio),
        ("test_another", view),
        (FILTERS, view),
        (OBSERVER, ratio),
        (OBSERVER, '<failure message="AssertionError: assert observed.is_observer">x</failure>'),
        (FILTERS, '<failure message="AssertionError: (1.0, 2.0)\nassert 1.0 == 2.0">x</failure>'),
        (FILTERS, f'<error message="{A_RATIO}">x</error>'),
        (FILTERS, f'{ratio}<error message="teardown broke"/>'),
        (OBSERVER, '<skipped type="pytest.skip" message="why"/>'),
    ):
        (cases, floors, bands, other), said = said_of(case(name, inner), case("test_passed", ""))
        assert (floors, bands) == ([], []) and [n for n, *_ in other][0] == name, (name, inner)
        assert said.returncode == 1 and "the job is red" in said.stdout, (name, inner)


def test_a_pace_run_is_red_for_anything_but_a_missed_floor(tmp_path):
    """The lead's ruling of 2026-12-22 (the reader's made result files: one crash, all
    sixteen dead at an import, all sixteen skipped, each time both steps green and the
    summary "1 of 16 missed", "16 of 16 missed", "0 of 16 missed"): the pace tests hold
    more than speed and run in no other job. A skip, an error, a failure whose words are
    not a floor's, and no test run each fail the step, by name and in the summary, with
    the floors missed beside them still said as floors."""
    summary = tmp_path / "summary.md"
    junit = tmp_path / "junit-pace.xml"
    floor = f'<failure message="{A_FLOOR}">long text</failure>'
    cut = tmp_path / "cut.xml"
    cut.write_text("<testsuites><testsuite", encoding="utf-8")  # a file cut short
    for name, cases, words in (
        ("a skip", ['<skipped type="pytest.skip" message="no browser"/>'], "skipped: no browser"),
        (
            "an expected failure",
            ['<skipped type="pytest.xfail" message="known"/>'],
            "`test_2`: skipped: known",
        ),
        (
            "an error at the import",
            ['<error message="ImportError: no module named freesail"/>'],
            "`test_2`: an error: ImportError",
        ),
        (
            "a failure in other words",
            ['<failure message="AssertionError: assert 11 == 12">long</failure>'],
            "`test_2`: failed in other words than a floor's: AssertionError: assert 11 == 12",
        ),
        (
            "a floor's first words and no comparison after them",
            ['<failure message="AssertionError: 5 ticks a second and the day is lost">x</failure>'],
            "`test_2`: failed in other words than a floor's: AssertionError: 5 ticks",
        ),
        (
            "words that only hold a floor's inside them",
            [f'<failure message="RuntimeError: the world fell; {A_FLOOR}">long</failure>'],
            "`test_2`: failed in other words than a floor's: RuntimeError",
        ),
        (
            "an error, in a fixture, that says a floor's words",
            [f'<error message="{A_FLOOR}">long</error>'],
            "`test_2`: an error: AssertionError: 412 ticks a second",
        ),
        (
            "a floor missed and then an error in its teardown",
            [f'{floor}<error message="teardown broke"/>'],
            "`test_2`: an error: teardown broke",
        ),
        ("a file never written", None, "wrote no junit file"),
        ("a file cut short", "cut", "cannot be read"),
        ("a file of no case", [], "holds no case"),
    ):
        file = junit
        if cases is None:
            file = tmp_path / "none.xml"
        elif cases == "cut":
            file = cut
        elif cases:
            _pace_file(junit, "", floor, *cases)
        else:
            _pace_file(junit)
        said = _pace_said(file, summary)
        assert said.returncode == 1, (name, said.stdout[-1000:], said.stderr[-1000:])
        both = (said.stdout, summary.read_text(encoding="utf-8"))
        for text in both:
            assert words in text and "the job is red" in text, (name, text)
            if isinstance(cases, list) and cases:
                assert "1 of 3 missed their floor" in text, (name, text)
                assert "`test_1`: AssertionError: 412 ticks a second" in text, (name, text)
    # every test dead at its import, and every test skipped (the reader's two files)
    for inner, count in (
        ('<error message="ImportError: boom"/>', "an error"),
        ('<skipped type="pytest.skip" message="why"/>', "skipped"),
    ):
        _pace_file(junit, *([inner] * 16))
        said = _pace_said(junit, summary)
        assert said.returncode == 1 and "0 of 16 missed their floor" in said.stdout
        assert said.stdout.count(f": {count}: ") == 16, said.stdout
