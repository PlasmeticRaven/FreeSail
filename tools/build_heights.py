"""The land's heights for the view (package 147): a layer of their own beside the chart's
depth tiles, from the land's height model (Copernicus DEM GLO-30 Public), cut to the chart's
own land and written so that nothing the game sails by changes.

The method is docs/design/Method-Coastline-Heights.md as the owner (V-g38) and the lead
(nudges 165 and 166; the rulings of 2026-12-11 on package 147's step 0) have ruled it:

- **The chart is the basis.** A cell or point is held only where the chart's own tiles have
  land above the highest tide there. Where the chart has sea the model is not used. Where
  the chart has land the model reads at or under the tide, the height is the floor: the
  highest tide and a decimetre (judgement, so marked in the report).
- **Never in the depth tiles.** Within a cell of the shore the depth lookup is bilinear
  between cell centres, so a land cell's height enters the water's depth beside it (step
  0's measure: a track's least at Setubal from 1.13 m to -2.56 m). The layer is read by
  `Chart.land_height_at` alone.
- **Two grids** (`freesail.world.chart.HEIGHT_LAYERS`): "2", the level-2 cells (3"), each the
  mean of the model's surface at nine points within the cell; "1s", the model's own samples
  on whole arc-seconds, over a port's piece (the lead's ruling: at Cartagena it is a third of
  a 0.5" layer's bytes and reads the model's surface to 0.02 m in the mean).
- **The datum.** The model stands above the EGM2008 geoid, near mean sea level. Each value
  is raised by the tide's mean level above the chart's datum there (`mean_level_grid`, the
  raise the build gives GEBCO's land).
- **Modern works by place** (`data/charts/works/<region>.yaml`): within a box the ground
  under the works, the 20th percentile of the model's samples within 150 m, where it stands
  lower than the sample; each listed old beside new.
- **Uint16 decimetres,** 0 to 6,553.5 m, so no real mountain is clipped.

Run from the repository root, where the model's tiles are cached (never committed):

    python tools/build_heights.py --piece cartagena --cache ~/.cache/freesail/glo30 [--fetch]

It writes the layer's tiles, the manifest's entries (the region's `heights`, the source's
fetches, the attribution) and prints the build's report: the pins, the shore's
disagreement, the features' heights against the model's, the works and the floor.
"""

from __future__ import annotations

import argparse
import hashlib
import math
import sys
import urllib.request
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import build_charts  # noqa: E402
import dem_reader  # noqa: E402

from freesail.world.chart import (  # noqa: E402
    HEIGHT_LAYERS,
    HEIGHT_TILE_CELLS,
    HEIGHT_UNIT_M,
    Chart,
    Tile,
    load_manifest,
)
from freesail.world.geo import Position  # noqa: E402

CHARTS_DIR = ROOT / "data" / "charts"
SOURCE_ID = "copernicus_dem_glo30"

# The pieces built, each its region, its box and the model's tiles under it. A piece is a
# port's tier 1 (the method's 2.1: the harbour patch and at least three miles about the
# port's points), held at the model's own 1" and on level 2's grid.
PIECES: dict[str, dict[str, Any]] = {
    "cartagena": {
        "region": "mediterranean-west",
        # the pilot's box (the method's 1.1): the Cabeço de Roldán to the isle of
        # Escombrera; the chart's harbour patch for Cartagena lies within it but for its
        # western hundredth of a degree
        "box": {"south": 37.54, "north": 37.62, "west": -1.06, "east": -0.92},
        "tiles": [
            "Copernicus_DSM_COG_10_N37_00_W002_00_DEM",
            "Copernicus_DSM_COG_10_N37_00_W001_00_DEM",
        ],
    },
}

