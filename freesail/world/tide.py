"""The tide: the world's and the captain's (spec M5 §16; the study
`docs/design/Tides1805.md`, T, §1, §2 and §5, model (b) with the streams tabulated by
area; package 34).

**The world keeps the truth and the captain keeps his account**, for the tide as for the
position. The world's tide is M2, S2 and N2 at the eleven TICON gauges
(`data/tides/constituents.yaml`, CC BY 4.0), interpolated between the gauges on the
complex constants by the inverse square of the distance, with the astronomical arguments
from the moon's and the sun's mean longitudes (Meeus ch. 25 and 47, the same elements
`core/moon.py` keeps), so that springs fall a day or two after full and change of
themselves and the perigean spring exceeds the apogean by a fifth; the streams by area
(`data/tides/streams.yaml`: an axis, a spring rate, a neap rate and a phase against local
high water, from Bowditch 1802's headland table and the published summaries of the
atlases), their rate following the local range the constants give. Evaluated once a
simulated minute by the World (`core/world.py`): the height goes under the lead and over
the rocks that cover, the stream sets the ship in the physics as a water velocity
(`physics/integrate.py`). **No reading gives any of it**: the tests read `Tide.at` from the
world, and the captain has the period's means only (T §5).

**The captain's tide** is the establishment of the port from his epitome
(`data/tides/establishments.yaml`: Norie's hours and minutes for a ship of war, Moore's
points of the moon's bearing for the rest, T §2) and the moon's age from his almanac,
worked by Moore's rule of 48 minutes a day (`Epitome.high_waters`), wrong by up to an
hour as Bowditch admits and by more with an old table; the reading `the tide by the
almanac` (`api/readings.py`) says it in the master's words. The difference between the
two tides is the play (truth 64). Since package 37e the master works the stream into
his reckoning himself, from what his sailing directions say of the water his account
puts her in (`Directions`, each area's `book:` in the streams' file) and the hour from
that same epitome; nothing of it reads the world's tide (`world/reckoning.py`).

The arithmetic: h(t) = Z0 + Σ f_i A_i cos(V_i(t) + u_i − g_i), the Greenwich phase lag g
as TICON gives it; V_M2 = 2(T + h − s), V_S2 = 2T, V_N2 = 2(T + h − s) − (s − p) with T the
mean sun's hour angle at Greenwich (15° an hour of Universal Time from midnight), s, h and
p the mean longitudes of the moon, the sun and the lunar perigee (Doodson's arguments as
Schureman 1958 tabulates them, Table 2); the nodal factors f and u of M2 and N2 from the
longitude of the moon's node (Schureman: f = 1.0004 − 0.0373 cos N, u = −2.14° sin N),
S2 having none. The sum of the three as a complex number Z is the tide's state: its real
part the height above mean level, its argument the phase (0 at high water, the stream's
clock), its modulus the amplitude now, between neaps and springs, which scales the stream.
Every constant names its source or says "judgement"; the figures the study marks
unverified are marked in the data files and in `docs/dev/TuningNotes.md`.

**A block's gauges serve its own water** (package 89). The eleven serve every position;
each gauge a chart block added has its `block:` (a region of `data/charts/manifest.yaml`,
or a list of them where a block became two or three) and serves the positions within that
region's bounds and no other. Within a block the blend is the eleven within the reach
and the block's gauges, by the same weighting; outside every block the eleven alone, so
that a block's gauge moves nothing beyond its block (until package 89 they were held out
of the blend, since one gauge within the reach of Falmouth moved every recorded passage).
The membership is the cell's centre's, as the blend is. A block's gauge with no mean
level read gives the blend its constants and not its level; where no gauge of the blend
has a level (the Strait's, the islands') the level is the eleven's there, as it was.
**The seam's taper** (package 94): within `SEAM_BAND_NM` of a block's open edge (where it
meets charted water no block holds, `Tide.open_edges`) the block's water rises from the
eleven's alone to its own, each constituent's amplitude and phase and the level by the
smoothstep of the distance's fraction of the band (`Tide.taper_at`), so that no step
stands at the seam; not where the eleven are beyond their reach, and nothing outside every
block changes. The weight is the cell's centre's, so the cache keys it by the cell. A
gauge's block may be a tide region of the manifest (`tide_regions:`, bounds and no tiles,
`region_bounds`): the Solent's, for Bournemouth and Portsmouth.
"""

from __future__ import annotations

import cmath
import math
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import yaml

from freesail import units
from freesail.core.moon import julian_day
from freesail.world.geo import Position, bearing_and_distance, name_words

__all__ = [
    "CONSTITUENTS_PATH",
    "ESTABLISHMENTS_PATH",
    "STREAMS_PATH",
    "BookStream",
    "Directions",
    "Epitome",
    "EpitomePort",
    "Gauge",
    "StreamArea",
    "Tide",
    "TideState",
    "astronomical_arguments",
    "load_directions",
    "load_tide",
    "local_mean_time",
    "moore_minutes",
    "time_words",
]

TIDES_DIR = Path(__file__).resolve().parents[2] / "data" / "tides"
CONSTITUENTS_PATH = TIDES_DIR / "constituents.yaml"
STREAMS_PATH = TIDES_DIR / "streams.yaml"
ESTABLISHMENTS_PATH = TIDES_DIR / "establishments.yaml"

# The tide is evaluated once a simulated minute (spec M5 §16: "evaluated once a simulated
# minute; five cosines"); the World reads it at the minute's first tick.
TIDE_TICK_S = 60

# The constants interpolated at a position are kept while she stays within this of where
# they were worked (judgement: a hundredth of a degree is a third of a mile, over which the
# interpolation moves by a centimetre and a minute; the ship moves a cable a minute at most).
CONSTANTS_CELL_DEG = 0.01
# The nearest a gauge is taken to be, for the inverse-square weight (a ship moored on the
# gauge itself takes its constants whole).
GAUGE_FLOOR_M = 100.0
# How far a gauge's constants reach (package 38; spec M6 §26, "the interpolation between
# gauges honest about distance"): the gauges within this of a position are blended as
# before, and a position beyond it from every gauge takes the nearest alone, its doubt
# said (`TideState.far`), and no blend across a coast. The file's `interpolation.reach_nm`
# sets it; 400 miles by default, which is more than the farthest point of the Channel's
# region lies from Dover, so that every Channel position blends the eleven gauges as
# package 34 pinned it.
GAUGE_REACH_NM = 400.0
# The seam's taper (package 94): within a block, the block's water rises from the eleven's
# alone at the block's edge to its own whole over this band inside it, so that no step
# stands where a block's water meets the water the eleven alone serve (89's step at 1 W off
# Selsey Bill was 102 degrees of M2). Ten miles, judgement: a few hours of a ship's run, so
# that the tide she rides changes as she sails and never between one minute and the next,
# and narrow enough that a block's ports and gauges lie in their own water whole (the
# nearest of them to an open edge are tabled in docs/dev/TuningNotes.md, package 94).
# The taper rises as the smoothstep 3x^2 - 2x^3 of the distance's fraction of the band
# (judgement: no step in the water nor in its gradient at either side of the band).
SEAM_BAND_NM = 10.0
# The regions' bounds a block's gauge is kept to (package 89): the manifest's `regions:`.
MANIFEST_PATH = Path(__file__).resolve().parents[2] / "data" / "charts" / "manifest.yaml"
# A place beyond this many miles from the nearest place in the master's table is far
# enough that his tide there is a guess he says so of (judgement: a day's sail).
FAR_PLACE_NM = 60.0

