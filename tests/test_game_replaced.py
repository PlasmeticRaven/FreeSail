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
from freesail.agents import harness as harness_mod  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.agent import OPT_OUT_TOKEN  # noqa: E402
from freesail.agents.fake import Fake  # noqa: E402
from freesail.agents.model import Reply, ToolCall  # noqa: E402
from freesail.agents.remote import DeskError, GameClient, GameError  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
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
    begun = "A game has been begun: Open water: Amazon. The harness's brief comes first."
    assert f"Your call to {name} was not run. {begun}" in said
    assert BRIEF in said
    assert (old.log.digest(), len(h.transcript), len(h.journal.entries)) == was
    # and the next is run in the new one, and says nothing more of it
    assert s.b.serve("journal", {"note": "Here again."}).startswith("Noted")
    assert s.g.driver.world.agents[OFFICER].journal.entries[-1].text == "Here again."


def _said_as_it_left(name: str, args: dict, said: str, told: list[str], gone: str) -> None:
    """Where no game has the seat any more (it was started again)."""
    if name == "stand_down":
        assert said == f"No station is held in this session: {gone}, so there was nothing to leave."
        return
    good = " for good" if args.get("final") else ""
    assert said == (
        f"You have left{good}: none is asked for again in this session. It is written in no game's "
        f"record, for {gone}; the owner is told of it here."
    )
    gave = f"this reason: {args['reason']}" if "reason" in args else "no reason."
    assert told[-1] == (
        f"FreeSail: {WEIGHTS} said that it leaves{good}, when its game was already over, giving "
        f"{gave} It is written in no game: this line is the only word of it."
    )


AGAIN = " None is asked for again in this session."  # where the bridge has ended with it


def _heard(how: str, road: str) -> str:
    """What a word to leave is told where the game it was said in is over, and is there to hear
    it: that game's own words."""
    if not road.startswith("ended") or how == "stand_down":
        return (
            f"The station is released: {RELEASED[how]} The game is saved; nothing more is asked of "
            "you here."
        )
    then = (
        ", for good: you are not seated again in this game."
        if how == "opt_out for good"
        else ": the consent question is put again before you are seated in this game."
    )
    return (
        f"The station was already released; your leaving is now kept as your own withdrawal{then}"
    )


WAYS = {
    "stand_down": ("stand_down", {"note": "All well."}),
    "opt_out": ("opt_out", {"reason": "Enough."}),
    "opt_out for good": ("opt_out", {"reason": "Enough.", "final": True}),
    "the token": ("say", {"text": OPT_OUT_TOKEN}),
}


@pytest.mark.parametrize("how", WAYS)
def test_a_leaving_after_the_game_was_started_again_is_heard(s, tmp_path, how):
    told: list[str] = []
    s.b.tell_owner = told.append
    s.b.game.http = Game(tmp_path / "again").http  # another process, which holds no such seat
    name, args = WAYS[how]
    _said_as_it_left(name, args, s.b.serve(name, args), told, RESTARTED)
    assert s.b.phase == M.STOPPED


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
    heard = said.startswith("The station is released: left the game, giving no reason.")
    assert heard is leaves is h.agent.released and (heard or b.phase == M.STOPPED)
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
    # a game begun, the next call is told of it and by its name, and has the station and its brief
    _begin(s.g)
    page = s.g.http.get("/api/harbour/state").json()["game"]
    said = read_whole(s.b, s.b.serve("readings", {}))
    assert f"was not run. A game has been begun: {page['title']}: {page['ship']}. The harn" in said
    assert BRIEF in said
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


@pytest.mark.parametrize("road", ROADS)
def test_the_first_call_after_seats_nobody(s, road):
    """The lead's rule (1 January 2027): it is told before it is seated, with the ways out, on
    every road, since it cannot tell them apart. A session that makes no second call costs
    nothing: it is never seated, and is not waited for at the next exit."""
    told: list[str] = []
    s.b.tell_owner = told.append
    _over(s.g, road)
    assert s.b.serve("readings", {}) == _notice("readings", ended=road == "ended")
    assert len(told) == 1 and s.b.game.key == ""
    s.g.driver.tick(600)
    held = [h for h in s.g.driver.world.agents.values() if not h.agent.released]
    assert not held and s.desk.ask_last_word() == 0


def _opened_after(g: Game, seat, how: str, roads: bool = True) -> None:
    """The save that the leaving wrote, opened: the same model is seated by its yes, asked again,
    or refused, as after any such leaving."""
    choice = {"load": str(seat.saves[-1]), "lose_unsaved": True}
    assert g.http.post("/api/harbour/start", json=choice).status_code == 200
    client = GameClient("http://localhost:8000", OFFICER, http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)
    b.serve("state", {})
    gate = {"stand_down": remote.STATION, "opt_out for good": M.STOPPED}
    assert b.phase == gate.get(how, remote.CONSENT)
    officer = g.driver.world.agents[OFFICER].agent  # and nobody with what was held before
    assert officer.held_over is None and not officer.has_deck and not officer.general
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS) if roads else ():  # the same by every road
        data = replay.load_file(seat.saves[-1])
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.agents[OFFICER].agent.held_over is None
        assert copy.log.digest() == seat.harness.world.log.digest(), road


