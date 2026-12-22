"""The chart's building tools held to their rules on cases made here, and the built tiles held to
the sheets (package 147, the second reading of step 4). The reader broke the building tool and its
helpers in eight ways, and one was caught: the tests read the committed tiles, which a broken tool
had not written. He put Plymouth Sound 1.6 m too deep in the tiles, which is what the wrong sign of
a sheet's low water had done to every patch (carried fault 130), and every test passed.

- 7-1017: every patch of every sheet, in every region, read from the built tiles: a sounding `d`
  taken at a low water standing `above` over the chart's datum is ground at `above - d`; and the
  reader's plant is found.
- 7-1018: the tools' own rules, each on a made case: a sheet's file read; the marks' ground laid on
  its own cells, raising and never lowering; a level built whole, with its sheet, its ground, its
  records and its seam; a tile saved; a body kept in its bounds; the ground derived from a chart
  without it, from a whole land model and with the ways' beds first.
- 7-1019: the records of the tiles: a tile that is not its record's stops a build; a build that dies
  leaves the last manifest; the heights' builder runs with a heights tile lost.
"""

from __future__ import annotations

import copy
import hashlib
import importlib
import sys
import zipfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import yaml

from freesail.world.chart import Chart, ChartError, Tile, load_manifest

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "data" / "charts"
CW = "channel-west"
# The sheets' units, in metres, given again here and not read from the tool: the fathom of six
# feet, Bellin's brasse and Tofiño's braza (docs/references/Charts.md)
UNITS = {
    "metres": 1.0,
    "m": 1.0,
    "feet": 0.3048,
    "fathoms": 1.8288,
    "brasses": 1.624,
    "brazas": 1.67181,
}


def _tool(name: str):
    if str(ROOT / "tools") not in sys.path:
        sys.path.insert(0, str(ROOT / "tools"))
    return importlib.import_module(name)


@pytest.fixture(scope="module")
def bc():
    return _tool("build_charts")


@pytest.fixture(scope="module")
def mg():
    return _tool("marks_ground")


@pytest.fixture(scope="module")
def bh():
    return _tool("build_heights")


# -- 7-1017: every sheet's patches, from the built tiles ---------------------------------------


