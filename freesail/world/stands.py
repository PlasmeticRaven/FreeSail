"""Where a person stands to look from (package 135, the deck view's places).

`where` is the one function the views ask which ship a person is in and which place of hers: the
page for the player, a model's picture for its station. Whatever keeps that record later answers
here, and the views change by nothing but the places' names.

Below, the page alone has a view, and of those rooms alone that the ship's own file has to draw
(`ROOMS`, `at_the_page`; package 135, the trial's step 4): her captain's, her gunroom, and under her
forecastle her galley and her sick berth. A model's picture asked from below is as it was.

The eye itself is the views' (`ShipGL.placeEye`): a stand says the place, and the height for the
masthead alone, which is the lookout's own and read from the one place that has it
(`lookout.masthead`).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

# The places a view of the ship is had from, each by the eye it looks from. The galley is under
# the forecastle and open to the waist: from it a man looks out on deck.
EYES: dict[str, str] = {
    "quarterdeck": "quarterdeck",
    "deck": "deck",
    "galley": "deck",
    "tops": "tops",
    "masthead": "masthead",
}
# The places below that have rooms drawn of them (`client/rooms.js`, `client/below.js`), for the
# page: each by the page's name for it and by what of her file it is drawn from
ROOMS: dict[str, tuple[str, str]] = {
    "cabin": ("cabin", "cabin_m"),
    "gunroom": ("gunroom", "gunroom_m"),
    "galley": ("galley", "galley_m"),
    "sick_berth": ("sick berth", "galley_m"),
}
# A manned boat has one place to look from, whatever it is called aboard a ship
IN_A_BOAT = "stern sheets"


@dataclass(frozen=True)
class Stand:
    """The ship a person is in (her id) and his place in her (its id)."""

    hull: str
    place: str


def where(world: Any, person: Any, station: str = "") -> Stand | None:
    """The ship `person` is in and his place aboard her; with nobody bound to it, a `station`'s own
    place (the lookout's masthead). None where he is in no ship: in a boat, or ashore."""
    from freesail.world.hearing import company_of, own_hull

    if person is None:
        from freesail.agents.agent import place_of

        place = place_of(world, station) if station else "quarterdeck"
        return None if place == "shore" else Stand(str(own_hull(world)), place)
    if not getattr(person, "aboard", True):
        return None
    people = company_of(world, person)
    place = people.effective_place(person) if people is not None else person.where
    if place == "deck":
        # where a boat or the load sets him down, and no order sends him: the quarterdeck in every
        # word said of him (`hearing.spot_of`), and so to his eye (carried fault 611)
        place = "quarterdeck"
    hull = getattr(person, "hull", None)
    return Stand(hull if isinstance(hull, str) and hull else str(own_hull(world)), str(place))


def players(world: Any) -> Stand | None:
    """The player's stand in the ship the page shows: her quarterdeck for the owner's eye, which
    is nobody's (an observed world, a ship he is not in, `knowledge: all` with him below), and None
    where he is ashore or in a boat."""
    from freesail.world import knowledge

    root = getattr(world, "parent", None) or world
    person = knowledge.players_person(root)
    nobodys = Stand("", "quarterdeck")
    if person is None:
        return nobodys
    hulls = getattr(root, "hulls", None) or {}
    shown = hulls.get(getattr(root, "followed", None)) or getattr(root, "players", None)
    stand = where(world, person)
    if stand is not None and hulls and shown is not None and stand.hull != str(shown.id):
        return nobodys
    if knowledge.all_known(root) and (stand is None or not seen_from(root, stand)):
        return nobodys
    return stand


def room_at(ship: Any, place: str) -> str | None:
    """The page's name for the room at `place` aboard `ship`, where her file gives it to draw."""
    name, given = ROOMS.get(place, ("", ""))
    hull = getattr(getattr(ship, "spec", None), "hull", None)
    return name if given and getattr(hull, given, None) is not None else None


def has_rooms(ship: Any) -> bool:
    """Whether her file gives any room of hers, so that the page can draw it."""
    return any(room_at(ship, place) for place in ROOMS)


def bulkheads_down(ship: Any) -> bool:
    """Whether the bulkheads of her captain's rooms are down, as `clear for action` takes them down
    (`evolutions.action_scripts`, which says so of her whole clearing at once)."""
    return bool((getattr(ship, "extra", None) or {}).get("cleared"))


def seen_from(world: Any, stand: Stand) -> bool:
    """Whether the page has a view from `stand`: on deck or aloft, or in rooms of hers drawn."""
    return stand.place in EYES or room_at(world.ship, stand.place) is not None


def at_the_page(world: Any) -> dict[str, Any] | None:
    """The player's stand as the page is served it: the room he is in, aboard a ship that has it to
    draw, or `served`'s; and with it `cleared`, while she is cleared for action and the bulkheads of
    those rooms are down. In the galley of any other ship he looks out on deck, as `served` has."""
    stand = players(world)
    out = served(world, stand)
    if not has_rooms(world.ship):
        return out
    room = room_at(world.ship, stand.place) if stand is not None else None
    if room is not None:
        out = {"place": room}
    if out is not None and bulkheads_down(world.ship):
        out["cleared"] = True
    return out


def served(world: Any, stand: Stand | None) -> dict[str, Any] | None:
    """The stand as the views are served it: {place (`EYES`); in the tops `mast`, the foremost lower
    mast whose top stands, and at the masthead `mast` and `eye_m` (the lookout's height above the
    water)}; None where the ship is not seen from it. With every top gone by the board nobody is in
    one, and he sees her from the quarterdeck. In a manned boat it is her stern sheets."""
    place = EYES.get(stand.place) if stand is not None else None
    if place is None:
        return None
    from freesail.world.movement import is_boat_hull

    if is_boat_hull(world):
        return {"place": IN_A_BOAT}
    if place == "tops":
        from freesail.world.places import tops_standing

        up = tops_standing(world.ship)
        return {"place": place, "mast": up[0]} if up else {"place": "quarterdeck"}
    if place != "masthead":
        return {"place": place}
    from freesail.world.lookout import masthead

    eye, mast = masthead(world.ship)
    return {"place": place, "eye_m": round(eye, 3), "mast": mast}
