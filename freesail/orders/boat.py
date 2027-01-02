"""The boat's orders (package 82, item 4; the design's §5.3): the oars and the mast of a
ship's boat manned as a hull of the world (`freesail/world/boats.py`), and the ship's
orders about her boat.

In the boat (her hull current at the prompt, or a station's through its door): `give way`
(the full stroke; `give way together`), `easy all` (half), `lie on your oars` (the oars out,
no stroke), `boat your oars` (the oars in), `out oars`, `pull for <the ship | the shore |
the quay | a sail by her name | a point of the compass | a position>` (the coxswain steers
for it and keeps steering as it bears, the helm set each minute by the truth's bearing),
`step the mast` and `unstep the mast` (the mast up or down; the lug cannot be set with the
mast down and the oars cannot be pulled with the lug drawing, which is the period's practice
and the words of the refusals), `come alongside` (she pulls for her ship and, within a boat's
length, is hoisted in). The lug itself is the engine's: `set the lug`, `take in the lug`.
On the ship: `cut the boat adrift`, `tow her with the boat [to <the point or bearing>]` (item
5: the boat manned for the tow and pulling ahead on the line, `world.boats.tow_with_boat`),
and `the boat alongside` to end a tow or recall a manned boat; `veer the boat astern` ("hoist
out the boat") and `hoist in the boat`, her boat moved between the booms and the tow by the
ship's hands (the owner's T-h of 2026-12-05), and by her own name as well ("hoist out the
launch", the owner's B-9; another of her boats is refused), as `cut the boat adrift` is
(B-10). Each is refused in words on a
hull that is no boat, or about a boat she has not got. The thrust the oars give is
`physics/oars.py`'s.
"""

from __future__ import annotations

import math
import re
from typing import Any

from freesail import units
from freesail.orders import sweeps
from freesail.orders.errors import OrderError
from freesail.orders.grammar import Order
from freesail.orders.prompt import world_of
from freesail.physics.oars import EASY, FULL, LYING_ON, oars_of, stroke_words, sweeps_carried

__all__ = ["BOAT_VERBS", "SHIP_VERBS", "execute"]

Result = tuple[str, str, dict[str, Any]]

# The verbs given in the boat, and the ship's about her boat (the vocabulary's keys).
BOAT_VERBS = frozenset(
    {
        "give way",
        "easy all",
        "lie on your oars",
        "boat your oars",
        "out oars",
        "pull for",
        "step the mast",
        "unstep the mast",
        "come alongside",
    }
)
SHIP_VERBS = frozenset(
    {"cut the boat adrift", "tow her with the boat", "hoist in the boat", "veer the boat astern"}
)
# The two that move her boat between the booms and the tow, each an evolution of the ship's
# hands (the owner's T-h and B-1 to B-7 of 2026-12-05): the verb's evolution and its refusal
BOAT_PLACE = {
    "hoist in the boat": ("hoist_in_boat", "hoist_in_refused"),
    "veer the boat astern": ("veer_boat_astern", "veer_astern_refused"),
}

_POSITION = re.compile(r"\d+\s*\d*\s*[NS]\b.*\d+\s*\d*\s*[EW]\b", re.I)
# the words of `pull for` that are the boat's own ship, and the shore
_OWN_SHIP = ("ship", "our ship", "her", "home", "the ship")
_SHORE = ("shore", "quay", "land", "the shore", "the quay", "beach")
# The name the two said her by (the owner's B-9 of 2026-12-05), and `cut the boat adrift` (B-10):
# the words of the form between its own ("veer the launch astern", "hoist in the long boat",
# "cut the cutter adrift"); "boat" where none is read.
_NAMED = re.compile(
    r"^(?:(?:veer|tow|stream) the (.+) astern|hoist (?:out|in) the (.+)"
    r"|hoist the (.+) (?:out|in|aboard)|(?:haul|take) the (.+) aboard|get the (.+) in"
    r"|(?:cut|cast) the (.+) (?:adrift|loose)|let the (.+) go adrift)$"
)


