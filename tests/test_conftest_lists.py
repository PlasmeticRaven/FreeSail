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
import shutil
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
    # the mark as the run has it, read by a plugin of this test's own at a real collection,
    # each of the ways the cloud collects: alone; under a shard's setting; on workers (the
    # reader's of 2026-12-22: a mark given only where no shard is set, or only outside a
    # worker, passed this test, and the cloud runs neither way). The plugin writes to a
    # file: a worker's own words do not reach the run's.
    (tmp_path / "limits_shown.py").write_text(
        "import os\n"
        "def pytest_collection_finish(session):\n"
        "    if session.config.pluginmanager.hasplugin('dsession'):\n"
        "        return  # the controller of a run with workers: the workers say theirs\n"
        "    with open(os.environ['LIMITS_SHOWN'], 'a', encoding='utf-8') as f:\n"
        "        for item in session.items:\n"
        "            mark = item.get_closest_marker('timeout')\n"
        "            said = (mark.args, sorted(mark.kwargs)) if mark else None\n"
        "            f.write(f'LIMIT {item.nodeid.split(\"@\")[0]} {said}\\n')\n",
        encoding="utf-8",
    )
    wanted = [
        f"LIMIT tests/{errand.replace('rules', 'fake')} None",
        f"LIMIT tests/{errand} None",
        f"LIMIT tests/{fake} ((7200.0,), [])",  # the seconds and nothing else: no other
        f"LIMIT tests/{long_passage} ((7200.0,), [])",  # method, not the call alone
    ]
    for way, words, more in (
        ("alone", ["--collect-only"], {}),
        ("under a shard's setting", ["--collect-only"], {"FREESAIL_SHARD": "0/1"}),
        # a collection alone is made by the controller; `--setup-plan` has each worker
        # collect and then run no test's body nor any fixture
        ("on two workers", ["--setup-plan", "-n", "2"], {}),
    ):
        said = tmp_path / f"limits-{len(words)}-{len(more)}.txt"
        shown = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
            + ["-p", "limits_shown", "--slow", "--timeout", "3600", *words]
            + ["-k", "long-passage or errand", "tests/test_trials_144.py"],
            cwd=str(TESTS.parent),
            env={**_whole_run(), **more, "PYTHONPATH": str(tmp_path), "LIMITS_SHOWN": str(said)},
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        )
        lines = sorted(set(said.read_text(encoding="utf-8").splitlines())) if said.exists() else []
        assert lines == wanted, (way, shown.stdout[-2000:])


def _small_tree(tree: Path) -> Path:
    """A tree of its own for a run that wants a changed game or a changed conftest: the
    game, the conftest with its timing table, the project's options, and the moon's tests,
    which read no data."""
    import shutil

    root = TESTS.parent
    shutil.copytree(
        root / "freesail", tree / "freesail", ignore=shutil.ignore_patterns("__pycache__")
    )
    (tree / "tests").mkdir()
    for name in ("conftest.py", "test_moon.py", "timings.csv"):
        shutil.copy(TESTS / name, tree / "tests" / name)
    shutil.copy(root / "pyproject.toml", tree / "pyproject.toml")
    return tree


def _run_in(tree: Path, *words: str):
    import subprocess
    import sys

    return subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", *words, "tests"],
        cwd=str(tree),
        env={k: v for k, v in _whole_run().items() if k != "PYTHONPATH"},
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )


