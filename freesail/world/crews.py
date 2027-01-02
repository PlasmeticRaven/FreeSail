"""The crewed promotion (package 43; spec M6 §19 and §20; M5 §25's seam filled), and the
hulls of the one world (package 84; `docs/design/Design-OneWorld.md`, its postscripts
"As built").

Within `CREWED_NM` of the centre (the followed hull, the player's ship until `follow` names
another) a far-detail vessel with a brain becomes **a full part-and-crew ship from her
file**: a `Hull` of the one World (`hulls.Hull`; `make_hull`, `adopt_hull`) with her hull
and rig under the same physics, her company mustered, her stations bound, her own account,
lookout, log, streams and book, and her rules-based captain (`captains.Captain`) giving his
orders through the same channel as the player's, his state folded in from the far brain
(`brains.FarCaptain.fold_in`). `CrewedWorld` is the builder of a hull's fields and the
unpickler's name for a checkpoint of before, a World no longer kept. Beyond
`CREWED_DEMOTE_NM` she is demoted: she sleeps (`demote`), her physics off, her state folded
back into the far body and the brain, her damage summed into the far body's record, her
company, stores, parts and log kept whole, her minute `far_tick`'s; near again she wakes
without being remade (`_to_full`). A hard cap (`CREWED_CAP`) holds the number of hulls
awake, in the cap's order: a ship in dealings with the player (a chase, a hail, within the
last glass), then a hull with a stationed person, then the nearest; a hull at anchor or in
port is awake like any other; the hysteresis of two miles keeps a ship at the edge from
flapping between bodies; the player's own hull is awake always. The figures are the
measurement's (docs/dev/TuningNotes.md, package 43 and package 84's steps: a hull awake
costs what the player's frigate costs, the physics of her sails four substeps a tick; a
sleeping hull a thirty-seventh of the pace).

**One brain, two bodies**: the promotion changes the body only. A hull shares the World's
chart, tide table and weather (her wind follows the systems at her own place on the plane,
`World._follow_weather` with her current; the sky and the visibility are the followed
hull's at the ship, as the brief wants the same visibility the player's lookout has), and
sees the other sail and the player's ship through her view of the sea (`HullView`: the
sea's vessels but her own body, the player's ship a vessel of the sea among them), so that
her lookout hails the player as the player's hails her. Her log is her own, and nothing of
her promotion is a line of the player's log: the player's lookout sees a sail that is the
same sail, which is the design point held hardest (spec M6 §4).

The port's business of a sleeping hull (the pilot, the boat, the market, her people's moves
ashore) runs in her far tick by her own dealings (`Dealings`, package 84's step 4), and the
world's business is the ports' (43b).

**The director's hand** (spec M7b §3; package 62; `hand`): an order of a ship's own grammar
given to her captain's station as his own, by the world order `ship "X": order ...`.
Crewed, through her World as his order under his rules' actor; at far detail through the
far shape's orders (`far_order` on the far body, or `submit_far` where a station keeps her
World in the far shape); her log says it as his, a far body with no World keeping the line
in her short story (`Vessel.story`). Her captain holds by it a glass (`HAND_HOLD_S`) or
until the next order to her, then sails by his intent again; `ask_crewed` makes a far ship
within the range a crewed one first, the cap and its order unchanged.
"""

from __future__ import annotations

import math
import re
import zlib
from dataclasses import replace
from typing import Any

from freesail import units
from freesail.core.events import Severity
from freesail.core.world import Scenario, World
from freesail.world.geo import Position, bearing_and_distance
from freesail.world.hulls import Hull

__all__ = [
    "Hull",
    "CREWED_CAP",
    "CREWED_DEMOTE_NM",
    "crewed_settings_of",
    "give_crewed",
    "ship_opened",
    "set_crewed",
    "settings",
    "CREWED_FLOOR_TICKS_S",
    "CREWED_NM",
    "DEALING_S",
    "CrewView",
    "CrewedWorld",
    "HAND_HOLD_S",
    "ask_crewed",
    "captain_held_by",
    "crewed",
    "hand",
    "her_log",
    "demote",
    "promote",
    "switch",
]

# The promotion range and its hysteresis (package 43, from the measurement; spec M6 §19):
# promoted within four miles of the centre, where the tops make out her rig and read her
# sails' state (`ships.RIG_MADE_OUT_NM`), demoted beyond six, half an hour's sailing
# apart at four knots so that a ship at the edge does not flap; judgement on the
# measurement's cost of a crewed ship (docs/dev/TuningNotes.md, package 43).
CREWED_NM = 4.0
CREWED_DEMOTE_NM = 6.0
# The cap: three crewed ships beside the player's. Measured on the build machine: a crewed
# ship costs what the frigate costs (the sails' physics), the frigate alone 560 ticks a
# second quiet, with three crewed about 140, twice the sixty the owner plays at and four
# times it on his machine; twelve would be near fifty (docs/dev/TuningNotes.md, package
# 43). The floor the pace truth of §19 asserts with the cap full (`CREWED_FLOOR_TICKS_S`):
# the sixty times the owner plays at, on the build machine, half the figure measured.
CREWED_CAP = 3
CREWED_FLOOR_TICKS_S = 60.0
# A hull whose captain a model holds through a door is held over the cap (package 82b,
# item 4; `Design-DoorAndVisitor.md` §5): ranked with the dealings, and up to this many such
# hulls left out of the cap's count, so that a model at a captain's station within the range
# is not put to sleep to make room for the rules' ships (judgement, from the owner's "four or
# five" sail in company; the pace of a convoy with four held hulls in docs/dev/TuningNotes.md).
# A cap of nought (`crewed: {cap: 0}`, nobody promoted) has no allowance over it.
HELD_OVER_CAP = 2
# A dealing with the player (a chase, a hail) counts for a glass (judgement).
DEALING_S = 1800
# The doubt of a crewed vessel's own account at her promotion: half a mile (judgement:
# her master has kept his reckoning as the player's has, and the far body gave no error).
PROMOTION_ACCOUNT_SIGMA_NM = 0.5
# The states a crewed vessel is demoted in, and a far one not promoted in: the port's
# business is not the crewed body's (see the module's head).
# Retired at package 84, step 7 (the owner's decision 6, the design's 5.2): a hull at anchor
# or in port may be awake under the cap's order (a third of the cost of one under way; a
# stationed hull in port at full detail is what the tender's game wants; the pilot cutter
# sent for her steers for her hull since the dealings are per hull). Kept, empty, for the
# rule's one place, as `FAR_ONLY_ROLES` is.
_NOT_CREWED_STATES: frozenset[str] = frozenset()
# The roles never crewed: none since package 56 (spec M7b §21a; the owner, 2026-10-17:
# "the crewed promotion includes the fishermen"). Package 43b kept the fisherman of the
# world's business at far detail only; a fishing vessel near the player is now promoted
# like any other, the cap's order unchanged, and fishes at full detail by the same
# evolutions under her rules-based captain (`world.fishing.captain_work`). The name is
# kept, empty, for the rule's one place.
FAR_ONLY_ROLES: frozenset[str] = frozenset()


class HullView:
    """The other sail as a hull sees them (package 84, step 6; `CrewView` before it): the
    sea's vessels but her own body, and the player's ship as a vessel
    (`Vessels.player_shadow`); nothing is moved from here (the World moves them), and a
    vessel added here (a pilot's boat sent off for her) goes to the sea."""

    def __init__(self, hull: Any, game: Any) -> None:
        self.hull = hull
        # the game's World, held from the build (a hull is built in a World of her own,
        # `CrewedWorld`, whose sea would be this view), so that the sea and the player's
        # shadow are the game's whichever hull is current
        self.game = game
        self.serial = 0

    @property
    def sea(self) -> Any:
        """The sea's `Vessels`, the game's."""
        game = self.__dict__.get("game")
        return (game if game is not None else self.hull.world).sea_vessels

    @property
    def vessels(self) -> list[Any]:
        # the sea but her own body; the player's ship is a vessel of it (step 7), last
        own = self.hull.vessel
        return [v for v in self.sea.vessels if v is not own and not v.done]

    def active(self) -> list[Any]:
        return list(self.vessels)

    def get(self, vessel_id: str) -> Any:
        for v in self.vessels:
            if v.id == vessel_id:
                return v
        return None

    def find(self, words: str) -> Any:
        from freesail.world.ships import answers_to

        key = " ".join(str(words).lower().split()).removeprefix("the ")
        for v in self.vessels:
            if answers_to(v, key):
                return v
        return None

    def add(self, vessel: Any) -> Any:
        return self.sea.add(vessel)

    def player_shadow(self, world: Any = None) -> Any:
        return self.sea.player_shadow(self.__dict__.get("game") or self.hull.world)

    def tick(self, world: Any, dt: float = 60.0) -> list[tuple[Any, ...]]:
        return []

    def tick_near(self, world: Any, dt: float = 1.0) -> list[tuple[Any, ...]]:
        return []

    def in_sight(
        self,
        pos: Position,
        height_of_eye_m: float,
        visibility_nm: Any,
        daylight: str,
        viewer: Any = None,
    ):
        from freesail.world.ships import Vessels

        view = Vessels.__new__(Vessels)
        view.world = self.hull
        view.vessels = self.vessels  # her own body already left out
        return Vessels.in_sight(view, pos, height_of_eye_m, visibility_nm, daylight, viewer)

    # the one rule of sight (package 154), asked of this view as of the sea it is a view of: a far
    # ship's brain asks it of the hull followed (`Hull.parent`), who has a view and not the sea
    # itself when she is not the game's first

    def look_for(self, world: Any, pos: Any, eye_m: float, o: Any) -> str:
        return self.sea.look_for(world, pos, eye_m, o)

    def shut_in(self, world: Any, pos: Any, eye_m: float, vessel_id: str) -> bool:
        return self.sea.shut_in(world, pos, eye_m, vessel_id)

    def to_dict(self) -> list[dict[str, Any]]:
        return []


CrewView = HullView  # the name a checkpoint of before step 6 pickled


class CrewedWorld(World):
    """The builder of a hull's fields (package 84, step 6; before it a vessel's own World
    while she was promoted): her ship from her file at her truth, her company, her
    stations, her captain with the brain's intent and state, made by the World's own
    constructor with `parent` and `vessel` set, and then adopted into the one World as a
    `Hull` (`make_hull`, `adopt_hull`), this World discarded. Kept under its name for the
    unpickler: a checkpoint of before step 6 holds one on each crewed vessel, which
    `World._adopt_old_crews` converts the same way."""

    # whether the far body rode at anchor at the last far tick (package 84, step 4): the
    # anchor by the plan's own end said once; a class default, as a checkpoint from before
    _far_anchored: bool = False

    def __init__(self, parent: World, vessel: Any) -> None:
        from freesail.api.session import attach_crew, make_ship

        self.parent = parent
        self.vessel = vessel
        self.shape = "full"
        self.clock = parent.clock  # the one clock (step 6): her ticks are the game's
        sc = _crew_scenario(parent, vessel)
        seed = (int(parent.seed) * 1009 + zlib.crc32(str(vessel.id).encode("utf-8"))) % (2**31)
        ship = make_ship(vessel.ship_file, sc)
        ship.name = vessel.name  # her own name over her file's (package 70: two cutters in a log)
        super().__init__(seed=seed, scenario=sc, ship=ship)
        attach_crew(self)
        # package 71: her signal locker is her far body's (one object: the colours she
        # shows, the hoists flying, her lights), so that nothing is mirrored
        from freesail.world.signals import vessel_locker

        self.ship.extra["signals"] = vessel_locker(vessel)
        self.vessels = HullView(self.own, parent)  # her view of the game's sail
        if getattr(self.ship, "extra", None) is not None:
            self.ship.extra["vessels_view"] = True
        self.conditions = parent.conditions
        _set_sail(self, vessel.sail_state)
        # a fishing vessel's fishery is one object for her two bodies (package 56): the
        # gear in the water and the catch the far body had, or this World's made from her
        # file given to the far body
        shared = getattr(vessel, "fishing", None)
        if shared is not None:
            self.fishery = shared
        elif getattr(self, "fishery", None) is not None:
            vessel.fishing = self.fishery
        if getattr(self, "fishery", None) is not None:
            from freesail.world.fishing import rig_gear_drag

            rig_gear_drag(self, self.fishery)
        if self.navigation is not None and self.position is not None:
            self.navigation.reckoning.set_position(
                self.position, self.clock.tick, sigma_nm=PROMOTION_ACCOUNT_SIGMA_NM
            )
        brain = vessel.brain
        if brain is not None:
            self.captain.intent_words = brain.intent_words
            brain.fold_in(self.captain)
        self.record(
            Severity.ROUTINE,
            "crew.promoted",
            f"{vessel.name} at full detail: her company mustered, her captain "
            f"{self.captain.name} in command ({self.captain.state or 'on passage'}).",
            data={"id": vessel.id, "state": self.captain.state},
        )


