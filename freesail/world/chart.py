"""The chart: the truth's sea under the keel and the shore about her (spec M5 §10, §11;
the study `docs/design/ChartData.md` §5.2, §5.5; package 32).

`data/charts/` holds what `tools/build_charts.py` wrote: a manifest naming the regions,
the levels and every source with its licence; depth tiles as int16 in the level's unit,
positive up and relative to the level's datum (lowest astronomical tide at the two finer
levels, mean sea level at the two coarser), with a distance-to-shore field and a per-tile
minimum depth at levels 2 and 3; the coast as polylines; the hand-made features and
overrides with their sources. This module reads it with numpy and pyyaml and nothing
else, and answers the four questions of C §1, each cheap:

- **depth here**: the finest level with a tile under the point, bilinear between the
  four nearest cell centres across tile edges, the tiles held in a small cache;
- **aground**: short-circuited by the tile's minimum depth against the draught, the
  highest tide of these waters and a margin (`AGROUND_HIGHEST_TIDE_M`, `AGROUND_MARGIN_M`),
  otherwise the keel's cells at bow and stern against the draught, the heel and the
  tide's height (0 until package 34 supplies it);
- **nearest coast**: the distance field and its gradient, a name from the features index;
- **in sight of what**: the features within the geographic horizon from the masthead by
  the 0.25° index, then by the visibility and the daylight, then by each feature's own
  rule: a light at night by its range and its date, a mark by day, a danger close-to.

**The world keeps the truth.** Nothing here is a reading in itself: `freesail.api.readings`
registers what the captain may ask (what is in sight, the land, the depth of water), and
`freesail.world.lookout` turns a sighting into the lookout's words by compass bearing and
an estimated distance. The truth tiles are never drawn: the browser's chart draws the
coast and the features (`freesail.api.queries.chart_block`).

**The chart is the whole manifest** (spec M6 §26; package 38). `load_chart` takes the
name of a chart (the manifest's `charts:`, each naming the regions it holds and the
corridor under them: `atlantic-east`) or, as before, the name of one region, which is a
chart of that region alone. A query asks the finest level with a tile under the point
across every region of the chart, falls back to the corridor at level 1 (committed:
GEBCO at 30" from 32 N to 51 N and 20 W to 1 W, `tiles/1/<corridor>/`) and to the world
at level 0 where either is built, and answers None beyond them. The features of every
region are loaded and indexed together, their ids unique across regions (a clash is a
`ChartError` in words). `contains`, `bounds` and `bounds_words` speak of the whole: the
envelope of the regions and the corridor. A chart named by a region carries the region's
own levels and the world's, as it always did, so that nothing a scenario of the Channel
reads moves; the corridor is a named chart's. **Layers beside the corridor** (package
106a: `corridors_beside`, the ocean south to the Canaries): further level-1 layers, each
answering only where the layers before it have nothing; a tile both list is the first's,
its NODATA cells filled from the other's at load (`Tile.filled_from`), so that where the
corridor answers it answers alone, as it did. **One ordered list of layers** (package
112): a chart names its coarse layers as `layers:`, in order, or as 106a's `corridor:` and
`corridors_beside:`, read as that list; at each level the first layer that lists a tile
answers in it and each later one fills only its NODATA. The finest level that answers,
answers: a harbour, a region, the layers, the world. The world's level 0 lies under a chart
of the manifest's `charts:` only, never under a chart of one region.
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import threading
import zipfile
import zlib
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
import yaml

from freesail import units
from freesail.world.geo import Position, bearing_and_distance, destination, horizon_nm, name_words

__all__ = [
    "AGROUND_HIGHEST_TIDE_M",
    "AGROUND_MARGIN_M",
    "CHARTS_DIR",
    "CONTOUR_STEP_M",
    "Chart",
    "ChartError",
    "CoastReading",
    "DANGER_SEEN_NM",
    "Feature",
    "Grounding",
    "NIGHT_LAND_NM",
    "Sighting",
    "TWILIGHT_FACTOR",
    "load_chart",
    "load_manifest",
]

CHARTS_DIR = Path(__file__).resolve().parents[2] / "data" / "charts"

# The tiles a level keeps loaded, the least lately read let go first (`Level.tile`). JUDGEMENT,
# measured: a far trader's passage from the Havre to Dover laid by the planner reads 33 tiles
# of one level and 31 of another; with 16 kept, every laying loaded them all again (37
# loads), with 64 none. A tile is about a megabyte, so a level holds some 64 MB at
# most. What is kept changes no answer: a tile is the same read from the cache or the disk.
TILE_CACHE = 64

# The grounding check's short-circuit (spec M5 §11; C §5.5): a tile whose shoalest
# sounding is deeper than the draught plus the highest tide plus a margin needs nothing
# more. The highest tide of these waters is Brest's spring range of about seven metres
# (T §1; the study's figures, to be pinned by package 34 with the tide); the margin is a
# judgement of two metres for the heel and the sea.
AGROUND_HIGHEST_TIDE_M = 7.0
AGROUND_MARGIN_M = 2.0

# What the lookout sees by the feature's own rule (spec §11, §12): a danger (a rock or a
# ledge above water) is made out within three miles by day, judgement; the land at night
# within a mile when the weather is clear, judgement (a dark coast close aboard); at
# twilight the marks are seen at half the day's range, judgement.
DANGER_SEEN_NM = 3.0
NIGHT_LAND_NM = 1.0
TWILIGHT_FACTOR = 0.5
# On a moonlit night (package 33b; spec §14's "the night's light": the moon up and more
# than half lit, `sights.moonlit`) the land is seen at a league (judgement: a coast under
# a full moon shows at three miles where a dark one shows at one).
MOONLIT_LAND_NM = 3.0


def land_seen_nm(limit_nm: float, daylight: str, moonlit: bool = False) -> float:
    """How far land is seen in this light, given how far it would be by day (its horizon and the
    weather): as given by day; at twilight the more of the night's distance and a share of the
    day's (`TWILIGHT_FACTOR`); at night a mile, or a league under a moon (`NIGHT_LAND_NM`,
    `MOONLIT_LAND_NM`; package 33b). The lookout's one rule for land by night, which the ship's
    view reads for the coast it draws (the lead's nudge 291, must 2): the same function, not a
    copy of its figures."""
    night_land = MOONLIT_LAND_NM if moonlit else NIGHT_LAND_NM
    if daylight == "twilight":
        return min(limit_nm, max(night_land, limit_nm * TWILIGHT_FACTOR))
    if daylight == "night":
        return min(limit_nm, night_land)
    return limit_nm


# The index search for what is in sight reaches the horizon of an object this high (the
# Channel's tallest mark is 241 m); a feature taller than it (the Peak of Pico, 2,351 m,
# seen thirty leagues off by the directions; package 39e) is looked for wherever the
# ship is, beside the search, so that the horizon rule holds at its height.
SEARCH_HEIGHT_M = 300.0
# The weather's clearest visibility, "the horizon" (`weather.VISIBILITY_NM`: the
# masthead's horizon for the sea and low land, twelve miles). In it a feature taller
# than SEARCH_HEIGHT_M is seen to its own geographic horizon, as the directions have a
# peak "in clear weather" (Tofiño 1789, 'Isla del Fayal', p. 226: the Peak's tangent to
# the sea's horizon 32 leagues, "puede verse en dia claro"); in any thicker weather the
# visibility bounds it as it bounds the rest. No feature of the Channel is so tall, so
# nothing the Channel's lookout sees moves (package 39e).
CLEAR_VISIBILITY_NM = 12.0
# A light in thick weather (package 33b; playtest 13's finding that the Lizard's lights
# were not seen ten miles off in the squalls' rain). The pilots say a light is seen "in
# clear weather" at its range (Imray 1874, 'Plymouth to Land's End', p. 94: the Lizard
# "visible at the distance of 24 miles" in clear weather, "if the weather be at all
# clear"; White 1835, 'Coast of England', p. 26: "in thick weather come no nearer to the
# Lizard than 47 fathoms") and say nothing of a loom in rain. The rule here is Allard's
# law as IALA's luminous range diagram applies it (modern; no period source): a light's
# nominal range is its range in a meteorological visibility of ten miles, the
# transmissivity per mile at a visibility V is 0.05^(1/V) (Koschmieder's five per cent
# contrast threshold), and the luminous range in the weather's visibility solves
# T^d / d² = T10^R / R². In a visibility of four miles a twenty-mile light is seen at
# about ten, in one of a mile at three and a half: the loom carries where a headland does
# not, and in fog it does not. Figures in docs/dev/TuningNotes.md (package 33b).
LIGHT_NOMINAL_VISIBILITY_NM = 10.0
LIGHT_CONTRAST_THRESHOLD = 0.05
# The captain's chart in his hands (package 33b; decision 30): a course shaped from the
# account says when its line passes a charted danger within a mile ("the line passes the
# Manacles within a mile": the brief's figure, judgement); `the dangers` are those within
# ten miles of the account (judgement: an hour's run and more); the lookout says the
# chart ends when she is within ten miles of its edge (judgement).
DANGER_PASS_NM = 1.0
DANGERS_WITHIN_NM = 10.0
CHART_EDGE_NM = 10.0
# The kinds that are dangers to a ship: the rocks, ledges and drying rocks the lookout
# makes out close-to, and the shoals the chart names (judgement: a bank with its depth in
# fathoms is a sounding mark, not a danger).
HAZARD_KINDS = frozenset({"rock", "ledge", "drying", "shoal"})

# The step between the rings a cast's contour is searched on (package 33a, spec M5 §13):
# half a mile, judgement (the level 2 cells are about a hundred metres; a cast is rare
# and a search of a few thousand reads takes milliseconds).
CONTOUR_STEP_M = 0.5 * units.NAUTICAL_MILE

# Default heights above the sea for the horizon where a feature gives none (metres):
# a headland a low cliff, a town its roofs, a rock its head at high water.
DEFAULT_HEIGHT_M: dict[str, float] = {
    "headland": 30.0,
    "island": 30.0,
    "hill": 100.0,
    "town": 15.0,
    "place": 10.0,
    "castle": 25.0,
    "tower": 20.0,
    "church": 25.0,
    "mill": 15.0,
    "beacon": 10.0,
    "mark": 10.0,
    "light": 20.0,
    "rock": 3.0,
    "ledge": 2.0,
    "drying": 1.0,
    "shoal": 0.0,
    "bank": 0.0,
    "anchorage": 0.0,
    "road": 0.0,
    "transit": 0.0,
    "bottom": 0.0,
}

# The kinds a lookout can raise: marks by day, lights by night, dangers close-to.
MARK_KINDS = frozenset(
    {
        "headland",
        "island",
        "hill",
        "town",
        "place",
        "castle",
        "tower",
        "church",
        "mill",
        "beacon",
        "mark",
        "light",
    }
)
LAND_KINDS = frozenset({"headland", "island", "hill", "town", "place"})
DANGER_KINDS = frozenset({"rock", "ledge", "drying"})
# An island the grid lacks (package 94; ChartBlocks.md, "An isle the grid lacks"): EMODnet's
# sixteenth of a minute reads water over an islet of a few hundred metres, so the feature
# carries its ground, `grid_lacks: true` with its height and `extent_m`. The keel takes it
# as she takes a rock that stands above the water (`Feature.is_ground`), the pilot and the
# captain's chart as a danger on the line; the lookout sees it as the land it is and calls
# it by its name. An island the grid holds (Belle Isle, its `extent_m` the isle's size) is
# the tiles' ground and the feature's mark alone, as before.
ISLAND_KIND = "island"


# The kinds whose `bottom:` is a note of the ground (`Chart.bottom_near`; the road since
# package 94).
BOTTOM_NOTE_KINDS = frozenset({"bottom", "anchorage", "road"})

_GROUND_SEARCH_KINDS = DANGER_KINDS | {ISLAND_KIND}

# How far a danger reaches (carried fault 330; the owner's words of 24 December 2026: a rock
# represents "its own size if known", and a more conservative one "if unsure"). Who gives its
# `extent_m` is the file's to say (`extent_by`): `source`, a source or the pilotage that passes
# it; `judged`, a reading of the chart by eye, which is how a file that does not say is taken.
# A judged rock strikes at a quarter more than its size; one that never shows at low water of
# springs, which nobody can judge by eye from a deck, at half a cable more (the least berth
# the pilots give a danger in the open sea); neither at more than a cable, unless its own size
# is more. One figure a danger, whatever the hour's tide (`Feature.strikes_within`).
EXTENT_BY = ("source", "judged")
JUDGED_MARGIN = 0.25
SUNKEN_MARGIN_M = 0.5 * units.CABLE
# The run of a fast ship, sixteen knots, in the minute for which the list of the dangers about
# her is kept (`ground.Ground.tick`): the list holds those she could come to within it.
DANGERS_RUN_M = 500.0
_HAZARD_SEARCH_KINDS = HAZARD_KINDS | {ISLAND_KIND}


# How far either side of a shoal ahead the pilot looks for the deeper water (package 45c;
# judgement: a mile, the breadth of a road; `Chart.shoal_ahead`), and by how much the
# deepest water on one side must pass the other's to be the channel (half a fathom, the
# least the lead tells apart; judgement).
SHOAL_SIDE_REACH_M = 10.0 * units.CABLE
SHOAL_SIDE_MARGIN_M = units.fathoms_to_m(0.5)


class ChartError(ValueError):
    """A chart that cannot be read, in words that name the file."""


def fathoms_words(depth_m: float) -> str:
    """A depth in the lead's words, to the half fathom: 'seven fathoms', 'two fathoms and
    a half', 'half a fathom'; 'dry at the datum' for a height above it."""
    fathoms = units.m_to_fathoms(depth_m)
    if fathoms < 0.0:
        return "dry at the datum"
    halves = round(fathoms * 2.0)
    whole, half = divmod(halves, 2)
    small = {
        1: "one",
        2: "two",
        3: "three",
        4: "four",
        5: "five",
        6: "six",
        7: "seven",
        8: "eight",
        9: "nine",
        10: "ten",
        11: "eleven",
        12: "twelve",
    }
    if whole == 0:
        return "half a fathom" if half else "no water"
    words = f"{small.get(whole, str(whole))} fathom{'s' if whole != 1 else ''}"
    return f"{words} and a half" if half else words


_fathoms_words = fathoms_words


def luminous_range_nm(nominal_nm: float, visibility_nm: float) -> float:
    """How far a light of `nominal_nm` range (its range in a visibility of
    `LIGHT_NOMINAL_VISIBILITY_NM`) is seen in the weather's `visibility_nm`: Allard's law
    as IALA's luminous range diagram has it (the module's note). In clear weather the
    nominal range itself; in thicker, the range at which the light's intensity through
    the air falls to what it has at the nominal range in the nominal visibility, found by
    bisection."""
    if nominal_nm <= 0.0:
        return 0.0
    if not math.isfinite(visibility_nm) or visibility_nm >= LIGHT_NOMINAL_VISIBILITY_NM:
        return nominal_nm
    t10 = LIGHT_CONTRAST_THRESHOLD ** (1.0 / LIGHT_NOMINAL_VISIBILITY_NM)
    tv = LIGHT_CONTRAST_THRESHOLD ** (1.0 / max(visibility_nm, 0.01))
    threshold = t10**nominal_nm / (nominal_nm * nominal_nm)
    lo, hi = 0.01, nominal_nm
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if tv**mid / (mid * mid) >= threshold:
            lo = mid
        else:
            hi = mid
    return lo


def _name_key(name: str) -> str:
    """A name as it is matched: lower case, without its article or its punctuation."""
    words = name_words(name)
    if words and words[0] == "the":
        words = words[1:]
    return " ".join(words)


def _wrap(dlon: float) -> float:
    return ((dlon + 180.0) % 360.0) - 180.0


# ---------------------------------------------------------------------------
# Features
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Feature:
    """A named thing of the coast (C §5.2): the period's name and the modern one, its
    position, its height above the sea for the horizon, its date if a light, the source
    cited in the references' form and the line the log can say."""

    id: str
    kind: str
    name: str
    lat_deg: float
    lon_deg: float
    modern: str = ""
    height_m: float | None = None
    extent_m: float = 0.0  # the radius of a danger's foul ground, or of an isle
    extent_by: str = ""  # who gives a danger its `extent_m` (`EXTENT_BY`)
    lit: dict[str, Any] | None = None  # {"from": year, "until": year|None, "range_nm", ...}
    source: str = ""
    says: str = ""
    view: str = ""
    marks: tuple[str, ...] = ()  # a transit's two marks
    bearing_deg: float | None = None  # a transit's bearing
    bottom: str = ""  # a bottom note's ground
    depth_fathoms: float | None = None  # a bank's or an anchorage's depth as the pilot gives it
    # A danger's head above the chart's datum, metres (package 34, spec M5 §16, §18): the
    # Black Rock "shows itself at half tide" (Moore 1799), the Penwin "awash at low
    # water" (White 1835), a sunken rock with so many feet over it at low water a negative
    # figure. The tide's height against it says whether it is covered (the lookout cannot
    # see it) and whether there is water over it for the keel (the aground test). None: a
    # rock or ledge taken as awash at the datum, a bank as nothing.
    dries_m: float | None = None
    # An island the grid lacks (package 94, `ISLAND_KIND`): its ground is the feature's
    grid_lacks: bool = False
    also: tuple[str, ...] = ()  # other names it goes by, for the orders alone

    @property
    def position(self) -> Position:
        return Position(self.lat_deg, self.lon_deg)

    @property
    def is_ground(self) -> bool:
        """Whether the keel can touch it by the feature itself: a danger (a rock, a ledge,
        a drying rock), or an island the grid lacks (package 94)."""
        return self.kind in DANGER_KINDS or (self.kind == ISLAND_KIND and self.grid_lacks)

    @property
    def is_hazard(self) -> bool:
        """Whether the pilot and the captain's chart name it on the line: the hazards'
        kinds (`HAZARD_KINDS`), and an island the grid lacks (package 94)."""
        return self.kind in HAZARD_KINDS or (self.kind == ISLAND_KIND and self.grid_lacks)

    def head_above_datum_m(self) -> float | None:
        """A danger's head above the datum: `dries_m` (the pilot's figure for the water
        over it at low water, or how far it dries), else its height above the water for
        a rock that stands above it, else the datum itself for a rock or a ledge the pilot
        gives no figure for; an island the grid lacks by its height, as a rock that stands
        (package 94); None for a kind that is no danger."""
        if self.kind == ISLAND_KIND and self.grid_lacks:
            return self.height
        if self.kind not in DANGER_KINDS:
            return None
        if self.dries_m is not None:
            return float(self.dries_m)
        if self.height_m is not None and float(self.height_m) > 0.0:
            return float(self.height_m)
        return 0.0

    @property
    def shows(self) -> bool:
        """Whether a danger shows itself at low water of springs: it stands above the water,
        or dries, or is awash there, by its file. One whose file does not say is not taken to
        show."""
        if self.kind == ISLAND_KIND:
            return True
        if self.dries_m is not None:
            return float(self.dries_m) >= 0.0
        return self.height_m is not None and float(self.height_m) > 0.0

    @property
    def berth(self) -> float:
        """The berth of a danger, metres from its mark: its size, and a cable at the least.
        What a careful man gives it and what the warnings are reckoned by, never the keel."""
        return max(float(self.extent_m), units.CABLE)

    @property
    def strikes_within(self) -> float:
        """How near a danger's mark a keel strikes it, metres (carried fault 330): its own
        size where a source gives it; of a size judged by eye, a quarter more for a rock that
        shows itself at low water of springs and half a cable more for one that never does,
        and no more than a cable unless the size is; a cable where its file gives no size, and
        a cable at the least for a shoal or a bank. Never more than its `berth`."""
        size = float(self.extent_m)
        if size <= 0.0 or not self.is_ground:
            return self.berth
        if self.extent_by == "source":
            return size
        more = JUDGED_MARGIN * size if self.shows else SUNKEN_MARGIN_M
        return min(size + more, self.berth)

    def covered(self, tide_m: float) -> bool:
        """Whether the tide covers this danger now, so that the lookout does not see it:
        a rock with a height stands above the water at any tide (the Manacles' one head
        "always above water"); one with none is covered once the tide is over its head
        (`dries_m`, or awash at the datum when the pilot gives no figure)."""
        if self.kind not in DANGER_KINDS:
            return False
        if self.kind != "drying" and self.height_m is not None and float(self.height_m) > 0.0:
            return False
        head = self.head_above_datum_m()
        return head is not None and tide_m > head

    @property
    def height(self) -> float:
        if self.height_m is not None:
            return float(self.height_m)
        return DEFAULT_HEIGHT_M.get(self.kind, 10.0)

    def lit_in(self, year: int) -> bool:
        """Whether this light was lit in `year` (a light's date, so 1805 sees St Agnes
        and not the Bishop); False for anything but a light."""
        if self.kind != "light" or not self.lit:
            return False
        start = self.lit.get("from")
        end = self.lit.get("until")
        if start is not None and year < int(start):
            return False
        return end is None or year < int(end)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Feature:
        by, size = str(d.get("extent_by", "") or ""), float(d.get("extent_m", 0.0) or 0.0)
        if by and (by not in EXTENT_BY or size <= 0.0):
            why = (
                "it gives no extent_m"
                if by in EXTENT_BY
                else f"it is said to be by {' or '.join(EXTENT_BY)}"
            )
            raise ChartError(f"the feature '{d['id']}' has extent_by '{by}': {why}")
        return cls(
            id=str(d["id"]),
            kind=str(d["kind"]),
            name=str(d["name"]),
            lat_deg=float(d["lat_deg"]),
            lon_deg=float(d["lon_deg"]),
            modern=str(d.get("modern", "")),
            height_m=None if d.get("height_m") is None else float(d["height_m"]),
            extent_m=size,
            extent_by=by,
            lit=dict(d["lit"]) if d.get("lit") else None,
            source=str(d.get("source", "")),
            says=str(d.get("says", "")),
            view=str(d.get("view", "")),
            marks=tuple(str(m) for m in (d.get("marks") or ())),
            bearing_deg=None if d.get("bearing_deg") is None else float(d["bearing_deg"]),
            bottom=str(d.get("bottom", "")),
            depth_fathoms=None if d.get("depth_fathoms") is None else float(d["depth_fathoms"]),
            dries_m=None if d.get("dries_m") is None else float(d["dries_m"]),
            grid_lacks=bool(d.get("grid_lacks", False)),
            also=tuple(str(n) for n in (d.get("also") or ())),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "id": self.id,
            "kind": self.kind,
            "name": self.name,
            "modern": self.modern,
            "lat_deg": self.lat_deg,
            "lon_deg": self.lon_deg,
            "height_m": self.height,
            "source": self.source,
            "says": self.says,
        }
        if self.lit:
            out["lit"] = dict(self.lit)
        if self.marks:
            out["marks"] = list(self.marks)
            out["bearing_deg"] = self.bearing_deg
        if self.bottom:
            out["bottom"] = self.bottom
        if self.depth_fathoms is not None:
            out["depth_fathoms"] = self.depth_fathoms
        if self.dries_m is not None:
            out["dries_m"] = self.dries_m
        if self.view:
            out["view"] = self.view
        if self.grid_lacks:
            out["grid_lacks"] = True
        return out


@dataclass(frozen=True)
class Sighting:
    """A feature in sight: its true bearing and its distance (the truth; the lookout
    estimates), and how it is seen ("light", "land", "mark" or "danger")."""

    feature: Feature
    bearing_deg: float
    distance_m: float
    seen_as: str
    # the lookout's distance by estimation (package 33b): the eye's error drawn once per
    # sighting episode, the distance judged afresh as it changes (package 37d,
    # `lookout.Lookout._judge`); None before it is judged, when the words fall back on
    # the truth rounded
    estimate_m: float | None = None

    @property
    def judged_m(self) -> float:
        return self.distance_m if self.estimate_m is None else self.estimate_m

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.feature.id,
            "name": self.feature.name,
            "kind": self.feature.kind,
            "seen_as": self.seen_as,
            "bearing_deg": round(self.bearing_deg, 1),
            "distance_m": round(self.distance_m),
            "estimate_m": None if self.estimate_m is None else round(self.estimate_m),
        }