def execute(ship: Any, order: Order) -> Result:
    """Carry out a boat order. The verb is the vocabulary's key."""
    verb = order.verb
    rest = " ".join((order.object or "").split())
    world = world_of(ship)
    if world is None:
        raise OrderError("There is no world about her; the boat's orders want one.")
    if verb in SHIP_VERBS:
        return _ship_order(world, verb, rest, order.verb_phrase)
    oars = oars_of(ship)
    if oars is None and verb == "come alongside":
        # from the ship: the tow ended and the boat hoisted in, or a manned boat recalled
        return _ship_order(world, verb, rest)
    if oars is None and verb in sweeps.BOATS_WORDS and sweeps_carried(ship):
        return sweeps.by_the_boats_words(ship, verb)  # her own sweeps (package 90, A7)
    if oars is None and "sweeps" in order.verb_phrase:
        sweeps.carries(ship)  # "lie on your sweeps", said to a ship that has none
    if oars is None:
        raise OrderError(
            f"'{order.verb_phrase}' is the boat's order: this hull has no oars. In the boat "
            "('go to the boat'), the lug, the oars and the helm are hers."
        )
    if verb == "give way":
        return _stroke(ship, oars, FULL, "Give way together: the full stroke.")
    if verb == "easy all":
        return _stroke(ship, oars, EASY, "Easy all: a light stroke.")
    if verb == "lie on your oars":
        if not oars.out:
            raise OrderError("The oars are in; 'out oars' first.")
        oars.stroke = LYING_ON
        return "boat.oars", "Lie on your oars: the oars out and the stroke stopped.", _data(oars)
    if verb == "out oars":
        if _lug_drawing(ship):
            raise OrderError("The lug is drawing; take it in before the oars are shipped.")
        oars.out = True
        oars.manned = oars.number
        oars.stroke = LYING_ON
        said = f"Out oars: {oars.number} oars shipped, the men lying on them."
        return "boat.oars", said, _data(oars)
    if verb == "boat your oars":
        if not oars.out:
            raise OrderError("The oars are in already.")
        oars.out = False
        oars.manned = 0
        oars.stroke = LYING_ON
        oars.pulling_for = {}
        return "boat.oars", "Boat your oars: the oars tossed and laid in.", _data(oars)
    if verb == "pull for":
        return _pull_for(world, ship, oars, rest)
    if verb == "step the mast":
        return _mast(ship, up=True)
    if verb == "unstep the mast":
        return _mast(ship, up=False)
    if verb == "come alongside":
        from freesail.world import boats

        text = boats.come_alongside(world, world.own, alongside_words(order.verb_phrase, rest))
        return "boat.alongside", text, _data(oars)
    raise OrderError(f"'{verb}' is no order of the boat's.")


def alongside_words(phrase: str, rest: str) -> str:
    """The words of `come alongside` for the ship: with the lookout's clauses after a set phrase
    that says 'the ship' ('come alongside the ship' and 'on the larboard bow'), the phrase's own
    words before them, as a chase reads its own."""
    from freesail.orders.navigation import _sail_and_rest

    return (_sail_and_rest(phrase, rest) or "") if rest else ""


def check_sail_order(ship: Any, order: Order) -> None:
    """A sail order in the boat (package 82, item 4): the lug cannot be set with the mast
    unstepped, in the period's words rather than the engine's for a mast sent down."""
    if order.verb != "set" or oars_of(ship) is None:
        return
    masts = [s for s in ship.spars.values() if s.cls == "mast"]
    if masts and all(m.sent_down for m in masts):
        raise OrderError("The mast is unstepped and laid along the thwarts; 'step the mast' first.")


def _stroke(ship: Any, oars: Any, stroke: float, said: str) -> Result:
    if _lug_drawing(ship):
        raise OrderError("The lug is drawing; take it in before the men pull.")
    if not oars.out:
        oars.out = True
        oars.manned = oars.number
        said = f"Out oars; {said[:1].lower()}{said[1:]}"
    oars.stroke = stroke
    tired = f" The men have {oars.hours:.1f} hours at the oars." if oars.hours >= 0.5 else ""
    return "boat.oars", f"{said}{tired}", _data(oars)