# Slack water, "the turn": the stream under a tenth of its rate, which it is within six
# degrees of the tide's phase (twelve minutes) either side of the turn (judgement: what
# the cable slackens at, Luce 1884 App. K: "when the tide is done she will thwart, and
# ride with the chain slack under foot").
SLACK_PHASE_DEG = 6.0


def local_mean_time(when_ut: datetime, lon_deg: float) -> datetime:
    """The mean time of a meridian from Universal Time: east longitude is ahead."""
    return when_ut + timedelta(hours=lon_deg / 15.0)


# ---------------------------------------------------------------------------
# The astronomical arguments
# ---------------------------------------------------------------------------


def _mean_longitudes(t: float) -> tuple[float, float, float, float]:
    """The moon's mean longitude s, the sun's h, the lunar perigee's p and the moon's
    ascending node's N, in degrees, at `t` Julian centuries from J2000 (Meeus eq. 47.1,
    25.2 and 47.7; the first the same formula `core.moon` uses for the moon's L')."""
    s = 218.3164477 + 481267.88123421 * t - 0.0015786 * t * t
    h = 280.46646 + 36000.76983 * t + 0.0003032 * t * t
    p = 83.3532465 + 4069.0137287 * t - 0.0103200 * t * t
    n = 125.0445479 - 1934.1362891 * t + 0.0020754 * t * t
    return s % 360.0, h % 360.0, p % 360.0, n % 360.0


def astronomical_arguments(when_ut: datetime) -> dict[str, tuple[float, float]]:
    """For M2, S2 and N2 at a moment of Universal Time: (V + u, f), the equilibrium
    argument with its nodal correction in degrees, and the node factor."""
    jd = julian_day(when_ut)
    t = (jd - 2451545.0) / 36525.0
    s, h, p, n = _mean_longitudes(t)
    hours = when_ut.hour + when_ut.minute / 60.0 + when_ut.second / 3600.0
    big_t = 15.0 * hours  # the mean sun's hour angle at Greenwich, from midnight
    nr = math.radians(n)
    f_lunar = 1.0004 - 0.0373 * math.cos(nr) + 0.0002 * math.cos(2.0 * nr)
    u_lunar = -2.14 * math.sin(nr)
    tau2 = 2.0 * (big_t + h - s)
    return {
        "M2": ((tau2 + u_lunar) % 360.0, f_lunar),
        "S2": ((2.0 * big_t) % 360.0, 1.0),
        "N2": ((tau2 - (s - p) + u_lunar) % 360.0, f_lunar),
    }


def moon_age_days(when_ut: datetime) -> float:
    """The moon's age by the mean longitudes (the almanac's arithmetic), for the check
    against `core.moon.moon_at`: (s − h) over the lunation's 360 degrees."""
    from freesail.core.moon import LUNATION_DAYS

    jd = julian_day(when_ut)
    t = (jd - 2451545.0) / 36525.0
    s, h, _, _ = _mean_longitudes(t)
    return ((s - h) % 360.0) / 360.0 * LUNATION_DAYS


# ---------------------------------------------------------------------------
# The world's tide
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Gauge:
    id: str
    name: str
    position: Position
    # a block's gauge may have none read (None: unverified, not invented), and then gives
    # the blend its constants and not its level; the eleven have each theirs
    mean_level_m: float | None
    constants: dict[str, tuple[float, float]]  # name -> (amplitude m, phase lag deg)
    # package 89: the regions of data/charts/manifest.yaml whose positions the gauge
    # serves (`block:` in the file, a region or a list of them); () for the eleven, which
    # serve every position
    blocks: tuple[str, ...] = ()


@dataclass(frozen=True)
class StreamArea:
    id: str
    name: str
    polygon: tuple[tuple[float, float], ...] | None  # (lat, lon) corners; None: everywhere
    axis_deg: float
    spring_kn: float
    neap_kn: float
    phase_h: float
    source: str = ""
    # package 38: the chart the area belongs to (`chart:` in the file, a region or a chart
    # of data/charts/manifest.yaml; a word for the reader and the blocks, not read by the
    # arithmetic), and for an area with no polygon the box it covers (`bounds:`), beyond
    # which it does not reach: the open Channel's statement is the Channel's and not
    # Biscay's, and beyond every area there is no stream until a block tabulates one
    chart: str = ""
    bounds: tuple[float, float, float, float] | None = None  # south, north, west, east
    # package 39f: a constant current over the tidal stream (`current:` in the file, the
    # point it sets toward in degrees and its rate in knots): the Strait's inset from the
    # Atlantic, which runs whatever the tide and which the tide's stream rides on, so that
    # the water's velocity is the two added. Nought for every area that names none, so
    # the Channel's and Biscay's streams are what they were.
    current_toward_deg: float = 0.0
    current_kn: float = 0.0

    def contains(self, pos: Position) -> bool:
        if self.polygon is None:
            if self.bounds is None:
                return True
            s, n, w, e = self.bounds
            return s <= pos.lat_deg <= n and w <= pos.lon_deg <= e
        return _point_in_polygon(pos.lat_deg, pos.lon_deg, self.polygon)


# Beyond every tabulated area (package 38): no stream, until a block adds the area.
NO_STREAM = StreamArea("open-sea", "the open sea, no stream tabulated", None, 0.0, 0.0, 0.0, 0.0)


def _point_in_polygon(lat: float, lon: float, poly: tuple[tuple[float, float], ...]) -> bool:
    inside = False
    n = len(poly)
    for i in range(n):
        y1, x1 = poly[i]
        y2, x2 = poly[(i + 1) % n]
        if (y1 > lat) != (y2 > lat):
            x = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
            if lon < x:
                inside = not inside
    return inside


