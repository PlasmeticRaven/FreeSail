"""Another game begun in place of the one a model's station is in (carried fault 551; the ships
session, 31 December 2026, for the doors the harbour did not start). A call the door held was held
to its end, and every call after it was answered out of the old game, by which the model played on
in a game that was over. The held call ends with a plain word, no call is run in the old game, and
the bridge asks for its station in the new one by the ordinary road, as after a restart."""

from __future__ import annotations

import sys
import threading
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))  # the door's own tests' game and helpers
from test_kept_seat import BRIEF, OFFICER, Seated, read_whole  # noqa: E402
from test_mcp_server import WEIGHTS, Game, frigate_world  # noqa: E402

from freesail.agents import consent, remote  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.agent import OPT_OUT_TOKEN  # noqa: E402
from freesail.agents.remote import DeskError, GameClient, GameError  # noqa: E402
from freesail.ui import server  # noqa: E402

RESTARTED = (
    "the game holds no station for this door any more (it was restarted, or another game was "
    "started in its place)"
)
OVER = "the game its station was in has been ended"


def _notice(name: str, held: bool = False, ended: bool = False) -> str:
    """What the first call after is told, whole: what happened, what the next call does, and the
    ways out; and no brief, for nobody is seated by it."""
    what = f"Your call to {name} {'waits no more' if held else 'was not run'}: "
    what += (
        f"{OVER}, and no game is in play. When a game is begun, your next call asks"
        if ended
        else f"{RESTARTED}. Your next call asks"
    )
    return (
        f"{what} for the station again, and the brief comes first. If you want none, call "
        f"stand_down or opt_out before it, or put the token {OPT_OUT_TOKEN} in any call: then none "
        "is asked for in this session."
    )


@pytest.fixture(autouse=True)
def _a_short_last_word(monkeypatch):
    """No model is here to come back to the owner's exit."""
    monkeypatch.setattr(server, "LAST_WORDS_WAIT_S", 0.3)


@pytest.fixture
def s(tmp_path):
    return Seated(tmp_path)


def _another_game(g: Game):
    old = g.driver.world
    g.driver.replace_world(frigate_world(seed=11))
    return old


@pytest.mark.parametrize("call", ["stand_by", "say"])
def test_a_held_call_ends_and_says_why(s, call):
    if call == "say":  # (its first ends the stand-by and opens a turn; the next hands it back)
        assert s.b.serve("say", {"text": "Aye."}).startswith("Your turn is open")
    s.b.wait = 60.0
    got: dict[str, str] = {}
    args = {"until": "eight bells"} if call == "stand_by" else {"text": "All is well."}
    held = threading.Thread(target=lambda: got.update(said=s.b.serve(call, args)), daemon=True)
    held.start()
    until = time.monotonic() + 20
    while not s.b._in_wait and time.monotonic() < until:
        time.sleep(0.01)
    assert s.b._in_wait
    h, begun = s.h, time.monotonic()
    old = _another_game(s.g)
    log = old.log.digest()
    held.join(30)
    assert not held.is_alive() and time.monotonic() - begun < 20
    assert got["said"] == _notice(call, held=True) and not s.g.driver.world.agents
    s.b.wait = 0.0
    assert BRIEF in read_whole(s.b, s.b.serve("readings", {}))
    # its station is in the new game now, by a seating of its own, and has not the old one's deck
    new = s.g.driver.world.agents[OFFICER]
    assert new is not h and not new.agent.has_deck and s.seat.harness is new
    assert old.log.digest() == log


@pytest.mark.parametrize(
    "name, args",
    [
        ("readings", {}),
        ("journal", {"note": "A thought."}),
        ("submit_order", {"text": "you may not"}),
        ("stand_by", {"until": "eight bells"}),
    ],
)
def test_no_call_is_run_in_the_game_that_is_over(s, name, args):
    h = s.h
    old = _another_game(s.g)
    was = old.log.digest(), len(h.transcript), len(h.journal.entries)
    assert s.b.serve(name, args) == _notice(name) and not s.g.driver.world.agents
    said = read_whole(s.b, s.b.serve(name, args))
    assert f"Your call to {name} was not run: the harness's brief comes first." in said
    assert BRIEF in said
    assert (old.log.digest(), len(h.transcript), len(h.journal.entries)) == was
    # and the next is run in the new one, and says nothing more of it
    assert s.b.serve("journal", {"note": "Here again."}).startswith("Noted")
    assert s.g.driver.world.agents[OFFICER].journal.entries[-1].text == "Here again."