def _crew_scenario(parent: World, vessel: Any) -> Scenario:
    """The scenario of a crewed vessel's World: the parent's chart, start and weather
    script, her own position, heading and way, her nation; no systems of her own (the
    parent's are followed), no sky, no sea, no glass, no ports (see the head), no ships."""
    ps = parent.scenario
    wind_from, wind_ms = vessel._wind_at(parent)
    sc = replace(
        ps,
        name=f"{ps.name}: {vessel.name} at full detail",
        start_time=parent.clock.ship_time,
        wind_from_deg=float(wind_from),
        wind_speed_kn=units.ms_to_knots(float(wind_ms)),
        ship_x=0.0,
        ship_y=0.0,
        ship_heading_deg=float(vessel.heading_deg),
        ship_speed_kn=float(vessel.speed_kn),
        position=vessel.position.to_dict(),
        systems=[],
        climatology=False,
        background={},
        glass=False,
        sea=False,
        sky=None,
        chronometer=None,
        current=None,
        nation=str(vessel.nation),
        people=[],
        papers={},
        cargo={},
        ports=[],
        ships=[],
        world_orders=[],
        # the trade is the one World's: a World built with it on peoples the whole region with
        # ships of its own, which are thrown away with it (ten seconds and more for each ship)
        business=None,
        intent=str(vessel.intent_words or ""),
        books=[],
        fit=(getattr(vessel, "fit", "") or None),  # her own fit of guns, not the player's
        observed=False,  # a crew's hull is never the observer's (package 82, item 1)
    )
    sc.latitude_deg = vessel.position.lat_deg
    # package 72: the sets are the parent's; her own World has none (its ships are not in it)
    sc.squadrons = []
    return sc


def make_hull(world: World, vessel: Any) -> Any:
    """A hull for a far-detail vessel (package 84, step 6): her fields built by the World's
    own constructor under `CrewedWorld` (her ship from her file at her truth, her company,
    her stations, her captain with the brain's intent), then adopted into the one World
    (`adopt_hull`), the building World discarded. Measured 0.5 to 0.7 s on the build
    machine; made once per ship, since step 5 keeps her asleep."""
    from freesail.world.hulls import world_of

    world = world_of(world)  # the one World, whatever handle asks (package 97)
    temp = CrewedWorld(world, vessel)
    hull = adopt_hull(world, vessel, temp)
    if getattr(world, "systems", None) is not None and hull.conditions is not None:
        # she opens under the weather of her own place, and is not told it as a change of ours
        hull.conditions = hull._last_conditions = world.weather_of(hull)
    if getattr(vessel, "damage", None):
        # the far record's counts into her parts (package 74, step 4; the design's §4.4)
        from freesail.combat.far_action import far_damage_into_parts

        far_damage_into_parts(hull, vessel.damage)
    return hull


def adopt_hull(world: World, vessel: Any, temp: Any) -> Any:
    """The `Hull` a building World (or a crewed World of before step 6, read from a
    checkpoint) made as its own, taken into `world` as the vessel's hull: her per-ship
    fields as they stand, her seed, streams and scenario her own, her view of the sail, her
    systems' `world` references rebound from the building World to the hull (`People`,
    `Dealings`, `Navigation`, the standing runtime, the captain, the harnesses: each reads
    the hull as its world from here, the shared things through its properties and the
    World's methods with her current); registered in `world.hulls` and on the vessel."""
    from freesail.world.hulls import world_of

    world = world_of(world)  # a hull is kept in the World itself, never in another hull
    hull = temp.__dict__["_own"]
    hull.world = world
    hull.id = str(vessel.id)
    hull.vessel = vessel
    hull.awake = str(getattr(temp, "shape", "full")) == "full"
    hull._far_anchored = bool(getattr(temp, "_far_anchored", False))
    for name in ("seed", "scenario", "rng"):
        if name not in hull.__dict__ and name in temp.__dict__:
            hull.__dict__[name] = temp.__dict__[name]
    hull.vessels = HullView(hull, world)
    _rebind_world(hull, temp)
    world.hulls[hull.id] = hull
    vessel.crew = hull
    # her level of detail is the sea's word for her body: "crewed" awake; asleep, "far" or
    # "near" by her distance as a hull-less vessel's (`Vessels._promote_and_hail`), so that
    # within the near range her far body ticks every second (the lead's finding on step 5)
    vessel.detail = "crewed" if hull.awake else "far"
    world.sea_vessels.crewed_ids = _crew_ids(world)
    return hull


def _rebind_world(hull: Any, temp: Any) -> None:
    """Every reference to the building World in the hull's own graph made the hull, and
    its clock the World's one clock (`hulls.bind_to_hull`, where the walk lives since
    package 97: the World's own hull is bound by the same walk at her making)."""
    from freesail.world.hulls import bind_to_hull

    bind_to_hull(hull, temp)


def mirror_far(hull: Any) -> None:
    """The far body's truth into a sleeping hull's ship and position: called each second
    of her far tick and again after the far body has moved at the minute, so that a
    station's readings and the body are one."""
    v = hull.vessel
    dyn = getattr(hull.ship, "dyn", None)
    if dyn is not None and hull is hull.world.first_hull and hull._position is not None:
        # the weather is kept on the game's first hull's plane (`World.weather_plane`): her easting
        # goes with her place as she sails asleep, or the weather would slide along with her
        east, north = hull._position.offset_to(v.position)
        dyn.x, dyn.y = float(dyn.x) + east, float(dyn.y) + north
    hull._position = v.position
    hull._geo_last = (hull.ship_x, hull.ship_y)
    if dyn is not None:
        dyn.heading = units.deg_to_rad(v.heading_deg)
        dyn.target_heading = dyn.heading
        dyn.u = dyn.speed = units.knots_to_ms(v.speed_kn)
        dyn.v = 0.0


def far_tick(hull: Any) -> None:
    """A sleeping hull's second (the far shape since package 43; a function over the hull
    since step 6): the body's truth mirrored into her ship and her account, the wind at
    her, the lookout once a minute, her dealings' jobs and her people's moves, the bells,
    the sun, the stations sampled; no physics, no book, no judgement of the near captain's
    (the brain has her). The clock is the World's and is not advanced here."""
    world = hull.world
    v = hull.vessel
    mirror_far(hull)
    anchored = bool(v.plan) and v.plan[0][0] == "anchor"
    if anchored and not hull._far_anchored:
        # brought to an anchor by the plan's own last leg (a course for a port by the
        # tracks, step 4), not by an order: said once, so that the station knows
        port = world.ports.in_port_at(v.position) if world.ports is not None else None
        spot = port.nearest_spot(v.position)[0].name if port is not None else None
        where = f" in {spot}" if spot else ""
        hull.record(
            Severity.NOTABLE,
            "ship.anchored",
            f"Brought to an anchor{where} by the track's end (the far body rides head to wind).",
            data={"port": port.id if port is not None else "", "far_shape": True},
        )
    hull._far_anchored = anchored
    reached = getattr(v, "mark_reached", "")
    if reached:
        # the plan's last mark under a held station (step 4; `Vessel._arrived`): she lies
        # to there, said in her log so that the station's sample carries it
        v.mark_reached = ""
        hull.record(
            Severity.NOTABLE,
            "plan.ended",
            f"The plan's last mark reached, {reached}: she lies to there (the far body) "
            "until a course is shaped or she is brought to an anchor.",
            data={"mark": reached},
        )
    hull._follow_weather()
    hull.wind.step(1.0, hull.wind_record.mean_speed())
    hull.wind_record.add(hull.wind.effective_speed, hull.wind.direction_from)
    clock = world.clock
    if clock.ship_time.second == 0:
        # of the place where she is (fault 574), a change of it in her log at its own minute
        with world.as_hull(hull):
            world._tick_weather_minute()
        if hull.navigation is not None:
            hull.navigation.reckoning.set_position(v.position, clock.tick, sigma_nm=0.25)
        if hull.lookout is not None:
            for severity, kind, text, data in hull.lookout.look(hull):
                hull.record(severity, kind, text, data=data)
    elif hull.lookout is not None:
        # a sail's guns run out between the looks (package 136, `Lookout.between_looks`)
        for severity, kind, text, data in hull.lookout.between_looks(hull):
            hull.record(severity, kind, text, data=data)
    # her dealings' jobs due (the boat's errands by the plan's time, the yard's, the
    # lighter's) and her people's moves (step 4: the coarse acts of a sleeping hull)
    hull.dealings.tick()
    for severity, kind, text, data in hull.people.tick(clock.tick):
        hull.record(severity, kind, text, data=data)
    if clock.ship_time.second == 0:
        from freesail.world.prizes import minute as prize_minute

        prize_minute(hull)  # package 74: a sleeping prize's prisoners may rise
    hull._tick_sun()
    bells = hull._bells_struck()
    if bells is not None:
        hull.record(
            Severity.ROUTINE,
            "clock.bell",
            f"{units.format_bells(bells).capitalize()}.",
            data={"bells": bells},
        )
    for agent in list(hull.agents.values()):
        agent.on_tick()


def _set_sail(crew: CrewedWorld, sail_state: str) -> None:
    """Her sail as the far body had it, set on the rig directly at the promotion (no
    evolution: the far body's word was the truth of her sail): plain sail, or the
    topsails reefed with the courses in, or the storm canvas lying to; trimmed to the
    wind as `trim sails` trims them."""
    from freesail.ship.parts import SailState
    from freesail.world.ships import _trim_for

    ship = crew.ship
    groups = getattr(ship, "groups", {}) or {}
    plain = [sid for sid in groups.get("plain sail", []) if sid in ship.sails]
    topsails = set(groups.get("topsails", []))
    courses = set(groups.get("courses", []))
    for sid in plain:
        sail = ship.sails[sid]
        if sail_state == "under plain sail":
            sail.state = SailState.SET
        elif sail_state == "under reefed topsails":
            if sid in courses:
                sail.state = SailState.FURLED
            else:
                sail.state = SailState.SET
                if sid in topsails and hasattr(sail, "reefs"):
                    sail.reefs = min(2, int(getattr(sail, "max_reefs", 2) or 2))
        elif sail_state in ("lying to", "at anchor"):
            sail.state = SailState.SET if sid in topsails else SailState.FURLED
    try:
        # the apparent wind from her heading, her way and the wind at her, as the polar
        # trims for it (`ships._balanced_speed_ms`), so that she is not promoted aback
        theta = units.wrap_pi(crew.wind.direction_from - float(ship.dyn.heading))
        tw = float(crew.wind.base_speed)
        u = float(getattr(ship.dyn, "u", 0.0) or 0.0)
        awa = math.atan2(math.sin(theta) * tw, math.cos(theta) * tw + u)
        ship.dyn.apparent_wind_angle = awa
        _trim_for(ship, awa)
        # the yards' brace is signed by the tack (`parts.Spar.brace_angle`: positive for
        # the starboard tack), which the polar's trimmer, always on one tack, leaves out
        sign = 1.0 if theta >= 0.0 else -1.0
        for y in ship.spars.values():
            if getattr(y, "is_yard", False):
                y.brace_angle = math.copysign(abs(y.brace_angle), sign)
    except Exception:  # noqa: BLE001 - a rig the trimmer cannot read: left as bent
        pass


def _sail_state_of(crew: CrewedWorld) -> str:
    """The far body's word for her sail from the crewed ship's rig."""
    if crew.at_anchor:
        return "at anchor"
    manoeuvre = str(crew.readings.value("manoeuvre_in_hand") or "")
    if manoeuvre in ("hove to", "heaving to"):
        return "lying to"
    ship = crew.ship
    groups = getattr(ship, "groups", {}) or {}
    for sid in groups.get("topsails", []):
        sail = ship.sails.get(sid)
        if sail is not None and sail.is_set and int(getattr(sail, "reefs", 0) or 0) > 0:
            return "under reefed topsails"
    return "under plain sail"


def mirror(vessel: Any, crew: CrewedWorld, minute: bool) -> None:
    """The crewed body's truth into the far body's record every tick, so that the
    parent's lookout, the brains and the save see one ship."""
    pos = crew.position
    if pos is not None:
        vessel.position = pos
    dyn = getattr(crew.ship, "dyn", None)
    if dyn is not None:
        vessel.heading_deg = units.rad_to_deg(float(dyn.heading)) % 360.0
        vessel.speed_kn = units.ms_to_knots(float(getattr(dyn, "speed", 0.0) or 0.0))
    if minute:
        vessel.sail_state = _sail_state_of(crew)
        sweeps = crew.ship.extra.get("sweeps")
        vessel.at_sweeps = sweeps is not None and sweeps.pulling  # package 90, A7
        state = crew.captain.state or vessel.state
        brain = vessel.brain
        if brain is not None and state and (not brain.history or brain.history[-1][1] != state):
            # the brain's record runs on through the near body (one brain, two bodies)
            brain.history.append((crew.clock.tick, state))
            brain.state = state
        vessel.state = state


# ---------------------------------------------------------------------------
# The switch
# ---------------------------------------------------------------------------