@dataclass(frozen=True)
class TideState:
    """The tide at a place and a moment: the height above the chart's datum, the phase
    (degrees, 0 at high water, growing through the ebb to 180 at low water), the
    semidiurnal amplitude now and its neap and spring values (the range is twice these),
    whether it is rising, and the stream as a velocity over the ground."""

    height_m: float
    phase_deg: float
    amplitude_m: float
    neap_amplitude_m: float
    spring_amplitude_m: float
    rising: bool
    stream_east_ms: float
    stream_north_ms: float
    area_id: str
    axis_deg: float
    rate_kn: float  # the area's rate now, between its neap and its spring figure
    # package 38: the nearest gauge's distance in miles, and whether the place lies
    # beyond the reach of every gauge (the nearest alone then, its doubt to be said)
    gauge_nm: float = 0.0
    far: bool = False

    @property
    def stream_kn(self) -> float:
        return units.ms_to_knots(math.hypot(self.stream_east_ms, self.stream_north_ms))

    @property
    def stream_toward_deg(self) -> float:
        if self.stream_east_ms == 0.0 and self.stream_north_ms == 0.0:
            return self.axis_deg
        return math.degrees(math.atan2(self.stream_east_ms, self.stream_north_ms)) % 360.0

    @property
    def streaming(self) -> bool:
        """Whether there is a tidal stream here at all: beyond every tabulated area
        (`NO_STREAM`) and in an area whose rates are nought there is none, and so neither
        a flood nor an ebb (package 58a)."""
        return self.rate_kn > 0.0

    @property
    def flood(self) -> bool | None:
        """Whether the stream runs along its axis (the flood) rather than against it; None
        where there is no stream (package 58a; the cold review of 2026-10-22, R-04: outside
        every area `NO_STREAM`'s nought of stream fell back to its axis and read as the
        flood, so a ship sheering across an area's edge at anchor in the ebb read the flood
        outside and the ebb inside, and the log said her swing minute by minute at Horta)."""
        if not self.streaming:
            return None
        d = (self.stream_toward_deg - self.axis_deg + 180.0) % 360.0 - 180.0
        return abs(d) < 90.0

    @property
    def slack(self) -> bool:
        """At the turn: the stream under a tenth of the rate it runs at (`SLACK_PHASE_DEG`
        either side of the turn, since cos 84° is a tenth)."""
        return self.stream_kn < 0.1 * self.rate_kn

    @property
    def springs_fraction(self) -> float:
        """0 at mean neaps, 1 at mean springs, beyond either at the perigean and apogean."""
        span = self.spring_amplitude_m - self.neap_amplitude_m
        if span <= 1e-9:
            return 0.5
        return (self.amplitude_m - self.neap_amplitude_m) / span

    def to_dict(self) -> dict[str, Any]:
        return {
            "height_m": round(self.height_m, 2),
            "phase_deg": round(self.phase_deg, 1),
            "amplitude_m": round(self.amplitude_m, 2),
            "rising": self.rising,
            "stream_kn": round(self.stream_kn, 2),
            "stream_toward_deg": round(self.stream_toward_deg, 1),
            "area": self.area_id,
        }


