"""Truth 7-998 (carried fault 162): a save cut short leaves the game saved before it whole.

A save and its checkpoint were written where they stood, so a server that died in the middle
of a write left half a file under the game's own name, and the game before it was gone. Here
the death is a real one: a child program saves over a game and ends, with nothing run after,
half way through the bytes of the file it is writing. What stands on the disk is then read
by this file itself, byte for byte against what stood there before.
"""

from __future__ import annotations

import errno
import io
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.scenarios import begin, load_scenario, make_scenario_world

PASSAGE = "data/scenarios/gate-5b-passage.yaml"
DIED = 9  # the child's own word that it died where it was told to

# The child saves the game twice under one name, the second time some way on, and dies in
# the second save: in the middle of its Nth file opened to be written, or before its Nth
# move. It does this to Python's own `open` and `os.replace`, and names nothing of the
# game's saving but the door a player's save goes through.
CHILD = """
import builtins, io, os, shutil, sys
from pathlib import Path
from freesail.core import replay
from freesail.world.scenarios import begin, load_scenario, make_scenario_world

folder, where, nth = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
scenario, died = sys.argv[4], int(sys.argv[5])
sf = load_scenario(scenario)
world = make_scenario_world(sf)
begin(world, sf)
world.run(60)
game = folder / "game.json"
replay.save_to_file(world, game)
before = folder / "before"
before.mkdir()
for p in list(folder.iterdir()):
    if p.is_file():
        shutil.copy(p, before / p.name)
world.run(60)

real_open, real_replace, count = io.open, os.replace, [0]


class CutShort:
    def __init__(self, f):
        self.f = f

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.f.close()

    def __getattr__(self, name):
        return getattr(self.f, name)

    def write(self, data):
        self.f.write(data[: len(data) // 2])
        self.f.flush()
        os._exit(died)


def opened(file, mode="r", *a, **k):
    f = real_open(file, mode, *a, **k)
    mine = not isinstance(file, int) and Path(file).parent == folder
    if where == "write" and mine and "w" in mode:
        count[0] += 1
        if count[0] == nth:
            return CutShort(f)
    return f


def moved(*a, **k):
    count[0] += 1
    if where == "move" and count[0] == nth:
        os._exit(died)
    return real_replace(*a, **k)


io.open = builtins.open = opened
os.replace = moved
replay.save_to_file(world, game)
"""


