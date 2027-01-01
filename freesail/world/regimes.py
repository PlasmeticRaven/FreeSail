"""The regimes of a nation's ships (spec M7 §22; package 72; docs/design/Design-Squadrons.md):
in port, in ordinary, on station, on passage, in convoy or escorting, on blockade, in chase,
each a few rules in data (`data/regimes.yaml`) and each nation's knobs in `data/nations.yaml`
(`naval:`). This module holds the two that are the far body's own minute: **a ship in
ordinary** (a hull at a port's anchorage with no company and no intent, `Vessel.regime ==
"in ordinary"`), commissioned with a delay by the director (`ship "X": commissioned for
<intent>`) or by the business, and **the sortie** (a nation that keeps port and slips out
when the blockade is blown off: her ship in ordinary with a `sortie` intent sails when no
enemy man of war has been within the regime's distance of the port's outer road for the
regime's minutes). The convoys, the blockades and the stations the business draws by the
same data (`business.py`); the set's books are `data/squadrons/`.
"""

from __future__ import annotations

import functools
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from freesail import units
from freesail.world.geo import Position, bearing_and_distance

__all__ = ["REGIMES", "commission", "load_regimes", "minute", "regime_knob", "put_in_ordinary"]

REGIMES_PATH = Path(__file__).resolve().parents[2] / "data" / "regimes.yaml"
REGIMES: tuple[str, ...] = (
    "in port",
    "in ordinary",
    "on station",
    "on passage",
    "in convoy",
    "escorting",
    "on blockade",
    "in chase",
)

_LOADED: dict[str, Any] | None = None


def load_regimes(path: str | Path = REGIMES_PATH) -> dict[str, Any]:
    global _LOADED
    if _LOADED is None or str(path) != str(REGIMES_PATH):
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        data = {str(k): (v or {}) for k, v in (raw.get("regimes") or {}).items()}
        if str(path) == str(REGIMES_PATH):
            _LOADED = data
        return data
    return _LOADED


def regime_knob(regime: str, key: str, default: Any = None) -> Any:
    raw = (load_regimes().get(regime) or {}).get(key)
    if isinstance(raw, dict) and "value" in raw:
        return raw["value"]
    return default if raw is None else raw


def naval_of(world: Any, nation_id: str) -> dict[str, Any]:
    """A nation's `naval:` knobs, {} for a nation with none."""
    nations = getattr(world, "nations", None)
    try:
        nation = nations.get(nation_id) if nations is not None else None
    except KeyError:
        nation = None
    return dict(getattr(nation, "naval", None) or {})


# ---------------------------------------------------------------------------
# In ordinary, and the commission
# ---------------------------------------------------------------------------


def put_in_ordinary(world: Any, vessel: Any, port: Any, sortie: str = "") -> None:
    """A hull laid up at the port's anchorage: no brain, the anchor plan, the regime."""
    vessel.brain = None
    vessel.intent_words = ""
    vessel.plan = [("anchor", port.id)]
    vessel.saved_plan = None
    vessel.cycle = False
    vessel.state = "in port"
    vessel.regime = "in ordinary"
    vessel.sortie = " ".join(str(sortie or "").split())
    vessel.commission_tick = -1
    vessel.goal = f"in ordinary at {port.name}"


# ---------------------------------------------------------------------------
# The berth (fault 38 of today's ships; the lead's nudges 125 and 128)
# ---------------------------------------------------------------------------
#
# A hull laid up at a port's anchorage, or taken up asleep at her anchor, is laid where she
# floats. She is moved only if, laid where she is laid today, she would take the ground at the
# lowest of the tide anywhere on her swinging circle; she is then laid at the nearest berth
# within a mile of the anchorage's mark with a fathom under her keel over her whole circle,
# and where there is none she is not laid there. A hull that floats where she lies today is
# laid there as before.
#
# - Her swinging circle: about her anchor, the cable along the ground and her own length
#   (`scripts._scope_warning`'s circle). The cable is the scope the take-up veers (five times
#   the depth, at most her anchor's whole cable: `scripts._scope_plan`) at the highest of the
#   tide, along the ground at the lowest: the widest circle she swings.
# - The ground: the least of the chart's own surface over the whole circle, rim and all
#   (`least_over_circle`, the lead's nudge 139), against her draught at the lowest of the tide
#   (`Chart.aground`'s test, her keel upright at her anchor; a place with no depth on the chart
#   cannot touch, as there), and each charted danger whose head leaves less water over it than
#   she wants within its reach (`Chart.danger_under`'s) of the circle.
# - A berth is a place she can anchor in: her anchor's whole cable three times the depth at
#   the highest of the tide (`scripts.cannot_anchor`'s rule, `SHORT_SCOPE_PER_DEPTH`); the search
#   passes over a place too deep for it (the lead's nudge 139, item 6).
# - The tide: the place's mean level less every constituent's amplitude for the lowest, and
#   plus them for the highest (`Tide.constants_at`; the nodal factors taken as one, a few
#   centimetres, which the fathom of the berth covers).

