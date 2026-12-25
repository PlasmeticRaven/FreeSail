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
from typing import Any

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from tests.test_crews import hove_to_world

ROOT = Path(__file__).resolve().parents[1]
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
second = folder / sys.argv[6]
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
if where == "take":  # as the checkpoint is taken in memory, before a byte of it is written
    replay.checkpoint_bytes = lambda *_a, **_k: os._exit(died)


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
    if where == "move":
        count[0] += 1
        if count[0] == nth:
            os._exit(died)
    return real_replace(*a, **k)


io.open = builtins.open = opened
os.replace = moved
replay.save_to_file(world, second)
"""


def _dies(folder: Path, where: str, nth: int, second: str = "game.json") -> None:
    root = Path(__file__).resolve().parents[1]
    done = subprocess.run(
        [sys.executable, "-c", CHILD, str(folder), where, str(nth), PASSAGE, str(DIED), second],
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


def _fills(monkeypatch, folder: Path, nth: int, on: bool = False):
    """A disk with no room for the `nth` file opened in the folder to be written (nor, with
    `on`, for any after it): half of it goes in, and then no more."""
    real_open, count = io.open, [0]

    class Filling:
        def __init__(self, f):
            self.f = f

        def __enter__(self):
            return self

        def __exit__(self, *_):
            self.f.close()

        def write(self, data):
            self.f.write(data[: len(data) // 2])
            raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))

    def full(file, mode="r", *a, **k):
        f = real_open(file, mode, *a, **k)
        if not isinstance(file, int) and Path(file).parent == folder and "w" in mode:
            count[0] += 1
            if count[0] == nth or (on and count[0] > nth):
                return Filling(f)
        return f

    monkeypatch.setattr(io, "open", full)
    monkeypatch.setattr("builtins.open", full)


def test_truth_7_998_a_disk_that_fills_in_the_save_leaves_the_old_one_whole(tmp_path, monkeypatch):
    world = _game(60)
    game = replay.save_to_file(world, tmp_path / "game.json")
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    assert set(before) == {"game.json", "game.checkpoint"}
    world.run(60)
    with monkeypatch.context() as m:
        _fills(m, tmp_path, 1)
        with pytest.raises(OSError):
            replay.save_to_file(world, game)
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before


def test_truth_7_998_a_stations_save_whose_checkpoint_fills_the_disk_is_told_as_saved(
    tmp_path, monkeypatch
):
    """Carried fault 310: at the desk's own saver, by which a station leaves, the save was whole and
    the player was told that the game could not be saved."""
    from freesail.agents.remote import _save_in

    world, said = _game(60), []
    with monkeypatch.context() as m:
        _fills(m, tmp_path, 2, on=True)
        path = _save_in(tmp_path, said.append, world, "the watcher stood down")
    assert [p.name for p in tmp_path.iterdir()] == [Path(path).name]
    (line,) = said
    assert line.startswith(f"FreeSail: saved to {path} (the watcher stood down)")
    assert line.endswith("There was no room for its checkpoint, so it will be slower to load.")
    loaded, report = replay.load_report(path, ship_factory)
    assert report.how == "replay" and loaded.log.digest() == world.log.digest()


@pytest.mark.parametrize("over", [False, True], ids=["a new name", "over an older game"])
def test_truth_7_998_a_disk_that_fills_in_the_checkpoint_leaves_the_new_save_alone(
    over, tmp_path, monkeypatch
):
    """The lead's word of 22 December: the save is what is owed, and it is said that it stands
    alone. An older save's checkpoint is not left beside it."""
    world = _game(60)
    game = tmp_path / "game.json"
    if over:
        replay.save_to_file(world, game)
        world.run(60)
    with monkeypatch.context() as m:
        _fills(m, tmp_path, 2, on=True)
        path, said = replay.save_and_say(world, game)
    assert path == game
    assert said == "There was no room for its checkpoint, so it will be slower to load."
    assert [p.name for p in tmp_path.iterdir()] == ["game.json"]
    loaded, report = replay.load_report(game, ship_factory)
    assert report.how == "replay" and loaded.log.digest() == world.log.digest()


