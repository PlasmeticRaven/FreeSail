"""Save to disk and rebuild a world by replaying its order journal.

A save is not a snapshot. It is the seed, the scenario, a reference to the
ship, and the list of (tick, actor, order). Replaying it re-runs the
simulation and must produce an identical log; `tests/test_replay.py` holds
the engine to that.

Since package 29 a save also holds its `inputs` (`World.inputs`): every order in the
order it was given, refused and queries too, and the lines a driver wrote, so that a
replay at any tick of a played day reproduces the log a player watched, refusals and all.
A save without them replays its journal, as before.

**The checkpoint** (package 33a; the cold review's item 6). The journal stays the
definition of a save; a checkpoint is a shortcut written beside it: the world's whole
state at the save's tick (the ship's parts and dynamics, the crew, the routine, the
runner's instances mid-way, the standing book with its rules' state, the weather and the
sea, the reckoning, the agents' journals and turns, the rng streams' states, the log),
which `load` reads in a fraction of a second where a replay of a four-day passage takes
minutes. It is written by `save_to_file` beside the JSON (`<name>.checkpoint`) and read
by `load`, which takes it only when it belongs to the save beside it (the same seed,
end tick and journal) and its log's digest is the one it was written with, and replays
the journal otherwise; `tests/test_checkpoint.py` proves that a world loaded from the
checkpoint and a world replayed to the same tick carry on to the same digest for a
watch. The state is Python's pickle of the object graph with the hooks that do not
pickle left out (the ship's stepper and order handler, the chart's shared tiles, the
log's subscribers, an agent's live door) and put back at the load; it is read through
an unpickler that admits an exact list of the classes and functions the game's own
checkpoints hold (`core/checkpoint_names.py`) and nothing else, so that loading a
checkpoint from elsewhere calls nothing but the game's own constructors of its state
(package 115, part B: before it the list admitted whole modules, and a hand-made
checkpoint could call a function of the operating system).

**The build's stamp and the load's rule** (package 37d; the review of gate 5c's
playtests, sections 6 and 9). A save and its checkpoint's header say which build wrote
them (`"build": {"name", "rules"}`, `core.world.build_stamp`), and a save says every
build its game was played under (`"builds"`). A save is exact from its checkpoint, and a
replay is promised only on the build that wrote it: `load_report` says which road it took
and why a checkpoint was not taken (none beside the save; not this save's; could not be
read, with the error's words, whatever the error), and `check_replay` refuses to replay
another build's game with a station's transcript in it (`ReplayRefused`, in plain words)
unless it is asked to (`replay_anyway`; `--replay-anyway` at every door). A checkpoint is
a picture of the program's own objects, so every new field on a class it holds has a
plain class default, and `tests/fixtures/saves/` keeps old checkpoints as tests.
"""

from __future__ import annotations

import contextlib
import copy as copy_mod
import errno
import gzip
import hashlib
import io
import json
import math
import os
import pickle
import re
import shutil
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from freesail.agents.harness import Playback, note_parting
from freesail.core import acts as acts_mod
from freesail.core import left_out
from freesail.core.fault import fault_of
from freesail.core.note_books import OldNotes
from freesail.core.world import (
    SAVE_FORMAT,
    Scenario,
    World,
    build_stamp,
    build_words,
    system_stamp,
)

ShipFactory = Callable[[dict[str, Any], Scenario], Any]

CHECKPOINT_FORMAT = 1
CHECKPOINT_SUFFIX = ".checkpoint"
# A save or a checkpoint not yet put in its place (`put_in_place`), beside it: a name of the
# game's own that no other file has, so that one left by a death can be known and cleared.
PART = re.compile(r"\.freesail-[0-9a-f]{12}\.part")
PART_KEPT_S = 24 * 3600.0  # one older than this is no save under way
# What a file system answers that has no sending to the disk to give.
NO_SENDING = {getattr(errno, name, None) for name in ("EINVAL", "ENOTSUP", "EOPNOTSUPP", "ENOSYS")}
NO_SPACE = {getattr(errno, name, None) for name in ("ENOSPC", "EDQUOT")}
# A move refused is tried again: on Windows a scanner or a folder kept elsewhere holds a new
# file open for a moment (JUDGEMENT: five times in a second).
MOVE_TRIES, MOVE_WAIT_S = 5, 0.25


def checkpoint_path(path: str | Path) -> Path:
    """The checkpoint beside a save: `day.json` has `day.checkpoint`."""
    return Path(path).with_suffix(CHECKPOINT_SUFFIX)


def _place_beside(path: Path) -> tuple[Path, Path]:
    """Where a file is written, and the name it is then put in place under: a new name beside
    it, or the file itself where nothing can be put in its place."""
    if path.is_dir():
        raise IsADirectoryError(errno.EISDIR, os.strerror(errno.EISDIR), str(path))
    if path.exists() and not path.is_file():
        return path, path  # a pipe or a device
    p = Path(os.path.realpath(path))  # the file a link points to is the one written
    if p.exists() and not os.access(p, os.W_OK):
        raise PermissionError(errno.EACCES, os.strerror(errno.EACCES), str(p))
    new = p.with_name(f".freesail-{uuid.uuid4().hex[:12]}.part")
    try:
        new.touch(exist_ok=False)
    except PermissionError:
        if not p.exists():
            raise
        return p, p  # a folder that takes no new file: written where it stands
    if p.exists():
        with contextlib.suppress(OSError):  # a courtesy: the game is not lost for it
            shutil.copymode(p, new)
    return new, p


def _written(path: Path, held: bytes) -> tuple[Path, Path]:
    """`held` on the disk beside `path` (`_place_beside`), and nothing left where it cannot
    be."""
    new, p = _place_beside(path)
    try:
        new.write_bytes(held)
        if new != p:
            with new.open("rb+") as f:
                try:
                    os.fsync(f.fileno())
                except OSError as e:
                    if e.errno not in NO_SENDING:
                        raise
    except OSError:
        _cleared(new, p)
        raise
    return new, p


def _cleared(new: Path, p: Path) -> None:
    if new != p:
        with contextlib.suppress(OSError):
            new.unlink(missing_ok=True)


def _moved(new: Path, p: Path) -> None:
    """The one move; tried again where it is refused, and nothing left beside where it is not
    made."""
    if new == p:
        return
    try:
        for again in range(MOVE_TRIES, 0, -1):
            try:
                os.replace(new, p)
                return
            except OSError as e:  # on Windows a file held or mapped is refused in several ways
                if again == 1 or e.errno in NO_SPACE:
                    raise
                time.sleep(MOVE_WAIT_S)
    finally:
        _cleared(new, p)


def put_in_place(path: Path, held: bytes) -> None:
    """A file written beside its name and put in place in one move (carried fault 162: a save
    was written where it stood, and the server's death in the middle of it left half a file
    and no older one). Cut short before the move, the file of before stands as it was."""
    _moved(*_written(path, held))


def _clear_old_parts(folder: Path) -> None:
    """The game's own files a death left beside its saves, a day old: each as big as a save or
    its checkpoint. Told by the whole of their name (`PART`), so nothing else is touched."""
    with contextlib.suppress(OSError):
        for old in folder.iterdir():
            if PART.fullmatch(old.name) and not old.is_symlink() and old.is_file():
                with contextlib.suppress(OSError):
                    if time.time() - old.stat().st_mtime > PART_KEPT_S:
                        old.unlink()


# What every door says after "Saved to ..." where the save stands alone, by why.
NO_ROOM = "There was no room for its checkpoint, so it will be slower to load."
NOT_MADE = "Its checkpoint could not be written, so it will be slower to load."
# (what else is true of it, that it is of the last whole second, the door says: `fault.saved_words`)
STOPPED = "A stopped game has no checkpoint, so it will be slower to load."
HALF_A_SECOND = (
    "It was made in the middle of a second and has no checkpoint, so it will be slower to load."
)
# where a game made so has its checkpoint all the same, having no other road
# (the lead's reader's words, at the save and at the load)
A_SECOND_SHORT = (
    "It was made in the middle of a second. What the other ships had still to do in that second "
    "(a bell, a heave of the log, a standing order due then) is not in it, and the game loaded "
    "goes on without it."
)
# and where this build would not replay the game in it unasked (`check_replay`)
# (`save`, its whole path, as the line that starts the game wants it)
WANTS_ASKING = (
    "It will load only by a replay you ask for, and may not come back as you played it: add "
    '--load "{save}" --replay-anyway to the line that starts the game.'
)
# the refusal, where that would have cost the older save its place; after "Could not write ...:"
OLD_KEPT = "{why}, and without it this game would not load unasked; the older save stands"


def save_and_say(
    world: World,
    path: str | Path,
    checkpoint: bool = True,
    beside: dict[str, Any] | None = None,
) -> tuple[Path, str]:
    """Write the save (the journal, the definition; `beside` is a door's own note in it) and
    beside it the checkpoint (the shortcut). Returns the save's path, and what the player is
    told where a checkpoint was asked for and there is none, or it is a second short ("" else).

    The save is what is owed. A checkpoint that cannot be taken (a rule holding something that
    will not pickle, or whatever else goes wrong in the taking), that finds no room or whose
    place refuses it is left out, and the save stands alone; but over an older save, where this
    build would not replay the new one, the older pair is kept and the save refused.

    Nor is one taken in the middle of the World's second, as where a station stands down in its
    own turn: the ships whose part of it is still to come would go on without it, and the game
    loaded was not the one played. Its replay is. (A game this build would not replay unasked has
    its checkpoint all the same, for it has no other road.)

    Over an older save the two are written before either is moved, where there is room, and the
    save is moved first, so that a death between the moves leaves a checkpoint the loader knows
    was not written with the save (`matches`). Under a new name there is nothing to keep, and
    the save is in its place before the checkpoint is taken."""
    from freesail.world.hulls import at_rest

    with at_rest(world) as game:  # a station's door hands over its hull (carried fault 223)
        path, said = _saved(game, Path(path), checkpoint, beside)
        if checkpoint and not said and game.__dict__.get("_in_a_second"):
            said = A_SECOND_SHORT
        return path, said


def _saved(
    world: World, path: Path, checkpoint: bool, beside: dict[str, Any] | None
) -> tuple[Path, str]:
    cp = checkpoint_path(path)
    over = path.exists() or cp.exists()
    _clear_old_parts(path.parent)
    saved = world.save() | (beside or {})
    held = json.dumps(saved, indent=2).encode("utf-8")
    if not over:
        put_in_place(path, held)
    taken: bytes | None = None
    said = ""
    if checkpoint and world.__dict__.get("_in_a_second") and _replays(held):
        said = HALF_A_SECOND
    elif checkpoint:
        try:
            taken = _checkpoint_file(world, saved)
        except PartWay:  # stopped by a fault: the save is of its last whole second
            said = STOPPED
        except Exception:  # noqa: BLE001  (whatever goes wrong, the save is written)
            said = NOT_MADE
    if not over:
        if taken is not None:
            said = _put_beside(cp, taken)
        return path, _alone(said, held, path)
    new = _written(path, held)
    shortcut = None
    if taken is not None:
        try:
            shortcut = _written(cp, taken)
        except OSError as e:
            said = _why_alone(e)
    # (a save written where it stands, in a folder that takes no new file, has no older one)
    if said and new[0] != new[1] and path.is_file() and not _replays(held):
        _cleared(*new)
        why = said.split(", so")[0]
        raise OSError(
            errno.ENOSPC if said == NO_ROOM else errno.EACCES,
            OLD_KEPT.format(why=why[0].lower() + why[1:]),
            str(path),
        )
    try:
        _moved(*new)
    except OSError:
        if shortcut is not None:
            _cleared(*shortcut)
        raise
    if not checkpoint:
        return path, ""
    if shortcut is not None:
        try:
            _moved(*shortcut)
            return path, ""
        except OSError as e:
            said = _why_alone(e)
    with contextlib.suppress(OSError):
        cp.unlink(missing_ok=True)  # an older save's, and no use to this one
    if taken is not None and said == NO_ROOM:  # the older pair's room is free now
        said = _put_beside(cp, taken)
    return path, _alone(said, held, path)


def _put_beside(cp: Path, taken: bytes) -> str:
    """The checkpoint put in its place; why it is not ("" when it is)."""
    try:
        put_in_place(cp, taken)
    except OSError as e:
        return _why_alone(e)
    return ""


def _alone(said: str, held: bytes, path: Path) -> str:
    """What the player is told of a save with no checkpoint ("" where it has one)."""
    if not said or _replays(held):
        return said
    return f"{said.split(', so')[0]}. {WANTS_ASKING.format(save=path.resolve())}"


def _why_alone(e: OSError) -> str:
    return NO_ROOM if e.errno in NO_SPACE else NOT_MADE


def _replays(held: bytes) -> bool:
    return replays_unasked(json.loads(held))


def replays_unasked(data: dict[str, Any]) -> bool:
    """Whether this build would replay a save unasked, as its loader judges it."""
    try:
        check_replay(data)
    except ReplayRefused:
        return False
    return True


def save_name(world: Any) -> str:
    """The name a save the game makes of itself is given: by the game's seed, its first ship's,
    whichever hull is asked or current, and its tick."""
    from freesail.world.hulls import world_of

    world = world_of(world)
    first = world.__dict__.get("_own")
    with world.as_hull(first) if first is not None else contextlib.nullcontext():
        return f"freesail-seed{world.seed}-tick{world.clock.tick}.json"


def own_save_path(world: Any, folder: str | Path) -> Path:
    """Where in a folder a save the game makes of itself goes: `save_name`, or the first of
    "...-2", "...-3" that is free, or is this game's, where another game's has the name (carried
    fault 21: two games of one seed left at one tick, and the second was written over the first,
    and nobody told). Told as it is asked for, before the save is written."""
    from freesail.world.hulls import world_of

    first = Path(folder) / save_name(world)
    path, ours, n = first, None, 1
    while os.path.exists(path):  # (a folder that cannot be looked into is for the write to say)
        ours = ours or json.loads(json.dumps(world_of(world).save()))
        try:
            if _all_in(load_file(path), ours, world_of(world)):
                break
        except Exception:  # noqa: BLE001, S110  (whatever is in it, a leaving model hears of none)
            pass  # not understood: not known to be this game's, and let be
        n += 1
        path = first.with_name(f"{first.stem}-{n}.json")
    return path


# How each thing a save holds is asked of, where a file has the name another save would take
# (`_all_in`). One that is not here is not known, and the file is let be: the test of truth 7-1140
# reads the saver's own code (`World.save`, `Harness.save`) and wants a ruling for each it writes.
SAME = "the same in both"
BEGINS = "the beginning of this game's"
HAS = "each of them among this game's"
BY_THE_LOG = "by the ship's log, whose first lines are to be the same"
SAID = "how it stands now, which the orders, the logs, the replies and the journals say"
NOT_THE_GAMES = "of what wrote it, or of how it is read, and nothing of the game"
THE_CLIENTS = "of the client that sat there, which says it anew as it sits, and not the game's"
SAVE_RULINGS = {
    **dict.fromkeys(("format", "seed", "scenario", "ship_ref", "end_tick"), SAME),
    **dict.fromkeys(("world_order_door", "world_order_door_from", "wakes_below_from"), SAME),
    "crewed_settings": SAME,
    **dict.fromkeys(("followed_body", "first_ship_foundered", "id", "name"), SAME),
    **dict.fromkeys(("journal", "inputs", "world_orders", "his_moves"), BEGINS),
    **dict.fromkeys(("left_out", "leavings_kept", "ships_gone", "agent_journals"), BEGINS),
    "chart_marks": HAS,  # the player's pencil, which is in nothing else
    "agents": BEGINS,  # each by its own (`AGENT_RULINGS`)
    **dict.fromkeys(("hulls", "hull_logs"), BEGINS),  # each ship by these again
    **dict.fromkeys(("log_end", "log_marks", "log_ticks"), BY_THE_LOG),
    # (the acts end with what each save writes anew of each station: `acts.saved`; the other three
    # may be changed by an order between two leavings in one second, the clock stopped)
    **dict.fromkeys(("station_acts", "player_in", "player_ship"), SAID),
    **dict.fromkeys(("standing_orders", "stations", "director"), SAID),
    **dict.fromkeys(("engine", "build", "builds", "system"), NOT_THE_GAMES),
    **dict.fromkeys(("sail_salt", "replies_placed"), NOT_THE_GAMES),
}
AGENT_RULINGS = {
    "transcript": BEGINS,
    **dict.fromkeys(("session_kind", "seated_on", "ident", "first_model_name", "first_door"), SAME),
    **dict.fromkeys(("stationed_tick", "stationed_after_orders", "stationed_seq"), SAME),
    **dict.fromkeys(("stationed_after_inputs", "made_after_inputs"), SAME),
    **dict.fromkeys(("station", "state", "state_words", "deck", "seatings", "door_seqs"), SAID),
    **dict.fromkeys(("model_name", "door", "last_sample_tick", "acts"), SAID),
    **dict.fromkeys(("door_note", "stand_by_ends_turn", "door_seal"), THE_CLIENTS),
    **dict.fromkeys(("budget_tokens", "reserve_tokens"), THE_CLIENTS),
}


def _all_in(theirs: dict[str, Any], ours: dict[str, Any], world: World) -> bool:
    """Whether a save has nothing that this game, saved now, has not: it is of the same tick of the
    same game, made as another of its stations left. Everything in it is asked of by its ruling;
    with one that has none, and one from before a save kept its logs' ends, it is not known."""
    ships = {str(b.get("id")): b for k in ("hulls", "hull_logs") for b in ours.get(k) or []}

    def ship_in(block: dict[str, Any], mine: dict[str, Any], hull: Any) -> bool:
        return _log_in(block, hull) and all(
            is_in(k, v, mine.get(k)) for k, v in block.items() if not _let_go(SAVE_RULINGS, k)
        )

    def is_in(key: str, was: Any, now: Any) -> bool:
        if key in ("hulls", "hull_logs"):
            return all(
                ship_in(b, ships.get(str(b["id"]), {}), world.hulls.get(b["id"])) for b in was
            )
        if key == "agents":
            return len(was) <= len(now or []) and all(map(_station_in, was, now or []))
        if key == "agent_journals":
            return all(_begins(book, (now or {}).get(name)) for name, book in was.items())
        return _ruled(SAVE_RULINGS[key], was, now)

    return ship_in(theirs, ours, world.first_hull)


def _let_go(rulings: dict[str, str], key: str) -> bool:
    """Whether a thing's ruling asks nothing more of it; a `KeyError` for one that has none."""
    return rulings[key] in (BY_THE_LOG, SAID, NOT_THE_GAMES, THE_CLIENTS)


def _station_in(was: dict[str, Any], now: dict[str, Any]) -> bool:
    return all(
        _ruled(AGENT_RULINGS[k], v, now.get(k))
        for k, v in was.items()
        if not _let_go(AGENT_RULINGS, k)
    )


def _ruled(how: str, was: Any, now: Any) -> bool:
    if how == HAS:
        return all(x in (now or []) for x in was or [])
    return _begins(was, now) if how == BEGINS else was == now


def _begins(was: Any, now: Any) -> bool:
    return list(now or [])[: len(was or [])] == list(was or [])


def _log_in(block: dict[str, Any], hull: Any) -> bool:
    """Whether a ship's log in a save is the beginning of hers now, by its end; or by its last
    mark, of one made within a second (`log_checks`)."""
    end, marks = block.get("log_end"), block.get("log_marks") or []
    if isinstance(end, dict):
        lines, digest = int(end["lines"]), str(end["digest"])
    elif marks:
        lines, digest = int(marks[-1][0]), str(marks[-1][2])
    else:
        return False
    return hull is not None and len(hull.log) >= lines and hull.log.digest(lines).startswith(digest)


