"""The whole-suite workflow's guard against a browser test that skipped (package 128, step 3):
`python tools/test_census.py browser-skips` fails a shard whose junit file shows any skip in a
test file that names Playwright. It counts skips in those files and does not read their words:
the first guard looked for two phrases, and a skip worded otherwise ("this Chromium gives no
WebGL2"), or a module skipped whole at its import, passed it in silence (the lead's reader)."""

from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "test_census.py"


def _tool():
    spec = importlib.util.spec_from_file_location("test_census_tool", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _junit(path: Path, cases: list[tuple[str, str, str]]) -> Path:
    """A junit file of cases (class name, name, and what is inside the case)."""
    body = "".join(
        f'<testcase classname="{cls}" name="{name}" time="0.1">{inside}</testcase>'
        for cls, name, inside in cases
    )
    path.write_text(
        f'<?xml version="1.0" encoding="utf-8"?><testsuites><testsuite name="pytest">{body}'
        "</testsuite></testsuites>",
        encoding="utf-8",
    )
    return path


SKIP = '<skipped type="pytest.skip" message="{}">where</skipped>'
XFAIL = '<skipped type="pytest.xfail" message="carried">where</skipped>'

CLEAN = [
    ("tests.test_ship_gl", "test_a_pose", ""),
    ("tests.test_known_truths", "test_truth_11", XFAIL),  # an expected failure is no skip
    ("tests.test_known_truths@test_known_truths.py::day", "test_truth_18", XFAIL),
    # a skip in a file that wants no browser is not this guard's
    ("tests.test_hull_brig", "test_no_figure_moved", SKIP.format("no base commit here")),
]


def test_the_files_that_want_a_browser_are_found_by_reading():
    stems = _tool().browser_files(ROOT / "tests")
    assert {
        "test_browser_probe",
        "test_harbour",
        "test_known_truths",
        "test_pictures",
        "test_ship_gl",
        "test_ship_gl_depth",
    } <= set(stems)
    assert "test_hull_brig" not in stems and "conftest" not in stems


def test_a_file_that_names_the_browser_with_a_capital_alone_is_found(tmp_path):
    (tmp_path / "test_named_with_a_capital.py").write_text(
        "# wants Playwright's browser through another file's fixture\n", encoding="utf-8"
    )
    (tmp_path / "test_wants_none.py").write_text("# sails a ship\n", encoding="utf-8")
    assert _tool().browser_files(tmp_path) == ["test_named_with_a_capital"]


def test_a_skip_in_a_browser_tests_file_is_found_whatever_its_words(tmp_path):
    tool = _tool()
    stems = tool.browser_files(ROOT / "tests")
    assert tool.browser_skips(_junit(tmp_path / "clean.xml", CLEAN), stems) == []
    for cls, name, words in (
        ("tests.test_harbour", "test_in_the_browser_x", "no browser for Playwright here: x"),
        ("tests.test_ship_gl", "test_a_pose", "this Chromium gives no WebGL2"),
        ("tests.test_ship_gl_depth", "test_the_nearest", "Chromium is not available to x"),
        ("tests.test_known_truths", "test_truth_7_448", "words nobody has written yet"),
        # a test in a group: the class name carries the group's suffix after an @
        ("tests.test_pictures.test_the_door@test_pictures.py::game", "x", "anything"),
        # a module skipped whole at its import: no class name, its dotted name as its name
        ("", "tests.test_pictures", "could not import 'playwright.sync_api'"),
    ):
        junit = _junit(tmp_path / "one.xml", [*CLEAN, (cls, name, SKIP.format(words))])
        found = tool.browser_skips(junit, stems)
        assert len(found) == 1 and found[0][1] == words, (cls, name)


def test_the_skips_meant_are_the_lists_by_their_words_and_their_system_alone(tmp_path):
    """Carried faults 145 and 146: the skips that are meant are a list kept in the repository
    (tests/skips-meant.tsv), each by its system, its file, its function and its exact words.
    The browser's guard lets those by in a file that names Playwright, and names them;
    nothing else is let by, and they are not on another system or under other words."""
    tool = _tool()
    stems = tool.browser_files(ROOT / "tests")
    words = "the trial's launcher is bash"
    shebang = "the stub is a script with a shebang, which this platform does not run"
    # the list, whole: fourteen lines, Windows' alone: the downloads' two, and the outside
    # door's twelve by name, which are the tests that take its stand-in (the lead's ruling
    # of 2026-12-18: by name, so that a thirteenth skipping by the same words fails)
    import ast

    door = ast.parse((ROOT / "tests" / "test_outside_door.py").read_text(encoding="utf-8"))
    stood_in = [
        f.name
        for f in door.body
        if isinstance(f, ast.FunctionDef)
        and f.name.startswith("test_")
        and any(a.arg == "seated" for a in f.args.args)
    ]
    assert len(stood_in) == 12
    assert tool.meant_skips() == {
        ("win32", "tests.test_downloads", f"test_truth_7_807_the_smoke_test_{rest}", words)
        for rest in ("touches_nothing_of_a_persons", "never_drives_a_game_not_its_own")
    } | {("win32", "tests.test_outside_door", name, shebang) for name in stood_in}
    # the rule at the list's head, as far as a test can hold it: no line for want of a
    # browser or of the commit the hulls' tests read; each by a function's name; each
    # saying why and what would end it; and the rule itself written there
    for _, _, function, reason in tool.meant_skips():
        assert re.fullmatch(r"test_\w+", function), function
        assert not re.search(r"browser|playwright|chromium|webgl", reason, re.I), reason
        assert not re.search(r"f5be9110|base commit|git has no|clone|checkout|history", reason)
    text = tool.MEANT_SKIPS.read_text(encoding="utf-8")
    assert "NO LINE IS ADDED\n# WITHOUT THE OWNER'S WORD" in text
    assert "No line may be a skip for want of a browser, or\n# for want of the commit" in text
    assert "never a whole file" in text and "what would end it" in text
    lines = [ln.split("\t") for ln in text.splitlines() if ln and ln[0] != "#"][1:]
    assert len(lines) == 14 and all(len(ln) == 5 and "ends" in ln[4] for ln in lines)
    # a line for a whole file is refused by the tool that reads the list
    whole_file = tmp_path / "skips.tsv"
    whole_file.write_text(
        "system\tfile\tfunction\treason\twhy\n"
        f"win32\ttests/test_outside_door.py\t*\t{shebang}\tany of the file; ends never\n",
        encoding="utf-8",
    )
    with pytest.raises(AssertionError):
        tool.meant_skips(whole_file)
    # the marks are in the file as the list has them: the two tests, skipped on Windows
    source = (ROOT / "tests" / "test_downloads.py").read_text(encoding="utf-8")
    mark = f'@pytest.mark.skipif(sys.platform.startswith("win"), reason="{words}")\n'
    marked = [re.search(r"^def (\w+)", after, re.M).group(1) for after in source.split(mark)[1:]]
    assert sorted(marked) == sorted(
        f for _, m, f, _ in tool.meant_skips() if m == "tests.test_downloads"
    )
    assert f'pytest.skip("{shebang}")' in (ROOT / "tests" / "test_outside_door.py").read_text(
        encoding="utf-8"
    )
    one = "test_truth_7_807_the_smoke_test_never_drives_a_game_not_its_own[begun after the look]"
    two = "test_truth_7_807_the_smoke_test_touches_nothing_of_a_persons"
    file = _junit(
        tmp_path / "windows.xml",
        [
            *CLEAN,
            ("tests.test_downloads", one, SKIP.format(words)),
            ("tests.test_downloads", two, SKIP.format(words)),
        ],
    )
    meant: list = []
    assert tool.browser_skips(file, stems, system="win32", meant=meant) == []
    assert [name for name, _ in meant] == [
        f"tests.test_downloads::{one}",
        f"tests.test_downloads::{two}",
    ]
    assert len(tool.browser_skips(file, stems, system="linux")) == 2  # not on Linux
    for cls, name, why in (
        ("tests.test_downloads", two, "no browser for Playwright here"),  # other words
        ("tests.test_downloads", "test_another_of_the_file", words),  # another test
        ("tests.test_harbour", two, words),  # another file
    ):
        other = _junit(tmp_path / "other.xml", [*CLEAN, (cls, name, SKIP.format(why))])
        assert len(tool.browser_skips(other, stems, system="win32")) == 1, (cls, name, why)


def test_the_guard_as_the_workflow_runs_it_passes_a_clean_file_and_fails_a_skip(tmp_path):
    clean = _junit(tmp_path / "clean.xml", CLEAN)
    skipped = _junit(
        tmp_path / "skipped.xml",
        [*CLEAN, ("tests.test_ship_gl", "test_a_pose", SKIP.format("no WebGL2"))],
    )

    def run(junit: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(TOOL), "browser-skips", "--junit", str(junit)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )

    ok, bad = run(clean), run(skipped)
    assert ok.returncode == 0 and "no test skipped" in ok.stdout
    assert bad.returncode != 0
    assert "skipped in a browser test's file: tests.test_ship_gl::test_a_pose" in bad.stdout
    workflow = (ROOT / ".github" / "workflows" / "whole-suite.yml").read_text("utf-8")
    assert "python tools/test_census.py browser-skips --junit junit-shard-" in workflow
