"""The brain on the far body (package 43; spec M6 §4 "one brain, two bodies", §19).

A far-detail vessel of `freesail.world.ships` whose scenario entry or world order gives her
an `intent:` carries a rules-based captain of her own, `FarCaptain`: the same doctrine and
the same judgement as the player's `captains.Captain` (`captains.Judgement`, the stimuli
and the trend shared), on a perception built from **her own truth** once a minute at the
roll-up's cadence (`perceive_vessel`: her position, the wind at her, the player's visibility
and the daylight, the nearest land and the land to leeward by the chart from where she
is, her anchor, the port she lies off, and the ships in sight from her masthead by the
horizon, the player's ship among them under `PLAYER_ID`, each made out at the lookout's
distances), and every state of the machine resolved into a plan of the far body
(`resolve_state`) instead of a book. This module reads the truth, since the far body is
the truth: it lives apart from `captains.py`, whose proof (`tests/test_captains.py`) is
that the player's captain reads none. Nothing of a far captain's mind is a line of the
player's log: he keeps his own history of states (`FarCaptain.history`), which the tests
and the tuning notes read as they read the truth, and the player's lookout sees only
what the ship does. Across the crewed promotion (`crews.py`) his state is folded into the
near body's `Captain` and back (`fold_in`, `fold_back`).
"""

from __future__ import annotations

import math
from typing import Any

from freesail import units
from freesail.world.captains import (
    FREE,
    IN_PORT_NM,
    JUDGE_EVERY_S,
    NO_WAY,
    NO_WAY_AGAIN_S,
    NO_WAY_OFFING_NM,
    OFFING_NM,
    SIZE_RANK,
    STATES,
    WAY_BEARINGS,
    Captain,
    Doctrine,
    Intent,
    Judgement,
    Leg,
    Perception,
    Planner,
    _lee_land_nm,
    _mark,
    _sea_room_m,
    load_doctrine,
    plain_position,
    read_intent,
    station_off,
)
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.hulls import players_id
from freesail.world.ships import PLAYER_ID

__all__ = [
    "AT_ANCHOR_LEAST_S",
    "AT_ANCHOR_MOST_S",
    "FAR_DETAIL_STATES",
    "HAIL_REACH_M",
    "IN_PORT_WAIT_S",
    "PLAYER_ID",
    "FarCaptain",
    "bound_ports",
    "perceive_vessel",
    "resolve_state",
    "role_of_vessel",
]

# The far-detail brain's figures (package 43; spec M6 §4 and §19). A vessel whose scenario
# entry or world order gives her an `intent:` carries a rules-based captain of her own, who
# judges once a minute at the roll-up's cadence from a perception built of her own truth
# (`perceive_vessel`: her position, the wind at her, the nearest land and the sea room
# by the chart, the ships in sight by the horizon and the player's visibility, the player's
# ship among them, her nation's stance to each), runs the doctrine of her role on it and
# resolves each state into a plan of the far body. What is in her mind is never a line of
# the player's log: the brain keeps its own history of states (`FarCaptain.history`), which
# the tests and the tuning notes read as they read the truth, and the player's lookout sees
# only what she does. Her business in port is a wait (`IN_PORT_WAIT_S`: a tide and a day's
# dealing, judgement; the small economy is 43b's), her anchorage in shelter is kept until
# the weather clears by day and `AT_ANCHOR_LEAST_S` has passed (judgement: an hour, so that
# a clearing of a minute does not weigh her), and a weigh that leaves her at anchor is tried
# again only when as long again has passed. The player's ship is a sail to her under the
# id `PLAYER_ID`, her colours taken as shown (a King's ship wears them; a merchantman
# shows them when asked, and nothing of the player's models his colours yet).
IN_PORT_WAIT_S = 12 * 3600
AT_ANCHOR_LEAST_S = 3600
# The tick of her last weigh from an anchorage, in her captain's business (`FarCaptain._work`),
# and how many weighs in a row have left her riding where she lay (`WEIGH_TRIES`). Each such
# weigh doubles the wait before the next, from `AT_ANCHOR_LEAST_S` to `AT_ANCHOR_MOST_S`
# (JUDGEMENT: a day; a master who cannot get away waits on a change of wind or tide, and is
# not asked every hour for ever: an hour, two, four, eight, sixteen, then a day).
WEIGHED = "weighed"
WEIGH_TRIES = "weigh_tries"
AT_ANCHOR_MOST_S = 24 * 3600
# The states the far-detail body resolves without a brain (spec M6 §4; package 40): on
# passage is her plan, hove to is no way. A vessel with a brain resolves every state.
FAR_DETAIL_STATES: tuple[str, ...] = ("on passage", "hove to for weather", "in company")


def bound_ports(brain: Any) -> tuple[str, ...]:
    """The ports a far ship anchored within a port's reach is in port at by the world's rule
    (`Ports.in_port_at`): the one her intent is bound for (a trade's market, a passage's or a
    letter's end, the home of a run home), drawn or placed lying there or come to in it; and,
    while she is in port, the one she lies in (`_departing`) until she sails. Not the port
    her intent sails from, where she lies drawn for her voyage out (`Business._anchored_in`)
    or placed (a fisherman in her home): lying ready there she waits on the wind and the
    daylight, at anchor, as on the trunk, and the port's business is the one she arrives at
    (the lead's ruling on the third build). Empty without a brain or an intent: the nearest
    outer road within its reach alone then says it."""
    intent = getattr(brain, "intent", None)
    if intent is None:
        return ()
    out = [] if intent.kind in ("station", "fish") else [str(intent.destination)]
    if getattr(brain, "state", None) == "in port":
        out.append(str(getattr(brain, "_departing", "") or ""))  # where she lies, till she sails
    return tuple(dict.fromkeys(x for x in out if x))


def perceive_vessel(world: Any, vessel: Any, brain: Any = None) -> Perception:
    """The perception of a far-detail vessel's captain, built from her own truth at
    the roll-up's cadence (package 43; spec M6 §4: "at far detail that is pairwise
    distance and visibility"): her position, the wind at her, the player's visibility
    and the daylight, the nearest land and the land to leeward by the chart from where
    she is, her anchor, the port she lies off, and the ships in sight from her masthead
    by the horizon (`Vessels.strangers_of`: the player's ship among them, each made out
    at the lookout's distances, her colours when she shows them). No almanac, no glass:
    the tide serves her, and her trend is the wind's."""
    p = Perception(tick=world.clock.tick, now=world.clock.ship_time)
    p.own_size = SIZE_RANK.get(str(getattr(vessel, "description", "") or ""), 0)
    wind_from, wind_ms = vessel._wind_at(world)
    p.wind_kn = units.ms_to_knots(float(wind_ms))
    p.wind_from_deg = float(wind_from) % 360.0
    p.heading_deg = float(vessel.heading_deg) % 360.0
    p.speed_kn = float(vessel.speed_kn)
    conditions = getattr(world, "conditions", None)
    if conditions is not None:
        p.visibility = str(conditions.visibility)
        p.visibility_nm = float(conditions.visibility_nm)
    p.daylight = str(world.daylight)
    chart = getattr(world, "chart", None)
    here = vessel.position
    if chart is not None:
        try:
            found = chart.coast_distance(here)
        except Exception:  # noqa: BLE001 - beyond the chart's field
            found = None
        if found is not None:
            metres, toward = found
            nm = float(metres) / units.NAUTICAL_MILE
            p.coast_by_account_nm = nm
            p.coast_by_account_bearing_deg = float(toward)
            # the land the lookout would give: within the shore's reach by day, and
            # within the visibility; else the chart alone speaks for it
            limit = 3.0 if p.daylight == "day" else 1.0
            if p.visibility_nm is not None:
                limit = min(limit, p.visibility_nm)
            if nm <= limit:
                p.nearest_land_nm = nm
                p.nearest_land_bearing = units.point_name(math.radians(float(toward)))
                p.land_in_sight = True
        p.lee_land_nm = _lee_land_nm(world, p, here=here)
    plan = getattr(vessel, "plan", None) or []
    p.anchor_down = bool(plan) and plan[0][0] == "anchor"
    ports = getattr(world, "ports", None)
    if ports is not None and getattr(ports, "ports", None):
        best = None
        for port in ports.ports.values():
            _, d = bearing_and_distance(here, port.outer_road.position)
            d_nm = d / units.NAUTICAL_MILE
            if best is None or d_nm < best[1]:
                best = (port, d_nm)
        if best is not None:
            p.port_distance_nm = best[1]
            p.reach_nm = float(getattr(best[0], "reach_nm", IN_PORT_NM))
            if p.anchor_down and best[1] <= p.reach_nm:
                p.in_port = best[0].id
        if p.anchor_down and not p.in_port and hasattr(ports, "in_port_at"):
            # the world's own rule (`Ports.in_port_at`): within the port's reach of its roads,
            # its anchorage or its mooring, for a ship who has arrived. A trader come to at
            # Dover's anchorage bound for Dover is in port and does her business there; a ship
            # come to for shelter at a port on the way to another, or lying drawn for her
            # voyage out at the Havre's Little Road (three miles inside the Great Road), is at
            # anchor, and weighs by the weather and the hour (`bound_ports`)
            lying = ports.in_port_at(here)
            if lying is not None and lying.id in bound_ports(brain):
                p.in_port = lying.id
    spoken = brain.spoken_ids if brain is not None else set()
    glass_for = brain._stranger if brain is not None else None
    p.strangers = world.vessels.strangers_of(world, vessel, spoken, glass_for)
    return p