# The highest tide the game's water reaches, as a bound: the mean level and the sum of the
# constituents' amplitudes, and a tenth more for the nodal factors (judgement).
HIGHEST_TIDE_MARGIN = 1.1
# The floor of a held cell above that tide, in decimetres: one (judgement).
FLOOR_DM = 1
# The modern works' ground: the 20th percentile of the samples within 150 m (the lead's
# ruling of 2026-12-11, D).
WORKS_QUANTILE = 0.2
WORKS_RADIUS_M = 150.0
# A feature's height against the model's: contradicted where they differ by more than a
# tenth of the feature's height or 5 m, whichever is the greater (the lead's ruling of
# 2026-12-11, holding rule 5.5's question for the owner); the model's figure the highest
# sample within 300 m of the feature's point (judgement: a point names a hill and may stand
# off its top, as the method's 1.8 found).
CONTRADICTED_FRACTION = 0.1
CONTRADICTED_M = 5.0
FEATURE_RADIUS_M = 300.0
M_PER_DEG = 111_120.0
# Seen from the water (the lead's ruling C, as step 0 proposed it; each choice a judgement):
# eyes on the chart's water on two rings, 0.4 to 1.4 km and 7.5 to 8.5 km off its shore, one
# every 2 km along it, at a masthead's 20 m; rays every half degree out to 20 miles (the
# ruling: to the greatest visibility the game serves where a region has land above 1,000 m,
# which Cartagena's piece has not); the earth's curve less the navigator's refraction; the
# ground of each level-2 cell its highest sample. A cell is seen if its top stands above every
# nearer sample on some ray; the seen cells and one cell about them are held, and the rest of
# the land is land with no height built (the chart's reader answers it so, never with the
# depth tiles' fill: the lead's ruling of 2026-12-11, 16:16).
SEEN_RINGS_M = ((400.0, 1400.0), (7500.0, 8500.0))
SEEN_EYE_SPACING_M = 2000.0
SEEN_EYE_M = 20.0
SEEN_RAY_DEG = 0.5
SEEN_REACH_NM = 20.0
HIGH_LAND_M = 1000.0
SEEN_REFRACTION = 0.13
EARTH_RADIUS_M = 6_371_000.0
SEEN_MARGIN_CELLS = 1
# Land not seen was left to the depth tiles' fill when this was built; where that fill stands
# more than this over the model's ground it would raise a hill the model has not (the town's
# low ground behind the arsenal: the fill 27 m, the model 7 m), so that land is held too
# (judgement). Since the lead's ruling of 2026-12-11, 16:16, the reader never serves the fill,
# and this rule holds the model where the view would otherwise draw its own stand-in.
FILL_OVER_MODEL_M = 5.0
# how far about a piece's box the eyes and the ground between them are taken
SEEN_EXTENT_DEG = 0.12


