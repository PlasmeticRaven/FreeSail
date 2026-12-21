"""The coast in sight, served for the WebGL view to draw (package 135, step 7).

The WebGL pilot drew a piece of coast off Cartagena from a file of its own, held in latitude
and longitude, and placed it by the served offset from her true place to the piece's middle
(`coast_place` at 409042f). That box and that offset give her place by a sum, and the piece's
grid in degrees gives her latitude (the plan's section 2, "The coast"). So the heights are
served here as what seeing land is: an unnamed surface in metres north and east of her, as far
as it is in sight, with no box, no degree and no named point of the land.

What is served (`coast_view`), each ring a square grid about her, finer near and coarser far:
- `rings`: for each, `half_m` (the square's half side), `cell_m`, `n` (cells a side, the south
  row first and the west column first), and two arrays as base64 of little-endian bytes: `kinds`
  (one byte a cell) and `heights_dm` (two a cell, decimetres above the chart's datum). A cell
  within the finer ring's square keeps its kind and height, marked `INSIDE`, so that the page
  draws the coarse ring to the finer's edge and no further.
- the kinds: 0 nothing drawn (the sea, or the cell the finer ring has); 1 land with its height
  built (package 147's layers); 2 ground between the tides, read from the depth tiles where it
  stands above the tide now; 3 a stand-in, where the chart has land and no layer is built.
- `tick`: the tick it was read at, so that the page can carry it by her own way until it asks
  again.

Read from the chart's heights (`Chart.land_heights_window`, package 147; nudge 212):
- **near:** the 1" layer where a harbour's piece is built about her, else the 3" one;
- **middle and far:** the 3" layer, each far cell the highest of the samples in it, so that a
  coarse cell keeps the skyline's height (the plan's section 2);
- **the 3" layer read whole by its own arrays** (its window, and level 2's land beside it),
  which agree with the reader's window on land at 99.9 per cent of cells off Cartagena and cost a
  twentieth; the 1" layer through the reader. Both kept in blocks once read: the chart's data
  stand still.

Only what is in sight: within the served visibility, and above the horizon from a lookout's
eye (`EYE_M`). The stand-in (the plan's section 2, "Where no layer is built"; the lead rules
it): the chart's land raised `STAND_IN_M` above the tide as a low, even shore, and each sighted
feature's height (a cape, a hill, an island) raised as a plain rounded rise at its place, no
name served with it; marked as a stand-in so that the page shades it apart. Nothing of the
world is changed.
"""

from __future__ import annotations

import base64
import math
import threading
import weakref
from collections import OrderedDict
from typing import Any

import numpy as np

# (the square's half side, the cell, the layer, samples a side within a cell): judgement, as
# the pilot's 3" piece at 5 miles and the plan's "about a degree a cell"
RINGS = ((2_000.0, 25.0, "1s", 1), (6_000.0, 100.0, "2", 2), (24_000.0, 400.0, "2", 4))
COAST_REACH_M = 24_000.0  # no land served beyond this (the pilot served its piece within 60 km)
EYE_M = 25.0  # a lookout's eye above the water, for the horizon (judgement: a frigate's top)
EARTH_R_M = 6_371_000.0
REFRACTION = 0.13  # the navigator's, as the page's curve (`EARTH_R_M`, `REFRACTION`)
M_PER_DEG = 60.0 * 1852.0
STAND_IN_M = 3.0  # the stand-in's shore above the tide now (judgement)
# the features a lookout sights land by, raised in the stand-in; each a rounded rise of its
# height, its foot at `RISE_SLOPE` times its height from its place, or its extent if wider
STAND_IN_KINDS = frozenset({"headland", "hill", "island", "mountain", "peak", "cape", "cliff"})
RISE_SLOPE = 4.0
BLEND_M = 300.0  # the stand-in met at a built piece's edge over this band (judgement)
BLOCK = 128  # a kept block of a layer, cells a side
BLOCKS_KEPT = 256

NONE, BUILT, BETWEEN_TIDES, STAND_IN = 0, 1, 2, 3
INSIDE = 0x80  # a cell within the finer ring's square

