"""Carried fault 21: the save a game makes of itself as a station leaves is
named by the game's seed and its tick, and two games of one seed left at one tick had one name. The
second was written over the first, which was lost, and nobody told. Another game's save is never
written over now; the same game's, at the same tick, is, as before."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from freesail.agents import remote
from freesail.agents import tools as T
from freesail.agents.fake import Fake, call
from freesail.agents.harness import Reply
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from tests.test_crews import hove_to_world
from tests.test_ship_lost_in_the_replay import _held_by

WATCH, WATCHER = "officer of the watch", "watcher"
NAME = "freesail-seed7-tick60"


def _game(order: str = "") -> World:
    """A minute of the frigate's game, seed 7, two scripted models aboard."""
    w = hove_to_world()
    for station in (WATCH, WATCHER):
        _held_by(w, station, f"the {station}")
    if order:
        assert w.submit(order).kind != "order.rejected"
    w.run(60)
    return w


def _leaves(w: World, folder: Path, station: str = WATCH) -> tuple[Path, str]:
    """A station stood down by the desk's own door: the save it told of, and what it said."""
    said: list[str] = []
    desk = SimpleNamespace(saves_dir=folder, say=said.append)
    seat = SimpleNamespace(saves=[])
    w.agents[station].save_fn = remote.Desk._saver(desk, seat)
    T.call(w, station, "stand_down", {"note": "Off."})
    (path,), (line,) = seat.saves, said
    assert f"saved to {path} " in line and w.log.digest()[:16] in line
    return Path(path), line


def _names(folder: Path) -> list[str]:
    return sorted(p.name for p in folder.iterdir())


def _is(path: Path, w: World) -> None:
    game, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint" and game.log.digest() == w.log.digest()


def test_fault_21_two_games_of_one_seed_left_at_one_tick_are_both_kept(tmp_path):
    """OLD: the second was written over the first."""
    games = [_game(order) for order in ("fill away", "beat to quarters", "haul down the colours")]
    paths = [_leaves(w, tmp_path)[0] for w in games]
    assert [p.name for p in paths] == [f"{NAME}.json", f"{NAME}-2.json", f"{NAME}-3.json"]
    assert len(_names(tmp_path)) == 6  # each with its checkpoint beside it
    for path, w in zip(paths, games, strict=True):
        _is(path, w)


def test_fault_21_the_consoles_own_save_too(tmp_path):
    from freesail.ui import console

    out = io.StringIO()
    games = [_game(order) for order in ("fill away", "beat to quarters")]
    with contextlib.chdir(tmp_path):
        for w in games:
            console.station_watcher(w, "fake", out=out)
            T.call(w, WATCHER, "stand_down", {"note": "Off."})
    assert f"Saved to {NAME}.json " in out.getvalue()
    assert f"Saved to {NAME}-2.json " in out.getvalue()
    assert len(_names(tmp_path)) == 4


def test_fault_21_the_same_game_at_the_same_tick_is_written_over_as_before(tmp_path):
    w = _game("fill away")
    first, _said = _leaves(w, tmp_path)
    second, _said = _leaves(w, tmp_path, WATCHER)
    assert first == second and _names(tmp_path) == [f"{NAME}.checkpoint", f"{NAME}.json"]
    _is(first, w)


def test_fault_21_two_games_gone_on_from_one_save_are_both_kept(tmp_path):
    """And one gone on from a save and left at once, which has all that the save has, is the same
    game still, and is written over it."""
    first, _said = _leaves(_game(), tmp_path)
    on, _report = replay.load_report(first, ship_factory)
    assert _leaves(on, tmp_path, WATCHER)[0] == first
    paths = []
    for order in ("fill away", "beat to quarters"):
        w, _report = replay.load_report(first, ship_factory)
        w.agents[WATCH].reseat(Fake([Reply()], loop=True), identity="another", door="runner")
        w.submit(order)
        w.run(60)
        paths.append(_leaves(w, tmp_path)[0])
        _is(paths[-1], w)
    assert [p.name for p in paths] == [
        "freesail-seed7-tick120.json",
        "freesail-seed7-tick120-2.json",
    ]


def test_fault_21_games_alike_but_for_what_a_model_wrote_are_two(tmp_path):
    """No order and no line of a log tells them apart: his journal is his."""
    paths = []
    for note in ("The land is in sight.", "Nothing in sight."):
        w = _game()
        T.call(w, WATCHER, "journal", {"note": note})
        paths.append(_leaves(w, tmp_path)[0])
    assert paths[0] != paths[1] and len(_names(tmp_path)) == 4


def _cut(data: dict[str, Any]) -> str:
    return json.dumps(data)[:900]


def _of_before(data: dict[str, Any]) -> str:
    return json.dumps({k: v for k, v in data.items() if not k.startswith("log_")})


def _more(data: dict[str, Any]) -> str:
    return json.dumps(data | {"inputs": [*data["inputs"], {"tick": 60, "kind": "order"}]})


def _odd(data: dict[str, Any]) -> str:
    return json.dumps(data | {"log_end": {"lines": "many"}, "hulls": [1, {"agents": 3}]})


@pytest.mark.parametrize("spoil", [_cut, _of_before, _more, _odd])
def test_fault_21_what_is_not_known_to_be_this_game_is_not_written_over(spoil, tmp_path):
    """A file cut short or strange, one from before a save kept its logs' ends, one with more."""
    w = _game()
    path, _said = _leaves(w, tmp_path)
    path.write_text(spoil(json.loads(path.read_text())))
    was = path.read_bytes()
    second, _said = _leaves(w, tmp_path, WATCHER)
    assert second.name == f"{NAME}-2.json" and path.read_bytes() == was
    _is(second, w)


def test_fault_21_told_in_the_middle_of_a_second_it_is_the_name_written(tmp_path):
    """A model that stands down in its own turn: the save is written when the second is whole."""
    _leaves(_game("fill away"), tmp_path)
    w = _game("beat to quarters")
    said: list[str] = []
    seat = SimpleNamespace(saves=[])
    h = w.agents[WATCH]
    h.save_fn = remote.Desk._saver(SimpleNamespace(saves_dir=tmp_path, say=said.append), seat)
    down = Reply(calls=(call("stand_down", note="Off."),))
    h.model = Fake([lambda last, turns: Reply() if "tool_results" in last else down], loop=True)
    while not h.agent.released:
        assert w.clock.tick < 600
        w.run(1)
    other = tmp_path / f"freesail-seed7-tick{h.agent.released_tick}.json"
    assert seat.saves == [str(other)] and other.exists()
    # and with another game's there already at that second
    v = _game("fill away")
    v.run(h.agent.released_tick - v.clock.tick)
    again, _said = _leaves(v, tmp_path)
    assert again.name == f"{other.stem}-2.json"
    _is(other, _at(other))


def _at(path: Path) -> World:
    return replay.replay(replay.load_file(path), ship_factory)