@pytest.mark.parametrize(
    "door",
    ["the page", "the console", "the scripted watcher", "the agents", "a seat", "the runner"],
)
def test_truth_7_998_every_door_says_when_the_save_stands_alone(
    door, tmp_path, monkeypatch, capsys
):
    """One sentence at every door that says "Saved to ...", and nothing of it when the
    checkpoint is there. The page's and the console's are asked as a player asks."""
    from types import SimpleNamespace

    from freesail.agents import remote, repl
    from freesail.ui import console, server
    from freesail.ui.places import Places

    def says() -> str:
        w = _game(5)
        kept: list[str] = []
        desk = SimpleNamespace(saves_dir=tmp_path, say=kept.append)
        if door == "the page":
            driver = server.Driver(w)
            driver.places = Places(tmp_path)
            line = driver.save("kept")
            assert "checkpoint" not in line.text  # the ship's log, which her stations read
            return f"{line.text} {line.data.get('alone', '')}".strip()
        if door == "the console":
            shell = console.Console(w)
            shell._print = kept.append
            shell.handle_line(f"save {tmp_path / 'kept.json'}")
        elif door == "the scripted watcher":
            out = io.StringIO()
            h = console.station_watcher(w, "fake", out=out)
            with monkeypatch.context() as m:
                m.chdir(tmp_path)  # it saves where the game was started
                h.save_fn(w, "why")
            return out.getvalue()
        elif door == "the agents":
            remote.Desk._default_save(desk, w, "why")
        elif door == "a seat":
            remote.Desk._saver(desk, SimpleNamespace(saves=[]))(w, "why")
        else:
            repl._save_fn(str(tmp_path / "kept.json"))(w, "why")
            said = capsys.readouterr()
            assert not said.out  # what the model may be served
            return said.err
        return " ".join(kept)

    whole = says()
    assert "checkpoint" not in whole
    assert "aved to" in whole or door == "the runner"  # which says nothing when all is well

    def fails(_world):
        raise RecursionError("in the taking")

    monkeypatch.setattr(replay, "checkpoint_bytes", fails)
    alone = says()
    words = "Its checkpoint could not be written, so it will be slower to load."
    assert "aved to" in alone and alone.strip().endswith(words), alone


def test_truth_7_998_the_older_pairs_room_is_used_when_the_new_save_is_in(tmp_path, monkeypatch):
    """Room for the save and not for both pairs at once: the save goes in, the older
    checkpoint goes, and in its room the new one is written."""
    world = _game(60)
    game = replay.save_to_file(world, tmp_path / "game.json")
    world.run(60)
    with monkeypatch.context() as m:
        _fills(m, tmp_path, 2)  # the third has the room of the older pair
        assert replay.save_and_say(world, game) == (game, "")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["game.checkpoint", "game.json"]
    loaded, report = replay.load_report(game, ship_factory)
    assert report.how == "checkpoint" and loaded.clock.tick == 120


def test_truth_7_998_an_older_pair_is_kept_where_the_new_save_would_not_load(tmp_path, monkeypatch):
    """A game with an officer's transcript from an older build, which this build replays only
    when asked: with no room for its checkpoint the older pair stands, and it is said. Under a
    new name there is nothing to keep: the save is written, and what it wants is said."""
    kept = ROOT / "tests/fixtures/saves/m5c-c-37d-officer-tick5400.json"
    world, report = replay.load_report(kept, ship_factory)
    assert report.how == "checkpoint"
    game = replay.save_to_file(world, tmp_path / "game.json")
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    world.run(5)
    with monkeypatch.context() as m:
        _fills(m, tmp_path, 2, on=True)
        with pytest.raises(OSError) as refused:
            replay.save_to_file(world, game)
    assert refused.value.strerror == (
        "there was no room for its checkpoint, and without it this game would not load unasked; "
        "the older save stands"
    )
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before
    with monkeypatch.context() as m:
        _fills(m, tmp_path, 2, on=True)
        path, said = replay.save_and_say(world, tmp_path / "new.json")
    assert path.exists() and said == (
        "There was no room for its checkpoint. It will load only by a replay you ask for, and may "
        f'not come back as you played it: add --load "{path}" --replay-anyway to the line that '
        "starts the game."
    )
    with pytest.raises(replay.ReplayRefused):
        replay.load_report(path, ship_factory)
    assert replay.load_report(path, ship_factory, replay_anyway=True)[0].clock.tick == 5405


