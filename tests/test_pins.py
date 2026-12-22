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


def _the_pins() -> dict[str, str]:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    pins = {}
    for asked in project["optional-dependencies"]["dev"]:
        name = re.split(r"[=<>!~\[ ;]", asked, maxsplit=1)[0]
        pins[name] = asked
    return pins


def test_each_test_tool_is_pinned_to_one_version():
    """Each by `==` and a whole version, nothing looser beside it (no range, no marker, no
    star): a new release changes nothing until a commit changes the pin."""
    pins = _the_pins()
    for name in PINNED:
        assert name in pins, f"{name} is not in pyproject.toml's dev extra"
        assert re.fullmatch(rf"{re.escape(name)}==\d+(\.\d+){{1,3}}", pins[name]), pins[name]
    # and no other form of any of them elsewhere in the project's own askings
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    everything = list(project.get("dependencies", []))
    for extra, asked in project["optional-dependencies"].items():
        everything += [a for a in asked if extra != "dev"]
    for asked in everything:
        assert re.split(r"[=<>!~\[ ;]", asked, maxsplit=1)[0] not in PINNED, asked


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
