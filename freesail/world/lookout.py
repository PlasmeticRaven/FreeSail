"""The lookout (spec M5 §12; package 32; package 33b's three faults): the sighting
model's reading in the log's words.

Once a game minute the World asks the lookout to look (`Lookout.look`): the chart says
what is within the horizon from the masthead and the weather's visibility, by each
feature's own rule (`freesail.world.chart.Chart.in_sight`), and the lookout says it as a
lookout did, by compass bearing and an estimated distance ("The Lizard bearing N by E,
distant four leagues"; "A light on the larboard bow, bearing NW by N"). The estimate is
the period's, to the nearest league or mile (`geo.estimate_words`), never the truth to a
cable; the bearing is true, the compass's variation being the reckoning's business
(package 33). A light at night is "a light": the lookout does not know whose it is, though
the reading's data names it for the master and the tests. In 5b the lookout is the
world's own voice at routine severity, notable for a landfall or a danger; in 5c the same
model sights sail, and later a small model may hold the station (decision 24).

The distance by estimation (package 33b; playtest 13: the Start at four miles, four
leagues and three leagues in an hour of calm) is the eye's judgement of a headland's
distance from its height and what shows of it, a fifth out either way as such estimates
are, drawn once per sighting episode from the `lookout` stream. It is judged afresh, with
the same eye's error, whenever the true distance is a tenth more or less than it was at
the last judging (package 37d: `ESTIMATE_REFRESH_FRACTION`), for the land and for a sail
alike, so the figure in the list, the figure hailed and the figure a bearing's words
give are one figure, it follows her in as she closes, and a calm still re-draws nothing,
since nothing has changed and the error is the sighting's. `what is in sight` names the dangers
first, then the lights, the land and the marks, nearest first within each, and the cap
of eight never cuts a danger off; a mark's name is whole mid-sentence ("Black Head", not
"black Head"). The lookout says when the chart ends ("the chart has nothing to the
northward of this"), hails a bearing steady and closing (the seaman's rule for a
collision course, here for a danger or the land: `lookout.closing`, the event `a bearing
steady and closing`), and on a moonlit night sees the land at a league
(`chart.MOONLIT_LAND_NM`; `sights.moonlit`).

The reading `what is in sight` (`freesail.api.readings`) is the last look's sightings,
and `the land` whether any land is among them, so a book may say `when the land is in
sight then ...`.

**The shore itself** (package 37d; the review of gate 5c's playtests, 5.1) is a sighting
at every look within a league, the visibility and the night's mile, whatever headlands
are in sight beside it: the nearest dry ground by the chart's own search
(`chart.Chart.nearest_shore`), hailed once a sighting, and never a mark to take a
bearing of. `the nearest land` (`Lookout.nearest_land`) is that sighting as a reading:
where it lies from her head, its bearing to the point, its distance by estimation and
the coast's name. **Land ahead** (`Lookout._land_ahead`) is the lookout's one urgent
word: along her course made good and a point on either side, the first dry ground at the
tide's present height or danger in sight, within what he can see of the shore; a notable
line when she would be on it in under ten minutes at her present speed over the ground
and an urgent one under four, each once an approach. It is the eye's judgement of a
bearing that does not change and a distance that does, so it reads her true motion, and
only toward what can be seen: in fog it is silent and the lead is the guard.

**Other sail** (spec M5 §25; package 35 began it with the pilot cutter, package 36 the
rest): a vessel of `freesail.world.ships` is sighted at the horizon her rig's height and
the eye give and hailed as "Sail ho!" with a bearing first (notable; the event `a sail
sighted`); then, as she nears, what the tops make out at the period's distances is a
routine line each time it changes (`lookout.made_out`: her rig and her course at
`ships.RIG_MADE_OUT_NM`, her colours or their want at `ships.COLOURS_MADE_OUT_NM`, the
event `a stranger's colours made out`; what she is at `ships.MADE_OUT_NM`), and a sail
gone from the horizon is "out of sight" (`lookout.sail_lost`, the event `a sail lost`).
`make her out` sends a glass aloft (`Lookout.make_out`) and answers with what the
distance allows, half as far again as the eye. `the strangers` (`Lookout.strangers`) is
every sail in sight with her bearing, her distance by estimation and what has been made
out of her, and never her position: the world keeps the truth and the captain keeps his
account, for other ships as for his own.
"""

from __future__ import annotations

import math
import random
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from typing import Any

from freesail import units
from freesail.core.events import Severity
from freesail.world.chart import CHART_EDGE_NM, NIGHT_LAND_NM, Chart, Feature, Sighting
from freesail.world.geo import Position, destination, estimate_words, name_words
from freesail.world.ships import id_hidden, name_hidden
from freesail.world.sight import BEYOND, SHUT_IN, SHUT_IN_S, TOPSAILS, UNSEEN, WHOLE

__all__ = [
    "CLOSING_FRACTION",
    "CLOSING_LAND_NM",
    "CLOSING_MINUTES",
    "CLOSING_STEADY_POINTS",
    "DEFAULT_HEIGHT_OF_EYE_M",
    "DISTANCE_BY_ESTIMATION_FRACTION",
    "ESTIMATE_REFRESH_FRACTION",
    "LAND_AHEAD_CLEAR_LOOKS",
    "LAND_AHEAD_CLEAR_MIN",
    "LAND_AHEAD_NOTABLE_MIN",
    "LAND_AHEAD_POINTS",
    "LAND_AHEAD_URGENT_MIN",
    "LAND_AHEAD_WAY_KN",
    "LOOKOUT_HAIL_MAX",
    "LOOKOUT_REPEAT_MIN",
    "READING_MAX",
    "RIDING_WAY_KN",
    "SHORE_CLOSE_ABOARD_NM",
    "SHORE_CLOSE_NM",
    "SHORE_ID",
    "Episode",
    "Lookout",
    "ahead_words",
    "height_of_eye",
    "lead_words",
    "relative_words",
    "riding",
]

# A lookout with no masthead to climb (the point ship of the early milestones) looks
# from thirty metres, a frigate's topmast head; judgement.
DEFAULT_HEIGHT_OF_EYE_M = 30.0
# The observer's view (package 82, item 1; the design's §3): a world with no ship of the
# player's looks from its view as a boat's crew would, a man standing in a boat; what passes
# within sight of the view is in its log, and the far sail is read by her own height.
OBSERVER_HEIGHT_OF_EYE_M = 2.0
# A boat's lookout (package 82, item 4; the design's §5.3): a man standing in her, his eye
# this much over her gunwale (`deck_height_m`); nobody goes up a boat's mast.
BOAT_EYE_OVER_GUNWALE_M = 1.7
# A lookout whose ship's file names what he stands on (package 135): his eye this much over it,
# as on her deck (`client/shipgl.js`'s quarterdeck).
EYE_OVER_HIS_FEET_M = 1.65

# A feature lost and found again within this many minutes is not hailed again
# (judgement: a headland flickering at the edge of the haze is not a line a minute).
LOOKOUT_REPEAT_MIN = 30
# a sail's going behind the land, or opening of it, is not said again within this (package 154)
LAND_SAID_S = 600

# A look hails at most this many things newly in sight, dangers first, then lights, the
# land and the marks, nearest first; the rest are in the reading and not the log
# (judgement: off Falmouth's mouth fifty features are in sight, and a lookout hails the
# Black Rock, not every church behind the town).
LOOKOUT_HAIL_MAX = 6

# `what is in sight` names at most this many, dangers first and never cut off, then the
# rest nearest first, and counts the remainder.
READING_MAX = 8

# The shore itself is a sighting within this many miles (package 33a; judgement: the
# cliffs seen close aboard in thick weather, the same three miles a danger is made out
# at, `chart.DANGER_SEEN_NM`), and within the visibility and the night's mile (a league
# on a moonlit night). Package 33a hailed it only when no headland of the chart was in
# sight, so off any named coast the nearest land was never spoken of; since package 37d
# it is a sighting at every look. Its sighting carries this id and is no mark. It is said
# "close aboard" within a mile (judgement on the words).
SHORE_CLOSE_NM = 3.0
SHORE_CLOSE_ABOARD_NM = 1.0
SHORE_ID = "the-shore"
# The grain beyond which the chart under her is the corridor's or the world's and not a
# region's (package 38; spec M6 §26, "the lookout's words are honest about it, by the
# level's `use`"): a cell wider than this (a region's are 93 m, the corridor's 930 m) and
# the shore is "the land" at a headland's scale, never "the land about" a named point,
# and the sighting's data says which chart it was read from (`scale`). Judgement.
COARSE_CELL_M = 300.0

# The distance off by estimation (spec §12's words, "twelve miles by estimation"; package
# 33a, moved here by 33b): the eye's judgement of a headland's distance from its height
# and what shows of it, a sixth of the distance one sigma either way, drawn once per
# sighting episode (judgement). Package 33b held it until the ship herself had moved a
# mile, so that a calm should not re-draw it; that rule told the Harpy "Penlee Point ...
# a mile" at under two cables, and kept a cutter at "two miles" for 37 minutes while her
# bearing swung from S to NW by N (the review of gate 5c's playtests, 5.1). Since package
# 37d it is judged afresh, with the same eye's error for the sighting, whenever the true
# distance is this fraction more or less than it was at the last judging (judgement: a
# tenth, the least change an eye that is a sixth out could be said to see), for the land
# and for a sail alike; a calm re-draws nothing, since nothing has changed.
DISTANCE_BY_ESTIMATION_FRACTION = 0.15
ESTIMATE_REFRESH_FRACTION = 0.1

# Land ahead (package 37d; the review of gate 5c's playtests, 5.1 and C.3 of its reader's
# report: nothing the lookout said was urgent, and the Harpy's three "steady and closing"
# hails came 46 to 59 minutes before she struck). In the lookout's minute, with way on
# over the ground (half a knot, `physics.hull.WAY_ON_KN`'s figure) and not riding (an
# anchor down and holding with no way over the ground, or aground: `riding`, package 68;
# an anchor merely down muted the cry while the cutter sailed her bower onto the beach at
# Horta, the cold review's R-01): along her course made good since the last look and a
# point on either side (the seaman's "bearing steady" is within a point,
# `CLOSING_STEADY_POINTS`), the first
# dry ground at the tide's present height or danger in sight, within what he can see of
# the shore. The time to it at her present speed over the ground: under ten minutes a
# notable line, under four an urgent one (the owner's figures from the review's 8.2,
# judgement: ten minutes is time to wear a frigate or let go an anchor, four to put the
# helm down), each once an approach; the approach is over, and both armed again, when
# five looks together (judgement) find nothing ahead within a quarter of an hour.
LAND_AHEAD_NOTABLE_MIN = 10
LAND_AHEAD_URGENT_MIN = 4
LAND_AHEAD_CLEAR_MIN = 15
LAND_AHEAD_CLEAR_LOOKS = 5
LAND_AHEAD_POINTS = 1.0
LAND_AHEAD_WAY_KN = 0.5
# Riding (package 68; the cold review of 2026-10-22, R-01: any anchor down counted as
# riding, so the Sherbourne let go at seven knots off Horta froze the master's account and
# muted the lookout while she sailed a mile onto the Praia): an anchor down and holding
# (none dragging) and brought up by it or her headway over the ground under this, half a
# knot (the lead's reading; a ship riding to her cable in a fresh breeze swings at a fifth
# of a knot and less, measured, and one dragging or sailing her anchor home goes at knots).
RIDING_WAY_KN = 0.5
# The cast along each line steps by the shore's own distance while that is more than this
# margin off (the field is in whole cells and within two per cent), and by this step when
# nearer, reading the depth for dry ground (judgement: a harbour cell and a little).
LAND_AHEAD_MARGIN_M = 100.0
LAND_AHEAD_STEP_M = 20.0
# two looks are a minute apart; a longer gap (a load, the first look) casts nothing
LAND_AHEAD_LOOK_GAP_S = 120

# A bearing steady and closing (package 33b; the seaman's rule that a bearing which does
# not change while the range closes is a collision course): a danger at any distance it
# is seen at, or the land or a light within a league, seen ten minutes with its bearing
# within a point of where it first bore and its distance a fifth less, hailed once a
# sighting episode (judgement in the four numbers; a ship running in has every headland
# ahead steady and closing, and the hail is for what she may strike).
CLOSING_MINUTES = 10
CLOSING_STEADY_POINTS = 1.0
CLOSING_FRACTION = 0.8
CLOSING_LAND_NM = 3.0

MAST_CLASSES = frozenset({"mast", "topmast", "topgallant_mast", "royal_mast"})


def height_of_eye(ship: Any) -> float:
    """The lookout's eye above the water, in metres (`masthead`)."""
    return masthead(ship)[0]


def masthead(ship: Any) -> tuple[float, str]:
    """The lookout's own place: the height of his eye above the water, and the lower mast he is
    on ("" in a boat and without a rig). Where her file names what he stands on (`lookout_m`, one
    mast's), there, while that mast stands; else at the topmast head (`rig_head`). The one place the
    height is worked out: the lookout's sightings, the look-outs of the game's other ships and the
    view from the masthead read it (package 135)."""
    spars = getattr(ship, "spars", None) or {}
    hull = getattr(ship, "hull", None)
    for filed in getattr(getattr(ship, "spec", None), "spars", None) or ():
        spar = spars.get(filed.id) if filed.lookout_m is not None else None
        if spar is None or hull is None:
            continue
        chain = ship.spar_chain(spar)
        if not any(p.wrecked or p.sent_down for p in chain):
            eye = float(hull.spec.deck_height_m) + filed.lookout_m + EYE_OVER_HIS_FEET_M
            return round(eye, 2), next((p.id for p in chain if p.cls == "mast"), "")
    return rig_head(ship)


def rig_head(ship: Any) -> tuple[float, str]:
    """The head of her rig above the water, and its lower mast: the deck's height above the water
    plus the lower mast and the topmast of the tallest chain standing (a topmast sent down or
    carried away brings it to the lower masthead); the default without a rig. How tall she is seen
    from afar (`ships.rig_height_m`), and the lookout's eye where her file names no place."""
    spars = getattr(ship, "spars", None)
    hull = getattr(ship, "hull", None)
    if not spars or hull is None:
        return DEFAULT_HEIGHT_OF_EYE_M, ""
    deck = float(hull.spec.deck_height_m)
    if getattr(getattr(ship, "spec", None), "oars", None) is not None:
        return deck + BOAT_EYE_OVER_GUNWALE_M, ""  # a boat: a man standing in her (package 82)
    best, mast = 0.0, ""
    for spar in spars.values():
        if spar.cls not in ("mast", "topmast") or spar.wrecked or spar.sent_down:
            continue
        chain = ship.spar_chain(spar)
        if any(p.wrecked or p.sent_down for p in chain):
            continue
        height = sum(float(p.height_m) for p in chain if p.cls in MAST_CLASSES)
        if height > best:
            best = height
            mast = next((p.id for p in chain if p.cls == "mast"), "")
    return (deck + best, mast) if best > 0.0 else (DEFAULT_HEIGHT_OF_EYE_M, "")


def _key(name: str) -> str:
    """A name as it is matched: lower case, without its article or its punctuation."""
    words = name_words(name)
    if words and words[0] == "the":
        words = words[1:]
    return " ".join(words)


def relative_words(relative_rad: float) -> str:
    """Where a thing lies from the ship's head, in the lookout's words: right ahead, on
    the starboard bow, abeam to larboard, on the larboard quarter, right astern."""
    points = units.rad_to_points(abs(units.wrap_pi(relative_rad)))
    side = "starboard" if units.wrap_pi(relative_rad) >= 0 else "larboard"
    if points < 1.0:
        return "right ahead"
    if points < 6.0:
        return f"on the {side} bow"
    if points < 10.0:
        return f"abeam to {side}"
    if points < 15.0:
        return f"on the {side} quarter"
    return "right astern"


def ahead_words(relative_rad: float) -> str:
    """Where a thing she is standing into lies from her head, finer than
    `relative_words` forward: right ahead within half a point, fine on the bow within
    two, then as the lookout says anything."""
    points = units.rad_to_points(abs(units.wrap_pi(relative_rad)))
    if points < 0.5:
        return "right ahead"
    if points < 2.0:
        side = "starboard" if units.wrap_pi(relative_rad) >= 0 else "larboard"
        return f"fine on the {side} bow"
    return relative_words(relative_rad)


def lead_words(words: str) -> str:
    """A sentence's words mid-sentence: the first letter lowered when it is an article's
    ('A light ...', 'The land ...'), kept when it is a proper name's ('Black Head ...'):
    the reading's first-letter rule stops at a proper name (package 33b)."""
    first = words.split(" ", 1)[0]
    if first in ("A", "An", "The"):
        return words[:1].lower() + words[1:]
    return words


# What of a hoist is the book's and not the eye's: kept from whoever could not read it
UNREAD = ("meaning", "numbers", "form")


def as_sent(kind: str, data: dict[str, Any]) -> dict[str, Any]:
    """A log line's data as any client is sent it (fault 93; the lead's nudge 189): a lookout's
    line holds what its words say, as the lookout judged it, and no more. A sighting's line, a
    mark's or a sail's, keeps in the game's log the truth's distance to the metre, and a mark's
    its true bearing to a tenth of a degree (`Lookout._line_data`, `Lookout._closing`), which
    with the chart's place of the mark is her place to metres. Sent, the line has neither: the
    lookout's bearing is the point in its words, its relative bearing (`relative`) and the eye's
    distance (`estimate`, `estimate_m`). A sail's true bearing stays, as the readings keep it
    (package 37j): she is no mark. The record keeps the truth for the director and a
    developer's tools, so no log's digest moves. A signal seen and not read is sent without its
    meaning, its numbers and the form of its book (`UNREAD`), which the record has beside what was
    shown (carried fault 588). Any other line is sent as it is."""
    hoist = data.get("hoist")
    if kind == "signal.seen" and isinstance(hoist, dict) and not data.get("read"):
        return {**data, "hoist": {k: v for k, v in hoist.items() if k not in UNREAD}}
    if data.get("unseen"):  # a voice and no more: not whose, by any key (carried fault 681)
        return {k: v for k, v in data.items() if k != "id"}
    if not kind.startswith("lookout.") or "seen_as" not in data:
        return data
    sent = {k: v for k, v in data.items() if k != "distance_m"}
    if data["seen_as"] != "sail":
        sent.pop("bearing_deg", None)
    return sent


# The cask for a mark (practice and resupply) beside a sail in `what is in sight`: off a
# coast the land and the chart's marks filled its eight places and the cask a cable off was
# cut off from the words (the review's finding, off the Lizard in the owner's practice
# scenario). It is never hailed (`Lookout.look`).
_ORDER = {"danger": 0, "sail": 1, "sound": 1, "cask": 1, "light": 2, "land": 3, "mark": 4}

# The ids of the points of interest a world order puts in the world (`mark:`, package 45c;
# `freesail.world.orders._mark`).
INTEREST_PREFIX = "interest-"

# The words the lookout's sail is asked for by (`find`), for a bearing of her (package 35).
_SAIL_WORDS = frozenset(
    {
        "sail",
        "a sail",
        "the sail",
        "the stranger",
        "stranger",
        "cutter",
        "the cutter",
        "pilot cutter",
        "the pilot cutter",
    }
)
# The words that mean the chase in hand, where there is one
_THE_CHASE = frozenset({"chase", "her"})
# The words the cask hove over for a mark is asked for by (`find`; practice and resupply,
# between packages 72 and 73), while one is in sight.
_CASK_WORDS = frozenset({"mark", "cask", "target", "practice mark"})
# A sail by her rig as the tops made it out (package 36): the word in the lookout's name
# for her ("a brig, standing to the eastward").
_RIG_WORDS = {
    "brig": "brig",
    "ship": "ship",
    "frigate": "frigate",
    "schooner": "schooner",
    "merchantman": "merchant",
    # package 71: 'the cutter' was a sail word (35's pilot cutter, the one sail in sight)
    # and named the nearest sail of any rig; with two in sight it is her rig
    "cutter": "cutter",
    "lugger": "lugger",
    "sloop": "sloop",
    "polacre": "polacre",  # package 90: her rig as the tops make her out, 'a polacre'
    "xebec": "xebec",  # package 90: 'a xebec'
}


@dataclass
class Episode:
    """One sighting episode of a feature: the eye's error drawn for it, the estimate as
    last judged, where the feature first bore for the closing rule, and the true distance
    at the last judging (package 37d: judged afresh when it has changed by a tenth; nought
    in an episode from a checkpoint of before, which is judged afresh at its next
    look)."""

    factor: float
    estimate_m: float
    first_bearing_deg: float
    first_distance_m: float
    since_minute: int
    last_minute: int
    closing_said: bool = False
    judged_m: float = 0.0