class AtTheHarbour(Seated):
    """The same officer in a session the harbour started, whose bridge has its launch."""

    def __init__(self, tmp_path: Path):
        self.at = "officer"
        yes = consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
        yes.write(tmp_path / "consent")
        self.g = Game(tmp_path)
        self.b, brief = self.program()
        assert BRIEF in read_whole(self.b, brief)
        self.g.world.submit("you have the deck")
        self.b.serve("stand_by", {"until": "eight bells"})
        assert self.h.agent.has_deck

    def program(self, wait: float = 0.0) -> tuple[M.Bridge, str]:
        self.launch = self.g.driver.desk.reserve_harbour_mcp("officer", "", WEIGHTS)
        client = GameClient("http://localhost:8000", "officer", http=self.g.http)
        b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda t: None, harbour_mcp=self.launch)
        return b, b.serve("state", {})


@pytest.mark.parametrize("how", WAYS)
@pytest.mark.parametrize("when", ["in its open turn", "the next call", "after it was told"])
@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize("door", ["the chat's", "the harbour's"])
def test_a_word_to_leave_is_written_in_the_game_it_was_said_of(tmp_path, door, road, when, how):
    """The door's reader's must (1 January 2027), at the bridge: in that game's log and save,
    whatever game is in play, so that the save opened again refuses one that left for good and
    asks one that left plainly; and no station is asked for, then or by any later call."""
    kind = Seated if door == "the chat's" else AtTheHarbour
    s, twin = kind(tmp_path / "a"), kind(tmp_path / "b")
    seat, log = s.seat, s.h.world.log
    for one in (s, twin) if when == "in its open turn" else ():
        one.g.world.submit("tell the officer: look to windward")
        one.g.driver.tick(1)
        assert one.h.open_sample is not None
    if door == "the harbour's" and road.startswith("ended"):
        s.desk.harbour_mcp_stops(s.launch, closing=True)  # as the harbour stops it with the game
        s.desk.close_harbour_mcp(s.launch)
        assert seat.harness.agent.deck_held_over
    _over(s.g, road)
    if when == "after it was told":
        told = s.b.serve("readings", {})
        notice = _notice("readings", ended=road == "ended")
        assert told == (notice if door == "the chat's" else M.STOPPED_SEAT_WORDS)
    asked, station = [], s.b.game.station
    s.b.game.station = lambda *a, **k: asked.append(a) or station(*a, **k)
    name, args = WAYS[how]
    said = s.b.serve(name, args)
    if not road.startswith("ended"):  # word for word what its twin has, whose game goes on
        assert said.startswith(f"The station is released: {RELEASED[how]}")
        while not twin.h.agent.released:
            twin.b.serve(name, args)  # (a turn it has not read comes before a stand-down)
        assert [e.text for e in log] == [e.text for e in twin.g.world.log]
    else:
        assert said.removesuffix(AGAIN) == _heard(how, road)
        by = "stood down by its own word: nothing is" if how == "stand_down" else "left the game by"
        assert f"has {by}" in log[-1].text
    assert seat.harness.agent.held_over is None
    for _ in range(2):
        s.b.serve("readings", {})
    assert not asked and OFFICER not in s.g.driver.world.agents
    _opened_after(s.g, seat, how)


def _started_again(s, tmp_path: Path, path: Path | str, road: str) -> Game:
    """The game's program started again from a save, with the chat's old bridge still there."""
    g = Game(tmp_path)
    if road == "the checkpoint":
        world, report = replay.load_report(path, ship_factory)
        assert report.how == "checkpoint", report.words
    else:
        world = replay.replay(replay.load_file(path), ship_factory, road=getattr(replay, road))
    g.driver.replace_world(world)
    s.b.game.http = g.http
    return g


@pytest.mark.parametrize("how", WAYS)
@pytest.mark.parametrize("first", [True, False], ids=["the next call", "after it was told"])
@pytest.mark.parametrize("saved", ["at the closing", "with it seated"])
@pytest.mark.parametrize("road", ["the checkpoint", "BY_TRANSCRIPT", "BY_ACTS"])
def test_a_leaving_after_the_program_was_started_again_is_written(
    tmp_path, road, saved, first, how
):
    """Carried fault 593: the game closed, its program started again from that save, and a chat
    still there that says that it leaves: nobody is given what it held, for it or after it."""
    s = Seated(tmp_path)
    if saved == "at the closing":
        _end(s.g)
        path = s.seat.saves[-1]
    else:
        path = tmp_path / "mine.json"
        replay.save_to_file(s.g.world, path)
    key = s.b.game.key
    assert all(key.encode() not in p.read_bytes() for p in tmp_path.rglob("*") if p.is_file())
    g = _started_again(s, tmp_path, path, road)
    officer = g.driver.world.agents[OFFICER]
    assert officer.agent.has_deck or officer.agent.deck_held_over
    if not first:
        assert s.b.serve("readings", {}) == _notice("readings")
    name, args = WAYS[how]
    said = s.b.serve(name, args).removesuffix(AGAIN)
    assert said == _heard(how, "ended" if saved == "at the closing" else "")
    s.b.serve("readings", {})
    assert officer.agent.released and officer.agent.seatings == 1
    assert officer.agent.held_over is None
    seat = remote.Seat(OFFICER, WEIGHTS, "mcp", harness=officer)
    seat.saves = [officer.last_save]
    _opened_after(g, seat, how)


