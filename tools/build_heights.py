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
  `Chart.land_height_at` and `Chart.land_heights_window` alone.
- **Two grids** (`freesail.world.chart.HEIGHT_LAYERS`): "2", the level-2 cells (3"), each the
  mean of the model's surface at nine points within the cell; "1s", the model's own samples
  on whole arc-seconds, over a port's piece (the lead's ruling: at Cartagena it is a third of
  a 0.5" layer's bytes and reads the model's surface to 0.02 m in the mean).
- **The datum.** The model stands above the EGM2008 geoid, near mean sea level. Each value
  is raised by the tide's mean level above the chart's datum there (`mean_level_grid`, the
  raise the build gives GEBCO's land).
- **Every land point of a port's piece** above the highest tide is held, on both layers (the
  lead's ruling of 2026-12-11, 19:46: no seen-from-the-water test in a port's piece).
- **Modern works by their own footprint** (`data/charts/works/<region>.yaml`): within an
  area where works stand, a sample is lowered only where the model itself shows a work there:
  a compact bump over the surface opened by a disk of 90 m, on ground of little relief. A
  plane or a concave flank is never lowered, nor a hill; the lowering is tapered at the area's
  edge. Each work is listed old beside new, with the greatest step it leaves.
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
import re
import sys
import urllib.error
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

# The pieces built, each its region, its box, the layers it holds and the model's tiles
# under it (only those the model has: a tile of open sea is absent from the bucket, and the
# mosaic reads its absence as the sea's 0). A port's piece is its tier 1 (the method's 2.1:
# the harbour patch and at least three miles about the port's points). A region's piece
# (package 147, step 2: the owner's word of 2026-12-12, every land point at full detail) is
# its bounds on level 2's grid, the ports' pieces holding "1s" within it.
_CW = "Copernicus_DSM_COG_10_N{:02d}_00_W{:03d}_00_DEM"


def _named(cells: str) -> list[str]:
    """The model's tiles named by their corners, "N48 W004 N50 W006": each the 1-degree
    tile whose south-west corner is that latitude and west longitude."""
    words = cells.split()
    return [
        _CW.format(int(a[1:]), int(b[1:])) for a, b in zip(words[::2], words[1::2], strict=True)
    ]


# Every piece names each of the model's tiles that its box and the build's reach
# (`REACH_SEC`) meet: under `tiles` those the model has, under `sea` those the bucket lacks
# (a tile of open sea is absent, and the mosaic reads its absence as the sea's 0). A tile met
# and named in neither is refused in words (the lead's list of 2026-12-17, 2: Falmouth's piece
# ran past its one tile to 4.90 W and was built flat at the floor there, and level 2's column
# at 3.0004 W read nought from the tiles never fetched).
PIECES: dict[str, dict[str, Any]] = {
    "cartagena": {
        "region": "mediterranean-west",
        # the pilot's box (the method's 1.1): the Cabeço de Roldán to the isle of
        # Escombrera; the chart's harbour patch for Cartagena lies within it but for its
        # western hundredth of a degree
        "box": {"south": 37.54, "north": 37.62, "west": -1.06, "east": -0.92},
        "layers": ("1s", "2"),
        "pins": True,
        "tiles": [
            "Copernicus_DSM_COG_10_N37_00_W002_00_DEM",
            "Copernicus_DSM_COG_10_N37_00_W001_00_DEM",
        ],
        "sea": [],
    },
    # channel-west (step 2): the region's bounds at level 2. Its reach meets thirty tiles:
    # eighteen of land, and twelve of open sea the bucket lacks (each confirmed absent by
    # its 404, 2026-12-17)
    "channel-west": {
        "region": "channel-west",
        "box": {"south": 48.0, "north": 51.0, "west": -7.0, "east": -3.0},
        "layers": ("2",),
        "tiles": _named(
            "N47 W003 N47 W004 N47 W005 N48 W003 N48 W004 N48 W005 N48 W006 N49 W003 "
            "N49 W006 N49 W007 N50 W003 N50 W004 N50 W005 N50 W006 N51 W003 N51 W004 "
            "N51 W005 N51 W006 N51 W008"
        ),
        "sea": _named(
            "N47 W006 N47 W007 N47 W008 N48 W007 N48 W008 N49 W004 N49 W005 N49 W008 "
            "N50 W007 N50 W008 N51 W007"
        ),
    },
    # its ports' pieces at 1", each from where the game is played (data/ports, data/
    # scenarios: the lead's ruling of 2026-12-12, 06:23, 3); a harbour patch's own box where
    # the port has one
    "falmouth": {
        "region": "channel-west",
        # the patch's box: the outer road, Carrick Road, St Just Pool and the Helford; it
        # runs east of 5 W to the Roseland and Gerrans Bay, so two tiles
        "box": {"south": 50.02, "north": 50.27, "west": -5.22, "east": -4.90},
        "layers": ("1s",),
        "tiles": _named("N50 W006 N50 W005"),
        "sea": [],
    },
    "plymouth": {
        "region": "channel-west",
        # the patch's box: the Sound, Cawsand Bay, the Hamoaze and the Cattewater
        "box": {"south": 50.28, "north": 50.42, "west": -4.28, "east": -4.05},
        "layers": ("1s",),
        "tiles": _named("N50 W005"),
        "sea": [],
    },
    "brest": {
        "region": "channel-west",
        # the patch's box: the road, the Goulet, Bertheaume and Camaret
        "box": {"south": 48.25, "north": 48.42, "west": -4.85, "east": -4.40},
        "layers": ("1s",),
        "tiles": _named("N48 W005"),
        "sea": [],
    },
    "st-marys": {
        "region": "channel-west",
        # the patch's box: St Mary's road and sound, Hugh Town, the islands about the road
        "box": {"south": 49.85, "north": 49.99, "west": -6.42, "east": -6.22},
        "layers": ("1s",),
        "tiles": _named("N49 W007"),
        # its reach passes 50 N, into a tile of open sea
        "sea": _named("N50 W007"),
    },
    "roscoff": {
        "region": "channel-west",
        # the patch's box for Roscoff and Batz's road, and the river of Morlaix to three
        # miles about its points (data/ports/morlaix.yaml, the lugger's scenario)
        "box": {"south": 48.55, "north": 48.76, "west": -4.07, "east": -3.78},
        "layers": ("1s",),
        "tiles": _named("N48 W005 N48 W004"),
        "sea": [],
    },
    "dartmouth": {
        "region": "channel-west",
        # no patch: Dartmouth's harbour and the Range, and Torbay with Brixham's road, each
        # port's points to three miles (data/ports/dartmouth.yaml, torbay.yaml)
        "box": {"south": 50.30, "north": 50.50, "west": -3.66, "east": -3.42},
        "layers": ("1s",),
        "tiles": _named("N50 W004"),
        "sea": [],
    },
}

# How far past its box a piece's build reads the model, in arc-seconds: the ground's
# margin (12"), a level-2 cell's nine points (1"), and a feature's 1 km reading (under a
# minute of longitude at 51 N); a minute, judgement
REACH_SEC = 60


def tiles_met(box: dict[str, float], reach_sec: float = REACH_SEC) -> set[str]:
    """The model's 1-degree tiles a box and the build's reach meet, by name."""
    r = reach_sec / 3600.0
    out = set()
    for lat in range(math.floor(box["south"] - r), math.floor(box["north"] + r) + 1):
        for lon in range(math.floor(box["west"] - r), math.floor(box["east"] + r) + 1):
            # the tile named N{lat} W{w} spans lat to lat + 1 and -w to -w + 1
            out.add(
                _CW.format(lat, -lon)
                if lon < 0
                else f"Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM"
            )
    return out


def check_tiles(piece: str, spec: dict[str, Any]) -> None:
    """Refuse, in words naming each, a tile the piece's box and reach meet that the piece
    names neither as the model's nor as sea."""
    named = set(spec["tiles"]) | set(spec.get("sea") or [])
    missing = sorted(tiles_met(spec["box"]) - named)
    if missing:
        raise SystemExit(
            f"the piece {piece}: its box and the build's reach ({REACH_SEC}\") meet the model's "
            f"tile(s) {', '.join(missing)}, which it names neither among its tiles nor as sea; "
            "a tile not read reads as the sea's 0 and would build the land there flat"
        )
    both = sorted(set(spec["tiles"]) & set(spec.get("sea") or []))
    if both:
        raise SystemExit(f"the piece {piece}: {', '.join(both)} named both as land and as sea")


# The highest tide the game's water reaches, as a bound: the mean level and the sum of the
# constituents' amplitudes, and a tenth more for the nodal factors (judgement).
HIGHEST_TIDE_MARGIN = 1.1
# The floor of a held cell above that tide, in decimetres: one (judgement).
FLOOR_DM = 1
# The modern works' ground (the lead's ruling of 2026-12-11, 19:46, A2: a work is taken out by
# its own footprint, never by a box laid over a hill; each figure a judgement). The surface
# the works stand on is the model opened by a disk of this radius (a grey-scale erosion and a
# dilation): a bump narrower than the disk is taken off, and a plane or a concave flank is
# left exactly as it was.
WORKS_OPENING_M = 90.0
# A sample's bump over that surface is taken off in full from the second figure and not at
# all under the first, in proportion between, so no step is cut at a bump's foot.
WORKS_BUMP_M = (1.0, 4.0)
# Only on ground of little relief: the range of the opened surface within this radius, in
# full under the first figure and not at all over the second. The tanks stand on the floor
# of a valley and the town on its plain; a ridge or a hill has the relief and keeps the
# model's surface, its crest too (an opening flattens a crest, so its slope is no test).
WORKS_RELIEF_RADIUS_M = 150.0
WORKS_RELIEF_M = (15.0, 30.0)
# And tapered over this many samples from the area's edge and from the natural ground a work
# names (`except`), so the edge is blended.
WORKS_TAPER_SAMPLES = 3
# The model's samples at or under this are its sea (the sea's tiles are absent, read 0), never
# the ground a work stands on
WORKS_SEA_M = 0.5
# A feature's height against the model's: contradicted where they differ by more than a
# tenth of the feature's height or 5 m, whichever is the greater (the lead's ruling of
# 2026-12-11, holding rule 5.5's question for the owner); the model's figure the highest
# sample within 300 m of the feature's point (judgement: a point names a hill and may stand
# off its top, as the method's 1.8 found).
CONTRADICTED_FRACTION = 0.1
CONTRADICTED_M = 5.0
FEATURE_RADIUS_M = 300.0
M_PER_DEG = 111_120.0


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
        b = w.get("area") or {}
        if not (w.get("id") and w.get("reason") and sides <= set(b)):
            raise SystemExit(f"{path}: a work needs an id, a reason and an area: {w}")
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


def _disk(radius_m: float, coslat: float) -> np.ndarray:
    """A disk of samples on the 1" grid, true where within `radius_m` of the centre."""
    dy, dx = M_PER_DEG / 3600, M_PER_DEG / 3600 * coslat
    rr, rc = int(math.ceil(radius_m / dy)), int(math.ceil(radius_m / dx))
    i, j = np.mgrid[-rr : rr + 1, -rc : rc + 1]
    return (i * dy) ** 2 + (j * dx) ** 2 <= radius_m**2


def _filter(a: np.ndarray, disk: np.ndarray, op: Any) -> np.ndarray:
    """The least (`np.min`) or greatest (`np.max`) of `a` over a disk about each sample,
    the edge padded with its own values."""
    rr, rc = disk.shape[0] // 2, disk.shape[1] // 2
    out = np.empty_like(a)
    p = np.pad(a, ((rr, rr), (rc, rc)), mode="edge")
    fill = np.inf if op is np.min else -np.inf
    for r in range(a.shape[0]):  # a row at a time, to bound the memory
        w = np.lib.stride_tricks.sliding_window_view(p[r : r + disk.shape[0]], disk.shape)[0]
        out[r] = op(np.where(disk, w, fill), axis=(-2, -1))
    return out


def _inner_depth(sel: np.ndarray, most: int) -> np.ndarray:
    """How many samples in from the edge of `sel` each sample lies (1 on its edge), to
    `most`; 0 outside."""
    d = np.zeros(sel.shape)
    cur = sel.copy()
    for k in range(1, most + 1):
        d[cur] = k
        p = np.pad(cur, 1, constant_values=False)
        cur = cur & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return d


def greatest_steps(a: np.ndarray, b: np.ndarray, sel: np.ndarray) -> tuple[float, float, float]:
    """Over every pair of neighbouring samples (north and east) with one in `sel`: the
    greatest step of `a`, of `b`, and the greatest step `b` has that `a` has not (|db| less
    |da|): what a work's taking out leaves that the model did not have."""
    sa = sb = si = 0.0
    for dr, dc in ((1, 0), (0, 1)):
        n0, n1 = a.shape[0] - dr, a.shape[1] - dc
        pair = sel[dr:, dc:] | sel[:n0, :n1]
        if not pair.any():
            continue
        da = np.abs(a[dr:, dc:] - a[:n0, :n1])[pair]
        db = np.abs(b[dr:, dc:] - b[:n0, :n1])[pair]
        sa, sb = max(sa, float(da.max())), max(sb, float(db.max()))
        si = max(si, float((db - da).max()))
    return sa, sb, si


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
    # only the works whose area meets the box and its margin (a region is built tile by
    # tile, and most of its tiles have none)
    works = [
        w
        for w in works
        if w["area"]["south"] * 3600 <= lat1
        and w["area"]["north"] * 3600 >= lat0
        and w["area"]["west"] * 3600 <= lon1
        and w["area"]["east"] * 3600 >= lon0
    ]
    if not works:
        return Ground(lat0, lon0, raw, ground), changed
    coslat = math.cos(math.radians((box["south"] + box["north"]) / 2))
    disk = _disk(WORKS_OPENING_M, coslat)
    # over the land's samples alone: the sea's (the model's 0, its absent tiles) would pull
    # the opened surface down to the water within a disk of the shore, and the shore's own
    # land would read as a bump
    land = raw > WORKS_SEA_M
    eroded = _filter(np.where(land, raw, np.inf), disk, np.min)
    opened = _filter(np.where(np.isfinite(eroded), eroded, -np.inf), disk, np.max)
    opened = np.where(land & np.isfinite(opened), opened, raw)
    bump = raw - opened
    near = _disk(WORKS_RELIEF_RADIUS_M, coslat)
    relief = _filter(opened, near, np.max) - _filter(opened, near, np.min)
    b0, b1 = WORKS_BUMP_M
    r0, r1 = WORKS_RELIEF_M
    weight = np.clip((bump - b0) / (b1 - b0), 0.0, 1.0) * np.clip(
        (r1 - relief) / (r1 - r0), 0.0, 1.0
    )
    for w in works:
        sel = _in_box(la, lo, w["area"])
        # the natural ground a work names (a hill the town is built over) keeps the model's
        # surface
        for x in w.get("except") or []:
            sel &= ~_in_box(la, lo, x["box"])
        if not sel.any():
            continue
        taper = _inner_depth(sel, WORKS_TAPER_SAMPLES) / WORKS_TAPER_SAMPLES
        lowered = np.where(sel, raw - weight * taper * np.maximum(bump, 0.0), raw)
        ground = np.minimum(ground, lowered)
        lower = sel & (ground < raw - 0.05)
        drop = raw[lower] - ground[lower]
        model_step, ground_step, left = greatest_steps(raw, ground, sel)
        changed.append(
            {
                "id": w["id"],
                "samples": int(sel.sum()),
                "lowered": int(lower.sum()),
                "highest_before_m": round(float(raw[sel].max()), 1),
                "highest_after_m": round(float(ground[sel].max()), 1),
                "lowered_most_m": round(float(drop.max()), 1) if drop.size else 0.0,
                "lowered_mean_m": round(float(drop.mean()), 1) if drop.size else 0.0,
                "lowered_on_relief_over_m": int((lower & (relief > r1)).sum()),
                "greatest_step_m": {
                    "model": round(model_step, 1),
                    "ground": round(ground_step, 1),
                    "left_by_the_taking_out": round(left, 1),
                },
            }
        )
    return Ground(lat0, lon0, raw, ground), changed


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


def confirm_sea(
    names: list[str],
    cache: Path,
    fetch: bool,
    log: list[str],
    region: str | None = None,
    root: Path = CHARTS_DIR,
) -> None:
    """A tile a piece names as sea is refused where the cache holds it (it is the model's,
    so land); with `fetch`, the bucket is asked and must answer that it has none (404);
    without it, the chart's own tiles must show the tile's square sea: some level of the
    chart holding `region` covers it whole, and no level holds land in it (the lead's list
    of 2026-12-17, 22:02, 4: Plymouth's own tile named as sea, a cache lacking it, was
    accepted offline and the land built flat)."""
    for name in names:
        if (cache / f"{name}.tif").exists():
            raise SystemExit(f"{name} is named as sea but the cache holds it: name it a tile")
        if fetch:
            try:
                with urllib.request.urlopen(dem_reader.tile_url(name), timeout=120):
                    pass
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    log.append(f"{name}: none in the bucket (404), sea")
                    continue
                raise
            raise SystemExit(f"{name} is named as sea but the bucket has it: name it a tile")
        log.append(f"{name}: {sea_by_chart(name, region, root)}")


def _square(name: str) -> tuple[int, int]:
    """A model tile's square, its south and west in whole degrees, from its name."""
    m = re.search(r"_([NS])(\d+)_00_([EW])(\d+)_00_", name)
    if m is None:
        raise SystemExit(f"{name}: not a model tile's name")
    south = int(m.group(2)) * (1 if m.group(1) == "N" else -1)
    west = int(m.group(4)) * (1 if m.group(3) == "E" else -1)
    return south, west


def sea_by_chart(name: str, region: str | None, root: Path = CHARTS_DIR) -> str:
    """Words for a tile named sea that the chart's own tiles show sea, or the refusal: the
    chart holding `region` (every chart where none is given) read over the tile's square at
    each of its levels; land at any level refuses, and so does a square no level covers
    whole."""
    south, west = _square(name)
    manifest = load_manifest(root)
    charts = [
        c
        for c, spec in (manifest.get("charts") or {}).items()
        if region is None or region in (spec.get("regions") or [])
    ] or ([region] if region else [])
    covered = False
    for cname in charts:
        chart = Chart(cname, without_heights(manifest), root)
        for lv in chart.levels:
            cells = 0
            per = int(round(3600 / lv.cell_sec))
            for tname in lv.paths:
                s, w = (int(x) for x in tname.split("_"))
                span = lv.span_sec
                if s >= (south + 1) * 3600 or s + span <= south * 3600:
                    continue
                if w >= (west + 1) * 3600 or w + span <= west * 3600:
                    continue
                tile = lv.tile(s, w)
                if tile is None:
                    continue
                lat = (s + (np.arange(lv.tile_cells) + 0.5) * lv.cell_sec) / 3600
                lon = (w + (np.arange(lv.tile_cells) + 0.5) * lv.cell_sec) / 3600
                inside = ((lat >= south) & (lat < south + 1))[:, None] & (
                    (lon >= west) & (lon < west + 1)
                )[None, :]
                known = inside & (tile.elevation != tile.nodata)
                cells += int(known.sum())
                if (known & (tile.elevation > 0)).any():
                    raise SystemExit(
                        f"{name} is named as sea but the chart's level {lv.level} holds land "
                        f"in its square: name it a tile, or fetch to ask the bucket"
                    )
            if cells >= per * per:
                covered = True
    if not covered:
        raise SystemExit(
            f"{name} is named as sea but no level of the chart covers its square whole: "
            "fetch to ask the bucket"
        )
    return "sea by the chart's own tiles over its square (no land at any level)"


def without_heights(manifest: dict[str, Any]) -> dict[str, Any]:
    """The manifest with no region's heights: this tool reads the chart's depth tiles alone, and
    the chart's load refuses a heights tile lost or half-written (package 147, step 4), which is
    what a rebuild is there to put right."""
    return {
        **manifest,
        "regions": {
            r: {k: v for k, v in spec.items() if k != "heights"}
            for r, spec in (manifest.get("regions") or {}).items()
        },
    }


def layer_tiles(key: str, box: dict[str, float]) -> set[str]:
    """The names of the layer's tiles a box meets: those holding a sample or a cell centre
    of the layer within the box."""
    step, offset = HEIGHT_LAYERS[key]
    n = HEIGHT_TILE_CELLS
    r0 = math.ceil((box["south"] + 90) * 3600 / step - offset - 1e-9)
    r1 = math.floor((box["north"] + 90) * 3600 / step - offset + 1e-9)
    c0 = math.ceil((box["west"] + 180) * 3600 / step - offset - 1e-9)
    c1 = math.floor((box["east"] + 180) * 3600 / step - offset + 1e-9)
    return {
        tile_name(key, ty, tx)
        for ty in range(r0 // n, r1 // n + 1)
        for tx in range(c0 // n, c1 // n + 1)
    }


def check_shared(piece: str, spec: dict[str, Any], manifest: dict[str, Any]) -> None:
    """Refuse a piece one of whose layer's tiles another piece built (in any region) also
    meets: the two would write the same file, and the last would serve the other's values."""
    for region, entry in manifest["regions"].items():
        for other, p in ((entry.get("heights") or {}).get("pieces") or {}).items():
            if other == piece:
                continue
            for key in set(p.get("layers") or []) & set(spec.get("layers") or ("1s", "2")):
                shared = layer_tiles(key, spec["box"]) & layer_tiles(key, p["box"])
                if shared:
                    raise SystemExit(
                        f"the piece {piece} and the piece {other} ({region}) would both write "
                        f"the layer {key}'s tile(s) {', '.join(sorted(shared))}"
                    )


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
    layers = tuple(spec.get("layers") or ("1s", "2"))
    check_tiles(piece, spec)
    check_shared(piece, spec, manifest)
    log: list[str] = []
    confirm_sea(spec.get("sea") or [], cache, fetch, log, region, root)
    records = fetch_tiles(spec["tiles"], cache, manifest, fetch, log)
    mosaic = dem_reader.DemMosaic.read([cache / r["file"] for r in records])
    works = load_works(region, root)
    chart = Chart(region, without_heights(manifest), root)
    raise_grid = build_charts.mean_level_grid(box)
    top_grid = highest_tide_grid(box)
    report: dict[str, Any] = {"piece": piece, "region": region, "box": box, "log": log}
    tiles_out: dict[str, list[dict[str, Any]]] = {"1s": [], "2": []}
    # a port's piece builds its ground once, over its box, for both its layers; a region's
    # piece (level 2 alone) builds it tile by tile, and each feature's about its point
    whole: Ground | None = None
    if "1s" in layers:
        whole, report["works"] = build_ground(mosaic, box, works)
    else:
        report["works"] = []
    if "1s" in layers:
        assert whole is not None
        _build_1s(chart, whole, box, raise_grid, top_grid, out, report, tiles_out)
    if "2" in layers:
        _build_2(
            chart,
            mosaic,
            works,
            whole,
            root,
            region,
            box,
            raise_grid,
            top_grid,
            out,
            report,
            tiles_out,
        )
    if spec.get("pins"):
        assert whole is not None
        report["figures"] = pins(chart, whole, box)

    def ground_for(f: Any) -> Ground:
        if whole is not None:
            return whole
        pad = 1100.0 / M_PER_DEG  # the 1 km reading and a margin
        cos = math.cos(math.radians(f.lat_deg))
        fbox = {
            "south": f.lat_deg - pad,
            "north": f.lat_deg + pad,
            "west": f.lon_deg - pad / cos,
            "east": f.lon_deg + pad / cos,
        }
        return build_ground(mosaic, fbox, works)[0]

    report["features"] = features_against_model(chart, ground_for, box)
    write_manifest(out, region, piece, box, tiles_out, records, report, layers)
    report["tiles"] = tiles_out
    return report


def _build_1s(
    chart: Chart,
    ground: Ground,
    box: dict[str, float],
    raise_grid: build_charts.Grid,
    top_grid: build_charts.Grid,
    out: Path,
    report: dict[str, Any],
    tiles_out: dict[str, list[dict[str, Any]]],
) -> None:
    """ "1s": the model's own samples on whole arc-seconds over the box; held where the
    chart's finest level has land above the highest tide at the point."""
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
    dm, held, at_floor = held_values(land, h, raise_m, top_m)
    report["1s"] = {
        "points": int(LA.size),
        "held": int(held.sum()),
        "intertidal": int(((land >= 0.0) & ~held).sum()),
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


def _build_2(
    chart: Chart,
    mosaic: dem_reader.DemMosaic,
    works: list[dict[str, Any]],
    whole: Ground | None,
    root: Path,
    region: str,
    box: dict[str, float],
    raise_grid: build_charts.Grid,
    top_grid: build_charts.Grid,
    out: Path,
    report: dict[str, Any],
    tiles_out: dict[str, list[dict[str, Any]]],
) -> None:
    """ "2": level 2's own cells whose centres lie in the box; held where the depth tile's
    own cell has land above the highest tide; each the mean of the surface at nine points
    within the cell. The ground is the piece's own where it was built whole, else each
    tile's, over the tile's cells in the box and the build's margin."""
    manifest = load_manifest(root)
    n = HEIGHT_TILE_CELLS
    region_tiles = {t["name"]: t for t in manifest["regions"][region]["tiles"]["2"]}
    figures2 = {
        "cells": 0,
        "held": 0,
        "intertidal": 0,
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
        ground = whole
        if ground is None:
            ground = build_ground(
                mosaic,
                {
                    "south": float(clat[rin].min()) / 3600.0,
                    "north": float(clat[rin].max()) / 3600.0,
                    "west": float(clon[cin].min()) / 3600.0,
                    "east": float(clon[cin].max()) / 3600.0,
                },
                works,
            )[0]
        hm = sum(ground.sample(CL + i, CO + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9.0
        el = tile.elevation[np.ix_(rin, cin)]
        landm = np.where(el == tile.nodata, -1e9, el.astype(float) * tile.unit_m)
        rz = at_points(raise_grid, CL / 3600.0, CO / 3600.0)
        tp = at_points(top_grid, CL / 3600.0, CO / 3600.0)
        dm2, held2, floor2 = held_values(landm, hm, rz, tp)
        a = np.zeros((n, n), dtype=np.uint16)
        a[np.ix_(rin, cin)] = dm2
        figures2["cells"] += int(CL.size)
        figures2["held"] += int(held2.sum())
        figures2["intertidal"] += int(((landm >= 0.0) & ~held2).sum())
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
    chart: Chart, ground_for: Any, box: dict[str, float]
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
        ground = ground_for(f)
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
    layers: tuple[str, ...] = ("1s", "2"),
) -> None:
    """The region's `heights` (its pieces, their tiles by layer, the build's figures), the
    source's fetches and the attribution, in the manifest as the build writes it."""
    path = root / "manifest.yaml"
    text = path.read_text(encoding="utf-8")
    head = build_charts.MANIFEST_HEAD
    manifest = yaml.safe_load(text)
    reg = manifest["regions"][region]
    heights = reg.get("heights") or {"source": SOURCE_ID, "pieces": {}, "tiles": {}}
    figures: dict[str, Any] = {k: report[k] for k in ("1s", "2") if k in layers}
    if "figures" in report:
        figures["pins"] = report["figures"]
    figures["works"] = report["works"]
    old_box = (heights["pieces"].get(piece) or {}).get("box")
    heights["pieces"][piece] = {
        "box": dict(box),
        "layers": sorted(k for k, v in tiles_out.items() if v),
        "figures": figures,
    }
    for key in HEIGHT_LAYERS:
        if key not in layers:
            continue
        listed = {t["name"]: t for t in heights["tiles"].get(key) or []}
        # what this piece built before and builds no more (a tile its rebuild leaves all
        # sea, or its box moved off it) is removed, its listing and its file: no other piece
        # meets its tiles (`check_shared`), so a listed tile this box or the piece's last box
        # meets is this piece's (the lead's list of 2026-12-17, 22:02, 1: a box moved east
        # left four of its six old tiles listed and on disk, serving old values)
        written = {t["name"] for t in tiles_out.get(key) or []}
        mine = layer_tiles(key, box) | (layer_tiles(key, old_box) if old_box else set())
        for name in sorted((mine & set(listed)) - written):
            del listed[name]
            (root / "heights" / key / f"{name}.npz").unlink(missing_ok=True)
        for t in tiles_out.get(key) or []:
            listed[t["name"]] = t
        heights["tiles"][key] = [listed[k] for k in sorted(listed)]
    heights["tiles"] = {k: heights["tiles"][k] for k in HEIGHT_LAYERS if k in heights["tiles"]}
    reg["heights"] = heights
    sources = manifest["sources"]
    files = {r["file"] for r in records}
    carried = [
        f for f in (sources.get(SOURCE_ID) or {}).get("fetched") or [] if f["file"] not in files
    ]
    sources[SOURCE_ID] = build_charts.source_record(
        SOURCE_ID, sorted(carried + records, key=lambda f: f["file"]), "fetched"
    )
    # every other source's words as the build's table has them, its fetches and status
    # carried (the lead's list of 2026-12-12, e: a source added to the table, the tide's
    # and the period works', reaches the manifest by whichever tool writes it next)
    for sid in build_charts.SOURCES:
        if sid != SOURCE_ID:
            last = sources.get(sid) or {}
            sources[sid] = build_charts.source_record(
                sid,
                last.get("fetched") or [],
                build_charts.SOURCES[sid].get("held") or last.get("status"),
            )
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
