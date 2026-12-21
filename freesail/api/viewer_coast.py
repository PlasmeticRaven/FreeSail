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

Only what is in sight: within the served visibility, by night as the lookout sees land by night
(`chart.land_seen_nm`, the one rule: a mile, a league under a moon; the lead's nudge 291, must
2), and above the horizon from her lookout's own eye (`Lookout.height_of_eye_m`; `EYE_M` where
she keeps none). The stand-in (the plan's section 2, "Where no layer is built"; the lead rules
it): the chart's land raised `STAND_IN_M` above the chart's datum as a low, even shore that
does not rise with the tide (nudge 291, should (c)), and each sighted
feature's height (a cape, a hill, an island) raised as a plain rounded rise at its place, no
name served with it; marked as a stand-in so that the page shades it apart. Nothing of the
world is changed.
"""

from __future__ import annotations

import base64
import math
import re
import threading
import weakref
from collections import OrderedDict
from typing import Any

import numpy as np

# (the square's half side, the cell, the layer, samples a side within a cell): judgement, as
# the pilot's 3" piece at 5 miles and the plan's "about a degree a cell"
RINGS = ((2_000.0, 25.0, "1s", 1), (6_000.0, 100.0, "2", 2), (24_000.0, 400.0, "2", 4))
COAST_REACH_M = 24_000.0  # no land served beyond this (the pilot served its piece within 60 km)
EYE_M = 25.0  # a lookout's eye where she keeps no lookout (judgement: a frigate's top)
EARTH_R_M = 6_371_000.0
REFRACTION = 0.13  # the navigator's, as the page's curve (`EARTH_R_M`, `REFRACTION`)
M_PER_DEG = 60.0 * 1852.0
# the stand-in's shore above the chart's datum, fixed: above the high water of springs on the
# coasts the game sails (Falmouth's 5.3 m the highest; the Mediterranean's tide is a few
# centimetres), so that no stand-in shore is drawn awash (judgement)
STAND_IN_M = 6.0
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
# the blocks whose heights tile could not be read, by chart: each block's words (nudge 293)
_UNREAD: weakref.WeakKeyDictionary[Any, dict[tuple[str, int, int], str]] = (
    weakref.WeakKeyDictionary()
)
# the words the page says once where a heights tile cannot be read: a fault of the game's files,
# said as one and not in the ship's voice (the lead's nudge 293)
FILES_WORDS = (
    "The game's files want mending ({why}): the land's heights there could not be read, so that "
    "coast is drawn as a low, even stand-in shore."
)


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
    """One block, kept: the cache taken and changed under its own lock, since asks made outside
    the game's lock run together (the lead's nudge 291, should (e)); a block is read outside it,
    and two asks reading the same block at once each read the same figures. A block whose
    heights tile cannot be read (a `ChartError`: damaged, or listed and not on the disk) is the
    chart's land with no height built, so that its coast is the stand-in shore and never open
    sea, and the fault is kept to be said (nudge 293). A block lies within one tile (`BLOCK`
    divides the tile's cells), so the stand-in is that tile's alone."""
    from freesail.world.chart import ChartError

    k = (key, br, bc)
    with _BLOCKS_LOCK:
        kept = _BLOCKS.setdefault(chart, OrderedDict())
        got = kept.get(k)
        if got is not None:
            kept.move_to_end(k)
            return got
    try:
        got = _read_block(chart, key, br, bc) if key == "2" else _reader_block(chart, key, br, bc)
    except ChartError as e:
        got = _unread_block(chart, key, br, bc)
        with _BLOCKS_LOCK:
            _UNREAD.setdefault(chart, {})[k] = _files_why(e)
    with _BLOCKS_LOCK:
        kept = _BLOCKS.setdefault(chart, OrderedDict())
        won = kept.get(k)
        if won is not None:
            # read the while by another ask (nudge 294): the one kept, so that two asks of the
            # same block keep one entry and draw the same figures
            kept.move_to_end(k)
            return won
        kept[k] = got
        kept.move_to_end(k)
        while len(kept) > BLOCKS_KEPT:
            kept.popitem(last=False)
    return got


def _unread_block(chart: Any, key: str, br: int, bc: int) -> tuple[np.ndarray, ...]:
    """A block whose heights tile cannot be read: no height, the chart's own land at each cell's
    centre (its depth tiles, which the heights do not touch), and no layer built, so that the
    stand-in shore is drawn on it."""
    from freesail.world.chart import HEIGHT_LAYERS
    from freesail.world.geo import Position

    step, offset = HEIGHT_LAYERS[key]
    r0, c0 = br * BLOCK, bc * BLOCK
    level = _level_of(chart, step)
    if level is not None:
        land, _whole = level.land_window(r0, r0 + BLOCK, c0, c0 + BLOCK)
        land = np.asarray(land, dtype=bool)
    else:
        land = np.zeros((BLOCK, BLOCK), dtype=bool)
        for i in range(BLOCK):
            lat = (r0 + i + offset) * step / 3600.0 - 90.0
            for j in range(BLOCK):
                lon = (c0 + j + offset) * step / 3600.0 - 180.0
                e = chart.elevation_at(Position(lat, lon))
                land[i, j] = e is not None and e >= 0.0
    heights = np.full((BLOCK, BLOCK), np.nan, dtype=np.float32)
    return heights, land, np.zeros((BLOCK, BLOCK), dtype=bool)


def _files_why(e: Exception) -> str:
    """Which tile could not be read, by its layer alone, and whether it is damaged or missing:
    not by where the game is installed, nor by its name or the chart's reason, which may hold
    its corner in arc-seconds and so a place the page is not served."""
    words = str(e)
    layer = re.search(r"/([^\s/]+)/[^\s/]+\.npz", words)
    how = "missing" if "not on the disk" in words else "damaged"
    return f"a heights tile of layer {layer.group(1) if layer else 'unknown'} is {how}"


def _unread_said(chart: Any, asked: set[tuple[str, int, int]]) -> str | None:
    """The files' words for the blocks of an ask whose heights could not be read, or None."""
    with _BLOCKS_LOCK:
        unread = _UNREAD.get(chart) or {}
        why = sorted({unread[k] for k in asked if k in unread})
    return FILES_WORDS.format(why="; ".join(why)) if why else None


def _reader_block(chart: Any, key: str, br: int, bc: int) -> tuple[np.ndarray, ...]:
    r0, c0 = br * BLOCK, bc * BLOCK
    w = chart.land_heights_window(key, r0, r0 + BLOCK, c0, c0 + BLOCK)
    return w.heights, w.land, w.built


def _sample(
    chart: Any,
    key: str,
    lat: np.ndarray,
    lon: np.ndarray,
    asked: set[tuple[str, int, int]] | None = None,
) -> tuple[np.ndarray, ...]:
    """The layer `key` at each point, by the nearest of its samples: (heights, land, built); each
    block read added to `asked`."""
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
        if asked is not None:
            asked.add((key, b_r, b_c))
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


def _hidden_m(dist: np.ndarray, eye_m: float = EYE_M) -> np.ndarray:
    """How much of a height at `dist` lies below the horizon from the lookout's eye."""
    k = (1.0 - REFRACTION) / (2.0 * EARTH_R_M)
    horizon = math.sqrt(max(eye_m, 0.0) / k)
    beyond = np.maximum(dist - horizon, 0.0)
    return beyond * beyond * k


def _rises(chart: Any, lat0: float, lon0: float, reach: float) -> list[tuple[float, ...]]:
    """The sighted features within reach, as (metres north, metres east, height, foot)."""
    out = []
    kx = M_PER_DEG * math.cos(math.radians(lat0))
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
    place, the tide at her, how far land is seen now (the served visibility, by night the
    lookout's own rule, `chart.land_seen_nm`), the tick and her lookout's height of eye. The
    reading itself (`coast_from`) touches nothing of the World, and the game runs on while it is
    made."""
    from freesail.world.chart import land_seen_nm

    pos, chart = getattr(world, "position", None), getattr(world, "chart", None)
    if pos is None or chart is None:
        return None
    tide = float(getattr(world, "tide_height_m", 0.0) or 0.0)
    look = getattr(world, "lookout", None)
    daylight = str(getattr(world, "daylight", "day") or "day")
    moonlit = bool(getattr(look, "moonlit", False))
    seen_nm = land_seen_nm(min(COAST_REACH_M, _visibility_m(world)) / 1852.0, daylight, moonlit)
    return (
        chart,
        float(pos.lat_deg),
        float(pos.lon_deg),
        tide,
        seen_nm * 1852.0,
        world.clock.tick,
        float(getattr(look, "height_of_eye_m", EYE_M) or EYE_M),
    )


def coast_from(
    chart: Any,
    lat0: float,
    lon0: float,
    tide: float,
    seen_m: float,
    tick: int,
    eye_m: float = EYE_M,
) -> dict[str, Any]:
    """The coast in sight from a place on the chart (`coast_view`): land within `seen_m` (how far
    land is seen now) above the horizon from an eye `eye_m` above the water."""
    kx = M_PER_DEG * math.cos(math.radians(lat0))
    reach = min(COAST_REACH_M, seen_m)
    rises = _rises(chart, lat0, lon0, reach)
    one_s = _layer(chart, "1s")
    rings: list[dict[str, Any]] = []
    asked: set[tuple[str, int, int]] = set()
    inner = 0.0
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
        lat, lon = lat0 + north / M_PER_DEG, lon0 + east / kx
        heights, land, built = _sample(chart, key, lat, lon, asked)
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
            h = np.full(kind.shape, STAND_IN_M, dtype=np.float32)
            for fn, fe, fh, foot in rises:
                d = np.hypot(north - fn, east - fe)
                bump = fh * 0.5 * (1.0 + np.cos(np.pi * np.minimum(d / foot, 1.0)))
                h = np.maximum(h, bump.astype(np.float32))
            h = _met_at_the_edge(h, heights, kind, cell / sub)
            heights[stand] = h[stand]
        dist = np.hypot(north, east)
        seen = (dist <= reach) & (heights > _hidden_m(dist, eye_m))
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
            inside = (np.abs(centres)[:, None] < inner) & (np.abs(centres)[None, :] < inner)
            k[inside] |= INSIDE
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
            }
        )
        inner = half
    out: dict[str, Any] = {"tick": int(tick), "rings": rings}
    files = _unread_said(chart, asked)
    if files:
        out["files"] = files  # said once by the page (nudge 293)
    return out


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
