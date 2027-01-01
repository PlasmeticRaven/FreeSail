"""The station of a session the harbour started, when that session ends (package 152; carried
fault 388, the officer's half; the owner's two long games of December 2026, in which the officer
of the watch lost the deck, the general authority and every leave at each session that ended and
each restart of the game, and had the same model again within seconds).

A session that ends by itself while the game runs: its station is kept thirty minutes, as a chat
client's is, and the next session of the same model has it as it was, with the brief whole. The
game closed and opened again: the same model, the next to sit there, has again what it held. And
the words: a line lost, a session stopped and a game closed are each said as what happened, in no
word of a leaving. Every program here is a stand-in."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).parent))  # the door's own tests' game and helpers
from test_claude_door import EXIT, MODEL, OTHER_MODEL, WAIT, Started, first_report  # noqa: E402
from test_kept_seat import BRIEF, OFFICER, read_whole  # noqa: E402
from test_mcp_server import Game  # noqa: E402

from freesail.agents import consent, remote  # noqa: E402
from freesail.agents import harness as H  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.agent import GAME_CLOSED, LINE_LOST, SESSION_STOPPED  # noqa: E402
from freesail.agents.fake import Fake  # noqa: E402
from freesail.agents.harness import Harness  # noqa: E402
from freesail.agents.model import Reply  # noqa: E402
from freesail.agents.remote import DeskError, GameClient, make_station  # noqa: E402
from freesail.agents.seat import seat_player  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.ui import server  # noqa: E402


def _yes(tmp_path: Path, name: str = MODEL) -> None:
    record = consent.Record(name, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
    record.write(tmp_path / "consent")


class Watch:
    """A game with an officer in a session the harbour started: the deck, the general authority
    and two leaves given him."""

    def __init__(self, tmp_path: Path):
        self.tmp = tmp_path
        _yes(tmp_path)
        self.g = Game(tmp_path)
        self.launch, self.b, brief = self.session()
        assert BRIEF in brief
        for said in ("you have the deck", "you may work the ship", "you may tack ship"):
            assert self.g.world.submit(said).kind != "order.rejected", said
        self.b.serve("stand_by", {"until": "eight bells"})
        assert self.held()[:2] == (True, True) and self.held()[2]

    def session(self, model: str = MODEL) -> tuple[str, M.Bridge, str]:
        """A session begun by the harbour, and its first result, read whole."""
        launch = self.desk.reserve_harbour_mcp("officer", "", model)
        client = GameClient("http://localhost:8000", "officer", http=self.g.http)
        b = M.Bridge(client, model, wait=0.0, tell_owner=lambda t: None, harbour_mcp=launch)
        return launch, b, read_whole(b, b.serve("get_brief", {}))

    @property
    def desk(self) -> remote.Desk:
        return self.g.driver.desk

    @property
    def h(self) -> Any:
        return self.g.world.agents[OFFICER]

    @property
    def seat(self) -> remote.Seat:
        return self.desk.seat_at(OFFICER)

    def held(self, h: Any = None) -> tuple[bool, bool, list[str]]:
        a = (h or self.h).agent
        return a.has_deck, a.general, a.leaves_said()

    def lines(self, kind: str = "agent.") -> list[str]:
        return [e.text for e in self.g.world.log if e.kind.startswith(kind)]


@pytest.fixture(autouse=True)
def _a_short_last_word(monkeypatch):
    """No model is here to come back to the owner's exit (`ui.server.last_words`)."""
    monkeypatch.setattr(server, "LAST_WORDS_WAIT_S", 0.3)


@pytest.fixture
def w(tmp_path):
    return Watch(tmp_path)


# -- the session ends, and the game runs on -----------------------------------------------


@pytest.mark.parametrize("ended", ["its bridge said so first", "killed with its bridge"])
def test_the_next_session_of_the_same_model_has_the_station_as_it_was(w, ended):
    was, log, seatings = w.held(), len(w.g.world.log), w.h.agent.seatings
    if ended == "its bridge said so first":
        w.b.close()
        assert w.seat.kept_until is not None
    w.desk.close_harbour_mcp(w.launch, by_itself=True)
    assert w.desk._is_kept(w.seat) and w.held() == was
    assert len(w.g.world.log) == log  # nothing in the ship's log while it is kept
    said = [t for t in w.g.said if "session has ended" in t]
    assert len(said) == 1 and "The station is kept until" in said[0]
    # a new conversation, which has read nothing: the brief whole, with what it holds in it
    _launch, b, brief = w.session()
    assert BRIEF in brief and "Your call was not run" not in brief
    assert "You have the deck, since" in brief and "general authority to work the ship" in brief
    assert w.held() == was and w.h.agent.seatings == seatings and w.h.agent.standing_by
    assert w.seat.kept_until is None and w.desk._keeps_session(w.seat)
    assert not w.lines("agent.stopped")
    # and the older session's going again touches nothing
    w.desk.close_harbour_mcp(w.launch)
    assert w.held() == was and b.phase == M.STATION


