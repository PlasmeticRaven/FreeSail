"""Truth 7-1140, carried fault 21: the save a game makes of itself as a station leaves is
named by the game's seed and its tick, and two games of one seed left at one tick had one name. The
second was written over the first, which was lost, and nobody told. Another game's save is never
written over now; the same game's, at the same tick, is, as before."""

from __future__ import annotations

import ast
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
from tests.test_between_hulls import _brig_alongside
from tests.test_crews import hove_to_world
from tests.test_ship_lost_in_the_replay import _held_by

ROOT = Path(__file__).resolve().parents[1]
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


def test_truth_7_1140_two_games_of_one_seed_left_at_one_tick_are_both_kept(tmp_path):
    """OLD: the second was written over the first."""
    games = [_game(order) for order in ("fill away", "beat to quarters", "haul down the colours")]
    paths = [_leaves(w, tmp_path)[0] for w in games]
    assert [p.name for p in paths] == [f"{NAME}.json", f"{NAME}-2.json", f"{NAME}-3.json"]
    assert len(_names(tmp_path)) == 6  # each with its checkpoint beside it
    for path, w in zip(paths, games, strict=True):
        _is(path, w)


def test_truth_7_1140_the_consoles_own_save_too(tmp_path):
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


def test_truth_7_1140_the_same_game_at_the_same_tick_is_written_over_as_before(tmp_path):
    w = _game("fill away")
    first, _said = _leaves(w, tmp_path)
    second, _said = _leaves(w, tmp_path, WATCHER)
    assert first == second and _names(tmp_path) == [f"{NAME}.checkpoint", f"{NAME}.json"]
    _is(first, w)


def _brief(w: World, words: str) -> None:
    from freesail.ui.console import give_director_brief

    assert "taken" not in " ".join(give_director_brief(w, words, "the player"))


NIGHT = 'standing order "night routine": at sunset then take in the royals'
MORNING = 'standing order "morning sail": at sunrise then set the royals'
BETWEEN = {
    "a standing order given": ("standing_orders", lambda w: w.submit(MORNING)),
    "one belayed": (
        "standing_orders",
        lambda w: w.submit('belay standing order "night routine"'),
    ),
    "the director's brief": ("director", lambda w: _brief(w, "Let the coast be quiet.")),
    "a station bound": (
        "stations",
        lambda w: w.world_order("person: Mr Ward comes aboard as passenger"),
    ),
}


@pytest.mark.parametrize("key, does", BETWEEN.values(), ids=BETWEEN)
def test_truth_7_1140_so_is_it_with_an_order_between_the_two_leavings(key, does, tmp_path):
    """The clock stopped, all in one second (the officer's reader on 0c9b3c4b: a "-2" was made, of
    a game that had one file)."""
    w = _game()
    w.submit(NIGHT)
    first, _said = _leaves(w, tmp_path)
    was = replay.load_file(first)[key]
    does(w)
    assert json.loads(json.dumps(w.save()))[key] != was
    assert _leaves(w, tmp_path, WATCHER)[0] == first and len(_names(tmp_path)) == 2
    # and a game without it is another
    other, _said = _leaves(_game(), tmp_path)
    assert other.name == f"{NAME}-2.json"


def test_truth_7_1140_the_clients_own_numbers_are_not_the_games(tmp_path):
    """Two games alike but for the token budget that the client sitting there gave: one file. It
    gives its number again whenever it sits."""
    for budget in (50_000, 90_000):
        w = _game()
        w.agents[WATCH].budget_tokens = budget
        path, _said = _leaves(w, tmp_path)
        assert path.name == f"{NAME}.json"


def test_truth_7_1140_two_games_gone_on_from_one_save_are_both_kept(tmp_path):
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


def test_truth_7_1140_games_alike_but_for_what_a_model_wrote_are_two(tmp_path):
    """No order and no line of a log tells them apart: his journal is his."""
    paths = []
    for note in ("The land is in sight.", "Nothing in sight."):
        w = _game()
        T.call(w, WATCHER, "journal", {"note": note})
        paths.append(_leaves(w, tmp_path)[0])
    assert paths[0] != paths[1] and len(_names(tmp_path)) == 4


