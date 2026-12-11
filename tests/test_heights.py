"""Package 147, step 1: the land's heights for the view, Cartagena's piece.

The heights are a layer of their own (`data/charts/heights/`), never written into the depth
tiles the game sails by: within a cell of the shore the depth lookup is bilinear between cell
centres, so a land cell's height enters the water's depth beside it (step 0's measure: a track's
least at Setubal from 1.13 m to -2.56 m). Truths 7-950 to 7-969 are this package's.

- The reader of the model's tiles (`tools/dem_reader.py`) refuses all but the expected layout.
- The layer holds only the chart's own land above the highest tide, in uint16 decimetres.
- `Chart.land_height_at` reads it; no reader of depth does.
- The source, its notice and its liability sentence stand in the manifest's attribution.
- Cartagena's pins (the method's Part 3, step 9) hold on both grids.
"""

from __future__ import annotations

import hashlib
import importlib
import inspect
import math
import struct
import sys
import time
import zipfile
import zlib
from datetime import datetime
from pathlib import Path

import numpy as np
import pytest
import yaml

from freesail.world.chart import (
    HEIGHT_LAYERS,
    HEIGHT_TILE_CELLS,
    HEIGHT_UNIT_M,
    Chart,
    ChartError,
    load_chart,
    load_manifest,
)
from freesail.world.geo import Position

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "data" / "charts"
REGION = "mediterranean-west"
BOX = {"south": 37.54, "north": 37.62, "west": -1.06, "east": -0.92}
NOTICE = (
    "Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space "
    "GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved."
)
LIABILITY = (
    "The organisations in charge of the Copernicus programme by law or by delegation do not "
    "incur any liability for any use of the Copernicus WorldDEM-30."
)


def _tool(name: str):
    if str(ROOT / "tools") not in sys.path:
        sys.path.insert(0, str(ROOT / "tools"))
    return importlib.import_module(name)


@pytest.fixture(scope="module")
def reader():
    return _tool("dem_reader")


@pytest.fixture(scope="module")
def manifest():
    return load_manifest()


@pytest.fixture(scope="module")
def chart():
    return load_chart(REGION)


# ---------------------------------------------------------------------------
# A small GLO-30 tile made by hand, for the reader's tests
# ---------------------------------------------------------------------------


def _encode_tile(values: np.ndarray) -> bytes:
    """One tile's bytes as the bucket writes them: big-endian float planes, the most
    significant first, each row's bytes differenced (the floating-point predictor), deflated."""
    th, tw = values.shape
    planes = values.astype(">f4").view(np.uint8).reshape(th, tw, 4).transpose(0, 2, 1)
    rows = np.ascontiguousarray(planes).reshape(th, 4 * tw)
    diff = np.diff(rows.astype(np.int16), axis=1, prepend=0).astype(np.uint8)
    return zlib.compress(diff.tobytes())


def make_tiff(
    values: np.ndarray,
    *,
    tile: int = 16,
    north: float = 38.0,
    west: float = -2.0,
    col_sec: float = 1.0,
    tags: dict[int, tuple[int, list[int]]] | None = None,
    raster: int = 2,
    header: bytes = b"II*\x00",
    corrupt_tile: bool = False,
) -> bytes:
    """A little-endian classic TIFF of float32 samples in square tiles, with the GeoTIFF
    tags the reader reads. `tags` replaces or adds (type, values) by tag number."""
    rows, cols = values.shape
    across, down = math.ceil(cols / tile), math.ceil(rows / tile)
    blobs = []
    for r in range(down):
        for c in range(across):
            block = np.zeros((tile, tile), dtype=np.float32)
            part = values[r * tile : (r + 1) * tile, c * tile : (c + 1) * tile]
            block[: part.shape[0], : part.shape[1]] = part
            blobs.append(_encode_tile(block))
    if corrupt_tile:
        blobs[0] = zlib.compress(b"\x00" * 10)
    entries: dict[int, tuple[int, list]] = {
        256: (3, [cols]),
        257: (3, [rows]),
        258: (3, [32]),
        259: (3, [8]),
        277: (3, [1]),
        317: (3, [3]),
        322: (3, [tile]),
        323: (3, [tile]),
        324: (4, [0] * len(blobs)),
        325: (4, [len(b) for b in blobs]),
        339: (3, [3]),
        33550: (12, [col_sec / 3600.0, 1 / 3600.0, 0.0]),
        33922: (12, [0.0, 0.0, 0.0, west, north, 0.0]),
        34735: (3, [1, 1, 0, 2, 1024, 0, 1, 2, 1025, 0, 1, raster]),
    }
    entries.update(tags or {})
    size = {3: 2, 4: 4, 12: 8}
    fmt = {3: "H", 4: "I", 12: "d"}
    n = len(entries)
    ifd_at = 8
    extra_at = ifd_at + 2 + 12 * n + 4
    extras = b""
    data_at_guess = None
    # lay the extras out, then the tiles after them
    layout = {}
    for tag in sorted(entries):
        typ, vals = entries[tag]
        if size[typ] * len(vals) > 4:
            layout[tag] = extra_at + len(extras)
            extras += b"\x00" * (size[typ] * len(vals))
    data_at = extra_at + len(extras)
    offsets, at = [], data_at
    for b in blobs:
        offsets.append(at)
        at += len(b)
    if 324 not in (tags or {}):
        entries[324] = (4, offsets)
    extras = bytearray(extras)
    ifd = struct.pack("<H", n)
    for tag in sorted(entries):
        typ, vals = entries[tag]
        packed = struct.pack("<" + fmt[typ] * len(vals), *vals)
        if tag in layout:
            o = layout[tag] - extra_at
            extras[o : o + len(packed)] = packed
            ifd += struct.pack("<HHII", tag, typ, len(vals), layout[tag])
        else:
            ifd += struct.pack("<HHI", tag, typ, len(vals)) + packed.ljust(4, b"\x00")
    del data_at_guess
    return (
        header
        + struct.pack("<I", ifd_at)
        + ifd
        + b"\x00\x00\x00\x00"
        + bytes(extras)
        + b"".join(blobs)
    )


