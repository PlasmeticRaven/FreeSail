"""The boat as a hull of the one world (package 82, item 4; the design's §5.3).

A ship's boat with a file of her own (`BoatSpec.file`, the five patterns `data/ships/boat-
*.yaml`) becomes a vessel of the sea with a hull of her own **when she is commanded**: `go
to the boat` (the player or a stationed person goes down into her to take her), `tow her
with the boat` (item 5) or `pull for ...` after `go to the boat`. She is put on the sea by
`Vessels.add` (her id `<her ship's id>:<boat id>`, her name "the Raven's boat", `boat=True`
so that she is seen within `BOAT_SEEN_NM` and no farther, her nation her ship's, her file
the pattern's, no brain: she is commanded or she is alongside), her hull made by
`crews.make_hull` from her file at her ship's truth a boat's length off the ship's lee
quarter, awake, her company mustered from her file (the coxswain and the oarsmen), the person
who commands her put aboard her by `movement.put_aboard` with his station following (his
harness or his seat, the design's §2; the drivers follow the player). Her errands as before
when nobody commands her: the prices, a letter, a passenger landed or fetched, the kedge laid
out, the pilot's cutter, the lighter's and the hoy's jobs run as they do by the script or the
port's jobs, with no hull made and no line moved. The one new road into the boat is to
command her.

Her tick is a hull's: the World's tick with her current, her physics by the oars
(`physics/oars.py`) and the lug, her lookout a man standing in her, her log her own while she
is away; `tick_boat` once a minute steers her for the coxswain's mark (`pull for`), brings
her alongside and hoists her in (`come alongside`: her people aboard the ship, the one who
commanded her back at his station, her log's notable lines folded into the ship's as
`boat.log` entries, her vessel gone from the sea and her hull released), and swamps her in a
sea above her weather. **The boat lost** is a state the ship's `BoatState` knows (`lost`,
with the word: swamped, stove, cut adrift); a boat lost is sent on no errand and manned by
nobody until the yard's job at a port replaces her (`demand a boat of the yard`, two days).
"""

from __future__ import annotations

import math
import re
from typing import Any

from freesail import units
from freesail.core.events import Severity
from freesail.orders.errors import OrderError
from freesail.physics.hull import WAY_ON_KN
from freesail.physics.oars import FULL as FULL_STROKE
from freesail.physics.oars import LYING_ON as LYING_STROKE
from freesail.world.geo import distance_words

__all__ = [
    "ALONGSIDE_M",
    "BOAT_DECK",
    "BOAT_WORDS",
    "SWAMP_STATES_LARGE",
    "SWAMP_STATES_SMALL",
    "come_alongside",
    "cut_adrift",
    "go_to_boat",
    "hoist_in",
    "is_boat",
    "lose_boat",
    "man_boat",
    "manned_hull",
    "ship_of",
    "tick_boat",
]

# Where a person stands in a boat (the hull's one deck place): "on the deck" in the places'
# words, "in the boat" in `where am I`'s.
BOAT_DECK = "deck"
# The words that name a boat in `go to the boat` and her kin (the file's kinds and the
# hands' words); a boat of the ship's by her own name beside them.
BOAT_WORDS = frozenset(
    {"boat", "launch", "cutter", "yawl", "jolly boat", "gig", "barge", "pinnace", "long boat"}
)
# Within this of her ship (metres), the boat is alongside and may be hoisted in: a boat's
# length and a little (judgement).
ALONGSIDE_M = 25.0
# A boat is hoisted out with the ship hove to or at anchor, not under way (the period's
# practice; the bound a hove-to ship's forereach and drift, judgement): knots in m/s.
HOIST_OUT_WAY_MS = 2.0 * 0.514444
# Hoisted out, she lies this far off the ship's lee quarter (metres; judgement: a boat's
# length clear of the side).
HOIST_OUT_OFF_M = 15.0
# A boat towed astern on her painter (package 90, A4; a boat's `towed`, which no committed file
# carries): hauled up alongside by the painter and manned at the gangway, she may be boarded with
# a little way on, the ship eased (JUDGEMENT: at more she sheers about and fills alongside; no
# period figure found), so the bound is three knots against a hoisting out's two; and manned she
# lies astern on the painter, its scope (JUDGEMENT: a short painter's length, two of her lengths
# and a little, so that she rides clear of the ship's stern).
HAUL_ALONGSIDE_WAY_MS = 3.0 * 0.514444
TOWED_ASTERN_M = 12.0
# A boat is hoisted out and veered astern unmanned with no sternway on the ship (the owner's B-8
# of 2026-12-05): a boat on her painter with the ship going astern rides up under the counter.
# The bound is the half knot at which the ship's own readings say she is making sternway
# (`physics.hull.WAY_ON_KN`, `api.readings.STERNWAY_WORDS`), so that a ship hove to with a few
# tenths of drift astern, which her readings call no way on, still veers her.
STERNWAY_HOIST_OUT_KN = WAY_ON_KN
# Within this of a port's shore (metres), the boat is at the quay (a cable: the shore's spot
# is a point of the chart, and the boat takes the ground or lies off the steps; judgement).
QUAY_M = 200.0
# The sea's states a boat cannot work in, towing her ship or towed or hoisted in (the design's
# §5.3; judgement): beyond "moderate" for a boat under twenty feet, beyond "short" for a
# launch or a cutter (`world.sea.SEA_STATE_WORDS`: smooth, moderate, short, heavy, very heavy).
SWAMP_STATES_SMALL = frozenset({"short", "heavy", "very heavy"})
SWAMP_STATES_LARGE = frozenset({"heavy", "very heavy"})
SMALL_BOAT_FT = 20.0
# And those she cannot live in at all, in open water (carried fault 222; judgement): a state
# worse. By the first table a launch of thirty feet was lost in the sea of twenty knots of wind,
# a day's ordinary breeze, and a yawl in that of sixteen; by this, in those of thirty-one and
# twenty. No boat had been lost by either: her hull keeps no sea, and the rule asked her for it.
LOST_STATES_SMALL = frozenset({"heavy", "very heavy"})
LOST_STATES_LARGE = frozenset({"very heavy"})
# How long she lives in such a sea when she is caught out in it, from her being told (minutes;
# judgement: of the accounts of boats swamped in James, Luce and the Naval Chronicle none says how
# long): a pull of half a mile, and time for her ship to run down to her.
LIVES_MIN = 10
# How far she pulls home within them: four cables. A frigate's launch, her ship hove to, made good
# 2.8 to 3.4 knots: in from four cables in 450 to 480 seconds, from five on one side only, and from
# six on neither (measured, 1 January 2027)
PULLS_HOME_M = 4 * 185.2
# The yard's time to find a ship a new boat (hours; judgement: two days), and the chandlers'
# price for one (pounds; judgement).
NEW_BOAT_HOURS = 48.0
NEW_BOAT_POUNDS = 25.0


# ---------------------------------------------------------------------------
# reading a hull
# ---------------------------------------------------------------------------


def is_boat(hull: Any) -> bool:
    """Whether a hull (or a World read at its current hull) is a boat's: her file has oars."""
    ship = getattr(hull, "ship", None)
    return getattr(getattr(ship, "spec", None), "oars", None) is not None


def the_sea_kept(world: Any) -> Any:
    """The game's one sea, whichever hull asks: the game's first ship keeps it, and a boat's hull
    and a consort's have none of their own. None where the scenario keeps none."""
    first = _root(world).__dict__.get("_own")
    return getattr(first if first is not None else world, "sea", None)


def the_sea(world: Any) -> tuple[str, str]:
    """The state and the words of the game's one sea (`the_sea_kept`), ("", "") for none."""
    sea = the_sea_kept(world)
    if sea is None:
        return "", ""
    try:
        reading = sea.reading()
        return str(reading.state), str(reading.words)
    except Exception:  # noqa: BLE001  (a sea that cannot be read stops no boat)
        return "", ""


def cannot_live(world: Any, length_ft: float, pos: Any) -> str:
    """The sea's words where a boat of this length cannot live in it, lying or pulling at `pos`;
    "" where she can, or in a port's own water (`Ports.in_port_at`), which the sea outside is not
    in: the game keeps one sea, and a road or a harbour would have been as bad as the offing."""
    state, words = the_sea(world)
    if state not in (LOST_STATES_SMALL if length_ft < SMALL_BOAT_FT else LOST_STATES_LARGE):
        return ""
    ports = getattr(_root(world), "ports", None)
    if pos is not None and ports is not None and ports.in_port_at(pos) is not None:
        return ""
    return words or state


def going_down(ship_hull: Any) -> bool:
    """Whether a ship is lost under her people: the water has beaten her pumps, or she has
    foundered or bilged (`world.water`)."""
    well = (getattr(ship_hull.ship, "extra", None) or {}).get("well")  # and none made by asking
    beaten, lost = (getattr(well, k, None) for k in ("pumps_lost_tick", "foundered"))
    return beaten is not None or lost is not None


def too_much_sea(world: Any, ship_hull: Any, spec: Any) -> str:
    """The one question every order that puts a boat on the water asks at its start: the sea's
    words where it is more than she can live in (`cannot_live`) and her ship swims, else "". From
    a ship going down her people take to the boats whatever the sea, and are lost in them if it is
    more than they can live in (the owner, 23 December 2026)."""
    if spec is None or going_down(ship_hull):
        return ""
    pos = getattr(ship_hull, "position", None)
    return cannot_live(world, float(getattr(spec, "length_ft", 16.0) or 16.0), pos)


def refuse_the_sea(world: Any, ship_hull: Any, spec: Any, errand: bool = False) -> None:
    """A boat is not put into a sea she cannot live in (`too_much_sea`): refused in words, with the
    first of her ship's that does. An `errand`'s boat is not chosen, and is a job and no hull: one
    away already as the sea gets up is not swamped, which the words say (carried fault 620)."""
    sea = too_much_sea(world, ship_hull, spec)
    if not sea:
        return
    pos = getattr(ship_hull, "position", None)
    boats = getattr(ship_hull.ship.spec, "boats", None) or []
    live = [
        b
        for b in boats
        if not errand
        and getattr(b, "file", None)
        and not cannot_live(world, float(b.length_ft), pos)
    ]
    serves = (
        f"{_cap(live[0].name)} lives in it: 'go to {live[0].name}'"
        if live
        else "Wait for it to go down"
        + ("; one away on an errand already comes home" if errand else "")
    )
    raise OrderError(
        f"Too much sea for {spec.name} ({sea}): she would be swamped, and the ship swims. {serves}."
    )


def ship_of(world: Any, boat_hull: Any) -> Any:
    """The hull of the ship a boat belongs to; None for a hull that is no ship's boat."""
    sid = boat_hull.__dict__.get("boat_of") if hasattr(boat_hull, "__dict__") else None
    ship = (getattr(world, "hulls", None) or {}).get(str(sid)) if sid else None
    if ship is not None:
        from freesail.world.hulls import gone

        if gone(ship):
            return None  # the game's first hull gone from the sea: a boat of no ship
    return ship


def _hull_on_the_sea(world: Any, hid: Any) -> Any:
    """A hull a boat's mark names, by her id: None for none, and for the game's first hull gone
    from the sea, whose object is kept (`hulls.gone`): a boat pulled for the spot for ever,
    lay fast alongside her, and put visitors aboard a ship gone down."""
    from freesail.world.movement import hull_of

    return hull_of(world, str(hid or "")) if hid else None


def manned_hull(world: Any, ship_hull: Any) -> Any:
    """The hull of the ship's boat manned and away, None when she is at the booms, on an
    errand of the script's, or lost."""
    dealings = getattr(ship_hull, "dealings", None)
    hid = str(getattr(getattr(dealings, "boat", None), "hull", "") or "")
    return _boat_hull(world, hid) if hid else None


def _boat_hull(world: Any, hid: str) -> Any:
    """The boat's hull by her id, or None: from the World's hulls, else from her vessel on the
    sea, which keeps it, and then put among the hulls again (the owner, 28 December 2026: a
    consort's launch towing her, and "no boat of hers is away as a vessel")."""
    hulls = getattr(world, "hulls", None)
    held = (hulls or {}).get(hid)
    if held is not None or not hid:
        return held
    sea = getattr(world, "vessels", None)
    vessel = sea.get(hid) if sea is not None and hasattr(sea, "get") else None
    crew = None if vessel is None or getattr(vessel, "done", False) else vessel.crew
    if crew is not None and isinstance(hulls, dict):
        hulls[hid] = crew
    return crew


def boat_named(ship_hull: Any, words: str = "") -> Any:
    """The boat of the ship's file the words name ('the launch', 'the cutter', 'the boat'): by
    her name, her kind or her id; with no words, or "the boat" where none is called so, the one
    her people can spare (`_spared`), of those with a file of their own. None for no boat; a boat
    without a file is returned too, for the refusal's words."""
    spec = getattr(getattr(ship_hull, "ship", None), "spec", None)
    boats = list(getattr(spec, "boats", None) or [])
    if not boats:
        return None
    key = " ".join(str(words or "").lower().replace("-", " ").split()).removeprefix("the ").strip()
    if not key or key == "boat":
        with_file = [b for b in boats if getattr(b, "file", None)]
        if with_file and (not key or len(boats) == 1 or key == "boat"):
            named = [b for b in with_file if b.name.lower().removeprefix("the ") == "boat"]
            return named[0] if named else _spared(spec, with_file)
        return boats[0]
    for b in boats:  # "the long boat" is the long-boat
        names = (b.id.replace("_", " "), b.name.lower().removeprefix("the "), str(b.kind or ""))
        if key in {n.lower().replace("-", " ") for n in names}:
            return b
    return None


# of a ship's company, the most that go in a boat nobody has named, as one in so many (judgement)
SPARED = 3


def _spared(spec: Any, boats: list[Any]) -> Any:
    """The first of the boats (a ship lists her largest first) whose crew is no more than a third
    of her company; where every one takes more, the one that takes the fewest. A merchant brig of
    sixteen sends her jolly boat and not seven men in her long-boat, which can be manned since
    every boat has a file; the frigate sends her launch. A boat called for by name is hers."""
    company = int(getattr(getattr(spec, "crew", None), "complement", 0) or 0)
    spared = [b for b in boats if SPARED * int(b.crew) <= company]
    return spared[0] if spared else min(boats, key=lambda b: int(b.crew))


# ---------------------------------------------------------------------------
# manning her
# ---------------------------------------------------------------------------


def _takes_it_off(ship: Any, otherwise: str) -> str:
    """The order that takes her way off her: `lie on your sweeps` where they are what gives it her
    (package 90, A7), else as said."""
    sweeps = (getattr(ship, "extra", None) or {}).get("sweeps")
    return "'lie on your sweeps'" if sweeps is not None and sweeps.pulling else otherwise


def way_on_her(ship_hull: Any, boat: Any = None) -> str:
    """The words refusing a boat hoisted out while she has way on her (more than
    `HOIST_OUT_WAY_MS` through the water), or "" where she may hoist one out. Shared by
    `man_boat` and package 60's transfer. A towed boat (package 90, A4) is hauled alongside
    and manned, not hoisted out, up to `HAUL_ALONGSIDE_WAY_MS`."""
    way = abs(float(getattr(getattr(ship_hull.ship, "dyn", None), "u", 0.0) or 0.0))
    if getattr(boat, "towed", False):
        if way > HAUL_ALONGSIDE_WAY_MS:
            return (
                f"She has {units.ms_to_knots(way):.1f} knots of way on her; "
                f"{_takes_it_off(ship_hull.ship, 'heave to or shorten sail')} before the boat is "
                "hauled alongside and manned."
            )
        return ""
    if way > HOIST_OUT_WAY_MS:
        return (
            f"She has {units.ms_to_knots(way):.1f} knots of way on her; "
            f"{_takes_it_off(ship_hull.ship, 'heave to or come to an anchor')} before the boat is "
            "hoisted out."
        )
    return ""