def _crew_ids(world: World) -> tuple[str, ...]:
    """Every vessel with a World of her own, full or far in shape: the parent ticks each
    (`Vessels.tick_crews`, gated on `crewed_ids`)."""
    return tuple(
        v.id
        for v in world.vessels.vessels
        if v.crew is not None and not v.done and not v.crew.is_followed
    )


def crewed(world: World) -> list[Any]:
    """The vessels at full detail now (a station's World kept in the far shape is not
    one: it costs little and counts nothing against the cap)."""
    players = getattr(world, "players", None)
    return [
        v
        for v in world.vessels.vessels
        if v.crew is not None
        and v.crew.shape == "full"
        and not v.done
        and not v.crew.is_followed
        and v.crew is not players  # the player's own hull is awake always (step 10)
        # a ship's boat manned as a hull (package 82, items 4 and 5): awake while she is
        # manned, a dealing of her ship's, never demoted by the range (she has no brain and
        # no far shape to sleep in) and counting nothing against the cap
        and not getattr(v, "boat", False)
    ]


def promote(world: World, vessel: Any) -> CrewedWorld:
    """A far-detail vessel made a crewed ship beside the player's (spec M6 §19): her World
    made once, from her file at her truth; woken, not remade, when she has one asleep
    (package 84, step 5). Whether she rides at an anchor is her far body's to say, both ways:
    where it does she is laid at it (she came to full detail with her sails set and no anchor
    down, and sailed out of the road), and where it does not she has none down (met at anchor,
    left, and weighed asleep, she came under nine sails with her best bower on the ground)."""
    rode = bool(vessel.plan) and vessel.plan[0][0] == "anchor"
    if vessel.crew is None:
        crew = make_hull(world, vessel)
        from freesail.world.prizes import man_her_hull

        man_her_hull(world, vessel, crew)  # a prize taken as a far record: her crew now
    elif vessel.crew.awake:
        return vessel.crew
    else:
        _to_full(vessel)
        crew = vessel.crew
    from freesail.world import command

    if rode:
        command.laid_at_her_anchor(crew)
    else:
        command.weighed_as_she_slept(crew)
    return crew


def _to_full(vessel: Any) -> None:
    """A sleeping World woken to the full surface (package 84, step 5; spec M6 §20 for a
    station kept across the switch): her ship is the one she had, not remade from her file
    (the parts, the damage, the company and their fatigue, the stores and the purse as she
    left them; her `Rng` continuing), her body given the far body's truth it mirrored while
    asleep, her sail set as the far body's word where the plan changed it; the station, if
    one is seated, is not reseated. Said in her log."""
    crew = vessel.crew
    crew._geo_last = (0.0, 0.0)
    crew._position = vessel.position
    crew.awake = True
    vessel.detail = "crewed"
    vessel.kept_with = None  # she is sailed by hand from here, and judged afresh asleep
    mirror_far(crew)
    if getattr(vessel, "damage", None):
        # what the far rounds did to her while she slept, into her parts (package 74, step 4)
        from freesail.combat.far_action import far_damage_into_parts

        far_damage_into_parts(crew, vessel.damage)
    if _sail_state_of(crew) != vessel.sail_state:
        _set_sail(crew, vessel.sail_state)
    if crew.navigation is not None and crew.position is not None:
        # her log-board from before she slept laid down first, as the captain's own setting
        # and the pilot's fix lay it down, and her next begun at her waking (carried fault
        # 282: left so, all the hours she slept were run on at her last logged speed in her
        # first second awake). The second is for a board empty at her sleep, worked in that
        # same second, as at her noon: `bring_up` has nothing to lay down then
        reckoning = crew.navigation.reckoning
        crew.navigation.bring_up()
        reckoning.set_position(crew.position, crew.clock.tick, sigma_nm=PROMOTION_ACCOUNT_SIGMA_NM)
        reckoning.last_step_tick = crew.clock.tick
    if getattr(crew, "fishery", None) is not None:
        from freesail.world.fishing import rig_gear_drag

        rig_gear_drag(crew, crew.fishery)  # the trawl down on the body again (package 56)
    brain = vessel.brain
    if brain is not None:
        if vessel.plan and vessel.plan[0][0] == "anchor" and brain.lies_for_the_court():
            # a prize brought in asleep (carried fault 221): woken under her topsails with no
            # anchor down, she was two hours under way off the road she had lain in
            from freesail.world.command import laid_at_her_anchor

            laid_at_her_anchor(crew)
        brain.fold_in(crew.captain)
    from freesail.agents.agent import holds_now

    seated = any(holds_now(h) for h in crew.agents.values())
    crew.record(
        Severity.URGENT if seated else Severity.ROUTINE,
        "crew.promoted",
        f"{vessel.name} at full detail again: her company at their stations, the deck "
        "and the sails hers to work by every order.",
        data={"id": vessel.id, "state": crew.captain.state},
    )


def write_damage(vessel: Any, crew: CrewedWorld) -> None:
    """The near body's damage summed into the far body's record as she goes to sleep
    (package 84, step 5; 74's ground, `combat/far.py`'s head): the killed and the wounded by
    the muster's hurt, the guns dismounted, the shot holes and those below the water, the
    spars wrecked and the sails blown out; the far fight's own counts (`hits`, `weight_lb`)
    kept. Nothing of it is read yet beyond the record."""
    from freesail.combat import hits as H
    from freesail.ship.parts import SailState

    ship = crew.ship
    d = vessel.damage
    muster = (getattr(ship, "extra", None) or {}).get("crew")
    sailors = list(getattr(muster, "sailors", []) or [])
    d["killed"] = sum(1 for x in sailors if x.hurt == "killed") + len(
        getattr(muster, "dead", []) or []
    )
    d["wounded"] = sum(1 for x in sailors if x.hurt in ("wounded", "hurt"))
    guns = getattr(ship, "guns", {}) or {}
    d["dismounted"] = sum(1 for g in guns.values() if getattr(g, "dismounted", False))
    keeper = H.damage_of(ship)
    holes = list(getattr(keeper, "holes", []) or []) if keeper is not None else []
    d["holes"] = len(holes)
    d["holes_below"] = sum(1 for h in holes if h.get("below"))
    d["spars_gone"] = sum(1 for sp in ship.spars.values() if getattr(sp, "wrecked", False))
    d["sails_blown_out"] = sum(1 for sl in ship.sails.values() if sl.state == SailState.BLOWN_OUT)
    d["slept_at"] = int(crew.parent.clock.tick)
    # what her parts show is carried in already (package 74, step 4: the far rounds' sums
    # added while she sleeps are what the wake applies to the parts, `far_damage_into_parts`;
    # before this the demotion's own sums were applied again at the wake, the wounded twice)
    d["carried_in"] = {
        k: int(d.get(k, 0) or 0)
        for k in ("killed", "wounded", "dismounted", "holes", "holes_below", "spars_gone")
    } | {"sail_cut": float(d.get("sail_cut", 0.0) or 0.0)}


def demote(world: World, vessel: Any) -> None:
    """A crewed ship put to sleep (package 84, step 5): her truth and her captain's state
    into the far body and the brain, her damage into the far body's record, and her World
    kept in the far shape with the physics off (`far_tick`), her company, her stores, her
    purse and her damage hers until she wakes without being remade (`_to_full`); said in
    her log, urgent where a station is seated on her (spec M6 §20: the station's whole
    surface changes, and a station standing by is woken to be told its shape). Before this
    step her World was dropped and remade at the next promotion."""
    crew = vessel.crew
    if crew is None:
        return
    mirror(vessel, crew, minute=True)
    brain = vessel.brain
    if crew.shape == "full":
        if vessel.plan[:1] and vessel.plan[0][0] == "anchor" and not crew.at_anchor:
            vessel.plan = []  # weighed since she was met: she is under way, and not at it still
        if brain is not None:
            brain.fold_back(crew.captain)
        write_damage(vessel, crew)
    from freesail.agents.agent import holds_now

    seated = any(holds_now(h) for h in crew.agents.values())
    crew.awake = False
    vessel.detail = "far"  # near by distance from here, as a hull-less vessel (step 6)
    crew._far_anchored = bool(vessel.plan) and vessel.plan[0][0] == "anchor"
    if seated:
        crew.record(
            Severity.URGENT,
            "crew.demoted",
            f"{vessel.name} at far detail: beyond the range of the ship, her body is the "
            "plan's; the station keeps, in the plan layer's shape (a course shaped, sail as "
            "a state, heaving to, the chase, the intent), until she is near again.",
            data={"id": vessel.id},
        )
    else:
        crew.record(
            Severity.ROUTINE,
            "crew.demoted",
            f"{vessel.name} asleep at far detail: beyond the range of the ship, her body is "
            "the plan's and her hull keeps as she left it, to wake unchanged when she is near "
            "again.",
            data={"id": vessel.id, "asleep": True},
        )
    world.sea_vessels.crewed_ids = _crew_ids(world)


# What a model is told of why its station ended with its ship, inside the release's line: "the
# <ship> <reason>". THE WORDS ARE THE OWNER'S, and there are two, each approved through the lead:
# "has gone down" for a ship that founders (1 January 2027), and "is lost on the ground" for one
# bilged and lost aground (2 January 2027: "Yes, the three wordings are approved.").
REASON_GONE_DOWN = "has gone down"
REASON_LOST_AGROUND = "is lost on the ground"


def _stations_end_with_her(world: World, crew: Any) -> None:
    """The stations held aboard the game's first hull when she is gone end with her, as a
    station ends with a death: the station stood down by the world with the reason, which
    the release's line says at every door ("The station is released: stood down by the world:
    the <ship> has gone down."). All but the director's, which is of no ship and goes on
    (`Vessels._director_in_a_hull_gone`). Her hull is kept and has no second of her own, so a
    station left held in her was never sampled again and never told (carried fault 583).

    ONE REASON, AND NO OTHER (the owner's word of 1 January 2027, through the lead: a model
    may be told "the <ship> has gone down"). Where she is gone and HAS NOT FOUNDERED, which no
    play is known to bring about for the game's first hull, no station is stood down here and
    no model is told anything by this: her stations are left as they were before this package
    (held, and not sampled), which is carried fault 216's case."""
    from freesail.agents.agent import DIRECTOR

    name = str(getattr(getattr(crew, "ship", None), "name", "") or "ship")
    if not (getattr(getattr(crew, "ship", None), "extra", None) or {}).get("foundered"):
        return
    # ONE PLACE TELLS A SHIP LOST ON THE GROUND FROM ONE THAT HAS GONE DOWN (the officer's
    # reader on 379fea5fa, a must): bilged ashore, "lost where she lies", her stations are let
    # go as rightly as a sunk ship's, but "has gone down" is untrue of her.
    aground = bool(crew.ship.extra.get("aground"))
    how = REASON_LOST_AGROUND if aground else REASON_GONE_DOWN
    with world.as_hull(crew):
        for station, holder in list((crew.__dict__.get("agents") or {}).items()):
            agent = getattr(holder, "agent", None)
            if station == DIRECTOR or agent is None or getattr(agent, "released", False):
                continue
            # (No sentence is put among its notices: a released station is not sampled again,
            # and notices are read at a sample, so it was never read. What a model is told is
            # the release's own line at its door, which gives this reason.)
            # (NOTHING FAILS HERE IN SILENCE, the door's reader on 85cfece85: an error in the
            # standing down was passed over, and at the load of a save the officer stayed held
            # in the ship gone, or was released with no line in her log. A station released
            # already is passed by above, and `stand_down` itself returns for one; whatever else
            # it meets stops the load, or the second, in its own words.)
            holder.stand_down(f"the {name} {how}", by="the world")
        # the player's seat held in her, where it has not gone with his person to another
        # hull (`movement`'s seat follows him): ended with her too
        seat = crew.__dict__.get("player_seat")
        if seat is not None and hasattr(seat, "stand_down"):
            seat.stand_down(f"the {name} {how}", by="the world")


def _sank_while_followed_and_is_left(world: Any, crew: Any) -> bool:
    """A hull that has foundered (and is not bilged where she lies: aground she is a wreck
    there still), is not the hull followed, AND HAS NOT THE PLAYER'S PERSON IN HER."""
    from freesail.world.boats import gone_down  # (the ships session's one rule, fault 641)

    if not gone_down(crew):
        return False
    return not getattr(crew, "is_followed", False) and not _he_is_in_her(world, crew)


def _he_is_in_her(world: Any, crew: Any) -> bool:
    """Whether the player's person is aboard this hull. A SHIP IS NOT GIVEN UP WHILE HE IS IN
    HER (player B's must on c3f756b24, grave): she foundered with him aboard, the player only
    looked at another ship (`follow`), she was "the hull followed no longer", and she was
    given up with her people discharged AND HIM AMONG THEM: no captain in the registry, the
    player's person None for good and by every road of a save after, and nothing said. That
    the drivers look elsewhere is not his leaving her. (What becomes of him aboard a ship
    foundered that he never leaves is who is saved, and is not built: he is HELD aboard her,
    as before this package; he is not drowned by this.)"""
    from freesail.world.knowledge import players_person

    try:
        him = players_person(world)
    except Exception:  # noqa: BLE001  (a world with no player: nobody of his is in her)
        return False
    return him is not None and str(getattr(him, "hull", "") or "") == str(getattr(crew, "id", ""))


