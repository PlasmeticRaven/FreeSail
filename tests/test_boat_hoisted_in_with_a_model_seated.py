"""Carried fault 687: a boat hoisted in with a model seated at a station of her own.

The launch's coxswain is her captain, and the director may seat a model there while she is
away. When she was hoisted in her hull went out of the game with the model still at its
station in it: not released, not told, still answered when it asked; and a minute on the
director was told "its station was released" of a station nobody had released.

The mend (the owner's word of 2 January 2027, through the lead): the model is stood down by the
world as she is hoisted in and told why, in the owner's words, "the launch is hoisted in";
the director's line is then true and is said once, and the seat is ended.

No program of any maker is started and no model asked: the stations are the tests' own.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_claude_door import no_real_program  # noqa: E402, F401  (autouse here too)
from test_directors_last_word import UNTIL, WEIGHTS  # noqa: E402
from test_kept_seat import read_whole  # noqa: E402
from test_seat_at_one_name_on_two_hulls import (  # noqa: E402
    COXSWAINS,
    FIRST,
    _aboard_again,
    _done,
    _in_the_launch,
    _seat,
    _seat_lines,
)

from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.remote import GameClient  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.world import crews, seats  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

WHY = "stood down by the world: the launch is hoisted in"
ENDS = f"The seat ends: {WEIGHTS} as {COXSWAINS}; its station was released."


def _seated_at_her_coxswains(tmp_path: Path) -> tuple[Any, Any, Any, Any, Any]:
    """The captain in his launch, a model seated at her coxswain's under the director's seat
    and standing by. The game, the ship, the launch, the model's harness, its bridge."""
    g, ship, boat = _in_the_launch(tmp_path)
    _done(g, _seat("coxswain"))
    client = GameClient("http://localhost:8000", "captain", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    read_whole(b, b.serve("state", {}))
    read_whole(b, b.serve("state", {}))
    b.serve("stand_by", UNTIL)
    g.driver.tick(20)
    return g, ship, boat, boat.agents["captain"], b


def test_the_owners_words_are_as_the_owner_gave_them():
    assert crews.HOISTED_IN_WORDS == "the {boat} is hoisted in"


def test_the_model_at_her_coxswains_is_stood_down_and_told_as_she_is_hoisted_in(tmp_path):
    g, ship, boat, h, b = _seated_at_her_coxswains(tmp_path)
    w = g.world
    assert not h.agent.released and director_seats(w)[FIRST].get("admitted") is not None
    _aboard_again(g, ship)
    at = w.clock.tick
    assert str(boat.id) not in w.hulls, "her hull is in the game yet"
    # released in the second she is hoisted in, by the world, for that and nothing else
    assert h.agent.released and h.agent.released_tick == at
    assert h.agent.released_reason == WHY
    # and told so, the next thing it asks
    told = read_whole(b, b.serve("state", {}))
    assert f"The station is released: {WHY}." in told, told
    # nobody was put at the ship's captain by it
    assert "captain" not in ship.agents
    # the director's line comes at the minute's look, once, and is true; the seat is ended and
    # is not kept as one whose door dropped
    assert not [x for x in _seat_lines(w) if "seat ends" in x]
    g.driver.tick(61)
    assert [x for x in _seat_lines(w) if "seat ends" in x] == [ENDS]
    assert not director_seats(w) and not seats.ended_seats(w)
    g.driver.tick(120)
    assert [x for x in _seat_lines(w) if "seat ends" in x] == [ENDS]


def test_it_replays_by_the_acts_and_opens_by_the_checkpoint_as_it_was_played(tmp_path):
    """(By the transcript this scene parts at the hoisting in with or without the mend, on a
    line of the boat's log about the deck: found here, told to the lead, not this fault's.)"""
    g, ship, boat, h, _b = _seated_at_her_coxswains(tmp_path)
    w = g.world
    _aboard_again(g, ship)
    g.driver.tick(61)
    data = json.loads(json.dumps(w.save()))
    copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=replay.BY_ACTS)
    assert copy.log.digest() == w.log.digest()
    assert _seat_lines(copy) == _seat_lines(w)
    assert copy.save()["station_acts"] == data["station_acts"]
    assert not director_seats(copy) and not seats.ended_seats(copy)
    w.consent_records_dir = str(tmp_path / "consent")
    saved = g.driver.save("hoisted")
    assert saved.kind == "driver.saved", saved.text
    back, report = replay.load_report(Path(saved.data["path"]), ship_factory)
    assert report.how == "checkpoint", report.words
    assert not director_seats(back) and not seats.ended_seats(back)
    assert str(boat.id) not in back.hulls
    assert [e.text for e in back.log.all()] == [e.text for e in w.log.all()][: len(back.log.all())]
    assert _seat_lines(back) == _seat_lines(w)