SMALL = np.arange(32 * 48, dtype=np.float32).reshape(32, 48) * 0.25 - 10.0


def _write(tmp_path: Path, data: bytes) -> Path:
    p = tmp_path / "tile.tif"
    p.write_bytes(data)
    return p


# ---------------------------------------------------------------------------
# 7-950 to 7-952: the reader
# ---------------------------------------------------------------------------


def test_truth_7_950_the_reader_reads_the_buckets_layout_to_the_sample(reader, tmp_path):
    """A tile in the bucket's layout reads back every sample exactly, its first sample's place
    on the north-west corner, its step east and west as written."""
    p = _write(tmp_path, make_tiff(SMALL, col_sec=1.5))
    t = reader.read_tile(p, shape=SMALL.shape)
    assert np.array_equal(t.values, SMALL)
    assert (t.north_deg, t.west_deg) == (38, -2)
    assert t.col_sec == pytest.approx(1.5)
    assert reader.tile_name(37, -2) == "Copernicus_DSM_COG_10_N37_00_W002_00_DEM"
    assert reader.tile_name(-1, 5) == "Copernicus_DSM_COG_10_S01_00_E005_00_DEM"


@pytest.mark.parametrize(
    "case, kwargs, words",
    [
        ("big-endian", {"header": b"MM\x00*"}, "little-endian"),
        ("BigTIFF", {"header": b"II+\x00"}, "little-endian"),
        ("LZW", {"tags": {259: (3, [5])}}, "259"),
        ("the integer predictor", {"tags": {317: (3, [2])}}, "317"),
        ("integer samples", {"tags": {339: (3, [1])}}, "339"),
        ("16-bit samples", {"tags": {258: (3, [16])}}, "258"),
        ("two bands", {"tags": {277: (3, [2])}}, "277"),
        ("pixel-is-area", {"raster": 1}, "pixel-is-point"),
        ("a tile past the end", {"tags": {324: (4, [10**7] * 6)}}, "outside the file"),
        ("a tile missing", {"tags": {325: (4, [100] * 5)}}, "tiles listed"),
        ("a tile that inflates short", {"corrupt_tile": True}, "inflates"),
        ("tiles not a multiple of 16", {"tile": 12}, "tiles of"),
        ("samples of 3 seconds", {"tags": {33550: (12, [3 / 3600.0, 3 / 3600.0, 0.0])}}, "samples"),
        ("a corner off a whole degree", {"north": 38.5}, "whole degree"),
        # a tile taller than the bucket's 1,024: one tile bounded is not the image bounded (the
        # lead's reader's file of 7 KB laid 65,520 rows of padding, 964 MB)
        ("tiles of 16 by 2,048", {"tags": {323: (3, [2048])}}, "tiles of"),
    ],
)
def test_truth_7_951_the_reader_refuses_any_other_layout_in_words(
    reader, tmp_path, case, kwargs, words
):
    p = _write(tmp_path, make_tiff(SMALL, **kwargs))
    with pytest.raises(reader.Refused) as e:
        reader.read_tile(p, shape=SMALL.shape)
    assert words in str(e.value), (case, str(e.value))


def test_truth_7_952_the_reader_refuses_a_shape_not_the_buckets_and_a_file_too_big(
    reader, tmp_path, monkeypatch
):
    # the lead's reader's hostile file: the bucket's 3,600 by 3,600 with tiles of 16 across and
    # 65,520 down, refused from its tags before anything is laid out, and at once
    tall = {256: (4, [3600]), 257: (4, [3600]), 322: (3, [16]), 323: (4, [65520])}
    hostile = _write(tmp_path, make_tiff(SMALL, tags=tall))
    started = time.perf_counter()
    with pytest.raises(reader.Refused, match="tiles of"):
        reader.read_tile(hostile)
    assert time.perf_counter() - started < 1.0
    # a file of six bytes, or a directory cut short: refused in words, never struct's error
    for data in (b"II*\x00\x08\x00", make_tiff(SMALL)[:40]):
        with pytest.raises(reader.Refused):
            reader.read_tile(_write(tmp_path, data), shape=SMALL.shape)
    p = _write(tmp_path, make_tiff(SMALL))
    with pytest.raises(reader.Refused, match="not the bucket's"):
        reader.read_tile(p)  # 32 by 48 is no shape of the bucket's
    bad = SMALL.copy()
    bad[3, 4] = np.nan
    with pytest.raises(reader.Refused, match="finite"):
        reader.read_tile(_write(tmp_path, make_tiff(bad)), shape=SMALL.shape)
    monkeypatch.setattr(reader, "MAX_BYTES", 100)
    with pytest.raises(reader.Refused, match="larger than"):
        reader.read_tile(p, shape=SMALL.shape)