# In the root World's own `__dict__` while a replay holds the game's first hull to be given up
# by an input of the save, at its tick (`first_hull_kept_no_longer_at_the_load`), and not before.
FIRST_HULL_HELD = "_first_hull_held_for_its_input"
FIRST_HULL_INPUT = "first_hull_given_up"


def give_up_the_first_hull(world: World, crew: Any) -> None:
    """The game's first hull given up (carried fault 583): her prize master ours again, her
    people discharged, she marked gone by the one question, her stations ended with her."""
    from freesail.world.hulls import GONE
    from freesail.world.prizes import master_ours_again

    vessel = crew.__dict__.get("vessel")
    if vessel is not None:
        master_ours_again(world, vessel)
    people = getattr(crew, "people", None)
    if people is not None and hasattr(people, "discharge"):
        people.discharge()
    crew.__dict__[GONE] = True
    _stations_end_with_her(world, crew)


def _foundered_and_not_gone(first: Any) -> bool:
    from freesail.world.hulls import gone

    if first is None or gone(first):
        return False
    from freesail.world.boats import gone_down  # (the ships session's one rule, fault 641)

    return gone_down(first)


def _left(world: World, first: Any) -> bool:
    """The player's person not in her, and she not the hull followed; OR FOLLOWED ONLY BECAUSE
    HE IS ASHORE (piece (a) of the lead's ruling of 1 January 2027, 16:45; player B's second
    scene): a man ashore is in no hull, so the drivers go on following the ship he landed
    from, and she sank in the road with him on the quay and was never given up: an hour on
    "264 souls by the muster", her bells struck. He has left her; she goes, followed or not,
    and what her second still does for the game is `World._second`'s to say."""
    if _he_is_in_her(world, first):
        return False
    if not first.is_followed:
        return True
    # (her boat away on the shore's errand comes back to where she lay first, and is a boat of
    # no ship there with her men ashore, by the ships session's rule, `Dealings._boat_back`:
    # given up before that, the men in her boat were discharged with the ship as if they had
    # gone down in her)
    boat = getattr(getattr(first, "dealings", None), "boat", None)
    return _he_is_ashore(world) and not getattr(boat, "away", False)


def _he_is_ashore(world: Any) -> bool:
    """Whether the player's person is in no hull: landed, on the shore."""
    from freesail.world.knowledge import players_person

    try:
        him = players_person(world)
    except Exception:  # noqa: BLE001  (a world with no player)
        return False
    if him is None or getattr(him, "aboard", True):
        return False
    return not str(getattr(him, "hull", "") or "")


def first_hull_kept_no_longer_at_the_load(world: World) -> bool:
    """A GAME SAVED BY A BUILD THAT NEVER GAVE HER UP, READ BY ITS CHECKPOINT (the door's
    reader on abb550de2 and on c3f756b24, each weighed a must by the lead, 1 January 2027).
    She had foundered and was kept: her vessel done and off the sea's list long since, so
    nothing of this build's looked at her again; the launch was hoisted in to a ship gone down
    still, and a station aboard her stayed held and silent. From this load she is kept no
    longer, and THAT IS AN INPUT OF THE GAME at this tick (`FIRST_HULL_INPUT`), written once:
    a replay of the game played on from here holds her (`FIRST_HULL_HELD`) as the older build
    kept her until that input, and from it she is given up by this build's rule: at once where
    he has left her (he in her launch), and when he leaves her where he is aboard her (hoisted
    in to her again by the older build). Called by the load once the checkpoint's log has been
    held to its digest (`replay.load_report`): the giving up writes in the launch's log, and
    written before that the checkpoint was refused. True where the input was written."""
    root = world
    first = root.__dict__.get("_own")
    if not _foundered_and_not_gone(first):
        return False
    if any(FIRST_HULL_INPUT in e for e in root.inputs):
        return False  # a second load gives up nothing more
    root.inputs.append({"tick": root.clock.tick, FIRST_HULL_INPUT: True})
    if _left(root, first):
        _done_and_given_up(root, first)
    return True


def first_hull_given_up_again(world: World) -> None:
    """A replay gives the input again (`core.replay`): she is held no longer, and is given
    up here where he has left her, as at the load."""
    world.__dict__.pop(FIRST_HULL_HELD, None)
    first = world.__dict__.get("_own")
    if _foundered_and_not_gone(first) and _left(world, first):
        _done_and_given_up(world, first)


def first_hull_goes_when_left(world: World) -> None:
    """THE GAME'S FIRST SHIP, FOUNDERED, GOES WHEN HE HAS LEFT HER, whether or not her vessel
    is on the sea's list still (the door's reader's second must on c3f756b24: hoisted in to
    her again under an older build, her vessel was off the list by the time he left her a
    second time, and the list's own look never saw her). Asked once a minute beside the
    director's sample, and by `release_done`."""
    first = world.__dict__.get("_own")
    if FIRST_HULL_HELD in world.__dict__ or not _foundered_and_not_gone(first):
        return
    if _left(world, first):
        _done_and_given_up(world, first)


def _done_and_given_up(world: World, first: Any) -> None:
    vessel = first.__dict__.get("vessel")
    if vessel is not None and not vessel.done:
        vessel.sunk = int(first.ship.extra.get("foundered") or world.clock.tick)
        vessel.struck = False
        vessel.done = True
    give_up_the_first_hull(world, first)


def release_done(world: World) -> None:
    """A vessel gone from the sea (`done`) gives up her World (package 84, step 5): her
    persons and the things they keep out of the one registry, as the drop did before."""
    from freesail.core import left_out
    from freesail.world.prizes import master_ours_again

    first = world.__dict__.get("_own") if hasattr(world, "__dict__") else None
    if first is not None:
        first_hull_goes_when_left(world)
    for v in world.vessels.vessels:
        crew = v.crew
        held = FIRST_HULL_HELD in world.__dict__ and crew is first
        if (
            crew is not None
            and not v.done
            and not held
            and _sank_while_followed_and_is_left(world, crew)
        ):
            # SHE FOUNDERED WHILE SHE WAS THE HULL FOLLOWED, AND HE HAS LEFT HER (player B's
            # must on abb550de2): the keeper of her water marks a ship done only where she has
            # a parent, and the hull followed has none, so she was never done and never given
            # up: he took to her launch, pulled off, and was hoisted in to a ship gone down,
            # 264 souls by her muster. Done here, the first second she is followed no longer.
            v.sunk = int(crew.ship.extra.get("foundered") or world.clock.tick)
            v.struck = False
            v.done = True
        if (
            crew is not None
            and v.done
            and crew is not first
            and crew.ship.extra.get("foundered")
            and _he_is_in_her(world, crew)
        ):
            # (A SHIP THAT HAS FOUNDERED, and no other end: a vessel done for another reason
            # with him in her is given up as before, and a replay that loses the ship he was
            # in stops the load by that, truth 7-998.)
            # EVERY SHIP HE IS IN, NOT HIS FIRST ALONE (player B on 85cfece85, weighed a must
            # by the lead, 2 January 2027): the player was looking at another ship ALREADY when
            # his second command foundered with him aboard. Followed from elsewhere she has a
            # parent, so the keeper of her water marked her vessel done as she sank, and this
            # branch gave up every vessel done: the ship out of the world within three minutes
            # and Captain Bowen out of the registry with her, and nothing told him. She is not
            # done while he is in her: kept on the sea's list as the ship is that foundered
            # while she was followed, and given up by the look above once he has left her.
            v.done = False
            continue
        if crew is None or not v.done:
            continue
        if first is not None and crew is first:
            # THE GAME'S FIRST HULL GOES LIKE ANY OTHER, BUT HER OBJECT IS KEPT (carried fault
            # 583; the lead's ruling of 1 January 2027, piece (a)): she holds the sea's list
            # and the save's first block and the director's station, so she is not dropped
            # from `World.hulls`; she is MARKED gone (`hulls.gone`), once, her people
            # discharged as any ship's are and her boat a boat of no ship, and everything
            # that asks whether she is afloat is told no. (Before: she was never given up,
            # and a captain in her launch pulled back and was hoisted in to a ship gone down.)
            from freesail.world.hulls import gone

            if not gone(crew) and _left(world, crew) and FIRST_HULL_HELD not in world.__dict__:
                # (while she is the hull FOLLOWED she is not released: the player aboard his
                # own ship when she goes down belongs with who is saved, and is not built.
                # HELD: a replay of a game in which she was given up at a load, and not when
                # she went, gives her up from there: `first_hull_kept_no_longer_at_the_load`.)
                give_up_the_first_hull(world, crew)
            continue
        master_ours_again(world, v)  # her prize master, out of her, is not of her company gone
        people = getattr(crew, "people", None)
        if people is not None and hasattr(people, "discharge"):
            people.discharge()
        # A MODEL AT A STATION ABOARD ANOTHER SHIP THAT HAS GONE DOWN (carried fault 216): her
        # World was dropped with its stations held, never sampled again and never released,
        # and its model was told nothing. Stood down by the world with the one reason, as the
        # first ship's are; where she is gone and has not foundered, nothing is said.
        _stations_end_with_her(world, crew)
        left_out.keep_leavings(world, crew)  # a leaving is not lost with the ship it was aboard
        v.crew = None
        world.hulls.pop(str(v.id), None)
        # (after her hull is out of the game: hoisted in at once by an order, between two
        # seconds, the thing is done here and now, and it is done only for a hull that is gone:
        # the officer's reader's must on 08dde8dae)
        _stood_down_as_she_is_hoisted_in(world, crew)
    left_out.looked_over(world)
    world.sea_vessels.crewed_ids = _crew_ids(world)


# Why a model seated at a station of a boat's own is stood down by the world as she is hoisted
# in (carried fault 687). THE OWNER's WORDS, through the lead, 2 January 2027: change no letter.
HOISTED_IN_WORDS = "the {boat} is hoisted in"


def _stood_down_as_she_is_hoisted_in(world: World, hull: Any) -> None:
    """A boat hoisted in with a model seated at a station of her own (her coxswain's; in an
    older game her officer's or her master's): the model is stood down by the world and told
    why, in the station's one way of being stood down (carried fault 687; the owner's word of 2
    January 2027). It was left at its station in a hull out of the game, neither released nor
    told, still answered when it asked, and the director was told "its station was released"
    of a station nobody had released. One who only commanded her is home by then, his station
    with him (`boats.hoist_in`, `movement.put_aboard`), and is not here. Not a boat LOST or
    TAKEN, which the owner's words do not say, nor one towed and veered astern again."""
    d = getattr(hull, "__dict__", {})
    boat_id, ship = str(d.get("boat_id") or ""), world.hulls.get(str(d.get("boat_of") or ""))
    if not boat_id or ship is None:
        return
    now = int(world.clock.tick)
    hoisted = next(
        (
            e
            for e in reversed(list(ship.log))
            if e.kind == "boat.hoisted_in" and (e.data or {}).get("boat") == boat_id
        ),
        None,
    )
    spec = next((b for b in getattr(ship.ship.spec, "boats", None) or [] if b.id == boat_id), None)
    if hoisted is None or hoisted.tick != now or spec is None or getattr(spec, "towed", False):
        return
    why = HOISTED_IN_WORDS.format(boat=str(spec.name).removeprefix("the "))
    seated = [h for h in (d.get("agents") or {}).values() if not h.agent.released]

    def stand_them_down() -> None:
        # when the second she is hoisted in is WHOLE: in one that breaks she was not hoisted in
        # by the record, her stations are where they were (`core.fault`), and a model stood
        # down and told of it then could not leave by its own word as a held station does
        # (`tests/test_clock_fault.py`, a station moved in the broken second)
        if world.fault is not None or str(hull.id) in world.hulls:
            return
        for h in seated:
            if not h.agent.released:
                # (its leaving is kept on the game by the harness, her hull being gone: the
                # desk reads it there, `stood_down_as_she_was_hoisted_in`)
                h.stand_down(why, by="the world")

    if seated:
        world.when_whole(stand_them_down, "a boat's stations stood down as she is hoisted in")


def stood_down_as_she_was_hoisted_in(world: Any, station: str, identity: str) -> bool:
    """Whether this identity was stood down by the world from a station of that name in a boat,
    as she was hoisted in (`_stood_down_as_she_is_hoisted_in`; read off the leavings the game
    keeps of a ship that is gone). Its seat ends at the next minute's look, and from then a door
    of its own that named the station and no ship was a door with no seat: it was seated at the
    SHIP's station of the name, the player's own captain's, with no seat and no budget (the
    door's reader's must on 08dde8dae, 2 January 2027). The desk asks it as it asks a session
    of the harbour's (`agents.remote.Desk.station`)."""
    from freesail.world.hulls import world_of

    said = HOISTED_IN_WORDS.format(boat="")  # (" is hoisted in": the boat's name before it)
    for kept in getattr(world_of(world), "leavings_kept", None) or ():
        left = kept.get("leaving") or {}
        if (
            left.get("identity") == identity
            and str(kept.get("station") or "").startswith(f"{station} of the ")
            and str(left.get("reason") or "").startswith("stood down by the world: the ")
            and str(left.get("reason") or "").endswith(said.removeprefix("the "))
        ):
            return True
    return False