def test_one_who_only_commanded_her_is_not_stood_down(tmp_path):
    """The ship's officer, a model's, is untouched by her launch's coming home; and with no
    model in the launch nothing is stood down at all."""
    g, ship, boat = _in_the_launch(tmp_path)
    w = g.world
    _aboard_again(g, ship)
    assert not [e for e in w.log.all() if "hoisted in" in e.text and "stood down" in e.text]
    assert all(not x.agent.released for x in ship.agents.values())


# ---------------------------------------------------------------------------
# The door that comes after (the door's reader's must on 08dde8dae, 2 January 2027)
# ---------------------------------------------------------------------------

HELD_BY_THE_PLAYER = "This station is held by the player."


@pytest.mark.parametrize("after", [5, 61, 1800], ids=["the seat standing", "61 s", "half an hour"])
@pytest.mark.parametrize("door", ["api", "runner", "mcp"])
def test_no_door_of_its_own_comes_to_the_players_captains_after_it(tmp_path, door, after):
    """The model stood down as she was hoisted in. Its seat ends at the minute's look, and a
    door of its own naming `captain` was from then a door with no seat: seated at the SHIP's
    captain, the player's own, with no seat and no budget. By each door the desk has (a program
    that spends the owner's key, the local runner's, a chat's bridge), while the seat stands, a
    minute on and half an hour on: refused in the desk's own words, and nobody seated."""
    g, ship, boat, h, _b = _seated_at_her_coxswains(tmp_path)
    w = g.world
    _aboard_again(g, ship)
    g.driver.tick(after)
    assert (FIRST in director_seats(w)) is (after < 60)
    asked = g.http.post("/api/agents/captain", json={"model_name": WEIGHTS, "door": door})
    assert asked.status_code == 409, asked.text
    assert HELD_BY_THE_PLAYER in asked.text
    assert "captain" not in ship.agents, "a model sits at the player's own station"
    assert not [e for e in w.inputs if "seat_admitted" in e and e["tick"] > h.agent.released_tick]


def test_another_models_door_is_asked_as_any_door_is(tmp_path):
    """The refusal is of the model that sat in her, for the station it sat at: it is read off
    what the game keeps of its leaving, and of nobody else's."""
    g, ship, boat, h, _b = _seated_at_her_coxswains(tmp_path)
    w = g.world
    _aboard_again(g, ship)
    g.driver.tick(61)
    assert crews.stood_down_as_she_was_hoisted_in(w, "captain", WEIGHTS)
    assert not crews.stood_down_as_she_was_hoisted_in(w, "captain", "another model")
    assert not crews.stood_down_as_she_was_hoisted_in(w, "master", WEIGHTS)
    kept = [k for k in w.leavings_kept if k["leaving"]["identity"] == WEIGHTS]
    assert [(k["station"], k["leaving"]["reason"]) for k in kept] == [
        ("captain of the Amazon's launch", WHY)
    ]


NO_STATION = "No station is offered in this session."


