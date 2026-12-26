"""The officer's next hash (S2 of its reader's twenty-ninth verdict; gate 8b): leave that the player
gave another ship's officer while he was a visitor aboard her. An older build took his word for her
captain's. This one takes no leave from a visitor, so a replay of that game gave none, and its
checkpoint kept it, and nothing was said: a save's two roads disagreed."""

from __future__ import annotations

from typing import Any

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.events import Severity
from freesail.core.world import World
from freesail.world import movement
from tests.test_between_hulls import _brig_alongside, _run_until
from tests.test_knowledge import _of_an_older_build
from tests.test_ship_lost_in_the_replay import _held_by

WATCH = "officer of the watch"


def _older(hull: Any, order: str, words: str = "") -> None:
    """A word given at her prompt as an older build kept it: the lines, and the captain's voice."""
    data: dict[str, Any] = {"order": order}
    hull.record(Severity.ROUTINE, "order.accepted", f"Order: {order}.", actor="captain", data=data)
    if words:
        said = f"The captain to the {WATCH}: {words}"
        told = {"station": WATCH, "words": words}
        hull.record(Severity.NOTABLE, "agent.told", said, actor="captain", data=told)


def _his_captain_aboard_her() -> tuple[World, Any, Any]:
    """The brig X alongside, a model her officer; and the player's captain put aboard her."""
    w, _b, x = _brig_alongside()
    h = _held_by(x, WATCH, "her officer")
    _older(x, "you may tack ship")  # from his own deck, following her: her captain's voice
    w.run(60)
    movement.put_aboard(w, w.own.people.captain, x)
    w.run(60)
    return w, x, h


def _opened(w: World, tmp_path: Any) -> tuple[Any, list[str]]:
    path = tmp_path / "older.json"
    replay.save_to_file(w, path)
    game, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    return game, [line for line in report.words if "lapsed" in line]


def test_what_he_gave_as_her_visitor_lapses_at_the_load_and_is_said(tmp_path):
    """OLD: it stood, named and told, and her officer worked her by it."""
    w, x, h = _his_captain_aboard_her()
    _older(x, "you may heave to")
    _older(x, f"tell the {WATCH} to set the royals", "set the royals")
    w.run(60)
    _of_an_older_build(w, h.agent, ["set the royals"], ["tack ship", "heave to"])
    game, said = _opened(w, tmp_path)
    again = game.hulls[x.id].agents[WATCH].agent
    assert again.leaves_said() == ["tack ship"]
    (line,) = said
    # (not "a visitor aboard her": he may have spoken from a quay, or from his boat)
    given = f"Leave given the {WATCH} of the X by one who was not her captain has lapsed: "
    assert line.startswith(given)
    assert "heave to" in line and "set the royals" in line and "tack ship" not in line
    assert line in again.notices
    replay.save_to_file(game, tmp_path / "again.json")  # said once
    _, second = replay.load_report(tmp_path / "again.json", ship_factory)
    assert not [x for x in second.words if "lapsed" in x]


def test_what_he_took_back_as_her_visitor_stays_taken_back(tmp_path):
    """The lead's ruling of 24 December: a leave taken back never stands again after a load. (A
    replay refuses this word too, and the leave stands by it.)"""
    w, x, h = _his_captain_aboard_her()
    _older(x, "you may not tack ship")
    _of_an_older_build(w, h.agent, [], [])
    h.agent.told = ["heave to"]
    game, said = _opened(w, tmp_path)
    assert "tack ship" not in game.hulls[x.id].agents[WATCH].agent.leaves_said()
    assert not [line for line in said if "not her captain" in line]


@pytest.mark.parametrize("where", ["his own ship", "home again"])
def test_his_word_from_his_own_deck_is_her_captains_and_stands(where, tmp_path):
    w, _b, x = _brig_alongside()
    h = _held_by(x, WATCH, "her officer")
    if where == "home again":
        him, his = w.own.people.captain, w.own  # (`own` is the ship he is in)
        for ship in (x, his):
            movement.put_aboard(w, him, ship)
            w.run(60)
        assert him.hull == his.id
    _older(x, "you may heave to")
    _of_an_older_build(w, h.agent, [], ["heave to"])
    game, said = _opened(w, tmp_path)
    assert game.hulls[x.id].agents[WATCH].agent.leaves_said() == ["heave to"] and not said


def test_her_captains_going_by_boat_is_not_taken_for_his(tmp_path):
    """The play's reader on 83f6895b: her captain, a frigate's, and ours are `captain` both. Ours
    sent hers home in our boat and never left our deck, and what he then gave, following her,
    lapsed as a visitor's."""
    w, _b, x = _brig_alongside()
    h = _held_by(x, WATCH, "her officer")
    sent = {"ship": x.id, "errand": "to_ship", "people": [w.own.people.captain.id]}
    said = "The launch away for the X with Captain Pope; alongside her in some 16 minutes."
    w.own.record(Severity.NOTABLE, "boat.away", said, data=sent)
    w.run(60)
    _older(x, "you may heave to")
    _of_an_older_build(w, h.agent, [], ["heave to"])
    game, lapsed = _opened(w, tmp_path)
    assert game.hulls[x.id].agents[WATCH].agent.leaves_said() == ["heave to"] and not lapsed


def test_his_word_and_his_boat_in_one_second_go_by_the_order_they_were_given_in(tmp_path):
    """The same reader: the clock stopped, he gave it following her from our deck, and then went
    aboard her, all in one second; and both of his words lapsed as a visitor's."""
    w, _b, x = _brig_alongside()
    h, him, us = _held_by(x, WATCH, "her officer"), w.own.people.captain, w.own
    word = {"tick": w.clock.tick, "actor": "captain", "order": "you may tack ship", "ship": x.id}
    w.inputs.append(word)
    _older(x, "you may tack ship")
    assert us.submit("send the boat to the X with the captain").kind == "order.accepted"
    _run_until(w, lambda: him.hull == x.id, 1)
    w.run(60)
    _older(x, "you may heave to")
    _of_an_older_build(w, h.agent, [], ["tack ship", "heave to"])
    game, (line,) = _opened(w, tmp_path)
    assert game.hulls[x.id].agents[WATCH].agent.leaves_said() == ["tack ship"]
    assert "has lapsed: heave to. " in line
