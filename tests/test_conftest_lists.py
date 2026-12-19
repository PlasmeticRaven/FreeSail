"""Every name in `tests/conftest.py`'s lists is a test, or a fixture, its file defines (package
90, the tartane's merge; the reader of 9135d066).

`SLOW_TESTS`, `EVERY_HULL_TESTS` and `EVERY_SCENARIO_TESTS` name tests by `file.py::name`, and
`DAY_FIXTURES` names fixtures by their file. A name that no longer matches is silent: the test it
meant loses its mark, so a slow test runs in the fast tier, or a test over every hull is not run
by `--slow -m every_hull`. The tartane's merge of the engine's part (9135d066) kept three of her
branch's every-hull names where the engine's guards had replaced them, and those three guards
lost their mark. Each name is read here against its file's syntax tree, not against the items
collected, so running a subset of files never trips it."""

from __future__ import annotations

import ast
import importlib
import os
import re
from functools import cache
from pathlib import Path

TESTS = Path(__file__).resolve().parent
NODE = re.compile(r"^(?P<file>[\w/]+\.py)::(?P<name>[^\[]+)(?P<params>\[.*\])?$")

# The lists' marks are matched by the name without its parameters (`pytest_collection_modify
# items`), so a parameter in one of these never matches; `SLOW_TESTS` takes either.
NO_PARAMETERS = ("EVERY_HULL_TESTS", "EVERY_SCENARIO_TESTS")

# The names declared dead and carried: none. Four of the trunk's own `SLOW_TESTS` were declared
# here at the tartane's merge (two of tests/test_orders_m4a.py, one each of tests/test_rollup.py
# and tests/test_standing.py: their tests renamed when the well's order left the starter book
# and the server's speed went to a thousand); package 128's third step struck the entries from
# conftest.py and the names from here. A name newly dead fails; none is excused.
CARRIED_DEAD: frozenset[str] = frozenset()


def _conftest():
    return importlib.import_module("tests.conftest")


def _lists() -> dict[str, frozenset[str]]:
    """Every list of node ids in conftest.py, found by what it holds (a set, list or tuple of
    strings, at least one a node id), so that a list added later is read too."""
    found = {}
    for key, value in vars(_conftest()).items():
        if (
            isinstance(value, (set, frozenset, list, tuple))
            and value
            and all(isinstance(v, str) for v in value)
            and any(NODE.match(v) for v in value)
        ):
            found[key] = frozenset(value)
    return found


@cache
def _tree(file: str) -> ast.Module | None:
    path = TESTS / file
    return ast.parse(path.read_text(encoding="utf-8")) if path.is_file() else None


@cache
def _defined(file: str) -> frozenset[str]:
    """The names a test file binds at its top level (its functions, `Class::method`, names it
    assigns or imports): what pytest may collect from it."""
    tree = _tree(file)
    if tree is None:
        return frozenset()
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            names.add(node.name)
        elif isinstance(node, ast.ClassDef):
            names.update(
                f"{node.name}::{m.name}"
                for m in node.body
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
            )
        elif isinstance(node, ast.Assign):
            names.update(t.id for t in node.targets if isinstance(t, ast.Name))
        elif isinstance(node, ast.ImportFrom):
            names.update(a.asname or a.name for a in node.names)
    return frozenset(names)


@cache
def _fixtures(file: str) -> frozenset[str]:
    """The fixtures a test file defines at its top level, by their names as pytest knows them."""
    tree = _tree(file)
    if tree is None:
        return frozenset()
    names: set[str] = set()
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in node.decorator_list:
            call = decorator if isinstance(decorator, ast.Call) else None
            if not ast.unparse(call.func if call else decorator).endswith("fixture"):
                continue
            name = node.name
            for keyword in call.keywords if call else []:
                if keyword.arg == "name" and isinstance(keyword.value, ast.Constant):
                    name = keyword.value.value
            names.add(name)
    return frozenset(names)


def _dead(key: str, names: frozenset[str]) -> set[str]:
    dead = set()
    for value in names:
        node = NODE.match(value)
        if node is None or node["name"] not in _defined(node["file"]):
            dead.add(value)
        elif node["params"] and key in NO_PARAMETERS:
            dead.add(value)
    return dead


def test_the_lists_of_node_ids_are_found_in_conftest():
    """The finder reads the three lists the tiers and marks are made from, each with names."""
    lists = _lists()
    assert {"SLOW_TESTS", "EVERY_HULL_TESTS", "EVERY_SCENARIO_TESTS"} <= set(lists), sorted(lists)
    assert all(lists[k] for k in ("SLOW_TESTS", "EVERY_HULL_TESTS", "EVERY_SCENARIO_TESTS"))


def test_every_name_in_conftests_lists_is_a_test_its_file_defines():
    """Each `file.py::name` in every list of conftest.py names a function its file defines (a
    parameter after it, `[...]`, names that test's cases, and only `SLOW_TESTS` reads one); none
    is dead but the trunk's four declared in `CARRIED_DEAD`. Old, before the reader of 9135d066:
    nothing checked them, and the merge's three dead every-hull names went unseen."""
    dead = {value for key, names in _lists().items() for value in _dead(key, names)}
    assert dead - CARRIED_DEAD == set(), sorted(dead - CARRIED_DEAD)
    assert CARRIED_DEAD - dead == set(), sorted(CARRIED_DEAD - dead)


