"""Truth 7-1129, carried faults 433 and 439 in one opening. In an older game a model captain is
aboard another ship, or home from one, and nobody commands his own: her rules' captain is marked as
held and not as standing in, or as if nobody had her at all. As the checkpoint is opened he is
marked as this build's own play marks him; and in a game of this build's, nothing is touched."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from freesail.agents import Harness, Reply
from freesail.agents import tools as T
from freesail.agents.agent import CAPTAIN
from freesail.agents.fake import Fake
from freesail.agents.harness import harnesses_of
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.world import movement, prizes
from tests.test_between_hulls import _brig_alongside, _run_until
from tests.test_captain_away import BELLS, _his_ship_and_he_away
from tests.test_ship_lost_in_the_replay import _held_by

HOUR = 3600
Scene = tuple[World, Any, Harness]
SAID = "The X's captain's station is held, and an older build left it marked "
FREE = "as held by nobody, so that the rules-based captain went on with her business. He "
NOBODY = "so that nobody commanded her. The rules-based captain "
AWAY = "stands in now while her captain is away, and neither trades nor sails her from port."
HOME = "stands in now till the first order, and neither trades nor sails her from port."


def _marks(hull: Any) -> tuple[bool, bool, bool]:
    c = hull.captain
    return c.seated, c.stand_in, c.station_paused


def _seated_again(h: Harness) -> None:
    h.door_act("stand_down", "to rest", "its own word")
    h.reseat(Fake([Reply()], loop=True), identity="another", door="runner")
    h.save_fn = lambda *_: None


def _him(w: World, h: Harness) -> Any:
    return next(p for p in w.registry.persons() if p.name == h.station.person)


def _fetched(w: World, x: Any, h: Harness) -> None:
    him = _him(w, h)
    assert x.submit("send the boat to the Amazon with the captain").kind != "order.rejected"
    _run_until(w, lambda: him.hull == w.own.id and not x.dealings.boat.away, 2.0)
    assert h.visiting


def _away() -> Scene:
    return _his_ship_and_he_away()


def _away_and_paused() -> Scene:
    w, x, h = _away()
    h.pause("a test")
    return w, x, h


def _again_and_then_away() -> Scene:
    """Seated again in his own ship, and put aboard us before he has given an order."""
    w, x, h = _away()
    him = _him(w, h)
    movement.put_aboard(w, him, x)
    _seated_again(h)
    w.run(60)
    movement.put_aboard(w, him, w.own)  # (she is past a boat's pull by now)
    w.run(60)
    assert h.visiting
    return w, x, h


def _again_aboard_us() -> Scene:
    w, x, h = _away()
    _seated_again(h)
    return w, x, h


def _prizes_captain_away() -> Scene:
    w, _vessel, x = _brig_alongside()
    h = _held_by(w, "officer of the watch", "our officer")
    prizes._put_master(w, w.stations.holder("officer of the watch"), w.own, x, {})
    assert h.world is x and h.station.name == CAPTAIN
    _fetched(w, x, h)
    return w, x, h


def _home_and_again() -> Scene:
    """Let go aboard us, by one who had the deck, and seated again at home."""
    w, x, h = _away()
    h.door_act("stand_down", "to rest", "its own word")
    movement.put_aboard(w, x.people.captain, x)
    movement.station_with_its_person(h)
    h.reseat(Fake([Reply()], loop=True), identity="another", door="runner")
    h.save_fn = lambda *_: None
    assert not h.visiting and h.world is x and not h.agent.deck
    return w, x, h


def _home_with_the_deck() -> Scene:
    w, x, h = _away()
    movement.put_aboard(w, _him(w, h), x)
    T.call(x, CAPTAIN, "submit_order", {"text": "heave the log"})
    assert h.agent.deck and not h.visiting
    return w, x, h


def _opened(w: World, path: Path) -> tuple[World, Any, list[str]]:
    replay.save_to_file(w, path)
    game, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    hers = game.vessels.find("X").crew
    return game, hers, [ln for ln in report.words if "captain's station" in ln]


SCENES: list[tuple[Callable[[], Scene], tuple[bool, bool], str]] = [
    # the scene; her rules' captain's marks as an older build left them; and what the load says
    (_away, (True, False), SAID + NOBODY + AWAY),
    (_away_and_paused, (True, False), SAID + NOBODY + AWAY),
    (_again_and_then_away, (False, False), SAID + FREE + AWAY),
    (_again_aboard_us, (True, False), SAID + NOBODY + AWAY),
    (_prizes_captain_away, (False, False), SAID + FREE + AWAY),
    (_home_and_again, (True, False), SAID + NOBODY + HOME),
]


@pytest.mark.parametrize("scene, older, said", SCENES, ids=[s[0].__name__[1:] for s in SCENES])
def test_truth_7_1129_an_older_games_marks_are_plays(scene, older, said, tmp_path):
    w, x, _h = scene()
    play = _marks(x)
    assert play[:2] == (True, True)
    # a game of this build's own: nothing is moved and nothing is said
    _game, hers, words = _opened(w, tmp_path / "own.json")
    assert _marks(hers) == play and not words
    # as the older build left it
    x.captain.seated, x.captain.stand_in = older
    x.captain.station_paused = False
    game, hers, words = _opened(w, tmp_path / "older.json")
    assert _marks(hers) == play and words == [said]
    assert hers.log.digest() == x.log.digest() and game.log.digest() == w.log.digest()
    # and once: what is saved from here has nothing left to mend
    _again, hers, words = _opened(game, tmp_path / "next.json")
    assert _marks(hers) == play and not words


@pytest.mark.parametrize("stood_in", [False, True], ids=["nobody commanded her", "he stood in"])
def test_truth_7_1129_a_prizes_old_captain_our_prisoner_does_not_hold_her(stood_in, tmp_path):
    """Her prize master is a rules' officer of ours, and her old captain, a model's, is aboard us:
    an older build kept her marked as his. Her rules' captain commands her as she is opened, and
    the load says so (it said that he stood aside)."""
    w, _vessel, x = _brig_alongside()
    h = _held_by(x, CAPTAIN, "her old captain")
    him = _him(w, h)
    w.world_order("person: Mr Ward comes aboard as officer of the watch")
    prizes._put_master(w, w.stations.holder("officer of the watch"), w.own, x, {})
    movement.put_aboard(w, him, w.own)
    w.run(60)
    assert h.visiting and x.stations.holder(CAPTAIN).name == "Mr Ward"
    assert _marks(x) == (False, False, False)
    _game, _hers, words = _opened(w, tmp_path / "own.json")
    assert not words
    x.captain.seated, x.captain.stand_in = True, stood_in
    game, hers, words = _opened(w, tmp_path / "older.json")
    alone = "" if stood_in else ", and nobody commanded her"
    assert words == [
        "The X's captain's station was marked by an older build as held by one who has it no "
        f"longer{alone}. The rules-based captain has her."
    ]
    assert _marks(hers) == (False, False, False) and hers.captain.active
    assert hers.log.digest() == x.log.digest() and game.log.digest() == w.log.digest()


@pytest.mark.parametrize("ours", ["a rules' officer of ours", "a model's officer of ours"])
def test_truth_7_1129_a_ship_we_take_is_opened_as_she_was_saved(ours, tmp_path):
    """Taken with a model at her captain's station: he is confined in her cabin, and one of ours
    commands. Opened in the same build she was marked as held by the prisoner, so that nobody
    commanded her, and the load blamed an older build for it. As one marked so, she is mended."""
    w, vessel, x = _brig_alongside()
    h = _held_by(x, CAPTAIN, "her old captain")
    w.world_order("person: Mr Ward comes aboard as officer of the watch")
    model = ours.startswith("a model")
    if model:
        _held_by(w, "officer of the watch", "our officer")
    ward = w.stations.holder("officer of the watch")
    prizes.possess(w, w.vessels.find("Amazon"), vessel, by="a test", master=ward, said=False)
    w.run(60)
    him = _him(w, h)
    assert him.confined_to and x.stations.holder(CAPTAIN) is ward and not h.agent.released
    play, commands = _marks(x), x.captain.commands
    assert play[0] is model
    game, hers, words = _opened(w, tmp_path / "own.json")
    assert _marks(hers) == play and not words
    if not model:
        x.captain.seated, x.captain.stand_in = True, False
        _game, hers, words = _opened(w, tmp_path / "older.json")
        assert _marks(hers) == play and hers.captain.commands is commands
        assert len(words) == 1 and "held by one who has it no longer, and nobody" in words[0]
    game.run(600)
    w.run(600)
    assert game.log.digest() == w.log.digest()


PRISONER: dict[str, Callable[[Harness], Any]] = {
    "silent": lambda h: h.world.run(2 * HOUR),
    "paused": lambda h: h.pause("a test"),
    "paused and let go on": lambda h: (h.pause("a test"), h.resume("a test")),
    "seated again": _seated_again,
}


@pytest.mark.parametrize("does", PRISONER)
def test_truth_7_1129_a_prisoners_station_does_not_mark_the_ship_he_had(does, tmp_path):
    w, vessel, x = _brig_alongside()
    h = _held_by(x, CAPTAIN, "her old captain")
    w.world_order("person: Mr Ward comes aboard as officer of the watch")
    ward = w.stations.holder("officer of the watch")
    prizes.possess(w, w.vessels.find("Amazon"), vessel, by="a test", master=ward, said=False)
    w.run(60)
    assert _marks(x) == (False, False, False)
    PRISONER[does](h)
    w.run(60)
    assert not h.agent.released and _marks(x) == (False, False, False)
    _game, hers, words = _opened(w, tmp_path / "own.json")
    assert _marks(hers) == (False, False, False) and not words


def test_truth_7_1129_one_at_home_with_his_deck_is_not_touched(tmp_path):
    w, x, _h = _home_with_the_deck()
    assert _marks(x) == (True, False, False)
    _game, hers, words = _opened(w, tmp_path / "own.json")
    assert _marks(hers) == (True, False, False) and not words


def test_truth_7_1129_she_is_sailed_a_day_and_is_not_on_the_shore(tmp_path):
    """The trial that made it a must: followed, with nobody to command her, she was aground near
    the Lizard within the day."""
    w, x, _h = _again_and_then_away()
    x.captain.seated, x.captain.stand_in = True, False  # as the must had her: held, and nobody
    game, hers, words = _opened(w, tmp_path / "older.json")
    # her captain answers all day: silent, he would be marked anew in play as his patience ended
    _hull, sits = next(s for s in harnesses_of(game) if not s[1].agent.released)
    sits.model = Fake([BELLS], loop=True)
    game.follow("X")
    before = len(hers.log)
    game.run(24 * HOUR)
    since = list(hers.log)[before:]
    assert game.fault is None and not [e.text for e in since if e.kind == "ship.aground"]
    assert [e for e in since if e.actor.startswith("captain's rule ")], "nobody commanded her"
    assert _marks(hers) == (True, True, False)
    assert words == [SAID + NOBODY + AWAY]