def _launched(boat: Any) -> str:
    """'hoisted out', or 'hauled alongside' of a boat towed astern (package 90, A4)."""
    return "hauled alongside" if getattr(boat, "towed", False) else "hoisted out"


def _back_aboard(boat: Any) -> str:
    """'hoisted in', or 'veered astern on her painter again' of a towed boat (package 90, A4)."""
    return "veered astern on her painter again" if getattr(boat, "towed", False) else "hoisted in"


def man_boat(world: Any, ship_hull: Any, words: str = "", by: str = "") -> tuple[Any, str]:
    """The ship's boat manned as a hull of the world: (her hull, the words). Refused in
    words for a ship with no boat, a boat with no file of her own, a boat away on an
    errand, one manned already, or one lost."""
    from freesail.world.crews import make_hull
    from freesail.world.ports import BoatState
    from freesail.world.ships import BOAT_SEEN_NM, Vessel

    dealings = getattr(ship_hull, "dealings", None)
    if dealings is None:
        raise OrderError("She has no boat to man: no dealings are kept for her.")
    spec = boat_named(ship_hull, words)
    if spec is None:
        boats = getattr(getattr(ship_hull.ship, "spec", None), "boats", None) or []
        if not boats:
            raise OrderError("She carries no boat: the ship's file lists none.")
        names = ", ".join(b.name for b in boats)
        raise OrderError(f"No boat of hers answers to {words!r}; her boats: {names}.")
    state = dealings.boat
    if state.lost:
        gone = state.boat_name or "the boat"
        if state.boat_id and str(spec.id) != str(state.boat_id):
            raise OrderError(
                f"{_cap(gone)} is lost: {state.lost_words}, and one boat stands for all of hers "
                f"here: nobody mans {spec.name} till a yard gives her a new one ('demand a boat of "
                "the yard')."
            )
        raise OrderError(f"{_cap(spec.name)} is lost: {state.lost_words}; nobody mans her.")
    if state.hull:
        held = (getattr(world, "hulls", None) or {}).get(state.hull)
        who = state.commander or "her crew"
        if held is not None:
            raise OrderError(f"{_cap(spec.name)} is manned and away already, {who} in her.")
    if state.away:
        raise OrderError(f"{_cap(spec.name)} is away already ({state.words()}).")
    if not getattr(spec, "file", None):
        raise OrderError(
            f"{_cap(spec.name)} has no file of her own to be a vessel by: her errands are the "
            "script's ('send the boat ashore', 'send the boat to the <ship>')."
        )
    refused = way_on_her(ship_hull, spec)
    if refused:
        raise OrderError(refused)
    refuse_the_sea(world, ship_hull, spec)
    pos = getattr(ship_hull, "position", None)
    if pos is None:
        raise OrderError(
            f"The boat is {_launched(spec)} on the sphere alone; this world has no chart."
        )
    # hoisted out and lying off the lee quarter
    wind = getattr(ship_hull, "wind", None)
    lee = (float(getattr(wind, "direction_from", 0.0)) + math.pi) if wind is not None else 0.0
    heading = float(getattr(ship_hull.ship, "heading", 0.0) or 0.0)
    aft = heading + math.pi
    dx = HOIST_OUT_OFF_M * (0.7 * math.sin(lee) + 0.7 * math.sin(aft))
    dy = HOIST_OUT_OFF_M * (0.7 * math.cos(lee) + 0.7 * math.cos(aft))
    if getattr(spec, "towed", False):
        # package 90, A4: manned from alongside, she lies astern on her painter, not off the
        # lee quarter where a boat hoisted out is put
        dx, dy = TOWED_ASTERN_M * math.sin(aft), TOWED_ASTERN_M * math.cos(aft)
    where = pos.advanced(dx, dy)
    ship_name = str(getattr(ship_hull.ship, "name", "") or "the ship")
    name = f"the {ship_name}'s {spec.name.removeprefix('the ')}"
    vessel = Vessel.boat_of(
        str(ship_hull.id),
        {"kind": "a boat", "name": name, "pace_kn": 0.0, "seen_nm": BOAT_SEEN_NM},
        id=f"{ship_hull.id}:{spec.id}",
        ship_file=str(spec.file),
        nation=str(getattr(dealings, "ship_nation", "") or "britain"),
        position=where,
        heading_deg=units.rad_to_deg(heading) % 360.0,
        speed_kn=0.0,
        plan=[("lie_to", math.inf)],
        sail_state="under oars",
        what="a boat",
    )
    world.vessels.add(vessel)
    hull = make_hull(world, vessel)
    hull.__dict__["boat_of"] = str(ship_hull.id)
    hull.__dict__["boat_id"] = str(spec.id)
    # manned by a STATION's order at its sample, the second she was manned in is not hers
    # (`Vessels.tick_crews`): a replay by the acts gives that order again between two ticks. A
    # standing order's firing, a rule's or the player's hand mans her at the same place of the
    # tick in play and in every replay, and she has that second as she always had: marked
    # whoever manned her, a consort's boat manned for her own standing tow lost a second she had
    # on the trunk, and a save of the trunk's replayed otherwise by the acts (the officer's
    # reader's must on d0947089, 26 December 2026).
    from freesail.core import acts

    if acts.acting_station(_root(world)) or acts.acting_station(world):
        hull.__dict__["manned_tick"] = int(world.clock.tick)
    hull.ship.name = name
    # hoisted out with her mast unstepped and laid along the thwarts: the oars first, the
    # lug when 'step the mast' and 'set the lug' are given (the period's practice)
    for spar in hull.ship.spars.values():
        if getattr(spar, "cls", "") == "mast":
            spar.sent_down = True
    dealings.boat = BoatState(
        away=True,
        boat_id=spec.id,
        boat_name=spec.name,
        errand="manned",
        phase="manned",
        since_tick=int(world.clock.tick),
        hull=str(hull.id),
    )
    oars = _oars(hull)
    n = int(oars.number) if oars is not None else int(spec.oars)
    lying = "astern on her painter" if getattr(spec, "towed", False) else "off the lee quarter"
    text = (
        f"{_cap(spec.name)} {_launched(spec)} and manned: her coxswain and {n} oarsmen in her, "
        f"lying {lying}{' by ' + by if by else ''}."
    )
    ship_hull.record(
        Severity.NOTABLE,
        "boat.manned",
        text,
        data={"boat": spec.id, "hull": str(hull.id), "oars": n},
    )
    hull.record(
        Severity.NOTABLE,
        "boat.manned",
        f"{_cap(name)} manned from the {ship_name}: the coxswain at the yoke lines, {n} oars; "
        "the oars in until 'give way'.",
        data={"ship": str(ship_hull.id), "oars": n},
    )
    return hull, text


def go_to_boat(world: Any, person: Any, words: str = "") -> tuple[str, str, dict[str, Any]]:
    """`go to the boat` (`go to the launch`, a boat of the file's by her name): the boat
    manned and made a hull if she is not, his person put aboard her with his station
    following, and the drivers following him when he is the player's."""
    from freesail.world.movement import hull_of, put_aboard

    here = hull_of(world, getattr(person, "hull", None))
    if (boat := lying_for(world, person)) is not None:
        return step_into_her(world, person, boat, home=False)
    if here is None or not getattr(person, "aboard", True):
        raise OrderError("You are not aboard any ship; the boat is hers to go down into.")
    if is_boat(here):
        raise OrderError(f"You are in {hull_name_of(here)} already.")
    if getattr(person, "occupied", False):
        raise OrderError(f"You are at the {person.task}; the boat waits on it.")
    home = hull_of(world, getattr(person, "home", None))
    made = ""
    if home is not None and home is not here:
        # a visitor aboard another ship (package 65, step 4; decision 62): his own boat,
        # lying alongside her where she brought him, takes him off; her boats are not his
        hull = manned_hull(world, home)
        if hull is None:
            raise OrderError(
                f"No boat of the {hull_name_of(home)}'s is manned here; 'come aboard' has "
                f"the {hull_name_of(here)} send hers for you."
            )
        _bearing, distance = _bearing_distance(here, hull)
        if distance is not None and distance > ALONGSIDE_M:
            raise OrderError(
                f"{_cap(hull_name_of(hull))} is away, {distance_words(distance)} off; she "
                "comes alongside first."
            )
    else:
        hull = manned_hull(world, here)
    if hull is None:
        hull, made = man_boat(world, here, words, by=person.name)
    else:
        bearing, distance = _bearing_distance(here, hull)
        if distance is not None and distance > ALONGSIDE_M:
            raise OrderError(
                f"{_cap(hull_name_of(hull))} is away, {distance_words(distance)} off; she "
                "comes alongside first ('come alongside' from her, or wait for her)."
            )
    players = _players_person(world, person)
    kind, text, data = put_aboard(world, person, hull, BOAT_DECK, by="the boat", said=True)
    if players:
        follow_boat(world, hull, person)
    oars = _oars(hull)
    tail = f" {oars.words()[:1].upper()}{oars.words()[1:]}." if oars is not None else ""
    text = f"{made + ' ' if made else ''}{person.name} went down into {hull_name_of(hull)}.{tail}"
    from freesail.world.movement import boat_commander, harness_of, seat_of_person

    if boat_commander(world, hull) == person.name and (
        harness_of(world, person) or seat_of_person(world, person)
    ):
        # a held station is told at once that she is his and what takes him home (carried fault
        # 167): his brief is not sent again when he changes hulls
        text += (
            " She is yours to command: 'out oars' and 'give way' pull her, 'pull for ...' and "
            f"'steer ...' take her where you will, and 'come aboard' takes you back to the "
            # HER OWN ship, which is his: not the deck he came down from, where she lay
            # alongside a ship he was visiting (the play of 7d2556ae, cases 2 and 15)
            f"{hull_name_of(ship_of(world, hull) or here)}."
        )
    who = boat_commander(world, hull)
    if who and who != person.name:
        # one carried in her, whom another commands (carried fault 167): he takes nothing
        hull.record(
            Severity.NOTABLE,
            "boat.commanded",
            f"{person.name} is in her; {who} has her.",
            data={"commander": who},
        )
    else:
        hull.record(Severity.NOTABLE, "boat.commanded", f"{person.name} takes her.", data={})
    return "person.aboard", text, data | {"boat": str(hull.id)}


def step_ashore(world: Any, person: Any, hull: Any) -> tuple[str, str, dict[str, Any]]:
    """`go ashore` from a manned boat at the quay, or on the beach under it (carried fault 664): he
    could pull his own launch there and not step out of her. He is landed as her errand lands a
    man, his station at home in his ship again and the drivers with it where she swims; the boat
    lies where she is with her coxswain, for `come aboard` (`step_into_her`)."""
    from freesail.world.movement import put_aboard, settle_boat

    name = hull_name_of(hull)
    mark = getattr(_oars(hull), "pulling_for", None) or {}
    if not mark.get("landed"):
        raise OrderError(f"{_cap(name)} is not at the quay. 'Pull for the quay', then 'go ashore'.")
    ship_hull = ship_of(world, hull)
    swims = ship_hull is not None and not gone_down(ship_hull)
    dealings = (ship_hull if swims else hull).dealings
    port = dealings.ports.get(str(mark["landed"]))
    if port is None:
        raise OrderError("There is no port at this landing to go ashore at.")
    if dealings.stance(port) == "hostile":
        raise OrderError(f"{port.name} is hostile to you; whoever landed there would be taken.")
    if getattr(person, "occupied", False):
        raise OrderError(f"You are at the {person.task}.")
    if swims:
        if getattr(_root(world), "followed", None) == hull.id and _players_person(world, person):
            _root(world).follow_him(str(ship_hull.id), body=False)
        put_aboard(world, person, ship_hull, "deck", by="the boat", said=False)
    person.aboard, person.where = False, "shore"
    person.port, person.ashore_at = port.id, "quay"
    settle_boat(world, hull)
    how = "up from the beach to" if mark.get("beach") else "at"
    text = f"{person.name} went ashore {how} {port.shore.name}. {_cap(name)} lies there for him"
    text = f"{text}, her coxswain in her: 'come aboard' takes him off in her."
    hull.record(Severity.NOTABLE, "person.ashore", text, data={"port": port.id})
    return "person.ashore", text, {"person": person.name, "port": port.id, "boat": str(hull.id)}


def lying_for(world: Any, person: Any) -> Any:
    """The manned boat lying at the port a man is ashore at, that he may step into: of the ship he
    came ashore from or his own, or the boat he landed from, her ship gone; None for none."""
    if getattr(person, "aboard", True) or str(getattr(person, "where", "")) != "shore":
        return None
    left, home = str(getattr(person, "left_hull", "") or ""), str(getattr(person, "home", "") or "")
    for hull in (getattr(_root(world), "hulls", None) or {}).values():
        if not is_boat(hull):
            continue
        mark = getattr(_oars(hull), "pulling_for", None) or {}
        hers = str(hull.__dict__.get("boat_of") or "")
        if mark.get("landed") == person.port and {str(hull.id), hers} & {left, home} - {""}:
            return hull
    return None


def step_into_her(
    world: Any, person: Any, hull: Any, home: bool
) -> tuple[str, str, dict[str, Any]]:
    """A man ashore into the boat that lies for him; with `home`, she pulls for her ship where she
    swims. The drivers follow him."""
    from freesail.world.movement import late_ship, put_aboard

    _kind, _text, data = put_aboard(world, person, hull, BOAT_DECK, by="the boat", said=True)
    if _players_person(world, person):
        follow_boat(world, hull, person)
    text = f"{person.name} went down into {hull_name_of(hull)} at the quay."
    ship_hull = ship_of(world, hull)
    if ship_hull is not None and not gone_down(ship_hull):
        if home:
            text = f"{text} {come_alongside(world, hull)}"
    else:
        her = hull_name_of(ship_hull) if ship_hull is not None else late_ship(world, hull)[1]
        text = (
            f"{text} The {her} is gone: 'come alongside the <ship>' puts you aboard a ship in "
            "sight, and 'pull for' takes her where you will."
        )
    return "person.aboard", text, data | {"boat": str(hull.id)}


def follow_boat(world: Any, hull: Any, person: Any) -> None:
    """The drivers follow the player into the boat (and back): a consequence of his order,
    recorded as a routine line `hull.followed` of the ship's log and never as a driver's
    input, so that a replay of the order moves it the same; the console's and the browser's
    `follow` stand for the owner's own choice."""
    if getattr(_root(world), "followed", None) == hull.id:
        return
    root = _root(world)
    root.follow_him(str(hull.id))
    # on the World itself, the boat current (package 97: a hull's façade given here, the
    # player's bound systems', makes herself current again in her own `record`)
    with root.as_hull(hull):
        root.record(
            Severity.ROUTINE,
            "hull.followed",
            f"The drivers follow {person.name} into {hull_name_of(hull)}: her readings are his.",
            data={"ship": str(hull.id), "person": person.name},
        )