# ---------------------------------------------------------------------------
# The far-detail body: the brain on it (package 43; spec M6 §4, §19)
# ---------------------------------------------------------------------------


# The descriptions package 75 adds as sub-types of a file already sailed (docs/design/
# Build-Ships.md §8.2; SW-4), whose captain's role by the intent rules is her description's
# first; the rows before them keep the rules they had, so that no far ship's book moves.
SUB_TYPE_ROWS: tuple[str, ...] = (
    "revenue cutter",
    "hired armed cutter",
    "coasting cutter",
    "privateer lugger",
)
# The rows sailed before package 75 gave the descriptions their roles, which keep the intent's
# rules they had (`role_of_vessel`), so that no far ship's book moves. Every other row that
# files roles sails by its first where the intent's kind names none: the sub-types above, and
# the whole files package 75 adds, the *Neufchatel* the first (B2b, the lead's ruling of
# 2026-11-07: a privateer, where her wardroom's captain made her a King's ship).
INTENT_RULED_ROWS: tuple[str, ...] = (
    "frigate",
    "schooner",
    "privateer schooner",
    "cutter",
    "brig-sloop",
    "merchant brig",
    "lugger",
    "smack",
)


def sub_type_role(vessel: Any) -> str:
    """Her description's first role, read from her file, for every description that files
    roles but the rows that keep the intent's rules (`INTENT_RULED_ROWS`): the sub-types
    (`SUB_TYPE_ROWS`) and the whole files package 75 adds; "" for every other vessel. Her far
    brain takes it where the intent's kind names no role (`role_of_vessel`), and her crewed
    captain the same (`fold_in`, then `captains.role_for`)."""
    return description_role(str(getattr(vessel, "description", "") or ""))


def description_role(key: str) -> str:
    """The first role of the description `key` by `sub_type_role`'s rule; "" for a key that
    is no description's, for a row that keeps the intent's rules and for one with no roles."""
    from freesail.world.ships import DESCRIPTIONS, description

    if key not in DESCRIPTIONS or key in INTENT_RULED_ROWS:
        return ""
    roles = description(key).get("roles") or []
    return str(roles[0]) if roles else ""


def own_sub_type_role(world: Any) -> str:
    """The first role, by `sub_type_role`'s rule, of the description her own ship file is the
    first row of (the row the player's shadow takes, `Vessels.player_shadow`): the crewed
    World's captain's where no far brain carried one in (B2b: the player's *Neufchatel* a
    privateer); "" for every other file and a World with no ship file."""
    spec = getattr(getattr(world, "ship", None), "spec", None)
    source = str(getattr(spec, "source", "") or "").replace("\\", "/")
    if not source:
        return ""
    from freesail.world.ships import DESCRIPTIONS

    name = source.split("/")[-1]
    rows = [k for k, d in DESCRIPTIONS.items() if d["file"].split("/")[-1] == name]
    return description_role(rows[0]) if rows else ""


# The descriptions that sail by the King's ship's doctrine with no role or intent to say
# otherwise (`role_of_vessel`): the frigate; package 75's new men of war; and package 90's
# corvette, three-decker and xebec, keyed before their files come (docs/design/Plan-Package90.md
# §5.1 item 7)
_KINGS_SHIP_DESCRIPTIONS = (
    "frigate",
    "sixty-four",
    "razee",
    "seventy-four",
    "corvette",
    "three-decker",
    "xebec",
)


def role_of_vessel(vessel: Any, intent: Intent | None) -> str:
    """The doctrine a far-detail vessel's captain sails by, by her description and her
    intent (package 43: "a doctrine by nation and role"): a frigate is a King's ship; a
    brig-sloop is a cruiser, and so is a cutter on a station; a letter or the mail is the
    packet's; a merchant brig, a schooner or a cutter in trade is the merchant's. A role
    her scenario gave her (`Vessel.role`, package 75) comes first, whatever the rest say;
    the sixty-four, the razee and the seventy-four are King's ships as the frigate is, and so
    are package 90's corvette, three-decker and xebec (keyed before their files come); and
    the sub-types package 75 adds (`SUB_TYPE_ROWS`) sail by their description's first role
    where the intent's kind names none (Build-Ships.md §8.1: "the first the one the intent
    rules give"): a revenue cutter the revenue's, a hired armed cutter a cruiser's, a
    coasting cutter a merchant's, a privateer lugger a privateer's."""
    own = str(getattr(vessel, "role", "") or "")
    if own:
        return own  # package 75 (docs/design/Build-Ships.md §8.1): her scenario's `role:`
    key = str(getattr(vessel, "description", "") or "")
    kind = intent.kind if intent is not None else ""
    if kind == "fish":
        return "fisherman"  # package 43b: the smack and the lugger on a ground
    if kind == "letter":
        return "packet"
    if kind == "station" and intent is not None and getattr(intent, "prizes", False):
        return "privateer"  # package 70: a letter of marque cruising for prizes
    if intent is not None and getattr(intent, "convoy", False):
        # package 72 (found on the way): a far escort given `convoy the trade from A to B`
        # sailed by the cruiser's doctrine (`role_for` had the row, this function had not),
        # and left her convoy to investigate every stranger
        return "commodore"
    first = sub_type_role(vessel)
    if first:
        return first  # package 75 (SW-4): her file's first role for the row
    if key in _KINGS_SHIP_DESCRIPTIONS:
        return "kings-ship"
    if key == "brig-sloop":
        return "cruiser"
    if key == "cutter" and kind == "station":
        return "cruiser"
    if kind == "station":
        return "kings-ship"
    return "merchant"


# The states in which the far body is on a detour from her intent's plan, which is saved
# and taken up again when she returns to a plan state.
_DETOUR_STATES = frozenset(
    {
        "taking possession",  # package 74: the struck mark closed to hailing distance
        "hove to for weather",
        "investigating a stranger",
        "chasing",
        "evading",
        "running for shelter",
        "at anchor",
        "in distress",
    }
)
_PLAN_STATES = frozenset({"on passage", "beating", "keeping station", "in company"})
# The key of the brain's business that marks the plan-state road into an action (package 75,
# the review's mends of the lead's notes of 12 and 13 November): a far ship gone `engaging`
# from a plan state holds the plan she had (`saved_plan`), which no detour of the action
# (taking possession, evading, in distress) overwrites and which she takes up at her next plan
# state; while it is set her mark is kept in hand each minute (`FarCaptain._take_mark`).
# Package 74's road into an action (engaging from a detour) never sets it, and is as it was.
PASSAGE_HELD = "passage_held"


# the intent the plan on a far body was laid for, among her captain's business (`_plan`)
PLAN_FOR = "plan_for"
WAY_AGAIN = "way_again"  # when the passage was last tried, a ship wanting a way (`NO_WAY`)
WAY_ROOM = "way_room"  # the most water she has had about her while she stood off for one
NEARER_BERTH_NM = (
    0.25  # no nearer a headland than the pilots lay a leg (`ports.PILOT_JOIN_OFFING_NM`)
)
NO_WAY_WATER_M = 10.0  # she stands off in water for any ship's draught at low water (judgement)
# ...and a ship over the land looks so far about her for water (judgement: Cornwall is some
# fifteen miles through where a far ship's boards have crossed it)
ASHORE_RINGS_NM = (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0, 16.0)
ASHORE_WATERS = 6  # and no more than so many tried, for each is a passage laid
# the berths a way round the land is tried by, the widest first: a danger's at sea, its half and
# quarter, and a cable, the guard's own (`ships.land_crossing`)
WAY_BERTHS_NM = (1.0, 0.5, 0.25, 0.1)
# this near the port she is bound into, a far ship with no way found goes in by the plan as it
# was laid (the lead's ruling of 22 December: she wants a way in, and not the open sea)
NEAR_HER_PORT_NM = 10.0