def ship_opened(world: World, words: str) -> tuple[Any, CrewedWorld]:
    """`station_world` for a door outside the game (the desk's, the harbour's): where asking for
    a station aboard makes her a hull, before any model has taken it, the making is an input of
    the game at its place. A replay that made her only as the station was taken had her a body
    of the plan's for those seconds, and parted there (carried fault 264, the owner's captains
    seated from the harbour)."""
    vessel = world.vessels.find(words)
    was = vessel is not None and vessel.crew is not None
    vessel, crew = station_world(world, words)
    if not was:
        world.inputs.append({"tick": world.clock.tick, "ship_opened": str(vessel.id)})
    return vessel, crew


def _dealing(world: World, vessel: Any) -> bool:
    return vessel.dealing_tick >= 0 and world.clock.tick - vessel.dealing_tick <= DEALING_S


def _in_action(world: World, vessel: Any) -> bool:
    """A vessel in an engagement (package 74, step 4; the design's §4.5): her brain or her
    captain in `engaging` or `taking possession`, struck within the hour, or the mark of a
    ship engaging her."""
    from freesail.combat.far_action import ACTION_STATES, struck_within_hour

    brain = getattr(vessel, "brain", None)
    state = getattr(brain, "state", None)
    crew = getattr(vessel, "crew", None)
    if crew is not None and getattr(crew, "shape", "") == "full":
        state = getattr(getattr(crew, "captain", None), "state", state)
    if state in ACTION_STATES or struck_within_hour(world, vessel):
        return True
    vid = str(vessel.id)
    for o in world.vessels.vessels:
        ob = getattr(o, "brain", None)
        if ob is not None and ob.state == "engaging" and str(ob._stranger or "") == vid:
            return True
    return False


def enforce_budgets(world: World) -> None:
    """The director's seats' budgets (spec M6 §23; `orders._seat`): a station held under a
    director's seat is stood down, with the reason, when its samples or its hours are
    spent, and the seat given back; once a minute. Package 67 widened the seats to every
    station and to a person's voice, and keeps them in `world.seats.enforce`."""
    from freesail.world.hulls import world_of

    kept = getattr(world_of(world), "director_seats_ended", None)
    if not (getattr(world, "director_seats", None) or {}) and not kept:
        return
    from freesail.world.seats import enforce

    enforce(world)


def crewed_settings_of(raw: Any, where: str = "the scenario") -> dict[str, Any]:
    """`crewed: {cap: N, range_nm: X}` read from a scenario file or a driver's flags: the
    cap a whole number (0 promotes nobody), the range in miles over nought; refused in
    words otherwise."""
    if not isinstance(raw, dict):
        raise ValueError(f"{where}: `crewed` is a mapping with `cap` and `range_nm`, not {raw!r}.")
    out: dict[str, Any] = {}
    if raw.get("cap") is not None:
        cap = int(raw["cap"])
        if cap < 0:
            raise ValueError(f"{where}: the crewed cap is a whole number, not {raw['cap']!r}.")
        out["cap"] = cap
    if raw.get("range_nm") is not None:
        rng = float(raw["range_nm"])
        if rng <= 0:
            raise ValueError(f"{where}: the crewed range is in miles over nought, not {rng!r}.")
        out["range_nm"] = rng
    if raw.get("stationed") is not None:
        # `stationed: always` (the owner's decision 3, package 84 step 7): a hull with a
        # stationed person is awake at full detail at all times, whatever her distance
        word = str(raw["stationed"]).strip().lower()
        if word not in ("always", "by the cap"):
            raise ValueError(
                f"{where}: `crewed.stationed` is 'always' or 'by the cap', not "
                f"{raw['stationed']!r}."
            )
        out["stationed"] = word
    return out


def set_crewed(world: Any, raw: Any, where: str = "the flags") -> None:
    """The crewed budget a driver sets, from its flags or the harbour's settings, over the
    scenario's: an input of the game at its place, since how many ships are crewed is what they
    do (carried fault 264: it was in no save, and a game begun under another cap than the
    machine's own was another game from its first minute when it was replayed). What is not said is
    as it was: a save opened under a cap alone keeps the range, and the choice of its stationed
    ships, that it was played under (carried fault 467)."""
    was = dict(getattr(world, "crewed_settings", None) or {})
    chosen = {**was, **crewed_settings_of(raw, where)}
    if chosen == was:
        return
    give_crewed(world, {"tick": world.clock.tick, "crewed_settings": chosen})


def crewed_at_the_start(world: Any) -> dict[str, Any]:
    """The budget set before that was an input, which no input of the game says: a game begun
    under an older build and taken up from its checkpoint has it so."""
    given = [e for e in world.inputs if "crewed_settings" in e]
    chosen = given[0].get("over") if given else getattr(world, "crewed_settings", None)
    return dict(chosen or {})


def give_crewed(world: Any, entry: dict[str, Any]) -> None:
    """The input made, or given again by a replay; `over`, what it changed, where it is the
    game's first and there was one."""
    was = crewed_at_the_start(world)
    if was and not any("crewed_settings" in e for e in world.inputs):
        entry = {**entry, "over": was}
    world.crewed_settings = dict(entry["crewed_settings"])
    world.inputs.append(dict(entry))


def settings(world: Any) -> tuple[int, float, float]:
    """The promotion's budget for this world: (the cap, the range in miles, the demotion
    distance), the build machine's constants unless a driver's flags
    (`world.crewed_settings`) or the scenario (`scenario.crewed`) say otherwise; the
    demotion keeps its two miles of hysteresis beyond the range (the lead, 2026-10-17, on
    the owner's machine ticking twelve crewed ships above sixty a second)."""
    chosen: dict[str, Any] = {}
    sc = getattr(world, "scenario", None)
    if isinstance(getattr(sc, "crewed", None), dict):
        chosen.update(sc.crewed)
    if isinstance(getattr(world, "crewed_settings", None), dict):
        chosen.update(world.crewed_settings)
    cap = int(chosen.get("cap", CREWED_CAP))
    rng = float(chosen.get("range_nm", CREWED_NM))
    return cap, rng, rng + (CREWED_DEMOTE_NM - CREWED_NM)


def most_at_full_detail(world: Any) -> int:
    """The most other ships this world may keep at full detail at once: the cap in force and the
    hulls a model holds over it (`HELD_OVER_CAP`), as `switch` counts them; none under a cap
    of nought."""
    cap, _range_nm, _demote_nm = settings(world)
    return cap + HELD_OVER_CAP if cap > 0 else 0


def stationed_always(world: Any) -> bool:
    """Whether the scenario (or a driver's flags) keeps a hull with a stationed person awake
    at all times (`crewed: {stationed: always}`; the owner's decision 3)."""
    chosen: dict[str, Any] = {}
    sc = getattr(world, "scenario", None)
    if isinstance(getattr(sc, "crewed", None), dict):
        chosen.update(sc.crewed)
    if isinstance(getattr(world, "crewed_settings", None), dict):
        chosen.update(world.crewed_settings)
    return str(chosen.get("stationed", "") or "") == "always"


def _stationed(vessel: Any) -> bool:
    """Whether a person is stationed on her hull (a model's or the player's seat at one of
    her stations: `hull.agents`), the second rank of the cap's order (the design's 2.6)."""
    from freesail.agents.agent import there

    hull = getattr(vessel, "crew", None)
    agents = (getattr(hull, "agents", None) or {}) if hull is not None else {}
    return any(there(h) is not None for h in agents.values())


def model_held(vessel: Any) -> bool:
    """Whether a model holds her captain's station through a door (package 82b, item 4): a
    harness at `captain` on her hull, started and not released, with its door (the door is
    carried in the save, so that a replay, whose model is the transcript's, ranks her alike);
    the player's seat and a harness driven by no door (a test's) are stationed, not held."""
    from freesail.agents.agent import CAPTAIN
    from freesail.agents.harness import Harness

    hull = getattr(vessel, "crew", None)
    h = (getattr(hull, "agents", None) or {}).get(CAPTAIN) if hull is not None else None
    if not isinstance(h, Harness) or not h.started or h.agent.released:
        return False
    return bool(getattr(h, "door", ""))


def _hulls_left_pruned(world: World) -> list[str]:
    """The hulls the player has left (package 60, `command.HULLS_LEFT`), the gone among them
    (a vessel done, or no longer of the world) taken out of the list (the lead's reading of
    ab0ade58, item 7)."""
    store = getattr(world, "__dict__", None) or {}
    left = list(store.get("_hulls_left") or ())
    if not left:
        return left
    live: set[str] = set()
    for v in world.vessels.vessels:
        if not v.done:
            live.add(str(v.id))
    for hid in getattr(world, "hulls", None) or {}:
        hull = world.hulls[hid]
        vessel = getattr(hull, "vessel", None)
        if vessel is None or not getattr(vessel, "done", False):
            live.add(str(hid))
    kept = [hid for hid in left if hid in live]
    if kept != left:
        store["_hulls_left"] = kept
    return kept


def switch(world: World) -> None:
    """The crewed promotion by the distance from the centre, once a minute: demoted
    beyond `CREWED_DEMOTE_NM`; promoted within `CREWED_NM` up to the cap in the cap's order
    (package 84, step 7; the design's 2.6): a ship in dealings with the player first, then a
    hull with a stationed person, then the nearest; a dealing or stationed ship within the
    range taking the place of the farthest crewed ship that is neither when the cap is
    full. A hull at anchor or in port is awake like any other (the owner's decision 6), and
    a stationed hull is never demoted by the range under `crewed: {stationed: always}`."""
    release_done(world)
    far_dangers(world)
    centre = world.position
    if centre is None:
        return
    cap, within_nm, demote_nm = settings(world)
    vessels = world.vessels
    with_brain = [v for v in vessels.vessels if v.brain is not None and not v.done]
    # the hull he left (package 60), kept with no far brain, left or laid up, the game's first
    # hull among them, put to sleep beyond the range wakes within it like any other (built
    # from `with_brain` alone she slept for good); no other hull without one is woken by it
    # (the lead's review of 1eb18434: one laid in ordinary by the director)
    left = set(_hulls_left_pruned(world))
    kept_asleep = (
        [
            v
            for v in vessels.vessels
            if str(v.id) in left
            and v.kept_hull()
            and not v.done
            and not v.crew.awake
            and v.position is not None
        ]
        if left
        else []
    )
    if not with_brain and not kept_asleep and not vessels.crewed_ids:
        return
    far_nm: dict[str, float] = {}
    for v in with_brain:
        far_nm[v.id] = bearing_and_distance(centre, v.position)[1] / units.NAUTICAL_MILE
    for v in vessels.vessels:
        # every crewed body by her own position, a brain or none (package 60, the design's
        # §4.2: a hull with no far brain, the old ship laid up beside him, was "beyond the
        # range" alongside and put to sleep at once)
        if v.id not in far_nm and v.crew is not None and not v.done and v.position is not None:
            far_nm[v.id] = bearing_and_distance(centre, v.position)[1] / units.NAUTICAL_MILE
    always = stationed_always(world)

    def held_fast(v: Any) -> bool:
        # kept awake whatever the distance: in dealings, or stationed under `always`
        return _dealing(world, v) or (always and _stationed(v))

    def rank(v: Any) -> int:
        # the cap's order: dealings and a hull a model holds first (package 82b), an
        # engagement with them (package 74, step 4: a ship engaging, taking possession or
        # struck within the hour, and the mark of an engaging ship), then a stationed hull,
        # then the rest
        if _dealing(world, v) or model_held(v) or _in_action(world, v):
            return 0
        return 1 if _stationed(v) else 2

    # a cap of nought is a scenario's word that nobody is promoted (the tender's day, truth
    # 7-200, sails her asleep by intent): no allowance is made over it
    over = HELD_OVER_CAP if cap > 0 else 0

    def counted(held: list[Any]) -> int:
        # the cap's count, up to `HELD_OVER_CAP` hulls a model holds left out (package 82b)
        return len(held) - min(over, sum(1 for c in held if model_held(c)))

    # demotions
    for v in list(crewed(world)):
        state = v.crew.captain.state if v.crew.shape == "full" else v.brain.state
        beyond = far_nm.get(v.id, math.inf) > demote_nm
        if (beyond and not held_fast(v)) or state in _NOT_CREWED_STATES:
            demote(world, v)
    # promotions, in the cap's order and then the nearest
    wanted = [
        v
        for v in with_brain
        if (v.crew is None or v.crew.shape == "far")
        and (far_nm[v.id] <= within_nm or (always and _stationed(v)))
        and (v.brain.state or "on passage") not in _NOT_CREWED_STATES
        and getattr(v.brain, "role", "") not in FAR_ONLY_ROLES
    ]
    wanted += [v for v in kept_asleep if far_nm.get(v.id, math.inf) <= within_nm]
    wanted.sort(key=lambda v: (rank(v), far_nm[v.id]))
    for v in wanted:
        held = crewed(world)
        if counted([*held, v]) <= cap:  # a hull a model holds, over the cap by the allowance
            promote(world, v)
            continue
        if rank(v) == 2:
            break
        # the cap full: the farthest crewed ship of a lower rank gives her place
        lower = [c for c in held if rank(c) > rank(v)]
        if not lower:
            break
        farthest = max(lower, key=lambda c: far_nm.get(c.id, 0.0))
        demote(world, farthest)
        promote(world, v)