# ---------------------------------------------------------------------------
# her tick: the coxswain's mark, alongside, swamped
# ---------------------------------------------------------------------------


# The tow (package 82, item 5; the design's §6): the tow-line's length, the boat ahead of
# the ship's stem on the bearing (a hawser's bight to her stern-sheets, Luce 1866 'Boats',
# 'Towing'; the length judgement: twenty fathoms of hawser out, so that her oars clear the
# ship's bow and the line does not sag to the water at a knot), and the lever the line's
# pull acts on at the stem, the cable's at the hawse (`physics/anchor.HAWSE_FRACTION`).
TOW_LINE_M = 36.0
TOW_ERRAND = "towing"
OFF_FOR_S = 600  # towed off the ground, she is clear of it when she has been afloat this long
SOUND_EVERY_S = 30  # and how often her people sound about her meanwhile
NO_FARTHER_S = 300  # a boat that has not stirred her for this long, the ground bearing nothing


def tow_with_boat(world: Any, ship_hull: Any, rest: str = "", words: str = "") -> str:
    """`tow her with the boat [to <the point or bearing>]` from the ship, or with a boat of hers
    by her name (`words`, as `go to the long-boat` reads one; she sent "the boat" whatever was
    said, or took the name for a bearing), in a calm or an air
    too light to steer by: the boat manned and made a hull of the world (`man_boat`) with the
    tow-line, her oars out and giving way, holding her station a line's length ahead on the
    bearing (ahead when none is said, as the kedge is laid ahead); the force on the ship is
    the boat's oars' net pull at the ship's speed, read by the integrator at her stem
    (`ship.extra["tow"]`, `physics/integrate.py`). Refused in a sea the boat cannot work in
    (the same bound as her swamping), with no boat, with the boat away or lost, and when
    the ship is at anchor. Aground the boat has hold of her for when she lifts (carried fault
    630, the owner's wish; `Ground.boat_kn`): with no bearing said, to the deepest water about
    her, which her people find with the lead."""
    low = " ".join(rest.lower().split()).removeprefix("to the ").removeprefix("to ").strip(" .")
    heading = float(getattr(ship_hull.ship, "heading", 0.0) or 0.0)
    bearing = heading
    said = "ahead"
    if low and low not in ("ahead", "right ahead", "straight ahead"):
        point = units.parse_compass_point(low)
        if point is None:
            m = re.fullmatch(r"(\d{1,3})(?:\s*degrees)?(?:\s*true)?", low)
            if m is None:
                raise OrderError(
                    f"'{rest}' is not a bearing to tow her on; say 'tow her with the boat to "
                    "the NE', a bearing in degrees, or nothing for right ahead."
                )
            point = math.radians(float(m.group(1)) % 360.0)
        bearing = float(point)
        said = f"to the {units.format_heading(bearing)}"
    aground = _aground(ship_hull)
    if getattr(ship_hull, "at_anchor", False) and not aground:
        raise OrderError("She is at anchor; weigh first, and the boat can tow her.")
    ground = getattr(ship_hull, "ground", None) if aground else None
    if ground is not None:
        # what was found is said and no more: there may be deep water close by, over ground that
        # she cannot be drawn across (the play reader: twenty metres from a cutter, on the ebb)
        state = ground.world.tide_state
        ebbs = state is not None and not state.rising
        over = "the tide is not making: the boat cannot draw her over the ground she lies on"
        if not low:
            if ground.to_deep_water() is None:
                raise OrderError(
                    f"She is aground, and {over}. Wait for the flood, or lay out the kedge."
                    if ebbs
                    else "She is aground, and her people find no better water that the boat can "
                    "draw her into from where she lies. Wait for the tide, or lay out the kedge."
                )
        elif ground.water_to(bearing) is None:
            raise OrderError(
                f"She is aground, and {over}, {said} or any other way. Wait for the flood, or lay "
                "out the kedge."
                if ebbs and ground.to_deep_water() is None
                else f"She is aground, and there is no way for her {said} from where she lies: the "
                "boat would pull her harder on. Say 'tow her with the boat' and her people find "
                "the best water."
            )
    spec = boat_named(ship_hull, words)
    if spec is None and words:
        hers = ", ".join(b.name for b in getattr(ship_hull.ship.spec, "boats", None) or [])
        raise OrderError(f"No boat of hers answers to {words!r}; her boats: {hers}.")
    if not words:
        # THE TOW IS HEAVY WORK, AND HER LARGEST BOAT'S WHERE THE ORDER NAMES NONE (carried
        # fault 631; Luce 1866, 'Towing': "the heaviest boats should always be nearest the
        # tow"; player B on 3451ec99d: in a calm the merchant brig's jolly boat was manned for
        # it, with four oars). A boat the order names is the one manned, as the trunk has it.
        heavy = errands_boat(ship_hull.ship)
        if getattr(heavy, "file", None):
            spec = heavy
    sea = _sea_swamps(world, spec) if spec is not None and getattr(spec, "file", None) else ""
    if sea:
        raise OrderError(
            f"{_cap(spec.name)} cannot work in this sea ({sea}); wait for it to go down."
        )
    manned = words or (spec.name if spec is not None else "")
    hull, _text = man_boat(world, ship_hull, manned, by="for the tow")
    oars = _oars(hull)
    oars.out, oars.manned, oars.stroke = True, oars.number, FULL_STROKE
    n = int(oars.number)
    pulls = n * float(oars.thrust_n) / 1000.0
    if ground is not None and not low:
        bearing, _clear = ground.to_deep_water(pulls)
        said = f"to the {units.format_heading(bearing)}, the best water about her"
    oars.pulling_for = {
        "tow": str(ship_hull.id),
        "bearing_rad": bearing,
        "said_h": 0,
    }
    if aground:
        now = int(_root(world).clock.tick)
        kept = {
            "aground": True,
            "sounding": ground is not None and not low,
            "points_said": bearing,
            "gave_way": now,
        }
        oars.pulling_for = oars.pulling_for | kept
    state = ship_hull.dealings.boat
    state.errand = TOW_ERRAND
    state.phase = f"towing ahead {said}"
    ship_hull.ship.extra["tow"] = {"boat": str(hull.id), "force_n": 0.0, "bearing_rad": bearing}
    # the helmsman follows the boat (the period's practice: the helm put over to help her
    # head round and then steered after the tow); `steer` afterwards if you will
    from freesail.ship.parts import HelmMode

    dyn = ship_hull.ship.dyn
    stern = ground is not None and _from_her_stern(ship_hull, bearing)
    if not stern:
        dyn.target_heading = units.wrap_2pi(bearing)
    else:
        dyn.target_heading = float(dyn.heading)
        ship_hull.ship.extra["tow"]["stern"] = True
    if hasattr(dyn, "helm_mode"):
        dyn.helm_mode = HelmMode.HEADING
    _tow_station(hull, ship_hull, bearing)
    text = (
        f"{_cap(spec.name)} {_launched(spec)} and manned for the tow, the hawser's bight to her "
        f"stern-sheets; "
        + (
            f"with {n} oars she points {said}{', the line from the stern' if stern else ''}, and "
            + ground.boat_words(pulls, bearing)
            if ground is not None
            else f"she pulls {said} with {n} oars, and the ship's head will follow her."
        )
    )
    ship_hull.record(
        Severity.NOTABLE,
        "boat.towing",
        text,
        data={
            "boat": spec.id,
            "hull": str(hull.id),
            "oars": n,
            "bearing_deg": round(math.degrees(bearing) % 360.0, 1),
        },
    )
    hull.record(
        Severity.NOTABLE,
        "boat.towing",
        f"The tow-line made fast; giving way {said}, the {hull_name_of(ship_hull)} astern on "
        "the line.",
        data={"ship": str(ship_hull.id)},
    )
    return text


def _point_her(world: Any, hull: Any, ship_hull: Any, mark: dict[str, Any], pull_kn: float) -> None:
    """A boat that has hold of a ship aground, as she gives way and whenever a minute has gone by
    and she has drawn her no farther: her people sound again about her, and point for the best
    water there is now, if the way was left to them; and it is said once that there is none."""
    ground, now = ship_hull.ground, int(_root(world).clock.tick)
    found = ground.to_deep_water(pull_kn) if mark.get("sounding") else None
    # who would only take the ground again, by the stream or a bank beyond, is not drawn off to it
    best = found[0] if found is not None and found[1] else None
    mark["holds"] = bool(mark.get("sounding")) and best is None
    if best is not None and best != mark.get("bearing_rad"):
        mark["bearing_rad"] = best
        if not _from_her_stern(ship_hull, best):
            ship_hull.ship.dyn.target_heading = units.wrap_2pi(best)
        ship_hull.dealings.boat.phase = f"towing to the {units.format_heading(best)}"
        said = mark.get("points_said")
        if said is None or abs(units.wrap_pi(best - float(said))) > math.radians(40.0):
            mark["points_said"] = best
            text = (
                f"Better water for her to the {units.format_heading(best)}: the boat points there."
            )
            ship_hull.record(Severity.ROUTINE, "boat.points", text, data={})
        return
    drawn = int(ground.drawn_tick)
    told = int(mark.get("no_farther", -1))
    idle = now - max(drawn, int(mark.get("gave_way", now)))
    if told >= max(0, drawn) or idle < NO_FARTHER_S and not mark["holds"]:
        return
    mark["no_farther"] = now
    bearing = float(mark.get("bearing_rad", 0.0))
    against = ground.sets_against(pull_kn, bearing)
    none = "there is no better water that she can be drawn into"
    why = f"{against} sets against her" if against else none
    if found is not None and not found[1] and not against:
        why = "the stream or the next bank would have her on the ground again"
    state = ground.world.tide_state
    tide = "as the tide makes" if state is not None and state.rising else "on the next flood"
    does = "can draw her no farther" if drawn > 0 else "lies on her oars and does not draw her"
    text = f"The boat {does}: {why}. She is to float by herself {tide}, if no better shows."
    ship_hull.record(Severity.NOTABLE, "boat.no_farther", text, data={})


def _aground(hull: Any) -> bool:
    """Whether she is aground (`world.ground`, kept in `ship.extra["aground"]`)."""
    extra = getattr(hull.ship, "extra", None) or {}
    return bool(extra.get("aground")) or bool(getattr(hull, "_aground", False))


def towing_hull(world: Any, ship_hull: Any) -> Any:
    """The boat's hull towing this ship, or None."""
    tow = (getattr(ship_hull.ship, "extra", None) or {}).get("tow")
    if not isinstance(tow, dict):
        return None
    return _boat_hull(world, str(tow.get("boat", "")))


def end_tow(world: Any, ship_hull: Any, why: str = "the line cast off") -> str:
    """The tow ended: the line cast off, the boat hoisted in by `hoist_in`'s road, the ship's
    way left to die."""
    hull = towing_hull(world, ship_hull)
    extra = getattr(ship_hull.ship, "extra", None)
    if isinstance(extra, dict):
        extra.pop("tow", None)
    if hull is None:
        raise OrderError("No boat of hers is towing.")
    oars = _oars(hull)
    if oars is not None:
        oars.pulling_for = {}
    ship_hull.record(
        Severity.NOTABLE,
        "boat.tow_ended",
        f"The tow ended, {why}; {hull_name_of(hull)} drops alongside. Her way is left to die.",
        data={"hull": str(hull.id)},
    )
    return hoist_in(world, hull)


def _fast_alongside(hull: Any, other: Any) -> None:
    """The boat made fast alongside another ship (package 65, step 4): a boat's length off
    her starboard side, her heading and her way the ship's, as the tow's coupling is."""
    ship = other.ship
    pos = getattr(other, "position", None)
    if pos is None:
        return
    heading = float(ship.dyn.heading)
    abeam = heading + math.pi / 2
    off = 0.5 * float(getattr(ship.hull, "beam_m", 10.0) or 10.0) + ALONGSIDE_M / 2
    dyn = hull.ship.dyn
    hull.__dict__["_position"] = pos.advanced(off * math.sin(abeam), off * math.cos(abeam))
    hull.__dict__["_geo_last"] = (float(dyn.x), float(dyn.y))
    dyn.heading = units.wrap_2pi(heading)
    dyn.target_heading = dyn.heading
    dyn.u = max(0.0, float(ship.dyn.u))
    dyn.speed = dyn.u
    dyn.v = 0.0
    dyn.r = 0.0
    dyn.rudder = 0.0


def _from_her_stern(ship_hull: Any, bearing: float) -> bool:
    """Whether a ship aground is drawn off by a line from her stern: where the way lies abaft her
    beam, as it most often does who ran on going ahead. By the stem her head was swung round to it
    as she floated, and her stern on to the bank again."""
    return math.cos(bearing - float(ship_hull.ship.dyn.heading)) < 0.0


def _tow_station(hull: Any, ship_hull: Any, bearing: float) -> None:
    """The boat's place on the line: a line's length ahead of the ship's stem on the bearing, or of
    her stern where the line is led from there (`_from_her_stern`), her heading the bearing, her
    way the ship's (the two are one body on the line: the coupling is kinematic, stable and costing
    nothing)."""
    ship = ship_hull.ship
    pos = getattr(ship_hull, "position", None)
    if pos is None:
        return
    stem = 0.5 * float(ship.hull.length)
    if (ship.extra.get("tow") or {}).get("stern"):
        stem = -stem
    heading = float(ship.dyn.heading)
    dx = stem * math.sin(heading) + TOW_LINE_M * math.sin(bearing)
    dy = stem * math.cos(heading) + TOW_LINE_M * math.cos(bearing)
    dyn = hull.ship.dyn
    hull.__dict__["_position"] = pos.advanced(dx, dy)
    hull.__dict__["_geo_last"] = (float(dyn.x), float(dyn.y))
    dyn.heading = units.wrap_2pi(bearing)
    dyn.target_heading = dyn.heading
    dyn.u = max(0.0, float(ship.dyn.u) * math.cos(bearing - heading))
    dyn.speed = dyn.u
    dyn.v = 0.0
    dyn.r = 0.0
    dyn.rudder = 0.0