def test_a_mark_that_is_not_its_own_writes_nothing(tmp_path):
    """Another seating's door, and a save from before there was a mark: nothing is written and
    nothing given, and the chat is told as it is where no game has its seat."""
    s, other = Seated(tmp_path / "a"), Seated(tmp_path / "b")
    path = tmp_path / "other.json"
    replay.save_to_file(other.g.world, path)
    bare = replay.load_file(path)
    assert bare["agents"][0].pop("door_seal")
    for of, save in ((s, replay.load_file(path)), (other, bare)):
        g = Game(tmp_path / "again")
        g.driver.replace_world(replay.replay(save, ship_factory))
        officer, log = g.driver.world.agents[OFFICER], g.driver.world.log
        of.b.game.http, told = g.http, []
        of.b.tell_owner = told.append
        before = log.digest(), officer.agent.released, officer.agent.has_deck
        name, args = WAYS["opt_out for good"]
        _said_as_it_left(name, args, of.b.serve(name, args), told, RESTARTED)
        assert (log.digest(), officer.agent.released, officer.agent.has_deck) == before
        assert of.b.phase == M.STOPPED


@pytest.mark.parametrize("how", WAYS)
@pytest.mark.parametrize("first", [True, False], ids=["the next call", "after it was told"])
def test_a_leaving_after_the_same_game_is_opened_again_is_written_in_it(s, first, how):
    """Ended at the harbour and its save opened there again: the game in play is the one that the
    leaving is said of, and has it, as has the World that was put away, whose save is opened yet
    again after; and so is a save made between, before it was said, in the same program."""
    seat = s.seat
    _end(s.g)
    choice = {"load": str(seat.saves[-1])}
    assert s.g.http.post("/api/harbour/start", json=choice).status_code == 200
    world = s.g.driver.world
    assert world.agents[OFFICER].agent.deck_held_over
    between = Path(seat.saves[-1]).with_name("between.json")
    s.g.driver.tick(30)
    replay.save_to_file(world, between)
    if not first:
        assert s.b.serve("readings", {}) == _notice("readings")
    name, args = WAYS[how]
    assert s.b.serve(name, args).removesuffix(AGAIN) == _heard(how, "ended")
    assert world.agents[OFFICER].agent.held_over is None
    b = s.program()[0]  # in the game as it is, with no save opened
    gate = {"stand_down": remote.STATION, "opt_out for good": M.STOPPED}
    assert b.phase == gate.get(how, remote.CONSENT) and not world.agents[OFFICER].agent.has_deck
    seat.saves.append(str(between))
    _opened_after(s.g, seat, how, roads=False)
    seat.saves.pop()
    _opened_after(s.g, seat, how)


@pytest.mark.parametrize("after", [None, "the token", "stand_down"])
@pytest.mark.parametrize("how", WAYS)
def test_a_save_from_before_a_leaving_opened_after_it_in_one_program(s, tmp_path, how, after):
    """The save cannot have what was said since; the desk that heard it does, for as long as it
    runs, and the strongest of what was said. A stand-down is of its moment: in a game opened
    before it, its model is at the station still."""
    path = tmp_path / "saves" / "before.json"
    path.parent.mkdir(exist_ok=True)
    replay.save_to_file(s.g.world, path)
    s.g.driver.tick(1800)
    for way in (how, after) if after else (how,):
        s.b.serve(*WAYS[way])
    choice = {"load": str(path), "lose_unsaved": True}
    assert s.g.http.post("/api/harbour/start", json=choice).status_code == 200
    b = s.program()[0]
    officer = s.g.driver.world.agents[OFFICER].agent
    if how == "opt_out for good":
        assert b.phase == M.STOPPED and officer.released
        # the refusal says when it was said, which is no time that this save has come to
        said = (
            "Enough. (said at Morning watch, 1 bell (04:30), 1 June 1805, after this save was "
            "made, and written here as it was opened)."
        )
        assert f"left this game for good at Morning watch, 8 bells (04:00), at the {OFFICER}'s" in (
            b.stopped_words
        )
        world = s.g.driver.world
        assert said in b.stopped_words and said[:-1] in world.log[-1].text
        for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
            data = replay.load_file(world.agents[OFFICER].last_save)
            copy = replay.replay(data, ship_factory, road=road)
            assert copy.log.digest() == world.log.digest(), road
    elif how == "stand_down" and after != "the token":
        assert b.phase == remote.STATION and officer.has_deck
    else:
        assert b.phase == remote.CONSENT and officer.released
    assert officer.held_over is None