def test_truth_7_1140_the_players_pencil_on_the_chart_is_kept(tmp_path):
    """A save opened twice: in the first game a mark is made on the chart, which no log, order or
    journal has. The mark is in the second only where both have it (the officer's reader on
    31e59458)."""
    start = tmp_path / "start.json"
    replay.save_to_file(_game(), start)
    marked, bare, both = (replay.load_report(start, ship_factory)[0] for _ in range(3))
    mark = {"kind": "cross", "at": [50.0, -5.0]}
    marked.chart_marks = [mark]
    both.chart_marks = [{"kind": "ring", "at": [49.0, -5.0]}, dict(mark)]
    first, _said = _leaves(marked, tmp_path)
    second, _said = _leaves(bare, tmp_path)
    assert (first.name, second.name) == (f"{NAME}.json", f"{NAME}-2.json")
    assert replay.load_file(first)["chart_marks"] == [mark]
    assert _leaves(both, tmp_path)[0] == first  # it has all that the first has
    assert len(replay.load_file(first)["chart_marks"]) == 2


def _keys_written(module: str, *functions: str) -> set[str]:
    """Every key of a mapping written in these functions, by their source."""
    tree = ast.parse((ROOT / module).read_text(encoding="utf-8"))
    made = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name in functions]
    assert {f.name for f in made} == set(functions)
    out: set[str] = set()
    for node in (n for f in made for n in ast.walk(f)):
        if isinstance(node, ast.Dict):
            out |= {k.value for k in node.keys if isinstance(k, ast.Constant)}
        elif isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Store):
            if isinstance(node.slice, ast.Constant):
                out.add(node.slice.value)
    return out


def _a_save_with_a_consort() -> dict[str, Any]:
    w, _b, x = _brig_alongside()
    _held_by(x, WATCH, "her officer")
    return json.loads(json.dumps(w.save()))


def test_truth_7_1140_everything_a_save_holds_is_ruled_on():
    """A thing the saver writes and `replay.SAVE_RULINGS` does not have fails here: say how a file
    is asked of it, or two games may be taken for one and what it holds be lost. Until then a file
    that holds it is let be."""
    saver = "freesail/core/world.py"
    parts = ("save", "_save", "_hull_blocks", "_hull_logs", "log_checks")
    written = _keys_written(saver, *parts) - {"lines", "digest"}
    assert written == set(replay.SAVE_RULINGS)
    save = _a_save_with_a_consort()
    assert set(save) | {k for b in save["hulls"] for k in b} <= set(replay.SAVE_RULINGS)
    agents = [a for b in (save, *save["hulls"]) for a in b["agents"]]
    assert agents and all(set(a) <= set(replay.AGENT_RULINGS) for a in agents)
    tree = ast.parse((ROOT / "freesail/agents/harness.py").read_text(encoding="utf-8"))
    (harness,) = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Harness"]
    (its,) = [n for n in harness.body if isinstance(n, ast.FunctionDef) and n.name == "save"]
    held = {k.value for d in ast.walk(its) if isinstance(d, ast.Dict) for k in d.keys}
    assert held == set(replay.AGENT_RULINGS)


def _cut(data: dict[str, Any]) -> str:
    return json.dumps(data)[:900]


def _of_before(data: dict[str, Any]) -> str:
    return json.dumps({k: v for k, v in data.items() if not k.startswith("log_")})


def _more(data: dict[str, Any]) -> str:
    return json.dumps(data | {"inputs": [*data["inputs"], {"tick": 60, "kind": "order"}]})


def _odd(data: dict[str, Any]) -> str:
    return json.dumps(data | {"log_end": {"lines": "many"}, "hulls": [1, {"agents": 3}]})


def _of_a_later_build(data: dict[str, Any]) -> str:
    return json.dumps(data | {"the_cooks_receipts": ["lobscouse"]})


def _of_a_later_stations(data: dict[str, Any]) -> str:
    data["agents"][0]["his_letters"] = ["home"]
    return json.dumps(data)


def _no_mark(data: dict[str, Any]) -> str:
    del data["log_end"]
    return json.dumps(data | {"log_marks": [[]]})


def _endless(data: dict[str, Any]) -> str:
    return json.dumps(data | {"log_end": data["log_end"] | {"lines": float("inf")}})


STRANGE = [_cut, _of_before, _more, _odd, _no_mark, _endless]
STRANGE += [_of_a_later_build, _of_a_later_stations]


@pytest.mark.parametrize("spoil", STRANGE)
def test_truth_7_1140_what_is_not_known_to_be_this_game_is_not_written_over(spoil, tmp_path):
    """A file cut short or strange, one from before a save kept its logs' ends, one with more; and
    one that holds a thing this build has no ruling for."""
    w = _game()
    path, _said = _leaves(w, tmp_path)
    path.write_text(spoil(json.loads(path.read_text())))
    was = path.read_bytes()
    second, _said = _leaves(w, tmp_path, WATCHER)  # and nothing is raised at him as he goes
    assert second.name == f"{NAME}-2.json" and path.read_bytes() == was
    _is(second, w)


def test_truth_7_1140_told_in_the_middle_of_a_second_it_is_the_name_written(tmp_path):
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