def test_under_workers_a_group_split_and_a_list_entry_that_names_nothing_fail_the_run(tmp_path):
    """The conftest's two guards that speak on the controller of a run with workers, from
    what the workers send back (the lead's reader, 2026-12-22: held by no test). In a small
    tree of its own, a file of twelve tests that share a module's fixture, on two workers:
    the run as it is passes, the group whole on one worker; with the scheduler kept from
    knowing the group, in that tree's conftest, the twelve are dealt over both workers,
    every test passes, and the run fails for the split, by the group's name; and with a
    list's entry that names no test, no test is run and the run ends as an error of its
    use, the entry named.

    How the scheduler is kept from knowing, whichever pytest-xdist runs (the test's first
    form took out the conftest's own mend alone, which splits the group under 3.8; the
    cloud had gone to 3.9.0, which carries a group's name to the scheduler by itself from
    the test's `xdist_group` mark, so nothing was split there and the test failed on both
    systems, runs 51007785649 and 51037537037): the mend is taken out AND, once the
    conftest's guard has written down each test's group, the marks are taken off the
    tests."""
    tree = _small_tree(tmp_path / "tree")
    (tree / "tests" / "test_grouped.py").write_text(
        "import pathlib\nimport time\n\nimport pytest\n\n"
        "SEEN = pathlib.Path(__file__).parent / 'seen'\n\n\n"
        "@pytest.fixture(scope='module')\ndef day():\n    return 1\n\n\n"
        "@pytest.mark.parametrize('i', range(12))\n"
        "def test_of_the_day(day, i, worker_id):\n"
        "    if SEEN.is_dir():\n"
        "        (SEEN / worker_id).write_text('', encoding='utf-8')\n"
        "        first = SEEN / 'first'\n"
        "        if not first.exists():\n"
        "            first.write_text(str(time.time()), encoding='utf-8')\n"
        "        try:\n"
        "            until = float(first.read_text(encoding='utf-8')) + 120\n"
        "        except ValueError:\n"
        "            until = time.time() + 120\n"
        "        while i < 9 and len(list(SEEN.iterdir())) < 3 and time.time() < until:\n"
        "            time.sleep(0.05)\n"
        "    else:\n        time.sleep(0.05)\n"
        "    assert day == 1\n",
        encoding="utf-8",
    )
    conftest = tree / "tests" / "conftest.py"
    sound = conftest.read_text(encoding="utf-8")
    whole = _run_in(tree, "-n", "2")
    assert whole.returncode == 0, whole.stdout[-3000:] + whole.stderr[-2000:]
    assert "xdist groups: 1 whole on one worker, 0 split; ids given" in whole.stdout
    assert "17 passed" in whole.stdout

    head = "def _give_the_suffix(item: pytest.Item, suffix: str) -> bool:\n"
    assert sound.count(head) == 1
    written = "            self.group_of[item.nodeid] = group\n"
    assert sound.count(written) == 1
    conftest.write_text(
        sound.replace(head, head + "    return False\n").replace(
            written,
            written
            + "            item.own_markers = "
            + "[m for m in item.own_markers if m.name != 'xdist_group']\n",
        ),
        encoding="utf-8",
    )
    # Which worker is given which test is then the scheduler's, by who is free. So that the
    # split does not hang on that, each of the first nine waits until a second worker has
    # run one of the twelve: ungrouped, the scheduler gives the free worker the next. The
    # waiting ends two minutes after the first of them began, whatever happens, so that a
    # run where no second worker comes ends well inside this test's own limit and is told
    # apart below.
    (tree / "tests" / "seen").mkdir()
    split = _run_in(tree, "-n", "2")
    workers_seen = sorted(p.name for p in (tree / "tests" / "seen").iterdir() if p.name != "first")
    assert len(workers_seen) == 2, (
        "NOT THE GUARD: in two minutes no second worker ran any of the twelve tests, so "
        "nothing was split and the guard was not tried (a starved runner, or a pytest-xdist "
        "that still knows the group: see this test's first lines). " + split.stdout[-3000:]
    )
    shutil.rmtree(tree / "tests" / "seen")
    assert split.returncode == 1, split.stdout[-3000:]
    assert "17 passed" in split.stdout and "failed" not in split.stdout  # by the split alone
    assert "xdist groups: 0 whole on one worker, 1 split (test_grouped.py::day)" in split.stdout
    assert "a group split over workers" in split.stdout and "the run fails for it" in split.stdout

    conftest.write_text(
        sound + '\nSLOW_TESTS = SLOW_TESTS | {"test_moon.py::test_no_such_test"}\n',
        encoding="utf-8",
    )
    for workers in (["-n", "2"], []):
        nothing = _run_in(tree, *workers)
        assert nothing.returncode == 4, (workers, nothing.stdout[-3000:])
        said = nothing.stdout + nothing.stderr  # one process says it as a usage error
        assert "these entries of its lists name no test collected" in said, workers
        assert "SLOW_TESTS: test_moon.py::test_no_such_test" in said, workers
        assert "passed" not in said and "no tests ran" in nothing.stdout, workers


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
    # No `PYTHONPATH` names the root (the lead's reader, 2026-12-22: with it this test could
    # not see that the game imported was whatever the interpreter found first), and the
    # folder elsewhere holds a game of its own that cannot be imported: `python -m pytest`
    # puts the starting folder first on the path, and the conftest puts its own tree before
    # it (see the next test for a game that imports and is wrong).
    (tmp_path / "freesail").mkdir()
    (tmp_path / "freesail" / "__init__.py").write_text(
        "raise ImportError('the game of the folder the run was started in, not the tests')\n",
        encoding="utf-8",
    )
    bare = {k: v for k, v in _whole_run().items() if k != "PYTHONPATH"}
    # by its whole path from a folder elsewhere, and by a relative path from the tests' own
    # folder (the reader's of 2026-12-22: with workers, a relative path ran nothing, the
    # workers having been born at the root and handed the path as it was typed)
    for workers, where, path in (
        ([], tmp_path, str(TESTS / "test_boat_drawing.py")),
        (["-n", "2"], tmp_path, str(TESTS / "test_boat_drawing.py")),
        ([], TESTS, "test_boat_drawing.py"),
        (["-n", "2"], TESTS, "test_boat_drawing.py"),
    ):
        junit = tmp_path / f"junit-{len(workers)}-{where.name}.xml"
        ran = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *workers]
            + ["--junitxml", str(junit) if where == TESTS else junit.name, path],
            cwd=str(where),
            env=bare,
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        )
        assert ran.returncode == 0, ran.stdout[-3000:] + ran.stderr[-2000:]
        assert "......." in ran.stdout and "F" not in ran.stdout.split("[")[0], ran.stdout
        assert junit.is_file() and not (root / junit.name).exists()
        assert 'tests="7"' in junit.read_text(encoding="utf-8"), (workers, where)  # all seven


