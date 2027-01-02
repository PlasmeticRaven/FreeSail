"""The navigation orders (spec M5 §15; package 33a): what the captain says to the master.

    heave the log                   the log hove now (it is hove hourly of itself)
    heave the lead                  the hand lead, to twenty fathoms
    heave the deep-sea lead         the deep-sea lead, to a hundred and twenty (the key
                                    `heave the deep sea lead`, as the parser normalises it)
    take a bearing of <mark>        a mark in sight, or "the land", "the light"; a transit
    take a fix [by <mark> and <mark> [and <mark>]]
                                    cross bearings of two or three charted marks in sight,
                                    the account set at their crossing (package 37d)
    work up the reckoning           the day's work on demand
    observe the sun                 the noon sight by order, at noon
    set the reckoning to <lat> <long>   the captain overrides the master
    work my reckoning               the master's slate since the last fix, for a station's
                                    own reckoning; a reading in the reply, never a line
                                    of the log (package 40b; spec M6 §5)
    my reckoning is <lat> <long>    a station's own reckoning, kept beside the master's and
                                    said after the noon's line; it moves nothing
    allow <n> knots of set to <direction>   the captain's own set in the traverse, in the
                                    place of the master's tide until it is handed back
    allow no set                    the captain's word that there is none
    allow the tide by the book      the tide handed back to the master (package 37e)
    shape a course for <place>      the course from the reckoning to a place of the chart,
                                    made good against the tide the master allows (package
                                    37e), with the charted dangers and the land its line
                                    passes (packages 33b and 37e)

and the longitude's (spec M5 §14; package 33b):

    take a sight for the longitude  the time sight against the chronometer
    take a lunar [of the sun | of <star>]   a set of distances; the result an hour later
    wind the chronometer            by order (daily of itself)
    compare the watches             the chronometer against the deck watch
    observe an amplitude            the variation by the sun's rising or setting
    observe an azimuth              the variation by the sun's bearing by day

Each is a verb of `data/vocabulary.yaml` with the object `navigation`: the imperative
grammar takes the words after the verb as they are (`grammar.parse`), and this module
carries the order out through the World's navigation (`ship.extra["navigation"]`,
`freesail.world.reckoning.Navigation`), which keeps the reckoning and writes the lines.
A ship on the endless plane, with no position, has no reckoning and every order here is
refused in words. `orders.handle` hands an order with this object here.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, replace
from typing import Any

from freesail import units
from freesail.orders import errors
from freesail.orders.errors import OrderError
from freesail.orders.grammar import Order
from freesail.physics.oars import sweeps_carried
from freesail.world.geo import name_words, parse_position

__all__ = [
    "NO_RECKONING_WORDS",
    "OWN_RECKONING_VERBS",
    "OWN_REFUSED_WORDS",
    "SLATE_KIND",
    "check",
    "execute",
    "mark_in_sight",
    "own_station",
    "where_is",
]

NO_RECKONING_WORDS = (
    "No reckoning is kept in this ship: the scenario gives her no position, and there is "
    "no sea to be lost on."
)

# An officer's own reckoning (package 40b; spec M6 §5): the slate asked for and his own
# position given back, by the station that keeps it. A book gives neither: a reckoning
# is a man's working, and the standing dialect refuses both at entry
# (`standing.grammar`).
OWN_RECKONING_VERBS = ("work my reckoning", "my reckoning is")
# The slate's kind: a reading answered in the station's reply and never written in the
# log (`core.world.UNLOGGED_KINDS`), as the brief of package 40b has it.
SLATE_KIND = "query.slate"
OWN_REFUSED_WORDS = (
    "A reckoning of one's own is a man's working from the slate, never a book's: "
    "'work my reckoning' and 'my reckoning is' are given at a station, not by a standing "
    "order."
)


def own_station(ship: Any) -> str:
    """The station whose own reckoning an order works or gives, by the order's actor
    (`core.world.ORDER_ACTOR`): the officer of the watch's (a model's or the player's
    seat), or the captain's (the player at the prompt, or the captain's station).
    Refused in words for a standing order's firing and the rules-based captain's
    judgement, and for a station that keeps no reckoning."""
    from freesail.core.world import RULE_ACTOR_PREFIXES
    from freesail.world.reckoning import OWN_STATIONS

    actor = str((getattr(ship, "extra", None) or {}).get("order_actor") or "captain")
    if actor.startswith(RULE_ACTOR_PREFIXES):
        raise OrderError(OWN_REFUSED_WORDS)
    station = actor.split(" (", 1)[0].removeprefix("the ").strip()
    if station in OWN_STATIONS:
        return station
    raise OrderError(f"The {station} keeps no reckoning of his own.")


def _position_or_refuse(rest: str, verb: str) -> Any:
    try:
        return parse_position(re.sub(r"\b(degrees?|minutes?)\b", " ", rest))
    except ValueError:
        raise OrderError(f"'{rest}' is not a position; say '{verb} 49 52 N 6 10 W'.") from None


Result = tuple[str, str, dict[str, Any]]

_SET_RE = re.compile(
    r"^(?P<n>[\w\s./]+?)\s+(?:knots?|kn)\s+(?:of\s+)?set\s+(?:to(?:ward|wards)?\s+(?:the\s+)?)?"
    r"(?P<dir>.+)$"
)
_NO_SET = {"no set", "none", "nothing", "no", "no set at all"}
# `allow the tide by the book` (package 37e): the words after `allow` (or `allow for`)
# that hand the tide back to the master; `work the tide yourself` and its like are verbs
# of their own in the vocabulary and reach the same order.
_BY_THE_BOOK = {
    "the tide by the book",
    "the tide",
    "the tide by the directions",
    "the tide by the epitome",
    "the master's tide",
    "the masters tide",
    "the tide as the books give it",
    "the tide yourself",
    "by the book",
}


def _whose(ship: Any, text: str) -> str:
    """A line of the master's that says "the captain's order", said as the order's own
    giver's when a station gave it under the captain's word (package 37g, item 10: the
    officer of the watch's order is logged as his). The captain's own lines are as they
    were."""
    from freesail.orders.crew import whose_order

    whose = whose_order(ship)
    if whose == "the captain's":
        return text
    return text.replace("the captain's order", f"{whose} order")


def _navigation(ship: Any) -> Any:
    nav = (getattr(ship, "extra", None) or {}).get("navigation")
    if nav is None:
        raise OrderError(NO_RECKONING_WORDS)
    return nav


def _knots(text: str) -> float:
    """A number of knots of set ('one', 'half a', 'a knot and a half', '1.5', 'one and a
    quarter'), by the one reader for numbers (`orders.numbers`; package 37l); 'no' is
    none."""
    from freesail.orders import numbers

    t = " ".join(text.strip().lower().replace("-", " ").split())
    if t == "no":
        return 0.0
    t = t.replace(" knot and a half", " and a half").removesuffix(" knot")
    value = numbers.read_all(t)
    if value is None:
        raise OrderError(
            f"'{text}' is not a number of knots; say 'allow one knot of set to the east'."
        )
    return value


def _course(words: str) -> float | None:
    """A direction in words, with its half or quarter point (package 37l), in radians;
    None when the words are no direction; refused in words when a fraction in them cannot
    be read."""
    try:
        return units.parse_course(words)
    except units.CourseError as e:
        raise OrderError(str(e)) from None


def _position_in(words: str) -> Any:
    """A position in the words ('48 20 N 4 36 W'), or None for a place's name."""
    try:
        return parse_position(re.sub(r"\b(degrees?|minutes?)\b", " ", words))
    except ValueError:
        return None


# A chaser keeps the chase on a steady compass bearing (Luce 1884 p. 553: "by constantly
# keeping the chase on the same compass bearing, the chaser will attain the chase in the
# shortest time possible"; Luce 1866 ch. XXXIII, 'Chasing': the officers "should
# constantly take the bearings"). The first order steers her bearing. Each order after
# it, for the same sail, reads how the bearing has drawn since the last and works the
# lead that brings the drift to nothing, as the master would on the slate: the chase's
# way across the line of sight is the lookout's estimate of her distance times the rate
# the bearing draws, together with his own way across it, which is his own run through
# the water between the two bearings by his course and his log (package 45c:
# `Lookout.own_run`, pegged each minute; it was the course she was on at the second
# bearing, so that a chase begun as she turned read her whole turn as the chase's drift
# and led her across the brig's bows at the cap); the lead off her bearing is the angle
# whose sine is that over his own speed. Everything in it is his (the bearing, the glass,
# the estimate, which is a third out at the worst, his log and his course). The lead is
# capped (judgement: short of the right angle, beyond which she would be running from
# the line of sight; 45 degrees before package 45c, which left a brig crossing at her own
# speed two miles off to cross ahead of her); a bearing that has swung more than
# `CHASE_CROSSED_DEG` since the last is a chase that has crossed her bows or passed close,
# and she is steered for her bearing again (the bearing's drift over the interval says
# nothing of the rate now); and the course is never nearer the wind than she lies
# close-hauled, when she is put close-hauled on the tack nearer the course (judgement).
CHASE_LEAD_MAX_DEG = 70.0
CHASE_CROSSED_DEG = 45.0
CHASE_STEADY_DEG = 0.5  # a drift below this is 'the bearing steady'
CHASE_MIN_INTERVAL_S = 60.0  # two orders within a minute read no drift
# package 71: a chase within the close-hauled angle on the other side of the wind's eye
# is gone about for (False: 45c's law, the tack she is on held; the bisection's switch)
CHASE_TACKS_FOR_HER = True


def _chase_course(world: Any, sighting: Any) -> tuple[float, str, float]:
    """The course to steer for a chase, the words of the bearing's drift and the lead, and the
    course wanted, which the first is where she will lie it; the courses are degrees true."""
    from freesail.evolutions.scripts import closest_she_is_steered

    lookout = world.lookout
    chases = getattr(lookout, "_chases", None)
    if chases is None:
        chases = lookout._chases = {}
    fid = sighting.feature.id
    bearing = float(sighting.bearing_deg)
    tick = int(world.clock.tick)
    heading_deg = units.rad_to_deg(float(world.ship.heading)) % 360.0
    peg = getattr(lookout, "peg_own_run", None)
    run = peg(world) if peg is not None else None
    last = chases.get(fid)
    chases[fid] = (tick, bearing) if run is None else (tick, bearing, run[0], run[1])
    words = ""
    course = bearing
    if last is not None and tick - last[0] >= CHASE_MIN_INTERVAL_S:
        drift = units.rad_to_deg(units.wrap_pi(math.radians(bearing - last[1])))
        way = (
            "aft"
            if (drift > 0) == (units.wrap_pi(math.radians(bearing - heading_deg)) < 0)
            else "forward"
        )
        if abs(drift) < CHASE_STEADY_DEG:
            words = ", the bearing steady"
        elif abs(drift) > CHASE_CROSSED_DEG:
            words = (
                f", drawing {way} {abs(drift):.0f} degrees since the last: she has crossed, "
                "and the course is laid for her bearing again"
            )
        else:
            words = f", drawing {way} {abs(drift):.0f} degrees since the last"
            lead = drift
            dyn = getattr(world.ship, "dyn", None)
            speed = float(dyn.speed) if dyn is not None else 0.0
            estimate = getattr(sighting, "estimate_m", None)
            if estimate and speed > 0.1:
                dt = float(tick - last[0])
                rate = math.radians(drift) / dt  # rad/s, clockwise
                if run is not None and len(last) >= 4:
                    # his own way across the line of sight, from his run between the
                    # bearings, across the mean of the two
                    mean = math.radians(last[1] + drift / 2.0)
                    de, dn = run[0] - float(last[2]), run[1] - float(last[3])
                    own_across = (de * math.cos(mean) - dn * math.sin(mean)) / dt
                else:
                    own_across = speed * math.sin(math.radians(heading_deg - bearing))
                across = (float(estimate) * rate + own_across) / speed
                lead = units.rad_to_deg(math.asin(max(-0.95, min(0.95, across))))
            lead = max(-CHASE_LEAD_MAX_DEG, min(CHASE_LEAD_MAX_DEG, lead))
            course = (bearing + lead) % 360.0
            side = "starboard" if lead > 0 else "larboard"
            words += f", the course led {abs(lead):.0f} degrees to {side} of her"
    # never nearer the wind than she lies close-hauled, but at her sweeps in a calm
    wanted = course % 360.0
    wind_from = units.rad_to_deg(float(world.wind.direction_from)) % 360.0
    closest = units.rad_to_deg(closest_she_is_steered(world.ship))
    off = units.rad_to_deg(units.wrap_pi(math.radians(course - wind_from)))
    if abs(off) < closest:
        # on the tack she is on: her head's side of the wind's eye (a chase dead to
        # windward is not a reason to put her about every glass); package 71: a chase
        # that lies plainly on the other side of the eye (more than a point off it) is
        # gone about for, since holding the tack she is on opens her (the encounter's
        # frigate held NNW with the privateer on her larboard quarter, SW by S)
        side = 1.0 if units.wrap_pi(math.radians(heading_deg - wind_from)) >= 0 else -1.0
        her_side = 1.0 if off >= 0 else -1.0
        if CHASE_TACKS_FOR_HER and her_side != side and abs(off) > EYE_POINTS * 11.25:
            side = her_side
            words += ", on the other tack"
        course = (wind_from + side * closest) % 360.0
        words += ", as near the wind as she will lie"
    return course, words, wanted


def chase_course_now(world: Any, sighting: Any) -> float:
    """The course `give chase` would steer now, asked and not ordered (carried fault 567): the
    bearing he works the next lead from is left as his last order pegged it."""
    chases = getattr(world.lookout, "_chases", None) or {}
    pegged = chases.get(sighting.feature.id)
    course, _, _ = _chase_course(world, sighting)
    if pegged is None:
        world.lookout._chases.pop(sighting.feature.id, None)
    else:
        world.lookout._chases[sighting.feature.id] = pegged
    return course


# ---------------------------------------------------------------------------
# The helm through the wind (package 37m; the owner's ruling 3 of 2026-10-09, spec M6 §31,
# decision 39): one judgement of a course against her head and the wind, shared by
# `steer <course>`, the points orders (`come up`, `bear away`, `steer two points to
# starboard`), `shape a course for` and `give chase`. She is steered, put about, worn,
# gybed or kept full and by as the ship and the course allow, and the line says which,
# so that a captain reading it may countermand.
# ---------------------------------------------------------------------------

# A course shaped nearer the wind than close-hauled and half a point is not laid
# (package 35's rule for the pilot's course, `evolutions.scripts`): she is kept full and
# by on the tack that points nearer the course. The helm's own orders (`steer`, the
# points orders) are laid at the close-hauled angle itself, and on the tack she is on
# they are carried out as given however near the wind: pinching her is the captain's to
# order (Fincham 1843, art. 99, the sails "just lifting"; truths 1, 2 and 25 steer her
# up so), and the line warns when the course lies in the wind's eye.
COURSE_NOT_LAID_MARGIN_POINTS = 0.5
# "The wind's eye": the point the wind blows from. A helm order within a point of it is a
# course in the wind's eye, steered as given and said to take her aback (the owner's
# ruling 3); judgement, a point either side, since the wind is named to the point and
# wanders about it.
EYE_POINTS = 1.0
# the point either side of it taken whole: N by W is in the eye of a northerly, though the
# wind's own figure wanders a degree from its point
EYE_ALLOWANCE = units.deg_to_rad(1.0)
# Way enough to stay: the tack's own precondition (`data/evolutions/tack.yaml`, two
# knots); under it a ship that must cross the wind's eye is worn, "when ... the vessel
# has not sufficient headway for tacking" (Luce 1866, ch. XXIV, 'Wearing').
STAY_MIN_KN = 2.0
# A vessel with a square sail set and this much way on is worn for a course through the
# wind's wake (a knot: under that she is drifting, and a wear would not come round); and
# a ship that must cross the wind's eye without way to stay is worn with no less.
WEAR_FOR_IT_MIN_MS = 0.5
# The headway a ship must have for the helm to hold a course for her sail, and for a missed
# tack of the helm's to be answered by a held wear (package 133's two helm rules): 0.5 m/s,
# the figure above taken of headway alone. JUDGEMENT (the lead's ruling of 2026-12-04):
# with none she is drifting or going astern, to hold her full and by gathers nothing, and
# the helm does for her as it did before the package. Without it the frigate of the station
# gale, filling away with sternway on her, was held and took the ground at 60,780 s.
HEADWAY_TO_HOLD_MS = 0.5
# Under this much way she is "from rest" for a course too near the wind (`judge_course`): a knot,
# the lead's ruling of 2026-12-04 on carried fault 27.
FROM_REST_KN = 1.0
# A turn by the stern of eight points or less keeps the wind abaft the beam at both ends,
# where a square sail fills however its yard is braced: running, the wind brought from one
# quarter to the other, it is the helm's, the trim following (the St Mary's pilot's
# approach in `tests/test_ports.py`, steered by the bearing a minute at a time, came 78
# degrees round from a run and was worn for it, and she struck the Nut Rock). A longer
# turn brings the wind forward of the beam on the new side with the yards still braced
# for the old: what laid every square sail aback in the cruise's chase (the fold-in of
# m5c-c, whose guard counted turns of more than six points). Judgement.
WAKE_HELM_POINTS = 8.0
# Under this she has no steerage way: the course is steered as given, as it always was,
# for there is no turn to judge (a ship gathering way from rest, a ship drifting).
STEERAGE_WAY_MS = 0.1
# The course given when she gathers way, not at the aweigh (package 58b, item 4; the lead's
# wave-2 playtest, finding 4: the standing order `at the anchor aweigh then steer E` put
# the Éclair's helm for E the moment the anchor broke out, before she had cast or had way,
# and her head fell off to the south with the land a cable on the bow, as in the owner's
# first cruise). After weighing, a course given her (a helm order, a course shaped, a
# chase's) is held while she casts and until she has this much way through the water with
# her sails drawing, and given then (`keep_course_pending`); the cast and the course the
# get-under-way ends on are the evolution's own. Judgement: a knot, the way at which a
# ship answers her helm, the period's "she gathers way".
GATHERED_WAY_KN = 1.0
# The weighing evolutions and their phases once the anchor is aweigh: casting and under
# way for `get under way`, the anchor hove up and catted for `weigh` alone.
WEIGHING_PHASES: dict[str, tuple[str, ...]] = {
    "get_under_way": ("cast", "under_way"),
    "weigh_anchor": ("hoist", "cat_and_fish"),
}


def _has_way(ship: Any) -> bool:
    """A knot of headway through the water (`GATHERED_WAY_KN`), a sail set and none of
    hers aback: she has gathered way."""
    from freesail.physics.hull import hull_state

    dyn = getattr(ship, "dyn", None)
    if dyn is None or float(dyn.u) < units.knots_to_ms(GATHERED_WAY_KN):
        return False
    if hull_state(ship).seconds_aback > 0.0:
        return False
    return any(sl.is_set for sl in ship.sails.values())


def gathering_way(ship: Any) -> bool:
    """Whether she has weighed and not yet gathered way (package 58b, item 4): a weighing
    in hand with the anchor aweigh, still casting, or cast (or hove up alone) and without
    a knot of way and her sails drawing (`_has_way`)."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    for inst in getattr(runner, "instances", None) or []:
        phases = WEIGHING_PHASES.get(inst.evo.id)
        script = getattr(inst, "script", None)
        if phases is None or script is None or inst.waiting or script.status != "running":
            continue
        if getattr(script, "phase", "") not in phases:
            continue
        if script.phase == "cast":
            return True
        return not _has_way(ship)
    return False


# The manoeuvres a course is handed to while they are in hand (`give_course`).
COURSE_MANOEUVRES = ("tack", "wear")


@dataclass(frozen=True)
class Judgement:
    """What the helm is to do for a course: `branch` is 'helm' (steered as given),
    'aback' (steered as given, in the wind's eye), 'full_and_by' (kept full and by on the
    tack she is on), 'tack' or 'wear' (the manoeuvre ordered for the course), 'gybe'
    (steered round by the stern, a fore-and-after's boom coming over), or 'in_hand' (a
    tack or a wear in hand takes the course as she comes round), or 'pending' (across the
    wind with too little way: kept full and by and the course held till she has way,
    `keep_course_pending`; since package 58b also a course given after weighing before she
    has gathered way, `gathering_way`). `course` is the heading
    she is to have at the end (radians true): the course, or the close-hauled course on
    the tack she is kept full and by on; `words` the clause the line says."""

    branch: str
    course: float
    words: str = ""
    full_and_by: bool = False
    tack: str = ""
    # 'eye' or 'wake', for a course held till she has way ('pending'); 'way' for one held
    # since the aweigh till she has gathered way (package 58b); 'sweeps' for one held till her
    # sweeps pull (package 90, A7)
    crossing: str = ""
    helm_order: bool = False
    # a course across the eye held because her ordered sail is still making (package 133)
    for_sail: bool = False
    # not given her: no room to wear for it nor to hope for a tack, and she is kept on her tack to
    # claw off (carried fault 571: what waits or is held for the course before it is hers still)
    refused: bool = False
    # nor the course asked for, but the nearest with water for her (carried fault 650)
    instead: bool = False
    # a course held because there is no room to wear for it, till she has the way to stay (599)
    no_room: bool = False
    # the course ordered (radians true) where she is not to be steered for it, the wind not letting
    # her lie it: kept for her sweeps (`hold_for_her_sweeps`; package 90, A7)
    not_laid: float | None = None


def _side(x: float) -> str:
    """The tack of a heading `x` radians from the wind's eye: the wind over the starboard
    side when her head lies to the left of it."""
    return "starboard" if x < 0.0 else "larboard"


def _crosses(now: float, to: float, wind_from: float, wake_from: float | None = None) -> str | None:
    """Which of the wind's eye ('eye') and its wake ('wake') the shorter turn from her
    head `now` to `to` passes through; None when it passes through neither, the course
    lying on the tack she is on. A turn through the wake of `WAKE_HELM_POINTS` or less is
    the helm's (`WAKE_HELM_POINTS`). The wake is the mean wind's, but where her head lies
    between it and the wake of `wake_from`, the wind her sails feel (`sails_wind_from`): there
    her sails feel the wind on the other side of her stern from the mean wind's (the owner's
    T-w). Elsewhere the wind her sails feel swings aft as she bears away and is astern where the
    mean wind is, so that its wake as she lies now is not the one she turns through: close-hauled
    at speed it lies two points or so beyond the mean wind's, and a course between the two was
    given to the helm, her yards left braced for the old tack (the frigate's chase of
    `tests/test_ships.py`, the audit of m5c-c's C2, moved by `c477f93b`)."""
    turn = units.wrap_pi(to - now)
    wake = wind_from + math.pi
    if wake_from is not None:
        sails = wake_from + math.pi
        between = abs(units.wrap_pi(now - wake)) + abs(units.wrap_pi(now - sails))
        if between <= abs(units.wrap_pi(sails - wake)) + 1e-9:
            wake = sails
    for mark, name in ((wind_from, "eye"), (wake, "wake")):
        to_mark = units.wrap_pi(mark - now)
        if to_mark != 0.0 and (turn > 0) == (to_mark > 0) and abs(to_mark) < abs(turn):
            if name == "wake" and abs(turn) <= WAKE_HELM_POINTS * units.POINT + 1e-9:
                return None
            return name
    return None


def sails_wind_from(ship: Any, wind_from: float) -> float:
    """The wind her sails feel, as the bearing it blows from: her head and the apparent wind's
    angle on her bow (+ on the starboard side); the mean wind `wind_from` where she has no reading
    yet. A turn across the wind by the stern is judged by it where her head lies between its wake
    and the mean wind's (`_crosses`; the owner's answer T-w of 2026-12-05, "The wind her sails
    feel"): running before the wind, her head can lie a fraction of a degree to one side of the
    mean wind's wake and her sails' wind some degrees to the other, and a turn judged by the mean
    wind was given to the helm, her lateens left on their masts to windward (her report's section
    35.13)."""
    dyn = getattr(ship, "dyn", None)
    if dyn is None or float(getattr(dyn, "apparent_wind_speed", 0.0)) <= 0.0:
        return wind_from
    return units.wrap_2pi(float(dyn.heading) + float(dyn.apparent_wind_angle))


def _square_sail_set(ship: Any) -> bool:
    """A square sail set: a vessel whose long turn by the stern is a wear, her yards to be
    braced round as the wind comes over (the fold-in of m5c-c for a square-rigged ship;
    the lead's ruling on package 37m for a fore-and-after with a square sail set, the
    topsail schooner's fore topsail and topgallant, the cutter's square sail and topsail,
    whose yards gybed by the helm were still braced for the old tack and laid her aback).
    With none set, a fore-and-after gybes by the helm, her boom coming over."""
    return any(sl.is_set and sl.cls == "square" for sl in ship.sails.values())


def manoeuvre_in_hand(ship: Any) -> Any:
    """The tack or the wear in hand (begun and running), or None."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    for inst in reversed(getattr(runner, "instances", None) or []):
        script = getattr(inst, "script", None)
        if (
            inst.evo.id in COURSE_MANOEUVRES
            and script is not None
            and not inst.waiting
            and script.status == "running"
            and script.phase != "ready"
        ):
            return inst
    return None


def tack_waiting(ship: Any) -> Any:
    """A tack ordered that waits its turn behind other work (getting her under way), or None."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    waits = (i for i in getattr(runner, "instances", None) or () if i.evo.id == "tack")
    return next((i for i in waits if i.waiting and i.script is not None), None)


def judge_course(
    ship: Any,
    course: float,
    helm_order: bool,
    stay_kn: float = STAY_MIN_KN,
) -> Judgement:
    """`_judge_course`, a tack's or a wear's judgement carrying whose order the course was, so
    that the course can be held again if the manoeuvre is refused when its turn comes
    (`course_manoeuvre_refused`; package 133, carried fault 29)."""
    from freesail.evolutions.sweep_scripts import about_to_pull

    judged = _judge_course(ship, course, helm_order, stay_kn)
    by_the_wind = judged.branch not in ("helm", "in_hand") and judged.crossing not in (
        "way",
        TILL_ROUND,
    )
    if by_the_wind and about_to_pull(ship):
        # her sweeps are being got out in a calm, and she will lie any course when they pull: it
        # is held for the two or three minutes it takes, and not judged by a wind there is not.
        # Before, `sweep her` and a course given with it kept her full and by, and when the sweeps
        # pulled she went where the air of her own way sent her (package 90, A7; the play
        # reader's must: the brig off the Manacles put ashore by it)
        words = (
            f"{units.format_heading(course)} is held till her sweeps pull, and given her then: "
            "there is too little wind to lay it by"
        )
        return Judgement("pending", course, words, crossing="sweeps", helm_order=helm_order)
    by_the_wind = judged.branch in ("full_and_by", "gybe", *COURSE_MANOEUVRES)
    if judged.full_and_by and by_the_wind and not judged.refused:
        judged = replace(judged, not_laid=course)
    if judged.branch in COURSE_MANOEUVRES and judged.helm_order != helm_order:
        return replace(judged, helm_order=helm_order)
    return judged


def _judge_course(
    ship: Any,
    course: float,
    helm_order: bool,
    stay_kn: float = STAY_MIN_KN,
    sail_first: bool = True,
) -> Judgement:
    """The one judgement of a course (radians true) against her head and the wind.

    `helm_order` is true for the helm's own orders (`steer`, the points orders), false for a
    course shaped or a chase's. Laid and on the tack she is on, the helm; across the wind's eye,
    put about when she has way enough to stay, else worn (Luce 1866, ch. XXIV, 'Wearing': "when
    ... the vessel has not sufficient headway for tacking"); through the wind's wake, worn if she
    has a square sail set (a square-rigged ship, or a fore-and-after with her topsail set), gybed
    by the helm if a fore-and-after with none; nearer the wind than she will lie, kept full and by
    on the tack that points nearer it, put about or worn for that tack when it is the other; a
    helm order in the wind's eye is steered as given, and the line says she will be taken aback.
    A tack or a wear in hand takes a course on the tack she is going to, and one on the tack
    she is leaving is held till she has come round; an order in points with them, reckoned from the
    course she was last given (`last_course_given`; carried fault 571: left to the helm it was said
    and lost). `sail_first` is false where she cannot wait, with a shoal before her, for the sail
    she is making to be set before she goes about."""
    from freesail.evolutions.scripts import (
        WATCH_BRACED,
        close_hauled_true_angle,
        has_whole_lateen,
        sail_still_making,
        steered_anywhere,
    )
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    wind = getattr(world, "wind", None)
    dyn = getattr(ship, "dyn", None)
    if wind is None or dyn is None:
        return Judgement("helm", course)
    if steered_anywhere(ship):
        return Judgement("helm", course)  # by her sweeps, whatever air there is (package 90, A7)
    wind_from = float(wind.direction_from)
    closest = close_hauled_true_angle(ship)
    shown = units.format_heading(course)
    x = units.wrap_pi(course - wind_from)
    off = abs(x)
    said_tack = _side(x)
    speed = float(getattr(dyn, "speed", 0.0))
    now = float(dyn.heading)
    margin = 0.0 if helm_order else COURSE_NOT_LAID_MARGIN_POINTS * units.POINT
    laid = off >= closest + margin

    in_hand = manoeuvre_in_hand(ship)
    if in_hand is not None:
        going_to = "larboard" if in_hand.script.sign > 0 else "starboard"
        if said_tack == going_to:
            doing = "going about" if in_hand.evo.id == "tack" else "wearing"
            words = (
                f"{shown}: she is {doing}, and the course is given her as she comes round"
                if laid
                else f"{shown} lies too near the wind to be laid; she is {doing}, and is kept "
                f"full and by on the {going_to} tack as she comes round"
            )
            if laid:
                return Judgement("in_hand", course, words, tack=going_to)
            sign = 1.0 if going_to == "larboard" else -1.0
            by_the_wind = units.wrap_2pi(wind_from + sign * closest)
            return Judgement("in_hand", by_the_wind, words, full_and_by=True, tack=going_to)
        # on the tack she is leaving: not brought back half round, nor the order lost, as it was
        # (the helm took it, and the manoeuvre ended on its own course): she goes round, and is
        # judged for it then
        doing = "being put about" if in_hand.evo.id == "tack" else "being worn"
        words = (
            f"{shown} lies on the tack she is leaving; she is {doing}, and it is given her when "
            "she has come round"
        )
        return Judgement("pending", course, words, helm_order=helm_order, crossing=TILL_ROUND)

    if gathering_way(ship):
        # weighed and not yet under way (package 58b, item 4): the course is held while she
        # casts and given when she has gathered way, as `keep_course_pending` gives a course
        # held for way across the wind
        words = (
            f"{shown} is held till she has gathered way: the anchor is aweigh and she has not "
            f"a knot of way on her yet; it is given when she has, her sails drawing"
        )
        return Judgement("pending", course, words, helm_order=helm_order, crossing="way")
    if helm_order and off <= EYE_POINTS * units.POINT + EYE_ALLOWANCE:
        # the owner's ruling: a course given directly into the wind's eye is steered
        aback = f"{shown} lies in the wind's eye from her head; she will be taken aback"
        return Judgement("aback", course, aback)
    own = _side(units.wrap_pi(now - wind_from))
    sails_from = sails_wind_from(ship, wind_from)
    crossing = _crosses(now, course, wind_from, sails_from)
    if crossing is None:
        # from rest a course nearer the wind than she will lie is not steered for, whoever
        # gave it: she is kept full and by on her tack, as a course shaped too near the wind
        # is under way (package 133, carried fault 27; the lead's ruling of 2026-12-04: steered
        # for with no way on, her yards braced sharp up toward a course she cannot lie, the
        # corvette and the brig went astern and never laid it). Under way a helm order is the
        # helm's, as it was; and a hull with a whole lateen is left as she was, her casts and
        # her going about her own rules'.
        from_rest = speed < units.knots_to_ms(FROM_REST_KN) and not has_whole_lateen(ship)
        if laid or (helm_order and not from_rest):
            return Judgement("helm", course)
        # a course too near the wind on the tack she is on: kept full and by on her tack
        words = (
            f"{shown} lies too near the wind to be laid; she is kept full and by on the {own} tack"
        )
        return Judgement("full_and_by", course, words, full_and_by=True, tack=own)
    # through the wind: the course, or the close-hauled course on the tack nearer it
    if laid:
        target, full_and_by = course, False
        what = f"{shown} lies across the wind's eye from her head"
    else:
        sign = 1.0 if said_tack == "larboard" else -1.0
        target, full_and_by = units.wrap_2pi(wind_from + sign * closest), True
        what = f"{shown} lies too near the wind to be laid"
    crossing = _crosses(now, target, wind_from, sails_from) or crossing
    if laid and crossing == "wake":
        what = f"{shown} lies across the wind from her head, by the stern"
    tail = f" and kept full and by on the {said_tack} tack" if full_and_by else ""
    square = _square_sail_set(ship)
    blocked = "" if helm_order else no_room_to_wear(ship)
    wants_wear = (crossing == "eye" and speed < units.knots_to_ms(stay_kn)) or (
        crossing != "eye" and square
    )
    if blocked and wants_wear and speed > WEAR_FOR_IT_MIN_MS:
        # no wear onto the land (package 88, item 2): put about by the head for it, as `put her
        # about` is there, where she has the way to stay (carried fault 599)
        from freesail.evolutions.scripts import like_to_miss_stays

        no_wear = f"there is no room to wear with {blocked}: she is"
        # a tack missed already, or a main mast bare: a tack is no way round for her
        may_stay = stay_kn != math.inf and not like_to_miss_stays(ship)
        by_the_wind = wind_from + (1.0 if own == "larboard" else -1.0) * closest
        has_way = may_stay and speed >= units.knots_to_ms(max(stay_kn, PENDING_STAY_KN))
        # nor by the head for a course that has less water than she has by the wind
        shoal_in = _leads_on_to(ship, by_the_wind, target) if has_way else ""
        if has_way and not shoal_in:
            way = "put about by the head" + (" for it" if laid else "")
            words = f"{what}; {no_wear} {way}{tail}"
            if tack_waiting(ship) is not None:
                # ordered already: the course is that tack's, and no second follows it, which
                # would bring her back again on to the land
                return Judgement("in_hand", target, words, full_and_by, said_tack)
            return Judgement("tack", target, words, full_and_by, said_tack)
        # she has not: kept by the wind on her tack to claw off, if she has the water for it
        # (carried fault 650: weighed in Carrick Road she was kept off the land under her lee by
        # standing on to the land ahead of her)
        found = _water_for_her(ship, by_the_wind, target)
        if found is not None:
            shoal_in, clear, water = found
            # at once, and not when the sail she is making is set: on to the shoal she would be
            judged = _judge_course(ship, clear, True, stay_kn, sail_first=False)
            words = (
                f"{what}; by the wind on the {own} tack she would be on the shoal in {shoal_in}, "
                f"and she is given {units.format_heading(clear)}, {water} by the chart"
            )
            return replace(
                judged, words=f"{words}: {judged.words}" if judged.words else words, instead=True
            )
        if not may_stay or shoal_in:
            by_the_head = f"; by the head for it she would be on the shoal in {shoal_in}, and"
            words = f"{what}{by_the_head if shoal_in else ';'} {no_wear} kept full and by on the "
            words += f"{own} tack to claw off"
            return Judgement("full_and_by", course, words, full_and_by=True, tack=own, refused=True)
        # and till she has the way to stay the course is held for her (599; OLD: it was let go, so
        # that a schooner given one course down the harbour as she weighed stood on to the shore)
        words = (
            f"{what}; she has not way enough to stay, and {no_wear} kept full and by on the "
            f"{own} tack to claw off until she has, then put about"
        )
        return Judgement(
            "pending",
            course,
            words,
            full_and_by,
            own,
            crossing="eye",
            helm_order=helm_order,
            no_room=True,
        )
    if (
        crossing == "eye"
        and speed > WEAR_FOR_IT_MIN_MS
        and float(ship.dyn.u) > HEADWAY_TO_HOLD_MS
        and bool(ship.extra.get(WATCH_BRACED))
        and sail_first
        and sail_still_making(ship)
    ):
        # the helm does not, of its own judgement, take her across the wind's eye for a course
        # (put her about, or wear her round for want of the way to stay) while sail she has
        # been ordered to set is still to be set or going up: she is kept full and by on her
        # tack (and braced up for it by the helm's own rule), the course held, and judged again
        # when her sail is set and she has the way (`keep_course_pending`). Package 133, the
        # lead's ruling of 2026-12-04: braced for her course (carried fault 27) a ship had the
        # two knots to stay five minutes after `set plain sail`, was put about with her
        # topsails still going up and her yards braced for a reach, and missed stays (the
        # Neufchatel, the brig, the sixty-four under the game's captain), where the trunk, her
        # yards square and her way a knot and a half, wore her. No seaman getting under way
        # goes about while he is still making sail. A course that lies by the stern is worn
        # for as it was (the merchant brig from rest, her watch of six an hour making her nine
        # sails: held for them all she stood forty minutes the wrong way and had her course at
        # 4,015 s; worn for it at once, at 1,447 s). The player's own `tack ship` and `wear
        # ship` are the player's.
        #
        # Only a ship with headway (`HEADWAY_TO_HOLD_MS`), and only where the watch has braced
        # her yards for a course in this making of sail (`scripts.WATCH_BRACED`: carried fault
        # 27's bracing has acted). The hold was made to make that bracing safe, and it is tied
        # to it: everywhere else the helm is the trunk's, with the trunk's faults. Untied, it
        # held the frigate of the two gale trials as she filled away from lying to, her
        # topsails going up and no yard of hers braced by her watch; held full and by under
        # that sail in thirty knots she lost her way in a minute and was worn with sternway
        # on her, and over 27 seeds she took the ground on 20 days of the station gale for the
        # trunk's 15, five days against none. Tied, both trials are the trunk's days at every
        # seed (the report's table).
        then = "put about for it" if laid else f"put about for the {said_tack} tack"
        then += ", or worn if she has not the way to stay"
        then += "" if laid else ", and kept full and by"
        return Judgement(
            "pending",
            course,
            f"{what}, and her sail is still making; she is kept full and by on the {own} tack "
            f"until it is set and she has the way, then {then}",
            full_and_by,
            own,
            crossing="eye",
            helm_order=helm_order,
            for_sail=True,
        )
    if crossing == "eye":
        strong = lateen_strong_wind_kn(ship)  # package 90, A1c: a lateen in a strong wind
        if strong is not None and speed >= units.knots_to_ms(stay_kn):
            room = no_room_to_wear(ship)
            if room:
                # tacked regardless where there is no room to wear (ruled), as `put_about_choice`
                # tacks her with the land to leeward
                way = "she is put about for it" if laid else "she is put about"
                return Judgement(
                    "tack",
                    target,
                    f"{what}; the wind {strong:.0f} knots, but there is no room to wear with "
                    f"{room}: {way}{tail}",
                    full_and_by,
                    said_tack,
                )
            way = "worn round for it" if laid else "worn round"
            return Judgement(
                "wear",
                target,
                f"{what}; the wind {strong:.0f} knots{LATEEN_STAYS_WORDS}, and she is {way}{tail}",
                full_and_by,
                said_tack,
            )
        if speed >= units.knots_to_ms(stay_kn):
            way = "she is put about for it" if laid else "she is put about"
            return Judgement("tack", target, f"{what}; {way}{tail}", full_and_by, said_tack)
        if speed > WEAR_FOR_IT_MIN_MS:
            way = "worn round for it" if laid else "worn round"
            return Judgement(
                "wear",
                target,
                f"{what}; she has not way enough to stay, and is {way}{tail}",
                full_and_by,
                said_tack,
            )
    elif square:
        if speed > WEAR_FOR_IT_MIN_MS:
            way = "she is worn round for it" if laid else "she is worn round"
            return Judgement("wear", target, f"{what}; {way}{tail}", full_and_by, said_tack)
    elif speed > STEERAGE_WAY_MS:
        way = (
            "she gybes for it by the helm"
            if laid
            else f"she gybes by the helm and is steered close-hauled on the {said_tack} tack"
        )
        return Judgement("gybe", target, f"{what}; {way}", full_and_by, said_tack)
    # too little way to go about, to wear or to gybe (package 37m, the lead's last round):
    # not left to the helm, which would turn her across the wind with her yards and sheets
    # for the old tack and lay her aback (the merchant passage filling away after the
    # Iroise's cast), but kept full and by on her tack, the course held as the helm's
    # intention and judged again when she has the way (`keep_course_pending`)
    then = (
        "put about"
        if crossing == "eye" and laid
        else "worn"
        if square or crossing == "eye"
        else "gybed"
    )
    then += " for it" if laid else f" for the {said_tack} tack and kept full and by"
    lacking = "has no way on her" if speed <= STEERAGE_WAY_MS else "has not way enough on her"
    return Judgement(
        "pending",
        course,
        f"{what}, and she {lacking}; she is kept full and by on the {own} tack until she has, "
        f"then {then}",
        full_and_by,
        own,
        crossing=crossing or "",
        helm_order=helm_order,
    )


def _goes_about_again_for(ship: Any, tack: Any, course: float) -> bool:
    """Whether she will be put about or worn for the course when the `tack` in hand is done, and
    wants way for it; a fore-and-after gybes for one by the stern, by the helm."""
    from freesail.evolutions.scripts import close_hauled_true_angle
    from freesail.orders.prompt import world_of

    if _square_sail_set(ship):
        return True
    wind = getattr(world_of(ship), "wind", None)
    if wind is None:
        return False
    wind_from = float(wind.direction_from)
    by_the_wind = units.wrap_2pi(wind_from + tack.script.sign * close_hauled_true_angle(ship))
    return _crosses(by_the_wind, course, wind_from, sails_wind_from(ship, wind_from)) == "eye"


def carry_out(ship: Any, judged: Judgement) -> tuple[str, dict[str, Any]]:
    """Put a judgement other than the plain helm's into effect: (the helm's or the
    manoeuvre's own words, its data). A tack or a wear is ordered with the course it is
    for and ends by steering it (`evolutions.scripts.CourseToSteer`); refused, the order
    is refused with the judgement's words and the reason."""
    from freesail.orders import verbs

    if judged.branch == "in_hand":
        inst, course_deg = manoeuvre_in_hand(ship), units.rad_to_deg(judged.course)
        if inst is None:  # it waits its turn: its own record has the course too, if it is refused
            inst = tack_waiting(ship)
            inst.params |= {"course_deg": course_deg, "full_and_by": judged.full_and_by}
        inst.script.give_course(course_deg, judged.full_and_by)
        return "", {"verb": inst.evo.id, "in_hand": True}
    if judged.branch == "full_and_by":
        _, text, data = keep_her_by_the_wind(ship)
        hold_for_her_sweeps(ship, judged.not_laid)
        return text, data
    if judged.crossing == "sweeps":
        _, text, data = keep_her_by_the_wind(ship)
        hold_for_her_sweeps(ship, judged.course)
        return text, data | {"held_for": "sweeps"}
    if judged.branch == "pending" and judged.crossing in ("way", TILL_ROUND):
        # weighed and casting (package 58b, item 4), or going about or wearing: the helm is the
        # evolution's till she has done, and the course is held for her, nothing ordered now
        inst = manoeuvre_in_hand(ship)
        if (
            judged.crossing == TILL_ROUND
            and inst is not None
            and inst.evo.id == "tack"
            and _goes_about_again_for(ship, inst, judged.course)
        ):
            # the course it was for is hers no longer: she ends by the wind, where she gathers way
            # soonest to go about again (off for W by N she lay aback, and never did)
            inst.script.give_course(units.rad_to_deg(judged.course), True)
        ship.extra[COURSE_PENDING] = {
            "course_deg": round(units.rad_to_deg(judged.course), 3),
            "helm_order": judged.helm_order,
            "crossing": judged.crossing,
            "waited_s": 0.0,
        }
        held = {"course_pending": ship.extra[COURSE_PENDING]["course_deg"]}
        return "", held | {"held_for": judged.crossing}
    if judged.branch == "pending":
        # kept full and by on her tack, the course held till she has way (the helm's order
        # clears any intention held before it, and this one is held after it)
        _, text, data = keep_her_by_the_wind(ship)
        ship.extra[COURSE_PENDING] = {
            "course_deg": round(units.rad_to_deg(judged.course), 3),
            "helm_order": judged.helm_order,
            "crossing": judged.crossing,
            "waited_s": 0.0,
            HELD_FOR_SAIL: judged.for_sail,
        }
        if judged.no_room:
            ship.extra[COURSE_PENDING][HELD_NO_ROOM] = True
        return text, data | {"course_pending": ship.extra[COURSE_PENDING]["course_deg"]}
    if judged.branch in COURSE_MANOEUVRES:
        params: dict[str, Any] = {"course_deg": round(units.rad_to_deg(judged.course), 3)}
        if judged.full_and_by:
            params["full_and_by"] = True
        if judged.helm_order:
            params[COURSE_HELM_ORDER] = True  # whose the course was (`course_manoeuvre_refused`)
        if (
            judged.branch == "tack"
            and ship.extra.get(HELD_FOR_SAIL_LAST)
            and float(ship.dyn.u) <= HEADWAY_TO_HOLD_MS
        ):
            # marked only where `course_tack_missed` could act, so that a tack the helm gives
            # a ship it has not held for her sail carries the orders it carried before the
            # package, to the word
            params[COURSE_NO_HEADWAY] = True
        try:
            _, text, data = verbs.manoeuvre_for_course(ship, judged.branch, params)
        except OrderError as exc:
            said = judged.words[:1].upper() + judged.words[1:]
            raise OrderError(f"{said}; that could not be done: {exc}") from None
        hold_for_her_sweeps(ship, judged.not_laid)
        return text, data
    # the helm: steered as given, or round by the stern for a fore-and-after
    _, text, data = steer_degrees(ship, units.rad_to_deg(judged.course))
    hold_for_her_sweeps(ship, judged.not_laid)
    return text, data


# The last course she was given, in degrees true, where she could not lie it by the wind and she
# carries sweeps (`ship.extra`; package 90, A7). Nothing reads it but `take_up_for_her_sweeps`, and
# that only while her sweeps pull her in a calm, so that by the wind she is sailed as a ship without
# it. Kept at first with the courses held for want of way (`COURSE_PENDING`), it was read where sail
# is made in the order a held course wants, and a cutter who never touched her sweeps, given a
# course she could not lie from rest, had her mainsail kept off her and lay aback.
SWEEPS_COURSE = "course_for_her_sweeps"


def hold_for_her_sweeps(ship: Any, course: float | None) -> None:
    """A course (radians true) she cannot lie by the wind, in a ship that carries sweeps: kept as
    the last she was given, and hers if she comes to be pulled in a calm before any other word to
    the helm. Nothing is said of it: by the wind she is kept full and by, as the order's line has
    it."""
    if course is not None and sweeps_carried(ship):
        ship.extra[SWEEPS_COURSE] = round(units.rad_to_deg(units.wrap_2pi(course)), 3)


def take_up_for_her_sweeps(ship: Any) -> None:
    """Each tick she has one (`evolutions.runner.Runner.step`): the course kept for her sweeps
    given her when they pull her in a calm, no manoeuvre in hand; let go at anchor and aground."""
    from freesail.evolutions.scripts import steered_anywhere

    extra = ship.extra
    tackle = extra.get("ground_tackle")
    if extra.get("aground") or (tackle is not None and tackle.at_anchor()):
        extra.pop(SWEEPS_COURSE, None)
        return
    if not steered_anywhere(ship) or manoeuvre_in_hand(ship) is not None:
        return
    course = float(extra.pop(SWEEPS_COURSE))
    extra.pop(COURSE_PENDING, None)
    shown = units.format_heading(math.radians(course))
    try:
        _, text, data = steer_degrees(ship, course)
    except OrderError as exc:
        said, data = f"the course kept for her could not be given: {exc}", {}
    else:
        said = f"{shown} is steered. {text}"
    ship.note(
        "notable",
        "helm.course_given",
        f"Her sweeps pull her: {said}",
        ship.name,
        {"judged": "helm", "course_deg": course, "helm": data, "held_for": "sweeps"},
    )


# The course held as the helm's intention while she has not the way to go about, wear or
# gybe for it (`ship.extra`, a plain dict, so that a checkpoint carries it).
COURSE_PENDING = "course_pending"
# Held for a turn across the wind's eye, she waits this long, seconds, with way enough to
# wear and not to stay, for the way to stay, and is then worn (judgement: a frigate
# gathers her two knots from rest in two or three minutes under plain sail).
STAY_WAIT_S = 180.0
# Held for a turn across the eye, she is put about when she has gathered this much way,
# a knot more than the tack's least: at the tack's own two knots, just gathered from rest,
# the frigate missed stays in the test of it (`tests/test_ships.py`), her way not yet her
# own. Under it after `STAY_WAIT_S`, she is worn. Judgement.
PENDING_STAY_KN = 3.0


# In a tack's or a wear's params beside its course: the course was a helm order's.
COURSE_HELM_ORDER = "course_helm_order"
# Beside them, of a tack the helm gives a ship whose last held course was held for her sail
# (`HELD_FOR_SAIL_LAST`): she had no headway when it was given (`HEADWAY_TO_HOLD_MS`).
# `course_tack_missed` asks it.
COURSE_NO_HEADWAY = "course_no_headway"


def course_manoeuvre_refused(ship: Any, params: dict[str, Any]) -> None:
    """A tack or a wear ordered for a course waited its turn behind other work and was refused
    when the turn came (she had lost the way for it): the course is held for her again, as it
    was before the manoeuvre was ordered, and she is judged for it again when she has way
    (`keep_course_pending`). Package 133, carried fault 29 (the lead's ruling of 2026-12-04:
    the order stands). Before, the held course was let go at the moment the manoeuvre was
    ordered, and a manoeuvre refused at its turn left her kept full and by for good, "Steady,
    full and by", the course never steered. Called by the runner (`Runner._start_waiting`).
    Nothing is held where another course is held already, at anchor or aground, or the course
    was to be kept full and by on a tack (no course of the compass to hold)."""
    extra = getattr(ship, "extra", None)
    course_deg = params.get("course_deg")
    if not isinstance(extra, dict) or course_deg is None or COURSE_PENDING in extra:
        return
    if params.get("full_and_by"):
        return
    tackle = extra.get("ground_tackle")
    if extra.get("aground") or (tackle is not None and tackle.at_anchor()):
        return
    from freesail.orders.prompt import world_of

    wind = getattr(world_of(ship), "wind", None)
    course = math.radians(float(course_deg))
    crossing = None
    if wind is not None:
        wind_from = float(wind.direction_from)
        crossing = _crosses(
            float(ship.dyn.heading), course, wind_from, sails_wind_from(ship, wind_from)
        )
    extra[COURSE_PENDING] = {
        "course_deg": float(course_deg),
        "helm_order": bool(params.get(COURSE_HELM_ORDER)),
        "crossing": crossing or "wake",
        "waited_s": 0.0,
    }
    ship.note(
        "notable",
        "helm.course_held",
        f"{units.format_heading(course)} is held for her still: she is brought to it when she "
        "has the way.",
        ship.name,
        {"course_deg": float(course_deg)},
    )


def give_judged_course(ship: Any, judged: Judgement, course: float) -> tuple[str, dict[str, Any]]:
    """A course (radians) shaped, a chase's or a station's, given her as it was judged: (the
    helm's or the manoeuvre's own words, its data). It is the last she was given: what waits its
    turn for another is belayed (`belay_for_a_later_course`), and what is held for her is let go.
    One refused her for want of room to wear is none of hers, and belays and lets go nothing."""
    if judged.refused:
        return carry_out(ship, judged)
    if judged.instead:
        course = judged.course
    let_go_held_course(ship)
    waited = goings_about_waiting(ship)
    if (
        judged.branch == "in_hand"
    ):  # the tack that waits has this course now, and is not for another
        waited = [inst for inst in waited if inst is not tack_waiting(ship)]
    if judged.branch == "helm":
        _, text, data = steer_degrees(ship, units.rad_to_deg(course))
    else:
        text, data = carry_out(ship, judged)
    belay_for_a_later_course(ship, waited, course)
    text += hold_behind_work(ship, course, judged.helm_order, judged.branch)
    return text, data


def let_go_held_course(ship: Any) -> None:
    """A course held for her (`COURSE_PENDING`), or kept for her sweeps (`SWEEPS_COURSE`), let go:
    the captain has given her another, or ended her sailing. Every door by which he does it comes
    here: an order to the helm (`verbs._put_the_helm`), a course shaped, a chase's, a station's
    (`give_judged_course`), a manoeuvre by its name or an anchor (`manoeuvre_ordered`)."""
    extra = getattr(ship, "extra", None)
    if isinstance(extra, dict):
        extra.pop(COURSE_PENDING, None)
        extra.pop(SWEEPS_COURSE, None)


def point_by_rule(ship: Any, order: Order) -> bool:
    """Whether an order in points is a standing order's or a rule's, and no course the captain
    gives. The starter book's "keep her full" (the wind forward of 55 degrees, bear away one point)
    fires in every tack she makes, her sails shaking in the wind's eye: taken for a course it ended
    each a point off the wind, and had a course of his held for her, or a wear for one, let go. The
    rules captain bears away two points to keep clear of a sail (`captains`, the rule of the road),
    and the tack for his leg, shaped in the same second, was belayed by it."""
    from freesail.core.world import RULE_ACTOR_PREFIXES

    actor = str((getattr(ship, "extra", None) or {}).get("order_actor") or "captain")
    in_points = "points" in order.modifiers and "heading" not in order.modifiers
    return in_points and actor.startswith(RULE_ACTOR_PREFIXES)


# The orders by name that end her sailing for the course she was given, and why, in words.
ENDS_HER_SAILING = {
    "heave_to": "she is to be hove to",
    "lie_a_try": "she is to lie a-try",
    "scud": "she is to run before it",
    "come_to_anchor": "she is to come to her anchor",
    "let_go_anchor": "she is to come to her anchor",
}


def manoeuvre_ordered(ship: Any, evo: str) -> None:
    """A manoeuvre ordered by its name, and taken: a course held for her is let go; and where it
    ends her sailing, a tack or a wear for a course not yet begun is belayed."""
    let_go_held_course(ship)
    if evo in ENDS_HER_SAILING:
        for inst in goings_about_waiting(ship):
            belay_going_about(ship, inst, ENDS_HER_SAILING[evo])


def last_course_given(ship: Any) -> float | None:
    """What an order in points is reckoned from while she is being put about (radians): the course
    held for her till she has come round, or the one she is being put about for; put about by name,
    the course she will lie by the wind. None with no tack or wear in hand."""
    inst = manoeuvre_in_hand(ship)
    if inst is None:
        return None
    held = (ship.extra.get(COURSE_PENDING) or {}) if isinstance(ship.extra, dict) else {}
    if held.get("crossing") == TILL_ROUND:
        return math.radians(float(held["course_deg"]))
    steer = getattr(inst.script, "steer", None)
    if steer is not None and steer.given:
        return float(steer.course)
    from freesail.evolutions.scripts import close_hauled_true_angle
    from freesail.orders.prompt import world_of

    wind = getattr(world_of(ship), "wind", None)
    if wind is None:
        return None
    lies = float(wind.direction_from) + inst.script.sign * close_hauled_true_angle(ship)
    return units.wrap_2pi(lies)


def goings_about_waiting(ship: Any) -> list[Any]:
    """The tacks and the wears the helm's judgement ordered for a course and not begun: they wait
    their turn, or the hands are still coming to their stations (`manoeuvre_in_hand` has the rest).
    What a course given now comes after (`belay_for_a_later_course`)."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    return [
        i
        for i in getattr(runner, "instances", None) or ()
        if i.evo.id in COURSE_MANOEUVRES
        and i.params.get("course_deg") is not None
        and (i.waiting or getattr(i.script, "phase", "") == "ready")
    ]


def belay_for_a_later_course(ship: Any, waited: list[Any], course: float | None) -> None:
    """The captain has given the helm an order, and it is taken: of the goings-about not begun when
    it was given (`goings_about_waiting`, asked before it is carried out), each for another course
    is belayed, and said. The last course given is the one she is left steering (carried fault 571;
    the lead's ruling of 2027-01-01): left to wait, the wear for the course before it took her off
    the later one, or was let go for a course she then did not steer. One for the same course waits
    on. `course` (radians) is the course given, by the compass or in points from the one she steers;
    None for full and by or a word to the wheel."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    now = "the helm has a later order"
    if course is not None:
        now = f"she is to steer {units.format_heading(course)}"
    # the course, and what the going about ordered for it ends on (by the wind, if it is not laid)
    given = [i.params["course_deg"] for i in goings_about_waiting(ship) if i not in waited]
    given = [math.radians(float(x)) for x in given] + ([] if course is None else [course])
    for inst in waited:
        before = math.radians(float(inst.params["course_deg"]))
        if any(abs(units.wrap_pi(x - before)) < SAME_COURSE_RAD for x in given):
            continue
        if inst in runner.instances:
            belay_going_about(ship, inst, now)


def belay_going_about(ship: Any, inst: Any, now: str) -> None:
    """A tack or a wear for a course, not begun, belayed for what the captain has ordered since."""
    before = math.radians(float(inst.params["course_deg"]))
    words = f"Belayed the {inst.evo.id} for {units.format_heading(before)}, not begun"
    ship.extra["evolutions"].belay_waiting(ship, inst, f"{words}: {now}.")


def course_laid_meanwhile(ship: Any, params: dict[str, Any]) -> str | None:
    """A tack or a wear ordered for a course has waited its turn behind other work, and the turn
    has come. Where she has come round of herself meanwhile, or been boxed off, so that the helm
    alone now lays the course, there is nothing to go about for: the helm is given the course, and
    the words of it returned, for the runner to let the manoeuvre go. None where it is wanted
    still, and always for a tack or a wear ordered by its name, which carries no course: that is
    the captain's, and is done whatever she has done since.

    Begun all the same, it took her round onto the tack she had left: a frigate weighed in Carrick
    Road with a fair wind was steered SE by S, came round to it, and was then worn through west
    and on to the mud (carried fault 571). Nearer the wind than she lies close-hauled her sails do
    not draw, she gathers sternway, and the helm lays nothing: there the hands and the yards are
    what she wants, and the manoeuvre is hers still, unless she is to be boxed off: that order came
    after it, and fills her on the tack of her course, which is held for her till then.

    The course is the last her captain gave her, whatever the helm holds: a later one belayed this
    manoeuvre (`belay_for_a_later_course`), and what the helm holds is an earlier one's, or the
    head a wear by name left her on. So it is given her always, and "she lays" is said of it."""
    from freesail.evolutions.scripts import close_hauled_true_angle
    from freesail.orders.prompt import world_of
    from freesail.orders.verbs import lying_to

    course_deg = params.get("course_deg")
    wind = getattr(world_of(ship), "wind", None)
    if course_deg is None or wind is None or lying_to(ship):
        return None  # (nor is the helm to be given a course while she lies to)
    course = math.radians(float(course_deg))
    wind_from, head = float(wind.direction_from), float(ship.dyn.heading)
    if _crosses(head, course, wind_from, sails_wind_from(ship, wind_from)):
        return None
    lies, wants = (units.wrap_pi(x - wind_from) for x in (head, course))
    if lies * wants < 0.0 and math.pi - abs(wants) > 0.5 * units.POINT:
        # across her stern still, by less than the helm wants the hands for (`WAKE_HELM_POINTS`):
        # her yards stand for the old tack, and given the helm alone she was aback and ashore
        return None
    if abs(lies) < close_hauled_true_angle(ship) - 0.5 * units.POINT:
        # (a helmsman's half point, or a ship full and by is found in irons)
        if not _boxing_off(ship):
            return None
        shown = units.format_heading(course)
        if not params.get("full_and_by"):  # which a ship boxed off is kept as it is
            ship.extra[COURSE_PENDING] = {
                "course_deg": float(course_deg),
                "helm_order": bool(params.get(COURSE_HELM_ORDER)),
                "crossing": TILL_BOXED_OFF,
                "waited_s": 0.0,
            }
        return f"she lies on the tack for {shown}, and is brought to it when she is boxed off"
    judged = judge_course(ship, course, helm_order=bool(params.get(COURSE_HELM_ORDER)))
    if judged.branch not in ("helm", "full_and_by"):
        return None  # casting, or in the wind's eye: as it was
    if params.get("full_and_by") or judged.branch == "full_and_by":
        keep_her_by_the_wind(ship)
        return f"she lies by the wind on the {ship.dyn.tack} tack"
    steer_degrees(ship, units.rad_to_deg(course))
    return f"she lays {units.format_heading(course)} by the helm"


def _boxing_off(ship: Any) -> bool:
    """Whether she is being boxed off, or is to be."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    return any(i.evo.id == "box_off" for i in getattr(runner, "instances", None) or ())


# Two courses are one within this (judgement: under the quarter point, the least the card has, and
# over the whole degree the helm is given).
SAME_COURSE_RAD = math.radians(1.5)
# In a held course's record, its `crossing`: held till she has been boxed off on to its tack; and
# till the tack or the wear in hand is done, the course lying on the tack she is leaving.
TILL_BOXED_OFF = "box_off"
TILL_ROUND = "round"
# In a held course's record: it is held after a tack of the helm's ordering missed stays, and she
# is to be worn round for it (`course_tack_missed`), never put about a second time.
PENDING_WEAR = "wear"
# The mark, in a held course, that it is held because her ordered sail is still making (the
# helm's own judgement of package 133, `_judge_course`), and not for want of way as before it.
HELD_FOR_SAIL = "for_sail"
# Held because there is no room to wear for it (carried fault 599): till she has the way to stay,
# or after `STAY_WAIT_S` the room to wear.
HELD_NO_ROOM = "no_room"
# The mark, in `ship.extra`, that the last held course given her was one held for her sail:
# set and let go as a held course is given (`keep_course_pending`), and asked when a tack of
# the helm's misses stays (`course_tack_missed`).
HELD_FOR_SAIL_LAST = "held_for_sail_last"
# The mark, in a held course, that the line of its wait for a wreck's clearing has been said.
WRECK_SAID = "wreck_said"
# She has the way to wear, after a missed tack, when she has had headway over
# `WEAR_FOR_IT_MIN_MS` this long, seconds (judgement: a minute, that it be her own way and no
# surge as she falls off).
WEAR_AFTER_MISS_S = 60.0


def course_tack_missed(ship: Any, params: dict[str, Any]) -> None:
    """A tack the helm ordered for a course has missed stays and she has fallen off on her old
    tack: she is kept full and by on the tack she is on, by the helm's own rules (it braces her
    up for that tack, and boxes her off if she lies two minutes in irons going astern); the
    course is held for her, and said; and she is worn round for it when she has the way
    (`keep_course_pending`), never put about a second time. Package 133, its eleventh fault (the
    owner's word of 2026-12-04; Luce 1884, ch. XXIV, on a ship that misses stays: box her off,
    fill on the old tack, gather way, wear). Before, the helm steered her old head by compass
    with her yards left square as the missed tack squared them, and the course was let go: the
    sixty-four in ten knots, put about for a course with every sail set, lay aback and lifting
    by turns and made a knot and a quarter twenty-five minutes on, her course forgotten. Called
    by the runner as the tack ends (`Runner._fail`). The player's own `tack ship` carries no
    course and is left as it was; nothing at anchor or aground, nor on a hull with a whole
    lateen, nor on a lugger (to wear her is to gybe her by the helm with her lugs against their
    masts, until her captain dips them: she is left as the trunk left her, on her old tack with
    her way).

    Only on a ship whose last held course was one the helm held for her sail
    (`HELD_FOR_SAIL_LAST`: carried fault 27's bracing has acted, the helm has held a course
    for her sail and given it): the tack that hold gave, and the helm's tacks after it, until
    a held course of another kind is given her (her wear after a miss, or a course held for
    want of way), when the rule is spent until the next hold for her sail. And not a tack
    given her with no headway on (`COURSE_NO_HEADWAY`). Everywhere else a missed tack of the
    helm's is left as the trunk left it (the lead's ruling of 2026-12-04, on the two gale
    trials over 27 seeds: untied, the rule acted on the trunk's own missed tacks in the gale
    and made other days of them, 72 and 88 times aback for 8 and 29; in neither trial is a
    course ever held for her sail)."""
    from freesail.evolutions.scripts import _lugs_all, has_whole_lateen

    extra = getattr(ship, "extra", None)
    course_deg = params.get("course_deg")
    if not isinstance(extra, dict) or course_deg is None:
        return
    if not extra.get(HELD_FOR_SAIL_LAST) or params.get(COURSE_NO_HEADWAY):
        return
    if (extra.get(COURSE_PENDING) or {}).get("crossing") == TILL_ROUND:
        return  # a later course is held for her, on the tack she has fallen off on
    if has_whole_lateen(ship) or _lugs_all(ship):
        return
    tackle = extra.get("ground_tackle")
    if extra.get("aground") or (tackle is not None and tackle.at_anchor()):
        return
    from freesail.orders.verbs import lying_to

    if lying_to(ship):
        # hove to, or heaving to: an order given while the tack was failing (her captain's
        # for the weather, a player's) has her now, and the helm gives a ship lying to no
        # course. Before this line the helm's order here was refused in the middle of a tick
        # and the refusal stopped the game (the razee of the kept-jib hours, her captain
        # bringing her to as her tack missed).
        return
    try:
        keep_her_by_the_wind(ship)  # clears any course held before it
    except OrderError:
        return  # the helm will not take it as she lies: nothing is held, as before the mend
    extra[COURSE_PENDING] = {
        "course_deg": float(course_deg),
        "helm_order": bool(params.get(COURSE_HELM_ORDER)),
        "crossing": "eye",
        "waited_s": 0.0,
        PENDING_WEAR: True,
    }
    shown = units.format_heading(math.radians(float(course_deg)))
    ship.note(
        "notable",
        "helm.course_held",
        f"She is kept full and by on the {ship.dyn.tack} tack; {shown} is held for her still, "
        "and she is worn round for it when she has the way.",
        ship.name,
        {"course_deg": float(course_deg), "tack": ship.dyn.tack},
    )


def _wreck_clearing(ship: Any) -> bool:
    """Whether the hands are clearing a wreck, or are to (`clear the wreck` in the runner's
    hand, begun or waiting)."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    return any(i.evo.id == "clear_wreck" for i in (getattr(runner, "instances", None) or ()))


def _take_in_in_hand(ship: Any) -> bool:
    """Whether a sail of hers is being taken in or reefed, or is to be (the work in the
    runner's hand, begun or waiting its turn or its hands)."""
    from freesail.evolutions.runner import KEEPS_ITS_PLACE
    from freesail.ship.parts import Sail

    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    return any(
        i.evo.id.startswith(KEEPS_ITS_PLACE) and isinstance(i.subject, Sail)
        for i in (getattr(runner, "instances", None) or ())
    )


def _sail_still_making(ship: Any) -> bool:
    from freesail.evolutions.scripts import sail_still_making

    return sail_still_making(ship)


def _way_to_go_about_again(ship: Any, pending: dict[str, Any], dt: float) -> bool:
    """Come round, or boxed off, and the course held for her asked now: the helm alone lays it, or
    she has the headway to be put about for it, as for a course held across the eye
    (`PENDING_STAY_KN`; or `STAY_WAIT_S` with the way to wear). A tack leaves her with a knot or
    two: worn in the same second she lay in irons going astern (carried fault 571's reader)."""
    course = math.radians(float(pending["course_deg"]))
    judged = judge_course(ship, course, helm_order=bool(pending["helm_order"]))
    if judged.branch not in COURSE_MANOEUVRES:
        return judged.branch != "pending"
    ahead = float(ship.dyn.u)
    if ahead > WEAR_FOR_IT_MIN_MS:
        pending["waited_s"] = float(pending.get("waited_s", 0.0)) + dt
    return ahead >= units.knots_to_ms(PENDING_STAY_KN) or (
        ahead > WEAR_FOR_IT_MIN_MS and pending["waited_s"] >= STAY_WAIT_S
    )


def _one_by_name_waiting(ship: Any) -> bool:
    """Whether a tack or a wear the captain ordered by its name waits its turn."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    return any(
        i.evo.id in COURSE_MANOEUVRES and i.params.get("course_deg") is None and i.waiting
        for i in getattr(runner, "instances", None) or ()
    )


def hold_behind_work(ship: Any, course: float, helm_order: bool, branch: str) -> str:
    """A course (radians) given while work of hers would take her off it: a tack or a wear ordered
    by its name that waits its turn, and is never let go, or a boxing off, waiting or in hand, which
    ends her by the wind. It is held too and given her again when that is done. What is said of it,
    or nothing. One she is to be put about for (`branch`) waits behind the other already."""
    extra = getattr(ship, "extra", None)
    if not isinstance(extra, dict) or branch in COURSE_MANOEUVRES:
        return ""
    held = (extra.get(COURSE_PENDING) or {}).get("crossing")
    if held not in (None, TILL_ROUND, TILL_BOXED_OFF):
        return ""  # held for want of way; asked again when it is given her
    if _one_by_name_waiting(ship):
        till, said = TILL_ROUND, "when she has gone about by the order that waits"
    elif _boxing_off(ship):
        till, said = TILL_BOXED_OFF, "when she is boxed off"
    else:
        return ""
    extra[COURSE_PENDING] = {
        "course_deg": round(units.rad_to_deg(course), 3),
        "helm_order": helm_order,
        "crossing": till,
        "waited_s": 0.0,
    }
    return f" It is given her again {said}."


def keep_course_pending(ship: Any, dt: float) -> None:
    """Each tick (`evolutions.runner.Runner.step`): a course held for want of way is judged
    again once she has it: `PENDING_STAY_KN` to tack for a turn across the eye (or, after
    `STAY_WAIT_S` with the way to wear, to wear); the way to wear for a turn by the stern
    with a square sail set; steerage way to gybe without. The manoeuvre then comes, and
    she ends on the course. At anchor or aground the intention is let go. Held for want of way,
    it is hers as soon as her sweeps pull her in a calm (package 90, A7)."""
    from freesail.evolutions.scripts import WATCH_BRACED, steered_anywhere

    held = getattr(ship, "extra", None) or {}
    if held.get(WATCH_BRACED) and not _sail_still_making(ship):
        held.pop(WATCH_BRACED, None)  # her sail is made: the mark is this making's alone
    pending = held.get(COURSE_PENDING)
    if not pending:
        return
    extra = ship.extra
    tackle = extra.get("ground_tackle")
    if extra.get("aground") or (tackle is not None and tackle.at_anchor()):
        extra.pop(COURSE_PENDING, None)
        return
    speed = float(ship.dyn.speed)
    held_for_way = pending.get("crossing") == "way"
    stay_kn = PENDING_STAY_KN
    by_her_sweeps = not held_for_way and steered_anywhere(ship)
    if by_her_sweeps:
        ready = manoeuvre_in_hand(ship) is None
    elif pending.get(PENDING_WEAR):
        # held after a missed tack (`course_tack_missed`): worn for it when she has had the way
        # to wear, of headway, a minute; never put about again (no way is way enough to stay)
        if float(ship.dyn.u) > WEAR_FOR_IT_MIN_MS:
            pending["waited_s"] = float(pending.get("waited_s", 0.0)) + dt
        ready = float(ship.dyn.u) > WEAR_FOR_IT_MIN_MS and pending["waited_s"] >= WEAR_AFTER_MISS_S
        stay_kn = math.inf
    elif held_for_way:
        # held since the aweigh (package 58b, item 4): given when she has gathered way
        ready = not gathering_way(ship)
    elif pending.get("crossing") == TILL_BOXED_OFF:
        ready = not _boxing_off(ship) and float(ship.dyn.u) > STEERAGE_WAY_MS
        ready = ready and _way_to_go_about_again(ship, pending, dt)
    elif pending.get("crossing") == TILL_ROUND:
        ready = manoeuvre_in_hand(ship) is None and not _one_by_name_waiting(ship)
        ready = ready and _way_to_go_about_again(ship, pending, dt)
    elif pending["crossing"] == "eye":
        if speed > WEAR_FOR_IT_MIN_MS:
            pending["waited_s"] = float(pending.get("waited_s", 0.0)) + dt
            if pending.get(HELD_NO_ROOM) and pending["waited_s"] >= STAY_WAIT_S:
                if no_room_to_wear(ship):
                    pending["waited_s"] = 0.0  # no room to wear for it yet: asked again then
        ready = speed >= units.knots_to_ms(PENDING_STAY_KN) or (
            speed > WEAR_FOR_IT_MIN_MS and pending["waited_s"] >= STAY_WAIT_S
        )
        if ready and _sail_still_making(ship):
            # nor taken across the eye while her ordered sail is still making (package 133);
            # where her head has since fallen off so that the helm's own judgement no longer
            # holds the course (it lies by the stern now, or on the tack she is on), it is
            # given her as that judgement has it, as it was. The judgement itself is asked, and
            # not the shorter turn alone: a course too near the wind to be laid is held by the
            # tack it lies on, whichever way round is shorter, and to ask anything else here
            # gave the course and held it again every second (the lugger of package 126's
            # cruise, kept full and by with no mizen yet to luff her, her head falling off)
            course_now = math.radians(float(pending["course_deg"]))
            again = judge_course(ship, course_now, helm_order=bool(pending["helm_order"]))
            ready = again.branch != "pending"
    elif _square_sail_set(ship):
        ready = speed > WEAR_FOR_IT_MIN_MS
    else:
        ready = speed > STEERAGE_WAY_MS
    if not ready:
        return
    by_rule = (pending.get(HELD_FOR_SAIL) or pending.get(PENDING_WEAR)) and not by_her_sweeps
    if by_rule and _take_in_in_hand(ship):
        # nor while a sail of hers is being taken in or reefed, or is to be: the manoeuvre is
        # all hands' work and would belay it, and a take-in for her safety keeps first place
        # (the lead's ruling of 2026-12-04: no manoeuvre this package's rules order, or move
        # to a new time, may belay or delay one; it waits for it). The trunk's own rule, that
        # an all-hands manoeuvre belays a take-in, is not changed.
        return
    if by_rule and _wreck_clearing(ship):
        # a course this package's rules hold (for her sail, or after her tack missed stays) is
        # not given while a wreck is being cleared: the manoeuvre is all hands' work and would
        # belay the clearing (the lead's ruling of 2026-12-04 on a reader's finding: the brig's
        # hold was let go at 788 s when her last sail's setting failed, her main topmast gone,
        # and all hands put her about with the wreck alongside, its clearing belayed 194 s). A
        # setting that failed is not sail made. A course the helm held for want of way, as
        # before the package, is given as it was. Said once, with what she waits on, that
        # her captain may know the manoeuvre is his to order.
        if not pending.get(WRECK_SAID):
            pending[WRECK_SAID] = True
            shown = units.format_heading(math.radians(float(pending["course_deg"])))
            ship.note(
                "notable",
                "helm.course_held",
                f"{shown} is held for her still: the helm does not take her round for it "
                "while the wreck is clearing. She is kept full and by on the "
                f"{ship.dyn.tack} tack until it is cleared, or until she is put about or "
                "worn by order.",
                ship.name,
                {"course_deg": float(pending["course_deg"]), "tack": ship.dyn.tack},
            )
        return
    extra.pop(COURSE_PENDING, None)
    course = math.radians(float(pending["course_deg"]))
    judged = judge_course(ship, course, helm_order=bool(pending["helm_order"]), stay_kn=stay_kn)
    if pending.get(HELD_FOR_SAIL):
        extra[HELD_FOR_SAIL_LAST] = True  # (`course_tack_missed`)
    else:
        extra.pop(HELD_FOR_SAIL_LAST, None)
    try:
        if judged.branch == "helm":
            _, text, data = steer_degrees(ship, units.rad_to_deg(judged.course))
        else:
            text, data = carry_out(ship, judged)
    except OrderError as exc:
        ship.note(
            "notable",
            "helm.course_given",
            f"She has way on her, but the course held for her could not be given: {exc}",
            ship.name,
        )
        return
    text += hold_behind_work(ship, course, bool(pending["helm_order"]), judged.branch)
    said = judged.words or f"{units.format_heading(course)} is steered"
    head = "She has way on her now"
    if held_for_way:
        knots = units.ms_to_knots(float(ship.dyn.u))
        head = f"She has gathered way, {knots:.1f} knots, her sails drawing"
    elif by_her_sweeps:
        head = "Her sweeps pull her"
    elif pending.get("crossing") in (TILL_ROUND, TILL_BOXED_OFF):
        head = "She has come round" if pending["crossing"] == TILL_ROUND else "She is boxed off"
    ship.note(
        "notable",
        "helm.course_given",
        f"{head}: {said}. {text}".rstrip(),
        ship.name,
        # the held-for key only for a course held for way, so that the eye's and the
        # wake's lines are as they were
        {"judged": judged.branch, "course_deg": pending["course_deg"], "helm": data}
        | ({"held_for": "way"} if held_for_way else {}),
    )


# The wind across the stern (package 58b, item 3; the owner's ruling of 2026-10-23: nothing
# is ordered by the helm). A turn by the stern of `WAKE_HELM_POINTS` or less is the helm's,
# and a fore-and-after's long one a gybe by the helm; the sails answer it as 43b and 37m
# built them, and that is not changed: a boom comes over by itself (its strain line), a
# dipping lug left on the old side is pressed against its mast and draws at
# `physics.sails.LUG_AGAINST_MAST_AREA` until it is dipped, square yards left braced for the
# old tack are by the lee. What the deck adds is one line when the wind has come across
# the stern and left a lug against its mast or the yards by the lee ("dip them when you
# will"), once a crossing, and nothing done: the sail work is the captain's next order (the
# rules captain gives it, `captains.Captain._across_the_stern`). The crossing is counted
# when the wind is this far past dead astern on the new quarter, so that a ship running
# with the wind yawing about her stern is not told of it at every yaw (judgement: a point,
# more than a helmsman's yaw before it).
STERN_CROSSED_DEG = 11.25
STERN_WATCH = "stern_watch"  # `ship.extra`: the side the wind was last on, a plain dict
# The wind round ahead (package 90, A1a; Design-Package90-Engine.md §2.3 item 1): a shift of wind
# through her bow outside a manoeuvre takes her round onto the other tack, and leaves a whole
# lateen, or a lugger's dipping lug, on the bad hand against its mast, which the stern watch did
# not hear (the silent bad hand of package 75's B3.3b). Said once a crossing, when the wind is
# this far past dead ahead on the new bow (a point, as astern), and only where there is a sail to
# say it of, so that no other ship's watch keeps anything more (`STERN_WATCH`'s "bow", pending).
BOW_CROSSED_DEG = 11.25


# The anchor's work, in which she is not sailed (`_whole_ship_work`).
ANCHOR_WORK = frozenset({"let_go_anchor", "weigh_anchor", "moor", "unmoor", "furl_all"})


def _whole_ship_work(ship: Any) -> bool:
    """A manoeuvre of the whole ship in hand (a tack, a wear, heaving to, getting under way, coming
    to an anchor) or her lying to: it does its own sail work. A signal making, the lead, the guns
    cast loose are the ship's too, and work no sail: the King's cutter gybed in chase while her
    private signal was going up, and nobody was told."""
    from freesail.evolutions.scripts import HELM_MANOEUVRES

    extra = getattr(ship, "extra", None) or {}
    if "hove_to" in extra:
        return True
    runner = extra.get("evolutions")
    for inst in getattr(runner, "instances", None) or []:
        if inst.evo.id not in HELM_MANOEUVRES | ANCHOR_WORK:
            continue
        script = getattr(inst, "script", None)
        if inst.evo.id == "get_under_way" and getattr(script, "cast_done", False):
            continue  # cast and under way, the anchor at the cathead: her sails are set
        return True
    return False


def watch_the_stern(ship: Any) -> None:
    """Each tick (`evolutions.runner.Runner.step`): when the wind has come across her stern
    (abaft the beam on both sides, past dead astern by `STERN_CROSSED_DEG`) and a dipping
    lug lies against its mast or a square yard is braced for the old tack, one line says so,
    once for the crossing (package 58b, item 3). Nothing is ordered; a crossing in a
    manoeuvre is the manoeuvre's."""
    dyn = getattr(ship, "dyn", None)
    extra = getattr(ship, "extra", None)
    if dyn is None or not isinstance(extra, dict):
        return
    awa = float(dyn.apparent_wind_angle)
    side = "starboard" if awa >= 0.0 else "larboard"  # the side the wind is on
    watch = extra.get(STERN_WATCH)
    if not isinstance(watch, dict):
        extra[STERN_WATCH] = {"side": side}
        return
    if side == watch.get("side"):
        if watch.get("bow") == side and abs(awa) >= math.radians(BOW_CROSSED_DEG):
            # a point past dead ahead on the new bow: the crossing's line (package 90, A1a)
            del watch["bow"]
            _across_the_bow(ship, side)
        return
    if abs(awa) < math.pi / 2.0:
        # through the eye or before the beam: a tack's, or the wind's shift ahead; outside a
        # manoeuvre, with a whole lateen or a lugger's lug left on its mast, pending the bow's
        # line (package 90, A1a)
        watch["side"] = side
        watch.pop("bow", None)
        if any(_on_the_bad_hand(ship, side)) and not _whole_ship_work(ship):
            if not extra.get("aground"):
                watch["bow"] = side
        return
    if math.pi - abs(awa) < math.radians(STERN_CROSSED_DEG):
        return  # not yet a point past dead astern on the new quarter
    old = watch.get("side")
    watch["side"] = side
    if _whole_ship_work(ship) or extra.get("aground"):
        return
    from freesail.evolutions.scripts import (
        _yards_aback_for,
        boom_sails,
        dipping_lugs,
        whole_lateens,
    )

    lee = "larboard" if side == "starboard" else "starboard"
    lugs = [sl for sl in dipping_lugs(ship) if sl.lug_side is not None and sl.lug_side != lee]
    # a whole lateen left on the old side reads as a dipping lug does (package 90, A1a)
    lateens = [sl for sl in whole_lateens(ship) if sl.lug_side is not None and sl.lug_side != lee]
    sign = 1.0 if side == "starboard" else -1.0
    yards = _yards_aback_for(ship, sign)
    heads = _head_sheets_to_windward(ship)
    if not lugs and not yards and not lateens and not heads:
        return
    said = []
    if lugs:
        said.append(_against_their_masts(ship, lugs, "dip"))
    if lateens:
        said.append(_lies_on_the_mast(ship, lateens))
    if yards:
        said.append(
            f"the yards are braced for the {old} tack, by the lee; brace them round when you will"
        )
    if heads and not yards:
        said.append("her head sheets are held to windward; trim the sheets when you will")
    booms = [sl.id for sl in boom_sails(ship)]
    data: dict[str, Any] = {
        "side": side,
        "lugs": [sl.id for sl in lugs],
        "yards": [y.id for y in yards],
        "booms": booms,
    }
    if lateens:
        data["lateens"] = [sl.id for sl in lateens]  # package 90, A1a: only where she has one
    ship.note(
        "notable",
        "sail.across_the_stern",
        f"The wind has come across the stern to the {side} quarter: " + "; and ".join(said) + ".",
        ship.name,
        data,
    )


def _head_sheets_to_windward(ship: Any) -> list[Any]:
    """The head sails set and sheeted still for the tack she has left: a fore-and-after gybed by the
    helm is left so, and as the wind comes forward of the beam they lie aback and she gripes into
    the wind. The King's cutter of the first action, in chase, lay aback so for half an hour
    (carried fault 571's own course, given her at last)."""
    from freesail.evolutions import trim as yard_trim
    from freesail.evolutions.scripts import head_sails

    return [sl for sl in head_sails(ship) if yard_trim.read_sheet(ship, sl).held_to_windward]


def _against_their_masts(ship: Any, lugs: list[Any], verb: str) -> str:
    """'the mainsail is against its mast; dip it when you will' (package 58b's words)."""
    from freesail.evolutions.scripts import names_of_sails

    one = len(lugs) == 1
    names = names_of_sails(ship, lugs)
    return (
        f"{names} {'is' if one else 'are'} against {'its mast' if one else 'their masts'}; "
        f"{verb} {'it' if one else 'them'} when you will"
    )


def _lies_on_the_mast(ship: Any, lateens: list[Any]) -> str:
    """'the mainsail lies on the mast; shift it when you will': a whole lateen left on the bad
    hand (package 90, A1a; Design-Package90-Engine.md §2.3 item 1, JUDGEMENT on the words)."""
    from freesail.evolutions.scripts import sails_listed

    one = len(lateens) == 1
    names = sails_listed(ship, lateens)  # in their order, the order taken as said (nudge 77)
    return (
        f"{names} {'lies on the mast' if one else 'lie on their masts'}; "
        f"shift {names} when you will"
    )


def _aback_against_the_mast(ship: Any, lateens: list[Any]) -> str:
    """'the mainsail is aback against the mast; shift the mainsail or box her off': a whole
    lateen held aback by the wind come round ahead onto its cloth (package 90, A1d;
    Design-Package90-Engine.md §2.4.3a, JUDGEMENT on the words). The line names what is measured
    to relieve it, in the orders she will take, as the strain's warning does
    (`strain.pressed_reliefs`; the lead's nudge 60, item 3): the yard shifted, or her head boxed
    off where she has head yards to brace abox, which shifts it (A1b); not the sheet let fly,
    which eases it no more than doing nothing, nor "bear away", which on that tack keeps it
    aback. Before nudge 60, "let fly its sheet, shift it or box her off", the box offered to the
    xebec, which refuses it; before nudge 53, "shift it when you will", said of yards at 1.2 to
    1.7 of their ratings."""
    from freesail.evolutions.scripts import sails_listed
    from freesail.physics.strain import pressed_reliefs

    one = len(lateens) == 1
    names = sails_listed(ship, lateens)  # in their order, the order taken as said (nudge 77)
    return (
        f"{names} {'is aback against the mast' if one else 'are aback against their masts'}; "
        f"{pressed_reliefs(ship, 'aback', names)}"
    )


def _on_the_bad_hand(ship: Any, side: str) -> tuple[list[Any], list[Any]]:
    """The lugger's dipping lugs (never a settee: `lugger_lugs`) and the whole lateens set whose
    yards hang on the weather side of their masts, the wind on `side` (package 90, A1a)."""
    from freesail.evolutions.scripts import lugger_lugs, whole_lateens

    lee = "larboard" if side == "starboard" else "starboard"
    lugs = [sl for sl in lugger_lugs(ship) if sl.lug_side is not None and sl.lug_side != lee]
    lateens = [sl for sl in whole_lateens(ship) if sl.lug_side is not None and sl.lug_side != lee]
    return lugs, lateens


def _across_the_bow(ship: Any, side: str) -> None:
    """The wind come round ahead through her bow outside a manoeuvre (package 90, A1a): one line,
    once the crossing, where a lugger's lug or a whole lateen lies on its mast; nothing is
    ordered (the captain's next order: the rules captain's at A1c)."""
    if _whole_ship_work(ship) or (getattr(ship, "extra", None) or {}).get("aground"):
        return
    lugs, lateens = _on_the_bad_hand(ship, side)
    if not lugs and not lateens:
        return
    said = []
    if lugs:
        said.append(_against_their_masts(ship, lugs, "dip"))
    if lateens:
        from freesail.evolutions import trim as yard_trim

        # held aback (package 90, A1d): the wind come round ahead onto the side its cloth lies
        # on, pressed on its mast; else drawn round it to leeward, on the bad hand (A1a's words)
        aback = [sl for sl in lateens if yard_trim.read_sheet(ship, sl).held_to_windward]
        lying = [sl for sl in lateens if sl not in aback]
        if aback:
            said.append(_aback_against_the_mast(ship, aback))
        if lying:
            said.append(_lies_on_the_mast(ship, lying))
    ship.note(
        "notable",
        "sail.across_the_bow",
        f"The wind has come round ahead to the {side} bow: " + "; and ".join(said) + ".",
        ship.name,
        {"side": side, "lugs": [sl.id for sl in lugs], "lateens": [sl.id for sl in lateens]},
    )


def steer_degrees(ship: Any, degrees: float) -> Result:
    """The helm put for a course in whole degrees, as `steer <degrees>` puts it, with no
    judgement of it (the judgement has been made)."""
    from freesail.orders import verbs

    return verbs.steer_as_given(ship, f"steer {degrees:.0f}")


def keep_her_by_the_wind(ship: Any) -> Result:
    """The helm put full and by for a course as it was judged: the helm's own doing, and no later
    order of the captain's (`belay_for_a_later_course`)."""
    from freesail.orders import verbs

    return verbs.steer_as_given(ship, "keep her full and by")


def _world_with_lookout(ship: Any) -> Any:
    """The World with a lookout at the masthead (a chart), for the other sail's orders;
    refused in words on the plane."""
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    if world is None or getattr(world, "lookout", None) is None:
        raise OrderError(
            "No lookout is kept: the scenario gives her no chart, and there is no sea for "
            "another sail to be on."
        )
    return world


def _sail_and_rest(verb_phrase: str, rest: str) -> str | None:
    """The sail a `make her out` names: the words after the verb, with the verb's own kind
    joined before them when they are the lookout's clauses ('make out the brig on the
    larboard quarter' is the brig and the quarter; package 95); the words alone when they
    name her otherwise, as before."""
    from freesail.world import lookout

    kind = _sail_named(verb_phrase)
    if not rest:
        return kind
    if kind is None or not lookout.SAIL_BY_NAME:
        return rest
    said = lookout.read_sail_words(rest)
    if said is not None and (not said.name or said.name.startswith("of ")):
        # the clauses alone after the verb, or the rest of a ship 'of the line' or 'of war':
        # the verb's kind with them
        return f"the {kind} {rest}"
    return rest


def _sail_named(verb_phrase: str) -> str | None:
    """Which sail a phrase names of itself: 'make out the brig' names the brig; 'make her
    out' names none (the nearest)."""
    words = verb_phrase.split()
    for word in ("brig", "cutter", "ship", "schooner", "frigate", "stranger", "sail"):
        if word in words:
            return word
    return None


_FIX_LEAD = re.compile(r"^(?:by|on|of|from|with|upon)\s+", re.IGNORECASE)
_FIX_SPLIT = re.compile(r"\s*,\s*(?:and\s+)?|\s+and\s+", re.IGNORECASE)


def _fix_names(nav: Any, rest: str) -> list[str]:
    """The marks a fix is to be taken by, as the words after `take a fix` name them
    ('by the Lizard and the Manacles', 'by the Lizard, Black Head and St Anthony's
    light'): each the name of a mark in sight by any of its words (`mark_in_sight`, with
    its refusals); none for a bare `take a fix`. The grammar hands the words on without
    their commas, so a run of words between two 'and's that is no one mark is divided
    where each part is a mark in sight ('Black Head St Anthony's Head and the Deadman');
    a name that holds an 'and' of its own ('the Penwin and the Vaze') is one mark."""
    words = _FIX_LEAD.sub("", rest.strip().rstrip("."))
    if not words:
        return []
    lookout = getattr(nav.world, "lookout", None)

    def known(text: str) -> str | None:
        """The name in sight a run of words means, or None."""
        if lookout is None or not text:
            return None
        seen = lookout.find(text)
        if seen is not None:
            return str(seen.feature.name)  # by the name the lookout says
        try:
            return mark_in_sight(nav, text, refuse=False)
        except OrderError:
            return None

    def divided(text: str) -> list[str] | None:
        """A run of words as two or three marks in sight, said one after another."""
        tokens = text.split()
        n = len(tokens)
        for i in range(1, n):
            head, tail = known(" ".join(tokens[:i])), known(" ".join(tokens[i:]))
            if head and tail:
                return [head, tail]
        for i in range(1, n - 1):
            for j in range(i + 1, n):
                three = [
                    known(" ".join(tokens[:i])),
                    known(" ".join(tokens[i:j])),
                    known(" ".join(tokens[j:])),
                ]
                if all(three):
                    return [name for name in three if name]
        return None

    whole = known(words)
    if whole is not None and " and " not in f" {words.lower()} ".replace(",", " "):
        return [whole]
    names: list[str] = []
    for part in (w.strip() for w in _FIX_SPLIT.split(words)):
        if not part:
            continue
        one = known(part)
        if one is not None:
            names.append(one)
            continue
        several = divided(part)
        # not in sight by any division: left as said, for the refusal that names it
        names.extend(several if several else [mark_in_sight(nav, part) or part])
    if whole is not None and len(set(names)) < 2:
        return [whole]  # 'the Penwin and the Vaze': one mark with an 'and' of its own
    return list(dict.fromkeys(names))


# ---------------------------------------------------------------------------
# A point off a place of the chart (package 37l): `shape a course for a mile west of
# Ushant`, `... for two miles south of the Lizard`, `... for half a league NW of Bas`
# ---------------------------------------------------------------------------

_OFF_UNITS_M = {
    "cable": units.CABLE,
    "cables": units.CABLE,
    "mile": units.NAUTICAL_MILE,
    "miles": units.NAUTICAL_MILE,
    "league": 3.0 * units.NAUTICAL_MILE,
    "leagues": 3.0 * units.NAUTICAL_MILE,
}


def _off_a_place(world: Any, said: str) -> tuple[Any, str] | None:
    """A point laid off from a place of the chart by a distance and a point of the
    compass ('a mile west of ushant'): (the position, the words for the log); None when
    the words are not of that form; refused in words when they are and the place is not
    the chart's or the point is no point."""
    from freesail.orders import numbers
    from freesail.world.geo import destination

    words = said.lower().replace("-", " ").split()
    got = numbers.read(words, 0)
    if got is None:
        return None
    value, used = got
    unit = words[used] if used < len(words) else ""
    if unit not in _OFF_UNITS_M:
        return None
    rest = words[used + 1 :]
    if rest[:2] == ["to", "the"]:
        rest = rest[2:]
    elif rest[:1] == ["to"]:
        rest = rest[1:]
    if "of" not in rest and "off" not in rest:
        return None
    k = next(i for i, w in enumerate(rest) if w in ("of", "off"))
    point_words, place = rest[:k], " ".join(rest[k + 1 :])
    if not point_words or not place:
        return None
    toward = _course(" ".join(point_words))
    if toward is None:
        raise OrderError(
            f"'{' '.join(point_words)}' is not a point of the compass; say 'shape a course "
            f"for a mile west of {place}'."
        )
    chart = getattr(world, "chart", None)
    feature = chart.find_feature(place) if chart is not None else None
    if feature is None:
        raise OrderError(_no_place_words(chart, place))
    target = destination(feature.position, units.rad_to_deg(toward), value * _OFF_UNITS_M[unit])
    distance = " ".join(words[: used + 1])
    return target, f"{distance} {units.point_name(toward, full=True)} of {feature.name}"


# `put her about` (package 45, Part B item 4; the owner's notes 4 and 7 of gate m6a: missed
# stays under a reefed main topsail and staysails, and after the headsails blew out). She
# wears when her sail is short or she has lately missed stays, and tacks regardless with
# the land close to leeward, since wearing loses the ground. The figures are the
# doctrine's where a captain gives the order (`data/captains/*.yaml`: `wear_wind_kn`,
# `tack_regardless_nm`) and these by default: thirty knots is the starter book's shorten-
# sail line and Luce's "To wear ship ... in a gale"; two miles is the planner's danger
# berth doubled (judgement); an hour is a watch's half.
WEAR_WIND_KN = 30.0
TACK_REGARDLESS_NM = 2.0
MISSED_STAYS_WITHIN_S = 3600
CLOSE_REEF = 3
# Package 90, A1c (the lead's ruling of 2026-11-18, nudge 18; docs/design/Design-Package90-
# Engine.md §2.3 item 6): a whole lateen is not put in stays in a strong wind (Forfait 1788
# p. 119: taken aback, her lateens cost the masts or the yards). Over this mean true wind, with
# a whole lateen set, `put her about` and the course's judgement wear her, and tack her regardless
# where there is no room to wear; an ordered `tack ship` is obeyed and warned. A module constant
# beside `WEAR_WIND_KN`, since neither reads a captain's book: so it serves every voice, the
# player's, a model's, the director's and the rules captain's. JUDGEMENT on the figure:
# Beaufort's strong breeze.
LATEEN_TACK_KN = 22.0
LATEEN_STAYS_WORDS = ": a lateen is not put in stays in a strong wind"

# Carried fault 217 (the lead's nudge 348): a xebec under her fore lateen alone was tacked near a
# lee shore, "where wearing would lose the ground"; she missed stays and was aground in 21 minutes,
# and `wear ship` from the same second kept her clear. A ship of whole lateens like to miss stays
# (`scripts.like_to_miss_stays`) is worn wherever she lies: a wear lost such a ship 130 to 870 m,
# 1,070 in that gale, and the tack is no way round for her.
NO_SAIL_ON_THE_MAIN_WORDS = (
    "no sail is set on her main mast, and without it she is like to miss stays"
)


def mean_true_wind_kn(ship: Any) -> float | None:
    """The readings' mean true wind in knots (the true wind where it has no mean): the wind
    `put_about_choice` reads its strong wind against, and the course's judgement and the tack's
    warning with it (package 90, A1c). None with no readings."""
    from freesail.orders.prompt import world_of

    readings = getattr(world_of(ship), "readings", None)
    if readings is None:
        return None
    w = readings.value("mean_true_wind_speed")
    if w is None:
        w = readings.value("true_wind_speed")
    return units.ms_to_knots(float(w)) if w is not None else None


def lateen_strong_wind_kn(ship: Any) -> float | None:
    """The mean true wind in knots where a whole lateen is set and it is over `LATEEN_TACK_KN`
    (package 90, A1c), else None: every other ship's choice as it was."""
    from freesail.evolutions.scripts import whole_lateens

    if not whole_lateens(ship):
        return None
    kn = mean_true_wind_kn(ship)
    return kn if kn is not None and kn > LATEEN_TACK_KN else None


# The room a wear takes (package 88, item 2; 57's station gale: the frigate beating for her
# station off Ushant in a westerly gale was worn round by the leg's course law with the land
# two miles on her lee quarter, would not come round, and set down on the islands of the
# Molène passage): the land or a charted danger within `TACK_REGARDLESS_NM` (the captain's
# doctrine's `tack_regardless_nm` where a captain gives the order) anywhere in the lee half,
# by the lookout's nearest land, the coast by the chart at the account and the charted
# dangers by account, as the pilot's line reads them. A wear "making all her way to leeward"
# (Lever 1808 p. 79, OCR line 9707: "whilst she is receding from the wind, she is forced
# rapidly through the water, and making all her way to leeward"); measured in the station
# gale, 0.41 nm to leeward in thirteen minutes, and then the drift of a wear that fails.
# `WEAR_ROOM` is the law's switch, for the bisection of what it moved (package 88).
WEAR_ROOM = True
LEE_HALF_DEG = 90.0
WEARS_IN_M = 2.0 * units.CABLE  # the room to leeward a wear takes with the hands at it (judgement)
# The ways at which a course's water is looked at with the tide the master allows, where he allows a
# quarter of a knot or more (`_water_for_her`; judgement: under her topsails, and her plain sail)
WATER_AT_KN, WATER_TIDE_KN = (3.0, 6.0), 0.25


def _tack_regardless_nm(world: Any) -> float:
    """The doctrine's `tack_regardless_nm` of the captain who has the ship, else the
    default."""
    cap = getattr(world, "captain", None)
    d = getattr(cap, "doctrine", None) if cap is not None else None
    try:
        v = d.threshold("tack_regardless_nm") if d is not None else None
    except Exception:  # noqa: BLE001 - a doctrine without the figure
        v = None
    return float(v) if v is not None else TACK_REGARDLESS_NM


def no_room_to_wear(ship: Any) -> str:
    """The words for the land or danger within the room a wear would take under her lee
    (`WEAR_ROOM`), or "" when she has the room."""
    from freesail.orders.prompt import world_of
    from freesail.world.reckoning import miles_words

    world = world_of(ship)
    readings = getattr(world, "readings", None)
    if not WEAR_ROOM or readings is None:
        return ""
    frm = readings.value("mean_true_wind_from")
    if frm is None:
        frm = readings.value("true_wind_from")
    if frm is None:
        return ""
    lee = (units.rad_to_deg(float(frm)) + 180.0) % 360.0
    room = _tack_regardless_nm(world)

    def in_lee(brg: float) -> bool:
        return abs(units.rad_to_deg(units.wrap_pi(math.radians(brg - lee)))) <= LEE_HALF_DEG

    found: list[tuple[float, str]] = []
    near = readings.value("nearest_land")
    if isinstance(near, dict) and near.get("metres") is not None and near.get("bearing"):
        try:
            brg = units.rad_to_deg(units.parse_course(str(near["bearing"])))
        except (ValueError, units.CourseError):
            brg = None
        nm = float(near["metres"]) / units.NAUTICAL_MILE
        if brg is not None and in_lee(brg) and nm <= room:
            found.append((nm, f"{near.get('name') or 'the land'} {miles_words(nm)} under her lee"))
    nav = getattr(world, "navigation", None)
    chart = getattr(world, "chart", None)
    if nav is not None and chart is not None:
        try:
            here = nav.account_now()
            coast = chart.coast_distance(here) if here is not None else None
        except Exception:  # noqa: BLE001 - a chart with no field here
            coast = None
        if coast is not None:
            nm = float(coast[0]) / units.NAUTICAL_MILE
            if in_lee(float(coast[1])) and nm <= room:
                found.append((nm, f"the coast {miles_words(nm)} under her lee by the chart"))
    dangers = readings.value("dangers")
    if isinstance(dangers, dict):
        for item in dangers.get("items") or []:
            if item.get("metres") is None or item.get("bearing") is None:
                continue
            nm = float(item["metres"]) / units.NAUTICAL_MILE
            if in_lee(units.rad_to_deg(float(item["bearing"]))) and nm <= room:
                found.append(
                    (nm, f"{item.get('name') or 'a danger'} {miles_words(nm)} under her lee")
                )
    if not found:
        return ""
    return min(found)[1]


def _water_by_the_chart(ship: Any) -> tuple[Any, Any, float] | None:
    """What may be asked of the chart at her own account: (`water(from, heading)`, how far she has
    water on a heading in metres, infinite past the reach; where she is by account; the reach, as
    far as a shore is looked for under her lee, `_tack_regardless_nm`). None with no chart or no
    account. With the tide: the ebb in Carrick Road, a knot and a quarter, set a frigate off the SSE
    given her with two miles of water on to the Black Rock (the join of 650 with 613, on which she
    gathers way sooner and runs on farther)."""
    from freesail.orders.prompt import world_of
    from freesail.world.geo import destination

    world = world_of(ship)
    chart, nav = getattr(world, "chart", None), getattr(world, "navigation", None)
    hull = getattr(ship, "hull", None)
    if None in (chart, nav, hull):
        return None
    try:
        here = nav.account_now()
    except Exception:  # noqa: BLE001 - an account not yet kept
        here = None
    if here is None:
        return None
    wants = float(hull.spec.draught_m) + 0.5  # at low water (judgement)
    reach = _tack_regardless_nm(world) * units.NAUTICAL_MILE

    tide = nav.tide_allowed()
    knots, toward = float(tide.get("knots") or 0.0), math.radians(tide.get("toward_deg") or 0.0)

    def water(pos: Any, heading: float) -> float:
        """How far she has water on a heading, a cable off every danger and half a cable to either
        side: as she makes it good with the tide her master allows, which sets her off it the more
        the slower she goes, by both of `WATER_AT_KN`."""
        ends: list[float] = []
        for kn in WATER_AT_KN if knots >= WATER_TIDE_KN else ():
            east = kn * math.sin(heading) + knots * math.sin(toward)
            north = kn * math.cos(heading) + knots * math.cos(toward)
            ends.append(clear(pos, units.rad_to_deg(math.atan2(east, north)) % 360.0))
        return min(ends) if ends else clear(pos, units.rad_to_deg(heading) % 360.0)

    def clear(pos: Any, way: float) -> float:
        near = chart.dangers_ahead(pos, way, reach, units.CABLE, 0, wants)
        ends = [max(r[1], 0.0) for r in near]
        for side in (0.0, 0.5 * units.CABLE, -0.5 * units.CABLE):
            shoal = chart.shoal_ahead(destination(pos, way + 90.0, side), way, reach, wants)
            ends += [shoal[0]] if shoal else []
        return min(ends, default=math.inf)

    return water, here, reach


def _leads_on_to(ship: Any, by_the_wind: float, course: float) -> str:
    """Of a course she is to be put about for with no room to wear: in how far it has her on the
    shoal by the chart, in words, where by the wind on the tack she is on she has more water; else
    nothing (radians both). Off Port Mahon her book shaped W for the channel, the line crossing the
    Isle Ayre a mile under her lee, and she was put about for it on to the island (599)."""
    asked = _water_by_the_chart(ship)
    if asked is None:
        return ""
    water, here, _ = asked
    off = water(here, course)
    return _miles_or_cables(off) if off < water(here, by_the_wind) else ""


def _comes_round_for(ship: Any, to: float, wind_from: float) -> bool:
    """Whether she is put about or worn for a course (radians), when her people can come to it, and
    does not go to it by the helm alone from where she is."""
    over = _crosses(float(ship.dyn.heading), to, wind_from, sails_wind_from(ship, wind_from))
    return over == "eye" or (over == "wake" and _square_sail_set(ship))


def _water_for_her(ship: Any, by_the_wind: float, course: float) -> tuple[str, float, str] | None:
    """Kept by the wind on the tack she is on to claw off a shore she would be on another: (in how
    far, in words; the course to give her, the nearest to the one wanted, both radians, that she
    can lie and that has water for her; and what water, in words), by the chart at her own account
    (`_water_by_the_chart`). None where she has the water to claw off, or no course is better, and
    then she claws off.

    A course the helm alone takes her to, laid on her tack or gybed for with no square sail set, is
    looked at from where she is; any other from where a wear will have left her, two cables on by
    the wind till the hands come to it and two to leeward (OLD: all of them from there; the wind at
    NNW in Carrick Road, the one given her for Plymouth, which the helm laid, led on to the mud, and
    a brig off the Gull rock with no topsail set yet gybed on to it): the nearest clear, and else
    the one with the most water."""
    from freesail.evolutions.scripts import close_hauled_true_angle
    from freesail.orders.prompt import world_of
    from freesail.world.geo import destination

    asked, wind = _water_by_the_chart(ship), getattr(world_of(ship), "wind", None)
    if asked is None or wind is None:
        return None
    water, here, reach = asked
    ahead = water(here, by_the_wind)
    if ahead == math.inf:
        return None
    wind_from = float(wind.direction_from)
    lee = units.rad_to_deg(wind_from) + 180.0
    worn = destination(
        destination(here, units.rad_to_deg(by_the_wind) % 360.0, WEARS_IN_M), lee, WEARS_IN_M
    )
    least = close_hauled_true_angle(ship) + COURSE_NOT_LAID_MARGIN_POINTS * units.POINT
    best, most = None, ahead
    for k in range(65):  # the course itself, and half a point to either side by turns
        to = units.wrap_2pi(course + (k + 1) // 2 * (0.5 if k % 2 else -0.5) * units.POINT)
        if k and abs(units.wrap_pi(to - wind_from)) < least:
            continue
        found = water(worn if _comes_round_for(ship, to, wind_from) else here, to)
        if found > most:
            best, most = to, found
        if found == math.inf:
            break
    if best is None:
        return None
    near = "the course itself," if best == units.wrap_2pi(course) else "the nearest to it"
    what = f"{near} with {_miles_or_cables(reach)} of water for her"
    if most < math.inf:
        what = f"the most water for her, {_miles_or_cables(most)} of it,"
    return _miles_or_cables(ahead), best, what


def _far_m(shaped: dict[str, Any]) -> float:
    """How far off the place shaped for is, in metres."""
    return float(shaped.get("distance_nm") or math.inf) * units.NAUTICAL_MILE


def water_on_the_course(ship: Any, judged: Judgement, course: float, far_m: float) -> Any:
    """Said after a course shaped (radians) that has not water for her as far as the place, or as
    far as is looked for (carried fault 675): how far it has, and the nearest course that has more,
    by the chart at her own account with the tide her master allows (`_water_for_her`): (the words,
    the data), or None. The line's dangers were said before and the way clear of them was not: in
    Carrick Road, Ushant shaped for, "the line crosses the Black Rock". Nothing is turned: the
    helm has the course ordered, and the other is the captain's to give (milestone 5's rule).

    Of one she must come round for it says that the water is hers if she does so at once, and to
    ask again when she has. (OLD, in Carrick Road, her people still at the anchor, she came round
    minutes late and three cables off, and the 2 miles promised were a cable: the chart's reader.)
    """
    from freesail.orders.prompt import world_of

    asked = _water_by_the_chart(ship)
    if asked is None or judged.instead or judged.refused:
        return None
    water, here, reach = asked
    off = water(here, course)
    if off >= far_m or _miles_or_cables(off) == _miles_or_cables(reach):
        return None  # as far as the place, or as is looked for, in the words it would be said in
    found = _water_for_her(ship, course, course)
    if found is None or found[1] == units.wrap_2pi(course):
        return None  # (the course itself: she has the water for it when she has worn)
    _, clear, what = found
    near = "is" if what.startswith("the nearest") else "has"
    words = (
        f"She has water on it for {_miles_or_cables(off)}; {units.format_heading(clear)} {near} "
        f"{what.rstrip(',')}, by the chart"
    )
    if _comes_round_for(ship, clear, float(world_of(ship).wind.direction_from)):
        words += ", if she comes round for it at once: shape the course again when she has"
    words += "."
    return words, {"for_m": round(off), "course_deg": round(units.rad_to_deg(clear), 1)}


def _miles_or_cables(metres: float) -> str:
    """'2 miles', 'half a mile', 'four cables', 'less than a cable': a stretch of water ahead."""
    from freesail.world.reckoning import miles_words, number_words

    if metres >= 0.5 * units.NAUTICAL_MILE:
        return miles_words(metres / units.NAUTICAL_MILE)
    cables = int(metres / units.CABLE)
    if cables == 0:
        return "less than a cable"
    return "a cable" if cables == 1 else f"{number_words(cables)} cables"


def put_about_choice(ship: Any) -> tuple[str, str]:
    from freesail.world.reckoning import miles_words

    """('tack ship' | 'wear ship', why): the rule above, read from the ship and the
    readings (her sails, the wind, the nearest land to leeward, the log's missed stays)."""
    from freesail.evolutions.scripts import like_to_miss_stays
    from freesail.orders.prompt import world_of

    if like_to_miss_stays(ship):  # carried fault 217: before the land's two returns below
        return "wear ship", NO_SAIL_ON_THE_MAIN_WORDS
    world = world_of(ship)
    readings = getattr(world, "readings", None)
    reasons: list[str] = []
    # the land to leeward: tack regardless within TACK_REGARDLESS_NM
    close = None
    wind_from = None
    if readings is not None:
        near = readings.value("nearest_land")
        frm = readings.value("mean_true_wind_from")
        if frm is None:
            frm = readings.value("true_wind_from")
        wind_from = float(frm) if frm is not None else None
        if isinstance(near, dict) and near.get("metres") is not None and wind_from is not None:
            brg = near.get("bearing_deg")
            if brg is None and near.get("bearing"):
                try:
                    brg = units.rad_to_deg(units.parse_course(str(near["bearing"])))
                except (ValueError, units.CourseError):
                    brg = None
            if brg is not None:
                toward = (units.rad_to_deg(wind_from) + 180.0) % 360.0
                to_lee = abs(units.wrap_pi(math.radians(float(brg) - toward))) < math.radians(67.5)
                if to_lee:
                    close = float(near["metres"]) / units.NAUTICAL_MILE
    if close is not None and close < TACK_REGARDLESS_NM:
        return "tack ship", (
            f"the land {miles_words(close)} to leeward, where wearing would lose the ground"
        )
    blocked = no_room_to_wear(ship)
    if blocked:
        return "tack ship", f"{blocked}, where wearing would lose the ground"
    sails = getattr(ship, "sails", {}) or {}
    groups = getattr(ship, "groups", {}) or {}
    head = [
        sails[sid]
        for g in ("jibs", "staysails", "head sails")
        for sid in groups.get(g, [])
        if sid in sails
    ]
    if not head:
        head = [sl for sl in sails.values() if sl.cls == "jibheaded" and sl.x_m > 0]
    if head and not any(sl.is_set for sl in head):
        reasons.append("no head sail set")
    topsails = [sails[sid] for sid in groups.get("topsails", []) if sid in sails]
    if (
        topsails
        and all(sl.reefs >= CLOSE_REEF for sl in topsails if sl.is_set)
        and any(sl.is_set for sl in topsails)
    ):
        reasons.append("the topsails close-reefed")
    wind_kn = None
    if readings is not None:
        w = readings.value("mean_true_wind_speed")
        if w is None:
            w = readings.value("true_wind_speed")
        wind_kn = units.ms_to_knots(float(w)) if w is not None else None
    lateen = lateen_strong_wind_kn(ship) is not None  # package 90, A1c
    if wind_kn is not None and wind_kn > WEAR_WIND_KN:
        reasons.append(f"the wind {wind_kn:.0f} knots{LATEEN_STAYS_WORDS if lateen else ''}")
    elif lateen and wind_kn is not None:
        reasons.append(f"the wind {wind_kn:.0f} knots{LATEEN_STAYS_WORDS}")
    log = getattr(world, "log", None)
    tick = world.clock.tick
    if log is not None:
        since = log.since(max(0, tick - MISSED_STAYS_WITHIN_S))
        missed = [e for e in since if e.kind == "ship.missed_stays"]
        if missed:
            reasons.append("she missed stays within the hour")
    if reasons:
        return "wear ship", ", ".join(reasons)
    return "tack ship", "her sail is whole and the wind moderate"


def _lateen_clause_after(ship: Any, rest: str) -> str:
    """The words after `put her about` that are the whole lateens' clause ("and leave the
    lateens"; package 90, A1b), on a hull with a whole lateen alone; "" otherwise, every other
    word after the order passed over as it always was."""
    from freesail.orders.grammar import whole_lateen_hull
    from freesail.orders.vocabulary import key, load_vocabulary

    said = key(rest)
    leads = load_vocabulary().lateen_clause
    if not said or not any(said == lead or said.startswith(lead + " ") for lead in leads):
        return ""
    return rest if whole_lateen_hull(ship) else ""


def put_about(ship: Any, rest: str = "") -> Result:
    """`put her about`: tacks or wears by `put_about_choice`, the choice and its reason
    said before the manoeuvre's own line. The whole lateens' clause after it ("put her about
    and leave the lateens") goes with the tack or the wear chosen, read before the choice is
    said, so that a clause refused says nothing of the choice."""
    from freesail import orders
    from freesail.orders.grammar import parse

    clause = _lateen_clause_after(ship, rest)
    if clause:
        parse(ship, f"tack ship {clause}")  # refused here, in the clause's words, if it is
    from freesail.evolutions.scripts import close_hauled_true_angle, steered_anywhere
    from freesail.orders.prompt import world_of

    if steered_anywhere(ship):
        # at her sweeps in a calm there is no wind to put her about by: she is turned by the helm,
        # to the course a tack would have ended on (package 90, A7)
        wind_from = float(world_of(ship).wind.direction_from)
        side = 1.0 if units.wrap_pi(float(ship.dyn.heading) - wind_from) >= 0.0 else -1.0
        course = units.wrap_2pi(wind_from - side * close_hauled_true_angle(ship))
        kind, text, data = steer_degrees(ship, units.rad_to_deg(course))
        why = "her sweeps turn her, there being no wind to do it"
        return kind, f"Put about: {why}. {text}", dict(data) | {"put_about": "the helm", "why": why}
    verb, why = put_about_choice(ship)
    choice = "wearing" if verb == "wear ship" else "tacking"
    # the choice said as a note of the ship's (the World drops an evolution order's own
    # text when the runner has logged its start), before the manoeuvre's own line
    note = getattr(ship, "note", None)
    if callable(note):
        note(
            "notable",
            "ship.put_about",
            f"Put about: {choice}, {why}.",
            data={"put_about": verb, "why": why},
        )
    kind, text, data = orders.handle(ship, f"{verb} {clause}" if clause else verb)
    data = dict(data or {})
    data["put_about"] = verb
    data["why"] = why
    return kind, f"{choice.capitalize()}, {why}. {text}".strip(), data


def _target_of(world: Any, nav: Any, place: str) -> tuple[Any, str, Any]:
    """A place's position, its words and its feature (None for a point): a pricked
    position, a point off a place, or a feature of the chart; refused in words."""
    pricked = _position_in(place)
    if pricked is not None:
        from freesail.world.geo import format_position

        return pricked, format_position(pricked), None
    off = _off_a_place(world, place)
    if off is not None:
        return off[0], off[1], None
    found = nav.place_of(place)  # a feature, or a port by its name (its road)
    if found is None:
        raise OrderError(_no_place_words(world.chart, place))
    return found


def _shape_the_way(ship: Any, nav: Any, dest: str, via: list[str]) -> Result:
    """`shape a course for <place> via <mark>, <mark>` (package 45): the way's points
    worked by `captains.way_marks` (a mark that is land or a danger passed a league off,
    on the hand the straight line puts it; a mark that is water sailed to), the course
    shaped for the first, the rest kept by the master (`Navigation.way`). No routing
    between the marks: the straight line between one and the next, as the plan's."""
    from freesail.world.captains import way_marks

    world = nav.world
    end, end_words, _ = _target_of(world, nav, dest)
    try:
        points = way_marks(world, nav.account_now(), via, end)
    except ValueError as e:
        raise OrderError(str(e)) from None
    first = points[0]
    heading, words, shaped = nav.shape_for(first[1], first[0])
    rest = [
        {"words": w, "said": w, "lat_deg": p.lat_deg, "lon_deg": p.lon_deg, "hand": h}
        for w, p, h in points[1:]
    ]
    # the destination by the words given (a port's name, a place, a point): what the
    # master shapes for when the way comes to it; its full name (`said`) in the lines
    rest.append(
        {
            "words": dest,
            "said": end_words,
            "lat_deg": end.lat_deg,
            "lon_deg": end.lon_deg,
            "hand": "",
        }
    )
    then = "; then " + ", then ".join(x["said"] for x in rest)
    hands = "; ".join(h for _, _, h in points if h)
    words = words.rstrip(".") + then + (f" ({hands})" if hands else "") + "."
    nav.set_way(first[0], first[1], first[2], heading, rest)
    judged = judge_course(ship, heading, helm_order=False)
    helm_text, helm_data = give_judged_course(ship, judged, heading)
    other = water_on_the_course(ship, judged, heading, _far_m(shaped))
    if judged.branch != "helm" or judged.instead:
        words = words.rstrip(".") + f". {judged.words}."
    if other is not None:
        words = words.rstrip(".") + f". {other[0]}"
        shaped["water"] = other[1]
    data = {"verb": "shape a course for", "level": 1, "place": first[0], "heading": heading}
    data |= shaped
    data["helm"] = helm_data
    data["via"] = [x["said"] for x in rest]
    if judged.branch != "helm":
        data["judged"] = judged.branch
    if judged.full_and_by:
        data["course_not_laid"] = True
    return "helm.set", f"{words} {helm_text}".rstrip(), data


def _no_place_words(chart: Any, place: str) -> str:
    """The refusal for a place the chart has not got, with the nearest names it has."""
    if chart is None:
        return "No chart of these waters: there is no place to shape a course for."
    names = sorted({f.name for f in chart.features.values() if f.kind != "transit"})
    near = errors.nearest(
        " ".join(name_words(place)), [" ".join(name_words(n)) for n in names], n=2, cutoff=0.75
    )
    hint = [n for n in names if " ".join(name_words(n)) in near]
    if hint:
        return f"The chart has no place named {place!r}; did you mean {errors.join_names(hint)}?"
    return f"The chart has no place named {place!r}."


# ---------------------------------------------------------------------------
# Where a mark is (package 37l; game 10, `where is ushant`: "Nobody aboard answers to
# 'ushant'"): in sight, the lookout's bearing and estimate; else by account, from the
# master's position (never the truth's) to the chart's place
# ---------------------------------------------------------------------------


def where_is(world: Any, said: str) -> str | None:
    """`where is <mark>`: the words for a mark of the chart, or None when the chart has
    no such name. In sight, its bearing by the master's compass and the lookout's
    estimate; not in sight, its bearing and distance from the account, said as the
    account's."""
    from freesail.world.reckoning import miles_words

    chart = getattr(world, "chart", None)
    nav = getattr(world, "navigation", None)
    if chart is None or nav is None:
        return None
    feature = chart.find_feature(said)
    if feature is None:
        words = name_words(said)
        if words and words[0] == "the":
            words = words[1:]
        found = [
            f
            for f in chart.features.values()
            if f.kind != "transit" and words and set(words) <= set(name_words(f.name))
        ]
        if len({f.id for f in found}) != 1:
            return None
        feature = found[0]
    seen = nav.bearing_reading(feature.name, marks=True)
    if seen is not None:
        return f"{_head(feature.name)}: in sight, bearing {seen['words']}"
    from freesail.world.geo import bearing_and_distance

    here = nav.account_now()
    bearing, metres = bearing_and_distance(here, feature.position)
    point = units.point_name(math.radians(bearing))
    miles = miles_words(metres / units.NAUTICAL_MILE)
    return f"{_head(feature.name)}: not in sight; by account it bears {point}, {miles}"


def _head(name: str) -> str:
    return name[:1].upper() + name[1:]


# ---------------------------------------------------------------------------
# A navigation order read whole without carrying it out (package 37l): a standing order's
# action is read when it is given, so that a mark the chart has not got or a place it
# does not name is refused at the giving and not met at sea
# ---------------------------------------------------------------------------

# The words for a mark that are the lookout's own, or a sail's, never a name of the chart
_MARK_WORDS = frozenset(
    {
        "land",
        "the land",
        "shore",
        "the shore",
        "coast",
        "the coast",
        "headland",
        "nearest land",
        "the nearest land",
        "light",
        "the light",
        "nearest light",
        "the nearest light",
        "sail",
        "the sail",
        "stranger",
        "the stranger",
        "brig",
        "the brig",
        "cutter",
        "the cutter",
        "schooner",
        "the schooner",
        "ship",
        "the ship",
        "frigate",
        "the frigate",
        "pilot cutter",
        "the pilot cutter",
    }
)


def _chart_mark(chart: Any, said: str) -> bool:
    """Whether the words name a mark of the chart: by its name whole, or by words that
    are all among one feature's name's words ('manacle' for Manacle Point)."""
    if chart.find_feature(said) is not None:
        return True
    words = [w for w in name_words(said) if w not in ("the", "of", "and")]
    if not words:
        return False
    return any(set(words) <= set(_name_words(f.name)) for f in chart.features.values())


def check(ship: Any, order: Order) -> None:
    """Read a navigation order whole, without carrying it out: a mark, the marks of a
    fix, a place, a position or an allowance in its words that cannot be read, refused
    in words now. Nothing that depends on the moment (what is in sight, the sky, the
    hour) is judged here: that is the order's own business when it is carried out. On a
    ship with no chart nothing is read (the order is refused in words when it fires, as
    it always was)."""
    from freesail.orders.prompt import world_of

    verb = order.verb
    rest = (order.object or "").strip()
    world = world_of(ship)
    chart = getattr(world, "chart", None) if world is not None else None
    if verb == "set the reckoning to":
        try:
            parse_position(re.sub(r"\b(degrees?|minutes?)\b", " ", rest))
        except ValueError:
            raise OrderError(
                f"'{rest}' is not a position; say 'set the reckoning to 49 52 N 6 10 W'."
            ) from None
        return
    if verb == "my reckoning is":
        _position_or_refuse(rest, verb)
        return
    if verb == "work my reckoning":
        if rest:
            raise OrderError("'work my reckoning' takes nothing after it.")
        return
    if verb == "allow":
        low = " ".join(rest.lower().rstrip(".").split())
        if not rest or low in _BY_THE_BOOK or low in _NO_SET or low.startswith("no set"):
            return
        m = _SET_RE.match(low)
        if m is None:
            raise OrderError(
                "Say how much set and which way: 'allow one knot of set to the east'; or "
                "'allow no set'; or 'allow the tide by the book'."
            )
        _knots(m.group("n"))
        if _course(m.group("dir")) is None:
            raise OrderError(f"'{m.group('dir')}' is not a compass point to allow the set toward.")
        return
    if chart is None:
        return
    if verb == "take a bearing of":
        if not rest:
            raise OrderError(
                "Take a bearing of what? Name a mark of the chart, or say 'the land' or "
                "'the light'."
            )
        key = " ".join(name_words(rest))
        if key in _MARK_WORDS or _chart_mark(chart, rest):
            return
        raise OrderError(
            _no_place_words(chart, rest).replace("no place named", "no mark named")
            + " A bearing is taken of a mark of the chart by its name, of the land or of "
            "the light."
        )
    if verb == "take a fix":
        words = _FIX_LEAD.sub("", rest.strip().rstrip("."))
        if not words:
            return
        for part in (w.strip() for w in _FIX_SPLIT.split(words)):
            if part and not _chart_mark(chart, part) and not _chart_mark(chart, words):
                raise OrderError(
                    f"'{part}' names no mark of the chart. Say 'take a fix', and the master "
                    "takes the marks in sight that cut best, or 'take a fix by the Lizard "
                    "and the Manacles'."
                )
        return
    if verb == "shape a course for":
        if not rest:
            raise OrderError("Shape a course for where? Name a place of the chart.")
        from freesail.world.captains import split_via

        dest, via = split_via(rest, world)
        if not dest:
            raise OrderError("Shape a course for where? Name the place before 'via'.")
        for place in [dest, *via]:
            if _position_in(place) is not None or _off_a_place(world, place) is not None:
                continue
            if chart.find_feature(place) is None and _navigation(ship).place_of(place) is None:
                raise OrderError(_no_place_words(chart, place))
        return


def execute(ship: Any, order: Order, sail: Any = None) -> Result:
    """Carry out a navigation order. The verb is the vocabulary's key. `sail`, to `give chase`: the
    sail in sight herself (a `Sighting`) where another order has found her, in place of words."""
    verb = order.verb
    rest = (order.object or "").strip()
    if verb == "heave the log":
        nav = _navigation(ship)
        line = nav.heave_log(automatic=False) or "The log hove."
        return "evolution.started", line, {"verb": verb, "level": 1, "subjects": ["her"]}
    if verb in ("heave the lead", "heave the deep sea lead"):
        nav = _navigation(ship)
        deep = verb == "heave the deep sea lead"
        line = nav.heave_lead(deep=deep)
        return "evolution.started", line, {"verb": verb, "level": 1, "subjects": ["her"]}
    if verb == "take a bearing of":
        if not rest:
            raise OrderError(
                "Take a bearing of what? Name a mark in sight, or say 'the land' or 'the light'."
            )
        nav = _navigation(ship)
        text, data = nav.take_bearing(mark_in_sight(nav, rest) or rest)
        return "bearing.taken", text, {"verb": verb, "level": 1, "mark": rest} | data
    if verb == "take a fix":
        # cross bearings of two or three charted marks in sight, and the account set at
        # their crossing (package 37d); unnamed, the master takes those that cut best
        nav = _navigation(ship)
        names = _fix_names(nav, rest)
        text, data = nav.take_fix(names or None)
        return "reckoning.fix", text, {"verb": verb, "level": 1, "by": names} | data
    if verb == "work up the reckoning":
        nav = _navigation(ship)
        text, data = nav.work_up()
        return "reckoning.worked", text, {"verb": verb, "level": 1} | data
    if verb == "observe the sun":
        nav = _navigation(ship)
        text, data = nav.observe_sun()
        kind = "reckoning.noon" if "noon" in data else "reckoning.sight"
        return kind, text, {"verb": verb, "level": 1} | data
    if verb == "set the reckoning to":
        nav = _navigation(ship)
        try:
            pos = parse_position(re.sub(r"\b(degrees?|minutes?)\b", " ", rest))
        except ValueError:
            raise OrderError(
                f"'{rest}' is not a position; say 'set the reckoning to 49 52 N 6 10 W'."
            ) from None
        text, data = nav.set_reckoning(pos)
        return "reckoning.set", _whose(ship, text), {"verb": verb, "level": 1} | data
    if verb == "work my reckoning":
        # the master's slate (package 40b): a reading in the reply, never in the log
        station = own_station(ship)
        if rest:
            raise OrderError("'work my reckoning' takes nothing after it.")
        nav = _navigation(ship)
        text, data = nav.slate()
        return SLATE_KIND, text, {"verb": verb, "level": 1, "station": station} | data
    if verb == "my reckoning is":
        # the station's own reckoning beside the master's, moving nothing (package 40b)
        station = own_station(ship)
        pos = _position_or_refuse(rest, verb)
        nav = _navigation(ship)
        actor = str((getattr(ship, "extra", None) or {}).get("order_actor") or "captain")
        text, data = nav.own_reckoning(station, pos, actor)
        return "reckoning.own", text, {"verb": verb, "level": 1, "station": station} | data
    if verb == "allow the tide by the book":
        # the tide handed back to the master (package 37e)
        nav = _navigation(ship)
        text, data = nav.allow_tide_by_book()
        return "reckoning.set_allowance", text, {"verb": verb, "level": 1} | data
    if verb == "allow":
        nav = _navigation(ship)
        low = " ".join(rest.lower().rstrip(".").split())
        if low in _BY_THE_BOOK:
            text, data = nav.allow_tide_by_book()
            return "reckoning.set_allowance", text, {"verb": verb, "level": 1} | data
        if not rest or low in _NO_SET or low.startswith("no set"):
            text, data = nav.allow_set(0.0, None)
            return "reckoning.set_allowance", _whose(ship, text), {"verb": verb, "level": 1} | data
        m = _SET_RE.match(low)
        if m is None:
            raise OrderError(
                "Say how much set and which way: 'allow one knot of set to the east'; or "
                "'allow no set'; or 'allow the tide by the book', to hand the tide back to "
                "the master."
            )
        knots = _knots(m.group("n"))
        toward = _course(m.group("dir"))
        if toward is None:
            raise OrderError(f"'{m.group('dir')}' is not a compass point to allow the set toward.")
        text, data = nav.allow_set(knots, toward)
        return "reckoning.set_allowance", _whose(ship, text), {"verb": verb, "level": 1} | data
    if verb == "put her about":
        return put_about(ship, rest)
    if verb == "shape a course for":
        if not rest:
            raise OrderError("Shape a course for where? Name a place of the chart.")
        nav = _navigation(ship)
        from freesail.world.captains import split_via

        rest, via = split_via(rest, nav.world)
        if via:
            # a course by way of marks (package 45): the first mark shaped for now, the
            # rest kept by the master, who shapes each next course as a mark is reached or
            # passed abeam, said in the log; a helm order of the officer's drops the way
            return _shape_the_way(ship, nav, rest, via)
        nav.drop_way()
        pricked = _position_in(rest)
        off = _off_a_place(nav.world, rest) if pricked is None else None
        if pricked is not None:
            # a point pricked on the chart (package 36: the books' waypoints through the
            # Goulet and out of Falmouth), the course from the account as for a place
            from freesail.world.geo import format_position

            heading, words, shaped = nav.shape_for(pricked, format_position(pricked))
        elif off is not None:
            # a point off a place of the chart (package 37l; game 10, `shape a course for
            # a mile west of ushant`): laid off from the chart's place, and the course
            # shaped for it from the account as for any point on the chart
            target, said = off
            heading, words, shaped = nav.shape_for(target, said)
        else:
            heading, words, shaped = nav.shape_course(rest)
        # the one judgement of the course against her head and the wind (package 37m):
        # steered when it is laid on her tack; put about, worn or gybed for it across the
        # wind, the manoeuvre ending on it; kept full and by when it lies nearer the wind
        # than she will sail (as the pilot's course is said and not steered, package 35),
        # put about or worn for the tack that points nearer it when that is the other
        judged = judge_course(ship, heading, helm_order=False)
        helm_text, helm_data = give_judged_course(ship, judged, heading)
        other = water_on_the_course(ship, judged, heading, _far_m(shaped))
        if judged.branch != "helm" or judged.instead:
            # the judgement as a sentence of its own after the course's, so that the
            # allowance's sentence keeps its full stop (package 37m's held course)
            words = words.rstrip(".") + f". {judged.words}."
        if other is not None:
            words = words.rstrip(".") + f". {other[0]}"
            shaped["water"] = other[1]
        data = {"verb": verb, "level": 1, "place": rest, "heading": heading} | shaped
        data["helm"] = helm_data
        if judged.branch != "helm":
            data["judged"] = judged.branch
        if judged.full_and_by:
            data["course_not_laid"] = True
        return "helm.set", f"{words} {helm_text}".rstrip(), data
    # other sail (spec M5 §25; package 36): the glass aloft, and the chase
    if verb == "make her out":
        world = _world_with_lookout(ship)
        which = _sail_and_rest(order.verb_phrase, rest)
        text, data = world.lookout.make_out(world, which)
        return "lookout.made_out", text, {"verb": verb, "level": 1} | data
    if verb == "keep station":
        # package 72 (spec M7 §21): her station in her set, or on a ship named, by the
        # lookout's bearing and distance of the flag (`orders/station.py`)
        from freesail.orders import station

        return station.execute(ship, order)
    if verb == "give chase":
        world = _world_with_lookout(ship)
        lookout = world.lookout
        sighting = sail  # she herself, where the order that gives chase has found her
        if sighting is None:
            sighting = lookout.sail_said(world, _sail_and_rest(order.verb_phrase, rest), "chase")
        sails = [s for s in lookout.sightings if s.seen_as == "sail"]
        if sighting is None:
            # his chase behind the land is his still (package 154): he is not turned to another
            # sail before he has lost her, and the helm stays as it is
            cap = getattr(world, "captain", None)
            if (
                cap._shut_in(cap._stranger, world.clock.tick)
                if getattr(cap, "commands", False)
                else lookout.chase_shut_in()
            ):
                raise OrderError(
                    "The chase is shut in behind the land and is not given up yet: to chase "
                    "another, name the sail."
                )
            # never a ship of ours, whom the order by her name refuses (the lead's nudge 408)
            sails = [s for s in sails if not lookout.surely_ours(world, lookout._vessel(world, s))]
            if not sails:
                raise OrderError(
                    "There is no stranger in sight to chase: name the sail to chase her."
                )
            # the chase in hand is kept while she is in sight and a stranger (a second sail
            # nearer does not take the helm from her); else the nearest stranger; else the
            # nearest sail. Package 45c: a sail spoken, or whose colours are made out for
            # the ship's own nation's, is no stranger and is not kept as the chase (the
            # naval cruise chased the admiral's cutter for two hours after her letter was
            # aboard, the French brig in sight on her quarter)
            chases = getattr(lookout, "_chases", None) or {}
            ports = getattr(world, "dealings", None)
            own = ports.ship_nation if ports is not None else None
            known = lookout.stranger(world, float(world.ship.heading), own)
            ids = {i["id"] for i in known["items"]}
            # package 71: a sail the captain holds an enemy (the private signal answered
            # wrong, a shot under false colours) is a stranger whatever colours she shows;
            # the lookout counts her none under our own, and the encounter's frigate
            # chased the merchant brig while the privateer under British colours ran
            cap = getattr(world, "captain", None)
            held = {
                str(sid)
                for sid, r in (getattr(cap, "recognised", None) or {}).items()
                if isinstance(r, dict) and (r.get("enemy") or r.get("doubt"))  # 136: in doubt
            } | {str(x) for x in (getattr(cap, "pirates", None) or ())}
            strangers = [s for s in sails if s.feature.modern in ids or s.feature.modern in held]
            pool = strangers or sails
            in_hand = [s for s in pool if s.feature.id in chases]
            sighting = min(in_hand or pool, key=lambda s: s.distance_m)
        from freesail.world.lookout import relative_words

        heading = float(world.ship.heading)
        relative = relative_words(math.radians(sighting.bearing_deg) - heading)
        point = units.point_name(math.radians(sighting.bearing_deg))
        who = lookout.sail_name(sighting.feature.id, sighting.feature.name)
        course, drift_words, wanted = _chase_course(world, sighting)
        judged = judge_course(ship, math.radians(course), helm_order=False)
        helm_text, helm_data = give_judged_course(ship, judged, math.radians(course))
        if judged.branch != "helm" or judged.instead:
            # the course lies across the wind from her head: put about, worn or gybed for
            # it, the manoeuvre ending on it (package 37m)
            drift_words += f"; {judged.words}"
        if wanted != course and judged.crossing != "sweeps" and not judged.refused:
            hold_for_her_sweeps(ship, math.radians(wanted))
        # one of ours, whom he has named for it, is said to be so
        whose = lookout.surely_ours(world, lookout._vessel(world, sighting))
        whose = ", a ship of ours" if whose else ""
        words = f"Gave chase to {who} {relative}, bearing {point}{whose}{drift_words}. {helm_text}"
        words = words.rstrip()
        data = {
            "verb": verb,
            "level": 1,
            "id": sighting.feature.modern,
            "bearing_deg": round(sighting.bearing_deg, 1),
            "course_deg": round(course, 1),
            "relative": relative,
            "helm": helm_data,
        }
        return "helm.set", words, data
    # the longitude's orders (package 33b)
    if verb == "take a sight for the longitude":
        nav = _navigation(ship)
        text, data = nav.take_time_sight()
        return "reckoning.time_sight", text, {"verb": verb, "level": 1} | data
    if verb == "take a lunar":
        nav = _navigation(ship)
        line = nav.take_lunar(rest or None)
        return "evolution.started", line, {"verb": verb, "level": 1, "subjects": ["her"]}
    if verb == "wind the chronometer":
        nav = _navigation(ship)
        text, data = nav.wind_chronometer()
        return "chronometer.wound", text, {"verb": verb, "level": 1} | data
    if verb == "compare the watches":
        nav = _navigation(ship)
        text, data = nav.compare_watches()
        return "chronometer.compared", text, {"verb": verb, "level": 1} | data
    if verb in ("observe an amplitude", "observe an azimuth"):
        nav = _navigation(ship)
        text, data = nav.observe_variation(amplitude=verb == "observe an amplitude")
        return "reckoning.variation", text, {"verb": verb, "level": 1} | data
    raise OrderError(f"'{verb}' is not a navigation order this ship knows.")


# ---------------------------------------------------------------------------
# A mark in sight by any of its words (package 33c; playtest 13's cutter: "take a bearing
# of manacle" refused with Manacle Point in the list)
# ---------------------------------------------------------------------------

# The chart's kinds that are dangers, for the words of one not in sight.
_DANGER_KINDS = frozenset({"ledge", "rock", "drying", "shoal", "bank"})
# The lookout's own words for the nearest land or light (`Lookout.find`), never read as a
# mark's word ('land' is not Land's End).
_LOOKOUT_WORDS = frozenset(
    {"land", "shore", "coast", "headland", "nearest land", "light", "nearest light"}
)


def _name_words(name: str) -> list[str]:
    """A name's words as they are matched: lower case, no article, no punctuation."""
    words = name_words(name)
    return [w for w in words if w not in ("the", "of", "and")]


def mark_in_sight(nav: Any, said: str, refuse: bool = True) -> str | None:
    """The name of the mark in sight the words mean, for `take a bearing of <words>` and
    the reading `the bearing of <words>`: the words as said when the lookout knows them
    whole (`Lookout.find`: a name, 'the land', 'the light') or a transit of the chart
    names them; else the one mark in sight that has every word said among its name's
    words ('manacle' for Manacle Point). When two or more answer, or none does, refused
    in words that name them, or say that the feature the words name is the chart's and
    not in sight (the Manacles, the danger, are not Manacle Point), or the nearest name
    in sight; with `refuse` False, None instead of a refusal."""
    world = nav.world
    lookout = getattr(world, "lookout", None)
    if lookout is None or lookout.find(said) is not None:
        return said
    words = _name_words(said)
    if " ".join(words) in _LOOKOUT_WORDS:
        return said  # the lookout's own words ('the land', 'the light'): its refusal stands
    chart = getattr(world, "chart", None)
    features = list(chart.features.values()) if chart is not None else []
    if any(f.kind == "transit" and _name_words(f.name) == words for f in features):
        return said
    if not words:
        return said
    from freesail.world.lookout import SHORE_ID

    seen = [s for s in lookout.sightings if s.feature.id != SHORE_ID]
    # by the period's name the lookout says (the modern one is taken whole by `find`: the
    # Manacles' modern "Manacle Rocks" would make 'manacle' name two marks)
    matches = [s for s in seen if set(words) <= set(_name_words(s.feature.name))]
    if len({s.feature.id for s in matches}) == 1:
        return matches[0].feature.name
    if not refuse:
        return None
    if not matches and nav.in_sight_named(said) is not None:
        return said  # a sail in sight in the lookout's own words (package 95; nudge 300)
    heading = float(world.ship.heading)
    if matches:
        which = errors.join_names(
            [
                f"{s.feature.name} bearing {units.point_name(math.radians(s.bearing_deg))}"
                for s in matches
            ],
            "and",
        )
        raise OrderError(f"{len(matches)} marks in sight answer to '{said}': {which}; say which.")
    if not seen:
        return said  # the lookout's own refusal: nothing in sight, or the shore alone
    in_sight = lookout.reading(heading)["words"]
    marks = [f for f in features if f.kind != "transit"]
    # by its own name, or by another it goes by: the chart's name is said either way, and no
    # other mark is offered for it (truth 7-1092)
    named = [f for f in marks if _name_words(f.name) == words] or [
        f for f in marks if any(_name_words(other) == words for other in f.also)
    ]
    if named:
        f = named[0]
        verb = "are" if f.name.endswith("s") and not f.name.endswith("ss") else "is"
        what = "a danger of the chart" if f.kind in _DANGER_KINDS else "a mark of the chart"
        head = f"{f.name[:1].upper()}{f.name[1:]} {verb} not in sight ({what})"
        # a mark in sight whose words begin as its own do is another feature: the Manacles
        # are not Manacle Point
        own = _name_words(f.name)
        near = [
            s.feature.name
            for s in seen
            if any(w[:5] == x[:5] for w in _name_words(s.feature.name) for x in own)
        ]
        if near:
            be = "is" if len(near) == 1 else "are"
            head += f"; {errors.join_names(near, 'and')}, in sight, {be} another feature"
        raise OrderError(f"{head}; in sight: {in_sight}.")
    near = errors.nearest(
        " ".join(words), [" ".join(_name_words(s.feature.name)) for s in seen], n=2
    )
    names = [s.feature.name for s in seen if " ".join(_name_words(s.feature.name)) in near]
    if not names:
        return said  # the lookout's own refusal, with what is in sight
    head = said[:1].upper() + said[1:]
    raise OrderError(
        f"{head} is not in sight; did you mean {errors.join_names(names)}? In sight: {in_sight}."
    )
