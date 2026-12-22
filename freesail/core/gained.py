"""What a class has gained since a checkpoint was written (carried fault 226).

A checkpoint is the objects themselves, as the build that wrote it made them: an attribute a
class has gained since is missing on them, and the first thing to ask for it fails. Each is
written down here, and given at the load. Only what is true of the game as it was saved: a ship
begun before ships carried guns carries none."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, NamedTuple


class Gained(NamedTuple):
    """An attribute of every ship: what it is given where she has not got it, since when ships
    have it, and the line the player reads."""

    attribute: str
    given: Callable[[], Any]
    since: str
    words: str


SHIPS_GAINED = (
    Gained(
        "guns",
        dict,
        "package 70",
        "This game was begun before ships carried guns: {ships} none.",
    ),
)


def ships_of(world: Any) -> list[Any]:
    """Every ship of a game that is whole: the World's own and each crewed hull's."""
    hulls = list((world.__dict__.get("hulls") or {}).values())
    ships = [getattr(h, "ship", None) for h in hulls] or [getattr(world, "ship", None)]
    return [s for s in ships if getattr(s, "spars", None) is not None]


def give_what_is_missing(world: Any) -> list[str]:
    """Each ship given what she lacks; the lines that say so."""
    said = []
    for g in SHIPS_GAINED:
        lacking = [s for s in ships_of(world) if g.attribute not in s.__dict__]
        for ship in lacking:
            setattr(ship, g.attribute, g.given())
        if lacking:
            names = [f"the {s.name}" for s in lacking]
            ships = names[0] if len(names) == 1 else ", ".join(names[:-1]) + f" and {names[-1]}"
            said.append(
                g.words.format(ships=f"{ships} {'carries' if len(names) == 1 else 'carry'}")
            )
    return said