_BLOCKS: weakref.WeakKeyDictionary[Any, OrderedDict[tuple[str, int, int], tuple]] = (
    weakref.WeakKeyDictionary()
)
_BLOCKS_LOCK = threading.Lock()


def _layer(chart: Any, key: str) -> Any:
    return next((x for x in getattr(chart, "heights", []) if x.key == key), None)


def _level_of(chart: Any, step_sec: float) -> Any:
    return next((lv for lv in chart.levels if abs(lv.cell_sec - step_sec) < 1e-9), None)


def _read_block(chart: Any, key: str, br: int, bc: int) -> tuple[np.ndarray, ...]:
    """One block of a layer: (heights in metres, NaN where none; the chart's land; built)."""
    r0, c0 = br * BLOCK, bc * BLOCK
    r1, c1 = r0 + BLOCK, c0 + BLOCK
    layer = _layer(chart, key)
    level = _level_of(chart, layer.step_sec) if layer is not None else None
    if layer is None or level is None:
        w = chart.land_heights_window(key, r0, r1, c0, c1)
        return w.heights, w.land, w.built
    heights = np.asarray(layer.window(r0, r1, c0, c1), dtype=np.float32)
    land, _whole = level.land_window(r0, r1, c0, c1)
    rows = (np.arange(r0, r1) + layer.offset) * layer.step_sec / 3600.0 - 90.0
    cols = (np.arange(c0, c1) + layer.offset) * layer.step_sec / 3600.0 - 180.0
    built = np.zeros((BLOCK, BLOCK), dtype=bool)
    for b in layer.boxes:
        inr = (rows >= b["south"]) & (rows <= b["north"])
        inc = (cols >= b["west"]) & (cols <= b["east"])
        built |= inr[:, None] & inc[None, :]
    heights = heights.copy()
    heights[~(land & built)] = np.nan
    return heights, land, built


def _block(chart: Any, key: str, br: int, bc: int) -> tuple[np.ndarray, ...]:
    k = (key, br, bc)
    with _BLOCKS_LOCK:
        kept = _BLOCKS.setdefault(chart, OrderedDict())
        got = kept.get(k)
        if got is not None:
            kept.move_to_end(k)
            return got
    # Build without holding the block lock or nesting it with a chart cache lock.
    got = _read_block(chart, key, br, bc) if key == "2" else _reader_block(chart, key, br, bc)
    with _BLOCKS_LOCK:
        got = kept.setdefault(k, got)
        kept.move_to_end(k)
        while len(kept) > BLOCKS_KEPT:
            kept.popitem(last=False)
        return got


def _reader_block(chart: Any, key: str, br: int, bc: int) -> tuple[np.ndarray, ...]:
    r0, c0 = br * BLOCK, bc * BLOCK
    w = chart.land_heights_window(key, r0, r0 + BLOCK, c0, c0 + BLOCK)
    return w.heights, w.land, w.built


def _sample(chart: Any, key: str, lat: np.ndarray, lon: np.ndarray) -> tuple[np.ndarray, ...]:
    """The layer `key` at each point, by the nearest of its samples: (heights, land, built)."""
    layer = _layer(chart, key)
    step, offset = (layer.step_sec, layer.offset) if layer is not None else (3.0, 0.5)
    r = np.rint((lat + 90.0) * 3600.0 / step - offset).astype(np.int64)
    c = np.rint((lon + 180.0) * 3600.0 / step - offset).astype(np.int64)
    heights = np.full(lat.shape, np.nan, dtype=np.float32)
    land = np.zeros(lat.shape, dtype=bool)
    built = np.zeros(lat.shape, dtype=bool)
    br, bc = r // BLOCK, c // BLOCK
    for b_r, b_c in {(int(x), int(y)) for x, y in zip(br.ravel(), bc.ravel(), strict=True)}:
        h, la, bu = _block(chart, key, b_r, b_c)
        at = (br == b_r) & (bc == b_c)
        i, j = r[at] - b_r * BLOCK, c[at] - b_c * BLOCK
        heights[at], land[at], built[at] = h[i, j], la[i, j], bu[i, j]
    return heights, land, built