def _dies(folder: Path, where: str, nth: int) -> None:
    root = Path(__file__).resolve().parents[1]
    done = subprocess.run(
        [sys.executable, "-c", CHILD, str(folder), where, str(nth), PASSAGE, str(DIED)],
        cwd=root,
        env={**os.environ, "PYTHONPATH": str(root)},
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert done.returncode == DIED, (done.returncode, done.stderr[-2000:])


@pytest.mark.parametrize(
    "where, nth",
    [("write", 1), ("write", 2), ("move", 1)],
    ids=["in the save", "in the checkpoint", "before the first is put in place"],
)
def test_truth_7_998_a_save_cut_short_by_the_servers_death_leaves_the_old_one_whole(
    tmp_path, where, nth
):
    folder = tmp_path.resolve()
    _dies(folder, where, nth)
    for name in ("game.json", "game.checkpoint"):
        assert (folder / name).read_bytes() == (folder / "before" / name).read_bytes(), name
    # what the death left behind is not a game the harbour would list
    assert [p.name for p in folder.glob("*.json")] == ["game.json"]
    world, report = replay.load_report(folder / "game.json", ship_factory)
    assert world.clock.tick == 60 and report.how == "checkpoint"


def test_truth_7_998_a_death_between_the_two_files_loses_nothing_of_the_new_save(tmp_path):
    """The two cannot be put in place in one move together. A death between them leaves the
    new save whole beside the old checkpoint, which is known for another save's."""
    folder = tmp_path.resolve()
    _dies(folder, "move", 2)
    assert (folder / "game.json").read_bytes() != (folder / "before/game.json").read_bytes()
    assert (folder / "game.checkpoint").read_bytes() == (
        folder / "before/game.checkpoint"
    ).read_bytes()
    world, report = replay.load_report(folder / "game.json", ship_factory)
    assert world.clock.tick == 120 and report.how != "checkpoint"


def test_truth_7_998_a_saves_digest_is_the_same_read_back_from_its_file():
    """My reader's: number keys sort one way in hand and another once written."""
    held = {"seed": 7, "marks": {2: "a", 10: "b"}}
    read = json.loads(json.dumps(held))
    assert replay.save_digest(held) == replay.save_digest(read)
    assert replay.save_digest(held) != replay.save_digest({**read, "seed": 8})


def _game(ticks: int):
    sf = load_scenario(PASSAGE)
    world = make_scenario_world(sf)
    begin(world, sf)
    world.run(ticks)
    return world


@pytest.mark.parametrize("nth", [1, 2], ids=["in the save", "in the checkpoint"])
def test_truth_7_998_a_disk_that_fills_leaves_the_old_save_whole_and_nothing_beside_it(
    tmp_path, monkeypatch, nth
):
    world = _game(60)
    game = replay.save_to_file(world, tmp_path / "game.json")
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    assert set(before) == {"game.json", "game.checkpoint"}
    world.run(60)
    real_open, count = io.open, [0]

    def full(file, mode="r", *a, **k):
        f = real_open(file, mode, *a, **k)
        if not isinstance(file, int) and Path(file).parent == tmp_path and "w" in mode:
            count[0] += 1
            if count[0] == nth:
                f.close()
                raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        return f

    with monkeypatch.context() as m:
        m.setattr(io, "open", full)
        m.setattr("builtins.open", full)
        with pytest.raises(OSError):
            replay.save_to_file(world, game)
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before


def test_truth_7_998_a_save_through_a_link_writes_the_file_it_points_to(tmp_path):
    kept = tmp_path / "elsewhere"
    kept.mkdir()
    (kept / "game.json").write_text("old")
    link = tmp_path / "game.json"
    try:
        link.symlink_to(kept / "game.json")
    except OSError:
        pytest.skip("this system gives no links to make")
    replay.save_to_file(_game(5), link, checkpoint=False)
    assert link.is_symlink() and (kept / "game.json").read_text().startswith("{")
    assert sorted(p.name for p in kept.iterdir()) == ["game.json"]


def _ordered(text: str, follow: str = ""):
    sf = load_scenario("data/scenarios/squadron.yaml" if follow else PASSAGE)
    world = make_scenario_world(sf)
    begin(world, sf)
    world.run(30)
    if follow:
        world.follow(follow)
    world.submit(text)
    world.run(30)
    return world


def _steered(world) -> list[str]:
    held = str(world.save()["inputs"])
    return [t for t in ("steer 100", "steer 200") if t in held]


@pytest.mark.parametrize("follow", ["", "Nimble"], ids=["her own", "another hull followed"])
def test_truth_7_998_an_old_checkpoint_at_the_same_tick_is_not_the_new_saves(
    tmp_path, monkeypatch, follow
):
    """My reader's must: two games from one beginning, at one tick and with as many orders. The
    second is saved over the first, and its checkpoint's place is refused it (as a death
    between the two moves leaves it): the first game was loaded, and nothing said. Aboard another
    hull the orders are in her log and not the game's first."""
    game = replay.save_to_file(_ordered("steer 100", follow), tmp_path / "game.json")
    old = (tmp_path / "game.checkpoint").read_bytes()
    moved = os.replace

    def refused(a, b):
        if str(b).endswith(".checkpoint"):
            raise PermissionError(errno.EACCES, os.strerror(errno.EACCES))
        return moved(a, b)

    second = _ordered("steer 200", follow)
    with monkeypatch.context() as m:
        m.setattr(os, "replace", refused)
        replay.save_to_file(second, game)  # the save stands, and is said to be written
    assert (tmp_path / "game.checkpoint").read_bytes() == old
    assert sorted(p.name for p in tmp_path.iterdir()) == ["game.checkpoint", "game.json"]
    loaded, report = replay.load_report(game, ship_factory)
    assert _steered(loaded) == ["steer 200"] and report.how == "replay"
    assert any("another game's, saved at the same tick" in w for w in report.words), report.words
    assert [str(e) for e in loaded.log] == [str(e) for e in second.log]


@pytest.mark.parametrize("wrong", [RecursionError, MemoryError, RuntimeError])
def test_truth_7_998_a_checkpoint_that_cannot_be_taken_does_not_lose_the_save(
    tmp_path, monkeypatch, wrong
):
    """My reader's must: whatever goes wrong in the taking, the save is written alone, and no
    older game's checkpoint is left beside it."""
    world = _game(60)
    game = replay.save_to_file(world, tmp_path / "game.json")
    world.run(60)

    def fails(_world):
        raise wrong("in the taking")

    monkeypatch.setattr(replay, "checkpoint_bytes", fails)
    replay.save_to_file(world, game)
    assert [p.name for p in tmp_path.iterdir()] == ["game.json"]
    assert replay.load_file(game)["end_tick"] == 120


def test_truth_7_998_a_place_refused_the_checkpoint_does_not_lose_the_save(tmp_path):
    """My reader's must: the checkpoint's name is a folder here, and no file can be put there."""
    world = _game(60)
    game = replay.save_to_file(world, tmp_path / "game.json", checkpoint=False)
    (tmp_path / "game.checkpoint").mkdir()
    (tmp_path / "game.checkpoint" / "something").write_text("kept")
    world.run(60)
    replay.save_to_file(world, game)
    assert replay.load_file(game)["end_tick"] == 120
    assert sorted(p.name for p in tmp_path.iterdir()) == ["game.checkpoint", "game.json"]


def test_truth_7_998_the_old_files_permissions_are_kept(tmp_path):
    game = tmp_path / "game.json"
    game.write_text("old")
    game.chmod(0o640)
    before = game.stat().st_mode
    replay.save_to_file(_game(5), game, checkpoint=False)
    assert game.stat().st_mode == before and game.read_text().startswith("{")