def far_dangers(world: Any) -> None:
    """A hull a model holds, asleep at far detail, is not half blind (package 82b, item 4;
    `Design-DoorAndVisitor.md` §5): where the cap holds her asleep, her plan keeps her off
    the land and the charted dangers as her rules captain does awake. The leg she stands
    on is tried by the chart as package 88's rule tries it (`Captain._danger_ahead_by_chart`:
    the chart's coast along her head, `Chart.line_shore`, and the charted dangers on her
    track with too little water for her, `Chart.dangers_ahead`, within the doctrine's
    `danger_ahead_nm` and nearer than the leg's own mark, once in `DANGER_AHEAD_AGAIN_S`);
    one that stands into danger is put about by the plan's own order (`far_perform`), said
    in her log as an urgent line, which wakes her captain's station as on a full hull."""
    from freesail.world.captains import DANGER_AHEAD, DANGER_AHEAD_AGAIN_S

    chart = getattr(world, "chart", None)
    vessels = getattr(world, "vessels", None)
    if not DANGER_AHEAD or chart is None or vessels is None:
        return
    tick = int(world.clock.tick)
    for v in list(vessels.vessels):
        hull = getattr(v, "crew", None)
        if v.done or hull is None or getattr(hull, "shape", "") != "far" or not model_held(v):
            continue
        extra = getattr(hull.ship, "extra", None)
        if not isinstance(extra, dict):
            continue
        if tick - int(extra.get("far_danger_tick", -(10**9))) < DANGER_AHEAD_AGAIN_S:
            continue
        what = _far_danger_ahead(hull, v, chart)
        if not what:
            continue
        from freesail.world.signals import far_perform

        extra["far_danger_tick"] = tick
        did = far_perform(world, v, "put her about")
        hull.record(
            Severity.URGENT,
            "plan.danger",
            f"{what[:1].upper()}{what[1:]}: the plan puts her about; she {did} (the far "
            "shape's order: the hull sleeps, and her captain is called).",
            data={"ship": v.id, "what": what, "did": did},
        )


def _pilot_water(hull: Any, plan: list[Any]) -> bool:
    """Whether the far plan's leg in hand is a port's own track in (`Captain._inner_leg`'s
    pilot water, read on the far body's plan, which keeps the marks' places and not their
    kinds): the plan ends at that port's anchor and the leg's mark is one of its `from_sea`
    marks after the first, its `in` marks or its anchorage, the charted way in, which the far
    body sails mark to mark with no account to set her off it (found on truth 7-200: the
    Raven put about by her land ahead between the Sound's mark and Cawsand Bay, and never
    reached Plymouth)."""
    last = plan[-1]
    dealings = getattr(hull, "dealings", None)
    if last[0] != "anchor" or not last[1] or dealings is None:
        return False
    port = (getattr(dealings, "ports", None) or {}).get(last[1])
    if port is None:
        return False
    # the sea's end of the track (its first `from_sea` mark) is where she joins it from the
    # open sea, a leg the check still judges
    marks = [*dealings._track_marks(port, "from_sea")[1:], *dealings._track_marks(port, "in")]
    inner = [m[1] for m in marks] + [port.anchorage.position]
    mark = plan[0][1]
    return any(bearing_and_distance(mark, m)[1] <= units.CABLE for m in inner)


def _far_danger_ahead(hull: Any, v: Any, chart: Any) -> str:
    """The land or a charted danger on the far body's head within the doctrine's reach, in
    the log's words; "" for none (88's test, on the plan's leg: her place and her head)."""
    from freesail.api.readings import AHEAD_ABEAM_M
    from freesail.world.captains import plain_cables
    from freesail.world.geo import destination

    plan = list(getattr(v, "plan", None) or [])
    if not plan or plan[0][0] in ("lie_to", "anchor") or float(v.speed_kn or 0.0) <= 0.0:
        return ""
    doctrine = getattr(getattr(hull, "captain", None), "doctrine", None)
    th = doctrine.threshold if doctrine is not None else (lambda k, d=None: d)
    reach = float(th("danger_ahead_nm", 1.5)) * units.NAUTICAL_MILE
    here, head = v.position, float(v.heading_deg)
    leg = plan[0]
    if leg[0] == "to" and len(leg) > 1 and isinstance(leg[1], Position):
        if bearing_and_distance(here, leg[1])[1] <= reach:
            return ""  # she is making for it
        if _pilot_water(hull, plan):
            return ""  # a port's inner track, where the awake captain does not judge either
    shore = chart.line_shore(here, destination(here, head, reach), 0.0)
    if shore is not None and shore[2]:
        along = bearing_and_distance(here, shore[1])[1]
        return f"the land ahead by the chart, {plain_cables(max(along, units.CABLE))}"
    body = getattr(getattr(hull, "ship", None), "hull", None)
    draught = float(body.spec.draught_m) if body is not None else 2.0
    found = chart.dangers_ahead(here, head, reach, AHEAD_ABEAM_M, tide_m=0.0, wants_m=draught + 1)
    if not found:
        return ""
    f, along, _off, _side = min(found, key=lambda t: t[1])
    return f"{f.name} ahead by the chart, {plain_cables(max(along, units.CABLE))}"


# ---------------------------------------------------------------------------
# A station on another ship, kept across the switch (spec M6 §20; decision 40)
# ---------------------------------------------------------------------------

# The orders the far shape works, in the plan layer's own terms (spec M6 §20: "courses
# shaped, sail made or shortened as a state, heaving to, the chase and the intent's
# changes"); everything else of the ship's is refused in words naming these, and the
# readings, the deck's conversation and the book's listing are answered as at full
# detail, from what the far body has.
FAR_SHAPE_WORDS = (
    "shape a course for <a place or a position>",
    "steer <a course>",
    "heave to",
    "fill away",
    "give chase",
    "haul off",
    "make sail",
    "shorten sail",
    "come to an anchor",
    "weigh",
    "keep the station",
)
# The acts that need no physics (package 84, step 4; the design's §2.5): a person's (going
# ashore and coming aboard, the waterman, the port's places, a word said), the port's (the
# boat for the prices or a purchase, buying and selling, the yard, the hands entered), the
# free lines, the needs, the readings, the books and the conversation, all through the
# ship's grammar with her dealings and the world's registry, whatever her shape; by the
# vocabulary's object of the verb.
COARSE_OBJECTS = frozenset(
    {"person", "port", "free", "needs", "query", "book", "allowance", "station"}
)
COARSE_WORDS = (
    "go ashore, come aboard and hire a waterman",
    "go to a place ashore, say, ask and tell, give and take",
    "send the boat ashore for the prices or a purchase",
    "buy and sell, demand of the yard, take in water and provisions, enter hands",
    "the colours, a signal and a hail",
)
FAR_SHAPE_REFUSAL = (
    "Her hull sleeps (she is at far detail): her body is the plan's, and the orders that "
    "work it are " + ", ".join(FAR_SHAPE_WORDS) + "; the acts that want no physics are hers "
    "as at full detail (" + "; ".join(COARSE_WORDS) + "); the readings, the conversation and "
    "the book's listing are answered. The helm's detail, the sails by name, the guns and the "
    "evolutions want her awake, and the whole surface returns when the cap wakes her, with "
    "no reseat."
)


class NotOnTheSea(ValueError):
    """A ship asked for by a station that is not there, or has nobody to be seated for."""


def station_world(parent: World, words: str) -> tuple[Any, CrewedWorld]:
    """The World a station on another ship is seated in (`--station captain --ship <id>`):
    the vessel by her id or her name, her crewed World (promoted when she is within the
    range, else made in the far shape, where it mirrors the far body for the station's
    readings until the promotion brings the full surface back beneath the same station).
    Refused in words (`NotOnTheSea`) for a ship not on the sea or one without a captain of
    her own (no intent: give her one with `ship "<name>": intent <words>`)."""
    vessel = parent.vessels.find(words)
    if vessel is None or vessel.done:
        names = ", ".join(v.name for v in parent.vessels.active() if v.description) or "none"
        raise NotOnTheSea(f"No ship named {words!r} is on the sea; the sail: {names}.")
    if vessel.brain is None:
        raise NotOnTheSea(
            f"{vessel.name} has no captain of her own to be seated for: give her an intent "
            f"first (the world order 'ship \"{vessel.name}\": intent <the intent>')."
        )
    if vessel.crew is not None:
        return vessel, vessel.crew
    centre = parent.position
    nm = (
        bearing_and_distance(centre, vessel.position)[1] / units.NAUTICAL_MILE
        if centre is not None
        else math.inf
    )
    # the budget the scenario or the flags set (`settings`; found on the way in package
    # 84, step 4: the seat read the build machine's constants and promoted a ship under a
    # scenario whose cap was nought)
    cap, range_nm, _ = settings(parent)
    full = nm <= range_nm and len(crewed(parent)) < cap
    crew = make_hull(parent, vessel)
    if not full:
        crew.awake = False
        vessel.detail = "far"
        crew.record(
            Severity.NOTABLE,
            "crew.demoted",
            f"{vessel.name} at far detail: beyond the range of the ship, her body is the "
            "plan's; a station here works it in the plan layer's shape (a course shaped, sail "
            "as a state, heaving to, the chase, the intent) until she is near again.",
            data={"id": vessel.id},
        )
    return vessel, crew


def _place_for(world: World, words: str) -> tuple[Position, str] | None:
    from freesail.world.ships import place_position

    return place_position(world, words)