# ---------------------------------------------------------------------------
# The fetch
# ---------------------------------------------------------------------------


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetched_records(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The model's tiles the manifest records, by file name."""
    src = (manifest.get("sources") or {}).get(SOURCE_ID) or {}
    return {str(f["file"]): f for f in src.get("fetched") or []}


def fetch_tiles(
    names: list[str], cache: Path, manifest: dict[str, Any], fetch: bool, log: list[str]
) -> list[dict[str, Any]]:
    """Each named tile from the cache, fetched first where allowed and absent, checked
    against the manifest's bytes and SHA-256 where it records the tile; its record."""
    cache.mkdir(parents=True, exist_ok=True)
    known = fetched_records(manifest)
    out = []
    for name in names:
        path = cache / f"{name}.tif"
        if not path.exists():
            if not fetch:
                raise SystemExit(f"{path} is not in the cache; run with --fetch")
            url = dem_reader.tile_url(name)
            tmp = path.with_suffix(".part")
            with urllib.request.urlopen(url, timeout=600) as r, open(tmp, "wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            tmp.rename(path)
            log.append(f"fetched {url}")
        rec = {
            "url": dem_reader.tile_url(name),
            "retrieved": known.get(f"{name}.tif", {}).get("retrieved") or date.today().isoformat(),
            "sha256": sha256_of(path),
            "bytes": path.stat().st_size,
            "file": f"{name}.tif",
        }
        k = known.get(f"{name}.tif")
        if k and (k["sha256"] != rec["sha256"] or int(k["bytes"]) != rec["bytes"]):
            raise SystemExit(
                f"{path}: {rec['bytes']} bytes, SHA-256 {rec['sha256']}; the manifest records "
                f"{k['bytes']} and {k['sha256']}"
            )
        out.append(rec)
    return out


# ---------------------------------------------------------------------------
# The ground: the model's samples over a box, the works taken out
# ---------------------------------------------------------------------------


@dataclass
class Ground:
    """The model's 1" samples over a box and a margin, rows south to north on whole
    arc-seconds from `lat0`, columns west to east from `lon0`; `raw` as the model has them
    (the sea's absent tiles 0), `ground` with the works taken out."""

    lat0: int
    lon0: int
    raw: np.ndarray
    ground: np.ndarray

    def sample(self, lat_sec: np.ndarray, lon_sec: np.ndarray, which: str = "ground") -> np.ndarray:
        """Bilinear between the samples, in arc-seconds."""
        a = self.ground if which == "ground" else self.raw
        fr = np.asarray(lat_sec, float) - self.lat0
        fc = np.asarray(lon_sec, float) - self.lon0
        r0 = np.clip(np.floor(fr).astype(int), 0, a.shape[0] - 2)
        c0 = np.clip(np.floor(fc).astype(int), 0, a.shape[1] - 2)
        wr, wc = fr - r0, fc - c0
        return (
            a[r0, c0] * (1 - wr) * (1 - wc)
            + a[r0, c0 + 1] * (1 - wr) * wc
            + a[r0 + 1, c0] * wr * (1 - wc)
            + a[r0 + 1, c0 + 1] * wr * wc
        )


def load_works(region: str, root: Path = CHARTS_DIR) -> list[dict[str, Any]]:
    path = root / "works" / f"{region}.yaml"
    if not path.exists():
        return []
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    works = list(doc.get("works") or [])
    sides = {"south", "north", "west", "east"}
    for w in works:
        b = w.get("box") or {}
        if not (w.get("id") and w.get("reason") and sides <= set(b)):
            raise SystemExit(f"{path}: a work needs an id, a reason and a box: {w}")
        for x in w.get("except") or []:
            if not (x.get("name") and sides <= set(x.get("box") or {})):
                raise SystemExit(f"{path}: an exception in {w['id']} needs a name and a box: {x}")
    return works


def _in_box(la: np.ndarray, lo: np.ndarray, b: dict[str, float]) -> np.ndarray:
    return (
        (la >= b["south"] * 3600)
        & (la <= b["north"] * 3600)
        & (lo >= b["west"] * 3600)
        & (lo <= b["east"] * 3600)
    )


def build_ground(
    mosaic: dem_reader.DemMosaic, box: dict[str, float], works: list[dict[str, Any]]
) -> tuple[Ground, list[dict[str, Any]]]:
    margin = 12
    lat0 = math.floor(box["south"] * 3600) - margin
    lat1 = math.ceil(box["north"] * 3600) + margin
    lon0 = math.floor(box["west"] * 3600) - margin
    lon1 = math.ceil(box["east"] * 3600) + margin
    la, lo = np.meshgrid(np.arange(lat0, lat1 + 1), np.arange(lon0, lon1 + 1), indexing="ij")
    raw = mosaic.at(la, lo)
    ground = raw.copy()
    changed: list[dict[str, Any]] = []
    for w in works:
        b = w["box"]
        sel = _in_box(la, lo, b)
        # within a work's box the natural ground it names (a hill the town is built over)
        # keeps the model's surface
        for x in w.get("except") or []:
            sel &= ~_in_box(la, lo, x["box"])
        if not sel.any():
            continue
        coslat = math.cos(math.radians((b["south"] + b["north"]) / 2))
        rr = int(math.ceil(WORKS_RADIUS_M / (M_PER_DEG / 3600)))
        rc = int(math.ceil(WORKS_RADIUS_M / (M_PER_DEG / 3600 * coslat)))
        offs = [
            (i, j)
            for i in range(-rr, rr + 1)
            for j in range(-rc, rc + 1)
            if (i * M_PER_DEG / 3600) ** 2 + (j * M_PER_DEG / 3600 * coslat) ** 2
            <= WORKS_RADIUS_M**2
        ]
        rows, cols = np.nonzero(sel)
        for r, c in zip(rows, cols, strict=True):
            vals = [
                raw[r + i, c + j]
                for i, j in offs
                if 0 <= r + i < raw.shape[0] and 0 <= c + j < raw.shape[1]
            ]
            q = float(np.quantile(vals, WORKS_QUANTILE))
            if q < ground[r, c]:
                ground[r, c] = q
        lower = sel & (ground < raw)
        drop = raw[lower] - ground[lower]
        changed.append(
            {
                "id": w["id"],
                "samples": int(sel.sum()),
                "lowered": int(lower.sum()),
                "highest_before_m": round(float(raw[sel].max()), 1),
                "highest_after_m": round(float(ground[sel].max()), 1),
                "lowered_most_m": round(float(drop.max()), 1) if drop.size else 0.0,
                "lowered_mean_m": round(float(drop.mean()), 1) if drop.size else 0.0,
            }
        )
    return Ground(lat0, lon0, raw, ground), changed


# ---------------------------------------------------------------------------
# Seen from the water (the lead's ruling C)
# ---------------------------------------------------------------------------


@dataclass
class Seen:
    """Which level-2 cells (global rows and columns, centres on odd multiples of 1.5") of a
    piece's surroundings are seen from the water, the margin added; and the test's figures."""

    row0: int
    col0: int
    mask: np.ndarray
    figures: dict[str, Any]

    def at_cells(self, rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
        r, c = np.broadcast_arrays(np.asarray(rows) - self.row0, np.asarray(cols) - self.col0)
        ok = (r >= 0) & (r < self.mask.shape[0]) & (c >= 0) & (c < self.mask.shape[1])
        out = np.zeros(np.broadcast(r, c).shape, dtype=bool)
        out[ok] = self.mask[r[ok], c[ok]]
        return out


def seen_from_water(
    chart: Chart, mosaic: dem_reader.DemMosaic, ground: Ground, box: dict[str, float]
) -> Seen:
    """The level-2 cells of a box seen from the chart's water by the step-0 test: the land
    the chart has (above its datum), each cell's top the highest of the model's samples in it
    (the works taken out within the box), the water at 0."""
    ext = SEEN_EXTENT_DEG
    row0 = math.floor((box["south"] - ext + 90) * 1200)
    row1 = math.ceil((box["north"] + ext + 90) * 1200)
    col0 = math.floor((box["west"] - ext + 180) * 1200)
    col1 = math.ceil((box["east"] + ext + 180) * 1200)
    R, C = row1 - row0, col1 - col0
    clat = ((np.arange(row0, row1) + 0.5) * 3.0) - 90 * 3600  # arc-seconds
    clon = ((np.arange(col0, col1) + 0.5) * 3.0) - 180 * 3600
    land = np.zeros((R, C), dtype=bool)
    water = np.zeros((R, C), dtype=bool)
    for i in range(R):
        for j in range(C):
            e = chart.elevation_at(Position(clat[i] / 3600.0, clon[j] / 3600.0))
            if e is not None:
                land[i, j] = e > 0.0
                water[i, j] = e < 0.0
    LA, LO = np.meshgrid(clat, clon, indexing="ij")
    top = np.full((R, C), -np.inf)
    inside = _in_box(LA, LO, {k: v for k, v in box.items()})
    for di in (-1.0, 0.0, 1.0):
        for dj in (-1.0, 0.0, 1.0):
            v = mosaic.at(LA + di, LO + dj)
            # within the box the ground the layer holds (the works taken out)
            v = np.where(inside, ground.sample(LA + di, LO + dj), v)
            top = np.maximum(top, v)
    top = np.where(land, np.maximum(top, 0.0), 0.0)
    cy = 3.0 * M_PER_DEG / 3600.0
    cx = cy * math.cos(math.radians((box["south"] + box["north"]) / 2))
    dist = build_charts.distance_field(land, cy, cx)
    eyes: list[tuple[int, int]] = []
    step = max(1, int(round(SEEN_EYE_SPACING_M / cy)))
    for lo_m, hi_m in SEEN_RINGS_M:
        cand = water & (dist > lo_m) & (dist < hi_m)
        for i in range(0, R, step):
            for j in range(0, C, step):
                w = cand[i : i + step, j : j + step]
                if w.any():
                    a, q = np.argwhere(w)[0]
                    eyes.append((i + int(a), j + int(q)))
    high = bool((top > HIGH_LAND_M).any())
    reach_m = SEEN_REACH_NM * units_nm()
    ds = np.arange(min(cx, cy), reach_m, min(cx, cy))
    ang = np.radians(np.arange(0.0, 360.0, SEEN_RAY_DEG))
    drop = ds**2 * (1 - SEEN_REFRACTION) / (2 * EARTH_RADIUS_M)
    seen = np.zeros((R, C), dtype=bool)
    for i, j in eyes:
        yy = i + 0.5 + np.outer(np.cos(ang), ds) / cy
        xx = j + 0.5 + np.outer(np.sin(ang), ds) / cx
        ok = (yy >= 0) & (yy < R) & (xx >= 0) & (xx < C)
        yi = np.clip(yy.astype(int), 0, R - 1)
        xi = np.clip(xx.astype(int), 0, C - 1)
        h = np.where(ok, top[yi, xi], 0.0) - drop
        a = (h - SEEN_EYE_M) / ds
        prior = np.maximum.accumulate(
            np.concatenate([np.full((len(ang), 1), -np.inf), a[:, :-1]], axis=1), axis=1
        )
        vis = ok & (a >= prior) & land[yi, xi]
        seen[yi[vis], xi[vis]] = True
    grown = seen.copy()
    for _ in range(SEEN_MARGIN_CELLS):
        g = grown.copy()
        g[1:, :] |= grown[:-1, :]
        g[:-1, :] |= grown[1:, :]
        g[:, 1:] |= grown[:, :-1]
        g[:, :-1] |= grown[:, 1:]
        g[1:, 1:] |= grown[:-1, :-1]
        g[1:, :-1] |= grown[:-1, 1:]
        g[:-1, 1:] |= grown[1:, :-1]
        g[:-1, :-1] |= grown[1:, 1:]
        grown = g
    grown &= land
    in_box = inside & land
    figures = {
        "eyes": len(eyes),
        "eye_m": SEEN_EYE_M,
        "reach_nm": SEEN_REACH_NM,
        "land_above_1000_m": high,
        "box_land_cells": int(in_box.sum()),
        "box_seen_cells": int((seen & in_box).sum()),
        "box_held_cells": int((grown & in_box).sum()),
    }
    return Seen(row0, col0, grown, figures)


def units_nm() -> float:
    from freesail import units

    return float(units.NAUTICAL_MILE)


# ---------------------------------------------------------------------------
# The tide's levels: the raise and the highest tide
# ---------------------------------------------------------------------------


def highest_tide_grid(box: dict[str, float]) -> build_charts.Grid:
    """The highest tide the game's water reaches above the chart's datum over a box, on the
    raise's own grid: the mean level and the sum of the amplitudes, a tenth more."""
    from freesail.world import tide as world_tide

    tide = world_tide.load_tide(build_charts.TIDES_CONSTITUENTS)
    cell = build_charts.FILL_LEVEL_CELL_DEG
    south = math.floor(box["south"] / cell) * cell - cell
    west = math.floor(box["west"] / cell) * cell - cell
    rows = int(math.ceil((box["north"] - south) / cell)) + 2
    cols = int(math.ceil((box["east"] - west) / cell)) + 2
    values = np.zeros((rows, cols), dtype=np.float32)
    for r in range(rows):
        lat = south + (r + 0.5) * cell
        for c in range(cols):
            level, consts = tide.constants_at(Position(lat, west + (c + 0.5) * cell))
            values[r, c] = level + HIGHEST_TIDE_MARGIN * sum(a for a, _ in consts.values())
    return build_charts.Grid(south, west, cell, values)


def at_points(grid: build_charts.Grid, lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
    """A grid's value at each point (by rows of points sharing their latitudes)."""
    out = np.empty(lat.shape, dtype=float)
    for i in range(lat.shape[0]):
        out[i] = np.asarray(grid.sample(np.array([lat[i, 0]]), lon[i]), float)[0]
    return out


# ---------------------------------------------------------------------------
# The layers
# ---------------------------------------------------------------------------


def tile_name(key: str, ty: int, tx: int) -> str:
    step, _ = HEIGHT_LAYERS[key]
    span = step * HEIGHT_TILE_CELLS
    return f"{int(round(-90 * 3600 + ty * span))}_{int(round(-180 * 3600 + tx * span))}"


def save_layer_tile(path: Path, key: str, dm: np.ndarray, ty: int, tx: int) -> None:
    step, offset = HEIGHT_LAYERS[key]
    span = step * HEIGHT_TILE_CELLS
    diff = (np.diff(dm.astype(np.int32), axis=1, prepend=0) & 0xFFFF).astype(np.uint16)
    path.parent.mkdir(parents=True, exist_ok=True)
    build_charts.save_tile(
        path,
        heights_dm=diff,
        layer=np.str_(key),
        step_sec=np.float64(step),
        offset=np.float64(offset),
        south_sec=np.int64(round(-90 * 3600 + ty * span)),
        west_sec=np.int64(round(-180 * 3600 + tx * span)),
        unit_m=np.float64(HEIGHT_UNIT_M),
        datum=np.str_("lowest astronomical tide"),
    )


def held_values(
    land_m: np.ndarray, heights_m: np.ndarray, raise_m: np.ndarray, top_m: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The layer's decimetres where the chart's land stands above the highest tide (0
    elsewhere), the mask held, and the mask of those at the floor (judgement)."""
    held = land_m > top_m
    floor = np.ceil(top_m * 10.0) + FLOOR_DM
    value = np.rint((heights_m + raise_m) / HEIGHT_UNIT_M)
    at_floor = held & (value < floor)
    dm = np.where(held, np.maximum(value, floor), 0.0)
    if (dm > 65535).any():
        raise SystemExit("a height above 6,553.5 m: the layer cannot hold it")
    return dm.astype(np.uint16), held, at_floor


def build_piece(
    piece: str, cache: Path, fetch: bool, root: Path = CHARTS_DIR, out: Path | None = None
) -> dict[str, Any]:
    """Build a piece's layer from the chart under `root`, writing its tiles and the manifest
    under `out` (the tree's own charts when not given; a reader's scratch folder else, the
    manifest copied there first)."""
    spec = PIECES[piece]
    region, box = spec["region"], spec["box"]
    manifest = load_manifest(root)
    out = root if out is None else out
    if out != root:
        out.mkdir(parents=True, exist_ok=True)
        if not (out / "manifest.yaml").exists():
            (out / "manifest.yaml").write_text(
                (root / "manifest.yaml").read_text(encoding="utf-8"), encoding="utf-8"
            )
    log: list[str] = []
    records = fetch_tiles(spec["tiles"], cache, manifest, fetch, log)
    mosaic = dem_reader.DemMosaic.read([cache / r["file"] for r in records])
    works = load_works(region, root)
    ground, works_changed = build_ground(mosaic, box, works)
    chart = Chart(region, manifest, root)
    raise_grid = build_charts.mean_level_grid(box)
    top_grid = highest_tide_grid(box)
    report: dict[str, Any] = {"piece": piece, "region": region, "box": box, "log": log}
    report["works"] = works_changed
    seen = seen_from_water(chart, mosaic, ground, box)
    report["seen"] = seen.figures
    tiles_out: dict[str, list[dict[str, Any]]] = {"1s": [], "2": []}

    # "1s": the model's own samples on whole arc-seconds over the box; held where the
    # chart's finest level has land above the highest tide at the point
    lat_s = np.arange(math.ceil(box["south"] * 3600), math.floor(box["north"] * 3600) + 1)
    lon_s = np.arange(math.ceil(box["west"] * 3600), math.floor(box["east"] * 3600) + 1)
    LA, LO = np.meshgrid(lat_s, lon_s, indexing="ij")
    land = np.full(LA.shape, -1e9)
    for i in range(LA.shape[0]):
        for j in range(LA.shape[1]):
            e = chart.elevation_at(Position(LA[i, j] / 3600.0, LO[i, j] / 3600.0))
            if e is not None:
                land[i, j] = e
    h = ground.sample(LA, LO)
    raise_m = at_points(raise_grid, LA / 3600.0, LO / 3600.0)
    top_m = at_points(top_grid, LA / 3600.0, LO / 3600.0)
    # seen from the water: a point is held where its level-2 cell is seen (the margin in)
    seen_1s = seen.at_cells(
        np.floor((LA + 90 * 3600) / 3.0).astype(int), np.floor((LO + 180 * 3600) / 3.0).astype(int)
    )
    over = land - (h + raise_m) > FILL_OVER_MODEL_M
    keep_1s = seen_1s | over
    land_unseen = int(((land > top_m) & ~keep_1s).sum())
    fill_over = int(((land > top_m) & over & ~seen_1s).sum())
    land = np.where(keep_1s, land, -1e9)
    dm, held, at_floor = held_values(land, h, raise_m, top_m)
    report["1s"] = {
        "points": int(LA.size),
        "held": int(held.sum()),
        "land_unseen": land_unseen,
        "held_for_the_fill_over_the_model": fill_over,
        "at_floor": int(at_floor.sum()),
        "highest_m": round(float(dm.max()) * HEIGHT_UNIT_M, 1),
        "raise_m": [round(float(raise_m.min()), 2), round(float(raise_m.max()), 2)],
        "highest_tide_m": [round(float(top_m.min()), 2), round(float(top_m.max()), 2)],
    }
    n = HEIGHT_TILE_CELLS
    rows = lat_s + 90 * 3600  # global rows of "1s" (offset 0)
    cols = lon_s + 180 * 3600
    for ty in range(rows[0] // n, rows[-1] // n + 1):
        for tx in range(cols[0] // n, cols[-1] // n + 1):
            a = np.zeros((n, n), dtype=np.uint16)
            rsel = (rows // n) == ty
            csel = (cols // n) == tx
            if not rsel.any() or not csel.any():
                continue
            a[np.ix_(rows[rsel] % n, cols[csel] % n)] = dm[np.ix_(rsel, csel)]
            if not a.any():
                continue
            name = tile_name("1s", ty, tx)
            path = out / "heights" / "1s" / f"{name}.npz"
            save_layer_tile(path, "1s", a, ty, tx)
            tiles_out["1s"].append(_listed(path, name, ty, tx, "1s", int((a > 0).sum())))

    # "2": level 2's own cells whose centres lie in the box; held where the depth tile's
    # own cell has land above the highest tide; each the mean of the surface at nine points
    # within the cell
    region_tiles = {t["name"]: t for t in manifest["regions"][region]["tiles"]["2"]}
    figures2 = {
        "cells": 0,
        "held": 0,
        "land_unseen": 0,
        "held_for_the_fill_over_the_model": 0,
        "at_floor": 0,
        "highest_m": 0.0,
    }
    for name, t in sorted(region_tiles.items()):
        s0, w0 = int(t["south_sec"]), int(t["west_sec"])
        span = 3 * n
        if s0 > box["north"] * 3600 or s0 + span < box["south"] * 3600:
            continue
        if w0 > box["east"] * 3600 or w0 + span < box["west"] * 3600:
            continue
        tile = Tile.load(root / "tiles" / "2" / f"{name}.npz")
        clat = s0 + (np.arange(n) + 0.5) * 3.0
        clon = w0 + (np.arange(n) + 0.5) * 3.0
        rin = (clat >= box["south"] * 3600) & (clat <= box["north"] * 3600)
        cin = (clon >= box["west"] * 3600) & (clon <= box["east"] * 3600)
        if not rin.any() or not cin.any():
            continue
        CL, CO = np.meshgrid(clat[rin], clon[cin], indexing="ij")
        hm = sum(ground.sample(CL + i, CO + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9.0
        el = tile.elevation[np.ix_(rin, cin)]
        landm = np.where(el == tile.nodata, -1e9, el.astype(float) * tile.unit_m)
        rz = at_points(raise_grid, CL / 3600.0, CO / 3600.0)
        tp = at_points(top_grid, CL / 3600.0, CO / 3600.0)
        grow = (s0 + 90 * 3600) // 3 + np.nonzero(rin)[0]
        gcol = (w0 + 180 * 3600) // 3 + np.nonzero(cin)[0]
        seen2 = seen.at_cells(grow[:, None], gcol[None, :])
        over2 = landm - (hm + rz) > FILL_OVER_MODEL_M
        keep2 = seen2 | over2
        figures2["land_unseen"] += int(((landm > tp) & ~keep2).sum())
        figures2["held_for_the_fill_over_the_model"] += int(((landm > tp) & over2 & ~seen2).sum())
        landm = np.where(keep2, landm, -1e9)
        dm2, held2, floor2 = held_values(landm, hm, rz, tp)
        a = np.zeros((n, n), dtype=np.uint16)
        a[np.ix_(rin, cin)] = dm2
        figures2["cells"] += int(CL.size)
        figures2["held"] += int(held2.sum())
        figures2["at_floor"] += int(floor2.sum())
        figures2["highest_m"] = max(
            figures2["highest_m"], round(float(dm2.max()) * HEIGHT_UNIT_M, 1)
        )
        if not a.any():
            continue
        ty = (s0 + 90 * 3600) // span
        tx = (w0 + 180 * 3600) // span
        path = out / "heights" / "2" / f"{name}.npz"
        save_layer_tile(path, "2", a, ty, tx)
        tiles_out["2"].append(_listed(path, name, ty, tx, "2", int((a > 0).sum())))
    report["2"] = figures2
    report["figures"] = pins(chart, ground, box)
    report["features"] = features_against_model(chart, ground, box)
    write_manifest(out, region, piece, box, tiles_out, records, report)
    report["tiles"] = tiles_out
    return report


def _listed(path: Path, name: str, ty: int, tx: int, key: str, held: int) -> dict[str, Any]:
    step, _ = HEIGHT_LAYERS[key]
    span = step * HEIGHT_TILE_CELLS
    return {
        "name": name,
        "south_sec": int(round(-90 * 3600 + ty * span)),
        "west_sec": int(round(-180 * 3600 + tx * span)),
        "held": held,
        "bytes": path.stat().st_size,
        "sha256": sha256_of(path),
    }


# ---------------------------------------------------------------------------
# The build's figures: the pins, the shore, the features
# ---------------------------------------------------------------------------


def pins(chart: Chart, ground: Ground, box: dict[str, float]) -> dict[str, Any]:
    """The method's Part 3, step 9 figures, on both grids, by the model as it is (the
    works not taken out, no raise): the pilot's grid (cell centres on whole multiples of
    3"), each land cell the mean of the nine samples about it, rounded half up and never
    below 0; and the chart's level-2 grid (centres on odd multiples of 1.5"), each the mean
    of the surface at nine points within the cell. The shore's disagreement: a cell the
    chart calls land (`depth_at` at its centre at or under 0) against the model's surface
    above 0 there."""
    out: dict[str, Any] = {}
    for grid, first, step in (("pilot", 0.0, 3.0), ("chart", 1.5, 3.0)):
        r0 = math.ceil((box["south"] * 3600 - first) / step)
        r1 = math.floor((box["north"] * 3600 - first) / step)
        c0 = math.ceil((box["west"] * 3600 - first) / step)
        c1 = math.floor((box["east"] * 3600 - first) / step)
        la = first + np.arange(r0, r1 + 1) * step
        lo = first + np.arange(c0, c1 + 1) * step
        LA, LO = np.meshgrid(la, lo, indexing="ij")
        if grid == "pilot":
            mean = (
                sum(ground.sample(LA + i, LO + j, "raw") for i in (-1, 0, 1) for j in (-1, 0, 1))
                / 9.0
            )
        else:
            mean = (
                sum(ground.sample(LA + i, LO + j, "raw") for i in (-1, 0, 1) for j in (-1, 0, 1))
                / 9.0
            )
        centre = ground.sample(LA, LO, "raw")
        land = np.zeros(LA.shape, bool)
        for i in range(LA.shape[0]):
            for j in range(LA.shape[1]):
                d = chart.depth_at(Position(LA[i, j] / 3600.0, LO[i, j] / 3600.0))
                land[i, j] = d is not None and d <= 0
        heights = np.where(land, np.maximum(np.floor(mean + 0.5), 0), -1)
        model_land = centre > 0
        out[grid] = {
            "cells": int(LA.size),
            "land": int(land.sum()),
            "highest_m": int(heights.max())
            if grid == "pilot"
            else round(float(mean[land].max()), 1),
            "disagree": int((model_land != land).sum()),
            "chart_sea_model_land": int((model_land & ~land).sum()),
            "chart_land_model_sea": int((~model_land & land).sum()),
        }
    return out


def _highest_within(ground: Ground, lat: float, lon: float, radius_m: float) -> tuple[float, float]:
    coslat = math.cos(math.radians(lat))
    dr = radius_m / (M_PER_DEG / 3600)
    dc = radius_m / (M_PER_DEG / 3600 * coslat)
    la = np.arange(math.floor(lat * 3600 - dr), math.ceil(lat * 3600 + dr) + 1)
    lo = np.arange(math.floor(lon * 3600 - dc), math.ceil(lon * 3600 + dc) + 1)
    LA, LO = np.meshgrid(la, lo, indexing="ij")
    d = np.hypot((LA / 3600 - lat) * M_PER_DEG, (LO / 3600 - lon) * M_PER_DEG * coslat)
    v = np.where(d <= radius_m, ground.sample(LA, LO, "raw"), -np.inf)
    k = int(np.argmax(v))
    return float(v.flat[k]), float(d.flat[k])


def features_against_model(
    chart: Chart, ground: Ground, box: dict[str, float]
) -> list[dict[str, Any]]:
    """Every feature in the box with a height, against the model's highest within 100 m,
    300 m and 1 km of its point; contradicted by the lead's rule (the 300 m reading).
    Nothing in the features file is changed."""
    fixes: dict[str, str] = {}
    for r in chart.regions:
        doc = yaml.safe_load(
            (chart.root / chart.region_specs[r]["features"]).read_text(encoding="utf-8")
        )
        for d in (doc or {}).get("features") or []:
            fixes[str(d.get("id"))] = str(d.get("fix") or "")
    out = []
    for f in sorted(chart.features.values(), key=lambda f: f.id):
        # a height above the water: an anchorage's 0, a rock's at the datum, are not land
        if not f.height_m or float(f.height_m) <= 0.0:
            continue
        if not (box["south"] <= f.lat_deg <= box["north"]):
            continue
        if not (box["west"] <= f.lon_deg <= box["east"]):
            continue
        readings = {
            r: _highest_within(ground, f.lat_deg, f.lon_deg, r) for r in (100.0, 300.0, 1000.0)
        }
        model = readings[FEATURE_RADIUS_M][0]
        bound = max(CONTRADICTED_FRACTION * float(f.height_m), CONTRADICTED_M)
        # judged where the file's own `fix` says the height is judgement or from memory
        fix = fixes.get(f.id, "").lower()
        judged = "height judgement" in fix or "height from memory" in fix
        out.append(
            {
                "id": f.id,
                "kind": f.kind,
                "lat": f.lat_deg,
                "lon": f.lon_deg,
                "height_m": float(f.height_m),
                "model_m": {f"{int(r)}": [round(v), round(d)] for r, (v, d) in readings.items()},
                "contradicted": abs(float(f.height_m) - model) > bound,
                "judged": judged,
            }
        )
    return out


# ---------------------------------------------------------------------------
# The manifest
# ---------------------------------------------------------------------------


def write_manifest(
    root: Path,
    region: str,
    piece: str,
    box: dict[str, float],
    tiles_out: dict[str, list[dict[str, Any]]],
    records: list[dict[str, Any]],
    report: dict[str, Any],
) -> None:
    """The region's `heights` (its pieces, their tiles by layer, the build's figures), the
    source's fetches and the attribution, in the manifest as the build writes it."""
    path = root / "manifest.yaml"
    text = path.read_text(encoding="utf-8")
    head = "".join(text.splitlines(keepends=True)[:3])
    manifest = yaml.safe_load(text)
    reg = manifest["regions"][region]
    heights = reg.get("heights") or {"source": SOURCE_ID, "pieces": {}, "tiles": {}}
    heights["pieces"][piece] = {
        "box": dict(box),
        "layers": sorted(k for k, v in tiles_out.items() if v),
        "figures": {
            "1s": report["1s"],
            "2": report["2"],
            "pins": report["figures"],
            "works": report["works"],
            "seen": report["seen"],
        },
    }
    for key in HEIGHT_LAYERS:
        if not tiles_out.get(key):
            continue
        listed = {t["name"]: t for t in heights["tiles"].get(key) or []}
        for t in tiles_out[key]:
            listed[t["name"]] = t
        heights["tiles"][key] = [listed[k] for k in sorted(listed)]
    heights["tiles"] = {k: heights["tiles"][k] for k in HEIGHT_LAYERS if k in heights["tiles"]}
    reg["heights"] = heights
    sources = manifest["sources"]
    spec = build_charts.SOURCES[SOURCE_ID]
    files = {r["file"] for r in records}
    carried = [
        f for f in (sources.get(SOURCE_ID) or {}).get("fetched") or [] if f["file"] not in files
    ]
    sources[SOURCE_ID] = {
        "name": spec["name"],
        "licence": spec["licence"],
        "licence_name": build_charts.ALLOWED_LICENCES[spec["licence"]],
        "licence_text": spec["licence_text"],
        "attribution": spec["attribution"],
        "datum": spec["datum"],
        "home": spec["home"],
        "used_for": spec["used_for"],
        "fetched": sorted(carried + records, key=lambda f: f["file"]),
        "status": "fetched",
    }
    manifest["attribution"] = build_charts.attribution_text()
    path.write_text(
        head + yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True, width=100),
        encoding="utf-8",
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--piece", required=True, choices=sorted(PIECES))
    ap.add_argument(
        "--cache", type=Path, required=True, help="the model's tiles, outside the repository"
    )
    ap.add_argument("--fetch", action="store_true", help="fetch the tiles the cache lacks")
    ap.add_argument(
        "--out",
        type=Path,
        default=None,
        help="write the tiles and the manifest under this folder (a scratch rebuild; the "
        "tree's manifest is copied there first) in place of data/charts",
    )
    args = ap.parse_args(argv)
    out = args.out.expanduser().resolve() if args.out else None
    report = build_piece(args.piece, args.cache.expanduser(), args.fetch, out=out)
    print(yaml.safe_dump(report, sort_keys=False, allow_unicode=True, width=100))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