def test_truth_7_953_the_mosaic_reads_the_samples_and_between_them_across_both_widths(reader):
    """On whole seconds the surface is the sample itself; between, bilinear; a tile 1.5"
    east and west reads at its own step; a place with no tile reads 0, the sea."""
    one = reader.DemTile(SMALL, 38, -2, 1.0)
    wide = reader.DemTile(SMALL * 2, 51, -5, 1.5)
    m = reader.DemMosaic([one, wide])
    lat = 38 * 3600 - 3
    lon = -2 * 3600 + 5
    assert m.at(lat, lon) == pytest.approx(float(SMALL[3, 5]))
    mid = (SMALL[3, 5] + SMALL[3, 6] + SMALL[4, 5] + SMALL[4, 6]) / 4
    assert m.at(lat - 0.5, lon + 0.5) == pytest.approx(float(mid))
    assert m.at(51 * 3600 - 2, -5 * 3600 + 3.0) == pytest.approx(float(2 * SMALL[2, 2]))
    assert m.at(10 * 3600, 10 * 3600) == 0.0


# ---------------------------------------------------------------------------
# 7-954 to 7-957: the layer as committed
# ---------------------------------------------------------------------------


def _layer_tiles(manifest):
    spec = manifest["regions"][REGION]["heights"]
    return spec, spec["tiles"]


def test_truth_7_954_every_heights_tile_is_listed_with_its_bytes_and_hash_and_no_other_lies_there(
    manifest,
):
    spec, tiles = _layer_tiles(manifest)
    assert spec["source"] == "copernicus_dem_glo30"
    assert set(tiles) <= set(HEIGHT_LAYERS)
    listed = set()
    for key, entries in tiles.items():
        for t in entries:
            p = CHARTS / "heights" / key / f"{t['name']}.npz"
            assert p.stat().st_size == t["bytes"], p
            assert hashlib.sha256(p.read_bytes()).hexdigest() == t["sha256"], p
            listed.add(p)
            with np.load(p, allow_pickle=False) as z:
                assert z["heights_dm"].dtype == np.uint16
                assert z["heights_dm"].shape == (HEIGHT_TILE_CELLS, HEIGHT_TILE_CELLS)
                assert str(z["layer"]) == key
                assert float(z["unit_m"]) == HEIGHT_UNIT_M
    on_disk = set((CHARTS / "heights").glob("*/*.npz"))
    assert on_disk == listed


# Every public reader of `Chart`, and how it is asked on a point or a track. A reader added to
# `Chart` and not named here fails the truth below until it is named: the layer's promise is
# that no reader but the two of the heights changes its answer.
HEIGHT_READERS = {"land_height_at", "land_heights_window"}
WHEN = datetime(1805, 6, 1, 12, 0)


def _ask_point(chart, p):
    return {
        "aground": chart.aground(p, 0.7, 45.0, 6.0, 0.05, 0.4, 12.0),
        "attribution": chart.attribution(),
        "bottom_near": chart.bottom_near(p),
        "bounds_words": chart.bounds_words(),
        "cell_m_at": chart.cell_m_at(p),
        "coast_at": chart.coast_at(p),
        "coast_distance": chart.coast_distance(p),
        "coast_lines": len(chart.coast_lines()),
        "coast_trend": chart.coast_trend(p, 2000.0),
        "contains": chart.contains(p),
        "contour_point": chart.contour_point(p, 10.0, 2.0, 1500.0),
        "danger_under": chart.danger_under(p, 0.7, 45.0, 6.0, 0.4),
        "dangers_about": [f.id for f in chart.dangers_about(p, 45.0)],
        "dangers_ahead": [
            (f.id, a, b, n) for f, a, b, n in chart.dangers_ahead(p, 40.0, 3000.0, 200.0, 0.4, 6.0)
        ],
        "dangers_near": [(f.id, a, b) for f, a, b in chart.dangers_near(p, 2000.0)],
        "depth_at": chart.depth_at(p),
        "depth_span": chart.depth_span(p),
        "edge_near": chart.edge_near(p, 5000.0),
        "elevation_at": chart.elevation_at(p),
        "feature": chart.feature("cartagena"),
        "find_feature": chart.find_feature("Cartagena"),
        "in_sight": [
            (x.feature.id, x.bearing_deg, x.distance_m, x.seen_as)
            for x in chart.in_sight(p, 20.0, 30.0, "day", WHEN)
        ],
        "level_at": chart.level_at(p),
        "nearby": [f.id for f in chart.nearby(p, 3000.0)],
        "nearest_shore": chart.nearest_shore(p, 3000.0),
        "region_at": chart.region_at(p),
        "shoal_ahead": chart.shoal_ahead(p, 40.0, 3000.0, 6.0, 0.4),
        "tile_min_depth": chart.tile_min_depth(p),
        "use_at": chart.use_at(p),
    }


def _ask_track(chart, a, b):
    return {
        "first_under": chart.first_under(a, b, 6.0),
        "least_depth_along": chart.least_depth_along(a, b),
        "line_passes": [(f.id, d, x) for f, d, x in chart.line_passes(a, b, 2000.0)],
        "line_shore": chart.line_shore(a, b, 500.0),
    }