def test_past_its_time_the_line_is_said_lost_and_what_is_gone_is_named(w):
    leaves = w.held()[2]
    w.desk.close_harbour_mcp(w.launch, by_itself=True)
    w.desk.time_is_up(w.seat, w.seat.kept_until)
    assert w.h.agent.released and w.lines("agent.stopped") == [
        f"The {OFFICER}'s line was lost, and nobody came back to it within thirty minutes; the "
        "station is open. The game is saved."
    ]
    w.session()
    assert w.held() == (False, False, [])
    (again,) = [t for t in w.lines("agent.stationed") if "takes the station again" in t]
    assert again.endswith(
        "the second seating; its line was lost, and nobody came back to it within thirty minutes. "
        "The deck went back to the captain when the line was lost, and what the captain's word "
        f"allowed lapsed with it: the general authority; {leaves[0]}."
    ), again
    assert "stood down" not in " ".join(w.lines())


@pytest.mark.parametrize("bridge", ["goes first", "is killed"])
def test_the_owners_stop_lets_it_go_at_once(w, bridge):
    w.desk.harbour_mcp_stops(w.launch)
    if bridge == "goes first":
        w.b.close()
    w.desk.close_harbour_mcp(w.launch)
    assert w.h.agent.released and w.lines("agent.stopped") == [
        f"The owner stopped the {OFFICER}'s session; the station is open. The game is saved."
    ]


def test_the_owners_stop_after_it_ended_lets_the_kept_station_go(w):
    w.desk.close_harbour_mcp(w.launch, by_itself=True)
    w.desk.harbour_mcp_stops(w.launch)
    w.desk.close_harbour_mcp(w.launch)
    assert w.h.agent.released and w.h.agent.let_go == SESSION_STOPPED


def test_a_refused_session_is_not_kept(w):
    w.desk.close_harbour_mcp(w.launch)
    assert w.h.agent.released and w.h.agent.let_go == ""


def test_another_model_is_refused_the_kept_station_and_told_how_it_is_let_go(w):
    w.desk.close_harbour_mcp(w.launch, by_itself=True)
    with pytest.raises(DeskError) as why:
        w.desk.reserve_harbour_mcp("officer", "", OTHER_MODEL)
    assert "is kept for" in why.value.words and "stand down the" in why.value.words
    assert w.held()[0]


@pytest.mark.parametrize("bar", ["a no on record", "left for good elsewhere"])
def test_no_new_session_is_seated_past_its_models_own_word(w, bar):
    w.desk.close_harbour_mcp(w.launch, by_itself=True)
    if bar == "a no on record":
        for old in (w.tmp / "consent").glob("*"):
            old.unlink()
        no = consent.Record(MODEL, "t", "2026-10-24", consent.NO, answer="No.")
        no.write(w.tmp / "consent")
        _launch, _b, said = w.session()
        assert BRIEF not in said
    else:
        H.record_final_at_consent(w.g.world, "watcher", MODEL, "the opt_out tool", "Enough.")
        with pytest.raises(DeskError):
            w.session()
        return
    assert w.h.agent.released and not w.held()[0]
    assert w.lines("agent.stopped") == [
        f"The {OFFICER}'s line was lost; the station is open. The game is saved."
    ]


def test_the_same_model_at_a_chat_clients_door_takes_it_up_too(w):
    w.desk.close_harbour_mcp(w.launch, by_itself=True)
    was = w.held()
    client = GameClient("http://localhost:8000", "officer", http=w.g.http)
    b = M.Bridge(client, MODEL, wait=0.0, tell_owner=lambda t: None)
    assert BRIEF in read_whole(b, b.serve("state", {}))
    assert w.held() == was and not w.seat.harbour_mcp and w.desk._keeps(w.seat)


