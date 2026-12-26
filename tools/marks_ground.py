"""The marks' ground (package 147, step 2b-i): the level-3 cells of a region that the chart's
depth tiles hold as water and that were ground in the period, derived once from the land
model by the lead's rules and written as data for the depth build to apply
(`data/charts/ground/<region>.yaml`; `tools/build_charts.py`, `load_ground` and
`apply_ground`).

Four kinds of land, each named in the file with its rule's terms:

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

- An OUTLINE of the period's own (`outlines`): an island as its sheet draws it, every cell
  within, where later works have made ground about it and the model cannot tell the two apart
  (Île Longue; the lead's ruling of 2026-12-17, 21:54).

- A SHORE (`shores`): a harbour's high ground the chart holds under the highest tide, by a
  trim's own terms (five metres and more over that tide, opened by 45 m), wherever it stands
  (the lead's rule of 2026-12-17, 21:15: the high ground needs no sheet; ground lower than
  that is land only where a sheet the period drew shows it, and stays as it is).

And one that is water: a way's BED (`waters`), for each of the overrides' `ways`: the cells
the model has under the highest tide abreast of the way (`tools/build_charts.py`,
`apply_ways`). Water that a body, a trim or an outline would shut in goes with it (`shut_in`).

A cell of the first four becomes land at the highest tide and a decimetre (the build's floor,
rule 4): the heights layer then holds its ground; the depth tiles never hold the model's
height. The cells are written as runs of global level-3 cells (`[row, first column, last
column]`, 0.5" cells counted from 90 S and 180 W), so that the build needs no land model.
They are derived from the chart as it stands without them, always: a cell read from a chart that
holds them is land or water by an earlier derivation and not by its sources, and ground laid at
one tide table's height is not known again under another's (package 147, the second reading of
step 4). The manifest lists the ground a build laid, and the tool refuses a region that lists
any, or a tile that is not the manifest's. So a derivation is three steps:

    python tools/build_charts.py --region channel-west ... --no-ground
    python tools/marks_ground.py --region channel-west --cache <the model's tiles>
    python tools/build_charts.py --region channel-west ...

The chart without the ground is still cut to the file's `waters`, the ways' beds, which are the
land model's alone; so they are derived first, and where they are not the file's own the tool
writes them, and them alone, and asks for the first two steps again. The file so made is the
same whatever runs it held before.
"""

from __future__ import annotations