@pytest.mark.parametrize("then", ["it stays", "it goes", "the captain"])
def test_a_word_to_leave_that_was_not_taken_is_not_remembered(s, then):
    """The door's reader (1 January 2027): a `stand_down` sent back for its note, whose model stayed
    at its station with the deck, was written in the opened save as a stand-down it never made."""
    s.g.world.submit("tell the officer: look to windward")
    s.g.driver.tick(1)
    said = s.b.serve("stand_down", {})
    if said.startswith("Your turn is open"):  # (which it had not read, and comes first)
        said = s.b.serve("stand_down", {})
    assert "handover note" in said and not s.h.agent.released and s.h.agent.has_deck
    if then == "it goes":
        s.b.serve("stand_down", {"note": "All well."})
        assert s.h.agent.released
    elif then == "the captain":
        s.g.world.submit(f"stand down the {OFFICER}")
        s.g.world.tick()
        s.b.serve("stand_down", {})
    s.b.serve("stand_by", {"until": "eight bells"})
    first = s.seat
    if then == "it stays":
        _end(s.g)
        path = first.saves[-1]
        assert not s.desk._said_to_leave
        choice = {"load": str(path), "lose_unsaved": True}
        assert s.g.http.post("/api/harbour/start", json=choice).status_code == 200
        world = s.g.driver.world
        b = s.program()[0]
        assert b.phase == remote.STATION and world.agents[OFFICER].agent.has_deck
        assert not any("stood down by its own word" in e.text for e in world.log)
    else:
        assert bool(s.desk._said_to_leave) is (then == "it goes")


def _opens_to(g: Game, path: Path) -> str:
    """The save opened at the harbour, and how a new program of the same model is met there."""
    choice = {"load": str(path), "lose_unsaved": True}
    assert g.http.post("/api/harbour/start", json=choice).status_code == 200
    client = GameClient("http://localhost:8000", OFFICER, http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)
    b.serve("state", {})
    officer = g.driver.world.agents[OFFICER].agent
    assert officer.has_deck is (b.phase == remote.STATION)
    return b.phase


def _again_by_its_yes(s) -> M.Bridge:
    """Left plainly, a new program of it is asked, says yes, and has the deck given it."""
    b = s.program()[0]
    assert b.phase == remote.CONSENT
    told = b.serve("answer", {"text": "Yes."})
    for tool, args in (  # the officer's drill, where the question brings it
        ("library", {"topic": "primer 6", "section": "watches"}),
        ("journal", {"note": "The drill: a line in the journal."}),
        ("stand_by", {"until": "eight bells"}),
    ):
        told = told if b.phase == remote.STATION else b.serve(tool, args)
    assert b.phase == remote.STATION and BRIEF in read_whole(b, told)
    s.g.world.submit("you have the deck")
    assert s.h.agent.has_deck
    return b


@pytest.mark.parametrize("last", ["opt_out", "the token", "opt_out for good"])
def test_each_leaving_is_heard_by_the_save_before_it(s, tmp_path, last):
    """The door's reader (1 January 2027): a save that has a model's first leaving, answered since
    with a yes, passed the second by, and seated it unasked with the deck. Left three times here,
    a save before each, each opened after the last; and one for good is heard by all of them."""
    (tmp_path / "saves").mkdir(exist_ok=True)
    b, saves = s.b, []
    for n, how in enumerate(("opt_out", "the token", last)):
        if n:
            b = _again_by_its_yes(s)
        saves.append(tmp_path / "saves" / f"before-{n}.json")
        s.g.driver.tick(60)
        replay.save_to_file(s.g.world, saves[-1])
        b.serve(*WAYS[how])
        assert s.h.agent.released
    for path in (*reversed(saves), *saves):  # (and again, where it was opened before)
        met = _opens_to(s.g, path)
        assert met == (M.STOPPED if last == "opt_out for good" else remote.CONSENT), path


@pytest.mark.parametrize("last", ["opt_out", "the token", "opt_out for good"])
def test_a_stand_down_is_of_its_own_seating_and_a_withdrawal_of_all_before_it(s, last):
    """The officer's reader (1 January 2027): ended, opened, gone on with and stood down from, and
    the first ending's save opened again: it was written there that he had stood down at that
    closing, and he had nothing again. He has; and a withdrawal at a third seating is heard by all
    the saves before it."""

    def open_it(path: str) -> tuple[str, bool, bool]:
        choice = {"load": path, "lose_unsaved": True}
        assert s.g.http.post("/api/harbour/start", json=choice).status_code == 200
        s.b = s.program()[0]
        false = "stood down by its own word: nothing is held over"
        written = any(false in e.text for e in s.g.driver.world.log)
        return s.b.phase, s.g.driver.world.agents[OFFICER].agent.has_deck, written

    s.g.world.submit("you may tack ship")
    seat = s.seat
    _end(s.g)
    first = seat.saves[-1]
    assert open_it(first) == (remote.STATION, True, False)
    s.g.driver.tick(30)
    s.b.serve("stand_down", {"note": "All well."})  # and gone on with
    assert open_it(first) == (remote.STATION, True, False)
    officer = s.g.driver.world.agents[OFFICER].agent
    assert officer.leaves_said() == ["tack ship"]
    # the second closing, and its own chat's stand-down after it: that closing's holding alone
    s.g.driver.tick(30)
    seat = s.seat
    _end(s.g)
    second = seat.saves[-1]
    between = Path(second).with_name("second.json")
    between.write_bytes(Path(second).read_bytes())
    s.b.serve("stand_down", {"note": "All well."})
    assert open_it(first) == (remote.STATION, True, False)
    assert open_it(str(between)) == (remote.STATION, False, True)
    # the third seating's withdrawal
    s.b.serve(*WAYS[last])
    met = M.STOPPED if last == "opt_out for good" else remote.CONSENT
    for path in (first, str(between), first):
        assert open_it(path)[:2] == (met, False), path