def _patches_by_hand(region: str) -> list[tuple[str, float, np.ndarray]]:
    """(its name, the ground it gives, its polygon) of each patch of a region's sheets, in the order
    they are laid; the arithmetic is this test's own."""
    out = []
    for path in sorted((CHARTS / "overrides" / region).glob("*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        above = float(doc["datum_above_chart_datum_m"])
        for p in doc.get("patches") or []:
            unit = UNITS[p.get("units") or doc["units"]]
            if p["kind"] == "land":
                ground = float(p["height_m"])
            elif p["kind"] == "drying":
                ground = above + float(p["drying_height"]) * unit
            else:
                ground = above - float(p["depth"]) * unit
            out.append((f"{path.stem}: {p['name']}", ground, np.array(p["polygon"], dtype=float)))
    return out


def _sheets_amiss(region: str, spec: dict, bc, load, only=None) -> tuple[dict, dict]:
    """Every cell of the region's tiles at both levels (or of the tiles `only` names) whose centre a
    sheet's patch covers, and that no later patch, no way's water and none of the marks' ground
    does, against the sheet: (the cells read, by patch; the first cell amiss, by patch). A centre
    on a polygon's own edge is either side's and is not read."""
    patches = _patches_by_hand(region)
    ways = bc.load_ways(region)
    beds = bc.load_beds(region)
    listed = [r for e in bc.load_ground(region) for r in e["runs"]]
    read = {name: 0 for name, _, _ in patches}
    amiss: dict[str, str] = {}
    for level, cell in ((2, 3.0), (3, 0.5)):
        for name in sorted({t["name"] for t in spec["tiles"][str(level)]}):
            if only is not None and (level, name) not in only:
                continue
            south, west = (int(x) for x in name.split("_"))
            lats = (south + (np.arange(512) + 0.5) * cell) / 3600
            lons = (west + (np.arange(512) + 0.5) * cell) / 3600
            want = np.full((512, 512), np.nan)
            whose = np.full((512, 512), -1)
            for n, (_, ground, poly) in enumerate(patches):
                lo, hi = poly.min(axis=0), poly.max(axis=0)
                rows = slice(*np.searchsorted(lats, (lo[0], hi[0])))
                cols = slice(*np.searchsorted(lons, (lo[1], hi[1])))
                if rows.stop <= rows.start or cols.stop <= cols.start:
                    continue
                one = bc.point_in_polygon(lats[rows] - 1e-9, lons[cols] - 1e-9, poly)
                other = bc.point_in_polygon(lats[rows] + 1e-9, lons[cols] + 1e-9, poly)
                want[rows, cols][one & other] = ground
                whose[rows, cols][one & other] = n
                whose[rows, cols][one ^ other] = -1
            if (whose < 0).all():
                continue
            at_i, at_j = np.nonzero(whose >= 0)
            rows, cols = (slice(k.min(), k.max() + 1) for k in (at_i, at_j))
            for way in ways:
                lo, hi = (
                    way.line.min(axis=0) - (0.005, 0.008),
                    way.line.max(axis=0) + (0.005, 0.008),
                )
                beside = lats[rows][-1] < lo[0] or lats[rows][0] > hi[0]
                if beside or lons[cols][-1] < lo[1] or lons[cols][0] > hi[1]:
                    continue
                far, _, _ = bc.off_the_way(way.line, lats[rows], lons[cols])
                # its channel, never narrower than the cell from corner to corner, and its bed
                water = far <= max(way.width_m / 2, cell * 30.9 * 0.75)
                bed = bc.bed_mask(beds.get(way.id), lats[rows], lons[cols])
                whose[rows, cols][water if bed is None else water | bed] = -1
            if level == 3:
                row0 = round((south + 90 * 3600) / cell)
                col0 = round((west + 180 * 3600) / cell)
                for r, a, b in listed:
                    if 0 <= r - row0 < 512 and b >= col0 and a < col0 + 512:
                        whose[r - row0, max(a - col0, 0) : b - col0 + 1] = -1
            got, unit_m = load(level, name)
            off = (whose >= 0) & ~(np.abs(got - want) <= unit_m / 2 + 1e-4)
            for n, (patch, ground, _) in enumerate(patches):
                read[patch] += int((whose == n).sum())
                bad = off & (whose == n)
                if bad.any() and patch not in amiss:
                    i, j = np.argwhere(bad)[0]
                    amiss[patch] = (
                        f"{bad.sum()} cells of {level}/{name}, the first {got[i, j]:.1f} m at "
                        f"{lats[i]:.4f}, {lons[j]:.4f}, not {ground:.2f}"
                    )
    return read, amiss


def _from_the_tiles(level: int, name: str) -> tuple[np.ndarray, float]:
    tile = Tile.load(CHARTS / "tiles" / str(level) / f"{name}.npz")
    return tile.elevation * float(tile.unit_m), float(tile.unit_m)


SHEETS = sorted({p.parent.name for p in (CHARTS / "overrides").glob("*/*.yaml")})


@pytest.mark.parametrize("region", SHEETS)
def test_truth_7_1017_every_sheets_patch_stands_in_the_tiles_as_the_sheet_sounds_it(region, bc):
    """The sheet's low water stands over the chart's datum, so its sounding is shoaler on the chart
    by as much: read cell by cell, at both levels, in every region that has a sheet."""
    read, amiss = _sheets_amiss(region, load_manifest()["regions"][region], bc, _from_the_tiles)
    assert not amiss
    unread = sorted(name for name, n in read.items() if n == 0)
    assert unread == [], unread


def test_truth_7_1017b_the_sound_put_too_deep_by_twice_its_low_water_is_found(bc):
    """The reader's plant, which is carried fault 130 over again: a patch of Plymouth's at
    `-(d + above)`, 1.6 m too deep, in one tile."""
    region = load_manifest()["regions"][CW]
    name, ground, poly = next(p for p in _patches_by_hand(CW) if p[0].startswith("plymouth"))
    lat, lon = poly.mean(axis=0) * 3600
    (tile,) = {
        t["name"]
        for t in region["tiles"]["3"]
        if 0 <= lat - t["south_sec"] < 256 and 0 <= lon - t["west_sec"] < 256
    }

    def planted(level: int, tile: str):
        got, unit_m = _from_the_tiles(level, tile)
        return np.where(np.abs(got - ground) <= 0.05, got - 1.6, got), unit_m

    read, amiss = _sheets_amiss(CW, region, bc, _from_the_tiles, {(3, tile)})
    assert read[name] > 100 and not amiss
    _, amiss = _sheets_amiss(CW, region, bc, planted, {(3, tile)})
    assert set(amiss) == {name}


# -- 7-1018: the tools' own rules, each on a made case ------------------------------------------


def _corner() -> tuple[int, int]:
    """A level-3 tile's south and west, in seconds, on the tiles' grid (whole spans from 90 S and
    180 W), off Plymouth."""
    span = 256
    south = ((180000 + 90 * 3600) // span) * span - 90 * 3600
    west = ((-14848 + 180 * 3600) // span) * span - 180 * 3600
    return south, west


SHEET = """
sheet: a made sheet
source: "Made 1805, p. 1"
units: fathoms
datum: low water of springs
datum_above_chart_datum_m: 0.8
datum_above_sure: JUDGEMENT
patches:
  - {name: a depth, kind: depth, depth: 5, polygon: [[0, 0], [0, 1], [1, 1], [1, 0]]}
  - {name: a sea, kind: sea, depth: 2, units: brasses, polygon: [[0, 0], [0, 1], [1, 1]]}
  - {name: a flat, kind: drying, drying_height: 1, polygon: [[0, 0], [0, 1], [1, 1]]}
  - {name: an island, kind: land, height_m: 12, polygon: [[0, 0], [0, 1], [1, 1]]}
"""


def test_truth_7_1018_a_sheets_soundings_are_brought_to_the_charts_datum(tmp_path, bc, monkeypatch):
    """`above - d`, and a drying height over the same low water at `h + above`; the land's height is
    the chart's own; a patch in another unit says so."""
    (tmp_path / "overrides" / "made").mkdir(parents=True)
    (tmp_path / "overrides" / "made" / "sheet.yaml").write_text(SHEET, encoding="utf-8")
    monkeypatch.setattr(bc, "CHARTS_DIR", tmp_path)
    patches, records = bc.load_overrides("made")
    assert [p.kind for p in patches] == ["depth", "sea", "drying", "land"]
    want = [0.8 - 5 * 1.8288, 0.8 - 2 * 1.624, 0.8 + 1.8288, 12.0]
    assert [p.elevation_m for p in patches] == pytest.approx(want)
    assert records[0]["datum_above_chart_datum_m"] == 0.8


@pytest.fixture
def flat_tide(bh, monkeypatch):
    """The highest tide at six metres everywhere."""

    class Flat:
        def sample(self, lats, lons):
            return np.full((len(lats), len(lons)), 6.0)

    monkeypatch.setattr(bh, "highest_tide_grid", lambda box: Flat())


def _entry(south: int, west: int, rows: range, cols: range) -> dict:
    row0, col0 = (south + 90 * 3600) * 2, (west + 180 * 3600) * 2
    runs = [[row0 + r, col0 + cols[0], col0 + cols[-1]] for r in rows]
    return {"id": "a-mark", "cells": len(rows) * len(cols), "runs": runs}


def test_truth_7_1018b_the_marks_ground_is_laid_on_its_own_cells_and_lowers_none(bc, flat_tide):
    """Each listed cell stands at the highest tide and a decimetre, or as high as it stood; no cell
    beside them moves; and a cell the chart knew nothing of is ground."""
    south, west = _corner()
    n = 40
    lats = (south + (np.arange(n) + 0.5) * 0.5) / 3600
    lons = (west + (np.arange(n) + 0.5) * 0.5) / 3600
    before = np.full((n, n), -5.0)
    before[12, 20] = 11.9  # the ground the chart has already, over the floor
    before[13, 20] = np.nan
    entry = _entry(south, west, range(10, 16), range(18, 25))
    out, written = bc.apply_ground(
        [entry], before, lats, lons, np.zeros((n, n), dtype=bool), lambda line: None
    )
    want = before.copy()
    want[10:16, 18:25] = 6.1
    want[12, 20] = 11.9
    assert np.array_equal(out, want)
    laid = np.zeros((n, n), dtype=bool)
    laid[10:16, 18:25] = True
    assert np.array_equal(written, laid)


def test_truth_7_1018c_ground_in_no_harbour_patch_is_told(bc):
    """A run past the edge of every level-3 tile would be laid by none: counted, by its entry."""
    south, west = _corner()
    inside = _entry(south, west, range(0, 4), range(0, 10))
    over = _entry(south, west, range(0, 4), range(505, 520))
    over["id"] = "over-the-edge"
    assert bc.ground_outside([inside, over], [(south, west)]) == {"over-the-edge": 4 * 8}
    assert bc.ground_outside([over], [(south, west), (south, west + 256)]) == {}


def _built(bc, tmp_path, monkeypatch, **kw):
    """One level-3 tile built whole by the tool from made grids: ten metres of water, a sheet's
    patch over it, a mark's ground in the patch."""
    south, west = _corner()
    monkeypatch.setattr(bc, "CHARTS_DIR", tmp_path)
    entry = _entry(south, west, range(200, 220), range(300, 330))
    monkeypatch.setattr(bc, "load_ground", lambda region: [entry])
    lat, lon = south / 3600, west / 3600
    cell = 0.01
    grid = bc.Grid(lat - 0.1, lon - 0.1, cell, np.full((30, 30), -10.0, dtype=np.float32))
    k = 0.5 / 3600
    box = [(100, 250), (100, 400), (300, 400), (300, 250)]
    patch = bc.Patch(
        "made", "a road", "depth", np.array([[lat + r * k, lon + c * k] for r, c in box]), -4.0, ""
    )
    build = bc.Build(tmp_path, True, [])
    build.no_ground = kw.pop("no_ground", False)
    records = build._build_level(
        3, [(south, west)], grid, grid, grid, [patch], False, "made", harbour="a-harbour", **kw
    )
    return records, tmp_path / "tiles" / "3" / f"{bc.tile_name(south, west)}.npz"


def test_truth_7_1018d_a_level_is_built_with_its_sheet_its_ground_and_its_records(
    bc, flat_tide, tmp_path, monkeypatch
):
    """The tile holds the grid's water, the sheet's patch in its place and the ground in its own;
    its record holds the file's bytes and SHA-256; the ground left out leaves the patch whole."""
    records, path = _built(bc, tmp_path, monkeypatch)
    tile = Tile.load(path)
    got = tile.elevation * float(tile.unit_m)
    want = np.full((512, 512), -10.0)
    want[100:300, 250:400] = -4.0
    want[200:220, 300:330] = 6.1
    assert np.abs(got - want).max() < 0.051
    data = path.read_bytes()
    assert records[0]["bytes"] == len(data)
    assert records[0]["sha256"] == hashlib.sha256(data).hexdigest()
    _, path = _built(bc, tmp_path, monkeypatch, no_ground=True)
    want[200:220, 300:330] = -4.0
    tile = Tile.load(path)
    assert np.abs(tile.elevation * float(tile.unit_m) - want).max() < 0.051


def test_truth_7_1018e_a_tile_another_region_lists_is_neither_written_nor_listed(
    bc, flat_tide, tmp_path, monkeypatch
):
    """The seam: the tile is computed with its block, and left to the region that lists it."""
    name = bc.tile_name(*_corner())
    records, path = _built(bc, tmp_path, monkeypatch, taken={f"3/{name}"})
    assert records == [] and not path.exists()
    others = {"a": {"tiles": {"3": [{"name": name}]}}, "b": {"tiles": {"2": [{"name": "0_0"}]}}}
    assert bc.tiles_listed_elsewhere("b", others) == {f"3/{name}"}
    assert bc.tiles_listed_elsewhere("a", others) == {"2/0_0"}


def test_truth_7_1018f_a_tile_is_written_where_it_differs_and_never_in_part(bc, tmp_path):
    """The same arrays leave the file as it is, whoever wrote it; another value writes it again; a
    file cut short or damaged within is written again and stops nothing; no part is left beside."""
    path = tmp_path / "0_0.npz"
    a = {"elevation": np.arange(4096, dtype=np.int16).reshape(64, 64), "level": np.int16(3)}
    np.savez_compressed(path, **a)
    first = path.read_bytes()
    assert not bc.save_tile(path, **a) and path.read_bytes() == first
    b = {**a, "elevation": a["elevation"] + np.int16(1)}
    assert bc.save_tile(path, **b)
    whole = path.read_bytes()
    with np.load(path) as z:
        assert np.array_equal(z["elevation"], b["elevation"])
    with zipfile.ZipFile(path) as z:
        at = z.getinfo("elevation.npy").header_offset
    for spoilt in (whole[:200], whole[: at + 60] + b"\xff" * 40 + whole[at + 100 :], b"", b"PK"):
        path.write_bytes(spoilt)
        assert bc.save_tile(path, **b)
        assert path.read_bytes() == whole
    assert [p.name for p in tmp_path.iterdir()] == ["0_0.npz"]


def _harbour(n: int = 90) -> SimpleNamespace:
    """A made harbour for the ground's rules: five metres of water, the tide's highest at six, the
    model's ground low all over; a cell a degree, so that a clip is a row or a column."""
    h = SimpleNamespace(
        el=np.full((n, n), -5.0),
        top=np.full((n, n), 6.0),
        ground=np.full((n, n), 2.0),
        cell_ns=15.4,
        cell_ew=10.0,
        cl=np.repeat((np.arange(n) + 0.5)[:, None], n, axis=1),
        co=np.repeat((np.arange(n) + 0.5)[None, :], n, axis=0),
        cell=lambda lat, lon: (int(lat), int(lon)),
    )
    h.water = h.el <= 0.0
    return h


def test_truth_7_1018g_a_body_keeps_to_its_mark_its_bounds_and_the_sheets_water(mg):
    """The drowned headland joined to the mark's point, no farther than the ruled meridian; not a
    hill standing apart, and not made ground a sheet has returned to water."""
    h = _harbour()
    h.ground[20:60, 20:60] = 30.0  # the headland
    h.ground[20:60, 70:85] = 30.0  # a hill apart
    sea = np.zeros(h.el.shape, dtype=bool)
    sea[20:30, 20:60] = True  # which a sheet's sea covers in part
    entry = {"id": "a-head", "seed": [40, 40], "clip": {"west": 35.0, "north": 55.0}}
    got = mg.body(h, entry, sea)
    want = np.zeros(h.el.shape, dtype=bool)
    want[30:55, 35:60] = True
    assert np.array_equal(got, want)
    with pytest.raises(SystemExit, match="no drowned water"):
        mg.body(h, {"id": "a-head", "seed": [80, 10]}, sea)


def test_truth_7_1018h_the_land_model_is_whole_under_a_harbour_or_the_tool_stops(mg, tmp_path):
    """A tile of the model lacking from the cache was passed over, and its square read as sea: the
    ground would have shrunk and nothing said so."""
    with pytest.raises(SystemExit, match="is not in the cache"):
        mg.model_over(CW, "roscoff", tmp_path, load_manifest())


def test_truth_7_1018i_the_ways_beds_are_derived_before_the_ground(mg, monkeypatch):
    """The chart without the ground is cut to the file's own beds: where they have moved, they are
    written and nothing else, and the chart is asked for again."""
    held = [{"id": "a-river", "harbour": "a-harbour", "cells": 3, "runs": [[5, 1, 3]]}]
    doc = {"bodies": [], "waters": held}
    manifest = {"regions": {"made": {"tiles": {"3": [{"harbour": "a-harbour"}]}}}}
    river = np.zeros((9, 9), dtype=bool)
    river[5, 1:4] = True
    written = []
    monkeypatch.setattr(mg, "ground_path", lambda region: SimpleNamespace(read_text=lambda **k: ""))
    docs = iter([doc, manifest, copy.deepcopy(doc), manifest])
    monkeypatch.setattr(mg.yaml, "safe_load", lambda text: next(docs))
    monkeypatch.setattr(mg.bc, "load_overrides", lambda region: ([], []))
    monkeypatch.setattr(
        mg.bc, "load_ways", lambda region: [SimpleNamespace(id="a-river", override="a-harbour")]
    )
    monkeypatch.setattr(mg, "model_over", lambda *a: None)
    monkeypatch.setattr(mg, "Harbour", lambda *a: SimpleNamespace(row0=0, col0=0))
    monkeypatch.setattr(mg, "bed", lambda h, way: river)
    monkeypatch.setattr(mg, "write", lambda region, d: written.append(copy.deepcopy(d["waters"])))
    assert mg.derive("made", Path("."))["waters"] == held and not written
    river[6, 1:4] = True
    with pytest.raises(SystemExit, match="derive again"):
        mg.derive("made", Path("."))
    assert written == [[{**held[0], "cells": 6, "runs": [[5, 1, 3], [6, 1, 3]]}]]


# -- 7-1019: the records of the tiles ------------------------------------------------------------


def test_truth_7_1019_a_build_stops_at_a_tile_that_is_not_its_record(bc, tmp_path):
    """The tiles a build does not write are read against their records before the manifest lists
    them again: damage is told, and never sealed; a record older than the checksums gets one."""
    path = tmp_path / "0_0.npz"
    path.write_bytes(b"a tile")
    whole = hashlib.sha256(b"a tile").hexdigest()
    (got,) = bc.seal_kept("a", [{"name": "0_0", "bytes": 99}], tmp_path)
    assert got == {"name": "0_0", "bytes": 6, "sha256": whole}
    assert bc.seal_kept("a", [got], tmp_path) == [got]
    path.write_bytes(b"a tyle")
    with pytest.raises(SystemExit, match="not its SHA-256"):
        bc.seal_kept("a", [got], tmp_path)


def test_truth_7_1019b_a_build_that_dies_late_leaves_the_last_manifest(bc, tmp_path, monkeypatch):
    """The manifest was written once without the tide's open edges and again with them: a build that
    died between the two left the next one another tide. Now it is moved into place at the end."""
    last = "# the last build's\nformat: 1\n"
    (tmp_path / "manifest.yaml").write_text(last, encoding="utf-8")
    monkeypatch.setattr(bc, "CHARTS_DIR", tmp_path)
    build = bc.Build(tmp_path, True, [])

    def dies(self, path, manifest):
        raise SystemExit("the tide's open edges could not be read")

    monkeypatch.setattr(bc.Build, "open_stretches", dies)
    with pytest.raises(SystemExit, match="open edges"):
        build.write_manifest({}, {}, {})
    assert (tmp_path / "manifest.yaml").read_text(encoding="utf-8") == last
    monkeypatch.setattr(bc.Build, "open_stretches", lambda self, path, m: {"stretches": []})
    build.write_manifest({}, {}, {})
    now = yaml.safe_load((tmp_path / "manifest.yaml").read_text(encoding="utf-8"))
    assert now["open_edges"] == {"stretches": []}
    assert [p.name for p in tmp_path.iterdir()] == ["manifest.yaml"]


def test_truth_7_1019c_the_heights_builder_reads_a_chart_whose_heights_are_lost(bh):
    """The chart's load refuses a heights tile that is not on the disk, and the tool to build
    it again loads the chart: it reads the depth tiles alone."""
    lost = copy.deepcopy(load_manifest())
    tiles = lost["regions"][CW]["heights"]["tiles"]
    key = sorted(tiles)[0]
    tiles[key].append({**tiles[key][0], "name": "lost_lost"})
    with pytest.raises(ChartError, match="not on the disk"):
        Chart(CW, lost, CHARTS)
    chart = Chart(CW, bh.without_heights(lost), CHARTS)
    assert [lv.level for lv in chart.levels] == [
        lv.level for lv in Chart(CW, load_manifest()).levels
    ]
    assert not chart.heights and lost["regions"][CW]["heights"]["tiles"][key][-1]["name"]