@dataclass
class Lookout:
    chart: Chart
    sightings: list[Sighting] = field(default_factory=list)
    height_of_eye_m: float = DEFAULT_HEIGHT_OF_EYE_M
    _announced: dict[str, int] = field(default_factory=dict)  # feature id -> the minute hailed
    _had_land: bool = False
    _looked: bool = False
    _episodes: dict[str, Episode] = field(default_factory=dict)
    _stream: random.Random | None = None
    # the other sail's estimates are drawn from a stream of their own (package 35), so
    # that a sail in sight never moves the land's draws and the pinned passages' ticks
    _sail_stream: random.Random | None = None
    _edge_said: bool = False
    _moonlit_said: bool = False
    moonlit: bool = False
    # other sail (package 36): the level made out of each sail so far (0 a sail, 1 her
    # rig, 2 her colours, 3 what she is) and the words of her last bearing, for the line
    # when she is lost
    _sail_said: dict[str, int] = field(default_factory=dict)
    _sails_seen: dict[str, str] = field(default_factory=dict)
    _sail_known: dict[str, str] = field(default_factory=dict)  # the words made out so far
    # package 37d, each with a plain default so that a checkpoint from before loads with
    # it: the shore's estimates from a stream of their own (so that the shore, now always
    # a sighting, moves no headland's draw); how far the last look could see the shore,
    # and what bounded it ("" a league, "night", "weather"); where and when the last look
    # was made, for her course made good; and the land-ahead lines said this approach
    # with the looks together that found nothing ahead
    _shore_stream: random.Random | None = None
    _shore_limit_nm: float = SHORE_CLOSE_NM
    _shore_bound: str = ""
    _looked_from: tuple[int, float, float] | None = None
    _ahead_notable: bool = False
    _ahead_urgent: bool = False
    _ahead_clear: int = 0
    # package 45c (the chase): her own run through the water, east and north in metres,
    # pegged at each look (once a minute) by her heading and her way, as the officer keeps
    # his course and his log; a chase reads his own way across the line of sight from it
    # between two bearings (`orders.navigation._chase_course`). A plain default, so that a
    # checkpoint from before loads with it.
    own_run: tuple[float, float] = (0.0, 0.0)
    _run_tick: int | None = None
    # package 56 (the glass on a near ship, spec M7b §21b): what the glass last showed of
    # each sail within two miles, as (the nearest tier yet, her state, her work, her
    # light), so that the lookout says it when she is made out and when her work changes;
    # a plain default, so that a checkpoint from before loads with it
    _glass_said: dict[str, tuple[Any, ...]] = field(default_factory=dict)
    # the sails shut in behind the land, each with the words she was last said by, and what was
    # last said of each and the land, with its tick (package 154)
    _shut_in: dict[str, str] = field(default_factory=dict)
    _land_said: dict[str, tuple[str, int]] = field(default_factory=dict)
    _last_had: dict[str, Sighting] = field(default_factory=dict)  # each sail, as last seen
    _had_from: dict[str, tuple[float, float]] = field(default_factory=dict)  # and from where
    _kept_as: dict[str, str] = field(default_factory=dict)  # what one shut in is called
    # practice and resupply (between packages 72 and 73): the cask hove over for a mark is
    # judged from a stream of its own, opened at its first sighting, so that no draw of an
    # existing scenario moves; a plain default, so that a checkpoint from before loads
    _practice_stream: random.Random | None = None

    def __setstate__(self, state: dict[str, Any]) -> None:
        """A lookout of a checkpoint from before package 154 has no sail shut in."""
        new: dict[str, Any] = {
            k: {} for k in ("_shut_in", "_land_said", "_last_had", "_had_from", "_kept_as")
        }
        self.__dict__.update(new | state)

    def peg_own_run(self, world: Any) -> tuple[float, float]:
        """Her run through the water to now, pegged by the heading and the way since the
        last peg (package 45c)."""
        tick = int(world.clock.tick)
        last = self._run_tick
        self._run_tick = tick
        dyn = getattr(getattr(world, "ship", None), "dyn", None)
        if last is None or dyn is None or tick <= last:
            return self.own_run
        dt = float(tick - last)
        way = float(dyn.u)
        east, north = self.own_run
        self.own_run = (
            east + way * dt * math.sin(float(dyn.heading)),
            north + way * dt * math.cos(float(dyn.heading)),
        )
        return self.own_run

    def look(self, world: Any) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """Look from the masthead now: the sightings kept for the reading, and the log's
        lines for what is newly in sight, a landfall or a danger notable, for a bearing
        steady and closing, for the chart's edge and for the land lost. Nothing on the
        plane."""
        pos = world.position
        if pos is None:
            return []
        self.peg_own_run(world)
        if self._stream is None:
            rng = getattr(world, "rng", None)
            self._stream = rng.stream("lookout") if rng is not None else random.Random(0)
            self._sail_stream = rng.stream("sail") if rng is not None else random.Random(1)
        if self._shore_stream is None:
            # its own check: a lookout from a checkpoint of before has the other two
            rng = getattr(world, "rng", None)
            self._shore_stream = rng.stream("shore") if rng is not None else random.Random(2)
        conditions = getattr(world, "conditions", None)
        visibility_nm = conditions.visibility_nm if conditions is not None else None
        self.height_of_eye_m = height_of_eye(world.ship)
        if getattr(world, "is_observer", False):
            self.height_of_eye_m = OBSERVER_HEIGHT_OF_EYE_M  # package 82, item 1
        daylight = world.daylight
        lines: list[tuple[Severity, str, str, dict[str, Any]]] = []
        self.moonlit = False
        if daylight != "day":
            from freesail.world.sights import moon_now, moonlit

            self.moonlit = moonlit(moon_now(world))
            if self.moonlit and not self._moonlit_said:
                self._moonlit_said = True
                lines.append(
                    (
                        Severity.ROUTINE,
                        "lookout.moonlight",
                        "A moonlit night; the land may be made out at a league.",
                        {"moonlit": True},
                    )
                )
        else:
            self._moonlit_said = False
        found = self.chart.in_sight(
            pos,
            self.height_of_eye_m,
            visibility_nm,
            daylight,
            world.clock.ship_time,
            self.moonlit,
            tide_m=float(getattr(world, "tide_height_m", 0.0)),  # a rock covered (34)
            extra=getattr(world, "marks_of_interest", ()),  # a world order's (45c)
        )
        # the shore itself, at every look (package 37d: it was looked for only when no
        # headland of the chart was in sight, so off any named coast the nearest land
        # was never spoken of)
        shore = self._shore_close_aboard(pos, visibility_nm, daylight)
        if shore is not None:
            found.append(shore)
            found.sort(key=lambda s: s.distance_m)
        vessels = getattr(world, "vessels", None)
        if vessels is not None and vessels.vessels:
            # the other sail (spec M5 §25; package 35's pilot cutter): at the horizon her
            # rig's height and the eye give, within the weather's visibility
            found.extend(
                vessels.in_sight(
                    pos,
                    self.height_of_eye_m,
                    visibility_nm,
                    daylight,
                    viewer=getattr(world, "vessel", None),  # her own body no sail (step 7)
                )
            )
            found.sort(key=lambda s: s.distance_m)
        # the cask hove over for a mark (practice and resupply, between packages 72 and 73;
        # `combat.marks`): a sighting of its own kind, never hailed; sorted in only when
        # one is in sight, and its stream opened at its first sighting
        casks = _marks().sightings(world, pos, visibility_nm, daylight)
        if casks:
            if self._practice_stream is None:
                rng = getattr(world, "rng", None)
                self._practice_stream = (
                    rng.stream("practice") if rng is not None else random.Random(3)
                )
            found.extend(casks)
            found.sort(key=lambda s: s.distance_m)
        minute = world.clock.tick // 60
        heading = float(world.ship.heading)
        land_now = any(s.seen_as in ("land", "light") for s in found)
        first_land = land_now and not self._had_land
        # what is newly in sight, dangers first, then lights, the land, the marks, nearest
        # first within each; a lookout hails the few that matter (LOOKOUT_HAIL_MAX) and the
        # rest are in the reading, not the log
        fresh = []
        judged: list[Sighting] = []
        for s in found:
            last = self._announced.get(s.feature.id)
            self._announced[s.feature.id] = minute
            new_episode = last is None or minute - last >= LOOKOUT_REPEAT_MIN
            if new_episode:
                fresh.append(s)
            judged.append(self._judge(s, pos, minute, new_episode))
        found = judged
        fresh_ids = {s.feature.id for s in fresh}
        fresh = [s for s in found if s.feature.id in fresh_ids]
        fresh.sort(key=lambda s: (_ORDER.get(s.seen_as, 9), s.distance_m))
        # the mark is never hailed, nor takes a hail's place: the heave said it
        # (`combat.marks`)
        hailed = [s for s in fresh if s.seen_as != "cask"]
        for s in hailed[:LOOKOUT_HAIL_MAX]:
            text = self.words(s, heading)
            # a danger is notable; so is everything seen in the look that makes the
            # landfall, and a sail ("Sail ho!", package 35)
            notable = s.seen_as in ("danger", "sail") or first_land
            data = self._line_data(s, heading) | {
                "height_of_eye_m": round(self.height_of_eye_m, 1),
                "landfall": bool(first_land),
            }
            lines.append(
                (Severity.NOTABLE if notable else Severity.ROUTINE, "lookout.sighting", text, data)
            )
        lines.extend(self._closing(found, heading, minute))
        lines.extend(self._land_ahead(world, pos, found, heading))
        self._tidy_signals(world)
        self._refresh_flags(world)
        lines.extend(self._sails(world, found, fresh_ids, heading))
        if self._had_land and not land_now and self._looked:
            lines.append(
                (Severity.ROUTINE, "lookout.lost", "The land is out of sight.", {"count": 0})
            )
        edges = self.chart.edge_near(pos, CHART_EDGE_NM * units.NAUTICAL_MILE)
        if edges and not self._edge_said:
            self._edge_said = True
            lines.append(
                (
                    Severity.ROUTINE,
                    "lookout.chart_edge",
                    f"The chart has nothing to the {_ward(edges)} of this; the coast beyond is "
                    f"uncharted.",
                    {"edges": edges},
                )
            )
        elif not edges:
            self._edge_said = False
        self.sightings = found
        self._keep_lines(world)
        self._had_land = land_now
        self._looked = True
        return lines

    def _judge(self, s: Sighting, pos: Position, minute: int, new_episode: bool) -> Sighting:
        """The distance by estimation for a sighting: the eye's error drawn once an
        episode, and the distance judged afresh with it whenever the true distance is a
        tenth more or less than it was at the last judging (package 37d), for the land,
        the shore and a sail alike. A calm re-draws nothing: nothing has changed, and
        the error is the sighting's."""
        ep = self._episodes.get(s.feature.id)
        if ep is None or new_episode:
            assert self._stream is not None
            stream = self._stream
            if s.seen_as == "sail" and self._sail_stream:
                stream = self._sail_stream
            elif s.feature.id == SHORE_ID and self._shore_stream:
                stream = self._shore_stream
            elif s.seen_as == "cask" and self._practice_stream:
                stream = self._practice_stream
            factor = max(0.3, 1.0 + stream.gauss(0.0, DISTANCE_BY_ESTIMATION_FRACTION))
            ep = Episode(
                factor,
                s.distance_m * factor,
                s.bearing_deg,
                s.distance_m,
                minute,
                minute,
                judged_m=s.distance_m,
            )
            self._episodes[s.feature.id] = ep
        else:
            was = ep.judged_m
            if was <= 0.0 or abs(s.distance_m - was) >= ESTIMATE_REFRESH_FRACTION * was:
                ep.estimate_m = s.distance_m * ep.factor
                ep.judged_m = s.distance_m
            ep.last_minute = minute
        return replace(s, estimate_m=ep.estimate_m)

    def _closing(
        self, found: list[Sighting], heading: float, minute: int
    ) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """A danger or the land whose bearing has held within a point for ten minutes
        while the distance closed by a fifth: hailed once an episode."""
        out = []
        for s in found:
            if s.seen_as not in ("danger", "land", "light") or s.feature.id == SHORE_ID:
                continue
            if s.seen_as != "danger" and s.distance_m > CLOSING_LAND_NM * units.NAUTICAL_MILE:
                continue
            ep = self._episodes.get(s.feature.id)
            if ep is None or ep.closing_said or minute - ep.since_minute < CLOSING_MINUTES:
                continue
            swung = abs(units.wrap_pi(math.radians(s.bearing_deg - ep.first_bearing_deg)))
            if swung > units.points_to_rad(CLOSING_STEADY_POINTS):
                continue
            if s.distance_m > CLOSING_FRACTION * ep.first_distance_m:
                continue
            ep.closing_said = True
            point = units.point_name(math.radians(s.bearing_deg))
            name = "A light" if s.seen_as == "light" else _head(s.feature.name)
            text = (
                f"{name} bearing {point}, steady and closing: distant {estimate_words(s.judged_m)}."
            )
            data = s.to_dict() | {
                "relative": relative_words(math.radians(s.bearing_deg) - heading),
                "estimate": estimate_words(s.judged_m),
                "closing": True,
            }
            out.append((Severity.NOTABLE, "lookout.closing", text, data))
        return out

    # -- other sail (spec M5 §25; package 36) -------------------------------------------

    @staticmethod
    def _line_data(s: Sighting, heading_rad: float) -> dict[str, Any]:
        """A sighting's data for the log's line: as the reading's, with a mark's true
        distance and bearing kept for the record (the log is the author's and the
        tests'; a sail's distance is not in it, as before). No client is sent them:
        `as_sent` takes them out at the door (fault 93)."""
        d = s.to_dict()
        if s.seen_as == "sail":
            d.pop("distance_m", None)
        if s.feature.id == SHORE_ID and s.feature.says:
            # the shore read from the corridor or the world (package 38): the line says
            # which chart it was read from, at a headland's scale
            d["scale"] = s.feature.says
        if s.feature.id.startswith(INTEREST_PREFIX):
            d["description"] = s.feature.says  # a point of interest's (package 45c)
        return d | {
            "relative": relative_words(math.radians(s.bearing_deg) - heading_rad),
            "estimate": estimate_words(s.judged_m),
        }

    @staticmethod
    def _data(s: Sighting, heading_rad: float) -> dict[str, Any]:
        """A sighting's data for a line or a reading: without the truth's distance (the
        captain has his estimate, never the truth's metres), and a mark's bearing to the
        point the lookout said it by (package 37j: the snapshot to the browser carried
        the true distance and bearing of every landmark in sight, which with the chart's
        own places is the true position; a sail's bearing stays as it was, she being no
        mark)."""
        d = s.to_dict()
        d.pop("distance_m", None)
        if s.seen_as != "sail":
            d["bearing_deg"] = (
                units.nearest_point_index(math.radians(s.bearing_deg)) * 11.25 % 360.0
            )
        return d | {
            "relative": relative_words(math.radians(s.bearing_deg) - heading_rad),
            "estimate": estimate_words(s.judged_m),
        }

    def _vessel(self, world: Any, s: Sighting) -> Any:
        vessels = getattr(world, "vessels", None)
        return vessels.get(s.feature.modern) if vessels is not None else None

    def _sails(
        self, world: Any, found: list[Sighting], fresh_ids: set[str], heading: float
    ) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """What the tops make out of each sail as she nears, a routine line as it
        changes; and a sail lost from the horizon."""
        out: list[tuple[Severity, str, str, dict[str, Any]]] = []
        seen: dict[str, str] = {}
        for s in found:
            if s.seen_as == "sound":
                # a sail heard and not seen (package 71): her fog signals read by ear
                v = self._vessel(world, s)
                if v is not None:
                    out.extend(self._signals_of(world, v, s, 0))
                continue
            if s.seen_as == "light":
                # a ship by night beyond her hull's loom, seen by her light alone: her
                # signal's lights and guns are seen and heard as her lantern is
                v = self._vessel(world, s)
                if v is not None:
                    out.extend(self._signals_of(world, v, s, 0))
                continue
            if s.seen_as != "sail":
                continue
            v = self._vessel(world, s)
            if v is None:
                continue
            fid = s.feature.id
            if fid in fresh_ids and fid in self._shut_in:
                # shut in too long to be known again: hailed as a stranger
                self._forget(fid, int(world.clock.tick))
            relative = relative_words(math.radians(s.bearing_deg) - heading)
            level, words = v.made_out(s.distance_m)
            said = self._sail_said.get(fid)
            if said is None:
                # hailed this look: the hail says what the distance allows
                self._sail_said[fid] = level
                self._sail_known[fid] = v.words_at(level)
            elif level > said:
                self._sail_said[fid] = level
                self._sail_known[fid] = v.words_at(level)
                out.append(
                    self._made_out_line(v, s, level, words, relative, glass=False, world=world)
                )
            # as what she was made out to be, whatever the distance shows of her now
            seen[fid] = f"{_head(self._sail_word(v, self._sail_said[fid]))} {relative}"
            self._last_had[fid] = s
            self._had_from[fid] = (world.position.lat_deg, world.position.lon_deg)
            over_land = self.has_of(world, v) == TOPSAILS
            out.extend(self._by_the_land(world, v, s, level, relative, over_land))
            if not over_land:  # her deck behind the land: nothing of what is done on it
                glass = self._glass_line(world, v, s, level, relative)
                if glass is not None:
                    out.append(glass)
            out.extend(self._colours_changed(v, fid, level))
            out.extend(self._signals_of(world, v, s, level))
            if not over_land:
                out.extend(self._making_ready(world, v, s, level, relative))
            else:
                self.__dict__.get("_ready_said", {}).pop(fid, None)  # nor her guns run out
        out.extend(self._behind_the_land(world, seen, found))
        for fid, where in list(self._sails_seen.items()):
            if fid not in seen and fid not in self._shut_in:
                self._forget(fid, int(world.clock.tick))
                out.append(
                    (
                        Severity.ROUTINE,
                        "lookout.sail_lost",
                        f"{where} is out of sight.",
                        {"id": fid.removeprefix("sail:"), "words": where},
                    )
                )
        # each sail's sightings (carried fault 127; the lead's nudge 253): the tick she was
        # raised, each time she comes into sight after she was lost, for the door's keys
        # (`api.sail_keys`); the lookout keeps no reckoning of a sail raised again being the
        # same (her level and her name are lost with her), so each raising is a sighting
        raised = self.__dict__.setdefault("_sail_raised", {})
        for fid in seen:
            if fid not in self._sails_seen and self._shut_in.pop(fid, None) is None:
                raised.setdefault(fid, []).append(int(world.clock.tick))
        self._sails_seen = seen
        self._identify(world, seen)
        return out

    # -- a sail and the land (package 154) -----------------------------------------------

    def sees_her(self, world: Any, v: Any) -> bool:
        """Whether he has the ship herself in sight, hull or topsails, and not her light alone: what
        is told of a ship by the eye, her colours and what is done aboard her, no light shows."""
        return self.has_of(world, v, by_light=False) not in UNSEEN

    def has_of(self, world: Any, v: Any, by_light: bool = True) -> str:
        """What he has of a sail now by the one rule (`sight.sees`): whole, her topsails over the
        land, shut in behind it, or nothing; by night of her light too (`by_light`)."""
        vessels = getattr(world, "vessels", None)
        vessels = getattr(vessels, "sea", vessels)  # a crewed hull's view of the one sea
        pos = getattr(world, "position", None)
        if v is None or getattr(v, "done", False) or not hasattr(vessels, "look_for"):
            return BEYOND
        return vessels.look_for(world, pos, self.height_of_eye_m, v, by_light=by_light)

    def shut_in(self, vessel_id: str) -> bool:
        """Whether a sail this lookout had in sight is shut in behind the land, and looked for to
        open (`sight.SHUT_IN_S`)."""
        return f"sail:{vessel_id}" in self._shut_in

    def chase_shut_in(self) -> Sighting | None:
        """The chase in hand, the sail last chased by this deck's order, as she was last seen, while
        the land shuts her in: she is the chase still, and no other sail is taken for her."""
        chased = getattr(self, "_chases", None) or {}
        fid = max(chased, key=lambda x: chased[x][0]) if chased else ""
        return self._last_had.get(fid) if fid in self._shut_in else None

    def _the_chase_behind(self, world: Any, which: str | None) -> str:
        """The answer, where an order's words may mean the chase in hand and she is shut in behind
        the land, or ''. By the whole line of a sail in sight, which was not the chase's, she is
        meant; and a captain by the rules goes by his own judgement of his chase."""
        chase = self.chase_shut_in()
        if chase is None or getattr(getattr(world, "captain", None), "commands", False):
            return ""
        said, heading = read_sail_words(which or "her"), _heading_deg(world, self)
        if which and _key(which) not in _THE_CHASE:
            named = said is not None and said.name and self.known_as(chase, said.name, world)
            if said is None or not (named or self.narrowed([chase], said, world)):
                return ""
            if _whole_line(said) and not _answers_line(said, _line_of(chase, heading)):
                return ""
        return self.shut_in_words(world, "the chase")

    def shut_in_named(self, world: Any, words: str | None = None) -> list[Sighting]:
        """The sails shut in behind the land, as last seen, the last lost first; of the one the
        words name, where they are given: by the name the deck has of her and never one that nobody
        aboard has heard, which would tell whose it is, or as the lookout made her out."""
        had = [self._last_had[fid] for fid in reversed(self._shut_in) if fid in self._last_had]
        if not words:
            return had
        if _key(words) in _THE_CHASE and (chase := self.chase_shut_in()) is not None:
            return [chase]
        said = read_sail_words(words) if SAIL_BY_NAME else None
        if said is None:
            return []
        named = [s for s in had if said.name and self.known_as(s, said.name, world)]
        return named or self.narrowed(had, said, world)

    def shut_in_words(self, world: Any, words: str | None = None) -> str:
        """What is answered of a sail shut in behind the land, whatever is asked of her: "the brig
        is shut in behind the land, last seen bearing NNE"; '' where there is none such."""
        out = []
        for s in self.shut_in_named(world, words):
            # by what she was as the land hid her, though she be gone from the sea since: nobody
            # here can know it
            v, kept = self._vessel(world, s), self._kept_as.get(s.feature.id, "")
            who = self.kept_word(s.feature.id, v) if v is not None else kept
            if not who:
                continue
            point = units.point_name(math.radians(s.bearing_deg))
            out.append(f"{who} is shut in behind the land, last seen bearing {point}")
        return "; ".join(out)

    def kept_word(self, fid: str, v: Any) -> str:
        """How a sail the lookout keeps is called: by her name where the deck has it, else as what
        she was made out to be."""
        name = self.ident_name(fid)
        return f"the {name}" if name else self._sail_word(v, self._sail_said.get(fid, 0))

    def last_place_of(self, vessel_id: str) -> tuple[Position, float] | None:
        """Where a ship shut in behind the land was last seen, by this lookout's bearing and his
        judgement of the distance, and the bearing; None for any other."""
        fid = f"sail:{vessel_id}"
        s, at = self._last_had.get(fid), self._had_from.get(fid)
        if fid not in self._shut_in or s is None or at is None:
            return None
        return destination(Position(*at), s.bearing_deg, s.judged_m), s.bearing_deg

    def _forget(self, fid: str, tick: int) -> None:
        """A sail lost at `tick`, and what the deck had of her with her."""
        self._sail_said.pop(fid, None)
        self._sail_known.pop(fid, None)
        # her name is lost with her (package 95): a sail lost in the night is a
        # stranger at dawn, until she is closed and made out again
        getattr(self, "_sail_ident", {}).pop(fid, None)
        getattr(self, "_colours_said", {}).pop(fid, None)
        getattr(self, "_colours_nation", {}).pop(fid, None)
        getattr(self, "_glass_said", {}).pop(fid, None)
        getattr(self, "_ready_said", {}).pop(fid, None)
        self._shut_in.pop(fid, None)
        self._land_said.pop(fid, None)
        self._last_had.pop(fid, None)
        self._had_from.pop(fid, None)
        self._kept_as.pop(fid, None)
        # what is seen of her after this is not known for the sail that was lost (`sighting`)
        self.__dict__.setdefault("_sail_lost", {}).setdefault(fid, []).append(tick)

    def _land_word(self, fid: str, state: str, tick: int) -> bool:
        """Whether the land's coming between, or her opening of it, is said now: a change from
        what was last said of her, and not within `LAND_SAID_S` of it, so that a sail at a head's
        edge is not called by the minute; what is put off is said when the time is out, if it is
        so still."""
        said = self._land_said.get(fid)
        if said is None:
            if state == WHOLE:
                return False
        elif said[0] == state:
            return False
        elif tick - said[1] < LAND_SAID_S:
            return False
        self._land_said[fid] = (state, tick)
        return True

    def _by_the_land(
        self, world: Any, v: Any, s: Sighting, level: int, relative: str, over_land: bool
    ) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """A sail in sight, her topsails alone showing over the land, or opening clear of it."""
        fid, tick = s.feature.id, int(world.clock.tick)
        state = TOPSAILS if over_land else WHOLE
        if over_land and fid not in self._sails_seen and fid not in self._shut_in:
            self._land_said[fid] = (state, tick)  # raised so: the hail is the word
            return []
        if not self._land_word(fid, state, tick):
            return []
        # as what she was made out to be, whatever the distance shows of her now
        who = _head(self._sail_word(v, max(level, self._sail_said.get(fid, 0))))
        data = self._line_data(s, float(world.ship.heading))
        if over_land:
            # from aloft, where he is: the deck, and the glass there, may have nothing of her
            from freesail.world.boats import is_boat

            aloft = "" if is_boat(world) else ", from the masthead"
            text = f"{who} {relative} shows her topsails over the land{aloft}."
            data |= {"id": v.id, "level": level, "over_land": True}
            return [(Severity.ROUTINE, "lookout.made_out", text, data)]
        text = f"{who} opens clear of the land {relative}."
        data |= {"height_of_eye_m": round(self.height_of_eye_m, 1), "landfall": False}
        return [(Severity.NOTABLE, "lookout.sighting", text, data | {"opens": True})]

    def _behind_the_land(
        self, world: Any, seen: dict[str, str], found: list[Sighting]
    ) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """The sails shut in behind the land: one in sight at the last look and hidden by it at
        this is not lost, and what the deck has of her is kept for `SHUT_IN_S` from the last sight
        of her. What becomes of her behind it the lookout does not know; and a light that opens by
        night, her hull too far to be seen, he does not know for hers (carried fault 588)."""
        out: list[tuple[Severity, str, str, dict[str, Any]]] = []
        tick = int(world.clock.tick)
        lights = {s.feature.id for s in found if s.seen_as == "light"}
        for fid, where in self._sails_seen.items():
            if fid not in seen and fid not in self._shut_in:
                v = world.vessels.get(fid.removeprefix("sail:"))
                if self.has_of(world, v) == SHUT_IN:
                    self._shut_in[fid] = where
                    self._kept_as[fid] = self.kept_word(fid, v)
                    getattr(self, "_ready_said", {}).pop(fid, None)  # her guns are not seen
        for fid, where in list(self._shut_in.items()):
            if fid in seen:
                continue
            if tick - 60 * self._announced.get(fid, 0) >= SHUT_IN_S:
                vid = fid.removeprefix("sail:")
                if self.surely_ours(world, world.vessels.get(vid)):
                    # a consort is not let go without a word, as a stranger is
                    data = {"id": vid, "words": where}
                    text = f"{where} is out of sight."
                    out.append((Severity.ROUTINE, "lookout.sail_lost", text, data))
                self._forget(fid, tick)
            elif fid.replace("sail:", "light:", 1) in lights:
                self._forget(fid, tick)  # her light opens beyond her hull's loom: a light, no more
            elif self._land_word(fid, SHUT_IN, tick):
                data = {"id": fid.removeprefix("sail:"), "words": where, "shut_in": True}
                text = f"{where} is shut in behind the land."
                out.append((Severity.ROUTINE, "lookout.sail_lost", text, data))
        return out

    # -- her name, once the deck has it (package 95) -------------------------------------

    def made_out(self, vessel_id: str) -> int | None:
        """How far another sail is made out now by this lookout's last look (0 a sail, 1 her
        rig and course, 2 her colours, 3 what she is), or None when she is not in sight
        (package 118: a far ship's doing is a line of this ship's log only when the deck
        could see it; the same reckoning `Vessels.spoke` reads)."""
        fid = f"sail:{vessel_id}"
        if fid not in (self._sails_seen or {}):
            return None
        return int((self._sail_said or {}).get(fid, 0))

    def sighting(self, vessel_id: str, tick: int) -> int | None:
        """The tick this lookout raised a sail in the sighting that holds `tick` (the last
        raising at or before it), or None where she was never raised by then: what the door's
        key of her is made from (`api.sail_keys`). After she was lost it is the tick of that:
        what is seen of her then, a light by night, is not known for that sail (carried fault
        588)."""
        fid = f"sail:{vessel_id}"
        ticks = (self.__dict__.get("_sail_raised") or {}).get(fid) or ()
        lost = (self.__dict__.get("_sail_lost") or {}).get(fid) or ()
        held = [t for t in ticks if t <= tick] + [t for t in lost if t < tick]
        return max(held) if held else None

    def _identify(self, world: Any, seen: dict[str, str]) -> None:
        """The deck learns a sail's name, and the lookout keeps it while she is in sight:
        by a hail (her answer to ours, or her own hail of us, in her words: her own name,
        or the name a liar gives); by the private signal answered right (a friend, known by
        her pendant and the list); by her colours made out on a consort (of our squadron, or
        under our orders), known by her pendant. Her colours alone on a stranger give her
        nation, never her name."""
        if not SAIL_BY_NAME or not seen:
            return
        tick = int(world.clock.tick)
        log = getattr(world, "log", None)
        heard: dict[str, list[str]] = {}
        if log is not None:
            # the hails since the last look (a look a minute), newest first
            for i in range(len(log) - 1, -1, -1):
                e = log[i]
                if e.tick < tick - LOOK_WINDOW_S:
                    break
                data = e.data or {}
                if e.kind == "hail.answered" and not data.get("own"):
                    heard.setdefault(f"sail:{data.get('id')}", []).append(str(data.get("answer")))
                elif e.kind == "hail.heard":
                    heard.setdefault(f"sail:{data.get('id')}", []).append(str(data.get("words")))
        captain = getattr(world, "captain", None)
        recognised = getattr(captain, "recognised", None) or {}
        locker = (getattr(world.ship, "extra", None) or {}).get("signals")
        challenges = getattr(locker, "challenges", None) or {}
        own = _own_vessel_id(world)
        for fid in seen:
            if fid in getattr(self, "_sail_ident", {}):
                continue
            sea = getattr(world, "vessels", None)
            v = sea.get(fid.removeprefix("sail:")) if sea is not None else None
            if v is None:
                continue
            name, how = "", ""
            for words in heard.get(fid, ()):
                name = _name_in(words, v)
                if name:
                    how = "by hail"
                    break
            if not name:
                rec = recognised.get(v.id) or {}
                verdict = (challenges.get(v.id) or {}).get("verdict")
                if rec.get("how") == "the private signal" or verdict == "right":
                    name, how = str(v.name), "by the private signal"
            if not name and self._sail_said.get(fid, 0) >= 2 and _consort(world, v, own):
                name, how = str(v.name), "by her pendant"
            if name:
                if not hasattr(self, "_sail_ident"):
                    self._sail_ident = {}
                self._sail_ident[fid] = {"name": name, "how": how, "tick": tick}

    def ident_name(self, fid: str) -> str:
        """The name the deck knows a sail in sight by, '' while she is a stranger."""
        return str((getattr(self, "_sail_ident", {}).get(fid) or {}).get("name") or "")

    def _tidy_signals(self, world: Any) -> None:
        """The ship's own hoists that have flown their time come down of themselves
        (package 71), once a minute with the look; nothing on a ship with no locker."""
        extra = getattr(world.ship, "extra", None)
        locker = extra.get("signals") if extra is not None else None
        if locker is None or not locker.flying:
            return
        from freesail.world import signals as S

        locker.tidy(int(world.clock.tick), S.books_for(world).flies_s)

    @staticmethod
    def _refresh_flags(world: Any) -> None:
        """What flies where on the ship (package 76, item 8): the locker's list set from the
        nation's colours.yaml once a minute with the look (`flags.refresh_world`)."""
        from freesail.world.flags import dressing_tick, refresh_world

        refresh_world(world)
        dressing_tick(world)  # package 102: the dressing down at sunset or with the colours

    def _colours_changed(
        self, v: Any, fid: str, level: int
    ) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """Her colours shifted while they are to be made out (package 71, spec M7 §1):
        hoisted, hauled down, or changed for another nation's; one line a change.

        Where the hour moved them (package 135, step 3; the lead's ruling of nudge 297, on the
        owner's note: hauled down at sunset "might read as their colours being struck by a
        model reading the log") the line says the hour and is the hour's own kind and routine
        (`colours.hour`, as her own is): it wakes no station, and no stand-by for a ship's
        hauling down her colours, which is the period's word for a surrender, ends by the sun.
        Moved for any other cause it is notable, as it was. The hour hoists again what it hauled
        down: colours of another nation than she was last seen to show, hoisted by the hour
        because they were changed in the night or while she was too far off to be read, are news
        (a ruse, or a ship not what she was taken for), and notable (step 9's reader). So are
        colours hoisted by the hour of a ship never yet seen to show any: they are the first word
        anybody aboard has of her nation (nudge 334, must 2)."""
        said = getattr(self, "_colours_said", None)
        if said is None:
            said = self._colours_said = {}
        if level < 2:
            return []
        shown = v.nation_shown
        locker = getattr(v, "signals", None)
        state = locker.colours.state if locker is not None else "shown"
        now = (shown, state)
        before = said.get(fid)
        said[fid] = now
        nations = getattr(self, "_colours_nation", None)
        if nations is None:
            nations = self._colours_nation = {}
        # the nation she was last seen to show, kept while her colours are down
        last = nations.get(fid) or (before[0] if before is not None else None)
        if shown is not None:
            nations[fid] = shown
        if before is None or before == now:
            return []
        who = _head(self._sail_word(v, level))
        if state == "struck":
            return []  # the strike is the action's own line (`action.enemy_struck`)
        by_hour = getattr(locker.colours, "hour_words", "") if locker is not None else ""
        down, up = f"{who} hauls down her colours", f"{who} hoists her colours"
        if by_hour:
            from freesail.world.signals import said_by_the_hour

            down, up = said_by_the_hour(down, by_hour), said_by_the_hour(up, by_hour)
        if shown is None:
            text = f"{down}."
        elif before[0] is None:
            text = f"{up}: {v.colours_words()}."
        else:
            text = f"{who} shifts her colours: {v.colours_words()}."
        if state == "distress":
            text = f"{who} hoists the ensign union down: the signal of distress."
        data = {"id": v.id, "state": state, "nation": shown, "own": False}
        if by_hour and (shown is None or last == shown):
            return [(Severity.ROUTINE, "colours.hour", text, data)]
        return [(Severity.NOTABLE, "colours.changed", text, data)]

    def _making_ready(
        self, world: Any, v: Any, s: Sighting, level: int, relative: str
    ) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """What this ship's people see and hear of a sail making ready to fight (package 136,
        the lead's item 3 of 11 December, 14:28: a ship held an enemy by her silence at the hail
        learned it from the first broadside): her drum beating to quarters, heard within a mile
        (`READY_DRUM_NM`); her guns run out on the side she shows us, seen at a look by day
        (`glass_tier`, two miles and the visibility); and her standing towards us, her head
        within two points of us and the distance closing within two miles (`READY_BEARING_NM`):
        "bears down on us" from to windward; not of a ship of our own company
        (`signalling.one_company`: a consort or a convoy's ship closing us is her station, no
        news). Each said once as it comes, again only after it has ceased a while (her guns in
        for `READY_GUNS_IN_MIN` looks together: run in to load and out again in action is not a
        new running out); nothing of what she means by it."""
        said = getattr(self, "_ready_said", None)
        if said is None:
            said = self._ready_said = {}
        fid = s.feature.id
        was = said.setdefault(fid, {"quarters": None, "guns": None, "towards": 0, "away": 0})
        state = _readiness_state(v, (float(s.bearing_deg) + 180.0) % 360.0)
        who = _head(self._sail_word(v, max(level, 1)))
        lines: list[tuple[Severity, str, str, dict[str, Any]]] = []
        nm = float(s.distance_m) / units.NAUTICAL_MILE
        quarters = state.get("quarters")
        if quarters is not None:
            if quarters and was["quarters"] is False and nm <= READY_DRUM_NM:
                lines.append(
                    (
                        Severity.NOTABLE,
                        "lookout.drum",
                        f"{who} {relative} beats to quarters: her drum is heard.",
                        {"id": v.id, "relative": relative},
                    )
                )
            was["quarters"] = bool(quarters)
        guns = state.get("guns")
        tier, _light = glass_tier(world, float(s.distance_m))
        if guns is not None and tier >= 1:
            if guns:
                was["guns_in"] = 0
                if was["guns"] is not True:
                    # the act seen ("runs out"), or her guns found out when she is first made
                    # out within the look's reach ("has her guns run out")
                    verb = "runs out her guns" if was["guns"] is False else "has her guns run out"
                    lines.append(
                        (
                            Severity.URGENT,
                            "lookout.guns_out",
                            f"{who} {relative} {verb}.",
                            {"id": v.id, "relative": relative},
                        )
                    )
                    was["guns"] = True
            elif was["guns"] is True:
                # in to load, or housed: news again only once they have been in a while
                was["guns_in"] = int(was.get("guns_in", 0)) + 1
                if was["guns_in"] >= READY_GUNS_IN_MIN:
                    was["guns"] = False
            else:
                was["guns"] = False
        towards = (
            bool(state.get("towards")) and nm <= READY_BEARING_NM and not _of_our_company(world, v)
        )
        closing = float(s.distance_m) < float(was.get("distance_m", math.inf))
        was["distance_m"] = float(s.distance_m)
        if towards and closing and tier != 0:
            was["away"] = 0
            if not was["towards"]:
                was["towards"] = 1
                wind = getattr(world, "wind", None)
                wind_from = (
                    math.degrees(float(getattr(wind, "direction_from", 0.0) or 0.0)) % 360.0
                    if wind is not None
                    else None
                )
                windward = (
                    wind_from is not None
                    and abs((float(s.bearing_deg) - wind_from + 180.0) % 360.0 - 180.0) <= 90.0
                )
                verb = "bears down on us" if windward else "stands towards us"
                lines.append(
                    (
                        Severity.NOTABLE,
                        "lookout.towards",
                        f"{who} {relative} {verb}.",
                        {"id": v.id, "relative": relative, "windward": windward},
                    )
                )
        elif was["towards"]:
            was["away"] = int(was.get("away", 0)) + 1
            if was["away"] >= READY_BEARING_AWAY_MIN:
                was["towards"], was["away"] = 0, 0
        return lines

    def between_looks(self, world: Any) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """The guns of a sail in sight run out, seen in the second it is done (package 136, the
        lead's item 3): a ship runs out her guns a matter of seconds before her first shot, and
        the minute's look (`_making_ready`) would see it after the broadside. Only the sails the
        look last saw with their guns in, within its reach; nothing else is looked at between
        looks."""
        said = getattr(self, "_ready_said", None)
        pos = getattr(world, "position", None)
        vessels = getattr(world, "vessels", None)
        if not said or pos is None or vessels is None:
            return []
        out: list[tuple[Severity, str, str, dict[str, Any]]] = []
        for fid, was in said.items():
            if was.get("guns") is not False:
                continue
            v = vessels.get(fid.removeprefix("sail:"))
            crew = getattr(v, "crew", None)
            if crew is None or getattr(crew, "shape", "") != "full":
                continue
            from freesail.world.geo import bearing_and_distance

            brg, dist = bearing_and_distance(pos, v.position)
            if not _readiness_state(v, (brg + 180.0) % 360.0).get("guns"):
                continue
            if glass_tier(world, dist)[0] < 1:
                continue
            was["guns"], was["guns_in"] = True, 0
            relative = relative_words(math.radians(brg) - float(world.ship.heading))
            level = int(self._sail_said.get(fid, 1) or 1)
            who = _head(self._sail_word(v, max(level, 1)))
            out.append(
                (
                    Severity.URGENT,
                    "lookout.guns_out",
                    f"{who} {relative} runs out her guns.",
                    {"id": v.id, "relative": relative},
                )
            )
        return out

    def _signals_of(
        self, world: Any, v: Any, s: Sighting, level: int
    ) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """The signals she flies, as this ship's people see them this minute (package 71,
        spec M7 §3): 'she makes a signal' at the flags' range, the meaning a minute later
        when the book is ours, the private signal and the answering pendant by their form;
        a light's or a gun's by night and in fog. Nothing on a sail whose rig is not yet
        made out by day (the flags are smaller than she is)."""
        from freesail.world import signals as S

        locker = getattr(v, "signals", None)
        if locker is None or not locker.flying:
            return []
        tick = int(world.clock.tick)
        hoists = S.flying_to_read(v, locker, tick)
        if not hoists:
            return []
        reader = S.player_locker(world)
        books = S.books_for(world)
        light = S.light_now(world)
        if light == "day" and level < 1 and s.seen_as != "sound":
            return []
        glass = S.has_glass(world)
        own = S.own_id(world)
        who = self._sail_word(v, level).removeprefix("the ")
        who = f"the {who}" if who != "sail" else "the sail"
        if s.seen_as == "light":
            who = "the light"  # no sail is in sight, and the strangers' list says none
        seen = S.read_flying(
            reader,
            books,
            v.id,
            who,
            hoists,
            float(s.distance_m),
            light,
            glass,
            tick,
            own,
            S.held_books(world),
            self._where(world, s),
        )
        S.note_seen(reader, seen, tick)
        out = []
        for item in seen:
            severity = (
                Severity.NOTABLE if item.read or item.kind != "signal.seen" else Severity.ROUTINE
            )
            out.append((severity, item.kind, item.text, item.data))
            due = _reply_due(world, item, own, books, tick)
            if due is not None:
                out.append(due)
        return out

    def _where(self, world: Any, s: Sighting) -> str:
        """Where a sighting is, from her head and by compass: 'abeam to starboard, bearing E'."""
        point = units.point_name(math.radians(s.bearing_deg))
        heading = _heading_deg(world, self)
        if heading is None:
            return f"bearing {point}"
        return f"{relative_words(math.radians(s.bearing_deg - heading))}, bearing {point}"

    def _glass_line(
        self, world: Any, v: Any, s: Sighting, level: int, relative: str
    ) -> tuple[Severity, str, str, dict[str, Any]] | None:
        """The glass on a near sail (package 56; spec M7b §21b), said by the lookout when
        she comes within its tiers and when what it shows of her changes: her state at a
        look within two miles, her work within eight cables, the evolution's words within
        four; by night only her light, if she shows one. A boat under oars is not
        glassed unasked."""
        if getattr(v, "boat", False):
            return None
        said = getattr(self, "_glass_said", None)
        if said is None:
            said = self._glass_said = {}
        tier, words = glass_words(world, v, s.distance_m)
        fid = s.feature.id
        if tier == 0 or (tier == -1 and not words.startswith("only her light")):
            said.pop(fid, None)
            return None
        st = glass_state(world, v)
        # a change of her state, her work or her light, or a nearer tier than any yet, that
        # changes the words; her point of sailing alone is not a change (it moves with every
        # shaped course), nor the steps of one piece of work, nor her drifting out of a
        # tier; and not oftener than `GLASS_REPEAT_MIN` (the latest said when it is due)
        state = (st["look"].split(",")[0], st["work"], st["light"])
        minute = int(world.clock.tick) // 60
        last = said.get(fid)
        if last is not None:
            best, last_state, last_words, last_minute = last
            if (last_state == state and tier <= best) or words == last_words:
                return None
            if minute - last_minute < GLASS_REPEAT_MIN:
                return None
            tier_seen = max(tier, best)
        else:
            tier_seen = tier
        said[fid] = (tier_seen, state, words, minute)
        who = self._sail_word(v, max(level, 1))
        text = f"The glass on {who} {relative}: {words}."
        data = {
            "id": v.id,
            "tier": tier,
            "words": words,
            "relative": relative,
            "bearing_deg": round(s.bearing_deg, 1),
            "crewed": bool(st.get("crewed")),
        }
        return Severity.ROUTINE, "lookout.glass", text, data

    def glass_on(self, world: Any, which: str | None = None) -> tuple[str, dict[str, Any]]:
        """`the glass on <ship>` (package 56; spec M7b §21b): what the glass shows of the
        sail named (by her name when made out, her rig, or 'the sail'), or the nearest:
        her rig and colours as `make her out` gives them, and her manoeuvre and her work
        by the tiers of her distance, the daylight and the weather. Refused in words with
        no sail in sight."""
        text, data = self.make_out(world, which)
        sails = [x for x in self.sightings if x.seen_as == "sail"]
        s = self.find(which, world) if which else None
        if s is None:
            s = min(sails, key=lambda x: x.distance_m)
        v = self._vessel(world, s)
        if v is None:
            return text, data
        tier, words = glass_words(world, v, s.distance_m)
        if self.has_of(world, v) == TOPSAILS:
            return text, data | {"tier": 0}  # her deck behind the land (package 154)
        if tier == 0:
            more = (
                " At this distance the glass shows nothing of her work."
                if str(world.daylight) != "night"
                else ""
            )
            return text + more, data | {"tier": 0}
        if tier == -1:
            rel = relative_words(math.radians(s.bearing_deg) - float(world.ship.heading))
            return f"The glass on the sail {rel}: {words}.", data | {
                "tier": -1,
                "glass_words": words,
            }
        return f"{text} The glass shows her {words}.", data | {"tier": tier, "glass_words": words}

    def sail_name(self, fid: str, default: str = "a sail") -> str:
        """How a sail is named in an order's words from what has been made out of her so
        far, eye or glass: 'a sail', 'a brig', 'a brig-sloop of war' (the first words of
        `the strangers`)."""
        return (self._sail_known.get(fid) or default).split(",")[0].split(";")[0]

    @staticmethod
    def _sail_word(v: Any, level: int) -> str:
        """'the sail', 'the brig', 'the merchant brig': how the lookout names her now."""
        if level >= 3:
            return "the " + (v.what or v.name).split(",")[0].removeprefix("a ").removeprefix("the ")
        if level >= 1:
            return "the " + v.kind.removeprefix("a ")
        return "the sail"

    def _made_out_line(
        self,
        v: Any,
        s: Sighting,
        level: int,
        words: str,
        relative: str,
        glass: bool,
        world: Any = None,
    ) -> tuple[Severity, str, str, dict[str, Any]]:
        who = self._sail_word(v, level - 1 if level > 1 else 0)
        shown = v.nation_shown  # package 71: the colours shown, false or true
        colours = level >= 2 and shown is not None
        # package 56 (the owner's note 5 at gate 6c): every line that reports a sail made
        # out gives her relative bearing, her compass bearing and the course she stands
        point = units.point_name(math.radians(s.bearing_deg))
        where = f"{relative}, bearing {point}"
        # package 76 (item 8): what flies beyond her ensign, where her colours are said
        flags = _flags_said(world, v) if colours else ""
        if glass:
            text = f"The glass aloft makes out {who} {where}: {words}{flags}."
        elif level == 1:
            text = f"{_head(who)} {where}, is {words}."
        elif level == 2:
            text = (
                f"{_head(who)} {where}, {v.course_words()}, shows {v.colours_words()}{flags}."
                if colours
                else (f"{_head(who)} {where}, {v.course_words()}, is {v.colours_words()}.")
            )
        else:
            text = f"{_head(who)} {where}, is {words}{flags}."
        data = {
            "id": v.id,
            "level": level,
            "colours": bool(colours),
            "nation": shown if colours else None,
            "words": words,
            "relative": relative,
            "bearing_deg": round(s.bearing_deg, 1),
            "estimate_m": None if s.estimate_m is None else round(s.estimate_m),
            "glass": glass,
        }
        return Severity.ROUTINE, "lookout.made_out", text, data

    def sail_said(self, world: Any, which: str | None, to: str) -> Sighting | None:
        """The sail in sight an order's words name (`give chase`, `make her out`, `the glass
        on`), None where they name none and the order takes its own; refused in words with no
        sail in sight `to` chase or make out, or with none answering to the words. Nothing is
        done: the order, and the door before it (`orders.sails.named`), read it alike."""
        from freesail.orders.errors import OrderError

        if not any(s.seen_as == "sail" for s in self.sightings):
            behind = self.shut_in_words(world, which)
            raise OrderError(f"No sail in sight to {to}{f': {behind}' if behind else ''}.")
        behind = self._the_chase_behind(world, which) if which or to == "make out" else ""
        if behind:
            raise OrderError(f"{_head(behind)}.")
        if not which:
            return None
        s = self.find(which, world, stranger=to == "chase")
        ours = self.ours_so_called(which, world) if to == "chase" else ""
        if ours:
            raise OrderError(ours)
        if s is None:
            raise OrderError(self.sail_refusal(which, float(world.ship.heading), world))
        return self._none_of_ours(world, which, s) if to == "chase" else s

    def _none_of_ours(self, world: Any, which: str, s: Sighting) -> Sighting:
        """The sail a chase is given of by her kind and her place, `s` the nearest that answers:
        one known for ours is not chased unasked (the lead, 1 January 2027: "Gave chase to a
        frigate on the starboard bow" was our consort the Medusa), but the nearest stranger that
        answers, and where there is none it is refused, with the words that would be hers."""
        from freesail.orders.errors import OrderError

        def ours(x: Sighting) -> bool:
            return bool(self.surely_ours(world, self._vessel(world, x)))

        said = read_sail_words(which)
        if s.seen_as != "sail" or (said is not None and said.ours) or not ours(s):
            return s
        rest = [x for x in self.sails_named(which, world, True) if not ours(x)]
        if rest:
            return min(rest, key=lambda x: x.judged_m)
        items = self.strangers(world, float(world.ship.heading)).get("items") or []
        item = next((i for i in items if str(i["id"]) == str(s.feature.modern)), None)
        if item is None:
            return s
        raise OrderError(self._a_friend_alone(which, item, world))

    def make_out(self, world: Any, which: str | None = None) -> tuple[str, dict[str, Any]]:
        """`make her out`: a glass sent aloft, and the answer at once with what the
        distance allows (`ships.GLASS_FACTOR` further than the eye); refused in words
        with no sail in sight. Returns (the line, its data)."""
        s = self.sail_said(world, which, "make out")
        if s is None:
            sails = [x for x in self.sightings if x.seen_as == "sail"]
            s = min(sails, key=lambda x: x.distance_m)
        v = self._vessel(world, s)
        heading = float(world.ship.heading)
        relative = relative_words(math.radians(s.bearing_deg) - heading)
        if v is None:
            return f"The glass aloft makes out nothing more of the sail {relative}.", {
                "id": s.feature.id,
                "glass": True,
            }
        level, words = v.made_out(s.distance_m, glass=True)
        self._sail_said[s.feature.id] = max(level, self._sail_said.get(s.feature.id, 0))
        if level >= self._sail_said[s.feature.id]:
            self._sail_known[s.feature.id] = v.words_at(level)
        if level == 0:
            text = (
                f"The glass aloft makes out nothing more of the sail {relative}: her hull is "
                f"below the horizon, distant {estimate_words(s.judged_m)}."
            )
            return text, {"id": v.id, "level": 0, "colours": False, "glass": True}
        _, _, text, data = self._made_out_line(
            v, s, level, words, relative, glass=True, world=world
        )
        return text, data

    def strangers(self, world: Any, heading_rad: float) -> dict[str, Any]:
        """`the strangers`: every sail in sight, nearest first, with her bearing, her
        distance by estimation and what has been made out of her; never her position."""
        sails = sorted(
            (s for s in self.sightings if s.seen_as == "sail"), key=lambda s: s.distance_m
        )
        items = []
        for s in sails:
            v = self._vessel(world, s)
            level = self._sail_said.get(s.feature.id, 0)
            point = units.point_name(math.radians(s.bearing_deg))
            relative = relative_words(math.radians(s.bearing_deg) - heading_rad)
            head = self._sail_word(v, level).removeprefix("the ") if v is not None else "sail"
            head = "a sail" if head == "sail" else f"a {head}"
            known = v.words_at(level) if v is not None and level > 0 else ""
            detail = ""
            if v is not None and level >= 1:
                # the course and the colours after the bearing: what has been made out
                detail = ": " + v.course_words()
                if level >= 2:
                    detail += "; " + v.colours_words() + _flags_said(world, v)
            items.append(
                {
                    "id": s.feature.modern,
                    "bearing_deg": round(s.bearing_deg, 1),
                    "bearing": point,
                    "relative": relative,
                    "estimate_m": None if s.estimate_m is None else round(s.estimate_m),
                    "estimate": estimate_words(s.judged_m),
                    "made_out": level,
                    "known": known or "a sail",
                    # her nation once her colours are made out and she shows them; None
                    # while she is a stranger (too far, or no colours); the nation SHOWN,
                    # which under false colours is the ruse's (package 71)
                    "nation": v.nation_shown if v is not None and level >= 2 else None,
                    "spoken": bool(v is not None and v.spoken),  # within hail at any time
                    # her name once the deck has it, while she is in sight (package 95)
                    "name": self.ident_name(s.feature.id) or None,
                    "words": named_words(
                        self.ident_name(s.feature.id),
                        f"{head} {relative}, bearing {point}, distant "
                        f"{estimate_words(s.judged_m)}{detail}",
                    ),
                }
            )
        behind = self.shut_in_words(world)
        if not items:
            words = "; ".join(x for x in ("no sail in sight", behind) if x)
            return {"in_sight": False, "count": 0, "words": words, "items": []}
        words = "; ".join([*(lead_words(i["words"]) for i in items), *([behind] if behind else [])])
        return {"in_sight": True, "count": len(items), "words": words, "items": items}

    def stranger(self, world: Any, heading_rad: float, own_nation: str | None) -> dict[str, Any]:
        """`a stranger in sight`: the sail in sight that is not known for one of the ship's
        own nation, the nearest first: every sail is a stranger until her colours are made
        out (Falconer 1780, COLOURS), and one that shows none or another nation's stays
        one until she is spoken within hail (what follows is milestone 7's). For the
        book: a cruiser chases strangers, and not the port's own cutter nor a sail she has
        spoken."""
        every = self.strangers(world, heading_rad)
        # package 136 (line 7): a sail under our own colours that her captain holds in doubt by
        # the private signal is a stranger still, to be closed and hailed
        known = getattr(getattr(world, "captain", None), "recognised", None) or {}
        doubt = {str(k) for k, r in known.items() if isinstance(r, dict) and r.get("doubt")}
        items = [
            i
            for i in every["items"]
            if (i["nation"] is None or i["nation"] != own_nation or str(i["id"]) in doubt)
            and not i["spoken"]
        ]
        if not items:
            return {"in_sight": False, "count": 0, "words": "no stranger in sight", "items": []}
        words = "; ".join(lead_words(i["words"]) for i in items)
        return {"in_sight": True, "count": len(items), "words": words, "items": items}

    def _shore_limit(self, visibility_nm: float | None, daylight: str) -> tuple[float, str]:
        """How far the lookout can see the shore itself, in miles, and what bounds it:
        `SHORE_CLOSE_NM` by day, the visibility, and at night `NIGHT_LAND_NM` (a league
        on a moonlit night); "" when nothing bounds it short of the league."""
        limit, bound = SHORE_CLOSE_NM, ""
        if visibility_nm is not None and float(visibility_nm) < limit:
            limit, bound = float(visibility_nm), "weather"
        if daylight == "night" and not self.moonlit and NIGHT_LAND_NM < limit:
            limit, bound = NIGHT_LAND_NM, "night"
        return limit, bound

    def _shore_close_aboard(
        self, pos: Any, visibility_nm: float | None, daylight: str
    ) -> Sighting | None:
        """The shore itself (package 33a: in thick weather a ship standing in sees the
        cliffs before any named mark, and a landfall in fog is made on them; package 37d:
        at every look, whatever headlands are in sight beside it). The nearest dry ground
        by the chart's own search (`Chart.nearest_shore`: its bearing true to the ground
        and not to the field's handful of directions), within `SHORE_CLOSE_NM`, the
        visibility, and at night `NIGHT_LAND_NM`. A sighting of the shore is land for
        the reading `the land`, and no mark to take a bearing of."""
        limit, bound = self._shore_limit(visibility_nm, daylight)
        self._shore_limit_nm, self._shore_bound = limit, bound
        shore = self.chart.nearest_shore(pos, within_m=limit * units.NAUTICAL_MILE)
        if shore is None:
            return None
        cell = self.chart.cell_m_at(pos)
        coarse = cell is not None and cell > COARSE_CELL_M
        coast = None if coarse else self.chart.coast_at(pos, shore)
        name = f"the land about {coast.name}" if coast is not None and coast.name else "the land"
        land = Feature(
            SHORE_ID,
            "headland",
            name,
            pos.lat_deg,
            pos.lon_deg,
            height_m=0.0,
            says=self.chart.use_at(pos) if coarse else "",
        )
        return Sighting(land, shore.bearing_deg, shore.distance_m, "land")

    # -- land ahead (package 37d) --------------------------------------------------------

    def _land_ahead(
        self, world: Any, pos: Position, found: list[Sighting], heading: float
    ) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """The lookout's warning that she is standing into the land: a notable line when
        the first dry ground or danger in sight along her course made good would be
        reached in under `LAND_AHEAD_NOTABLE_MIN` minutes at her present speed over the
        ground, an urgent one under `LAND_AHEAD_URGENT_MIN`, each once an approach. Her
        course and speed are her true motion since the last look, a minute ago (the eye's
        judgement of a bearing that does not change and a distance that does); nothing at
        anchor, aground or without way, and nothing beyond what he can see of the
        shore."""
        tick = int(world.clock.tick)
        was = self._looked_from
        self._looked_from = (tick, pos.lat_deg, pos.lon_deg)
        hit: tuple[float, float, Sighting | None] | None = None
        speed = 0.0
        if (
            was is not None
            and 0 < tick - was[0] <= LAND_AHEAD_LOOK_GAP_S
            and not riding(world.ship)
        ):
            dx, dy = Position(was[1], was[2]).offset_to(pos)
            speed = math.hypot(dx, dy) / float(tick - was[0])  # metres a second, made good
            if speed >= units.knots_to_ms(LAND_AHEAD_WAY_KN):
                course = math.atan2(dx, dy)
                reach = min(
                    self._shore_limit_nm * units.NAUTICAL_MILE,
                    speed * LAND_AHEAD_CLEAR_MIN * 60.0,
                )
                tide_m = float(getattr(world, "tide_height_m", 0.0))
                hit = self._first_ahead(pos, course, reach, tide_m, found)
        if hit is None:
            self._ahead_clear += 1
            if self._ahead_clear >= LAND_AHEAD_CLEAR_LOOKS:
                self._ahead_notable = self._ahead_urgent = False
            return []
        self._ahead_clear = 0
        distance_m, bearing_rad, danger = hit
        minutes = distance_m / speed / 60.0
        urgent = minutes < LAND_AHEAD_URGENT_MIN
        if urgent and not self._ahead_urgent:
            self._ahead_urgent = self._ahead_notable = True
        elif minutes < LAND_AHEAD_NOTABLE_MIN and not self._ahead_notable:
            self._ahead_notable = True
            urgent = False
        else:
            return []
        # by estimation, with the eye's error of the sighting it is (the danger's own,
        # the shore's for the land)
        ep = self._episodes.get(danger.feature.id if danger is not None else SHORE_ID)
        estimate_m = distance_m * (ep.factor if ep is not None else 1.0)
        estimate = estimate_words(estimate_m)
        relative = units.wrap_pi(bearing_rad - heading)
        where = ahead_words(relative)
        forward = units.rad_to_points(abs(relative)) < 6.0
        name = _head(danger.feature.name) if danger is not None else "Land"
        them = "them" if danger is not None and _plural(danger.feature.name) else "it"
        if urgent:
            if where == "right ahead":
                place = "close ahead"
            elif forward:
                place = f"close ahead, {where}"
            else:
                place = f"close {where}"
            soon = "within the minute" if minutes < 1.0 else f"in {_minutes_words(int(minutes))}"
            text = f"{name} {place}, {estimate}! She will be on {them} {soon}."
        else:
            if where == "right ahead":
                place = "right ahead"
            elif forward:
                place = f"ahead, {where}"
            else:
                place = where
            into = (
                "she is standing into danger"
                if danger is not None
                else ("she is standing into it" if forward else "she is setting down on it")
            )
            text = f"{name} {place}, {estimate}: {into}."
        data = {
            "what": "danger" if danger is not None else "land",
            "id": danger.feature.id if danger is not None else SHORE_ID,
            "name": danger.feature.name if danger is not None else "the land",
            "relative": where,
            "bearing": units.point_name(bearing_rad % units.TWO_PI),
            "estimate_m": round(estimate_m),
            "estimate": estimate,
            "minutes": round(minutes, 1),
            "urgent": urgent,
        }
        severity = Severity.URGENT if urgent else Severity.NOTABLE
        return [(severity, "lookout.land_ahead", text, data)]

    def _first_ahead(
        self, pos: Position, course: float, reach_m: float, tide_m: float, found: list[Sighting]
    ) -> tuple[float, float, Sighting | None] | None:
        """The nearest thing she is standing into within `reach_m`: (its distance in
        metres, its bearing in radians, the danger's sighting or None for the land). The
        charted dangers in sight within a point of her course, and the first dry ground
        at the tide's present height along her course and a point on either side. A
        danger is as near as its edge and as wide as it lies (its extent on the chart, a
        cable at the least, as the grounding takes it: a ship strikes a ledge's edge
        well before she is up with its mark). An island the grid lacks (package 94) is
        seen as land and stood into as a danger is, by its extent, the tiles having water
        there."""
        spread = units.points_to_rad(LAND_AHEAD_POINTS)
        best: tuple[float, float, Sighting | None] | None = None
        for s in found:
            if s.seen_as != "danger" and not getattr(s.feature, "is_ground", False):
                continue
            extent = max(float(s.feature.extent_m), units.CABLE)
            edge = max(0.0, s.distance_m - extent)
            if edge > reach_m:
                continue
            bearing = math.radians(s.bearing_deg)
            wide = math.asin(min(1.0, extent / max(s.distance_m, extent)))
            if abs(units.wrap_pi(bearing - course)) <= spread + wide and (
                best is None or edge < best[0]
            ):
                best = (edge, bearing, s)
        dangers = [
            s for s in found if s.seen_as == "danger" or getattr(s.feature, "is_ground", False)
        ]
        for off in (0.0, -spread, spread):
            within = reach_m if best is None else min(reach_m, best[0])
            d = self._dry_ground_along(pos, course + off, within, tide_m)
            if d is None or (best is not None and d >= best[0]):
                continue
            # the dry ground of a charted danger in sight (a rock that shows is ground
            # in the tiles too) is that danger, by its name
            bearing = course + off
            hit = pos.advanced(d * math.sin(bearing), d * math.cos(bearing))
            named = None
            for s in dangers:
                dx, dy = hit.offset_to(s.feature.position)
                if math.hypot(dx, dy) <= max(float(s.feature.extent_m), units.CABLE):
                    named = s
                    break
            best = (d, bearing, named)
        return best

    def _dry_ground_along(
        self, pos: Position, bearing: float, reach_m: float, tide_m: float
    ) -> float | None:
        """How far along a line from the ship the first dry ground lies at the tide's
        present height, within `reach_m`; None when the line is clear. The chart's
        distance field bounds each step (no shore can be nearer than it says), so a line
        over open water is a read or two and one along a shore a read every few yards."""
        chart = self.chart
        sin_b, cos_b = math.sin(bearing), math.cos(bearing)
        t = 0.0
        while t <= reach_m:
            p = pos.advanced(t * sin_b, t * cos_b)
            found = chart.coast_distance(p)
            if found is None:
                return None  # off the chart's field: nothing to be said of it
            if found[0] > LAND_AHEAD_MARGIN_M + LAND_AHEAD_STEP_M:
                t += found[0] - LAND_AHEAD_MARGIN_M
                continue
            depth = chart.depth_at(p)
            if depth is not None and depth + tide_m <= 0.0:
                return t
            t += LAND_AHEAD_STEP_M
        return None

    # -- the nearest land (package 37d) ---------------------------------------------------

    def nearest_land(self, heading_rad: float) -> dict[str, Any] | None:
        """`the nearest land`: the shore as the last look had it (where it lies from the
        ship's head, its bearing to the point, its distance by estimation in the
        lookout's own words, the coast's name where the chart has one), with the distance
        as said for the dialect to compare (`when the nearest land is under half a mile
        then ...`), never the chart's own metres; None when no shore is in sight
        (`no_nearest_land_words` says which: none within a league, or none seen within what
        the night or the weather allows)."""
        shore = next((s for s in self.sightings if s.feature.id == SHORE_ID), None)
        if shore is None:
            return None
        point = units.point_name(math.radians(shore.bearing_deg))
        relative = relative_words(math.radians(shore.bearing_deg) - heading_rad)
        estimate = estimate_words(shore.judged_m)
        return {
            "metres": _said_metres(shore.judged_m),
            "words": f"{shore.feature.name}, {relative}, bearing {point}, {estimate}",
            "name": shore.feature.name,
            "relative": relative,
            "bearing": point,
            "estimate": estimate,
        }

    def no_nearest_land_words(self) -> str:
        """Why `the nearest land` has nothing: no land within a league by day in clear
        weather; else none seen within what the night or the weather lets him see, and
        nothing to be told of what lies beyond it. Package 37l (the review of gate 5c's
        playtests, G2 and G5): the words were "not to be seen: in this weather the shore
        shows within a cable at most", which an officer read as land within a cable and
        hove to in mid-Channel; they now say first that none is seen."""
        if self._shore_bound in ("night", "weather"):
            reach = estimate_words(self._shore_limit_nm * units.NAUTICAL_MILE)
            when = "by night" if self._shore_bound == "night" else "in this weather"
            return (
                f"none seen within {reach}; {when} the shore shows no further off than that, "
                f"and land beyond it cannot be told"
            )
        return "no land within a league"

    @staticmethod
    def words(s: Sighting, heading_rad: float) -> str:
        """The sighting in the lookout's words."""
        point = units.point_name(math.radians(s.bearing_deg))
        relative = relative_words(math.radians(s.bearing_deg) - heading_rad)
        distance = estimate_words(s.judged_m)
        if s.seen_as == "light":
            return f"A light {relative}, bearing {point}."
        if s.seen_as == "sound":
            # package 71 (spec M7 §5): a bell, a gun or a drum heard in the fog
            return f"{_head(s.feature.name)} heard in the fog {relative}, bearing {point}."
        head = _head(s.feature.name)
        if s.seen_as == "sail":
            # the hail for other sail (spec M5 §25, truth 67's form; package 35): a bearing
            # first, her rig only as she nears (`ships.Vessel.seen_as_feature`)
            return f"Sail ho! {head} {relative}, bearing {point}, distant {distance}."
        if s.feature.id == SHORE_ID:
            close = (
                " close aboard" if s.judged_m < SHORE_CLOSE_ABOARD_NM * units.NAUTICAL_MILE else ""
            )
            return f"{head}{close} {relative}, bearing {point}, distant {distance}."
        if s.seen_as == "danger":
            # a rock that covers and dries is "showing" when it is seen (package 34)
            showing = " showing" if s.feature.kind == "drying" else ""
            return f"{head}{showing} bearing {point}, distant {distance}: a danger."
        if s.feature.id.startswith(INTEREST_PREFIX) or s.seen_as == "cask":
            # a point of interest (package 45c), and the cask hove over for a mark
            # (practice and resupply): where it lies from her head, its bearing and its
            # distance, as the shore is said
            return f"{head} {relative}, bearing {point}, distant {distance}."
        return f"{head} bearing {point}, distant {distance}."

    # -- for the bearing taken (package 33a, spec M5 §13, §15) ---------------------------

    def find(
        self, name: str, world: Any = None, stranger: bool = False, judged: bool = False
    ) -> Sighting | None:
        """The sighting a name means, for `take a bearing of <mark>` and `the bearing of
        <mark>`: a feature in sight by its period name or its modern one ('the Lizard',
        'Lizard Point'), 'the land' for the nearest land in sight, 'the light' for the
        nearest light; None when nothing in sight answers to it. `stranger`: the order is one
        given of a stranger (`sails_named`). `judged`: the nearest sail is the nearest by the
        lookout's judgement, as with a world in hand it is."""
        key = _key(name)
        if not key or (key in _THE_CHASE and self.chase_shut_in() is not None):
            return None
        if key in _CASK_WORDS:
            # the cask hove over for a mark (practice and resupply), while it is in sight;
            # else the words keep their meaning
            cask = next((s for s in self.sightings if s.seen_as == "cask"), None)
            if cask is not None:
                return cask
        if key in ("land", "shore", "coast", "headland", "nearest land"):
            # the nearest land; at night, when the land itself is not to be seen, the
            # nearest light or mark that is (the reading `the land` counts them so); the
            # shore close aboard is no mark to take a bearing of
            for kinds in (("land",), ("light", "mark")):
                land = [
                    s for s in self.sightings if s.seen_as in kinds and s.feature.id != SHORE_ID
                ]
                if land:
                    return min(land, key=lambda s: s.distance_m)
            return None
        if key in ("light", "nearest light", "the light"):
            lights = [s for s in self.sightings if s.seen_as == "light"]
            return min(lights, key=lambda s: s.distance_m) if lights else None
        if key in _SAIL_WORDS or f"the {key}" in _SAIL_WORDS or key in _RIG_WORDS:
            # a sail in sight, by the lookout's words for her (package 35), or by her rig
            # as made out ('the brig': the nearest brig among the sails; package 36)
            sails = [s for s in self.sightings if s.seen_as == "sail"]
            if key in _RIG_WORDS:
                rig = _RIG_WORDS[key]
                named = [
                    s
                    for s in sails
                    if rig in _key(s.feature.name)
                    or rig in _key(self._sail_known.get(s.feature.id, ""))
                ]
                if named:
                    return min(named, key=_as_judged(world or judged))
                if key not in _SAIL_WORDS and f"the {key}" not in _SAIL_WORDS:
                    return None
                # 'the cutter' with no cutter made out: the nearest sail, as at 35
            return min(sails, key=_as_judged(world or judged)) if sails else None
        if stranger:
            # a name before an id, which may be the same word: our consort's id is no answer
            # while a stranger in sight has given her name
            called = self._so_called(name, world, stranger)
            if called:
                return min(called, key=_as_judged(world))
        for s in self.sightings:
            f = s.feature
            if f.id == SHORE_ID:
                continue  # the shore close aboard is no mark of the chart
            if key == _key(f.name):
                return s
            if s.seen_as == "sail" and id_hidden(str(f.modern)):
                continue  # her id, at a door whose deck has not had it (carried fault 127)
            if key in (_key(f.modern), _key(f.id.replace("-", " "))):
                return s
        # another name a mark goes by (`also`: the English Castle at Bas), after every mark's own. A
        # name the chart has as another mark's own is that one's, in sight or not, as it is for an
        # order (`Chart.find_feature`)
        for s in self.sightings:
            if key in {_key(other) for other in s.feature.also}:
                known = self.chart.find_feature(name)
                if known is not None and known.id == s.feature.id:
                    return s
        # a sail named as the lookout names her (package 95): by her name, or by the words
        # made out of her with her quarter, her bearing and her distance; only where the
        # words above found nothing, so that every naming that resolved before resolves so,
        # and only for an order or a reading that names a sail and hands the world (the
        # rules captain's own `chase the <rig>` reads the lookout as it always did)
        return self.sail_named(name, world, stranger) if world is not None else None

    # -- the sail by her name (package 95; docs/design/Design-SailByName.md) ------------

    def sail_named(self, words: str, world: Any = None, stranger: bool = False) -> Sighting | None:
        """The sail in sight the words name, read as the lookout's own line backwards
        ('the brig on the larboard quarter, bearing NE by N, distant a mile'): a name the
        deck knows over all; else the kind by the words made out of her, the quarter, the
        bearing and the distance, each narrowing the sails in sight; the closer where more
        than one remains. None when the words name no sail in sight (or are no sail's)."""
        pool = self.sails_named(words, world, stranger)
        return min(pool, key=_as_judged(world)) if pool else None

    def sails_named(self, words: str, world: Any = None, stranger: bool = False) -> list[Sighting]:
        """Every sail in sight the words name, by `sail_named`'s rule before the closer is
        taken (package 136: `engage` takes the closest of them that may still be fought).

        Two called by one name are told apart by how the deck has it of each (the keys' second
        reading: orders for our own prize the Hope went to a cutter who had said she was the
        Hope): the ship whose name it has for certain, and not by her own word (`name_sure`);
        then one who has said it is hers; and last one nobody aboard knows is called so. An
        order given of a `stranger` (chase her, lay her aboard, engage her, take possession of
        her, show her the private signal) is never meant for a ship of ours while another in
        sight says the name is hers: the first two change places."""
        sails = [s for s in self.sightings if s.seen_as == "sail"]
        if not sails or not SAIL_BY_NAME:
            return []
        said = read_sail_words(words)
        if said is None:
            return []
        return self._so_called(words, world, stranger) or self.narrowed(sails, said, world)

    def _so_called(self, words: str, world: Any, stranger: bool) -> list[Sighting]:
        """The sails in sight of the name the words are, by `sails_named`'s rule; [] where the
        words are no name, or nobody's."""
        said = read_sail_words(words) if SAIL_BY_NAME else None
        if said is None or not said.name:
            return []
        sails = [s for s in self.sightings if s.seen_as == "sail"]
        if said.ours:  # 'our consort the Active', and no stranger who has said so
            sails = [s for s in sails if self.surely_ours(world, self._vessel(world, s))]
        named = [s for s in sails if self.called(s, said.name, world)]
        had = {s.feature.id: self._how_had(s, said.name, world, stranger) for s in named}
        return [s for s in named if had[s.feature.id] == max(had.values())]

    def ours_so_called(self, words: str, world: Any) -> str:
        """The refusal of an order given of a stranger (engage her, chase her, lay her aboard) by
        a name that only a ship surely ours answers to: "The Active is our own consort."; ''
        where the words are no name or another sail in sight has it too. A stranger who said the
        name was hers takes it with her when she goes (into the smoke, over the horizon), and the
        same words would lay the guns on our own ship. Whoever means her names her by her kind."""
        said = read_sail_words(words)
        if said is not None and said.ours:
            return ""  # named as ours: she is meant
        called = sorted(self._so_called(words, world, stranger=True), key=lambda s: s.distance_m)
        ours = [self.surely_ours(world, self._vessel(world, s)) for s in called]
        return ours[0] if ours and all(ours) else ""

    def surely_ours(self, world: Any, v: Any) -> str:
        """What the refusal of an order given of a stranger says of a sail that is surely ours: "The
        Active is our own consort."; '' of any other."""
        whose = _ours(world, v, _deck_id(world))
        return f"The {v.name} is {whose}." if whose else ""

    def narrowed(self, sails: list[Sighting], said: SailWords, world: Any = None) -> list[Sighting]:
        """The sails among `sails` that answer to every clause said (the kind, the quarter,
        the bearing, the distance); [] when a clause leaves none or the words are a name
        that no sail in sight has."""
        heading = _heading_deg(world, self)
        pool = list(sails)
        if said.kind:
            pool = [s for s in pool if self._answers_kind(s, said.kind, world)]
        if said.quarter is not None and heading is not None:
            pool = [s for s in pool if _in_quarter(s.bearing_deg - heading, said.quarter)]
        if said.bearing_deg is not None:
            pool = [
                s
                for s in pool
                if abs(_wrap_deg(s.bearing_deg - said.bearing_deg)) <= BEARING_SLACK_DEG
            ]
        if said.distance_m is not None:
            pool = [
                s
                for s in pool
                if said.distance_m / DISTANCE_SLACK
                <= s.judged_m
                <= said.distance_m * DISTANCE_SLACK
            ]
        if said.ward is not None and world is not None:
            pool = [s for s in pool if _on_ward(world, s.bearing_deg, said.ward)]
        if said.ours:
            pool = [s for s in pool if self.surely_ours(world, self._vessel(world, s))]
        return _ranked(self._said_exactly(pool, said, heading), said.rank)

    def _said_exactly(
        self, pool: list[Sighting], said: SailWords, heading: float | None
    ) -> list[Sighting]:
        """Of the sails that answer within the slack, those the lookout would say in these very
        words, where there are any: the quarter he gives her, the point she bears on and how far
        off he judges her. The slack is for a sail that has moved since he said it; before this
        the nearer took the words of one said exactly (the owner, 28 December: a sail right ahead,
        and the glass went to the brig on the bow). "A sail" and "a ship" are any of them, and
        the nearest: a player says so of the frigate close aboard, and never means by it the
        speck beyond her."""
        exact = []
        if said.quarter is not None and heading is not None:
            part, side = said.quarter

            def in_his_words(s: Sighting) -> bool:
                words = relative_words(math.radians(s.bearing_deg - heading))
                return ("abeam" if part == "beam" else part) in words and (
                    side is None or side in words or part in _MIDDLE_LINE
                )

            exact.append(in_his_words)
        if said.bearing_deg is not None:
            point = units.nearest_point_index(math.radians(said.bearing_deg))
            exact.append(lambda s: units.nearest_point_index(math.radians(s.bearing_deg)) == point)
        if said.distance_m is not None:
            judged = estimate_words(said.distance_m)
            exact.append(lambda s: estimate_words(s.judged_m) == judged)
        for answers in exact:
            pool = [s for s in pool if answers(s)] or pool
        return pool

    def _names_of(self, s: Sighting, world: Any = None) -> set[str]:
        """The names the deck may call a sail in sight by: her own (the scenario's ships and
        the consorts are named so) and her id, and a name she has given (step 2's)."""
        vid = str(s.feature.modern)
        names = set() if id_hidden(vid) else {_key(vid)}
        if world is not None and not name_hidden(vid):
            v = self._vessel(world, s)
            if v is not None and getattr(v, "name", ""):
                names.add(_key(str(v.name)))
        ident = getattr(self, "_sail_ident", None) or {}
        given = (ident.get(s.feature.id) or {}).get("name")
        if given:
            names.add(_key(str(given)))
        return {n for n in names if n}

    def called(self, s: Sighting, name: str, world: Any = None) -> bool:
        """Whether the deck may call a sail in sight by this name (`_names_of`)."""
        return bool(name) and _key(name) in self._names_of(s, world)

    def known_as(self, s: Sighting, name: str, world: Any = None) -> bool:
        """Whether the deck knows a sail in sight by this name: one she has given, a false one
        too, or her own where it is had (`name_had`)."""
        name = _key(name)
        if name and name == _key(self.ident_name(s.feature.id)):
            return True
        v = self._vessel(world, s) if world is not None else None
        return v is not None and name == _key(str(v.name)) and name_had(world, v, _deck_id(world))

    def _how_had(self, s: Sighting, name: str, world: Any, stranger: bool) -> int:
        """How a sail in sight stands among those called by one name (`sails_named`); one gone
        since the last look (burnt, sunk) is last."""
        v = self._vessel(world, s) if world is not None else None
        if getattr(v, "done", False) or not self.known_as(s, name, world):
            return 0
        sure = (
            v is not None
            and _key(name) == _key(str(v.name))
            and name_sure(world, v, _deck_id(world))
        )
        return 2 if sure != stranger else 1

    def _answers_kind(self, s: Sighting, kind: tuple[str, ...], world: Any = None) -> bool:
        """Whether every word of the kind said is among the words made out of her so far
        (her sighting's name and what the tops and the glass have made out), a rig word
        alone as 36 read it (a part of a word made out: 'brig' in 'brig-sloop'). Her colours are
        those she shows now, as the strangers' list gives them, and not those she was made out
        under: one that hauled down British and hoisted French answered to "the British frigate"
        still, and to "the French frigate" nobody did (carried fault 565)."""
        known = self._sail_known.get(s.feature.id, "")
        level = self._sail_said.get(s.feature.id)
        v = self._vessel(world, s) if world is not None and level is not None else None
        if v is not None:
            known = v.words_at(level)
        made = _key(s.feature.name) + " " + _key(known)
        if len(kind) == 1 and kind[0] in _RIG_WORDS:
            return _RIG_WORDS[kind[0]] in made
        have = set(_kind_tokens(made))
        return all(w in have for w in kind)

    def sail_refusal(self, words: str, heading_rad: float, world: Any = None) -> str:
        """The refusal for words that name no sail in sight, with the strangers' words, so
        that the asker can name her as the lookout does; the words quoted in one form
        whatever order said them (`quoted_words`)."""
        listed = (
            self.strangers(world, heading_rad)["words"]
            if world is not None and SAIL_BY_NAME
            else ""
        )
        behind = self.shut_in_words(world, words) if world is not None else ""
        if behind:
            return f"{_head(behind)}."
        words = quoted_words(words)
        if listed.startswith("no sail in sight"):
            others = self.shut_in_words(world)
            return (
                f"Nothing in sight answers to {words!r}; no sail is in sight"
                f"{f'; {others}' if others else ''}."
            )
        if not listed:
            # no world to list them from: the words promise no list (package 97's tidy, and
            # the lead's nudge 290: "the strangers are listed" listed none)
            return f"Nothing in sight answers to {words!r}."
        return f"Nothing in sight answers to {words!r}; the strangers: {listed}."

    # -- which of two, before the guns are laid (carried fault 565) ----------------------

    def meant(
        self, words: str, world: Any, engaged: Any = None, given: bool = True
    ) -> tuple[str, Sighting | None]:
        """For an order that lays guns or boarders on a sail: (the question that is asked in its
        place, None) where the words given answer to more than one; ('', the sail herself) where
        one is plainly meant; ('', None) where none that has not struck answers to them. The sail
        is handed on as she is, and never by words for her again: put back into the lookout's line,
        which has neither her colours nor her name, she was lost to the friend beside her, who was
        the nearer (the play reader on 9c4fd5e7e: "lay her aboard: the French frigate" went to the
        British one).

        One is, where she is the only one not struck that they answer to, whoever she is: a
        captain may have his reasons. She is too where she is near and every other they answer to
        is more than `FAR_BEYOND` times as far off ("the sail on the bow" is the frigate close
        aboard and no speck beyond her), but only where the deck has her for an enemy: one known
        for ours, under colours not at war with us or showing none may be a friend, and a friend
        is the one the guns were laid on. Nor is such a one taken where she alone answers to the
        bearing and the distance said, and another does to all the rest: the words were the
        enemy's line a minute or two ago, she has closed since, and it is our friend who fits it
        now (the play reader's case, 17 times in 19).

        A friend, one of ours or under colours not at war with us, is never taken unasked where
        another sail may be meant; and one of ours, or under our own colours, is not though she
        alone answers (the lead, 1 January 2027; player A's play: the enemy had drawn abeam, and a
        brig of our own convoy lay where she had been): only words that have her colours or her
        name are hers. A neutral who alone answers is taken, and he is told what it is to fire into
        her (truth 7-141). And words that were a sail's line within `LINES_KEPT` minutes, and are
        nobody's now, are asked about, and never given to whoever has come to lie there.

        But the ship the guns are laid on already (`engaged`, her id) is the one meant wherever she
        answers, and nothing is asked: "the frigate", said again of the ship he is fighting, was
        asked about every time, 60 of player A's 84 askings (the lead, 1 January 2027). Only where
        she has drawn off, and an enemy who answers too is nearer by the same `FAR_BEYOND`, is it
        asked: nothing takes the guns' mark off a ship five miles away, and the one alongside was
        never fought (the play reader, the same day). And it is the enemy engaged: with the guns on
        a friend or a neutral, it is asked as soon as an enemy answers too (player A: "the frigate"
        stayed the Dane he had fired on once).

        And a question that is asked is answerable in the words it asks for, and an answer to it is
        never met by the same question (the lead, 1 January 2027, on player A's play: an enemy had
        shifted to British colours near a British ship, and her own line, "the farther frigate" and
        "the British frigate" were each asked about again, so the guns were never laid). So a sail
        named in answer is taken, whatever colours she shows (`_answered`), and so is one whose
        whole line as the lookout has it now is given, where it was no other's in the last minutes;
        but one known for ours is taken only as ours.

        Not `given`, the words are only read (`orders.sails.named`, for the page's keys and the
        door's refusals): nobody is asked anything, and no question is opened or closed."""
        question = self._question(world, words)
        rule, sails = self._meant(words, world, engaged, question)
        if rule == ASK:
            why = f"answer to {quoted_words(words)!r}"
            if not given:
                return self._which(sails, why, world), None
            return self._ask(sails, why, world, words), None
        if rule == A_FRIEND:
            return self._a_friend_alone(words, sails[0], world), None
        behind = self.shut_in_words(world, words)
        if sails and behind and str(sails[0]["id"]) != str(engaged):
            # another answers to them, shut in behind the land a while (package 154), and may be
            # the one meant: a neutral left in sight alone is not taken for her, but by her own line
            if not (self._an_enemy(world, sails[0]) or self._her_line_now(words, world, sails)):
                return f"{_head(behind)}.", None
        if given and question is not None and sails:
            question["answered"] = quoted_words(words)
        return "", self.sail_of(sails[0]["id"]) if sails else None

    def _meant(
        self, words: str, world: Any, engaged: Any, question: dict[str, Any] | None
    ) -> tuple[str, list[dict[str, Any]]]:
        """`meant`'s rule alone, with nothing said and nothing kept: `SHE` and the sail meant, or no
        sail; `ASK` and those to ask of; or `A_FRIEND` and the friend who alone answers and is not
        taken. `question` is the one that is open (`_question`), or None."""
        answer = self._fit_to_fight(words, world)
        mark = next((i for i in answer if engaged and str(i["id"]) == str(engaged)), None)
        if mark is not None:
            rivals = self._rivals(mark, answer, world)
            return (ASK, rivals) if rivals else (SHE, [mark])
        told = self._answered(words, world, question) or self._her_line_alone(words, world, answer)
        if told is not None:
            known_ours = self._known_ours(world, told)
            named = not known_ours or self._named_a_friend(words, told, world)
            return SHE if named else A_FRIEND, [told]
        asked: list[dict[str, Any]] = []
        said = read_sail_words(words)
        plain = said is not None and (said.rank is not None or said.ours)
        friends = bool(answer) and all(self._no_enemy(world, i) for i in answer)
        if friends and len(answer) == 1 and not self._named_a_friend(words, answer[0], world):
            bare = said and replace(
                said, rank=None, quarter=None, bearing_deg=None, distance_m=None
            )
            alike = self._fit_to_fight(words, world, placed=False, bare=bare)
            others = {str(i["id"]): i for i in alike}
            others |= {str(i["id"]): i for i in self._were_said(words, world)} | {
                str(answer[0]["id"]): answer[0]
            }
            ranked = said is not None and said.rank is not None  # "the nearer" has been said
            if len(others) > 1 and not ranked:
                asked = sorted(others.values(), key=lambda i: i["judged_m"])
            elif len(others) > 1 or self._of_our_side(world, answer[0]):
                return A_FRIEND, answer
        elif plain:
            pass  # "the nearer frigate" is one, and is said to be she
        elif answer and (were := self._were_said(words, world)):
            both = {str(i["id"]): i for i in (*answer, *were)}
            asked = sorted(both.values(), key=lambda i: i["judged_m"]) if len(both) > 1 else []
        elif len(answer) == 1 and not self._an_enemy(world, answer[0]):
            loose = self._fit_to_fight(words, world, placed=False)
            if any(self._an_enemy(world, i) for i in loose):
                asked = loose
        elif len(answer) > 1:
            near = answer[0]
            close = [i for i in answer if i["judged_m"] <= FAR_BEYOND * near["judged_m"]]
            if len(close) > 1:
                asked = close
            elif not self._an_enemy(world, near):
                asked = answer
        return (ASK, asked) if asked else (SHE, answer[:1])

    def _rivals(
        self, mark: dict[str, Any], items: list[dict[str, Any]], world: Any
    ) -> list[dict[str, Any]]:
        """The ship engaged, `mark`, and those of `items` that may be meant as well as she, the
        nearest first; [] where she alone is. An enemy may be, or one that shows no colours, never
        a friend: any, where she is no enemy herself, and else one that she is more than
        `FAR_BEYOND` times as far off as."""
        friend = self._no_enemy(world, mark)
        also = [
            i
            for i in items
            if str(i["id"]) != str(mark["id"])
            and not self._no_enemy(world, i)
            and (friend or mark["judged_m"] > FAR_BEYOND * i["judged_m"])
        ]
        return sorted([mark, *also], key=lambda i: i["judged_m"]) if also else []

    def _question(self, world: Any, words: str = "") -> dict[str, Any] | None:
        """The question last asked of whoever gives the order in hand, while it is open (the
        minutes a line is kept, `LINES_KEPT`), or None; answered, it is closed but to the words
        that answered it, said again."""
        open_ = self.__dict__.get("_asked")
        if not open_ or open_["by"] != _asker(world):
            return None
        if "answered" in open_ and open_["answered"] != quoted_words(words):
            return None
        return open_ if int(world.clock.tick) - open_["tick"] <= 60 * LINES_KEPT else None

    def _ask(self, asked: list[dict[str, Any]], why: str, world: Any, words: str = "") -> str:
        """The question asked, and kept with each sail's line as it told of her, and whom it was
        asked of; asked again of the same sails, it gives the very words for each."""
        before, heading = self._question(world), _heading_deg(world, self)
        sails = {str(i["id"]): self.sail_of(i["id"]) for i in asked}
        lines = {vid: _line_of(s, heading) for vid, s in sails.items() if s is not None}
        self._asked = {
            "by": _asker(world),
            "tick": int(world.clock.tick),
            "of": quoted_words(words),
            "lines": lines,
        }
        again = before is not None and set(before["lines"]) == set(lines)
        return self._which(asked, why, world, again)

    def _answered(
        self, words: str, world: Any, question: dict[str, Any] | None
    ) -> dict[str, Any] | None:
        """The sail these words name in answer to the open question: the one of those it told of
        that they fit, by her line as it was told him, or as the lookout has her now; None where
        there is no question, or they fit none of them, or more than one, or where one of them has
        struck or is out of sight, for words that fitted both then name the other by default. The
        words that raised the question, said again, are no answer to it, unless they are a whole
        line, which is asked about once."""
        said = read_sail_words(words)
        if question is None or said is None:
            return None
        if question["of"] == quoted_words(words) and not _whole_line(said):
            return None
        hers: dict[str, tuple[str, int, str]] = question["lines"]
        bare = replace(said, rank=None, quarter=None, bearing_deg=None, distance_m=None)
        alike = self._fit_to_fight(words, world, placed=False, bare=bare)
        alike = [i for i in alike if str(i["id"]) in hers]
        if not set(hers) <= {str(i["id"]) for i in self._fit_to_fight("the sail", world)}:
            return None
        if said.quarter or said.bearing_deg is not None or said.distance_m:
            now = {str(i["id"]) for i in self._fit_to_fight(words, world)}
            then = [i for i in alike if _answers_line(said, hers[str(i["id"])])]
            alike = then if len(then) == 1 else [i for i in alike if str(i["id"]) in now]
        alike = _ranked(alike, said.rank, lambda i: i["judged_m"])
        return alike[0] if len(alike) == 1 else None

    def _her_line_alone(
        self, words: str, world: Any, answer: list[dict[str, Any]]
    ) -> dict[str, Any] | None:
        """The sail whose whole line this is now, her quarter, her bearing and her distance, where
        she alone answers to it and no other sail it may be had the same line in the last minutes
        (`_keep_lines`): that one's order is for her, and a friend may have come to lie there."""
        said = read_sail_words(words)
        if said is None or len(answer) != 1 or not _whole_line(said):
            return None
        others = self._were_said(words, world, now_too=True)
        return answer[0] if all(str(i["id"]) == str(answer[0]["id"]) for i in others) else None

    def _her_line_now(self, words: str, world: Any, answer: list[dict[str, Any]]) -> bool:
        """Whether the words are the whole line of the one sail in sight that answers, and were not
        that of a ship shut in behind the land as she was last seen: then she is meant, whatever
        was lost on the same bearing (the play reader, 1 January 2027)."""
        said, heading = read_sail_words(words), _heading_deg(world, self)
        if said is None or self._her_line_alone(words, world, answer) is None:
            return False
        lost = self.shut_in_named(world, words)
        return not any(_answers_line(said, _line_of(s, heading)) for s in lost)

    def _known_ours(self, world: Any, item: dict[str, Any]) -> bool:
        """Whether the deck knows a sail for one of ours (`surely_ours`), whatever she shows."""
        vessels = getattr(world, "vessels", None)
        v = vessels.get(str(item["id"])) if vessels is not None else None
        return bool(self.surely_ours(world, v))

    def _call_for(self, item: dict[str, Any], world: Any) -> str:
        """Words that name a sail for the guns and the boarders, tried by `_meant` itself before
        they are offered: as ours, by her colours, as the nearer or the farther of those that show
        them, by the name she gave, or by her line; "" where none of them has her alone."""
        vessels = getattr(world, "vessels", None)
        v = vessels.get(str(item["id"])) if vessels is not None else None
        name = str(getattr(v, "name", "") or "").removeprefix("the ").removeprefix("The ")
        ours = _ours(world, v, _deck_id(world))
        kind = str(item.get("known") or "a sail").split(";")[0].split(",")[0]
        kind = kind.removeprefix("a ").removeprefix("an ")
        shown, nations = item.get("nation"), getattr(world, "nations", None)
        given = self.ident_name(f"sail:{item['id']}")
        question, calls = self._question(world), []
        if ours:
            calls.append(f"our {'consort' if 'consort' in ours else 'prize'} the {name}")
        flying = nations.get(str(shown)).adjective + " " if shown and nations is not None else ""
        if flying:
            calls.append(f"the {flying}{kind}")
        ranks = ("nearer", "farther", "second nearest")
        calls += [f"the {r} {flying}{kind}" for r in ranks]
        if given:
            calls.append(f"the {given.removeprefix('the ').removeprefix('The ')}")
        calls.append(
            f"the {kind} {item['relative']}, bearing {item['bearing']}, distant {item['estimate']}"
        )
        calls += [f"the {r} {kind}" for r in ranks]
        # first as if nothing had been asked, so that the words serve whenever they are given
        for asked in (None, question) if question is not None else (None,):
            for call in calls:
                rule, sails = self._meant(call, world, None, asked)
                if rule == SHE and [str(i["id"]) for i in sails] == [str(item["id"])]:
                    return call
        return ""

    def _of_our_side(self, world: Any, item: dict[str, Any]) -> bool:
        """Whether a sail is one of ours to the deck, or shows our own colours."""
        vessels = getattr(world, "vessels", None)
        v = vessels.get(str(item["id"])) if vessels is not None else None
        ports = getattr(world, "dealings", None)
        own = str(getattr(ports, "ship_nation", "") or "")
        return bool(self.surely_ours(world, v)) or (bool(own) and item.get("nation") == own)

    def _named_a_friend(self, words: str, item: dict[str, Any], world: Any) -> bool:
        """Whether the words name a friend for what she is: by the colours she shows, by her name,
        or as ours ('our consort the Active')."""
        said = read_sail_words(words)
        if said is None:
            return False
        shown = str(item.get("nation") or "")
        nations = getattr(world, "nations", None)
        hers = _kind_tokens(nations.get(shown).adjective.lower()) if shown and nations else ()
        by_colours = bool(hers) and all(w in said.kind for w in hers)
        vessels = getattr(world, "vessels", None)
        v = vessels.get(str(item["id"])) if vessels is not None else None
        if said.ours or self.surely_ours(world, v):
            return said.ours  # one of ours is meant only where she is called so
        return by_colours or bool(self._so_called(words, world, True))

    def _a_friend_alone(self, words: str, item: dict[str, Any], world: Any) -> str:
        """What is said in the order's place where a friend alone answers to the words."""
        call = self._call_for(item, world)
        end = f": say {call!r} if you mean her" if call else ""
        return (
            f"Only a friend answers to {quoted_words(words)!r}: {self.told_apart(item, world)}. "
            f"The order is not given{end}."
        )

    def _were_said(self, words: str, world: Any, now_too: bool = False) -> list[dict[str, Any]]:
        """The sails in sight that may be fought whose line these words were within the last
        minutes (`_keep_lines`), every clause of them, where they are no sail's line now; [] for
        words that say nothing of where she is."""
        said = read_sail_words(words)
        if said is None or not (said.quarter or said.bearing_deg is not None or said.distance_m):
            return []
        heading = _heading_deg(world, self)
        bare = replace(said, rank=None, quarter=None, bearing_deg=None, distance_m=None)
        alike = self._fit_to_fight(words, world, placed=False, bare=bare)
        sails = {str(i["id"]): self.sail_of(i["id"]) for i in alike}
        now = (s for s in sails.values() if s is not None and not now_too)
        if any(_answers_line(said, _line_of(s, heading)) for s in now):
            return []
        kept = self.__dict__.get("_lines") or {}
        return [
            i
            for i in alike
            if any(_answers_line(said, line) for _tick, *line in kept.get(f"sail:{i['id']}", ()))
        ]

    def _keep_lines(self, world: Any) -> None:
        """Each sail's line as he would say it now, kept `LINES_KEPT` looks (a look a minute), for
        an order given by the words of a minute or two ago (`_were_said`)."""
        heading, tick = _heading_deg(world, self), int(world.clock.tick)
        kept = self.__dict__.get("_lines") or {}
        now = {s.feature.id: s for s in self.sightings if s.seen_as == "sail"}
        self._lines = {
            fid: [*kept.get(fid, ()), (tick, *_line_of(s, heading))][-LINES_KEPT:]
            for fid, s in now.items()
        }

    def _which(self, asked: list[dict[str, Any]], why: str, world: Any, again: bool = False) -> str:
        """The question that is asked in an order's place, each sail as she can be told; `again`,
        where it has just been asked, with the words that name each."""
        named = [self.told_apart(i, world) for i in asked]
        count = {2: "Two", 3: "Three", 4: "Four"}.get(len(asked), "Several")
        by = "the nearer or the farther" if len(asked) == 2 else "the nearest or the second nearest"
        # asked for by what does tell them apart: two may show one nation's colours, or lie on one
        # bearing at one distance by the lookout's judgement, and be told by the nearer alone
        told = {
            "her colours": [i.get("nation") or "" for i in asked],
            "her bearing": [(i["relative"], i["bearing"]) for i in asked],
            "her distance": [i["estimate"] for i in asked],
        }
        ways = [way for way, of in told.items() if len(set(of)) == len(of)]
        listed = " or ".join(filter(None, [", ".join(ways[:-1]), *ways[-1:]]))
        how = f"say which, by {listed}, or as {by}" if ways else f"say which, as {by}"
        calls = [self._call_for(i, world) for i in asked] if again else []
        if calls and all(calls):
            how = f"say {', '.join(map(repr, calls[:-1]))} or {calls[-1]!r}"
        return (
            f"{count} sail {why}: {'; '.join(named[:-1])}; and {named[-1]}. The order is given for "
            f"none of them: {how}."
        )

    def sail_of(self, vessel_id: Any) -> Sighting | None:
        """The sail in sight that a vessel is, or None."""
        vid = str(vessel_id or "")
        mine = (s for s in self.sightings if s.seen_as == "sail" and str(s.feature.modern) == vid)
        return next(mine, None) if vid else None

    def her_to_fight(self, world: Any, engaged: Any = None) -> tuple[str, Sighting | None]:
        """ "Her", where an order for the boarders names no sail, as `meant` answers: the ship the
        guns are laid on (`engaged`, her id), unless another may be meant as well (`_rivals`), when
        it is asked; with none, the chase in hand; with none, the rule
        for words that answer to every sail in sight: the nearest, if she is an enemy and every
        other is more than `FAR_BEYOND` times as far off, and else it is asked which; none where
        no enemy is made out. Never one that has struck, nor, but for the ship engaged, one known
        for a friend (`_no_enemy`). The helm went over for the
        nearest stranger, a friend, with the guns on the enemy (carried fault 565)."""
        from freesail.world import relations as R

        def unstruck(s: Sighting | None) -> bool:
            v = None if s is None else R.ship_of(world, str(s.feature.modern))
            return s is not None and not (v is not None and R._struck(v))

        sail = self.sail_of(engaged)
        if unstruck(sail):
            afloat = self._fit_to_fight("the sail", world)
            mark = next((i for i in afloat if str(i["id"]) == str(engaged)), None)
            rivals = self._rivals(mark, afloat, world) if mark is not None else []
            if rivals:
                return self._ask(rivals, "may be meant by 'her'", world), None
            return "", sail
        if behind := self._the_chase_behind(world, None):
            return f"{_head(behind)}.", None
        heading = math.radians(_heading_deg(world, self) or 0.0)
        found, in_hand = [], []
        chased = getattr(self, "_chases", None) or {}
        knows = getattr(getattr(world, "captain", None), "_known_enemy", None)
        for i in self.strangers(world, heading).get("items") or []:
            s = self.sail_of(i["id"])
            if not unstruck(s) or self.surely_ours(world, self._vessel(world, s)):
                continue
            i = i | {"judged_m": float(s.judged_m), "sail": s}
            if s.feature.id in chased and not (callable(knows) and knows(i) is False):
                in_hand.append(i)  # he gave chase to her himself, whatever colours she shows
            if not self._no_enemy(world, i):
                found.append(i)
        if in_hand:
            return "", max(in_hand, key=lambda i: chased[i["sail"].feature.id][0])["sail"]
        found.sort(key=lambda i: i["judged_m"])
        if not any(self._an_enemy(world, i) for i in found):
            return "", None
        close = [i for i in found if i["judged_m"] <= FAR_BEYOND * found[0]["judged_m"]]
        if len(close) == 1 and not self._an_enemy(world, close[0]):
            close = found
        if len(close) > 1:
            return self._ask(close, "may be meant by 'her'", world), None
        return "", found[0]["sail"]

    def _fit_to_fight(
        self, words: str, world: Any, placed: bool = True, bare: SailWords | None = None
    ) -> list[dict[str, Any]]:
        """The sails in sight the words answer to that have not struck, as `strangers` lists
        them, the nearest by the lookout's judgement first; not `placed`, to the words but for
        where they have her: the quarter, which a fight changes soonest, the bearing and the
        distance. `bare`, the words already so."""
        from freesail.world import relations as R

        heading = math.radians(_heading_deg(world, self) or 0.0)
        items = {str(i["id"]): i for i in self.strangers(world, heading).get("items") or []}
        said = read_sail_words(words)
        rank = (bare or said).rank if said is not None else None
        sails = [s for s in self.sightings if s.seen_as == "sail"]
        if said is None or self._so_called(words, world, True):
            found = self.sails_named(words, world, True)
        else:  # the nearer of those that may be fought, and not of them all
            said = replace(said, rank=None)
            if not placed:
                said = bare or replace(said, quarter=None, bearing_deg=None, distance_m=None)
            found = self.narrowed(sails, said, world)
        out = []
        for s in found:
            vid = str(s.feature.modern)
            v = R.ship_of(world, vid)
            if vid in items and not (v is not None and R._struck(v)):
                out.append(items[vid] | {"judged_m": float(s.judged_m)})
        return _ranked(sorted(out, key=lambda i: i["judged_m"]), rank, lambda i: i["judged_m"])

    def _an_enemy(self, world: Any, item: dict[str, Any]) -> bool:
        """Whether the deck has a sail for an enemy: by her shot, the private signal or the hail,
        or by colours at war with our own; one that shows none is no more than a stranger."""
        knows = getattr(getattr(world, "captain", None), "_known_enemy", None)
        enemy = knows(item) if callable(knows) else None
        if enemy is not None or self._no_enemy(world, item):
            return bool(enemy)
        return bool(item.get("nation"))

    def _no_enemy(self, world: Any, item: dict[str, Any]) -> bool:
        """Whether the deck knows a sail for ours or for a friend, or sees on her the colours of a
        nation that is not at war with our own; not one that it knows for an enemy under them, by
        her shot, the private signal or the hail (`Captain._known_enemy`)."""
        vessels = getattr(world, "vessels", None)
        v = vessels.get(str(item["id"])) if vessels is not None else None
        if self.surely_ours(world, v):
            return True
        knows = getattr(getattr(world, "captain", None), "_known_enemy", None)
        enemy = knows(item) if callable(knows) else None
        if enemy is not None:
            return not enemy
        own = getattr(getattr(world, "dealings", None), "ship_nation", None)
        nations = getattr(world, "nations", None)
        shown = item.get("nation")
        return bool(shown and own and nations and not nations.at_war(str(shown), str(own)))

    def told_apart(self, item: dict[str, Any], world: Any) -> str:
        """A sail in sight (an item of `strangers`) in words that tell her from another: her name
        where the deck has it, or her kind; where she lies, how far off, and her colours."""
        kind = str(item.get("known") or "a sail").split(";")[0].split(",")[0]
        name = self.ident_name(f"sail:{item['id']}")
        who = f"the {name.removeprefix('the ').removeprefix('The ')}, {kind}" if name else kind
        return f"{who}, {self.where_and_whose(item, world)}"

    def where_and_whose(self, item: dict[str, Any], world: Any) -> str:
        """Where she lies, how far off and whose she is: 'on the starboard bow, bearing NNE,
        distant four cables, under French colours'."""
        said = f"{item['relative']}, bearing {item['bearing']}, distant {item['estimate']}"
        vessels = getattr(world, "vessels", None)
        v = vessels.get(str(item["id"])) if vessels is not None else None
        ours = _ours(world, v, _deck_id(world))
        if ours:
            return f"{said}, {ours}"
        shown, nations = item.get("nation"), getattr(world, "nations", None)
        if not shown or nations is None:
            return f"{said}, her colours not made out"
        return f"{said}, under {nations.get(str(shown)).adjective} colours"

    # -- the readings -------------------------------------------------------------------

    def reading(self, heading_rad: float) -> dict[str, Any]:
        """`what is in sight`: the last look's sightings with the lookout's words, the
        dangers first and never cut off, then the lights, the land and the marks nearest
        first; or nothing in sight. Near the chart's edge the words say the chart ends."""
        ordered = sorted(self.sightings, key=lambda s: (_ORDER.get(s.seen_as, 9), s.distance_m))
        items = []
        for s in ordered:
            words = self.words(s, heading_rad).rstrip(".")
            name = self.ident_name(s.feature.id) if s.seen_as == "sail" else ""
            if name:
                # the sail the deck knows by name, named (package 95)
                words = "Sail ho! " + _head(named_words(name, words.removeprefix("Sail ho! ")))
            items.append(self._data(s, heading_rad) | {"words": words})
        dangers = [i for i in items if i["seen_as"] == "danger"]
        rest = [i for i in items if i["seen_as"] != "danger"]
        shown = dangers + rest[: max(0, READING_MAX - len(dangers))]
        named = [lead_words(i["words"]) for i in shown]
        more = len(items) - len(named)
        if more > 0:
            named.append(f"and {more} more in sight")
        words = "; ".join(named) or "nothing in sight"
        if self._edge_said:
            words += "; the chart ends here"
        return {"count": len(items), "words": words, "items": items}

    def sail(self, heading_rad: float, world: Any = None) -> dict[str, Any]:
        """`a sail in sight` (package 35; the row the registry held absent since M4): in
        sight or not, with the nearest sail and the lookout's words for each; the course
        she stands once her rig is made out (package 56, the owner's note 5 at gate 6c:
        "a brig on the larboard quarter, bearing WSW, standing to the eastward")."""
        sails = sorted(
            (s for s in self.sightings if s.seen_as == "sail"), key=lambda s: s.distance_m
        )
        items = []
        for s in sails:
            words = self.words(s, heading_rad).removeprefix("Sail ho! ").rstrip(".")
            v = self._vessel(world, s) if world is not None else None
            if v is not None and self._sail_said.get(s.feature.id, 0) >= 1:
                words += f", {v.course_words()}"
            words = named_words(self.ident_name(s.feature.id), words)  # package 95
            items.append(self._data(s, heading_rad) | {"words": words})
        if not items:
            return {"in_sight": False, "words": "not in sight", "count": 0, "items": []}
        words = "in sight: " + items[0]["words"]
        if len(items) > 1:
            words += f", and {len(items) - 1} more"
        return {
            "in_sight": True,
            "words": words,
            "count": len(items),
            "items": items,
            "nearest": items[0],
        }

    def land(self, heading_rad: float) -> dict[str, Any]:
        """`the land`: in sight or not, with the nearest land or light sighted: the
        nearest of the chart's own when one is in sight (a headland, a mark, a light, as
        it always was), the shore itself when it alone is; `the nearest land` is the
        shore's own reading (package 37d)."""
        # the land: the shore, its marks and its lights; a rock in sight is a danger, not land
        land = [s for s in self.sightings if s.seen_as in ("land", "light", "mark")]
        if not land:
            return {"in_sight": False, "words": "not in sight", "nearest": None}
        charted = [s for s in land if s.feature.id != SHORE_ID]
        nearest = min(charted or land, key=lambda s: s.distance_m)
        return {
            "in_sight": True,
            "words": "in sight",
            "nearest": self._data(nearest, heading_rad)
            | {"words": self.words(nearest, heading_rad).rstrip(".")},
        }