def far_order(crew: CrewedWorld, text: str) -> tuple[str, str, dict[str, Any]] | None:
    """An order of the far shape carried out on the far body (the plan): (kind, the
    line, data); None when the words are none of the far shape's. Refused in words
    (OrderError) when a place is not the chart's."""
    import re

    from freesail.orders.errors import OrderError

    v = crew.vessel
    brain = v.brain
    low = " ".join(text.lower().split()).rstrip(".")
    m = re.match(r"^(?:shape|lay) (?:a |the )?course for (?P<place>.+)$", low)
    if m:
        # the marks as the captain wrote them (their case), the place as the chart finds it
        said = " ".join(text.split()).rstrip(".")
        place, _, via = (x.strip() for x in said[-len(m.group("place")) :].partition(" via "))
        ports = getattr(crew.parent, "ports", None)
        port = ports.find(place) if ports is not None else None
        if port is not None:
            # a port: by its tracks and the marks named, under the land guard (package 84,
            # step 4; the study's finding 4: one straight leg sent her across a cape)
            from freesail.world.ships import port_course

            try:
                plan = port_course(crew.parent, v, port, via)
            except ValueError as e:
                raise OrderError(f"{str(e)[:1].upper()}{str(e)[1:]}; she keeps her plan.") from None
            v.saved_plan = None
            v.plan = plan
            v.tack = 0.0
            if brain is not None:
                brain.planned = True
            marks = ", ".join(str(leg[2]) for leg in plan if len(leg) > 2 and leg[2])
            way = f" via {via}" if via else ""
            return (
                "helm.set",
                f"Shaped a course for {port.name}{way} by the tracks: {marks} (the plan's legs).",
                {"place": port.name, "port": port.id, "legs": len(plan), "via": via},
            )
        found = _place_for(crew.parent, m.group("place"))
        if found is None:
            raise OrderError(f"The chart knows no place named {m.group('place')!r}.")
        v.saved_plan = None
        v.plan = [("to", found[0], found[1])]
        v.ordered_mark = found[0]  # she lies to there at its end (package 118)
        v.tack = 0.0
        if brain is not None:
            brain.planned = True
        return "helm.set", f"Shaped a course for {found[1]} (the plan's leg).", {"place": found[1]}
    m = re.match(r"^steer (?P<course>.+)$", low)
    if m:
        try:
            rad = units.parse_course(m.group("course"))
        except Exception:  # noqa: BLE001 - the units' own reader
            rad = None
        if rad is None:
            raise OrderError(f"{m.group('course')!r} is no course to steer.")
        from freesail.world.geo import destination

        far = destination(v.position, units.rad_to_deg(rad) % 360.0, 60.0 * units.NAUTICAL_MILE)
        v.saved_plan = None
        v.plan = [("to", far, f"a course {units.point_name(rad)}")]
        v.ordered_mark = far  # she lies to at its sixty miles' end (package 118)
        v.tack = 0.0
        return "helm.set", f"Helm ordered: steer {units.point_name(rad)} (the plan's course).", {}
    if low in ("heave to", "lie to", "bring her to"):
        if not v.plan or v.plan[0][0] != "lie_to":
            v.saved_plan = list(v.plan)
            v.plan = [("lie_to", math.inf)]
        return "ship.hove_to", "Hove to (the far body lies to, drifting a knot to leeward).", {}
    if low in ("fill away", "fill", "get her way on"):
        if v.plan and v.plan[0][0] == "lie_to" and not v.saved_plan:
            # lying to where nothing was saved to fill away on (package 118: at the end of a
            # course the director gave, an empty plan put her out of the world within the
            # hour): her own goal's voyage again where she has one, laid from where she
            # lies; refused in words where she has none, and she lies to as she was
            goal = str(getattr(v, "goal", "") or "")
            if not goal:
                raise OrderError(
                    f"{v.name} has no course to fill away on: she lies to as she was until a "
                    "course is shaped for her ('shape a course for <a place>')"
                )
            from freesail.world.ships import _goal_plan

            try:
                plan, cycle, _kept = _goal_plan(crew.parent, goal, v.position)
            except ValueError as e:
                raise OrderError(f"{v.name} cannot fill away on her voyage: {e}") from None
            v.plan, v.cycle = plan, cycle
            v.ordered_mark = None
            v.lying_to_s = 0.0
            v.tack = 0.0
            return "ship.filled_away", f"Filled away, on her own voyage again ({goal}).", {}
        if v.plan and v.plan[0][0] == "lie_to":
            v.plan = list(v.saved_plan or [])
            v.saved_plan = None
            v.lying_to_s = 0.0
        return "ship.filled_away", "Filled away; the plan's leg again.", {}
    if low in ("give chase", "chase", "chase the stranger", "stand after her"):
        if brain is None:
            return None
        from freesail.world.brains import HAIL_REACH_M, perceive_vessel

        p = perceive_vessel(crew.parent, v, brain)
        near = brain._nearest_stranger(p)
        if near is None:
            raise OrderError("No sail in sight to chase.")
        brain._stranger = str(near["id"])
        v.saved_plan = v.saved_plan or list(v.plan)
        v.plan = [("chase", brain._stranger, HAIL_REACH_M)]
        return "helm.set", f"Gave chase to {near.get('known') or 'a sail'} {near['relative']}.", {}
    if low in ("haul off", "haul off from her", "bear up and run"):
        if brain is None:
            return None
        from freesail.world.brains import perceive_vessel

        p = perceive_vessel(crew.parent, v, brain)
        near = brain._nearest_stranger(p)
        if near is None:
            raise OrderError("No sail in sight to haul off from.")
        brain._stranger = str(near["id"])
        v.saved_plan = v.saved_plan or list(v.plan)
        v.plan = [("away", brain._stranger)]
        return (
            "helm.set",
            f"Hauled off from {near.get('known') or 'a sail'} {near['relative']}.",
            {},
        )
    if low in ("make sail", "make all sail", "set plain sail", "set all plain sail"):
        v.sail_order = "under plain sail"
        return "sail.set", "Plain sail made (as a state of the far body).", {}
    if low in ("shorten sail", "reef the topsails", "shorten sail for weather"):
        v.sail_order = "under reefed topsails"
        return "sail.reefed", "Sail shortened: the topsails reefed, the courses in (a state).", {}
    if low in ("come to an anchor", "let go the anchor", "anchor", "let go the best bower"):
        if not (v.plan and v.plan[0][0] == "anchor"):
            v.saved_plan = list(v.plan)
        v.plan = [("anchor", "")]
        crew._far_anchored = True
        return (
            "ship.anchored",
            "Came to an anchor where she is (the far body rides head to wind).",
            {},
        )
    if low in ("weigh", "weigh anchor", "get under way", "up anchor"):
        if v.plan and v.plan[0][0] == "anchor":
            v.plan = list(v.saved_plan or [])
            v.saved_plan = None
        if not v.plan and brain is not None:
            brain.planned = False
            brain._plan()
        return "ship.under_way", "Under way again; the plan's leg.", {}
    if low in ("keep the station", "back to the station", "resume the station"):
        if brain is None or brain.intent is None or brain.intent.kind != "station":
            raise OrderError("She has no station to keep: her intent is not a station's.")
        brain._enter("keeping station")
        return "helm.set", "The station kept again (the plan's square about it).", {}
    # package 71: the colours, the lights and the signals on a far body (the director's
    # `ship "X": order hoist false colours`, `... make the signal to tack`), by the signals'
    # own performer; None when the words are none of theirs
    from freesail.world.signals import far_order_words

    done = far_order_words(crew.parent, v, text)
    if done is not None:
        return done
    return None


def _is_a_reading(crew: CrewedWorld, text: str) -> bool:
    """Whether the words ask a reading, a query or the deck's conversation (the standing
    listing and the book's listing among them), which her captain reads for himself and the
    director's hand does not give (`_READING_WORDS`); as before package 84's step 4, which
    widened the far shape's own routing to `_needs_no_physics`."""
    from freesail.orders import prompt, read_whole, stations
    from freesail.orders.errors import OrderError
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.standing import grammar as standing
    from freesail.world import books

    ship = crew.ship
    from freesail.orders import signals as signal_orders

    if signal_orders.recognises(text, ship) is not None:
        # package 71: the colours, a signal or the hail of a sail are orders of hers (the
        # stations' grammar would take 'hail her' for a hail of the deck)
        return False
    if stations.recognises(text, ship) is not None:
        return True
    if standing.recognises(text) in ("standing orders", "show standing order"):
        return True
    if books.recognises(text):
        return True
    vocab = load_vocabulary()
    try:
        order = read_whole(ship, text, vocab)
    except OrderError:
        try:
            return prompt.answer_unparsed(ship, text, vocab) is not None
        except OrderError:
            return False
    return order.verb in vocab.readings


def _needs_no_physics(crew: CrewedWorld, text: str) -> bool:
    """Whether the words ask a reading, a query or the deck's conversation, or (package 84,
    step 4) an act that needs no physics, which the far shape answers through the ship's
    grammar: nothing of them moves the body, and a sleeping hull's dealings and the world's
    registry carry them (a person goes ashore by the boat's job, a thing is taken, a word
    is heard by spot). The plan's words and the signals are the far body's (`far_order`);
    the hail of a sail is words by the trumpet and goes through the grammar."""
    from freesail.orders import parse, prompt, stations
    from freesail.orders.errors import OrderError
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.standing import grammar as standing
    from freesail.world import books

    ship = crew.ship
    from freesail.orders import signals as signal_orders

    signal = signal_orders.recognises(text, ship)
    if signal is not None:
        # package 71: the colours, a signal or the hail of a sail are orders of hers (the
        # stations' grammar would take 'hail her' for a hail of the deck); the hail alone
        # wants no hoist and goes through the grammar (step 4)
        return signal == "hail"
    if stations.recognises(text, ship) is not None:
        return True
    if standing.recognises(text) in ("standing orders", "show standing order"):
        return True
    if books.recognises(text):
        return True
    vocab = load_vocabulary()
    try:
        order = parse(ship, text, vocab)
    except OrderError:
        try:
            return prompt.answer_unparsed(ship, text, vocab) is not None
        except OrderError:
            return False
    if order.verb in vocab.readings:
        return True
    spec = vocab.verbs.get(order.verb)
    return spec is not None and spec.object in COARSE_OBJECTS


def submit_far(crew: CrewedWorld, text: str, actor: str, said: str | None, routine: bool) -> Any:
    """`World.submit` in the far shape: a far-shape order on the plan, a reading or the
    conversation through the grammar, anything else refused in words."""
    from freesail.orders.errors import OrderError

    text = " ".join(text.split())
    if _needs_no_physics(crew, text):
        with crew.world.as_hull(crew):
            return crew.world._submit_awake(text, actor=actor, said=said, routine=routine)
    try:
        found = far_order(crew, text)
    except OrderError as e:
        return crew.record(
            Severity.ROUTINE,
            "order.rejected",
            f"Order not carried out ({text!r}): {e}",
            actor=actor,
            data={"order": text, "reason": str(e)},
        )
    if found is None:
        return crew.record(
            Severity.ROUTINE,
            "order.rejected",
            f"Order not carried out ({text!r}): {FAR_SHAPE_REFUSAL}",
            actor=actor,
            data={"order": text, "reason": FAR_SHAPE_REFUSAL, "far_shape": True},
        )
    kind, words, data = found
    crew.record(
        Severity.ROUTINE,
        "order.accepted",
        f"{said}." if said else f"Order: {text}.",
        actor=actor,
        data={"order": text, "far_shape": True},
    )
    return crew.record(Severity.ROUTINE, kind, words, actor=actor, data=data | {"far_shape": True})


def shape_words(crew: CrewedWorld) -> str:
    """The notice a station on another ship is given of her shape (spec M6 §20: the
    sample says which)."""
    v = crew.vessel
    if getattr(v, "boat", False):
        # a ship's boat manned as a hull (package 82, item 6)
        return (
            f"{v.name}, a hull of the one world under your oars: her oars, her lug and her "
            "helm yours (give way, easy all, lie on your oars, pull for a mark, step the mast "
            "and set the lug, come alongside), the readings hers, her ship a sail in sight."
        )
    if crew.shape == "far":
        return (
            f"{v.name}'s hull sleeps (she is at far detail, beyond the cap's reach): her body "
            "is the plan's, moved once a minute by her polar in the wind at her. Your orders "
            "work it in the plan layer's shape: " + ", ".join(FAR_SHAPE_WORDS) + ". The acts "
            "that want no physics are yours as at full detail: " + "; ".join(COARSE_WORDS) + " "
            "(the boat's errands by the plan's time, the words heard by whoever is at that "
            "place). The readings are the far body's (her place, the wind, what her lookout "
            "sees); the sails, the hands and the book are as they stood when she was last "
            "awake. When the cap wakes her again the whole surface returns beneath this "
            "station, with no reseat, and the log says so."
        )
    return (
        f"{v.name} is awake, a hull of the one world: her hull and rig under the physics, "
        "her company at their stations, every order of the ship's yours."
    )


# ---------------------------------------------------------------------------
# The director's hand (spec M7b §3; package 62): an order of a ship's own grammar given to
# her captain's station as his own
# ---------------------------------------------------------------------------

# How long her captain holds by an order given over his head before his intent is his
# again (the lead's reading of the brief, item 1: a heave-to held until the director's next
# order to her or a glass, then his intent again; judgement: a glass is long enough for a
# boat to board and search and for his own rules not to undo the order at their next
# judgement, short enough that a forgotten order does not keep her lying to all day). The
# director's next order to her sets it again from then; `carry on` ends it sooner.
HAND_HOLD_S = 1800
# The words that give her back to her captain before the glass is out (`captain: carry
# on`'s word, said of another ship).
CARRY_ON_WORDS = ("carry on", "carry on with your intent", "as you were")

# The hold named (package 66; the dispatches test's finding 4: steering a frigate across
# eight miles of sea took two orders and still failed, a glass being three miles and a half
# at seven knots): `... for a watch`, `... for two glasses`, `... for an hour`, or `...
# until <an event>`, the hold so named in place of the glass. An event she is held until
# ends it when it comes to her, or a day at most (judgement: a forgotten order does not
# keep her lying to for ever; a day is longer than any chase or passage the hand is for).
HOLD_UNTIL_MAX_S = 24 * 3600
HOLD_SPANS_S = {"glass": 1800, "hour": 3600, "watch": 4 * 3600, "day": 24 * 3600}
_COUNTS = {
    "a": 1,
    "an": 1,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
}
# The events a hold may be named until, by their words (`hold_event_came`): her own, read
# from her truth as her captain perceives it (`brains.perceive_vessel`).
HOLD_EVENTS: dict[str, str] = {
    "a sail within hail": "hail",
    "a sail in hail": "hail",
    "within hail": "hail",
    "a sail sighted": "sail",
    "a sail in sight": "sail",
    "a landfall": "land",
    "landfall": "land",
    "land in sight": "land",
    "the land in sight": "land",
    "hove to": "hove to",
    "she is hove to": "hove to",
    "at anchor": "anchor",
    "anchored": "anchor",
}
# The events in the words a refusal names them by, one for each.
HOLD_EVENT_NAMES = ("a sail within hail", "a sail in sight", "a landfall", "hove to", "at anchor")
_HOLD_TAIL = re.compile(
    r"^(?P<order>.+?)\s+(?:for\s+(?P<n>a|an|one|two|three|four|five|six|seven|eight|\d+)\s+"
    r"(?P<unit>glass(?:es)?|hours?|watch(?:es)?|days?)|until\s+(?P<until>.+?))\s*$",
    re.I,
)