def _visibility_m(world: Any) -> float:
    from freesail.api import readings

    try:
        c = readings._conditions_of(world)
    except Exception:  # noqa: BLE001  (no weather kept: the reach alone)
        c = None
    miles = getattr(c, "visibility_nm", None)
    return float(miles) * 1852.0 if miles else COAST_REACH_M


def _hidden_m(dist: np.ndarray) -> np.ndarray:
    """How much of a height at `dist` lies below the horizon from the lookout's eye."""
    k = (1.0 - REFRACTION) / (2.0 * EARTH_R_M)
    horizon = math.sqrt(EYE_M / k)
    beyond = np.maximum(dist - horizon, 0.0)
    return beyond * beyond * k


def _rises(
    chart: Any, lat0: float, lon0: float, reach: float, kx: float
) -> list[tuple[float, ...]]:
    """The sighted features within reach, as (metres north, metres east, height, foot)."""
    out = []
    for f in chart.features.values():
        h = getattr(f, "height_m", None)
        if not h or f.kind not in STAND_IN_KINDS:
            continue
        n, e = (f.lat_deg - lat0) * M_PER_DEG, (f.lon_deg - lon0) * kx
        foot = max(RISE_SLOPE * float(h), float(f.extent_m or 0.0))
        if math.hypot(n, e) <= reach + foot:
            out.append((n, e, float(h), foot))
    return out


def coast_view(world: Any) -> dict[str, Any] | None:
    """The coast in sight from her now (above), or None where the World has no chart or no
    place on it (the endless plane)."""
    asked = what_is_asked(world)
    return None if asked is None else coast_from(*asked)


def what_is_asked(world: Any) -> tuple[Any, ...] | None:
    """What the coast is read from, taken from the World under its lock: the chart, her true
    place, the tide at her, the served visibility and the tick. The reading itself
    (`coast_from`) touches nothing of the World, and the game runs on while it is made."""
    pos, chart = getattr(world, "position", None), getattr(world, "chart", None)
    if pos is None or chart is None:
        return None
    tide = float(getattr(world, "tide_height_m", 0.0) or 0.0)
    return (
        chart,
        float(pos.lat_deg),
        float(pos.lon_deg),
        tide,
        _visibility_m(world),
        world.clock.tick,
    )


def grid_anchor(
    previous: tuple[float, float] | None, lat: float, lon: float
) -> tuple[float, float]:
    """Keep a local tangent plane until its east scale is out by two parts in a thousand.

    The origin is private to the view, never a chart corner. A new world or a large
    relocation starts a new plane. Neither the chart nor the voyage stores this state.
    """
    if previous is not None:
        a, b = previous
        scale = math.cos(math.radians(a))
        if abs(lon - b) < 2 and abs(math.cos(math.radians(lat)) - scale) <= 0.002 * scale:
            return previous
    return lat, lon