def save_to_file(
    world: World,
    path: str | Path,
    checkpoint: bool = True,
    then: Callable[[World, str], None] | None = None,
    beside: dict[str, Any] | None = None,
    failed: Callable[[OSError], None] | None = None,
    folder: bool = False,
) -> Path:
    """`save_and_say`, for a caller that wants the save's path alone, and for a station's door.
    A game is saved whole whoever asks: handed a hull, as a station aboard a consort holds her
    for its world, it is her World's (carried fault 294).

    Asked in the middle of a second, by a model that leaves by its own reply, it is written when
    the second is whole (`World.when_whole`): a consort's part of it is played within the
    followed ship's, and a save taken there would be of half a second. In a second that breaks
    it is written once that is out of the record, and is of the last whole one (`core.fault`).
    `then` is called once it is written with the World, the followed hull current, and what the
    player is told of it besides (`save_and_say`). `folder`: the place it goes to is made for it
    where there is none, which the disk may refuse as well. A disk that will not take it is raised
    to the caller, who is still there to hear it, where it is written at once; at the second's end
    it is `failed` that is told, and nothing of it is in the game: a log that knew of a disk would
    not be the log its own replay writes."""
    from freesail.world.hulls import at_rest, world_of

    path = Path(path)

    heard = True  # whether the caller is still here

    def write() -> None:
        with at_rest(world) as game:
            try:
                if folder:
                    path.parent.mkdir(parents=True, exist_ok=True)
                _path, said = save_and_say(game, path, checkpoint, beside)
            except OSError as e:
                if heard or failed is None:
                    raise
                failed(e)
                return
            if then is not None:
                then(game, said)

    world_of(world).when_whole(write, f"the save {path}")
    heard = False
    return path


def save_digest(data: dict[str, Any]) -> str:
    """The digest of all a save holds of its game, however its file is spaced; the stamps of
    what wrote it are no part of the game."""
    game = {k: v for k, v in data.items() if k not in ("engine", "build", "builds", "system")}
    # as the file reads back: a key that is a number is written, and sorted, as text
    game = json.loads(json.dumps(game))
    return hashlib.sha256(json.dumps(game, sort_keys=True).encode("utf-8")).hexdigest()


def load_file(path: str | Path) -> dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text())
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        # a file cut short or spoilt (package 138, its second pass: the decoder's own words
        # reached the player), said in plain words; a `ValueError` still, as every door reads
        where = (
            f" (it breaks at line {e.lineno} of the file)"
            if isinstance(e, json.JSONDecodeError)
            else ""
        )
        raise ValueError(
            f"{path} cannot be read as a saved game: the file is cut short or spoilt{where}. "
            "Nothing was loaded; an earlier save of the game loads as it was written."
        ) from None
    if not isinstance(data, dict) or not all(k in data for k in ("format", "seed", "end_tick")):
        raise ValueError(
            f"{path} cannot be read as a saved game: it holds no game. Nothing was loaded."
        )
    if data.get("format") != SAVE_FORMAT:
        raise ValueError(f"{path}: save format {data.get('format')} is not {SAVE_FORMAT}")
    return data


# The two roads of a replay with a station aboard (package 42): by its transcript, its
# replies handed back where the replaying build's sampling opens its turns (a save of this
# build: the station's conversation is rebuilt with the game), or by its acts, each given
# at its tick after its count of inputs whatever the sampling (`core.acts`).
BY_TRANSCRIPT, BY_ACTS = "transcript", "acts"


