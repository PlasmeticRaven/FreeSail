"""The marks' ground (package 147, step 2b-i): the level-3 cells of a region that the chart's
depth tiles hold as water and that were ground in the period, derived once from the land
model by the lead's rules and written as data for the depth build to apply
(`data/charts/ground/<region>.yaml`; `tools/build_charts.py`, `load_ground` and
`apply_ground`).

Two kinds, each named in the file with its rule's terms:

- A BODY holding a mark of the period (`bodies`): the cells the chart holds under the world's
  highest tide where the model's ground (works out, raised by the mean level to the chart's
  datum, as the heights layer holds it) stands a metre or more over that tide (its water by
  the surface; its land standing under the tide, a castle's own site at half a metre, by the
  ground opened as a trim's is, so that no town's roofs on low land are taken), joined to
  the mark's point by such cells (eight ways), taken whole or clipped at a meridian or a
  parallel the lead rules. A patch's own sea polygons (made ground returned to water by its
  source) are no part of a body.
- A TRIM of a patch's sea or depth polygon drawn over old high ground (`trims`): the
  polygon's cells of water where the model's ground, opened by a disk of 45 m (a grey
  opening: anything narrower than about 90 m, a shed, crane, ship, pier or bridge, does not
  survive it), stands five metres or more over the highest tide AND is joined (four ways,
  through such cells) to such ground outside the polygon: the hillside going on, not a roof
  standing alone on made ground (the lead's ruling of 2026-12-17, 21:24).

A cell of either kind becomes land at the highest tide and a decimetre (the build's floor,
rule 4): the heights layer then holds its ground; the depth tiles never hold the model's
height. The cells are written as runs of global level-3 cells (`[row, first column, last
column]`, 0.5" cells counted from 90 S and 180 W), so that the build needs no land model.
Deriving them again reads the cells already listed as water, as they were before them.

    python tools/marks_ground.py --region channel-west --cache <the model's tiles>
"""

from __future__ import annotations

import argparse
import math
import sys
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import build_charts as bc  # noqa: E402
import build_heights as bh  # noqa: E402
import dem_reader  # noqa: E402

from freesail.world.chart import Tile  # noqa: E402

LEVEL = 3
CELL_SEC = 0.5
# a body: the model's ground this far or more over the highest tide
BODY_OVER_TIDE_M = 1.0
# a trim: the opened ground this far or more over the highest tide, the opening's radius
TRIM_OVER_TIDE_M = 5.0
TRIM_OPENING_M = 45.0
# a trim's ground is joined to high ground outside the polygon within this many cells of it
TRIM_PAD_CELLS = 200
# a body is found from the mark's point within this many cells of it
SEED_REACH_CELLS = 4
# the build's floor for a new land cell: the highest tide and a decimetre (rule 4)
FLOOR_OVER_TIDE_M = 0.1


def ground_path(region: str) -> Path:
    return bc.CHARTS_DIR / "ground" / f"{region}.yaml"


def runs_of(mask: np.ndarray, row0: int, col0: int) -> list[list[int]]:
    """A mask's cells as runs [global row, first column, last column], row by row."""
    out: list[list[int]] = []
    for i in np.nonzero(mask.any(axis=1))[0]:
        cols = np.nonzero(mask[i])[0]
        breaks = np.nonzero(np.diff(cols) > 1)[0]
        starts = np.concatenate([[cols[0]], cols[breaks + 1]])
        ends = np.concatenate([cols[breaks], [cols[-1]]])
        out.extend(
            [
                [int(row0 + i), int(col0 + a), int(col0 + b)]
                for a, b in zip(starts, ends, strict=True)
            ]
        )
    return out


def cells_of(runs: list[list[int]]) -> int:
    return sum(b - a + 1 for _, a, b in runs)


def _flood(mask: np.ndarray, seeds: np.ndarray, eight: bool) -> np.ndarray:
    """The cells of `mask` joined to the seed cells (a boolean array of the same shape)."""
    out = seeds & mask
    q = deque(zip(*np.nonzero(out), strict=True))
    steps = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if eight:
        steps += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    rows, cols = mask.shape
    while q:
        i, j = q.popleft()
        for di, dj in steps:
            u, v = i + di, j + dj
            if 0 <= u < rows and 0 <= v < cols and mask[u, v] and not out[u, v]:
                out[u, v] = True
                q.append((u, v))
    return out


def _disk(radius_m: float, cell_ns_m: float, cell_ew_m: float) -> np.ndarray:
    rr, rc = int(math.ceil(radius_m / cell_ns_m)), int(math.ceil(radius_m / cell_ew_m))
    i, j = np.mgrid[-rr : rr + 1, -rc : rc + 1]
    return (i * cell_ns_m) ** 2 + (j * cell_ew_m) ** 2 <= radius_m**2