@pytest.mark.parametrize("how", ["opt_out", "the token", "opt_out for good"])
def test_a_save_made_before_its_bridge_was_started_again_hears_it_too(s, tmp_path, how):
    """One seating, and a new key in it: the save has the mark of the old one."""
    path = tmp_path / "saves" / "before.json"
    path.parent.mkdir(exist_ok=True)
    replay.save_to_file(s.g.world, path)
    b, _ = s.program()
    b.serve("take_up", {"word": s.word})
    assert b.phase == remote.STATION and s.h.agent.seatings == 1
    b.serve(*WAYS[how])
    assert s.h.agent.released
    met = _opens_to(s.g, path)
    assert met == (M.STOPPED if how == "opt_out for good" else remote.CONSENT)


@pytest.mark.parametrize("who", ["the officer", "the captain"])
def test_a_leaving_is_not_laid_to_the_same_model_at_another_station(s, tmp_path, who):
    """One model may have two stations: the officer's leaving is no word of the captain's."""
    client = GameClient("http://localhost:8000", "captain", http=s.g.http)
    captain = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)
    captain.serve("state", {})
    assert captain.phase == remote.STATION
    path = tmp_path / "saves" / "before.json"
    path.parent.mkdir(exist_ok=True)
    replay.save_to_file(s.g.world, path)
    (s.b if who == "the officer" else captain).serve(*WAYS["opt_out"])
    choice = {"load": str(path), "lose_unsaved": True}
    assert s.g.http.post("/api/harbour/start", json=choice).status_code == 200
    for at in ("officer", "captain"):  # each is asked for, and the stations as they are after
        GameClient("http://localhost:8000", at, http=s.g.http).station(WEIGHTS, "mcp")
    gone = {n for n, h in s.g.driver.world.agents.items() if h.agent.released}
    assert gone == {OFFICER if who == "the officer" else "captain"}


def _asked_for(g: Game, at: str, yes: bool = True) -> M.Bridge:
    """A station asked for by a new program of the model, which says yes where it is asked."""
    client = GameClient("http://localhost:8000", at, http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)
    b.serve("state", {})
    for tool, args in (
        ("answer", {"text": "Yes." if yes else "No."}),
        ("library", {"topic": "primer 6", "section": "watches"}),
        ("journal", {"note": "The drill: a line in the journal."}),
        ("stand_by", {"until": "eight bells"}),
    ):
        if b.phase == remote.CONSENT:
            b.serve(tool, args)
    return b


def _met(g: Game, at: str) -> str:
    """How a new program of the model is met at a station, and no answer given."""
    client = GameClient("http://localhost:8000", at, http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)
    b.serve("state", {})
    return b.phase


def _written(h) -> list[str]:
    return [e["door"] for e in h.transcript if e.get("door") in ("leave", "left_after")]


AGAIN_KEPT = "now kept as your own withdrawal: the consent question is put again before"
KEPT = "already kept as your own withdrawal."


@pytest.mark.parametrize("how", ["opt_out", "the token"])
def test_a_leaving_that_is_kept_already_is_not_written_again(s, how):
    """The door's reader (1 January 2027): a leaving answered with a yes at another station was
    written at each asking after it, as an act that did nothing; and so was one said again with
    the question waiting. One for good, said after the plain one, is a new leaving."""
    s.b.serve(*WAYS[how])
    first = _written(s.h)
    assert KEPT in s.b.serve(*WAYS[how]) and _written(s.h) == first
    assert _asked_for(s.g, "captain").phase == remote.STATION
    assert [x.asked for x in s.h.agent.leavings] == [consent.YES]
    for _ in range(2):
        GameClient("http://localhost:8000", "captain", http=s.g.http).station(WEIGHTS, "mcp")
    assert _written(s.h) == first and len(s.h.agent.leavings) == 1
    assert "for good" in s.b.serve(*WAYS["opt_out for good"])
    assert _written(s.h) == [*first, "left_after"] and s.h.agent.leavings[-1].final
    assert "withdrawal, for good." in s.b.serve(*WAYS["opt_out for good"])
    with pytest.raises(GameError, match="for good"):
        GameClient("http://localhost:8000", "captain", http=s.g.http).station(WEIGHTS, "mcp")
    assert _written(s.h) == [*first, "left_after"]