class Tide:
    """The world's tide: the gauges, the stream areas and the arithmetic."""

    # a Tide pickled before package 38 (a checkpoint of an older save) lacks the reach and
    # the cache in its new form: the defaults a class gives an unpickled object
    reach_m: float = GAUGE_REACH_NM * units.NAUTICAL_MILE
    _about_cache: (
        dict[tuple[int, int], tuple[float, dict[str, tuple[float, float]], float, bool]] | None
    ) = None

    # package 89: a Tide pickled before the blocks' gauges were given their water
    block_gauges: list[Gauge] = []  # noqa: RUF012 (the class default an old pickle reads)
    block_bounds: dict[str, tuple[float, float, float, float]] = {}  # noqa: RUF012
    # package 94: a Tide pickled before the seam's taper has no open edges, and no taper
    open_edges: list[tuple[str, float, float, float]] = []  # noqa: RUF012
    band_nm: float = SEAM_BAND_NM

    def __init__(
        self,
        constituents: dict[str, Any],
        streams: dict[str, Any],
        regions: dict[str, tuple[float, float, float, float]] | None = None,
        manifest: str | Path | None = None,
    ):
        manifest = MANIFEST_PATH if manifest is None else manifest
        self.speeds: dict[str, float] = {
            str(k): float(v["speed_deg_per_h"]) for k, v in constituents["constituents"].items()
        }
        # the eleven, which serve every position, and the blocks' gauges, each serving the
        # positions within its own block's bounds and no other (package 89)
        self.gauges: list[Gauge] = []
        self.block_gauges = []
        for g in constituents["gauges"]:
            consts = {
                name: (float(g[name]["amplitude_m"]), float(g[name]["phase_deg"]))
                for name in self.speeds
            }
            blocks = _gauge_blocks(g)
            level = g.get("mean_level_m")
            if level is None and not blocks:
                raise ValueError(
                    f"the gauge '{g['id']}' has no mean level and no block: a gauge that "
                    "serves every position wants its level"
                )
            gauge = Gauge(
                str(g["id"]),
                str(g["name"]),
                Position(float(g["lat_deg"]), float(g["lon_deg"])),
                None if level is None else float(level),
                consts,
                blocks,
            )
            (self.block_gauges if blocks else self.gauges).append(gauge)
        self.block_bounds = {}
        if self.block_gauges:
            known = region_bounds(manifest) if regions is None else regions
            for g in self.block_gauges:
                for b in g.blocks:
                    if b not in known:
                        raise ValueError(
                            f"the gauge '{g.id}' names the block '{b}', which the chart's "
                            "manifest does not name"
                        )
                    self.block_bounds[b] = known[b]
        # the edges of the blocks' water where it meets charted water the eleven alone
        # serve (package 94: the seam's taper reads the distance to them). Package 112: an
        # edge is open only along the stretches where the chart answers WATER beyond it,
        # which the tool writes into the manifest at each build (`open_edges:`,
        # `water_stretches`), a charted box beyond an edge being no proof of water (a
        # layer's box over Spain's land opened the Gulf of Lion's edges to the eleven). A
        # manifest without the key, and a tide given its regions, read the boxes as before.
        written = open_stretches(manifest) if regions is None else None
        if written is not None:
            self.open_edges = written
        else:
            charted = list((charted_bounds(manifest) if regions is None else regions).values())
            self.open_edges = _open_edges(list(self.block_bounds.values()), charted)
        self.band_nm = SEAM_BAND_NM
        interpolation = constituents.get("interpolation") or {}
        self.power = float(interpolation.get("power", 2))
        self.reach_m = float(interpolation.get("reach_nm", GAUGE_REACH_NM)) * units.NAUTICAL_MILE
        self.areas: list[StreamArea] = []
        for a in streams["areas"]:
            poly = a.get("polygon")
            box = a.get("bounds")
            current = a.get("current") or {}
            self.areas.append(
                StreamArea(
                    str(a["id"]),
                    str(a["name"]),
                    tuple((float(p[0]), float(p[1])) for p in poly) if poly else None,
                    float(a["axis_deg"]),
                    float(a["spring_kn"]),
                    float(a["neap_kn"]),
                    float(a["phase_h"]),
                    str(a.get("source", "")),
                    str(a.get("chart", "")),
                    (
                        float(box["south"]),
                        float(box["north"]),
                        float(box["west"]),
                        float(box["east"]),
                    )
                    if box
                    else None,
                    float(current.get("toward_deg", 0.0)),
                    float(current.get("kn", 0.0)),
                )
            )
        self._about_cache = {}

    # -- the constants at a place -------------------------------------------------------

    def constants_at(self, pos: Position) -> tuple[float, dict[str, tuple[float, float]]]:
        """The mean level above datum and the (amplitude, phase lag) of each constituent
        at a position: the inverse-distance-squared mean over the gauges of the complex
        constants A e^{-ig} (the cotidal and corange geometry in its simplest form).
        Over the gauges within `reach_m` of the place (package 38): beyond the reach of
        every gauge the nearest alone, which `constants_about` says."""
        level, consts, _, _ = self.constants_about(pos)
        return level, consts

    def constants_about(
        self, pos: Position
    ) -> tuple[float, dict[str, tuple[float, float]], float, bool]:
        """`constants_at` with the nearest gauge's distance in miles and whether the
        place lies beyond the reach of every gauge (the nearest alone then: honest about
        the distance, and no blend across a coast)."""
        key = (
            int(math.floor(pos.lat_deg / CONSTANTS_CELL_DEG)),
            int(math.floor(pos.lon_deg / CONSTANTS_CELL_DEG)),
        )
        cache = self._about_cache
        if cache is None:
            cache = self._about_cache = {}
        found = cache.get(key)
        if found is not None:
            return found
        # Evaluated at the cell's centre, not at the point that happened to ask first: the
        # table is shared between the Worlds of one process, and a value that depended on
        # the first asker made a passage's log depend on the worlds built before it
        # (package 35 found the schooner's pinned digest moving with the suite's order).
        centre = Position(
            (key[0] + 0.5) * CONSTANTS_CELL_DEG,
            (key[1] + 0.5) * CONSTANTS_CELL_DEG,
        )
        # the membership (package 89), by the cell's centre as the blend is: the eleven,
        # and within a block's bounds the block's gauges beside them
        gauges = self.gauges_at(centre)
        mean_level, sums, nearest, far = self._blend(centre, gauges)
        if gauges is not self.gauges:
            # the seam's taper (package 94): within the band inside a block's open edge
            # the block's water and the eleven's alone, mixed on each constituent's
            # amplitude and phase (`_taper`) and on the level by the taper's weight
            # there (the cell's centre's, as the membership is), so that the cache's key,
            # the cell, is the taper's too; not where the eleven are beyond their reach
            # (far: a far gauge's guess is no water to taper toward, and the block's own
            # stands to its edge)
            weight = self.taper_at(centre)
            far_11 = True
            if weight < 1.0:
                level_11, sums_11, _, far_11 = self._blend(centre, self.gauges)
            if not far_11:
                mean_level = weight * mean_level + (1.0 - weight) * level_11
                sums = {name: _taper(sums_11[name], z, weight) for name, z in sums.items()}
        # the amplitude by `math.hypot`, Python's own code and the same answer on every
        # system, never `abs(z)`: the modulus of a complex number is the C library's hypot,
        # which two versions of one library answer differently in the last place (package
        # 128, step 3: carried fault 74, a long day sailed otherwise on a newer Linux; truth
        # 7-840 keeps it so here, in `at` and in `_taper`)
        consts = {
            name: (math.hypot(z.real, z.imag), (-math.degrees(cmath.phase(z))) % 360.0)
            for name, z in sums.items()
        }
        out = (mean_level, consts, nearest / units.NAUTICAL_MILE, far)
        if len(cache) > 256:
            cache.clear()
        cache[key] = out
        return out

    def _blend(
        self, centre: Position, gauges: list[Gauge]
    ) -> tuple[float, dict[str, complex], float, bool]:
        """The blend of `gauges` at a cell's centre: the mean level, each constituent's
        complex constant A e^{-ig} by the inverse square of the distance over the gauges
        within the reach (the nearest alone beyond it), the nearest's distance in metres
        and whether it is far."""
        distances = [bearing_and_distance(centre, g.position)[1] for g in gauges]
        nearest = min(distances)
        within = [g for g, d in zip(gauges, distances, strict=True) if d <= self.reach_m]
        far = not within
        if far:
            within = [gauges[distances.index(nearest)]]
        total = 0.0
        level = 0.0
        level_total = 0.0
        sums: dict[str, complex] = {name: 0j for name in self.speeds}
        for g in within:
            _, d = bearing_and_distance(centre, g.position)
            w = 1.0 / max(d, GAUGE_FLOOR_M) ** self.power
            total += w
            if g.mean_level_m is not None:
                level_total += w
                level += w * g.mean_level_m
            for name, (amp, lag) in g.constants.items():
                sums[name] += w * cmath.rect(amp, -math.radians(lag))
        for name in sums:
            sums[name] /= total
        if level_total > 0.0:
            mean_level = level / level_total
        else:
            # every gauge of the blend a block's with its level unread (the Strait's, the
            # islands'): the level is the eleven's there, as it was, and not invented
            mean_level = self._eleven_level(centre)
        return mean_level, sums, nearest, far

    def open_edge_nm(self, pos: Position) -> float:
        """The distance in miles from a position to the nearest edge of the blocks' water
        where it meets water no block holds (`open_edges`; package 94), by the flat
        approximation at the position's latitude; infinite with no edge."""
        mile_lon = math.cos(math.radians(pos.lat_deg))
        best = math.inf
        for axis, at, lo, hi in self.open_edges:
            if axis == "lat":
                dy = (pos.lat_deg - at) * 60.0
                dx = (pos.lon_deg - min(max(pos.lon_deg, lo), hi)) * 60.0 * mile_lon
            else:
                dx = (pos.lon_deg - at) * 60.0 * mile_lon
                dy = (pos.lat_deg - min(max(pos.lat_deg, lo), hi)) * 60.0
            best = min(best, math.hypot(dx, dy))
        return best

    def taper_at(self, pos: Position) -> float:
        """The weight of a block's water against the eleven's alone at a position within a
        block (package 94): nought at the block's open edge, whole beyond `band_nm` inside
        it, rising between as the smoothstep of the distance's fraction of the band."""
        if self.band_nm <= 0.0:
            return 1.0
        x = self.open_edge_nm(pos) / self.band_nm
        if x >= 1.0:
            return 1.0
        return x * x * (3.0 - 2.0 * x)

    def blocks_at(self, pos: Position) -> frozenset[str]:
        """The blocks whose bounds hold a position, of those the gauges name (package
        89; a position on two regions' bounds, the Ligurian sea's and the Tyrrhenian's
        overlap, is within both)."""
        return frozenset(
            b
            for b, (s, n, w, e) in self.block_bounds.items()
            if s <= pos.lat_deg <= n and w <= pos.lon_deg <= e
        )

    def gauges_at(self, pos: Position) -> list[Gauge]:
        """The gauges that serve a position (package 89): the eleven everywhere, and
        within a block's bounds the block's gauges after them; outside every block the
        eleven alone, so that no position outside a block reads anything new."""
        blocks = self.blocks_at(pos)
        if not blocks:
            return self.gauges
        return self.gauges + [g for g in self.block_gauges if blocks.intersection(g.blocks)]

    def _eleven_level(self, pos: Position) -> float:
        """The mean level the eleven alone give a position, as the blend gave it before
        package 89: the gauges within the reach, else the nearest alone."""
        distances = [bearing_and_distance(pos, g.position)[1] for g in self.gauges]
        within = [
            (g, d) for g, d in zip(self.gauges, distances, strict=True) if d <= self.reach_m
        ] or [(self.gauges[distances.index(min(distances))], min(distances))]
        total = 0.0
        level = 0.0
        for g, d in within:
            w = 1.0 / max(d, GAUGE_FLOOR_M) ** self.power
            total += w
            level += w * float(g.mean_level_m or 0.0)
        return level / total

    def nearest_gauge(self, pos: Position) -> tuple[Gauge, float]:
        """The nearest gauge that serves a position (`gauges_at`) and its distance in
        miles."""
        best = min(self.gauges_at(pos), key=lambda g: bearing_and_distance(pos, g.position)[1])
        return best, bearing_and_distance(pos, best.position)[1] / units.NAUTICAL_MILE

    def area_at(self, pos: Position) -> StreamArea:
        """The stream area a position lies in: the first whose polygon holds it, else the
        first with no polygon whose bounds do (or that has none); beyond every area
        `NO_STREAM` (package 38), until a block tabulates the water."""
        for a in self.areas:
            if a.contains(pos):
                return a
        return NO_STREAM

    # -- the tide at a place and a moment -----------------------------------------------

    def _z(self, pos: Position, when_ut: datetime) -> tuple[float, complex, float, float]:
        level, consts = self.constants_at(pos)
        args = astronomical_arguments(when_ut)
        z = 0j
        for name, (amp, lag) in consts.items():
            v_u, f = args[name]
            z += cmath.rect(f * amp, math.radians(v_u - lag))
        a_m2, a_s2 = consts["M2"][0], consts["S2"][0]
        return level, z, a_m2 - a_s2, a_m2 + a_s2

    def at(self, pos: Position, when_ut: datetime) -> TideState:
        level, z, neap, spring = self._z(pos, when_ut)
        _, _, gauge_nm, far = self.constants_about(pos)
        phase = math.degrees(cmath.phase(z)) % 360.0
        amplitude = math.hypot(z.real, z.imag)  # not `abs(z)`: see `constants_about`
        area = self.area_at(pos)
        span = spring - neap
        fraction = (amplitude - neap) / span if span > 1e-9 else 0.5
        rate_kn = area.neap_kn + (area.spring_kn - area.neap_kn) * fraction
        # the flood runs strongest `phase_h` hours after local high water: the stream is a
        # cosine of the height's phase, shifted by the area's phase at M2's rate
        shift = area.phase_h * self.speeds["M2"]
        along = rate_kn * math.cos(math.radians(phase - shift))
        speed = units.knots_to_ms(along)
        axis = math.radians(area.axis_deg)
        east, north = speed * math.sin(axis), speed * math.cos(axis)
        if area.current_kn:
            # package 39f: the constant current the tide's stream rides on (the Strait's
            # inset), added as a velocity
            toward = math.radians(area.current_toward_deg)
            current = units.knots_to_ms(area.current_kn)
            east += current * math.sin(toward)
            north += current * math.cos(toward)
        rising = math.sin(math.radians(phase)) < 0.0  # the phase grows: past 180 it rises
        return TideState(
            height_m=level + z.real,
            phase_deg=phase,
            amplitude_m=amplitude,
            neap_amplitude_m=neap,
            spring_amplitude_m=spring,
            rising=rising,
            stream_east_ms=east,
            stream_north_ms=north,
            area_id=area.id,
            axis_deg=area.axis_deg,
            rate_kn=rate_kn,
            gauge_nm=gauge_nm,
            far=far,
        )

    def height_at(self, pos: Position, when_ut: datetime) -> float:
        level, z, _, _ = self._z(pos, when_ut)
        return level + z.real

    def stream_at(self, pos: Position, when_ut: datetime) -> tuple[float, float]:
        s = self.at(pos, when_ut)
        return s.stream_east_ms, s.stream_north_ms

    def high_waters(
        self, pos: Position, from_ut: datetime, hours: float = 24.0
    ) -> list[tuple[datetime, float]]:
        """The high waters at a place in the hours from `from_ut`: the times (Universal
        Time) and heights above datum, found by the minute and refined on the parabola
        through the three readings about the crest."""
        n = int(hours * 60)
        heights = [self.height_at(pos, from_ut + timedelta(minutes=i)) for i in range(n + 1)]
        out = []
        for i in range(1, n):
            if heights[i] >= heights[i - 1] and heights[i] > heights[i + 1]:
                a, b, c = heights[i - 1], heights[i], heights[i + 1]
                denom = a - 2.0 * b + c
                offset = 0.5 * (a - c) / denom if abs(denom) > 1e-12 else 0.0
                when = from_ut + timedelta(minutes=i + offset)
                out.append((when, b - 0.25 * (a - c) * offset))
        return out

    def establishment_at(self, pos: Position) -> float:
        """The world's own establishment of a place: the hour of high water on the day of
        full and change, local mean time, from the constants alone. At syzygy the
        arguments of M2 and S2 coincide, so the crest falls at the argument of
        A_M2 e^{i g_M2} + A_S2 e^{i g_S2} (the sun's tide pulling the moon's later or
        earlier by its phase difference: the vulgar establishment of Whewell 1833 against
        the corrected, which is the M2 lag alone), at thirty degrees an hour."""
        _, consts = self.constants_at(pos)
        a_m2, g_m2 = consts["M2"]
        a_s2, g_s2 = consts["S2"]
        crest = cmath.rect(a_m2, math.radians(g_m2)) + cmath.rect(a_s2, math.radians(g_s2))
        hours_ut = (math.degrees(cmath.phase(crest)) % 360.0) / self.speeds["S2"]
        return (hours_ut + pos.lon_deg / 15.0) % 12.0