@pytest.mark.parametrize(
    "ends",
    [
        "by itself",
        "stopped by the owner",
        "with the game",
        "with the game, at the harbour",
        "by itself, then with the game, at the harbour",
    ],
)
def test_a_real_session_that_ends(tmp_path, monkeypatch, ends):
    """The harbour's own part, with a stand-in for the agent's program: which ending is which."""
    _yes(tmp_path)
    s = Started(tmp_path, monkeypatch, [first_report(), WAIT, EXIT])
    try:
        assert s.start(station="officer").status_code == 200 and s.admitted.wait(20)
        client = GameClient("http://localhost:8000", "officer", http=s.g.http)
        b = M.Bridge(client, MODEL, wait=0, tell_owner=lambda t: None, harbour_mcp=s.launch())
        read_whole(b, b.serve("get_brief", {}))
        h = s.g.world.agents[OFFICER]
        s.g.world.submit("you have the deck")
        assert h.agent.has_deck
        door = s.door()
        if ends.startswith("by itself"):
            s.go()
            door.proc.wait(timeout=20)
            until = time.monotonic() + 20
            while door.id in s.harbour._player_codex and time.monotonic() < until:
                s.harbour.tend_seats()
            assert h.agent.has_deck and s.g.driver.desk.seat_at(OFFICER).kept_until is not None
        elif ends == "stopped by the owner":
            s.harbour.stop_door(door.id)
            assert h.agent.released and h.agent.let_go == SESSION_STOPPED
        if ends.endswith("at the harbour"):
            # the harbour's own ending of a game, which goes on itself
            ended = s.g.http.post("/api/harbour/end", json={"lose_unsaved": True})
            assert ended.status_code == 200 and "was saved as" in " ".join(ended.json()["lines"])
        s.harbour.close()
        if ends != "stopped by the owner":
            assert h.agent.released and h.agent.let_go == GAME_CLOSED
            assert h.agent.deck_held_over
    finally:
        s.close()


# -- the game closed, and opened again ----------------------------------------------------


def _closed(w: Watch) -> Path:
    """The game closed with the officer at the watch, and its save."""
    w.desk.harbour_mcp_stops(w.launch, closing=True)
    w.b.close()
    w.desk.close_harbour_mcp(w.launch)
    assert w.lines("agent.stopped") == [f"The game was closed with the {OFFICER} at the station."]
    path = w.tmp / "closed.json"
    replay.save_to_file(w.g.world, path)
    return path


def _opened(path: Path, road: str) -> Any:
    if road == "the checkpoint":
        world, report = replay.load_report(path, ship_factory)
        assert report.how == "checkpoint", report.words
        return world
    data = json.loads(path.read_text(encoding="utf-8"))
    return replay.replay(data, ship_factory, road=getattr(replay, road))


def _whole(h: Any) -> tuple[Any, ...]:
    """Every part of what the captain's word gives a station."""
    a = h.agent
    deck = a.deck, a.deck_tick, a.deck_stamp
    return (*deck, a.general, a.general_words, a.bidden, a.leaves, a.ordered, a.heard_upto)


ROADS = ("the checkpoint", "BY_TRANSCRIPT", "BY_ACTS")


def _again(world: Any, model: str = MODEL) -> Any:
    h = world.agents[OFFICER]
    h.reseat(Fake([lambda last, turns: Reply()], loop=True), identity=model, door="mcp")
    h.save_fn = lambda *_: None
    return h


@pytest.mark.parametrize("road", ROADS)
def test_a_game_opened_again_gives_the_same_model_what_it_held(w, road):
    # an order he is told to carry out is the captain's word for it too
    w.g.world.submit("tell the officer to shorten sail")
    was, whole = w.held(), _whole(w.h)
    assert "shorten sail" in was[2] and w.h.agent.ordered and w.h.agent.bidden
    world = _opened(_closed(w), road)
    assert world.agents[OFFICER].agent.released and world.log.digest() == w.g.world.log.digest()
    h = _again(world)
    assert w.held(h) == was and _whole(h) == whole
    line = [e.text for e in world.log if "takes the station again" in e.text][-1]
    assert line.endswith(
        "the second seating; the game was closed. It has again what it held: the deck; the "
        f"general authority; {'; '.join(was[2])}."
    ), line
    # the captain's word is still his word: taken back as it would have been
    assert world.submit("you may not work the ship").kind != "order.rejected"
    assert w.held(h)[:2] == (True, False)
    # and that game, saved after it, is the same game by every road
    world.run(30)
    path = w.tmp / "after.json"
    replay.save_to_file(world, path)
    for other in ROADS:
        copy = _opened(path, other)
        assert copy.log.digest() == world.log.digest(), other
        assert w.held(copy.agents[OFFICER]) == w.held(h), other