# ---------------------------------------------------------------------------
# The sail by her name (package 95; docs/design/Design-SailByName.md): the words an order
# names a sail by, read as the lookout's own line backwards
# ---------------------------------------------------------------------------

# The resolver's switch, for the proof by toggle that the recorded passages name their sails
# as before (truth 7-399): off, every order and reading names a sail as it did before it.
SAIL_BY_NAME = True

# The lookout says a bearing to the nearest point: a sail answers within a point and a half
# of it (the half point of his rounding and a point of swing between his words and the
# order); his distance is an estimate to the cable, the mile or the league: a sail answers
# within half and twice it; his quarter is widened a point each side (a sail on the edge of
# the bow when he spoke may be abeam by the order).
BEARING_SLACK_DEG = 1.5 * units.rad_to_deg(units.POINT)
DISTANCE_SLACK = 2.0
QUARTER_SLACK_POINTS = 1.0
# Of the sails that an order for the guns or the boarders answers to, one this many times as far
# off as the nearest is not the one meant (judgement: a frigate at four cables and a brig at a
# mile are no two that a captain confuses; at four and six he may)
FAR_BEYOND = 2.0
# How many of his looks, one a minute, a sail's line is kept for the words of an order (judgement:
# an order is given by a line read two or three minutes ago, and by five a fight has changed)
LINES_KEPT = 5
# What `Lookout._meant` rules of an order's words: the sail is meant; it is asked which; or a friend
# alone answers, and is not taken
SHE, ASK, A_FRIEND = "she", "ask", "a friend"
_MIDDLE_LINE = ("ahead", "astern")  # the quarters that have no side

