"""Package 147, step 1: the land's heights for the view, Cartagena's piece.

The heights are a layer of their own (`data/charts/heights/`), never written into the depth
tiles the game sails by: within a cell of the shore the depth lookup is bilinear between cell
centres, so a land cell's height enters the water's depth beside it (step 0's measure: a track's
least at Setubal from 1.13 m to -2.56 m). Truths 7-950 to 7-969 are this package's.

- The reader of the model's tiles (`tools/dem_reader.py`) refuses all but the expected layout.
- The layer holds the chart's own land above the highest tide, every point of it in a port's
  piece, in uint16 decimetres; the modern works taken out by their own footprint.
- `Chart.land_height_at` and `Chart.land_heights_window` read it, and agree; no reader of
  depth does. They answer water, land with a built height, or land with no height built.
- The source, its notice and its liability sentence stand in the manifest's attribution.
- Cartagena's pins (the method's Part 3, step 9) hold on both grids.
"""

from __future__ import annotations

import hashlib
import importlib
import inspect
import math
import re
import struct
import sys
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
    Tile,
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


def _peak_bytes(fn):
    """The most memory Python's allocators held while `fn` ran, numpy's arrays among them:
    the bound on a refusal's work (the project's rule: no test reads the wall clock)."""
    import tracemalloc

    tracemalloc.start()
    try:
        fn()
    finally:
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    return peak


def _hostile_directory(tmp_path: Path, typ: int, count: int, tag0: int = 40000) -> Path:
    """The lead's reader's files (the list of 19:46, A3): a directory of 64 tags the reader
    does not read, each of `count` values of type `typ`, all pointing at the same bytes."""
    size = {3: 2, 5: 8}[typ] * count
    ifd_at, n = 8, 64
    data_at = ifd_at + 2 + 12 * n + 4
    ifd = struct.pack("<H", n)
    for k in range(n):
        ifd += struct.pack("<HHII", tag0 + k, typ, count, data_at)
    p = tmp_path / "hostile.tif"
    p.write_bytes(b"II*\x00" + struct.pack("<I", ifd_at) + ifd + b"\x00" * 4 + b"\x01" * size)
    return p


def test_truth_7_952_the_reader_refuses_a_shape_not_the_buckets_and_a_file_too_big(
    reader, tmp_path, monkeypatch
):
    # the lead's reader's hostile file: the bucket's 3,600 by 3,600 with tiles of 16 across and
    # 65,520 down, refused from its tags before anything is laid out (it once laid out 964 MB)
    tall = {256: (4, [3600]), 257: (4, [3600]), 322: (3, [16]), 323: (4, [65520])}
    hostile = _write(tmp_path, make_tiff(SMALL, tags=tall))

    def refuse_tall():
        with pytest.raises(reader.Refused, match="tiles of"):
            reader.read_tile(hostile)

    assert _peak_bytes(refuse_tall) < 4_000_000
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


@pytest.mark.parametrize(
    "what, typ, count",
    [("shorts", 3, 500_000), ("rationals", 5, 250_000)],
)
def test_truth_7_952b_a_directory_unpacks_only_the_tags_read_and_each_to_its_count(
    reader, tmp_path, what, typ, count
):
    """The lead's reader's two files (the list of 19:46, A3): 64 tags the reader does not
    read, each of half a million shorts (a file of 1.0 MB) or a quarter of a million rationals
    (2.0 MB), all pointing at the same bytes, cost 1,268 and 1,269 MB before the file was
    refused. Only the tags read are unpacked, each to the count its meaning allows, so the
    refusal holds little more than the file; and a tag read that holds more than its count is
    refused in words that name the file."""
    p = _hostile_directory(tmp_path, typ, count)
    size = p.stat().st_size

    def refuse():
        with pytest.raises(reader.Refused, match="hostile.tif"):
            reader.read_tile(p)

    assert _peak_bytes(refuse) < 2 * size + 1_000_000, what
    # a tag the reader reads, holding far more than its meaning allows
    q = _hostile_directory(tmp_path, typ, count, tag0=33550 - 63)
    with pytest.raises(reader.Refused, match=r"hostile\.tif: the tag 33550 holds"):
        reader.read_tile(q)
    assert reader.MAX_BYTES < 50_000_000  # near the largest real tile's 27.7 MB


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
    # every region's layer (step 2: channel-west's beside the Mediterranean's), all in the
    # one folder by layer
    listed = set()
    built = [r for r, e in manifest["regions"].items() if e.get("heights")]
    assert {REGION, "channel-west"} <= set(built)
    for region in built:
        spec = manifest["regions"][region]["heights"]
        assert spec["source"] == "copernicus_dem_glo30"
        assert set(spec["tiles"]) <= set(HEIGHT_LAYERS)
        for key, entries in spec["tiles"].items():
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
HEIGHT_READERS = {"land_height_at", "land_heights_window", "heights_built_at"}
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


def test_truth_7_955b_on_channel_west_no_reader_but_the_heights_reads_the_layer(manifest, cw):
    """7-955 on the second coast (the lead's list of 2026-12-17, 9): every depth tile of
    channel-west the file its manifest records, and every public reader but the heights'
    answering the same to the bit with the layer gone as with it, at points across the ports'
    pieces and level 2's land and on the shore about them, and on tracks across that shore."""
    for lv, entries in manifest["regions"][CW]["tiles"].items():
        for t in entries:
            p = CHARTS / "tiles" / str(lv) / f"{t['name']}.npz"
            if "sha256" in t:
                assert hashlib.sha256(p.read_bytes()).hexdigest() == t["sha256"], p
            assert p.stat().st_size == t["bytes"], p
    bare = Chart(CW, manifest)
    bare.heights = []
    full = Chart(CW, manifest)
    assert full.heights
    rng = np.random.default_rng(955)
    boxes = [box for box, _ in CW_PORTS.values()] + [
        {"south": 50.30, "north": 50.70, "west": -4.40, "east": -3.70},  # level 2: Dartmoor's edge
    ]
    points, shore = [], []
    for box in boxes:
        for la, lo in zip(
            rng.uniform(box["south"], box["north"], 400),
            rng.uniform(box["west"], box["east"], 400),
            strict=True,
        ):
            p = Position(float(la), float(lo))
            if len(points) < 30 * len(boxes) and len(points) < 210:
                points.append(p)
            if abs(full.elevation_at(p) or 99.0) < 8.0 and len(shore) < 20 * len(boxes):
                shore.append(p)
    assert len(shore) >= 100
    for p in points + shore:
        assert _ask_point(full, p) == _ask_point(bare, p), p
    for k in range(40):
        a = shore[k * 3]
        b = Position(a.lat_deg + 0.02 * math.cos(k), a.lon_deg + 0.03 * math.sin(k))
        assert _ask_track(full, a, b) == _ask_track(bare, a, b), (a, b)
    rame = Position(50.3155, -4.2245)
    assert full.land_height_at(rame) != bare.land_height_at(rame)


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