@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize("who", ["another model", "another model first", "the player first"])
def test_anyone_else_ends_it(w, road, who):
    world = _opened(_closed(w), road)
    if who == "another model":
        h = _again(world, OTHER_MODEL)
    elif who == "another model first":
        h = _again(world, OTHER_MODEL)
        h.door_act("stand_down", "to rest", "its own word")
        h = _again(world)
    else:
        was = world.agents[OFFICER].agent
        seat = seat_player(world, OFFICER)
        # (and there and then: not first as a model comes after the player)
        assert (was.held_over, was.general, was.leaves_said()) == (None, False, [])
        seat.stand_down_quietly("done")
        h = _again(world)
    assert w.held(h) == (False, False, [])
    if who != "another model first":
        line = [e.text for e in world.log if "takes the station again" in e.text][-1]
        assert "The deck went back to the captain then, and what the captain's word" in line


@pytest.mark.parametrize("has", [True, False])
def test_another_officer_with_the_deck_ends_it(w, has):
    """The deck given elsewhere between is no longer his to have again; what he was allowed is, and
    the line names that alone. One who has not the deck ends nothing."""
    world = w.g.world
    was = w.held()
    _closed(w)
    second = Harness(world, make_station(world, "second officer", None), Fake([Reply()], loop=True))
    second.save_fn = lambda *_: None
    second.start()
    if has:
        second.give_deck()
    assert second.agent.has_deck is has
    h = _again(world)
    assert w.held(h) == ((False, *was[1:]) if has else was)
    assert second.agent.has_deck is has
    line = [e.text for e in world.log if "takes the station again" in e.text][-1]
    assert ("again what it held: the deck; " in line) is not has
    if has:
        assert line.endswith("It has again what it held: the general authority; tack ship.")


TAKEN_BACK = {
    "I have the deck": (
        "The captain has the deck. Nobody is at the officer of the watch's station, and it does "
        "not come back with the model that held it.",
        "the general authority; tack ship",
    ),
    "you may not tack ship": (
        "The officer of the watch may not tack ship; the captain's word is taken back.",
        "the deck; the general authority",
    ),
    "you may not work the ship": (
        "The officer of the watch has no longer the captain's general authority to work the ship; "
        "his word is taken back. What he allowed by name stands: tack ship.",
        "the deck; tack ship",
    ),
    "stand down the officer of the watch": (
        "The officer of the watch's station is stood down with nobody at it. What was held over "
        "for its model is ended: the deck; tack ship; the general authority.",
        "",
    ),
}


@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize("closing", ["the closing", "the harbour's end"])
@pytest.mark.parametrize("moment", ["at once", "a tick after"])
@pytest.mark.parametrize("order", TAKEN_BACK)
def test_the_captain_takes_back_what_is_held_over_with_nobody_there(
    tmp_path, monkeypatch, order, moment, closing, road
):
    """The lead's rule, on a reader's finding (1 January 2027): what is held over is the captain's
    to take back at any moment, as if the officer were there. His orders were refused for want of
    a holder, and the officer had all of it at his seating."""
    path = tmp_path / "closed.json"
    if closing == "the closing":
        path = _closed(Watch(tmp_path))
    else:
        path = _ended_at_the_harbour(tmp_path, monkeypatch)
    world = _opened(path, road)
    if moment == "a tick after":
        world.tick()
    said, left = TAKEN_BACK[order]
    done = world.submit(order)
    assert done.kind != "order.rejected" and said in " ".join(
        e.text for e in list(world.log)[-3:]
    ), done.text
    now = world.agents[OFFICER].agent  # ended there and then, and not first at the seating
    assert (now.deck_held_over, now.general, "tack ship" in now.leaves_said()) == tuple(
        x in left for x in ("the deck", "the general authority", "tack ship")
    )
    again = world.submit(order)  # and there is no more of it to take
    assert again.kind == "order.rejected"
    h = _again(world)
    line = [e.text for e in world.log if "takes the station again" in e.text][-1]
    assert line.endswith(
        f"the game was closed. It has again what it held: {left}." if left else "was closed."
    ), line
    deck, general, leaves = Watch.held(None, h)
    assert deck is ("the deck" in left) and general is ("authority" in left)
    assert ("tack ship" in leaves) is ("tack ship" in left)
    # the same game by every road, saved after it: also where he spoke before the opened game's
    # first tick, which a replay by the acts answered out of the station as it was before it was
    # let go (carried fault 563)
    after = tmp_path / "after.json"
    replay.save_to_file(world, after)
    for other in ROADS:
        copy = _opened(after, other)
        assert copy.log.digest() == world.log.digest(), other
        assert _whole(copy.agents[OFFICER]) == _whole(h), other


