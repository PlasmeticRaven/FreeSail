"""Truth 7-1130, carried fault 434: a checkpoint written of a ship and not of her game. A build
before da224d45 handed the save the ship a model's station was in, as the model left it: the
consort stands at the top of the file, her World within her, and no build could read it. The game
was replayed instead, by another build as another game. The file is whole, and is read as the
game's."""

from __future__ import annotations

import gzip
import json
import pickle
from pathlib import Path
from typing import Any

import pytest

from freesail.agents.harness import harnesses_of
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from tests.test_between_hulls import _brig_alongside
from tests.test_ship_lost_in_the_replay import _held_by

CHECKPOINTS = sorted((Path(__file__).parent / "fixtures" / "saves").glob("*.checkpoint"))


@pytest.fixture
def game() -> tuple[World, Any]:
    """The Amazon and the X, a model at a station in each, and the X's gone as the save is made."""
    w, _vessel, x = _brig_alongside()
    _held_by(w, "officer of the watch", "our officer")
    h = _held_by(x, "captain", "her captain")
    w.run(60)
    h.door_act("stand_down", "to rest", "its own word")
    w.run(5)
    return w, x


def _written_of(ship: Any, game: World, path: Path, bare: bool = False) -> Path:
    """As the older build wrote it: the game's own save, and beside it the ship by the checkpoint's
    own writer, under a header that is hers; `bare`, from before a header had the save's digest."""
    replay.save_to_file(game, path)
    beside = replay.checkpoint_path(path)
    whole = gzip.open(beside).read()
    header = json.loads(whole[: whole.index(b"\n")])
    header |= {"seed": ship.seed, "digest": ship.log.digest()}
    if bare:
        del header["save"]
    with gzip.open(beside, "wb") as f:
        f.write(json.dumps(header).encode() + b"\n" + replay.checkpoint_bytes(ship))
    return path


def test_truth_7_1130_a_checkpoint_of_a_consort_is_read_and_is_her_game(game, tmp_path):
    w, x = game
    assert x.seed != w.first_hull.seed and x.log.digest() != w.log.digest()
    path = _written_of(x, w, tmp_path / "left.json")
    header, read = replay.read_checkpoint(replay.checkpoint_path(path))
    assert type(read) is World and "__setstate__" not in vars(read)
    assert (header["seed"], header["digest"]) == (w.first_hull.seed, read.log.digest())
    back, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint" and not report.checkpoint, report.words
    seats = [(str(s.id), h.station.name, h.agent.state) for s, h in harnesses_of(w)]
    assert [(str(s.id), h.station.name, h.agent.state) for s, h in harnesses_of(back)] == seats
    # it goes on as the game that was never saved, in either ship; and is saved and read again
    again = tmp_path / "again.json"
    replay.save_to_file(back, again)
    third, report = replay.load_report(again, ship_factory)
    assert report.how == "checkpoint"
    for g in (w, back, third):
        g.run(120)
    for hid, hull in w.hulls.items():
        for g in (back, third):
            assert g.hulls[hid].log.digest() == hull.log.digest(), hid


@pytest.mark.parametrize("what", ["seed", "digest"])
def test_truth_7_1130_one_that_is_not_what_it_says_is_not_taken(what, game, tmp_path):
    w, x = game
    path = _written_of(x, w, tmp_path / "left.json")
    beside = replay.checkpoint_path(path)
    whole = gzip.open(beside).read()
    cut = whole.index(b"\n")
    header = json.loads(whole[:cut]) | {what: 5 if what == "seed" else "0" * 64}
    with gzip.open(beside, "wb") as f:
        f.write(json.dumps(header).encode() + whole[cut:])
    _back, report = replay.load_report(path, ship_factory)
    assert report.how == "replay" and "written of a ship" in report.checkpoint


