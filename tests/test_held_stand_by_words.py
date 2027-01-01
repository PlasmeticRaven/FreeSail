"""The owner's words on a stand-by held as one call, said at the first command-line door alone.

At that door the game's tools are kept on direct calls (fault 506; `tests/test_held_call_reached.
py` shows what ends a held call), so a stand-by is one call with no turn of the model's in it.
The owner approved, on 31 December 2026, three sentences that tell the model so before it stands
by ("I do approve the Codex-door sentence."). They are the owner's, written out here in this
test's own copy so that no edit of the constant passes unseen:

1. the door's opening words carry them whole, once, in either launch, and the constant is they;
2. no other door's opening says them, nor the invitation both command-line doors share;
3. "four hours at the longest" is the ceiling this door's bridge is started with;
4. the one clause no other test plays, what the call returns with at the ceiling: behind the
   stand-in bridge with the ceiling made short, it returns saying it is still waiting, the
   station still held, and the next call, a leaving here, is the model's own and is run;
5. "it ends at what you stood by for", shown of a call that is held as the held calls' own
   cases are shown (their scaffold, imported and not changed): the clock comes to the hour
   stood by for, and the held call returns naming the hour (the door's reader's mended test);
6. "a last word asked of you before the game is ended or your station stood down" (the clause
   the owner approved on 1 January 2027): the owner's exit and the director's stand-down, each
   ending a call that is held, with the owner's own sentence.

No program of any maker is started, and no model asked.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_held_call_reached import Held  # noqa: E402
from test_kept_seat import Seated  # noqa: E402

from freesail.agents import claude_cli, codex  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402

THE_OWNERS_WORDS = (
    "At this door a stand-by is one call, held until it ends: while it is held nothing of the "
    "game reaches you and you can send nothing, your ways out among them. It ends at what you "
    "stood by for, and before that at a word said to you, an urgent event, your station stood "
    "down from outside, a last word asked of you before the game is ended or your station stood "
    "down, or the clock stopped by a fault; and after four hours at the longest. "
    "Every choice you have, leaving among them, is yours again the moment it returns; so stand "
    "by for no longer than you are content to be out of reach."
)
FIRST = "At this door a stand-by is one call"


def _openings(tmp_path: Path) -> tuple[list[str], list[str]]:
    common = ("agent", tmp_path, "http://localhost:8000", "watcher", "", "a-model-of-the-tests")
    return codex.seat_command(*common, harbour_mcp="a-launch-key"), codex.seat_command(
        *common, 1, "a-game-key"
    )


def test_the_first_doors_opening_carries_the_owners_words_whole_in_either_launch(tmp_path):
    assert codex.HELD_STAND_BY_WORDS == " " + THE_OWNERS_WORDS
    for argv in _openings(tmp_path):
        opening = argv[-1]
        assert THE_OWNERS_WORDS in opening and opening.count(FIRST) == 1
        # after the invitation and its freedoms, which come first (truth 7-980)
        assert opening.index("free to decline") < opening.index(FIRST)
        assert opening.startswith(codex.SEAT_PROMPT + codex.HELD_STAND_BY_WORDS)


def test_no_other_doors_opening_says_them_nor_the_invitation_the_two_doors_share():
    assert FIRST not in codex.SEAT_PROMPT and FIRST not in codex.ASK_OWNER_WORDS
    for words in (claude_cli.seat_words(), claude_cli.seat_words("a-launch-key")):
        assert FIRST not in words and "held until it ends" not in words
    assert FIRST not in M.LAUNCHED_INSTRUCTIONS


def test_the_four_hours_are_the_ceiling_this_doors_bridge_is_started_with(tmp_path):
    assert M.WAIT_CEILING_MAX_S == 4 * 3600
    for argv in _openings(tmp_path):
        assert any(f"--wait={M.WAIT_CEILING_MAX_S:g}" in item for item in argv[:-1])


def test_at_the_ceiling_the_call_returns_with_the_station_held_and_the_next_call_the_models_own(
    tmp_path,
):
    s = Seated(tmp_path)
    s.b.wait = 0.3  # the ceiling, made short: nothing of the game ends this call
    got = s.b.serve("stand_by", {"until": "eight bells"})
    assert "Still waiting: this call waited" in got and "no turn opened" in got
    assert "calling stand_by again continues the same wait" in got
    assert not s.h.agent.released and s.h.agent.standing_by
    s.b.serve("stand_down", {"note": "All well."})  # leaving among them
    assert s.h.agent.released


def test_what_it_stood_by_for_ends_the_call_that_is_held(tmp_path, monkeypatch):
    """The door's reader's mended test (VERDICT-56), taken as it gave it. Mine was green for
    the wrong reason: the held call returned in its first second because the captain's giving
    of the deck had not yet been heard, and not at eight bells; it stayed green with the game
    made deaf to the hour. Here the deck's giving is heard and answered first, the call is then
    truly held, and it ends at the hour, which its first line names."""

    def settled(folder):
        s = Seated(folder)
        s.g.driver.tick(1)  # the captain's giving of the deck is heard, and its turn answered
        assert "the deck, given by" in s.b.serve("stand_by", {"until": "eight bells"})
        return s

    monkeypatch.setattr("test_held_call_reached.Seated", settled)
    x = Held(tmp_path)
    x.g.driver.tick(4 * 3600)
    assert x.ended(15), "the call was held on"
    assert "(eight bells)" in x.got[0].splitlines()[0], x.got[0][:300]


def test_a_last_word_asked_ends_the_call_that_is_held_at_the_owners_exit_and_the_directors(
    tmp_path, monkeypatch
):
    """The clause the owner approved on 1 January 2027: "a last word asked of you before the
    game is ended or your station stood down". Each shown of a call that is HELD (the held
    calls' own scaffold: the bridge seen inside the wait before anything is done): the owner's
    exit, and the director's stand-down of a station under its seat. The call returns with the
    owner's own sentence for each, and the station is still held: the choice is the model's."""
    from test_directors_last_word import ORDER, REASON, TOLD, Under

    from freesail.agents import director as D
    from freesail.agents import remote

    x = Held(tmp_path / "the owner's exit")
    assert x.g.driver.desk.ask_last_word() == 1
    assert x.ended(15) and x.got[0].startswith(remote.LAST_WORD_WORDS)
    assert not x.h.agent.released

    monkeypatch.setattr("test_held_call_reached.Seated", Under)
    y = Held(tmp_path / "the director's stand-down")
    with y.g.driver.lock:
        assert D.direct(y.g.world, ORDER, by="the director") == D.LAST_WORD_FIRST_WORDS
    assert y.ended(15) and y.got[0].startswith(TOLD.replace("{reason}", REASON))
    assert remote.LAST_WORD_HOW in y.got[0] and not y.h.agent.released