def agent_records(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Every station's record in a save: the World's own and each hull's (package 84,
    step 8: the save's `hulls` block)."""
    out = list(data.get("agents") or [])
    for block in data.get("hulls") or []:
        out.extend(block.get("agents") or [])
    return out


def acts_whole(data: dict[str, Any]) -> bool:
    """Whether every station of a save has its acts in it, from before it started
    (package 42), so that it may be replayed by them."""
    return "station_acts" in data and all(bool(a.get("acts")) for a in agent_records(data))


def replies_placed(data: dict[str, Any]) -> bool:
    """Whether a save keeps every station's reply with its place (package 138: its count of
    inputs, its number among the replies and the doors' acts, and whether it came between
    two ticks), so that a replay by the transcript gives each where it was taken."""
    return bool(data.get("replies_placed"))


def lost_a_ship(data: dict[str, Any]) -> bool:
    """Whether an earlier load's replay lost a ship of the save's game (`left_out`'s `since`): what
    was done aboard her before that is in no transcript the save plays back, and is among its
    stations' acts, though no station be left held in it."""
    return any("since" in b for b in data.get("left_out") or [])


def road_of(data: dict[str, Any], road: str | None = None) -> str:
    """The road a replay of the save takes: as asked; else by its transcript when its
    stations' acts are not whole in it, or when it is this build's own game and keeps each
    reply with its place; by its acts otherwise: another build's game with its stations'
    acts in it, and since package 138 a save from before the replies kept their places,
    whose transcript would hand them back where the replay's sampling polls and part from
    the play (the owner's saves of 10 December), and whose acts give the log as played."""
    if road in (BY_TRANSCRIPT, BY_ACTS):
        if road == BY_ACTS and agent_records(data) and not acts_whole(data):
            raise ValueError("this save's stations' acts are not in it (a save from before 42)")
        return road
    if lost_a_ship(data) and acts_whole(data):
        return BY_ACTS
    if not agent_records(data) or not acts_whole(data):
        return BY_TRANSCRIPT
    if not replies_placed(data):
        return BY_ACTS
    own = same_build(stamp_of(data)) and all(same_build(b) for b in played_under(data))
    return BY_TRANSCRIPT if own else BY_ACTS


class Placing:
    """A replay's hand on the entries made from outside the loop in play (package 138): a
    reply delivered between two ticks and a door's act are given only when the replay hands
    each over (`handing`), at its tick after its count of inputs and in the order of their
    numbers across every station; one that could not be given there (no turn open for the
    reply) is let go (`loose`) to be given as before, and the parting noted."""

    def __init__(self) -> None:
        self.handing: dict[str, Any] | None = None
        self.loose: set[int] = set()
        self._loose: list[dict[str, Any]] = []  # the entries of `loose`, for a copy

    def let_go(self, e: dict[str, Any]) -> None:
        self.loose.add(id(e))
        self._loose.append(e)

    def __getstate__(self) -> dict[str, Any]:
        # a copy of the replay (package 138, its third pass): the entries let go by
        # themselves, copied with the transcripts that hold them, and their marks made again
        return {"handing": self.handing, "_loose": self._loose}

    def __setstate__(self, state: dict[str, Any]) -> None:
        self.handing = state["handing"]
        self._loose = list(state["_loose"])
        self.loose = {id(e) for e in self._loose}


FELL_ASLEEP = "Fell asleep where he stood."  # `Harness.fall_asleep`'s entry


def slept_in_play(data: dict[str, Any]) -> set[tuple[str, str, int]]:
    """Each (hull, station, tick) at which a station's journal in the save says he fell
    asleep where he stood: the hull "" for the game's first, as `acts.hull_id_of` names it."""
    from freesail.world.ships import PLAYER_ID

    out: set[tuple[str, str, int]] = set()
    blocks = [("", data)] + [(str(b.get("id") or ""), b) for b in data.get("hulls") or []]
    for hid, block in blocks:
        hid = "" if hid == PLAYER_ID else hid
        for name, entries in (block.get("agent_journals") or {}).items():
            for e in entries or []:
                if e.get("text") == FELL_ASLEEP:
                    out.add((hid, str(name), int(e.get("tick") or 0)))
    return out


def build_world(
    data: dict[str, Any],
    ship_factory: ShipFactory | None = None,
    road: str = BY_TRANSCRIPT,
    placing: Placing | None = None,
) -> World:
    """Construct the world at tick 0 from a save, without running it. By its acts, the
    stations are built where their `seated` acts stand, not here. `placing`: the replay's
    hand on the entries made from outside the loop (package 138), which every station's
    playback restored for it takes."""
    scenario = Scenario.from_dict(data["scenario"])
    ship = ship_factory(data["ship_ref"], scenario) if ship_factory else None
    world = World(seed=data["seed"], scenario=scenario, ship=ship)
    if data.get("sail_salt"):  # the door's salt (nudge 253); one without is given one later
        world.__dict__["sail_salt"] = str(data["sail_salt"])
    if placing is not None:
        world.__dict__["_placing"] = placing
    # a replay is running: a recorded entry given late is noted as a parting (package 138),
    # and not once the game is played on from it
    world.__dict__["_replaying"] = True
    left_out.begin(world, data)
    if data.get("crewed_settings"):  # set before the first input, in no input (carried fault 264)
        world.crewed_settings = dict(data["crewed_settings"])
    # where each station fell asleep where he stood in play, by the save's journals (package
    # 138, its second pass): a station driven by its acts has no turn open to keep him awake,
    # and falls asleep only where the play's did (`Harness.fall_asleep`)
    world.__dict__["_slept"] = slept_in_play(data)
    # Systems that need the World itself (the crew, mustered from its seed and kept by its
    # clock) are attached now, before the first order, as `make_world` attaches them.
    on_world = (getattr(ship, "extra", None) or {}).pop("on_world", None)
    if on_world is not None:
        on_world(world)
    if data.get("agents") and road == BY_TRANSCRIPT:
        # the agents at their stations (spec M4 §11): each is stationed when the replay
        # reaches its tick and its recorded replies are played back, so the log is the same
        from freesail.agents.harness import restore

        restore(world, data)
    return world


def _waking_as_played(world: World, data: dict[str, Any]) -> None:
    """The rule of a waking the game was played under (`World.wakes_below_from`, carried fault
    314): a save with no mark of it is of a build where every waking carried a man up to where he
    had turned in from, and the ticks it was played for keep that rule, in its replay and in the
    saves of a game that goes on from it. Else the order he gave as he woke, which was carried out,
    is refused in the replay from his berth."""
    mark = data.get("wakes_below_from")
    world.wakes_below_from = int(data["end_tick"]) + 1 if mark is None else int(mark or 0)


def replay(
    data: dict[str, Any],
    ship_factory: ShipFactory | None = None,
    until_tick: int | None = None,
    road: str | None = None,
    on_tick: Callable[[World], bool] | None = None,
    check_to: int | None = None,
) -> World:
    """Rebuild a world and run it to `until_tick` (default: the save's end tick),
    re-submitting journaled orders at their ticks. A save with a station aboard replays
    by the road `road_of` gives (package 42): by its transcript, or by its stations' acts,
    each given at its tick after as many inputs as came before it in play. `on_tick` is
    called after every tick with the world and stops the replay there when it answers
    true (package 44: the regatta judges a human replay's course as it is sailed).
    `check_to` (package 138, its third pass), past `until_tick`: a copy of the replay as it
    stands at `until_tick` is run on to that tick, for the loader to check the log on to
    the save's next mark, and kept as the world's `_checked` (`check_world`); the world
    handed over is the one replayed to `until_tick`, untouched by it."""
    road = road_of(data, road)
    # the entries made from outside the loop handed over at their places (package 138)
    placing = Placing() if road == BY_TRANSCRIPT and replies_placed(data) else None
    world = build_world(data, ship_factory, road, placing)
    # the builds the game was played under, this one joining them as it takes the game up,
    # as a checkpoint's load does (`_rebind`): a replay began a new list of this build alone,
    # and a game of another build loaded and saved again was taken for this build's own, its
    # stations replayed by transcripts their driven harnesses never kept (carried fault 148)
    lineage = played_under(data)
    if not lineage or lineage[-1] != build_stamp():
        lineage.append(build_stamp())
    world.played_under = lineage
    # the world orders' outcomes in play, which a seat's consent is read from in a replay
    # rather than from the records on this machine (package 67: a seat held under records
    # kept elsewhere, `--consent-records`, was refused in the replay and the log diverged)
    # the door the world orders were played under (package 118): a save without the mark
    # was played under the door before it, which this replay keeps for its every tick, and
    # so does a game that goes on from it, for those ticks
    if "world_order_door" in data:
        world.world_order_door_from = int(data.get("world_order_door_from") or 0)
    else:
        world.world_order_door_from = int(data["end_tick"]) + 1
    _waking_as_played(world, data)
    world.replayed_orders = {
        (int(o.get("tick") or 0), " ".join(str(o.get("order") or "").split())): str(
            o.get("result") or ""
        )
        for o in data.get("world_orders") or []
    }
    # the same order given more than once in one second (the clock held, as it is when an
    # owner or a chat director orders) may be done and then refused: each outcome in its turn,
    # with its words (carried faults 591 and 592; `world.seats._played`)
    world.replayed_in_turn = {}
    for o in data.get("world_orders") or []:
        at = (int(o.get("tick") or 0), " ".join(str(o.get("order") or "").split()))
        world.replayed_in_turn.setdefault(at, []).append(
            (str(o.get("result") or ""), str(o.get("words") or ""))
        )
    world.replayed_after_last_word = {
        (int(e.get("said", e.get("tick")) or 0), " ".join(str(e["after_last_word"]).split()))
        for e in data.get("inputs") or []
        if "after_last_word" in e
    }
    if any("first_hull_given_up" in e for e in data.get("inputs") or []):
        # she was given up at a load, and not when she went: held until that input
        from freesail.world.crews import FIRST_HULL_HELD

        world.__dict__[FIRST_HULL_HELD] = True
    end = data["end_tick"] if until_tick is None else min(until_tick, data["end_tick"])
    inputs = data.get("inputs")
    if inputs is None:
        inputs = [{"tick": t, "actor": a, "order": o} for t, a, o in data["journal"]]
    station_acts = list(data.get("station_acts") or []) if road == BY_ACTS else []
    old_notes = OldNotes(data, station_acts)  # whose journal each older note is in
    i = 0
    j = 0
    given: set[int] = set()  # the acts given early, inside an `unseat` that is itself an act

    # the other hulls' stations a save of this build holds (package 84, step 8): each hull
    # made in the far shape and her stations restored when the first of them is due, as a
    # seat made her in play; by its acts the `seated` act makes her instead
    pending_hulls = list(data.get("hulls") or []) if road == BY_TRANSCRIPT else []

    def every_agent() -> list[Any]:
        out: list[Any] = []
        for hull in list((getattr(world, "hulls", None) or {}).values()):
            out.extend(list((hull.__dict__.get("agents") or {}).values()))
        return out

    def seat_hulls_due() -> None:
        for block in list(pending_hulls):
            records = block.get("agents") or []
            if not records and str(block.get("id") or "") not in (world.hulls or {}):
                # a hull with no door's station in the save (the player's seat's journal
                # and her bindings, package 82, item 2): restored once the replay has made
                # her, as the switch or a `follow` does at its tick, and not before
                continue
            due_tick = min((int(r.get("stationed_tick") or 0) for r in records), default=0)
            after = min(
                (
                    int(r["stationed_after_inputs"])
                    for r in records
                    if r.get("stationed_after_inputs") is not None
                ),
                default=0,
            )
            if world.clock.tick < due_tick or i < after:
                continue
            pending_hulls.remove(block)
            if not left_out.passed_over(world, str(block.get("id") or ""), world.clock.tick):
                restore_hull(world, block)

    def give_acts(within: tuple[int, set[str]] | None = None, to_its_release: bool = False) -> None:
        # the stations' acts due here: of this tick, after as many inputs as are given;
        # `within`, the acts of a station made inside the input about to be given;
        # `to_its_release`, those before the one that releases it: what it wrote and said as
        # it was stood down, the release itself left to the input that makes it
        nonlocal j
        upto = i if within is None else within[0]
        while (
            j < len(station_acts)
            and int(station_acts[j]["tick"]) <= world.clock.tick
            and int(station_acts[j].get("after_inputs") or 0) <= upto
            and (within is None or station_acts[j].get("station") in within[1])
        ):
            act = station_acts[j]
            if j in given:
                if world.station_acts is not None:
                    world.station_acts.append(dict(act))  # the record, in its own place
                j += 1
                continue
            if to_its_release and (act.get("state") or {}).get("agent.state") == "released":
                break
            # an `unseat` that is a station's ACT and no input (the director's own tool): what
            # the station it stands down wrote and said as it went comes before the order's
            # own line, as for an input (carried fault 576; the door's reader's mend, VERDICT-58)
            first = str((act.get("world_order") or {}).get("text") or "")
            released: list[int] = []
            for names in _unseated_by(world, {"world_order": first}) if first else ():
                k = j + 1
                while (
                    k < len(station_acts)
                    and station_acts[k].get("station") in names
                    and (station_acts[k].get("state") or {}).get("agent.state") != "released"
                ):
                    acts_mod.give(world, station_acts[k], driven_station, old_notes, k)
                    given.add(k)
                    k += 1
                # its release, which the play made INSIDE the order and the record keeps where
                # the station's state was next written, perhaps after the director's next act:
                # given with the order, so that whatever the director does next in the same turn
                # finds the station released, as it did (the view's reader's edge, VERDICT-51:
                # the same officer unseated twice in one turn, and the second, refused order
                # said of a station still held that it was the owner's)
                while k < len(station_acts) and int(station_acts[k]["tick"]) == int(act["tick"]):
                    if station_acts[k].get("station") in names:
                        if (station_acts[k].get("state") or {}).get("agent.state") == "released":
                            released.append(k)
                        break
                    k += 1
            try:
                acts_mod.give(world, act, driven_station, old_notes, j)
            except Exception:
                if not _raised_in_play(world, act):
                    raise
            for k in released:
                acts_mod.give(world, station_acts[k], driven_station, old_notes, k)
                given.add(k)
            if world.station_acts is not None:
                world.station_acts.append(dict(act))  # the record, kept for a save of it
            j += 1

    def give_to_its_release(station: str, ship: str) -> None:
        # a station stood down by the World itself as it works a tick (her ship taken: carried
        # fault 504): what it wrote and said as it went, and its release, are given there, where
        # the play had them, and not after the tick
        due = []
        for k in range(j, len(station_acts)):
            act = station_acts[k]
            if int(act["tick"]) > world.clock.tick or int(act.get("after_inputs") or 0) > i:
                return  # no release of it is due here
            if k in given or act.get("station") != station or str(act.get("ship") or "") != ship:
                continue
            due.append(k)
            if (act.get("state") or {}).get("agent.state") == "released":
                break
        else:
            return
        for k in due:
            acts_mod.give(world, station_acts[k], driven_station, old_notes, k)
            given.add(k)

    def tick() -> None:
        if not station_acts:
            world.tick()
            return
        world.__dict__["_to_its_release"] = give_to_its_release
        try:
            world.tick()
        finally:
            world.__dict__.pop("_to_its_release", None)

    def give_placed() -> None:
        # the replies delivered and the doors' acts made from outside the loop in play, due
        # here (of this tick, after as many inputs as are given), each in its number's order
        # across every station and hull (package 138): a door's reply between two ticks,
        # where the transcript's road once took it wherever its own sampling polled (inside
        # the tick, in the seats' order, before the tick's inputs that are no orders)
        if placing is None:
            return
        while True:
            best: tuple[Any, dict[str, Any] | None, int] | None = None
            for h in every_agent():
                m = getattr(h, "model", None)
                if getattr(m, "placed", None) is not placing:
                    continue
                if h._start_placed and h._start_at is not None:
                    # a station a door seated between two ticks (package 138's reader: one
                    # seated partway through a game was seated inside the World's tick)
                    placing.handing = h
                    try:
                        due = h.due_to_start()
                    finally:
                        placing.handing = None
                    if due and (best is None or int(h._start_seq) < best[2]):
                        best = (h, None, int(h._start_seq))
                    continue
                e = m.peek()
                if e is None or m.seq_of(e) is None or id(e) in placing.loose:
                    continue
                if "door" not in e and not e.get("between"):
                    continue
                if int(e.get("tick") or 0) > world.clock.tick:
                    continue
                if int(e.get("after_inputs") or 0) > i:
                    continue
                if best is None or m.seq_of(e) < best[2]:
                    best = (h, e, m.seq_of(e))
            if best is None:
                return
            h, e, _ = best
            if e is None:
                placing.handing = h
                try:
                    h.start()
                finally:
                    placing.handing = None
                continue
            m = h.model
            at = m.at
            placing.handing = e
            try:
                if "door" in e:
                    h.on_between_ticks()
                elif h.open_sample is not None and not h.agent.released:
                    reply = m.reply(h.turns)
                    if reply is not None:
                        h.deliver(reply)
            finally:
                placing.handing = None
            if m.at == at:
                # not to be given here: the replay has parted from the play (no turn of the
                # station's open for its reply), and the entry is given as before
                placing.let_go(e)
                note_parting(
                    world,
                    int(e.get("tick") or 0),
                    _door_act_words(e)
                    if "door" in e
                    else "its answer came when nothing was asked of the station",
                    m.station,
                    m.ship,
                )

    def give_in_the_tick(hull: Any, name: str) -> None:
        # a station the World stands down inside its own tick (`acts.stood_down_in_the_tick`):
        # its acts of this tick, to its release, given now and kept in their own place in
        # the record
        hid = acts_mod.hull_id_of(hull)
        k = j
        while k < len(station_acts) and int(station_acts[k]["tick"]) <= world.clock.tick:
            act = station_acts[k]
            if (
                k not in given
                and act.get("station") == name
                and str(act.get("ship") or "") == hid
                and int(act.get("after_inputs") or 0) <= i
            ):
                acts_mod.give(world, act, driven_station, old_notes, k)
                given.add(k)
                if (act.get("state") or {}).get("agent.state") == "released":
                    break
            k += 1

    def _of_its_release(act: dict[str, Any]) -> bool:
        if (act.get("state") or {}).get("agent.state") == "released":
            return True
        return any((act.get(k) or {}).get("kind") == "agent.stopped" for k in ("note", "line"))

    def give_before_the_look(hull: Any, name: str, why: str) -> None:
        # a station of a hull that is not the one followed, about to be looked at by the
        # minute's keeping of the seats (`acts.given_before_the_look`): its acts of this tick
        # before its release, given now, where the play had them (carried fault 658). ONLY
        # WHERE THE LOOK ITSELF STOOD IT DOWN IN THIS SECOND (the release carries `why`, the
        # seat's budget spent): what stands before that release in the record came before
        # the look. In any other second its acts of this tick may be what its door sent after
        # the whole second, and are given between the ticks as they were.
        hid = acts_mod.hull_id_of(hull)
        due: list[int] = []
        by_the_look = False
        k = j
        while k < len(station_acts) and int(station_acts[k]["tick"]) <= world.clock.tick:
            act = station_acts[k]
            if (
                k not in given
                and act.get("station") == name
                and str(act.get("ship") or "") == hid
                and int(act.get("after_inputs") or 0) <= i
            ):
                if _of_its_release(act):
                    by_the_look = bool(why) and why in json.dumps(act, ensure_ascii=False)
                    break
                due.append(k)
            k += 1
        if not by_the_look:
            return
        for k in due:
            acts_mod.give(world, station_acts[k], driven_station, old_notes, k)
            given.add(k)

    def give_at_her_seconds_end(hull: Any) -> None:
        # the second of a hull that is not the one followed has ended
        # (`acts.hulls_second_ended`): the acts of this tick that say they were made inside
        # HER second, given now, where the play had them (carried fault 669). Not a station's
        # release nor what follows it: a release inside the second is the World's own, made
        # again by the World (`give_in_the_tick`) or given between the ticks as it was. An
        # act that does not say so (a save of before; a door's reply), or says another
        # hull's second, is not given here.
        whose = acts_mod.second_of(hull)
        over: set[tuple[str, str]] = set()
        k = j
        while k < len(station_acts) and int(station_acts[k]["tick"]) <= world.clock.tick:
            act = station_acts[k]
            who = (str(act.get("ship") or ""), str(act.get("station") or ""))
            if (
                k not in given
                and who not in over
                and int(act["tick"]) == world.clock.tick
                and int(act.get("after_inputs") or 0) <= i
            ):
                if (
                    act.get(acts_mod.IN_THE_SECOND) != whose
                    or _of_its_release(act)
                    or not any(kind in act for kind in ("line", "state", "note"))
                ):
                    # and nothing of that station's after it, out of its turn. An ORDER waits
                    # for the two ticks' joint as it always has: the game's rules are written
                    # for an order given there (a boat manned by a station's order has not the
                    # second she was manned in, `Vessels.tick_crews`), and a seating, a
                    # world's order and the rest with it
                    over.add(who)
                else:
                    acts_mod.give(world, act, driven_station, old_notes, k)
                    given.add(k)
            k += 1

    def run(stop: int, going_on: bool = False) -> None:
        before = getattr(acts_mod._IN_THE_TICK, "give", None)
        look = getattr(acts_mod._IN_THE_TICK, "before", None)
        ended = getattr(acts_mod._IN_THE_TICK, "ended", None)
        acts_mod._IN_THE_TICK.give = give_in_the_tick if station_acts else None
        acts_mod._IN_THE_TICK.before = give_before_the_look if station_acts else None
        acts_mod._IN_THE_TICK.ended = give_at_her_seconds_end if station_acts else None
        try:
            _run(stop, going_on)
        finally:
            acts_mod._IN_THE_TICK.give = before
            acts_mod._IN_THE_TICK.before = look
            acts_mod._IN_THE_TICK.ended = ended

    def _run(stop: int, going_on: bool = False) -> None:
        # `going_on`: the replay stood at the end of a tick already (a copy run on from it)
        nonlocal i
        if going_on:
            if world.clock.tick >= stop:
                return
            tick()
        while True:
            # between two ticks, before this tick's inputs: a station's acts from outside
            # the loop are made here and after an input, where a door made them in play,
            # and never inside the World's tick (package 37i: game 10's last save replayed
            # one line short when a standing order's firing inside the tick made the door's
            # stand-down early)
            seat_hulls_due()
            left_out.where_he_went(world, i)
            for agent in every_agent():
                agent.on_between_ticks()
            give_acts()
            give_placed()
            while i < len(inputs) and int(inputs[i]["tick"]) == world.clock.tick:
                unbinding = (inputs[i].get("binding") or {}).get("op") == "unbind"
                if unbinding and station_acts:
                    # a station stood down by its unbinding: its acts inside the input come
                    # where they came, before the binding's own line (package 42)
                    give_acts(within=(i + 1, {str(inputs[i]["binding"]["name"])}))
                for names in _unseated_by(world, inputs[i]) if station_acts else ():
                    # and a station stood down by an `unseat` given as an input (the owner's
                    # own, the director's at the console, one held back for a last word):
                    # what it wrote and said as it was stood down comes where it came,
                    # before the order's own line; its release is the order's to make, whose
                    # words say whom it stood down (found by carried fault 519's by-acts
                    # replay: the two lines came the other way round, and the log was another)
                    give_acts(within=(i + 1, names), to_its_release=True)
                try:
                    _give(world, inputs[i], i)
                except Exception:
                    if not _raised_in_play(world, inputs[i]):
                        raise
                i += 1
                left_out.where_he_went(world, i)
                # a station seated after this input, whatever it was (package 37d: a
                # driver's line and a refused order are inputs and no orders), is seated
                # here
                seat_hulls_due()
                for agent in every_agent():
                    agent.on_input()
                give_acts()
                give_placed()
            if world.clock.tick >= stop:
                break
            try:
                tick()
            except Exception as e:
                raise ReplayStopped(world) from e
            if on_tick is not None and on_tick(world):
                break

    run(end)
    left_out.put_as_recorded(world, i)
    checked = None
    if check_to is not None and int(check_to) > world.clock.tick:
        # the log checked on past the tick handed over (package 138, its third pass): a copy
        # of the replay as it stands, run on to the tick asked; the world handed over is
        # this one, and the copy is let go once the loader has read its logs
        held = (world, i, j, pending_hulls, placing)
        try:
            world, i, j, pending_hulls, placing = _replay_copy(*held)
            run(min(int(check_to), int(data["end_tick"])), going_on=True)
            checked = world
        except Exception:  # noqa: BLE001  (a copy not made or not run on: the loader says so)
            checked = None
        world, i, j, pending_hulls, placing = held
    if road == BY_TRANSCRIPT:
        # a recorded entry of the replayed span never given: the replay parted before it
        # (package 138); the playbacks let go of the replay's hand
        for h in list(every_agent()):
            m = getattr(h, "model", None)
            if not isinstance(m, Playback):
                continue
            if h._waits_as:
                # one that waits its turn at a station (`harness.restore`), and of no tick yet: in
                # no game handed over here, or it would come of itself and put out whoever has been
                # given the station (the journals' reader on 24eda90b, nudge 547)
                h.world.agents.pop(h._waits_as, None)
                if end >= int(data["end_tick"]):
                    note_parting(world, end, "it was never seated", m.station, m.ship)
                continue
            e = m.peek()
            if e is not None and int(e.get("tick") or 0) <= end and not h.agent.released:
                note_parting(
                    world,
                    int(e.get("tick") or 0),
                    _door_act_words(e, never=True) if "door" in e else "its answer was never given",
                    m.station,
                    m.ship,
                )
            m.placed = None
            if end < int(data["end_tick"]):
                m.end_here()
        if end < int(data["end_tick"]):
            _none_to_come(world)
    world.__dict__.pop("_placing", None)
    world.__dict__.pop("_replaying", None)
    world.__dict__.pop("_slept", None)
    world.__dict__.pop("_not_held_told", None)
    world.__dict__.pop("_refused_acts", None)
    for key in NOTES:
        world.__dict__.pop(key, None)
    world.__dict__.pop("_seated_over", None)
    if road == BY_ACTS:
        # a harness driven by its acts was seated again by them: it goes on in the journal of
        # whoever has its station now (`Harness._take_up_the_holders_journal`)
        from freesail.agents.harness import harnesses_of
        from freesail.agents.journal import holders_journal

        for _hull, h in harnesses_of(world):
            if h.journal.person is not None and not h.agent.released:
                h.journal = holders_journal(h.world, h.station.name)
    if check_to is not None:
        world.__dict__["_checked"] = checked
    # the game's replies kept with their places from its start, or not, as the save's were;
    # and their count goes on from the save's (package 138)
    world.replies_placed = replies_placed(data)
    seqs = [
        int(e["seq"]) for r in agent_records(data) for e in r.get("transcript") or [] if "seq" in e
    ] + [int(n) for r in agent_records(data) for n in r.get("door_seqs") or []]
    seqs += [
        int(r["stationed_seq"]) for r in agent_records(data) if r.get("stationed_seq") is not None
    ]
    if seqs:
        world.replies_seq = max(int(world.__dict__.get("replies_seq") or 0), max(seqs) + 1)
    if road == BY_ACTS:
        # the stations take up the game where the replay leaves them, their record the
        # save's transcript as far as the replay went; each hull's by her block
        blocks = [("", data)] + [(str(b.get("id") or ""), b) for b in data.get("hulls") or []]
        # by its identity, in whatever ship it is now: a prize's captain's is written in the block
        # of the ship he was first seated in, by the station he had there, which another may hold
        by_ident = {str(r["ident"]): r for r in agent_records(data) if r.get("ident")}
        for hid, block in blocks:
            # THE SAVE'S FIRST BLOCK IS THE GAME'S FIRST SHIP'S, whichever hull the drivers follow
            # (carried fault 656): read by the World it was the hull followed, and with the
            # captain in a boat at the save's end his ship's stations were never handed back:
            # driven by the replay for good, and no door could take one
            hull = world.hulls.get(hid) if hid else world.first_hull
            if hull is None:
                continue
            records = {
                str((r.get("station") or {}).get("name")): r for r in block.get("agents") or []
            }
            for name, h in (hull.__dict__.get("agents") if hid else hull.agents).items():
                if h.ident in by_ident:
                    records[name] = by_ident[h.ident]
                kept = [
                    e
                    for e in (records.get(name) or {}).get("transcript") or []
                    if int(e.get("tick") or 0) <= world.clock.tick
                ]
                h.take_up_after_replay(kept)
                # the kept acts from outside the loop keep their numbers (package 138)
                doors = sum(1 for e in kept if "door" in e)
                seqs = list((records.get(name) or {}).get("door_seqs") or [])[:doors]
                h._door_seqs = seqs if len(seqs) == doors and seqs else None
                start = (records.get(name) or {}).get("stationed_seq")
                if start is not None:
                    h._start_seq = int(start)
    if end >= int(data["end_tick"]):
        # which door holds the key of each station as it is at the save's end (package 152)
        from freesail.agents.harness import harnesses_of

        seals = {str(r.get("ident")): r.get("door_seal") for r in agent_records(data)}
        for _hull, h in harnesses_of(world):
            h.door_seal = str(seals.get(str(h.ident)) or "")
    left_out.end(world, data, road == BY_ACTS)
    return world


# a replay's hand on an older save's notes, which holds the World's own journals (`OldNotes`)
NOTES = ("_note_books", "_notes_placed")


def _none_to_come(world: World) -> None:
    """A game handed over at a tick short of the save's end has no station that was seated later
    (carried fault 345): each waited for its tick, and was seated by itself as the game went on,
    whoever had asked for the station since, and one that had left the game for good."""
    for hull in list(world.hulls.values()):
        agents = hull.__dict__.get("agents") or {}
        for name in [n for n, h in agents.items() if not h.started]:
            del agents[name]


def _replay_copy(world: World, i: int, j: int, pending: list, placing: Any) -> tuple:
    """A copy of a replay as it stands between two ticks (package 138, its third pass): its
    World with every station's playback, the hulls still to be seated and the replay's
    hand, in one pickling of this process's own (so that what they share stays shared), the
    chart and the hooks rebound as a checkpoint's are; marked `dry_run`, so that it writes
    no file. The counts of inputs and acts given are the replay's own."""
    buf = io.BytesIO()
    _CopyPickler(buf, protocol=pickle.HIGHEST_PROTOCOL).dump(
        # the settled notes with it: they hold the World's own journals
        (world, pending, placing, {k: world.__dict__[k] for k in NOTES if k in world.__dict__})
    )
    copy, pending_copy, placing_copy, books = pickle.loads(buf.getvalue())  # noqa: S301  (our own)
    _rebind(copy)
    d = copy.__dict__
    d["dry_run"] = True
    # the replay's hand, and what it knows of the partings it gives words to (carried fault
    # 148: the copy run on to the next mark said a visitor's parting without the refused
    # order that kept him from her, which the replay had met before the tick handed over)
    for key in ("_replaying", "_slept"):
        if key in world.__dict__:
            d[key] = world.__dict__[key]
    d.update(books)
    for key in ("_refused_acts", "_not_held_told", "_seated_over", *left_out.HAND):
        if key in world.__dict__:
            d[key] = copy_mod.deepcopy(world.__dict__[key])
    if "_placing" in world.__dict__:
        d["_placing"] = placing_copy
    return copy, i, j, pending_copy, placing_copy


def check_world(world: Any) -> Any:
    """The copy of a replay run on past the tick handed over, for the loader to check the
    log by (`replay`'s `check_to`), let go of here; None where there is none."""
    return world.__dict__.pop("_checked", None)


# A door's act in the loader's words (package 138, its third pass: "its door's act
# (stand_down)" was the program's word; its follow-ups: "its standing down by its door came
# where it could not be made" was a riddle, said plainly now): what the door did in play,
# and that the replay could not do it there, or never did it
DOOR_ACT_WORDS = {
    "stand_down": "stood down",
    "reseat": "seated again",
}


def _door_act_words(entry: dict[str, Any], never: bool = False) -> str:
    act = DOOR_ACT_WORDS.get(str(entry.get("door") or ""), "acted on")
    if never:
        return f"it was {act} by its door in play, and in the replay never was"
    return f"it was {act} by its door in play at that moment, and in the replay could not be"


def _raised_in_play(world: Any, entry: dict[str, Any]) -> bool:
    """Whether an input or an act that raised in this replay is a world order that raised
    in play under the door before package 118 (a save without its mark): its first half
    done and nothing recorded, as the replay has it now, and the replay goes on past it as
    the play went on. Anything else that raises is the replay's own fault, raised."""
    if world.clock.tick >= int(getattr(world, "world_order_door_from", 0) or 0):
        return False
    return any(k in entry for k in ("world_order", "director_order"))


def driven_station(world: Any, seated: dict[str, Any]) -> Any:
    """A station built where its `seated` act stands, on the world the act names (the
    World or a hull's façade; package 84, step 8)."""
    from freesail.agents.harness import driven_station as build

    return build(world, seated)


def restore_hull(world: World, block: dict[str, Any]) -> Any:
    """A hull of a save's `hulls` block made (in the far shape, as a seat made her in play)
    and her stations restored on her (package 84, step 8)."""
    from freesail.agents.harness import restore
    from freesail.world.crews import station_world

    hid = str(block.get("id") or "")
    hull = (getattr(world, "hulls", None) or {}).get(hid)
    if hull is None:
        hull = station_world(world, hid)[1]
    restore(hull, block)
    return hull


# The kinds of input this build gives again, one to a branch of `_give`: a new one is put here too
INPUT_KINDS = frozenset(
    {
        "after_last_word",
        "order",
        "ship_opened",
        "crewed_settings",
        "world_order",
        "director_order",
        "director_brief",
        "seat_admitted",
        "seat_again",
        "seat_attended",
        "seat_door",
        "seats_unattended",
        "first_hull_given_up",
        "seat_spent",
        "player_word",
        "binding",
        "line",
    }
)


def _unseated_by(world: World, entry: dict[str, Any]) -> list[set[str]]:
    """The stations of the seats an input's `unseat:` names, held now; [] for any other input. Each
    by the names its acts are under: one who has gone to another ship under his seat has his journal
    under his own post's and his lines under the one he has there (carried fault 667; the officer's
    reader, VERDICT-93: by the one alone the order's line came before his standing down)."""
    text = entry.get("world_order") or entry.get("director_order") or entry.get("after_last_word")
    if not text or not str(text).lstrip().lower().startswith("unseat"):
        return []
    if entry.get("waits") or entry.get("not_given"):
        return []  # an order held back, or never given: it stands nobody down
    from freesail.world import orders as world_orders
    from freesail.world import seats

    try:
        keys, _note = seats.unseat_keys(world, world_orders.split_reason(str(text))[0])
        held = seats._seats(world)
        out = []
        for key in keys:
            # only a seat whose station its own model holds now: the one the order stands
            # down, as `seats.give_up` itself asks before it stands anybody down. A seat
            # nobody has filled has no stand-down inside the order, and whatever that station
            # does after it in the same second is not the order's (the view's reader's must
            # on 9c6ef321e: a model seated there by hand in that second came before the order)
            h = seats.holder_of_seat(world, key, held[key])
            if h is not None and not h.agent.released and h.model_name == held[key].get("model"):
                out.append({seats._where(key, held[key])[1], h.station.name})
        return out
    except Exception:  # noqa: BLE001  (words that name nothing stand nobody down)
        return []


def refuse_unknown(data: dict[str, Any], path: str | Path = "") -> None:
    """`ReplayRefused`, before anything is made of it, for a save whose record holds an input or a
    station's act of a kind this build does not know (carried fault 307): it is a newer build's.
    An input stopped the load with a bare error; an act was passed over, and the game loaded was
    another with not a word. From a checkpoint too, whose next save would be such a one."""
    known = ((data.get("inputs"), INPUT_KINDS), (data.get("station_acts"), acts_mod.known_kinds()))
    if all(kinds.intersection(e) for entries, kinds in known for e in entries or []):
        return
    report = LoadReport(str(path), "refused", stamp_of(data))
    # (taken up from a newer build's checkpoint and saved here, it has this build's own stamp)
    newer = [build_words(b) for b in played_under(data) if not same_build(b)]
    of = f" ({newer[-1]})" if newer else ""
    report.words = [
        f"Not loaded: {path}." if str(path) else "Not loaded.",
        f"The game in the save was played on another build{of}, and there are things in it that "
        f"this one ({build_words(build_stamp())}) does not know. "
        "It cannot be opened here: load it with the build that wrote it, or a later one.",
    ]
    raise ReplayRefused(report)


def _give(world: World, entry: dict[str, Any], at: int = 0) -> None:
    """One input again: an order to the ship, a world order from outside the scenario
    (package 36: at its tick with its source, truth 72), or a driver's line to the log.
    `at`, its place among the inputs."""
    if "order" in entry and not entry.get("ship"):
        left_out.put_as_recorded(world, at)  # it is given where he is
    if left_out.aboard_one_away(world, entry, at):
        world.inputs.append(dict(entry))
        return
    if "order" in entry:
        # another hull's order to her (package 84, step 8: the hull on each input)
        if left_out.passed_over(world, str(entry.get("ship") or ""), int(entry["tick"]), given=at):
            world.inputs.append(dict(entry))  # kept: what came after counts the inputs before it
            return
        n = len(world.inputs)
        target = acts_mod.target_of(world, entry)
        needs = getattr(target, "needs", None)
        if entry.get("slept") and needs is not None:
            needs.__dict__["as_slept"] = list(entry["slept"])  # `needs.NeedsKeeper.turn_in`
        with acts_mod.passing_over(entry):
            target.submit(str(entry["order"]), actor=str(entry["actor"]))
        if needs is not None:
            needs.__dict__.pop("as_slept", None)
        if left_out.AWAY in world.__dict__ and entry.get("ship") and len(world.inputs) > n:
            # hers by name in play, another being followed; followed here, she is named still,
            # or the next load would take it for the other's
            world.inputs[n]["ship"] = str(entry["ship"])
        return
    if "ship_opened" in entry:
        # made a hull if she is there (`crews.ship_opened`), and kept as every input is
        left_out.passed_over(world, str(entry["ship_opened"]), int(entry["tick"]), given=at)
        world.inputs.append(dict(entry))
        return
    if "crewed_settings" in entry:
        from freesail.world.crews import give_crewed

        give_crewed(world, entry)
        return
    if "world_order" in entry:
        world.world_order(
            str(entry["world_order"]),
            source=str(entry.get("source", "")),
            by=str(entry.get("by") or ""),
        )
        return
    if "director_order" in entry:
        # the player's order at the director's seat (package 50): through the director's
        # door again, so that the doubt, the budget and the log are what they were
        from freesail.agents import director as director_mod

        world.inputs.append(dict(entry))
        director_mod.direct(
            world,
            str(entry["director_order"]),
            by=str(entry.get("by") or ""),
            road=director_mod.REPLAY,
        )
        return
    if "director_brief" in entry:
        # the director's brief given at the console (package 50), an input since it was;
        # given quietly, so the input is kept here, where the replayed world's count of
        # its inputs seats a station after it as the play did
        from freesail.agents.director import set_brief

        world.inputs.append(dict(entry))
        set_brief(world, entry["director_brief"], source=str(entry.get("source", "")), quiet=True)
        return
    if "after_last_word" in entry:
        # the director's stand-down of a station, held back in play until the station had had
        # its last word (carried fault 519) and given then, the clock held, by the desk: given
        # again here, in its place among the inputs, through the director's door as it was
        from freesail.agents import director as director_mod

        world.inputs.append(dict(entry))
        if entry.get("waits"):
            return  # the mark of an order held back: given, or not, by the entry that follows
        if entry.get("at_load"):
            # it was still waiting when the game was saved, and the game was read again: the
            # director told so, here as there
            director_mod.told_it_waits_no_more(world, entry)
            return
        if entry.get("not_given"):
            return  # held back in play and never given: its seat was gone when its turn came
        director_mod.direct(
            world,
            str(entry["after_last_word"]),
            by=str(entry.get("by") or ""),
            road=director_mod.REPLAY,
        )
        return
    if "seat_admitted" in entry:
        # a door admitted under a director's seat (package 67): its budget counted from the
        # same point again
        from freesail.world.seats import admitted_again

        world.inputs.append(dict(entry))
        admitted_again(world, entry["seat_admitted"], follows=bool(entry.get("follows")))
        return
    if "seats_unattended" in entry:
        # the game was read from a save here, and its seats of hours had no session at their
        # stations (carried fault 580): the hours stand still from here, in a replay as in the
        # play, until a session takes the station again
        from freesail.world.seats import unattended_again

        world.inputs.append(dict(entry))
        unattended_again(world, entry["seats_unattended"])
        return
    if "first_hull_given_up" in entry:
        # the game's first ship, foundered under an older build that never gave her up, was
        # kept no longer from the load of its checkpoint (`crews`,
        # `first_hull_kept_no_longer_at_the_load`): held until here in this replay, and from
        # here given up by this build's rule
        from freesail.world.crews import first_hull_given_up_again

        world.inputs.append(dict(entry))
        first_hull_given_up_again(world)
        return
    if "seat_attended" in entry:
        # a session took the station again, and the seat's hours run on (carried fault 580)
        from freesail.world.seats import attended_again

        world.inputs.append(dict(entry))
        attended_again(world, str(entry["seat_attended"]), follows=bool(entry.get("follows")))
        return
    if "seat_spent" in entry:
        # a seat whose budget was spent, ended by the desk when its station had had its last
        # word, and not by the minute's look: ended here again, in its place among the inputs
        from freesail.world.seats import stand_down_spent

        world.inputs.append(dict(entry))
        stand_down_spent(world, str(entry["seat_spent"]), replayed=True)
        return
    if "seat_door" in entry:
        # a director's seat held through the second command-line door (package 148; carried
        # fault 261): the order given again holds the seat with its door and number, and this
        # entry is kept in its place among the inputs. Nothing is started by it: a replay
        # starts no session. Its kind is what a build from before refuses the save by
        world.inputs.append(dict(entry))
        return
    if "seat_again" in entry:
        # a seat's session started again by the director's `seat again:` (carried fault 526): the
        # order given again does it, and this entry is kept in its place among the inputs.
        # Nothing is started by it. Its kind is what a build from before refuses the save by
        world.inputs.append(dict(entry))
        return
    if "player_word" in entry:
        # the player's word to the director, apart from the game (package 67): the
        # director's log and its next sample again, never the play log
        from freesail.agents.director import player_word

        world.inputs.append(dict(entry))
        player_word(world, str(entry["player_word"]), by=str(entry.get("by") or ""), quiet=True)
        return
    if "binding" in entry:
        # a station bound or unbound (package 41), an input since package 42; kept in the
        # replayed world's inputs (package 50: a quiet binding appended none, and a station
        # seated after it by the inputs' count was seated late)
        world.inputs.append(dict(entry))
        b = entry["binding"]
        stations = getattr(world, "stations", None)
        if stations is not None:
            if b.get("op") == "unbind":
                stations.unbind(str(b["name"]), str(b.get("why") or ""), quiet=True)
            else:
                stations.bind(
                    str(b["name"]), b.get("person") or None, b.get("kind") or None, quiet=True
                )
        return
    line = entry["line"]
    data = line.get("data") or {}
    if line["kind"] == "driver.follow":
        # the drivers' centre moved to a hull (package 84, step 10), the line written by it
        if not left_out.follows(world, str(data.get("ship") or ""), int(entry["tick"]), at):
            world.inputs.append(dict(entry))  # she is not there: whoever is followed is still
            return
        world.follow(
            str(data.get("ship") or data.get("name") or ""), hull_id=str(data.get("ship") or "")
        )
        left_out.followed_by_choice(world)
        return
    if line["kind"] == "driver.look_at":
        # the observer's view moved (package 82, item 1), the line written by it
        world.look_at(str(data.get("words") or ""))
        return
    world.record_driver(line["severity"], line["kind"], line["text"], data)
    if line["kind"] == "seat.taken":
        # the player seated at a station by a driver (package 40; `agents.seat`): seated
        # again here, before the orders he gave from it
        from freesail.agents.seat import seat_player

        seat_player(world, str(data.get("station", "")), str(data.get("door", "")), quiet=True)
    elif data.get("seat") and getattr(world, "player_seat", None) is not None:
        # a line of the seat's (a refusal, an answer): applied to it as when it was made
        world.player_seat.replayed(line["kind"], line["text"], data)


def replay_world(world: World, ship_factory: ShipFactory | None = None) -> World:
    """Replay a live world from its own save. Used by the determinism tests."""
    return replay(world.save(), ship_factory)


# ---------------------------------------------------------------------------
# The checkpoint (package 33a)
# ---------------------------------------------------------------------------


class _Pickler(pickle.Pickler):
    """Pickles the world's graph with the parts that are not state left out: the chart's
    shared tiles (reloaded by region), the readings' cached view, the log's subscribers,
    the ship's two hooks (rebound by the composer), an agent's live model and save
    callback (the driver gives them again). Everything else is the state itself."""

    def reducer_override(self, obj: Any) -> Any:  # type: ignore[override]
        cls = type(obj)
        name = f"{cls.__module__}.{cls.__qualname__}"
        if name in ("freesail.core.world.World", "freesail.world.crews.CrewedWorld"):
            state = dict(obj.__dict__)
            state["chart"] = None
            state.pop("load_report", None)  # how this run was loaded is not the game's state
            # nor where its replay parted, nor a replay's hand (package 138)
            for key in (
                "replay_partings",
                "_placing",
                "_replaying",
                "_slept",
                "_checked",
                "_not_held_told",
                *left_out.HAND,
                "_refused_acts",
                *NOTES,
                "_seated_over",
                "_notes_left",
                "_in_a_second",
                "_second_of",
            ):
                state.pop(key, None)
            state["_acts_frames"] = []  # the stations acting now (package 42), none at rest
            return _new, (cls,), state
        if name == "freesail.world.hulls.Hull":
            # the ship's fields (package 84, step 1): the readings' cached view is this
            # tick's and not state
            state = dict(obj.__dict__)
            state["_readings_view"] = None
            state["_readings_key"] = None
            return _new, (cls,), state
        if name == "freesail.core.events.Log":
            state = dict(obj.__dict__)
            state["_subscribers"] = []
            return _new, (cls,), state
        if name == "freesail.ship.graph.Ship":
            state = dict(obj.__dict__)
            state["stepper"] = None
            state["order_handler"] = None
            return _new, (cls,), state
        if name == "freesail.world.lookout.Lookout":
            state = dict(obj.__dict__)
            state["chart"] = None
            return _new, (cls,), state
        if name == "freesail.agents.harness.Harness":
            state = dict(obj.__dict__)
            state["model"] = None
            state["save_fn"] = None
            return _new, (cls,), state
        return NotImplemented


class _CopyPickler(_Pickler):
    """The checkpoint's pickling with each station's model kept (package 138, its third
    pass: a replay's copy runs on with its playbacks); the save callback is the driver's,
    and the copy has none."""

    def reducer_override(self, obj: Any) -> Any:  # type: ignore[override]
        cls = type(obj)
        if f"{cls.__module__}.{cls.__qualname__}" == "freesail.agents.harness.Harness":
            state = dict(obj.__dict__)
            state["save_fn"] = None
            return _new, (cls,), state
        return super().reducer_override(obj)


def _new(cls: type) -> Any:
    return cls.__new__(cls)


# What a checkpoint may name (package 115, part B; the cold review's 5.4): an exact list of
# the classes and functions the game's own checkpoints hold (`core/checkpoint_names.py`,
# written from the census of `tools/checkpoint_names.py` and held to it by
# `tests/test_known_truths.py`, truth 7-606), and nothing else: no module admitted by its name, so
# nothing a module of the game has itself imported, and no dotted name walked from one.
# The cause it mends: the loader admitted any name in any module beginning `freesail.`
# and `numpy`, and `builtins.getattr`, and so whatever those modules import (a hand-made
# checkpoint that named `os.getcwd` through `freesail.settings` was loaded and called it).
#
# `getattr` is admitted for one thing alone: the bound methods the game's own older
# checkpoints hold (a World's coast hooks, before they were left out), each by its class
# and its method's name exactly (`BOUND_METHODS`); any other use is refused.
from freesail.core.checkpoint_names import ADMITTED  # noqa: E402

BOUND_METHODS: frozenset[tuple[str, str]] = frozenset(
    {
        ("freesail.core.world.World", "_coast_of_plane"),
        ("freesail.core.world.World", "_coast_trend_of_plane"),
    }
)


class CheckpointRefused(pickle.UnpicklingError):
    """A checkpoint that holds what the game's own checkpoints never hold. Its words are the
    player's; `module` and `name` say which, for whoever mends it (two classes of the game may
    have one name)."""

    def __init__(self, module: str, name: str):
        super().__init__(f"it holds a thing of a kind a checkpoint may not hold, '{name}'")
        self.module, self.name = module, name


def _bound_method(obj: Any, name: str) -> Any:
    cls = type(obj)
    if (f"{cls.__module__}.{cls.__qualname__}", name) not in BOUND_METHODS:
        raise CheckpointRefused(cls.__module__, f"{cls.__qualname__}.{name}")
    return getattr(obj, name)


class _Unpickler(pickle.Unpickler):
    """What a checkpoint may name, and no more (`ADMITTED`). And one written of a ship and not of
    her game (carried fault 434): a build before da224d45 handed her to the save as a model at a
    consort's station left it. The file is whole, but her World is in her, and is given its state
    before she has hers; it asks her for what she has not yet, and the file was read by no build.
    Where a ship is at the top, which is the first thing a checkpoint makes, every World's state is
    kept till the whole is read, and given then in the order it came (`game`)."""

    _top: type | None = None
    _kept: tuple[tuple[World, dict[str, Any]], ...] = ()

    def load(self) -> Any:
        """What is read; and the reader's memo let go, which names every thing it made. Under
        Python 3.12.0 the reader itself is never collected, and each world order, tried first on
        a copy (`trial_copy`), left a whole World behind in its memo (the owner's game of 28
        December 2026: 138 MB an order, 71 GB in two days)."""
        try:
            return super().load()
        finally:
            self.memo = {}

    def _made(self, cls: type) -> Any:
        from freesail.world.hulls import Hull

        made = _new(cls)
        if self._top is None:
            self._top = cls
        if self._top is Hull and isinstance(made, World):
            # (the reading asks the object itself for it before its class)
            made.__dict__["__setstate__"] = lambda state: self._keep(made, state)
        return made

    def _keep(self, world: World, state: dict[str, Any]) -> None:
        self._kept = (*self._kept, (world, state))

    def game(self) -> tuple[World, Any]:
        """The whole read: the game, and the ship it was written of where it was of one."""
        from freesail.world.hulls import world_of

        read = self.load()
        for world, state in self._kept:
            del world.__dict__["__setstate__"]
            world.__setstate__(state)
        game = world_of(read)
        return game, None if game is read else read

    def find_class(self, module: str, name: str) -> Any:
        if (module, name) == ("builtins", "getattr"):
            return _bound_method
        if (module, name) == (_new.__module__, _new.__name__):
            return self._made
        if (module, name) in ADMITTED:
            return super().find_class(module, name)
        raise CheckpointRefused(module, name)


class PartWay(ValueError):
    """A checkpoint asked of a world whose last tick was not finished (`core.fault`)."""


def checkpoint_bytes(world: World) -> bytes:
    """The world's state as a checkpoint, in memory (the tests time it). Refused (`PartWay`)
    of a world left part-way through a tick: what a checkpoint keeps is a whole second's
    state, and a game taken up from half of one is another game than its save's."""
    if fault_of(world) is not None:
        raise PartWay("the world was left part-way through a tick, and has no whole state to keep")
    buf = io.BytesIO()
    _Pickler(buf, protocol=pickle.HIGHEST_PROTOCOL).dump(world)
    return buf.getvalue()


def trial_copy(world: Any, raising: bool = False) -> Any:
    """A copy of the world to try an order on and let go (package 118: the door of the
    world orders; the dry run's copy, `agents.director._copy`): the checkpoint's own
    pickling, read back and rebound, marked `dry_run` so that a form that writes a file
    writes none on it. None where the world cannot be copied."""
    from freesail.world.hulls import world_of

    live = world_of(world)
    # the hull the order runs under (the reader of 2026-11-19): the handle's own where the
    # handle is a hull, the World's current hull otherwise; the copy has no stack of its
    # own and would read its followed hull, so the copy's same hull is handed back
    current = world if world is not live else live.own
    try:
        copy = _Unpickler(io.BytesIO(checkpoint_bytes(live))).load()
        _rebind(copy)
    except Exception:  # noqa: BLE001  (a world that cannot be copied: the caller says so)
        if raising:
            raise
        return None
    copy.__dict__["dry_run"] = True
    hull = (copy.__dict__.get("hulls") or {}).get(getattr(current, "id", None))
    if hull is not None and hull is not copy.own:
        return hull
    return copy


def write_checkpoint(world: World, path: str | Path) -> Path:
    """Write the world's whole state beside its save, put in place in one move."""
    from freesail.world.hulls import at_rest

    path = Path(path)
    with at_rest(world) as game:
        put_in_place(path, _checkpoint_file(game, game.save()))
    return path


def _checkpoint_file(world: World, saved: dict[str, Any]) -> bytes:
    """What a checkpoint's file holds. The header names the save it belongs to: the seed,
    the end tick, the journal's length, the log's digest and the digest of the save."""
    # the seed, the journal and the inputs as the save writes them, the game's first hull's
    # (`World.save`): followed aboard another hull (a prisoner in his captor), the world's
    # per-ship names read hers, and a header of hers was never the save's; the log's digest
    # is the followed hull's, as the loader reads it again
    first = world.__dict__.get("_own")
    with world.as_hull(first) if first is not None else contextlib.nullcontext():
        seed, journal_len, inputs_len = world.seed, len(world.journal), len(world.inputs)
    header = {
        "format": CHECKPOINT_FORMAT,
        "engine": saved["engine"],
        "build": build_stamp(),  # the build that wrote it (package 37d)
        "seed": seed,
        "end_tick": world.clock.tick,
        "journal_len": journal_len,
        "inputs_len": inputs_len,
        "digest": world.log.digest(),
        # the save it was written with, whole (carried fault 162): two games from one
        # beginning, at one tick with as many orders, are told apart by it
        "save": save_digest(saved),
    }
    if world.__dict__.get("_in_a_second"):
        header["second_short"] = True  # for the load to say so (`A_SECOND_SHORT`)
    body = checkpoint_bytes(world)
    return gzip.compress(json.dumps(header).encode("utf-8") + b"\n" + body, compresslevel=1)


def read_checkpoint(path: str | Path) -> tuple[dict[str, Any], World]:
    """The checkpoint's header and the world it holds, with its hooks rebound: the chart
    by its region, the lookout's chart, the coast hook, the ship's stepper and order
    handler, and each agent's model a spent transcript for the driver to replace."""
    with gzip.open(path, "rb") as f:
        header = json.loads(f.readline().decode("utf-8"))
        if header.get("format") != CHECKPOINT_FORMAT:
            raise ValueError(
                f"{path}: checkpoint format {header.get('format')} is not {CHECKPOINT_FORMAT}"
            )
        world, ship = _Unpickler(f).game()
    if ship is not None:
        header = _header_of_the_game(header, world, ship)
    _rebind(world)
    from freesail.agents.harness import harnesses_of

    for _hull, harness in harnesses_of(world):
        # a station's own stand-down is saved while its reply is being taken, and no reply is
        # in hand after a load: with the marks kept its next model was asked for nothing
        harness._sampling = harness._delivering = False
        if not harness.agent.released:
            # a build that never handed a journal on left a station held in its former officer's
            # (the lead's reader's seventh must); by its acts the same save is set right too
            harness.write_in_the_holders_journal()
    from freesail.core.gained import give_what_is_missing

    header["given"] = give_what_is_missing(world)  # what the load gave her, for the loader to say
    return header, world


def _header_of_the_game(header: dict[str, Any], game: World, ship: Any) -> dict[str, Any]:
    """The header of a checkpoint written of a ship (`_Unpickler`) says her seed, her orders and
    her log's digest. The file is held to those first, as any is to its own; and then it is said of
    the game, with the log of each ship in it, for the load to hold it to the save beside it, which
    was the game's: two games alike but for what was done aboard a consort were taken one for the
    other (the officer's reader on ffecc705)."""
    hers = (int(header.get("seed", -1)), header.get("digest"))
    if hers != (int(ship.seed), ship.log.digest()):
        raise ValueError("it was written of a ship, and what it holds of her is not what it says")
    with game.as_hull(game.first_hull):
        seed, journal_len, inputs_len = game.seed, len(game.journal), len(game.inputs)
    return header | {
        "seed": seed,
        "journal_len": journal_len,
        "inputs_len": inputs_len,
        "digest": game.log.digest(),
        "ships": {str(hid): hull.log.digest() for hid, hull in game.hulls.items()},
    }


def _rig_word_now(vessel: Any) -> None:
    """A far vessel's rig's word (`Vessel.kind`) read again from her description, where she has one
    the descriptions know, as `ships.vessel_from_spec` gives it a new game; any other vessel (a
    pilot's boat, a shadow of no description) as she was saved."""
    from freesail.world import ships

    key = str(getattr(vessel, "description", "") or "")
    if key not in ships.DESCRIPTIONS:
        return
    try:
        rig = ships.description(key).get("rig")
    except Exception:  # noqa: BLE001 - a file the descriptions no longer read: as saved
        return
    if rig:
        vessel.kind = str(rig)


def _walls_now(spec: Any) -> None:
    """The walls under her raised decks (package 135, the frigate's trial), and her rooms among them
    (`ship.schema.DRAWN_WITHIN`), as her file gives them now, for a ship saved before them: she is
    drawn by them, and nothing else reads them."""
    from freesail.ship.loader import load_spec
    from freesail.ship.schema import DRAWN_WITHIN as drawn

    hull = getattr(spec, "hull", None)
    if hull is None or all(getattr(hull, k, None) is not None for k in drawn):
        return
    try:
        filed = load_spec(spec.source).hull
    except Exception:  # noqa: BLE001 - whatever is wrong with the file, the save still loads
        return
    if filed.length_waterline_m != hull.length_waterline_m:
        return
    for k in drawn:
        if getattr(hull, k, None) is None and getattr(filed, k) is not None:
            setattr(hull, k, getattr(filed, k))


# what a later build's files give a lower mast to be drawn by (package 135), as its `SparSpec` names
# them: read from her file for a ship saved before them (`_tops_now`)
DRAWN_ON_MASTS = ("top", "channel")


def _tops_now(ship: Any) -> None:
    """The tops of a ship saved by a build that knew none (package 135), as her file gives them now:
    each on the lower mast it is filed on, where her mast still reaches above it. Without it a
    frigate saved before them was refused `go aloft` as a ship with no tops. Her channels (the
    frigate's trial) in the same way, or she is drawn with no standing rigging. A file no longer
    there, or read no longer, leaves her as she was saved."""
    from freesail.ship.loader import load_spec

    spec = getattr(ship, "spec", None)
    masts = {s.id: s for s in getattr(spec, "spars", None) or () if s.cls == "mast"}
    _walls_now(spec)
    has = {k: any(getattr(s, k, None) is not None for s in masts.values()) for k in DRAWN_ON_MASTS}
    if not masts or all(has.values()):
        return
    try:
        filed = {s.id: s for s in load_spec(spec.source).spars if s.top is not None}
    except Exception:  # noqa: BLE001 - whatever is wrong with the file, the save still loads
        return
    for sid, now in filed.items():
        mast = masts.get(sid)
        if mast is None or not (mast.height_m or 0.0) > now.top.height_m:
            continue
        for key in (k for k, given in has.items() if not given):
            if getattr(now, key) is not None:
                setattr(mast, key, getattr(now, key))


def _rebind(world: World, _seen: set[int] | None = None) -> None:
    # each World once (found on the way by package 58a: a crewed vessel's World lists the
    # parent's other vessels, so with two crewed at once each rebound the other's World
    # without end, and a checkpoint with two ships crewed could not be read)
    seen = set() if _seen is None else _seen
    if id(world) in seen:
        return
    seen.add(id(world))
    # the builds the game has been played under (package 37d): this one joins them when it
    # takes the game up; a checkpoint from before the stamp has none, and begins with None
    if getattr(world, "station_acts", None) is None:
        # a checkpoint from before package 42: its stations' acts are in no list, and a
        # station seated from here on journals its own
        world.station_acts = []
        world._acts_frames = []
    lineage = [None] if world.played_under is None else list(world.played_under)
    here = build_stamp()
    if not lineage or lineage[-1] != here:
        lineage.append(here)
        hulls = (getattr(world, "hulls", None) or {}).values()
        for hull in {id(h): h for h in (world, *hulls)}.values():
            _tops_now(getattr(hull, "ship", None))
    world.played_under = lineage
    # the chart in play as the World takes it (package 45's `chart_holding`): a scenario
    # that names a region has the chart that holds it, and a checkpoint loaded so (the
    # chart session's mend of 2026-11-13; before it a `region:` game came back from its
    # checkpoint with that one region, and lost the water it began with)
    chart_name = getattr(world.scenario, "chart", None)
    if not chart_name and world.scenario.region:
        from freesail.world.chart import chart_holding

        chart_name = chart_holding(world.scenario.region)
    is_world = isinstance(world, World)
    if chart_name and is_world:
        from freesail.world.chart import load_chart

        world.chart = load_chart(chart_name)
        if world.systems is not None:
            world.systems.coast = world._coast_of_plane
            world.systems.coast_trend = world._coast_trend_of_plane
    if chart_name and world.lookout is not None:
        # a hull's lookout reads the shared chart (package 84, step 6: a hull is rebound
        # as a World was, its chart and systems the World's)
        world.lookout.chart = world.chart
    nations = getattr(world, "nations", None)
    if nations is not None and getattr(nations, "sailed_with", None) is None:
        # a checkpoint from before package 85: the table the ship sailed with is the
        # file's, as a game begun under this build has it, and her papers hold no news
        # of the war yet (the reading `the war`, the paper `the news of the war`)
        from freesail.world.nations import load_nations

        nations.sailed_with = [dict(w) for w in load_nations().wars]
    papers = getattr(world, "papers", None)
    if papers is not None and getattr(papers, "known_wars", None) is None:
        papers.known_wars = [dict(w) for w in nations.wars] if nations is not None else []
        papers.war_news = []
    # the letters in a messenger's hand of a checkpoint from before package 100's step 2
    # (an old `Message`) made things of the world at the load, as a letter come aboard is
    companies = [getattr(world, "people", None)]
    companies += [
        getattr(h, "people", None) for h in (getattr(world, "hulls", None) or {}).values()
    ]
    for company in companies:
        if company is not None and hasattr(company, "letters_as_things"):
            company.letters_as_things()
    ship = world.ship
    if getattr(ship, "extra", None) is not None and "evolutions" in ship.extra:
        from freesail.api.session import rebind_hooks

        rebind_hooks(ship)
    for v in getattr(getattr(world, "vessels", None), "vessels", None) or []:
        # her rig's word as her description gives it now (`ships.description`, as a new game makes
        # her): a word of the files copied into the pickle and read from there went stale across
        # the save, and a 74 saved before the lead's ruling 17 loaded "a ship", a frigate's class
        # at every distance, where the build that wrote her read her a ship of the line's (the
        # whole-change review of 80e703c7, engine-4)
        _rig_word_now(v)
        # a crewed vessel's own World (package 43): rebound as the parent is
        if getattr(v, "crew", None) is not None:
            _rebind(v.crew, seen)
    # and the hull that is no vessel's (carried fault 616): an observer's eye, which the names above
    # do not read where another was followed at the save; she had no chart, and the game stopped
    # with an error the minute after she was let go
    for hull in list((getattr(world, "hulls", None) or {}).values()) if is_world else []:
        _rebind(hull, seen)
    if world.agents:
        # a station loaded from its checkpoint has played its transcript already: it gets
        # a spent `Playback`, as a replayed one has once its replies are given, so that the
        # agent API knows it for a loaded station its model may take over (package 37b;
        # with a bare `Transcript` the desk took it for the game's own scripted agent and
        # refused every door: "manned already in this game ... --watcher fake")
        from freesail.agents.harness import Playback

        for agent in world.agents.values():
            if agent.model is None:
                agent.model = Playback(world, [])


def matches(header: dict[str, Any], data: dict[str, Any]) -> bool:
    """Whether a checkpoint's header belongs to a save's data: by the digest of the whole
    save, where the header has it. One of before has not, and was always written with its save
    by one build: the two bear one stamp, and the log of one ship of the save's, the one
    followed, was the checkpoint's. Of one written of a ship, every ship's was, by her id."""
    if header.get("save"):
        if header["save"] != save_digest(data):
            return False
    elif stamp_of(header) != stamp_of(data):
        return False
    else:
        ships = [data, *(data.get("hulls") or []), *(data.get("hull_logs") or [])]
        ends = [ship.get("log_end") for ship in ships]
        logs = {e.get("digest") for e in ends if isinstance(e, dict)}
        if logs and header.get("digest") not in logs:
            return False
        held = header.get("ships")
        for ship in ships[1:] if held is not None else ():
            end = ship.get("log_end")
            if isinstance(end, dict) and held.get(str(ship.get("id"))) != end.get("digest"):
                return False
    return _counts_match(header, data)


def _counts_match(header: dict[str, Any], data: dict[str, Any]) -> bool:
    return (
        int(header.get("seed", -1)) == int(data["seed"])
        and int(header.get("end_tick", -1)) == int(data["end_tick"])
        and int(header.get("journal_len", -1)) == len(data["journal"])
        and int(header.get("inputs_len", -1)) == len(data.get("inputs") or [])
    )


# ---------------------------------------------------------------------------
# The load's rule and its words (package 37d; the review of gate 5c's playtests, section
# 6 under "The cost CHANGES does not state" and section 9 under "Replay")
# ---------------------------------------------------------------------------
#
# A save is exact from its checkpoint, and a replay is promised only on the build that
# wrote it. A station's orders are not in the journal: a replay hands its recorded replies
# back where today's rules open a sample, so under another build's rules (what wakes a
# station, what is urgent, how the wind and the account behave) the replies land elsewhere
# and the game replayed is not the game that was played. So `load` says which road it
# took and why, and does not replay another build's game with a station's transcript in
# it unless it is told to (`replay_anyway`; every door's `--replay-anyway`).

# why a checkpoint was not taken, as `LoadReport.checkpoint` says it
NO_CHECKPOINT = "there is no checkpoint beside the save"
NOT_THIS_SAVES = "the checkpoint beside it is not this save's"
NOT_WITH_IT = "it was not written with this save"
OTHER_BUILDS = "another build wrote it, and not with this save"
COULD_NOT_BE_READ = "the checkpoint beside it could not be read"
NOT_ASKED = "this door replays a save from its journal and reads no checkpoint"
# why a load to a tick reads no checkpoint (`LoadReport.checkpoint`); said after "since" in
# the loader's words by `_why_words`
UNTIL_WHY = "not read: the game is replayed to tick {tick}, short of its end"


class ReplayStopped(ValueError):
    """A replay whose tick could not be finished: a fault in the game (`core.fault`), which has
    stopped the clock of the World it was making (`world`). A door says so in words that name
    the second and the way round it (`fault.load_stopped`), and keeps the game it has in hand."""

    def __init__(self, world: World):
        super().__init__(f"The replay was stopped at tick {world.clock.tick} by a fault.")
        self.world = world


class ReplayRefused(ValueError):
    """A replay that would not be the game that was played, refused in plain words (the
    build that wrote the save, this build, why the checkpoint was not used); `report` is
    the load's report. A door prints the words and stops, or replays with
    `replay_anyway`."""

    def __init__(self, report: LoadReport):
        super().__init__(" ".join(report.words))
        self.report = report


@dataclass
class LoadReport:
    """What a load did, for the door that asked: the road ("checkpoint", "replay", or
    "refused"), the stamp of the build that wrote the save (None: unstamped) and of the
    checkpoint taken, whether each is this build's, why a checkpoint was not taken ("" when
    it was), the stations whose transcripts the save holds with the count of their
    recorded replies, and the words to print, a line each."""

    path: str
    how: str = "replay"
    build: dict[str, Any] | None = None
    same_build: bool = False
    checkpoint_build: dict[str, Any] | None = None
    checkpoint: str = ""
    transcripts: dict[str, int] = field(default_factory=dict)
    anyway: bool = False
    road: str = BY_TRANSCRIPT  # how a replay gives a station's part back (package 42)
    words: list[str] = field(default_factory=list)


def stamp_of(data: dict[str, Any]) -> dict[str, Any] | None:
    """The stamp a save or a checkpoint's header carries, or None for one written before
    package 37d."""
    stamp = data.get("build")
    return dict(stamp) if isinstance(stamp, dict) and stamp.get("rules") else None


def same_build(stamp: dict[str, Any] | None) -> bool:
    """Whether a stamp is this build's: the same fingerprint of the rules (the name is
    set by hand and is for the reader)."""
    return stamp is not None and stamp.get("rules") == build_stamp()["rules"]


def played_under(data: dict[str, Any]) -> list[dict[str, Any] | None]:
    """Every build a save's game was played under, oldest first (`"builds"`; None for one
    from before the stamp): the build that wrote it alone, for a save without the list."""
    builds = data.get("builds")
    if not isinstance(builds, list) or not builds:
        return [stamp_of(data)]
    return [dict(b) if isinstance(b, dict) and b.get("rules") else None for b in builds]


def transcripts_in(data: dict[str, Any]) -> dict[str, int]:
    """The stations whose transcripts a save holds, each with the count of its recorded
    replies and stops: what a replay would hand back."""
    out: dict[str, int] = {}
    for record in data.get("agents") or []:
        entries = record.get("transcript") or []
        if entries:
            out[str((record.get("station") or {}).get("name") or "station")] = len(entries)
    for block in data.get("hulls") or []:  # package 84, step 8: "raven/captain"
        for record in block.get("agents") or []:
            entries = record.get("transcript") or []
            if entries:
                name = str((record.get("station") or {}).get("name") or "station")
                out[f"{block.get('id')}/{name}"] = len(entries)
    return out


def _ship_names(data: dict[str, Any]) -> dict[str, str]:
    """The other ships of a save's scenario by id, with their names (package 138, its
    second pass: a station is named by its ship, not by a hull's id)."""
    out: dict[str, str] = {}
    for ship in (data.get("scenario") or {}).get("ships") or []:
        if isinstance(ship, dict) and ship.get("id") and ship.get("name"):
            out[str(ship["id"])] = str(ship["name"])
    return out


def _transcript_words(transcripts: dict[str, int], data: dict[str, Any] | None = None) -> str:
    names = _ship_names(data or {})

    def whose(name: str) -> str:
        hid, _, station = name.rpartition("/")
        if hid and hid in names:
            return f"the {names[hid]}'s {station}'s transcript"
        if hid:
            # a hull made in play, of no ship of the scenario's: no id said (the lead's
            # third word on package 138)
            return f"the {station}'s transcript aboard another ship"
        return f"the {station}'s transcript"

    said = [
        f"{whose(name)} ({n} {'reply' if n == 1 else 'replies'})" for name, n in transcripts.items()
    ]
    return ", ".join(said[:-1]) + (" and " if len(said) > 1 else "") + said[-1]


def _why_words(why: str) -> str:
    """Why a save's checkpoint was not used, as a clause after "since" (package 138, its
    second pass: a load to a tick read "since not read: the game is ..."; its third, the
    checkpoint's reach is no word for the player and is not said)."""
    m = re.fullmatch(UNTIL_WHY.format(tick=r"(\d+)"), why)
    if m:
        return f"the game is loaded to tick {m.group(1)}, short of its end"
    return why


TAKEN_UP_WORDS = (
    "A station taken up from here begins again from its brief and its journal, not from its "
    "conversation as it was played; its deck and the captain's leave stand as at the save."
)


def first_reply_tick(data: dict[str, Any]) -> int | None:
    """The tick of the first reply any station of a save recorded, or None."""
    ticks = [
        int(e.get("tick") or 0)
        for r in agent_records(data)
        for e in r.get("transcript") or []
        if "reply" in e
    ]
    return min(ticks) if ticks else None


def stamp_at(data: dict[str, Any], tick: int) -> str:
    """The ship's time at a tick of a save's game, in the log's words."""
    from datetime import timedelta

    from freesail import units

    start = Scenario.from_dict(data["scenario"]).start_time
    return units.time_stamp(start + timedelta(seconds=int(tick)))


# The road of a save from before each station's reply was kept in its place, said of a load
# whose replay held to the play (`placed_words`); where the replay parts, its first
# sentence says the road alone and does not claim what the next denies (carried fault 148,
# its item 4: "which give the log as it was played", then "Its replay parted").
BY_ACTS_WORDS = (
    "This save is from before each station's reply was kept in its place, so it was "
    "replayed by its stations' acts"
)
BY_ACTS_AS_PLAYED = ", which give the log as it was played."
# ...and another build's save replayed by its acts, said so where it held, and by its acts
# alone where it parted (carried fault 148: two stations did not play as they played)
AS_THEY_PLAYED = ", its stations as they played, each order and word at its moment"
BY_THEIR_ACTS = ", by its stations' acts"


def placed_words(data: dict[str, Any], road: str, same: bool = True) -> list[str]:
    """The loader's words for a save with a station in it whose replies were not kept with
    their places (package 138): replayed by its stations' acts where they are whole in it,
    the log as it was played on this build (`same`), and on another the rule's own words
    have said where it may differ; else as before, with the tick from which it may part."""
    if not agent_records(data) or replies_placed(data):
        return []
    if road == BY_ACTS:
        if not same:
            return [TAKEN_UP_WORDS]
        return [BY_ACTS_WORDS + BY_ACTS_AS_PLAYED, TAKEN_UP_WORDS]
    first = first_reply_tick(data)
    if first is None:
        return []
    return [
        "This save is from before each station's reply was kept in its place, and before its "
        "stations' acts were kept whole: its stations' replies are given again where this "
        f"replay asks for them, so from {stamp_at(data, first)}, tick {first}, its stations' "
        "first reply, its replay may part from the game as it was played."
    ]


def _hull_pairs(data: dict[str, Any], world: Any) -> list[tuple[str, dict[str, Any], Any]]:
    """Each block of a save with the replayed hull it is of, by id (package 138, its second
    pass): the save's top block is the game's first hull's whichever ship the drivers follow
    at the end (`World.save` writes it so), and each of `hulls` the hull of its id; a hull
    the replay has not made (a load to a tick before her) is left out."""
    first = world.__dict__.get("_own") or world
    out: list[tuple[str, dict[str, Any], Any]] = [("", data, first)]
    hulls = world.__dict__.get("hulls") or {}
    for block in data.get("hulls") or []:
        hull = hulls.get(str(block.get("id") or ""))
        if hull is not None and hull is not first:
            out.append((str(block.get("id")), block, hull))
    return out


def _ship_name(world: Any, hid: str, hull: Any) -> str:
    """A hull's ship as the loader's words name her (package 138): "the Renard" by her name;
    where she has none, what she is, as the log names a sail ("a brig"), else "a sail";
    never by a hull's id (its third pass)."""
    name = getattr(getattr(hull, "ship", None), "name", None)
    vessel = None
    if hid and getattr(world, "vessels", None) is not None:
        vessel = world.vessels.find(hid)
    if not name and vessel is not None:
        name = getattr(vessel, "name", None)
    kind = str(getattr(vessel, "kind", "") or "")
    if name and vessel is not None and _placeholder(vessel, str(name)):
        # a far sail made with no name is "cutter 1" to the program and a cutter to the
        # log (package 138's follow-ups: "holds her as the cutter 1")
        name = None
    if name:
        return _the(name)
    if not hid:
        return "the ship"
    return kind if kind.startswith(("a ", "an ")) else "a sail"


def _placeholder(vessel: Any, name: str) -> bool:
    """Whether a vessel's name is the one `ships.vessel_from_spec` gives a ship made with
    none (her description and a number), not a name of hers."""
    import re

    described = str(getattr(vessel, "description", "") or "")
    return bool(described) and re.fullmatch(re.escape(described) + r" \d+", name) is not None


def _digests_at(log: Any, counts: list[int]) -> dict[int, str]:
    """The first sixteen figures of the digest of a log's first n lines, for each n of
    `counts` the log reaches (as `log_marks_of` keeps them)."""
    import hashlib

    from freesail.core.events import _canonical, _json_default

    wanted, out = set(counts), {}
    h = hashlib.sha256()
    for n, e in enumerate(log, start=1):
        if n > max(wanted, default=0):
            break
        h.update(
            json.dumps(_canonical(e.to_dict()), sort_keys=True, default=_json_default).encode()
        )
        h.update(b"\n")
        if n in wanted:
            out[n] = h.hexdigest()[:16]
    return out


WHOLE = -1  # `log_parting`: a block's log checked to its end


def _log_blocks(data: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """Each block of a save that keeps a log's checks, by its hull's id ("" the save's top,
    the game's first hull's): its hull blocks, and the logs of the hulls it keeps no block
    for (`hull_logs`, package 138's third pass: a ship followed with no station aboard)."""
    out = [("", data)]
    out += [(str(b.get("id") or ""), b) for b in data.get("hulls") or [] if isinstance(b, dict)]
    out += [(str(b.get("id") or ""), b) for b in data.get("hull_logs") or [] if isinstance(b, dict)]
    return out


def _marks(block: dict[str, Any]) -> list[tuple[int, int, str, bool]]:
    """A block's marks of its log, in the order of their ticks, each as (tick, lines,
    digest, by_clock): a mark every tenth line (`log_marks`: [lines, tick, digest]) and one
    every ten minutes of the clock (`log_ticks`: [tick, lines, digest], package 138's third
    pass), which holds every line of its tick and before."""
    out = [
        (int(m[1]), int(m[0]), str(m[2]), False)
        for m in block.get("log_marks") or []
        if isinstance(m, list) and len(m) == 3
    ]
    out += [
        (int(m[0]), int(m[1]), str(m[2]), True)
        for m in block.get("log_ticks") or []
        if isinstance(m, list) and len(m) == 3
    ]
    return sorted(out)


def marked(data: dict[str, Any]) -> bool:
    """Whether a save marks its logs along their length (package 138, its second pass): one
    written by a build that does, whether or not its game ran long enough to make a mark (a
    log of nine lines in its first ten minutes has none, and is checked at its end)."""
    return any("log_marks" in b or "log_ticks" in b for _hid, b in _log_blocks(data))


def _mark_past(block: dict[str, Any], until: int, end: int) -> int:
    """The tick of a block's first mark that holds every line of `until` and before: a mark
    by the clock at or past it, a mark of the lines past it (one at the tick itself may be
    followed by more lines of that tick: the gate's reader); the save's end where it has
    none there (its log at the end is checked then)."""
    return min(
        (t for t, _n, _d, by_clock in _marks(block) if t > until or (by_clock and t == until)),
        default=end,
    )


def check_to(data: dict[str, Any], until_tick: int | None) -> int | None:
    """How far a load to a tick replays the game on to check its log (package 138, its
    third pass; the lead's rule: as far as the first mark at or past the tick, and to the
    log's end where the tick lies past the last): the tick after the latest of the blocks'
    marks needed, so that every line of its tick is made, or the save's end. None for a
    whole load, or a save with no marks of its log."""
    end = int(data["end_tick"])
    if until_tick is None or int(until_tick) >= end or not marked(data):
        return None
    until = int(until_tick)
    return min(max(_mark_past(b, until, end) for _hid, b in _log_blocks(data)) + 1, end)


def log_parting(
    block: dict[str, Any], log: Any, until: int, reach: int, end: int
) -> tuple[int | None, tuple[int, int] | None]:
    """How far a block's log could be checked against the play's, and where the replay's log
    parts from it (package 138): `(checked_to, where)`. The replay's `log` is made to the
    tick `reach`; a load to the tick `until` checks it on to the block's first mark at or
    past it (its third pass), and a whole load every mark and the log at the end.
    `checked_to` is `WHOLE` where the whole log was checked; the tick of the last mark
    checked; None where nothing could be. `where` is (after, by): between the tick of the
    last mark it agrees with and the tick of the first it does not, or the save's end where
    the marks agree and the log at the end does not (after -1: a save with no marks); None
    where it agrees."""
    limit = end if until >= end else _mark_past(block, until, end)
    marks = [m for m in _marks(block) if m[0] <= limit and (m[0] < reach or reach >= end)]
    saved_end = block.get("log_end") if limit >= end and reach >= end else None
    ticks = [int(e.tick) for e in log]
    # the count of a mark by the clock in the replay's log: the lines before the first
    # later than its tick, as the save counted them (`world.log_checks`)
    counts, k = [], 0
    for t, n, _d, by_clock in marks:
        if not by_clock:
            counts.append(n)
            continue
        while k < len(ticks) and ticks[k] <= t:
            k += 1
        counts.append(k)
    again = _digests_at(log, counts)
    after, reached = 0, None
    for (t, n, d, _c), count in zip(marks, counts, strict=True):
        if count != n or again.get(n, "" if n else _EMPTY) != d:
            return reached, (after, t)
        after, reached = t, t
    if isinstance(saved_end, dict):
        if len(log) != saved_end.get("lines") or log.digest() != saved_end.get("digest"):
            # after -1: a save of the first build, its log kept at its end alone; a save of
            # this one too short for a mark parts between its start and its end
            first_build = not marks and "log_marks" not in block and "log_ticks" not in block
            return reached, (-1 if first_build else after, end)
        return WHOLE, None
    return reached, None


_EMPTY = hashlib.sha256().hexdigest()[:16]  # the digest of no line


def _entry_key(entry: dict[str, Any], keys: Any) -> tuple[Any, ...]:
    return tuple((k, entry.get(k)) for k in keys)


def journal_notes(data: dict[str, Any], world: Any, until: int) -> list[dict[str, Any]]:
    """Each station's journal whose replay is not the one the save holds (package 138, its
    second pass): its ship, its name, the first tick it differs at, how many entries
    differ and how many the play's holds; a journal under a name the replay has and the save
    has not, as one of none. A journal is one person's, shared by the stations he holds and
    pointed at by a station's name only from his coming there (`holders_journal`): at a load to
    a tick, a difference under one name is let be where the play's journal is one of the
    replay's under another and the replay's is one of the play's under another, each cut at
    the tick, so that a load to a tick before he came is not told one. A load to a tick
    compares the entries before it."""
    end = int(data["end_tick"])
    whole = until >= end

    def cut(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return entries if whole else [e for e in entries if int(e.get("tick") or 0) < until]

    pairs = _hull_pairs(data, world)
    replayed: list[list[dict[str, Any]]] = [
        cut(j.save()) for j in (getattr(world, "person_journals", None) or {}).values()
    ]
    for _hid, _block, hull in pairs:
        replayed += [
            cut(j.save())
            for j in (getattr(hull, "__dict__", {}).get("agent_journals") or {}).values()
        ]
    saved_all = [
        cut(list(v))
        for _hid, block, _hull in pairs
        for v in (block.get("agent_journals") or {}).values()
    ]

    def same(a: list[dict[str, Any]], b: list[dict[str, Any]], keys: Any) -> bool:
        return [_entry_key(e, keys) for e in a] == [_entry_key(e, keys) for e in b]

    found: list[dict[str, Any]] = []
    for hid, block, hull in pairs:
        journals = getattr(hull, "__dict__", {}).get("agent_journals") or {}
        saved_journals = block.get("agent_journals") or {}
        names = list(saved_journals) + [n for n in journals if n not in saved_journals]
        for name in names:
            played = cut(list(saved_journals.get(name) or []))
            j = journals.get(name)
            if j is None or not j.entries:
                # a visitor's journal kept under his station's key aboard the ship he visits,
                # which the replay keeps under his own station's name at home: compared there
                # (package 138's follow-ups: one of the owner's saves said the prize master's
                # notes twice, and his captain's every entry as differing, though the replay
                # held them all under the Lynx's own names)
                j = _home_journal(pairs, str(name)) or j
            again = cut(j.save()) if j is not None else []
            # what the saved entry holds, and no key a later build writes besides (a journal
            # from before package 37g has no `by`); the replay's own where the save has none
            keys = sorted({k for e in played for k in e}) or sorted({k for e in again for k in e})
            if same(played, again, keys):
                continue
            if (
                not whole
                and any(same(played, r, keys) for r in replayed)
                and (j is None or any(same(again, p, keys) for p in saved_all))
            ):
                continue  # the person's journal, under another name at this tick
            first, differ = _entries_differ(played, again, keys)
            found.append(
                {
                    "ship": _ship_name(world, hid, hull),
                    "station": str(name),
                    "tick": first,
                    "differ": differ,
                    "of": len(played),
                    # the journal itself: one person's is one object under each of his
                    # stations' names (`holders_journal`); two people's alike are two (the gate's
                    # reader: keyed on what they held, two stations alike were said as one)
                    "_journal": id(j) if j is not None else ("none", hid, str(name)),
                }
            )
    # one person's journal, shared by the stations he holds (a visitor's key in the ship he
    # visits and his own at home), said once, under his own station's name (the lead's
    # readers: one journal said twice)
    found.sort(key=lambda n: ", of the " in str(n["station"]))
    seen: set[Any] = set()
    once = []
    for n in found:
        same_journal = n.pop("_journal")
        if same_journal in seen:
            continue
        seen.add(same_journal)
        once.append(n)
    return once


def _home_journal(pairs: list[tuple[str, dict[str, Any], Any]], key: str) -> Any:
    """For a visitor's key ("officer of the watch, of the lynx, aboard the indefatigable"),
    the journal the replay keeps under his station's name in his own ship, if it keeps one;
    else None. His ship is read from the key as the key is made (`movement.visitor_name`:
    her name, else her hull's id, lower-case, its spaces closed up); where two of the
    replay's hulls answer to it, neither is guessed at.

    So a visitor's key under which the replay keeps nothing, or an empty journal, is
    compared with his own journal at home, which in play is the same journal under both
    names (`holders_journal`): where the replay never took him aboard, his notes are said to
    differ only as his own journal differs, and the visit itself is a parting of the log,
    which the log's checks say."""
    if ", of the " not in key or ", aboard the " not in key:
        return None
    station, _, rest = key.partition(", of the ")
    home = " ".join(rest.rpartition(", aboard the ")[0].lower().split())
    from freesail.world.movement import hull_name

    found = [
        hull for _hid, _block, hull in pairs if " ".join(hull_name(hull).lower().split()) == home
    ]
    if len(found) != 1:
        return None
    return (getattr(found[0], "__dict__", {}).get("agent_journals") or {}).get(station)


def _entries_differ(
    played: list[dict[str, Any]], again: list[dict[str, Any]], keys: Any
) -> tuple[int, int]:
    """The tick of the first entry two journals differ at, and how many entries differ:
    those missing, added or changed, the two matched in their order (package 138, its third
    pass: counted place by place, one entry missing early read as every entry after it)."""
    from difflib import SequenceMatcher

    def said(entries: list[dict[str, Any]]) -> list[str]:
        return [json.dumps(_entry_key(e, keys), sort_keys=True, default=str) for e in entries]

    first: int | None = None
    differ = 0
    matcher = SequenceMatcher(None, said(played), said(again), autojunk=False)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            continue
        differ += max(i2 - i1, j2 - j1)
        if first is None:
            ticks = [int(played[i1].get("tick") or 0)] if i1 < len(played) else []
            ticks += [int(again[j1].get("tick") or 0)] if j1 < len(again) else []
            first = min(ticks)
    return int(first or 0), differ


def _the(name: str) -> str:
    """A ship's name in a sentence: "the Renard"; a boat's is said so already, and so is one
    whose name begins with its own article ("La Reina")."""
    return name if name.startswith(ARTICLES) else f"the {name}"


ARTICLES = ("the ", "La ", "Le ", "Les ", "L'", "El ", "Los ", "Las ")


def _sea(world: Any) -> list[Any]:
    return list(getattr(getattr(world, "sea_vessels", None), "vessels", None) or [])


def _not_there_words(
    data: dict[str, Any], world: Any, ship: str, tick: int, until: int, lost: bool = False
) -> str:
    """What the loader says of a ship of the save's that was not there in the replay when
    something was first to be done aboard her (`left_out.passed_over`), or that was `lost` in it
    at that tick and lived on in play, of the game to the tick it is handed over at: what the
    save has after that has not come about in it."""
    block = next((b for b in data.get("hulls") or [] if str(b.get("id") or "") == ship), {})
    name = left_out.names_now(data).get(ship, "")
    seated = [
        str((r.get("station") or {}).get("name") or "")
        for r in block.get("agents") or []
        if int(r.get("stationed_tick") or 0) <= until
    ]
    given, followed = left_out.inputs_aboard(data, ship, until, lost)
    acts = [a for a in data.get("station_acts") or [] if str(a.get("ship") or "") == ship]
    hers = [e for e in [*acts, *given] if tick <= int(e.get("tick") or 0) <= until]
    there = left_out.lost_until(data, ship, tick) if lost else None
    if there is not None and there < until:
        until = int(there)  # what an earlier load left out after that was never to be done
    if lost:  # the stations something was done at after that, or that are held at the save's end
        held = [r for r in block.get("agents") or [] if str(r.get("state") or "") != "released"]
        at_the_end = [str((r.get("station") or {}).get("name") or "") for r in held]
        # (a note is written down under the station its writer has at home, a visitor's too)
        after = {
            str(a.get("station") or "")
            for a in acts
            if tick < int(a["tick"]) <= until and "note" not in a
        }
        seated = [s for s in seated if s in at_the_end]
        seated += [s for s in sorted(after) if s not in seated]
        hers = [e for e in hers if tick < int(e.get("tick") or 0) <= until]
    seated += [str(e.get("station") or "") for e in hers if "seated" in e]
    n = sum("order" in e for e in hers)
    orders = f", {n} order{'' if n == 1 else 's'} among it" if n else ""
    # one of her name is there where the replay made its ships in another order, by another number
    alike = bool(name) and any(v.name == name for v in _sea(world))
    said = (
        f"{_the(name) if name else 'a ship of the save'} was not "
        f"{'known for herself' if alike else 'there'} in the replay"
    )
    # (nothing was, aboard one opened for a seat that nobody took: carried fault 264)
    if hers or seated:
        said += f", and what was done aboard her from then is left out{orders}"
    if lost:
        till = "to the save's end"
        if there is not None and there != math.inf:
            till = f"till {stamp_at(data, int(there))}, tick {int(there)}"
        said = (
            f"{_the(name) if name else 'a ship of the save'} was gone in the replay, who was there "
            f"{till} in the game as it was played, and what was done aboard her from then is left "
            f"out{orders}"
        )
    own = str(getattr(getattr(getattr(world, "own", None), "ship", None), "name", "") or "")
    first = getattr(world, "first_hull", None)
    boat = first is not None and ship.startswith(f"{first.id}:")
    # (his orders after the first thing done aboard her: the one that manned her is before it)
    began = min(
        (int(a.get("after_inputs") or 0) for a in acts if int(a["tick"]) >= tick), default=0
    )
    after = [id(e) for e in (data.get("inputs") or [])[began:]]
    his = left_out.inputs_aboard(data, left_out.FIRST, until)[0]
    if boat and any("order" in e and "ship" not in e and id(e) in after for e in his):
        # the save does not say when the player was in a boat of his own (carried fault 279)
        said += (
            ", but for any order you gave from her yourself, which was given to "
            f"{_ship_name(world, '', first)} instead"
        )
    his = world.__dict__.get(left_out.HIS) or {}
    if followed and own and his.get("ship") != ship:  # (else he was aboard her, and that is said)
        said += f". You were following her, and are following {_the(own)} now"
    stations = [s for s in dict.fromkeys(seated) if s]
    if not stations:
        return said
    if len(stations) == 1:
        said += f". The {stations[0]}'s station aboard her is left empty"
    else:
        named = f"{', '.join(stations[:-1])} and {stations[-1]}"
        said += f". The stations aboard her are left empty ({named})"
    # and where one gone down into a boat of the game's first ship may be taken up again: aboard
    # the ship herself. Another ship's station of the same name is not hers to give
    if not boat:
        return said
    ours, held = getattr(first, "stations", None), getattr(first, "agents", None) or {}
    from freesail.world.hulls import gone as gone_from_the_sea

    if gone_from_the_sea(first):
        ours = None  # no station is offered aboard a ship gone from the sea
    free = [
        s
        for s in stations
        if ours is not None and ours.aboard(s) and (s not in held or held[s].agent.released)
    ]
    if free:
        own = _ship_name(world, "", first)
        which = "it" if len(stations) == 1 else " and ".join(f"the {s}'s" for s in free)
        said += f"; {which} may be taken up aboard {own}"
    return said


def _missing_hulls(data: dict[str, Any], world: Any, said: set[str]) -> list[str]:
    """What the loader says of each ship the save holds as a hull of her own (a block or a
    hull log) that a whole replay did not make one of: that the save keeps her log, as a
    ship crewed in the game as it was played, and that the replay never crewed her; named
    by the save's block, else by its scenario, and where the save names her nowhere, a ship
    the replay holds as the vessel of that id (package 138, its follow-ups: the save shows
    that she was crewed and no more, and a name from the replay is the replay's)."""
    hulls = world.__dict__.get("hulls") or {}
    names = _ship_names(data)
    # one the replay had, and was done with, where the save cannot tell that she lived on in play
    # (`left_out.lost_until`: a boat of the first ship's in a save from before ships gone were
    # written down): one that it can tell it of is among those said
    had = {str(g["id"]) for g in world.__dict__.get("ships_gone") or []}
    out = []
    for hid, block in _log_blocks(data)[1:]:
        if not hid or hid in hulls or hid in said:
            continue
        name = str(block.get("name") or names.get(hid) or "")
        held = _ship_name(world, hid, None) if not name else ""
        whose = _the(name) if name else "a ship"
        replay_has = f"holds her as {held} and " if held and held != "a sail" else ""
        tail = "never crewed her: the game is not the one played."
        if hid in had:
            tail = "crewed her too, and was done with her before the end: the game is not the one "
            tail += "played."
        out.append(
            f"The save keeps a log of {whose}, crewed as a ship of her own in the game as it "
            f"was played; its replay {replay_has}{tail}"
        )
    return out


def _station_called(world: Any, n: dict[str, Any]) -> str:
    """A station of a journal as the game names it to the player (the lead's addendum to
    its third word on package 138): "the Amazon's officer of the watch"; a visitor's, whose
    journal is kept under his station's key ("officer of the watch, of the lynx, aboard the
    indefatigable"), "the officer of the watch of the Lynx, aboard the Indefatigable", each
    ship named once, with her name's capital."""
    key, ship = str(n["station"]), str(n["ship"])
    if ", of the " in key and ", aboard the " in key:
        station, _, rest = key.partition(", of the ")
        of = rest.rpartition(", aboard the ")[0]
        names = [
            str(getattr(getattr(h, "ship", None), "name", "") or "")
            for h in (world.__dict__.get("hulls") or {}).values()
        ] + [str(getattr(getattr(world, "ship", None), "name", "") or "")]
        proper = next((x for x in names if x.lower() == of.lower()), of.title())
        return f"the {station} of the {proper}, aboard {ship}"
    return f"{ship}'s {key}"


def _notes_words(
    data: dict[str, Any], world: Any, notes: list[dict[str, Any]], log: str
) -> list[str]:
    """A station's notes that differ from the play's, said to be read at a glance (the
    lead's addendum): first that they differ and that the log is not touched by it (`log`,
    what the log is: "is the play's", "is as replayed", ...); then one short line a station,
    the earliest first, four at most and the count of the rest with their earliest."""

    def counted(n: dict[str, Any]) -> str:
        # what differs, and what the play wrote: the replay's journal may hold more than the
        # play's (its third pass's reader: "34 of 2 entries")
        differ, of = int(n["differ"]), int(n["of"])
        said = f"{differ} {'entry differs' if differ == 1 else 'entries differ'}"
        if of == 0:
            # not that none was written: the station's name may be another man's book by the
            # save (the journals' reader on de02c661: said of seventeen notes that he had written)
            return f"{said}, which the save's journal of the station has not"
        if differ > of:
            return f"{said}, where the play wrote {of}"
        return f"{said}, of {of} written in play"

    notes = sorted(notes, key=lambda n: int(n["tick"]))
    who = "One station's notes differ" if len(notes) == 1 else "Some stations' notes differ"
    out = [f"{who} from the play's; the log is not touched by it, and {log}."]
    for n in notes[:4]:
        out.append(
            f"{_cap(_station_called(world, n))}: from {stamp_at(data, int(n['tick']))}, tick "
            f"{n['tick']}; {counted(n)}."
        )
    rest = notes[4:]
    if rest:
        t = int(rest[0]["tick"])
        out.append(
            f"And {len(rest)} more {'station' if len(rest) == 1 else 'stations'}, the earliest "
            f"from {stamp_at(data, t)}, tick {t}."
        )
    return out


UNMARKED_WORDS = (
    "This save was made before its log was marked along its length, so its replay cannot be "
    "checked against the game as it was played."
)


def _log_pairs(data: dict[str, Any], world: Any) -> list[tuple[str, dict[str, Any], Any]]:
    """`_hull_pairs`, and each hull log a save keeps with no block (package 138, its third
    pass), with the replayed hull of its id where the replay has made her."""
    out = _hull_pairs(data, world)
    hulls = world.__dict__.get("hulls") or {}
    for block in data.get("hull_logs") or []:
        hull = hulls.get(str(block.get("id") or "")) if isinstance(block, dict) else None
        if hull is not None and hull is not out[0][2]:
            out.append((str(block.get("id")), block, hull))
    return out


def _cap(words: str) -> str:
    return words[:1].upper() + words[1:]


def parting_words(
    data: dict[str, Any],
    world: Any,
    until_tick: int | None,
    down: list[tuple[int, str]] | None = None,
    before: int | None = None,
) -> list[str]:
    """`_parting_words`, and each ship the replay had not to go on with (`left_out.passed_over`)
    said whatever parted before her: her stations are empty in the game handed over. With them,
    in the order of their ticks, the lines of `down` (`_ships_foundered`). A moment to load to
    is offered of each, but where it is not before the tick `before`, at which the load stops."""
    gone: list[dict[str, Any]] = []
    out = _parting_words(data, world, until_tick, gone, before)
    more: list[tuple[int, str]] = []
    for f in gone:
        if not any(f["why"] in ln for ln in out):
            t = int(f["tick"])
            more.append((t, f"At {stamp_at(data, t)}, tick {t}, {f['why']}."))
    end = int(data["end_tick"])
    carried = _carried_words(data, end if until_tick is None else min(int(until_tick), end))
    return out + [ln for _t, ln in sorted([*more, *(down or [])], key=lambda m: m[0])] + carried


def _empty_at_home(data: dict[str, Any], world: Any, until: int, lost: set[str]) -> str:
    """The stations of ships that are there, held from before the tick `until` to the save's end in
    the game as it was played, and held by nobody in the replay that lost a ship: their men may
    have been aboard her."""
    from freesail.agents.harness import harnesses_of

    held = {str(h.ident) for _hull, h in harnesses_of(world) if h.started and not h.agent.released}
    held |= set(world.__dict__.get(left_out.POSTS) or ())  # and hers, lost with her
    blocks = [("", data), *((str(b.get("id") or ""), b) for b in data.get("hulls") or [])]
    empty = []
    for ship, block in blocks:
        if ship in lost or (ship and ship not in (world.__dict__.get("hulls") or {})):
            continue
        for r in block.get("agents") or []:
            name = str((r.get("station") or {}).get("name") or "")
            ident = str(r.get("ident") or f"{ship or left_out.FIRST}/{name}")
            if str(r.get("state") or "") == "released" or int(r.get("stationed_tick") or 0) > until:
                continue
            hull = world.hulls[ship] if ship else world.first_hull
            # by who is there, and not by the seats' numbers alone: a second to have a station is
            # given, by the acts, the number of the first, who was lost in his prize
            now = (getattr(hull, "agents", None) or {}).get(name)
            if now is not None and now.started and not now.agent.released:
                continue
            if ident not in held:
                empty.append(f"{_ship_name(world, ship, hull)}'s {name}'s")
    if not empty:
        return ""
    named = empty[0] if len(empty) == 1 else f"{', '.join(empty[:-1])} and {empty[-1]}"
    many = len(empty) > 1
    return (
        f"{_cap(named)} {'stations are' if many else 'station is'} empty too, which "
        f"{'were' if many else 'was'} held to the save's end in the game as it was played"
    )


def _orders_from(data: dict[str, Any], at: int, until: int) -> int:
    """How many orders that name no ship he gave from a place among the inputs on, to a tick or till
    he followed another by a driver's word."""
    n = 0
    for e in (data.get("inputs") or [])[at:]:
        if int(e.get("tick") or 0) > until:
            break
        if (e.get("line") or {}).get("kind") == "driver.follow":
            break
        n += "order" in e and not e.get("ship")
    return n


def _where_he_is_words(data: dict[str, Any], world: Any, until: int) -> list[str]:
    """What became of the player whom the replay lost a ship under (`left_out.handed_over_in`): how
    many of his orders are left out, and where he is and since when."""
    his = left_out.handed_over_in(world)
    if his is None or not his["now"]:
        return []
    names = left_out.names_now(data)
    hers = names.get(his["ship"], "")
    her = _the(hers) if hers else "a ship of the save"
    put = _ship_name(world, "", (world.__dict__.get("hulls") or {}).get(his["put"]) or world.own)
    n, (tick, at) = int(his["left"]), his["at"]
    said = f"You were aboard {her} when the replay lost her."
    if n:
        said += (
            f" {n} order{' you gave' if n == 1 else 's you gave'} from then on, aboard her or in "
            f"a boat, {'is' if n == 1 else 'are'} left out."
        )
    older = "his_moves" not in data
    if at is None:
        said += f" You are handed over aboard {put}."
        if older:
            said += " This save does not say when you left her" + (
                ": some of those may have been given in another ship." if n else "."
            )
    else:
        moment = f"From {stamp_at(data, tick)}, tick {tick}"
        done = _orders_from(data, at, until)
        given = f"{done} order{'' if done == 1 else 's'}"
        if older:
            why = "when she was lost, your boat called already" if his["called"] else ""
            said += (
                f" {moment}, {why or 'when you called your boat'}, you are aboard {put}, and what "
                "you ordered from then on is given there"
            ) + (
                f": {given}. This save does not say when you were home, so the first of those may "
                f"have been given aboard {her}."
                if done
                else ". This save does not say when you were home."
            )
        else:
            said += (
                f" {moment}, you are aboard {put}, as you were in the game as it was played, and "
                f"what you ordered from then on is given there{f': {given}' if done else ''}."
            )
    return [said]


def _sunk_words(data: dict[str, Any], world: Any, until: int) -> list[str]:
    """What the loader says of a ship who is lost in the replay at the moment loaded and is not yet
    let go, which is done once a minute, where the save shows that she lived on in play."""
    out = []
    for v in world.vessels.vessels:
        if v.crew is None or not v.done or v.crew is world.first_hull:
            continue
        gone = sum(str(g["id"]) == str(v.id) for g in world.ships_gone or [])
        there = left_out.lost_until(data, str(v.id), until, gone)
        if there is not None and min(there, int(data["end_tick"])) - until >= 60:
            out.append(
                f"{_cap(_ship_name(world, str(v.id), v.crew))} is lost in the replay at the moment "
                "loaded, and will be gone within the minute; she lived on in the game as it was "
                "played. Load it with an earlier --until to have her."
            )
    return out


def _carried_words(data: dict[str, Any], until: int) -> list[str]:
    """What the loader says of each ship an earlier load's replay lost (`left_out`'s `since`), her
    part carried in the save and not played."""
    return [
        f"{_cap(_the(str(b.get('name') or 'a ship')) if b.get('name') else 'a ship')} was lost at "
        f"{stamp_at(data, int(b['since']))}, tick {int(b['since'])}, as an earlier load of this "
        "game replayed it, who lived on in the game as it was first played. What was done aboard "
        "her there after that is kept in the save, and is not played."
        for b in data.get("left_out") or []
        if "since" in b and int(b["since"]) <= until
    ]


def _parting_words(
    data: dict[str, Any],
    world: Any,
    until_tick: int | None,
    gone: list[dict[str, Any]],
    before_tick: int | None = None,
) -> list[str]:
    """The loader's words where its replay has parted from the play (package 138; its
    second pass, the lead's rule: the log is said to part only where the log is shown to
    part). Each hull's log is checked against the save's marks and its log at the end: where
    one parts, between which ticks, and what the loader first noticed there (a recorded
    reply that could not be given at its place, a station's journal that differs), and the
    system the save was made on where it is another; a ship of the save's that a whole
    replay has not made is a parting too. A load to a tick checks the log on to the save's
    first mark at or past it, by a copy of its replay run on (`replay`'s `check_to`; its
    third pass), and says where its check stopped where it could not reach. A station's
    journal that differs outside that span, or where no log parts, is said in plain words,
    with the log as checked. A save with no marks is told so once. Nothing more when it
    agrees. A parted replay is said, never refused."""
    end = int(data["end_tick"])
    until = end if until_tick is None else min(int(until_tick), end)
    whole = until >= end
    checked = check_world(world)
    logs = checked if checked is not None else world
    reach = int(checked.clock.tick) if checked is not None else until
    noted = [
        f for f in world.__dict__.pop("replay_partings", None) or [] if int(f["tick"]) <= until
    ]
    if checked is not None:
        noted += [
            f
            for f in checked.__dict__.pop("replay_partings", None) or []
            # (one met past the tick handed over may be dated before it, at the refused order
            # that led to it: carried fault 148)
            if (until < int(f["tick"]) or f.get("sure")) and int(f["tick"]) <= reach
            if f not in noted and f["why"] != left_out.LOST  # she is there in the game handed over
        ]
    for f in [f for f in noted if f["why"] == left_out.UNPLACED]:
        noted.remove(f)  # no parting of itself: what is said of the game handed over
        name = left_out.names_now(data).get(str(f["ship"]), "")
        f["why"] = (
            f"the {f['station']}'s station of {_the(name)} is left empty: she was gone by the time "
            "of the save"
            if name
            else f"the {f['station']}'s station of a ship the save has no name for could not be "
            "placed, and is left empty: she was gone by the time of the save, and what was done "
            "aboard her may have been done aboard another in the replay"
        )
        gone.append(f)
    for f in noted:
        if f["why"] == left_out.APART:
            hull = (world.__dict__.get("hulls") or {}).get(str(f["ship"]))
            name = left_out.names_now(data).get(str(f["ship"]), "")
            ship = _the(name) if name else "another ship"
            if hull is not None:
                ship = _ship_name(world, str(f["ship"]), hull)
            from freesail.world.hulls import gone as gone_from_the_sea

            if hull is not None and gone_from_the_sea(hull):
                # the game's first hull, kept and gone (carried fault 583): a save of a build
                # from before it may have him aboard her after she sank
                f["why"] = (
                    f"you were aboard {ship} in the game as it was played, after she had gone "
                    "down: she is gone in this one, and a ship gone takes nobody aboard. What "
                    "you ordered there is given to the boat or the ship you are in instead"
                )
            elif hull is not None:
                f["why"] = (
                    f"in the game as it was played you were with {ship}, and in the replay you "
                    "were not. You are kept where the save has you, and what you "
                    "ordered there is given there"
                )
            else:  # (a boat of his own the most often: carried fault 279)
                f["why"] = (
                    f"you were aboard {ship} in the game as it was played, who is not there in "
                    "the replay. What you ordered there is given to the ship you are in instead"
                )
            if int(f["tick"]) <= until:
                # said whatever parted before it, for it is of where the player is handed over
                gone.append({"tick": f["tick"], "why": f["why"], "ship": ""})
    for f in [f for f in noted if f["why"] in (left_out.NOT_THERE, left_out.LOST)]:
        ship, t = str(f["ship"]), int(f["tick"])
        if any(ship == g["ship"] for g in gone):
            noted.remove(f)  # by the copy that ran on, once more
            continue
        lost = f["why"] == left_out.LOST
        f["why"] = _not_there_words(data, world, ship, t, until, lost)
        there = int(f.get("there", max(0, t - 1)))
        if lost and (before_tick is None or there < before_tick):
            f["offer"] = f". To take the game up while she was there, load it with --until {there}"
        gone.append(f)
    notes = journal_notes(data, world, until)
    reached: list[tuple[int | None, str, Any]] = []
    parts = []
    for hid, block, hull in _log_pairs(data, logs):
        log = getattr(hull, "log", None)
        if log is None:
            continue
        checked_to, where = log_parting(block, log, until, reach, end)
        reached.append((checked_to, hid, hull))
        if where is not None:
            parts.append((where, hid, hull))
    lost_ones = [f for f in gone if f.get("his") is not None]
    if lost_ones and (empty := _empty_at_home(data, world, until, {str(f["ship"]) for f in gone})):
        lost_ones[0]["why"] += f". {empty}"
    for f in gone:
        f["why"] += f.pop("offer", "")
    said = {str(f["ship"]) for f in gone} | {*(world.__dict__.get("hulls") or {})}
    missing = _missing_hulls(data, logs, said) if reach >= end else []
    out: list[str] = []
    unmarked = not marked(data) and not (whole and isinstance(data.get("log_end"), dict))
    if unmarked:
        out.append(UNMARKED_WORDS)
    sure = sorted((f for f in noted if f.get("sure")), key=lambda f: int(f["tick"]))
    first_by = min(p[0][1] for p in parts) if parts else None
    if sure and (first_by is None or int(sure[0]["tick"]) <= first_by):
        # a parting the replay knows of itself (carried fault 148), at or before any the
        # log's marks show, whatever the marks: said at its tick, with what it is in the
        # game's own words
        t = int(sure[0]["tick"])
        out.append(
            f"Its replay parted from the game as it was played at {stamp_at(data, t)}, tick "
            f"{t}: {_noted_why(logs, sure[0]).rstrip('.')}. From there the game is another "
            "from the same beginning."
        )
        # what else it knows it parted in after that, three at the most (on v3.1-1 a station
        # away from its ship, and hours after it two visitors who never came)
        seen = {(sure[0]["ship"], sure[0]["station"])}
        for f in sure[1:]:
            if (f["ship"], f["station"]) in seen or len(seen) > 3:
                continue
            seen.add((f["ship"], f["station"]))
            out.append(
                f"It parted further at {stamp_at(data, int(f['tick']))}, tick {int(f['tick'])}: "
                f"{_noted_why(logs, f).rstrip('.')}."
            )
        if not whole and until < t:
            # a load to a tick before it: the game handed over is the replay's to that tick
            out.append(
                f"The game is handed over at {stamp_at(data, until)}, tick {until}, before "
                "that moment."
            )
        out += missing
        before = [n for n in notes if int(n["tick"]) < t]
        if before:
            log = f"was the play's until {stamp_at(data, t)}, tick {t}"
            # (of a log with nothing to check it by, no more is said than that)
            out += _notes_words(data, world, before, "is as replayed" if unmarked else log)
        return out
    if parts or missing:
        span = (0, end)
        if parts:
            (after, by), hid, hull = min(parts, key=lambda p: (p[0][1], p[0][0]))
            span = (after, by)
            whose = f"{_ship_name(logs, hid, hull)}'s log"
            if after < 0:
                # a save with the log at its end and no marks (package 138's first build)
                n, saved = len(hull.log), (block_end(data, hid) or {})
                counted = (
                    f"{n} lines where the play had {saved.get('lines')}"
                    if n != saved.get("lines")
                    else f"its {n} lines as many as the play's, but not the same"
                )
                out.append(
                    f"Its replay is not the game as it was played: {whose} at the save's end "
                    f"is not the one the save was written with ({counted}). From some tick "
                    "before it the log is another game's from the same beginning."
                )
                span = (0, end)
            else:
                where = (
                    f"at {stamp_at(data, by)}, tick {by}"
                    if after == by
                    else f"between {stamp_at(data, after)}, tick {after}, and "
                    f"{stamp_at(data, by)}, tick {by}"
                )
                said = (
                    f"Its replay parted from the game as it was played {where}. From there "
                    f"{whose} is another game's from the same beginning."
                )
                # (`after` at the tick itself is a mark of the lines, which more lines of its
                # tick may follow; one by the clock there would hold the tick whole, and the
                # check would have stopped at it)
                if not whole and after <= until < by:
                    # the tick handed over inside the span: the game handed over may be the
                    # play's yet (the lead's readers: a parting planted after the tick was
                    # said against the game handed over, the play's line for line)
                    said = (
                        f"Its replay parted from the game as it was played {where}, in "
                        f"{whose}. The game is handed over at {stamp_at(data, until)}, tick "
                        f"{until}, within that span: the parting may lie before that moment "
                        "or after it."
                    )
                out.append(said)
                # at one tick, what the replay noted before the notes that differ from it
                signs = [
                    (int(f["tick"]), 0, _noted_why(logs, f))
                    for f in noted
                    if after <= int(f["tick"]) <= by
                ] + [
                    (int(n["tick"]), 1, f"{_station_called(logs, n)}'s notes differ")
                    for n in notes
                    if after <= int(n["tick"]) <= by
                ]
                if signs:
                    t, _, why = min(signs)
                    out.append(
                        f"In that span the loader first noticed, at {stamp_at(data, t)}, tick "
                        f"{t}, that {why}; the parting may have begun before it."
                    )
        out += missing
        made, here = data.get("system"), system_stamp()
        if isinstance(made, dict) and made != here:
            out.append(
                f"It was made on another system ({made.get('kind')}, Python "
                f"{made.get('python')}; this is {here['kind']}, Python {here['python']}): a "
                "long day's last hours can sail otherwise on another system, which may be the "
                "reason."
            )
        before = [n for n in notes if int(n["tick"]) < span[0]]
        if before:
            out += _notes_words(
                data,
                world,
                before,
                f"was the play's until {stamp_at(data, span[0])}, tick {span[0]}",
            )
        return out
    # how far each log was checked: through its end, or a mark at or past the tick handed
    # over; else short of the tick (the copy that runs on could not be made), and the
    # stretch from there to the tick said to be as replayed and not checked
    short = [
        (r, hid, hull)
        for r, hid, hull in reached
        if r != WHOLE and (r is None or r < until) and not unmarked
    ]
    log = "is the play's"
    if unmarked:
        log = "is as replayed"
    elif short:
        # each log whose check stopped short of the tick, the one the player is shown first
        # (the lead's B3; its reader of the third pass: one said and the others not)
        own = getattr(world, "own", None)
        short.sort(key=lambda x: (x[2] is not own, -1 if x[0] is None else x[0]))
        for r, hid, hull in short:
            whose = f"{_ship_name(logs, hid, hull)}'s log"
            if r is None:
                out.append(
                    f"{_cap(whose)} could not be checked against the game as it was played "
                    f"before {stamp_at(data, until)}, tick {until}, where it is handed over: it "
                    "is as replayed and not checked."
                )
            else:
                out.append(
                    f"{_cap(whose)} was checked against the game as it was played to "
                    f"{stamp_at(data, r)}, tick {r}; from there to {stamp_at(data, until)}, "
                    f"tick {until}, where it is handed over, it is as replayed and not checked."
                )
        log = "is the play's as far as it was checked"
    if notes:
        out += _notes_words(data, world, notes, log)
    return out


def block_end(data: dict[str, Any], hid: str) -> dict[str, Any] | None:
    """The log at the end a save keeps for a block: its top's (`hid` "") or a hull's."""
    if not hid:
        return data.get("log_end")
    for b in data.get("hulls") or []:
        if str(b.get("id") or "") == hid:
            return b.get("log_end")
    return None


def _noted_why(world: Any, noted: dict[str, Any]) -> str:
    """What the replay noted, the station named with her ship's."""
    why = str(noted["why"])
    if noted.get("station") and why.startswith(("its ", "it ")):
        # each station by her ship, the World's own too (package 138's follow-ups: "the
        # lookout" alone named no ship)
        ship = str(noted.get("ship") or "")
        hull = (world.__dict__.get("hulls") or {}).get(ship) if ship else world
        who = f"{_ship_name(world, ship, hull)}'s {noted['station']}"
        # "its answer ..." of the station's, "it was stood down ..." the station itself
        if why.startswith("its "):
            return f"{who}'s {why[4:]}"
        return f"{who} {why[3:]}"
    return why


# Where the player's own ship, or the one he was in, is gone in the replay alone: the load stops.
HIS_SHIP_GONE = (
    "You were in her, or she was your own, and there is no game to go on with there. To go on all "
    "the same, say --replay-anyway."
)


# ...and of a save from before it said which ship he is in at its end: it is not refused for that.
HIS_SHIP_UNTOLD = (
    "You were in {ship} then, or she was your own; this save does not say which ship you were in "
    "at its end, and you may find yourself in none."
)


def _lost_in_play(
    data: dict[str, Any], block: dict[str, Any], first: bool, until: int
) -> tuple[bool | None, int]:
    """Whether a ship whose hull the game keeps was lost in the game as it was played by the tick
    `until`, and when, as (lost, tick): a save says it of the game's first ship
    (`first_ship_foundered`). One from before that is asked by her log, which keeps still once
    she is lost and nobody is aboard her to follow, where every other rings the bells each half
    hour: the tick is then of the first mark that has all its lines. None where the save cannot
    tell; that her log goes on proves nothing, for it does while the player is in her."""
    end = int(data["end_tick"])
    if first and "first_ship_foundered" in data:
        then = data["first_ship_foundered"]
        return (False, -1) if then is None else (int(then) <= until, int(then))
    last = block.get("log_end")
    if not isinstance(last, dict):
        return None, -1
    still = end
    for t, n, _d, by_clock in reversed(_marks(block)):
        if by_clock and n != int(last.get("lines") or 0):
            break
        still = t if by_clock else still
    return (True, still) if still <= min(until, end - BELLS_S) else (None, -1)


BELLS_S = 1800  # the bells are in every living ship's log


def _he_is_in_her(data: dict[str, Any], world: Any, ship: str, until: int) -> bool | None:
    """Whether the player's person is in a ship at the moment loaded: at the save's end by the
    save's own word (`player_in`), and at an earlier moment as the replay has him, in her still or
    in no other that is there. None for a save from before that word."""
    from freesail.world.knowledge import players_hull_id

    if "player_in" not in data:
        return None
    if until >= int(data["end_tick"]):
        return str(data["player_in"] or "") == ship
    his = players_hull_id(world)
    return his is not None and (his == ship or his not in (world.__dict__.get("hulls") or {}))


def _ships_foundered(
    data: dict[str, Any], world: Any, until_tick: int | None
) -> tuple[list[tuple[int, str]], tuple[int, str] | None]:
    """What the loader says where the player's own ship, the ship his person is in, or the game's
    first, whose hull a game never gives up, went down in the replay when that was another game
    than the one played: a line for each, with its tick; and where the load stops for it, the
    tick and the words. It stops where the player's person is in his own ship or the game's
    first and play is known not to have lost her; for a ship he visits it is said and goes on."""
    end = int(data["end_tick"])
    until = end if until_tick is None else min(int(until_tick), end)
    said: list[tuple[int, str]] = []
    stop = None
    own = getattr(world, "players", None)
    # THE SHIP HIS PERSON IS IN, where she is another's (the door's reader on d79acd3c0, a should):
    # a ship that founders with him in her is kept, so a visitor aboard one that went down in the
    # replay alone was told only that her log was another game's, and not that she went down
    # under him. She is said as his own is; the load goes on.
    from freesail.world.knowledge import players_person

    him = players_person(world)
    in_her = str(getattr(him, "hull", "") or "") if him is not None else ""
    for hid, block, hull in _log_pairs(data, world):
        visited = bool(hid) and hull is not own and str(getattr(hull, "id", "")) == in_her
        if not getattr(hull, "ship_lost", False) or (hid and hull is not own and not visited):
            continue
        down = next((int(e.tick) for e in hull.log.all() if e.kind == "ship.foundered"), None)
        if down is None:
            continue
        checked, where = log_parting(block, hull.log, until, until, end)
        lost, then = _lost_in_play(data, block, not hid, until)
        told = not hid and "first_ship_foundered" in data
        if told and then == down:
            continue
        if where is None:
            # the play's log has it too; or it could be checked no further than some tick before
            # she went down, and only the save's own word can tell
            far = checked == WHOLE or (checked is not None and checked >= down)
            if not told and (far or not marked(data)):
                continue
            where = (max(0, checked or 0), until)
        elif down <= where[0] and not told:
            continue
        at = f"{stamp_at(data, then)}, tick {then}" if then >= 0 else ""
        if lost and told:
            played = f"In the game as it was played she was lost too, at {at}."
        elif lost:
            played = (
                f"In the game as it was played she was lost too, by about {at}: her log has no "
                "line after that."
            )
        elif lost is None:
            played = (
                "Whether she was lost in the game as it was played as well, this save cannot tell."
            )
        else:
            played = f"In the game as it was played she was not lost{f' until {at}' if at else ''}."
        # ten minutes before it, or later where her log was the play's till then
        offered = max(0, down - 600, where[0] if where[0] < down else 0)
        when = "the game's beginning" if not offered else stamp_at(data, offered)
        words = (
            f"At {stamp_at(data, down)}, tick {down}, {_ship_name(world, hid, hull)}"
            f"{', your own ship,' if hull is own else ''} went down in the replay. {played}"
        )
        offer = (
            "To take the game up before she went down in the replay, load it with --until "
            f"{offered}"
        )
        said.append((down, f"{words} {offer}, {when}."))
        if lost is False and not visited and _he_is_in_her(data, world, str(hull.id), until):
            stop = (
                down,
                f"{words} You are in her, and there is no game to go on with there. {offer}, "
                f"{when}; to go on all the same, say --replay-anyway.",
            )
    return said, stop


def after_replay_words(
    data: dict[str, Any], report: LoadReport, world: Any, until_tick: int | None = None
) -> list[str]:
    """What every door that replays a save adds after the replay (package 138): for a save
    without its replies' places, the words of `placed_words` where the rule's words have
    not said them (another build's save replayed as asked); and where it parted.
    `ReplayRefused` where the player's own ship, or the one he was in, is gone in the replay and
    was there in play (carried fault 329), unless it was asked for with `replay_anyway`."""
    out = [w for w in placed_words(data, report.road, report.same_build) if w not in report.words]
    noted = world.__dict__.get("replay_partings") or []
    until = int(data["end_tick"]) if until_tick is None else int(until_tick)
    down, stop = _ships_foundered(data, world, until_tick)
    his = []
    for f in noted:
        if f["why"] != left_out.LOST or not f.get("his") or int(f["tick"]) > until:
            continue
        in_her = _he_is_in_her(data, world, str(f["ship"]), until)
        if in_her:
            his.append(int(f["tick"]))
        elif in_her is None and left_out.HIS not in world.__dict__:
            name = left_out.names_now(data).get(str(f["ship"]), "")
            down.append(
                (int(f["tick"]), HIS_SHIP_UNTOLD.format(ship=_the(name) if name else "her"))
            )
    no_game = HIS_SHIP_GONE if his else stop[1] if stop else ""
    stops = [*his, *([stop[0]] if stop else [])]
    if stop and not his and not report.anyway:
        down = [d for d in down if d[0] != stop[0]]  # it is said last
    # no moment is offered that a load would stop at
    before = min(stops) if stops else None
    parting = parting_words(data, world, until_tick, down, before)
    if no_game and not report.anyway:
        report.how = "refused"
        opened = f"Not loaded: {report.path}." if report.path else "Not loaded."
        # (nothing is handed over by a load that stops)
        parting = [
            ln.replace("The game is handed over at", "The moment asked is") for ln in parting
        ]
        report.words = [opened, *parting, no_game]
        raise ReplayRefused(report)
    if any(w.startswith("Its replay parted") for w in parting):
        # the road said alone where the replay parted (carried fault 148, item 4; and for
        # another build's save, its stations were not all "as they played")
        played, alone = BY_ACTS_WORDS + BY_ACTS_AS_PLAYED, BY_ACTS_WORDS + "."
        report.words[:] = [
            (alone if w == played else w).replace(AS_THEY_PLAYED, BY_THEIR_ACTS)
            for w in report.words
        ]
        out = [alone if w == played else w for w in out]
    out += parting
    left = int(world.__dict__.pop("_notes_left", None) or 0)
    if left:
        out.append(
            f"Whose journal {left} of the notes the stations wrote in play "
            f"{'was' if left == 1 else 'were'} in could not be told from the save: left out."
        )
    return out + followed_log_words(world, until_tick, int(data["end_tick"]))


def check_replay(
    data: dict[str, Any], path: str | Path = "", replay_anyway: bool = False, why: str = NOT_ASKED
) -> LoadReport:
    """The rule for a replay of a save's data, before it is run (`why`: why its
    checkpoint is not used): the report with its words, or `ReplayRefused` for a save from
    another build, or unstamped, that holds a station's transcript and was not asked for
    with `replay_anyway`. A save with something in it that this build does not know is refused
    however it was asked for (`refuse_unknown`)."""
    refuse_unknown(data, path)
    stamp = stamp_of(data)
    # this build's own game: written by it, and played under no other on the way (a game
    # taken up from another build's checkpoint and saved again is not)
    others = [b for b in played_under(data) if not same_build(b)]
    report = LoadReport(
        str(path),
        "replay",
        stamp,
        same_build(stamp) and not others,
        checkpoint=why,
        transcripts=transcripts_in(data),
        anyway=replay_anyway,
    )
    here = build_words(build_stamp())
    if report.same_build:
        report.road = road_of(data)
        report.words = [
            f"Replayed from its journal: {_why_words(why)}. The save is this build's ({here})."
        ]
        report.words += placed_words(data, report.road)
        return report
    if same_build(stamp):
        wrote = (
            f"The save was written by this build ({here}), but the game in it was played in "
            f"part under another ({build_words(others[0])}) and taken up by this one."
        )
    else:
        wrote = f"The save was written by another build ({build_words(stamp)}); this is {here}."
    # a save replayed under this build's rules: what is known said once, the builds' marks
    # last for whoever reports a fault (package 138, its third pass, the lead's B4: "since
    # there is no checkpoint beside the save" led, and "the log may differ only where this
    # build's rules differ" was said of a log no check could hold it to)
    # by its acts wherever a station's acts are whole in it, its transcripts kept or not: a
    # game replayed by its acts and saved again keeps none, its harnesses driven by the acts
    # (carried fault 148: such a save of another build's game, its stations' transcripts
    # empty, was replayed by them, and its stations said and did nothing)
    acts = (bool(agent_records(data)) or lost_a_ship(data)) and acts_whole(data)
    road = AS_THEY_PLAYED if acts else ""
    if same_build(stamp):
        replayed = [wrote, f"It is replayed from its orders under this build's rules{road}."]
    else:
        replayed = [
            f"It was written by another build, and is replayed from its orders under this "
            f"one's rules{road} (written by {build_words(stamp)}; this is {here})."
        ]
    if why not in (NO_CHECKPOINT, NOT_ASKED) and not re.fullmatch(
        UNTIL_WHY.format(tick=r"\d+"), why
    ):
        replayed.append(f"Its checkpoint was not used: {why}.")
    if not report.transcripts and not acts:
        report.words = replayed
        return report
    if acts:
        # its stations' acts are inputs (package 42, spec M6 §14): replayed by them, each
        # at its tick whatever this build's sampling would ask
        report.road = BY_ACTS
        report.words = replayed + placed_words(data, report.road, report.same_build)
        return report
    held = _transcript_words(report.transcripts, data)
    differs = (
        f"It holds {held}, and a replay under this build's rules would not be the game that "
        "was played: a station's orders are not in the journal, and its recorded replies are "
        "handed back wherever today's rules open a sample (a save from before package 42, "
        "whose stations' acts are not inputs)."
    )

    if replay_anyway:
        report.words = [
            wrote,
            f"Replayed all the same, as asked (--replay-anyway), since {_why_words(why)}.",
            f"{differs} Read its log as another game from the same beginning.",
        ]
        return report
    report.how = "refused"
    if re.fullmatch(UNTIL_WHY.format(tick=r"\d+"), why):
        # a load to a tick reads no checkpoint, and is not told of one (the lead's B3)
        report.words = [
            f"Not replayed: {path}." if str(path) else "Not replayed.",
            wrote,
            f"It holds {held}, and a replay under this build's rules would not be the game "
            "that was played: its stations' orders are not in its journal, and their recorded "
            "replies would be given wherever this build asks for them.",
            "Load it under the build that wrote it; to replay it all the same, say "
            "--replay-anyway.",
        ]
        raise ReplayRefused(report)
    report.words = [
        f"Not replayed: {path}." if str(path) else "Not replayed.",
        wrote,
        f"Its checkpoint was not used: {_why_words(why)}.",
        differs,
        "Load it under the build that wrote it, or with its checkpoint beside it (a save is "
        "exact from its checkpoint); to replay it all the same, say --replay-anyway.",
    ]
    raise ReplayRefused(report)


def _heard_again(world: World) -> list[str] | str:
    """What an older checkpoint's stations had leave for, heard again (`reports.heard_at_load`):
    what is to be said of it; or why it could not be done, for the replay's words."""
    from freesail.world import reports

    try:
        return reports.heard_at_load(world)
    except Exception as e:  # noqa: BLE001  (a fault in the hearing shuts no save)
        said = " ".join(str(e).split()) or "no words"
        return (
            f"what the captain had told her officers could not be read ({type(e).__name__}: {said})"
        )


def load_report(
    path: str | Path,
    ship_factory: ShipFactory | None = None,
    replay_anyway: bool = False,
    until_tick: int | None = None,
) -> tuple[World, LoadReport]:
    """A saved game at its last tick with the report of how it was loaded: from its
    checkpoint when one lies beside it, belongs to it and reads (its log's digest
    checked); else by replaying its journal under `check_replay`'s rule, which refuses
    (`ReplayRefused`) another build's game with a station's transcript in it unless
    `replay_anyway`. Every failure to read a checkpoint is "could not be read", with the
    error's words. `until_tick` (package 45c, the owner's note 3 of gate m6a-2: "the
    ability to load a saved game to an earlier tick"): the game replayed to that tick and
    handed over there, everything the save holds after it left out; a checkpoint, being
    the save's last tick, is not read for it."""
    data = load_file(path)
    if until_tick is not None:
        until_tick = int(until_tick)
        if not 0 <= until_tick <= int(data["end_tick"]):
            raise ValueError(
                f"--until {until_tick}: the save runs from tick 0 to tick {data['end_tick']}."
            )
    refuse_unknown(data, path)
    cp = checkpoint_path(path)
    why = NO_CHECKPOINT
    if until_tick is not None:
        why = UNTIL_WHY.format(tick=until_tick)
    elif cp.exists():
        try:
            header, world = read_checkpoint(cp)
            if "world_order_door" not in data:
                # the door its save was played under (package 118): a game loaded from a
                # checkpoint of a save without the mark keeps it for the ticks played, as
                # one loaded by replay does, so that its next save replays them alike
                world.world_order_door_from = int(data["end_tick"]) + 1
            _waking_as_played(world, data)
        except Exception as e:  # noqa: BLE001  (an import error, a class reshaped, a bad file)
            header, world = {}, None
            said = " ".join(str(e).split()) or "no words"
            # one the list has not is said in the game's words (carried fault 204)
            error = "" if isinstance(e, CheckpointRefused) else f"{type(e).__name__}: "
            why = f"{COULD_NOT_BE_READ} ({error}{said})"
        if world is not None:
            if not matches(header, data):
                why = (
                    f"{NOT_THIS_SAVES} (it was written at tick {header.get('end_tick')} of "
                    f"seed {header.get('seed')} after {header.get('inputs_len')} inputs; the "
                    f"save ends at tick {data['end_tick']} of seed {data['seed']} after "
                    f"{len(data.get('inputs') or [])})"
                )
                if _counts_match(header, data):  # as many of each, and not written with it
                    why = (
                        f"{NOT_THIS_SAVES} ({NOT_WITH_IT if header.get('save') else OTHER_BUILDS})"
                    )
            elif world.log.digest() != header.get("digest"):
                why = (
                    f"{COULD_NOT_BE_READ} (the log it holds has not the digest it was written with)"
                )
            else:
                # the game's first ship, foundered under a build that never gave her up, is kept
                # no longer from here (`crews`): AFTER the log was held to its digest, for the
                # giving up writes in her launch's log (the door's reader on c3f756b24: written
                # before, the checkpoint "could not be read")
                from freesail.world.crews import first_hull_kept_no_longer_at_the_load

                first_hull_kept_no_longer_at_the_load(world)
                stamp = stamp_of(data)
                written_by = stamp_of(header)
                report = LoadReport(
                    str(path),
                    "checkpoint",
                    stamp,
                    same_build(stamp),
                    checkpoint_build=written_by,
                    transcripts=transcripts_in(data),
                )
                if not same_build(written_by):
                    report.words += [
                        f"The checkpoint was written by another build "
                        f"({build_words(written_by)}) and is read by this one "
                        f"({build_words(build_stamp())}): the game goes on from where it "
                        "was saved, under this build's rules."
                    ]
                if header.get("second_short"):
                    report.words.append(A_SECOND_SHORT)
                report.words += header["given"]
                report.words += followed_body_words(data, "checkpoint")
                from freesail.world import movement, reports

                heard = _heard_again(world)
                if not isinstance(heard, list):
                    # no save is shut by it: the game is replayed; and one that this build may not
                    # replay is opened as it was saved, with no leave standing
                    why = heard
                    try:
                        check_replay(data, path, replay_anyway, why)
                    except ReplayRefused:
                        heard = [f"{why[0].upper()}{why[1:]}.", *reports.no_leave_at_load(world)]
                if isinstance(heard, list):
                    # his words first, as each stood in the save; then who was left in no boat, and
                    # which ship with nobody to command her, or held and marked as not
                    report.words += heard + movement.in_no_boat_at_load(world)
                    report.words += movement.with_no_captain_at_load(world)
                    report.words += movement.with_a_captain_at_load(world)
                    acts_mod.settle(world)
                    return world, report
    report = check_replay(data, path, replay_anyway, why)
    report.words += followed_body_words(data, "replay")
    # a load to a tick checks its log on to the save's next mark (package 138, its third
    # pass): a copy of the replay runs on past the tick for it, the world handed over the
    # one replayed to the tick
    world = replay(
        data,
        ship_factory,
        until_tick=until_tick,
        road=report.road,
        check_to=check_to(data, until_tick),
    )
    report.words += after_replay_words(data, report, world, until_tick)
    if until_tick is not None and until_tick < int(data["end_tick"]):
        report.words.append(
            f"Replayed to tick {until_tick} of the save's {data['end_tick']} and handed over "
            "there: what the save holds after it is left out, and the game goes on from it."
        )
    # the player's pencil on the chart (package 37n): a replay makes none of it, and a
    # load gives the save's back as the save has it, so that a game loaded at the console
    # and saved again keeps it; the browser's server reads and cleans it for the chart
    # (`ui.server.take_marks`)
    world.chart_marks = [dict(m) for m in data.get("chart_marks") or [] if isinstance(m, dict)]
    # the stations bound and unbound by hand (package 41): a replay re-makes them from their
    # inputs (package 42) and from the world orders that drive them (package 52's
    # `person:`), and a load gives the save's back for a save from before; only when it
    # was replayed to its end, since a binding made after the tick handed over at is
    # not yet made (a person made from words later is nobody yet)
    if hasattr(world, "stations") and (until_tick is None or until_tick >= int(data["end_tick"])):
        world.stations.load(data.get("stations"))
    # the director's budget as the save had it (package 50): a replay by the acts drives
    # no sample, so the day's samples are the save's; the brief is replayed by its input
    budget = (data.get("director") or {}).get("budget")
    if budget and report.how != "checkpoint":
        from freesail.agents.director import DayBudget

        world.director_state = DayBudget.from_dict(budget)
    # last, the log compared and the words of it said: what it writes is no part of the play
    until = int(data["end_tick"]) if until_tick is None else int(until_tick)
    report.words += left_out.held_to(world, data, until)
    report.words += _where_he_is_words(data, world, until) + _sunk_words(data, world, until)
    return world, report


def followed_log_words(world: Any, until_tick: int | None, end: int) -> list[str]:
    """Whose log a replayed game shows, where the drivers follow another ship than the
    game's first (package 138, its second pass): a load to a tick shows the log of the ship
    followed at that tick, and the whole load the one followed at the save's end."""
    d = world.__dict__
    hull = (d.get("hulls") or {}).get(d.get("followed"))
    if hull is None or hull is d.get("_own"):
        return []
    name = _ship_name(world, str(d.get("followed")), hull)
    at = "the save's end" if until_tick is None or until_tick >= end else f"tick {until_tick}"
    return [f"The log shown is {name}'s, the ship followed at {at}."]


def load(
    path: str | Path, ship_factory: ShipFactory | None = None, replay_anyway: bool = False
) -> tuple[World, str]:
    """A saved game at its last tick, from its checkpoint when one lies beside it and
    belongs to it (its log's digest checked), else by replaying its journal. Returns
    the world and how it was loaded: "checkpoint" or "replay" (`load_report` gives the
    whole report; the rule and the refusal are its)."""
    world, report = load_report(path, ship_factory, replay_anyway)
    return world, report.how


def followed_body_words(data: dict[str, Any], how: str) -> list[str]:
    """The loader's words for a save from before the followed hull's far body was kept at
    her truth (package 60, the design's §9.2; the lead's ruling of 2026-11-12) that was
    played aboard another ship than her first (`--ship`, or `follow` of another hull): her
    body stood off her hull there and stands at it here, so the ships about her see another
    sea and the game parts from the one played. No legacy mode: said, not hidden."""
    if data.get("followed_body"):
        return []
    away = False
    for entry in data.get("inputs") or []:
        line = entry.get("line") if isinstance(entry, dict) else None
        if not isinstance(line, dict):
            continue
        kind = str(line.get("kind") or "")
        ship = (line.get("data") or {}).get("ship")
        if kind == "driver.left" or (
            kind == "driver.follow" and ship not in (None, "", "the ship")
        ):
            away = True
            break
    if not away:
        return []
    goes_on = (
        "the game goes on from where it was saved, and from here it is not the game that build "
        "would have played"
        if how == "checkpoint"
        else "the replay agrees with the game as played for its first minutes aboard her and "
        "parts from it after"
    )
    return [
        "This save is from a build before the followed ship's body was kept at her truth, and "
        "was played aboard another ship than her first: her body stood off her hull then and "
        f"stands at it now, so the ships about her see another sea; {goes_on}."
    ]