def test_truth_7_1130_nor_one_that_is_another_saves(game, tmp_path):
    w, x = game
    path = _written_of(x, w, tmp_path / "left.json")
    w.run(30)
    later = tmp_path / "later.json"
    replay.save_to_file(w, later)
    replay.checkpoint_path(path).replace(replay.checkpoint_path(later))
    _back, report = replay.load_report(later, ship_factory)
    assert report.how == "replay" and "is not this save's" in report.checkpoint


@pytest.mark.parametrize("bare", [True, False], ids=["no digest of the save", "with its digest"])
@pytest.mark.parametrize("followed", [None, "X"], ids=["ours followed", "the consort followed"])
def test_truth_7_1130_nor_one_of_a_game_alike_but_for_the_consort(followed, bare, game, tmp_path):
    """Two games from one save, a different order given aboard the X in each: as many orders at one
    tick, and one log aboard us. Each file goes with its own save, and not with the other's."""
    w, x = game
    if followed:
        w.follow(followed)
    start = tmp_path / "start.json"
    replay.save_to_file(w, start)
    one, _report = replay.load_report(start, ship_factory)
    two, _report = replay.load_report(start, ship_factory)
    said = "fill away", "beat to quarters"
    for g, order in zip((one, two), said, strict=True):
        assert g.vessels.find("X").crew.submit(order).kind != "order.rejected"
        g.run(5)
        ship = g.vessels.find("X").crew
        _written_of(ship, g, tmp_path / f"{order}.json", bare)
    ours = [g.first_hull.log.digest() for g in (one, two)]
    hers = [g.vessels.find("X").crew.log.digest() for g in (one, two)]
    assert ours[0] == ours[1] and hers[0] != hers[1]
    paths = [tmp_path / f"{order}.json" for order in said]
    for path in paths:
        _back, report = replay.load_report(path, ship_factory)
        assert report.how == "checkpoint", report.words
    kept = [replay.checkpoint_path(p).read_bytes() for p in paths]
    for path, other in zip(paths, reversed(kept), strict=True):
        replay.checkpoint_path(path).write_bytes(other)
        _back, report = replay.load_report(path, ship_factory)
        assert report.how == "replay" and "is not this save's" in report.checkpoint


@pytest.mark.parametrize("path", CHECKPOINTS, ids=lambda p: p.stem)
def test_truth_7_1130_a_games_own_is_read_as_it_was(path, monkeypatch):
    """Nothing is held back of a file with the game at its top: each World is given its state in
    its own place, as the reading comes to it."""
    monkeypatch.setattr(replay._Unpickler, "_keep", None)
    header, world = replay.read_checkpoint(path)
    assert type(world) is World and world.log.digest() == header["digest"]


def test_a_copy_to_try_an_order_on_is_let_go():
    """The owner's game of 28 December 2026: 71 GB in two days, a whole World left behind by each
    world order. The reader's memo names all it made, and Python 3.12.0 never collects the
    reader; the memo is let go as the copy is read."""
    import gc
    import weakref

    from freesail.core.replay import trial_copy
    from freesail.world.hulls import world_of
    from tests.test_reckoning import at_rest

    w = at_rest(49.6, -5.2)
    copies = [weakref.ref(world_of(trial_copy(w, raising=True))) for _ in range(3)]
    gc.collect()
    assert [c() for c in copies] == [None, None, None]


@pytest.mark.parametrize("whole", [True, False], ids=("read", "broken off"))
def test_the_reader_of_a_copy_keeps_nothing_of_what_it_read(whole):
    """The mend itself, on every Python: the test before this is red without it under 3.12.0 alone,
    where the reader is never collected. The memo names every thing the reader has made, and is
    let go as `load` returns, or fails part-way."""
    import io

    from freesail.core import replay as R
    from tests.test_reckoning import at_rest

    data = R.checkpoint_bytes(at_rest(49.6, -5.2))
    reader = R._Unpickler(io.BytesIO(data if whole else data[: len(data) // 2]))
    if whole:
        assert reader.load() is not None
    else:
        with pytest.raises((EOFError, pickle.UnpicklingError)):
            reader.load()
    assert len(reader.memo.copy()) == 0