import argparse
import math
import sys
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
# the ground file's entries that are land, in the order they are derived and applied
GROUND_KINDS = bc.GROUND_KINDS
# a body: the model's ground this far or more over the highest tide
BODY_OVER_TIDE_M = 1.0
# a trim: the opened ground this far or more over the highest tide, the opening's radius
TRIM_OVER_TIDE_M = 5.0
TRIM_OPENING_M = 45.0
# a trim's ground is joined to high ground outside the polygon within this many cells of it
TRIM_PAD_CELLS = 200
# a body is found from the mark's point within this many cells of it
SEED_REACH_CELLS = 4
# how far about an islet's seed its level-2 tiles are taken
ISLET_REACH_DEG = 0.03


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
    """The cells of `mask` joined to any of `seeds` through it, four ways or eight: by the runs
    of each row, joined where they touch the row's before."""
    reach = 1 if eight else 0
    parent: list[int] = []

    def root(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    runs: list[tuple[int, int, int]] = []  # (row, first, past the last)
    before: list[tuple[int, int, int]] = []  # the last row's: (first, past the last, its run)
    for i in range(mask.shape[0]):
        edge = np.diff(np.concatenate(([0], mask[i].view(np.int8), [0])))
        now = []
        k = 0
        for a, b in zip(
            np.flatnonzero(edge == 1).tolist(), np.flatnonzero(edge == -1).tolist(), strict=True
        ):
            me = len(parent)
            parent.append(me)
            runs.append((i, a, b))
            while k < len(before) and before[k][1] + reach <= a:
                k += 1
            n = k
            while n < len(before) and before[n][0] < b + reach:
                one, two = root(before[n][2]), root(me)
                if one != two:
                    parent[max(one, two)] = min(one, two)
                n += 1
            now.append((a, b, me))
        before = now
    from_seeds = mask & seeds
    held = {root(n) for n, (i, a, b) in enumerate(runs) if from_seeds[i, a:b].any()}
    out = np.zeros(mask.shape, dtype=bool)
    for n, (i, a, b) in enumerate(runs):
        if root(n) in held:
            out[i, a:b] = True
    return out


def _disk(radius_m: float, cell_ns_m: float, cell_ew_m: float) -> np.ndarray:
    rr, rc = int(math.ceil(radius_m / cell_ns_m)), int(math.ceil(radius_m / cell_ew_m))
    i, j = np.mgrid[-rr : rr + 1, -rc : rc + 1]
    return (i * cell_ns_m) ** 2 + (j * cell_ew_m) ** 2 <= radius_m**2


def tiles_about(spec: dict[str, Any], entry: dict[str, Any]) -> list[dict[str, Any]]:
    """The level-2 tiles about an islet's seed (`ISLET_REACH_DEG` each way): what a body outside
    every harbour patch is sought in."""
    lat, lon = entry["seed"]
    span, r = bc.tile_span_sec(2) / 3600, ISLET_REACH_DEG
    return [
        t
        for t in spec["tiles"]["2"]
        if t["south_sec"] / 3600 - r <= lat <= t["south_sec"] / 3600 + span + r
        and t["west_sec"] / 3600 - r <= lon <= t["west_sec"] / 3600 + span + r
    ]


class Harbour:
    """A harbour patch's level-3 cells as the tiles hold them, the model's ground over them
    and the highest tide: all on the cells' own grid (rows south to north). Or, for an islet
    outside every patch, the level-2 cells about it."""

    def __init__(
        self,
        region: str,
        tiles: list[dict[str, Any]],
        spec: dict[str, Any],
        model: dem_reader.DemMosaic,
        level: int = LEVEL,
    ):
        if spec.get("ground"):
            raise SystemExit(
                f"{region}: the manifest's tiles hold the marks' ground; build them first with "
                "tools/build_charts.py --region ... --no-ground, then derive, then build"
            )
        self.cell_sec = cell_sec = float(bc.LEVELS[level]["cell_sec"])
        span = bc.tile_span_sec(level)
        self.s0 = min(int(t["south_sec"]) for t in tiles)
        self.w0 = min(int(t["west_sec"]) for t in tiles)
        rows = int(round((max(int(t["south_sec"]) for t in tiles) - self.s0) / span) + 1) * bc.TILE
        cols = int(round((max(int(t["west_sec"]) for t in tiles) - self.w0) / span) + 1) * bc.TILE
        self.el = np.full((rows, cols), np.nan)
        for t in bc.seal_kept(region, tiles, bc.CHARTS_DIR / "tiles" / str(level)):
            tile = Tile.load(bc.CHARTS_DIR / "tiles" / str(level) / f"{t['name']}.npz")
            i = int(round((int(t["south_sec"]) - self.s0) / cell_sec))
            j = int(round((int(t["west_sec"]) - self.w0) / cell_sec))
            e = tile.elevation.astype(float) * tile.unit_m
            e[tile.elevation == tile.nodata] = np.nan
            self.el[i : i + bc.TILE, j : j + bc.TILE] = e
        self.row0 = int(round((self.s0 + 90 * 3600) / cell_sec))
        self.col0 = int(round((self.w0 + 180 * 3600) / cell_sec))
        self.lat_sec = self.s0 + (np.arange(rows) + 0.5) * cell_sec
        self.lon_sec = self.w0 + (np.arange(cols) + 0.5) * cell_sec
        box = {
            "south": self.lat_sec[0] / 3600,
            "north": self.lat_sec[-1] / 3600,
            "west": self.lon_sec[0] / 3600,
            "east": self.lon_sec[-1] / 3600,
        }
        cl, co = np.meshgrid(self.lat_sec, self.lon_sec, indexing="ij")
        self.top = bh.at_points(bh.highest_tide_grid(box), cl / 3600, co / 3600)
        g, _ = bh.build_ground(model, box, bh.load_works(region))
        raise_m = bh.at_points(bc.mean_level_grid(box), cl / 3600, co / 3600)
        self.ground = g.sample(cl, co) + raise_m
        # the chart's water: what the tide covers at its half, the sea bed and the ground that
        # dries under the mean level. GEBCO's fill was raised by that level (step 4), and the
        # headlands it had drowned to the datum stand there now as drying ground
        self.water = np.isfinite(self.el) & (self.el <= raise_m)
        self.cl, self.co = cl / 3600, co / 3600
        self.cell_ns = cell_sec * bc.M_PER_SEC_LAT
        self.cell_ew = self.cell_ns * math.cos(math.radians(float(self.cl.mean())))

    def mask_of(self, runs: list[list[int]]) -> np.ndarray:
        """A list of runs as a mask over the harbour's cells."""
        out = np.zeros(self.el.shape, dtype=bool)
        for r, a, b in runs:
            i, lo, hi = r - self.row0, max(a - self.col0, 0), min(b - self.col0, out.shape[1] - 1)
            if 0 <= i < out.shape[0] and lo <= hi:
                out[i, lo : hi + 1] = True
        return out

    def cell(self, lat: float, lon: float) -> tuple[int, int]:
        return (
            int(math.floor((lat * 3600 - self.s0) / self.cell_sec)),
            int(math.floor((lon * 3600 - self.w0) / self.cell_sec)),
        )


def body(h: Harbour, entry: dict[str, Any], sea: np.ndarray) -> np.ndarray:
    """The mark's body: the chart's water where the model's surface stands a metre or more
    over the highest tide, joined (eight ways) to the mark's point (as ruled); and the
    chart's land standing under that tide, joined (eight ways, through such land) to the
    mark's point itself, where the ground opened by 45 m stands a metre over the tide: the
    castle's own site, which the chart holds at half a metre. Low land is never reached
    from the water, so a body does not run along the next shore (the Garrison's did, through
    Hugh Town to Peninnis, before this rule), and land joins no second body of water. On the
    3-second grid the disk of 45 m is less than a cell and opens nothing: a roof or a wood there
    would be taken for ground. It serves for an islet, and would not for a town's shore."""
    over = np.nan_to_num(h.ground - h.top, nan=-50.0)
    wet = h.water & (over >= BODY_OVER_TIDE_M) & ~sea
    low = np.isfinite(h.el) & ~h.water & (h.el <= h.top) & ~sea
    i, j = h.cell(*entry["seed"])
    k = SEED_REACH_CELLS
    near = np.zeros(wet.shape, dtype=bool)
    near[max(i - k, 0) : i + k + 1, max(j - k, 0) : j + k + 1] = True
    got = np.zeros(wet.shape, dtype=bool)
    if (near & wet).any():
        got = _flood(wet, near & wet, eight=True)
    if low.any() and (got | (near & low)).any():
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
        if (near & ok).any():
            got |= _flood(ok, near & ok, eight=True)
    if not got.any():
        raise SystemExit(f"{entry['id']}: no drowned ground within {k} cells of its seed")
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


def shut_in(h: Harbour, got: np.ndarray) -> np.ndarray:
    """The chart's water that `got` made land would shut in: joined (four ways) to the water at
    the harbour's edge before, and not after. No ship can reach it, and a trader was once
    placed in such a pool (carried fault 149); it is the mark's ground with the rest."""
    edge = np.zeros(got.shape, dtype=bool)
    edge[0], edge[-1], edge[:, 0], edge[:, -1] = True, True, True, True
    before = _flood(h.water, h.water & edge, eight=False)
    left = h.water & ~got
    return before & left & ~_flood(left, left & edge, eight=False)


def shore(h: Harbour, patched: np.ndarray) -> np.ndarray:
    """The harbour's high ground that its chart holds under the highest tide: where the model's
    ground, opened by a disk of 45 m, stands five metres or more over that tide, a headland, a
    cliff or an islet the sea bed's model of 115 m to a cell had smeared under water. Ground a
    sheet's patch covers is the patch's (`patched`; a trim gives back what it drew over)."""
    over = np.nan_to_num(h.ground - h.top, nan=-50.0)
    disk = _disk(TRIM_OPENING_M, h.cell_ns, h.cell_ew)
    opened = bh._filter(bh._filter(over, disk, np.min), disk, np.max)
    return np.isfinite(h.el) & (h.el <= h.top) & (opened >= TRIM_OVER_TIDE_M) & ~patched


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
    # to ground the CHART has as land, and not the model alone: a tall building on made ground runs
    # out past its polygon in the model, over the chart's water (2b-i's islet of nine cells)
    ashore = high & ~ins[sl] & np.isfinite(h.el[sl]) & ~h.water[sl]
    joined = _flood(high, ashore, eight=False)
    take = ins[sl] & h.water[sl] & joined
    left = int((ins[sl] & h.water[sl] & (over >= TRIM_OVER_TIDE_M) & ~take).sum())
    out = np.zeros(ins.shape, dtype=bool)
    out[sl] = take
    return out, left


def bed(h: Harbour, way: bc.Way) -> np.ndarray:
    """A way's own bed: the cells the land model has under the highest tide, abreast of the
    way's line and within `WAY_REACH_M` of it, joined (four ways) through such cells to the
    line. The chart may hold land there: GEBCO's cell is half a kilometre, and a river's narrows
    are under its hills."""
    lats, lons = h.cl[:, 0], h.co[0]
    pad = 1.2 * bc.WAY_REACH_M / (3600.0 * bc.M_PER_SEC_LAT)
    wide = pad / math.cos(math.radians(float(way.line[:, 0].mean())))
    out = np.zeros(h.water.shape, dtype=bool)
    sl = (
        slice(*np.searchsorted(lats, (way.line[:, 0].min() - pad, way.line[:, 0].max() + pad))),
        slice(*np.searchsorted(lons, (way.line[:, 1].min() - wide, way.line[:, 1].max() + wide))),
    )
    if out[sl].size == 0:
        return out  # the way lies outside the harbour's patch
    over = np.nan_to_num(h.ground[sl] - h.top[sl], nan=50.0)
    far, _along, abreast = bc.off_the_way(way.line, lats[sl[0]], lons[sl[1]])
    wet = (over < 0.0) & (far <= bc.WAY_REACH_M) & abreast
    out[sl] = _flood(wet, wet & (far <= h.cell_ns), eight=False)
    return out


def model_over(
    recs: list[dict[str, Any]], cache: Path, manifest: dict[str, Any], level: int = LEVEL
) -> dem_reader.DemMosaic:
    """The land model over a harbour patch, or over an islet's tiles, whole: every tile its
    cells and the build's reach meet is in the cache and is the manifest's (its bytes and
    SHA-256), or is one the heights' pieces name as open sea, which the bucket lacks. A tile
    passed over in silence would be read as sea and the ground with it."""
    span = bc.tile_span_sec(level)
    box = {
        "south": min(t["south_sec"] for t in recs) / 3600,
        "north": (max(t["south_sec"] for t in recs) + span) / 3600,
        "west": min(t["west_sec"] for t in recs) / 3600,
        "east": (max(t["west_sec"] for t in recs) + span) / 3600,
    }
    sea = {n for p in bh.PIECES.values() for n in p.get("sea") or []}
    names = sorted(bh.tiles_met(box) - sea)
    records = bh.fetch_tiles(names, cache, manifest, fetch=False, log=[])
    return dem_reader.DemMosaic.read([cache / r["file"] for r in records])


def derive(region: str, cache: Path) -> dict[str, Any]:
    path = ground_path(region)
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    manifest = yaml.safe_load((bc.CHARTS_DIR / "manifest.yaml").read_text(encoding="utf-8"))
    spec = manifest["regions"][region]
    patches, _ = bc.load_overrides(region)
    entries = [e for k in GROUND_KINDS for e in doc.get(k) or []]
    harbours: dict[str, Harbour] = {}
    held = {t.get("harbour") for t in spec["tiles"][str(LEVEL)]}

    def harbour(hid: str) -> Harbour:
        if hid not in harbours:
            tiles = [t for t in spec["tiles"][str(LEVEL)] if t.get("harbour") == hid]
            harbours[hid] = Harbour(region, tiles, spec, model_over(tiles, cache, manifest))
        return harbours[hid]

    waters: list[dict[str, Any]] = []
    for way in bc.load_ways(region):
        if way.override not in held:
            continue
        h = harbour(way.override)
        runs = runs_of(bed(h, way), h.row0, h.col0)
        if not runs:
            continue  # the way lies outside its harbour's patch
        waters.append(
            {"id": way.id, "harbour": way.override, "cells": cells_of(runs), "runs": runs}
        )
        print(f"  {way.id}: a bed of {cells_of(runs)} cells")
    if waters != (doc.get("waters") or []):
        doc["waters"] = waters
        write(region, doc)
        raise SystemExit(
            f"{region}: the ways' beds are not those the tiles were cut to; they are written, and "
            "nothing else: build again with --no-ground, and derive again"
        )
    for entry in entries:
        hid = entry.get("harbour")
        if int(entry.get("level", LEVEL)) == 2:
            about = tiles_about(spec, entry)
            h = Harbour(region, about, spec, model_over(about, cache, manifest, 2), 2)
        else:
            h = harbour(hid)
        sea = np.zeros(h.water.shape, dtype=bool)
        for p in patches:
            if p.kind == "sea":
                sea |= bc.point_in_polygon(h.cl[:, 0], h.co[0], p.polygon)
        patched = np.zeros(h.water.shape, dtype=bool)
        if entry in (doc.get("shores") or []):
            for p in patches:
                patched |= bc.point_in_polygon(h.cl[:, 0], h.co[0], p.polygon)
            for e in entries:
                if e.get("harbour") == hid and e is not entry:  # the marks' own, derived already
                    patched |= h.mask_of(e["runs"])
            got = shore(h, patched)
        elif "outline" in entry:
            # as the sheet draws it, high ground and low
            got = bc.point_in_polygon(h.cl[:, 0], h.co[0], np.array(entry["outline"], dtype=float))
        elif "seed" in entry:
            got = body(h, entry, sea)
            entry.pop("left_water", None)
        else:
            poly = next(p.polygon for p in patches if p.name == entry["polygon"])
            got, left = trim(h, poly)
            entry["left_water"] = left
        shut = shut_in(h, got)
        entry.pop("shut_in", None)
        if shut.any():
            entry["shut_in"] = int(shut.sum())
            got = got | shut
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
        {k: doc[k] for k in (*GROUND_KINDS, "waters") if k in doc},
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