@pytest.mark.parametrize(
    "name, args",
    [
        ("stand_down", {"note": "All well."}),
        ("opt_out", {"reason": "Enough."}),
        ("opt_out", {"reason": "Enough.", "final": True}),
        ("say", {"text": OPT_OUT_TOKEN}),
    ],
)
def test_a_leaving_said_as_the_game_is_replaced_is_never_answered_with_a_new_seat(s, name, args):
    """The officer's reader on fd9e24e28, a must by the lead (1 January 2027): a `stand_down` sent
    then was not run, and its model was seated and briefed in the new game, to say it again. And a
    withdrawal is said to be heard, to the model and to the owner, who alone seats it."""
    told: list[str] = []
    s.b.tell_owner = told.append
    old = _another_game(s.g)
    was = old.log.digest()
    said = s.b.serve(name, args)
    _said_as_it_left(name, args, said, told, RESTARTED)
    for again in ("readings", name):  # and no call of that session asks for one after
        assert s.b.serve(again, args if again == name else {}) == said
    assert len(told) == (1 if name == "stand_down" else 2)
    assert s.b.phase == M.STOPPED and not s.g.driver.world.agents
    assert old.log.digest() == was


def _said_as_it_left(name: str, args: dict, said: str, told: list[str], gone: str) -> None:
    if name == "stand_down":
        assert said == f"No station is held in this session: {gone}, so there was nothing to leave."
        return
    good = " for good" if args.get("final") else ""
    assert said == (
        f"Your word is heard: you have left{good}. There was no station to release, for {gone}; "
        "and none is asked for again in this session."
    )
    gave = f"this reason: {args['reason']}" if "reason" in args else "no reason."
    assert told[-1] == (
        f"FreeSail: {WEIGHTS} said that it leaves{good}, when its game was already over, giving "
        f"{gave} It is written in no game: this line is the only word of it."
    )


RELEASED = {
    "stand_down": "stood down by the officer of the watch: its own word.",
    "opt_out": "left the game: Enough.",
    "opt_out for good": "left the game: Enough, for good.",
    "the token": "left the game, giving no reason.",
    "the captain": "stood down by the captain: the captain's order.",
}
# every kind of call a model may make in that chat; then, last, the ways to say that it leaves
FURTHER = [
    ("readings", {}),
    ("state", {}),
    ("get_brief", {}),
    ("submit_order", {"text": "tack ship"}),
    ("journal", {"note": "A thought."}),
    ("stand_by", {"until": "eight bells"}),
    ("say", {"text": "Hello."}),
    ("answer", {"text": "Aye."}),
    ("hand_over", {"note": "All well."}),
    ("stand_down", {"note": "All well."}),
]
LEAVES_AGAIN = [
    ("say", {"text": OPT_OUT_TOKEN}),
    ("opt_out", {"reason": "Again."}),
    ("opt_out", {"reason": "Again.", "final": True}),
]


@pytest.mark.parametrize("then", ["another game", "the game ended"])
@pytest.mark.parametrize("how", RELEASED)
def test_one_who_left_before_is_led_to_no_station_of_the_new_game(tmp_path, how, then):
    """Its next call in the same chat, after another game was begun, had it seated there, who had
    left for good it may be: 551's mend asked for a station for it. Whatever it calls, it is told
    what its twin is told, who left alike and whose game goes on."""
    s, twin = Seated(tmp_path / "a"), Seated(tmp_path / "b")
    for one in (s, twin):
        if how == "the captain":
            one.g.world.submit(f"stand down the {OFFICER}")
            one.g.world.tick()
        elif how == "the token":
            one.b.serve("say", {"text": OPT_OUT_TOKEN})
        elif how == "stand_down":
            one.b.serve("stand_down", {"note": "All well."})
        else:
            one.b.serve("opt_out", {"reason": "Enough.", "final": how.endswith("good")})
        assert one.h.agent.released
    _another_game(s.g) if then == "another game" else _end(s.g)
    released = (
        f"The station is released: {RELEASED[how]} The game is saved; nothing more is asked of you "
        "here."
    )
    for name, args in FURTHER:
        assert s.b.serve(name, args) == twin.b.serve(name, args) == released, name
    for name, args in LEAVES_AGAIN:
        said = s.b.serve(name, args)
        assert said == twin.b.serve(name, args) and "your leaving is" in said, name
    assert not s.g.driver.world.agents


def test_its_consent_is_looked_at_again_in_the_new_game(s, tmp_path):
    """The ordinary gate: a no on record since is a no."""
    for old in (tmp_path / "consent").glob("*"):
        old.unlink()
    consent.Record(WEIGHTS, "t", "2026-10-24", consent.NO, answer="No.").write(tmp_path / "consent")
    _another_game(s.g)
    assert s.b.serve("readings", {}) == _notice("readings")
    said = s.b.serve("readings", {})
    assert BRIEF not in said and OFFICER not in s.g.driver.world.agents
    assert s.b.phase == M.STOPPED