# The words that name no particular sail: with no clause, the nearest; with one, the sail
# the clause gives.
_ANY_SAIL = frozenset({"", "sail", "stranger", "chase", "vessel", "ship", "her", "strange sail"})
# The words of a kind said that are no part of it.
_KIND_STOP = frozenset({"the", "a", "an", "of", "to", "her", "with", "and", "is", "that", "which"})
_SIDE = r"(?P<side>starboard|larboard|port)"
_QUARTER_FORMS = (
    re.compile(
        r"\b(?:on\s+(?:the\s+|our\s+|her\s+)?)?" + _SIDE + r"\s+(?P<part>bow|quarter|beam)\b"
    ),
    re.compile(r"\bon\s+the\s+(?P<part>bow|quarter|beam)\b"),
    re.compile(r"\b(?P<part>abeam)(?:\s+to\s+" + _SIDE + r")?\b"),
    re.compile(r"\b(?:right\s+|dead\s+|on\s+the\s+)?(?P<part>ahead|astern)\b"),
)
_UNITS_M = {
    "cable": units.CABLE,
    "cables": units.CABLE,
    "mile": units.NAUTICAL_MILE,
    "miles": units.NAUTICAL_MILE,
    "league": 3.0 * units.NAUTICAL_MILE,
    "leagues": 3.0 * units.NAUTICAL_MILE,
}
_BEARING_FORM = re.compile(r"\bbearing\s+(?P<rest>.+)$")
# a sail to leeward or to windward of us (the lead's nudge 290: what a person says of a sail
# he sees, 'the sail to leeward'): on the side of us the wind blows toward, or from
_WARD_FORM = re.compile(r"\b(?:to\s+|on\s+the\s+)?(?P<ward>leeward|windward)\b")