def test_a_run_started_from_another_folder_tests_the_game_of_the_tests_own_tree(tmp_path):
    """The lead's reader, 2026-12-22: with `julian_day` broken in one copy of the
    repository, that copy's `tests/test_moon.py` failed from its root and passed from
    anywhere else, alone and on two workers: the tests imported the game the interpreter
    had installed, another checkout's. A copy of the game with that function wrong, the
    conftest and the moon's tests beside it; run from a folder elsewhere, by the tests'
    whole path and with this tree's sound game installed or on the path, the copy's tests
    fail, because the copy's game is the one they read."""
    import subprocess
    import sys

    root = TESTS.parent
    copy = _small_tree(tmp_path / "copy")
    moon = copy / "freesail" / "core" / "moon.py"
    sound = moon.read_text(encoding="utf-8")
    head = "def julian_day(when_ut: datetime) -> float:\n"
    assert sound.count(head) == 1
    moon.write_text(
        sound.replace(head, head + "    return 0.0  # wrong, in this copy alone\n"),
        encoding="utf-8",
    )
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    for workers in ([], ["-n", "2"]):
        for path_too in (False, True):  # this tree's sound game named on the path as well
            env = {k: v for k, v in _whole_run().items() if k != "PYTHONPATH"}
            if path_too:
                env["PYTHONPATH"] = str(root)
            ran = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *workers]
                + [str(copy / "tests" / "test_moon.py")],
                cwd=str(elsewhere),
                env=env,
                capture_output=True,
                text=True,
                timeout=600,
                check=False,
            )
            assert ran.returncode == 1, (workers, path_too, ran.stdout[-3000:], ran.stderr[-2000:])
            failed = [ln for ln in ran.stdout.splitlines() if ln.startswith("FAILED ")]
            assert len(failed) == 4, (workers, path_too, ran.stdout[-3000:])  # of the five


def test_a_game_of_another_tree_already_loaded_stops_the_run_in_words(tmp_path):
    """The conftest's guard (the lead's reader, 2026-12-22: it worked by hand and no test
    held it). Putting the tests' own tree first on the path does nothing for a game already
    imported: a plugin, a start-up file or a caller that ran pytest inside its own process
    may have loaded another checkout's, and every test would then test that one. A process
    that imports the game of this repository and then runs the small tree's tests in
    itself is stopped before any test is collected, the other game's file and the small
    tree named; the same process with nothing imported first runs them and passes."""
    import subprocess
    import sys

    tree = _small_tree(tmp_path / "tree")
    theirs = TESTS.parent

    def run(first: str):
        return subprocess.run(
            [
                sys.executable,
                "-c",
                f"import sys\nsys.path.insert(0, {str(theirs)!r})\n{first}\nimport pytest\n"
                "sys.exit(pytest.main(['-p', 'no:cacheprovider', 'tests']))",
            ],
            cwd=str(tree),
            env={k: v for k, v in _whole_run().items() if k != "PYTHONPATH"},
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        )

    stopped = run("import freesail")
    said = stopped.stdout + stopped.stderr
    assert stopped.returncode != 0, said[-3000:]
    assert "RuntimeError: the game was imported from" in said, said[-3000:]
    assert str(theirs / "freesail" / "__init__.py") in said, said[-3000:]
    assert "before the tests' own conftest could name its own tree" in said
    assert str(tree.resolve()) in said and "the tests would test another game" in said
    assert "passed" not in said, said[-3000:]

    sound = run("pass")
    assert sound.returncode == 0, sound.stdout[-3000:] + sound.stderr[-2000:]
    assert " passed" in sound.stdout and "RuntimeError" not in sound.stdout + sound.stderr