# The lead's ruling (nudge 128): the berth is looked for within a mile of the anchorage's mark
BERTH_SEARCH_M = units.NAUTICAL_MILE
# ...with a fathom under her keel over her whole circle at the lowest of the tide (the water a
# master wants under her keel where the anchor is let go: `scripts.UNDER_KEEL_AT_LOW_M`)
BERTH_UNDER_KEEL_M = units.FATHOM
# The places the search tries first, every so many metres east and north of the mark (JUDGEMENT:
# under the finest tile's cell, 15.4 m, and a fifth of the least circle of today's hulls), and
# then the places nearer than its berth every `BERTH_FINE_M`. Each is a berth only when her
# circle about it is read whole (`least_over_circle`)
BERTH_GRID_M = 15.0
# Her circle's rim read as chords no longer than this, each read whole by the chart's reader of
# a line (`Chart.least_depth_along`): the arc lies at most s * s / 8r off its chord, 2 cm on a
# circle of 50 m, where the chart's surface, bilinear across cells of 15.4 m at the finest,
# moves by no more than its slope across those 2 cm (the lead's nudge 139, item 1)
RIM_CHORD_M = 3.0


@dataclass(frozen=True)
class BerthFigures:
    """What her berth is chosen by, metres: her draught, her length and the cable of the
    anchor she rides by."""

    draught_m: float
    length_m: float
    cable_m: float


# what a hull whose figures cannot be read raises, from her file or from herself: the planner's
# two askers (`brains.berth_figures_of`, `Captain._berth_figures`) take it as her figures unknown
FIGURES_UNREAD = (OSError, AttributeError, TypeError, ValueError, KeyError)


def figures_of_ship(ship: Any, anchor: Any = None) -> BerthFigures:
    """A ship's figures for her berth, by the anchor named (the one the take-up lets go) or
    else the first she could let go."""
    from freesail.evolutions.scripts import can_let_go
    from freesail.ship.parts import AnchorState, ground_tackle

    if anchor is None:
        tackle = ground_tackle(ship)
        anchors = [a for a in (tackle.anchors if tackle is not None else ())]
        kept = [a for a in anchors if a.state is not AnchorState.LOST]
        anchor = next((a for a in kept if can_let_go(a)), kept[0] if kept else None)
    cable = units.fathoms_to_m(anchor.cable_fathoms) if anchor is not None else 0.0
    return BerthFigures(float(ship.hull.spec.draught_m), float(ship.hull.length), float(cable))


# the game's folder, whose `data/` the far descriptions' ship files are named from
GAME_ROOT = Path(__file__).resolve().parents[2]


@functools.lru_cache(maxsize=64)
def figures_of_file(ship_file: str) -> BerthFigures:
    """A far hull's figures for her berth, from her ship file as a ship of it lies fresh. A
    file named from the game's folder (`DESCRIPTIONS`' `data/ships/...`) is read from it,
    wherever the game was started (truth 7-611: the server started in a scratch folder read
    the business's frigate's file from there, and found none); else as it is named."""
    from freesail.ship.loader import load_ship

    path = Path(ship_file)
    if not path.is_absolute() and (GAME_ROOT / path).is_file():
        path = GAME_ROOT / path
    return figures_of_ship(load_ship(path))


def tide_span(tide: Any, pos: Any) -> tuple[float, float]:
    """(the lowest, the highest) of the tide above the chart's datum at a place; (0, 0)
    where the world keeps no tide."""
    if tide is None:
        return 0.0, 0.0
    level, consts = tide.constants_at(pos)
    swing = sum(float(amp) for amp, _ in consts.values())
    return float(level) - swing, float(level) + swing