def sail_said(world: Any, rest: str) -> tuple[Any, Any]:
    """(another hull, a vessel of the sea) the words of `pull for <ship>` name, the one or the
    other: a hull by her name (a ship kept awake, a boat); a vessel by her name, else a sail in
    sight as the lookout names her (package 95: 'pull for the brig on the larboard quarter',
    'pull for the sail bearing NE'). A sail the deck knows by the name comes before any other
    called so, near as she may lie."""
    from freesail.world import boats
    from freesail.world.hulls import gone
    from freesail.world.lookout import sail_known_as
    from freesail.world.ships import name_hidden

    v = sail_known_as(world, rest)
    known = str(v.id) if v is not None else ""
    low = rest.lower().removeprefix("the ").strip(" .")
    for h in (getattr(world, "hulls", None) or {}).values():
        hid = str(getattr(h, "id", "") or "")
        if h is world.own or name_hidden(hid) or (known and hid != known) or gone(h):
            continue  # (her own; a name hidden; or the game's first hull gone from the sea)
        if boats.hull_name_of(h).lower().removeprefix("the ") == low:
            return h, None
    if v is None:
        v = world.vessels.find(rest)
    return None, v if v is not None else sail_in_sight(world, rest)


def names_no_sail(rest: str) -> bool:
    """Whether the words of `pull for` are not a sail's: her own ship, the shore, a position or
    a point of the compass."""
    low = rest.lower().removeprefix("the ").strip(" .")
    return (
        low in _OWN_SHIP
        or low in _SHORE
        or _POSITION.search(rest) is not None
        or units.parse_compass_point(low) is not None
    )


def _pull_for(world: Any, ship: Any, oars: Any, rest: str) -> Result:
    """`pull for <mark>`: the coxswain's mark, and the oars out and giving way."""
    kept: dict[str, Any] = {}  # where she was last seen, of a ship shut in behind the land
    from freesail.world import boats

    if not rest:
        raise OrderError(
            "Pull for what? Say 'pull for the ship', 'pull for the quay', 'pull for the "
            "Amazon', a point ('pull for NE') or a position."
        )
    # under the lug the coxswain steers for the mark and the men keep their oars in (the
    # period's practice; `make for the ship`); under oars they give way for it
    sailing = _lug_drawing(ship)
    low = rest.lower().removeprefix("the ").strip(" .")
    hull = world.own
    mark: dict[str, Any] = {}
    name = low
    if low in _OWN_SHIP:
        own = boats.ship_of(world, hull)
        if own is None:
            from freesail.world.movement import late_ship

            late = late_ship(world, hull)[1]
            if late:
                raise OrderError(
                    f"The {late} is gone: there is no ship of hers to pull for. Say a sail "
                    "in sight, a point, or 'pull for the quay'."
                )
            raise OrderError("She is no ship's boat: there is no ship to pull for.")
        mark = {"hull": str(own.id)}
        name = f"the {boats.hull_name_of(own)}"
    elif low in _SHORE:
        dealings = getattr(hull, "dealings", None)
        found = dealings.nearest(12.0) if dealings is not None else None
        if found is None:
            raise OrderError("No shore within a boat's pull by account; say a sail or a point.")
        port, _nm = found
        mark = {"quay": str(port.id)}
        name = f"the quay at {port.name}"
    elif _POSITION.search(rest):
        from freesail.world.geo import parse_position

        try:
            pos = parse_position(rest)
        except ValueError as e:
            raise OrderError(str(e)) from None
        mark = {"lat_deg": pos.lat_deg, "lon_deg": pos.lon_deg, "name": rest}
    else:
        point = units.parse_compass_point(low)
        if point is not None:
            # a point of the compass: the coxswain steers it, no mark to come up with
            from freesail.ship.parts import HelmMode

            dyn = ship.dyn
            dyn.target_heading = units.wrap_2pi(point)
            if hasattr(dyn, "helm_mode"):
                dyn.helm_mode = HelmMode.HEADING
            oars.pulling_for = {}
            if sailing:
                return (
                    "boat.helm",
                    f"Steering {units.format_heading(point)} under the lug.",
                    _data(oars),
                )
            oars.out, oars.manned, oars.stroke = True, oars.number, FULL
            return (
                "boat.oars",
                f"Pulling {units.format_heading(point)}: the oars out, giving way.",
                _data(oars),
            )
        other, v = sail_said(world, rest)
        if other is None and v is None:
            v = _shut_in(world, rest)
        body = getattr(other, "vessel", None) if other is not None else v
        if body is not None and not getattr(body, "done", False):
            from freesail.world.lookout import light_of_ours, unseen_by

            unseen = unseen_by(world, body, rest)
            if unseen and not light_of_ours(world, body):
                # a ship shut in behind the land is pulled for where she was last seen, and no
                # other that nobody has in sight (carried fault 619)
                kept, bearing = _where_last_seen(world, body, rest)
                if not kept:
                    raise OrderError(unseen)
        if other is not None:
            # her people's words for her (the lead's nudge 290): a name they have had, else
            # as their lookout makes her out
            said = boats._called_hull(world, hull, other, rest)
            mark = {"hull": str(other.id), "name": f"the {said}"}
            name = f"the {said}"
        else:
            if v is None or v.done:
                look = getattr(world, "lookout", None)
                behind = look.shut_in_words(world, rest) if look is not None else ""
                if behind:
                    raise OrderError(f"{behind[:1].upper()}{behind[1:]}.")
                raise OrderError(
                    f"No sail or shore answers to {rest!r}; say 'the ship', 'the quay', a sail "
                    "by her name or as the lookout names her ('the brig on the larboard "
                    "quarter'), a point or a position."
                )
            said = boats.called(world, hull, v, rest)
            mark = {"vessel": str(v.id), "name": f"the {said}"}
            name = f"the {said}"
        if kept:
            mark |= kept
            name = f"{kept['name']} where she was last seen, bearing {bearing}"
    oars.pulling_for = mark
    if sailing:
        boats.tick_boat(world)  # the first turn of the helm at once
        return "boat.helm", f"Making for {name}{',' if kept else ''} under the lug.", _data(oars)
    oars.out, oars.manned, oars.stroke = True, oars.number, FULL
    boats.tick_boat(world)  # the first turn of the helm at once
    return "boat.oars", f"Pull for {name}: the oars out, giving way together.", _data(oars)