def test_truth_7_955_no_depth_tile_moved_and_no_reader_but_the_heights_reads_the_layer(
    manifest, chart
):
    """Every depth tile of the region is the file its manifest line records; and every public
    reader of the chart but the two of the heights answers the same, to the bit, with the layer
    gone as with it: on points across the piece and the shore about it (the shore's points
    chosen, where a changed reader would show first) and on tracks across the shore (the lead's
    reader: a copy in which `aground` read `land_height_at` passed the truth this replaces)."""
    for lv, entries in manifest["regions"][REGION]["tiles"].items():
        for t in entries:
            p = CHARTS / "tiles" / str(lv) / f"{t['name']}.npz"
            if "sha256" in t:
                assert hashlib.sha256(p.read_bytes()).hexdigest() == t["sha256"], p
            assert p.stat().st_size == t["bytes"], p
    public = {
        n for n, f in inspect.getmembers(Chart, callable) if not n.startswith("_")
    } - HEIGHT_READERS
    point_readers = set(_ask_point(chart, Position(37.58, -0.98)))
    track_readers = set(_ask_track(chart, Position(37.55, -0.99), Position(37.60, -0.975)))
    assert public == point_readers | track_readers, public ^ (point_readers | track_readers)
    bare = Chart(REGION, manifest)  # its own, not the loader's shared chart
    bare.heights = []
    full = Chart(REGION, manifest)
    assert full.heights
    rng = np.random.default_rng(147)
    points = [
        Position(float(a), float(b))
        for a, b in zip(rng.uniform(37.53, 37.63, 160), rng.uniform(-1.07, -0.91, 160), strict=True)
    ]
    # the shore's own points: within a few metres of the datum, on both hands of it
    shore = [p for p in points if abs(full.elevation_at(p) or 99.0) < 30.0]
    for lat, lon in zip(
        rng.uniform(37.55, 37.61, 4000), rng.uniform(-1.05, -0.93, 4000), strict=True
    ):
        p = Position(float(lat), float(lon))
        if abs(full.elevation_at(p) or 99.0) < 8.0:
            shore.append(p)
        if len(shore) >= 140:
            break
    assert len(shore) >= 100
    for p in points + shore:
        # each chart asked fresh, the layer's tiles read on the one and not on the other
        assert _ask_point(full, p) == _ask_point(bare, p), p
    for k in range(40):
        a = shore[k]
        b = Position(a.lat_deg + 0.02 * math.cos(k), a.lon_deg + 0.03 * math.sin(k))
        assert _ask_track(full, a, b) == _ask_track(bare, a, b), (a, b)
    # and the heights' own readers do read the layer
    roldan = Position(37.5878, -1.0406)
    assert full.land_height_at(roldan) != bare.land_height_at(roldan)


def _held_cells(chart, key):
    """Every value a layer holds in the piece's box, from its tiles (not through the window,
    which masks): global rows, columns and metres."""
    layer = [x for x in chart.heights if x.key == key][0]
    step, offset = HEIGHT_LAYERS[key]
    r0 = math.ceil((BOX["south"] + 90) * 3600 / step - offset) - 2
    r1 = math.floor((BOX["north"] + 90) * 3600 / step - offset) + 3
    c0 = math.ceil((BOX["west"] + 180) * 3600 / step - offset) - 2
    c1 = math.floor((BOX["east"] + 180) * 3600 / step - offset) + 3
    w = layer.window(r0, r1, c0, c1)
    rows, cols = np.nonzero(np.isfinite(w))
    return layer, rows + r0, cols + c0, w[rows, cols]


def test_truth_7_956_the_layer_holds_only_the_charts_land_above_the_highest_tide(chart):
    """EVERY value the layer holds stands where the chart's own tiles have land above the
    highest tide the game's water reaches, and at least a decimetre over that tide; the sea
    and the intertidal hold nothing (every cell, not a sample: the lead's reader put 25 m into
    a harbour cell and a sample of 1,500 missed it)."""
    tool = _tool("build_heights")
    top = tool.highest_tide_grid(BOX)
    lv2 = [v for v in chart.levels if v.level == 2][0]
    for key in ("1s", "2"):
        layer, rows, cols, values = _held_cells(chart, key)
        assert len(rows) > 5000, key
        lat = (rows + layer.offset) * layer.step_sec / 3600 - 90
        lon = (cols + layer.offset) * layer.step_sec / 3600 - 180
        for r, c, la, lo, v in zip(rows, cols, lat, lon, values, strict=True):
            tide = float(top.sample(np.array([la]), np.array([lo]))[0][0])
            ground = chart.elevation_at(Position(la, lo)) if key == "1s" else lv2.value(r, c)
            assert ground is not None and ground > tide, (key, la, lo, ground, tide)
            assert v >= tide + 0.1 - 1e-6, (key, la, lo, v, tide)