def swinging_circle_m(depth_m: float, low_m: float, high_m: float, fig: BerthFigures) -> float:
    """Her swinging circle's radius about her anchor in water `depth_m` below the datum."""
    from freesail.physics.anchor import scope_wanted_m

    scope = scope_wanted_m(max(depth_m + high_m, 0.0))
    if fig.cable_m > 0.0:
        scope = min(scope, fig.cable_m)
    along = math.sqrt(max(scope * scope - (depth_m + low_m) ** 2, 0.0))
    return along + fig.length_m


def _dangers_for(chart: Any, centre: Any, reach_m: float, low_m: float, need_m: float) -> list:
    """The charted dangers about a centre whose head leaves under `need_m` over it at the
    lowest of the tide: each its offset from the centre and its reach."""
    found = []
    for f in chart.dangers_about(centre, reach_m):
        head = f.head_above_datum_m()
        if head is None or low_m - head >= need_m:
            continue
        found.append((centre.offset_to(f.position), max(float(f.extent_m), units.CABLE)))
    return found


def least_over_circle(chart: Any, centre: Any, radius_m: float) -> tuple[float, Any] | None:
    """The least depth at the datum of the chart's own surface over the whole disc of
    `radius_m` about `centre`, rim and all, and the place of it: None where the chart knows
    nothing there (the lead's nudge 139, item 1).

    The surface is bilinear between the centres of each level's cells (`Level.elevation_at`), so
    over any cell its least lies on the cell's edges, along the rows and columns of centres, and
    over the disc on those lines within it or on its rim. Every row and every column of centres
    of every level that crosses the disc is read whole, from rim to rim, and the rim as chords
    of `RIM_CHORD_M`, each by the chart's reader of a line, the true least along it with no step
    (`Chart.least_depth_along`, which cuts at every level's cells and tiles). No shoal of the
    chart's grain passes between two readings: there is none."""
    least: tuple[float, Any] | None = None

    def read(a: Any, b: Any) -> None:
        nonlocal least
        got = chart.least_depth_along(a, b)
        if got is not None and (least is None or got[0] < least[0]):
            least = (float(got[0]), got[1])

    r = float(radius_m)
    lat0, lon0 = centre.lat_deg, centre.lon_deg
    north_deg = r / units.NAUTICAL_MILE / 60.0
    east_deg = north_deg / max(math.cos(math.radians(lat0)), 1e-6)
    for lv in chart.levels:
        step = lv.cell_sec / 3600.0
        if not any(
            lv.has(lat0 + dn * north_deg, lon0 + de * east_deg)
            for dn in (-1, 0, 1)
            for de in (-1, 0, 1)
        ):
            continue
        # the rows of centres (latitudes at half a cell) crossing the disc, each read east to west
        k = math.ceil((lat0 - north_deg + 90.0) / step - 0.5)
        while (k + 0.5) * step - 90.0 <= lat0 + north_deg:
            north = ((k + 0.5) * step - 90.0 - lat0) * 60.0 * units.NAUTICAL_MILE
            half = math.sqrt(max(r * r - north * north, 0.0))
            read(centre.advanced(-half, north), centre.advanced(half, north))
            k += 1
        # and the columns of centres, each read south to north along its own meridian (a step
        # east by `Position.advanced` takes the longitude's scale at the step's mean latitude,
        # and would lie a centimetre or two off the column at the circle's rim)
        k = math.ceil((lon0 - east_deg + 180.0) / step - 0.5)
        while (k + 0.5) * step - 180.0 <= lon0 + east_deg:
            lon = (k + 0.5) * step - 180.0
            east = (lon - lon0) * 60.0 * units.NAUTICAL_MILE * math.cos(math.radians(lat0))
            half_deg = math.sqrt(max(r * r - east * east, 0.0)) / units.NAUTICAL_MILE / 60.0
            read(Position(lat0 - half_deg, lon), Position(lat0 + half_deg, lon))
            k += 1
    n = max(8, int(math.ceil(2.0 * math.pi * r / RIM_CHORD_M)))
    rim = [
        centre.advanced(r * math.sin(2.0 * math.pi * i / n), r * math.cos(2.0 * math.pi * i / n))
        for i in range(n)
    ]
    for i in range(n):
        read(rim[i], rim[(i + 1) % n])
    return least