@pytest.mark.parametrize("how", ["opt_out", "the token"])
@pytest.mark.parametrize("clock", ["the same tick", "a minute on"])
@pytest.mark.parametrize("then", ["stands down", "leaves too", "is there still"])
def test_a_leaving_said_after_a_yes_is_a_new_one(s, tmp_path, then, clock, how):
    """Carried fault 627: left plainly, seated at another station by its yes, and its first chat
    says again that it leaves. It was told that its leaving was kept already, nothing was written,
    and the yes before that word seated it at both stations. It is asked, once, and its save says
    so by every road."""
    s.b.serve(*WAYS[how])
    captain = _asked_for(s.g, "captain")
    assert captain.phase == remote.STATION
    if clock == "a minute on":
        s.g.driver.tick(60)
    if then == "stands down":
        captain.serve("stand_down", {"note": "All well."})
    elif then == "leaves too":  # and is asked of that one, and says yes, and stands down
        captain.serve(*WAYS["opt_out"])
        _asked_for(s.g, "captain").serve("stand_down", {"note": "All well."})
    if clock == "a minute on":
        s.g.driver.tick(60)
    first = _written(s.h)
    assert AGAIN_KEPT in s.b.serve(*WAYS[how])
    assert KEPT in s.b.serve(*WAYS[how])
    assert _written(s.h) == [*first, "left_after"]
    assert [x.asked for x in s.h.agent.leavings] == [consent.YES, ""]
    path = tmp_path / "after.json"
    replay.save_to_file(s.g.world, path)
    for road in ("the checkpoint", "BY_TRANSCRIPT", "BY_ACTS"):
        if road == "the checkpoint":
            w, report = replay.load_report(path, ship_factory)
            assert report.how == "checkpoint", report.words
        else:
            w = replay.replay(replay.load_file(path), ship_factory, road=getattr(replay, road))
        assert w.agents[OFFICER].agent.leavings == s.h.agent.leavings, road
        assert all(harness_mod.seating(w, at, WEIGHTS).ask_again for at in ("captain", OFFICER))
        assert w.log.digest() == s.g.world.log.digest(), road
    at = OFFICER if then == "is there still" else "captain"
    assert _met(s.g, at) == remote.CONSENT
    assert _asked_for(s.g, at).phase == remote.STATION
    for _ in range(2):  # answered: not put again, and not written again
        GameClient("http://localhost:8000", at, http=s.g.http).station(WEIGHTS, "mcp")
    assert harness_mod.seating(s.g.world, "captain", WEIGHTS).ask_again is False
    assert len(s.h.agent.leavings) == 2


def test_a_leaving_said_again_after_a_no_puts_no_question(s):
    """A no is held to: the same word once more changes nothing, and nobody is asked for it."""
    s.b.serve(*WAYS["opt_out"])
    assert _asked_for(s.g, "captain", yes=False).phase != remote.STATION
    first = _written(s.h)
    assert KEPT in s.b.serve(*WAYS["opt_out"])
    assert _written(s.h) == first and [x.asked for x in s.h.agent.leavings] == [consent.NO]
    assert not harness_mod.seating(s.g.world, "captain", WEIGHTS).ask_again


DRILL = (
    ("library", {"topic": "primer 6", "section": "watches"}),
    ("journal", {"note": "The drill: a line in the journal."}),
    ("stand_by", {"until": "eight bells"}),
)


@pytest.mark.parametrize("answer", ["Yes.", "No."])
@pytest.mark.parametrize("when", ["at one tick", "a minute apart", "with the question open"])
@pytest.mark.parametrize("first", ["the officer's", "the captain's"])
def test_one_answer_is_for_every_leaving_said_before_it(s, tmp_path, first, when, answer):
    """The door's reader (carried faults 627 and 634): a model of two stations left both, and was
    asked once. Its yes met an error, its no was not held to: the answer was written beside one."""
    captain = _asked_for(s.g, "captain")
    assert captain.phase == remote.STATION
    chats = [s.b, captain] if first == "the officer's" else [captain, s.b]
    at = (OFFICER, "captain") if first == "the officer's" else ("captain", OFFICER)
    chats[0].serve(*WAYS["opt_out"])
    if when == "at one tick":
        chats[1].serve(*WAYS["opt_out"])
    elif when == "a minute apart":
        s.g.driver.tick(60)
        chats[1].serve(*WAYS["opt_out"])
    client = GameClient("http://localhost:8000", at[0], http=s.g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)
    b.serve("state", {})
    assert b.phase == remote.CONSENT
    if when == "with the question open":
        s.g.driver.tick(60)
        chats[1].serve(*WAYS["opt_out"])
    b.serve("answer", {"text": answer})
    for call in DRILL:
        if b.phase == remote.CONSENT:
            b.serve(*call)
    assert (b.phase == remote.STATION) is (answer == "Yes.")
    for name in (at[1], at[0], at[1]):  # not asked again, at either
        assert not harness_mod.seating(s.g.world, name, WEIGHTS).ask_again
        if answer == "No.":
            assert _met(s.g, name) not in (remote.CONSENT, remote.STATION)
    if answer == "Yes.":
        assert _met(s.g, at[1]) == remote.STATION
    path = tmp_path / "answered.json"
    replay.save_to_file(s.g.world, path)
    for road in ("BY_TRANSCRIPT", "BY_ACTS"):
        w = replay.replay(replay.load_file(path), ship_factory, road=getattr(replay, road))
        assert w.log.digest() == s.g.world.log.digest(), road
        for name in at:
            assert w.agents[name].agent.leavings == s.g.world.agents[name].agent.leavings, road


