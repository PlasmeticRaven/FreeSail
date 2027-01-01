"""The coast in sight, served for the WebGL view to draw (package 135, step 7).

The WebGL pilot drew a piece of coast off Cartagena from a file of its own, held in latitude
and longitude, and placed it by the served offset from her true place to the piece's middle
(`coast_place` at 409042f). That box and that offset give her place by a sum, and the piece's
grid in degrees gives her latitude (the plan's section 2, "The coast"). So the heights are
served here as what seeing land is: an unnamed surface in metres north and east of her, as far
as it is in sight, with no box, no degree and no named point of the land.

The grids are held to the ground, not to her (the owner's note of 21 December 2026: "The land
appears to 'jiggle' or 'morph' slightly in the viewer, seemingly depending on time"). Centred on
her true place, as they were, a grid read the land at other points at every ask: 7 m further east
in the road of Bas, 253 of the near ring's cells turned from land to sea or back. Each cell now
stands at a whole count of cells north and east of an origin fixed on the ground, a degree of
longitude as wide as at the middle of her band of latitude, so that the same ground is read at the
same points wherever she is; and each ring's square is laid about her by whole cells of the ring
beyond it, its middle's offset from her served in whole metres. From ask to ask the offset gives
her run over the ground, which watching the land gives as well.

The origin is no place known to the page (`_ground`): it and the edges of the bands are drawn from
the game's salt for each ship, and the origin anew for each band. Counted from the chart's own
origin, as they first were, the grids told her latitude: the heights change on the layer's rows,
whole arc-seconds, and where those rows fall among cells counted from the equator fits one place in
some twelve kilometres (step 9's reader); and at the change from one band to the next, the jump in
the eastward count told her longitude. What the surface still tells is what land read by samples
tells of itself: how close its columns stand, which is her latitude to a few tenths of a degree.

What is served (`coast_view`), each ring a square grid about her, finer near and coarser far:
- `rings`: for each, `half_m` (the square's half side), `cell_m`, `mid_m` (the square's middle
  from her, whole metres north and east, within half a cell of the ring beyond), `n` (cells a
  side, the south row first and the west column first), and two arrays as base64 of
  little-endian bytes: `kinds` (one byte a cell) and `heights_dm` (two a cell, decimetres above
  the chart's datum). A cell within the finer ring's square keeps its kind and height, marked
  `INSIDE`, so that the page draws the coarse ring to the finer's edge and no further.
- the kinds: 0 nothing drawn (the sea, or the cell the finer ring has); 1 land with its height
  built (package 147's layers); 2 ground between the tides, read from the depth tiles where it
  stands above the tide now; 3 a stand-in, where the chart has land and no layer is built.
- `marks`: the marks and the dangers in sight, each as plain solids at its place from her, with no
  name (package 155, `viewer_marks`); left out where none is in sight.
- `tick`: the tick it was read at, so that the page can carry it by her own way until it asks
  again.

Read from the chart's heights (`Chart.land_heights_window`, package 147; nudge 212):
- **near:** the 1" layer in every cell a harbour's piece of it covers, and the 3" one in every
  other, cell by cell: a piece within the ring's reach takes no height from the land beside it;
- **middle and far:** the 3" layer, each far cell the highest of the samples in it, so that a
  coarse cell keeps the skyline's height (the plan's section 2);
- **the 3" layer read whole by its own arrays** (its window, and level 2's land beside it),
  which agree with the reader's window on land at 99.9 per cent of cells off Cartagena and cost a
  twentieth, but for which cells are land, which is play's own test by the finest level built
  there (`_land_of_the_chart`); the 1" layer through the reader. Both kept in blocks once read:
  the chart's data stand still.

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
import hashlib
import hmac
import math
import re
import threading
import weakref
from collections import OrderedDict
from typing import Any, NamedTuple

import numpy as np

from freesail.api import sail_keys, viewer_marks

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
# a band of latitude over which the grids' degree of longitude is held one width, and how far past
# its edge she goes before the next is taken, so that a ship lying on an edge does not have her
# coast read anew at every swing (judgement: 3 miles; the land 24 km off lies within 18 m of its
# place in the Channel)
BAND_DEG, BAND_GIVE = 0.05, 0.25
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
# the band of latitude each ship's coast was last read in (`_ground`); not of the game's state: a
# game taken up again takes the band she lies in
_BANDS: weakref.WeakKeyDictionary[Any, int] = weakref.WeakKeyDictionary()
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
    # a rock smaller than a cell may lie clear of the cell's centre, and the layer holds a height
    # for it: land too (the Pierre Blanche, 70 m by 45, was open sea from beyond the near ring; the
    # lead's nudge 394)
    held = np.isfinite(heights)
    land = _land_of_the_chart(chart, level, r0, r1, c0, c1) | held
    heights = np.where(_covers(chart, level, layer, r0, c0), np.float32(np.nan), heights)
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


def _land_of_the_chart(chart: Any, level: Any, r0: int, r1: int, c0: int, c1: int) -> np.ndarray:
    """Which cells of a level's window are land as play has them: the chart's own test at each
    cell's centre. The level's own cells alone gave open sea where a harbour's finer cells have
    land: Drake's Island, the castles of Falmouth and a mole of Brest, raised there, were water at
    3" (the lead's nudge 305) until the harbours' rule (package 147's step 0), and in a region that
    has not the rule such land may be so still."""
    # NaN, where no level knows, is no land
    return _ground_at_the_centres(chart, level, r0, r1, c0, c1) >= 0.0


def _ground_at_the_centres(
    chart: Any, level: Any, r0: int, r1: int, c0: int, c1: int
) -> np.ndarray:
    """The chart's elevation at the centre of each cell of a level's window, by the finest level
    with a tile there (`Chart.elevation_at`; the window's reader has the same), read by whole
    arrays; NaN where no level knows."""
    step = level.cell_sec
    found = np.full((r1 - r0, c1 - c0), np.nan)
    for lv in sorted((x for x in chart.levels if x.cell_sec <= step), key=_by_cell):
        # the centres in this level's own cells, and the four cells about each
        rows = (np.arange(r0, r1) + 0.5) * step / lv.cell_sec - 0.5
        cols = (np.arange(c0, c1) + 0.5) * step / lv.cell_sec - 0.5
        i0, j0 = np.floor(rows).astype(np.int64), np.floor(cols).astype(np.int64)
        held = _elevations(lv, i0[0], i0[-1] + 2, j0[0], j0[-1] + 2)
        if held is None:
            continue
        i, j = i0 - i0[0], j0 - j0[0]
        wr, wc = (rows - i0)[:, None], (cols - j0)[None, :]
        about = [held[np.ix_(i + a, j + b)] for a in (0, 1) for b in (0, 1)]
        e = (
            about[0] * (1 - wr) * (1 - wc)
            + about[1] * (1 - wr) * wc
            + about[2] * wr * (1 - wc)
            + about[3] * wr * wc
        )
        # where one of the four is unknown, the nearest, and else the first that is known
        near = held[np.ix_(np.rint(rows).astype(int) - i0[0], np.rint(cols).astype(int) - j0[0])]
        for one in (near, *about):
            e = np.where(np.isnan(e), one, e)
        found = np.where(np.isnan(found), e, found)
    return found


def _covers(chart: Any, level: Any, layer: Any, r0: int, c0: int) -> np.ndarray:
    """Which cells of a layer's block, from row `r0` and column `c0`, stand over ground that covers,
    by the ground of the chart's finer levels. Such a cell is left no height, and its own ground
    is asked against the tide, as the 1" layer does for the near ring. The rivers of Falmouth and
    Plymouth were cut in the finest level alone, and from beyond the near ring their banks of 1.6 m
    stood 6 m high at every tide (step 9's reader; the lead's nudges 408 and 413). By the harbours'
    rule (package 147's step 0) the far grid has the western Channel's rivers too; a region that
    has not the rule may have such banks still.

    A cell covers where the highest of its ground lies under the highest tide of the place
    (`regimes.tide_span`), and where the ground at its middle does, if land that stands is beside
    it: a rock or a point by itself keeps the height it has. Where no finer level lies, the
    layer's height stands."""
    # a cell more on each side, for the land beside
    r0, r1, c0, c1 = r0 - 1, r0 + BLOCK + 1, c0 - 1, c0 + BLOCK + 1
    heights = np.asarray(layer.window(r0, r1, c0, c1))
    top = _highest_within(chart, level, r0, r1, c0, c1)
    asked = np.isfinite(heights) & np.isfinite(top)
    if not asked.any():
        return asked[1:-1, 1:-1]
    high = _highest_tides(asked, r0, c0, level.cell_sec / 3600.0)
    under = asked & (top < high)
    edge = asked & ~under & (_ground_at_the_centres(chart, level, r0, r1, c0, c1) < high)
    stands = np.isfinite(heights) & ~under & ~edge
    beside = np.zeros_like(stands)
    for a, b in ((i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
        beside |= np.roll(stands, (a, b), axis=(0, 1))
    return (under | (edge & beside))[1:-1, 1:-1]


def _highest_tides(asked: np.ndarray, r0: int, c0: int, step: float) -> np.ndarray:
    """The highest tide at the `asked` cells of a window from row `r0` and column `c0`, NaN at the
    others. One ask for each cell the tide's own tables are kept by: cell by cell
    of the layer's, a block took a tenth of a second."""
    from freesail.core.world import _tide_table
    from freesail.world.geo import Position
    from freesail.world.regimes import tide_span
    from freesail.world.tide import CONSTANTS_CELL_DEG, load_tide

    tide = _tide_table(load_tide)
    i, j = np.nonzero(asked)
    lat, lon = (r0 + i + 0.5) * step - 90.0, (c0 + j + 0.5) * step - 180.0
    places = np.floor(np.stack([lat, lon], axis=1) / CONSTANTS_CELL_DEG)
    kept, which = np.unique(places, axis=0, return_inverse=True)
    middles = (kept + 0.5) * CONSTANTS_CELL_DEG
    high = np.array([tide_span(tide, Position(float(a), float(b)))[1] for a, b in middles])
    out = np.full(asked.shape, np.nan)
    out[i, j] = high[which.ravel()]
    return out


def _highest_within(chart: Any, level: Any, r0: int, r1: int, c0: int, c1: int) -> np.ndarray:
    """The highest ground that the chart's finer levels hold within each cell of a level's window,
    in metres; -inf where they hold none."""
    top = np.full((r1 - r0, c1 - c0), -np.inf)
    for lv in (x for x in chart.levels if x.cell_sec < level.cell_sec):
        k = round(level.cell_sec / lv.cell_sec)
        held = _elevations(lv, r0 * k, r1 * k, c0 * k, c1 * k)
        if held is not None:
            known = np.where(np.isnan(held), -np.inf, held).reshape(r1 - r0, k, c1 - c0, k)
            top = np.maximum(top, known.max(axis=(1, 3)))
    return top


def _far(north: np.ndarray, east: np.ndarray) -> np.ndarray:
    """Distances over a grid, in metres: by a square root, which every machine rounds alike, and
    not by numpy's `hypot`, which is each machine's own (truth 7-840)."""
    return np.sqrt(north * north + east * east)


def _by_cell(level: Any) -> float:
    return float(level.cell_sec)


def _elevations(level: Any, r0: int, r1: int, c0: int, c1: int) -> np.ndarray | None:
    """A level's elevations in metres over a window of its cells, NaN where it knows none, or
    None where it has no tile in the window."""
    n = level.tile_cells
    out: np.ndarray | None = None
    for ty in range(int(r0) // n, (int(r1) - 1) // n + 1):
        for tx in range(int(c0) // n, (int(c1) - 1) // n + 1):
            tile = level.tile(*level.corner_of_cell(ty * n, tx * n))
            if tile is None:
                continue
            if out is None:
                out = np.full((r1 - r0, c1 - c0), np.nan)
            a, b = max(r0, ty * n), min(r1, (ty + 1) * n)
            c, d = max(c0, tx * n), min(c1, (tx + 1) * n)
            block = tile.elevation[a - ty * n : b - ty * n, c - tx * n : d - tx * n]
            known = np.where(block == tile.nodata, np.nan, block * tile.unit_m)
            out[a - r0 : b - r0, c - c0 : d - c0] = known
    return out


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
        land = _land_of_the_chart(chart, level, r0, r0 + BLOCK, c0, c0 + BLOCK)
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
    layer = re.search(r"[/\\]([^\s/\\]+)[/\\][^\s/\\]+\.npz", words)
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


def _sample_finest(
    chart: Any, lat: np.ndarray, lon: np.ndarray, asked: set[tuple[str, int, int]]
) -> tuple[np.ndarray, ...]:
    """The near ring's heights at each point: the 1" layer's where a box of it covers the point,
    the 3" layer's everywhere else (`_sample`'s arrays). Read whole from the 1" layer wherever a box
    of it lay within the ring's reach, the land outside the box had no height and was drawn as the
    stand-in shore, though the 3" heights are held there, and it fell and rose again as she
    passed (step 9's reader)."""
    layer = _layer(chart, "1s")
    covered = np.zeros(lat.shape, dtype=bool)
    if layer is not None:
        give = 0.5 * layer.step_sec / 3600.0  # the nearest sample to the point is in the box
        for b in layer.boxes:
            covered |= (
                (lat >= b["south"] + give)
                & (lat <= b["north"] - give)
                & (lon >= b["west"] + give)
                & (lon <= b["east"] - give)
            )
    heights = np.full(lat.shape, np.nan, dtype=np.float32)
    land = np.zeros(lat.shape, dtype=bool)
    built = np.zeros(lat.shape, dtype=bool)
    for key, at in (("1s", covered), ("2", ~covered)):
        if at.any():
            heights[at], land[at], built[at] = _sample(chart, key, lat[at], lon[at], asked)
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


class Ground(NamedTuple):
    """What a ship's grids are held to: the latitude whose degree of longitude they take, and how
    far, in metres north and east, their origin lies short of the chart's; and the marks and the
    dangers in sight on that ground (package 155, `viewer_marks.sighted`)."""

    lat_deg: float
    north_m: float = 0.0
    east_m: float = 0.0
    sights: tuple[Any, ...] = ()


def _drawn(world: Any, what: str) -> float:
    """A fraction of one for the hull the coast is read from, drawn from the game's salt
    (`sail_keys.salt_of`): the same in a replay, and told by nothing the page is served."""
    message = f"ground|{sail_keys.observer_of(world)}|{what}"
    digest = hmac.new(sail_keys.salt_of(world).encode("ascii"), message.encode(), hashlib.sha256)
    return int.from_bytes(digest.digest()[:8], "big") / 2.0**64


def _ground(world: Any, lat0: float) -> Ground:
    """What her grids are held to in the band of latitude she lies in, the band held until she is
    `BAND_GIVE` of it past its edge: each ship's own, for a seat's picture is read from its own
    hull through the one World (`World.as_hull`). The bands' edges lie where the salt puts them,
    and each band has an origin of its own within the widest cell the grids are laid by. The band
    is read and kept under `_BLOCKS_LOCK`."""
    ship, edge = world.ship, _drawn(world, "bands")
    in_bands = lat0 / BAND_DEG - edge
    with _BLOCKS_LOCK:
        held = _BANDS.get(ship)
        if held is None or abs(in_bands - held) > 0.5 + BAND_GIVE:
            held = _BANDS[ship] = round(in_bands)
    widest = RINGS[-1][1]
    north, east = (widest * _drawn(world, f"{way} {held}") for way in ("north", "east"))
    return Ground((held + edge) * BAND_DEG, north, east)


def _rises(
    chart: Any, lat0: float, lon0: float, kx: float, reach: float
) -> list[tuple[float, ...]]:
    """The sighted features within reach, as (metres north, metres east, height, foot), a degree
    of longitude `kx` metres."""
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
    place, the tide at her, how far land is seen now (the served visibility, by night the
    lookout's own rule, `chart.land_seen_nm`), the tick, what the grids are held to (`_ground`)
    and her lookout's height of eye. The reading itself (`coast_from`) touches
    nothing of the World, and the game runs on while it is made."""
    from freesail.world.chart import land_seen_nm

    pos, chart = getattr(world, "position", None), getattr(world, "chart", None)
    if pos is None or chart is None:
        return None
    tide = float(getattr(world, "tide_height_m", 0.0) or 0.0)
    look = getattr(world, "lookout", None)
    daylight = str(getattr(world, "daylight", "day") or "day")
    moonlit = bool(getattr(look, "moonlit", False))
    seen_nm = land_seen_nm(min(COAST_REACH_M, _visibility_m(world)) / 1852.0, daylight, moonlit)
    eye_m = float(getattr(look, "height_of_eye_m", EYE_M) or EYE_M)
    sights = viewer_marks.sighted(world, seen_nm * 1852.0, eye_m)
    return (
        chart,
        float(pos.lat_deg),
        float(pos.lon_deg),
        tide,
        seen_nm * 1852.0,
        world.clock.tick,
        _ground(world, float(pos.lat_deg))._replace(sights=sights),
        eye_m,
    )


def coast_from(
    chart: Any,
    lat0: float,
    lon0: float,
    tide: float,
    seen_m: float,
    tick: int,
    ground: Ground | None = None,
    eye_m: float = EYE_M,
) -> dict[str, Any]:
    """The coast in sight from a place on the chart (`coast_view`): land within `seen_m` (how far
    land is seen now) above the horizon from an eye `eye_m` above the water, on grids held to the
    `ground` (where none is given, counted from the chart's own origin in the place's own band of
    latitude)."""
    if ground is None:
        ground = Ground(round(lat0 / BAND_DEG) * BAND_DEG)
    kx = M_PER_DEG * math.cos(math.radians(ground.lat_deg))
    # her place in the grids' own metres, north and east of their origin
    own_n, own_e = lat0 * M_PER_DEG + ground.north_m, lon0 * kx + ground.east_m
    reach = min(COAST_REACH_M, seen_m)
    rises = _rises(chart, lat0, lon0, kx, reach)
    rings: list[dict[str, Any]] = []
    asked: set[tuple[str, int, int]] = set()
    inner, finer = 0.0, (0.0, 0.0)
    for i_ring, (half, cell, key, sub) in enumerate(RINGS):
        # the square's middle at a whole count of the next ring's cells, so that its edge lies
        # along them, and every cell of it at a whole count of its own; its half side as far as
        # land is seen on the side she lies nearer to
        lay = RINGS[i_ring + 1][1] if i_ring + 1 < len(RINGS) else cell
        half = min(half, math.ceil((reach + lay / 2) / cell) * cell)
        if half <= inner:
            break
        n = int(round(2 * half / cell))
        mid_n, mid_e = round(own_n / lay) * lay, round(own_e / lay) * lay
        centres = (np.arange(n) + 0.5) * cell - half
        offs = (np.arange(sub) + 0.5) * cell / sub - cell / 2
        # read past the square by the stand-in's band, so that a stand-in beside its edge is met
        # with the built land beyond it, and keeps its height when the square is laid on
        past = math.ceil(BLEND_M / cell)
        wide = (np.arange(-past, n + past) + 0.5) * cell - half
        along = (wide[:, None] + offs[None, :]).ravel()
        grid_n = np.repeat(along[:, None], along.size, axis=1) + mid_n
        grid_e = np.repeat(along[None, :], along.size, axis=0) + mid_e
        lat, lon = (grid_n - ground.north_m) / M_PER_DEG, (grid_e - ground.east_m) / kx
        north, east = grid_n - own_n, grid_e - own_e
        if key == "1s":
            heights, land, built = _sample_finest(chart, lat, lon, asked)
        else:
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
                d = _far(north - fn, east - fe)
                bump = fh * 0.5 * (1.0 + np.cos(np.pi * np.minimum(d / foot, 1.0)))
                h = np.maximum(h, bump.astype(np.float32))
            h = _met_at_the_edge(h, heights, kind, cell / sub)
            heights[stand] = h[stand]
        square = slice(past * sub, (past + n) * sub)
        heights, kind = heights[square, square], kind[square, square]
        dist = _far(north[square, square], east[square, square])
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
        if inner > 0:  # within the finer ring's square, about its own middle
            in_n = np.abs(centres + mid_n - finer[0]) < inner
            in_e = np.abs(centres + mid_e - finer[1]) < inner
            k[in_n[:, None] & in_e[None, :]] |= INSIDE
        inner, finer = half, (mid_n, mid_e)
        if not (k & ~np.uint8(INSIDE)).any():
            continue
        rings.append(
            {
                "half_m": half,
                "cell_m": cell,
                "mid_m": [int(round(mid_n - own_n)), int(round(mid_e - own_e))],
                "n": n,
                "kinds": base64.b64encode(k.astype(np.uint8).tobytes()).decode("ascii"),
                "heights_dm": base64.b64encode(dm.tobytes()).decode("ascii"),
            }
        )
    out: dict[str, Any] = {"tick": int(tick), "rings": rings}
    marks = viewer_marks.marks_view(ground.sights, lat0, lon0, kx, M_PER_DEG, rings)
    if marks:
        out["marks"] = marks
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