def on_her_circle(chart: Any, tide: Any, centre: Any, fig: BerthFigures) -> tuple[float, Any]:
    """(the least water under her keel at the lowest of the tide anywhere on her swinging
    circle about `centre`, metres, negative where she touches; and the place of it): the reading
    both questions of the berth ask, whether she would take the ground (her draught, no margin)
    and whether a berth keeps the fathom (the lead's nudge 139, item 1). A charted danger within
    reach of the circle, whose head leaves her less, counts at its head."""
    low, high = tide_span(tide, centre)
    here = chart.depth_at(centre)
    if here is None:
        return -math.inf, centre
    r = swinging_circle_m(float(here), low, high, fig)
    got = least_over_circle(chart, centre, r)
    water, where = (math.inf, centre) if got is None else (got[0] + low - fig.draught_m, got[1])
    for f in chart.dangers_about(centre, r):
        head = f.head_above_datum_m()
        if head is None:
            continue
        reach = max(float(f.extent_m), units.CABLE)
        fx, fy = centre.offset_to(f.position)
        if math.hypot(fx, fy) <= r + reach and low - head - fig.draught_m < water:
            water, where = low - head - fig.draught_m, f.position
    return water, where


# the circles read, by the chart, the tide, the centre and her figures (each the same for the
# process: the chart and the tide are read only)
_CIRCLES: dict[tuple[Any, ...], tuple[Any, Any, tuple[float, Any]]] = {}


def floats_on_her_circle(
    chart: Any, tide: Any, centre: Any, fig: BerthFigures, margin_m: float = 0.0
) -> bool:
    """Whether she floats, `margin_m` under her keel, at the lowest of the tide over the
    whole of her swinging circle about `centre`, rim and all (`on_her_circle`)."""
    key = (id(chart), id(tide), round(centre.lat_deg, 7), round(centre.lon_deg, 7), fig)
    kept = _CIRCLES.get(key)
    if kept is None:
        kept = (chart, tide, on_her_circle(chart, tide, centre, fig))
        _CIRCLES[key] = kept
    return kept[2][0] >= margin_m


# the berths found, by the chart, the tide, the mark and her figures (each the same for the
# process: the chart and the tide are read only)
_BERTHS: dict[tuple[Any, ...], tuple[Any, Any, Any]] = {}


def berth_for(chart: Any, tide: Any, at: Any, fig: BerthFigures) -> Any:
    """Where she is laid for an anchorage whose mark is `at`: `at` itself where she floats on
    her circle there; else the nearest place within `BERTH_SEARCH_M` of it where she has a
    fathom under her keel over her whole circle; None where there is none."""
    if floats_on_her_circle(chart, tide, at, fig):
        return at
    key = (id(chart), id(tide), round(at.lat_deg, 7), round(at.lon_deg, 7), fig)
    kept = _BERTHS.get(key)
    if kept is None:
        kept = (chart, tide, _nearest_berth(chart, tide, at, fig))
        _BERTHS[key] = kept
    return kept[2]


def _too_deep_for_her_cable(fig: BerthFigures, depth_m: float) -> bool:
    """Whether water `depth_m` deep (at the highest of the tide) is too deep for her anchor's
    whole cable: under three times the depth (`scripts.cannot_anchor`'s rule,
    `SHORT_SCOPE_PER_DEPTH`; the lead's nudge 139, item 6)."""
    from freesail.physics.anchor import SHORT_SCOPE_PER_DEPTH

    return fig.cable_m > 0.0 and fig.cable_m < SHORT_SCOPE_PER_DEPTH * depth_m


# The second search's step (the lead's nudge 139, item 2): the places nearer than the first
# search's berth (a mile where it found none) tried again every 5 m, so that a patch of water
# narrower than the first grid's 15 m is not passed over (JUDGEMENT: a third of that grid; the
# tests' own search, every 7.5 m by bearing and distance, finds none nearer by more than a step)
BERTH_FINE_M = 5.0

# each mark's chart read on a grid, by the chart, the mark and the step: (its reach, the steps,
# the depths), kept for the process and read again wider when a hull wants more
_GRIDS: dict[tuple[Any, ...], tuple[float, Any, Any]] = {}