def berth_figures_of(vessel: Any) -> Any:
    """A far vessel's figures for a berth, from her ship file (`regimes.figures_of_file`), by
    which the planner reads whether the water where she lies is fit for her (fault 135); None
    where she names no ship file or it cannot be read."""
    from freesail.world.regimes import FIGURES_UNREAD, figures_of_file

    ship_file = str(getattr(vessel, "ship_file", "") or "")
    if not ship_file:
        return None
    try:
        return figures_of_file(ship_file)
    except FIGURES_UNREAD:
        return None


def _plan_of_legs(legs: list[Leg]) -> list[tuple[Any, ...]]:
    """The far body's plan from the planner's legs: each mark steered to, and the
    anchorage's mark followed by the anchor."""
    plan: list[tuple[Any, ...]] = []
    for leg in legs:
        if leg.kind == "out":
            continue  # the outer road is passed on the way out; the body needs no mark for it
        name = "the station" if leg.kind == "station" else leg.words
        plan.append(("to", leg.position, name))
        if leg.kind == "anchorage":
            plan.append(("anchor", leg.port or ""))
    return plan


def _sailed_m(here: Position, plan: list[tuple[Any, ...]]) -> float:
    """The length of a far body's plan from `here`, mark to mark, in metres."""
    marks = [here, *(leg[1] for leg in plan if len(leg) > 1 and isinstance(leg[1], Position))]
    return sum(bearing_and_distance(a, b)[1] for a, b in zip(marks, marks[1:], strict=False))


def _station_square(mark: Position, radius_nm: float) -> list[tuple[Any, ...]]:
    """The station kept as the far body keeps a patrol (`ships._goal_plan`): four marks
    about the station's point, cycled."""
    return [
        ("to", destination(mark, bearing, radius_nm * units.NAUTICAL_MILE), "the station")
        for bearing in (270.0, 0.0, 90.0, 180.0)
    ]


