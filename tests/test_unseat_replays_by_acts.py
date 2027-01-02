"""Carried fault 564: an `unseat` given as an input replays by its acts to the log of the play.

Found on 1 January 2027 by the replay of another piece of work, and older than it. A station
held by a model under a director's seat, stood down by an `unseat` that is an INPUT of the save
(the owner's own `world: unseat:`, the director's at the console): in play the station's
stand-down line is written inside the order, before the order's own line. A replay by the
transcript gave the same. A replay BY THE ACTS gave the order's line first and the station's
after it, since the station's lines are its acts and were given after the input: the same
lines, the other way round, and another digest. The replay had this case and its mend for a
station stood down by its unbinding (package 42); the same is done here, the station's release
left to the order, whose words say whom it stood down.

Two more roads, found by its readers and mended with it (its successor):

- **A seat nobody has filled yet** (the view's reader's must). The replay named every seat the
  words of the `unseat` name, whether or not anybody is stood down by it; with no release to
  stop at, it then gave whatever that station did after the order in that second BEFORE the
  order: a model seated there by hand, the clock held as an owner does it, came before the order
  that gave up the seat, and where it was the seat's own model the order then said it had stood
  that model down, which never happened. Only a seat whose station its own model holds now is
  named, as `seats.give_up` itself asks before it stands anybody down.
- **The director's own tool** (carried fault 576; the door's reader's mend, VERDICT-58): an
  `unseat` that is a station's ACT and no input had the same two lines the other way round.

Not mended here, and said: an `unseat` written in a scenario, which the world does in its tick,
is neither an input nor an act and does not fall out of the same condition.

No program of any maker is started and no model asked: the station is a bridge of the tests'.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_director import call, reply, seat_director  # noqa: E402
from test_kept_seat import read_whole  # noqa: E402
from test_mcp_server import Game  # noqa: E402

from freesail.agents import Fake, consent  # noqa: E402
from freesail.agents import director as D  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.model import Reply  # noqa: E402
from freesail.agents.remote import GameClient  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

# (a name of the tests' own with no " as " in it, which the seat's form reads the station after)
MODEL = "made-up-model-of-the-watch-8"
ANOTHER = "made-up-model-of-another-maker-5"
OFFICER = "officer of the watch"
KEY = f"own/{OFFICER}"


def _a_seat_held(tmp_path: Path) -> Any:
    """A game with a director's seat held for the officer's station, and nobody at it yet."""
    for model in (MODEL, ANOTHER):
        consent.Record(model, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
            tmp_path / "consent"
        )
    g = Game(tmp_path)
    w = g.world
    w.consent_records_dir = str(tmp_path / "consent")
    w.scenario.director = {"models": [MODEL], "seats": 2, "seats_in_voyage": 4}
    e = w.world_order(f"seat: {MODEL} as officer for 20 samples", "the director")
    assert e.data["result"] == "done", e.text
    return g


def _takes_the_station(g: Any, model: str) -> None:
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    b = M.Bridge(client, model, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    read_whole(b, b.serve("state", {}))
    b.serve("stand_by", {"until": "eight bells"})
    assert not g.world.agents[OFFICER].agent.released


def _an_officer_under_a_seat(tmp_path: Path) -> tuple[Any, Any]:
    g = _a_seat_held(tmp_path)
    _takes_the_station(g, MODEL)
    assert director_seats(g.world)[KEY].get("admitted") is not None
    return g, g.world.agents[OFFICER]


def _the_same_by_both_roads(w: Any, roads: tuple[str, ...] = ()) -> None:
    data = json.loads(json.dumps(w.save()))
    for road in roads or (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert [(x.tick, x.kind) for x in copy.log.all()] == [
            (x.tick, x.kind) for x in w.log.all()
        ], road
        assert copy.log.digest() == w.log.digest(), road
        assert director_seats(copy) == director_seats(w), road
        if road == replay.BY_ACTS:
            # the acts' record whole and in its order, those given early among them: a game
            # loaded so and saved again keeps them (the door's reader's should, VERDICT-59).
            # (By the transcript the acts are made anew, and the record differs from the
            # play's in where a station's count of inputs at its start is written: the
            # trunk's, and none of this.)
            assert copy.save()["station_acts"] == data["station_acts"], road


@pytest.mark.parametrize("source", ["the owner", "the director"])
def test_an_unseat_given_as_an_input_replays_by_both_roads_to_the_log_of_the_play(tmp_path, source):
    g, officer = _an_officer_under_a_seat(tmp_path)
    w = g.world
    g.driver.tick(120)
    with g.driver.lock:
        e = w.world_order("unseat: officer, the watch is relieved", source)
    assert e.data["result"] == "done" and officer.agent.released
    at = [x.kind for x in w.log.all() if x.tick == 120]
    assert at.index("agent.stopped") < at.index("world.order")  # as the play wrote them
    g.driver.tick(120)
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert [x.kind for x in copy.log.all() if x.tick == 120] == at, road
        assert copy.log.digest() == w.log.digest(), road
        assert copy.agents[OFFICER].agent.released and not director_seats(copy), road


@pytest.mark.parametrize("by_hand", ["the seat's own model", "another model", "nobody"])
def test_an_unseat_of_a_seat_nobody_has_filled_replays_to_the_play_by_both_roads(tmp_path, by_hand):
    """The view's reader's must: the seat held, a hundred seconds, the owner's `unseat`, and in
    the same second (the clock held) the station taken at a door by hand, with no seat: by the
    seat's own model, by another, or by nobody. The order stood nobody down, and says so; the
    replay by the acts gives the taking after the order, as the play had it."""
    g = _a_seat_held(tmp_path)
    w = g.world
    g.driver.tick(100)
    with g.driver.lock:
        e = w.world_order("unseat: officer, not wanted", "the owner")
    assert e.data["result"] == "done" and "stood down" not in e.text, e.text
    if by_hand != "nobody":
        _takes_the_station(g, MODEL if by_hand == "the seat's own model" else ANOTHER)
        assert w.clock.tick == 100  # in the same second as the order
    g.driver.tick(120)
    # (By the TRANSCRIPT the case of the seat's own model parted until carried fault 577's mend:
    # that road found the station made ahead for the model's door and stood it down. Both roads
    # in every case now; `tests/test_seats_made_ahead.py` has the scene for itself.)
    _the_same_by_both_roads(w)


def test_an_unseat_by_the_directors_own_tool_replays_to_the_play_by_both_roads(tmp_path):
    """Carried fault 576: a director at its station gives the `unseat` through its own tool. It
    is that station's ACT and no input, and the officer's stand-down inside it came after the
    order's line in a replay by the acts. The door's reader's mend (VERDICT-58)."""
    g, officer = _an_officer_under_a_seat(tmp_path)
    w = g.world
    # (On this branch the director's stand-down of a station a bridge holds is HELD BACK for the
    # station's last word, carried fault 519, and given as an input of its own: that road is
    # `tests/test_directors_last_word.py`'s. The act's own road is what this test plays, so the
    # desk is given no clock to hold, as at a console: the order is then given at once.)
    g.driver.desk.clock = None
    D.set_brief(w, "quiet-passage", source="the test")
    order = "unseat: officer, he has seen enough"
    seat_director(w, Fake([reply("", call("world_order", text=order))], when_done=Reply()))
    for _ in range(8):
        if officer.agent.released:
            break
        g.driver.tick(60)
    assert officer.agent.released and not director_seats(w)
    assert officer.agent.released_reason == "stood down by the director: he has seen enough"
    kinds = [x.kind for x in w.log.all() if x.tick == officer.agent.released_tick]
    last_order = len(kinds) - 1 - kinds[::-1].index("world.order")
    assert kinds.index("agent.stopped") < last_order  # as the play wrote them
    g.driver.tick(120)
    _the_same_by_both_roads(w)