def _grid(chart: Any, at: Any, step: float, reach: float) -> tuple[Any, Any]:
    """The chart's depth at the datum every `step` east and north of `at` out to `reach` (NaN
    where it has none): (the steps, the depths by row north and column east)."""
    import numpy as np

    key = (id(chart), round(at.lat_deg, 7), round(at.lon_deg, 7), step)
    kept = _GRIDS.get(key)
    if kept is not None and kept[0] >= reach:
        n = int(math.ceil(reach / step))
        m = (kept[1].size - 1) // 2
        cut = slice(m - n, m + n + 1)
        return kept[1][cut], kept[2][cut, cut]
    n = int(math.ceil(reach / step))
    steps = np.arange(-n, n + 1) * step
    depth = np.full((steps.size, steps.size), np.nan)
    for col, east in enumerate(steps):
        for row, north in enumerate(steps):
            d = chart.depth_at(at.advanced(float(east), float(north)))
            if d is not None:
                depth[row, col] = d
    _GRIDS[key] = (reach, steps, depth)
    return steps, depth


def _first_berth(
    chart: Any,
    tide: Any,
    at: Any,
    fig: BerthFigures,
    step: float,
    within_m: float,
    reach: float,
    dangers: list,
) -> Any:
    """The nearest place of a grid every `step` from `at`, within `within_m`, that is her
    berth: her circle about it, read on the grid, dry of shoal and danger (a sieve), her cable
    reaching its depth, and her circle read whole keeping the fathom; None where none is. The
    grid is read wider wherever a place's circle reaches past it, so no place is passed over."""
    import numpy as np

    low, high = tide_span(tide, at)
    need = fig.draught_m + BERTH_UNDER_KEEL_M
    while True:
        steps, depth = _grid(chart, at, step, reach)
        # a place with no depth on the chart cannot touch (`Chart.aground`); land and shoal fail
        ok = np.isnan(depth) | (depth + low >= need)
        east_m, north_m = np.meshgrid(steps, steps)
        off = np.hypot(east_m, north_m)
        wider = None
        for k in np.argsort(off.ravel(), kind="stable"):
            row, col = divmod(int(k), steps.size)
            if off[row, col] > within_m:
                break
            here = depth[row, col]
            if math.isnan(here) or here + low < need:
                continue
            if _too_deep_for_her_cable(fig, here + high):
                continue  # no berth: she cannot anchor there
            r = swinging_circle_m(float(here), low, high, fig)
            m = int(math.ceil(r / step))
            if row - m < 0 or col - m < 0 or row + m >= steps.size or col + m >= steps.size:
                wider = float(off[row, col]) + r + 2.0 * step
                break
            yy, xx = np.mgrid[-m : m + 1, -m : m + 1]
            disk = (xx * xx + yy * yy) * step * step <= r * r
            if not ok[row - m : row + m + 1, col - m : col + m + 1][disk].all():
                continue
            ce, cn = float(steps[col]), float(steps[row])
            if any(math.hypot(fx - ce, fy - cn) <= r + rd for (fx, fy), rd in dangers):
                continue
            place = at.advanced(ce, cn)
            # the grid is a sieve: a place it passes is a berth only when her circle about it
            # is read whole, rim and all (`least_over_circle`; the lead's nudge 139, item 1),
            # about the place itself (the grid is read from the mark, and the sphere's steps
            # from two places differ by centimetres, enough at a bank's edge)
            if floats_on_her_circle(chart, tide, place, fig, BERTH_UNDER_KEEL_M):
                return place
        if wider is None:
            return None
        reach = max(wider, reach + step)


def _nearest_berth(chart: Any, tide: Any, at: Any, fig: BerthFigures) -> Any:
    """The first search every `BERTH_GRID_M` within a mile; then the places nearer than its berth
    (a mile where it found none) every `BERTH_FINE_M`, the nearer berth found there taken."""
    import numpy as np

    from freesail.physics.anchor import scope_wanted_m

    low, high = tide_span(tide, at)
    need = fig.draught_m + BERTH_UNDER_KEEL_M
    # the widest circle any place of the search could give her: her whole cable and her length
    reach = BERTH_SEARCH_M + max(fig.cable_m, 0.0) + fig.length_m
    dangers = _dangers_for(chart, at, reach, low, need)
    first = _first_berth(chart, tide, at, fig, BERTH_GRID_M, BERTH_SEARCH_M, reach, dangers)
    # nearer than the first berth by a millimetre (its own place is on both grids)
    limit = BERTH_SEARCH_M if first is None else math.hypot(*at.offset_to(first)) - 1e-3
    # the second grid is read first as far as the circles of the places nearer than that reach
    # by the first grid's depths, and wider where one reaches further (`_first_berth`)
    steps, depth = _grid(chart, at, BERTH_GRID_M, reach)
    east_m, north_m = np.meshgrid(steps, steps)
    near = (np.hypot(east_m, north_m) <= limit + BERTH_GRID_M) & ~np.isnan(depth)
    deepest = float(depth[near].max()) if near.any() else 0.0
    widest = scope_wanted_m(max(deepest + high, 0.0))
    if fig.cable_m > 0.0:
        widest = min(widest, fig.cable_m)
    nearer = _first_berth(
        chart, tide, at, fig, BERTH_FINE_M, limit, limit + widest + fig.length_m, dangers
    )
    return nearer if nearer is not None else first