def _tow_tick(world: Any, hull: Any, ship_hull: Any, oars: Any, mark: dict[str, Any]) -> None:
    """Each tick of the towing boat: the net pull at the ship's speed written for the
    integrator, her station kept, the men's tiring said once an hour."""
    from freesail.physics import hull as hp
    from freesail.physics.oars import oar_thrust

    if ship_hull is None:
        oars.pulling_for = {}
        return
    aground = _aground(ship_hull)
    if mark.get("aground"):
        # she is off, and towed on, her people sounding still and pointing for the best water:
        # touching again on her way out the boat has hold of her still, and only once she has been
        # afloat `OFF_FOR_S` is a strike the end of the tow
        now = int(_root(world).clock.tick)
        since = mark.pop("off", now) if aground else mark.setdefault("off", now)
        if not aground and now - since > OFF_FOR_S:
            del mark["aground"], mark["off"]
            mark.pop("holds", None)
            if mark.pop("stern", None):  # the line led to her stem now, and her head brought round
                ship_hull.ship.dyn.target_heading = units.wrap_2pi(float(mark["bearing_rad"]))
        elif not aground and mark.get("sounding") and (now - since) % SOUND_EVERY_S == 0:
            pulls = max(0.0, oar_thrust(oars, 0.0)) / 1000.0
            way, pulling = ship_hull.ground.way_clear(pulls, bool(mark.get("stern")))
            mark["holds"] = not pulling
            mark["bearing_rad"] = way if way is not None else mark["bearing_rad"]
        oars.pulling_for = mark
    # aground with her kedge laid out she is not at anchor, and the boat helps it
    anchored = bool(getattr(ship_hull, "at_anchor", False)) and not aground
    if anchored or aground and not mark.get("aground"):
        why = "she is at anchor" if anchored else "she is aground"
        end_tow(world, ship_hull, why)
        return
    if aground or oars.stroke == LYING_STROKE and mark.get("waits"):
        waits = aground and bool(getattr(getattr(ship_hull, "ground", None), "hard_on", False))
        if waits != bool(mark.get("waits")):
            mark["waits"] = waits
            oars.pulling_for = mark
            oars.stroke = LYING_STROKE if waits else FULL_STROKE
            if not waits:
                mark["gave_way"] = int(_root(world).clock.tick)
    sounds = aground and mark.get("aground") and not mark.get("waits")
    if sounds and getattr(ship_hull, "ground", None) is not None:
        now = int(_root(world).clock.tick)
        idle = now - max(int(ship_hull.ground.drawn_tick), int(mark.get("gave_way", now)))
        if idle % 60 == 0 and (idle or mark.get("gave_way") == now):
            pulls = max(0.0, oar_thrust(oars, 0.0)) / 1000.0
            _point_her(world, hull, ship_hull, mark, pulls)
            if mark.get("gave_way") == now and not mark["holds"]:
                said = f"She begins to lift: {hull_name_of(hull)} gives way together."
                ship_hull.record(Severity.NOTABLE, "boat.gives_way", said, data={})
            oars.pulling_for = mark
    bearing = float(mark.get("bearing_rad", float(ship_hull.ship.dyn.heading)))
    if aground and mark.get("aground"):
        mark["stern"] = _from_her_stern(ship_hull, bearing)
    stern = bool(mark.get("stern"))
    u = max(0.0, float(ship_hull.ship.dyn.u) * (-1.0 if stern else 1.0))
    pull = max(0.0, oar_thrust(oars, u) - hp.resistance(hull.ship.hull, u))
    if mark.get("holds"):
        pull = 0.0
    tow = {"boat": str(hull.id), "force_n": pull, "bearing_rad": bearing}
    ship_hull.ship.extra["tow"] = tow | ({"stern": True} if stern else {})
    _tow_station(hull, ship_hull, bearing)
    whole = int(oars.hours)
    if whole >= 1 and whole > int(mark.get("said_h", 0) or 0):
        mark["said_h"] = whole
        oars.pulling_for = mark
        ship_hull.record(
            Severity.NOTABLE,
            "boat.tiring",
            f"The boat's people are tiring, {whole} hour{'s' if whole > 1 else ''} at the oars; "
            "her way is falling.",
            data={"hours": round(float(oars.hours), 2), "pull_n": round(pull)},
        )


def _fast_to(world: Any, hull: Any) -> Any:
    """The other ship a boat is made fast alongside of (`board_from_boat`) and that swims, or
    None."""
    mark = getattr(_oars(hull), "pulling_for", None) or {}
    hulls = getattr(_root(world), "hulls", None) or {}
    other = hulls.get(str(mark.get("hull") or "")) if mark.get("fast") else None
    return other if other is not None and not going_down(other) else None


def _out_of_her_alongside(world: Any, hull: Any, ship_hull: Any, other: Any, sea: str) -> None:
    """Alongside another ship in a sea the boat cannot live in, all in her go aboard that ship, her
    coxswain and oarsmen with the one she brought, and she is cast adrift: they lay on their oars
    beside her till they were swamped and drowned (the play reader, 1 January 2027, of the line
    that says "Another ship has her people aboard"). Her hands stay on their own ship's books,
    which they are never off while they are in a boat."""
    from freesail.world.crews import release_done
    from freesail.world.movement import put_aboard

    for p in _in_her(world, hull):
        put_aboard(world, p, other, "quarterdeck", by="the boat", said=True)
    hers = f"the {hull_name_of(other).removeprefix('the ')}"
    words = f"cast adrift alongside {hers}, in more sea than she can live in ({sea})"
    safe = f"Her coxswain and oarsmen are aboard {hers}"
    if ship_hull is not None:
        lose_boat(world, ship_hull, "cast adrift", words, safe=safe)
    else:
        # her ship is gone and her record is her own (`movement.record_of`): the loss is
        # written there, as `lose_boat` writes it in her ship's (package 151)
        from freesail.world.movement import record_of

        own = record_of(world, hull)
        if own is not None:
            own.lost = "cast adrift"
        _looked_from_her(world, hull, None)
    text = f"{_cap(hull_name_of(hull))} {words}. {safe}."
    for deck in (hull, other):
        deck.record(Severity.URGENT, "boat.lost", text, data={"how": "cast adrift", "lost": []})
    vessel = getattr(hull, "vessel", None)
    if vessel is not None:
        vessel.done = True
    release_done(_root(world))


def _sea_takes_her(world: Any, hull: Any, ship_hull: Any) -> bool:
    """A boat away as a hull, and the sea (carried faults 222 and 584): in one she cannot live in
    (`cannot_live`) she and her ship are told at once, what it is and what serves; `LIVES_MIN`
    minutes after, if it holds and she is out in it still, she is swamped (True). Told when it has
    gone down. A boat whose ship is gone is lost as any other. One that never was a ship's (played
    as the player's own) is left to him, as she always was."""
    if not hull.__dict__.get("boat_of"):
        return False
    length = round(float(getattr(hull.ship.hull.spec, "length_waterline_m", 5.0)) / 0.3048)
    sea, tick = cannot_live(world, length, hull.position), int(world.clock.tick)
    since, name = hull.__dict__.get("sea_since"), _cap(hull_name_of(hull))
    friend = _fast_to(world, hull) if sea else None
    if friend is not None:
        _out_of_her_alongside(world, hull, ship_hull, friend, sea)
        return True
    decks = [h for h in (hull, ship_hull) if h is not None]
    if not sea:
        if since is not None:
            hull.__dict__["sea_since"] = None
            for deck in decks:
                deck.record(Severity.NOTABLE, "boat.sea", f"{name} is out of the worst of it.")
        return False
    if since is None:
        hull.__dict__["sea_since"] = tick
        said = f"{name} is in more sea than she can live in ({sea}): "
        said += f"swamped in some {LIVES_MIN} minutes"
        # no word of going back to a ship that is going down, or has gone
        sinking = ship_hull is None or going_down(ship_hull)
        home = "Another ship has her people aboard ('come alongside the <her name>'). "
        if not sinking:
            off = _bearing_distance(hull, ship_hull)[1] or 0.0
            home = "'Come alongside' has her hoisted in. "
            if off > PULLS_HOME_M:
                home = (
                    f"The {hull_name_of(ship_hull).removeprefix('the ')} is {distance_words(off)} "
                    "off, farther than she pulls in the time: pull for her all the same ('come "
                    "alongside'), but she must run down to you. "
                )
        hull.record(
            Severity.URGENT,
            "boat.sea",
            f"{said}, if it holds. {home}A port's own water is out of it.",
            data={"sea": sea, "minutes": LIVES_MIN},
        )
        if ship_hull is not None:
            serves = " Run down to her, and have her alongside and hoisted in."
            ship_hull.record(
                Severity.URGENT,
                "boat.sea",
                f"{said}, if it holds.{'' if sinking else serves}",
                data={"sea": sea, "minutes": LIVES_MIN, "boat": str(hull.id)},
            )
        return False
    if tick - since < LIVES_MIN * 60:
        return False
    words = f"swamped in {sea}"
    if ship_hull is not None:
        lose_boat(world, ship_hull, "swamped", words)
    else:
        lose_her_alone(world, hull, "swamped", words)
    return True


def tick_boat(world: Any) -> None:
    """Every tick, with a boat's hull current (`World.tick`): the coxswain steers for the
    mark `pull for` set and keeps steering as it bears; within reach of her ship when she
    was told to come alongside she is hoisted in; at the quay she lies on her oars and
    says so; once a minute the sea is looked to (`_sea_takes_her`)."""
    hull = world.own
    oars = _oars(hull)
    if oars is None:
        return
    ship_hull = ship_of(world, hull)
    if world.clock.ship_time.second == 0 and _sea_takes_her(world, hull, ship_hull):
        return
    _tend_sheet(hull)
    mark = dict(oars.pulling_for or {})
    if oars.stroke > 0.0 and _touching(hull):
        _shove_off(world, hull, mark)
    if not mark:
        return
    if mark.get("fast"):
        # made fast alongside another ship: she goes where the ship goes until an oar is
        # pulled or the lug set, which casts her off
        other = _hull_on_the_sea(world, mark.get("hull"))
        if other is None or oars.stroke > 0.0 or _lug_set(hull):
            oars.pulling_for = {}
        else:
            _fast_alongside(hull, other)
        return
    if mark.get("tow"):
        _tow_tick(world, hull, ship_hull, oars, mark)
        return
    if mark.get("landed"):
        # at the quay, or her stem on the beach, a hand holding her: she lies there until an
        # oar is pulled or the lug set, which takes her off (carried fault 585: left to lie on
        # her oars she drove on to the ground with the wind within two minutes, at the quay as
        # on the beach, and was a ship aground who never came off)
        if oars.stroke > 0.0 or _lug_set(hull):
            oars.pulling_for = {}
        else:
            _held_at(hull, mark)
        return
    if mark.get("alongside") and not mark.get("board") and gone_down(ship_hull):
        oars.pulling_for = {}
        oars.stroke = 0.0
        said = f"The {hull_name_of(ship_hull)} has gone down; lying on the oars where she was."
        hull.record(Severity.NOTABLE, "boat.mark", said)
        return
    target, name = _mark_position(world, hull, mark)
    if target is None:
        oars.pulling_for = {}
        hull.record(
            Severity.ROUTINE, "boat.mark", f"The mark ({name}) is lost sight of; lying on the oars."
        )
        oars.stroke = 0.0
        return
    landing = her_mark = target
    if mark.get("home_from"):
        target, mark = _home_by_the_way(world, hull, oars, mark, target)
    if mark.get("quay"):
        # the landing's own way (the chart session's `landing.by`): the turning she pulls for now
        target, mark = _next_of_the_way(world, hull, oars, mark, landing)
    bearing, distance = _bearing_to(hull, target)
    if (
        mark.get("alongside")
        and target is her_mark  # (the ship herself, and no turning of the way home)
        and distance <= ALONGSIDE_M
        and (ship_hull is not None or mark.get("board"))
    ):
        other = _hull_on_the_sea(world, mark.get("hull"))
        if mark.get("board") and other is not None and other is not ship_hull:
            board_from_boat(world, hull, other)  # another ship: aboard her as visitors
        else:
            hoist_in(world, hull)
        return
    if mark.get("quay") and target is landing and distance <= QUAY_M:
        oars.pulling_for = _landed(hull, mark, beach=False)
        oars.stroke = 0.0
        hull.record(
            Severity.NOTABLE,
            "boat.at_quay",
            f"Alongside the quay at {name}; the oars tossed and laid in.",
            data={"port": mark.get("quay")},
        )
        return
    if mark.get("quay") and _shoals_ahead(world, hull, bearing):
        # (short of a turning as short of the landing: what is said is of the landing itself)
        _at_the_shore(world, hull, oars, mark, landing, name, _bearing_to(hull, landing)[1])
        return
    if (
        not mark.get("quay")
        and oars.stroke > 0.0
        and distance > DANGER_CLEAR_OF_MARK_M
        and _danger_ahead(world, hull, bearing)
    ):
        _holds_off_the_danger(hull, oars, name)
        return
    _steer(hull, bearing)


# A turning of the landing's way is rounded within this of it (a judgement: three lengths of a
# launch), and on a leg the coxswain steers for the leg's own line this far ahead of where she is
# abreast of it (a judgement: the chart session keeps its way sixty metres off foul ground where
# there is the room, and a boat that steered straight for the turning from where she lay off her
# ship's quarter crossed ground the leg goes clear of).
TURNING_M = 15.0
AHEAD_ON_THE_LEG_M = 30.0


def _next_of_the_way(
    world: Any, hull: Any, oars: Any, mark: dict[str, Any], landing: Any
) -> tuple[Any, dict[str, Any]]:
    """THE LANDING'S OWN WAY (the chart session's `landing:` of each port's file, 207827bfd;
    carried fault 585): from the anchorage, each turning of `by` in its order, then the landing,
    each leg straight. Pulling for the quay she pulled straight for the landing's place from
    where she lay, across whatever the way goes round. Now the coxswain keeps the way: on each
    leg he steers for its line a little ahead of her, and for the landing itself at the last.
    She joins the way at the leg nearest her when the order is given (at the anchorage, its
    first; part of the way along, the leg she is on), kept in her mark as `leg`. Returns what
    he steers for now (the landing's own place, the same object, once it is that)."""
    port = _port_of(world, mark.get("quay"))
    found = getattr(port, "landing", None)
    start = getattr(getattr(port, "anchorage", None), "position", None)
    if found is None or start is None:
        return landing, mark
    return _kept_to([start, *(getattr(found, "by", None) or ()), landing], hull, oars, mark)


def _home_by_the_way(
    world: Any, hull: Any, oars: Any, mark: dict[str, Any], ship_at: Any
) -> tuple[Any, dict[str, Any]]:
    """THE SAME WAY HOME: from the landing, the turnings in their order reversed, then her ship
    where she lies (`come alongside` from a landing laid her course straight for the ship,
    across the mole or the point the way had brought her round)."""
    port = _port_of(world, mark.get("home_from"))
    found = getattr(port, "landing", None)
    if found is None:
        return ship_at, mark
    back = [found.position, *reversed(tuple(getattr(found, "by", None) or ()))]
    anchorage = getattr(getattr(port, "anchorage", None), "position", None)
    if anchorage is not None:
        # by the anchorage itself, and from there to where she swings: the line from the last
        # turning straight to the ship left the way by as much as she lies off it (at Cadiz,
        # over the ooze the way goes clear of, touching sixteen times)
        back.append(anchorage)
    back.append(ship_at)
    return _kept_to(back, hull, oars, mark)


# Her ship lies at the port's anchorage, for the way home, within this of it (a judgement: a
# ship swings a cable and more about her anchor).
AT_HER_ANCHORAGE_M = 3.0 * units.CABLE


def _lies_at_her_anchorage(ship_hull: Any, port: Any) -> bool:
    from freesail.world.geo import bearing_and_distance

    at = getattr(getattr(port, "anchorage", None), "position", None)
    here = getattr(ship_hull, "position", None)
    if at is None or here is None or getattr(port, "landing", None) is None:
        return False
    return bearing_and_distance(here, at)[1] <= AT_HER_ANCHORAGE_M


def _head_turned_for_the_way(hull: Any, port: Any) -> None:
    """Shoving off from the landing her people turn her head for the way she came by, as a boat
    is turned at a quay: left to turn under oars from where she lay, bows in, she swung thirty
    metres off the way and touched the sand beside the landing (five times at Angra)."""
    from freesail.world.geo import bearing_and_distance

    found = port.landing
    first = next(iter(reversed(tuple(found.by or ()))), port.anchorage.position)
    dyn = getattr(hull.ship, "dyn", None)
    if dyn is None or bearing_and_distance(found.position, first)[1] <= 1.0:
        return
    dyn.heading = math.radians(bearing_and_distance(hull.position, first)[0]) % (2.0 * math.pi)
    dyn.r = 0.0


