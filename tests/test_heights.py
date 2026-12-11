"""Package 147, step 1: the land's heights for the view, Cartagena's piece.

The heights are a layer of their own (`data/charts/heights/`), never written into the depth
tiles the game sails by: within a cell of the shore the depth lookup is bilinear between cell
centres, so a land cell's height enters the water's depth beside it (step 0's measure: a track's
least at Setubal from 1.13 m to -2.56 m). Truths 7-950 to 7-969 are this package's.

- The reader of the model's tiles (`tools/dem_reader.py`) refuses all but the expected layout.
- The layer holds only the chart's own land above the highest tide, in uint16 decimetres.
- `Chart.land_height_at` reads it; no reader of depth does.
- The source, its notice and its liability sentence stand in the manifest and the about text.
- Cartagena's pins (the method's Part 3, step 9) hold on both grids.
"""

from __future__ import annotations

import hashlib
import importlib
import math
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
import pytest
import yaml

from freesail.world.chart import (
    HEIGHT_LAYERS,
    HEIGHT_TILE_CELLS,
    HEIGHT_UNIT_M,
    Chart,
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


def test_truth_7_955_no_depth_tile_moved_and_no_reader_of_depth_reads_the_heights(manifest, chart):
    """Every depth tile of the region is the file its manifest line records; and the depth
    readers answer the same with the layer gone as with it, at the piece's points."""
    for lv, entries in manifest["regions"][REGION]["tiles"].items():
        for t in entries:
            p = CHARTS / "tiles" / str(lv) / f"{t['name']}.npz"
            if "sha256" in t:
                assert hashlib.sha256(p.read_bytes()).hexdigest() == t["sha256"], p
            assert p.stat().st_size == t["bytes"], p
    bare = Chart(REGION, manifest)  # its own, not the loader's shared chart
    bare.heights = []
    rng = np.random.default_rng(147)
    for lat, lon in zip(
        rng.uniform(37.54, 37.62, 400), rng.uniform(-1.06, -0.92, 400), strict=True
    ):
        p = Position(float(lat), float(lon))
        assert chart.depth_at(p) == bare.depth_at(p)
        assert chart.elevation_at(p) == bare.elevation_at(p)
    a, b = Position(37.55, -0.99), Position(37.60, -0.975)
    assert chart.least_depth_along(a, b) == bare.least_depth_along(a, b)


def test_truth_7_956_the_layer_holds_only_the_charts_land_above_the_highest_tide(chart):
    """Every value the layer holds stands where the chart's own tiles have land above the
    highest tide the game's water reaches, and at least a decimetre over that tide; the sea
    and the intertidal hold nothing."""
    tool = _tool("build_heights")
    top = tool.highest_tide_grid(BOX)
    for layer in chart.heights:
        step, offset = HEIGHT_LAYERS[layer.key]
        r0 = math.ceil((BOX["south"] + 90) * 3600 / step - offset)
        r1 = math.floor((BOX["north"] + 90) * 3600 / step - offset) + 1
        c0 = math.ceil((BOX["west"] + 180) * 3600 / step - offset)
        c1 = math.floor((BOX["east"] + 180) * 3600 / step - offset) + 1
        w = chart.land_heights_window(layer.key, r0, r1, c0, c1)
        rows, cols = np.nonzero(np.isfinite(w))
        assert len(rows) > 1000, layer.key
        pick = np.random.default_rng(956).choice(len(rows), 1500, replace=False)
        for k in pick:
            r, c = rows[k] + r0, cols[k] + c0
            lat = (r + offset) * step / 3600 - 90
            lon = (c + offset) * step / 3600 - 180
            tide = float(top.sample(np.array([lat]), np.array([lon]))[0][0])
            if layer.key == "1s":
                ground = chart.elevation_at(Position(lat, lon))
            else:
                lv = [v for v in chart.levels if v.level == 2][0]
                ground = lv.value(r, c)
            assert ground is not None and ground > tide, (layer.key, lat, lon, ground, tide)
            assert w[rows[k], cols[k]] >= tide + 0.1 - 1e-6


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
    # outside the piece the depth tiles' own reading, and never below the datum on land
    outside = Position(37.6, -1.2)
    e = chart.elevation_at(outside)
    assert e is not None and e > 0 and chart.land_height_at(outside) == e
    for lat, lon in zip(
        np.linspace(37.541, 37.619, 60), np.linspace(-1.059, -0.921, 60), strict=True
    ):
        p = Position(float(lat), float(lon))
        v = chart.land_height_at(p)
        assert (v is None) == ((chart.elevation_at(p) or -1.0) < 0.0)
        assert v is None or v >= 0.0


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
    w = chart.land_heights_window("1s", r0, r1, c0, c1)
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
    )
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
    # the about text the game shows is the manifest's attribution
    for words in (NOTICE, LIABILITY):
        assert words in s["attribution"]
        assert words in manifest["attribution"]
        assert words in chart.attribution()
    tool = _tool("build_charts")
    assert manifest["attribution"] == tool.attribution_text()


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
        }
    ]


def test_truth_7_963_the_works_file_names_its_rule_and_what_stays_unmended():
    doc = yaml.safe_load((CHARTS / "works" / f"{REGION}.yaml").read_text(encoding="utf-8"))
    assert doc["works"] == []
    assert [u["piece"] for u in doc["unmended"]] == ["cartagena"]
    assert "Escombreras" in doc["unmended"][0]["what"]