def load_tide(
    constituents: str | Path = CONSTITUENTS_PATH,
    streams: str | Path = STREAMS_PATH,
    manifest: str | Path | None = None,
) -> Tide:
    c = yaml.safe_load(Path(constituents).read_text(encoding="utf-8"))
    s = yaml.safe_load(Path(streams).read_text(encoding="utf-8"))
    return Tide(c, s, manifest=manifest)


def _gauge_blocks(g: dict[str, Any]) -> tuple[str, ...]:
    """A gauge's `block:` (package 89): a region of the chart's manifest, or a list of
    them where a block became two or three; absent for the eleven. A `block:` that names
    nothing is refused: a block's gauge without its block would serve everywhere."""
    if "block" not in g:
        return ()
    raw = g["block"]
    blocks = tuple(str(b) for b in (raw if isinstance(raw, list) else [raw]) if b)
    if not blocks:
        raise ValueError(f"the gauge '{g.get('id')}' has a `block:` that names no region")
    return blocks


def _taper(eleven: complex, block: complex, weight: float) -> complex:
    """A constituent's constant between the eleven's and the block's (package 94): the
    amplitude and the phase each by the weight, the phase the shorter way round, so that
    the range across the band runs from the one to the other with no false node where
    the two are far apart in phase (mixed as complex numbers, 89's step of 102 degrees
    at 1 W gave the spring range a dip to three fifths mid-band)."""
    turn = (math.degrees(cmath.phase(block) - cmath.phase(eleven)) + 180.0) % 360.0 - 180.0
    # each modulus by `math.hypot`, not `abs`: see `constants_about`
    amplitude = weight * math.hypot(block.real, block.imag) + (1.0 - weight) * math.hypot(
        eleven.real, eleven.imag
    )
    return cmath.rect(amplitude, cmath.phase(eleven) + math.radians(weight * turn))