@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize(
    "told, back",
    [
        (["do not tack ship on any account"], True),
        (["belay that"], True),
        (["shorten sail"], False),
        (["set the royals"], False),
        (["shorten sail", "belay that"], False),
        (["tack ship", "belay that"], True),
        (["tack ship"], False),
        (["keep a good lookout"], False),
    ],
)
def test_a_telling_takes_back_what_is_held_over_as_from_an_officer_there(
    tmp_path, told, back, road
):
    """The officer's reader's fourth: the word was kept for whoever came, and his brief then said
    both that he may tack ship and that he was told not to. It is kept still, and takes the leave
    back where it would from an officer there; of itself it gives an empty station none."""
    seated = Watch(tmp_path / "seated")
    world = _opened(_closed(Watch(tmp_path)), road)
    world.tick()
    for words in told:
        seated.g.world.submit(f"tell the officer: {words}")
        line = world.submit(f"tell the officer: {words}").text
        assert "may" not in line.split("for whoever takes it)")[1], line  # it gives nobody leave
    assert ("tack ship" not in seated.h.agent.leaves_said()) is back  # the rule it is held to
    assert "the words are kept in its journal" in line
    assert ("The captain's word to tack ship is taken back." in line) is back
    h = _again(world)
    assert Watch.held(None, h) == (True, True, [] if back else ["tack ship"])
    after = tmp_path / "after.json"
    replay.save_to_file(world, after)
    for other in ROADS:
        copy = _opened(after, other)
        assert copy.log.digest() == world.log.digest(), other
        assert _whole(copy.agents[OFFICER]) == _whole(h), other


@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize(
    "order, rest",
    [
        ("you may tack ship only by day", "only by day"),
        ("you may tack ship if the land closes", "if the land closes"),
        ("you may tack ship when I give the word", None),
        ("tell the officer: you may tack ship only by day", "only by day"),
        # what gives an empty station more than it has is refused it, or kept to be read
        ("you may tack ship", ""),
        ("you may wear ship only by day", ""),
        ("tell the officer: you may wear ship only by day", ""),
    ],
)
def test_a_bound_put_to_a_leave_is_heard_with_nobody_there(tmp_path, order, rest, road):
    """Standard-cases player B's edge: the narrowing was refused, and he came back with leave at
    any hour. Beside each, what the same words leave a seated officer of the same leave."""

    def tack(h: Any) -> list[str]:
        return [x[3] for x in h.agent.leaves if x[1] == "tack ship"]

    seated = Watch(tmp_path / "seated")
    seated.g.world.submit(order)
    world = _opened(_closed(Watch(tmp_path)), road)
    line = world.submit(order)
    h = _again(world)
    assert tack(h) == tack(seated.h) == ([] if rest is None else [rest])
    assert h.agent.leaves_said() == ([] if rest is None else ["tack ship"])
    if rest:
        said = f"The captain's word to tack ship stands now as he last said it: tack ship {rest}."
        assert said in line.text and line.kind != "order.rejected"
    elif rest is None:
        assert "The captain's word to tack ship is taken back." in line.text
    else:
        assert "stands now" not in line.text
        assert (line.kind == "order.rejected") is (not order.startswith("tell"))
    after = tmp_path / "after.json"
    replay.save_to_file(world, after)
    for other in ROADS:
        copy = _opened(after, other)
        assert copy.log.digest() == world.log.digest(), other
        assert _whole(copy.agents[OFFICER]) == _whole(h), other