def _shut_in(world: Any, words: str) -> Any:
    """The vessel the words name among those the boat's lookout, or her ship's, keeps as shut in
    behind the land; None for none."""
    from freesail.world import boats

    for deck in (world, boats.ship_of(world, getattr(world, "own", None))):
        look = getattr(deck, "lookout", None)
        for s in look.shut_in_named(deck, words) if look is not None else ():
            return look._vessel(deck, s)
    return None


def _where_last_seen(world: Any, body: Any, words: str) -> tuple[dict[str, Any], str]:
    """The coxswain's mark for a ship shut in behind the land, and the bearing of it from the boat:
    where the boat's lookout last had her, else her ship's; ({}, '') where neither keeps her."""
    from freesail.world import boats
    from freesail.world.geo import bearing_and_distance

    for deck in (world, boats.ship_of(world, getattr(world, "own", None))):
        look = getattr(deck, "lookout", None)
        hers = look is not None and look.shut_in_words(deck, words)  # she the words name
        place = look.last_place_of(str(body.id)) if hers else None
        if place is not None:
            at, who = place[0], look.kept_word(f"sail:{body.id}", body)
            point = units.point_name(math.radians(bearing_and_distance(world.position, at)[0]))
            return {"last_seen": (at.lat_deg, at.lon_deg), "in_sight": False, "name": who}, point
    return {}, ""


def sail_in_sight(world: Any, words: str) -> Any:
    """The vessel a sail in sight is, named as the lookout names her
    (`Lookout.sail_named`), or None: the boat's own lookout where she keeps one, else her
    ship's."""
    from freesail.world import boats
    from freesail.world.lookout import vessel_in_sight

    for w in (world, boats.ship_of(world, getattr(world, "own", None))):
        v = vessel_in_sight(w, words, getattr(world, "vessels", None)) if w is not None else None
        if v is not None:
            return v
    return None