def test_truth_7_956c_a_height_on_the_sea_beside_the_shore_moves_no_land_point(chart, manifest):
    """The lead's reader (the list of 19:46, A5): with 250 m written into a sea sample beside
    the shore, a land point half a sample away went from 0.35 m to 62.8 m, the point's reader
    masking only the point asked and not the samples about it. Each sample the chart reads
    as water stands at the datum, whatever the layer holds there: no land point moves."""
    clean = Chart(REGION, manifest)
    damaged = Chart(REGION, manifest)
    layer = [x for x in damaged.heights if x.key == "1s"][0]
    n = HEIGHT_TILE_CELLS
    # sea samples with land beside them, about the harbour's mouth
    planted = []
    for la in range(int(37.580 * 3600), int(37.590 * 3600)):
        for lo in range(int(-0.995 * 3600), int(-0.975 * 3600)):
            e = clean.elevation_at(Position(la / 3600, lo / 3600))
            if e is None or e >= 0.0:
                continue
            east = clean.elevation_at(Position(la / 3600, (lo + 1) / 3600))
            if east is not None and east >= 0.0:
                r, c = la + 90 * 3600, lo + 180 * 3600
                layer._array(r // n, c // n)[r % n, c % n] = 2500  # 250 m, in decimetres
                planted.append((la, lo))
    assert len(planted) > 20
    moved = 0
    for la, lo in planted:
        for dl, dc in ((0.0, 0.5), (0.0, 0.67), (0.33, 0.5), (-0.33, 0.9), (0.5, 1.0)):
            p = Position((la + dl) / 3600, (lo + dc) / 3600)
            moved += _case(clean.land_height_at(p)) != _case(damaged.land_height_at(p))
    assert moved == 0


def _case(v):
    """A reader's answer as its case: water, none built, or the number."""
    if v is None:
        return "water"
    if isinstance(v, float) and math.isnan(v):
        return "none"
    return round(float(v), 2)


def test_truth_7_968_the_point_and_the_window_agree_and_no_height_comes_from_afar(chart):
    """The lead's list of 19:46, A5 and C2: at a sample's own point the point's reader gives
    what the window gives that cell (the 254 unheld samples with held neighbours read a
    number at the point and NaN in the window); inside a 1" piece a sample the layer does not
    hold never falls through to level 2's (1,147 numbers of the box came from it); the
    intertidal land of the piece reads NaN at every sample (1,149 of 1,468 did, 319 read a
    number from held neighbours); and no height comes from a sample more than one cell from
    the point (the reweighting returned one corner's full height from 114 m away)."""
    layer = [x for x in chart.heights if x.key == "1s"][0]
    r0, r1 = int((37.575 + 90) * 3600), int((37.595 + 90) * 3600)
    c0, c1 = int((-1.000 + 180) * 3600), int((-0.965 + 180) * 3600)
    w = chart.land_heights_window("1s", r0, r1, c0, c1)
    counts = {"water": 0, "none": 0, "built": 0}
    for i in range(r1 - r0):
        for j in range(c1 - c0):
            p = Position((r0 + i) / 3600 - 90, (c0 + j) / 3600 - 180)
            got = _case(chart.land_height_at(p))
            if not w.land[i, j]:
                want = "water"
            elif math.isnan(w.heights[i, j]):
                want = "none"
            else:
                want = round(float(w.heights[i, j]), 2)
            assert got == want, (p, got, want)
            counts["built" if isinstance(want, float) else want] += 1
    assert min(counts.values()) > 50, counts
    # the intertidal: every land sample of the box the layer does not hold reads NaN
    f = load_manifest()["regions"][REGION]["heights"]["pieces"]["cartagena"]["figures"]
    rb0, rb1 = int((BOX["south"] + 90) * 3600), int((BOX["north"] + 90) * 3600) + 1
    cb0, cb1 = int((BOX["west"] + 180) * 3600), int((BOX["east"] + 180) * 3600) + 1
    whole = chart.land_heights_window("1s", rb0, rb1, cb0, cb1)
    unheld = np.argwhere(whole.land & np.isnan(whole.heights))
    assert len(unheld) == f["1s"]["intertidal"] == 1036
    # the fourth case (the lead's ruling of 21:00): the ground between the tides where a
    # layer is built, told from land where none is by `built` and `heights_built_at`
    assert whole.built.all()
    for i, j in unheld:
        p = Position((rb0 + i) / 3600 - 90, (cb0 + j) / 3600 - 180)
        assert math.isnan(chart.land_height_at(p)) and chart.heights_built_at(p), p
    outside = Position(37.6, -1.2)
    assert math.isnan(chart.land_height_at(outside)) and not chart.heights_built_at(outside)
    # a coarser layer's window (the engine's reader of 12 December, A1): a point is answered
    # from the finest layer built there and a window from the layer asked for, on its own
    # grid, so at level 2's cell centres inside the piece the two agree on water and may
    # differ on land by the grids' difference; the contract says so, and the measure is this
    for doc in (Chart.land_height_at.__doc__, Chart.land_heights_window.__doc__):
        assert "finest layer built there" in " ".join(doc.split())
    step, offset = HEIGHT_LAYERS["2"]
    r2 = (math.ceil((BOX["south"] + 90) * 1200 - offset), math.floor((BOX["north"] + 90) * 1200))
    c2 = (math.ceil((BOX["west"] + 180) * 1200 - offset), math.floor((BOX["east"] + 180) * 1200))
    w2 = chart.land_heights_window("2", r2[0], r2[1], c2[0], c2[1])
    assert w2.heights.shape == (96, 168) and w2.built.all()
    cases, apart = {}, []
    for i in range(w2.heights.shape[0]):
        lat = (r2[0] + i + offset) * step / 3600.0 - 90.0
        for j in range(w2.heights.shape[1]):
            lon = (c2[0] + j + offset) * step / 3600.0 - 180.0
            v = chart.land_height_at(Position(lat, lon))
            if not w2.land[i, j]:
                assert v is None, (lat, lon)
                k = "water"
            else:
                k = ("window NaN" if math.isnan(w2.heights[i, j]) else "window a number") + (
                    ", point NaN" if math.isnan(v) else ", point a number"
                )
                if not math.isnan(v) and not math.isnan(w2.heights[i, j]):
                    apart.append(abs(v - float(w2.heights[i, j])))
            cases[k] = cases.get(k, 0) + 1
    assert cases == {
        "water": 6908,
        "window a number, point a number": 9095,
        "window NaN, point a number": 21,
        "window a number, point NaN": 9,
        "window NaN, point NaN": 95,
    }
    # figures as bands (the lead, 12 December: 0.5250 rounds either way on another machine)
    assert abs(float(np.median(apart)) - 0.53) <= 0.02 and abs(max(apart) - 10.6) <= 0.05
    # between the samples: a number only from a held sample within one cell of the point
    rng = np.random.default_rng(968)
    near = 0
    for i, j in unheld[rng.choice(len(unheld), 300, replace=False)]:
        for di, dj in rng.uniform(-1.0, 1.0, (6, 2)):
            fr, fc = rb0 + i + di, cb0 + j + dj
            v = chart.land_height_at(Position(fr / 3600 - 90, fc / 3600 - 180))
            if v is None or math.isnan(v):
                continue
            near += 1
            held = [
                layer.value(r, c)
                for r in (math.floor(fr), math.floor(fr) + 1)
                for c in (math.floor(fc), math.floor(fc) + 1)
                if math.hypot(r - fr, c - fc) <= 1.0
            ]
            assert any(h is not None for h in held), (fr, fc)
            assert v <= max(h for h in held if h is not None) + 1e-6
    assert near > 100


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


def _straddle_faults(chart, w, key, r0, c0, raw):
    """What is wrong in a window `w` of layer `key` from global row `r0` and column `c0`, by
    the ruling of 16:16 and the list of 19:46, A4: each cell by its own case at its centre;
    every built cell the layer's own value (`raw`, the layer's tiles unmasked); every land
    cell the layer does not hold NaN, up to the edge's own column; nothing outside the
    piece's box."""
    step, offset = HEIGHT_LAYERS[key]
    faults = []
    for i in range(w.heights.shape[0]):
        lat = (r0 + i + offset) * step / 3600.0 - 90.0
        for j in range(w.heights.shape[1]):
            lon = (c0 + j + offset) * step / 3600.0 - 180.0
            e = chart.elevation_at(Position(lat, lon))
            land = e is not None and e >= 0.0
            h = float(w.heights[i, j])
            eps = 1e-9  # a sample on the box's own edge is in it
            inside = (
                BOX["south"] - eps <= lat <= BOX["north"] + eps
                and BOX["west"] - eps <= lon <= BOX["east"] + eps
            )
            if bool(w.land[i, j]) != land:
                faults.append(("land", lat, lon))
            elif bool(w.built[i, j]) != inside:
                faults.append(("built", lat, lon))
            elif not land and not math.isnan(h):
                faults.append(("water with a height", lat, lon))
            elif land and math.isnan(raw[i, j]) and not math.isnan(h):
                faults.append(("a height the layer has not", lat, lon, h))
            elif land and not math.isnan(raw[i, j]) and h != raw[i, j]:
                faults.append(("not the layer's own", lat, lon, h, float(raw[i, j])))
            elif not inside and not math.isnan(h):
                faults.append(("built outside the piece", lat, lon))
    return faults


def test_truth_7_967_three_answers_water_a_built_height_and_land_with_none_built(chart):
    """The lead's ruling of 2026-12-11, 16:16: a caller tells water, land with a built height
    and land with no height built apart without guessing, the point's reader and the window's
    alike; the depth tiles' fill is never returned as a height, and the contract says so. A
    window across the piece's edge answers each cell by its own case (the list of 19:46, A4:
    a window that gave unbuilt land the mean of its built neighbours passed the band this
    replaces): every built cell is the layer's own value and every unbuilt land cell NaN up
    to the edge's own column; and the check catches that smoothing, planted."""
    assert chart.land_height_at(Position(37.585, -0.985)) is None
    built = chart.land_height_at(Position(37.5878, -1.0406))
    assert built is not None and not math.isnan(built) and built > 400.0
    outside = Position(37.6, -1.2)
    assert chart.elevation_at(outside) > 0 and math.isnan(chart.land_height_at(outside))
    for doc in (Chart.land_height_at.__doc__, Chart.land_heights_window.__doc__):
        assert "fill is not a height of the land" in " ".join(doc.split())
    for key in ("2", "1s"):
        step, offset = HEIGHT_LAYERS[key]
        layer = [x for x in chart.heights if x.key == key][0]
        # rows through the piece, columns from 0.02 deg outside its west edge to 0.02 inside
        r0 = int(((37.56 if key == "2" else 37.585) + 90) * 3600 / step)
        r1 = int((37.60 + 90) * 3600 / step) if key == "2" else r0 + 60
        c0 = int((BOX["west"] - 0.02 + 180) * 3600 / step)
        c1 = int((BOX["west"] + 0.02 + 180) * 3600 / step)
        w = chart.land_heights_window(key, r0, r1, c0, c1)
        raw = layer.window(r0, r1, c0, c1)
        assert w.heights.shape == w.land.shape == (r1 - r0, c1 - c0)
        assert w.land.dtype == bool
        assert _straddle_faults(chart, w, key, r0, c0, raw) == [], key
        if key == "2":
            # the point's reader on the same cells, every cell (the engine's reader of
            # 12 December; old: one cell in nine): water None, unbuilt land outside NaN
            for i in range(r1 - r0):
                lat = (r0 + i + offset) * step / 3600.0 - 90.0
                for j in range(c1 - c0):
                    lon = (c0 + j + offset) * step / 3600.0 - 180.0
                    p = Position(lat, lon)
                    v = chart.land_height_at(p)
                    assert chart.heights_built_at(p) == bool(w.built[i, j]), (lat, lon)
                    if not w.land[i, j]:
                        assert v is None, (lat, lon)
                    elif lon < BOX["west"]:
                        assert math.isnan(v), (lat, lon)
        edge = math.ceil(((BOX["west"] + 180) * 3600 - offset * step) / step) - c0
        cases = {
            "water": int((~w.land).sum()),
            "built": int((w.land & np.isfinite(w.heights)).sum()),
            "none, outside": int((w.land[:, :edge] & np.isnan(w.heights[:, :edge])).sum()),
            "between the tides": int((w.land & w.built & np.isnan(w.heights)).sum()),
        }
        # the four cases by the masks alone (the lead's ruling of 21:00): no layer is built
        # outside the box, and every cell inside it is
        assert not w.built[:, :edge].any() and w.built[:, edge:].all(), key
        assert cases["built"] > 10 and cases["none, outside"] > 10, (key, cases)
        assert key == "1s" or cases["water"] > 10, (key, cases)  # the 1" rows are all land
        assert np.isfinite(w.heights[:, edge:][w.land[:, edge:]]).mean() > 0.95
        # the smoothing the lead's reader planted: unbuilt land given the mean of its built
        # neighbours; the check finds it
        smoothed = w.heights.copy()
        for i in range(1, smoothed.shape[0] - 1):
            for j in range(1, smoothed.shape[1] - 1):
                if w.land[i, j] and math.isnan(w.heights[i, j]):
                    around = w.heights[i - 1 : i + 2, j - 1 : j + 2]
                    if np.isfinite(around).any():
                        smoothed[i, j] = np.nanmean(around)
        planted = w._replace(heights=smoothed)
        assert _straddle_faults(chart, planted, key, r0, c0, raw), key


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
    # the manifest's attribution, which `/api/chart` sends and the harbour's credits tab shows
    for words in (NOTICE, LIABILITY):
        assert words in s["attribution"]
        assert words in manifest["attribution"]
        assert words in chart.attribution()
    tool = _tool("build_charts")
    assert manifest["attribution"] == tool.attribution_text()
    # EMODnet's CC BY 4.0, 3(a)(1)(B) and (C): the licence named with its URI, and the
    # material said to be changed (the lead's list of 21:25)
    emodnet = manifest["sources"]["emodnet_dtm_2024"]["attribution"]
    for words in (
        "Creative Commons Attribution 4.0 International licence (CC BY 4.0",
        "https://creativecommons.org/licenses/by/4.0/",
        "resampled to the chart's grids and merged with other sources",
    ):
        assert words in emodnet and words in manifest["attribution"], words
    # what each source asks shown and carried, set down beside the licences
    table = (ROOT / "docs" / "references" / "licences" / "shown-and-carried.md").read_text(
        encoding="utf-8"
    )
    for name in ("GEBCO_2025", "EMODnet", "Copernicus", "HOMONIM", "Histolitt", "TICON", "RAM"):
        assert name in table, name
    assert "date of its last update" in table and "if supplied" in table
    # every source the chart is made from names its licence in the manifest, the tide's and
    # the period works' too, and each the attribution shows carries its clause (the lead's
    # list of 2026-12-12, e)
    sources = manifest["sources"]
    assert {"ticon", "shom_ram", "period_charts_and_pilots"} <= set(sources)
    for sid in tool.ATTRIBUTED:
        assert sources[sid]["attribution"] in manifest["attribution"], sid
        assert sources[sid]["licence"] in tool.ALLOWED_LICENCES, sid
        assert (ROOT / sources[sid]["licence_text"]).exists(), sid
    assert "placed in the public domain" in sources["gebco_2025"]["attribution"]
    assert "COP-DEM-GLO-30-F" in s["attribution"]
    assert sources["period_charts_and_pilots"]["licence"] == "public-domain-by-age"
    # 6(e): the layer goes out under the licence's terms, said beside it, the indemnity of
    # Article 7 and the trade marks of Article 9 with them; and nothing beside the data says
    # what the game's own licence is (the owner's licence of 2026-12-12 is the game's; old:
    # "not under the repository's MIT licence" was pinned here)
    beside = (CHARTS / "heights" / "LICENCE.md").read_text(encoding="utf-8")
    flat = " ".join(beside.split())
    assert "go out under the terms of the licence they were made under" in flat
    for text in (
        flat,
        (CHARTS / "manifest.yaml").read_text(encoding="utf-8"),
        (ROOT / "docs" / "references" / "licences" / "copernicus-dem-glo-30.md").read_text(
            encoding="utf-8"
        ),
    ):
        assert not re.search(r"\bMIT\b|PolyForm", text)
    # where a player reads it (old: "in the game's credits section, not yet built", until the
    # credits tab was merged on 22 December 2026)
    assert "in the credits tab of the game's harbour" in flat and "not yet built" not in flat
    for words in (
        "© DLR e.V. 2010-2014",
        "do not incur any liability",
        "protects the Licensor",
        "Copernicus is a trade mark owned by the European Union",
    ):
        assert words in flat, words


def test_truth_7_962_a_work_is_taken_out_by_its_own_footprint_and_no_hill_with_it(reader):
    """The lead's list of 19:46, A2: a work is taken out by its own footprint, found in the
    model, never by a box laid over a hill. On a plain of 20 m, a work of 50 m within the area
    is taken down to the plain; a hill within the same area keeps the model's surface, its top
    too; the land beside the sea keeps its own (the sea is no ground); a work outside the area
    stands; natural ground the work names keeps the model's; and the taking out leaves no
    step the model had not."""
    tool = _tool("build_heights")
    values = np.full((64, 64), 20.0, dtype=np.float32)
    values[30:33, 30:33] = 70.0  # a work of 50 m on ground of 20 m
    values[45, 20] = 70.0  # the same outside the area
    i, j = np.mgrid[0:64, 0:64]
    # a hill of 120 m over 10 samples: its relief within 150 m is over 30 m to its top (a
    # knoll of less relief, narrower than the opening's disk, may lose its top's bump: the
    # rule's limit, said in the works file)
    cone = 20.0 + 120.0 * np.clip(1.0 - np.hypot(i - 20, j - 42) / 10.0, 0.0, None)
    values = np.maximum(values, cone.astype(np.float32))
    values[37:41, 22:51] = 0.0  # the sea, with the plain's land beside it
    m = reader.DemMosaic([reader.DemTile(values, 38, -2, 1.0)])

    def at(r, c):
        return 38 * 3600 - r, -2 * 3600 + c

    def deg(r0, r1, c0, c1):
        (s, w), (n, e) = at(r1, c0), at(r0, c1)
        return {"south": s / 3600, "north": n / 3600, "west": w / 3600, "east": e / 3600}

    box = deg(13, 51, 13, 51)
    works = [{"id": "a-work", "reason": "a test", "area": deg(15, 41, 22, 50)}]
    ground, changed = tool.build_ground(m, box, works)

    def g(r, c, which="ground"):
        la, lo = at(r, c)
        return float(ground.sample(np.array([la]), np.array([lo]), which)[0])

    assert g(31, 31) == pytest.approx(20.0) and g(31, 31, "raw") == pytest.approx(70.0)
    for r in range(12, 29):
        for c in range(32, 52):
            assert g(r, c) == g(r, c, "raw"), (r, c)  # the hill, its top too
    for c in range(22, 51):
        assert g(36, c) == g(36, c, "raw") == pytest.approx(20.0)  # beside the sea
    assert g(45, 20) == pytest.approx(70.0)  # outside the area
    # the whole record, as the build writes it (the old: 49 samples of a box, 9 lowered by
    # 50 m; now the area's 783 samples, the same 9 lowered by 50 m, the hill's 140 m its
    # highest before and after)
    assert changed == [
        {
            "id": "a-work",
            "samples": 783,
            "lowered": 9,
            "highest_before_m": 140.0,
            "highest_after_m": 140.0,
            "lowered_most_m": 50.0,
            "lowered_mean_m": 50.0,
            "lowered_on_relief_over_m": 0,
            "greatest_step_m": {"model": 50.0, "ground": 20.0, "left_by_the_taking_out": 0.0},
        }
    ]
    # natural ground the work names within its area keeps the model's surface
    works[0]["except"] = [{"name": "a hill", "box": deg(29, 33, 29, 33)}]
    ground, changed = tool.build_ground(m, box, works)
    assert g(31, 31) == pytest.approx(70.0)
    assert (changed[0]["samples"], changed[0]["lowered"]) == (783 - 25, 0)


def test_truth_7_963_the_works_file_and_the_steps_the_works_leave_in_the_layer(chart):
    """The lead's list of 19:46, A2. The works by their areas: the tank farm of the valley of
    Escombreras (the tanks east of the first box with it), the town's roofs (its five hills
    kept) and the suburbs' north of it; what stays unmended, with why, the bay's made ground
    said as it is. The build lists each old beside new: no sample lowered on ground of
    relief, and no step left that the model had not of more than 7 m (the boxes left 30.5 m
    along 0.930 W and 17.6 m along 0.965 W). In the layer, across the first boxes' edges, the
    neighbouring samples now differ as the land does."""
    doc = yaml.safe_load((CHARTS / "works" / f"{REGION}.yaml").read_text(encoding="utf-8"))
    works = {w["id"]: w for w in doc["works"]}
    assert set(works) == {
        "escombreras-tanks",
        "escombreras-west-block",
        "cartagena-town-roofs",
        "cartagena-north-roofs",
    }
    assert works["escombreras-tanks"]["area"] == {
        "south": 37.570,
        "north": 37.590,
        "west": -0.945,
        "east": -0.920,
    }
    assert len(works["cartagena-town-roofs"]["except"]) == 5
    assert [u["piece"] for u in doc["unmended"]] == ["cartagena"] * 3
    assert "37.5853 N 0.9997 W" in doc["unmended"][2]["what"]
    assert "made ground" in doc["unmended"][0]["what"]
    assert "quays the chart has as sea" in doc["unmended"][1]["what"]
    f = load_manifest()["regions"][REGION]["heights"]["pieces"]["cartagena"]["figures"]
    listed = {w["id"]: w for w in f["works"]}
    assert set(listed) == set(works)
    # old beside new: by the boxes, the tanks 73.1 m to 50.1 (671 of 754 lowered) and the
    # town 45.3 to 23.0 (4,182 of 5,471); by the footprint, within the wider areas (their
    # highest a hill's, kept), these
    figures = {
        w["id"]: (
            w["samples"],
            w["lowered"],
            w["highest_before_m"],
            w["highest_after_m"],
            w["lowered_most_m"],
            w["lowered_mean_m"],
        )
        for w in listed.values()
    }
    assert figures == {
        "escombreras-tanks": (6643, 1471, 278.1, 278.1, 19.9, 2.6),
        "cartagena-town-roofs": (7207, 3024, 94.4, 94.4, 24.5, 2.8),
        "cartagena-north-roofs": (6820, 3072, 45.3, 40.7, 24.5, 2.4),
        # the block west of the tank farm (the lead's data reader of 12 December)
        "escombreras-west-block": (210, 95, 31.4, 31.4, 20.3, 4.3),
    }
    for w in listed.values():
        assert w["lowered_on_relief_over_m"] == 0, w["id"]
        assert w["greatest_step_m"]["left_by_the_taking_out"] <= 7.0, w["id"]
    # the works' ground itself (the engine's reader of 12 December: each area's highest is
    # a hill's, kept, so the figures above would pass with the works put back): named
    # samples inside each footprint, the layer's height after; the model's, before, is the
    # build's and is written here as a record only, since the model is not in the
    # repository (the layer stands 0.3 m above it, the raise to the chart's datum)
    layer = [x for x in chart.heights if x.key == "1s"][0]
    for work, lat_sec, lon_sec, _model, after in (
        ("escombreras-tanks: the tanks' highest lowered", 135292, -3377, 63.5, 47.3),
        ("escombreras-tanks: the most lowered", 135285, -3352, 44.0, 24.4),
        ("cartagena-town-roofs: the most lowered", 135394, -3549, 34.1, 9.9),
        ("cartagena-town-roofs: the highest lowered", 135345, -3454, 55.3, 44.7),
        ("cartagena-north-roofs: north of the town's area", 135419, -3536, 25.8, 12.8),
        # the block west of the tank farm, its top (the independent reader of d5894c2d: its
        # record's highest is a hill's edge, kept, so only a sample shows it gone)
        ("escombreras-west-block: the block's top", 135253, -3404, 25.2, 5.2),
        ("escombreras-west-block: beside it", 135254, -3404, 24.5, 4.8),
    ):
        got = layer.value(lat_sec + 90 * 3600, lon_sec + 180 * 3600)
        assert got is not None and round(got, 1) == after, (work, got)
        p = Position(lat_sec / 3600, lon_sec / 3600)
        assert round(chart.land_height_at(p), 1) == after, work
    # across the first boxes' edges (37.58111 N along 0.930 W: 30.1 m inside, 60.6 m out)
    for lat, west, east, most in (
        (37.58111, -0.93028, -0.92972, 10.0),
        (37.603, -0.96528, -0.96472, 5.0),
    ):
        a = chart.land_height_at(Position(lat, west))
        b = chart.land_height_at(Position(lat, east))
        assert abs(a - b) < most, (lat, a, b)


def test_truth_7_964_a_ports_piece_holds_every_land_point_above_the_highest_tide(chart, manifest):
    """The lead's ruling of 2026-12-11, 19:46, A1: a port's piece holds EVERY land point above
    the highest tide inside its box, on both its layers; no seen test there (the test of
    13:59 dropped land seen from the harbour: Galeras's face from 585 m, the Podadera's cliff
    from 45 m). Every sample of the 1" layer and every cell of level 2's in the box: held
    exactly where the chart has land above the highest tide."""
    tool = _tool("build_heights")
    top = tool.highest_tide_grid(BOX)
    f = manifest["regions"][REGION]["heights"]["pieces"]["cartagena"]["figures"]
    assert "seen" not in f
    # the town behind the arsenal, west of the town's area: the model's 7 m, not the fill's 27
    behind = Position(37.5966, -0.9963)
    assert chart.elevation_at(behind) > 25.0
    assert 6.0 < chart.land_height_at(behind) < 8.0
    assert (f["1s"]["held"], f["1s"]["intertidal"]) == (82476, 1036)
    assert (f["2"]["held"], f["2"]["intertidal"]) == (9104, 131)
    one = [x for x in chart.heights if x.key == "1s"][0]
    two = [x for x in chart.heights if x.key == "2"][0]
    lv2 = [v for v in chart.levels if v.level == 2][0]
    for key, layer, step, first in (("1s", one, 1.0, 0.0), ("2", two, 3.0, 1.5)):
        r0 = math.ceil(((BOX["south"] + 90) * 3600 - first) / step)
        r1 = math.floor(((BOX["north"] + 90) * 3600 - first) / step)
        c0 = math.ceil(((BOX["west"] + 180) * 3600 - first) / step)
        c1 = math.floor(((BOX["east"] + 180) * 3600 - first) / step)
        held = above = 0
        for r in range(r0, r1 + 1):
            la = (first + r * step) / 3600 - 90
            lons = (first + np.arange(c0, c1 + 1) * step) / 3600 - 180
            tide = np.asarray(top.sample(np.array([la]), lons), float)[0]
            for k, c in enumerate(range(c0, c1 + 1)):
                if key == "1s":
                    ground = chart.elevation_at(Position(la, float(lons[k])))
                else:
                    ground = lv2.value(r, c)
                land = ground is not None and ground > tide[k]
                v = layer.value(r, c)
                assert land == (v is not None), (key, la, float(lons[k]), ground, v)
                held += v is not None
                above += land
        assert held == above == f[key]["held"], key


def _damaged(tmp_path, manifest, how, key="1s"):
    """A copy of the region's heights tiles under `tmp_path`, one tile of layer `key` damaged as
    `how` says, and a chart reading them."""
    import copy
    import shutil

    root = tmp_path / "charts"
    shutil.copytree(CHARTS / "heights", root / "heights")
    (root / "tiles").symlink_to(CHARTS / "tiles")
    for sub in ("features", "coast", "overrides", "works"):
        if (CHARTS / sub).exists():
            (root / sub).symlink_to(CHARTS / sub)
    m = copy.deepcopy(manifest)
    t = m["regions"][REGION]["heights"]["tiles"][key][0]
    path = root / "heights" / key / f"{t['name']}.npz"
    data = bytearray(path.read_bytes())
    if how.startswith("truncated"):
        path.write_bytes(bytes(data[: len(data) // 2]))
    elif how.startswith("a byte flipped"):
        data[len(data) // 2] ^= 0xFF
        path.write_bytes(bytes(data))
    elif how == "missing":
        path.unlink()
    elif how.startswith("too large"):
        n = 20000
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
            with zf.open("heights_dm.npy", "w", force_zip64=True) as f:
                np.lib.format.write_array_header_1_0(
                    f, {"descr": "<u2", "fortran_order": False, "shape": (n, n)}
                )
                f.write(b"\x00" * (1 << 20))
            with zf.open("layer.npy", "w") as f:
                np.lib.format.write_array(f, np.str_(key))
    elif how == "a value 100 m higher" or how.startswith("its corner"):
        with np.load(path, allow_pickle=False) as z:
            members = {k: z[k] for k in z.files}
        if how.startswith("its corner"):
            members["south_sec"] = np.int64(int(members["south_sec"]) + 512)
        else:
            dm = np.cumsum(members["heights_dm"], axis=1, dtype=np.uint16)
            r, c = np.argwhere(dm > 0)[0]
            dm[r, c] += 1000
            members["heights_dm"] = (
                np.diff(dm.astype(np.int32), axis=1, prepend=0) & 0xFFFF
            ).astype(np.uint16)
        with open(path, "wb") as fh:
            np.savez_compressed(fh, **members)
    if how.endswith("and recorded"):
        t["bytes"] = path.stat().st_size
        t["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    chart = Chart(REGION, m, root)
    lat = (int(t["south_sec"]) + 100) / 3600  # 100 seconds inside the tile's corner
    lon = (int(t["west_sec"]) + 100) / 3600
    return chart, Position(lat, lon)


@pytest.mark.parametrize("key", ["1s", "2"])
@pytest.mark.parametrize(
    "how, words",
    [
        ("truncated", "where the manifest records"),
        ("a byte flipped", "SHA-256"),
        ("a value 100 m higher", "manifest records|SHA-256"),
        ("missing", "listed in the manifest and is not on the disk"),
        ("truncated and recorded", "cannot be read"),
        ("a byte flipped and recorded", "cannot be read"),
        ("too large and recorded", "not 512 by 512"),
        ("its corner not its name's, and recorded", "its south_sec is"),
    ],
)
def test_truth_7_965_a_damaged_or_missing_heights_tile_is_a_chart_error_in_words(
    tmp_path, manifest, how, words, key
):
    """The lead's readers' faults: a truncated tile and a flipped byte raised zipfile's own
    error; a tile the manifest lists and the disk lacks was passed over in silence and the
    coarser layer answered (Roldan 452.9 m for 459.3); an array of 20,000 by 20,000 was
    inflated whole (800 MB) before its shape was refused; a tile rebuilt with one value 100 m
    higher loaded in silence and served 214.3 m for 114.3 (the list of 19:46, B1). Each is
    now a `ChartError` naming the tile: its bytes and SHA-256 checked against the manifest's
    on load; and where the manifest records the damaged file itself, the archive, the array's
    shape from its header before its data, and the tile's own members against its name (C3).
    The bound on the work is memory, not the clock. Each fault is planted in a tile of each
    layer (the engine's reader of 12 December: with the check skipped for layer "2" alone,
    every test passed while only a "1s" tile was damaged)."""
    chart, p = _damaged(tmp_path, manifest, how, key)

    def load():
        with pytest.raises(ChartError, match=words):
            chart.land_heights_window("1s", 0, 1, 0, 1)
            for layer in chart.heights:
                n = HEIGHT_TILE_CELLS
                fr, fc = layer.global_index(p.lat_deg, p.lon_deg)
                layer._array(int(fr) // n, int(fc) // n)

    assert _peak_bytes(load) < 20_000_000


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
    # the Podadera's point on the fort's ground (the lead's ruling of 2026-12-12; old:
    # 37.583 N 0.99 W, 72 m off the fort, on its flank), where the layer reads its 90 m
    podadera = chart.feature("podadera-fort")
    assert (podadera.lat_deg, podadera.lon_deg) == (37.5836, -0.9903)
    assert chart.land_height_at(podadera.position) == pytest.approx(90.9, abs=0.05)
    # its place lies among four held samples of the 1" layer, 480.2, 483.3, 482.5 and
    # 481.1 m, 0.08 of a sample north of the first row and 0.84 east of the first column:
    # bilinear, 482.69 m (the model's summit, 483.3 m with the raise, the sample beside it)
    assert chart.land_height_at(roldan.position) == pytest.approx(482.69, abs=0.01)


# ---------------------------------------------------------------------------
# 7-969 to 7-972: channel-west, the second coast (package 147, step 2)
# ---------------------------------------------------------------------------

CW = "channel-west"
CW_BOUNDS = {"south": 48.0, "north": 51.0, "west": -7.0, "east": -3.0}
# the ports' pieces, from where the game is played (the lead's ruling of 2026-12-12, 06:23,
# 3), each its box and its 1" samples held as built
CW_PORTS = {
    "falmouth": ({"south": 50.02, "north": 50.27, "west": -5.22, "east": -4.90}, 652_844),
    "plymouth": ({"south": 50.28, "north": 50.42, "west": -4.28, "east": -4.05}, 227_700),
    "brest": ({"south": 48.25, "north": 48.42, "west": -4.85, "east": -4.40}, 420_981),
    "st-marys": ({"south": 49.85, "north": 49.99, "west": -6.42, "east": -6.22}, 16_087),
    "roscoff": ({"south": 48.55, "north": 48.76, "west": -4.07, "east": -3.78}, 498_387),
    "dartmouth": ({"south": 50.30, "north": 50.50, "west": -3.66, "east": -3.42}, 305_415),
}


# each work's record as built: samples in its area, lowered, the highest before and after,
# the most lowered (m)
RECORDS_CW = {
    "falmouth-docks": (3171, 499, 56.6, 56.0, 8.4),
    "plymouth-town-roofs": (19440, 4854, 106.5, 104.2, 15.7),
    "royal-william-yard": (576, 189, 25.3, 17.6, 11.1),
    "cattewater-east-works": (18697, 4795, 103.7, 103.7, 29.8),
    "brest-town-roofs": (35225, 12545, 112.1, 103.5, 23.0),
    "bloscon-terminal": (990, 194, 20.9, 19.7, 13.4),
}


@pytest.fixture(scope="module")
def cw():
    return load_chart(CW)


def test_truth_7_969_channel_west_holds_every_land_cell_above_the_highest_tide_at_level_2(
    cw, manifest
):
    """The owner's word of 2026-12-12: every land point of the region at full detail. Level
    2's every cell whose centre lies within the region's bounds is held exactly where the
    depth tile's own cell is land above the highest tide, and nowhere else; and the layer's
    bytes as built (the 15 MiB line not reached)."""
    bh = _tool("build_heights")
    spec = manifest["regions"][CW]["heights"]
    piece = spec["pieces"][CW]
    assert piece["layers"] == ["2"] and piece["box"] == CW_BOUNDS
    assert sum(t["bytes"] for t in spec["tiles"]["2"]) == 4_106_681
    layer = [x for x in cw.heights if x.key == "2"][0]
    top = bh.highest_tide_grid(CW_BOUNDS)
    n = HEIGHT_TILE_CELLS
    held = above = 0
    for t in manifest["regions"][CW]["tiles"]["2"]:
        s0, w0 = int(t["south_sec"]), int(t["west_sec"])
        clat = s0 + (np.arange(n) + 0.5) * 3.0
        clon = w0 + (np.arange(n) + 0.5) * 3.0
        rin = (clat >= CW_BOUNDS["south"] * 3600) & (clat <= CW_BOUNDS["north"] * 3600)
        cin = (clon >= CW_BOUNDS["west"] * 3600) & (clon <= CW_BOUNDS["east"] * 3600)
        if not rin.any() or not cin.any():
            continue
        tile = Tile.load(CHARTS / "tiles" / "2" / f"{t['name']}.npz")
        el = tile.elevation[np.ix_(rin, cin)]
        land = np.where(el == tile.nodata, -1e9, el.astype(float) * tile.unit_m)
        CL, CO = np.meshgrid(clat[rin], clon[cin], indexing="ij")
        want = land > bh.at_points(top, CL / 3600.0, CO / 3600.0)
        r0, c0 = (s0 + 90 * 3600) // 3, (w0 + 180 * 3600) // 3
        got = np.isfinite(layer.window(r0, r0 + n, c0, c0 + n)[np.ix_(rin, cin)])
        assert (want == got).all(), (t["name"], int((want != got).sum()))
        held += int(got.sum())
        above += int(want.sum())
    assert held == above == piece["figures"]["2"]["held"] == 3_374_741


def test_truth_7_970_channel_wests_ports_hold_every_land_point_above_the_tide_at_one_second(
    cw, manifest
):
    """The ports' pieces at 1", from where the game is played: Falmouth with Carrick Road,
    Plymouth with the Sound and Cawsand Bay, Brest with the Goulet, Bertheaume and Camaret,
    St Mary's, Roscoff with the river of Morlaix, Dartmouth with Torbay. At 3,000 samples
    drawn in each box, a sample is held exactly where the chart's finest level has land
    above the highest tide; the samples held and the bytes as built."""
    bh = _tool("build_heights")
    spec = manifest["regions"][CW]["heights"]
    pieces = {k: v for k, v in spec["pieces"].items() if k != CW}
    assert {k: (v["box"], v["layers"]) for k, v in pieces.items()} == {
        k: (box, ["1s"]) for k, (box, _) in CW_PORTS.items()
    }
    assert sum(t["bytes"] for t in spec["tiles"]["1s"]) == 2_206_067
    layer = [x for x in cw.heights if x.key == "1s"][0]
    rng = np.random.default_rng(970)
    for name, (box, held) in CW_PORTS.items():
        assert pieces[name]["figures"]["1s"]["held"] == held, name
        top = bh.highest_tide_grid(box)
        la = rng.integers(math.ceil(box["south"] * 3600), math.floor(box["north"] * 3600) + 1, 3000)
        lo = rng.integers(math.ceil(box["west"] * 3600), math.floor(box["east"] * 3600) + 1, 3000)
        tide = bh.at_points(top, (la / 3600.0)[:, None], (lo / 3600.0)[:, None])[:, 0]
        both = 0
        for a, b, t in zip(la, lo, tide, strict=True):
            e = cw.elevation_at(Position(a / 3600.0, b / 3600.0))
            want = e is not None and e > t
            got = layer.value(int(a) + 90 * 3600, int(b) + 180 * 3600) is not None
            assert want == got, (name, a / 3600.0, b / 3600.0, e, float(t))
            both += want
        assert both > 100, name


def test_truth_7_971_channel_wests_works_by_the_period_and_by_place(cw, manifest):
    """The lead's ruling of 2026-12-12, 06:23, 4: the game's years are 1792 to 1825; what
    stood stays, what is later goes; a town's roofs go whatever its age, as at Cartagena.
    The works by their areas, the period's works excepted by name (Brest's arsenal on the
    Penfeld, Pendennis Castle, Mount Batten's tower); each work's record as built, none
    lowered on ground of relief; and at a named sample in each, the model's height before
    (a record: the model is not in the repository) beside the layer's after."""
    doc = yaml.safe_load((CHARTS / "works" / f"{CW}.yaml").read_text(encoding="utf-8"))
    works = {w["id"]: w for w in doc["works"]}
    excepted = " ".join(x["name"] for w in works.values() for x in w.get("except") or [])
    for name in ("the arsenal", "Pendennis Castle", "Mount Batten's tower"):
        assert name in excepted, name
    assert {u["piece"] for u in doc["unmended"]} == {"plymouth", "dartmouth", "st-marys", "roscoff"}
    pieces = manifest["regions"][CW]["heights"]["pieces"]
    listed = {w["id"]: w for p in pieces.values() for w in p["figures"]["works"]}
    assert set(listed) == set(works)
    assert {
        k: (
            w["samples"],
            w["lowered"],
            w["highest_before_m"],
            w["highest_after_m"],
            w["lowered_most_m"],
        )
        for k, w in listed.items()
    } == RECORDS_CW
    for w in listed.values():
        assert w["lowered_on_relief_over_m"] == 0, w["id"]
    layer = [x for x in cw.heights if x.key == "1s"][0]
    for work, lat_sec, lon_sec, _model, after in (
        ("brest-town-roofs", 174204, -16305, 105.8, 86.9),
        ("plymouth-town-roofs", 181341, -14898, 39.5, 27.0),
        ("cattewater-east-works: the cement works", 181336, -14734, 43.6, 17.1),
        ("falmouth-docks: the sheds", 180531, -18225, 30.8, 26.7),
    ):
        got = layer.value(lat_sec + 90 * 3600, lon_sec + 180 * 3600)
        assert got is not None and round(got, 1) == after, (work, got)


def test_truth_7_972_the_sound_has_no_breakwater_and_no_height_stands_on_its_line(cw):
    """The lead's ruling of 2026-12-12, 06:23, 4: the heights follow the depth chart at the
    Plymouth breakwater (begun 1812, finished 1841), and no depth tile is changed for it. The
    chart's harbour patch has the Sound without it, six fathoms at low water springs by
    White's soundings about the work; along the work's line today (about 50.3340 N 4.1585 W
    to 50.3352 N 4.1420 W) the chart reads water. And the layers hold nothing there, read by
    their own values, every 1" sample and every level-2 cell of a corridor about the line
    (the lead's list of 2026-12-17, 3b; old: the point reader alone, which reads a water
    corner as the datum and could not see a height held there)."""
    patch = (CHARTS / "overrides" / CW / "plymouth-cawsand.yaml").read_text(encoding="utf-8")
    assert "the Sound without the breakwater" in patch
    for la, lo in zip(
        np.linspace(50.3340, 50.3352, 9), np.linspace(-4.1585, -4.1420, 9), strict=True
    ):
        p = Position(float(la), float(lo))
        assert cw.elevation_at(p) < -10.0, p
        assert cw.land_height_at(p) is None, p
    corridor = {"south": 50.3325, "north": 50.3367, "west": -4.1610, "east": -4.1395}
    for key in ("1s", "2"):
        step, offset = HEIGHT_LAYERS[key]
        layer = [x for x in cw.heights if x.key == key][0]
        r0 = math.ceil((corridor["south"] + 90) * 3600 / step - offset)
        r1 = math.floor((corridor["north"] + 90) * 3600 / step - offset)
        c0 = math.ceil((corridor["west"] + 180) * 3600 / step - offset)
        c1 = math.floor((corridor["east"] + 180) * 3600 / step - offset)
        cells = [(r, c) for r in range(r0, r1 + 1) for c in range(c0, c1 + 1)]
        assert len(cells) > (100 if key == "1s" else 10), key
        held = [(r, c) for r, c in cells if layer.value(r, c) is not None]
        assert held == [], (key, held[:5])


def test_truth_7_973_the_builder_refuses_a_box_past_its_tiles_or_a_shared_tile_and_leaves_none(
    manifest, tmp_path
):
    """The lead's list of 2026-12-17, 2 and 5. Falmouth's piece ran past its one tile to
    4.90 W and was built flat at the floor there; level 2's column at 3.0004 W read nought
    from tiles never fetched. The builder now refuses, in words naming the tile, a piece whose
    box and reach meet a model tile it names neither as its own nor as sea; refuses a tile
    named sea that the cache holds; refuses two pieces that would write the same tile; and
    a rebuild that writes a tile no more removes its listing and its file."""
    import copy
    import shutil

    bh = _tool("build_heights")
    for piece in bh.PIECES:
        bh.check_tiles(piece, bh.PIECES[piece])
    falmouth = copy.deepcopy(bh.PIECES["falmouth"])
    falmouth["tiles"].remove("Copernicus_DSM_COG_10_N50_00_W005_00_DEM")
    with pytest.raises(SystemExit, match="N50_00_W005"):
        bh.check_tiles("falmouth", falmouth)
    region = copy.deepcopy(bh.PIECES[CW])
    region["tiles"].remove("Copernicus_DSM_COG_10_N50_00_W003_00_DEM")
    with pytest.raises(SystemExit, match="N50_00_W003"):
        bh.check_tiles(CW, region)
    # a tile named sea that the cache holds is the model's
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / "Copernicus_DSM_COG_10_N50_00_W007_00_DEM.tif").write_bytes(b"II*\x00")
    with pytest.raises(SystemExit, match="named as sea but the cache holds it"):
        bh.confirm_sea(["Copernicus_DSM_COG_10_N50_00_W007_00_DEM"], cache, False, [])
    # two pieces writing one tile
    moved = copy.deepcopy(bh.PIECES["plymouth"])
    moved["box"] = dict(bh.PIECES["falmouth"]["box"])
    with pytest.raises(SystemExit, match="falmouth"):
        bh.check_shared("plymouth-moved", moved, manifest)
    for piece in bh.PIECES:
        bh.check_shared(piece, bh.PIECES[piece], manifest)
    # a rebuild that writes none of St Mary's tiles removes them, their listing and file
    root = tmp_path / "charts"
    shutil.copytree(CHARTS / "heights", root / "heights")
    shutil.copy(CHARTS / "manifest.yaml", root / "manifest.yaml")
    box = bh.PIECES["st-marys"]["box"]
    before = {t["name"] for t in manifest["regions"][CW]["heights"]["tiles"]["1s"]}
    theirs = bh.layer_tiles("1s", box) & before
    assert theirs and all((root / "heights" / "1s" / f"{n}.npz").exists() for n in theirs)
    bh.write_manifest(
        root,
        CW,
        "st-marys",
        box,
        {"1s": [], "2": []},
        [],
        {"1s": {"held": 0}, "works": []},
        ("1s",),
    )
    after = load_manifest(root)["regions"][CW]["heights"]["tiles"]["1s"]
    assert {t["name"] for t in after} == before - theirs
    assert not any((root / "heights" / "1s" / f"{n}.npz").exists() for n in theirs)
    others = before - theirs
    assert all((root / "heights" / "1s" / f"{n}.npz").exists() for n in others)


def test_truth_7_974_every_sample_of_channel_wests_ports_is_held_exactly_where_the_chart_has_land(
    cw,
):
    """The lead's list of 2026-12-17, 3a: as Cartagena has (7-964), every 1" sample of the
    six ports' pieces, not a sample of them: held exactly where the chart's finest level has
    land above the highest tide, and nowhere else (a height planted on a sea sample in
    Plymouth Sound fails here)."""
    bh = _tool("build_heights")
    layer = [x for x in cw.heights if x.key == "1s"][0]
    for name, (box, held) in CW_PORTS.items():
        lat = np.arange(math.ceil(box["south"] * 3600), math.floor(box["north"] * 3600) + 1)
        lon = np.arange(math.ceil(box["west"] * 3600), math.floor(box["east"] * 3600) + 1)
        tide = bh.at_points(
            bh.highest_tide_grid(box),
            np.repeat((lat / 3600.0)[:, None], lon.size, 1),
            np.repeat((lon / 3600.0)[None, :], lat.size, 0),
        )
        got = np.isfinite(
            layer.window(
                int(lat[0]) + 90 * 3600,
                int(lat[-1]) + 90 * 3600 + 1,
                int(lon[0]) + 180 * 3600,
                int(lon[-1]) + 180 * 3600 + 1,
            )
        )
        count = 0
        for i, a in enumerate(lat):
            for j, b in enumerate(lon):
                e = cw.elevation_at(Position(a / 3600.0, b / 3600.0))
                want = e is not None and e > tide[i, j]
                assert want == bool(got[i, j]), (name, a / 3600.0, b / 3600.0, e)
                count += want
        assert count == held, name


def _highest(layer, key, lat, lon, radius_m):
    """The highest value the layer holds within `radius_m` of a point."""
    step, offset = HEIGHT_LAYERS[key]
    cos = math.cos(math.radians(lat))
    dr = radius_m / 30.87 / step
    r_c = (lat + 90) * 3600 / step - offset
    c_c = (lon + 180) * 3600 / step - offset
    best = None
    for r in range(int(r_c - dr) - 1, int(r_c + dr) + 2):
        for c in range(int(c_c - dr / cos) - 1, int(c_c + dr / cos) + 2):
            la = (r + offset) * step / 3600 - 90
            lo = (c + offset) * step / 3600 - 180
            if math.hypot((la - lat) * 111120, (lo - lon) * 111120 * cos) > radius_m:
                continue
            v = layer.value(r, c)
            if v is not None and (best is None or v > best):
                best = v
    return best


# Heads and summits by named sources: (place, its point, the radius read, the source's
# figure and band, and per layer the value measured, held within 0.2 m). Each band is the
# lead's contradiction bound about the source's figure (the greater of a tenth and 5 m),
# unless said
HEADS = (
    # Nare Head, east of 5 W in Falmouth's fine piece (the lead's list of 2026-12-17, 1: the
    # piece was flat at 6.2 m there); the features' figure, Imray 1874 p. 87
    ("nare head", 50.2105, -4.92, 1000.0, (90.0, 110.0), {"1s": 107.2, "2": 105.6}),
    # Rame Head, White 1835 pp. 27 to 32 (the features' 100 m)
    ("rame head", 50.3155, -4.2245, 300.0, (90.0, 110.0), {"1s": 98.5, "2": 97.8}),
    # the Pointe de St Mathieu, Faden 1793 pp. 55 to 56 (the features' 30 m); the band runs
    # higher, the surface model carrying the abbey's ruins and the light tower of 1835
    ("st mathieu", 48.3318, -4.7705, 300.0, (25.0, 45.0), {"1s": 38.6, "2": 37.1}),
    # Menez-Hom, 330 m as the maps give it (FROM MEMORY), level 2 alone (no fine piece)
    ("menez-hom", 48.2196, -4.2346, 500.0, (297.0, 363.0), {"2": 329.3}),
    # the Dodman, White 1835 p. 28: "a precipitous bluff 380 feet above the sea" (115.8 m)
    ("the dodman", 50.2185, -4.802, 300.0, (104.2, 127.4), {"2": 115.4}),
)


def test_truth_7_975_heads_and_summits_stand_at_their_sources_heights_in_both_layers(cw):
    """The lead's list of 2026-12-17, 3c: known heads and summits pinned by value from named
    sources, in the fine pieces and in level 2. Nare Head pins Falmouth's piece east of 5 W
    (defect 1). Level 2's column at 3.0004 W pins defect 2 by its state: it stands with its
    western neighbour (it stood 23.9 m below it in the mean when the tiles east of 3 W were
    not read), and its values as the model gives them (no source names a height on that
    line: the source is the model's, its tiles in the manifest by their SHA-256)."""
    for place, lat, lon, radius, (low, high), values in HEADS:
        for key, value in values.items():
            layer = [x for x in cw.heights if x.key == key][0]
            got = _highest(layer, key, lat, lon, radius)
            assert got is not None and low <= got <= high, (place, key, got)
            assert abs(got - value) <= 0.2, (place, key, got)
    layer = [x for x in cw.heights if x.key == "2"][0]
    rows = (int(138 * 1200), int(141 * 1200))
    a = layer.window(rows[0], rows[1], 212398, 212400)  # 3.0013 W and 3.0004 W
    column, west = a[:, 1], a[:, 0]
    both = np.isfinite(column) & np.isfinite(west)
    assert int(np.isfinite(column).sum()) == 1279
    assert abs(float(np.mean(column[both] - west[both]))) <= 2.0
    assert abs(float(np.nanmean(column)) - 145.819) <= 0.01
    k = int(np.nanargmax(column))
    assert (
        abs(float(column[k]) - 305.7) <= 0.2
        and abs((rows[0] + k + 0.5) / 1200 - 90 - 48.22792) < 1e-4
    )


# Each work's samples held by value: in its area (its exceptions out), in a ring 15" about it
# clear of every area, and in its exceptions: (the piece, the count and the mean the layer
# holds, and the mean the model would give without the works, as a record). The ring's and
# the exceptions' means are the model's own: nothing outside a work's area is lowered
WORKS_BY_VALUE = {
    "escombreras-tanks": ("cartagena", {"area": (6643, 53.253), "ring": (4516, 103.775)}, 53.841),
    "escombreras-west-block": ("cartagena", {"area": (210, 5.716), "ring": (1604, 33.955)}, 7.685),
    "cartagena-town-roofs": (
        "cartagena",
        {"area": (6716, 11.838), "ring": (4081, 38.681), "except": (1286, 20.446)},
        13.09,
    ),
    "cartagena-north-roofs": (
        "cartagena",
        {"area": (6820, 13.323), "ring": (2571, 26.578)},
        14.412,
    ),
    "falmouth-docks": (
        "falmouth",
        {"area": (793, 23.289), "ring": (1010, 37.101), "except": (77, 26.808)},
        23.866,
    ),
    "plymouth-town-roofs": ("plymouth", {"area": (19073, 37.566), "ring": (6299, 48.84)}, 37.973),
    "royal-william-yard": ("plymouth", {"area": (2, 7.05), "ring": (75, 14.213)}, 7.65),
    "cattewater-east-works": (
        "plymouth",
        {"area": (16040, 27.686), "ring": (7344, 43.049)},
        28.446,
    ),
    "brest-town-roofs": (
        "brest",
        {"area": (33691, 67.499), "ring": (4874, 51.508), "except": (7766, 37.435)},
        68.235,
    ),
    "bloscon-terminal": ("roscoff", {"area": (63, 17.34), "ring": (518, 22.646)}, 17.354),
}


def test_truth_7_976_every_work_lowers_its_own_area_and_nothing_outside_it(chart, cw):
    """The lead's list of 2026-12-17, 3d: every work's area checked by value against the
    model with and without it, both regions: the area's held samples stand at the mean the
    works give, under the model's; the ring about it and the natural ground it excepts stand
    at the model's own (a work not applied, or its lowering spilled north of its area, fails
    here)."""
    bh = _tool("build_heights")
    region_of = {"cartagena": (chart, REGION)}
    for name in CW_PORTS:
        region_of[name] = (cw, CW)
    for wid, (piece, parts, without) in WORKS_BY_VALUE.items():
        ch, region = region_of[piece]
        doc = yaml.safe_load((CHARTS / "works" / f"{region}.yaml").read_text(encoding="utf-8"))
        works = {w["id"]: w for w in doc["works"]}
        box = bh.PIECES[piece]["box"]
        layer = [x for x in ch.heights if x.key == "1s"][0]
        lat = np.arange(math.ceil(box["south"] * 3600), math.floor(box["north"] * 3600) + 1)
        lon = np.arange(math.ceil(box["west"] * 3600), math.floor(box["east"] * 3600) + 1)
        LA, LO = np.meshgrid(lat, lon, indexing="ij")
        v = layer.window(
            int(lat[0]) + 90 * 3600,
            int(lat[-1]) + 90 * 3600 + 1,
            int(lon[0]) + 180 * 3600,
            int(lon[-1]) + 180 * 3600 + 1,
        )
        held = np.isfinite(v)
        w = works[wid]
        area = bh._in_box(LA, LO, w["area"])
        exc = np.zeros(LA.shape, bool)
        for x in w.get("except") or []:
            exc |= bh._in_box(LA, LO, x["box"])
        anyarea = np.zeros(LA.shape, bool)
        for x in works.values():
            anyarea |= bh._in_box(LA, LO, x["area"])
        b, r = w["area"], 15 / 3600
        big = bh._in_box(
            LA,
            LO,
            {
                "south": b["south"] - r,
                "north": b["north"] + r,
                "west": b["west"] - r * 1.3,
                "east": b["east"] + r * 1.3,
            },
        )
        masks = {"area": area & ~exc & held, "ring": big & ~anyarea & held, "except": exc & held}
        for part, (count, mean) in parts.items():
            m = masks[part]
            assert int(m.sum()) == count, (wid, part, int(m.sum()))
            assert abs(float(v[m].mean()) - mean) <= 0.01, (wid, part, float(v[m].mean()))
        assert parts["area"][1] < without, wid


# Every heights tile by its held samples and the mean of what it holds (m): a tile scaled,
# shifted or rebuilt with other values fails by its mean, and a mask moved by its count
TILES_BY_VALUE = {
    "1s/134752_-3392": (4947, 91.89),
    "1s/134752_-3904": (2829, 39.6),
    "1s/135264_-3392": (13689, 80.03),
    "1s/135264_-3904": (61011, 78.46),
    "1s/173664_-16192": (65837, 56.04),
    "1s/173664_-16704": (111869, 54.49),
    "1s/173664_-17216": (68242, 48.41),
    "1s/173664_-17728": (16, 7.76),
    "1s/174176_-16192": (38009, 66.4),
    "1s/174176_-16704": (68209, 60.29),
    "1s/174176_-17216": (67433, 72.54),
    "1s/174176_-17728": (1366, 38.62),
    "1s/174688_-13632": (10500, 85.53),
    "1s/174688_-14144": (194053, 71.18),
    "1s/174688_-14656": (207922, 67.51),
    "1s/175200_-13632": (3178, 74.98),
    "1s/175200_-14144": (33261, 59.99),
    "1s/175200_-14656": (49473, 31.64),
    "1s/179296_-22848": (8303, 26.57),
    "1s/179296_-23360": (364, 16.91),
    "1s/179808_-18240": (1307, 30.17),
    "1s/179808_-18752": (118489, 77.57),
    "1s/179808_-19264": (9920, 71.0),
    "1s/179808_-22848": (6278, 20.34),
    "1s/179808_-23360": (1142, 17.63),
    "1s/180320_-17728": (9504, 79.12),
    "1s/180320_-18240": (92956, 47.74),
    "1s/180320_-18752": (239705, 93.51),
    "1s/180320_-19264": (20480, 144.86),
    "1s/180832_-13120": (76969, 105.08),
    "1s/180832_-13632": (14784, 120.21),
    "1s/180832_-14656": (20275, 59.79),
    "1s/180832_-15168": (57188, 57.82),
    "1s/180832_-15680": (28399, 61.32),
    "1s/180832_-17728": (12549, 68.75),
    "1s/180832_-18240": (70102, 51.95),
    "1s/180832_-18752": (72192, 93.31),
    "1s/180832_-19264": (5640, 128.52),
    "1s/181344_-12608": (2990, 46.18),
    "1s/181344_-13120": (185245, 75.95),
    "1s/181344_-13632": (25427, 68.06),
    "1s/181344_-14656": (13013, 66.84),
    "1s/181344_-15168": (74337, 54.89),
    "1s/181344_-15680": (34488, 48.04),
    "2/133728_-4416": (866, 72.42),
    "2/135264_-4416": (8238, 78.97),
    "2/172128_-12096": (124416, 183.3),
    "2/172128_-13632": (147456, 174.69),
    "2/172128_-15168": (147429, 122.42),
    "2/172128_-16704": (79061, 76.03),
    "2/172128_-18240": (4074, 55.5),
    "2/173664_-12096": (221184, 194.6),
    "2/173664_-13632": (262132, 166.38),
    "2/173664_-15168": (257530, 131.93),
    "2/173664_-16704": (195606, 67.11),
    "2/173664_-18240": (41560, 56.6),
    "2/173664_-19776": (1738, 27.37),
    "2/175200_-12096": (87525, 64.19),
    "2/175200_-13632": (51220, 76.64),
    "2/175200_-15168": (12011, 39.21),
    "2/175200_-16704": (162, 16.93),
    "2/178272_-22848": (918, 26.58),
    "2/178272_-24384": (44, 16.02),
    "2/179808_-13632": (39182, 98.77),
    "2/179808_-15168": (46250, 72.92),
    "2/179808_-16704": (18263, 81.57),
    "2/179808_-18240": (79732, 79.21),
    "2/179808_-19776": (141197, 87.93),
    "2/179808_-21312": (36604, 120.9),
    "2/179808_-22848": (701, 20.02),
    "2/179808_-24384": (134, 17.14),
    "2/181344_-12096": (64799, 104.75),
    "2/181344_-13632": (206999, 104.5),
    "2/181344_-15168": (259806, 248.87),
    "2/181344_-16704": (256974, 147.69),
    "2/181344_-18240": (139239, 118.8),
    "2/181344_-19776": (4778, 45.39),
    "2/182880_-12096": (103680, 156.67),
    "2/182880_-13632": (122880, 158.12),
    "2/182880_-15168": (122875, 126.29),
    "2/182880_-16704": (96582, 145.16),
}


def test_truth_7_977_every_heights_tile_holds_its_count_and_its_mean(manifest):
    """The lead's list of 2026-12-17, 3: the values pinned by states, counts and bands, not
    by their digests (a level-2 tile and a Dartmouth fine tile scaled by 1.01, their totals
    re-recorded, passed every test). Each tile's held samples counted, and their mean within
    a centimetre."""
    seen = {}
    for region, e in manifest["regions"].items():
        spec = e.get("heights")
        if not spec:
            continue
        ch = load_chart(region)
        for key, tiles in spec["tiles"].items():
            layer = [x for x in ch.heights if x.key == key][0]
            step, _ = HEIGHT_LAYERS[key]
            span = int(step * HEIGHT_TILE_CELLS)
            n = HEIGHT_TILE_CELLS
            for t in tiles:
                r0 = (int(t["south_sec"]) + 90 * 3600) // span * n
                c0 = (int(t["west_sec"]) + 180 * 3600) // span * n
                w = layer.window(r0, r0 + n, c0, c0 + n)
                f = np.isfinite(w)
                seen[f"{key}/{t['name']}"] = (int(f.sum()), float(w[f].mean()))
    assert set(seen) == set(TILES_BY_VALUE)
    for name, (count, mean) in TILES_BY_VALUE.items():
        assert seen[name][0] == count, (name, seen[name][0])
        assert abs(seen[name][1] - mean) <= 0.01, (name, seen[name][1])


def test_truth_7_1004_a_height_tile_moves_the_stamp_by_its_line_in_the_manifest(tmp_path, manifest):
    """The heights' tiles out of the rules' fingerprint (the lead's 2026-12-18, 06:34): the
    fingerprint no longer reads them, so a tile changed by one byte, with the manifest
    rebuilt (its bytes and SHA-256 written again, as `write_manifest` writes them), moves the
    stamp by the manifest's line; a tile changed WITHOUT the manifest rebuilt is refused by
    the chart's reader, its bytes and SHA-256 checked against the manifest's (7-965). Here
    on a tree of one rule, the manifest's entry for one of channel-west's real tiles and that
    tile."""
    from freesail.core import world as world_mod

    bh = _tool("build_heights")
    spec = manifest["regions"][CW]["heights"]
    entry = dict(spec["tiles"]["1s"][0])
    src = CHARTS / "heights" / "1s" / f"{entry['name']}.npz"
    assert entry["sha256"] == bh.sha256_of(src) and entry["bytes"] == src.stat().st_size
    root = tmp_path / "tree"
    (root / "freesail").mkdir(parents=True)
    (root / "freesail" / "rules.py").write_bytes(b"x = 1\n")
    tile = root / "data" / "charts" / "heights" / "1s" / f"{entry['name']}.npz"
    tile.parent.mkdir(parents=True)
    tile.write_bytes(src.read_bytes())
    listed = root / "data" / "charts" / "manifest.yaml"

    def write(e: dict) -> None:
        doc = {"regions": {CW: {"heights": {"tiles": {"1s": [e]}}}}}
        listed.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")

    write(entry)
    first = world_mod.fingerprint_of(root)
    raw = bytearray(tile.read_bytes())
    raw[len(raw) // 2] ^= 0x01
    tile.write_bytes(bytes(raw))
    assert world_mod.fingerprint_of(root) == first  # the tile is not read
    assert bh.sha256_of(tile) != entry["sha256"]  # and 7-965's reader refuses it so
    write({**entry, "bytes": tile.stat().st_size, "sha256": bh.sha256_of(tile)})
    assert world_mod.fingerprint_of(root) != first  # the manifest rebuilt moves the stamp
