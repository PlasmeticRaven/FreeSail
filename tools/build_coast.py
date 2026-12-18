"""The coast as drawn (package 147, step 3): every region's lines derived from its own built
depth tiles, so that what the page draws is what the game's readers hold.

Three things are written for a region, beside its depth tiles and never into them:

- `coast/<region>.geojson`, the datum's line (`Chart.coast_lines()`, as before): the edge of
  the ground standing above the chart's datum. It is traced half a step of the tiles' unit
  above nought (0.05 m), so that a cell of exactly nought is water, as the readers hold it,
  and the crossings of two shores can never meet at its centre; every saddle (two land
  corners across a diagonal) is resolved to the water; inside the region's harbour patches
  the line is traced from level 3 (0.5"), elsewhere from level 2 (3"); and the
  simplification (about 30 m at level 2, 10 m at level 3) never lays a chord across water
  the tiles join on both sides of it.
- `coast/<region>.shore.geojson`, the shore at the world's highest tide (the mean level and
  the sum of the tide's amplitudes, a tenth more: `build_heights.highest_tide_grid`, the
  line above which the heights layer holds its land): the land a seaman sees at high water.
- `coast/<region>.drying.geojson`, the drying ground between the two (above the datum and
  under the highest tide) as closed rings, to be filled by the even-odd rule; a ring closes
  along the edge of the tiles it was traced from, so a fill drawn region by region and level
  by level meets without a seam, and its rings are not lines to stroke.

The tile a level's line is traced from is the region's own (`tiles` in the manifest); a tile
another region lists is read for its values at the edge and not drawn over (the seam), and
a level-2 tile a recipe leaves unwritten because it is all land (`skip_dry_tiles`) is read
as land.

    python tools/build_coast.py --region channel-west     # write one region's lines
    python tools/build_coast.py --all                      # every region of the manifest
    python tools/build_coast.py --check                    # the truths, writing nothing
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import build_charts as bc  # noqa: E402

from freesail.world.chart import Tile  # noqa: E402

# The datum's line half a step of the tiles' unit (0.1 m at levels 2 and 3) above nought:
# the same land and water as the build's rule (land above nought), but no crossing can fall
# on a cell's centre
HAIR_M = 0.05
# A crossing is kept a quarter of a cell from either cell's centre: one cell of water
# between two banks is drawn at least half a cell wide, never as two lines meeting
CROSSING_MARGIN = 0.25
# The simplification's tolerance, in degrees of latitude (longitude scaled by its cosine):
# about 30 m at level 2 (as before) and 10 m at level 3
TOLERANCE_DEG = {2: 0.0003, 3: 0.0001}
# A chord passes over open water when a point of it lies in a square of the grid whose four
# cells are all water a tenth of a metre (a step of the tiles' unit) or more below its line:
# flats at nought, water by the rule but holding none, are not open water; its points every
# tenth of a cell
CROSS_STEP_CELLS = 0.1
CROSS_DEPTH_M = 0.1
# the coordinates as written are rounded to 1e-5 degrees (about a metre): twice that about a
# point is read with it
CROSS_SLACK_DEG = 2e-5


@dataclass
class Block:
    """A level's cells over a box: values in metres above the chart's datum (NaN unknown),
    the centres' latitudes and longitudes, and the cells this region draws."""

    level: int
    values: np.ndarray
    lats: np.ndarray
    lons: np.ndarray
    own: np.ndarray
    tide: np.ndarray | None = None

    @property
    def cell_deg(self) -> float:
        return bc.LEVELS[self.level]["cell_sec"] / 3600.0

    def index(self, lat: np.ndarray, lon: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The cell holding each point (row, column) and whether it lies in the block."""
        c = self.cell_deg
        r = np.floor((lat - (self.lats[0] - c / 2)) / c).astype(np.int64)
        k = np.floor((lon - (self.lons[0] - c / 2)) / c).astype(np.int64)
        ok = (r >= 0) & (r < len(self.lats)) & (k >= 0) & (k < len(self.lons))
        return np.where(ok, r, 0), np.where(ok, k, 0), ok


def _tile_values(level: int, name: str) -> np.ndarray | None:
    path = bc.CHARTS_DIR / "tiles" / str(level) / f"{name}.npz"
    if not path.exists():
        return None
    t = Tile.load(path)
    v = t.elevation.astype(np.float32) * np.float32(t.unit_m)
    return np.where(t.elevation == t.nodata, np.nan, v).astype(np.float32)


def _assemble(
    level: int, corners: list[tuple[int, int]], dry: set[tuple[int, int]] | frozenset = frozenset()
) -> Block:
    """The tiles at `corners` as one block (values from disk, whoever lists them); a tile
    not on disk is land where it is in `dry` (a recipe's dry tile), else unknown."""
    span = bc.tile_span_sec(level)
    souths = sorted({s for s, _ in corners})
    wests = sorted({w for _, w in corners})
    s0, w0 = souths[0], wests[0]
    rows = int(round((souths[-1] - s0) / span)) + 1
    cols = int(round((wests[-1] - w0) / span)) + 1
    n = bc.TILE
    values = np.full((rows * n, cols * n), np.nan, dtype=np.float32)
    for s, w in corners:
        v = _tile_values(level, bc.tile_name(s, w))
        i = int(round((s - s0) / span)) * n
        j = int(round((w - w0) / span)) * n
        if v is None:
            if (s, w) in dry:
                values[i : i + n, j : j + n] = 100.0
            continue
        values[i : i + n, j : j + n] = v
    cell = bc.LEVELS[level]["cell_sec"]
    lats = (s0 + (np.arange(rows * n) + 0.5) * cell) / 3600.0
    lons = (w0 + (np.arange(cols * n) + 0.5) * cell) / 3600.0
    return Block(level, values, lats, lons, np.zeros(values.shape, dtype=bool))


def _mark_own(block: Block, names: set[str]) -> None:
    span = bc.tile_span_sec(block.level)
    n = bc.TILE
    s0 = int(round(block.lats[0] * 3600 - bc.LEVELS[block.level]["cell_sec"] / 2))
    w0 = int(round(block.lons[0] * 3600 - bc.LEVELS[block.level]["cell_sec"] / 2))
    for i in range(0, len(block.lats), n):
        for j in range(0, len(block.lons), n):
            s = s0 + int(round(i / n * span))
            w = w0 + int(round(j / n * span))
            if bc.tile_name(s, w) in names:
                block.own[i : i + n, j : j + n] = True


def _clusters(corners: list[tuple[int, int]], span: float) -> list[list[tuple[int, int]]]:
    """The tiles in groups that touch (by side or corner)."""
    left = set(corners)
    out = []
    while left:
        seed = left.pop()
        group = [seed]
        stack = [seed]
        while stack:
            s, w = stack.pop()
            for ds in (-1, 0, 1):
                for dw in (-1, 0, 1):
                    q = (int(round(s + ds * span)), int(round(w + dw * span)))
                    if q in left:
                        left.remove(q)
                        group.append(q)
                        stack.append(q)
        out.append(sorted(group))
    return sorted(out)


def _tide(block: Block) -> np.ndarray:
    """The highest tide above the chart's datum at every cell (the heights' own figure)."""
    import build_heights as bh

    box = {
        "south": float(block.lats[0]),
        "north": float(block.lats[-1]),
        "west": float(block.lons[0]),
        "east": float(block.lons[-1]),
    }
    grid = bh.highest_tide_grid(box)
    return np.asarray(grid.sample(block.lats, block.lons), dtype=np.float32)


def open_water(field: np.ndarray) -> np.ndarray:
    """The cells of open water for a line whose own level is nought in `field`: known, and a
    tenth of a metre below it or more (the hair's half step besides)."""
    return np.isfinite(field) & (field <= -(CROSS_DEPTH_M + HAIR_M))


def crossing_mask(block: Block, wet: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """For chords (n, 2, 2) of (lon, lat), whether each passes over open water: over a
    square of the grid (between four cells' centres) whose four cells are all open water
    (`wet`, from `open_water`). A line traced by marching squares lies in squares with land
    at a corner by its making; a chord laid across a bay, a creek or a passage two cells wide
    or more does not. Points every tenth of a cell along each chord, all the chords at once."""
    if len(pts) == 0:
        return np.zeros(0, dtype=bool)
    c = block.cell_deg
    rows, cols = wet.shape
    x0, y0 = pts[:, 0, 0], pts[:, 0, 1]
    x1, y1 = pts[:, 1, 0], pts[:, 1, 1]
    length = np.hypot((x1 - x0) / c, (y1 - y0) / c)
    n = (length / CROSS_STEP_CELLS).astype(np.int64) + 2
    which = np.repeat(np.arange(len(pts)), n)
    start = np.repeat(np.cumsum(n) - n, n)
    t = (np.arange(int(n.sum())) - start) / np.repeat(n - 1, n)
    ys = y0[which] + (y1 - y0)[which] * t
    xs = x0[which] + (x1 - x0)[which] * t
    # a point is in open water when every square within the coordinates' rounding of it is
    # (a vertex on a square's edge, rounded to the metre, may read across it)
    inside = np.ones(len(t), dtype=bool)
    for dy in (-CROSS_SLACK_DEG, CROSS_SLACK_DEG):
        for dx in (-CROSS_SLACK_DEG, CROSS_SLACK_DEG):
            i = np.floor((ys + dy - block.lats[0]) / c).astype(np.int64)
            j = np.floor((xs + dx - block.lons[0]) / c).astype(np.int64)
            ok = (i >= 0) & (i < rows - 1) & (j >= 0) & (j < cols - 1)
            i, j = np.where(ok, i, 0), np.where(ok, j, 0)
            sq = wet[i, j] & wet[i + 1, j] & wet[i, j + 1] & wet[i + 1, j + 1]
            inside &= ok & sq
    return np.bincount(which[inside], minlength=len(pts)) > 0


def _simplify_dry(block: Block, wet: np.ndarray, line: np.ndarray, tol: float) -> np.ndarray:
    """Douglas-Peucker on a polyline of (lon, lat) with longitude scaled by its cosine, a
    chord kept only when it lies within `tol` of what it replaces and crosses no water
    joined on both sides (`crossing_mask`); else split at the farthest point."""
    if len(line) < 3:
        return line
    scale = math.cos(math.radians(float(line[:, 1].mean())))
    pts = np.column_stack([line[:, 0] * scale, line[:, 1]])
    keep = np.zeros(len(line), dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(line) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        p, q = pts[i], pts[j]
        seg = q - p
        length2 = float(seg @ seg)
        mid = pts[i + 1 : j]
        if length2 == 0.0:
            dist = np.hypot(mid[:, 0] - p[0], mid[:, 1] - p[1])
        else:
            t = np.clip(((mid - p) @ seg) / length2, 0.0, 1.0)
            proj = p + t[:, None] * seg
            dist = np.hypot(mid[:, 0] - proj[:, 0], mid[:, 1] - proj[:, 1])
        k = int(np.argmax(dist))
        if dist[k] > tol or crossing_mask(block, wet, np.array([[line[i], line[j]]]))[0]:
            keep[i + 1 + k] = True
            stack.append((i, i + 1 + k))
            stack.append((i + 1 + k, j))
    return line[keep]


def _lines(block: Block, field: np.ndarray, kind: str) -> list[dict[str, Any]]:
    """The nought contour of `field` over the block, the segments whose middle lies in the
    region's own cells, chained and simplified dry."""
    segs = bc.contour_segments(field, block.lats, block.lons, CROSSING_MARGIN)
    if len(segs) == 0:
        return []
    mid = segs.mean(axis=1)
    r, q, ok = block.index(mid[:, 1], mid[:, 0])
    segs = segs[ok & block.own[r, q]]
    out = []
    raw: list[np.ndarray] = []
    tol = TOLERANCE_DEG[block.level]
    wet = open_water(field)
    for line in bc.chain_segments(segs):
        # rounded as written before the chords are judged, so that the chords judged are
        # the chords written
        line = np.round(line, 5)
        kept = _simplify_dry(block, wet, line, tol)
        if len(kept) < 2:
            continue
        raw.append(line)
        coords = [[float(x), float(y)] for x, y in kept]
        props = {"source": "emodnet_dtm_2024", "level": block.level}
        if kind != "datum":
            props["line"] = kind
        out.append(
            {
                "type": "Feature",
                "geometry": {"type": "LineString", "coordinates": coords},
                "properties": props,
            }
        )
    # a simplified line that meets another (a chord laid across a neighbour) is drawn as
    # traced, unsimplified: traced lines keep a quarter cell from every centre and cannot meet
    met = {i for _, pair in _meetings(out) for i in pair}
    for i in met:
        out[i]["geometry"]["coordinates"] = [[float(x), float(y)] for x, y in raw[i]]
    return out


def _rings(block: Block) -> list[dict[str, Any]]:
    """The drying ground of the region's own cells as closed rings (even-odd)."""
    v, tide = block.values, block.tide
    band = np.minimum(v - HAIR_M, tide - v)
    band = np.where(block.own & np.isfinite(band), band, -1.0).astype(np.float32)
    padded = np.full((band.shape[0] + 2, band.shape[1] + 2), -1.0, dtype=np.float32)
    padded[1:-1, 1:-1] = band
    c = block.cell_deg
    lats = np.concatenate([[block.lats[0] - c], block.lats, [block.lats[-1] + c]])
    lons = np.concatenate([[block.lons[0] - c], block.lons, [block.lons[-1] + c]])
    segs = bc.contour_segments(padded, lats, lons, CROSSING_MARGIN)
    out = []
    tol = TOLERANCE_DEG[block.level]
    for ring in bc.chain_segments(segs):
        if len(ring) < 4:
            continue
        scale = math.cos(math.radians(float(ring[:, 1].mean())))
        kept = bc.simplify(np.column_stack([ring[:, 0] * scale, ring[:, 1]]), tol)
        if len(kept) < 4:
            continue
        coords = [[round(float(x / scale), 5), round(float(y), 5)] for x, y in kept]
        if coords[0] != coords[-1]:
            coords.append(coords[0])
        out.append(
            {
                "type": "Feature",
                "geometry": {"type": "LineString", "coordinates": coords},
                "properties": {"level": block.level, "fill": "drying"},
            }
        )
    return out


def region_blocks(spec: dict[str, Any]) -> list[Block]:
    """A region's blocks as the manifest lists its tiles: level 2 over its bounds (its
    harbours' level-3 cells taken out of what it draws), then its level-3 tiles in
    touching groups, each read with the tiles about it and, where none, level 2's values."""
    b = spec["bounds"]
    own2 = {t["name"] for t in spec["tiles"].get("2") or []}
    own3 = {t["name"] for t in spec["tiles"].get("3") or []}
    corners2 = bc.tiles_over(2, b["south"], b["north"], b["west"], b["east"])
    dry: set[tuple[int, int]] = set()
    if spec.get("skip_dry_tiles"):
        # a dry tile (unwritten, all land) is the region's, and land
        dry = {
            (s, w)
            for s, w in corners2
            if not (bc.CHARTS_DIR / "tiles" / "2" / f"{bc.tile_name(s, w)}.npz").exists()
        }
    # the block is read a tile beyond the region's own on every side (the neighbours' tiles
    # from disk), so that a window across the region's outer edge is traced as well as any
    # other: the midpoint's tile says whose it is, and the neighbour draws the rest
    span2 = bc.tile_span_sec(2)
    ring2 = sorted(
        {
            (int(round(s + ds * span2)), int(round(w + dw * span2)))
            for s, w in corners2
            for ds in (-1, 0, 1)
            for dw in (-1, 0, 1)
        }
    )
    l2 = _assemble(2, ring2, dry)
    _mark_own(l2, own2 | {bc.tile_name(s, w) for s, w in dry})
    blocks = [l2]
    span3 = bc.tile_span_sec(3)
    corners3 = []
    for name in own3:
        s, w = (int(x) for x in name.split("_"))
        corners3.append((s, w))
    for group in _clusters(corners3, span3):
        ring = {
            (int(round(s + ds * span3)), int(round(w + dw * span3)))
            for s, w in group
            for ds in (-1, 0, 1)
            for dw in (-1, 0, 1)
        }
        l3 = _assemble(3, sorted(ring))
        _mark_own(l3, {bc.tile_name(s, w) for s, w in group})
        # where no level-3 tile is on disk about the group, level 2's values (nearest)
        hole = ~np.isfinite(l3.values)
        if hole.any():
            la, lo = np.meshgrid(l3.lats, l3.lons, indexing="ij")
            r, q, ok = l2.index(la[hole], lo[hole])
            l3.values[hole] = np.where(ok, l2.values[r, q], np.nan)
        # level 2 does not draw where level 3 does
        i0, i1 = np.searchsorted(l2.lats, [l3.lats[0], l3.lats[-1]])
        j0, j1 = np.searchsorted(l2.lons, [l3.lons[0], l3.lons[-1]])
        if i1 > i0 and j1 > j0:
            la, lo = np.meshgrid(l2.lats[i0:i1], l2.lons[j0:j1], indexing="ij")
            r, q, ok = l3.index(la, lo)
            mine = ok & l3.own[r, q]
            sub = l2.own[i0:i1, j0:j1]
            sub[mine] = False
        blocks.append(l3)
    return blocks


def draw_region(spec: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """A region's three collections: the datum's line, the high-water shore, the drying."""
    datum: list[dict[str, Any]] = []
    shore: list[dict[str, Any]] = []
    drying: list[dict[str, Any]] = []
    for block in region_blocks(spec):
        block.tide = _tide(block)
        datum += _lines(block, block.values - HAIR_M, "datum")
        shore += _lines(block, block.values - block.tide, "high water")
        drying += _rings(block)
    return {"datum": datum, "shore": shore, "drying": drying}


def paths(region: str) -> dict[str, str]:
    return {
        "datum": f"coast/{region}.geojson",
        "shore": f"coast/{region}.shore.geojson",
        "drying": f"coast/{region}.drying.geojson",
    }


def write_region(region: str, spec: dict[str, Any], log: list[str] | None = None) -> dict[str, Any]:
    """Draw and write a region's three files; their sizes and counts."""
    drawn = draw_region(spec)
    figures: dict[str, Any] = {}
    for key, rel in paths(region).items():
        path = bc.CHARTS_DIR / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(
                {"type": "FeatureCollection", "features": drawn[key]}, separators=(",", ":")
            ),
            encoding="utf-8",
        )
        points = sum(len(f["geometry"]["coordinates"]) for f in drawn[key])
        figures[key] = {"pieces": len(drawn[key]), "points": points, "bytes": path.stat().st_size}
        if log is not None:
            size = path.stat().st_size
            log.append(f"  {region} {key}: {len(drawn[key])} pieces, {points} points, {size:,} B")
    return figures


def crossings(
    region: str, spec: dict[str, Any], features: list[dict[str, Any]] | None = None
) -> list[tuple[float, float, int]]:
    """Where a drawn datum line crosses water the tiles join on both sides: (lat, lon,
    level) of every such chord. `features`: the lines to judge (the written file's when
    not given)."""
    if features is None:
        doc = json.loads((bc.CHARTS_DIR / paths(region)["datum"]).read_text(encoding="utf-8"))
        features = doc["features"]
    blocks = region_blocks(spec)
    wets = {id(block): open_water(block.values - HAIR_M) for block in blocks}
    out = []
    for f in features:
        c = np.array(f["geometry"]["coordinates"], dtype=float)
        if len(c) < 2:
            continue
        level = int((f.get("properties") or {}).get("level", 2))
        chords = np.stack([c[:-1], c[1:]], axis=1)
        mid = chords.mean(axis=1)
        # a line is judged on the grid it was traced from: level 2's block, or the level-3
        # block that holds the chord
        done = np.zeros(len(chords), dtype=bool)
        for block in blocks:
            if block.level != level:
                continue
            r, q, ok = block.index(mid[:, 1], mid[:, 0])
            sel = ok & ~done
            if not sel.any():
                continue
            done |= sel
            bad = crossing_mask(block, wets[id(block)], chords[sel])
            for x, y in mid[sel][bad]:
                out.append((round(float(y), 5), round(float(x), 5), block.level))
    return out


def meetings(features: list[dict[str, Any]]) -> list[tuple[float, float]]:
    """Where two drawn lines (or two parts of one, not neighbours) share a point or cross:
    (lat, lon) of each. A drawn coast that meets itself closes the water between."""
    return sorted({where for where, _ in _meetings(features)})


def _meetings(features: list[dict[str, Any]]) -> list[tuple[tuple[float, float], tuple[int, int]]]:
    """Each meeting's place and the two lines' indices."""
    segs: list[tuple[tuple[float, float], tuple[float, float]]] = []
    owner: list[tuple[int, int, int, bool]] = []
    for li, f in enumerate(features):
        c = [tuple(p) for p in f["geometry"]["coordinates"]]
        closed = len(c) > 2 and c[0] == c[-1]
        for k in range(len(c) - 1):
            segs.append((c[k], c[k + 1]))
            owner.append((li, k, len(c) - 1, closed))
    cell = 0.002
    grid: dict[tuple[int, int], list[int]] = {}
    for i, (a, b) in enumerate(segs):
        for gx in range(math.floor(min(a[0], b[0]) / cell), math.floor(max(a[0], b[0]) / cell) + 1):
            for gy in range(
                math.floor(min(a[1], b[1]) / cell), math.floor(max(a[1], b[1]) / cell) + 1
            ):
                grid.setdefault((gx, gy), []).append(i)

    def side(p: tuple[float, float], q: tuple[float, float], r: tuple[float, float]) -> float:
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    out: list[tuple[tuple[float, float], tuple[int, int]]] = []
    for ids in grid.values():
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                i, j = ids[x], ids[y]
                (li, ki, ni, ci), (lj, kj, _, _) = owner[i], owner[j]
                if li == lj and (abs(ki - kj) <= 1 or (ci and {ki, kj} == {0, ni - 1})):
                    continue
                p, q = segs[i]
                r, t = segs[j]
                shared = p in (r, t) or q in (r, t)
                cross = side(p, q, r) * side(p, q, t) < 0 and side(r, t, p) * side(r, t, q) < 0
                if shared or cross:
                    out.append(((round(p[1], 5), round(p[0], 5)), (li, lj)))
    return out


def _manifest() -> tuple[str, dict[str, Any]]:
    text = (bc.CHARTS_DIR / "manifest.yaml").read_text(encoding="utf-8")
    return bc.MANIFEST_HEAD, yaml.safe_load(text)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--region", action="append", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true", help="count the crossings, writing nothing")
    args = ap.parse_args(argv)
    head, manifest = _manifest()
    regions = (
        list(manifest["regions"]) if args.all or args.check and not args.region else args.region
    )
    if args.check:
        total = 0
        for region in regions:
            n = len(crossings(region, manifest["regions"][region]))
            total += n
            print(f"{region}: {n} chords of the datum's line cross water joined on both sides")
        print(f"every region: {total}")
        return 0 if total == 0 else 1
    log: list[str] = []
    for region in regions:
        spec = manifest["regions"][region]
        write_region(region, spec, log)
        for key, rel in paths(region).items():
            spec["coast" if key == "datum" else key] = rel
        print("\n".join(log[-3:]), flush=True)
    (bc.CHARTS_DIR / "manifest.yaml").write_text(
        head + yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True, width=100),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