@pytest.mark.parametrize("where", ["the station it left", "another that it holds"])
def test_a_leaving_said_while_the_drill_goes_on_is_after_the_yes(s, where):
    """The yes is said and the drill is not over, and another chat of the model's says that it
    leaves: that word is after the yes, which seats nobody, and the model is told so and asked."""
    captain = _asked_for(s.g, "captain")
    other = s.b if where == "the station it left" else captain
    s.b.serve(*WAYS["opt_out"])
    client = GameClient("http://localhost:8000", OFFICER, http=s.g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None, ask_again=True)
    b.serve("state", {})
    b.serve("answer", {"text": "Yes."})
    assert b.phase == remote.CONSENT  # the drill
    said = other.serve(*WAYS["opt_out"])
    if where == "the station it left":
        assert AGAIN_KEPT in said and KEPT in other.serve(*WAYS["opt_out"])
    for call in DRILL:
        told = b.serve(*call)
    assert b.phase == M.STOPPED and s.h.agent.released
    assert "left this game by its own word, and the consent question is put again" in told
    assert _met(s.g, OFFICER) == remote.CONSENT
    assert _asked_for(s.g, OFFICER).phase == remote.STATION
    assert not harness_mod.seating(s.g.world, OFFICER, WEIGHTS).ask_again


def test_a_leaving_after_a_yes_that_the_owner_asked_for_is_a_new_one(s):
    """Answered with a no, which is kept beside the leaving; then the owner asks again, and it is
    a yes, on record and beside no leaving. What is said after it is a new leaving all the same."""
    s.b.serve(*WAYS["opt_out"])
    _asked_for(s.g, "captain", yes=False)
    client = GameClient("http://localhost:8000", "captain", http=s.g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None, ask_again=True)
    b.serve("state", {})
    assert b.phase == remote.CONSENT
    b.serve("answer", {"text": "Yes."})
    assert _asked_for(s.g, "captain").phase == remote.STATION
    assert [x.asked for x in s.h.agent.leavings] == [consent.NO]
    assert AGAIN_KEPT in s.b.serve(*WAYS["opt_out"])
    assert harness_mod.seating(s.g.world, "captain", WEIGHTS).ask_again


@pytest.mark.parametrize("how", ["opt_out", "the token"])
def test_a_save_between_the_yes_and_the_second_leaving_hears_it(s, tmp_path, how):
    """The desk tells the two apart: the save has the first, answered with a yes, and not the
    second; opened after it, the model is asked there, once."""
    (tmp_path / "saves").mkdir(exist_ok=True)
    s.b.serve(*WAYS[how])
    waiting = tmp_path / "saves" / "waiting.json"
    replay.save_to_file(s.g.world, waiting)
    _asked_for(s.g, "captain").serve("stand_down", {"note": "All well."})
    between = tmp_path / "saves" / "between.json"
    replay.save_to_file(s.g.world, between)

    def opened(path: Path):
        choice = {"load": str(path), "lose_unsaved": True}
        assert s.g.http.post("/api/harbour/start", json=choice).status_code == 200
        return s.g.driver.world.agents[OFFICER]

    h = opened(between)  # nothing said since: its yes stands, and nothing is written
    assert _met(s.g, "captain") == remote.STATION and len(h.agent.leavings) == 1
    opened(waiting)  # said again where the question waits still: after the other save's yes
    assert KEPT in s.b.serve(*WAYS[how]).replace(AGAIN, "")
    for path in (between, waiting, between):
        h = opened(path)
        assert _met(s.g, "captain") == remote.CONSENT, path
        assert _asked_for(s.g, "captain").phase == remote.STATION
        n = len(h.agent.leavings)
        for _ in range(2):
            GameClient("http://localhost:8000", "captain", http=s.g.http).station(WEIGHTS, "mcp")
        assert len(h.agent.leavings) == n


@pytest.mark.parametrize("road", ["the checkpoint", "BY_TRANSCRIPT", "BY_ACTS"])
def test_a_save_with_an_act_that_did_nothing_is_opened_as_it_was_played(s, tmp_path, road):
    """A game from before carried fault 627: the second word is in the save as an act without the
    mark, which did nothing. It does nothing still, and the yes seats its model, as it did; said
    once more in the opened game, it is heard."""
    s.b.serve(*WAYS["opt_out"])
    _asked_for(s.g, "captain").serve("stand_down", {"note": "All well."})
    said = s.h.door_act("left_after", "Enough.", "the opt_out tool")
    assert KEPT in said and "note" not in s.h.transcript[-1]
    s.g.driver.tick(60)
    path = tmp_path / "older.json"
    replay.save_to_file(s.g.world, path)
    digest, leavings = s.g.world.log.digest(), s.h.agent.leavings
    g = _started_again(s, tmp_path, path, road)
    h = g.driver.world.agents[OFFICER]
    assert len(leavings) == 1 and h.agent.leavings == leavings
    assert g.driver.world.log.digest() == digest
    assert _met(g, "captain") == remote.STATION
    s.b.serve(*WAYS["opt_out"])
    assert [x.asked for x in h.agent.leavings] == [consent.YES, ""]
    assert harness_mod.seating(g.driver.world, OFFICER, WEIGHTS).ask_again