@dataclass(frozen=True)
class SailWords:
    """The words naming a sail, read: the name said (the words that are no clause, which
    may be her name), the kind's words, and each clause said or None."""

    name: str
    kind: tuple[str, ...]
    quarter: tuple[str, str | None] | None = None  # (ahead|bow|beam|quarter|astern, side)
    bearing_deg: float | None = None
    distance_m: float | None = None
    ward: str | None = None  # 'leeward' or 'windward' of us
    ours: bool = False  # 'our consort', 'our prize': one of ours is meant
    rank: int | None = None  # of those that answer to the rest, by distance: 0 the nearer

    @property
    def placed(self) -> bool:
        """Whether the words say where she is, and not what or who she is alone."""
        clauses = (self.quarter, self.bearing_deg, self.distance_m, self.ward)
        return any(clause is not None for clause in clauses)


# which of several alike, by how far off the lookout judges them (carried fault 565: two enemies
# alike in every word of his could be fought by no words at all); -1 the last
RANKS = {
    "nearer": 0,
    "nearest": 0,
    "second nearest": 1,
    "third nearest": 2,
    "fourth nearest": 3,
    "fifth nearest": 4,
    "farther": -1,
    "farthest": -1,
    "further": -1,
    "furthest": -1,
}
_OURS_FORM = re.compile(r"^our (?:own )?(?:consorts?|prize|ship)\b(?:\s+the\b)?\s*")
_RANK_FORM = re.compile(
    rf"^(?P<rank>{'|'.join(sorted(RANKS, key=len, reverse=True))})\b"
    r"(?:\s+(?:one|of (?:the )?(?:two|three|four|them|those)))?\s*"
)