def laid_up_berth(world: Any, vessel_or_file: Any, port: Any) -> tuple[Any, str]:
    """Where a hull is laid up at a port's anchorage (fault 38): (the place, "") — the
    anchorage's mark where she floats on her circle there, else her berth — or (None, why)
    in words true of the place where no berth within a mile floats her."""
    mark = port.anchorage.position
    chart = getattr(world, "chart", None)
    ship_file = (
        vessel_or_file
        if isinstance(vessel_or_file, str)
        else str(getattr(vessel_or_file, "ship_file", "") or "")
    )
    if chart is None or not ship_file or not chart.contains(mark):
        return mark, ""
    fig = figures_of_file(ship_file)
    place = berth_for(chart, getattr(world, "tide", None), mark, fig)
    if place is not None:
        return place, ""
    feet = int(round(units.m_to_feet(fig.draught_m)))
    return None, (
        f"no water floats a ship of her draught, {feet} feet, at low water with a fathom under "
        f"her keel over her swing within a mile of the mark of {port.anchorage.name}"
    )


def berth_words(mark: Any, place: Any, of: str = "its mark") -> str:
    """'two cables and a half ENE of its mark': where a berth lies from the anchorage's mark,
    to the half cable and the point."""
    from freesail.world.reckoning import number_words

    bearing, metres = bearing_and_distance(mark, place)
    halves = max(int(round(2.0 * metres / units.CABLE)), 1)
    whole, half = divmod(halves, 2)
    if whole == 0:
        amount = "half a cable"
    elif whole == 1:
        amount = "a cable and a half" if half else "a cable"
    else:
        amount = f"{number_words(whole)} cables" + (" and a half" if half else "")
    return f"{amount} {units.point_name(units.deg_to_rad(bearing))} of {of}"


def commission(world: Any, vessel: Any, intent: str, port: Any = None, delay_s: int = 0) -> str:
    """A ship in ordinary commissioned for an intent: at once, or after the delay (then
    her captain takes her out when it is up). Returns the words for the record; raises
    ValueError in words when the intent is none a captain knows."""
    from freesail.world.captains import read_intent

    words = " ".join(str(intent).split())
    read_intent(world, words)  # refused in words now, not at the tick
    tick = int(world.clock.tick)
    if delay_s > 0:
        vessel.regime = "in ordinary"
        vessel.sortie = words
        vessel.commission_tick = tick + int(delay_s)
        _story(
            vessel,
            tick,
            f"commissioned for {words}: her company raising, to sail in {_hours(delay_s)}",
        )
        # package 79a (spec M7 §22): the commission is the port's news while her company is
        # raised, the director's and the business's alike; gone from it when she sails
        if port is None:
            port = _port_of(world, vessel)
        if port is not None:
            line = _news_line(vessel, port, delay_s)
            news = getattr(port, "news", None)
            if news is not None and line not in news:
                news.append(line)
        return f"commissioned for {words}; she sails in {_hours(delay_s)}"
    _sail(world, vessel, words, port)
    return f"commissioned for {words}; under way"


def _news_prefix(vessel: Any) -> str:
    return f"{vessel.name}, {_article(str(vessel.description))}, is commissioning"


def _news_line(vessel: Any, port: Any, delay_s: int) -> str:
    days = max(1, int(round(delay_s / 86400.0)))
    when = "a day" if days == 1 else f"{days} days"
    return (
        f"{_news_prefix(vessel)} in {port.name}, her company raising: she is to sail in "
        f"about {when}."
    )


def _article(description: str) -> str:
    words = description.replace("-", " ")
    return ("an " if words[:1].lower() in "aeiou" else "a ") + words


