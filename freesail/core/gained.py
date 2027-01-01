"""What a class has gained since a checkpoint was written (carried fault 226).

A checkpoint is the objects themselves, as the build that wrote it made them: an attribute a
class has gained since is missing on them, and the first thing to ask for it fails. Each is
written down here, and given at the load. Only what is true of the game as it was saved: a ship
begun before ships carried guns carries none."""

from __future__ import annotations

import copy
import dataclasses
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
    ships = [getattr(h, "ship", None) for h in _hulls(world)] or [getattr(world, "ship", None)]
    return [s for s in ships if getattr(s, "spars", None) is not None]


# What a nation has had written of her since (`world.nations.Nation`; packages 71 to 73): facts of
# the table and not of the game, so one that has none of a thing is given what the table says of
# her today. Without them the first captain who asked how his nation fights stopped the game.
NATIONS_GAINED = ("habits", "signals_root", "signals_system", "marines", "naval")
NATIONS_WORDS = (
    "This game was begun before the nations' ways in action, their marines, their signals and "
    "their navies were written down: each nation has them now as the game has them today."
)


def _nations_given(world: Any) -> bool:
    nations = getattr(getattr(world, "nations", None), "nations", None) or {}
    lacking = [(n, a) for n in nations.values() for a in NATIONS_GAINED if a not in vars(n)]
    if not lacking:
        return False
    from freesail.world.nations import load_nations

    today = load_nations().nations
    for nation, attribute in lacking:
        if nation.id in today:
            vars(nation)[attribute] = copy.deepcopy(getattr(today[nation.id], attribute))
    return True


def _hulls(world: Any) -> list[Any]:
    return list((world.__dict__.get("hulls") or {}).values())


def _captains_given(world: Any) -> None:
    """A hull from before every ship had a rules' captain (package 40) is given one with no
    intent and no book, as a ship whose scenario says nothing of him has today (`World.__init__`):
    he gives no judgements, and there is nothing to tell. She was asked for him each minute as
    soon as another ship was followed, and the game stopped."""
    from freesail.world.captains import Captain

    for hull in _hulls(world):
        if "captain" not in vars(hull):
            hull.captain = Captain(hull, intent=None, books=())


def _scenarios_given(world: Any) -> None:
    """A scenario from before a thing could be said of one did not say it: it has what one that
    says nothing of it has today, and there is nothing to tell."""
    for scenario in [getattr(w, "scenario", None) for w in (world, *_hulls(world))]:
        if not dataclasses.is_dataclass(scenario):
            continue
        for f in dataclasses.fields(scenario):
            if f.name not in vars(scenario) and f.default_factory is not dataclasses.MISSING:
                vars(scenario)[f.name] = f.default_factory()


def _business_given(world: Any) -> None:
    """The business of the sea from before it followed the player from region to region (package
    72): it has the region it was begun in for one entered, and peopled, so that it peoples another
    when the player comes to it and not that one again; and no ship looked at for a commission
    (package 79a), for none was. There is nothing to tell. The first crossing stopped the game."""
    business = getattr(world, "business", None)
    if business is None:
        return
    region = str(getattr(business, "region", "") or "")
    vars(business).setdefault("regions_entered", [region] if region else [])
    vars(business).setdefault("looked_at", set())


def _boats_given(world: Any) -> None:
    """The boat, or the kedge, sent away from a ship before the ports were parted (package 84, step
    3): the work in hand has hold of the ports, which had her boat then, and it is hers now
    (`World._adopt_old_ports`): it has her dealings, as one begun today. There is nothing to tell.
    She stopped the game in its first second."""
    from freesail.world.ports import Ports

    for hull in _hulls(world):
        runner = (getattr(getattr(hull, "ship", None), "extra", None) or {}).get("evolutions")
        for work in getattr(runner, "instances", None) or ():
            script = getattr(work, "script", None)
            if isinstance(getattr(script, "ports", None), Ports):
                script.ports = getattr(hull, "dealings", None)


def _prize_crews_given(world: Any) -> None:
    """A PRIZE'S CREW CARRY THEIR CAPTOR'S BOOKS (package 151; player A's musts B and C on
    4e66a5657). A game saved before whose books a man is on was kept on the man has a prize
    crew on no books: opened by its checkpoint, `for our hands` found none of ours in her, and
    when she foundered nothing was said of them, while the same save replayed by its acts had
    them on our books: one save, two games. Each man in a prize's muster who carries no books
    is given her captor's; and a prize taken as a far record and made a hull with her own
    company for a crew is manned as she should have been (`prizes.man_her_hull`). There is
    nothing to tell."""
    from freesail.world import prizes

    for hull in _hulls(world):
        vessel = hull.__dict__.get("vessel")
        record = prizes.record_of(vessel)
        extra = getattr(getattr(hull, "ship", None), "extra", None)
        if not record or not prizes.is_prize(vessel) or extra is None:
            continue
        try:
            prizes.man_her_hull(world, vessel, hull)
        except Exception:  # noqa: BLE001  (a save too old to be manned so is left as it was)
            pass
        if extra.get("prisoners") is None:
            continue  # her own company work her still: they are hers
        captor = str(record.get("captor") or "")
        for man in getattr(extra.get("crew"), "sailors", None) or ():
            if captor and not getattr(man, "books", ""):
                man.books = captor


def give_what_is_missing(world: Any) -> list[str]:
    """Each ship and each nation given what she lacks, and the scenario; the lines that say so."""
    _scenarios_given(world)
    _captains_given(world)
    _business_given(world)
    _boats_given(world)
    _prize_crews_given(world)
    said = [NATIONS_WORDS] if _nations_given(world) else []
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