def read_sail_words(words: str) -> SailWords | None:
    """The words an order names a sail by, read as the lookout says her ('the brig on the
    larboard quarter, bearing NE by N, distant a mile'), commas or none, the clauses in any
    order, and 'the nearer' or 'the farther' of them before the kind; None for no words."""
    text = " ".join(str(words or "").lower().replace("’", "'").translate(_PUNCTUATION).split())
    if not text:
        return None
    quarter: tuple[str, str | None] | None = None
    for form in _QUARTER_FORMS:
        m = form.search(text)
        if m is not None:
            part = "beam" if m.group("part") == "abeam" else m.group("part")
            side = m.groupdict().get("side")
            quarter = (part, "larboard" if side == "port" else side)
            text = _cut(text, m)
            break
    ward: str | None = None
    m = _WARD_FORM.search(text)
    if m is not None:
        ward = m.group("ward")
        text = _cut(text, m)
    distance_m, text = _distance_said(text)
    bearing_deg: float | None = None
    m = _BEARING_FORM.search(text)
    if m is not None:
        rest = m.group("rest").split()
        for n in range(min(6, len(rest)), 0, -1):
            point = units.parse_compass_point(" ".join(rest[:n]))
            if point is not None:
                bearing_deg = units.rad_to_deg(point)
                text = (text[: m.start()] + " " + " ".join(rest[n:])).strip()
                break
    words_left = text.split()
    while words_left and words_left[0] in ("the", "a", "an", "to", "at", "for"):
        words_left = words_left[1:]
    while words_left and words_left[-1] in ("and", "the", "a", "an", "which", "that", "is"):
        words_left = words_left[:-1]
    left = " ".join(words_left)
    m = _OURS_FORM.match(left)
    ours = m is not None
    left = left[m.end() :] if m is not None else left
    m = _RANK_FORM.match(left)
    rank = RANKS[m.group("rank")] if m is not None else None
    left = left[m.end() :] if m is not None else left
    kind: tuple[str, ...] = () if left in _ANY_SAIL else tuple(_kind_tokens(left))
    return SailWords(
        ours=ours,
        rank=rank,
        name="" if left in _ANY_SAIL else left,
        kind=kind,
        quarter=quarter,
        bearing_deg=bearing_deg,
        distance_m=distance_m,
        ward=ward,
    )