def _mast(ship: Any, up: bool) -> Result:
    masts = [s for s in ship.spars.values() if s.cls == "mast"]
    if not masts:
        raise OrderError("She has no mast to step.")
    mast = masts[0]
    if up:
        if not mast.sent_down:
            raise OrderError("The mast is stepped already.")
        mast.sent_down = False
        return (
            "boat.mast",
            "The mast stepped and the lug bent to its yard, ready to hoist ('set the lug').",
            {"mast": mast.id, "stepped": True},
        )
    if mast.sent_down:
        raise OrderError("The mast is down already.")
    if _lug_drawing(ship):
        raise OrderError("The lug is set; take it in before the mast comes down.")
    mast.sent_down = True
    said = "The mast unstepped and laid along the thwarts."
    return "boat.mast", said, {"mast": mast.id, "stepped": False}


def _lug_drawing(ship: Any) -> bool:
    from freesail.ship.parts import SailState

    return any(
        getattr(s, "cls", "") == "lug" and s.state == SailState.SET for s in ship.sails.values()
    )


def _ship_order(world: Any, verb: str, rest: str, phrase: str = "") -> Result:
    from freesail.world import boats

    hull = world.own
    if verb == "cut the boat adrift":
        if boats.is_boat(hull):
            raise OrderError("You are in the boat; she is cut adrift from the ship, not from her.")
        # by her name too (the owner's B-10 of 2026-12-05): the boat she names is the one cut
        # adrift, the one her state stands for; another of hers, or one she has not, is refused
        not_hers = _not_her_boat(hull, _boat_said(phrase), boats.state_boat(hull))
        if not_hers:
            raise OrderError(not_hers)
        text = boats.cut_adrift(world, hull)
        return "boat.lost", text, {"how": "cut adrift"}
    if verb == "tow her with the boat":
        if boats.is_boat(hull):
            raise OrderError("You are in the boat; the tow is ordered from the ship.")
        boat, to = _tow_said(phrase, rest)
        if boats.towing_hull(world, hull) is not None:
            # towing already (carried fault 541): the order turns the boat, and is not refused
            # as "manned and away already", which left nothing to turn her by
            if boat and boats.boat_named(hull, boat) is not boats.state_boat(hull):
                raise OrderError(
                    f"{_towing_name(hull)} is towing her already; 'the boat alongside' ends the "
                    "tow, and another can be given it."
                )
            bearing = _tow_bearing_said(to)
            if bearing is None:
                now = units.format_heading(float(hull.ship.extra["tow"]["bearing_rad"]))
                raise OrderError(
                    f"{_towing_name(hull)} is towing her already, to the {now}; say 'tow her "
                    "with the boat to the NE' or give the helm a course to turn her, 'the boat "
                    "alongside' to end the tow."
                )
            return "boat.towing", tow_to(world, hull, bearing), {"bearing": to, "turned": True}
        text = boats.tow_with_boat(world, hull, to, boat)
        return "boat.towing", text, {"bearing": to or "ahead"}
    if verb in BOAT_PLACE:
        if boats.is_boat(hull):
            raise OrderError(
                "You are in the boat; she is veered astern or hoisted in from the ship."
            )
        return _boat_place(world, hull, verb, _boat_said(phrase))
    if verb == "come alongside":
        if boats.towing_hull(world, hull) is not None:
            text = boats.end_tow(world, hull)
            return "boat.alongside", text, {"tow": True}
        manned = boats.manned_hull(world, hull)
        errand = getattr(getattr(hull, "dealings", None), "boat", None)
        if manned is None and getattr(errand, "away", False) and errand.errand == "to_ship":
            # the boat away on an errand to another ship, called back (carried fault 514)
            return "boat.returning", hull.dealings.recall_boat(), {"recalled": True}
        if manned is None and getattr(errand, "away", False):
            # away ashore or with the kedge: she is said where she is, and is not called back
            # (player A's verdict on the stack: "No boat of hers is away", when she was)
            said = errand.words()
            raise OrderError(
                f"{said[:1].upper()}{said[1:]}: she is not recalled from that, and "
                "comes back when it is done."
            )
        if manned is None:
            raise OrderError("No boat of hers is away as a vessel to bring alongside.")
        text = boats.come_alongside(world, manned)
        return "boat.alongside", f"The boat recalled: {text[:1].lower()}{text[1:]}", {}
    raise OrderError(f"'{verb}' is no order about the boat.")