@pytest.mark.parametrize("sat", [True, False], ids=["it sat in her", "no door had come"])
@pytest.mark.parametrize("after", [5, 61, 1800], ids=["within the minute", "61 s", "half an hour"])
@pytest.mark.parametrize("door", ["api", "runner", "mcp"])
def test_with_the_player_at_another_post_its_door_is_refused_all_the_same(
    tmp_path, door, after, sat
):
    """The door's reader's first should, the lead's must: the player seated as the officer of the
    watch, so that the captain's station is not the player's. A door of the seat that went with
    its boat was let in at the ship's captain with NO BUDGET (by the door that spends the owner's
    key, uncounted), where the trunk had it under the seat's. Refused whoever holds the station,
    in the desk's bare words, no existing sentence saying why truly."""
    from test_seat_kept_while_he_is_away import _into_the_launch, _seated

    from freesail.agents.remote import NO_STATION_WORDS, Desk
    from freesail.agents.seat import seat_player

    assert NO_STATION_WORDS == NO_STATION
    g, ship, _ = _seated(tmp_path, "")
    w = g.world
    w.scenario.director["seats"] = 4
    with g.driver.lock:
        seat_player(w, "officer", door="console")
    _into_the_launch(g, ship)
    g.driver.tick(30)
    _done(g, _seat("coxswain"))
    if sat:
        client = GameClient("http://localhost:8000", "captain", http=g.http)
        b = M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
        read_whole(b, b.serve("state", {}))
        read_whole(b, b.serve("state", {}))
        b.serve("stand_by", UNTIL)
        g.driver.tick(20)
    _aboard_again(g, ship)
    assert Desk._players_post(w) == (str(ship.id), "officer of the watch")
    g.driver.tick(after)
    asked = g.http.post("/api/agents/captain", json={"model_name": WEIGHTS, "door": door})
    assert asked.status_code == 409, asked.text
    assert asked.json()["detail"] == NO_STATION
    assert "captain" not in ship.agents
    assert not [e for e in w.inputs if "seat_admitted" in e and e["tick"] >= w.clock.tick - after]


@pytest.mark.parametrize("road", ["checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS])
def test_it_holds_in_a_game_saved_and_opened_again(tmp_path, road):
    """What the desk reads is in the save (the game's kept leavings): the game saved after the
    seat has ended, opened again by each road, refuses the door the same."""
    from test_mcp_server import Game

    g, ship, boat, h, _b = _seated_at_her_coxswains(tmp_path)
    w = g.world
    _aboard_again(g, ship)
    g.driver.tick(61)
    assert not director_seats(w)
    if road == "checkpoint":
        path = replay.save_to_file(w, tmp_path / "game.json", checkpoint=True)
        back, report = replay.load_report(path, ship_factory)
        assert report.how == "checkpoint", report.words
    else:
        data = json.loads(json.dumps(w.save()))
        back = replay.replay(data, ship_factory, road=road)
    assert crews.stood_down_as_she_was_hoisted_in(back, "captain", WEIGHTS)
    again = Game(tmp_path / "again", world=back)
    asked = again.http.post("/api/agents/captain", json={"model_name": WEIGHTS, "door": "api"})
    assert asked.status_code == 409, asked.text
    assert HELD_BY_THE_PLAYER in asked.text
    assert "captain" not in back.agents


def test_hoisted_in_at_once_by_the_order_with_no_second_played_it_is_stood_down_too(tmp_path):
    """The officer's reader's must on 08dde8dae: the launch lying close by her ship, `come
    alongside` hoists her in AT ONCE, between two seconds. The model was not released and not
    told, was answered as before, and the director was told its station was released."""
    g, ship, boat = _in_the_launch(tmp_path)
    w = g.world
    _done(g, _seat("coxswain"))
    client = GameClient("http://localhost:8000", "captain", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    read_whole(b, b.serve("state", {}))
    read_whole(b, b.serve("state", {}))
    b.serve("stand_by", UNTIL)
    h, at = boat.agents["captain"], w.clock.tick
    g.driver.submit("come alongside")
    assert w.clock.tick == at, "a second was played: the scene's place must be found anew"
    assert w.own is ship and str(boat.id) not in w.hulls
    assert h.agent.released and h.agent.released_reason == WHY
    assert f"The station is released: {WHY}." in read_whole(b, b.serve("state", {}))
    g.driver.tick(61)
    assert [x for x in _seat_lines(w) if "seat ends" in x] == [ENDS]
    assert not director_seats(w) and "captain" not in ship.agents
    asked = g.http.post("/api/agents/captain", json={"model_name": WEIGHTS, "door": "api"})
    assert asked.status_code == 409 and HELD_BY_THE_PLAYER in asked.text