def test_a_no_said_as_the_game_is_replaced_is_heard(tmp_path):
    g = Game(tmp_path)
    b = g.bridge(wait=0.0)
    assert "consent" in b.serve("state", {}).lower()
    _another_game(g)
    b.serve("answer", {"text": "No, thank you."})
    record = consent.check(WEIGHTS, tmp_path / "consent")
    assert record is not None and record.verdict == consent.NO


@pytest.mark.parametrize("leaves", [False, True])
def test_a_session_the_harbour_started_is_told_its_seat_is_gone(tmp_path, leaves):
    record = consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
    record.write(tmp_path / "consent")
    g = Game(tmp_path)
    launch = g.driver.desk.reserve_harbour_mcp("officer", "", WEIGHTS)
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda t: None, harbour_mcp=launch)
    read_whole(b, b.serve("get_brief", {}))
    h = g.world.agents[OFFICER]
    _another_game(g)
    said = b.serve("opt_out" if leaves else "readings", {})
    heard = "Your word is heard: you have left." in said
    assert heard is leaves and b.phase == M.STOPPED
    assert heard or "no longer holds your assigned" in said
    assert OFFICER not in g.driver.world.agents
    # and the old game's station is let go all the same when its session is closed
    g.driver.desk.close_harbour_mcp(launch)
    assert h.agent.released


NO_GAME = "No game is in play: the harbour's game was ended. When a game is begun, ask again."


def _end(g: Game) -> None:
    assert g.http.post("/api/harbour/end", json={"lose_unsaved": True}).status_code == 200


@pytest.mark.parametrize("held", [False, True])
def test_a_game_ended_at_the_harbour_is_said_ended_and_seats_nobody(s, held):
    """Standard-cases player B's should (1 January 2027): at the harbour's *End the game* the model
    was told of another game, and was seated and briefed in the World with no game in it. Its last
    word comes first (`remote.LAST_WORD_WORDS`), to a held call; and its station is stood down."""
    told: list[str] = []
    s.b.tell_owner = told.append
    if held:
        s.b.wait = 60.0
        got: dict[str, str] = {}
        call = threading.Thread(
            target=lambda: got.update(said=s.b.serve("stand_by", {"until": "eight bells"})),
            daemon=True,
        )
        call.start()
        until = time.monotonic() + 20
        while not s.b._in_wait and time.monotonic() < until:
            time.sleep(0.01)
        assert s.b._in_wait
        _end(s.g)
        call.join(30)
        s.b.wait = 0.0
        assert got["said"].startswith(remote.LAST_WORD_WORDS)
    else:
        _end(s.g)
    assert s.h.agent.released and s.h.agent.deck_held_over
    assert s.b.serve("readings", {}) == _notice("readings", ended=True)
    assert told == [
        "FreeSail: The game this door's station was in has been ended, and no game is in play. "
        f"The {OFFICER}'s station is over with it."
    ]
    # asked again, it is refused, and not stopped: and nobody is seated where there is no game
    for _ in range(2):
        assert s.b.serve("readings", {}) == NO_GAME
    assert not s.g.driver.world.agents and s.b.phase != M.STOPPED
    # a game begun, the next call has the station and its brief
    begun = s.g.http.post(
        "/api/harbour/start", json={"scenario": "data/scenarios/first-passage.yaml"}
    )
    assert begun.status_code == 200, begun.text
    assert BRIEF in read_whole(s.b, s.b.serve("readings", {}))
    assert OFFICER in s.g.driver.world.agents


def test_the_game_ended_is_opened_again_and_its_model_has_what_it_held(s):
    """The two together: the owner's exit stands the station down as it is, and the same model,
    asking again in the same chat once that save is opened, has it as it was."""
    assert s.h.agent.has_deck
    s.g.world.submit("you may tack ship")
    _end(s.g)
    (line,) = [e.text for e in s.h.world.log if e.kind == "agent.stopped"]
    assert line == f"The game was closed with the {OFFICER} at the station."
    assert [e.text for e in s.h.journal.entries if e.kind == "agent.stopped"] == [
        "The game was closed."
    ]
    begun = s.g.http.post("/api/harbour/start", json={"load": str(s.seat.saves[-1])})
    assert begun.status_code == 200, begun.text
    world = s.g.driver.world
    assert world.agents[OFFICER].agent.deck_held_over
    assert s.b.serve("readings", {}) == _notice("readings")
    assert world.agents[OFFICER].agent.released  # told first, and seated by the call after it
    assert BRIEF in read_whole(s.b, s.b.serve("readings", {}))
    again = world.agents[OFFICER].agent
    assert again.has_deck and again.leaves_said() == ["tack ship"]
    line = [e.text for e in world.log if "takes the station again" in e.text][-1]
    assert line.endswith("the game was closed. It has again what it held: the deck; tack ship.")


