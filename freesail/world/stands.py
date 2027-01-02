"""Where a person stands to look from (package 135, the deck view's places).

`where` is the one function the views ask which ship a person is in and which place of hers: the
page for the player, a model's picture for its station. Whatever keeps that record later answers
here, and the views change by nothing but the places' names.

Below, there is a view of those rooms alone that the ship's own file has to draw (`ROOMS`,
`pictured`; package 135, the trial's step 4): her captain's, her gunroom, and under her forecastle
her galley and her sick berth; for the page, and for a model's picture (the lead's nudge 1091).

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
# page and a model's picture: each by their name for it and by what of her file it is drawn from
ROOMS: dict[str, tuple[str, str]] = {
    "cabin": ("cabin", "cabin_m"),
    "gunroom": ("gunroom", "gunroom_m"),
    "galley": ("galley", "galley_m"),
    "sick_berth": ("sick berth", "galley_m"),
}
# In a ship of the line the officers' mess is her wardroom, under her captain's rooms: what the game
# calls the gunroom ("the officers' mess") is that room there, where her file gives it.
OFFICERS_MESS = ("wardroom", "wardroom_m")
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
    hull = getattr(getattr(ship, "spec", None), "hull", None)
    drawn = [ROOMS.get(place, ("", ""))] + ([OFFICERS_MESS] if place == "gunroom" else [])
    return next((n for n, given in drawn if given and getattr(hull, given, None) is not None), None)


def _names() -> set[str]:
    return {name for name, _ in (*ROOMS.values(), OFFICERS_MESS)}


def room_named(stand: dict[str, Any] | None) -> bool:
    """Whether the stand of a view (`pictured`) is a room of hers."""
    return bool(stand) and stand.get("place") in _names()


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
    """The player's stand as the page is served it (`pictured`)."""
    return pictured(world, players(world))


def pictured(world: Any, stand: Stand | None) -> dict[str, Any] | None:
    """The stand as a view of the ship is given it: the room he is in, aboard a ship that has it to
    draw, or `served`'s; and with it `cleared`, while she is cleared for action and the bulkheads of
    those rooms are down. In the galley of any other ship he looks out on deck, as `served` has."""
    out = served(world, stand)
    if not has_rooms(world.ship):
        return out
    room = room_at(world.ship, stand.place) if stand is not None else None
    if room is not None:
        out = {"place": room}
    if out is not None and bulkheads_down(world.ship):
        out["cleared"] = True
    return out


# how far from right astern a man in the cabin may look and still look out by her stern windows, and
# how far from her beam, there by her quarter galleries' lights and under the forecastle by a port
# (degrees; judgement)
ASTERN_BY, ABEAM_BY = 60.0, 40.0


def looks_out(ship: Any, place: str, turn_deg: float, guns: list[dict[str, Any]]) -> bool:
    """Whether a man who stands at `place` (a view's name for it) and looks `turn_deg` from her bow
    has the sea before him: on deck always; in a room, by a window of it or an open port that he can
    put a glass to. `guns`: the snapshot's, by which her ports are open or shut, as the view has it
    (`portOpen`)."""
    if place not in _names():
        return True
    turn = turn_deg % 360.0
    if place in ("cabin", OFFICERS_MESS[0]):
        return abs(turn - 180.0) <= ASTERN_BY or abs(turn % 180.0 - 90.0) <= ABEAM_BY
    if place == "gunroom" or abs(turn % 180.0 - 90.0) > ABEAM_BY:
        return False
    from freesail.api.queries import ship_graph

    graph, side = ship_graph(ship), "starboard" if turn < 180.0 else "larboard"
    aft = graph["hull"]["profile"]["decks_m"]["forecastle"][0][0]
    out = {g["id"] for g in guns if g.get("state") != "secured" and not g.get("shut")}
    ports = (p for p in graph.get("ports") or [] if p["deck"] == "upper" and p["x_m"] > aft)
    return any((p["guns"].get(side) or p["guns"].get("both")) in out for p in ports)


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