def _ended_at_the_harbour(tmp_path: Path, monkeypatch) -> Path:
    """The same watch in a real harbour's session, and the save its own end of the game left."""
    _yes(tmp_path)
    s = Started(tmp_path, monkeypatch, [first_report(), WAIT])
    try:
        assert s.start(station="officer").status_code == 200 and s.admitted.wait(20)
        client = GameClient("http://localhost:8000", "officer", http=s.g.http)
        b = M.Bridge(client, MODEL, wait=0, tell_owner=lambda t: None, harbour_mcp=s.launch())
        read_whole(b, b.serve("get_brief", {}))
        for said in ("you have the deck", "you may work the ship", "you may tack ship"):
            s.g.world.submit(said)
        seat = s.g.driver.desk.seat_at(OFFICER)
        assert s.harbour.end(lose_unsaved=True)["lines"][0] == "The game is ended."
        return Path(seat.saves[-1])
    finally:
        s.close()


def test_a_consent_asked_afresh_is_a_new_seating(w):
    """A model whom the owner asks again in the game opened again: its yes seats it, with nothing
    of what was held over (the lead, 1 January 2027)."""
    w.g.driver.replace_world(_opened(_closed(w), "the checkpoint"))
    w.g.world = w.g.driver.world
    assert w.h.agent.deck_held_over and w.held()[1]
    client = GameClient("http://localhost:8000", "officer", http=w.g.http)
    b = M.Bridge(client, MODEL, wait=0.0, tell_owner=lambda t: None, ask_again=True)
    b.serve("state", {})
    assert b.phase == remote.CONSENT
    b.serve("answer", {"text": "Yes."})
    for tool, args in (  # the officer's drill, which the question brings again
        ("library", {"topic": "primer 6", "section": "watches"}),
        ("journal", {"note": "The drill: a line in the journal."}),
        ("stand_by", {"until": "eight bells"}),
    ):
        told = b.serve(tool, args)
    assert BRIEF in read_whole(b, told)
    assert b.phase == remote.STATION and not w.h.agent.released
    assert w.held() == (False, False, [])
    assert "The deck went back to the captain then" in w.lines("agent.stationed")[-1]


def test_a_newer_yes_that_stands_is_no_asking_afresh(w):
    """What is held over is the captain's word to that model there, and a consent that stands does
    not undo it, the same yes or a newer one (ruled by the lead, 1 January 2027)."""
    was = w.held()
    w.g.driver.replace_world(_opened(_closed(w), "the checkpoint"))
    w.g.world = w.g.driver.world
    newer = consent.Record(MODEL, "t", "2027-06-01", consent.YES, answer="Yes.", drill="passed")
    newer.write(w.tmp / "consent")
    assert consent.check(MODEL, w.tmp / "consent").date == "2027-06-01"
    _launch, b, brief = w.session()
    assert BRIEF in brief and b.phase == remote.STATION
    assert w.held() == was


def test_the_deck_is_taken_back_from_the_officer_it_is_held_over_for(w):
    """In a ship of two officers, `I have the deck` is to the one who would have it again."""
    world = w.g.world
    world.submit("I have the deck")
    second = Harness(world, make_station(world, "second officer", None), Fake([Reply()], loop=True))
    second.save_fn, second.model_name = lambda *_: None, OTHER_MODEL
    second.start()
    second.give_deck()
    second.door_act("stand_down", "its session ended", "the MCP bridge", note=GAME_CLOSED)
    assert second.agent.deck_held_over
    assert world.submit("I have the deck").kind != "order.rejected"
    assert not second.agent.deck_held_over
    assert "Nobody is at the second officer's station" in w.lines("agent.deck")[-1]


def test_any_other_standing_down_ends_it_as_it_did(w):
    """A stand-down of the captain's, or the model's own, is a choice: nothing is held over."""
    w.g.world.submit(f"stand down the {OFFICER}")
    w.g.world.run(2)
    assert w.h.agent.released and w.h.agent.held_over is None
    assert "stood down by the captain" in w.lines("agent.stopped")[0]
    assert w.held(_again(w.g.world)) == (False, False, [])


def test_an_act_of_an_older_game_is_replayed_as_it_was_played(w):
    """An act with no word of how, and a seating with none of what is gone: the lines of before."""
    w.h.door_act("stand_down", "its session ended", "the MCP bridge")
    w.h.model = Fake([lambda last, turns: Reply()], loop=True)
    w.h.door_act("reseat", MODEL, "mcp")
    stopped, again = w.lines("agent.stopped")[0], w.lines("agent.stationed")[-1]
    assert stopped.startswith(f"The {OFFICER} stood down by the MCP bridge: its session ended.")
    assert "it had stood down by the MCP bridge: its session ended." in again
    assert "The deck went back" not in again and "What the captain's word allowed" in again
    assert LINE_LOST not in json.dumps(w.h.transcript[-2:])