def hold_of(text: str) -> tuple[str, int | None, str]:
    """(the order, the hold in seconds or None for the default, the event's key or "")
    from the hand's words: 'give chase for a watch' -> ('give chase', 14400, ''); 'heave
    to until a sail within hail' -> ('heave to', None, 'hail'). Raises ValueError in words
    for an event a hold cannot be named until."""
    m = _HOLD_TAIL.match(" ".join(str(text).split()))
    if m is None:
        return text, None, ""
    order = m.group("order").strip()
    if m.group("until") is not None:
        said = " ".join(m.group("until").lower().split()).rstrip(".")
        key = HOLD_EVENTS.get(said) or HOLD_EVENTS.get(said.removeprefix("the "))
        if key is None:
            raise ValueError(
                f"a hold is named until one of her own events ({', '.join(HOLD_EVENT_NAMES)}), "
                "or for a time ('for a watch', 'for two glasses', 'for an hour')"
            )
        return order, None, key
    n_word = m.group("n").lower()
    n = int(n_word) if n_word.isdigit() else _COUNTS[n_word]
    unit = m.group("unit").lower().rstrip("s")
    unit = "glass" if unit.startswith("glas") else ("watch" if unit.startswith("watch") else unit)
    return order, n * HOLD_SPANS_S[unit], ""


def hold_event_came(parent: World, vessel: Any, event: str) -> bool:
    """Whether the event a hold was named until has come to her (package 66): a sail within
    hail (four cables) or in sight from her masthead, the land in sight, she hove to, she
    at anchor; read from her truth as her far captain perceives it, whichever body moves
    her (the crewed body is mirrored into the far record every tick)."""
    if not event:
        return False
    from freesail.world.brains import HAIL_REACH_M, perceive_vessel

    if event == "hove to":
        crew = getattr(vessel, "crew", None)
        if crew is not None and crew.shape == "full":
            readings = getattr(crew, "readings", None)
            try:
                said = str(readings.value("manoeuvre_in_hand") or "") if readings else ""
            except Exception:  # noqa: BLE001
                said = ""
            return said == "hove to"
        plan = getattr(vessel, "plan", None) or []
        return bool(plan) and plan[0][0] == "lie_to"
    try:
        p = perceive_vessel(parent, vessel)
    except Exception:  # noqa: BLE001  (a body that cannot be perceived: nothing came)
        return False
    if event == "hail":
        return any(float(s.get("estimate_m", math.inf)) <= HAIL_REACH_M for s in p.strangers)
    if event == "sail":
        return bool(p.strangers)
    if event == "land":
        return bool(p.land_in_sight)
    if event == "anchor":
        return bool(p.anchor_down) or bool(
            getattr(getattr(vessel, "crew", None), "at_anchor", False)
        )
    return False


def hold_words(parent: World, until: int, event: str) -> str:
    """'until 14:30', 'until a sail within hail comes to her (a day at most, 10:01
    tomorrow)'."""
    when = _until_words(parent, until)
    if int(until) - int(parent.clock.tick) >= 24 * 3600 - 60:
        when += " tomorrow"
    if not event:
        return f"until {when}"
    said = next(k for k, v in HOLD_EVENTS.items() if v == event)
    return f"until {said} comes to her (a day at most, {when})"


class _FarBody:
    """The far body as `far_order` reads it, for a vessel with no World of her own: her
    vessel and the parent's sea, which is all the far shape's orders want."""

    def __init__(self, parent: World, vessel: Any) -> None:
        self.parent = parent
        self.vessel = vessel


def captain_held_by(vessel: Any) -> tuple[str, str] | None:
    """(her captain's name, who holds his station: "a model" or "the player at his seat")
    when a model or the player holds the captain's station of her World, kept at full
    detail or in the far shape; None when nobody does (spec M7b §3, the rule of reach)."""
    crew = getattr(vessel, "crew", None)
    if crew is None:
        return None
    from freesail.agents.agent import CAPTAIN
    from freesail.agents.harness import _stations_held

    seat = getattr(crew, "player_seat", None)
    for h in _stations_held(crew):
        if h.station.name != CAPTAIN:
            continue
        who = "the player at his seat" if h is seat else "a model"
        try:
            person = crew.stations.holder(CAPTAIN)
        except Exception:  # noqa: BLE001 - a muster that cannot run binds nobody
            person = None
        return (person.name if person is not None else "her captain"), who
    return None


def _as_said(ship: Any, text: str) -> str:
    """'heave to' -> 'heaving to', by her own ship's grammar where she has one."""
    from freesail.standing.runtime import said_as_done

    try:
        return said_as_done(ship, text)
    except Exception:  # noqa: BLE001 - a far body has no parts to read the words by
        from freesail.evolutions.runner import gerund

        words = text.split()
        return " ".join([gerund(words[0]), *words[1:]]) if words else text


def her_log(parent: World, vessel: Any, text: str) -> None:
    """A line of her own log: her World's when she has one, else the far body's short
    story (`Vessel.story`; spec M7b §12b's ground, since a far ship has no log of her own)."""
    crew = getattr(vessel, "crew", None)
    if crew is not None:
        crew.record(Severity.ROUTINE, "captain.order", text, data={"id": vessel.id})
        return
    vessel.story = (*tuple(getattr(vessel, "story", ()) or ()), (parent.clock.tick, text))


def _until_words(parent: World, until: int) -> str:
    from datetime import timedelta

    when = parent.clock.ship_time + timedelta(seconds=int(until) - int(parent.clock.tick))
    return when.strftime("%H:%M")


def hand(parent: World, vessel: Any, text: str) -> str:
    """**The director's hand** (spec M7b §3; package 62): `text`, an order of her own
    grammar, given to her captain's station as his own. Crewed, through her World as his
    order under his rules' actor, his own domain and nothing more (her grammar refuses what
    he could not do), her log saying it as his ("By the captain: heaving to"); at far detail
    through the far shape's orders (`far_order`, and `submit_far` where a station keeps her
    World in the far shape), the line in her log or the far body's story. Her captain is
    told it came over his head: he holds by it until the director's next order to her or a
    glass (`HAND_HOLD_S`), then sails by his intent again; `carry on` gives her back sooner.
    The rule of reach is the channel's (`orders.reach`). Returns the words for the
    channel's line; raises ValueError in words when she cannot carry it as said."""
    from freesail.world import orders as world_orders

    text = " ".join(str(text).split()).rstrip(".")
    if not text:
        raise ValueError("an order to her captain wants its words ('order heave to')")
    if world_orders.recognises(text):
        raise ValueError(
            "that is an order to the world, not to her: her captain orders his ship, and the "
            "world's orders are the channel's own, given as themselves"
        )
    if text.lower() in CARRY_ON_WORDS:
        return _carry_on(vessel)
    # the hold named (package 66): 'for a watch', 'until a sail within hail'
    text, span, event = hold_of(text)
    if text.lower() in CARRY_ON_WORDS:
        return _carry_on(vessel)
    if event:
        span = HOLD_UNTIL_MAX_S
    until = int(parent.clock.tick) + (HAND_HOLD_S if span is None else span)
    crew = vessel.crew
    full = crew is not None and crew.shape == "full"
    if full:
        words = _hand_crewed(vessel, crew, text, until, event)
    else:
        words = _hand_far(parent, vessel, text, until, event)
    if vessel.brain is None and not full:
        return (
            f"{words}; she has no captain of her own beyond her goal, and the order stands "
            "until the next ('fill away', 'shape a course for <a place>')"
        )
    return (
        f"{words}; her captain holds by it {hold_words(parent, until, event)} or the next "
        "order to her, then sails by his intent again"
    )


_READING_WORDS = (
    "that is a reading or a word on her deck, not an order: her captain reads her for "
    "himself, and the truth reads her for the director"
)


def _hand_crewed(vessel: Any, crew: CrewedWorld, text: str, until: int, event: str = "") -> str:
    from freesail.world.captains import actor_for

    if _is_a_reading(crew, text):
        raise ValueError(_READING_WORDS)
    cap = crew.captain
    said = f"By the captain: {_as_said(crew.ship, text)}"
    e = crew.submit(text, actor=actor_for(cap.state or "on passage"), said=said)
    if e.kind == "order.rejected":
        why = str((e.data or {}).get("reason") or e.text).rstrip(".")
        raise ValueError(f"{vessel.name}'s captain could not give it as said: {why}")
    # one clock since step 6 (a crewed World counted its ticks from her promotion before)
    cap.over_his_head(text, until, event=event)
    return f"{vessel.name}'s captain gave it as his own, at full detail ({said})"


def _hand_far(parent: World, vessel: Any, text: str, until: int, event: str = "") -> str:
    from freesail.orders.errors import OrderError
    from freesail.world.captains import actor_for

    crew = vessel.crew
    brain = vessel.brain
    stash = (
        list(vessel.plan),
        None if vessel.saved_plan is None else list(vessel.saved_plan),
        str(getattr(vessel, "sail_order", "") or ""),
    )
    said = f"By the captain: {_as_said(None, text)}"
    if crew is not None:
        # a station keeps her World in the far shape: the far orders through it, as the
        # station's own are (`submit_far`), her World's log saying it as his
        if _is_a_reading(crew, text):
            raise ValueError(_READING_WORDS)
        actor = actor_for(getattr(brain, "state", None) or vessel.state or "on passage")
        e = submit_far(crew, text, actor, said, False)
        if e.kind == "order.rejected":
            data = e.data or {}
            if data.get("far_shape"):
                raise ValueError(far_no_way(parent, vessel))
            raise ValueError(str(data.get("reason") or e.text).rstrip("."))
        words = e.text.rstrip(".")
    else:
        try:
            found = far_order(_FarBody(parent, vessel), text)  # type: ignore[arg-type]
        except OrderError as e:
            raise ValueError(str(e).rstrip(".")) from None
        if found is None:
            raise ValueError(far_no_way(parent, vessel))
        words = found[1].rstrip(".")
        her_log(parent, vessel, f"{said}.")
    if brain is not None:
        brain.over_his_head(text, until, stash, event=event)
    return f"{vessel.name}'s captain gave it as his own, at far detail ({said}): {words}"


def far_no_way(parent: World, vessel: Any) -> str:
    """Why the far shape cannot carry an order, in words: the orders it carries, and, when
    she is within the promotion's range, that the director may ask for her crewed first."""
    why = (
        f"{vessel.name} is at far detail: her body is the plan's, and the orders the far shape "
        "carries are " + ", ".join(FAR_SHAPE_WORDS)
    )
    centre = parent.position
    if centre is None or vessel.brain is None:
        return why
    cap, within_nm, _ = settings(parent)
    nm = bearing_and_distance(centre, vessel.position)[1] / units.NAUTICAL_MILE
    if nm <= within_nm:
        why += (
            f"; she is within the range of the ship ({nm:.1f} miles), so you may ask for her "
            f"crewed first ('ship \"{vessel.name}\": crewed'), the cap allowing "
            f"({len(crewed(parent))} of {cap} at full detail now), and give it her at full "
            "detail"
        )
    return why


def ask_crewed(parent: World, vessel: Any) -> str:
    """`ship "<name>": crewed` (package 62): a far ship within the promotion's range made a
    crewed ship now, so that an order the far shape cannot carry may be given her at full
    detail; refused in words beyond the range, in a state no ship is crewed in, or with the
    cap full (the owner's budget and the cap's order stand). Returns the words."""
    crew = vessel.crew
    if crew is not None and crew.shape == "full":
        raise ValueError(f"{vessel.name} is at full detail already")
    if vessel.brain is None:
        raise ValueError(
            f"{vessel.name} has no captain of her own to be crewed for: give her an intent "
            f"first ('ship \"{vessel.name}\": intent <the intent>')"
        )
    centre = parent.position
    cap, within_nm, _ = settings(parent)
    nm = (
        bearing_and_distance(centre, vessel.position)[1] / units.NAUTICAL_MILE
        if centre is not None
        else math.inf
    )
    if nm > within_nm:
        raise ValueError(
            f"{vessel.name} is {nm:.1f} miles from the ship, beyond the promotion's range of "
            f"{within_nm:g}: a ship is crewed only near the ship (the owner's budget)"
        )
    held = crewed(parent)
    if len(held) >= cap:
        names = ", ".join(v.name for v in held)
        raise ValueError(
            f"the crewed cap is full ({cap}: {names}); the cap and its order stand (a ship in "
            "dealings with the player first, then a hull with a stationed person, then the "
            "nearest), and she "
            "takes her turn"
        )
    crew = promote(parent, vessel)
    return (
        f"{vessel.name} at full detail: her company mustered, her captain "
        f"{crew.captain.name} in command"
    )


def _carry_on(vessel: Any) -> str:
    """`ship "<name>": order carry on`: her captain given her back before the glass is out,
    his intent and his plan taken up again."""
    crew = vessel.crew
    none = f"{vessel.name}'s captain is under no order of yours: he sails by his intent"
    if crew is not None and crew.shape == "full":
        cap = crew.captain
        if getattr(cap, "over_head_until", None) is None:
            raise ValueError(none)
        cap.take_up_again()
        return f"{vessel.name}'s captain carries on: his intent again"
    brain = vessel.brain
    if brain is None or getattr(brain, "over_head", None) is None:
        raise ValueError(none)
    brain.take_up_again()
    return f"{vessel.name}'s captain carries on: his plan taken up again"