@pytest.mark.parametrize("where", ["write", "take"], ids=["in the writing", "in the taking"])
def test_truth_7_998_a_new_names_save_is_in_before_its_checkpoint_is_begun(where, tmp_path):
    """A death in the checkpoint of a game saved under a new name loses nothing of the save."""
    folder = tmp_path.resolve()
    _dies(folder, where, 2, "new.json")
    assert not (folder / "new.checkpoint").exists()
    world, report = replay.load_report(folder / "new.json", ship_factory)
    assert world.clock.tick == 120 and report.how == "replay"


def test_truth_7_998_a_checkpoint_of_before_the_digest_is_another_builds(tmp_path):
    """The silent swap on the first save over an older build's: a checkpoint with no digest is
    its save's where one build wrote both, and else is passed over, and that is said."""
    import gzip

    def undigested(cp: Path, build: dict | None) -> None:
        with gzip.open(cp, "rb") as f:
            header, body = json.loads(f.readline()), f.read()
        header.pop("save", None)
        header["build"] = build or header["build"]
        with gzip.open(cp, "wb") as f:
            f.write(json.dumps(header).encode() + b"\n" + body)

    game = replay.save_to_file(_ordered("steer 100"), tmp_path / "game.json")
    old = tmp_path / "game.checkpoint"
    undigested(old, None)
    assert replay.load_report(game, ship_factory)[1].how == "checkpoint"  # a true pair
    undigested(old, {"name": "m6", "rules": "0" * 16})
    left = old.read_bytes()
    replay.save_to_file(_ordered("steer 200"), game)
    old.write_bytes(left)  # as a death between the two moves leaves it
    loaded, report = replay.load_report(game, ship_factory)
    assert _steered(loaded) == ["steer 200"] and report.how == "replay"
    assert any("another build wrote it, and not with this save" in w for w in report.words)


@pytest.mark.parametrize("over", [False, True], ids=["a new name", "over an older game"])
def test_truth_7_998_each_file_is_sent_to_the_disk_before_it_is_moved(over, tmp_path, monkeypatch):
    game = tmp_path / "game.json"
    if over:
        replay.save_to_file(_game(5), game)
    did: list[tuple[str, int]] = []
    sync, move = os.fsync, os.replace

    def synced(fd):
        did.append(("sent", os.fstat(fd).st_ino))
        return sync(fd)

    def moved(a, b):
        did.append(("moved", os.stat(a).st_ino))
        return move(a, b)

    monkeypatch.setattr(os, "fsync", synced)
    monkeypatch.setattr(os, "replace", moved)
    replay.save_to_file(_game(10), game)
    moves = [n for n, (what, _) in enumerate(did) if what == "moved"]
    assert len(moves) == 2
    for n in moves:
        assert ("sent", did[n][1]) in did[:n]
    if over:  # both on the disk before the first is moved
        assert moves == [2, 3]