def _open_edges(
    boxes: list[tuple[float, float, float, float]],
    charted: list[tuple[float, float, float, float]],
) -> list[tuple[str, float, float, float]]:
    """The edges of the union of the blocks' bounds (south, north, west, east) that meet
    charted water no block holds (package 94), as ("lat", the latitude, the west end, the
    east end) and ("lon", the longitude, the south end, the north end): each box's edge
    less the stretches another block covers on its far side (a seam between two blocks,
    the Mediterranean west's at 0.05 E, is no open edge) and kept where a region or the
    corridor (`charted`) lies on its far side (the Channel east's at 1 W, where
    channel-mid's water is the eleven's, is open; its east bound at 2.5 E, beyond which
    nothing is charted, is not)."""

    def less(lo: float, hi: float, cuts: list[tuple[float, float]]) -> list[tuple[float, float]]:
        out = [(lo, hi)]
        for a, b in cuts:
            nxt = []
            for x, y in out:
                if b <= x or a >= y:
                    nxt.append((x, y))
                    continue
                if a > x:
                    nxt.append((x, a))
                if b < y:
                    nxt.append((b, y))
            out = nxt
        return out

    def keep(
        parts: list[tuple[float, float]], spans: list[tuple[float, float]]
    ) -> list[tuple[float, float]]:
        out = []
        for x, y in parts:
            for a, b in spans:
                lo, hi = max(x, a), min(y, b)
                if hi > lo:
                    out.append((lo, hi))
        return out

    blocks = sorted(set(boxes))
    edges: list[tuple[str, float, float, float]] = []
    for box in blocks:
        s, n, w, e = box
        others = [c for c in blocks if c != box]
        # each edge: the boxes that hold the water just beyond it, and the stretch of the
        # edge along them (the south edge's west to east, the west edge's south to north)
        for kind, at, lo, hi, beyond, span in (
            ("lat", s, w, e, lambda c, s=s: c[0] < s <= c[1], lambda c: (c[2], c[3])),
            ("lat", n, w, e, lambda c, n=n: c[0] <= n < c[1], lambda c: (c[2], c[3])),
            ("lon", w, s, n, lambda c, w=w: c[2] < w <= c[3], lambda c: (c[0], c[1])),
            ("lon", e, s, n, lambda c, e=e: c[2] <= e < c[3], lambda c: (c[0], c[1])),
        ):
            parts = less(lo, hi, [span(c) for c in others if beyond(c)])
            parts = keep(parts, [span(c) for c in charted if beyond(c)])
            edges += [(kind, at, a, b) for a, b in parts]
    return list(dict.fromkeys(edges))  # a stretch two charted boxes hold, once


_REGION_BOUNDS: dict[str, dict[str, tuple[float, float, float, float]]] = {}


def region_bounds(path: str | Path = MANIFEST_PATH) -> dict[str, tuple[float, float, float, float]]:
    """The regions' bounds of the chart's manifest (south, north, west, east), read once a
    process (package 89: the blocks a gauge is kept to), and the manifest's tide regions,
    bounds with no tiles for the gauges' membership alone (package 94: `solent`)."""
    key = str(path)
    found = _REGION_BOUNDS.get(key)
    if found is not None:
        return found
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)  # the manifest is long
    doc = yaml.load(Path(path).read_text(encoding="utf-8"), Loader=loader) or {}  # noqa: S506
    out = {
        str(name): tuple(float(r["bounds"][k]) for k in ("south", "north", "west", "east"))
        for name, r in {**(doc.get("regions") or {}), **(doc.get("tide_regions") or {})}.items()
        if r.get("bounds")
    }
    _REGION_BOUNDS[key] = out
    return out


_CHARTED_BOUNDS: dict[str, dict[str, tuple[float, float, float, float]]] = {}


def charted_bounds(
    path: str | Path = MANIFEST_PATH,
) -> dict[str, tuple[float, float, float, float]]:
    """The bounds of the charted water (south, north, west, east): the manifest's regions
    and its corridors, read once a process (package 94: the seam's taper is toward charted
    water alone)."""
    key = str(path)
    found = _CHARTED_BOUNDS.get(key)
    if found is not None:
        return found
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)  # the manifest is long
    doc = yaml.load(Path(path).read_text(encoding="utf-8"), Loader=loader) or {}  # noqa: S506
    out = dict(region_bounds(path))
    for name, c in (doc.get("corridors") or {}).items():
        if c.get("bounds"):
            out[f"corridor:{name}"] = tuple(
                float(c["bounds"][k]) for k in ("south", "north", "west", "east")
            )
    _CHARTED_BOUNDS[key] = out
    return out


_OPEN_STRETCHES: dict[str, list[tuple[str, float, float, float]] | None] = {}

# Package 112: the open edges are sampled every OPEN_EDGE_STEP_DEG along each candidate
# edge, the water read OPEN_EDGE_STEP_DEG beyond it (about a cable and a half; JUDGEMENT:
# beyond the edge and within the chart's cells there)
OPEN_EDGE_STEP_DEG = 0.01


def open_stretches(
    path: str | Path = MANIFEST_PATH,
) -> list[tuple[str, float, float, float]] | None:
    """The open edges the tool wrote into the manifest (`open_edges:`, package 112), as
    `Tide.open_edges` holds them; None where the manifest has no such key (a tree built
    before package 112, or a manifest a test writes), which then reads the boxes as before.
    Read once a process."""
    key = str(path)
    if key in _OPEN_STRETCHES:
        return _OPEN_STRETCHES[key]
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)  # the manifest is long
    doc = yaml.load(Path(path).read_text(encoding="utf-8"), Loader=loader) or {}  # noqa: S506
    entry = doc.get("open_edges")
    out = (
        None
        if entry is None
        else [
            (str(a), float(at), float(lo), float(hi))
            for a, at, lo, hi in entry.get("stretches") or []
        ]
    )
    _OPEN_STRETCHES[key] = out
    return out