def _on_ward(world: Any, bearing_deg: float, ward: str) -> bool:
    """Whether a sail at this bearing from us lies to leeward (the wind blowing from us toward
    her, her bearing within eight points of the wind's way) or to windward (within eight
    points of where it blows from); a sail on the wind's beam line is neither. With no wind
    read, every sail answers."""
    wind = getattr(world, "wind", None)
    if wind is None:
        return True
    wind_from = math.degrees(float(getattr(wind, "direction_from", 0.0) or 0.0)) % 360.0
    off = abs(_wrap_deg(bearing_deg - wind_from))
    return off > 90.0 if ward == "leeward" else off < 90.0


def _reply_due(
    world: Any, item: Any, own: str, books: Any, tick: int
) -> tuple[Severity, str, str, dict[str, Any]] | None:
    """A challenge made to us in our own service's form, where we hold the table (package 136,
    line 6; the owner's note 13: the player's log said only that the signal was made): the reply
    due by the challenger's wait from her flags' breaking out, and what her service makes of
    silence under the colours this ship shows her (`_colours_to_her`). Urgent, so that a held
    station wakes (the owner's note 15: a false-alarm wake is better than a slept-through event).
    A challenge in another service's form has no line (the lead's item 5 of 11 December,
    14:28)."""
    from datetime import timedelta

    from freesail.world import signals as S

    if item.kind != "signal.private":
        return None
    h = item.hoist
    if h.to is not None and str(h.to) != str(own):
        return None
    table = S.table_of(world)
    if table is None:
        return None
    if S._norm_words(h.shown) != S._norm_words(table.challenge(S.light_now(world))):
        # a challenge not of her own service (the lead's item 5 of 11 December, 14:28): her
        # table has no reply to it, and what its maker makes of silence is not her service's rule
        return None
    due = int(h.breaks_out) + int(books.answer_wait_s)
    when = world.clock.ship_time + timedelta(seconds=due - tick)
    under = _colours_to_her(world, own)
    if under == "enemy":
        # her service's rule for silence under an enemy's colours (`signalling._judge_challenges`)
        rule = (
            "under the colours we show, an enemy's to her, a ship that makes none is taken for "
            "an enemy"
        )
    elif under == "neutral":
        rule = (
            "under the colours we show, a neutral's to her, a ship that makes none is a stranger "
            "to be spoken"
        )
    else:
        rule = (
            "a man of war that makes none is held in doubt by her, and she will clear for action "
            "and close to hail us"
        )
    text = (
        f"The private signal is made to us: our reply is due by {when.strftime('%H:%M')}; {rule}."
    )
    return (
        Severity.URGENT,
        "signal.private_due",
        text,
        {"id": item.data.get("id"), "due_tick": due, "under": under},
    )


def _colours_to_her(world: Any, own: str) -> str:
    """What the colours this ship shows are to the challenger (the lead's item 5 of 11 December,
    14:28: the reply-due line worded by the challenger's side, whose rule for silence reads the
    colours it sees, `signalling._judge_challenges`). The challenge is in our own service's form
    (`_reply_due`), so the side the deck can tell her of is our own nation's, whatever she truly
    is: "own" (our colours, or none read: a man of war's silence held in doubt), "enemy" (the
    colours of a nation at war with ours) or "neutral"."""
    from freesail.world import signals as S

    shown = S.colours_of(world.ship).shown_nation
    root = getattr(world, "parent", None) or world
    sea = getattr(root, "vessels", None)
    me = sea.get(own) if sea is not None and hasattr(sea, "get") and own else None
    ours = str(getattr(me, "nation", "") or "") or S.own_nation(world)
    if not shown or shown == ours:
        return "own"
    nations = getattr(root, "nations", None)
    if nations is not None and nations.at_war(shown, ours):
        return "enemy"
    return "neutral"


def without_quarter(words: str) -> str:
    """The words with the quarter said cut out ('the sixty-four on the larboard bow' to 'the
    sixty-four'), so that a side word in a quarter is not read as a side of the guns (package
    136, the owner's note 22)."""
    text = " ".join(str(words or "").lower().split())
    for form in _QUARTER_FORMS:
        m = form.search(text)
        if m is not None:
            return _cut(text, m)
    return text


def _distance_said(text: str) -> tuple[float | None, str]:
    """The distance said in the words ('distant a mile', 'distant about four cables', 'two
    leagues off', 'at half a mile off'), in metres, and the words without it."""
    from freesail.orders import numbers

    tokens = text.split()
    for i, unit in enumerate(tokens):
        if unit not in _UNITS_M:
            continue
        for j in range(max(0, i - 4), i):
            n = numbers.read_all(tokens[j:i])
            if n is None or n <= 0:
                continue
            lead = j
            while lead > 0 and tokens[lead - 1] in ("about", "some", "at"):
                lead -= 1
            if lead > 0 and tokens[lead - 1] == "distant":
                cut = (lead - 1, i + 1)
            elif i + 1 < len(tokens) and tokens[i + 1] == "off":
                cut = (lead, i + 2)
            else:
                break
            rest = tokens[: cut[0]] + tokens[cut[1] :]
            return n * _UNITS_M[unit], " ".join(rest)
    return None, text


_PUNCTUATION = str.maketrans({c: " " for c in ',;:.!?"()'})


def _cut(text: str, m: re.Match[str]) -> str:
    return " ".join((text[: m.start()] + " " + text[m.end() :]).split())


def _kind_tokens(text: str) -> list[str]:
    """The words of a kind, as the made-out words are compared: the hyphens parted, the
    period's spellings brought to one ('merchantman' to 'merchant', 'man of war' and 'ship
    of war' to 'of war'), the accents and the apostrophes as a name's (a chasse-marée, a King's
    tartane), the small words dropped."""
    low = " ".join(str(text or "").lower().replace("-", " ").split())
    for a, b in (
        ("men of war", "war"),
        ("man of war", "war"),
        ("ship of war", "war"),
        ("merchantmen", "merchant"),
        ("merchantman", "merchant"),
        ("ship of the line", "line"),
        ("line of battle ship", "line"),
    ):
        low = low.replace(a, b)
    return [w for w in name_words(low) if w not in _KIND_STOP]


def _wrap_deg(d: float) -> float:
    return (d + 180.0) % 360.0 - 180.0


def _line_of(s: Sighting, heading: float | None) -> tuple[str, int, str]:
    """Where the lookout says a sail is: the quarter, the point she bears on, how far off."""
    relative = "" if heading is None else relative_words(math.radians(s.bearing_deg - heading))
    return (
        relative,
        units.nearest_point_index(math.radians(s.bearing_deg)),
        estimate_words(s.judged_m),
    )


def _whole_line(said: SailWords) -> bool:
    """Whether the words have all that the lookout says of where a sail is."""
    return bool(said.quarter and said.bearing_deg is not None and said.distance_m)


def _answers_line(said: SailWords, line: Sequence[Any]) -> bool:
    """Whether a sail's line (`_line_of`) has every clause said of where she is: her quarter, her
    bearing and her distance."""
    relative, point, judged = line
    if said.quarter is not None:
        part, side = said.quarter
        if ("abeam" if part == "beam" else part) not in relative:
            return False
        if side is not None and side not in relative and part not in _MIDDLE_LINE:
            return False
    if said.bearing_deg is not None:
        if point != units.nearest_point_index(math.radians(said.bearing_deg)):
            return False
    return said.distance_m is None or judged == estimate_words(said.distance_m)


def _asker(world: Any) -> str:
    """Who gives the order in hand (`World.submit`), "" where it is nobody's."""
    from freesail.core.world import ORDER_ACTOR

    extra = getattr(getattr(world, "ship", None), "extra", None)
    return str(extra.get(ORDER_ACTOR) or "") if isinstance(extra, dict) else ""


def _ranked(pool: list[Any], rank: int | None, far: Any = None) -> list[Any]:
    """The one of `pool` that 'the nearer', 'the second nearest' or 'the farther' is, by the
    lookout's judgement (`far`, of an item, where they are no sightings); all of it where no such
    word was said, and none where it has not so many."""
    if rank is None:
        return pool
    near = sorted(pool, key=far or (lambda s: s.judged_m))
    return near[rank:][:1]


def _as_judged(world: Any) -> Callable[[Sighting], float]:
    """How near a sail is, for an order that names one of several: by the lookout's own estimate,
    which is all that the deck knows of it and what he says of her, and never the true distance
    (carried fault 565: the boarders went by the one and the guns by the other). The rules
    captain's own reading of his lookout, which hands no world, is as it was."""
    return (lambda s: s.judged_m) if world else (lambda s: s.distance_m)


def _heading_deg(world: Any, lookout: Any) -> float | None:
    ship = getattr(world, "ship", None) if world is not None else None
    heading = getattr(ship, "heading", None)
    return None if heading is None else units.rad_to_deg(float(heading))


def _in_quarter(relative_deg: float, quarter: tuple[str, str | None]) -> bool:
    """Whether a sail at this bearing from the ship's head answers to the quarter said
    (`relative_words`' sectors, each widened `QUARTER_SLACK_POINTS` either way)."""
    rel = _wrap_deg(relative_deg) / units.rad_to_deg(units.POINT)
    a = abs(rel)
    side = "starboard" if rel >= 0 else "larboard"
    part, said_side = quarter
    k = QUARTER_SLACK_POINTS
    sectors = {
        "ahead": (0.0, 1.0),
        "bow": (1.0, 6.0),
        "beam": (6.0, 10.0),
        "quarter": (10.0, 15.0),
        "astern": (15.0, 16.0),
    }
    lo, hi = sectors[part]
    if not (lo - k <= a <= hi + k):
        return False
    # a side said holds off the line ahead and astern, where the sides meet
    return said_side is None or side == said_side or a < k or a > 16.0 - k


# The hails a look reads for a sail's name: those since the last look, a minute ago.
LOOK_WINDOW_S = 60


def _own_vessel_id(world: Any) -> str:
    try:
        from freesail.world.signals import own_id

        return str(own_id(world))
    except Exception:  # noqa: BLE001 - a world with no sea
        return ""


def _name_in(words: str, vessel: Any) -> str:
    """The name a sail gives in her words: her own, or the name a liar of the hail's table
    gives under the flag she shows; '' when none is said."""
    low = f" {' '.join(str(words or '').lower().split())} "
    own = str(getattr(vessel, "name", "") or "").removeprefix("the ").removeprefix("The ")
    if own and re.search(rf"\b{re.escape(own.lower())}\b", low):
        return own
    from freesail.world.hail import _table

    for names in (_table().get("lies") or {}).values():
        for n in names or ():
            if re.search(rf"\b{re.escape(str(n).lower())}\b", low):
                return str(n)
    return ""


def _consort(world: Any, vessel: Any, own: str) -> bool:
    """Whether the sail is a consort of ours: of our squadron, or under our orders."""
    if own and str(getattr(vessel, "under_orders_of", "") or "") == own:
        return True
    sets = getattr(world, "squadrons", None)
    if sets is None or not own or not hasattr(sets, "of"):
        return False
    ours, hers = sets.of(own), sets.of(str(vessel.id))
    return ours is not None and ours is hers


def _deck_id(world: Any) -> str:
    """The id of the hull whose deck the world is read at."""
    return str(getattr(getattr(world, "own", None), "id", "") or "")


def _our_prize(vessel: Any, own: str) -> bool:
    """Whether she is a prize of this ship's, by her record: her papers are aboard, and her
    name is had of them."""
    from freesail.world import prizes as P

    rec = P.record_of(vessel) if own and P.is_prize(vessel) else None
    return rec is not None and str(rec.get("captor") or "") == own


def _ours(world: Any, vessel: Any, own: str) -> str:
    """What a ship that is surely ours is to the hull `own`: a ship given the player's person, a
    prize of hers, a consort; '' for any other, a friend by the private signal among them."""
    if vessel is None or getattr(vessel, "done", False):
        return ""
    if _given_the_player(world, vessel, own):
        return "your own ship"
    if _our_prize(vessel, own):
        return "our own prize"
    return "our own consort" if _consort(world, vessel, own) else ""


def quoted_words(words: str) -> str:
    """The words a refusal quotes for a sail nothing in sight answers to, in one form whatever
    order named her and however (carried fault 127, the lead's nudge 290): lower case, a
    hyphen or an apostrophe a space, the article off the front; so that the door's refusal of
    a name the deck has not had and the game's of a name nothing answers to read alike."""
    text = str(words or "").strip().strip('"').replace("\u2019", "'")
    w = " ".join(text.lower().replace("-", " ").replace("'", " ").split())
    for article in ("the ", "a ", "an "):
        if w.startswith(article):
            return w[len(article) :].strip()
    return w


def name_had(world: Any, vessel: Any, own: str) -> bool:
    """Whether the deck of the hull `own` (the World read at that hull) has her name, by the
    lookout's own rule (package 95; carried fault 127's door and the boats' words read it
    alike): her lookout knows her by it while she is in sight (a hail, the private signal
    answered right, a consort's pendant: `Lookout._identify`), or the words made out of her
    say it (a pilot's cutter made out is her port's), or it is had for certain (`name_sure`).
    What a sail is made out to be, and her colours, never give her name
    (ships.MADE_OUT_NM: what she is and whose)."""
    name = str(getattr(vessel, "name", "") or "")
    if not name:
        return False
    look = getattr(world, "lookout", None)
    fid = f"sail:{vessel.id}"
    if look is not None and look.ident_name(fid) == name:
        return True
    known = str((getattr(look, "_sail_known", None) or {}).get(fid) or "")
    if re.search(rf"(?<![\w]){re.escape(name.lower())}(?![\w])", known.lower()):
        return True  # a word of what is made out (the Ant is not in "a merchant brig")
    return name_sure(world, vessel, own)


def name_sure(world: Any, vessel: Any, own: str) -> bool:
    """Whether the deck of the hull `own` has her name for certain, and not by her own word: a
    ship given the player in play (the appointment names her), a prize of this ship's (her
    papers do), a consort (of her squadron, or under her orders), or a friend who answered the
    private signal right. A name hailed across the water may be a liar's, and the deck cannot
    tell; so a true one hailed is no surer than a false."""
    if not str(getattr(vessel, "name", "") or ""):
        return False
    look = getattr(world, "lookout", None)
    ident = (getattr(look, "_sail_ident", None) or {}).get(f"sail:{vessel.id}") or {}
    if ident.get("how") in ("by the private signal", "by her pendant"):
        return True
    if _given_the_player(world, vessel, own) or _our_prize(vessel, own):
        return True
    if _over_us(world, vessel, own):
        return True
    try:
        return bool(_consort(world, vessel, own))
    except Exception:  # noqa: BLE001 - a world with no squadron to be a consort of
        return False


def _over_us(world: Any, vessel: Any, own: str) -> bool:
    """Whether the deck of the hull `own` has her name as any seaman aboard has it without being
    told (carried fault 175): she is **of one company with us**, asked in the one place the
    hails ask it (`signalling.one_company`: under our orders, or we under hers, or both under
    the same ship's, or of one squadron or convoy), or she is **our captor**, by this hull's own
    record as a prize, whether or not it was put into her set. Before this the name was held one
    way only (a ship under OUR orders, a prize of OURS, a ship of our set), and a deck ordered
    the ship over it by her name only because the door never asked."""
    from freesail.world import prizes as P
    from freesail.world.hulls import world_of
    from freesail.world.signalling import one_company

    hers = str(getattr(vessel, "id", "") or "")
    if not own or not hers or own == hers:
        return False
    root = world_of(world) or world
    if one_company(root, world, own, hers, vessel):
        return True
    sea = getattr(root, "vessels", None)
    ours = sea.get(own) if sea is not None and hasattr(sea, "get") else None
    rec = P.record_of(ours) if ours is not None and P.is_prize(ours) else None
    return rec is not None and str(rec.get("captor") or "") == hers


def _given_the_player(world: Any, vessel: Any, own: str = "") -> bool:
    """Whether she is a ship given the player's person in play (the director's appointment
    names her to him: "Captain Bowen is appointed to the merchant brig Fly"; `command.give`),
    so that `come alongside the Fly` is his to say (chapter 14): his own decks' alone (his
    ship's, the hull or the boat he is in), never another hull's station's."""
    try:
        from freesail.world.command import given_to
        from freesail.world.hulls import own_id, players_id
        from freesail.world.knowledge import players_person

        given = given_to(world, str(vessel.id))
        if not given:
            return False  # before anybody is asked for: a reading at the door musters no company
        person = players_person(world)
        his = {own_id(), players_id(world), str(getattr(person, "hull", "") or "")}
    except Exception:  # noqa: BLE001 - a world with no people or no record of ships given
        return False
    mine = not own or own in his
    return mine and person is not None and given == str(getattr(person, "name", ""))


def named_words(name: str, words: str) -> str:
    """The lookout's words for a sail, led by her name: 'the Raven, a brig-sloop of war on
    the starboard bow, ...'."""
    if not name:
        return words
    head = words[:1].lower() + words[1:]
    return f"the {name}, {head}"


def unseen_by(world: Any, vessel: Any, words: str) -> str:
    """The refusal of an order that would tell where a ship is that nobody here has in sight, or
    '' where they have her, herself and not her light alone (carried fault 619): `hail the Nancy`
    gave the distance of a ship behind the land and never seen. A boat's people know what her
    ship's deck has; her own ship, and a ship's own boat, lie where they are known to."""
    from freesail.world.boats import ship_of

    own = getattr(world, "own", world)
    mother = ship_of(world, own)
    hers = getattr(vessel, "crew", None)
    if hers is not None and (hers is mother or ship_of(world, hers) is own):
        return ""
    decks = [d for d in (own, mother) if getattr(d, "lookout", None) is not None]
    if not decks or any(d.lookout.sees_her(d, vessel) for d in decks):
        return ""
    for d in decks:
        behind = d.lookout.shut_in_words(d, words)
        if behind:
            return f"{_head(behind)}."
    look = decks[0].lookout
    if _sure_of(decks, vessel):
        # one of ours, whose name is known. Where a sail in sight says it is hers, "nothing in
        # sight answers" would be untrue, and is followed by her
        return f"The {str(vessel.name).removeprefix('the ')} is out of sight."
    return look.sail_refusal(words, float(decks[0].ship.heading), decks[0])


def _sure_of(decks: list[Any], vessel: Any) -> bool:
    """Whether any of the decks, a boat's and her ship's, knows a ship for one of ours."""
    return any(name_sure(d, vessel, _deck_id(d)) for d in decks)


def light_of_ours(world: Any, vessel: Any) -> bool:
    """Whether a ship of ours is in sight by her light alone: her boats may be sent in to it. It
    says no more of her than that a light shows; a stranger's light is not known for hers."""
    from freesail.world.boats import ship_of

    own = getattr(world, "own", world)
    decks = [d for d in (own, ship_of(world, own)) if getattr(d, "lookout", None) is not None]
    return _sure_of(decks, vessel) and any(d.lookout.has_of(d, vessel) not in UNSEEN for d in decks)


def unknown_here(world: Any, vessel: Any, words: str) -> str:
    """The refusal (`unseen_by`) of an order of a ship this deck has neither in sight, nor kept in
    mind as shut in, nor knows for its own (`name_sure`), or '': by her name alone, never learnt,
    an order of her told that she was there. One of ours, or one gone behind a head, may be sent
    to all the same."""
    look = getattr(world, "lookout", None)
    if look is None or name_sure(world, vessel, _deck_id(world)):
        return ""
    if any(str(s.feature.modern) == str(vessel.id) for s in look.shut_in_named(world, words)):
        return ""
    return unseen_by(world, vessel, words)


