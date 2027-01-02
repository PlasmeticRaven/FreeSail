"""Carried fault 684 (the officer's reader, VERDICT-93): the director's seat orders with the captain
away from his ship were read from the hull he was in. In his launch the director was given a seat
for an officer of the watch of the launch, who is nobody, and could seat a model as "captain";
aboard another ship every seat was refused, "The owner has granted the director no seats", which was
untrue. The grant is the owner's for the game, and a station with no ship named is his ship's."""

from __future__ import annotations

from typing import Any

import pytest

from freesail.agents import consent
from freesail.agents import director as D
from freesail.agents.director import log_of
from freesail.agents.remote import GameClient
from freesail.core import replay
from freesail.world import seats
from freesail.world.orders import director_grant
from tests.test_between_hulls import _brig_alongside
from tests.test_mcp_server import Game
from tests.test_replies_placed import lines
from tests.test_taken_captains_seat import ROADS, opened

ONE = "one model"
KEY = "own/officer of the watch"


def _away(tmp_path: Any, where: str) -> tuple[Game, Any, Any]:
    """The captain in his launch, or come in her aboard the X. The game, his ship, the X."""
    w, _brig, x = _brig_alongside()
    yes = consent.Record(ONE, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
    yes.write(tmp_path / "consent")
    w.consent_records_dir = str(tmp_path / "consent")
    w.scenario.director = {"models": [ONE], "seats": 3, "seats_in_voyage": 9}
    ship = w.own
    for text in ("go to the boat", "out oars"):
        w.submit(text)
    w.run(70)
    if where == "the X":
        w.world_order('ship "X": order heave to for two watches', "the owner")
        w.submit("come alongside the X")
        w.run(1100)
        w.submit("go aboard the X")
        w.run(200)
    assert w.own is not ship and (w.own is x) is (where == "the X")
    return Game(tmp_path, w), ship, x


def _told(w: Any, order: str) -> str:
    e = w.world_order(order, "the director")
    result = str(e.data.get("result"))
    return result + ": " + e.text.replace("World order (the director): ", "")


@pytest.mark.parametrize("where", ["his launch", "the X"])
def test_the_directors_seats_are_read_from_his_own_ship(tmp_path, where):
    g, ship, x = _away(tmp_path, where)
    w = g.world
    assert director_grant(w)["models"] == [ONE]
    what = f"the officer of the watch of {ship.ship.name}"
    assert f"done: the director's seat held for {ONE} as {what} for" in _told(
        w, f"seat: {ONE} as officer for 1 hours"
    )
    assert w.director_seats[KEY]["hull"] == ship.id
    for named in ("officer", f"officer of the watch of {ship.ship.name}"):
        assert _told(w, f"seat: {ONE} as {named} for 5 samples") == (
            f"refused: not carried out: There is a director's seat at {what} already ({ONE})."
        )
    held = _told(w, f"seat: {ONE} as captain for 5 samples")
    assert f"Captain of {ship.ship.name} is held by the player at the prompt" in held
    # its door is seated aboard his ship and counted there, and the seat is given up there
    door = GameClient("http://localhost:8000", "officer", http=g.http)
    assert "Admitted under the director's seat" in door.station(ONE, "api")["words"]
    his = ship.agents["officer of the watch"]
    w.run(130)
    assert seats.holder_of_seat(w, KEY, w.director_seats[KEY]) is his and not his.agent.released
    assert f"seat at {what} given up" in _told(w, "unseat: officer, enough")
    assert his.agent.released and "holds no seat at " + what in _told(w, "unseat: officer, now")
    assert _told(w, f"seat: {ONE} as captain of X for 5 samples").startswith("done")
    w.run(61)
    for road in ROADS:
        loaded = opened(w, tmp_path, road)
        for hid, hull in w.hulls.items():
            assert lines(loaded.hulls[hid]) == lines(hull), (road, hid)
        assert log_of(loaded).entries == log_of(w).entries, road
        assert loaded.director_seats == w.director_seats, road


def test_the_coxswain_of_his_launch_may_be_seated_still(tmp_path):
    """Where his ship has nobody of the words, the boat he is in is asked."""
    g, _ship, _x = _away(tmp_path, "his launch")
    told = _told(g.world, f"seat: {ONE} as coxswain for 5 samples")
    assert "captain of the Amazon's launch (" in told
    (seat,) = g.world.director_seats.values()
    assert seat["hull"] == g.world.own.id


@pytest.mark.parametrize("where", ["his launch", "the X"])
def test_a_game_played_before_it_is_replayed_as_it_was_played(tmp_path, monkeypatch, where):
    """The orders read from the hull he was in, and the grant too: so played, and then replayed."""
    from freesail.world import orders

    with monkeypatch.context() as m:
        m.setattr(seats, "_resolve", lambda w, who, played="": seats._resolve_aboard(w, who))
        m.setattr(orders, "director_grant", lambda w: dict(w.scenario.director or {}))
        g, _ship, _x = _away(tmp_path, where)
        w = g.world
        told = [_told(w, f"seat: {ONE} as {who} for 5 samples") for who in ("officer", "captain")]
        told.append(_told(w, "unseat: officer, enough"))
        w.run(61)
    at = "no seats" if where == "the X" else "the Amazon's launch"
    assert at in told[0] and at in told[1]
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        loaded = opened(w, tmp_path, road)
        for hid, hull in w.hulls.items():
            assert lines(loaded.hulls[hid]) == lines(hull), (road, hid)
        assert log_of(loaded).entries == log_of(w).entries, road
        assert (loaded.director_seats or {}) == (w.director_seats or {}), road


def test_fault_691_whom_an_older_order_reached_is_replayed_as_it_was_played(tmp_path, monkeypatch):
    """The door's reader (VERDICT-97). Given by the director's own road, an order's entry says whom
    it reached: the ship the player is aboard, in play, and the player's own ship in the replay."""
    with monkeypatch.context() as m:
        m.setattr(seats, "_resolve", lambda w, who, played="": seats._resolve_aboard(w, who))
        m.setattr(D, "uncallable_seat", lambda *_a: None)  # (no settings name this model)
        g, _ship, _x = _away(tmp_path, "his launch")
        w = g.world
        for order in (f"seat: {ONE} as officer for 5 samples", "unseat: officer, enough"):
            D.direct(w, order, by="the test", road=D.INPUT)
            w.run(7)
        w.run(61)
    entries = [e for e in log_of(w).entries if e.text.startswith("Given: ")]
    assert len(entries) == 2
    assert all("; it reached the ship the player is aboard (" in e.text for e in entries)
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        assert log_of(opened(w, tmp_path, road)).entries == log_of(w).entries, road