class FarCaptain(Judgement):
    """The rules-based captain of a far-detail vessel (package 43; spec M6 §4 "one brain,
    two bodies", §19): the same doctrine and the same judgement as `Captain`, on a
    perception built from her own truth once a minute (`Perception.of_vessel`), each
    state resolved into a plan of the far body (`resolve_state`) instead of a book. He
    keeps the history of his states for the record the tests and the notes read; nothing
    of his mind is a line in the player's log. Across the crewed promotion his state is
    folded into the near body's `Captain` and back (`fold_in`, `fold_back`)."""

    def __init__(
        self,
        world: Any,
        vessel: Any,
        intent: str,
        role: str = "",
        free: bool = False,
        given: Intent | None = None,
    ) -> None:
        self.world = world
        self.vessel = vessel
        self.intent_words = " ".join(str(intent).split())
        # `given`: the intent read already (a scenario ship's `free_intent:`, always free)
        self.intent: Intent | None = (
            given if given is not None else read_intent(world, self.intent_words, free)
        )
        self.role = role or role_of_vessel(vessel, self.intent)
        self.doctrine: Doctrine | None = load_doctrine(self.role)
        self.state: str | None = None
        self.trend = ""
        self._wind_log: list[tuple[int, float]] = []
        self._gale_over_since: int | None = None
        self._stranger: str | None = None
        self.spoken_ids: set[str] = set()
        self.given_up: set[str] = set()
        # the ships that fired on her (package 70): her row of the one record (`Judgement.
        # fired_on`, `relations.fired_on`), shared with her hull's captain
        self.recognised: dict[str, dict[str, Any]] = {}  # package 71: by signal or hail
        self.pirates: set[str] = set()  # seen to fire under false colours (package 71)
        self._business: dict[str, Any] = {}
        self._waiting_at_road = False
        self.last_judged = -1
        self._state_entered: int | None = None
        self._departing = ""
        self.history: list[tuple[int, str]] = []
        self.planned = False  # the intent's plan laid on the body
        # the last way asked for was not the plan as first laid but one found round the land
        # (`_way_from`): the world's business draws no such ship (`Business._put`)
        self.led = False

    # -- who and what ------------------------------------------------------------------

    def words(self) -> str:
        what = f"{self.role}; the intent: {self.intent.words if self.intent else ''}"
        if self.state:
            what += f"; {self.state}"
        if self.intent is not None and self.intent.done:
            what += " (done)"
        return what

    def to_dict(self) -> dict[str, Any]:
        return {
            "role": self.role,
            "intent": self.intent.to_dict() if self.intent else None,
            "state": self.state,
            "stranger": self._stranger,
            "spoken": sorted(self.spoken_ids),
            "history": [list(h) for h in self.history],
        }

    def set_intent(self, words: str, free: bool = False) -> str:
        """`ship "X": intent <words>`: the intent read anew, the plan laid again; `free`
        takes words no form reads as a free intent, for which no plan is laid and under
        which her captain keeps the role and the doctrine of her service he had (package
        86's fold-in, the review's finding)."""
        self.intent = read_intent(self.world, words, free)
        self.intent_words = " ".join(words.split())
        if not (self.intent.kind == FREE and self.role):
            self.role = role_of_vessel(self.vessel, self.intent)
        self.doctrine = load_doctrine(self.role)
        self.planned = False
        self.vessel.saved_plan = None
        self.state = None
        return f"the captain's intent: {self.intent.words}"

    # -- the tick ---------------------------------------------------------------------

    def tick(self) -> None:
        """Once a minute, at the roll-up's cadence, before the body moves: perceive from
        her truth, judge the doctrine's transitions, and work the state."""
        world = self.world
        tick = world.clock.tick
        if self.last_judged >= 0 and tick - self.last_judged < JUDGE_EVERY_S:
            return
        self.last_judged = tick
        if self.vessel.done:
            return
        held = getattr(self, "over_head", None)
        if held is not None:
            # an order given over his head by the director's hand (package 62): he holds by
            # it until the director's next order to her or a glass, then his plan again
            event = str(held.get("event") or "")
            if tick < int(held["until"]) and not (
                event and _hold_event_came(world, self.vessel, event)
            ):
                return
            self.take_up_again()
        crew = getattr(self.vessel, "crew", None)
        near = getattr(crew, "captain", None) if crew is not None else None
        if near is not None and near.seated and not near.stand_in:
            # a model (or the player) at the captain's station of this ship, kept across
            # the switch in the far shape (spec M6 §20): the body is theirs to work; the
            # brain stands in when the door is silent, as the near captain does
            return
        if (
            NO_WAY in self._business
            and self.state in _PLAN_STATES  # not hove to for weather, nor off after a stranger
            and tick - int(self._business.get(WAY_AGAIN, tick)) >= NO_WAY_AGAIN_S
        ):
            self._plan()  # standing off and on: the passage tried again from the offing
        elif WAY_ROOM in self._business and self.state in _PLAN_STATES:
            self._hold_the_offing()
        p = perceive_vessel(world, self.vessel, self)
        self._read_trend(p)
        if self.state is None:
            self._enter(self._first_state(p))
        self._transitions(p)
        self._work(p)
        # the signals (package 71): the flying hoists of the sail in sight read, answered
        # and obeyed; the private signal; the colours by doctrine
        from freesail.world import signalling

        signalling.far_minute(self, p)

    def _first_state(self, p: Perception) -> str:
        if p.anchor_down and p.in_port:
            self._departing = p.in_port
            return "in port"
        if p.anchor_down:
            return "at anchor"
        if self._in_a_set():
            return "in company"  # package 72: a member of a set starts at her station
        if self._stationed() and self._on_station():
            return "keeping station"
        return "on passage"

    def _in_a_set(self) -> bool:
        """A member of a squadron or a convoy who is not its commander nor a detached
        division's leader (package 72): her station is the set's and her plan the station
        leg, not her intent's legs."""
        from freesail.world.squadrons import plan_state_of

        return plan_state_of(self.world, str(self.vessel.id), "on passage") == "in company"

    def _stationed(self) -> bool:
        """A station's intent, or a fishing trip's ground worked as one (package 43b)."""
        return self.intent is not None and self.intent.kind in ("station", "fish")

    def _enter(self, state: str) -> None:
        from freesail.world.squadrons import plan_state_of

        # package 72: a member of a set enters `in company` where her doctrine would enter
        # a plan state (her station is the set's); the commander and a ship alone as before
        state = plan_state_of(self.world, str(self.vessel.id), state)
        old = self.state
        self.state = state
        self._state_entered = self.world.clock.tick
        self.history.append((self.world.clock.tick, state))
        if state in _PLAN_STATES and state != "in company" and not self.planned:
            self._plan()
        resolve_state(self.vessel, state, self)
        if state == "keeping station":
            self._business.pop("hauled_off", None)
            self._business.pop("fishing_tick", None)  # the trip's hours counted on the ground
        if state in ("investigating a stranger", "chasing", "evading"):
            self._business["since"] = self.world.clock.tick
        # the mark in hand is kept through the detour states (package 74: `taking possession`
        # keeps the struck mark he closes; it is dropped when he leaves them for a plan state)
        detours = (
            "investigating a stranger",
            "chasing",
            "evading",
            "engaging",
            "taking possession",
        )
        if old in detours and state not in detours:
            self._stranger = None

    # -- the plan ----------------------------------------------------------------------

    def _plan(self) -> str:
        """The intent's legs over the chart from where she is (`Planner`, the ports'
        tracks and the common tracks, a headland given an offing), as the far body's
        plan; refused in words into the vessel's `warning` when a mark is not the
        chart's. A plan that crosses the land is not sailed (carried fault 170; the guard
        of her making, `ships.land_crossing`): for the same passage she sails by what is left
        of the plan she had, where that keeps off the land; else she stands off and on in open
        water, or stays at the anchor she rides at, says so in her own log, and the leg is
        returned in the guard's words ("" for a plan laid)."""
        if self.intent is None:
            return ""
        if self.intent.kind == FREE:
            # a free intent (2026-10-26): no legs to lay, and a plan with none is a voyage
            # done; she lies to where she is until her captain's station sails her
            self.vessel.plan = [("lie_to", math.inf)]
            self.vessel.cycle = False
            self.vessel.saved_plan = None
            self.vessel.tack = 0.0
            self.planned = True
            return ""
        if self._departing and not self._lying_at(self._departing):
            # a passage laid at sea is laid from where she is: the port she weighed from is
            # forgotten once she is beyond its reach, where its track to sea would turn her back
            self._departing = ""
        planner = Planner(self.world)
        riding, ashore = self._riding(), []
        try:
            plan, crossing, ashore = self._way(planner, self.intent, self._departing)
        except ValueError as e:
            self.vessel.warning = f"cannot lay the plan for {self.intent.words}: {e}"
            plan, crossing = [], ""
        words = self.intent.words
        if crossing:
            plan = [("anchor", "")] if riding else self._off_and_on(planner, ashore)
            does = "stays at her anchor" if riding else "stands off and on"
            self._business[WAY_AGAIN] = self.world.clock.tick
            if NO_WAY not in self._business:  # said once, and not at each trial
                self._business[NO_WAY] = crossing
                from freesail.world.crews import her_log

                her_log(
                    self.world,
                    self.vessel,
                    f"No way found round the land, {self.intent.words}: the plan {crossing}. "
                    f"She {does} and wants a mark to pass by.",
                )
        else:
            self._business.pop(NO_WAY, None)
            self._business.pop(WAY_ROOM, None)
            self._business[PLAN_FOR] = words
        self.vessel.plan = plan
        self.vessel.cycle = bool(crossing) and plan[0][0] == "to"
        self.vessel.saved_plan = None
        self.vessel.tack = 0.0
        self.planned = True
        return crossing

    def _way_from(
        self, planner: Planner, intent: Intent, departing: str, here: Position
    ) -> tuple[list[tuple[Any, ...]], str]:
        """The plan of an intent laid from `here`, and the leg of it that crosses the land in
        the guard's words, "" when it keeps off. Where the legs cross she goes, for the same
        passage, by what is left of the plan she had; else out by the track of the port in whose
        water she lies, or in by her own port's from a mark she can lay for, or by a nearer
        berth. The one road for her own captain and for the order that asks him (`refuses`)."""
        legs = planner.legs_for(intent, here, departing, self._berth_figures())
        if departing:
            legs = self._weighed_from(legs, departing, intent)
        # the outer road is passed on the way out and is no mark of the body's (`_plan_of_legs`)
        legs = [leg for leg in legs if leg.kind != "out"]
        plan = _plan_of_legs(legs)
        crossing = planner.crossing(here, legs, departing)
        self.led = bool(crossing)
        if not crossing:
            return plan, ""
        if self._business.get(PLAN_FOR) == intent.words:
            rest = self._rest_of_her_plan(here)
            if rest:
                return rest, ""
        outs = self._out_by_the_track(planner, intent, departing, here)
        found = next((_plan_of_legs(r) for r in outs if not planner.crossing(here, r)), [])
        found = found or self._by_a_nearer_berth(planner, plan, here)
        straight = bearing_and_distance(here, legs[-1].position)[1]
        if found and _sailed_m(here, found) <= 2.0 * straight:
            return found, ""
        for berth_nm in WAY_BERTHS_NM:
            # a way named (`via`) is not left out for a shorter one
            other = [] if intent.via else planner.joined(here, legs, intent.destination, berth_nm)
            for run in outs[:1] or [legs]:
                other = other or planner.led_round(here, run, berth_nm, departing)
            if other:
                # from Morlaix to Brest by the common tracks is the Lizard and back
                ways = [found, _plan_of_legs(other)] if found else [_plan_of_legs(other)]
                return min(ways, key=lambda way: _sailed_m(here, way)), ""
        return (found, "") if found else (plan, crossing)

    def _way(
        self, planner: Planner, intent: Intent, departing: str, told: bool = False
    ) -> tuple[list[tuple[Any, ...]], str, list[Position]]:
        """The plan of an intent from where she is, the leg of it that crosses the land, "" for
        none, and the waters nearest her when she is over the land herself (`_nearest_waters`),
        to the first of which with a way from it she is sailed. No way found, a ship at sea near
        the port or the place she is bound for goes in by the plan as it was laid: over a corner
        of the land at far detail is a lesser harm than a ship who never comes in; but one who
        is `told` a way by marks is refused it, and may be told a better."""
        here = self.vessel.position
        plan, crossing = self._way_from(planner, intent, departing, here)
        waters = self._nearest_waters() if crossing else []
        for at in waters:
            out, over = self._way_from(planner, intent, departing, at)
            if not over:
                return [("to", at, plain_position(at)), *out], "", waters
        if crossing and not self._riding() and not (told and intent.via):
            port = planner._port(intent.destination) if intent.destination else None
            marks = [leg[1] for leg in plan if len(leg) > 1 and isinstance(leg[1], Position)]
            bound = port.outer_road.position if port is not None else marks[-1]
            if bearing_and_distance(here, bound)[1] <= NEAR_HER_PORT_NM * units.NAUTICAL_MILE:
                return plan, "", waters
        return plan, crossing, waters

    def _riding(self) -> bool:
        """Whether she rides at an anchor, by her state or her plan."""
        had = self.vessel.plan
        return self.state in ("at anchor", "in port") or bool(had and had[0][0] == "anchor")

    def _nearest_waters(self) -> list[Position]:
        """The waters nearest a ship who is over the dry land, by rings about her, the two of
        each ring with the most room; [] for one afloat or at her anchor. A far ship's boards,
        and the marks of her station, are read against no shore: a smack two hours on the seine
        ground in Gerrans Bay was on the land when her fishing ended, whence every way home
        crosses it. She is taken first to the water her passage can begin from."""
        chart, here = self.world.chart, self.vessel.position
        depth = None if chart is None or self._riding() else chart.depth_at(here)
        if depth is None or depth >= 0.0:
            return []
        out: list[Position] = []
        for miles in ASHORE_RINGS_NM:
            ring = [
                destination(here, 360.0 * i / WAY_BEARINGS, miles * units.NAUTICAL_MILE)
                for i in range(WAY_BEARINGS)
            ]
            wet = [q for q in ring if (chart.depth_at(q) or 0.0) >= NO_WAY_WATER_M]
            out += sorted(wet, key=lambda q: -_sea_room_m(chart, q))[:2]
            if len(out) >= ASHORE_WATERS:
                break
        return out

    def _out_by_the_track(
        self, planner: Planner, intent: Intent, departing: str, here: Position
    ) -> list[list[Leg]]:
        """The legs of a ship lying in a port's water as of one that sails from that port: its
        track to sea joined at the mark nearest her, or at one beyond it, each that she can lay
        for clear of the land; [] for none. A brig half a mile without Falmouth's outer road,
        bound for Brest, was sent straight, over Ushant's isles; and one in Brest's outer road
        was sent up the Goulet for the track's first mark, and refused."""
        port = planner.port_of_the_water(here)
        if port is None or port.id in (departing, intent.destination):
            return []
        try:
            legs = planner.legs_for(intent, here, port.id, self._berth_figures())
        except ValueError:
            return []
        legs = [leg for leg in legs if leg.kind != "out"]
        n = next((i for i, leg in enumerate(legs) if leg.port != port.id), len(legs))
        marks = [i for i in range(n) if legs[i].kind != "anchorage"]  # not in to come out
        near = min(marks, key=lambda i: bearing_and_distance(here, legs[i].position)[1], default=n)
        runs = [legs[i:] for i in range(near, n + 1) if legs[i:]]
        return [run for run in runs if not planner.crossing(here, run[:1])]

    def _by_a_nearer_berth(
        self, planner: Planner, plan: list[tuple[Any, ...]], here: Position
    ) -> list[Any]:
        """The plan with its first leg laid again round the land in its way by an offing she can
        have where she is, two fifths of what she has now, where that is less than the league
        her captain gives a headland; [] for none, or where it crosses the land. Under Ushant
        the league is on the other side of the isle, and the Fromveur a mile and a half wide."""
        room_nm = _sea_room_m(self.world.chart, here) / units.NAUTICAL_MILE
        offing = 0.4 * room_nm
        if not plan or plan[0][0] != "to" or not NEARER_BERTH_NM <= offing < OFFING_NM:
            return []
        cable_nm = units.CABLE / units.NAUTICAL_MILE
        marks = planner._round_headland(here, plan[0][1], offing, cable_nm)
        # a mark in so narrow a water is passed and not beaten back for: reached within its offing
        near_m = offing * units.NAUTICAL_MILE
        nearer = [("to", p, words, near_m) for words, p in marks] + plan
        from freesail.world.ships import land_crossing

        return nearer if marks and not land_crossing(self.world, here, nearer) else []

    def _off_and_on(self, planner: Planner, ashore: list[Position]) -> list[tuple[Any, ...]]:
        """Her place at sea while she wants a way: to and fro across the wind between two marks
        a league apart, which she lays on either tack, in the water she can best stand off to
        (`Planner.open_water`), or where she is when there is none better; the passage tried
        again from there every hour, and her place with it. Lying to she would drive a knot to
        leeward, over the land in time. One over the land already (`ashore`, the waters
        nearest her) stands off from the nearest of them."""
        here = ashore[0] if ashore else self.vessel.position
        wind = self.vessel._wind_at(self.world)[0]
        if ashore:
            self._business[WAY_ROOM] = 0.0  # none yet: she is not held where she is
        self._business.setdefault(WAY_ROOM, _sea_room_m(self.world.chart, here))
        planner.water_enough = self._water_enough
        a = planner.open_water(here, wind) or here
        marks = [a, planner.across_the_wind(a, wind)]
        marks = [*ashore[:1], *(q for q in marks if q is not None and q not in ashore[:1])]
        return [("to", q, plain_position(q)) for q in marks]

    def _water_enough(self, here: Position, at: Position) -> bool:
        """Whether the line from `here` to `at` has `NO_WAY_WATER_M` of water at the datum all
        along, or four fifths of what she has under her where that is less."""
        chart = self.world.chart
        depth = chart.depth_at(here)
        water = NO_WAY_WATER_M if depth is None else min(NO_WAY_WATER_M, 0.8 * depth)
        return chart.first_under(here, at, water) is None

    def _hold_the_offing(self) -> None:
        """The stream does not go by the line her place was read along (in the Fromveur it set
        the Naiad at six knots upon the rocks of Molene): when it has set her nearer the land
        than four fifths of the most water she has had since she stood off, or six miles, she
        goes no farther, and keeps the place where she is until the next trial."""
        room = _sea_room_m(self.world.chart, self.vessel.position)
        most = self._business[WAY_ROOM] = max(room, float(self._business[WAY_ROOM]))
        if room < min(0.8 * most, NO_WAY_OFFING_NM * units.NAUTICAL_MILE):
            here = self.vessel.position
            if len(self.vessel.plan) > 1 or self.vessel.plan[0][0] != "to":
                self.vessel.plan = [("to", here, plain_position(here))]
                self.vessel.cycle = True

    def _rest_of_her_plan(self, here: Position) -> list[tuple[Any, ...]]:
        """What is left of the plan on her body that keeps off the land from `here`:
        the fewest of its last legs, a mark to sail for the first of them; [] for none."""
        from freesail.world.ships import land_crossing

        had = list(self.vessel.plan)
        for k in range(len(had) - 1, -1, -1):
            if had[k][0] == "to" and not land_crossing(self.world, here, had[k:]):
                return had[k:]
        return []

    def refuses(self, words: str) -> str:
        """The leg of the plan that would cross the land were she given the intent `words`
        where she is, in the guard's words, or "" (carried fault 170): asked before a ship on
        the sea is told it, so that the one who tells her is refused as at her making and she
        keeps the intent and the plan she has. A free intent, or a way whose mark the chart has
        not got, is not this question's."""
        try:
            intent = read_intent(self.world, words)
            departing = self._departing if self._lying_at(self._departing) else ""
            planner = Planner(self.world)
            if getattr(getattr(self.vessel, "crew", None), "captain", None) is None:
                return self._way(planner, intent, departing, told=True)[1]
            # her captain aboard lays his own plan, without a far ship's ways round
            here = self.vessel.position
            legs = planner.legs_for(intent, here, departing, self._berth_figures())
            crossing = planner.crossing(here, legs, departing)
            outs = self._out_by_the_track(planner, intent, departing, here) if crossing else []
            return "" if any(not planner.crossing(here, run) for run in outs) else crossing
        except ValueError:
            return ""

    def _berth_figures(self) -> Any:
        """Her figures for a berth, from her ship file (`regimes.figures_of_file`), by
        which the planner reads whether the water where she lies is fit for her; None
        where she names no ship file."""
        return berth_figures_of(self.vessel)

    def _lying_at(self, port_id: str) -> bool:
        """Whether she lies within the port's reach (`Ports.in_port_at`)."""
        ports = getattr(self.world, "ports", None)
        if ports is None or not hasattr(ports, "in_port_at"):
            return True
        lying = ports.in_port_at(self.vessel.position)
        return lying is not None and lying.id == port_id

    def _weighed_from(
        self, legs: list[Leg], departing: str | None = None, intent: Intent | None = None
    ) -> list[Leg]:
        """The legs out of the port she weighs from. Every port's track to sea begins at its
        anchorage (the Havre's at the Little Road, beyond the port's reach of its Great
        Road): where she lies at it, it is where she is, not a mark to anchor at, and it is
        left out, it alone (a passage laid later, home to that port, anchors her there).
        Where it was the only anchorage of the legs, the destination's is laid at their end,
        as the planner lays it when the tracks give none (`Planner.legs_for`), so that she
        comes to in the port she is bound for and does not end her voyage off it."""
        departing = self._departing if departing is None else departing
        intent = self.intent if intent is None else intent
        first = legs[0] if legs else None
        if first is None or first.kind != "anchorage" or first.port != departing:
            return legs
        _, off = bearing_and_distance(self.vessel.position, first.position)
        if off / units.NAUTICAL_MILE > first.reached_nm:
            return legs
        out = legs[1:]
        if any(leg.kind == "anchorage" for leg in out):
            return out
        if intent is None or intent.kind in ("station", "fish"):
            return out
        port = Planner(self.world)._port(intent.destination)
        if port is not None:
            out.append(Leg(port.anchorage.name, port.anchorage.position, "anchorage", 0.5, port.id))
        return out

    def _station_mark(self) -> Position | None:
        if not self._stationed():
            return None
        place = _mark(self.world, self.intent.destination)
        if place is None:
            return None
        if self.intent.kind == "fish":
            return place[1]  # the ground itself (package 56; `Planner.legs_for`)
        return station_off(self.world, place[1], self.intent.radius_nm)

    def _on_station(self) -> bool:
        mark = self._station_mark()
        if mark is None or self.intent is None:
            return False
        _, d = bearing_and_distance(self.vessel.position, mark)
        return d / units.NAUTICAL_MILE <= self.intent.radius_nm * 2.0

    # -- the hooks the stimuli ask -----------------------------------------------------

    def _is_enemy(self, s: dict[str, Any]) -> bool:
        known = self._known_enemy(s)  # package 71: the shot, the private signal, the hail
        if known is not None:
            return known
        nation = s.get("nation")
        if not nation:
            return False
        nations = getattr(self.world, "nations", None)
        return bool(nations is not None and nations.at_war(str(nation), self.vessel.nation))

    def _enemy_within(self, p: Perception, within_nm: float) -> dict[str, Any] | None:
        # the far body takes the engaging transition (package 74, step 4; the design's §4.2:
        # before it the far fight was 70's measure run apart, and a far ship never engaged):
        # the same shape as the near captain's, for a ship with guns to fire
        from freesail.combat.far_action import ENABLED, has_guns

        if not ENABLED or not has_guns(self.vessel):
            return None
        return super()._enemy_within(p, within_nm)

    def _stranger_struck(self, s: dict[str, Any]) -> bool:
        v = self.world.vessels.get(str(s.get("id") or ""))
        return bool(v is not None and getattr(v, "struck", False))

    def _own_vessel_id(self) -> str:
        return str(self.vessel.id)

    def _enemy_struck(self, p: Perception) -> bool:
        # the far body has no battery: the nearest enemy within the breaking-off distance
        # struck is the mark struck (the far fight is 74's; `combat/far.py` the measure), by the
        # one answer (`relations.STRUCK`, the lead's readings of cda12ec9, (F2)): nobody's prize
        # yet, and struck to her or to no other who is there to take her
        from freesail.world import relations as R

        th = self.doctrine.threshold if self.doctrine is not None else (lambda k, v=None: v)
        for s in p.strangers:
            if s.get("estimate_m") is None:
                continue
            # the mark in hand struck counts whatever her colours say now (struck, she shows
            # none, and the lookout's nation of her is gone: package 74)
            mine = bool(self._stranger) and str(s.get("id") or "") == str(self._stranger)
            if not mine and not self._is_enemy(s):
                continue
            if float(s["estimate_m"]) / units.NAUTICAL_MILE > float(th("break_off_nm", 2.0)):
                continue
            if R.still(self.world, self.vessel, str(s.get("id") or ""), R.STRUCK):
                self._stranger = str(s.get("id") or "")  # the mark he takes possession of
                return True
        return False

    def _nearest_enemy(self, p: Perception, within_nm: float) -> dict[str, Any] | None:
        enemies = [
            s
            for s in p.strangers
            if self._is_enemy(s)
            and not self._spoken(s)
            and s.get("estimate_m") is not None
            and float(s["estimate_m"]) / units.NAUTICAL_MILE <= within_nm
        ]
        if not enemies:
            return None
        return min(enemies, key=lambda s: float(s["estimate_m"]))

    def _shelter_port(self, p: Perception) -> Any:
        ports = getattr(self.world, "ports", None)
        nations = getattr(self.world, "nations", None)
        if ports is None or not getattr(ports, "ports", None) or nations is None:
            return None
        d = self.doctrine
        reach = float(d.threshold("shelter_within_nm", 20)) if d else 20.0
        best = None
        for port in ports.ports.values():
            stance = nations.stance(
                port.nation,
                self.vessel.nation,
                port.closed_to,
                blockaded_by=getattr(port, "blockaded_by", None),
            )
            if stance in ("hostile", "closed"):
                continue
            _, dist = bearing_and_distance(self.vessel.position, port.outer_road.position)
            nm = dist / units.NAUTICAL_MILE
            if nm <= reach and (best is None or nm < best[1]):
                best = (port, nm)
        return best[0] if best else None

    def _ready_for_sea(self, p: Perception) -> bool:
        """In port her business is a wait (`IN_PORT_WAIT_S`), the tide taken to serve."""
        since = self._state_entered
        # a ship the world's business drew lying in port (package 43b) has had some hours of
        # her wait before the draw
        before = float(self._business.get("drawn_in_port_s", 0.0) or 0.0)
        return bool(p.in_port and since is not None and p.tick - since >= IN_PORT_WAIT_S - before)

    # -- the work of each state ---------------------------------------------------------

    def _work(self, p: Perception) -> None:
        state = self.state
        if state == "on passage":
            if self._stationed() and self._on_station():
                self._enter("keeping station")
        elif state == "keeping station" and self.intent is not None and self.intent.kind == "fish":
            self._fishing(p)
        elif state in ("investigating a stranger", "chasing"):
            if self._stranger is None or not any(
                s.get("id") == self._stranger for s in p.strangers
            ):
                near = self._nearest_stranger(p)
                self._stranger = near.get("id") if near else None
                self.vessel.plan = [("chase", self._stranger, HAIL_REACH_M)]
            self._spoken_if_within_hail(p)
        elif state == "evading":
            enemy = self._overmatched(p, 1e9) or self._nearest_enemy(p, 1e9)
            if enemy is not None:
                self._stranger = enemy.get("id")
                self.vessel.plan = [("away", self._stranger)]
        elif state == "engaging" and self._business.get(PASSAGE_HELD):
            # gone engaging from a plan state alone (package 75); package 74's road from a
            # detour keeps the chase leg of the mark it entered with, as it did
            self._take_mark(p)
        elif state == "at anchor":
            # the hour at anchor counted from her coming to it, or from a weigh that left her
            # riding there still (a plan that anchors her where she lies is not laid again
            # every minute of the day)
            entered = self._state_entered or 0
            weighed = int(self._business.get(WEIGHED, 0))
            # the weighs that left her riding here, counted afresh when she comes to anew
            tries = int(self._business.get(WEIGH_TRIES, 0)) if weighed >= entered else 0
            wait = min(AT_ANCHOR_LEAST_S * 2**tries, AT_ANCHOR_MOST_S)
            clear = p.visibility not in ("a mile", "a cable")
            if clear and p.daylight == "day" and p.tick - max(entered, weighed) >= wait:
                if self._weigh():
                    self._business[WEIGHED] = p.tick
                    self._business[WEIGH_TRIES] = tries + 1
        elif state == "in port":
            self._in_port(p)

    def _engaging_mark(self, p: Perception) -> dict[str, Any] | None:
        """The enemy engaged, as the near captain's `Captain._mark` takes theirs (package 75, the
        lead's ruling (2) of 2026-11-13): the mark in hand while she is in sight and still a mark
        (`_may_fight`, the one answer: the lead's readings of cda12ec9, (F2)), else the nearest
        enemy within the breaking-off distance, which is the one the `enemy in range` stimulus
        read when she goes engaging from a plan state with no mark in hand."""
        th = self.doctrine.threshold if self.doctrine is not None else (lambda k, v=None: v)
        if self._stranger is not None:
            for s in p.strangers:
                if s.get("id") == self._stranger and s.get("estimate_m") is not None:
                    if self._may_fight(s):
                        return s
                    break
        return self._enemy_within(p, float(th("break_off_nm", 2.0)))

    def _take_mark(self, p: Perception) -> None:
        """Engaging, a mark kept in hand as chasing keeps its stranger (package 75, the lead's
        ruling (2) of 2026-11-13): none in hand or the mark lost from sight, the nearest enemy
        within the breaking-off distance is taken (`_engaging_mark`) and the chase leg laid to
        her at the doctrine's range; with none in sight the mark in hand is kept while she is
        on the sea and still a mark, the leg following her until `enemy out of range` ends the
        action; with no mark at all (none on the sea, or the one in hand no longer a mark by the
        one answer, `relations.MARK`: struck, taken, of her own side; the lead's readings of
        cda12ec9, (F2)) she lies to where she is, so that no chase of nobody is laid
        (`Vessel.tick` drops such a leg and, the plan empty, takes her from the sea), nor a chase
        of another's prize. On the road from a plan state alone (`PASSAGE_HELD`, the review's
        mends): her passage is held and taken up when the action ends."""
        from freesail.combat.far_action import engage_range_m
        from freesail.world import relations as R

        mark = self._engaging_mark(p)
        sid = mark.get("id") if mark is not None else self._stranger
        if mark is None and not R.still(
            self.world, self.vessel, str(sid or ""), R.MARK, judge=self
        ):
            self._stranger = None
            if self.vessel.plan[:1] != [("lie_to", math.inf)]:
                self.vessel.plan = [("lie_to", math.inf)]
            return
        if sid != self._stranger:
            self._stranger = sid
            self.vessel.plan = [("chase", sid, engage_range_m(self))]

    def _fishing(self, p: Perception) -> None:
        """The fishing trip (package 43b): the hours of the intent worked on the ground, the
        time kept across a detour (a gale, a stranger run from), then home to the port she
        sailed from, where she goes in and is gone from the sea (`_in_port`)."""
        intent = self.intent
        assert intent is not None
        from freesail.world import fishing

        b = self._business
        last = b.get("fishing_tick")
        step = 0.0 if last is None else float(p.tick - int(last))
        b["fishing_s"] = float(b.get("fishing_s", 0.0)) + step
        b["fishing_tick"] = p.tick
        # package 56: her gear worked on the ground by the same evolutions' times and the
        # same catch function as the player's (truth 106), the take struck below
        if step > 0.0:
            fishing.far_work(self.world, self.vessel, step)
        if b["fishing_s"] < float(intent.hours or 0.0) * 3600.0:
            return
        fishing.trip_done_far(self.world, self.vessel)
        home = intent.origin
        port = getattr(self.world, "ports", None)
        found = port.find(home) if port is not None and getattr(port, "ports", None) else None
        name = found.name if found is not None else home
        self.set_intent(f"run home to {name}")
        self.role = "fisherman"
        self.doctrine = load_doctrine("fisherman")
        self._enter("on passage")

    def _nearest_stranger(self, p: Perception) -> dict[str, Any] | None:
        # package 136 (the lead's item 6): a man of war in doubt of a force that would
        # overmatch her is not the stranger she closes
        items = [s for s in self._unspoken(p) if not self._doubt_overmatching(s, p)]
        if not items:
            return None
        return min(items, key=lambda s: s.get("estimate_m") or math.inf)

    def _spoken_if_within_hail(self, p: Perception) -> None:
        """Within hail of the stranger in hand she speaks her (`stranger spoken` next
        minute): a sail spoken is a stranger no more, for both captains (the other's
        brain is told, when she has one)."""
        for s in p.strangers:
            if s.get("id") != self._stranger or s.get("estimate_m") is None:
                continue
            if float(s["estimate_m"]) <= HAIL_REACH_M:
                self.speak(str(s["id"]))

    def speak(self, other_id: str) -> None:
        """A sail spoken by this captain, and he by her."""
        if other_id in self.spoken_ids:
            return
        self.spoken_ids.add(other_id)
        vessels = self.world.vessels
        other = vessels.get(other_id)
        brain = getattr(other, "brain", None) if other is not None else None
        if brain is not None:
            brain.spoken_ids.add(self.vessel.id)
            # the standard exchange between two rules captains (package 71, spec M7 §4):
            # each reads the other's nation from his answer (a liar's words believed)
            from freesail.world import hail as H
            from freesail.world import signalling

            nations = getattr(self.world, "nations", None)
            words = H.exchange_words(self.world, self.vessel, other)
            answers = [w for w in words.split("'") if w.strip()]
            theirs = answers[1] if len(answers) > 1 else ""
            mine = answers[3] if len(answers) > 3 else ""
            n_theirs = H.nation_in_words(nations, theirs)
            n_mine = H.nation_in_words(nations, mine)
            if n_theirs and nations is not None:
                signalling.recognise(
                    self,
                    other_id,
                    n_theirs,
                    "the hail",
                    nations.at_war(n_theirs, str(self.vessel.nation)),
                )
            if n_mine and nations is not None:
                signalling.recognise(
                    brain,
                    str(self.vessel.id),
                    n_mine,
                    "the hail",
                    nations.at_war(n_mine, str(other.nation)),
                )
            self._exchange = words
        if other_id != players_id(self.world) and hasattr(vessels, "spoke"):
            vessels.spoke(self.vessel, other_id)

    def _weigh(self) -> bool:
        """Under way again from an anchorage: the plan taken up (`under way` fires next).
        Returns whether her passage was laid afresh for it (no plan saved to take up)."""
        v = self.vessel
        if v.saved_plan is not None:
            v.plan = list(v.saved_plan)
            v.saved_plan = None
        else:
            v.plan = []
        laid = not v.plan
        if laid:
            self.planned = False
            self._plan()
        v.tack = 0.0
        return laid

    def _in_port(self, p: Perception) -> None:
        """The business in port: the voyage's end (a passage, a letter or a run home
        done, she has gone in and is gone from the sea), a cargo bought or sold by the
        wait, and under way again when ready."""
        if self.intent is None:
            return
        port = p.in_port
        if self.intent.kind in ("passage", "home", "letter") and port == self.intent.destination:
            if self.role == "fisherman":
                self._land_the_catch(port)
            self.intent.done = True
            self.vessel.done = True
            return
        if self.intent.kind == "trade" and port == self.intent.destination:
            if self._ready_for_sea(p):
                from freesail.world.business import transact

                if transact(self.world, self, port):
                    # package 84, step 4 (the owner's decision 5): her cargo sold, a return
                    # cargo bought, and she sails again by her new intent's plan
                    self._departing = port
                    self._plan()
                    self.vessel.tack = 0.0
                    self._enter("on passage")
                    return
                self.intent.done = True
                self.vessel.done = True
            return
        if self._ready_for_sea(p):
            self._departing = port
            self.planned = False
            self.vessel.saved_plan = None
            self._plan()
            self.vessel.tack = 0.0

    def _land_the_catch(self, port_id: str) -> None:
        """The fisherman home (package 56): her catch sold at her port's fish quay at the
        player's price (`fishing.land_far`), the sale in the business's record."""
        from freesail.world import fishing

        ports = getattr(self.world, "ports", None)
        port = ports.ports.get(port_id) if ports is not None else None
        if port is None:
            return
        record = fishing.land_far(self.world, self.vessel, port)
        business = getattr(self.world, "business", None)
        if record is None or business is None:
            return
        for d in business.drawn:
            if d.id == self.vessel.id:
                tons = sum(record["sold"].values())
                d.landed = f"{tons:.1f} tons sold at {port.name} for £{record['pounds']:.0f}" + (
                    f", {sum(record['spoiled'].values()):.1f} spoiled" if record["spoiled"] else ""
                )

    # -- an order over his head (spec M7b §3; package 62) ------------------------------

    # the director's order he holds by: {order, until, plan, saved, sail_order}, the plan as
    # it stood before the first of them; None when he sails by his own judgement (a class
    # default, so that a checkpoint from before loads with none)
    over_head: dict[str, Any] | None = None

    def over_his_head(
        self,
        order: str,
        until: int,
        stash: tuple[list[Any], list[Any] | None, str],
        event: str = "",
    ) -> None:
        """An order of the far shape's given to her as his own by the director's hand: he
        is told it came over his head, so that he holds by it until `until` (or the
        director's next order to her, which sets it again) and does not fight it with his
        own judgement, his plan as it stood before the first of them kept to be taken up
        again (`take_up_again`)."""
        held = self.over_head
        if held is None:
            plan, saved, sail_order = stash
            self.over_head = {
                "order": order,
                "until": int(until),
                "plan": list(plan),
                "saved": None if saved is None else list(saved),
                "sail_order": sail_order,
            }
            if event:
                self.over_head["event"] = event  # the hold named (package 66)
        else:
            held["order"], held["until"] = order, int(until)
            if event:
                held["event"] = event
            else:
                held.pop("event", None)

    def take_up_again(self) -> None:
        """The glass out (or `carry on`): his plan as it stood before the director's order
        laid on the far body again, his sail his own, and his judgement given from this
        minute; said in her log."""
        held = self.over_head
        if held is None:
            return
        self.over_head = None
        v = self.vessel
        v.plan = list(held.get("plan") or [])
        saved = held.get("saved")
        v.saved_plan = None if saved is None else list(saved)
        v.sail_order = str(held.get("sail_order") or "")
        v.lying_to_s = 0.0
        v.tack = 0.0
        if not v.plan and self.intent is not None and not self.intent.done:
            self.planned = False
            self._plan()
        self.last_judged = self.world.clock.tick
        from freesail.world.crews import her_log

        her_log(
            self.world,
            v,
            f"The captain takes up his plan again ({self.intent.words if self.intent else ''}).",
        )

    # -- across the crewed promotion (spec M6 §19, §20) --------------------------------

    def fold_in(self, captain: Captain) -> None:
        """The brain's state carried into the near body's `Captain` at the promotion:
        the intent and the role, the state (whose book the near captain loads), the
        stranger in hand, the sails spoken, the trend's memory."""
        captain.intent = self.intent
        captain.intent_words = self.intent_words
        captain.error = ""  # her World read a free intent's words, and refused them
        captain.role = self.role
        own = str(getattr(self.vessel, "role", "") or "")
        if own:
            # package 75 (Build-Ships.md §8.1): her scenario's role, which her captain takes
            # again when his intent is changed (`Captain.set_intent`); unset without one, so
            # that his checkpoint is as before
            captain.scenario_role = own
        first = sub_type_role(self.vessel)
        if first:
            # package 75 (SW-4's reviews): a sub-type's first role, which her captain takes
            # again where a new intent's kind names none (`captains.role_for`), as her far
            # brain does; unset for every other ship, so that its checkpoint is as before
            captain.sub_type_role = first
        captain.doctrine = self.doctrine
        captain.trend = self.trend
        captain._wind_log = list(self._wind_log)
        captain._gale_over_since = self._gale_over_since
        captain._stranger = self._stranger
        captain.spoken_ids = set(self.spoken_ids)
        captain.recognised = dict(self.recognised)  # package 71
        captain.pirates = set(self.pirates)
        captain.given_up = set(self.given_up)
        captain.last_judged = -1
        held = getattr(self, "over_head", None)
        if held is not None and self.world.clock.tick < int(held["until"]):
            # an order over his head carried across (package 62): the near captain holds by
            # it for the rest of its glass, then takes her up from where she is
            self.over_head = None
            # the parent's tick into her World's own, which counts from her promotion
            left = int(held["until"]) - int(self.world.clock.tick)
            captain.over_head_until = int(captain.world.clock.tick) + left
            captain.over_head_order = str(held.get("order") or "")
            captain.over_head_event = str(held.get("event") or "")
            plan = self.vessel.plan
            if plan and plan[0][0] == "lie_to":
                # the far body lay to by his order: the near body heaves to by it, his words
                # the first of her new log's
                from freesail.world.captains import actor_for

                captain.world.submit(
                    "heave to",
                    actor=actor_for(self.state or "on passage"),
                    said="By the captain: heaving to",
                )
            return
        self.over_head = None
        if self.state is not None and self.state not in ("in distress",):
            captain._enter(self.state)

    def fold_back(self, captain: Captain) -> None:
        """The near body's state folded back into the brain at the demotion."""
        self.intent = captain.intent
        self.trend = captain.trend
        self._wind_log = list(captain._wind_log)
        self._gale_over_since = captain._gale_over_since
        self._stranger = captain._stranger
        self.spoken_ids |= set(getattr(captain, "spoken_ids", set()))
        self.recognised.update(getattr(captain, "recognised", {}) or {})  # package 71
        self.pirates |= set(getattr(captain, "pirates", set()) or set())
        self.given_up |= set(getattr(captain, "given_up", set()) or set())
        state = captain.state or "on passage"
        if state in ("beating", "in distress"):
            state = "on passage"
        self.planned = False
        self.vessel.saved_plan = None
        # a passage held from before the promotion (package 75) is laid afresh by the plan
        self._business.pop(PASSAGE_HELD, None)
        self.state = None
        self.last_judged = -1
        self._enter(state)
        near_until = getattr(captain, "over_head_until", None)
        near_world = getattr(captain, "world", None)
        left = None
        if near_until is not None and near_world is not None:
            # her World's own tick (it counts from her promotion) into the parent's
            left = int(near_until) - int(near_world.clock.tick)
        if left is not None and left > 0:
            # an order over his head carried back (package 62): the plan just laid kept to be
            # taken up when the glass is out, the far body lying to if the near one was
            until = int(self.world.clock.tick) + left
            v = self.vessel
            stash = (list(v.plan), None if v.saved_plan is None else list(v.saved_plan), "")
            readings = getattr(getattr(captain, "world", None), "readings", None)
            manoeuvre = str(readings.value("manoeuvre_in_hand") or "") if readings else ""
            if manoeuvre in ("hove to", "heaving to"):
                v.plan = [("lie_to", math.inf)]
            self.over_his_head(
                str(getattr(captain, "over_head_order", "") or ""),
                until,
                stash,
                event=str(getattr(captain, "over_head_event", "") or ""),
            )