def _port_of(world: Any, pid: Any) -> Any:
    ports = getattr(world, "ports", None)
    return ports.ports.get(str(pid)) if ports is not None and pid else None


def _kept_to(
    way: list[Any], hull: Any, oars: Any, mark: dict[str, Any]
) -> tuple[Any, dict[str, Any]]:
    """What the coxswain steers for now to keep a way of straight legs, and her mark with the leg
    she is on: the leg's own line `AHEAD_ON_THE_LEG_M` ahead of where she is abreast of it, and
    the way's end itself (the same object) once that is nearer than that."""
    from freesail.world.geo import bearing_and_distance, destination

    legs = len(way) - 1
    leg = mark.get("leg")
    if leg is None or not 0 <= int(leg) < legs:
        leg = _joins_the_way(hull.position, way)
    leg = int(leg)
    while True:
        a, b = way[leg], way[leg + 1]
        along_deg, length = bearing_and_distance(a, b)
        to_deg, off = bearing_and_distance(a, hull.position)
        # how far along the leg she is abreast of
        made = off * math.cos(math.radians(to_deg - along_deg))
        round_it = bearing_and_distance(hull.position, b)[1] <= TURNING_M or made >= length
        if leg >= legs - 1 or not round_it:
            break
        leg += 1  # the turning rounded, or passed abreast: the next leg
    if leg != mark.get("leg"):
        mark = mark | {"leg": leg}
        oars.pulling_for = mark
    ahead = made + AHEAD_ON_THE_LEG_M
    if ahead >= length or length <= 1.0:
        return b, mark
    return destination(a, along_deg, max(0.0, ahead)), mark


def _joins_the_way(here: Any, points: list[Any]) -> int:
    """The leg of a way (`points` in their order) nearest a position, by its number from 0: the
    leg from `points[i]` to `points[i + 1]`."""
    lat0 = math.radians(float(here.lat_deg))

    def flat(p: Any) -> tuple[float, float]:
        x = math.radians(float(p.lon_deg) - float(here.lon_deg)) * math.cos(lat0)
        return x * 6371000.0, math.radians(float(p.lat_deg) - float(here.lat_deg)) * 6371000.0

    best, nearest = 0, math.inf
    for i in range(len(points) - 1):
        (ax, ay), (bx, by) = flat(points[i]), flat(points[i + 1])
        dx, dy = bx - ax, by - ay
        along = (
            0.0 if dx == dy == 0.0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / (dx**2 + dy**2)))
        )
        off = math.hypot(ax + along * dx, ay + along * dy)
        if off < nearest:
            best, nearest = i, off
    return best


# A boat pulling for the quay lands on the beach before the town when she is within this of the
# port's mark with nothing but the shore between (carried fault 585: 116 of the 127 shore marks
# stand on dry land, and a boat took the ground short of them at 90 ports; within a mile the
# ground was taken at 62 of the 65 where the line only shoals up to the mark). A judgement.
BEACH_NM = 1.0
# She stops with this much water under her keel and this far ahead of her stem: afloat, her
# oars tossed, and not on the ground as a ship is. Judgements.
BEACH_UNDER_KEEL_M = 0.3
BEACH_AHEAD_M = 15.0
# Water "beyond" the shore she has met: this deep at the datum, farther along the line to the
# mark than a cable: then there is land between her and the landing, and this is no beach of it.
WATER_BEYOND_M = 2.0
WATER_BEYOND_PAST_M = 185.0


# A coxswain pulling for a mark holds water short of a charted danger on his course,
# unless he is within this of the mark (a ship lying by a rock is come alongside as she lies).
DANGER_CLEAR_OF_MARK_M = 2.0 * units.CABLE


def _danger_ahead(world: Any, hull: Any, bearing_rad: float) -> bool:
    """Whether a boat pulling for a mark has a CHARTED DANGER (a rock, a ledge) a little ahead on
    her course that she is not on already (carried fault 608: at Maddalena the coxswain, steering
    straight for the ship, ran her on the rocks in the centre of Agincourt Sound, stove and
    lost, with the lookout's warning in her log two cables before)."""
    from freesail.world.geo import destination

    chart, here = getattr(world, "chart", None), getattr(hull, "position", None)
    spec = getattr(getattr(hull.ship, "hull", None), "spec", None)
    if chart is None or here is None or spec is None:
        return False
    length = float(getattr(spec, "length_waterline_m", 8.0))
    draught = float(getattr(spec, "draught_m", 0.5)) + BEACH_UNDER_KEEL_M
    tide = float(getattr(world, "tide_height_m", 0.0) or 0.0)

    def touches(pos: Any) -> bool:
        # the charted dangers by name, and not every shoal: sand and mud she touches without
        # harm and is shoved off (`_shove_off`), and a coxswain who held water at every
        # shoaling never brought her off three of the beaches
        dangers = chart.dangers_about(pos, length)
        return bool(dangers) and (
            chart.danger_under(pos, bearing_rad, length, draught, tide, dangers=dangers) is not None
        )

    ahead = destination(here, math.degrees(bearing_rad), length / 2.0 + BEACH_AHEAD_M)
    return touches(ahead) and not touches(here)


def _holds_off_the_danger(hull: Any, oars: Any, name: str) -> None:
    """The coxswain will not pull her on to it: the men hold water, her mark is given up, and
    it is said once, with what serves."""
    oars.pulling_for = {}
    oars.stroke = 0.0
    _way_off(hull)
    hull.record(
        Severity.NOTABLE,
        "boat.mark",
        f"Rocks close ahead on the way to {name}: the men hold water, and the coxswain will "
        "not pull her on to them. 'steer' a course to clear them and 'give way'; then 'pull "
        "for' the mark again.",
        data={"danger_ahead": True},
    )


def _shoals_ahead(world: Any, hull: Any, bearing_rad: float) -> bool:
    """Whether the water a little ahead of a boat, on her bearing for the mark, would not float
    her: the chart's own touch (`Chart.aground`) asked at her draught and a little more."""
    from freesail.world.geo import destination

    chart, here = getattr(world, "chart", None), getattr(hull, "position", None)
    spec = getattr(getattr(hull.ship, "hull", None), "spec", None)
    if chart is None or here is None or spec is None:
        return False
    length = float(getattr(spec, "length_waterline_m", 8.0))
    ahead = destination(here, math.degrees(bearing_rad), length / 2.0 + BEACH_AHEAD_M)
    touched = chart.aground(
        ahead,
        bearing_rad,
        length,
        float(getattr(spec, "draught_m", 0.5)) + BEACH_UNDER_KEEL_M,
        0.0,
        tide_m=float(getattr(world, "tide_height_m", 0.0) or 0.0),
    )
    return touched is not None


def _water_beyond(world: Any, here: Any, mark: Any) -> bool:
    """Whether, on the straight line from a boat at the shore to the port's mark, there is water
    again beyond the shore she has met (the town across a point, a spit or a mole)."""
    from freesail.world.geo import bearing_and_distance, destination

    chart = world.chart
    bearing, distance = bearing_and_distance(here, mark)
    step = 20.0
    along = WATER_BEYOND_PAST_M
    while along < distance:
        depth = chart.depth_at(destination(here, bearing, along))
        if depth is not None and depth >= WATER_BEYOND_M:
            return True
        along += step
    return False


def _at_the_shore(
    world: Any, hull: Any, oars: Any, mark: dict[str, Any], target: Any, name: str, distance: float
) -> None:
    """The boat pulling for the quay has met the shore short of the mark (carried fault 585). With
    nothing but the shore between her and the mark, within `BEACH_NM` of it, she HAS LANDED: on
    the beach before the town, her oars tossed, as at the quay. With water again beyond (land
    between her and the landing) or farther off, she is told the landing lies beyond and where,
    and lies on her oars afloat. Either way she has not taken the ground as a ship does."""
    from freesail.world.geo import bearing_and_distance

    oars.pulling_for = {}
    oars.stroke = 0.0
    # the men hold water: her way is off her before the shore is (at Cadiz she carried two
    # knots on to the ooze after the word was given)
    _way_off(hull)
    off = distance_words(distance)
    if distance <= BEACH_NM * units.NAUTICAL_MILE and not _water_beyond(
        world, hull.position, target
    ):
        oars.pulling_for = _landed(hull, mark, beach=True)
        hull.record(
            Severity.NOTABLE,
            "boat.at_quay",
            f"On the beach at {name}, {off} from the town; the oars tossed and laid in.",
            data={"port": mark.get("quay"), "beach": True, "from_the_mark_m": round(distance)},
        )
        return
    bearing = units.format_heading(math.radians(bearing_and_distance(hull.position, target)[0]))
    hull.record(
        Severity.NOTABLE,
        "boat.mark",
        f"The shore here is not the town's: the landing at {name} lies beyond, bearing "
        f"{bearing}, {off} off. Lying on the oars; 'pull for' a point takes her round.",
        data={"port": mark.get("quay"), "beyond": True, "from_the_mark_m": round(distance)},
    )


# Her people over the side walk a boat that has touched into water that floats her, no farther
# than this (a judgement: a boat's crew move her a ship's length or two over sand, not a flat
# the ebb has left dry for a cable).
SHOVE_OFF_M = 60.0


def _touching(hull: Any) -> bool:
    """Whether a boat lies touching soft ground (`Ground._strike`'s boat's touch), not a rock."""
    touch = (getattr(hull.ship, "extra", None) or {}).get("aground")
    return bool(touch) and not touch.get("rock")


def _shove_off(world: Any, hull: Any, mark: dict[str, Any]) -> None:
    """A boat that touches is given a stroke: her people shove her off into the nearest water
    that floats her, toward her mark first, within `SHOVE_OFF_M` (carried fault 585: she was
    held as a ship aground is, and a boat that touched coming off a beach never came off).
    Where there is none so near, the tide has left her, and it is said once."""
    from freesail.world.geo import destination
    from freesail.world.ground import AFLOAT_MARGIN_M

    chart, here, spec = world.chart, hull.position, hull.ship.hull.spec
    length = float(getattr(spec, "length_waterline_m", 8.0))
    draught = float(getattr(spec, "draught_m", 0.5)) + AFLOAT_MARGIN_M
    tide = float(getattr(world, "tide_height_m", 0.0) or 0.0)
    heading = float(hull.ship.dyn.heading)
    first = heading + math.pi  # astern, the way she came
    if mark and not mark.get("landed"):
        target = _mark_position(world, hull, mark)[0]
        if target is not None:
            first = _bearing_to(hull, target)[0]
    step = length / 2.0
    for k in range(1, int(SHOVE_OFF_M / step) + 1):
        for turn in (0.0, 0.25, -0.25, 0.5, -0.5, 0.75, -0.75, 1.0):
            there = destination(here, math.degrees(first + turn * math.pi), k * step)
            if chart.aground(there, heading, length, draught, 0.0, tide_m=tide) is None:
                dyn = hull.ship.dyn
                hull.__dict__["_position"] = there
                hull.__dict__["_geo_last"] = (float(dyn.x), float(dyn.y))
                hull.ground._afloat()
                return
    touch = hull.ship.extra["aground"]
    if not touch.get("left_said"):
        touch["left_said"] = True
        hull.record(
            Severity.NOTABLE,
            "boat.left_by_the_tide",
            "The tide has left her: no water to float her within a stone's throw. She waits "
            "for the flood.",
        )


def _way_off(hull: Any) -> None:
    """A boat's way taken off her: the men hold water."""
    dyn = getattr(hull.ship, "dyn", None)
    if dyn is not None:
        dyn.u = dyn.v = dyn.r = 0.0
        dyn.speed = 0.0


def _landed(hull: Any, mark: dict[str, Any], beach: bool) -> dict[str, Any]:
    """The coxswain's mark of a boat come to the quay or the beach: the port, and where she lies."""
    pos = hull.position
    return {
        "landed": str(mark.get("quay") or ""),
        "beach": beach,
        "at_lat_deg": float(pos.lat_deg),
        "at_lon_deg": float(pos.lon_deg),
    }


def _held_at(hull: Any, mark: dict[str, Any]) -> None:
    """A landed boat held where she came in, as one made fast alongside is held to her ship."""
    from freesail.world.geo import Position

    dyn = hull.ship.dyn
    _way_off(hull)
    hull.__dict__["_position"] = Position(float(mark["at_lat_deg"]), float(mark["at_lon_deg"]))
    hull.__dict__["_geo_last"] = (float(dyn.x), float(dyn.y))


def _tend_sheet(hull: Any) -> None:
    """The lug's sheet in the bowman's hand, tended to the apparent wind every tick as the
    ship's `trim sails` trims a fore-and-aft sail (`world.ships._trim_for`, the engine's
    own trimmer): a boat's sheet is never belayed (the period's practice, a lugger's
    sheet held in hand against a capsize), so she never sails with the sheet where
    `set the lug` left it, which on a run left her lug flat amidships and aback."""
    from freesail.ship.parts import SailState

    ship = hull.ship
    if not any(
        getattr(s, "cls", "") == "lug" and s.state == SailState.SET for s in ship.sails.values()
    ):
        return
    awa = float(getattr(ship.dyn, "apparent_wind_angle", 0.0) or 0.0)
    if awa == 0.0:
        return
    from freesail.world.ships import _trim_for

    _trim_for(ship, awa)


def _steer(hull: Any, bearing_rad: float) -> None:
    """The coxswain's hand on the yoke lines: the engine's helmsman's law (`hp.steer`,
    the helm in proportion to how far she is off), the heading the mark's bearing. With
    her sheet tended it brings her round at a boat's speeds; sailed with the sheet left
    where `set the lug` put it she lay aback on a run and no helm would move her, which
    `_tend_sheet` is for."""
    from freesail.ship.parts import HelmMode

    dyn = hull.ship.dyn
    dyn.target_heading = units.wrap_2pi(bearing_rad)
    if hasattr(dyn, "helm_mode"):
        dyn.helm_mode = HelmMode.HEADING


def _mark_position(world: Any, hull: Any, mark: dict[str, Any]) -> tuple[Any, str]:
    """(the position of the coxswain's mark, its name): her ship, another hull, a port's
    quay, a far vessel by her id, or a position pricked."""
    from freesail.world.geo import Position

    hid = mark.get("hull")
    if hid:
        other = _hull_on_the_sea(world, hid)
        # the mark as her people named her (nudge 290), never her id
        said = str(mark.get("name") or "")
        if other is not None and getattr(other, "position", None) is not None:
            return other.position, said or _called_hull(world, hull, other)
        return None, said or "the ship"
    port_id = mark.get("quay")
    if port_id:
        port = world.ports.ports.get(str(port_id)) if getattr(world, "ports", None) else None
        if port is not None:
            # the landing where the port's file gives one (the water's edge a boat lands at),
            # else its shore mark, which at most ports is the town (carried fault 585)
            place = getattr(port, "landing", None) or port.shore
            return place.position, port.name
        return None, str(port_id)
    vid = mark.get("vessel")
    if vid:
        v = world.vessels.get(str(vid)) if hasattr(world.vessels, "get") else None
        said = str(mark.get("name") or "")
        if v is not None and not v.done:
            return v.position, said or called(world, hull, v)
        return None, said or "the sail"
    if "lat_deg" in mark:
        pos = Position(float(mark["lat_deg"]), float(mark["lon_deg"]))
        return pos, mark.get("name") or "the position"
    return None, "nothing"


