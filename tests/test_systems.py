"""The helper that holds a pin for its own system holds it (package 128, step 3): each
system judged by its own figure exactly, another system by the span of the two and no
wider, and a digest judged on the reference system alone (`tests/systems.py`)."""

from __future__ import annotations

import pytest

from tests import systems


def _on(monkeypatch, linux: bool, windows: bool) -> None:
    monkeypatch.setattr(systems, "ON_LINUX", linux)
    monkeypatch.setattr(systems, "ON_WINDOWS", windows)


def test_each_system_is_held_to_its_own_figure_exactly(monkeypatch):
    states_l = [(300, "in port"), (110340, "in port")]
    states_w = [(300, "in port"), (110400, "in port")]
    _on(monkeypatch, True, False)
    assert systems.as_pinned(2108, linux=2108, windows=2127)
    assert not systems.as_pinned(2127, linux=2108, windows=2127)  # Windows' figure, on Linux
    assert not systems.as_pinned(2109, linux=2108, windows=2127)
    assert systems.as_pinned(states_l, linux=states_l, windows=states_w)
    assert not systems.as_pinned(states_w, linux=states_l, windows=states_w)
    _on(monkeypatch, False, True)
    assert systems.as_pinned(2127, linux=2108, windows=2127)
    assert not systems.as_pinned(2108, linux=2108, windows=2127)  # Linux's figure, on Windows
    assert not systems.as_pinned(2126, linux=2108, windows=2127)
    assert systems.as_pinned(states_w, linux=states_l, windows=states_w)
    assert not systems.as_pinned(states_l, linux=states_l, windows=states_w)


def test_another_system_is_held_to_the_span_of_the_two_and_no_wider(monkeypatch):
    _on(monkeypatch, False, False)
    for got in (2108, 2115, 2127):
        assert systems.as_pinned(got, linux=2108, windows=2127)
    for got in (2107, 2128, "2110", None):
        assert not systems.as_pinned(got, linux=2108, windows=2127)
    states_l = [(300, "in port"), (110340, "in port")]
    states_w = [(300, "in port"), (110400, "in port")]
    assert systems.as_pinned(
        [(300, "in port"), (110370, "in port")], linux=states_l, windows=states_w
    )
    for got in (
        [(300, "in port"), (110401, "in port")],  # a second past the later
        [(300, "in port"), (110370, "at anchor")],  # another state
        [(300, "in port")],  # a state missing
        [(301, "in port"), (110370, "in port")],  # a tick both systems share, moved
    ):
        assert not systems.as_pinned(got, linux=states_l, windows=states_w)
    assert systems.as_pinned([57, 110350], linux=[57, 110305], windows=[57, 110371])
    assert not systems.as_pinned([57, 110350, 115907], linux=[57, 110305], windows=[57, 110371])


@pytest.mark.parametrize(("linux", "windows"), [(True, False), (False, True), (False, False)])
def test_a_digest_is_judged_on_the_reference_system_alone(monkeypatch, linux, windows):
    _on(monkeypatch, linux, windows)
    assert systems.digest_as_pinned("4e1d7d2275373371", "4e1d7d2275373371")
    assert systems.digest_as_pinned("0000000000000000", "4e1d7d2275373371") is (not linux)


def test_this_run_is_on_one_system_or_neither():
    assert not (systems.ON_LINUX and systems.ON_WINDOWS)