def known_struck(world: Any, vessel: Any) -> bool:
    """Whether this deck knows that a ship has struck: it has her in sight with her colours down,
    or saw them come down before it lost her (`action._watch_struck`). The truth, for a deck with
    no lookout."""
    look = getattr(world, "lookout", None)
    if look is None or look.sees_her(world, vessel):
        return bool(getattr(vessel, "struck", False))
    return vessel.id in ((getattr(world.ship, "extra", None) or {}).get("struck_seen") or ())


def vessel_in_sight(world: Any, words: str, vessels: Any = None) -> Any:
    """The vessel on the sea that the sail in sight the words name is (`Lookout.sail_named`,
    by the world's own lookout), or None: for the orders that take a ship (`pull for`,
    `send the boat to the <ship>`) and look for her by the lookout's words when no ship of
    that name is found (package 95)."""
    lookout = getattr(world, "lookout", None)
    if not hasattr(lookout, "sail_named"):
        return None
    s = lookout.sail_named(words, world)
    sea = vessels if vessels is not None else getattr(world, "vessels", None)
    if s is None or sea is None:
        return None
    v = sea.get(s.feature.modern)
    return None if v is None or getattr(v, "done", False) else v


def sail_known_as(world: Any, words: str, vessels: Any = None, stranger: bool = False) -> Any:
    """The vessel the deck knows by the name the words are, or None: a ship whose name it has
    for certain (`name_sure`), in sight or out of it, the nearest; else the closest sail in sight
    that it knows by the name (`Lookout.known_as`). An order given of a `stranger` takes them the
    other way about (`Lookout.sails_named`). A boat's people know what her ship's deck does. The
    finders that look over the whole sea by name ask this first: an order by the name a sail in
    sight has given is hers, and not a ship's called so in truth that no deck has seen."""
    from freesail.world.boats import ship_of

    said = read_sail_words(words) if SAIL_BY_NAME else None
    sea = vessels if vessels is not None else getattr(world, "vessels", None)
    if said is None or not said.name or sea is None:
        return None
    decks = [world, ship_of(world, getattr(world, "own", None))]
    sure = (_surely_called(d, said.name, sea) for d in decks if d is not None)
    seen = (_said_to_be(d, words, said.name, sea, stranger) for d in decks if d is not None)
    for found in (seen, sure) if stranger else (sure, seen):
        v = next((v for v in found if v is not None), None)
        if v is not None:
            return v
    return None


def _surely_called(deck: Any, name: str, sea: Any) -> Any:
    """The nearest ship on the sea of that name whose name the deck has for certain."""
    own = _deck_id(deck)
    found = [
        v
        for v in getattr(sea, "vessels", ()) or ()
        if _key(str(v.name)) == _key(name)
        and not getattr(v, "done", False)
        and name_sure(deck, v, own)
    ]
    return min(found, key=lambda v: _off_m(deck, v)) if found else None


def _said_to_be(deck: Any, words: str, name: str, sea: Any, stranger: bool) -> Any:
    """The closest sail in sight the deck knows by the name."""
    lookout = getattr(deck, "lookout", None)
    if not hasattr(lookout, "known_as"):
        return None
    seen = [
        s for s in lookout.sails_named(words, deck, stranger) if lookout.known_as(s, name, deck)
    ]
    v = sea.get(min(seen, key=lambda s: s.distance_m).feature.modern) if seen else None
    return None if v is None or getattr(v, "done", False) else v


def _off_m(deck: Any, vessel: Any) -> float:
    from freesail.world.geo import bearing_and_distance

    here = getattr(deck, "position", None)
    if here is None or getattr(vessel, "position", None) is None:
        return math.inf
    return bearing_and_distance(here, vessel.position)[1]


def a_marks_name(world: Any, words: str) -> bool:
    """Whether the words are the whole name of a mark of the chart, and no sail in sight is
    known by it: Falmouth is the town, whatever ship on the sea is called so."""
    chart = getattr(world, "chart", None)
    return (
        chart is not None
        and chart.find_feature(words) is not None
        and sail_known_as(world, words) is None
    )


def _head(name: str) -> str:
    return name[:1].upper() + name[1:]


def _flags_said(world: Any, v: Any) -> str:
    """'; she wears a pendant at the main: a man-of-war', after her colours where the
    colours' line already falls (package 76, item 8; `flags.vessel_flies_words`); '' when
    she wears her ensign alone, or for a body that is no far vessel."""
    if world is None or not hasattr(v, "brain"):
        return ""
    from freesail.world.flags import vessel_flies_words

    said = vessel_flies_words(world, v)
    return f"; {said}" if said else ""


def _marks() -> Any:
    """`combat.marks`, imported when the lookout first looks (the combat package builds on
    the world's, so not at this module's import)."""
    from freesail.combat import marks

    return marks


def _ward(edges: list[str]) -> str:
    return " and the ".join(f"{e}ward" for e in edges)


def riding(ship: Any) -> bool:
    """Riding (package 68, R-01): aground, or an anchor down (or two, moored) and holding,
    none of them dragging, and either brought up by it (`Anchor.brought_up`: the cable
    taut and her way over the ground gone, said in the log) or her headway over the ground
    under `RIDING_WAY_KN`. A ship that has let go with way on and sails her anchor home,
    or drags it, is not riding: the master's account runs for her (`reckoning`) and the
    lookout's land-ahead stays armed. Spec M5 §12's "not at anchor", as built since
    package 68. The speed alone is not the measure: a frigate riding to the tide in
    Carrick Road swings at the turn and sheers at up to two knots over the ground about
    her anchor, measured, and goes nowhere (the brought-up anchor is the test once the
    log has said it); and a ship dropping astern to her cable as it is veered, before she
    is brought up, goes astern and not ahead (her headway, the test before she is brought
    up; her speed over the ground alone, measured, counted a ship falling astern on her
    cable as under way and moved the gate 5b passage and the naval cruise for it)."""
    extra = getattr(ship, "extra", None) or {}
    if extra.get("aground"):
        return True
    tackle = extra.get("ground_tackle")
    if not tackle:
        return False
    down = tackle.down()
    if not down or any(a.dragging for a in down):
        return False
    if any(getattr(a, "brought_up", False) for a in down):
        return True
    return _headway_over_ground(ship) < units.knots_to_ms(RIDING_WAY_KN)


def _headway_over_ground(ship: Any) -> float:
    """Her way along her head over the ground, metres a second (negative astern): her way
    through the water and the water's own (the stream given to the physics) along her
    head."""
    dyn = getattr(ship, "dyn", None)
    if dyn is None:
        return float(getattr(ship, "speed", 0.0))
    from freesail.physics.integrate import water_velocity

    wx, wy = water_velocity(ship)
    ex, ey = units.heading_vector(float(dyn.heading))
    return float(dyn.u) + wx * ex + wy * ey


def _plural(name: str) -> bool:
    """'The Manacles' are 'them'; 'the Black Rock' is 'it'."""
    last = name.split()[-1].lower() if name.split() else ""
    return last.endswith("s") and not last.endswith("ss")


_MINUTES = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")


def _minutes_words(n: int) -> str:
    """'one minute', 'three minutes': the whole minutes left, said short of the time."""
    n = max(1, n)
    words = _MINUTES[n] if n < len(_MINUTES) else str(n)
    return f"{words} minute{'' if n == 1 else 's'}"


def _said_metres(estimate_m: float) -> float:
    """An estimate as the lookout says it, in metres: whole cables under a mile, whole
    miles under two leagues, whole leagues beyond (`geo.estimate_words`' own grain), for
    the dialect to compare what was said and not what was judged."""
    nm = estimate_m / units.NAUTICAL_MILE
    if nm < 0.95:
        return max(1, round(nm * 10.0)) * units.NAUTICAL_MILE / 10.0
    if nm < 6.0:
        return max(1, round(nm)) * units.NAUTICAL_MILE
    return max(2, round(nm / 3.0)) * 3.0 * units.NAUTICAL_MILE


# ---------------------------------------------------------------------------
# The glass on a near ship (package 56; spec M7b §21b)
# ---------------------------------------------------------------------------

# The tiers of what the glass shows of a near ship beyond her rig and colours, in daylight
# and clear weather (the lead's reading for the owner's word, spec M7b §21b): within two
# miles what any seaman reads at a look (under way or at anchor, which tack, hove to,
# tacking or wearing, running, her sail set or shortening); within eight cables the work
# on deck and aloft (reefing, making or taking in sail, a boat hoisting out or in, the
# hands at the nets or the lines, the anchor coming up); within four cables the
# evolution's own words as the log would say them of the player's ship. Judgement on the
# period's day glass at sea; the visibility bounds each, and at the twilight the glass
# reaches a tier less.
GLASS_LOOK_NM = 2.0
GLASS_WORK_NM = 0.8
GLASS_WORDS_NM = 0.4
# By night a ship is a shape within a mile at most (a hull's loom, judgement), and only a
# light tells anything of her: a fishing vessel at her gear hangs a lantern in her
# rigging (judgement: the drift-boats' lights of the Act of 1868 in Holdsworth 1874 are
# later than the period, and a lantern at the nets was the fishermen's own custom); a
# King's ship cruising or a merchantman shows none.
GLASS_NIGHT_NM = NIGHT_LAND_NM  # one mile by night for the glass and for the eye (`sight`)
# A sail making ready to fight, as this ship's people see and hear it (package 136, the lead's
# item 3 of 11 December, 14:28; `Lookout._making_ready`): her drum heard within the mile, the
# fog book's own reach for a drum (`signals.BELL_HEARD_NM`); her standing towards us said within
# two miles (the glass's look, `GLASS_LOOK_NM`), her head within two points of us (judgement: a
# ship closing another leads her by a point or so), and again only after ten minutes together in
# which she has not stood towards us and closed, kept off or not gaining (judgement: a yaw or a
# tack on her way to us is not a new approach).
READY_DRUM_NM = 1.0
READY_BEARING_NM = 2.0
READY_BEARING_POINTS = 2.0
READY_BEARING_AWAY_MIN = 10
# Her guns said run out again only after they have been in this many looks (minutes) together
# (judgement, as `READY_BEARING_AWAY_MIN`: in action the guns are run in to load and out to fire
# a minute or two at a time, and the first running out is the news).
READY_GUNS_IN_MIN = 10
# The lookout says what the glass shows of a sail unasked no oftener than this, in minutes
# (judgement: a pilot's cutter rounding to and filling by turns is not a line a minute).
GLASS_REPEAT_MIN = 5
# The sails a far-detail ship lies to with aback, by how she is rigged (`ships.rigged`: a ship of
# the line is a ship; judgement on the heave-to evolution's rule, `data/evolutions/heave_to.yaml`:
# the mast that carries the most square sail; a fore-and-after's head sheet to windward).
_HOVE_TO_ABACK = {
    "a ship": "main topsail aback",
    "a brig": "main topsail aback",
    "a schooner": "fore topsail aback",
    "a cutter": "foresail to windward",
    "a smack": "foresail to windward",
    "a lugger": "mizen sheeted flat",
}
# The work's words at the second tier, from the work in hand's gerund (the runner's
# `doing`): what a seaman tells of the hands at a glance at eight cables.
_WORK_KINDS = (
    ("reefing", "hands aloft reefing"),
    ("shaking out", "hands aloft shaking out a reef"),
    ("furling", "hands aloft furling"),
    ("taking in", "taking in sail"),
    ("clewing", "taking in sail"),
    ("hauling down", "taking in sail"),
    ("setting the lines", "the hands at the lines"),
    ("setting", "making sail"),
    ("sending down", "sending down her upper spars"),
    ("swaying up", "swaying up her upper spars"),
    ("weighing", "her anchor coming up"),
    ("heaving in", "her anchor coming up"),
    ("heaving short", "her anchor coming up"),
    ("getting under way", "her anchor coming up"),
    ("sending the boat", "a boat hoisting out or in"),
    ("shooting the trawl", "the hands at the trawl"),
    ("hauling the trawl", "the hands at the trawl"),
    ("shooting the nets", "the hands at the nets"),
    ("hauling the nets", "the hands at the nets"),
    ("shooting the seine", "her boat at the seine"),
    ("hauling the seine", "her boat at the seine"),
    ("hauling the lines", "the hands at the lines"),
)
_SHORTENING = ("reefing", "taking in", "furling", "clewing", "hauling down")
_MAKING = ("setting the", "shaking out")


def _tack_from_wind(heading_deg: float, wind_from_deg: float) -> tuple[str, float]:
    """(the tack, the wind's angle off her bow in degrees): starboard with the wind on the
    starboard side."""
    rel = (wind_from_deg - heading_deg) % 360.0
    tack = "starboard" if rel <= 180.0 else "larboard"
    off = rel if rel <= 180.0 else 360.0 - rel
    return tack, off


def _sailing_words(off_deg: float) -> str:
    """Close-hauled, with the wind abeam, on the quarter, or running before it: her point
    of sailing as a seaman reads it from her yards and her heel (judgement on the
    points)."""
    if off_deg < 70.0:
        return "close-hauled"
    if off_deg < 112.5:
        return "with the wind abeam"
    if off_deg < 157.5:
        return "with the wind on the quarter"
    return "running before it"


def _under_way(tack: str, off_deg: float) -> str:
    """'under way on the starboard tack, close-hauled'; running before it, no tack (the
    wind dead astern is on neither side, and a ship yawing before it would be read on
    each by turns)."""
    sailing = _sailing_words(off_deg)
    if sailing == "running before it":
        return f"under way, {sailing}"
    return f"under way on the {tack} tack, {sailing}"


def _of_our_company(world: Any, vessel: Any) -> bool:
    """Whether a sail is of this ship's own company (`signalling.one_company`: under our
    orders, we under hers, one commander's, or one squadron set)."""
    from freesail.world import signalling as SG
    from freesail.world import signals as S

    root = getattr(world, "parent", None) or world
    return SG.one_company(root, world, S.own_id(world), str(vessel.id), vessel)


def _readiness_state(vessel: Any, bearing_to_us_deg: float) -> dict[str, Any]:
    """A sail's readiness to fight as it shows from outboard (`Lookout._making_ready`): whether
    her people are at quarters (a crewed hull's quarters; None for a far ship, who has none to
    beat to), whether her guns are run out on the side she shows us (a crewed hull's guns; a far
    ship's in action, `engaging`), and whether her head is on us (`towards`: within
    `READY_BEARING_POINTS` of us, under way)."""
    crew = getattr(vessel, "crew", None)
    full = crew is not None and getattr(crew, "shape", "") == "full"
    if full:
        ship = crew.ship
        heading = units.rad_to_deg(float(ship.dyn.heading)) % 360.0
        speed_kn = units.ms_to_knots(float(getattr(ship.dyn, "speed", 0.0) or 0.0))
    else:
        heading = float(getattr(vessel, "heading_deg", 0.0) or 0.0)
        speed_kn = float(getattr(vessel, "speed_kn", 0.0) or 0.0)
    off = (bearing_to_us_deg - heading + 180.0) % 360.0 - 180.0
    side = "starboard" if off > 0 else "larboard"
    out: dict[str, Any] = {
        "towards": speed_kn >= 1.0 and abs(off) <= READY_BEARING_POINTS * 11.25,
        "quarters": None,
        "guns": None,
    }
    if full:
        extra = getattr(crew.ship, "extra", None) or {}
        quarters = extra.get("quarters")
        if quarters is not None:
            out["quarters"] = bool(getattr(quarters, "at_quarters", False))
        guns = getattr(crew.ship, "guns", None) or {}
        values = guns.values() if isinstance(guns, dict) else guns
        out["guns"] = any(
            bool(getattr(g, "run_out", False)) and getattr(g, "side", None) in (side, None)
            for g in values
        )
    else:
        brain = getattr(vessel, "brain", None)
        if brain is not None:
            out["guns"] = getattr(brain, "state", None) == "engaging"
    return out


def glass_state(world: Any, vessel: Any) -> dict[str, Any]:
    """What a near ship is doing, as the glass may make it out at each tier: `look` (at a
    look, two miles), `work` (the work on deck and aloft, eight cables), `words` (the
    evolution's own words, four cables), and `light` (her lantern by night, or "").
    A crewed ship gives the true evolution's name; a far-detail vessel the words her
    plan's leg and her sail state give."""
    crew = getattr(vessel, "crew", None)
    if crew is not None and getattr(crew, "shape", "") == "full":
        return _glass_crewed(crew)
    return _glass_far(world, vessel)


def _glass_crewed(crew: Any) -> dict[str, Any]:
    from freesail.evolutions.runner import part_name
    from freesail.evolutions.scripts import sail_name_on

    ship = crew.ship
    extra = getattr(ship, "extra", None) or {}
    runner = extra.get("evolutions")
    doing = [
        runner.doing(inst)
        for inst in getattr(runner, "instances", None) or ()
        if not inst.waiting and not inst.paused
    ]
    fishery = getattr(crew, "fishery", None)
    out = fishery.out if fishery is not None else None
    manoeuvre = str(crew.readings.value("manoeuvre_in_hand") or "")
    heading = units.rad_to_deg(float(ship.dyn.heading)) % 360.0
    wind_from = units.rad_to_deg(float(crew.wind.direction_from)) % 360.0
    tack, off = _tack_from_wind(heading, wind_from)
    hove = extra.get("hove_to")
    if crew.at_anchor:
        look = "at anchor"
    elif hove is not None:
        tack = "starboard" if float(hove.get("sign", 1.0)) > 0 else "larboard"
        look = f"hove to on the {tack} tack"
    elif manoeuvre in ("tacking", "wearing", "heaving to", "filling away", "box hauling"):
        look = manoeuvre
    else:
        look = _under_way(tack, off)
    if not crew.at_anchor:
        if any(d.startswith(_SHORTENING) for d in doing):
            look += ", shortening sail"
        elif any(d.startswith(_MAKING) and "lines" not in d for d in doing):
            look += ", making sail"
    work: list[str] = []
    for d in doing:
        for key, said in _WORK_KINDS:
            if d.startswith(key):
                if said not in work:
                    work.append(said)
                break
    if out is not None and out.state == "fishing" and out.doing_words() not in work:
        work.append(out.doing_words())
    words = list(doing)
    if hove is not None:
        yards = [ship.spars[y] for y in hove.get("yards") or [] if y in ship.spars]
        if yards:
            words.insert(0, f"hove to on the {tack} tack, {sail_name_on(ship, yards)} aback")
        elif hove.get("headsail"):
            head = part_name(ship, hove["headsail"])
            words.insert(0, f"hove to on the {tack} tack, the {head} sheet to windward")
    if out is not None and out.state == "fishing":
        words.append(out.doing_words())
    light = f"a lantern in her rigging, {out.doing_words()}" if out is not None else ""
    return {
        "look": look,
        "work": ", ".join(work),
        "words": "; ".join(words),
        "light": light,
        "crewed": True,
    }


def _glass_far(world: Any, vessel: Any) -> dict[str, Any]:
    plan = getattr(vessel, "plan", None) or []
    leg = plan[0][0] if plan else ""
    wind_from, _ = vessel._wind_at(world)
    tack, off = _tack_from_wind(float(vessel.heading_deg), float(wind_from))
    state = str(vessel.sail_state or "")
    fishing = getattr(vessel, "fishing", None)
    out = fishing.out if fishing is not None else None
    phase = str(getattr(fishing, "far_phase", "") or "") if fishing is not None else ""
    lying = state == "lying to" or leg == "lie_to"
    if leg == "anchor" or state == "at anchor":
        look = "at anchor"
    elif lying:
        look = f"hove to on the {tack} tack"
    else:
        look = f"{_under_way(tack, off)}, {state}"
    work: list[str] = []
    words: list[str] = []
    if lying:
        from freesail.world.ships import rigged

        aback = _HOVE_TO_ABACK.get(rigged(str(vessel.kind)), "her sails aback")
        words.append(f"hove to on the {tack} tack, {aback}")
    if phase.startswith(("shoot:", "haul:")):
        from freesail.world.fishing import gear_spec

        kind = phase.split(":", 1)[1] or (out.kind if out is not None else "trawl")
        act = "shooting" if phase.startswith("shoot:") else "hauling"
        work.append(str(gear_spec(kind).get("hands_at_it") or "hands at the gear"))
        noun = {"drift nets": "the nets", "lines": "the lines", "seine": "the seine"}.get(
            kind, "the trawl"
        )
        words.append(f"the hands are {act} {noun}")
    elif out is not None and out.state == "fishing":
        work.append(out.doing_words())
        words.append(out.doing_words())
    light = f"a lantern in her rigging, {out.doing_words()}" if out is not None else ""
    return {
        "look": look,
        "work": ", ".join(work),
        "words": "; ".join(words),
        "light": light,
        "crewed": False,
    }


def glass_tier(world: Any, distance_m: float) -> tuple[int, str]:
    """The tier the glass reaches at this distance in this light and weather: 0 nothing
    beyond her rig and colours, 1 a look, 2 her work, 3 the evolution's words, -1 by
    night within `GLASS_NIGHT_NM` (her light, if any); and the light."""
    nm = float(distance_m) / units.NAUTICAL_MILE
    daylight = str(getattr(world, "daylight", "day"))
    conditions = getattr(world, "conditions", None)
    vis = float(getattr(conditions, "visibility_nm", 99.0) or 99.0) if conditions else 99.0
    if daylight == "night":
        return (-1, "night") if nm <= min(GLASS_NIGHT_NM, vis) else (0, "night")
    tier = 0
    for t, reach in ((3, GLASS_WORDS_NM), (2, GLASS_WORK_NM), (1, GLASS_LOOK_NM)):
        if nm <= min(reach, vis):
            tier = t
            break
    if daylight != "day" and tier > 0:
        tier -= 1
    return tier, daylight


def glass_words(world: Any, vessel: Any, distance_m: float) -> tuple[int, str]:
    """What the glass shows of her now (spec M7b §21b): (the tier, the words); -1 the
    night's light or its want, 0 nothing beyond her rig and colours."""
    tier, _light = glass_tier(world, distance_m)
    if tier == 0:
        return 0, ""
    st = glass_state(world, vessel)
    if tier == -1:
        if st["light"]:
            return -1, f"only her light: {st['light']}"
        return -1, "no light shows; nothing of her work is to be made out in the dark"
    said = st["look"]
    rest: list[str] = []
    if tier >= 3 and st["words"]:
        rest = st["words"].split("; ")
        head = said.split(",")[0]
        if rest[0].startswith(head):
            # the evolution's own words for her state stand for the look's ("hove to on
            # the larboard tack, main topsail aback")
            said = rest.pop(0) + said[len(head) :]
    if tier >= 2 and st["work"]:
        said += f", {st['work']}"
    if rest:
        said += "; " + "; ".join(rest)
    return tier, said
