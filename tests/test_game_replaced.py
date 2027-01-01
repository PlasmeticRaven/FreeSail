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

ENDED = "waits no more: the game holds no station for this door any more (it was restarted, or"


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
    said = read_whole(s.b, got["said"])
    assert f"Your call to {call} {ENDED}" in said and BRIEF in said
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
    said = read_whole(s.b, s.b.serve(name, args))
    assert f"Your call to {name} was not run: the game holds no station for this door" in said
    assert BRIEF in said and "waits no more" not in said
    assert (old.log.digest(), len(h.transcript), len(h.journal.entries)) == was
    # and the next is run in the new one, and says nothing more of it
    assert s.b.serve("journal", {"note": "Here again."}).startswith("Noted")
    assert s.g.driver.world.agents[OFFICER].journal.entries[-1].text == "Here again."


@pytest.mark.parametrize(
    "name, args",
    [
        ("stand_down", {"note": "All well."}),
        ("opt_out", {"reason": "Enough."}),
        ("say", {"text": OPT_OUT_TOKEN}),
    ],
)
def test_a_leaving_said_as_the_game_is_replaced_is_never_answered_with_a_new_seat(s, name, args):
    """The officer's reader on fd9e24e28, a must by the lead (1 January 2027): a `stand_down` sent
    then was not run, and its model was seated and briefed in the new game, to say it again."""
    _another_game(s.g)
    said = s.b.serve(name, args)
    assert said.startswith("No station is held in this session: the game holds no station for")
    assert said.endswith("so there was nothing to leave.") and s.b.phase == M.STOPPED
    for again in ("readings", name):  # and no call of that session asks for one after
        assert s.b.serve(again, args if again == name else {}) == said
    assert not s.g.driver.world.agents


def test_its_consent_is_looked_at_again_in_the_new_game(s, tmp_path):
    """The ordinary gate: a no on record since is a no."""
    for old in (tmp_path / "consent").glob("*"):
        old.unlink()
    consent.Record(WEIGHTS, "t", "2026-10-24", consent.NO, answer="No.").write(tmp_path / "consent")
    _another_game(s.g)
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


def test_a_session_the_harbour_started_is_told_its_seat_is_gone(tmp_path):
    record = consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed")
    record.write(tmp_path / "consent")
    g = Game(tmp_path)
    launch = g.driver.desk.reserve_harbour_mcp("officer", "", WEIGHTS)
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda t: None, harbour_mcp=launch)
    read_whole(b, b.serve("get_brief", {}))
    h = g.world.agents[OFFICER]
    _another_game(g)
    said = b.serve("readings", {})
    assert "no longer holds your assigned" in said and OFFICER not in g.driver.world.agents
    # and the old game's station is let go all the same when its session is closed
    g.driver.desk.close_harbour_mcp(launch)
    assert h.agent.released


def test_any_other_door_is_told_too(s):
    """The API's door and the runner ask the game by the same calls, and end on its word."""
    client = s.b.game
    _another_game(s.g)
    for ask in (lambda: client.turns(wait=5.0), lambda: client.reply(remote.Reply(text="Aye."))):
        with pytest.raises(GameError) as why:
            ask()
        assert why.value.status == 404
        assert "Another game has been begun in place of the one" in why.value.words
        assert f"The {OFFICER}'s station of that game is over" in why.value.words


def test_the_old_games_door_may_still_go(s):
    _another_game(s.g)
    s.b.close()
    with pytest.raises(DeskError):
        s.desk.turns(OFFICER, key="not a key")