def _bearing_to(hull: Any, target: Any) -> tuple[float, float]:
    from freesail.world.geo import bearing_and_distance

    bearing_deg, distance = bearing_and_distance(hull.position, target)
    return units.deg_to_rad(bearing_deg), float(distance)


def _bearing_distance(a: Any, b: Any) -> tuple[float | None, float | None]:
    pa, pb = getattr(a, "position", None), getattr(b, "position", None)
    if pa is None or pb is None:
        return None, None
    bearing, distance = _bearing_to(a, pb)
    return bearing, distance


# ---------------------------------------------------------------------------
# alongside and hoisted in
# ---------------------------------------------------------------------------


def gone_down(ship_hull: Any) -> bool:
    """Whether a ship is no more on the sea: foundered, and not bilged where she lies. No boat comes
    alongside her, and nobody is put aboard her (carried fault 641)."""
    extra = getattr(getattr(ship_hull, "ship", None), "extra", None) or {}
    return bool(extra.get("foundered")) and not extra.get("aground")


def come_alongside(world: Any, hull: Any, words: str = "") -> str:
    """`come alongside` from the boat: she pulls for her ship (the coxswain's mark her,
    the oars out and giving way) and, within a boat's length, is hoisted in; alongside
    already, hoisted in at once. `come alongside the Medusa` (package 65, step 4; decision
    62): she pulls for that ship and, alongside her, whoever is in her but her crew goes
    aboard her as a visitor, the boat lying on her oars alongside for his coming back."""
    ship_hull = ship_of(world, hull)
    other = _other_ship(world, hull, ship_hull, words)
    if ship_hull is None and other is None:
        # a boat whose ship is gone (carried fault 584) comes alongside a ship that is named
        from freesail.world.movement import late_ship

        late_id, late = late_ship(world, hull)
        first = getattr(_root(world), "first_hull", None)
        if late and first is not None and str(first.id) == late_id and gone_down(first):
            # the game's first ship, gone down and given up (package 151's 583): the ships
            # session's refusal stands for her, as it does while she is not yet given up (641)
            raise OrderError(
                f"The {late} has gone down: there is no ship to come alongside of. "
                "'Come alongside' with another ship's name, or pull for the land."
            )
        if late:
            raise OrderError(
                f"The {late} is gone: there is no ship of hers to come alongside. Say 'come "
                "alongside the <ship>' for a ship in sight, or 'pull for the quay'."
            )
        raise OrderError("She is no ship's boat: there is nothing to come alongside of.")
    if other is None and gone_down(ship_hull):
        raise OrderError(
            f"The {hull_name_of(ship_hull)} has gone down: there is no ship to come alongside of. "
            "'Come alongside' with another ship's name, or pull for the land."
        )
    target = other if other is not None else ship_hull
    _bearing, distance = _bearing_distance(hull, target)
    if distance is not None and distance <= ALONGSIDE_M:
        if other is not None:
            return board_from_boat(world, hull, other)
        return hoist_in(world, hull)
    oars = _oars(hull)
    if oars is None:
        raise OrderError("She has no oars to pull with.")
    mark: dict[str, Any] = {"hull": str(target.id), "alongside": True}
    landed_at = (oars.pulling_for or {}).get("landed")
    home_port = _port_of(world, landed_at) if other is None else None
    if home_port is not None and _lies_at_her_anchorage(ship_hull, home_port):
        # from a landing, home to her own ship by the landing's way reversed
        mark["home_from"] = str(landed_at)
        _head_turned_for_the_way(hull, home_port)
    # her people's words for her (nudge 290): another ship by a name they have had, else as
    # their lookout makes her out
    said = _called_hull(world, hull, target, words) if other is not None else hull_name_of(target)
    mark["name"] = f"the {said.removeprefix('the ')}"
    if other is not None:
        mark["board"] = True
    oars.pulling_for = mark
    then = (
        f"alongside, {_boarders_words(world, hull)} aboard her"
        if other is not None
        else f"alongside, she is {_back_aboard(_spec_of(ship_hull, hull))}"
    )
    if _lug_set(hull):
        # under the lug: the coxswain steers for her, the lug taken in as she is hoisted
        _steer(hull, _bearing_distance(hull, target)[0] or 0.0)
        return (
            f"Making for {mark['name']} under the lug, "
            f"{distance_words(distance or 0.0)} off; {then}."
        )
    oars.out = True
    oars.manned = oars.number
    oars.stroke = 1.0
    return f"Pulling for {mark['name']}, {distance_words(distance or 0.0)} off; {then}."


def other_ship_words(words: str) -> str:
    """The words of `come alongside` that name another ship; "" for the boat's own ship."""
    key = " ".join(str(words or "").split()).strip('"')
    return "" if key.lower() in ("the ship", "ship", "her", "us", "our ship") else key


def vessel_said(world: Any, words: str) -> Any:
    """The vessel `come alongside` names: a sail in sight known by the name, else by
    `orders.vessel_named`."""
    from freesail.world.lookout import sail_known_as
    from freesail.world.orders import vessel_named

    v = sail_known_as(world, words)
    return v if v is not None else vessel_named(_root(world), words)


def _other_ship(world: Any, hull: Any, ship_hull: Any, words: str) -> Any:
    """The other ship `come alongside <her name>` names: her hull, None for the boat's own
    ship or no words; refused in words for a ship not on the sea."""
    key = other_ship_words(words)
    if not key:
        return None
    from freesail.world.lookout import sail_known_as
    from freesail.world.orders import WorldOrderError, hull_named, vessel_named

    root = _root(world)
    known = sail_known_as(world, key)
    try:
        other = hull_named(root, str(known.id) if known is not None else key)
    except WorldOrderError as e:
        look = getattr(hull, "lookout", None)
        if str(e).startswith("No ship named") and hasattr(look, "sail_refusal"):
            # her people's lookout's words for a name nothing in sight answers to, the
            # strangers listed as he makes them out (the lead's nudge 290: the owner's world
            # order's refusal named every ship on the sea)
            heading = float(getattr(hull.ship, "heading", 0.0) or 0.0)
            raise OrderError(look.sail_refusal(key, heading, hull)) from None
        # a ship found and no going aboard her (no captain of her own to keep a hull): said
        # as her people name her, never in the owner's words that name her (my reader's
        # finding 4: "Nancy has no captain of her own ..."); and it is the ship the order found,
        # who may have given another's name, or one nobody on the sea has
        found = known if known is not None else vessel_named(root, key)
        if found is not None:
            raise OrderError(
                f"The {called(world, hull, found)} has no captain of her own to receive a "
                "visitor; there is no going aboard her."
            ) from None
        raise OrderError(str(e).rstrip(".") + ".") from None
    if other is root:
        other = root.players
    if other is ship_hull or str(getattr(other, "id", "")) == str(getattr(ship_hull, "id", None)):
        return None
    if is_boat(other):
        raise OrderError(f"{_cap(hull_name_of(other))} is a boat; there is no going aboard her.")
    return other


def _boarders(world: Any, boat: Any) -> list[Any]:
    """Whoever is in the boat but her own crew (the one who took her, a passenger)."""
    registry = getattr(_root(world), "registry", None)
    people = list(registry.aboard(str(boat.id))) if registry is not None else []
    return [p for p in people if str(getattr(p, "home", "") or "") != str(boat.id)]


def _boarders_words(world: Any, boat: Any) -> str:
    names = [p.name for p in _boarders(world, boat)]
    if not names:
        return "nobody goes"
    return f"{_and(names)} {'goes' if len(names) == 1 else 'go'}"