@dataclass(frozen=True)
class CoastReading:
    """The nearest shore: how far, which way (degrees true, toward it) and, when the
    index has one, its name."""

    distance_m: float
    bearing_deg: float
    name: str | None = None
    feature_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "distance_m": round(self.distance_m),
            "bearing_deg": round(self.bearing_deg, 1),
            "name": self.name,
            "feature_id": self.feature_id,
        }


@dataclass(frozen=True)
class Grounding:
    """She has taken the ground (spec M5 §11, §18): the water under the keel where she
    touched, her draught there, which end, and the ground if a bottom note knows it."""

    depth_m: float
    draught_m: float
    where: str  # "forward", "aft" or "amidships"
    bottom: str = ""

    @property
    def words(self) -> str:
        """'She has taken the ground forward, on sand: two fathoms and a half of water by
        the chart, and she draws fifteen feet.'; on a rock that dries, 'no water by the
        chart' (package 75, B2b: it read 'no water of water')."""
        ground = f", on {self.bottom}" if self.bottom else ""
        feet = units.m_to_feet(self.draught_m)
        depth = _fathoms_words(max(0.0, self.depth_m))
        water = depth if depth == "no water" else f"{depth} of water"
        return (
            f"She has taken the ground {self.where}{ground}: {water} by the chart, and she "
            f"draws {feet:.0f} feet."
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "depth_m": round(self.depth_m, 2),
            "draught_m": round(self.draught_m, 2),
            "where": self.where,
            "bottom": self.bottom,
        }


# ---------------------------------------------------------------------------
# Tiles and levels
# ---------------------------------------------------------------------------


