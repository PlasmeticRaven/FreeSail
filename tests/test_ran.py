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


def _junit(path: Path, cases: list[tuple[str, str]], ran: int | None = None) -> str:
    body = "".join(f'<testcase classname="{c}" name="{n}" time="0.1"/>' for c, n in cases)
    tests = len(set(cases)) if ran is None else ran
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
    assert census.ran_against_chosen(chosen, [whole]) == ([], [], [], 3)
    # a test left out, by whatever road
    less = _junit(tmp_path / "less.xml", [a, c])
    assert census.ran_against_chosen(chosen, [less]) == (
        ["tests/test_a.py::test_two[x-1]"],
        [],
        [],
        2,
    )
    # nothing run at all
    none = _junit(tmp_path / "none.xml", [])
    assert census.ran_against_chosen(chosen, [none]) == (sorted(chosen), [], [], 0)
    # a test the collection did not choose
    more = _junit(tmp_path / "more.xml", [a, b, c, ("tests.test_z", "test_other")])
    assert census.ran_against_chosen(chosen, [more])[1] == ["tests.test_z::test_other"]
    # the shards together: each test in one file; one in two files was run twice
    first, second = _junit(tmp_path / "s0.xml", [a, b]), _junit(tmp_path / "s1.xml", [c])
    assert census.ran_against_chosen(chosen, [first, second]) == ([], [], [], 3)
    again = _junit(tmp_path / "s2.xml", [b, c])
    assert census.ran_against_chosen(chosen, [first, again])[2] == [
        "tests/test_a.py::test_two[x-1]"
    ]
    # twice in one file is one test (a second case for a teardown that failed)
    doubled = _junit(tmp_path / "doubled.xml", [a, a, b, c])
    assert census.ran_against_chosen(chosen, [doubled]) == ([], [], [], 4)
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


def test_a_junit_file_that_was_never_written_fails_the_count(tmp_path):
    counted = _counted(tmp_path / "none.xml")
    assert counted.returncode != 0
    assert "no junit file" in (counted.stdout + counted.stderr)


def test_a_pace_runs_misses_are_said_in_the_summary_and_fail_nothing(tmp_path):
    """The whole suite's pace job (the lead's ruling of 2026-12-21): a floor missed on a
    cloud runner is said, each by its test and the failure's words, in the log and in the
    job's summary, and the step that says them never fails; a file never written is said
    too. What fails the job is the count, held above."""
    junit = tmp_path / "junit-pace.xml"
    junit.write_text(
        '<testsuites><testsuite name="pytest" tests="3">'
        '<testcase classname="tests.test_pace" name="test_a_floor_held" time="1"/>'
        '<testcase classname="tests.test_pace" name="test_a_floor_missed" time="1">'
        '<failure message="assert 498.2 &gt;= 580: ticks a second">long text</failure></testcase>'
        '<testcase classname="tests.test_pace" name="test_one_that_broke" time="1">'
        '<error message="boom"/></testcase>'
        "</testsuite></testsuites>",
        encoding="utf-8",
    )
    assert census.pace_summary(junit) == (
        3,
        [
            ("test_a_floor_missed", "assert 498.2 >= 580: ticks a second"),
            ("test_one_that_broke", "boom"),
        ],
    )
    summary = tmp_path / "summary.md"
    cut = tmp_path / "cut.xml"
    cut.write_text("<testsuites><testsuite", encoding="utf-8")  # a file cut short
    for file, words in (
        (junit, ["2 of 3 missed", "`test_a_floor_missed`: assert 498.2 >= 580", "nothing waits"]),
        (tmp_path / "none.xml", ["wrote no junit file"]),
        (cut, ["cannot be read"]),
    ):
        summary.write_text("", encoding="utf-8")
        said = subprocess.run(
            [sys.executable, str(TOOL), "pace-summary", "--junit", str(file)],
            cwd=str(ROOT),
            env={**_clean(), "GITHUB_STEP_SUMMARY": str(summary)},
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        assert said.returncode == 0, said.stderr[-1000:]
        for word in words:
            assert word in said.stdout and word in summary.read_text(encoding="utf-8"), word