def test_every_day_fixture_is_a_fixture_its_file_defines():
    """Each fixture `DAY_FIXTURES` names for a file is a fixture that file defines, so that a
    test reading it is marked slow."""
    missing = {
        f"{file}::{name}"
        for file, names in _conftest().DAY_FIXTURES.items()
        for name in names
        if name not in _fixtures(file)
    }
    assert missing == set(), sorted(missing)


def _whole_run() -> dict:
    """The environment for a run this file starts: this one's, less what would make the
    child a part of a run (on a cloud shard `FREESAIL_SHARD` is set, and a child that kept
    it ran a third of its tests: both tests below failed so on their first cloud check)."""
    return {k: v for k, v in os.environ.items() if k not in ("FREESAIL_SHARD", "PYTEST_ADDOPTS")}


def test_the_tests_with_a_limit_of_their_own_are_named_whole_and_given_it(tmp_path):
    """The cloud ends a test at an hour (`--timeout 3600`), and on Windows that ends its
    worker and the shard (run 50387033336: the long passage at 62 minutes, 2,599 tests not
    run). The tests with a longer limit are a list in conftest.py with the reason for each,
    never a mark in a test's file: each entry a whole node id that its file defines, its
    limit above the hour and no more than four; and the limit reaches the test as the
    timeout's own mark, which the run's `--timeout` does not override."""
    import subprocess
    import sys

    conftest = importlib.import_module("tests.conftest")
    limits = conftest.LONG_LIMITS_S
    long_passage = (
        "test_trials_144.py::test_truth_7_923_every_situation_runs_to_its_end_twice_the_same"
        "[long-passage-rules]"
    )
    fake = long_passage.replace("rules", "fake")
    # the list whole: the long passage under each of its two captains, two hours each
    assert limits == {long_passage: 7200.0, fake: 7200.0}
    for entry, limit in limits.items():
        node = NODE.match(entry)
        assert node is not None and node["name"] in _defined(node["file"]), entry
        assert node["params"], entry  # a case by name, not a function's every case
        assert 3600.0 < limit <= 4 * 3600.0, (entry, limit)
    assert conftest.long_limit_s("tests/" + long_passage) == 7200.0
    assert conftest.long_limit_s("tests/" + fake) == 7200.0
    errand = long_passage.replace("long-passage", "errand")
    assert conftest.long_limit_s("tests/" + errand) is None
    # no test file gives itself a limit: the list is the one place
    marked = [
        file.name
        for file in sorted(TESTS.glob("test_*.py"))
        if "mark.timeout" in file.read_text(encoding="utf-8") and file.name != Path(__file__).name
    ]
    assert marked == [], marked
    # the mark as the run has it, read by a plugin of this test's own at a real collection
    (tmp_path / "limits_shown.py").write_text(
        "def pytest_collection_finish(session):\n"
        "    for item in session.items:\n"
        "        mark = item.get_closest_marker('timeout')\n"
        "        print('LIMIT', item.nodeid, mark.args[0] if mark else None)\n",
        encoding="utf-8",
    )
    shown = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"]
        + ["-p", "limits_shown", "--slow", "--timeout", "3600", "-k", "long-passage or errand"]
        + ["tests/test_trials_144.py"],
        cwd=str(TESTS.parent),
        env={**_whole_run(), "PYTHONPATH": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    lines = sorted(ln for ln in shown.stdout.splitlines() if ln.startswith("LIMIT "))
    assert lines == [
        f"LIMIT tests/{errand.replace('rules', 'fake')} None",
        f"LIMIT tests/{errand} None",
        f"LIMIT tests/{fake} 7200.0",
        f"LIMIT tests/{long_passage} 7200.0",
    ], shown.stdout[-2000:]


def test_a_run_started_from_another_folder_finds_the_games_data(tmp_path):
    """The lead, 2026-12-18: tests named by their paths and started from a folder outside
    the repository failed with "data/ships/...: no such ship file": the game finds its data
    from the folder a run is started in, and so did the tests. Each session goes to the
    repository's root before it collects (conftest's `pytest_sessionstart`). A small file of
    tests that read boats' files by such paths, started from an empty folder elsewhere, in
    one process and under two workers; and the junit file named beside the start lands
    there, not in the repository."""
    import subprocess
    import sys

    root = TESTS.parent
    for workers in ([], ["-n", "2"]):
        junit = tmp_path / f"junit-{len(workers)}.xml"
        ran = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *workers]
            + ["--junitxml", junit.name, str(TESTS / "test_boat_drawing.py")],
            cwd=str(tmp_path),
            env={**_whole_run(), "PYTHONPATH": str(root)},
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        )
        assert ran.returncode == 0, ran.stdout[-3000:]
        assert "......." in ran.stdout and "F" not in ran.stdout.split("[")[0], ran.stdout
        assert junit.is_file() and not (root / junit.name).exists()
