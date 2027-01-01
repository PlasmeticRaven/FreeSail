"""`tools/rough_play.py`: the xebecs played in a wandering wind with orders at random (package 90,
step A8), the same game at every run."""

from __future__ import annotations

import pytest

from tools import rough_play


def test_the_seeds_are_read_as_they_are_written():
    assert rough_play._seeds("0-2,100,200-201") == [0, 1, 2, 100, 200, 201]
    assert len(rough_play._seeds(rough_play.SEEDS)) == 72


@pytest.mark.parametrize("seed, ship", [(5, "xebec"), (9, "merchant-xebec")])
def test_a_rough_game_is_its_seeds_alone_and_she_keeps_a_sail_and_her_way(seed, ship, monkeypatch):
    """An hour of two that lay astern for twenty-five minutes, or had both mizens set, as the step
    was first built."""
    monkeypatch.setattr(rough_play, "HOURS", 1)
    game = rough_play.play(seed)
    assert game == rough_play.play(seed) and game["ship"] == ship
    figures = [game[key] for key in ("bare", "astern", "doubled", "often")]
    assert figures == [0, 0, False, 0], game["story"]
