"""Carried fault 571: a tack or a wear the helm orders for a course waits its turn while the hands
are at other work, and the ship comes round of herself meanwhile, or is brought round by the one
before it. Begun all the same, it took her round again onto the tack she had left: the frigate
weighed in Carrick Road with a fair wind was worn off her course and on to the mud. Where the helm
alone lays the course when the turn comes it is let go, and said; one ordered by its name is the
captain's, and is done."""

from __future__ import annotations

import math
from datetime import datetime

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay as replay_mod
from freesail.ship.parts import HelmMode
from tests.test_ports import at_anchor_in, events

CARRICK_ROAD = {"lat_deg": 50.1631, "lon_deg": -5.0345}
NOT_WANTED = "The wear is not wanted: she lays SE by S (146°) by the helm."


def _heading(w) -> float:
    return math.degrees(w.ship.dyn.heading) % 360.0


def _goings_about(w) -> list:
    """Every tack and wear of hers, in hand or waiting its turn."""
    runner = w.ship.extra["evolutions"]
    return [i for i in runner.instances if i.evo.id in ("tack", "wear")]


def _not_wanted(w) -> list[str]:
    return [e.text for e in events(w, "evolution.done_already") if "not wanted" in e.text]


def _steered_twice(course: str = "steer SE by S"):
    """Carrick Road, a fair northerly: the frigate weighed, her hands still at the anchor, and the
    course for the eastern channel given, and given again a minute after."""
    w = at_anchor_in(CARRICK_ROAD, heading=0.0, wind=0.0, start=datetime(1805, 6, 14, 10, 0))
    w.submit("get under way")
    while w.at_anchor:
        w.run(10)
    w.run(240)
    for _ in range(2):
        assert "ship' will follow 'get under way'" in w.submit(course).text
        w.run(60)
    assert [i.waiting for i in _goings_about(w)] == [True, True]
    return w


def test_a_course_steered_twice_wears_her_once_and_she_keeps_it():
    """Worn round for the course, she was worn off it again by the second order's wear, and was on
    the mud of the western shore fifteen minutes after the first."""
    w = _steered_twice()
    w.run(15 * 60)
    assert len(events(w, "ship.wore")) == 1 and not events(w, "ship.aground")
    assert _not_wanted(w) == [NOT_WANTED]
    assert _heading(w) == pytest.approx(146.0, abs=3.0) and not _goings_about(w)
    assert not w.ship.extra["crew"].all_hands_called  # and they are piped down, as after any work


def test_a_wear_ordered_by_its_name_is_never_let_go():
    """`wear ship` is the captain's word and carries no course: whatever she lays by the helm when
    its turn comes, she is worn."""
    w = _steered_twice()
    w.submit("wear ship")
    w.run(25 * 60)
    assert _not_wanted(w) == [NOT_WANTED]
    assert len(events(w, "ship.wore")) == 2


def test_a_course_given_since_is_left_to_the_helm():
    """The later order stands: a course given her as she comes round, on the tack she is wearing
    for, is not taken from her when the wear behind it is let go."""
    w = _steered_twice()
    while _goings_about(w)[0].waiting:
        w.run(10)
    w.run(60)
    w.submit("steer SSE")
    w.run(13 * 60)
    assert len(events(w, "ship.wore")) == 1 and len(_not_wanted(w)) == 1
    assert w.ship.dyn.helm_mode is HelmMode.HEADING
    assert math.degrees(w.ship.dyn.target_heading) == pytest.approx(157.5, abs=1.0)


def test_by_the_wind_on_the_tack_it_was_for_she_is_not_put_about_again():
    """A course too near the wind is kept full and by for, on the tack that points nearer it: lying
    so already, there is nothing to go about for."""
    w = _steered_twice("steer NE")
    w.run(20 * 60)
    assert w.ship.dyn.tack == "larboard"
    assert _not_wanted(w) == ["The tack is not wanted: she lies by the wind on the larboard tack."]
    assert w.ship.dyn.helm_mode is HelmMode.FULL_AND_BY


def test_a_game_saved_with_a_wear_waiting_goes_on_the_same_by_checkpoint_and_by_replay(tmp_path):
    """Both wears wait their turn in the save, and each road opens it to the one day."""
    w = _steered_twice()
    path = tmp_path / "carrick.json"
    replay_mod.save_to_file(w, path)
    w.run(12 * 60)
    assert _not_wanted(w) == [NOT_WANTED]
    opened, how = replay_mod.load(path, ship_factory)
    assert how == "checkpoint" and [i.waiting for i in _goings_about(opened)] == [True, True]
    replayed = replay_mod.replay(replay_mod.load_file(path), ship_factory)
    for other in (opened, replayed):
        other.run(12 * 60)
        assert other.log.digest() == w.log.digest()