def test_truth_7_998_what_a_file_system_will_not_do_costs_no_save(tmp_path, monkeypatch):
    """One that has no sending to the disk, and one that keeps no permissions."""
    game = replay.save_to_file(_game(5), tmp_path / "game.json")

    def will_not(code):
        def fails(*_a, **_k):
            raise OSError(code, os.strerror(code))

        return fails

    for name, code in (("fsync", errno.EINVAL), ("fsync", errno.ENOTSUP), ("chmod", errno.EPERM)):
        with monkeypatch.context() as m:
            m.setattr(os, name, will_not(code))
            world = _game(10)
            assert replay.save_and_say(world, game) == (game, ""), (name, code)
        assert replay.load_report(game, ship_factory)[1].how == "checkpoint"
    before = game.read_bytes()
    with monkeypatch.context() as m:
        m.setattr(os, "fsync", will_not(errno.EIO))  # the disk itself failing is no such thing
        with pytest.raises(OSError):
            replay.save_to_file(_game(20), game)
    assert game.read_bytes() == before


def test_truth_7_998_a_refused_move_is_tried_again_and_not_for_ever(tmp_path, monkeypatch):
    game = replay.save_to_file(_game(5), tmp_path / "game.json")
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    move, tried, waited, codes = os.replace, [0], [], [errno.EACCES]

    def held(times):
        tried[0] = 0

        def moved(a, b):
            tried[0] += 1
            if tried[0] <= times:
                raise OSError(codes[0], os.strerror(codes[0]))
            return move(a, b)

        return moved

    monkeypatch.setattr(replay.time, "sleep", waited.append)
    monkeypatch.setattr(os, "replace", held(10**6))
    with pytest.raises(PermissionError):
        replay.save_to_file(_game(10), game)
    assert 1 < tried[0] <= 10 and 0.5 <= sum(waited) <= 2.0
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before
    codes = [errno.EINVAL]  # another refusal, as Windows has for a file mapped
    monkeypatch.setattr(os, "replace", held(2))
    assert replay.save_and_say(_game(15), game) == (game, "")
    codes = [errno.ENOSPC]  # and no room, which waiting does not make
    monkeypatch.setattr(os, "replace", held(1))
    with pytest.raises(OSError, match="space"):
        replay.save_to_file(_game(10), game, checkpoint=False)
    assert tried[0] == 1
    codes = [errno.EACCES]
    monkeypatch.setattr(os, "replace", held(2))  # a scanner lets go of it
    assert replay.save_and_say(_game(10), game) == (game, "")
    assert replay.load_file(game)["end_tick"] == 10


def test_truth_7_998_a_save_that_may_not_be_written_is_refused_and_stands(tmp_path, monkeypatch):
    game = replay.save_to_file(_game(5), tmp_path / "game.json")
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    may = os.access
    # the tests may run as a user no permission stops: the system's answer is given for it
    monkeypatch.setattr(
        os, "access", lambda p, mode, **k: Path(p) != game.resolve() and may(p, mode, **k)
    )
    with pytest.raises(PermissionError):
        replay.save_to_file(_game(10), game)
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before


def test_truth_7_998_only_the_games_own_leavings_are_cleared(tmp_path):
    """What a death left beside a save, a day old, goes at the next save there; a young one may
    be a save under way; and nothing else of the player's is touched, however like."""
    old, young = ".freesail-0123456789ab.part", ".freesail-ba9876543210.part"
    theirs = [
        "notes.part",
        ".part",
        ".freesail-0123456789ab.part.txt",
        "freesail-0123456789ab.part",
        ".freesail-0123456789CD.part",  # (its own digits: Windows has capitals alike)
        ".freesail-0123.part",
        ".0123456789ab.part",
        "game.old.json",
    ]
    for name in (old, young, *theirs):
        (tmp_path / name).write_text("kept")
        if name != young:
            os.utime(tmp_path / name, (1e9, 1e9))
    folder = tmp_path / ".freesail-aaaaaaaaaaaa.part"
    folder.mkdir()
    os.utime(folder, (1e9, 1e9))
    replay.save_to_file(_game(5), tmp_path / "game.json")
    assert {p.name for p in tmp_path.iterdir()} == {
        young, *theirs, folder.name, "game.json", "game.checkpoint"
    }  # fmt: skip
    assert all((tmp_path / name).read_text() == "kept" for name in (young, *theirs))