def test_the_same_officer_unseated_twice_in_one_turn_replays_to_the_play_by_both_roads(tmp_path):
    """The view's reader's edge (VERDICT-51), the trunk's own: the director gives the same
    `unseat` twice in one turn. The first stands the officer down; the second is refused, "The
    director holds no seat at ...", and says no more: nobody is there. The acts' record keeps the
    officer's release where its state was next written, after the second order, and the replay
    by the acts gave the second order to a station still held: a sentence more, that it was
    seated by the owner."""
    g, officer = _an_officer_under_a_seat(tmp_path)
    w = g.world
    # (On this line the director's stand-down of a station a bridge holds is held back for its
    # last word, and an order said again waits with the first: `tests/
    # test_last_word_never_cut_short.py` plays that. The acts' own road is what this test
    # plays, so the desk is given no clock to hold, as at a console.)
    g.driver.desk.clock = None
    D.set_brief(w, "quiet-passage", source="the test")
    order = call("world_order", text="unseat: officer, he has seen enough")
    seat_director(w, Fake([reply("", order, order)], when_done=Reply()))
    for _ in range(8):
        if officer.agent.released:
            break
        g.driver.tick(60)
    assert officer.agent.released and not director_seats(w)
    refused = [x.text for x in w.log.all() if "holds no seat" in x.text]
    assert len(refused) == 1 and "seated by the owner" not in refused[0], refused
    g.driver.tick(120)
    _the_same_by_both_roads(w)


def _asked(w: Any, source: str = "world_order") -> list[set[str]]:
    return replay._unseated_by(w, {source: "unseat: officer, the watch is relieved"})


def test_the_stations_an_unseat_stands_down_are_those_its_own_model_holds_now(tmp_path):
    """The condition part by part (the view's reader: two parts were held by no test, and no
    play reaches them by themselves). Named: a station its seat's own model holds. Not named:
    a seat nobody has filled; a station another model holds, seated by hand with no seat; a
    station already released; and any input that is no `unseat`."""
    g = _a_seat_held(tmp_path)
    w = g.world
    assert _asked(w) == []  # nobody at it
    _takes_the_station(g, ANOTHER)  # by hand: no seat is held for that model
    assert director_seats(w)[KEY].get("admitted") is None
    assert not w.agents[OFFICER].agent.released and _asked(w) == []  # whatever the model


def test_a_station_already_released_is_not_stood_down_by_an_unseat(tmp_path):
    g, officer = _an_officer_under_a_seat(tmp_path)
    w = g.world
    for source in ("world_order", "director_order", "after_last_word"):
        assert _asked(w, source) == [{OFFICER}]  # (each by the names its acts are under)
    assert replay._unseated_by(w, {"world_order": "seat: x as officer for 2 samples"}) == []
    assert replay._unseated_by(w, {"order": "unseat: officer"}) == []
    with g.driver.lock:
        officer.stand_down("the watch is over", by="the captain")
    assert officer.agent.released and KEY in director_seats(w)  # before the minute's look
    assert _asked(w) == []