def test_truth_7_956b_a_height_on_the_sea_is_not_returned_by_either_reader(chart, manifest):
    """A height written into the sea (25 m into a harbour cell, as the lead's reader did) is
    returned by neither `land_height_at` nor `land_heights_window`: both are masked by the
    chart's water."""
    damaged = Chart(REGION, manifest)
    layer = [x for x in damaged.heights if x.key == "1s"][0]
    harbour = Position(37.585, -0.985)
    assert damaged.elevation_at(harbour) < 0
    fr, fc = layer.global_index(harbour.lat_deg, harbour.lon_deg)
    r, c = int(round(fr)), int(round(fc))
    n = HEIGHT_TILE_CELLS
    layer._array(r // n, c // n)[r % n, c % n] = 250  # 25 m, in decimetres
    assert layer.value(r, c) == pytest.approx(25.0)
    w = damaged.land_heights_window("1s", r - 1, r + 2, c - 1, c + 2)
    assert np.isnan(w.heights[1, 1]) and not w.land[1, 1]
    assert damaged.land_height_at(Position((r + 0.0) / 3600 - 90, (c + 0.0) / 3600 - 180)) is None


def test_truth_7_957_land_height_at_reads_the_layer_on_land_and_nothing_on_the_water(chart):
    # the harbour's water: nothing
    assert chart.land_height_at(Position(37.585, -0.985)) is None
    # the Roldan massif: the model's height, not the depth tiles' smooth fill
    roldan = Position(37.5878, -1.0414)
    h = chart.land_height_at(roldan)
    assert h is not None and h > 400.0 and h > chart.elevation_at(roldan) + 100.0
    # the town's low ground: the model's, below the fill's 27 m
    town = Position(37.5966, -0.9963)
    assert 3.0 < chart.land_height_at(town) < 15.0 < chart.elevation_at(town)
    # outside the piece: land, no height built (the lead's ruling of 2026-12-11, 16:16;
    # old: the depth tiles' own reading, the fill, was returned)
    outside = Position(37.6, -1.2)
    e = chart.elevation_at(outside)
    assert e is not None and e > 0 and math.isnan(chart.land_height_at(outside))
    for lat, lon in zip(
        np.linspace(37.541, 37.619, 60), np.linspace(-1.059, -0.921, 60), strict=True
    ):
        p = Position(float(lat), float(lon))
        v = chart.land_height_at(p)
        assert (v is None) == ((chart.elevation_at(p) or -1.0) < 0.0)
        assert v is None or math.isnan(v) or v >= 0.0


def test_truth_7_967_three_answers_water_a_built_height_and_land_with_none_built(chart):
    """The lead's ruling of 2026-12-11, 16:16: a caller tells water, land with a built height
    and land with no height built apart without guessing, the point's reader and the window's
    alike; a window across the piece's edge answers each cell by its own case; the depth
    tiles' fill is never returned as a height, and the contract says so."""
    # the point: None water, a number built, NaN none built
    assert chart.land_height_at(Position(37.585, -0.985)) is None
    built = chart.land_height_at(Position(37.5878, -1.0406))
    assert built is not None and not math.isnan(built) and built > 400.0
    outside = Position(37.6, -1.2)
    assert chart.elevation_at(outside) > 0 and math.isnan(chart.land_height_at(outside))
    for doc in (Chart.land_height_at.__doc__, Chart.land_heights_window.__doc__):
        assert "fill is not a height of the land" in " ".join(doc.split())
    # the window across the piece's west edge, on the level-2 grid: rows through the piece,
    # columns from 0.02 deg outside its box to 0.02 deg inside
    r0, r1 = int((37.56 + 90) * 1200), int((37.60 + 90) * 1200)
    edge = BOX["west"]
    c0, c1 = int((edge - 0.02 + 180) * 1200), int((edge + 0.02 + 180) * 1200)
    w = chart.land_heights_window("2", r0, r1, c0, c1)
    assert w.heights.shape == w.land.shape == (r1 - r0, c1 - c0)
    assert w.land.dtype == bool
    cases = {"water": 0, "built": 0, "none": 0}
    for i in range(r1 - r0):
        lat = (r0 + i + 0.5) * 3.0 / 3600.0 - 90.0
        for j in range(c1 - c0):
            lon = (c0 + j + 0.5) * 3.0 / 3600.0 - 180.0
            p = Position(lat, lon)
            e = chart.elevation_at(p)
            h = float(w.heights[i, j])
            # each cell by the chart's own test at its centre
            assert bool(w.land[i, j]) == (e is not None and e >= 0.0), (lat, lon)
            if not w.land[i, j]:
                assert math.isnan(h) and chart.land_height_at(p) is None
                cases["water"] += 1
            elif math.isnan(h):
                cases["none"] += 1
                if lon < edge:
                    # beyond the piece: nothing built, and the point's reader says the same
                    assert math.isnan(chart.land_height_at(p)), (lat, lon)
            else:
                cases["built"] += 1
                assert lon >= edge - 0.005, (lat, lon)  # nothing smoothed across the edge
                assert h >= 0.1
    assert min(cases.values()) > 10, cases
    # no cell outside the box carries a height, and none is the fill
    outside_cols = [
        j for j in range(c1 - c0) if (c0 + j + 0.5) * 3.0 / 3600.0 - 180.0 < edge - 0.005
    ]
    assert outside_cols and not np.isfinite(w.heights[:, outside_cols]).any()
    assert w.land[:, outside_cols].any()


# ---------------------------------------------------------------------------
# 7-958 to 7-960: Cartagena's pins, on both grids
# ---------------------------------------------------------------------------


def test_truth_7_958_cartagenas_pins_on_the_pilots_grid_and_the_charts(manifest):
    """The method's Part 3, step 9, as the build measured them against the model (the
    lead's ruling E: both grids). The pilot's grid, centres on whole multiples of 3": the
    highest land cell 474 m (the mean of nine, half up), 496 cells where the chart and the
    model disagree, 205 one way and 291 the other. The chart's level-2 grid, centres on odd
    multiples of 1.5": the highest 478.4 m, 483 cells, 247 and 236."""
    f = manifest["regions"][REGION]["heights"]["pieces"]["cartagena"]["figures"]
    assert f["pins"]["pilot"] == {
        "cells": 16393,
        "land": 9372,
        "highest_m": 474,
        "disagree": 496,
        "chart_sea_model_land": 205,
        "chart_land_model_sea": 291,
    }
    assert f["pins"]["chart"] == {
        "cells": 16128,
        "land": 9220,
        "highest_m": 478.4,
        "disagree": 483,
        "chart_sea_model_land": 247,
        "chart_land_model_sea": 236,
    }


def test_truth_7_959_the_committed_layer_gives_the_pilots_figures_back(chart, manifest):
    """From the committed 1" layer alone, less the datum's raise: the pilot's highest 3" cell
    474 m (the mean of the nine samples about the summit's cell, half up) and Galeras's hilltop
    208 m, 468 m from its point; the level-2 layer's highest 478.8 m (478.4 m and the raise)."""
    f = manifest["regions"][REGION]["heights"]["pieces"]["cartagena"]["figures"]
    raise_m = f["1s"]["raise_m"][0]
    one = [layer for layer in chart.heights if layer.key == "1s"][0]
    r0, r1 = int((BOX["south"] + 90) * 3600), int((BOX["north"] + 90) * 3600) + 1
    c0, c1 = int((BOX["west"] + 180) * 3600), int((BOX["east"] + 180) * 3600) + 1
    w = chart.land_heights_window("1s", r0, r1, c0, c1).heights
    model = np.where(np.isfinite(w), w - raise_m, np.nan)
    best = 0
    for r in range(1, w.shape[0] - 1):
        if (r + r0) % 3:
            continue
        for c in range(1, w.shape[1] - 1):
            if (c + c0) % 3 or not np.isfinite(model[r, c]) or model[r, c] < 450:
                continue
            nine = model[r - 1 : r + 2, c - 1 : c + 2]
            if np.isfinite(nine).all():
                best = max(best, int(math.floor(float(nine.mean()) + 0.5)))
    assert best == 474
    assert one.step_sec == 1.0
    lat, lon = 37.5925, -0.999
    coslat = math.cos(math.radians(lat))
    top, at = -1.0, 0.0
    for r in range(w.shape[0]):
        for c in range(w.shape[1]):
            if not np.isfinite(model[r, c]):
                continue
            d = math.hypot(
                ((r + r0) / 3600 - 90 - lat) * 111120.0,
                ((c + c0) / 3600 - 180 - lon) * 111120.0 * coslat,
            )
            if d <= 1000.0 and model[r, c] > top:
                top, at = float(model[r, c]), d
    assert round(top) == 208 and round(at) == 468
    assert f["2"]["highest_m"] == 478.8
    two = chart.land_heights_window(
        "2",
        int((BOX["south"] + 90) * 1200 - 0.5),
        int((BOX["north"] + 90) * 1200),
        int((BOX["west"] + 180) * 1200 - 0.5),
        int((BOX["east"] + 180) * 1200),
    ).heights
    assert float(np.nanmax(two)) == pytest.approx(478.8, abs=0.05)


def test_truth_7_960_no_height_is_clipped_and_the_layer_holds_teide_whole():
    """Uint16 decimetres: 0 to 6,553.5 m. Teide's 3,720 m (the chart's feature) is held, and
    the build refuses a height the layer cannot hold rather than clip it."""
    tool = _tool("build_heights")
    land = np.array([3800.0, 3800.0])
    dm, held, floor = tool.held_values(
        land, np.array([3719.6, 10.0]), np.array([1.37, 1.37]), np.array([3.0, 3.0])
    )
    assert dm.tolist() == [37210, 114] and held.all() and floor.tolist() == [False, False]
    with pytest.raises(SystemExit, match="6,553.5"):
        tool.held_values(np.array([7000.0]), np.array([6600.0]), np.array([0.0]), np.array([1.0]))
    # the floor: chart land above the tide that the model has at the water's level
    dm, held, floor = tool.held_values(
        np.array([2.0, 0.3]), np.array([0.0, 0.0]), np.array([0.3, 0.3]), np.array([0.55, 0.55])
    )
    assert (
        dm.tolist() == [7, 0] and held.tolist() == [True, False] and floor.tolist() == [True, False]
    )


# ---------------------------------------------------------------------------
# 7-961 to 7-963: the source, the notice, the works
# ---------------------------------------------------------------------------


def test_truth_7_961_the_source_its_notice_and_its_liability_sentence_stand_in_the_manifest(
    manifest, chart
):
    s = manifest["sources"]["copernicus_dem_glo30"]
    assert s["licence"] == "Copernicus-DEM-GLO-30-F"
    assert (ROOT / s["licence_text"]).exists()
    names = {f["file"] for f in s["fetched"]}
    assert {
        "Copernicus_DSM_COG_10_N37_00_W002_00_DEM.tif",
        "Copernicus_DSM_COG_10_N37_00_W001_00_DEM.tif",
    } <= names
    sizes = {f["file"]: f["bytes"] for f in s["fetched"]}
    assert sizes["Copernicus_DSM_COG_10_N37_00_W002_00_DEM.tif"] == 27_713_326
    assert sizes["Copernicus_DSM_COG_10_N37_00_W001_00_DEM.tif"] == 5_020_532
    # the manifest's attribution, which `/api/chart` sends (no page draws it yet: fault 98)
    for words in (NOTICE, LIABILITY):
        assert words in s["attribution"]
        assert words in manifest["attribution"]
        assert words in chart.attribution()
    tool = _tool("build_charts")
    assert manifest["attribution"] == tool.attribution_text()
    # 6(e): the layer goes out under the licence's terms, said beside it, the indemnity of
    # Article 7 and the trade marks of Article 9 with them
    beside = (CHARTS / "heights" / "LICENCE.md").read_text(encoding="utf-8")
    flat = " ".join(beside.split())
    assert "not** under the repository's MIT licence" in flat
    for words in (
        "© DLR e.V. 2010-2014",
        "do not incur any liability",
        "protects the Licensor",
        "Copernicus is a trade mark owned by the European Union",
    ):
        assert words in flat, words


def test_truth_7_962_a_work_is_taken_down_to_its_ground_within_its_box_and_listed(reader):
    """Within a work's box the land takes the ground under the works, the 20th percentile of
    the samples within 150 m, where that stands lower; outside the box nothing moves."""
    tool = _tool("build_heights")
    values = np.full((64, 64), 20.0, dtype=np.float32)
    values[30:33, 30:33] = 70.0  # a work of 50 m on ground of 20 m
    values[5, 5] = 70.0  # the same outside the box
    m = reader.DemMosaic([reader.DemTile(values, 38, -2, 1.0)])
    lat = 38 * 3600 - 31  # the work's middle row
    lon = -2 * 3600 + 31
    box = {
        "south": (lat - 20) / 3600,
        "north": (lat + 20) / 3600,
        "west": (lon - 20) / 3600,
        "east": (lon + 20) / 3600,
    }
    works = [
        {
            "id": "a-work",
            "reason": "a test",
            "box": {
                "south": (lat - 3) / 3600,
                "north": (lat + 3) / 3600,
                "west": (lon - 3) / 3600,
                "east": (lon + 3) / 3600,
            },
        }
    ]
    ground, changed = tool.build_ground(m, box, works)
    assert ground.sample(np.array([lat]), np.array([lon]))[0] == pytest.approx(20.0)
    assert ground.sample(np.array([lat]), np.array([lon]), "raw")[0] == pytest.approx(70.0)
    assert changed == [
        {
            "id": "a-work",
            "samples": 49,
            "lowered": 9,
            "highest_before_m": 70.0,
            "highest_after_m": 20.0,
            "lowered_most_m": 50.0,
            "lowered_mean_m": 50.0,
        }
    ]
    # natural ground the work names within its box (a hill the town stands over) keeps the
    # model's surface
    works[0]["except"] = [
        {
            "name": "a hill",
            "box": {
                "south": (lat - 1) / 3600,
                "north": (lat + 1) / 3600,
                "west": (lon - 1) / 3600,
                "east": (lon + 1) / 3600,
            },
        }
    ]
    ground, changed = tool.build_ground(m, box, works)
    assert ground.sample(np.array([lat]), np.array([lon]))[0] == pytest.approx(70.0)
    assert changed[0]["samples"] == 49 - 9 and changed[0]["lowered"] == 0


def test_truth_7_963_the_works_file_places_the_tanks_and_the_town_and_names_what_stays():
    """The two works the lead's reader saw from the water (the list for step 1b, item 8): the
    tank farm of the valley of Escombreras and the modern town's roofs, the town's five hills
    kept as the model has them; and what stays unmended, with why."""
    doc = yaml.safe_load((CHARTS / "works" / f"{REGION}.yaml").read_text(encoding="utf-8"))
    works = {w["id"]: w for w in doc["works"]}
    assert set(works) == {"escombreras-tanks", "cartagena-town-roofs"}
    assert works["escombreras-tanks"]["box"] == {
        "south": 37.575,
        "north": 37.583,
        "west": -0.937,
        "east": -0.930,
    }
    assert len(works["cartagena-town-roofs"]["except"]) == 5
    assert [u["piece"] for u in doc["unmended"]] == ["cartagena"]
    assert "quays" in doc["unmended"][0]["what"]
    # the build took them down and listed each, old beside new
    f = load_manifest()["regions"][REGION]["heights"]["pieces"]["cartagena"]["figures"]
    listed = {w["id"]: w for w in f["works"]}
    assert listed["escombreras-tanks"]["highest_before_m"] == 73.1
    assert listed["escombreras-tanks"]["highest_after_m"] == 50.1
    assert listed["cartagena-town-roofs"]["highest_before_m"] == 45.3
    assert listed["cartagena-town-roofs"]["highest_after_m"] == 23.0


# ---------------------------------------------------------------------------
# 7-964 to 7-966: seen from the water, the loader's faults, the features' heights
# ---------------------------------------------------------------------------


def test_truth_7_964_only_the_land_seen_from_the_water_and_where_the_fill_stands_over_it(
    chart, manifest
):
    """The lead's ruling C, built (step 0's test): 79 eyes on the chart's water, a 20 m eye,
    rays to 20 miles, no land above 1,000 m in the piece. Of the box's 9,201 level-2 land
    cells 3,758 are seen and 5,947 held with the margin. Land not seen is left to the depth
    tiles' fill, but where that fill stands more than 5 m over the model's ground it would
    raise a hill the model has not, so that land is held too: the town behind the arsenal
    reads the model's 7 m, not the fill's 27 m."""
    f = manifest["regions"][REGION]["heights"]["pieces"]["cartagena"]["figures"]
    assert f["seen"] == {
        "eyes": 79,
        "eye_m": 20.0,
        "reach_nm": 20.0,
        "land_above_1000_m": False,
        "box_land_cells": 9201,
        "box_seen_cells": 3758,
        "box_held_cells": 5947,
    }
    assert (
        f["1s"]["held"],
        f["1s"]["land_unseen"],
        f["1s"]["held_for_the_fill_over_the_model"],
    ) == (
        65665,
        16811,
        12955,
    )
    assert (f["2"]["held"], f["2"]["land_unseen"], f["2"]["held_for_the_fill_over_the_model"]) == (
        7239,
        1865,
        1389,
    )
    behind = Position(37.5966, -0.9963)
    assert chart.elevation_at(behind) > 25.0
    assert 6.0 < chart.land_height_at(behind) < 8.0

    # the land north of the town and of the valley of Escombreras, behind the hills, unseen
    # from the water and its fill under the model: where no layer holds a corner about a
    # point, land with no height built (the lead's ruling of 2026-12-11, 16:16; old: the fill
    # was read)
    def held_about(p):
        for layer in chart.heights:
            fr, fc = layer.global_index(p.lat_deg, p.lon_deg)
            r, c = math.floor(fr), math.floor(fc)
            if any(layer.value(r + i, c + j) is not None for i in (0, 1) for j in (0, 1)):
                return True
        return False

    unseen = 0
    for la in range(int(37.605 * 3600), int(37.62 * 3600), 5):
        for lo in range(int(-0.985 * 3600), int(-0.925 * 3600), 5):
            p = Position((la + 0.5) / 3600, (lo + 0.5) / 3600)
            if (chart.elevation_at(p) or 0) > 1 and not held_about(p):
                unseen += 1
                assert math.isnan(chart.land_height_at(p))
    assert unseen > 20


def _damaged(tmp_path, manifest, how):
    """A copy of the region's heights tiles under `tmp_path`, one damaged as `how` says, and a
    chart reading them."""
    import copy
    import shutil

    root = tmp_path / "charts"
    shutil.copytree(CHARTS / "heights", root / "heights")
    (root / "tiles").symlink_to(CHARTS / "tiles")
    for sub in ("features", "coast", "overrides", "works"):
        if (CHARTS / sub).exists():
            (root / sub).symlink_to(CHARTS / sub)
    m = copy.deepcopy(manifest)
    t = m["regions"][REGION]["heights"]["tiles"]["1s"][0]
    path = root / "heights" / "1s" / f"{t['name']}.npz"
    data = bytearray(path.read_bytes())
    if how == "truncated":
        path.write_bytes(bytes(data[: len(data) // 2]))
    elif how == "a byte flipped":
        data[len(data) // 2] ^= 0xFF
        path.write_bytes(bytes(data))
    elif how == "missing":
        path.unlink()
    elif how == "too large":
        n = 20000
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
            with zf.open("heights_dm.npy", "w", force_zip64=True) as f:
                np.lib.format.write_array_header_1_0(
                    f, {"descr": "<u2", "fortran_order": False, "shape": (n, n)}
                )
                f.write(b"\x00" * (1 << 20))
            with zf.open("layer.npy", "w") as f:
                np.lib.format.write_array(f, np.str_("1s"))
    chart = Chart(REGION, m, root)
    row = int(t["south_sec"]) + 90 * 3600 + 100
    col = int(t["west_sec"]) + 180 * 3600 + 100
    return chart, Position(row / 3600 - 90, col / 3600 - 180)


@pytest.mark.parametrize(
    "how, words",
    [
        ("truncated", "cannot be read"),
        ("a byte flipped", "cannot be read"),
        ("missing", "listed in the manifest and is not on the disk"),
        ("too large", "not 512 by 512"),
    ],
)
def test_truth_7_965_a_damaged_or_missing_heights_tile_is_a_chart_error_in_words(
    tmp_path, manifest, how, words
):
    """The lead's reader's four faults: a truncated tile and a flipped byte raised zipfile's
    own error; a tile the manifest lists and the disk lacks was passed over in silence and the
    coarser layer answered (Roldan 452.9 m for 459.3); an array of 20,000 by 20,000 was
    inflated whole (800 MB) before its shape was refused. Each is now a `ChartError` naming
    the tile, the shape refused from the array's header before its data is read."""
    chart, p = _damaged(tmp_path, manifest, how)
    started = time.perf_counter()
    with pytest.raises(ChartError, match=words):
        chart.land_heights_window("1s", 0, 1, 0, 1)
        for layer in chart.heights:
            n = HEIGHT_TILE_CELLS
            fr, fc = layer.global_index(p.lat_deg, p.lon_deg)
            layer._array(int(fr) // n, int(fc) // n)
    assert time.perf_counter() - started < 2.0


def test_truth_7_966_the_judged_heights_the_owners_ruling_replaces_and_those_it_keeps(chart):
    """Step 1b, under the owner's ruling of 11 December (a judged height may be replaced by the
    model's where the thing would not have changed much; a source's height is kept):
    - the Cabezo de Roldan, its height and its place from memory and moved by the build: the
      model's summit, 483.0 m at 37.5878 N, 1.0406 W;
    - the Podadera: the fort's ground, the model's highest within 100 m, 90 m;
    - kept: Galeras's 200 m (Smyth's), Navidad's 15 m (its point at the water), the town's 70 m
      (a skyline), the arsenal's 5 m (made ground) and Escombrera's 60 m (the isle the model
      cannot show apart: joined to the shore by the modern works)."""
    heights = {
        "cabezo-de-roldan": 483,
        "podadera-fort": 90,
        "galeras-castle": 200,
        "navidad-fort": 15,
        "cartagena": 70,
        "cartagena-arsenal": 5,
        "escombrera-island": 60,
    }
    for fid, h in heights.items():
        f = chart.feature(fid)
        assert f is not None, fid
        assert float(f.height_m) == h, fid
    roldan = chart.feature("cabezo-de-roldan")
    assert (roldan.lat_deg, roldan.lon_deg) == (37.5878, -1.0406)
    assert chart.land_height_at(roldan.position) == pytest.approx(483.0 + 0.34, abs=1.0)