def test_truth_7_998_the_console_says_it_could_not_save_and_goes_on(tmp_path):
    from freesail.ui import console

    shell, kept = console.Console(_game(5)), []
    shell._print = kept.append
    shell.handle_line(f"save {tmp_path}")  # a folder
    assert kept == [f"Could not write {tmp_path}: {os.strerror(errno.EISDIR)}."]
    shell.handle_line("tick 5")
    assert shell.world.clock.tick == 10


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

    def held(self, missing_ok=False):
        if str(self).endswith(".checkpoint"):
            raise PermissionError(errno.EACCES, os.strerror(errno.EACCES))
        return unlink(self, missing_ok=missing_ok)

    second, unlink = _ordered("steer 200", follow), Path.unlink
    with monkeypatch.context() as m:
        m.setattr(os, "replace", refused)
        m.setattr(Path, "unlink", held)  # nor can the old one be taken away
        m.setattr(replay.time, "sleep", lambda _s: None)
        assert replay.save_and_say(second, game) == (game, replay.NOT_MADE)
    assert (tmp_path / "game.checkpoint").read_bytes() == old
    assert sorted(p.name for p in tmp_path.iterdir()) == ["game.checkpoint", "game.json"]
    loaded, report = replay.load_report(game, ship_factory)
    assert _steered(loaded) == ["steer 200"] and report.how == "replay"
    assert any("it was not written with this save" in w for w in report.words), report.words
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


def test_truth_7_998_no_older_save_is_said_to_stand_where_it_was_written_over(
    tmp_path, monkeypatch
):
    """The lead's reader's: in a folder that takes no new file the save goes in where it
    stands. If its checkpoint then fails, there is no older save to keep."""
    kept = ROOT / "tests/fixtures/saves/m5c-c-37d-officer-tick5400.json"
    world, _report = replay.load_report(kept, ship_factory)
    game = replay.save_to_file(world, tmp_path / "game.json")
    world.run(5)
    touch = Path.touch

    def no_new_file(self, *a, **k):
        if self.parent == tmp_path.resolve() and not self.exists():
            raise PermissionError(errno.EACCES, os.strerror(errno.EACCES))
        return touch(self, *a, **k)

    def fails(_world):
        raise RecursionError("in the taking")

    monkeypatch.setattr(Path, "touch", no_new_file)
    monkeypatch.setattr(replay, "checkpoint_bytes", fails)
    assert replay.save_and_say(world, game) == (
        game,
        "Its checkpoint could not be written. It will load only by a replay you ask for, and may "
        f'not come back as you played it: add --load "{game}" --replay-anyway to the line that '
        "starts the game.",
    )
    assert replay.load_file(game)["end_tick"] == 5405


def _of_an_older_build():
    """A game with an officer's transcript from an older build, replayed only when asked."""
    kept = ROOT / "tests/fixtures/saves/m5c-c-37d-officer-tick5400.json"
    return replay.load_report(kept, ship_factory)[0]


def test_truth_7_998_what_the_line_says_to_add_starts_the_game(tmp_path, monkeypatch):
    """The lead's reader's: the sentence left out the save's file, and could not be followed.
    What stands in it, as printed, is put to the game's own command line; the folder's name has
    a space in it."""
    import re
    import shlex

    from freesail.ui.server import prepare_game, server_parser

    folder = tmp_path / "my games"
    folder.mkdir()
    with monkeypatch.context() as m:
        _fills(m, folder, 2, on=True)
        path, said = replay.save_and_say(_of_an_older_build(), folder / "kept.json")
    (typed,) = re.findall(r"add (--load .* --replay-anyway) to the line that starts the game", said)
    args = server_parser().parse_args(shlex.split(typed))
    world = prepare_game(args, say=lambda _line: None)
    assert world.clock.tick == 5400 and world.load_report.anyway
    monkeypatch.chdir(tmp_path)
    for name in ("kept", "kept.json"):  # and a save named so that there is none
        with pytest.raises(SystemExit) as stopped:
            prepare_game(server_parser().parse_args(["--load", name]), say=lambda _line: None)
        assert str(stopped.value) == (
            f"No such save was found: {tmp_path / name}. Say the save's file by its whole name, "
            "its folder and its .json with it."
        )


