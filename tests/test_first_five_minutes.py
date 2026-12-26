"""The first five minutes of a game whose ship has an intent (standard case 20; carried fault 488):
an order of the player's is the player's hand from the first second.

The rules-based captain first looks about him five minutes after he is made, and an order given
before then was no hand to him: at the fifth minute he took the ship over it. `encounter`: "steer
north" at 30 s, and at 300 "By the captain, keeping station: shaping a course"."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from checkpoint_names import scenario_world  # noqa: E402

TAKES_HER = (
    "Any order of yours takes her in your own hand, and 'captain: carry on' has her sailed for you "
    "again."
)


def _begun(name: str = "encounter", seconds: int = 30) -> Any:
    return scenario_world(ROOT / "data" / "scenarios" / f"{name}.yaml", seconds)


def _said(w: Any, kind: str) -> list[str]:
    return [e.text for e in w.log if e.kind == kind]


def _his(w: Any, since: int) -> list[str]:
    return [e.text for e in w.log if e.tick >= since and e.text.startswith("By the captain, ")]


def test_an_order_in_the_first_minute_takes_her_from_him_and_carry_on_gives_her_back():
    w = _begun()
    assert w.captain.commands
    w.submit("steer north")
    aside = _said(w, "captain.aside")
    assert len(aside) == 1 and "stands aside at your order ('steer north')" in aside[0]
    assert "'captain: carry on' gives her back to him" in aside[0] and "his book" not in aside[0]
    w.submit("take in the topgallants")
    w.run(600)
    assert len(_said(w, "captain.aside")) == 1, "said once, whatever is ordered after"
    assert not _his(w, 0) and w.captain.aside, "at the fifth minute she is the player's still"
    w.submit("captain: carry on")
    back = w.clock.tick
    assert w.captain.commands
    w.run(300)
    assert _his(w, back), "and he has her again"
    assert len(_said(w, "captain.aside")) == 1


def test_with_no_order_he_has_her_at_the_fifth_minute_as_before():
    w = _begun()
    w.run(400)
    assert _his(w, 0) and not w.captain.aside and not _said(w, "captain.aside")


@pytest.mark.parametrize(
    ("name", "about"),
    [
        (
            "encounter",
            "The ship is sailed for you, to keep the station off the Lizard within 10 miles",
        ),
        ("convoy", "The ship is sailed for you, to convoy the trade from Falmouth to the Start"),
        ("prize-home", "The ship is sailed for you, bound for Falmouth"),
    ],
)
def test_the_opening_says_who_has_her(name, about):
    said = _said(_begun(name, 2), "captain.has_her")
    assert said == [f"{about}. {TAKES_HER}"]


def test_a_ship_with_no_intent_says_nothing_of_it():
    assert not _said(_begun("tender", 5), "captain.has_her")


def test_at_an_officers_seat_it_is_not_said():
    """His orders do not take her: "The officer of the watch has not the deck"."""
    from freesail.ui.server import prepare_game, server_parser

    path = str(ROOT / "data" / "scenarios" / "encounter.yaml")
    args = server_parser().parse_args(["--scenario", path, "--seat", "officer"])
    w = prepare_game(args, say=lambda _line: None)
    w.run(5)
    assert w.player_seat is not None and not _said(w, "captain.has_her")


def test_the_game_opens_again_as_it_was_and_an_older_save_by_the_rule_it_had(tmp_path):
    """The count of the opening orders is in the save, and the replay's captain stands aside at the
    same order. A save from before has none: its captain took her at the fifth minute, and does."""
    w = _begun()
    w.submit("steer north")
    w.run(400)
    data = json.loads(json.dumps(w.save()))
    assert data["begun_with"] <= len(data["inputs"]) - 1
    path = tmp_path / "now.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    again, _report = replay.load_report(path, ship_factory)
    assert again.captain.aside and again.log.digest() == w.log.digest()
    older = {k: v for k, v in data.items() if k not in ("begun_with", "log_checks")}
    path.write_text(json.dumps(older), encoding="utf-8")
    old = replay.replay(older, ship_factory)
    assert not old.captain.aside and _his(old, 300) and not _said(old, "captain.has_her")


@pytest.mark.parametrize("name", ["encounter", "captive"])
def test_it_is_said_in_the_players_own_ship_and_in_no_other(name):
    """The officer's reader: it stood in every ship's log that came to full detail, and in the
    captor's it was untrue, "any order of yours takes her in your own hand"."""
    w = _begun(name, 200)
    others = [h for i, h in w.hulls.items() if i != w.players.id and h.log is not None]
    assert others and not [e for h in others for e in h.log if e.kind == "captain.has_her"]


@pytest.mark.parametrize("at", [5, 400], ids=["at once", "after five minutes"])
def test_his_own_comings_and_goings_are_no_hand_on_her(at):
    """Truth 7-621's second game: he went below in the first minute, and her captain stood aside for
    it, the ship nobody's. An order of the ship's takes her as before."""
    w = _begun("encounter", at)
    for order in ("go below", "come on deck", "go to the gunroom", "go aloft", "come on deck"):
        assert w.submit(order).kind != "order.rejected", order
        assert w.captain.commands, order
        w.run(30)
    assert w.submit("send for the master").kind == "person.sent_for" and w.captain.commands
    w.submit("steer north")
    assert w.captain.aside


def test_in_a_save_from_before_going_below_stood_her_captain_aside():
    w = _begun("encounter", 400)
    w.begun_with = None
    w.submit("go below")
    assert w.captain.aside