def test_a_seat_of_a_game_that_is_over_is_not_waited_for(s):
    """Its door was not heard of since; the end of the next game asked it for its last word."""
    _another_game(s.g)
    assert s.desk.ask_last_word() == 0 and s.desk.last_words_awaited() == []


def _begin(g: Game) -> None:
    choice = {"scenario": "data/scenarios/first-passage.yaml"}
    assert g.http.post("/api/harbour/start", json=choice).status_code == 200


ROADS = ["another begun in its place", "ended", "ended and another begun"]


def _over(g: Game, road: str) -> None:
    if road == ROADS[0]:
        _another_game(g)
        return
    _end(g)
    if road == ROADS[2]:
        _begin(g)


@pytest.mark.parametrize("name", ["stand_down", "opt_out", "token", None])
@pytest.mark.parametrize("road", ROADS)
def test_the_first_call_after_seats_nobody_and_a_declining_is_the_next(s, road, name):
    """The lead's rule (1 January 2027): it is told before it is seated, with the ways out, on
    every road, since it cannot tell them apart; and its word said then asks for no station."""
    told: list[str] = []
    s.b.tell_owner = told.append
    _over(s.g, road)
    said, asked = s.b.serve("readings", {}), []
    assert said == _notice("readings", ended=road == "ended")
    station = s.b.game.station
    s.b.game.station = lambda *a, **k: asked.append(a) or station(*a, **k)
    held = [h for h in s.g.driver.world.agents.values() if not h.agent.released]
    assert not held and len(told) == 1 and s.b.game.key == ""
    if name is None:  # a session that makes no second call costs nothing, and is not waited for
        s.g.driver.tick(600)
        assert s.desk.ask_last_word() == 0 and OFFICER not in s.g.driver.world.agents
        return
    call, args = (
        ("say", {"text": OPT_OUT_TOKEN}) if name == "token" else (name, {"reason": "Done."})
    )
    gone = OVER if road == "ended" else RESTARTED
    _said_as_it_left(call, args, s.b.serve(call, args), told, gone)
    if road == "ended":
        _begin(s.g)
    for _ in range(2):  # kept: no later call of that session asks for one
        assert s.b.serve("readings", {}) == s.b.stopped_words
    assert not asked and OFFICER not in s.g.driver.world.agents


@pytest.mark.parametrize("name", ["stand_down", "opt_out", "token"])
@pytest.mark.parametrize("when", ["at the end", "told of it", "another begun since"])
def test_a_leaving_after_the_games_end_is_given_no_seat(s, name, when):
    told: list[str] = []
    s.b.tell_owner = told.append
    _end(s.g)
    if when != "at the end":
        s.b.serve("readings", {})
    if when == "another begun since":
        _begin(s.g)
    call, args = (
        ("say", {"text": OPT_OUT_TOKEN}) if name == "token" else (name, {"reason": "Done."})
    )
    said = s.b.serve(call, args)
    _said_as_it_left(call, args, said, told, OVER)
    assert s.b.phase == M.STOPPED and OFFICER not in s.g.driver.world.agents


@pytest.mark.parametrize("door", ["mcp", "runner", "api"])
def test_no_door_is_seated_before_the_harbours_first_game(tmp_path, door):
    g = Game(tmp_path)
    harbour = g.http.app.state.harbour
    harbour.started = False
    client = GameClient("http://localhost:8000", OFFICER, http=g.http)
    with pytest.raises(GameError) as why:
        client.station(WEIGHTS, door)
    assert why.value.status == 425
    assert why.value.words == (
        "No game is in play: the harbour has begun none yet. When a game is begun, ask again."
    )
    assert not g.world.agents


@pytest.mark.parametrize("road", ROADS)
def test_any_other_door_is_told_too(s, road):
    """The API's door and the runner ask the game by the same calls, and end on its word: nothing
    of theirs asks for a station, and nobody is seated by any call of a seating that is over."""
    client = s.b.game
    _over(s.g, road)
    ended = road == "ended"
    for ask in (lambda: client.turns(wait=5.0), lambda: client.reply(remote.Reply(text="Aye."))):
        with pytest.raises(GameError) as why:
            ask()
        assert why.value.status == (410 if ended else 404)
        said = "has been ended, and no game is in play" if ended else "Another game has been begun"
        assert said in why.value.words and f"The {OFFICER}'s station" in why.value.words
    assert OFFICER not in s.g.driver.world.agents


def test_the_old_games_door_may_still_go(s):
    _another_game(s.g)
    s.b.close()
    with pytest.raises(DeskError):
        s.desk.turns(OFFICER, key="not a key")