class CoastGrid:
    """One view's static chart samples. Never cache the tide or the visible surface.

    Only the latest rectangle for each pitch is retained. Concurrent readers can
    finish out of order: each uses its own snapshot, and overlap is by grid index.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._windows: dict[float, tuple] = {}

    def read(self, chart, key, cell, sub, base, snap, lat, lon):
        from freesail.world.geo import Position

        identity = (chart, key, sub, base)
        n = lat.shape[0]
        row, col = (round(s / cell) * sub - n // 2 for s in snap)
        with self._lock:
            old = self._windows.get(cell)
        heights = np.empty((n, n), np.float32)
        kinds = np.empty((n, n), np.uint8)
        depths = np.full((n, n), np.nan)
        arrays = heights, kinds, depths
        pieces = [(0, n, 0, n)]
        if old and old[0] == identity:
            _, r, c, previous = old
            size = previous[0].shape[0]
            i, j = max(0, r - row), max(0, c - col)
            u, v = min(n, r + size - row), min(n, c + size - col)
            if i < u and j < v:
                for dst, src in zip(arrays, previous, strict=True):
                    dst[i:u, j:v] = src[i + row - r : u + row - r, j + col - c : v + col - c]
                pieces = [(0, i, 0, n), (u, n, 0, n), (i, u, 0, j), (i, u, v, n)]
        for i, u, j, v in pieces:
            if u <= i or v <= j:
                continue
            a = np.s_[i:u, j:v]
            h, land, built = _sample(chart, key, lat[a], lon[a])
            heights[a] = h
            kinds[a] = np.where(land, np.where(built, BUILT, STAND_IN), NONE)
            for y, x in zip(*np.nonzero(land & built & np.isnan(h)), strict=True):
                pos = Position(float(lat[i + y, j + x]), float(lon[i + y, j + x]))
                e = chart.elevation_at(pos)
                if e is not None:
                    depths[i + y, j + x] = e
        with self._lock:
            self._windows[cell] = (identity, row, col, arrays)
        return heights.copy(), kinds.copy(), depths


def coast_from(
    chart: Any,
    lat0: float,
    lon0: float,
    tide: float,
    visibility_m: float,
    tick: int,
    *,
    anchor: tuple[float, float] | None = None,
    grid: CoastGrid | None = None,
) -> dict[str, Any]:
    """The coast in sight from a place on the chart (`coast_view`)."""
    base_lat, base_lon = anchor if anchor is not None else (lat0, lon0)
    kx = M_PER_DEG * math.cos(math.radians(base_lat))
    eye_n, eye_e = (lat0 - base_lat) * M_PER_DEG, (lon0 - base_lon) * kx
    reach = min(COAST_REACH_M, visibility_m)
    rises = _rises(chart, lat0, lon0, reach, kx)
    one_s = _layer(chart, "1s")
    rings: list[dict[str, Any]] = []
    inner = 0.0
    prev_n = prev_e = prev_cell = 0.0
    for half, cell, key, sub in RINGS:
        half = min(half, math.ceil(reach / cell) * cell)
        if half <= inner:
            break
        if key == "1s" and not (one_s and _near_box(one_s.boxes, lat0, lon0, half)):
            key, sub = "2", 1
        n = int(round(2 * half / cell))
        centres = (np.arange(n) + 0.5) * cell - half
        offs = (np.arange(sub) + 0.5) * cell / sub - cell / 2
        north = (centres[:, None] + offs[None, :]).ravel()
        north = np.repeat(north[:, None], n * sub, axis=1)
        east = np.repeat(((centres[:, None] + offs[None, :]).ravel())[None, :], n * sub, axis=0)
        # Scroll by whole cells in each ring. Recompute chart points from integer
        # multiples of the pitch, so the same rock always has the same neighbours.
        snap_n = round(eye_n / cell) * cell
        snap_e = round(eye_e / cell) * cell
        lat = base_lat + (north + snap_n) / M_PER_DEG
        lon = base_lon + (east + snap_e) / kx
        dn, de = snap_n - eye_n, snap_e - eye_e
        north += dn
        east += de
        if grid is not None and anchor is not None:
            heights, kind, depths = grid.read(
                chart, key, cell, sub, anchor, (snap_n, snap_e), lat, lon
            )
            between = (kind == BUILT) & np.isnan(heights)
            dry = between & (depths > tide)
            kind[between] = NONE
            kind[dry] = BETWEEN_TIDES
            heights[dry] = depths[dry]
        else:
            heights, land, built = _sample(chart, key, lat, lon)
            kind = np.where(land, np.where(built, BUILT, STAND_IN), NONE).astype(np.uint8)
            # built and no height: ground between the tides, the depth tiles' own height there
            between = (kind == BUILT) & np.isnan(heights)
            for i, j in zip(*np.nonzero(between), strict=True):
                from freesail.world.geo import Position

                e = chart.elevation_at(Position(float(lat[i, j]), float(lon[i, j])))
                if e is not None and e > tide:
                    kind[i, j], heights[i, j] = BETWEEN_TIDES, e
                else:
                    kind[i, j] = NONE
        stand = kind == STAND_IN
        if stand.any():
            h = np.full(kind.shape, tide + STAND_IN_M, dtype=np.float32)
            for fn, fe, fh, foot in rises:
                d = np.hypot(north - fn, east - fe)
                bump = fh * 0.5 * (1.0 + np.cos(np.pi * np.minimum(d / foot, 1.0)))
                h = np.maximum(h, bump.astype(np.float32))
            h = _met_at_the_edge(h, heights, kind, cell / sub)
            heights[stand] = h[stand]
        dist = np.hypot(north, east)
        seen = (dist <= reach) & (heights > _hidden_m(dist))
        kind[~seen] = NONE
        # each cell the highest of its samples, of the finest kind among them
        kind = kind.reshape(n, sub, n, sub)
        hh = np.where(kind > 0, np.nan_to_num(heights, nan=0.0).reshape(n, sub, n, sub), -1.0)
        top = hh.max(axis=(1, 3))
        k = kind.max(axis=(1, 3))
        k = np.where((kind == BUILT).any(axis=(1, 3)), BUILT, k).astype(np.uint8)
        dm = np.clip(np.rint(np.maximum(top, 0.0) * 10.0), 0, 65535).astype("<u2")
        dm[k == NONE] = 0
        if inner > 0:
            # Leave a coarse quad out only if its four corners fit on the finer mesh.
            # The fine and coarse grids can roll over at different times.
            limit = inner - prev_cell / 2 if anchor is not None else inner
            inside = (np.abs(centres + (snap_n - prev_n))[:, None] < limit) & (
                np.abs(centres + (snap_e - prev_e))[None, :] < limit
            )
            k[inside] |= INSIDE
        prev_n, prev_e, prev_cell = snap_n, snap_e, cell
        if not (k & ~np.uint8(INSIDE)).any():
            inner = half
            continue
        rings.append(
            {
                "half_m": half,
                "cell_m": cell,
                "n": n,
                "kinds": base64.b64encode(k.astype(np.uint8).tobytes()).decode("ascii"),
                "heights_dm": base64.b64encode(dm.tobytes()).decode("ascii"),
                **({"offset_m": [dn, de]} if anchor is not None else {}),
            }
        )
        inner = half
    return {"tick": int(tick), "rings": rings}


def _met_at_the_edge(
    stand: np.ndarray, heights: np.ndarray, kind: np.ndarray, spacing: float
) -> np.ndarray:
    """The stand-in's heights met at a built piece's edge (the plan's section 2): within
    `BLEND_M` of built land it rises to the highest built height beside it and falls back to its
    own over the band, so that no wall stands at the edge. The built heights are never changed."""
    steps = int(math.ceil(BLEND_M / spacing))
    near = np.where(kind == BUILT, np.nan_to_num(heights, nan=0.0), -np.inf).astype(np.float32)
    away = np.where(kind == BUILT, 0.0, np.inf).astype(np.float32)
    for k in range(1, steps + 1):
        padded = np.pad(near, 1, constant_values=-np.inf)
        grown = np.maximum.reduce(
            [near, padded[:-2, 1:-1], padded[2:, 1:-1], padded[1:-1, :-2], padded[1:-1, 2:]]
        )
        reached = np.isinf(away) & np.isfinite(grown)
        away[reached] = k * spacing
        near = grown
    w = np.clip(1.0 - away / BLEND_M, 0.0, 1.0)
    met = stand + (np.where(np.isfinite(near), near, 0.0) - stand) * w
    return np.where(np.isfinite(away) & (kind == STAND_IN), np.maximum(stand, met), stand).astype(
        np.float32
    )


def _near_box(boxes: list[dict[str, float]], lat: float, lon: float, half: float) -> bool:
    dlat = half / M_PER_DEG
    dlon = half / (M_PER_DEG * math.cos(math.radians(lat)))
    return any(
        b["south"] - dlat <= lat <= b["north"] + dlat
        and b["west"] - dlon <= lon <= b["east"] + dlon
        for b in boxes
    )
