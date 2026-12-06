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
import re
from functools import cache
from pathlib import Path

TESTS = Path(__file__).resolve().parent
NODE = re.compile(r"^(?P<file>[\w/]+\.py)::(?P<name>[^\[]+)(?P<params>\[.*\])?$")

# The lists' marks are matched by the name without its parameters (`pytest_collection_modify
# items`), so a parameter in one of these never matches; `SLOW_TESTS` takes either.
NO_PARAMETERS = ("EVERY_HULL_TESTS", "EVERY_SCENARIO_TESTS")

# Dead on the trunk's own `SLOW_TESTS`, at 3465f79c and on the package's branch at 83c6ac9c:
# no function of these names is in their files now. Not the tartane's merge's, and not mended
# by it: declared here, so that the check holds today and fails on any name newly dead. Whoever
# mends one strikes it from here.
CARRIED_DEAD = frozenset(
    {
        "test_orders_m4a.py::test_the_starter_file_loads_in_the_console_with_the_well_refused"
        "_and_the_rest_entered",
        "test_orders_m4a.py::test_the_starter_file_loads_in_the_console_with_the_well_held_and"
        "_the_rest_entered",
        "test_rollup.py::test_the_server_takes_speed_to_three_hundred_and_serves_the_store_by"
        "_ticks",
        "test_standing.py::test_the_well_is_held_in_the_book_and_never_fires",
    }
)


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