def _sail(world: Any, vessel: Any, words: str, port: Any) -> None:
    from freesail.world.brains import FarCaptain

    tick = int(world.clock.tick)
    if port is None:
        port = _port_of(world, vessel)
    vessel.regime = ""
    vessel.sortie = ""
    vessel.commission_tick = -1
    if port is not None:
        # the commission's line gone from the port's news when she sails (package 79a)
        news = getattr(port, "news", None)
        if news:
            prefix = _news_prefix(vessel)
            news[:] = [n for n in news if not str(n).startswith(prefix)]
    vessel.intent_words = words
    vessel.brain = FarCaptain(world, vessel, words)
    if port is not None:
        vessel.brain._departing = port.id
    vessel.brain._plan()
    vessel.saved_plan = None
    vessel.cycle = False
    vessel.state = "on passage"
    vessel.done = False
    _story(vessel, tick, f"commissioned and under way: {words}")


def _port_of(world: Any, vessel: Any) -> Any:
    ports = getattr(world, "dealings", None)
    best = None
    for port in (getattr(ports, "ports", None) or {}).values():
        _, d = bearing_and_distance(vessel.position, port.anchorage.position)
        if best is None or d < best[1]:
            best = (port, d)
    return best[0] if best is not None and best[1] <= 3.0 * units.NAUTICAL_MILE else None


def _hours(seconds: int) -> str:
    h = int(round(seconds / 3600.0))
    return f"{h} hours" if h != 1 else "an hour"


def _story(vessel: Any, tick: int, words: str) -> None:
    story = list(getattr(vessel, "story", ()) or ())
    story.append((tick, words))
    vessel.story = tuple(story[-30:])


# ---------------------------------------------------------------------------
# The minute: the commissions due and the sorties
# ---------------------------------------------------------------------------

# the revenue cutter's among them (package 75, SW-4's words step, the lead's ruling at SW-4's
# merge: an armed vessel of the Crown, so a squadron in ordinary waits for her to leave the
# offing as for a cruiser)
_MAN_OF_WAR_ROLES = frozenset({"kings-ship", "cruiser", "commodore", "revenue"})
# the descriptions of the men of war (package 75 adds the new ships' rows, keyed before
# their files come: docs/design/Build-Ships.md §3.1 item 25; package 90 its three, the same
# way: docs/design/Plan-Package90.md §5.1 item 7)
_MAN_OF_WAR_DESCRIPTIONS = frozenset(
    {
        "frigate",
        "brig-sloop",
        "sixty-four",
        "razee",
        "seventy-four",
        "corvette",
        "three-decker",
        "xebec",
    }
)


def _blockade_station_of(world: Any, port: Any) -> tuple[Any, float] | None:
    """The port's blockade station as (position, radius m), from its file's
    `blockade_station` (the feature and its miles), None for a port with none."""
    station = dict(getattr(port, "blockade_station", None) or {})
    chart = getattr(world, "chart", None)
    feature = chart.feature(str(station.get("feature") or "")) if chart is not None else None
    if feature is None:
        return None
    from freesail.world.geo import Position

    pos = Position(float(feature.lat_deg), float(feature.lon_deg))
    return pos, float(station.get("within_nm") or 6.0) * units.NAUTICAL_MILE


def _in_the_offing(world: Any, port: Any, pos: Any, within_nm: float) -> bool:
    """Within the regime's miles of the port's outer road, or on the port's blockade
    station (within its miles of its feature): either is the offing the port's look-outs
    see a blockader in."""
    if bearing_and_distance(port.outer_road.position, pos)[1] <= within_nm * units.NAUTICAL_MILE:
        return True
    station = _blockade_station_of(world, port)
    return station is not None and bearing_and_distance(station[0], pos)[1] <= station[1]


