"""The save a station's game makes as its model leaves, and one that could not be written (carried
fault 297).

A disk that will not take it is nothing of the leaving model's, which was answered by an error for
it, or told "The game is saved" when it was not. Whoever runs the game is told, by the door that
saves for the station; the save is owed, and is tried again by the real clock of the game's driver
(`tried_again`) until it is written; and while its own leaving is in no save the model is told so
(`unsaved`).

What is owed is kept beside the World and never on it: it is in no log, journal, input, act, save
or checkpoint, for a game that knew of a disk would not be the game its own replay plays."""

from __future__ import annotations

import contextlib
import time
import weakref
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

AGAIN_S = 10.0  # real seconds between two tries (JUDGEMENT)
# To whoever runs the game, on the window its door writes to.
NOT_SAVED = (
    "FreeSail: the game could not be saved to {path} ({reason}): {why}. The leaving stands in the "
    "game as it runs, and the save is tried again until it is written."
)
NEVER_SAVED = (
    "FreeSail: the game ends, and could not be saved to {path} ({reason}): {why}. What is said "
    "there of a leaving is in no save."
)


@dataclass
class SaveOwed:
    """What a game's leavings are owed: whose are in no save yet, why each was to be saved, how to
    ask it again and the real time of the next try; and what whoever runs the game has been told,
    each thing once."""

    left: weakref.WeakSet[Any] = field(default_factory=weakref.WeakSet)
    reasons: tuple[str, ...] = ()
    ask: Callable[[Any], Any] | None = None  # None: nothing refused, or the last try made
    due: float = 0.0
    refused: bool = False
    told: tuple[Any, ...] = ()
    asked: int = 0


# By its World.
_OWED: weakref.WeakKeyDictionary[Any, SaveOwed] = weakref.WeakKeyDictionary()
# The games that have ended: one who leaves after that has one try, and it is the last.
_ENDED: weakref.WeakSet[Any] = weakref.WeakSet()


def leaves(harness: Any) -> None:
    """A station's model has left, and its save is about to be asked."""
    from freesail.world.hulls import world_of

    root = world_of(harness.world)
    if getattr(root, "__dict__", {}).get("_replaying"):  # it left in play, and is in the save read
        return
    try:
        owed = _OWED.setdefault(root, SaveOwed())
    except TypeError:  # a handle that cannot be weakly held
        return
    owed.left.add(harness)
    owed.asked += 1


def unsaved(harness: Any) -> bool:
    """Whether the leaving of a station's model is in no save, the disk having refused it."""
    owed = _owed_by(harness.world)
    return owed is not None and owed.refused and harness in owed.left


def is_owed(world: Any) -> bool:
    """Whether a save the disk refused is still to be written, of the game the handle is of."""
    owed = _owed_by(world)
    return owed is not None and owed.refused


def _owed_by(world: Any) -> SaveOwed | None:
    from freesail.world.hulls import world_of

    try:
        return _OWED.get(world_of(world))
    except TypeError:
        return None


def paid(world: Any) -> None:
    """A save of the game is written, whoever asked it: it has every leaving there has been."""
    _OWED.pop(world, None)


def save_at_a_leaving(
    world: Any,
    reason: str,
    path_of: Callable[[Any], str | Path],
    say: Callable[[str], Any],
    told: Callable[[Path, Any, str], Any],
    folder: bool = False,
) -> str | None:
    """The game saved for a station's leaving, by the door that saves for it: where `path_of` says,
    or beside it under the next free name where an older save there is to be kept (`replay`'s
    `OlderKept`); `told` with the path, as `replay.save_to_file` calls its `then`. Whatever refuses
    it, nothing is raised: `say` tells whoever runs the game, and the save is owed. A window that
    will take no line stops neither. Asked in the middle of a second it is written at the end of
    it. The save's path, or None where it was refused at once."""
    from freesail.world.hulls import world_of

    root = world_of(world)
    asked = _OWED[root].asked if root in _OWED else 0
    first: str | Path | None = None
    with contextlib.suppress(Exception):  # it is asked again as it is written, and told of there
        first = path_of(world)

    def ask(game: Any, path: str | Path | None = None) -> str | None:
        try:
            path = Path(path or path_of(game))
            return _written(game, path, told, folder)
        except Exception as e:  # noqa: BLE001  (a leaving hangs on nothing of the saver's)
            _refused(game, path, reason, e, asked, ask, say)
            return None

    out: list[str | None] = [str(first) if first else None]

    def write() -> None:
        out[0] = ask(world, first)

    root.when_whole(write, f"the save {first}")
    return out[0]


def _written(world: Any, path: Path, told: Callable[..., Any], folder: bool) -> str:
    from freesail.core import replay

    def then(whole: Any, alone: str) -> None:
        with contextlib.suppress(Exception):  # written, whatever the window takes
            told(path, whole, alone)

    try:
        replay.save_to_file(world, path, then=then, folder=folder)
    except replay.OlderKept:
        path = replay.free_name(path)
        replay.save_to_file(world, path, then=then, folder=folder)
    return str(path)


def _refused(
    world: Any,
    path: str | Path | None,
    reason: str,
    e: Exception,
    asked: int,
    ask: Callable[..., Any],
    say: Callable[[str], Any],
) -> None:
    from freesail.world.hulls import world_of

    root = world_of(world)
    last = root in _ENDED
    owed = _OWED.setdefault(root, SaveOwed())
    owed.refused, owed.ask = True, None if last else ask
    owed.due = time.monotonic() + AGAIN_S
    if reason not in owed.reasons:
        owed.reasons = (*owed.reasons, reason)
    fault = (last, asked, type(e).__name__, getattr(e, "errno", None))
    if fault in owed.told:
        return
    words = NEVER_SAVED if last else NOT_SAVED
    why = "; ".join(owed.reasons) if last else reason
    try:
        say(words.format(path=path or "any file", reason=why, why=e))
    except Exception:  # noqa: BLE001  (a window that is gone; it is said at the next try)
        return
    owed.told = (*owed.told, fault)


def begun(world: Any) -> None:
    """A driver has taken the game up, and its clock tries again what is owed."""
    from freesail.world.hulls import world_of

    with contextlib.suppress(TypeError):
        _ENDED.discard(world_of(world))


def ended(world: Any) -> None:
    """The game is over, or another has its place: nothing tries a save of it again."""
    from freesail.world.hulls import world_of

    with contextlib.suppress(TypeError):
        _ENDED.add(world_of(world))


def tried_again(world: Any, now: float | None = None, last: bool = False) -> None:
    """The save owed, asked again where it is due (the drivers' clocks call this each period, the
    game running or not), and once more at the game's end (`last`)."""
    if last:
        ended(world)
    owed = _owed_by(world)
    if owed is None or owed.ask is None:
        return
    now = time.monotonic() if now is None else now
    if not (last or now >= owed.due):
        return
    before = time.monotonic()
    owed.ask(world)
    # (from the end of the try: a long save is not tried back to back)
    owed.due = now + (time.monotonic() - before) + AGAIN_S