def _hold_event_came(world: Any, vessel: Any, event: str) -> bool:
    from freesail.world.crews import hold_event_came

    return hold_event_came(world, vessel, event)


# Within hail, in metres (`ships.HAIL_NM`, four cables), the distance a chase or an
# investigation closes to and speaks her at.
HAIL_REACH_M = 0.4 * units.NAUTICAL_MILE


def resolve_state(vessel: Any, state: str, brain: FarCaptain | None = None) -> bool:
    """The state machine's state resolved into a far-detail plan on a vessel of
    `freesail.world.ships` (one brain, two bodies). Without a brain (package 40's
    interface): `hove to for weather` is no way, she lies to until told otherwise; `on
    passage` is her goal's plan, kept; the rest are refused (False) so that no body is
    moved by a state it cannot resolve. With a brain (package 43) every state resolves:
    the plan states (on passage, beating, keeping station) take up the intent's plan or
    the station's square; a detour (hove to, investigating, chasing, evading, running
    for shelter, at anchor) saves the plan and lays its own (no way; a chase of the
    stranger in hand to hailing distance; a course away from her; the nearest open road
    and the anchor; the anchor where she is); in port she lies at anchor; in distress she
    lies to; engaging, a chase of her mark to the doctrine's range (package 74), the mark the
    stimulus read taken where none is in hand (package 75), and with none at all she lies to;
    gone engaging from a plan state, her plan is held and taken up at the next plan state, the
    detours of the action between saving nothing over it (package 75, `PASSAGE_HELD`).
    Returns whether the state was resolved."""
    if state not in STATES:
        raise ValueError(f"'{state}' is no state of the machine.")
    if brain is None:
        if state not in FAR_DETAIL_STATES:
            return False
        if state == "in company":
            # package 72: a member with no brain keeps her station in her set; the station
            # leg is the set's to lay (`squadrons._lay_station_leg`), and is kept here
            vessel.lying_to_s = 0.0
        elif state == "hove to for weather":
            if vessel.state != state:
                vessel.saved_plan = list(vessel.plan)
                vessel.plan = [("lie_to", math.inf)]
        elif state == "on passage":
            if (
                vessel.state == "hove to for weather"
                and getattr(vessel, "saved_plan", None) is not None
            ):
                vessel.plan = list(vessel.saved_plan)
                vessel.saved_plan = None
                vessel.lying_to_s = 0.0
        vessel.state = state
        return True
    was = vessel.state
    business = brain._business
    if state in _DETOUR_STATES and was not in _DETOUR_STATES and not business.get(PASSAGE_HELD):
        vessel.saved_plan = list(vessel.plan)
    if state in _PLAN_STATES:
        # package 75 (the review's mends): the passage held when she went engaging from a plan
        # state is taken up as a detour's plan is, whatever the state she leaves for it
        held = bool(business.pop(PASSAGE_HELD, False))
        if (was in _DETOUR_STATES or held) and vessel.saved_plan is not None:
            vessel.plan = list(vessel.saved_plan)
            vessel.saved_plan = None
            vessel.lying_to_s = 0.0
        if state == "in company":
            # package 72 (spec M7 §21): her station in her set, the station leg; her own
            # intent's legs are the commander's business
            sets = getattr(brain.world, "squadrons", None)
            sq = sets.of(vessel.id) if sets is not None else None
            vessel.plan = [("station", sq.id)] if sq is not None else list(vessel.plan)
            vessel.cycle = False
            vessel.saved_plan = None
            vessel.lying_to_s = 0.0
        elif state == "keeping station":
            mark = brain._station_mark()
            if mark is not None and brain.intent is not None:
                vessel.plan = _station_square(mark, brain.intent.radius_nm)
                vessel.cycle = True
        elif (
            vessel.cycle
            and brain.intent is not None
            and brain.intent.kind != "station"
            and NO_WAY not in brain._business  # she stands off and on for want of a way
        ):
            vessel.cycle = False
    elif state == "hove to for weather":
        vessel.plan = [("lie_to", math.inf)]
    elif state in ("investigating a stranger", "chasing", "taking possession"):
        # `taking possession` (package 74): the struck mark closed to hailing distance, where
        # the far possession is taken (`prizes.far_minute`)
        vessel.plan = [("chase", brain._stranger, HAIL_REACH_M)]
    elif state == "evading":
        vessel.plan = [("away", brain._stranger)]
    elif state == "running for shelter":
        port = brain._shelter_port(perceive_vessel(brain.world, vessel, brain))
        if port is None:
            vessel.plan = [("lie_to", math.inf)]
        else:
            vessel.plan = [
                ("to", port.outer_road.position, port.outer_road.name),
                ("anchor", port.id),
            ]
    elif state in ("at anchor", "in port"):
        if not vessel.plan or vessel.plan[0][0] != "anchor":
            vessel.plan = [("anchor", "")]
    elif state == "engaging":
        # package 74, step 4 (the design's §4.2): a chase leg to the mark at the doctrine's
        # engaging range (the nation's habit over the file), kept once reached; the rounds
        # are `combat/far_action.py`'s once a minute
        from freesail.combat.far_action import engage_range_m

        if was in _PLAN_STATES:
            # package 75 (the review's mends of the lead's notes of 12 and 13 November): gone
            # engaging from a plan state, her plan is held for the action's end, as a detour's
            # is, and her mark kept in hand each minute (`PASSAGE_HELD`)
            vessel.saved_plan = list(vessel.plan)
            business[PASSAGE_HELD] = True
        if brain._stranger is None:
            # package 75 (the lead's ruling (2) of 2026-11-13): gone engaging from a plan
            # state (the books' `enemy in range` rows from on passage, beating, keeping station
            # and in company), she has no mark in hand, and a chase of nobody was dropped by
            # the body and took her from the sea (package 74's a4944b87): she takes the mark
            # the stimulus read, as the near captain's `_mark` takes theirs (`_take_mark`)
            brain._take_mark(perceive_vessel(brain.world, vessel, brain))
        else:
            vessel.plan = [("chase", brain._stranger, engage_range_m(brain))]
    elif state in ("in distress", "struck"):
        vessel.plan = [("lie_to", math.inf)]
    vessel.tack = 0.0
    vessel.state = state
    return True