def _and(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def board_from_boat(world: Any, boat: Any, other: Any) -> str:
    """The boat alongside another ship (package 65, step 4; decision 62): whoever is in her
    but her crew goes aboard her as a visitor (`put_aboard`: his station his voice there,
    the drivers following the player's person), and the boat lies on her oars alongside,
    manned, for `go to the boat` from her deck and `come alongside` home."""
    from freesail.world.movement import put_aboard

    oars = _oars(boat)
    name, hers = hull_name_of(boat), hull_name_of(other)
    if oars is not None:
        # made fast alongside her: the painter holds her where the ship goes (the tick keeps
        # her station) until an oar is pulled or the lug set
        made = hers if hers.startswith("the ") else f"the {hers}"
        oars.pulling_for, oars.stroke = {"hull": str(other.id), "fast": True, "name": made}, 0.0
    _fast_alongside(boat, other)
    boarders = _boarders(world, boat)
    if not boarders:
        text = f"{_cap(name)} alongside the {hers}, lying on her oars; nobody in her to go aboard."
        boat.record(Severity.NOTABLE, "boat.alongside", text, data={"ship": str(other.id)})
        return text
    for p in boarders:
        put_aboard(world, p, other, "quarterdeck", by="the boat", said=True)
    names = _and([p.name for p in boarders])
    text = (
        f"{_cap(name)} alongside the {hers}; {names} went aboard her, the boat lying on her "
        "oars alongside."
    )
    boat.record(
        Severity.NOTABLE,
        "boat.alongside",
        text,
        data={"ship": str(other.id), "people": [p.name for p in boarders]},
    )
    return text


def hoist_in(world: Any, hull: Any) -> str:
    """The boat hoisted in: her people aboard the ship by `put_aboard` (the one who
    commanded her back at his station, his harness or his seat home), the drivers back
    to the ship where they followed him into her, her log's notable lines folded into the
    ship's log under her name (`boat.log`), her vessel gone from the sea and her hull
    released, the ship's `BoatState` at the booms again."""
    from freesail.world.crews import release_done
    from freesail.world.movement import put_aboard
    from freesail.world.ports import BoatState

    ship_hull = ship_of(world, hull)
    if ship_hull is None:
        raise OrderError("She is no ship's boat.")
    dealings = ship_hull.dealings
    name = hull_name_of(hull)
    boat_id = str(hull.__dict__.get("boat_id") or dealings.boat.boat_id)
    spec = next(
        (b for b in (getattr(ship_hull.ship.spec, "boats", None) or []) if b.id == boat_id), None
    )
    # the lug taken in and the oars laid in as she comes alongside
    from freesail.ship.parts import SailState

    for sail in hull.ship.sails.values():
        if sail.state == SailState.SET:
            sail.state = SailState.FURLED
    oars = _oars(hull)
    if oars is not None:
        oars.out, oars.manned, oars.stroke, oars.pulling_for = False, 0, 0.0, {}
    registry = getattr(world, "registry", None)
    people = list(registry.aboard(str(hull.id))) if registry is not None else []
    home_ids = {str(getattr(p, "home", "") or "") for p in people}
    commander = next((p for p in people if str(getattr(p, "home", "")) != str(hull.id)), None)
    # the drivers back to the ship before anyone moves, so that the lines land where they did
    was_followed = getattr(_root(world), "followed", None) == hull.id
    if was_followed:
        _root(world).follow_him(str(ship_hull.id), body=False)
    for p in people:
        if str(getattr(p, "home", "") or "") == str(hull.id):
            continue  # her own crew go back into the ship's muster with her
        put_aboard(world, p, ship_hull, "deck", by="the boat hoisted in", said=False)
    # her log folded into the ship's: the notable lines and her orders, under her name
    folded = 0
    for e in list(hull.log):
        # her orders, her own lines and every notable line; not the helm's and the wind's
        # routine chatter, which is the voyage's noise and not its record
        if e.kind == "boat.manned" or (
            e.severity == Severity.ROUTINE
            and not e.kind.startswith(("order.accepted", "boat.", "person."))
        ):
            continue
        ship_hull.record(
            Severity.ROUTINE,
            "boat.log",
            f"{_cap(name)}, {e.ship_time.strftime('%H:%M')}: {e.text}",
            data={"boat": boat_id, "kind": e.kind, "tick": e.tick},
        )
        folded += 1
    who = f", {commander.name} aboard again" if commander is not None else ""
    ship_hull.record(
        Severity.NOTABLE,
        "boat.hoisted_in",
        f"{_cap(name)} alongside and {_back_aboard(spec)}{who}; her people aboard, {folded} lines "
        "of her log entered.",
        data={"boat": boat_id, "folded": folded, "homes": sorted(home_ids)},
    )
    if was_followed:
        ship_hull.record(
            Severity.ROUTINE,
            "hull.followed",
            f"The drivers follow {commander.name if commander else 'the player'} back aboard the "
            f"{hull_name_of(ship_hull)}: her readings are his again.",
            data={"ship": str(ship_hull.id)},
        )
    vessel = getattr(hull, "vessel", None)
    if vessel is not None:
        vessel.done = True
    # of the World's sea whichever hull gave the order: a consort's own view of it has not her own
    # boat, which was cleared at the next minute's look, and with it, by the id they share, the
    # boat sent out again meanwhile and her people (the owner, 28 December 2026: a consort's
    # launch towing her that no order could recall)
    release_done(_root(world))
    dealings.boat = BoatState(boat_name=spec.name if spec is not None else dealings.boat.boat_name)
    return f"{_cap(name)} {_back_aboard(spec)}; her people aboard."


# The hulls of boats towed astern, by the boat's file, read once a file for the tow's drag
# (package 90, A4); held here and never pickled
_TOWED_HULLS: dict[str, Any] = {}

# A boat towed faster than her own hull speed (`Hull.hull_speed`, her file's): the ids of those
# so towed now, in `ship.extra` under this key, said once as each passes it and again only after
# she has fallen under `TOWED_TOO_FAST_REARM` of it (the lead's nudge 60, item 8: an hour at up
# to 11.75 kn, the yawl's hull speed 5.4, and no word). Her drag past it is
# `physics.integrate`'s, the hull's wave term carried on beyond the speed it stands for
# (`TOW_WAKE_FACTOR`'s note): the figure has no ground there, and the words say what a boat so
# towed does, she having no other way in the game to show it. JUDGEMENT on the words and the
# re-arming (memory, unverified: a boat towed fast sheers about on her painter and ships water
# over her bow or quarter, and ships hoisted theirs in before making sail at sea). The words say
# she sheers about and not that she ships water: no towed boat here takes water or swamps for it,
# and a line that said so told of a danger that never came (fault 81's words, the trunk's note at
# b37b133a; before, "... sheering about astern on her painter and shipping water; ...").
# (a key of `ship.extra` as `boat_in_tow` is, not a kind: a dotted name reads as a log's kind to
# the reach's guard, `tests/test_knowledge.py`)
TOWED_TOO_FAST = "boat_towed_too_fast"
TOWED_TOO_FAST_REARM = 0.9
TOWED_TOO_FAST_WORDS = (
    "{boat} towing too fast for her, sheering about astern on her painter; shorten sail to ease "
    "her."
)


def towed_boats(ship: Any) -> list[Any]:
    """The boats her file tows astern on their painters (a boat's `towed`), in her file's order;
    [] for a ship whose file tows none."""
    boats = getattr(getattr(ship, "spec", None), "boats", None) or []
    return [b for b in boats if getattr(b, "towed", False)]


def errands_boat(ship: Any) -> Any:
    """THE BOAT OF HER HEAVY WORK, and the one her `BoatState` stands for where it names none:
    the largest she carries (the launch or the long-boat), or None for a ship with no boat
    (`Dealings.boat_spec`). The tow, the kedge, a boat veered astern to be towed, cargo and
    water, hands moved by the load (the lead's ruling of 1 January 2027, carried fault 631, on
    the ships session's answer: Falconer 1780, LONG-BOAT, "the largest and strongest boat
    belonging to any ship", employed to carry great burthens, "as anchors, cables, ballast";
    Luce 1866, 'Towing', "the heaviest boats should always be nearest the tow"). The errands
    of a letter, an officer or the prices are another boat's (`light_boat`)."""
    boats = getattr(getattr(ship, "spec", None), "boats", None) or []
    return max(boats, key=lambda b: (b.tons, b.length_ft)) if boats else None


def light_boat(ship: Any) -> Any:
    """THE BOAT OF HER ERRANDS (a letter, an officer, the prices, a person landed or fetched):
    the boat `go to the boat` mans, the largest her people can spare (`_spared`); None for a
    ship with no boat. In a ship of any size she is her largest and the two are one; in a
    merchant brig of sixteen she is the jolly boat, and the long-boat does the heavy work."""
    spec = getattr(ship, "spec", None)
    boats = list(getattr(spec, "boats", None) or [])
    return _spared(spec, boats) if boats else None


def state_boat(ship_hull: Any) -> Any:
    """The boat the ship's `BoatState` stands for, the one `cut the boat adrift` loses
    (`lose_boat`): her file's boat by the state's `boat_id` (a boat manned, or sent by her
    name), else the errands' boat (`errands_boat`); None for a ship with no boat."""
    state = getattr(getattr(ship_hull, "dealings", None), "boat", None)
    boats = getattr(getattr(getattr(ship_hull, "ship", None), "spec", None), "boats", None) or []
    named = str(getattr(state, "boat_id", "") or "")
    return next((b for b in boats if b.id == named), None) or errands_boat(ship_hull.ship)


def _in_tow(ship: Any, state: Any) -> list[tuple[Any, Any]]:
    """Each towed boat in tow now with her hull (`keep_in_tow`'s): not the boat away or lost
    (`state`, the ship's `BoatState`: hers by id, or the errands' boat where it names none, as a
    boat lost at home does), nor one stove by a shot, nor one with no file of her own to be a hull
    by. (The lead's nudge 88, item 1, found by it: cut adrift or swamped before she was ever sent,
    her state names no boat, and she was kept in tow, her drag on the ship.)"""
    gone = None
    if state.away or state.lost:
        boat = errands_boat(ship) if not state.boat_id else None
        gone = str(state.boat_id) if state.boat_id else (boat.id if boat is not None else None)
    # a boat towed astern stove by a shot is cut adrift (`combat.hits`; the lead's nudge 76,
    # item 3): in tow no longer
    extra = getattr(ship, "extra", None)
    stove = set(extra.get("boats_stove") or ()) if isinstance(extra, dict) else set()
    return [
        (b, h)
        for b in towed_boats(ship)
        if b.id != gone and b.id not in stove and (h := _towed_hull(b)) is not None
    ]


def boats_in_tow_now(world: Any) -> set[str]:
    """The ids of the ship's towed boats in tow now, by `keep_in_tow`'s rule, for the served
    snapshot (package 90, the lead's nudge 88, item 1): none where her dealings keep no boat (a
    ship alone, whose boats nothing keeps in tow)."""
    dealings = getattr(world, "dealings", None)
    state = getattr(dealings, "boat", None)
    if state is None:
        return set()
    return {b.id for b, _ in _in_tow(world.ship, state)}


def served_boats(ship: Any) -> list[Any]:
    """The boats served to the viewer (`api.queries`; Design-Package90-Boat.md §2.5, item 1): her
    errands' boat, which stands for all, and any other her file tows, in her file's order; [] for
    a ship with no boat."""
    boats = getattr(getattr(ship, "spec", None), "boats", None) or []
    errands = errands_boat(ship)
    return [b for b in boats if b is errands or getattr(b, "towed", False)]


def boat_place(world: Any, boat: Any, in_tow: set[str]) -> str:
    """Where a served boat is now (§2.5, item 1): "aboard" (on the booms), "in_tow", "away" (on an
    errand, or manned as a hull) or "lost" (swamped, cut adrift, or stove by a shot as she
    towed). `in_tow`, `boats_in_tow_now`'s. A ship with no dealings keeps no boat's state: hers is
    her `towed`."""
    state = getattr(getattr(world, "dealings", None), "boat", None)
    towed = bool(getattr(boat, "towed", False))
    if state is None:
        return "in_tow" if towed else "aboard"
    errands = errands_boat(world.ship)
    named = str(state.boat_id or (errands.id if errands is not None else ""))
    if boat.id == named and state.lost:
        return "lost"
    if boat.id == named and state.away:
        return "away"
    if boat.id in in_tow:
        return "in_tow"
    return "lost" if towed else "aboard"


def keep_in_tow(ship: Any, state: Any) -> None:
    """The boats towed astern on their painters (package 90, A4; a boat's `towed`), their hulls
    kept as `ship.extra["boat_in_tow"]` while each is in tow, for her drag on the ship's way
    (`physics.integrate.step`, the trawl's road): not the boat away (on an errand, manned as a
    hull, towing ahead) or lost (`state`, the ship's `BoatState`), nor one with no file of her
    own to be a hull by. The key is gone when none is in tow; a ship whose file tows no boat is
    never given it. Kept every tick by her dealings."""
    extra = getattr(ship, "extra", None)
    if not isinstance(extra, dict):
        return
    if not towed_boats(ship):
        # none in tow (hoisted in since, or never towed): nothing of a tow is left on her
        extra.pop("boat_in_tow", None)
        extra.pop(TOWED_TOO_FAST, None)
        return
    in_tow = _in_tow(ship, state)
    if in_tow:
        extra["boat_in_tow"] = tuple(h for _, h in in_tow)
    else:
        extra.pop("boat_in_tow", None)
    _towed_too_fast(ship, extra, in_tow, state)


def stove_in_tow(world: Any, ship_hull: Any) -> None:
    """The ship's boat towed astern stove by a shot (`combat.hits`, `ship.extra["boats_stove"]`)
    is lost, cut adrift, by the road a boat swamped or cut adrift by order takes (`lose_boat`):
    sent, manned and used by nobody till the yard replaces her (package 90, the lead's nudge 77,
    item 1: stove and cut adrift, she was still sent ashore, laid out the kedge and was gone to).
    Once; nothing of a boat away, lost already or on the booms. Kept every tick by her
    dealings, after `keep_in_tow`."""
    dealings = getattr(ship_hull, "dealings", None)
    if dealings is None:
        return
    state = dealings.boat
    if state.away or state.lost:
        return
    extra = getattr(ship_hull.ship, "extra", None)
    stove = set(extra.get("boats_stove") or ()) if isinstance(extra, dict) else set()
    boat = dealings.boat_spec()
    if boat is None or not getattr(boat, "towed", False) or boat.id not in stove:
        return
    lose_boat(world, ship_hull, "stove", "stove by a shot as she towed astern, and cut adrift")


def _towed_too_fast(ship: Any, extra: dict, in_tow: list, state: Any) -> None:
    """Each boat in tow faster than her hull speed said once as she passes it (`TOWED_TOO_FAST`);
    nothing of a boat away or lost, or of a ship making sternway (her painter slack)."""
    dyn = getattr(ship, "dyn", None)
    u = float(getattr(dyn, "u", 0.0) or 0.0)
    fast = set(extra.get(TOWED_TOO_FAST) or ())
    now = set()
    for boat, hull in in_tow:
        hull_speed = float(getattr(hull, "hull_speed", 0.0) or 0.0)
        if hull_speed <= 0.0:
            continue
        if u > hull_speed or (boat.id in fast and u > TOWED_TOO_FAST_REARM * hull_speed):
            now.add(boat.id)
            if boat.id not in fast and hasattr(ship, "note"):
                name = _cap(str(getattr(state, "boat_name", "") or "the boat"))
                ship.note(
                    "notable",
                    "boat.towed_too_fast",
                    TOWED_TOO_FAST_WORDS.format(boat=name),
                    None,
                    {
                        "boat": boat.id,
                        "knots": round(units.ms_to_knots(u), 2),
                        "hull_speed_kn": round(units.ms_to_knots(hull_speed), 2),
                    },
                )
    if now:
        extra[TOWED_TOO_FAST] = tuple(sorted(now))
    else:
        extra.pop(TOWED_TOO_FAST, None)


def _towed_hull(boat: Any) -> Any:
    """A towed boat's hull (`ship.parts.Hull`): from her own file, or, with none, from the
    stand-in's (`stand_in_file`; the owner's B-2 of 2026-12-05). None for no hull to be had."""
    path = str(getattr(boat, "file", "") or "") or stand_in_file(boat)
    if not path:
        return None
    if path not in _TOWED_HULLS:
        from freesail.ship.loader import load_ship

        _TOWED_HULLS[path] = load_ship(path).hull
    return _TOWED_HULLS[path]


# A boat with no file of her own (the launch or long-boat of eleven ships of today) is towed by a
# stand-in: the committed boat file nearest her in kind and length, chosen here and never written
# into her ship's file (the owner's B-2 of 2026-12-05; Design-Package90-Boat.md §2.1). Each file
# by its kind's family and its length in feet; a boat's kind by its family (JUDGEMENT: a barge
# and a pinnace are long pulling boats as a cutter is, a jolly boat and a punt small ones as a
# yawl is, as the brig's and the merchant brig's jolly boats are manned on the yawl's file).
STAND_IN_FILES = (
    ("launch", 25.0, "data/ships/boat-launch-25.yaml"),
    ("launch", 31.0, "data/ships/boat-launch-31.yaml"),
    ("cutter", 23.0, "data/ships/boat-cutter-23.yaml"),
    ("cutter", 28.0, "data/ships/boat-cutter-28.yaml"),
    ("yawl", 16.0, "data/ships/boat-yawl-16.yaml"),
)
STAND_IN_FAMILY = {
    "launch": "launch",
    "long-boat": "launch",
    "long boat": "launch",
    "cutter": "cutter",
    "barge": "cutter",
    "pinnace": "cutter",
    "yawl": "yawl",
    "jolly boat": "yawl",
    "punt": "yawl",
    "gig": "yawl",
}


def stand_in_file(boat: Any) -> str:
    """The committed boat file a boat with none of her own is towed by (`STAND_IN_FILES`): of her
    kind's family, the nearest her length, the shorter of two as near (her hull speed the lower,
    so her tow's bound the stricter); of a kind the table knows not, the nearest of all. "" for
    no boat."""
    if boat is None:
        return ""
    family = STAND_IN_FAMILY.get(str(getattr(boat, "kind", "") or "").lower())
    files = [f for f in STAND_IN_FILES if f[0] == family] or list(STAND_IN_FILES)
    length = float(getattr(boat, "length_ft", 0.0) or 0.0)
    return min(files, key=lambda f: (abs(f[1] - length), f[1]))[2]


def tow_limit_ms(boat: Any) -> float:
    """The most way (m/s) a boat may be hoisted out and towed astern with, unmanned (`veer the
    boat astern`, and clearing for action): her hull's own hull speed, past which
    `_towed_too_fast` says she sheers about (the owner's B-4 of 2026-12-05, "up
    to her towing speed"), the stand-in's for a boat with no file. 0 for no hull."""
    hull = _towed_hull(boat)
    return float(getattr(hull, "hull_speed", 0.0) or 0.0) if hull is not None else 0.0


def _sea_swamps(world: Any, boat: Any) -> str:
    """The sea's words where it is one a boat of her length is swamped in alongside or astern
    (`SWAMP_STATES_SMALL`, `_LARGE`: the table `tow her with the boat` refuses by), else ""."""
    state, words = the_sea(world)
    length_ft = float(getattr(boat, "length_ft", 16.0) or 16.0)
    states = SWAMP_STATES_SMALL if length_ft < SMALL_BOAT_FT else SWAMP_STATES_LARGE
    return (words or state) if state in states else ""


def _boat_gone(ship: Any, dealings: Any, stove: bool = True) -> tuple[Any, str]:
    """The errands' boat (`errands_boat`: one stands for all) and the words refusing work on her
    where she is none to work, as a clause: no boat, lost or away, in `send the boat`'s own
    words (`Dealings._send_boat`), or (`stove`) stove on the booms by a shot (`combat.hits`),
    which would fill astern; "" where she is the ship's to work. `dealings`, the ship's."""
    boat = errands_boat(ship)
    if boat is None or dealings is None:
        return boat, "she carries no boat: the ship's file lists none"
    state = dealings.boat
    if state.lost:
        lost = state.lost_words or state.lost
        return boat, f"{boat.name} is lost: {lost}; a new one is the yard's"
    if state.away:
        return boat, f"{boat.name} is away already"
    extra = getattr(ship, "extra", None)
    if stove and isinstance(extra, dict) and boat.id in (extra.get("boats_stove") or ()):
        return boat, f"{boat.name} is stove by a shot; she would fill"
    return boat, ""


def sternway_kn(ship: Any) -> float:
    """Her sternway in knots where her readings say she is making sternway
    (`STERNWAY_HOIST_OUT_KN` or more astern), else 0: no boat is hoisted out with it (B-8)."""
    u = float(getattr(getattr(ship, "dyn", None), "u", 0.0) or 0.0)
    astern = units.ms_to_knots(-u)
    return astern if astern >= STERNWAY_HOIST_OUT_KN else 0.0


def _way_hers_to_come_to(ship: Any) -> bool:
    """Whether she is coming to her anchor (`scripts.coming_to_anchor`): her way and her sternway
    as she comes to are the come-to's, and the boat's work given meanwhile waits till she has
    brought up (`_BoatPlaceScript.waits_yet`) and reads them then, so they refuse none of it at
    the order (fault 81, the trunk's note at b37b133a: `hoist in the boat` given as she came to
    was refused for her 4.1 knots, "heave to or shorten sail before the launch is hauled
    alongside", which her coming to does, and a heave-to would cross)."""
    from freesail.evolutions.scripts import coming_to_anchor  # local: scripts reads this module

    return coming_to_anchor(ship)


def veer_astern_refused(world: Any, ship: Any, dealings: Any) -> str:
    """The words refusing `veer the boat astern` (the owner's B-4 to B-6 of 2026-12-05), or "",
    as a clause: the order's reply makes it a sentence, and the work's `on_fail` reads it after
    "Could not veer the boat astern:", as the house's refusals read. No boat, lost or away; in
    tow already; sternway on her (`sternway_kn`, the owner's B-8); more way on her than the boat
    may be towed at (`tow_limit_ms`); a sea she would swamp in astern."""
    boat, gone = _boat_gone(ship, dealings)
    if gone:
        return gone
    name = boat.name
    if getattr(boat, "towed", False):
        return f"{name} is towing astern on her painter already"
    astern = 0.0 if _way_hers_to_come_to(ship) else sternway_kn(ship)
    if astern:
        return (
            f"she is making {astern:.1f} knots of sternway; {name} veered astern would ride up "
            "under her counter; wait until she has headway"
        )
    way = abs(float(getattr(getattr(ship, "dyn", None), "u", 0.0) or 0.0))
    limit = tow_limit_ms(boat)
    if way > limit and not _way_hers_to_come_to(ship):
        return (
            f"she has {units.ms_to_knots(way):.1f} knots of way on her; {name} towed at more "
            f"than {units.ms_to_knots(limit):.1f} sheers about astern; "
            f"{_takes_it_off(ship, 'shorten sail')} before she is hoisted out"
        )
    sea = _sea_swamps(world, boat)
    if sea:
        return f"{name} would swamp astern in this sea ({sea}); wait for it to go down"
    return ""


def hoist_in_refused(world: Any, ship: Any, dealings: Any) -> str:
    """The words refusing `hoist in the boat` (the owner's B-5 of 2026-12-05), or "", as a clause
    (as `veer_astern_refused`'s): no boat, lost or away; aboard already; more way on her than a
    boat is hauled alongside with (`HAUL_ALONGSIDE_WAY_MS`, as for manning her from the tow); a
    sea she would be stove in against the side."""
    boat, gone = _boat_gone(ship, dealings, stove=False)  # stove, she is on the booms
    if gone:
        return gone
    name = boat.name
    if not getattr(boat, "towed", False):
        return f"{name} is aboard, griped on the booms"
    way = abs(float(getattr(getattr(ship, "dyn", None), "u", 0.0) or 0.0))
    if way > HAUL_ALONGSIDE_WAY_MS and not _way_hers_to_come_to(ship):
        return (
            f"she has {units.ms_to_knots(way):.1f} knots of way on her; "
            f"{_takes_it_off(ship, 'heave to or shorten sail')} before {name} is hauled alongside "
            "and hoisted in"
        )
    sea = _sea_swamps(world, boat)
    if sea:
        return f"too much sea to hoist {name} in ({sea}); she would be stove against the side"
    return ""


def placed_already(ship: Any, dealings: Any, towed: bool) -> bool:
    """Whether the errands' boat is the ship's to work (`_boat_gone`, stove counted for the tow
    as `veer_astern_refused` counts it) and in the place an order names already: in tow
    (`towed`), or griped on the booms. What was ordered is then done (`_BoatPlaceScript`'s
    `done_already`: said as done in the runner's routine words, never as a failure; fault 81's
    words, the trunk's note at b37b133a: a veer held while clearing for action towed her, and taken
    up after, was said "Could not veer the boat astern: ... towing astern on her painter
    already")."""
    boat, gone = _boat_gone(ship, dealings, stove=towed)
    return boat is not None and not gone and bool(getattr(boat, "towed", False)) == towed


def put_in_tow(ship: Any) -> None:
    """The errands' boat veered astern on her painter: in tow from now (her `towed`, the place
    every reader of it reads; the owner's B-1 of 2026-12-05), her drag on from the next tick."""
    boat = errands_boat(ship)
    if boat is not None:
        boat.towed = True


def take_aboard(ship: Any) -> None:
    """The errands' boat hoisted in and griped on the booms: in tow no longer, her drag and her
    words of towing too fast off the ship at once (her dealings keep a towed boat alone)."""
    boat = errands_boat(ship)
    if boat is not None:
        boat.towed = False
    extra = getattr(ship, "extra", None)
    if isinstance(extra, dict):
        extra.pop("boat_in_tow", None)
        extra.pop(TOWED_TOO_FAST, None)


def clearing_tows(ship: Any) -> str:
    """Clearing for action's boats (the owner's T-h, B-3 and B-4 of 2026-12-05): the errands'
    boat on the booms is hoisted out and towed astern where her way and the sea allow, unmanned,
    in the boats share's own time (all hands at it). Returns what was done: "towed" (in tow from
    now), "sternway" (the owner's B-8), "way" or "sea" (left griped on the booms, and why), or ""
    where nothing is hers to do (no boat, lost, away, stove, in tow already, a boat's own hull,
    or a ship alone with no World)."""
    from freesail.evolutions.scripts import _world_of

    if not isinstance(getattr(ship, "extra", None), dict):
        return ""
    if getattr(getattr(ship, "spec", None), "oars", None) is not None:
        return ""
    world = _world_of(ship)
    dealings = getattr(world, "dealings", None)
    boat = errands_boat(ship)
    if dealings is None or boat is None or getattr(boat, "towed", False):
        return ""
    if _boat_gone(ship, dealings)[1]:
        return ""  # lost, away or stove: griped on the booms, or gone, as before
    if sternway_kn(ship):
        return "sternway"
    way = abs(float(getattr(getattr(ship, "dyn", None), "u", 0.0) or 0.0))
    if way > tow_limit_ms(boat):
        return "way"
    if _sea_swamps(world, boat):
        return "sea"
    put_in_tow(ship)
    return "towed"


def _spec_of(ship_hull: Any, hull: Any) -> Any:
    """The boat's entry in her ship's file, for the boat manned as this hull; None if none."""
    boat_id = str(hull.__dict__.get("boat_id") or ship_hull.dealings.boat.boat_id)
    boats = getattr(ship_hull.ship.spec, "boats", None) or []
    return next((b for b in boats if b.id == boat_id), None)


# ---------------------------------------------------------------------------
# the boat lost
# ---------------------------------------------------------------------------


def _in_her(world: Any, hull: Any) -> list[Any]:
    """The persons in a manned boat; her own crew are her file's, and gone with her."""
    registry = getattr(world, "registry", None)
    aboard = list(registry.aboard(str(hull.id))) if registry is not None else []
    return [p for p in aboard if str(getattr(p, "home", "") or "") != str(hull.id)]


def _looked_from_her(world: Any, hull: Any, ship_hull: Any) -> None:
    """Whoever looked from a lost boat back to her ship or, she gone, to the game's first."""
    root = _root(world)
    if getattr(root, "followed", None) == hull.id:
        root.follow_him(str((ship_hull or root.__dict__["_own"]).id), body=False)


def _lost_with_her(world: Any, hull: Any, how: str, words: str, ship_hull: Any) -> list[str]:
    """A manned boat lost with all in her, and their names: each dead by the one road every death
    takes (`crew.health.Health.drowned`), her vessel off the sea and her hull released."""
    from freesail.world.crews import release_done

    root, people = _root(world), _in_her(world, hull)
    lost = [p.name for p in people]
    named = f", {', '.join(lost)} with them" if lost else ""
    hull.record(
        Severity.URGENT,
        "boat.lost",
        f"{_cap(hull_name_of(hull))} {words or how}; her people lost into the water{named}.",
        data={"how": how, "lost": lost},
    )
    for p in people:
        home = (getattr(root, "hulls", None) or {}).get(str(getattr(p, "home", "") or ""))
        health = getattr(home if home is not None else hull, "health", None)
        if health is not None:
            health.drowned(p, f"{hull_name_of(hull)} {words or how}")
        p.dead = True
        p.hull = None
        p.where = "lost"
    if ship_hull is not None:
        _her_crew_lost(hull, ship_hull, f"{hull_name_of(hull)} {words or how}")
    vessel = getattr(hull, "vessel", None)
    if vessel is not None:
        vessel.done = True
    release_done(root)
    return lost


def _her_crew_lost(hull: Any, ship_hull: Any, words: str) -> None:
    """The coxswain and the oarsmen of a manned boat lost, on the books they are on: so many of her
    ship's hands, drawn as a party is (`musters.draw`), struck off and said by name in her log."""
    from freesail.world.musters import draw

    health = getattr(ship_hull, "health", None)
    crew = getattr(getattr(hull, "health", None), "crew", None)
    hands = draw(ship_hull, len(crew.sailors) if crew is not None else 0)
    if health is None or not hands:
        return
    health.lost_at_sea(hands, words)
    ship_hull.record(
        Severity.URGENT,
        "boat.crew_lost",
        f"Lost with her, of the hands: {', '.join(s.name for s in hands)}; struck from the books.",
        data={"count": len(hands), "sailors": [s.id for s in hands]},
    )


def lose_her_alone(world: Any, hull: Any, how: str, words: str = "") -> list[str]:
    """A manned boat whose ship is gone lost by the sea (the lead's plan of 1 January 2027 for the
    owner's four checks, P2): all in her with her, by name in her own log, there being no ship's
    log to say it in, and no ship whose boat she is to be marked the poorer."""
    _looked_from_her(world, hull, None)
    return _lost_with_her(world, hull, how, words, None)


def lose_boat(world: Any, ship_hull: Any, how: str, words: str = "", safe: str = "") -> str:
    """The ship's boat lost (`how`: swamped, stove, cut adrift): her people lost into the
    water where she was manned and away (as a man overboard is lost), the drivers back to
    the ship, her vessel gone and her hull released; the ship's `BoatState.lost` carries
    the word and the tick, and the boat is sent on no errand and manned by nobody until the
    yard replaces her. Said urgently in both logs. `safe`: nobody was in her, and where they are
    (`_out_of_her_alongside`, which has the boat's own hull to put off the sea)."""
    from freesail.world.ports import BoatState

    dealings = ship_hull.dealings
    state = dealings.boat
    hull = manned_hull(world, ship_hull)
    name = state.boat_name or "the boat"
    lost = [p.name for p in _in_her(world, hull)] if hull is not None else []
    if hull is not None:
        _looked_from_her(world, hull, ship_hull)
    saved = ""
    in_her = state.people or getattr(state, "hands", ())  # hands taken off, or going home
    if getattr(state, "load_of", 0) or (state.away and not state.hull and in_her):
        # a load of a transfer in her or told off for her (package 60), or a person she
        # carries on any errand (the lead's third reading of 52d99b9a, item 6): never lost from
        # every muster and log, nor a person left nowhere (`transfer.boat_lost`)
        from freesail.world.transfer import boat_lost

        saved = boat_lost(_root(world), ship_hull, state)
    when = world.clock.ship_time
    dealings.boat = BoatState(
        boat_name=name,
        boat_id=state.boat_id,
        lost=how,
        lost_tick=int(world.clock.tick),
        lost_words=f"{how} on the {when.day}{_th(when.day)}",
    )
    people_words = f"; {', '.join(lost)} lost with her" if lost else ""
    safe = f" {safe}." if safe else ""
    text = f"{_cap(name)} {words or how}{people_words}{saved}.{safe} A new one is the yard's."
    ship_hull.record(
        Severity.URGENT, "boat.lost", text, data={"how": how, "lost": lost, "boat": state.boat_id}
    )
    if hull is not None and not safe:
        _lost_with_her(world, hull, how, words, ship_hull)
    return text


def cut_adrift(world: Any, ship_hull: Any) -> str:
    """`cut the boat adrift`: the boat let go in a sea the ship cannot hoist her in; refused
    with her people in her (bring her alongside first) and with no boat to cut."""
    dealings = getattr(ship_hull, "dealings", None)
    if dealings is None or boat_named(ship_hull) is None:
        raise OrderError("She carries no boat: the ship's file lists none.")
    state = dealings.boat
    if state.lost:
        raise OrderError(f"{_cap(state.boat_name)} is lost already: {state.lost_words}.")
    hull = manned_hull(world, ship_hull)
    if hull is not None:
        registry = getattr(world, "registry", None)
        aboard = [
            p
            for p in (registry.aboard(str(hull.id)) if registry is not None else [])
            if str(getattr(p, "home", "") or "") != str(hull.id)
        ]
        if aboard:
            names = ", ".join(p.name for p in aboard)
            raise OrderError(
                f"{_cap(state.boat_name)} has {names} in her; bring her alongside before she "
                "is cut adrift."
            )
    elif state.away:
        raise OrderError(f"{_cap(state.boat_name)} is away on her errand ({state.words()}).")
    return lose_boat(world, ship_hull, "cut adrift", "cut adrift by order")


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def hull_name_of(hull: Any) -> str:
    return str(getattr(getattr(hull, "ship", None), "name", "") or getattr(hull, "id", "") or "")


def called(world: Any, boat: Any, vessel: Any, said: str = "") -> str:
    """How a deck's people (a boat's, or a ship's: `boat` is the deck) name another ship in
    their words, without the article (the lead's nudge 290): the deck's own ship, or the ship
    a boat is of, by her name; another by her name where the deck, or a boat's ship, has it
    (`lookout.name_had`: a hail, the private signal, a consort's pendant); else as the deck's
    lookout, or her ship's, makes her out ('merchant brig', 'brig', 'sail'), never by a name
    nobody aboard has had nor by her id; a full-rigged ship is 'strange ship', for 'the ship' is
    the deck's own. Where the order itself named her by her name (`said`,
    its words: the game takes a ship's own name, package 95, and the door lets through only a
    name had), her name."""
    import re

    from freesail.world.lookout import name_had

    root = _root(world)
    ship_hull = ship_of(root, boat)
    vid = str(getattr(vessel, "id", "") or "")
    name = str(getattr(vessel, "name", "") or "")
    if str(getattr(boat, "id", "") or "") == vid:
        return hull_name_of(boat).removeprefix("the ")
    if ship_hull is not None and str(getattr(ship_hull, "id", "")) == vid:
        return hull_name_of(ship_hull).removeprefix("the ")
    bare = name.removeprefix("the ")
    if said and bare and re.search(rf"(?<![\w]){re.escape(bare.lower())}(?![\w])", said.lower()):
        return bare
    decks = [h for h in (boat, ship_hull) if h is not None]
    if name and any(name_had(h, vessel, str(getattr(h, "id", "") or "")) for h in decks):
        return name.removeprefix("the ")
    for h in decks:
        look = getattr(h, "lookout", None)
        level = look.made_out(vid) if hasattr(look, "made_out") else None
        if level is None:
            continue
        what = str(getattr(vessel, "what", "") or "")
        if level >= 3 and what:
            made = what.split(",")[0].removeprefix("a ").removeprefix("an ").removeprefix("the ")
        elif level >= 1 and getattr(vessel, "kind", ""):
            made = str(vessel.kind).removeprefix("a ").removeprefix("an ")
        else:
            made = "sail"
        return "strange ship" if made == "ship" else made
    return "sail"


def _called_hull(world: Any, boat: Any, hull: Any, said: str = "") -> str:
    """`called` for another hull (her vessel's words), her name for a hull of no vessel."""
    vessel = getattr(hull, "vessel", None)
    return called(world, boat, vessel, said) if vessel is not None else hull_name_of(hull)


def _root(world: Any) -> Any:
    """The one World behind a hull's façade (`hulls.Hull.world`): the drivers' `followed`
    is the World's and not a façade's attribute (a boat's order comes through her hull's
    façade, `orders.prompt.world_of`)."""
    from freesail.world.hulls import Hull

    while isinstance(world, Hull):
        world = world.world
    return world


def _oars(hull: Any) -> Any:
    from freesail.physics.oars import oars_of

    return oars_of(getattr(hull, "ship", None))


def _lug_set(hull: Any) -> bool:
    from freesail.ship.parts import SailState

    ship = hull.ship
    return any(
        getattr(s, "cls", "") == "lug" and s.state == SailState.SET for s in ship.sails.values()
    )


def _players_person(world: Any, person: Any) -> bool:
    """Whether the person is the player's: the followed hull's captain at the prompt (no
    seat), or the seat's person."""
    from freesail.agents.agent import CAPTAIN, holds_now

    if holds_now((getattr(world, "agents", None) or {}).get(CAPTAIN)):
        return False  # a model holds her captain's station: his boat, not the player's
    seat = getattr(world, "player_seat", None)
    if seat is not None and not seat.agent.released:
        try:
            holder = world.stations.holder(seat.station.name)
        except Exception:  # noqa: BLE001
            holder = None
        return holder is person or str(getattr(seat.station, "person", "")) == person.name
    people = getattr(world, "people", None)
    try:
        return people is not None and people.captain is person
    except Exception:  # noqa: BLE001  (a muster that cannot run)
        return False


def _cap(words: str) -> str:
    return f"{words[:1].upper()}{words[1:]}" if words else words


def _th(day: int) -> str:
    if 10 <= day % 100 <= 20:
        return "th"
    return {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