def _tow_bearing_said(rest: str) -> float | None:
    """The bearing in the words after `tow her with the boat` (radians true), None for none or
    for right ahead; refused in `world.boats.tow_with_boat`'s own words where it is no bearing."""
    import math

    low = " ".join(rest.lower().split()).removeprefix("to the ").removeprefix("to ").strip(" .")
    if not low or low in ("ahead", "right ahead", "straight ahead"):
        return None
    point = units.parse_compass_point(low)
    if point is None:
        m = re.fullmatch(r"(\d{1,3})(?:\s*degrees)?(?:\s*true)?", low)
        if m is None:
            raise OrderError(
                f"'{rest}' is not a bearing to tow her on; say 'tow her with the boat to "
                "the NE', a bearing in degrees, or nothing for right ahead."
            )
        point = math.radians(float(m.group(1)) % 360.0)
    return float(point)


def _towing_name(hull: Any) -> str:
    from freesail.world import boats

    boat = boats.state_boat(hull)
    name = str(getattr(boat, "name", "") or "the boat")
    return f"{name[:1].upper()}{name[1:]}"


def in_tow(ship: Any) -> Any:
    """The ship's hull where her boat is towing her (`ship.extra["tow"]`, `world.boats`), else
    None: asked by the helm, whose course is then the boat's bearing (carried fault 541)."""
    from freesail.world import boats

    if not (getattr(ship, "extra", None) or {}).get("tow"):
        return None
    world = world_of(ship)
    hull = getattr(world, "own", None)
    if hull is None or getattr(hull, "ship", None) is not ship:
        return None
    return hull if boats.towing_hull(world, hull) is not None else None


def tow_to(world: Any, hull: Any, bearing: float) -> str:
    """The towing boat told a new bearing, and the ship's helm after her (carried fault 541): by
    `tow her with the boat to <bearing>` given again, or by a course given the helm while she is
    in tow. The boat's mark, the integrator's and the helm's are the three `tow_with_boat` wrote
    at the first; her station is kept by her own tick. The words, for the caller's line."""
    from freesail.ship.parts import HelmMode
    from freesail.world import boats

    boat = boats.towing_hull(world, hull)
    bearing = units.wrap_2pi(float(bearing))
    oars = oars_of(boat.ship)
    oars.pulling_for = {**(oars.pulling_for or {}), "bearing_rad": bearing}
    # the tow's own record, `world.boats`'s, told the bearing: no new store in her `extra`
    hull.ship.extra["tow"]["bearing_rad"] = bearing
    said = f"to the {units.format_heading(bearing)}"
    hull.dealings.boat.phase = f"towing ahead {said}"
    dyn = hull.ship.dyn
    dyn.target_heading = bearing
    dyn.steady = False
    if hasattr(dyn, "helm_mode"):
        dyn.helm_mode = HelmMode.HEADING
    return (
        f"{_towing_name(hull)} is hailed on the tow-line: she pulls {said} now, and the "
        "ship's head will follow her."
    )


_TOW_WITH = re.compile(
    r"\bwith (?:the |her )?(?P<boat>.+?)(?:\s+(?P<to>to\b.*|(?:right |straight )?ahead))?$"
)


def _tow_said(phrase: str, rest: str) -> tuple[str, str]:
    """The boat named in `tow her with the long-boat to the N`, "" for "the boat", and where to:
    the verb's own forms take some boats' names and the rest of the words others."""
    found = _TOW_WITH.search(" ".join(f"{phrase} {rest}".lower().split()).strip(" ."))
    if found is None:
        return "", rest
    boat = found["boat"]
    return "" if boat in ("boat", "boats") else boat, found["to"] or ""


def _boat_said(phrase: str) -> str:
    """The boat's name in the words of `veer the boat astern`, `hoist in the boat` or `cut the
    boat adrift` and their forms (`_NAMED`): "launch" of "hoist out the launch"; "boat" for "the
    boat", or none read."""
    found = _NAMED.match(" ".join(str(phrase or "").lower().split()))
    return next((g for g in found.groups() if g), "boat") if found else "boat"