def candidate_edges(
    manifest: str | Path = MANIFEST_PATH, constituents: str | Path = CONSTITUENTS_PATH
) -> tuple[list[tuple[str, float, float, float]], list[tuple[float, float, float, float]]]:
    """The edges of the blocks' bounds that meet a charted box no block holds (package 94's
    rule, `_open_edges`), and the blocks' bounds: the gauges' blocks of the constituents'
    file within the manifest's regions and tide regions."""
    doc = yaml.safe_load(Path(constituents).read_text(encoding="utf-8"))
    regions = region_bounds(manifest)
    blocks = sorted({regions[b] for g in doc["gauges"] for b in _gauge_blocks(g) if b in regions})
    return _open_edges(blocks, list(charted_bounds(manifest).values())), blocks


def water_stretches(
    edges: list[tuple[str, float, float, float]],
    blocks: list[tuple[float, float, float, float]],
    is_water: Any,
    step_deg: float = OPEN_EDGE_STEP_DEG,
) -> list[tuple[str, float, float, float]]:
    """The stretches of the edges along which the chart answers water just beyond them
    (package 112; `is_water(lat, lon)` the chart's word): each edge cut into steps of
    `step_deg`, each step's middle read `step_deg` beyond the edge on the side outside
    every block, and the runs of water kept, rounded to the micro-degree so that the same
    tree gives the same stretches."""

    def outside(lat: float, lon: float) -> bool:
        return not any(s <= lat <= n and w <= lon <= e for s, n, w, e in blocks)

    out: list[tuple[str, float, float, float]] = []
    for axis, at, lo, hi in edges:
        n = max(1, int(round((hi - lo) / step_deg)))
        run: float | None = None
        for i in range(n + 1):
            wet = False
            if i < n:
                x = lo + (i + 0.5) * (hi - lo) / n
                for off in (step_deg, -step_deg):
                    lat, lon = (at + off, x) if axis == "lat" else (x, at + off)
                    if outside(lat, lon):
                        wet = bool(is_water(lat, lon))
                        break
            here = lo + i * (hi - lo) / n
            if wet and run is None:
                run = here
            elif not wet and run is not None:
                out.append((axis, round(at, 6), round(run, 6), round(here, 6)))
                run = None
    return out


# ---------------------------------------------------------------------------
# The captain's tide: the epitome's table and Moore's rule
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EpitomePort:
    name: str
    position: Position
    hw_h: int
    hw_m: int
    spring_rise_ft: float | None = None
    bearing: str | None = None  # Moore's table: the moon's bearing at high water
    note: str = ""
    # package 37j: the rise is JUDGEMENT where the period's table gives none (the world's
    # spring range rounded to the foot, as the directions' rates are)
    rise_judgement: bool = False

    @property
    def establishment_h(self) -> float:
        return self.hw_h + self.hw_m / 60.0

    @property
    def establishment_words(self) -> str:
        return time_words(self.establishment_h, clock=False)


@dataclass
class Epitome:
    """The captain's table of high water at full and change, by port, and the rule he
    works the day's tide by: the epitome's (`norie`) or Moore's (`moore`)."""

    table: str
    title: str
    ports: list[EpitomePort]
    minutes_per_day: float = 48.0
    source: str = field(default="")

    @classmethod
    def load(cls, table: str, path: str | Path = ESTABLISHMENTS_PATH) -> Epitome:
        doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        tables = doc.get("tables") or {}
        if table not in tables:
            known = ", ".join(sorted(tables))
            raise ValueError(f"no epitome table named '{table}' (the tables are {known})")
        t = tables[table]
        ports = [
            EpitomePort(
                str(p["name"]),
                Position(float(p["lat_deg"]), float(p["lon_deg"])),
                int(p["hw_h"]),
                int(p["hw_m"]),
                None if p.get("spring_rise_ft") is None else float(p["spring_rise_ft"]),
                str(p["bearing"]) if p.get("bearing") else None,
                str(p.get("note", "")),
                bool(p.get("rise_judgement", False)),
            )
            for p in t["ports"]
        ]
        return cls(
            table, str(t.get("title", table)), ports, float(doc.get("minutes_per_day_of_age", 48))
        )

    def by_name(self, name: str) -> EpitomePort | None:
        key = _key(name)
        for p in self.ports:
            if _key(p.name) == key:
                return p
        return None

    def nearest(self, pos: Position) -> tuple[EpitomePort, float]:
        """The nearest port of the table to a position, and its distance in miles."""
        best = None
        for p in self.ports:
            _, d = bearing_and_distance(pos, p.position)
            if best is None or d < best[1]:
                best = (p, d)
        assert best is not None
        return best[0], best[1] / units.NAUTICAL_MILE

    def high_waters(self, port: EpitomePort, age_days: float, day: date) -> list[datetime]:
        """Moore's rule for the day: the moon's southing `age × 48 minutes` past noon,
        plus the establishment, gives the afternoon's high water; the other tide is
        twelve hours and twenty-five minutes before or after. The two that fall within
        the civil day, in the port's own time (the ship's clock keeps near enough it)."""
        southing_min = moore_minutes(age_days, self.minutes_per_day)
        noon = datetime(day.year, day.month, day.day, 12, 0)
        hw = noon + timedelta(minutes=southing_min + port.establishment_h * 60.0)
        half = timedelta(hours=12, minutes=25)
        candidates = [hw - 2 * half, hw - half, hw, hw + half]
        start = datetime(day.year, day.month, day.day)
        end = start + timedelta(days=1)
        return [t for t in candidates if start <= t < end]


def moore_minutes(age_days: float, minutes_per_day: float = 48.0) -> float:
    """The moon's southing past noon by Moore's rule, in minutes: the age times 48,
    "the quotient will be the hours, and the remainder the minutes" (Moore 1799). The
    age is taken as the master reckons it from the almanac's hour of the change, to the
    quarter of a day (`Navigation.almanac_age_days`): a whole day's age alone puts the
    tide up to 48 minutes out, the day's worth of Moore's rule itself."""
    return (age_days * minutes_per_day) % (24.0 * 60.0)


