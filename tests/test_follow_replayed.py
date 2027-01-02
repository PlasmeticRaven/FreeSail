"""`follow` replayed by the hull the play followed (package 151; carried fault 676, player B).

He commands a second ship; the player gives `follow Amazon`, his first. The line of it in the
save names her by her id, and the game's first hull's id is "the ship": words that mean the
player's ship NOW. The replay read them so, and followed his second ship: the save followed
the Amazon by its checkpoint and the other by the transcript and by the acts, and the game
parted.
"""

from __future__ import annotations

import json

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_clock_fault import ROADS
from tests.test_ship_changed import fly_taken_up


def _second_command():
    got = fly_taken_up()
    w = got[0] if isinstance(got, tuple) else got
    assert w.players is not w.first_hull and str(w.followed) == str(w.players.id)
    return w


def _logs(game) -> dict:
    return {hid: [(e.tick, e.kind, e.text) for e in h.log] for hid, h in game.hulls.items()}


@pytest.mark.parametrize("words", ["Amazon", "the ship"])
def test_676_a_follow_is_replayed_to_the_hull_the_play_followed(words, tmp_path):
    """`follow Amazon` with a second ship his follows his first, and `follow the ship` his
    second, who is his ship now: by the checkpoint, the transcript and the acts the same hull,
    and the same logs."""
    w = _second_command()
    first, his = str(w.first_hull.id), str(w.players.id)
    w.follow("Amazon")  # (so that `follow the ship` has somewhere to come back from)
    assert str(w.followed) == first
    if words == "the ship":
        w.follow(words)
        assert str(w.followed) == his
    want = str(w.followed)
    w.run(120)
    path = replay.save_to_file(w, tmp_path / "followed.json")
    data = json.loads(path.read_text())
    games = [replay.load_report(path, ship_factory)[0]]
    games += [replay.replay(data, ship_factory, road=road) for road in ROADS]
    for game in games:
        assert str(game.followed) == want
        assert str(game.players.id) == his
        assert _logs(game) == _logs(w)