class Harbour:
    """A harbour patch's level-3 cells as the tiles hold them, the model's ground over them
    and the highest tide: all on the cells' own grid (rows south to north)."""

    def __init__(self, region: str, hid: str, spec: dict[str, Any], cache: Path, listed: set):
        tiles = [t for t in spec["tiles"]["3"] if t.get("harbour") == hid]
        span = bc.tile_span_sec(LEVEL)
        self.s0 = min(int(t["south_sec"]) for t in tiles)
        self.w0 = min(int(t["west_sec"]) for t in tiles)
        rows = int(round((max(int(t["south_sec"]) for t in tiles) - self.s0) / span) + 1) * bc.TILE
        cols = int(round((max(int(t["west_sec"]) for t in tiles) - self.w0) / span) + 1) * bc.TILE
        self.el = np.full((rows, cols), np.nan)
        for t in tiles:
            tile = Tile.load(bc.CHARTS_DIR / "tiles" / "3" / f"{t['name']}.npz")
            i = int(round((int(t["south_sec"]) - self.s0) / CELL_SEC))
            j = int(round((int(t["west_sec"]) - self.w0) / CELL_SEC))
            e = tile.elevation.astype(float) * tile.unit_m
            e[tile.elevation == tile.nodata] = np.nan
            self.el[i : i + bc.TILE, j : j + bc.TILE] = e
        self.row0 = int(round((self.s0 + 90 * 3600) / CELL_SEC))
        self.col0 = int(round((self.w0 + 180 * 3600) / CELL_SEC))
        self.listed = np.zeros((rows, cols), dtype=bool)
        for r, a, b in listed:
            i = r - self.row0
            if 0 <= i < rows:
                lo, hi = max(a - self.col0, 0), min(b - self.col0, cols - 1)
                if lo <= hi:
                    self.listed[i, lo : hi + 1] = True
        self.lat_sec = self.s0 + (np.arange(rows) + 0.5) * CELL_SEC
        self.lon_sec = self.w0 + (np.arange(cols) + 0.5) * CELL_SEC
        box = {
            "south": self.lat_sec[0] / 3600,
            "north": self.lat_sec[-1] / 3600,
            "west": self.lon_sec[0] / 3600,
            "east": self.lon_sec[-1] / 3600,
        }
        mosaic = dem_reader.DemMosaic.read(
            [cache / f"{n}.tif" for n in sorted(bh.tiles_met(box)) if (cache / f"{n}.tif").exists()]
        )
        g, _ = bh.build_ground(mosaic, box, bh.load_works(region))
        cl, co = np.meshgrid(self.lat_sec, self.lon_sec, indexing="ij")
        raise_m = bh.at_points(bc.mean_level_grid(box), cl / 3600, co / 3600)
        self.ground = g.sample(cl, co) + raise_m
        self.top = bh.at_points(bh.highest_tide_grid(box), cl / 3600, co / 3600)
        # a listed cell the tiles already hold at the ground's floor was the chart's water
        # under the tide before it (the derivation reads the chart as it stood before its ground)
        floor = np.rint((self.top + FLOOR_OVER_TIDE_M) * 10.0) / 10.0
        applied = self.listed & (np.abs(self.el - floor) <= 0.051)
        self.el[applied] = -0.1
        self.water = np.isfinite(self.el) & (self.el <= 0.0)
        self.cl, self.co = cl / 3600, co / 3600
        self.cell_ns = CELL_SEC * bc.M_PER_SEC_LAT
        self.cell_ew = self.cell_ns * math.cos(math.radians(float(self.cl.mean())))

    def cell(self, lat: float, lon: float) -> tuple[int, int]:
        return (
            int(math.floor((lat * 3600 - self.s0) / CELL_SEC)),
            int(math.floor((lon * 3600 - self.w0) / CELL_SEC)),
        )