def _not_her_boat(hull: Any, said: str, mine: Any = None) -> str:
    """The refusal where the name said is not the boat the order works on (the owner's B-9 and
    B-10 of 2026-12-05; one boat stands for all: `mine`, by default the errands' boat the two
    orders move, `world.boats.errands_boat`), or "": "the boat" and her own name, kind or id
    (`world.boats.boat_named`, as `go to the launch` reads one) are hers; another of her boats
    stays on the booms, and a boat she does not carry is none of hers. A ship with no boat is
    left to the order's own refusal."""
    from freesail.world import boats

    mine = mine if mine is not None else boats.errands_boat(hull.ship)
    if said == "boat" or mine is None:
        return ""
    named = boats.boat_named(hull, said)
    if named is mine:
        return ""
    lost = boats.lost_boats(hull.ship).get(getattr(named, "id", ""))
    if lost:
        return f"{named.name[:1].upper()}{named.name[1:]} is lost: {lost['words']}."
    if named is None:
        return f"She carries no {said}; {mine.name} stands for all her boats here."
    other = f"{named.name[:1].upper()}{named.name[1:]}"
    return f"{other} stays griped on the booms; {mine.name} stands for all her boats here."


def which_boat_goes(ship: Any, verb: str) -> str:
    """For the leave to move a boat, and the refusal for want of it: which of her boats it is, for
    "the cutter" is no leave for the cutter where the launch stands for all (carried fault 521); ""
    for an order of no boat, and for a ship with one boat or none."""
    from freesail.world import boats

    if verb not in BOAT_PLACE or len(getattr(getattr(ship, "spec", None), "boats", None) or ()) < 2:
        return ""
    mine = boats.errands_boat(ship)
    return f"The boat is {mine.name}: she stands for all her boats here." if mine else ""


def _boat_place(world: Any, hull: Any, verb: str, said: str = "boat") -> Result:
    """`veer the boat astern` or `hoist in the boat` (or by her name, `_boat_said`): refused at
    once in `world.boats`'s words, or where the name is not her boat's (`_not_her_boat`), else
    begun (or waiting its turn) as the ship's evolution, as a whole-ship order is."""
    from freesail.orders.verbs import runner_of
    from freesail.world import boats

    not_hers = _not_her_boat(hull, said)
    if not_hers:
        named = boats.boat_named(hull, said)
        lost = getattr(named, "id", "") in boats.lost_boats(hull.ship)
        if verb == "veer the boat astern" and getattr(named, "file", None) and not lost:
            # she can be had all the same: by him who goes in her
            not_hers = f"{not_hers[:-1]}, and 'go to {named.name}' takes her out manned."
        raise OrderError(not_hers)
    evo, refusal = BOAT_PLACE[verb]
    runner = runner_of(hull.ship)
    in_hand = [
        i.evo.id
        for i in getattr(runner, "instances", None) or []
        if i.evo.id in ("hoist_in_boat", "veer_boat_astern")
    ]
    if in_hand:
        # one at a time: her place is not hers to read till the work in hand is done
        boat = boats.errands_boat(hull.ship)
        name = boat.name if boat is not None else "the boat"
        doing = (
            f"veering {name} astern" if in_hand[0] == "veer_boat_astern" else f"hoisting {name} in"
        )
        if in_hand[0] == evo:
            raise OrderError(f"The hands are {doing} already.")
        raise OrderError(f"The hands are {doing}; belay that first.")
    refused = getattr(boats, refusal)(world, hull.ship, getattr(hull, "dealings", None))
    if refused:
        raise OrderError(f"{refused[0].upper()}{refused[1:]}.")
    text = runner.start(hull.ship, evo, "her", {})
    data = {
        "verb": verb,
        "level": 1,
        "subjects": ["her"],
        "evolutions": [{"evolution": evo, "subject": "her", "params": {}}],
        "failed": [],
    }
    return "evolution.started", text, data


def _data(oars: Any) -> dict[str, Any]:
    return {
        "oars": int(oars.manned),
        "out": bool(oars.out),
        "stroke": stroke_words(oars.stroke),
        "hours": round(float(oars.hours), 2),
    }