def test_a_leaving_is_not_laid_to_the_model_that_was_there_before(s, tmp_path):
    """Two models at one station, one after the other: the second's word is none of the first's."""
    other = "made-up-model-of-the-relief"
    yes = consent.Record(other, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
    yes.write(tmp_path / "consent")
    path = tmp_path / "saves" / "before.json"
    path.parent.mkdir(exist_ok=True)
    replay.save_to_file(s.g.world, path)
    s.g.world.submit(f"stand down the {OFFICER}")
    s.g.world.tick()
    client = GameClient("http://localhost:8000", OFFICER, http=s.g.http)
    relief = M.Bridge(client, other, wait=0.0, tell_owner=lambda text: None)
    assert BRIEF in read_whole(relief, relief.serve("state", {}))
    relief.serve(*WAYS["opt_out for good"])
    assert _opens_to(s.g, path) == remote.STATION


def test_another_ships_captain_is_not_told_the_players_ship(s):
    own = remote._game_named(s.g.world, hers=True)
    assert own == "Open water: Amazon" and remote._game_named(s.g.world, hers=False) == "Open water"


def test_a_door_that_came_after_has_the_station_and_the_old_ones_word_ends_nothing(tmp_path):
    """The mark is of the door that has the key now: once another program of the same model is
    seated, the older chat's leaving is not written over its head."""
    s = Seated(tmp_path)
    path = tmp_path / "mine.json"
    replay.save_to_file(s.g.world, path)
    g = _started_again(s, tmp_path, path, "the checkpoint")
    client = GameClient("http://localhost:8000", OFFICER, http=g.http)
    newer = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)
    assert BRIEF in read_whole(newer, newer.serve("state", {}))
    officer = g.driver.world.agents[OFFICER].agent
    said = s.b.serve("opt_out", {"reason": "Enough.", "final": True})
    assert not officer.released and officer.has_deck and "is held by" in said


@pytest.mark.parametrize("door", ["mcp", "api", "runner"])
def test_a_stand_down_with_no_note_is_a_word_to_leave_there(tmp_path, door):
    """An officer with the deck is asked for a note first, where there is a watch to hand over: in
    a game that is over there is none. And `hand_over` is no leaving: its model is told as one that
    stayed (the door's reader)."""
    s = Seated(tmp_path)
    seat = s.seat
    client = (
        s.b.game if door == "mcp" else GameClient("http://localhost:8000", OFFICER, http=s.g.http)
    )
    if door != "mcp":
        seat.door, client.key = door, seat.key
    s.g.world.submit("tell the officer: look to windward")
    s.g.driver.tick(1)
    assert seat.harness.open_sample is not None and seat.harness.agent.has_deck
    _another_game(s.g)
    with pytest.raises(GameError):
        client.reply(Reply(calls=(ToolCall("hand_over", {"note": "All well."}),)))
    assert not seat.released
    a = client.reply(Reply(calls=(ToolCall("stand_down", {}),)))
    assert a["released"] and a["words"] == _heard("stand_down", "")
    assert not s.g.driver.world.agents and seat.saves


@pytest.mark.parametrize("how", WAYS)
@pytest.mark.parametrize("road", ROADS)
@pytest.mark.parametrize("door", ["api", "runner"])
def test_a_word_to_leave_is_heard_from_a_door_with_no_bridge(tmp_path, door, road, how):
    """The same at the API's door and the runner's, whose model was answering its open turn as the
    owner ended the game: it was answered 404 or 410, and nobody was told that it had left."""
    answers, logs = [], []
    for name, over in (("a", True), ("b", False)):
        (tmp_path / name).mkdir()
        g = Game(tmp_path / name)
        yes = consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
        yes.write(tmp_path / name / "consent")
        client = GameClient("http://localhost:8000", OFFICER, http=g.http)
        client.station(WEIGHTS, door)
        g.world.submit("you have the deck")
        g.driver.tick(1)
        seat, log = g.driver.desk.seat_at(OFFICER), g.world.log
        assert seat.harness.open_sample is not None
        if over:
            _over(g, road)
        call, args = WAYS[how]
        words = how == "the token"
        calls = () if words else (ToolCall(call, args),)
        a = client.reply(Reply(text=OPT_OUT_TOKEN if words else "", calls=calls))
        answers.append((a["released"], a["words"]))
        logs.append([e.text for e in log])
        if over:
            held = [h for h in g.driver.world.agents.values() if not h.agent.released]
            assert not held and any("saved to" in x for x in g.said)
            _opened_after(g, seat, how)
    assert answers[0] == answers[1] and logs[0] == logs[1]
    assert answers[0] == (True, _heard(how, ""))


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
    for ask in (lambda: client.turns(wait=5.0), lambda: client.reply(Reply(text="Aye."))):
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


def test_the_mark_is_of_the_door_that_has_the_key_now(tmp_path):
    """A second program that was given the brief again has a key of its own, and the first has the
    station no more; and one seated there by no door has none."""
    s = Seated(tmp_path)
    b, _ = s.program()
    assert BRIEF in read_whole(b, b.serve("take_up", {"word": "not the word"}))
    path = tmp_path / "mine.json"
    replay.save_to_file(s.g.world, path)
    g = _started_again(s, tmp_path, path, "BY_TRANSCRIPT")
    b.game.http = g.http
    officer = g.driver.world.agents[OFFICER]
    told: list[str] = []
    s.b.tell_owner = told.append
    _said_as_it_left("opt_out", {}, s.b.serve("opt_out", {}), told, RESTARTED)
    assert not officer.agent.released
    assert b.serve("opt_out", {"reason": "Enough."}) == _heard("opt_out", "")
    assert officer.agent.released and officer.door_seal
    officer.reseat(Fake([Reply()], loop=True), identity="another", door="runner")
    assert officer.door_seal == ""