def body(h: Harbour, entry: dict[str, Any], sea: np.ndarray) -> np.ndarray:
    """The mark's body: the chart's water where the model's surface stands a metre or more
    over the highest tide, joined (eight ways) to the mark's point (as ruled); and the
    chart's land standing under that tide, joined (eight ways, through such land) to the
    mark's point itself, where the ground opened by 45 m stands a metre over the tide: the
    castle's own site, which the chart holds at half a metre. Low land is never reached
    from the water, so a body does not run along the next shore (the Garrison's did, through
    Hugh Town to Peninnis, before this rule), and land joins no second body of water."""
    over = np.nan_to_num(h.ground - h.top, nan=-50.0)
    wet = h.water & (over >= BODY_OVER_TIDE_M) & ~sea
    low = np.isfinite(h.el) & (h.el > 0.0) & (h.el <= h.top) & ~sea
    i, j = h.cell(*entry["seed"])
    k = SEED_REACH_CELLS
    near = np.zeros(wet.shape, dtype=bool)
    near[max(i - k, 0) : i + k + 1, max(j - k, 0) : j + k + 1] = True
    if not (near & wet).any():
        raise SystemExit(f"{entry['id']}: no drowned water within {k} cells of its seed")
    got = _flood(wet, near & wet, eight=True)
    if low.any():
        ii, jj = np.nonzero(got | (near & low))
        p = TRIM_PAD_CELLS // 2
        sl = (
            slice(max(ii.min() - p, 0), ii.max() + p + 1),
            slice(max(jj.min() - p, 0), jj.max() + p + 1),
        )
        disk = _disk(TRIM_OPENING_M, h.cell_ns, h.cell_ew)
        opened = np.full(over.shape, -50.0)
        opened[sl] = bh._filter(bh._filter(over[sl], disk, np.min), disk, np.max)
        ok = low & (opened >= BODY_OVER_TIDE_M)
        got |= _flood(ok, near & ok, eight=True)
    clip = entry.get("clip") or {}
    if "west" in clip:
        got &= h.co >= clip["west"]
    if "east" in clip:
        got &= h.co <= clip["east"]
    if "south" in clip:
        got &= h.cl >= clip["south"]
    if "north" in clip:
        got &= h.cl <= clip["north"]
    return got


def trim(h: Harbour, polygon: np.ndarray) -> tuple[np.ndarray, int]:
    """The polygon's cells of old high ground, and the count of its high cells left water."""
    ins = bc.point_in_polygon(h.cl[:, 0], h.co[0], polygon)
    ii, jj = np.nonzero(ins)
    p = TRIM_PAD_CELLS
    sl = (
        slice(max(ii.min() - p, 0), ii.max() + p + 1),
        slice(max(jj.min() - p, 0), jj.max() + p + 1),
    )
    over = np.nan_to_num(h.ground[sl] - h.top[sl], nan=-50.0)
    disk = _disk(TRIM_OPENING_M, h.cell_ns, h.cell_ew)
    opened = bh._filter(bh._filter(over, disk, np.min), disk, np.max)
    high = opened >= TRIM_OVER_TIDE_M
    joined = _flood(high, high & ~ins[sl], eight=False)
    take = ins[sl] & h.water[sl] & joined
    left = int((ins[sl] & h.water[sl] & (over >= TRIM_OVER_TIDE_M) & ~take).sum())
    out = np.zeros(ins.shape, dtype=bool)
    out[sl] = take
    return out, left


def derive(region: str, cache: Path) -> dict[str, Any]:
    path = ground_path(region)
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    spec = yaml.safe_load((bc.CHARTS_DIR / "manifest.yaml").read_text(encoding="utf-8"))["regions"][
        region
    ]
    patches, _ = bc.load_overrides(region)
    listed = [
        r for e in (doc.get("bodies") or []) + (doc.get("trims") or []) for r in e.get("runs") or []
    ]
    harbours: dict[str, Harbour] = {}
    for entry in (doc.get("bodies") or []) + (doc.get("trims") or []):
        hid = entry["harbour"]
        if hid not in harbours:
            harbours[hid] = Harbour(region, hid, spec, cache, set(map(tuple, listed)))
        h = harbours[hid]
        sea = np.zeros(h.water.shape, dtype=bool)
        for p in patches:
            if p.kind == "sea":
                sea |= bc.point_in_polygon(h.cl[:, 0], h.co[0], p.polygon)
        if "seed" in entry:
            got = body(h, entry, sea)
            entry.pop("left_water", None)
        else:
            poly = next(p.polygon for p in patches if p.name == entry["polygon"])
            got, left = trim(h, poly)
            entry["left_water"] = left
        entry["runs"] = runs_of(got, h.row0, h.col0)
        entry["cells"] = cells_of(entry["runs"])
        over = (h.ground - h.top)[got]
        entry["highest_over_tide_m"] = round(float(over.max()), 1)
        over_m = entry["highest_over_tide_m"]
        print(f"  {entry['id']}: {entry['cells']} cells, to {over_m} m over the tide")
    return doc


def write(region: str, doc: dict[str, Any]) -> None:
    head = ground_path(region).read_text(encoding="utf-8").split("\n# ---\n")[0]
    body_text = yaml.safe_dump(
        {k: doc[k] for k in ("bodies", "trims") if k in doc},
        sort_keys=False,
        allow_unicode=True,
        width=100,
        default_flow_style=None,
    )
    ground_path(region).write_text(head + "\n# ---\n" + body_text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--region", required=True)
    ap.add_argument("--cache", type=Path, required=True, help="the land model's tiles")
    args = ap.parse_args(argv)
    write(args.region, derive(args.region, args.cache.expanduser()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
