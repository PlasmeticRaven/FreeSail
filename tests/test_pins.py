"""The test tools are pinned, and the environment that runs the tests is at the pins
(package 128, step 3; the lead, 2026-12-22). `pyproject.toml` asked for `pytest>=8.0`,
`pytest-xdist>=3.8` and `pytest-timeout>=2.3`, so a release reached every cloud job the day
it was published, between two runs of one hash: pytest-xdist 3.9.0 changed how groups are
dealt to workers, and a builder's machine made twelve days before still had 3.8.0 and saw
another suite than the cloud did."""

from __future__ import annotations

import re
import tomllib
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# what finds, deals, runs and judges the tests, and what lints them
PINNED = ("pytest", "pytest-xdist", "pytest-timeout", "execnet", "pluggy", "ruff")
THE_COMMAND = 'python -m pip install -e ".[dev,server,agents]"'


def _name(asked: str) -> str:
    """The package an asking names, as the installers compare names: lower case, and any run
    of `-`, `_` and `.` one `-`."""
    found = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", asked)
    assert found, asked
    return re.sub(r"[-_.]+", "-", found.group(1)).lower()


def _every_asking() -> list[tuple[str, str, str]]:
    """(where, the package named, the asking as written) for everything `pyproject.toml`
    asks an installer for: the project's own dependencies, every extra, every dependency
    group, and what the build needs."""
    doc = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = doc["project"]
    places = {"dependencies": project.get("dependencies", [])}
    places |= {f"extra {k}": v for k, v in project.get("optional-dependencies", {}).items()}
    places |= {f"group {k}": v for k, v in doc.get("dependency-groups", {}).items()}
    places["build-system"] = doc.get("build-system", {}).get("requires", [])
    return [
        (where, _name(asked), asked)
        for where, askings in places.items()
        for asked in askings
        if isinstance(asked, str)
    ]


def _the_pins() -> dict[str, str]:
    return {name: asked for where, name, asked in _every_asking() if where == "extra dev"}


def test_each_test_tool_is_pinned_to_one_version():
    """Each by `==` and a whole version, written plainly, and asked for ONCE in the whole
    file: no second asking in the `dev` extra, another extra, a dependency group or the
    build's needs, under any spelling of its name (the builder's reader, 2026-12-22: a
    looser `pytest_xdist>=3.8` or `Pytest>=8` beside the pin passed). A new release changes
    nothing until a commit changes the pin."""
    everything = _every_asking()
    for name in PINNED:
        asked = [(where, written) for where, n, written in everything if n == name]
        assert len(asked) == 1, f"{name} is asked for {len(asked)} times: {asked}"
        where, written = asked[0]
        assert where == "extra dev", (name, where)
        assert re.fullmatch(rf"{re.escape(name)}==\d+(\.\d+){{1,3}}", written), written
    # and no other plugin of pytest's is asked for unpinned: one that finds, deals, runs or
    # judges tests is pinned here and added to PINNED in the commit that brings it
    for where, name, written in everything:
        if name.startswith("pytest-") or name in ("hypothesis", "coverage", "tox", "nox"):
            assert name in PINNED, (where, written)


def test_the_environment_running_the_tests_is_at_the_pins():
    """What is installed here is what the pins say, for each: so that a machine made before
    a pin moved says so at once, with the one command that mends it, and does not go on
    dealing and judging tests another way than the cloud."""
    stale = []
    for name in PINNED:
        pinned = _the_pins()[name].split("==", 1)[1]
        try:
            here = metadata.version(name)
        except metadata.PackageNotFoundError:
            here = "not installed"
        if here != pinned:
            stale.append(f"{name} is {here} here and pinned at {pinned}")
    assert not stale, (
        "this environment is not at the project's pins: "
        + "; ".join(stale)
        + f". Run once in the clone: {THE_COMMAND}"
    )


def test_the_builders_guide_gives_the_one_command_that_brings_an_environment_to_the_pins():
    guide = (ROOT / "docs" / "dev" / "LocalSessions.md").read_text(encoding="utf-8")
    assert "**The test tools are pinned**" in guide
    assert 'py -m pip install -e ".[dev,server,agents]"`, which brings it to the pins' in guide
    assert f"# {THE_COMMAND}\n" in (ROOT / "pyproject.toml").read_text(encoding="utf-8")