def _enemy_men_of_war_near(world: Any, port: Any, nation: str, within_nm: float) -> bool:
    nations = getattr(world, "nations", None)
    if nations is None:
        return False
    from freesail.world.ships import PLAYER_ID

    for o in world.vessels.vessels:
        if getattr(o, "done", False) or not nations.at_war(str(o.nation), nation):
            continue
        if o.id == PLAYER_ID:
            continue  # her own shadow: by her service below, not by her hull's word (pkg 121)
        brain = getattr(o, "brain", None)
        role = getattr(brain, "role", "") if brain is not None else ""
        if (
            role not in _MAN_OF_WAR_ROLES
            and str(getattr(o, "description", "")) not in _MAN_OF_WAR_DESCRIPTIONS
        ):
            continue
        if _in_the_offing(world, port, o.position, within_nm):
            return True
    # the player's own ship, a King's ship of a nation at war with hers
    pos = getattr(world, "position", None)
    ports = getattr(world, "dealings", None)
    own = str(getattr(ports, "ship_nation", "") or "") if ports is not None else ""
    if pos is not None and own and nations.at_war(own, nation):
        from freesail.world.service import kings_force

        # a blockade is a public force's: a King's ship by her papers, her role or her
        # wardroom (`service_of`; package 121), never a privateer or a merchantman by papers,
        # nor a prize under her prize-master
        if kings_force(world) and _in_the_offing(world, port, pos, within_nm):
            return True
    return False


def _wind_kn_at(world: Any, pos: Any) -> float:
    """The wind's speed in knots at a place: the systems' surface wind where the world has
    the field, else the one wind of the pinned scenario."""
    systems = getattr(world, "systems", None)
    if systems is not None and getattr(world, "weather", None) is None:
        plane = world.weather_plane(pos) if hasattr(world, "weather_plane") else None
        if plane is not None:
            try:
                _, ms = systems.surface_wind_at(plane[0] / 1000.0, plane[1] / 1000.0)
                return float(ms) / units.KNOT
            except Exception:  # noqa: BLE001
                pass
    wind = getattr(world, "wind", None)
    return float(getattr(wind, "speed", 0.0) or 0.0) / units.KNOT if wind is not None else 0.0


def minute(world: Any) -> list[tuple[Any, ...]]:
    """Once a minute: a commission whose delay is up sails her; a ship in ordinary with a
    sortie, of a nation that slips out when the blockade is blown off, sails when the
    offing has been clear of the enemy's men of war for the regime's minutes."""
    sea = getattr(world, "vessels", None)
    if sea is None:
        return []
    tick = int(world.clock.tick)
    lines: list[tuple[Any, ...]] = []
    for v in list(sea.vessels):
        if getattr(v, "done", False) or getattr(v, "regime", "") != "in ordinary":
            continue
        due = int(getattr(v, "commission_tick", -1) or -1)
        if due >= 0:
            if tick >= due and v.sortie:
                try:
                    _sail(world, v, v.sortie, None)
                except ValueError as e:
                    _story(v, tick, f"cannot sail for '{v.sortie}': {e}")
                    v.sortie, v.commission_tick = "", -1
            continue
        sortie = str(getattr(v, "sortie", "") or "")
        if not sortie:
            continue
        knobs = naval_of(world, str(v.nation))
        if not knobs.get("slips_out_when_blown_off"):
            continue
        port = _port_of(world, v)
        if port is None:
            continue
        within = float(regime_knob("in ordinary", "slip_out_clear_nm", 10.0))
        clear_s = float(regime_knob("in ordinary", "slip_out_clear_minutes", 60)) * 60.0
        wind_max = float(regime_knob("in ordinary", "slip_out_wind_max_kn", 27.0))
        memo = v.__dict__.setdefault("_sortie_memo", {})
        if _enemy_men_of_war_near(world, port, str(v.nation), within):
            memo["clear_since"] = None
            continue
        if _wind_kn_at(world, port.outer_road.position) > wind_max:
            # the gale that blew the blockade off keeps her in too: she waits for it to
            # moderate, and the hour of the offing clear is counted from then
            memo["clear_since"] = None
            continue
        since = memo.get("clear_since")
        if since is None:
            memo["clear_since"] = tick
            continue
        if tick - int(since) >= clear_s:
            try:
                _sail(world, v, sortie, port)
            except ValueError as e:
                # a sortie no captain can read (the knobs' words against this chart): said
                # in her story once, and she stays in ordinary
                _story(v, tick, f"cannot sail for '{sortie}': {e}")
                v.sortie = ""
                continue
            _story(
                v,
                tick,
                f"the offing clear of the enemy for {_hours(int(clear_s))}: slipped out of "
                f"{port.name}",
            )
            lines.append(
                (
                    _severity(),
                    "regime.sortie",
                    f"{v.name} slips out of {port.name}, the blockade off its station: {sortie}.",
                    {"id": v.id, "port": port.id, "intent": sortie},
                )
            )
    return lines


def _severity() -> Any:
    from freesail.core.events import Severity

    return Severity.ROUTINE
