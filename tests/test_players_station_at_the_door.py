"""Carried fault 414: a model that came through a chat client's door was seated at the station the
player was sitting at, and both had it. A session of the harbour's was to be refused there, and was
not: the player's ship was compared with another object of hers, which was never the same."""

from __future__ import annotations

from typing import Any

import pytest

from freesail.agents import consent
from freesail.agents.remote import DeskError, GameClient
from freesail.agents.seat import seat_player
from freesail.world import movement as M
from tests.test_between_hulls import _brig_alongside
from tests.test_mcp_server import WEIGHTS, Game

OOW = "officer of the watch"
HELD = "This station is held by the player."


def _game(tmp_path: Any, world: Any = None) -> Game:
    yes = consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
    yes.write(tmp_path / "consent")
    return Game(tmp_path, world)


def _asks(g: Game, station: str, door: str, ship: str = "") -> str:
    """A door asks for the station: "" where it is given, else the words it is refused in."""
    body = {"model_name": WEIGHTS, "door": door, "ship": ship}
    r = g.http.post(f"/api/agents/{station}", json=body)
    return "" if r.status_code == 200 else f"{r.status_code} {r.json()['detail']}"


@pytest.mark.parametrize("door", ["mcp", "api", "runner"])
def test_no_door_seats_a_model_where_the_player_sits(tmp_path, door):
    g = _game(tmp_path)
    seat = seat_player(g.world, "officer", door="browser")
    assert _asks(g, "officer", door) == f"409 {HELD}"
    assert g.world.player_seat is seat and not seat.agent.released
    assert OOW not in g.world.agents and not g.driver.desk.seats
    # every other station as before, the captain's too; and the officer's, once it is let go
    assert _asks(g, "captain", door) == "" and _asks(g, "watcher", door) == ""
    g.driver.submit("stand down the officer")
    assert seat.agent.released and _asks(g, "officer", door) == ""
    assert g.world.agents[OOW].model_name == WEIGHTS


def test_with_no_player_seated_a_model_takes_command_from_a_chat(tmp_path):
    g = _game(tmp_path)
    client = GameClient("http://localhost:8000", "captain", http=g.http)
    assert client.station(WEIGHTS, "mcp")["phase"] == "station"
    with pytest.raises(DeskError, match=HELD):  # from the harbour the owner has it, as it was
        _game(tmp_path / "b").driver.desk.reserve_harbour_mcp("captain", "", WEIGHTS)


def test_a_session_of_the_harbours_is_refused_there_before_it_is_started(tmp_path):
    g = _game(tmp_path)
    seat_player(g.world, "officer", door="browser")
    desk = g.driver.desk
    with pytest.raises(DeskError, match=HELD):
        desk.reserve_harbour_mcp(OOW, "", WEIGHTS)
    assert desk.reserve_harbour_mcp("captain", "", WEIGHTS)
    launch = desk.reserve_harbour_mcp("watcher", "", WEIGHTS)
    desk.close_harbour_mcp(launch)


@pytest.mark.parametrize("door", ["mcp", "api"])
def test_the_players_post_at_home_is_held_on_a_visit_and_the_other_ships_is_not(tmp_path, door):
    """The player goes aboard the brig as a visitor: the brig's own officer's station is free."""
    w, _brig, hull = _brig_alongside()
    g = _game(tmp_path, w)
    seat = seat_player(w, "officer", door="browser")
    M.put_aboard(w, w.stations.holder(OOW), hull, by="the boat")
    assert seat.visiting and seat.world is hull
    assert _asks(g, "officer", door) == f"409 {HELD}"
    with pytest.raises(DeskError, match=HELD):
        g.driver.desk.reserve_harbour_mcp(OOW, "", WEIGHTS)
    assert _asks(g, "officer", door, ship="X") == ""
    assert hull.agents[OOW].model_name == WEIGHTS and not seat.agent.released