# ---------------------------------------------------------------------------
# The captain's tide: what his sailing directions say of each water (package 37e)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class BookStream:
    """What the master's sailing directions say of one water (`data/tides/streams.yaml`,
    each area's `book:`): the point the flood sets toward, the rate at springs to the
    half knot and at neaps, and the hour after high water (at the nearest place in his
    epitome) at which the flood runs strongest. The area's polygon is the water the
    statement is of; the world's own figures for it are beside it in the file and are
    not here."""

    id: str
    name: str
    polygon: tuple[tuple[float, float], ...] | None  # (lat, lon) corners; None: the rest
    set_point: str  # 'NE by N'
    set_rad: float
    spring_kn: float
    neap_kn: float
    strongest_h: float
    source: str = ""
    judgement: tuple[str, ...] = ()
    # package 39d: a statement with no polygon is of its area's `bounds:` and no farther,
    # as the world's area is (the open Channel's statement is the Channel's, not that of
    # every water within the directions' limits once they reach Portugal)
    bounds: tuple[float, float, float, float] | None = None  # south, north, west, east
    # package 39f: what the directions say of a constant current under the tide (the
    # Strait's inset: "the current from the Ocean generally sets to the eastward"), the
    # point it sets toward and its rate to the half knot; none where the book says none
    current_point: str = ""
    current_rad: float = 0.0
    current_kn: float = 0.0

    def contains(self, pos: Position) -> bool:
        if self.polygon is None:
            if self.bounds is None:
                return True
            s, n, w, e = self.bounds
            return s <= pos.lat_deg <= n and w <= pos.lon_deg <= e
        return _point_in_polygon(pos.lat_deg, pos.lon_deg, self.polygon)

    def rate_kn(self, springs: float) -> float:
        """The rate at the tide's strength, between the book's neaps (`springs` 0) and
        its springs (1)."""
        return self.neap_kn + (self.spring_kn - self.neap_kn) * max(0.0, min(1.0, springs))


@dataclass(frozen=True)
class Directions:
    """The master's sailing directions for the streams: the statements by water, in the
    file's order (the first whose water holds a position is that position's; the last,
    with no polygon, is the open Channel), and the limits of the waters they cover,
    beyond which he has no statement. **Nothing of the world's tide is here**: the
    master looks his account up in it, never the ship's true place."""

    areas: tuple[BookStream, ...]
    limits: tuple[float, float, float, float]  # south, north, west, east: the first box
    # package 39d: the waters the directions cover, box by box (`book_limits` as a list,
    # each block its own box: one box over the Channel and Portugal would have taken in
    # the Western Approaches west of 7 W and Biscay south); () is `limits` alone
    boxes: tuple[tuple[float, float, float, float], ...] = ()

    def area_at(self, pos: Position) -> BookStream | None:
        """The statement for the water a position lies in; None beyond the directions'
        limits."""
        if not any(
            south <= pos.lat_deg <= north and west <= pos.lon_deg <= east
            for south, north, west, east in (self.boxes or (self.limits,))
        ):
            return None
        for a in self.areas:
            if a.contains(pos):
                return a
        return None

    def by_id(self, area_id: str) -> BookStream | None:
        for a in self.areas:
            if a.id == area_id:
                return a
        return None


_DIRECTIONS: dict[str, Directions] = {}


def load_directions(streams: str | Path = STREAMS_PATH) -> Directions:
    """The directions' statements, read once a process from the streams' file (pure
    data, shared between Worlds as the tide's tables are)."""
    key = str(streams)
    found = _DIRECTIONS.get(key)
    if found is not None:
        return found
    doc = yaml.safe_load(Path(streams).read_text(encoding="utf-8"))
    areas = []
    for a in doc["areas"]:
        book = a.get("book")
        if not book:
            continue
        point = str(book["set"])
        toward = units.parse_compass_point(point)
        if toward is None:
            raise ValueError(f"{streams}: the directions' set '{point}' is no compass point")
        poly = a.get("polygon")
        current = book.get("current") or {}
        current_rad = 0.0
        current_point = ""
        if current:
            found = units.parse_compass_point(str(current["set"]))
            if found is None:
                raise ValueError(
                    f"{streams}: the directions' current '{current['set']}' is no compass point"
                )
            current_rad, current_point = found, units.point_name(found)
        areas.append(
            BookStream(
                str(a["id"]),
                str(a["name"]),
                tuple((float(p[0]), float(p[1])) for p in poly) if poly else None,
                units.point_name(toward),
                toward,
                float(book["spring_kn"]),
                float(book["neap_kn"]),
                float(book["strongest_h"]),
                str(book.get("source", "")),
                tuple(str(x) for x in (book.get("judgement") or ())),
                (
                    tuple(float(a["bounds"][k]) for k in ("south", "north", "west", "east"))
                    if not poly and a.get("bounds")
                    else None
                ),
                current_point,
                current_rad,
                float(current.get("kn", 0.0)),
            )
        )
    lims = doc.get("book_limits") or {}
    boxes = tuple(
        (
            float(lim.get("south", -90.0)),
            float(lim.get("north", 90.0)),
            float(lim.get("west", -180.0)),
            float(lim.get("east", 180.0)),
        )
        for lim in (lims if isinstance(lims, list) else [lims])
    )
    out = Directions(tuple(areas), boxes[0], boxes)
    _DIRECTIONS[key] = out
    return out


def time_words(hours: float, clock: bool = True) -> str:
    """'half past four in the afternoon', 'a quarter to five in the morning' for a time
    of day in hours; with `clock` False, '5h 15m', the table's form."""
    if not clock:
        h = int(hours) % 24
        m = int(round((hours - int(hours)) * 60.0))
        if m == 60:
            h, m = h + 1, 0
        return f"{h}h {m:02d}m"
    total = int(round(hours * 60.0)) % (24 * 60)
    h, m = divmod(total, 60)
    quarter = int(round(m / 15.0))
    if quarter == 4:
        h, quarter = (h + 1) % 24, 0
    hour12 = h % 12 or 12
    next12 = (h + 1) % 12 or 12
    if h < 12:
        part = "in the morning" if h >= 4 else "in the middle watch"
    elif h < 17:
        # the noon hour past noon is the afternoon's: "half past twelve in the afternoon",
        # never "half past twelve at noon" (the cold review of 2026-11-14, 5.3 item 10;
        # package 115 D4); noon itself is the head's word below
        part = "in the afternoon"
    else:
        part = "in the evening" if h < 21 else "at night"
    if quarter == 0:
        head = "noon" if h == 12 else "midnight" if h == 0 else f"{_hour_word(hour12)} o'clock"
        return head if h in (0, 12) else f"{head} {part}"
    if quarter == 1:
        return f"a quarter past {_hour_word(hour12)} {part}"
    if quarter == 2:
        return f"half past {_hour_word(hour12)} {part}"
    return f"a quarter to {_hour_word(next12)} {part}"


_HOUR_WORDS = (
    "twelve", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "eleven", "twelve",
)  # fmt: skip


def _hour_word(h: int) -> str:
    return _HOUR_WORDS[h % 12 or 12]


def _key(name: str) -> str:
    words = name_words(name)
    if words and words[0] == "the":
        words = words[1:]
    return " ".join(words)