@dataclass
class Tile:
    """One tile as the build wrote it: elevation int16 in `unit_m`, positive up, `nodata`
    where unknown; `dist` (levels 2 and 3) the distance to the shore in north-south
    cells; the shoalest sounding of the tile in metres (NaN where all land)."""

    level: int
    south_sec: int
    west_sec: int
    cell_sec: float
    unit_m: float
    nodata: int
    elevation: np.ndarray
    dist: np.ndarray | None
    min_depth_m: float
    # package 38: a corridor tile spans four degrees and a quarter and nearly always holds
    # a shore, so its one shoalest sounding would read the keel's cells every tick over the
    # open sea; the build writes the shoalest sounding of each block of `min_block_cells`
    # cells too (NaN where a block is all land or unknown), and the short-circuit reads the
    # block's. None for a tile written without them (the regions', unchanged).
    min_blocks_m: np.ndarray | None = None
    min_block_cells: int = 0

    @classmethod
    def load(cls, path: Path) -> Tile:
        try:
            return cls._load(path)
        except (OSError, ValueError, EOFError, KeyError) as e:
            # package 112: a tile that cannot be read is named, never passed over (an empty
            # or broken file had raised numpy's words with no path)
            raise ChartError(f"the tile {path} cannot be read: {e}") from e

    @classmethod
    def _load(cls, path: Path) -> Tile:
        with np.load(path, allow_pickle=False) as z:  # a tile is arrays, never a pickle
            elevation = z["elevation"]
            if "predictor" in z.files and int(z["predictor"]) == 2:
                # the build's horizontal differencing undone: int16 wraps exactly
                elevation = np.cumsum(elevation.view(np.uint16), axis=1, dtype=np.uint16).view(
                    np.int16
                )
            return cls(
                level=int(z["level"]),
                south_sec=int(z["south_sec"]),
                west_sec=int(z["west_sec"]),
                cell_sec=float(z["cell_sec"]),
                unit_m=float(z["unit_m"]),
                nodata=int(z["nodata"]),
                elevation=np.ascontiguousarray(elevation),
                dist=z["dist"] if "dist" in z.files else None,
                min_depth_m=float(z["min_depth_m"]),
                min_blocks_m=z["min_blocks_m"] if "min_blocks_m" in z.files else None,
                min_block_cells=int(z["min_block_cells"]) if "min_block_cells" in z.files else 0,
            )

    @property
    def cells(self) -> int:
        return int(self.elevation.shape[0])

    def min_depth_about(self, row: int, col: int) -> float:
        """The shoalest sounding about a cell of the tile: the block's where the tile has
        blocks, else the tile's (NaN where all land or unknown)."""
        if self.min_blocks_m is None or self.min_block_cells <= 0:
            return self.min_depth_m
        # the build folded each block's neighbours into it (a ship at a block's edge has
        # her ends a cell off): one read
        n = self.min_block_cells
        return float(self.min_blocks_m[row // n, col // n])

    def filled_from(self, other: Tile) -> Tile:
        """This tile with its NODATA cells taken from another tile of the same place and
        grid (package 106a: a coarse layer beside the corridor, whose tiles in the row
        from 29.47 N are NODATA south of 31.9 N): the elevation and the distance where
        this one has nothing, and a block's shoalest sounding from the other where this
        one's block has none. Where this tile has data, its own cells stand, unchanged
        (within a cell of its data's edge a bilinear read now finds its four corners known:
        the seam)."""
        if (other.south_sec, other.west_sec, other.cell_sec) != (
            self.south_sec,
            self.west_sec,
            self.cell_sec,
        ) or other.elevation.shape != self.elevation.shape:
            raise ChartError(
                f"a layer beside the corridor gives the tile {self.south_sec}_{self.west_sec} "
                "on another grid"
            )
        unknown = self.elevation == self.nodata
        theirs = np.where(other.elevation == other.nodata, self.nodata, other.elevation)
        elevation = np.where(unknown, theirs, self.elevation).astype(self.elevation.dtype)
        dist = self.dist
        if dist is not None and other.dist is not None:
            dist = np.where(unknown, other.dist, dist).astype(dist.dtype)
        blocks = self.min_blocks_m
        if (
            blocks is not None
            and other.min_blocks_m is not None
            and other.min_blocks_m.shape == blocks.shape
            and other.min_block_cells == self.min_block_cells
        ):
            # the first's own block wherever it has one, so that nothing the first answered
            # moves; the other's where the first's block is all NODATA
            blocks = np.where(np.isnan(blocks), other.min_blocks_m, blocks).astype(blocks.dtype)
        return Tile(
            level=self.level,
            south_sec=self.south_sec,
            west_sec=self.west_sec,
            cell_sec=self.cell_sec,
            unit_m=self.unit_m,
            nodata=self.nodata,
            elevation=np.ascontiguousarray(elevation),
            dist=dist,
            min_depth_m=other.min_depth_m if math.isnan(self.min_depth_m) else self.min_depth_m,
            min_blocks_m=blocks,
            min_block_cells=self.min_block_cells,
        )


class Level:
    """One level's tiles under a folder, found by integer arithmetic on the position and
    held in a small cache once loaded."""

    def __init__(
        self,
        level: int,
        cell_sec: float,
        tile_cells: int,
        unit_m: float,
        folder: Path,
        names: set[str],
        cache_size: int = TILE_CACHE,
        paths: dict[str, Path] | None = None,
        use: str = "",
        beside: dict[str, list[Path]] | None = None,
    ):
        self.level = level
        self.cell_sec = cell_sec
        self.tile_cells = tile_cells
        self.span_sec = cell_sec * tile_cells
        self.unit_m = unit_m
        self.folder = folder
        # the tiles the manifest lists, each by its path (package 38: a level's tiles may
        # lie in more than one folder, the corridor's beside the Atlantic's at level 1,
        # and the tiles of several regions beside one another at levels 2 and 3)
        self.paths: dict[str, Path] = (
            dict(paths) if paths is not None else {n: folder / f"{n}.npz" for n in names}
        )
        self.names = set(self.paths)
        # package 106a: a tile's paths in the layers beside the corridor, which fill its
        # NODATA at load (`Tile.filled_from`)
        self.beside: dict[str, list[Path]] = dict(beside or {})
        self.use = use  # the level's `use` as the manifest states it, for the lookout's words
        self._cache: dict[tuple[int, int], Tile] = {}
        self._order: list[tuple[int, int]] = []
        self._cache_lock = threading.Lock()
        self.cache_size = cache_size

    def corner_of_cell(self, row: int, col: int) -> tuple[int, int]:
        """The tile corner (south_sec, west_sec) holding the global cell (row, col)."""
        ty, tx = row // self.tile_cells, col // self.tile_cells
        return (
            int(round(-90 * 3600 + ty * self.span_sec)),
            int(round(-180 * 3600 + tx * self.span_sec)),
        )

    def global_cell(self, lat: float, lon: float) -> tuple[float, float]:
        """The fractional global cell row and column of a point (cell centres at .5)."""
        row = (lat + 90.0) * 3600.0 / self.cell_sec
        col = (lon + 180.0) * 3600.0 / self.cell_sec
        return row, col

    def tile(self, south_sec: int, west_sec: int) -> Tile | None:
        key = (south_sec, west_sec)
        # The clock and the coast reader share the chart. A hit and its promotion
        # must be one operation, but neither reader should wait for the other's disk I/O.
        with self._cache_lock:
            cached = self._cached_tile(key)
            if cached is not None:
                return cached
        name = f"{south_sec}_{west_sec}"
        path = self.paths.get(name)
        if path is None or not path.exists():
            return None
        t = Tile.load(path)
        for more in self.beside.get(name, ()):
            if more.exists():
                t = t.filled_from(Tile.load(more))
        with self._cache_lock:
            # The other reader may have filled this same slot while we loaded it.
            cached = self._cached_tile(key)
            if cached is not None:
                return cached
            self._cache[key] = t
            self._order.append(key)
            if len(self._order) > self.cache_size:
                old = self._order.pop(0)
                self._cache.pop(old, None)
            return t

    def _cached_tile(self, key: tuple[int, int]) -> Tile | None:
        """Read and promote a tile with the level's cache lock held."""
        t = self._cache.get(key)
        if t is not None and self._order[-1] != key:
            self._order.remove(key)
            self._order.append(key)
        return t

    def tile_at(self, lat: float, lon: float) -> Tile | None:
        row, col = self.global_cell(lat, lon)
        return self.tile(*self.corner_of_cell(int(math.floor(row)), int(math.floor(col))))

    def has(self, lat: float, lon: float) -> bool:
        row, col = self.global_cell(lat, lon)
        s, w = self.corner_of_cell(int(math.floor(row)), int(math.floor(col)))
        return f"{s}_{w}" in self.paths

    def value(self, row: int, col: int) -> float | None:
        """The elevation in metres at a global cell (row, col), None where unknown."""
        s, w = self.corner_of_cell(row, col)
        t = self.tile(s, w)
        if t is None:
            return None
        r = row - int(round((s + 90 * 3600) / self.cell_sec))
        c = col - int(round((w + 180 * 3600) / self.cell_sec))
        v = int(t.elevation[r, c])
        if v == t.nodata:
            return None
        return v * t.unit_m

    def elevation_at(self, lat: float, lon: float) -> float | None:
        """Bilinear between the four cell centres about a point, across tile edges; the
        nearest cell where a corner is unknown; None where all four are."""
        fr, fc = self.global_cell(lat, lon)
        fr -= 0.5
        fc -= 0.5
        r0, c0 = int(math.floor(fr)), int(math.floor(fc))
        wr, wc = fr - r0, fc - c0
        v00 = self.value(r0, c0)
        v01 = self.value(r0, c0 + 1)
        v10 = self.value(r0 + 1, c0)
        v11 = self.value(r0 + 1, c0 + 1)
        corners = (v00, v01, v10, v11)
        if all(v is not None for v in corners):
            return (
                v00 * (1 - wr) * (1 - wc)
                + v01 * (1 - wr) * wc
                + v10 * wr * (1 - wc)
                + v11 * wr * wc
            )
        nearest = self.value(int(round(fr)), int(round(fc)))
        if nearest is not None:
            return nearest
        for v in corners:
            if v is not None:
                return v
        return None

    def dist_at(self, lat: float, lon: float) -> tuple[float, float] | None:
        """The distance to the shore in metres and the bearing toward it, from the
        distance field and its gradient over the neighbouring cells; None without a
        field or a tile."""
        fr, fc = self.global_cell(lat, lon)
        r, c = int(math.floor(fr)), int(math.floor(fc))
        centre = self._dist_cell(r, c)
        if centre is None:
            return None
        cell_ns = self.cell_sec * units.NAUTICAL_MILE / 60.0
        cell_ew = cell_ns * math.cos(math.radians(lat))
        # the gradient by central differences, one cell either way, in the same units
        e = self._dist_cell(r, c + 1)
        w = self._dist_cell(r, c - 1)
        n = self._dist_cell(r + 1, c)
        s = self._dist_cell(r - 1, c)
        gx = ((e if e is not None else centre) - (w if w is not None else centre)) / 2.0
        gy = ((n if n is not None else centre) - (s if s is not None else centre)) / 2.0
        # the field grows away from the shore: the shore lies down the gradient
        dx, dy = -gx * cell_ns / cell_ew, -gy
        if dx == 0.0 and dy == 0.0:
            bearing = 0.0
        else:
            bearing = math.degrees(math.atan2(dx, dy)) % 360.0
        return centre * cell_ns, bearing

    def _dist_cell(self, row: int, col: int) -> float | None:
        s, w = self.corner_of_cell(row, col)
        t = self.tile(s, w)
        if t is None or t.dist is None:
            return None
        r = row - int(round((s + 90 * 3600) / self.cell_sec))
        c = col - int(round((w + 180 * 3600) / self.cell_sec))
        if int(t.elevation[r, c]) == t.nodata:
            # beyond what the level's source covered (package 38: the corridor's tiles
            # reach past its fetch box): the field there knows no shore
            return None
        return float(t.dist[r, c])

    @property
    def cell_m(self) -> float:
        """A cell's width north and south in metres (a second of latitude is a sixtieth
        of a mile)."""
        return self.cell_sec * units.NAUTICAL_MILE / 60.0

    def dist_smooth(self, lat: float, lon: float) -> float | None:
        """The distance to the shore in metres at a point, bilinear between the four cell
        centres about it (package 37d): the field as a continuous one, for the coast's
        trend, where `dist_at` reads the one cell the point is in. None without a field
        or a tile under the point; a corner off the level's tiles takes the nearest
        known."""
        fr, fc = self.global_cell(lat, lon)
        fr -= 0.5
        fc -= 0.5
        r0, c0 = int(math.floor(fr)), int(math.floor(fc))
        wr, wc = fr - r0, fc - c0
        n = self.tile_cells
        ty, tx = r0 // n, c0 // n
        lr, lc = r0 - ty * n, c0 - tx * n
        if lr < n - 1 and lc < n - 1:
            # the four cells in one tile, which is nearly always: one lookup
            t = self.tile(
                int(round(-90 * 3600 + ty * self.span_sec)),
                int(round(-180 * 3600 + tx * self.span_sec)),
            )
            if t is None or t.dist is None or int(t.elevation[lr, lc]) == t.nodata:
                return None
            d = t.dist
            v00, v01 = float(d[lr, lc]), float(d[lr, lc + 1])
            v10, v11 = float(d[lr + 1, lc]), float(d[lr + 1, lc + 1])
        else:
            cells = (
                self._dist_cell(r0, c0),
                self._dist_cell(r0, c0 + 1),
                self._dist_cell(r0 + 1, c0),
                self._dist_cell(r0 + 1, c0 + 1),
            )
            known = [v for v in cells if v is not None]
            if not known:
                return None
            nearest = self._dist_cell(int(round(fr)), int(round(fc)))
            fill = nearest if nearest is not None else known[0]
            v00, v01, v10, v11 = (fill if v is None else v for v in cells)
        cells_off = (
            v00 * (1 - wr) * (1 - wc) + v01 * (1 - wr) * wc + v10 * wr * (1 - wc) + v11 * wr * wc
        )
        return cells_off * self.cell_m

    def land_window(self, r0: int, r1: int, c0: int, c1: int) -> tuple[np.ndarray, bool]:
        """Which cells of the block of global rows `r0` to `r1` and columns `c0` to `c1`
        (the upper bounds left out) stand above the datum, as a mask (package 37d, for
        `Chart.nearest_shore`), and whether every tile the block touches is known to
        this level; a cell of a tile the level has not is not land."""
        n = self.tile_cells
        mask = np.zeros((r1 - r0, c1 - c0), dtype=bool)
        whole = True
        for ty in range(r0 // n, (r1 - 1) // n + 1):
            for tx in range(c0 // n, (c1 - 1) // n + 1):
                t = self.tile(
                    int(round(-90 * 3600 + ty * self.span_sec)),
                    int(round(-180 * 3600 + tx * self.span_sec)),
                )
                if t is None:
                    whole = False
                    continue
                a, b = max(r0, ty * n), min(r1, (ty + 1) * n)
                c, d = max(c0, tx * n), min(c1, (tx + 1) * n)
                block = t.elevation[a - ty * n : b - ty * n, c - tx * n : d - tx * n]
                mask[a - r0 : b - r0, c - c0 : d - c0] = (block > 0) & (block != t.nodata)
        return mask, whole


# ---------------------------------------------------------------------------
# The land's heights (package 147): a layer of its own beside the depth tiles
# ---------------------------------------------------------------------------

# The heights of the land for the view, from the land's height model (the manifest's
# source `copernicus_dem_glo30`), in a layer of their own: `data/charts/heights/<layer>/`,
# never written into the tiles the game sails by. Within a cell of the shore the depth
# lookup is bilinear between cell centres, so a land cell's height enters the water's
# depth beside it; heights written there moved a track's least at Setubal from 1.13 m to
# -2.56 m (package 147's step 0, the fast tier on raised land). The layer holds land the
# chart has above the highest tide only, each cell at least a decimetre over it, as uint16
# decimetres above the chart's datum (0 to 6,553.5 m: no mountain clipped); 0 is "not
# held": the sea, the intertidal, and land with no height built (never the depth tiles' fill).
#
# Each layer is a grid by its key: "2" the level-2 grid itself (3" cells, centred on the
# cell as the depth tiles' are, each the mean of the model's surface over the cell); "1s"
# the model's own samples on whole arc-seconds (a harbour's piece, the lead's ruling of
# 2026-12-11: at Cartagena the 1" layer is a third of a 0.5" one's bytes and reads the
# model's surface to 0.02 m in the mean, where 0.5" cells read it to 5 m on the cliffs).
# Finest first. Tiles of 512 by 512, named by their first row's and column's arc-seconds.
HEIGHT_LAYERS: dict[str, tuple[float, float]] = {
    # key: (the step in arc-seconds, where a value stands within its step: 0.5 a cell's
    # centre, 0.0 the step's own line)
    "1s": (1.0, 0.0),
    "2": (3.0, 0.5),
}
HEIGHT_TILE_CELLS = 512
HEIGHT_UNIT_M = 0.1


def _npy_header(f: Any) -> tuple[tuple[int, ...], bool, np.dtype]:
    """An array's shape, order and type from its header alone, before any data is read."""
    version = np.lib.format.read_magic(f)
    if version == (1, 0):
        return np.lib.format.read_array_header_1_0(f, max_header_size=1024)
    if version == (2, 0):
        return np.lib.format.read_array_header_2_0(f, max_header_size=1024)
    raise ValueError(f"an array of format {version}")


def _small_member(zf: zipfile.ZipFile, member: str) -> np.ndarray:
    """A tile's small member (a key, a number), read within bounds and never as a pickle."""
    info = zf.getinfo(member)
    if info.file_size > 4096:
        raise ValueError(f"a member {member} of {info.file_size} bytes")
    with zf.open(info) as f:
        return np.lib.format.read_array(f, allow_pickle=False)


def _read_heights_tile(data: bytes, key: str, name: str) -> np.ndarray:
    """One heights tile's differenced decimetres, from its file's bytes, read within bounds:
    the archive's members by their stated sizes, each array's shape and type from its header
    before its data, so a damaged or hostile file is refused in words and never inflated
    whole; and the tile's own members (its key, its first row's and column's arc-seconds, its
    step, where a value stands within its step, its unit) the ones its name and its layer
    say (the lead's list of 19:46, C3)."""
    n = HEIGHT_TILE_CELLS
    step, offset = HEIGHT_LAYERS[key]
    south, west = (int(x) for x in name.split("_"))
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        info = zf.getinfo("heights_dm.npy")
        if info.file_size > n * n * 2 + 4096:
            raise ValueError(f"heights of {info.file_size} bytes inflated, not {n} by {n}")
        with zf.open(info) as f:
            shape, fortran, dtype = _npy_header(f)
            if dtype != np.dtype(np.uint16) or shape != (n, n):
                raise ValueError(f"heights of {shape} {dtype}, not {n} by {n} uint16 decimetres")
            body = f.read(n * n * 2)
        if len(body) != n * n * 2:
            raise ValueError(f"heights cut short at {len(body)} bytes")
        raw = np.frombuffer(body, dtype=np.uint16).reshape((n, n), order="F" if fortran else "C")
        own = {
            "layer": key,
            "south_sec": south,
            "west_sec": west,
            "step_sec": step,
            "offset": offset,
            "unit_m": HEIGHT_UNIT_M,
        }
        for member, want in own.items():
            got = _small_member(zf, f"{member}.npy")
            if got.shape != () or (str(got) if isinstance(want, str) else got.item()) != want:
                raise ValueError(f"its {member} is {got!r}, not {want!r}")
    return np.ascontiguousarray(raw)


class HeightLayer:
    """One layer of the land's heights: its tiles by name, read on demand and kept in a
    small cache, each array the heights in decimetres (0 where none is held); and the boxes
    of the pieces built on it, where its answers stand."""

    def __init__(
        self,
        key: str,
        paths: dict[str, Path],
        cache_size: int = TILE_CACHE,
        recorded: dict[str, tuple[int, str]] | None = None,
        boxes: list[dict[str, float]] | None = None,
    ):
        if key not in HEIGHT_LAYERS:
            raise ChartError(f"no heights layer '{key}' (the layers: {', '.join(HEIGHT_LAYERS)})")
        self.key = key
        self.step_sec, self.offset = HEIGHT_LAYERS[key]
        self.span_sec = self.step_sec * HEIGHT_TILE_CELLS
        self.paths = dict(paths)
        # each tile's bytes and SHA-256 as the manifest records them, checked on load (the
        # lead's word of 19:46, B1: a tile rebuilt with one value 100 m higher loaded in
        # silence and served 214.3 m for 114.3)
        self.recorded = dict(recorded or {})
        self.boxes = list(boxes or [])
        self._cache: dict[str, np.ndarray] = {}
        self._order: list[str] = []
        self._cache_lock = threading.Lock()
        self.cache_size = cache_size

    def check_listed(self) -> None:
        """Every tile the manifest lists on the disk with the bytes it records, checked when
        the chart loads (package 147, step 4; the lead's ruling of 2026-12-18, 23:07: a tile
        damaged with its manifest line unchanged no longer moves the rules' fingerprint, so
        it is found at load, not first at a read in play). A stat of each file, no read: the
        SHA-256 stays checked at a tile's first read (`_array`), and the audit tool checks
        every tile whole (`tools/audit_chart.py`, check (i))."""
        for name in sorted(self.paths):
            path = self.paths[name]
            try:
                size = path.stat().st_size
            except FileNotFoundError:
                raise ChartError(
                    f"the heights tile {path} is listed in the manifest and is not on the disk"
                ) from None
            except OSError as e:
                raise ChartError(f"the heights tile {path} cannot be read: {e}") from e
            want = self.recorded.get(name)
            if want is not None and size != want[0]:
                raise ChartError(
                    f"the heights tile {path} cannot be read: {size} bytes, where the manifest "
                    f"records {want[0]}"
                )

    def covers(self, lat: float, lon: float) -> bool:
        """Whether a piece built on this layer has the point in its box (a sample on the
        box's own edge in it, whatever the float's last digit)."""
        e = 1e-9
        return any(
            b["south"] - e <= lat <= b["north"] + e and b["west"] - e <= lon <= b["east"] + e
            for b in self.boxes
        )

    def global_index(self, lat: float, lon: float) -> tuple[float, float]:
        """The fractional global row and column of a point: whole numbers at the values."""
        row = (lat + 90.0) * 3600.0 / self.step_sec - self.offset
        col = (lon + 180.0) * 3600.0 / self.step_sec - self.offset
        return row, col

    def _array(self, ty: int, tx: int) -> np.ndarray | None:
        name = (
            f"{int(round(-90 * 3600 + ty * self.span_sec))}_"
            f"{int(round(-180 * 3600 + tx * self.span_sec))}"
        )
        with self._cache_lock:
            a = self._cache.get(name)
            if a is not None:
                return a
        path = self.paths.get(name)
        if path is None:
            return None  # no tile listed here: nothing held
        if not path.exists():
            # a tile the manifest lists and the disk lacks is an error, never a fallback to
            # a coarser layer in silence (the lead's reader: Roldan read 452.9 m for 459.3)
            raise ChartError(
                f"the heights tile {path} is listed in the manifest and is not on the disk"
            )
        try:
            want = self.recorded.get(name)
            size = path.stat().st_size
            if want is not None and size != want[0]:
                raise ValueError(f"{size} bytes, where the manifest records {want[0]}")
            if size > 4 * HEIGHT_TILE_CELLS * HEIGHT_TILE_CELLS:
                raise ValueError(f"{size} bytes, more than a tile can be")
            data = path.read_bytes()
            if want is not None and hashlib.sha256(data).hexdigest() != want[1]:
                raise ValueError("its SHA-256 is not the one the manifest records")
            raw = _read_heights_tile(data, self.key, name)
        except (OSError, ValueError, EOFError, KeyError, zipfile.BadZipFile, zlib.error) as e:
            raise ChartError(f"the heights tile {path} cannot be read: {e}") from e
        a = np.cumsum(raw, axis=1, dtype=np.uint16)  # the build's differencing undone
        with self._cache_lock:
            cached = self._cache.get(name)
            if cached is not None:
                return cached
            self._cache[name] = a
            self._order.append(name)
            if len(self._order) > self.cache_size:
                self._cache.pop(self._order.pop(0), None)
            return a

    def value(self, row: int, col: int) -> float | None:
        """The height in metres held at a global row and column, None where none is."""
        n = HEIGHT_TILE_CELLS
        a = self._array(row // n, col // n)
        if a is None:
            return None
        v = int(a[row % n, col % n])
        return v * HEIGHT_UNIT_M if v else None

    def window(self, r0: int, r1: int, c0: int, c1: int) -> np.ndarray:
        """The heights in metres over global rows `r0` to `r1` and columns `c0` to `c1`
        (the upper bounds left out), NaN where none is held."""
        n = HEIGHT_TILE_CELLS
        out = np.full((r1 - r0, c1 - c0), np.nan, dtype=np.float32)
        for ty in range(r0 // n, (r1 - 1) // n + 1):
            for tx in range(c0 // n, (c1 - 1) // n + 1):
                a = self._array(ty, tx)
                if a is None:
                    continue
                ra, rb = max(r0, ty * n), min(r1, (ty + 1) * n)
                ca, cb = max(c0, tx * n), min(c1, (tx + 1) * n)
                block = a[ra - ty * n : rb - ty * n, ca - tx * n : cb - tx * n]
                out[ra - r0 : rb - r0, ca - c0 : cb - c0] = np.where(
                    block > 0, block.astype(np.float32) * HEIGHT_UNIT_M, np.nan
                )
        return out


class LandHeights(NamedTuple):
    """A window of the land's heights (`Chart.land_heights_window`): `heights` in metres,
    NaN where no height is held or the cell is water; `land` True where the chart has land
    at the cell's centre; `built` True where a piece's layer is built there. Four cases, told
    apart without guessing (the lead's ruling of 2026-12-11, 21:00):

    - water: `~land`;
    - land with a built height: `land & isfinite(heights)`;
    - land where a layer is built and holds no height: `land & built & isnan(heights)`. The
      layer holds a cell only where the chart's own grid of the layer's step reads ground
      above the highest tide there (for "1s", the chart at the sample; for "2", level 2's
      own cell). `land` is the chart's test at the centre, by its finest level, so on a
      coarser layer such a cell may stand above the tide by the finer level while its own
      cell is under water (12 of level 2's 116 such cells in Cartagena's piece, the lead's
      reader of 2026-12-12). The depth chart's own height (`elevation_at`) is the caller's
      there;
    - land where no layer is built: `land & ~built`."""

    heights: np.ndarray
    land: np.ndarray
    built: np.ndarray


# ---------------------------------------------------------------------------
# The chart
# ---------------------------------------------------------------------------


def load_manifest(root: Path = CHARTS_DIR) -> dict[str, Any]:
    path = root / "manifest.yaml"
    if not path.exists():
        raise ChartError(f"no chart data: {path} is missing (run tools/build_charts.py)")
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(doc, dict) or "regions" not in doc:
        raise ChartError(f"{path}: not a chart manifest")
    return doc


_CHARTS: dict[tuple[str, str], Chart] = {}


def load_chart(region: str, root: Path = CHARTS_DIR) -> Chart:
    """The chart by its name in the manifest, shared between Worlds (the tiles are
    read-only; each World keeps its own position): a chart of the manifest's `charts:`
    (the regions it names and the corridor under them) or a region's name, which is a
    chart of that one region (package 38; the parameter keeps its name)."""
    key = (str(root), region)
    chart = _CHARTS.get(key)
    if chart is None:
        chart = Chart(region, load_manifest(root), root)
        _CHARTS[key] = chart
    return chart


def chart_names(manifest: dict[str, Any]) -> list[str]:
    """What `load_chart` accepts: the charts, then the regions, in the manifest's order."""
    return list(manifest.get("charts") or {}) + list(manifest.get("regions") or {})


# The manifest as `chart_holding` reads it (package 118): read once for each state of the
# file, keyed on its path, its time of modification and its size, so that a manifest
# regenerated or a test's own is never served stale. A World read from a checkpoint asks
# `chart_holding` for each of its hulls, and the file read again each time was nearly the
# whole cost of a copy of the world (three quarters of a second a hull). Only this reader
# shares it, and it only reads; `load_manifest` gives every other caller its own.
_MANIFESTS: dict[tuple[str, int, int], dict[str, Any]] = {}


def _manifest_read(root: Path) -> dict[str, Any]:
    path = root / "manifest.yaml"
    try:
        st = path.stat()
    except OSError:
        return load_manifest(root)  # its own words for a missing manifest
    key = (str(path.resolve()), st.st_mtime_ns, st.st_size)
    doc = _MANIFESTS.get(key)
    if doc is None:
        doc = load_manifest(root)
        _MANIFESTS[key] = doc
    return doc


def chart_holding(region: str, root: Path = CHARTS_DIR) -> str:
    """The name of the chart in play for a scenario that names a region (package 45, the
    owner's question 3 of gate m6a: the chart shows one region where the game should show
    the world as built): the first chart of the manifest's `charts:` that holds the region,
    so that `region: channel-west` means the region she starts in on the whole chart; the
    region's own name where no chart holds it (a chart of that one region, as package 38
    had it), and a chart's own name as given. A scenario that wants one region alone says
    `chart: <region>` outright, which only a test should."""
    manifest = _manifest_read(root)
    if region in (manifest.get("charts") or {}):
        return region
    for name, spec in (manifest.get("charts") or {}).items():
        if region in [str(r) for r in (spec.get("regions") or [])]:
            return str(name)
    return region


def _present(entry: dict[str, Any] | None, root: Path) -> dict[str, Path]:
    """The tiles of a manifest entry (the world's, the Atlantic's or a corridor's) that are
    actually present on disk, by name and path: the world and the Atlantic are the tool's
    and not committed (spec M5 §10), the corridor is (spec M6 §26), and the runtime reads
    what is there and nothing else."""
    if not entry or not entry.get("tiles"):
        return {}
    folder = root / str(entry.get("folder") or f"tiles/{entry['level']}")
    out = {}
    for t in entry["tiles"]:
        path = folder / f"{t['name']}.npz"
        if path.exists():
            out[str(t["name"])] = path
    return out


def _crossings(x0: float, dx: float, every: float, off: float) -> set[float]:
    """The fractions t in (0, 1) at which x0 + dx * t crosses a line (k + off) * every, k
    whole (package 111's ruling 1: the places a line's surface may change its formula)."""
    if dx == 0.0 or every <= 0.0:
        return set()
    lo, hi = min(x0, x0 + dx), max(x0, x0 + dx)
    k0 = math.floor(lo / every - off)
    k1 = math.ceil(hi / every - off)
    out = set()
    for kk in range(k0, k1 + 1):
        t = ((kk + off) * every - x0) / dx
        if 0.0 < t < 1.0:
            out.add(t)
    return out


@dataclass
class LinePiece:
    """A piece of a line within which the chart's surface is one quadratic of the
    distance along it, or a constant (`Chart._line_pieces`): fractions t0 to t1 of a chord
    straight in degrees from (lat0, lon0) by (dlat, dlon), the chord beginning `along0`
    metres along the line and `chord_m` long."""

    chart: Any
    lat0: float
    lon0: float
    dlat: float
    dlon: float
    t0: float
    t1: float
    along0: float
    chord_m: float

    def at(self, t: float) -> Position:
        return Position(self.lat0 + self.dlat * t, _wrap(self.lon0 + self.dlon * t))

    def depth(self, t: float) -> float | None:
        e = self.chart.elevation_at(self.at(t))
        return None if e is None else -e

    def along_m(self, t: float) -> float:
        return self.along0 + self.chord_m * t

    def first_under(self, wants_m: float) -> float | None:
        """The first fraction t within the piece where its depth is under `wants_m`, by the
        quadratic through its ends and its middle (exact on a bilinear piece, and on a
        constant one); None where it is nowhere under."""
        tm = 0.5 * (self.t0 + self.t1)
        d0, dm, d1 = self.depth(self.t0), self.depth(tm), self.depth(self.t1)
        if d0 is not None and d0 < wants_m:
            return self.t0
        if d0 is None or dm is None or d1 is None:
            for d, t in ((dm, tm), (d1, self.t1)):
                if d is not None and d < wants_m:
                    return t
            return None
        # d(u) = A u^2 + B u + C on u in [0, 1] across the piece, C = d0
        big_a = 2.0 * (d0 - 2.0 * dm + d1)
        big_b = d1 - d0 - big_a
        c = d0 - wants_m
        roots: list[float] = []
        if abs(big_a) < 1e-12:
            if abs(big_b) > 1e-12:
                roots.append(-c / big_b)
        else:
            disc = big_b * big_b - 4.0 * big_a * c
            if disc >= 0.0:
                r = math.sqrt(disc)
                roots += [(-big_b - r) / (2.0 * big_a), (-big_b + r) / (2.0 * big_a)]
        for u in sorted(u for u in roots if 0.0 <= u <= 1.0):
            # the first crossing downward: just beyond it the depth is under the draught
            v = min(1.0, u + 1e-9)
            if big_a * v * v + big_b * v + c < 0.0 or u >= 1.0:
                return self.t0 + u * (self.t1 - self.t0)
        return None

    def readings(self) -> list[tuple[float, Position]]:
        """The depths that hold the piece's least: its ends, its middle and, where the
        quadratic through the three turns to a least within it, its turning point."""
        tm = 0.5 * (self.t0 + self.t1)
        d0, dm, d1 = self.depth(self.t0), self.depth(tm), self.depth(self.t1)
        out = [
            (d, self.at(t)) for d, t in ((d0, self.t0), (dm, tm), (d1, self.t1)) if d is not None
        ]
        if d0 is not None and dm is not None and d1 is not None:
            curv = d0 - 2.0 * dm + d1
            if curv > 1e-12:
                u = 0.5 * (1.0 + (d0 - d1) / (2.0 * curv))
                if 0.0 < u < 1.0:
                    tv = self.t0 + u * (self.t1 - self.t0)
                    dv = self.depth(tv)
                    if dv is not None:
                        out.append((dv, self.at(tv)))
        return out


class Chart:
    def __init__(self, region: str, manifest: dict[str, Any], root: Path = CHARTS_DIR):
        regions = manifest.get("regions") or {}
        charts = manifest.get("charts") or {}
        corridors = manifest.get("corridors") or {}
        if region in charts:
            spec = charts[region]
            self.regions: list[str] = [str(r) for r in (spec.get("regions") or [])]
            missing = [r for r in self.regions if r not in regions]
            if missing:
                raise ChartError(
                    f"the chart '{region}' names the region(s) {', '.join(missing)}, which the "
                    f"manifest has not (it has: {', '.join(sorted(regions)) or 'none'})"
                )
            # package 112: the chart's coarse layers as one ordered list (`layers:`), or,
            # as every chart before it, `corridor:` and then `corridors_beside:` (106a's
            # form), read as that list; never both forms in one chart
            if "layers" in spec and ("corridor" in spec or "corridors_beside" in spec):
                raise ChartError(
                    f"the chart '{region}' names its layers twice (`layers:` beside "
                    "`corridor:` or `corridors_beside:`): give the one ordered list"
                )
            if "layers" in spec:
                names = [str(n) for n in spec.get("layers") or []]
            else:
                first = spec.get("corridor")
                names = ([str(first)] if first else []) + [
                    str(n) for n in spec.get("corridors_beside") or []
                ]
            self.layers: list[dict[str, Any]] = []
            for name in names:
                if name not in corridors:
                    raise ChartError(
                        f"the chart '{region}' names the layer '{name}', which the manifest has not"
                    )
                self.layers.append(corridors[name])
            self.spec = dict(spec)
        elif region in regions:
            self.regions = [region]
            self.layers = []
            self.spec = regions[region]
        else:
            known = ", ".join(chart_names(manifest)) or "none"
            raise ChartError(f"no chart region named '{region}' (the manifest has: {known})")
        # the first layer and the layers after it, by the names the readers know (106a's)
        self.corridor: dict[str, Any] | None = self.layers[0] if self.layers else None
        self.corridors_beside: list[dict[str, Any]] = self.layers[1:]
        # `region` keeps the name the chart was loaded by (a chart's or a region's), for
        # the browser's block and the drivers' lines; `regions` are the regions it holds
        self.region = region
        self.name = region
        self.manifest = manifest
        self.root = root
        self.region_specs: dict[str, dict[str, Any]] = {r: regions[r] for r in self.regions}
        # the bounds of the whole: the envelope of the regions and the corridor
        boxes = [self.region_specs[r]["bounds"] for r in self.regions]
        boxes += [c["bounds"] for c in self.layers]
        if not boxes:
            raise ChartError(f"the chart '{region}' holds no region and no corridor")
        self.bounds = (
            min(float(b["south"]) for b in boxes),
            max(float(b["north"]) for b in boxes),
            min(float(b["west"]) for b in boxes),
            max(float(b["east"]) for b in boxes),
        )
        self.region_bounds: dict[str, tuple[float, float, float, float]] = {
            r: (
                float(s["bounds"]["south"]),
                float(s["bounds"]["north"]),
                float(s["bounds"]["west"]),
                float(s["bounds"]["east"]),
            )
            for r, s in self.region_specs.items()
        }
        # the levels, finest first, with the tiles the manifest lists: every region's at
        # levels 2 and 3; then the coarse layers in the chart's order (package 112): at
        # each level the first layer that lists a tile answers in it, and a later layer
        # listing the same tile fills only its NODATA cells at load (`Tile.filled_from`,
        # 106a's rule made the rule of every layer), while a tile no earlier layer lists
        # is the later layer's own; then, where no layer lists a tile, the Atlantic's level
        # 1 and the world's level 0, which the tool builds and git does not keep. The
        # world lies under a chart of the manifest's `charts:` only: a chart of one region
        # (a checkpoint's reload of a Channel save) keeps its regions' levels alone, so
        # that it answers exactly as it did whatever the world's tiles on the disk.
        self.levels: list[Level] = []
        level_specs = manifest.get("levels") or {}
        listed: dict[int, dict[str, Path]] = {}
        for r in self.regions:
            for lv, tiles in (self.region_specs[r].get("tiles") or {}).items():
                folder = root / "tiles" / str(int(lv))
                listed.setdefault(int(lv), {}).update(
                    {str(t["name"]): folder / f"{t['name']}.npz" for t in tiles}
                )
        beside: dict[int, dict[str, list[Path]]] = {}
        for entry in self.layers:
            lv_tiles = listed.setdefault(int(entry["level"]), {})
            for tname, path in _present(entry, root).items():
                if tname in lv_tiles:
                    beside.setdefault(int(entry["level"]), {}).setdefault(tname, []).append(path)
                else:
                    lv_tiles[tname] = path
        untracked = [manifest.get("atlantic")]
        if region in charts:
            untracked.append(manifest.get("world"))
        for entry in untracked:
            present = _present(entry, root)
            if present:
                lv_tiles = listed.setdefault(int(entry["level"]), {})
                for tname, path in present.items():
                    lv_tiles.setdefault(tname, path)
        for lv in sorted(listed, reverse=True):
            spec = level_specs.get(str(lv)) or {}
            self.levels.append(
                Level(
                    lv,
                    float(spec.get("cell_sec")),
                    int(spec.get("tile_cells", 512)),
                    float(spec.get("unit_m", 1.0)),
                    root / "tiles" / str(lv),
                    set(listed[lv]),
                    paths=listed[lv],
                    use=str(spec.get("use", "")),
                    beside=beside.get(lv),
                )
            )
        # package 147: the land's heights, a layer of their own beside the levels, read by
        # `land_height_at` alone (no reader of depth reads them)
        hpaths: dict[str, dict[str, Path]] = {}
        hrecorded: dict[str, dict[str, tuple[int, str]]] = {}
        hboxes: dict[str, list[dict[str, float]]] = {}
        for r in self.regions:
            hspec = self.region_specs[r].get("heights") or {}
            for key, tiles in (hspec.get("tiles") or {}).items():
                folder = root / "heights" / str(key)
                hpaths.setdefault(str(key), {}).update(
                    {str(t["name"]): folder / f"{t['name']}.npz" for t in tiles}
                )
                hrecorded.setdefault(str(key), {}).update(
                    {str(t["name"]): (int(t["bytes"]), str(t["sha256"])) for t in tiles}
                )
            for piece in (hspec.get("pieces") or {}).values():
                for key in piece.get("layers") or []:
                    hboxes.setdefault(str(key), []).append(
                        {k: float(v) for k, v in piece["box"].items()}
                    )
        self.heights: list[HeightLayer] = [
            HeightLayer(k, hpaths[k], recorded=hrecorded.get(k), boxes=hboxes.get(k))
            for k in HEIGHT_LAYERS
            if k in hpaths
        ]
        for layer in self.heights:
            layer.check_listed()  # each listed tile on the disk at its size (step 4)
        # the features of every region and their index, together; an id given twice
        # across regions is an error at load, in words
        self.features: dict[str, Feature] = {}
        self.region_of: dict[str, str] = {}
        self.index_cell_deg = 0.25
        self.index: dict[str, list[str]] = {}
        self.coast_paths: list[Path] = []
        for r in self.regions:
            rspec = self.region_specs[r]
            fpath = root / rspec["features"]
            if fpath.exists():
                doc = yaml.safe_load(fpath.read_text(encoding="utf-8")) or {}
                for d in doc.get("features") or []:
                    f = Feature.from_dict(d)
                    if f.id in self.features:
                        raise ChartError(
                            f"the feature id '{f.id}' is given in both {self.region_of[f.id]} "
                            f"and {r}; ids are unique across the regions of a chart"
                        )
                    self.features[f.id] = f
                    self.region_of[f.id] = r
            ipath = root / rspec.get("index", "")
            if rspec.get("index") and ipath.exists():
                idx = json.loads(ipath.read_text(encoding="utf-8"))
                cell = float(idx.get("cell_deg", 0.25))
                if self.index and cell != self.index_cell_deg:
                    raise ChartError(
                        f"{ipath}: the index's cell is {cell} degrees where the chart's other "
                        f"regions use {self.index_cell_deg}"
                    )
                self.index_cell_deg = cell
                for key, ids in (idx.get("cells") or {}).items():
                    self.index.setdefault(key, []).extend(str(i) for i in ids)
            else:
                for f in self.features.values():
                    if self.region_of[f.id] == r:
                        self.index.setdefault(self._cell_key(f.lat_deg, f.lon_deg), []).append(f.id)
            if rspec.get("coast"):
                self.coast_paths.append(root / rspec["coast"])
        # the features taller than the search's reach (package 39e: the Peak of Pico),
        # looked for at every look beside the index's
        self.tall: list[Feature] = [f for f in self.features.values() if f.height > SEARCH_HEIGHT_M]
        # the one region's coast, as the browser's block read it before package 38
        self.coast_path = self.coast_paths[0] if self.coast_paths else root / ""

    # -- geometry ---------------------------------------------------------------------

    def contains(self, pos: Position) -> bool:
        s, n, w, e = self.bounds
        return s <= pos.lat_deg <= n and w <= pos.lon_deg <= e

    def bounds_words(self) -> str:
        s, n, w, e = self.bounds
        if e <= 0:
            return f"{s:g} to {n:g} N, {abs(w):g} to {abs(e):g} W"
        if w < 0:
            # across the meridian (package 79b: the Channel's east block reaches 2.5 E)
            return f"{s:g} to {n:g} N, {abs(w):g} W to {e:g} E"
        return f"{s:g}-{n:g} N, {w:g}-{e:g} E"

    def _cell_key(self, lat: float, lon: float) -> str:
        d = self.index_cell_deg
        return f"{math.floor(lat / d)},{math.floor(lon / d)}"

    def _finest_level(self, pos: Position) -> Level | None:
        for lv in self.levels:
            if lv.has(pos.lat_deg, pos.lon_deg):
                return lv
        return None

    def level_at(self, pos: Position) -> int | None:
        """The finest level with a tile under the point (3 a harbour patch, 2 a region,
        1 the corridor or the Atlantic, 0 the world); None beyond the chart."""
        lv = self._finest_level(pos)
        return None if lv is None else lv.level

    def use_at(self, pos: Position) -> str:
        """What the finest level under the point is for, as the manifest states it
        (package 38; spec M6 §26: "the lookout's words are honest about it, by the
        level's `use`"): 'harbour patches', 'a region: coast and approaches', 'the
        Atlantic: passages and landfalls', ''; the lookout names the land at a headland's
        scale and no rock by name where the corridor's cells are the finest."""
        lv = self._finest_level(pos)
        return "" if lv is None else lv.use

    def cell_m_at(self, pos: Position) -> float | None:
        """The width of a cell of the finest level under the point, metres north and
        south: the grain of what the chart can say there; None beyond the chart."""
        lv = self._finest_level(pos)
        return None if lv is None else lv.cell_m

    def region_at(self, pos: Position) -> str | None:
        """The region of the chart whose bounds hold the point, the first in the chart's
        order where two overlap; None over the corridor alone or beyond the chart."""
        for r in self.regions:
            s, n, w, e = self.region_bounds[r]
            if s <= pos.lat_deg <= n and w <= pos.lon_deg <= e:
                return r
        return None

    # -- depth here (C §5.5) ------------------------------------------------------------

    def elevation_at(self, pos: Position) -> float | None:
        """The bed's height in metres above the datum (negative under water), from the
        finest level with a tile here; None where no level knows."""
        for lv in self.levels:
            if not lv.has(pos.lat_deg, pos.lon_deg):
                continue
            v = lv.elevation_at(pos.lat_deg, pos.lon_deg)
            if v is not None:
                return v
        return None

    def land_height_at(self, pos: Position) -> float | None:
        """The land's height above the chart's datum in metres (package 147, for the view),
        with three answers a caller tells apart without guessing (the lead's rulings of
        2026-12-11, 16:16 and 19:46):

        - None: water. The chart reads the point below the datum, or knows nothing there.
        - A number: land with a built height.
        - NaN: land with no height at this point. Test it with `math.isnan`;
          `heights_built_at` tells its two cases apart. True: built, and no height at this
          point: the sample nearest it is ground between the chart's datum and the highest
          tide, which the layer does not hold, or no held sample is left within a cell of
          it. At a sample's own point that ground is the point's; between samples the
          point's own ground may stand higher (the engine's reader found one 16.31 m above
          the datum, its nearest sample between the tides), and a point between the tides
          may read a number from held samples beside it. A caller takes the depth chart's
          own height there (`elevation_at`). False: land where no layer is built.

        The depth tiles' smooth fill is not a height of the land and is never returned.

        The layer read is the finest layer built there: the finest whose piece has the
        point in its box; inside a 1" piece a sample it does not hold never falls through to
        level 2's. Its four samples about the point are each held (land the layer holds),
        water (the chart reads water at the sample: it stands at the datum, whatever the
        layer holds there) or unheld land. Where all four are held or water, the answer is
        bilinear among them. Else the unheld ones, and any sample more than one cell from
        the point, are left out and the rest weighed again; NaN where the nearest sample is
        unheld land or none held is left. No height comes from a sample more than a cell
        away.

        A point and a window (`land_heights_window`) agree at the finest layer's own
        samples: there the answer is the window's cell. A window of a coarser layer is that
        layer's own grid, and inside a finer piece a point is not answered from it: at level
        2's 16,128 cell centres in Cartagena's 1" piece the two agree on water at every one,
        and on land differ in case at 30 (21 where the window is NaN and the point a number,
        9 the other way) and, where both give numbers (9,095), by 0.53 m in the median and
        10.6 m at most (the engine's reader of 2026-12-12). Outside every finer piece the
        coarser window is the finest layer built there, and agrees.

        NaN and not None, because None is water; NaN and not a raising, because "no height
        here" is an everyday answer over most of the chart, not a fault. No reader of depth
        calls this."""
        e = self.elevation_at(pos)
        if e is None or e < 0.0:
            return None
        layer = next((x for x in self.heights if x.covers(pos.lat_deg, pos.lon_deg)), None)
        if layer is None:
            return math.nan
        fr, fc = layer.global_index(pos.lat_deg, pos.lon_deg)
        r0, c0 = int(math.floor(fr)), int(math.floor(fc))
        wr, wc = fr - r0, fc - c0
        corners = []  # (weight, distance in cells, value: a number, 0.0 water, None unheld)
        for dr, dc in ((0, 0), (0, 1), (1, 0), (1, 1)):
            w = (wr if dr else 1 - wr) * (wc if dc else 1 - wc)
            dist = math.hypot(dr - wr, dc - wc)
            r, c = r0 + dr, c0 + dc
            lat = (r + layer.offset) * layer.step_sec / 3600.0 - 90.0
            lon = (c + layer.offset) * layer.step_sec / 3600.0 - 180.0
            ce = self.elevation_at(Position(lat, lon))
            if ce is None or ce < 0.0:
                v: float | None = 0.0  # the water's edge stands at the datum
            else:
                v = layer.value(r, c) if layer.covers(lat, lon) else None
            corners.append((w, dist, v))
        nearest = max(corners, key=lambda x: x[0])
        if nearest[2] is None:
            return math.nan
        if any(v is None for _, _, v in corners):
            corners = [x for x in corners if x[2] is not None and x[1] <= 1.0]
        # a held value is always above the datum (the highest tide and a decimetre), so a
        # corner over 0 is a held one; with none left, no height is built here
        total = sum(w for w, _, _ in corners)
        if total <= 0.0 or not any(v for _, _, v in corners):
            return math.nan
        return sum(w * v for w, _, v in corners) / total

    def heights_built_at(self, pos: Position) -> bool:
        """Whether a piece's heights layer is built at the point: the point reader's match
        for the window's `built` (the lead's ruling of 2026-12-11, 21:00). Where the chart has
        land and `land_height_at` answers NaN, this tells the two cases apart: True, built,
        and no height at this point, the sample that decides it being between the tides
        (between samples the point's own ground may stand higher; a caller takes the depth
        chart's own height, `elevation_at`); False, land where no layer is built."""
        return any(x.covers(pos.lat_deg, pos.lon_deg) for x in self.heights)

    def land_heights_window(self, key: str, r0: int, r1: int, c0: int, c1: int) -> LandHeights:
        """The heights layer `key` over its global rows `r0` to `r1` and columns `c0` to
        `c1` (the upper bounds left out), for the view's grid (package 147). The window is
        answered from the layer asked for, on its own grid; a point (`land_height_at`) is
        answered from the finest layer built there, so the two agree at the finest layer's
        samples and, for a coarser layer's window inside a finer piece, on water but not
        always on land: by 0.53 m in the median and 10.6 m at most at level 2's centres in
        Cartagena's 1" piece, and in case at 30 of 16,128 (the engine's reader of
        2026-12-12; `land_height_at` gives the measure whole). Each cell is answered alone,
        by the case of its own centre, with nothing smoothed across a piece's edge (the
        lead's rulings of 2026-12-11, 16:16 and 21:00), four cases:

        - water: `land` False, `heights` NaN;
        - land with a built height: `land` True, `heights` the metres the layer holds;
        - land where the layer is built and holds no height: `land` and `built` True,
          `heights` NaN. The layer holds a cell only where the chart's own grid of the
          layer's step reads ground above the highest tide (for "1s", the chart at the
          sample; for "2", level 2's own cell), while `land` is the chart's test at the
          centre by its finest level; so on level 2 such a cell may stand above the tide by
          the finer level while its own cell is under water (12 of 116 in Cartagena's
          piece). The caller takes the depth chart's own height there (`elevation_at`);
        - land where no layer is built: `land` True, `built` False, `heights` NaN.

        `land` is the chart's own test at each cell's centre, on this layer's grid: land
        where the chart reads the datum or above. `built` is whether a piece built on this
        layer has the cell's centre in its box (`heights_built_at` asks it of a point). The
        depth tiles' smooth fill is not a height of the land and is never returned. A value
        the layer holds where the chart reads water is not returned (the lead's reader put
        25 m into a harbour cell and the window returned it). A key that is no layer is a
        `ChartError`.

        Its cost: the chart's test is asked cell by cell, about 6 microseconds a cell, so
        Cartagena's 1" window (207,000 cells) takes about a second and a region's level-2
        window of millions of cells tens of seconds; a caller asks for the window it
        draws."""
        heights = np.full((r1 - r0, c1 - c0), np.nan, dtype=np.float32)
        land = np.zeros((r1 - r0, c1 - c0), dtype=bool)
        built = np.zeros((r1 - r0, c1 - c0), dtype=bool)
        if key not in HEIGHT_LAYERS:
            raise ChartError(f"no heights layer '{key}' (the layers: {', '.join(HEIGHT_LAYERS)})")
        step, offset = HEIGHT_LAYERS[key]
        layer = next((x for x in self.heights if x.key == key), None)
        if layer is not None:
            heights = layer.window(r0, r1, c0, c1)
        for i in range(r1 - r0):
            lat = (r0 + i + offset) * step / 3600.0 - 90.0
            for j in range(c1 - c0):
                lon = (c0 + j + offset) * step / 3600.0 - 180.0
                e = self.elevation_at(Position(lat, lon))
                land[i, j] = e is not None and e >= 0.0
                built[i, j] = layer is not None and layer.covers(lat, lon)
        heights[~(land & built)] = np.nan
        return LandHeights(heights, land, built)

    def depth_at(self, pos: Position) -> float | None:
        """The depth of water at the datum in metres, positive down (negative for a
        height above it: the shore, a drying rock); None where the chart has nothing."""
        e = self.elevation_at(pos)
        return None if e is None else -e

    # -- depth along a line (package 111's ruling 1, the chart session's tracks step) -------

    def least_depth_along(self, a: Position, b: Position) -> tuple[float, Position] | None:
        """The least depth at the datum the chart gives along the great circle from `a` to
        `b` (metres, negative where it dries), and the place of it: the TRUE least of the
        chart's own surface along the line, with no step and no margin (the lead's ruling
        of 2026-11-14, 11:00, on the reader's finding that a reading half a cell apart steps
        over a lone head on a diagonal or off its centre; old: a first reading every half
        cell of the finest level under the line and a second every 2 m under 8 m).

        The lookup (`elevation_at`) is bilinear between cell centres, so along a straight
        line within one square of four centres the depth is a quadratic, least at an end or
        at its turning point. The line is cut at every place the surface may change its
        formula (`_line_pieces`): each level's centre lines and cell edges where that level
        has a tile, and each level's tile edges; on each piece the depth is read at its
        ends and its middle, and at the quadratic's turning point where that is a least
        within it. Where a corner is unknown the lookup falls back to the nearest cell, a
        constant on the piece, which the same readings give. None where the chart knows
        nothing along the line. The one reader of a line's least depth: the audit's track
        check reads it."""
        least: tuple[float, Position] | None = None
        for piece in self._line_pieces(a, b):
            for d, p in piece.readings():
                if least is None or d < least[0]:
                    least = (d, p)
        return least

    def first_under(
        self, a: Position, b: Position, wants_m: float
    ) -> tuple[float, float, Position] | None:
        """The first place along the great circle from `a` to `b` where the chart's surface
        gives less than `wants_m` of water at the datum, as (metres along from `a`, the depth
        there, the place); None where it nowhere does. The same pieces as
        `least_depth_along`, in order, each solved exactly: the quadratic through its ends
        and its middle, and its first root below `wants_m` within the piece (the lead's
        ruling of 2026-11-14, 11:05: the first place under a draught is the line's second
        answer, built once, for the pilot's warning when the game's readers move to it)."""
        for piece in self._line_pieces(a, b):
            t = piece.first_under(wants_m)
            if t is not None:
                d = piece.depth(t)
                return piece.along_m(t), float(wants_m if d is None else d), piece.at(t)
        return None

    # A long line is read in chords no longer than this, each straight in degrees between
    # two points of the great circle: at 500 m the two differ by a few millimetres
    LINE_CHORD_M = 500.0

    def _line_pieces(self, a: Position, b: Position) -> list[LinePiece]:
        """The pieces of the line from `a` to `b` within which the chart's surface is one
        quadratic of the distance along (or one constant where the lookup falls back to a
        cell), in order: the great circle cut into chords of at most `LINE_CHORD_M`, each
        straight in degrees, cut again at every level's tile edges and, where that level
        has a tile, at its cell edges and its centre lines."""
        bearing, dist = bearing_and_distance(a, b)
        n = max(1, int(math.ceil(dist / self.LINE_CHORD_M)))
        ends = [destination(a, bearing, dist * i / n) for i in range(n + 1)]
        out: list[LinePiece] = []
        for k in range(n):
            p, q = ends[k], ends[k + 1]
            along0 = dist * k / n
            chord = dist / n
            lat0, lon0 = p.lat_deg, p.lon_deg
            dlat = q.lat_deg - lat0
            dlon = _wrap(q.lon_deg - lon0)
            cuts = {0.0, 1.0}
            for lv in self.levels:
                span = lv.span_sec / 3600.0
                edges = sorted(
                    {0.0, 1.0}
                    | _crossings(lat0 + 90.0, dlat, span, 0.0)
                    | _crossings(lon0 + 180.0, dlon, span, 0.0)
                )
                cuts.update(edges)
                cell = lv.cell_sec / 3600.0
                for t0, t1 in zip(edges, edges[1:], strict=False):
                    tm = 0.5 * (t0 + t1)
                    if not lv.has(lat0 + dlat * tm, lon0 + dlon * tm):
                        continue
                    for off in (0.0, 0.5):
                        for t in _crossings(lat0 + 90.0, dlat, cell, off) | _crossings(
                            lon0 + 180.0, dlon, cell, off
                        ):
                            if t0 < t < t1:
                                cuts.add(t)
            ts = sorted(cuts)
            for t0, t1 in zip(ts, ts[1:], strict=False):
                if t1 - t0 <= 1e-12:
                    continue
                out.append(LinePiece(self, lat0, lon0, dlat, dlon, t0, t1, along0, chord))
        return out

    def tile_min_depth(self, pos: Position) -> float | None:
        """The shoalest sounding of the finest tile under the point (NaN-free: None
        where the tile is all land or there is none)."""
        lv = self._finest_level(pos)
        if lv is None:
            return None
        t = lv.tile_at(pos.lat_deg, pos.lon_deg)
        if t is None:
            return None
        if t.min_blocks_m is not None:
            # a corridor tile: the shoalest sounding of the block about her (package 38)
            fr, fc = lv.global_cell(pos.lat_deg, pos.lon_deg)
            r = int(math.floor(fr)) - int(round((t.south_sec + 90 * 3600) / lv.cell_sec))
            c = int(math.floor(fc)) - int(round((t.west_sec + 180 * 3600) / lv.cell_sec))
            floor = t.min_depth_about(r, c)
        else:
            floor = t.min_depth_m
        return None if math.isnan(floor) else floor

    # -- aground (spec §11) -------------------------------------------------------------

    def aground(
        self,
        pos: Position,
        heading_rad: float,
        length_m: float,
        draught_m: float,
        heel_rad: float,
        tide_m: float = 0.0,
        beam_m: float = 0.0,
    ) -> Grounding | None:
        """Whether the keel touches: the short-circuit first, then the keel's cells at bow
        and stern against the draught, the heel and the tide's height."""
        if draught_m <= 0.0:
            return None
        floor = self.tile_min_depth(pos)
        if floor is None:
            # all land, or no tile: only a point under the shore can touch
            e = self.elevation_at(pos)
            if e is None or -e - draught_m + tide_m >= 0.0:
                return None
        elif floor + tide_m > draught_m + AGROUND_HIGHEST_TIDE_M + AGROUND_MARGIN_M:
            return None
        # the heel dips the bilge: half the beam times the sine of the heel, judgement
        keel = draught_m + 0.5 * beam_m * abs(math.sin(heel_rad))
        half = 0.5 * length_m
        hx, hy = math.sin(heading_rad) * half, math.cos(heading_rad) * half
        places = (
            ("forward", pos.advanced(hx, hy)),
            ("aft", pos.advanced(-hx, -hy)),
            ("amidships", pos),
        )
        worst: tuple[str, float] | None = None
        for where, p in places:
            d = self.depth_at(p)
            if d is None:
                continue
            water = d + tide_m
            if water < keel and (worst is None or water < worst[1]):
                worst = (where, water)
        if worst is None:
            return None
        where, water = worst
        return Grounding(water, draught_m, where, self.bottom_near(pos))

    def danger_under(
        self,
        pos: Position,
        heading_rad: float,
        length_m: float,
        draught_m: float,
        tide_m: float = 0.0,
        dangers: list[Feature] | None = None,
    ) -> Grounding | None:
        """Whether the keel touches a charted danger (package 34, spec M5 §18): a rock, a
        ledge or a drying rock whose head (`Feature.dries_m` above the datum, the datum
        itself when the pilot gives no figure) has less water over it than she draws,
        within its reach (`Feature.strikes_within`) of her bow, of her stern, or of the line
        of her keel between them. The tiles blur a rock to its cell, so the dangers
        are read by name as the pilots give them. `dangers` is the list already found
        about her (the World keeps it a minute at a time); else the index is searched."""
        if draught_m <= 0.0:
            return None
        if dangers is None:
            dangers = self.dangers_about(pos, length_m)
        if not dangers:
            return None
        half = 0.5 * length_m
        ux, uy = math.sin(heading_rad), math.cos(heading_rad)
        for f in dangers:
            head = f.head_above_datum_m()
            if head is None:
                continue
            water = tide_m - head
            if water >= draught_m:
                continue  # covered deep enough for her
            fx, fy = pos.offset_to(f.position)
            along = min(max(fx * ux + fy * uy, -half), half)  # the keel's nearest to it
            reach = f.strikes_within
            for where, d in (("forward", half), ("aft", -half), ("amidships", along)):
                if math.hypot(fx - d * ux, fy - d * uy) <= reach:
                    what = "island" if f.kind == ISLAND_KIND else "rock"
                    return Grounding(water, draught_m, where, f"{f.name} ({what})")
        return None

    def dangers_about(self, pos: Position, length_m: float, run_m: float = 0.0) -> list[Feature]:
        """The charted dangers within reach of her (each one's berth and her length, and
        `run_m`, how far she may run before the list is made again), an island the grid lacks
        among them (package 94)."""
        reach = 2000.0 + length_m
        return [
            f
            for f in self.nearby(pos, reach, _GROUND_SEARCH_KINDS)
            if f.is_ground
            and bearing_and_distance(pos, f.position)[1] <= f.berth + length_m + run_m
        ]

    def contour_point(
        self,
        pos: Position,
        depth_m: float,
        tolerance_m: float,
        radius_m: float,
        ground: str = "",
        ground_of: Any = None,
        step_m: float = CONTOUR_STEP_M,
        inside: Any = None,
    ) -> tuple[Position, float] | None:
        """The depth contour a cast is matched to (spec M5 §13; package 33a): the nearest
        point to `pos` within `radius_m` whose depth is within `tolerance_m` of the cast's
        and whose ground, by `ground_of(point, depth)`, is the cast's `ground` (any
        ground when either is empty); with the bearing across the contour there, toward
        deeper water, from the depth's gradient. Searched on rings a `step_m` apart,
        nearest first; None when no point of the chart within reach answers the cast.
        `inside(point)`, when given, leaves out the points it says no to (package 37j: the
        master looks within his doubt and no further). The reckoning is moved onto this
        point and its doubt across the contour shrunk (`reckoning.Reckoning.update_line`);
        the truth is never read here."""
        if depth_m is None:
            return None
        rings = int(radius_m // step_m)
        for k in range(rings + 1):
            r = k * step_m
            if r == 0.0:
                candidates = [pos]
            else:
                n = max(8, int(round(2.0 * math.pi * r / step_m)))
                candidates = [destination(pos, 360.0 * i / n, r) for i in range(n)]
            for p in candidates:
                if inside is not None and not inside(p):
                    continue
                d = self.depth_at(p)
                if d is None or abs(d - depth_m) > tolerance_m:
                    continue
                if ground and ground_of is not None and ground_of(p, d) != ground:
                    continue
                return p, self._contour_normal(p, step_m)
        return None

    def depth_span(self, pos: Position, step_m: float = CONTOUR_STEP_M) -> tuple[float, float]:
        """The least and the greatest depth the chart shows at `pos` and a step from it
        on eight bearings (the land counted as no water): what the chart can say of the
        ground about a place at the contour search's own grain (package 37e)."""
        depths = [self.depth_at(pos)]
        depths += [self.depth_at(destination(pos, 45.0 * i, step_m)) for i in range(8)]
        known = [0.0 if d is None else float(d) for d in depths]
        return min(known), max(known)

    def _contour_normal(self, p: Position, step_m: float) -> float:
        """The bearing across the contour at `p`, toward deeper water, from the depth's
        gradient over a step either way; across the reckoning's course when flat."""
        east = self.depth_at(p.advanced(step_m, 0.0))
        west = self.depth_at(p.advanced(-step_m, 0.0))
        north = self.depth_at(p.advanced(0.0, step_m))
        south = self.depth_at(p.advanced(0.0, -step_m))
        here = self.depth_at(p) or 0.0
        gx = ((east if east is not None else here) - (west if west is not None else here)) / 2.0
        gy = ((north if north is not None else here) - (south if south is not None else here)) / 2.0
        if gx == 0.0 and gy == 0.0:
            return 0.0
        return math.degrees(math.atan2(gx, gy)) % 360.0

    def bottom_near(self, pos: Position, within_m: float = 3000.0) -> str:
        """The ground from the nearest bottom note within `within_m`, or '': a `bottom`
        feature's, an anchorage's, or a road's (package 94: a road is an anchorage, and
        79d's roads with their `bottom:` had given no note of it)."""
        best = None
        for f in self.nearby(pos, within_m, BOTTOM_NOTE_KINDS):
            if f.bottom:
                _, d = bearing_and_distance(pos, f.position)
                if best is None or d < best[0]:
                    best = (d, f.bottom)
        return best[1] if best else ""

    # -- nearest coast (C §5.5) ---------------------------------------------------------

    def coast_distance(self, pos: Position) -> tuple[float, float] | None:
        """The distance in metres and the bearing toward the nearest shore, from the
        distance field of the finest level that has one: the field's own read and its
        gradient, microseconds, which the weather's hook reads every tick. A region's
        field knows only the shores of its own block, so where the region's tiles end
        within the distance it gives (package 38: a region's edge over the corridor) the
        corridor's or the world's field is read too and the nearer shore taken; between a
        harbour patch and its region the finest answers alone, as it always did."""
        best: tuple[float, float] | None = None
        coarse_only = False
        for lv in self.levels:
            if coarse_only and lv.level >= 2:
                continue
            if not lv.has(pos.lat_deg, pos.lon_deg):
                continue
            found = lv.dist_at(pos.lat_deg, pos.lon_deg)
            if found is None:
                continue
            if best is None or found[0] < best[0]:
                best = found
            if lv.level <= 1 or self._covered_within(lv, pos, found[0]):
                break
            coarse_only = True
        return best

    @staticmethod
    def _covered_within(lv: Level, pos: Position, distance_m: float) -> bool:
        """Whether the level has tiles as far as `distance_m` from the point on the four
        cardinal bearings: when it has, a shore the field does not know cannot lie nearer
        than the one it gives (four lookups in a set)."""
        dlat = distance_m / (60.0 * units.NAUTICAL_MILE)
        dlon = dlat / max(0.1, math.cos(math.radians(pos.lat_deg)))
        lat, lon = pos.lat_deg, pos.lon_deg
        return (
            lv.has(lat + dlat, lon)
            and lv.has(lat - dlat, lon)
            and lv.has(lat, lon + dlon)
            and lv.has(lat, lon - dlon)
        )

    def nearest_shore(self, pos: Position, within_m: float | None = None) -> CoastReading | None:
        """The nearest dry ground (package 37d; C §5.5, "for the lookout"): its distance
        in metres and its bearing in degrees true, good to a cell's width and well within
        half a point, with no name (`coast_at` gives one). `coast_distance` reads the
        shore's distance in whole cells and takes its bearing from the difference of
        neighbouring cells, which is one of a handful of directions and due north where
        the differences are nought; this looks for the ground itself: the field says how
        far to look, and the cells above the datum within that reach are searched for
        the nearest, in the finest level under the point, and in the next where the
        finest's tiles end within reach (a harbour patch knows only its own shores).
        A window of the tile's cells and one pass of numpy: tens of microseconds close
        in, a millisecond or two a league off in a harbour patch; once a minute, for the
        lookout, not every tick. None where the chart has no field, or, with `within_m`,
        where the field puts the shore beyond it."""
        best: tuple[float, float] | None = None
        for lv in self.levels:
            if not lv.has(pos.lat_deg, pos.lon_deg):
                continue
            found = self._nearest_land(lv, pos, within_m)
            if found is None:
                continue
            distance_m, bearing_deg, whole = found
            # a coarser level's shore is taken over a finer's only when it is nearer by
            # more than its own cell (the finer level is the truer where both know it)
            if best is None or distance_m < best[0] - lv.cell_m:
                best = (distance_m, bearing_deg)
            if whole:
                break
        if best is None or (within_m is not None and best[0] > within_m):
            return None
        return CoastReading(best[0], best[1])

    @staticmethod
    def _nearest_land(
        lv: Level, pos: Position, within_m: float | None
    ) -> tuple[float, float, bool] | None:
        """The nearest cell above the datum in one level: (metres to its centre, the
        bearing to it, whether the level's tiles covered the whole search). The field's
        own figure bounds the search (the chamfer transform is within two per cent, and
        the field is kept in whole cells), widened when the stored heights and the field
        disagree by a cell at the water's edge."""
        fr, fc = lv.global_cell(pos.lat_deg, pos.lon_deg)
        row, col = int(math.floor(fr)), int(math.floor(fc))
        cells = lv._dist_cell(row, col)
        if cells is None:
            return None
        cell_ns = lv.cell_m
        if within_m is not None and (cells - 2.0) * cell_ns > within_m:
            return math.inf, 0.0, True
        cell_ew = cell_ns * math.cos(math.radians(pos.lat_deg))
        reach = int(cells * 1.05) + 2
        for _ in range(4):
            across = int(math.ceil(reach * cell_ns / cell_ew))
            r0, c0 = row - reach, col - across
            mask, whole = lv.land_window(r0, row + reach + 1, c0, col + across + 1)
            rr, cc = np.nonzero(mask)
            if len(rr):
                dy = (rr + (r0 + 0.5 - fr)) * cell_ns
                dx = (cc + (c0 + 0.5 - fc)) * cell_ew
                d2 = dx * dx + dy * dy
                k = int(np.argmin(d2))
                distance = float(math.sqrt(d2[k]))
                if distance <= reach * cell_ns:
                    bearing = math.degrees(math.atan2(float(dx[k]), float(dy[k]))) % 360.0
                    if cells == 0 or (int(rr[k]) + r0 == row and int(cc[k]) + c0 == col):
                        distance = 0.0  # the point is on the ground itself, by the field
                    return distance, bearing, whole
                # found in a corner of the window, beyond its reach to either hand:
                # look as far all round before taking it for the nearest
                reach = int(distance / cell_ns) + 1
                continue
            if not whole:
                return None  # the shore the field knows lies off this level's tiles
            reach += 4
        return None

    def coast_trend(self, pos: Position, baseline_m: float) -> tuple[float, float] | None:
        """The coast's trend at a point (package 37d; the review of gate 5c's playtests,
        5.6): the bearing toward the land as a whole, in degrees true, and how steeply
        the shore's distance rises to seaward there, from 0 (flat: a channel, a sound
        among islands, a harbour ringed by land) to 1 (an open coast). The distance field
        differenced over `baseline_m` (half of it either way, east and west, north and
        south) and at least four cells of the level read; the field read as a continuous
        one (`Level.dist_smooth`), so the trend turns smoothly as the point moves, where
        the bearing of the nearest cell of shore jumped from cell to cell. Read from the
        coarsest level with a field (the region's, which knows every shore; a harbour
        patch's field knows only its own). Land reads nought, so a sample that falls
        ashore pulls the trend toward it and one that falls on the far shore of a channel
        flattens it. Four reads of the field: a few microseconds. None where the chart
        has no field under the point. The region's own level is preferred to the
        corridor's where both hold the point (package 38: the coarsest of the levels at
        3" or finer, so that a scenario on the whole chart reads the trend a scenario on
        the region alone reads), and the corridor's where the region ends."""
        levels = [lv for lv in self.levels if lv.level >= 2 and lv.has(pos.lat_deg, pos.lon_deg)]
        if not levels:
            levels = [lv for lv in self.levels if lv.has(pos.lat_deg, pos.lon_deg)]
        for lv in reversed(levels):
            here = lv.dist_smooth(pos.lat_deg, pos.lon_deg)
            if here is None:
                continue
            half = max(0.5 * baseline_m, 2.0 * lv.cell_m)
            dlat = half / (60.0 * units.NAUTICAL_MILE)
            dlon = dlat / max(0.1, math.cos(math.radians(pos.lat_deg)))
            lat, lon = pos.lat_deg, pos.lon_deg
            e = lv.dist_smooth(lat, lon + dlon)
            w = lv.dist_smooth(lat, lon - dlon)
            n = lv.dist_smooth(lat + dlat, lon)
            s = lv.dist_smooth(lat - dlat, lon)
            gx = ((here if e is None else e) - (here if w is None else w)) / (2.0 * half)
            gy = ((here if n is None else n) - (here if s is None else s)) / (2.0 * half)
            steep = math.hypot(gx, gy)
            if steep == 0.0:
                return 0.0, 0.0
            # the field grows away from the shore: the land lies down the gradient
            return math.degrees(math.atan2(-gx, -gy)) % 360.0, min(1.0, steep)
        return None

    def coast_at(self, pos: Position, shore: CoastReading | None = None) -> CoastReading | None:
        """The nearest shore with a name from the index: the nearest headland, island
        or place within twice the distance (and at least a mile), preferring one that
        lies the way the shore lies (by `nearest_shore`, package 37d: the ground itself,
        not the field's coarse bearing; `shore` when the caller has it already). Read
        when the log wants a name, not every tick."""
        if shore is None:
            shore = self.nearest_shore(pos)
        found = (shore.distance_m, shore.bearing_deg) if shore else self.coast_distance(pos)
        if found is None:
            return None
        distance_m, bearing_deg = found
        name = None
        fid = None
        radius = max(2.0 * distance_m, units.NAUTICAL_MILE)
        best = None
        for f in self.nearby(pos, radius, LAND_KINDS):
            b, d = bearing_and_distance(pos, f.position)
            off = abs(units.wrap_pi(math.radians(b - bearing_deg)))
            score = d * (1.0 + off)
            if best is None or score < best[0]:
                best = (score, f)
        if best is not None:
            name, fid = best[1].name, best[1].id
        return CoastReading(distance_m, bearing_deg, name, fid)

    # -- features -------------------------------------------------------------------

    def feature(self, fid: str) -> Feature | None:
        return self.features.get(fid)

    def nearby(self, pos: Position, radius_m: float, kinds: Any = None) -> list[Feature]:
        """The features within `radius_m` by the index, of the given kinds (any if
        None), unsorted."""
        d = self.index_cell_deg
        dlat = radius_m / (60.0 * units.NAUTICAL_MILE)
        dlon = dlat / max(0.1, math.cos(math.radians(pos.lat_deg)))
        r0 = math.floor((pos.lat_deg - dlat) / d)
        r1 = math.floor((pos.lat_deg + dlat) / d)
        c0 = math.floor((pos.lon_deg - dlon) / d)
        c1 = math.floor((pos.lon_deg + dlon) / d)
        out: list[Feature] = []
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                for fid in self.index.get(f"{r},{c}", ()):
                    f = self.features.get(fid)
                    if f is None or (kinds is not None and f.kind not in kinds):
                        continue
                    _, dist = bearing_and_distance(pos, f.position)
                    if dist <= radius_m:
                        out.append(f)
        return out

    # -- in sight of what (spec §11, §12) ---------------------------------------------

    def in_sight(
        self,
        pos: Position,
        height_of_eye_m: float,
        visibility_nm: float | None,
        daylight: str,
        when: datetime,
        moonlit: bool = False,
        tide_m: float = 0.0,
        extra: Any = (),
    ) -> list[Sighting]:
        """The features in sight from a height of eye: within the geographic horizon,
        within the weather's visibility, and by each feature's own rule; nearest first.
        A light at night by its luminous range in the weather (`luminous_range_nm`); the
        land on a moonlit night at `MOONLIT_LAND_NM` (package 33b); a danger only while
        the tide leaves its head above the water (package 34: the Black Rock shows at
        half tide, the Penwin is awash at low water and covered after); a beacon that stands
        on a danger no farther than the danger, at any tide (carried fault 354). `extra` are
        features of the world beside the chart's (a point of interest, package 45c)."""
        vis_nm = math.inf if visibility_nm is None else float(visibility_nm)
        eye_nm = horizon_nm(height_of_eye_m)
        # the farthest anything could be seen bounds the index search
        reach_nm = min(vis_nm, eye_nm + horizon_nm(0.0, SEARCH_HEIGHT_M))
        if daylight != "day":
            reach_nm = max(reach_nm, 30.0)
        out: list[Sighting] = []
        year = when.year
        candidates = self.nearby(pos, reach_nm * units.NAUTICAL_MILE)
        if self.tall:
            # a peak beyond the search's reach is judged by its own horizon (package 39e)
            ids = {f.id for f in candidates}
            candidates += [f for f in self.tall if f.id not in ids]
        for f in extra:
            if bearing_and_distance(pos, f.position)[1] <= reach_nm * units.NAUTICAL_MILE:
                candidates.append(f)
        for f in candidates:
            seen_as = self._seen_as(f, daylight, year)
            if seen_as is None:
                continue
            if seen_as == "danger" and f.covered(tide_m):
                continue  # under water: nothing for the lookout to see (package 34)
            bearing, distance = bearing_and_distance(pos, f.position)
            nm = distance / units.NAUTICAL_MILE
            limit = min(vis_nm, horizon_nm(height_of_eye_m, f.height))
            if seen_as == "land" and f.height > SEARCH_HEIGHT_M and vis_nm >= CLEAR_VISIBILITY_NM:
                # a peak in clear weather: its own horizon (package 39e)
                limit = horizon_nm(height_of_eye_m, f.height)
            if seen_as == "light":
                rng = float((f.lit or {}).get("range_nm") or 0.0)
                luminous = luminous_range_nm(rng, vis_nm) if rng else vis_nm
                limit = min(luminous, horizon_nm(height_of_eye_m, f.height))
            elif seen_as == "danger" or (f.kind == "beacon" and self.on_a_danger(f)):
                limit = min(limit, DANGER_SEEN_NM)
            else:
                limit = land_seen_nm(limit, daylight, moonlit)
            if nm <= limit:
                out.append(Sighting(f, bearing, distance, seen_as))
        out.sort(key=lambda s: s.distance_m)
        return out

    def on_a_danger(self, f: Feature) -> bool:
        """Whether a mark stands on a charted danger, within its berth: the pole on a rock,
        the mast on a ledge (carried fault 354). It is a spar and no tower: a foot thick, it is
        a hair to the eye three miles off (judgement), where its bare height above the water
        would have it seen at twelve."""
        known = getattr(self, "_on_a_danger", None)
        if known is None:
            known = self._on_a_danger = {}
        if f.id not in known:
            about = self.nearby(f.position, 2000.0, DANGER_KINDS)
            known[f.id] = any(
                bearing_and_distance(f.position, d.position)[1] <= d.berth for d in about
            )
        return known[f.id]

    # -- the chart in the captain's hands (package 33b; decision 30) --------------------

    def find_feature(self, name: str) -> Feature | None:
        """A feature by its period name, its modern name, its id or another name it goes by
        (`also`), the article and the case disregarded; None when the chart has no such name."""
        key = _name_key(name)
        if not key:
            return None
        index = getattr(self, "_name_index", None)
        if index is None:
            # built once (package 36: a book's `the distance to <place>` reads this every
            # tick for every rule; two hundred names normalised each time was the cost)
            index = {}
            for f in self.features.values():
                for word in (
                    _name_key(f.id.replace("-", " ")),
                    _name_key(f.modern),
                    _name_key(f.name),
                ):
                    if word:
                        index.setdefault(word, f)
            for f in self.features.values():
                for word in (_name_key(n) for n in f.also):
                    if word:  # after every feature's own names: another's name is never taken
                        index.setdefault(word, f)
            self._name_index = index
        return index.get(key)

    def dangers_near(self, pos: Position, radius_m: float) -> list[tuple[Feature, float, float]]:
        """The charted dangers (`HAZARD_KINDS`, and an island the grid lacks) within
        `radius_m` of a point, nearest first, each with its bearing in degrees true and its
        distance in metres."""
        out = []
        for f in self.nearby(pos, radius_m, _HAZARD_SEARCH_KINDS):
            if not f.is_hazard:
                continue
            bearing, distance = bearing_and_distance(pos, f.position)
            out.append((f, bearing, distance))
        out.sort(key=lambda t: t[2])
        return out

    def line_passes(
        self, a: Position, b: Position, within_m: float
    ) -> list[tuple[Feature, float, bool]]:
        """The charted dangers the straight line from `a` to `b` passes within
        `within_m` of (plus the danger's own berth), nearest the line first, each with its
        distance from the line in metres and whether the line crosses it (within its berth,
        `Feature.berth`, which is not where the keel strikes). The flat approximation at the
        mean latitude, as the lookout's ranges are."""
        dx, dy = a.offset_to(b)
        length = math.hypot(dx, dy)
        if length < 1.0:
            return []
        ux, uy = dx / length, dy / length
        reach = length / 2.0 + within_m + 2000.0
        mid_lon = a.lon_deg + 0.5 * _wrap(b.lon_deg - a.lon_deg)
        mid = Position(0.5 * (a.lat_deg + b.lat_deg), mid_lon)
        out = []
        for f in self.nearby(mid, reach, _HAZARD_SEARCH_KINDS):
            if not f.is_hazard:
                continue
            fx, fy = a.offset_to(f.position)
            along = fx * ux + fy * uy
            if along < 0.0 or along > length:
                continue
            off = abs(fx * uy - fy * ux)
            if off <= within_m + f.berth:
                out.append((f, off, off <= f.berth))
        out.sort(key=lambda t: t[1])
        return out

    def dangers_ahead(
        self,
        pos: Position,
        toward_deg: float,
        distance_m: float,
        abeam_m: float,
        tide_m: float = 0.0,
        wants_m: float = 0.0,
    ) -> list[tuple[Feature, float, float, int]]:
        """The charted dangers ahead of her on a track (package 37h: the pilot's warning,
        from the true chart he carries in his head; never a reading): those the straight
        line from `pos` toward `toward_deg` for `distance_m` passes within `abeam_m` of
        (and the danger's own extent) with less water over them at `tide_m` than
        `wants_m` (a rock by its head, `Feature.head_above_datum_m`; a shoal by the depth
        its pilot gives, and none when he gives none). Each with its distance along the
        track, its distance off it, and its side (+1 starboard, -1 larboard), the nearest
        along first."""
        if distance_m <= 0.0:
            return []
        end = destination(pos, toward_deg, distance_m)
        ux, uy = math.sin(math.radians(toward_deg)), math.cos(math.radians(toward_deg))
        out = []
        for f, off, _ in self.line_passes(pos, end, abeam_m):
            head = f.head_above_datum_m()
            if head is not None:
                water = tide_m - head
            elif f.depth_fathoms is not None:
                water = units.fathoms_to_m(float(f.depth_fathoms)) + tide_m
            else:
                continue
            if water >= wants_m:
                continue
            fx, fy = pos.offset_to(f.position)
            along = fx * ux + fy * uy
            side = 1 if fx * uy - fy * ux > 0.0 else -1
            out.append((f, along, off, side))
        out.sort(key=lambda t: (t[1], t[0].id))
        return out

    def shoal_ahead(
        self,
        pos: Position,
        toward_deg: float,
        distance_m: float,
        wants_m: float,
        tide_m: float = 0.0,
        step_m: float = units.CABLE,
        side_m: float = 2.0 * units.CABLE,
    ) -> tuple[float, float, int] | None:
        """Where the water shoals ahead of her on a track (package 37h: the pilot's warning
        of the depth, from the true chart): the first point a `step_m` apart along
        the line toward `toward_deg` for `distance_m` where the chart's depth with the
        tide's `tide_m` over it is less than `wants_m`, as (the distance along, the depth
        at the datum there, the side the deeper water lies: +1 starboard, -1 larboard, 0
        neither); None when it does not shoal. The side is the channel's, read a cable at
        a time out to `SHOAL_SIDE_REACH_M` either side (`_deeper_side`; package 45c: the
        owner's schooner off the Isle of Aix was told the deeper water was to larboard, by
        the depth two cables either side of the shoal, where the channel to the road of
        Aix lay to starboard)."""
        steps = int(distance_m // step_m)
        for k in range(1, steps + 1):
            p = destination(pos, toward_deg, k * step_m)
            d = self.depth_at(p)
            if d is None or d + tide_m >= wants_m:
                continue
            side = self._deeper_side(p, toward_deg, d, wants_m, tide_m, side_m)
            return k * step_m, float(d), side
        return None

    def _deeper_side(
        self, p: Position, toward_deg: float, d: float, wants_m: float, tide_m: float, side_m: float
    ) -> int:
        """The side of the line toward `toward_deg` through `p` where the deeper water
        lies, as a pilot means it (+1 starboard, -1 larboard, 0 neither; package 45c):
        the side whose deepest water within `SHOAL_SIDE_REACH_M` is the deeper by
        `SHOAL_SIDE_MARGIN_M` or more (the channel, not the cable either side); where the
        two are alike, the side where water that serves her lies nearest; else the deeper
        of the two at `side_m`, the rule before."""

        def depth(bearing: float, off: float) -> float:
            got = self.depth_at(destination(p, bearing, off))
            return -math.inf if got is None else float(got)

        n = int(SHOAL_SIDE_REACH_M // units.CABLE)
        star = [depth(toward_deg + 90.0, k * units.CABLE) for k in range(1, n + 1)]
        lar = [depth(toward_deg - 90.0, k * units.CABLE) for k in range(1, n + 1)]
        if max(star) - max(lar) >= SHOAL_SIDE_MARGIN_M:
            return 1
        if max(lar) - max(star) >= SHOAL_SIDE_MARGIN_M:
            return -1
        for s, lb in zip(star, lar, strict=True):
            s_ok, lb_ok = s + tide_m >= wants_m, lb + tide_m >= wants_m
            if s_ok != lb_ok:
                return 1 if s_ok else -1
        s = depth(toward_deg + 90.0, side_m)
        lb = depth(toward_deg - 90.0, side_m)
        if max(s, lb) > d:
            return 1 if s > lb else -1 if lb > s else 0
        return 0

    def line_shore(
        self,
        a: Position,
        b: Position,
        within_m: float,
        skip_start_m: float = 0.0,
        skip_end_m: float = 0.0,
    ) -> tuple[float, Position, bool] | None:
        """A straight line tried against the land (package 37e; the review of gate 5c's
        playtests, 10.4: a course shaped for Brest from off Roscoff ran across Brittany
        without a word, and a waypoint chosen against the shore "came back clear"): where
        the line from `a` to `b` first crosses dry ground, or else its nearest approach
        to it when that is within `within_m`. Returns (the distance from the line to the
        ground in metres, nought for a crossing; the point of the line; whether it
        crosses), or None when the line keeps clear. The first cable is not tried for a
        crossing (she lies where she lies) nor the first `skip_start_m` for a near pass,
        and the last `skip_end_m` is not tried at all (a place on the land itself). The
        line is stepped by the shore's own distance while that is more than `within_m`
        off (the distance field, `coast_distance`), and by a third of a cable when
        nearer, the ground itself looked for there (`nearest_shore`); the chart's coast
        is the captain's own paper, and the points are the account's, never the ship's."""
        dx, dy = a.offset_to(b)
        length = math.hypot(dx, dy)
        end = length - skip_end_m
        if end <= 0.0:
            return None
        ux, uy = dx / length, dy / length
        fine = units.CABLE / 3.0
        nearest: tuple[float, Position] | None = None
        along = 0.0
        while along <= end:
            p = a.advanced(ux * along, uy * along)
            field = self.coast_distance(p)
            if field is None:
                along += max(fine, within_m)
                continue
            off = float(field[0])
            if off > within_m + 2.0 * units.CABLE:
                # the field is in whole cells: step short of where the shore could be
                along += max(fine, off - within_m - units.CABLE)
                continue
            shore = self.nearest_shore(p, within_m=within_m + units.CABLE)
            if shore is not None:
                if shore.distance_m <= 0.0 and along >= units.CABLE:
                    return 0.0, p, True
                if (
                    along >= skip_start_m
                    and shore.distance_m <= within_m
                    and (nearest is None or shore.distance_m < nearest[0])
                ):
                    nearest = (float(shore.distance_m), p)
            along += fine
        if nearest is None:
            return None
        return nearest[0], nearest[1], False

    def edge_near(self, pos: Position, within_m: float) -> list[str]:
        """Which edges of the chart lie within `within_m` of the point, as the quarters
        they lie toward ('north', 'east', ...); empty well inside the chart."""
        south, north, west, east = self.bounds
        lat_m = units.NAUTICAL_MILE * 60.0
        lon_m = lat_m * math.cos(math.radians(pos.lat_deg))
        out = []
        if (north - pos.lat_deg) * lat_m <= within_m:
            out.append("north")
        if (pos.lat_deg - south) * lat_m <= within_m:
            out.append("south")
        if (east - pos.lon_deg) * lon_m <= within_m:
            out.append("east")
        if (pos.lon_deg - west) * lon_m <= within_m:
            out.append("west")
        return out

    @staticmethod
    def _seen_as(f: Feature, daylight: str, year: int) -> str | None:
        if f.kind == "light":
            if daylight != "day" and f.lit_in(year):
                return "light"
            # a tower not yet built is nothing; one built (lit or since put out) is a
            # mark by day
            built = f.lit and f.lit.get("from") is not None and year >= int(f.lit["from"])
            return "mark" if daylight == "day" and built else None
        if f.kind in DANGER_KINDS:
            return "danger" if daylight == "day" else None
        if f.kind in LAND_KINDS:
            return "land"
        if f.kind in MARK_KINDS:
            return "mark" if daylight != "night" else None
        return None

    # -- for the browser's chart (spec §17, the first half) ---------------------------

    def coast_lines(self) -> list[list[list[float]]]:
        """The coast as polylines of [lon, lat], as the build wrote them, every region's
        in the chart's order (package 38); the corridor draws no coast. It is the datum's
        line: the edge of the ground above the chart's datum, the low-water line of the
        drying ground (package 147, step 3)."""
        out: list[list[list[float]]] = []
        for path in self.coast_paths:
            if not path.exists():
                continue
            doc = json.loads(path.read_text(encoding="utf-8"))
            out.extend(f["geometry"]["coordinates"] for f in doc.get("features", []))
        return out

    def attribution(self) -> str:
        return str(self.manifest.get("attribution", ""))


# keep the dataclass import used for future fields
_ = field