def test_truth_7_998_why_a_save_was_refused_is_not_told_the_ship(tmp_path, monkeypatch):
    """The page's line in the ship's log is that it was not written; why, and that the older
    save stands, is beside it for the player."""
    from freesail.ui import server
    from freesail.ui.places import Places

    driver = server.Driver(_of_an_older_build())
    driver.places = Places(tmp_path)
    assert driver.save("kept").kind == "driver.saved"

    def fails(_world):
        raise RecursionError("in the taking")

    monkeypatch.setattr(replay, "checkpoint_bytes", fails)
    line = driver.save("kept")
    assert line.kind == "driver.refused"
    assert line.text.startswith("Could not write ") and line.text.endswith("kept.json.")
    assert "checkpoint" not in line.text and "unasked" not in line.text
    assert line.data["alone"] == (
        "Its checkpoint could not be written, and without it this game would not load unasked; "
        "the older save stands."
    )


def test_truth_7_998_the_page_adds_to_the_line_what_the_ships_log_is_not_told():
    """The page's log shows the line's `alone` after its words."""
    source = (ROOT / "client" / "log.js").read_text(encoding="utf-8")
    assert (
        'text.textContent = e.text + (e.data && e.data.alone ? " " + e.data.alone : "")' in source
    )


@pytest.mark.parametrize("follow", ["", "Nimble"], ids=["her own", "another hull followed"])
def test_truth_7_998_a_checkpoint_with_no_digest_is_known_by_its_log(follow, tmp_path):
    """The lead's reader's: of two games from one beginning, saved by one build at one tick with
    as many orders, one's checkpoint from before the digest was loaded for the other."""
    import gzip

    games = [
        replay.save_to_file(_ordered(text, follow), tmp_path / f"{n}.json")
        for n, text in enumerate(("steer 100", "steer 200"))
    ]
    for game in games:
        cp = game.with_suffix(".checkpoint")
        with gzip.open(cp, "rb") as f:
            header, body = json.loads(f.readline()), f.read()
        header.pop("save")
        with gzip.open(cp, "wb") as f:
            f.write(json.dumps(header).encode() + b"\n" + body)
        assert replay.load_report(game, ship_factory)[1].how == "checkpoint"  # a true pair
    first, second = games
    first.with_suffix(".checkpoint").write_bytes(second.with_suffix(".checkpoint").read_bytes())
    loaded, report = replay.load_report(first, ship_factory)
    assert _steered(loaded) == ["steer 100"] and report.how == "replay", report.words


def test_truth_7_998_the_old_files_permissions_are_kept(tmp_path):
    game = tmp_path / "game.json"
    game.write_text("old")
    game.chmod(0o640)
    before = game.stat().st_mode
    replay.save_to_file(_game(5), game, checkpoint=False)
    assert game.stat().st_mode == before and game.read_text().startswith("{")


def test_truth_7_998_a_save_that_fails_at_the_seconds_end_is_named(tmp_path, monkeypatch, capsys):
    """Asked in the middle of a second it is written at the end of it, and where that failed whoever
    ran the game was told of an error and not of what."""
    w = hove_to_world()
    path, whole = tmp_path / "the game.json", World._second

    def asks(self: World) -> None:
        whole(self)
        if self.is_followed:
            replay.save_to_file(self, path)

    def no_room(*_a: Any, **_k: Any) -> Any:
        raise OSError("no space left on device")

    monkeypatch.setattr(World, "_second", asks)
    monkeypatch.setattr(replay, "_saved", no_room)
    w.run(1)
    said = capsys.readouterr().err
    assert f"Not done at the second's end: the save {path}: OSError: no space left" in said
    assert w.fault is None and w.clock.tick == 1
