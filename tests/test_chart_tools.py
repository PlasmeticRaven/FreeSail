"""The chart's building tools held to their rules on cases made here, and the built tiles held to
the sheets (package 147, the second reading of step 4). The reader broke the building tool and its
helpers in eight ways, and one was caught: the tests read the committed tiles, which a broken tool
had not written. The reader put Plymouth Sound 1.6 m too deep in the tiles, which is what the wrong
sign of a sheet's low water had done to every patch (carried fault 130), and every test passed.

- 7-1017: every patch of every sheet, in every region, read from the built tiles: a sounding `d`
  taken at a low water standing `above` over the chart's datum is ground at `above - d`; and every
  river cut as a way, its channel at its own soundings; and the reader's plants are found.
- 7-1018: the tools' own rules, each on a made case: a sheet's file read; the marks' ground laid on
  its own cells, raising and never lowering; a level built whole, with its sheet, its ground, its
  records and its seam; a tile saved; a body kept in its bounds; the ground derived from a chart
  without it, from a whole land model and with the ways' beds first.
- 7-1019: the records of the tiles: a tile that is not its record's stops a build, one of another
  region's with it; a build that dies leaves the last manifest; the heights' builder runs with a
  heights tile lost.
- 7-1093: the harbours' rule: a coarse cell whole on a harbour's patch is what most of the ground
  under it is, and no piece of land of a quarter of a cell is lost from afar.
- 7-1094: and so are the built tiles, of every region whose recipe has the rule, by its own patches
  and its neighbours' as they stand on the disk.
- 7-1090: the other names a feature goes by (`also`): found by an order, never in another's place,
  and a block refused that gives one another feature has.
"""

from __future__ import annotations

import copy
import dataclasses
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


def _on_a_harbours_patch(lats: np.ndarray, lons: np.ndarray, span: float) -> np.ndarray:
    """The cells of a coarse grid whose centre lies on a harbour's fine tile, of any region."""
    out = np.zeros((len(lats), len(lons)), dtype=bool)
    for spec in load_manifest()["regions"].values():
        for t in spec["tiles"].get("3") or []:
            south, west = t["south_sec"] / 3600, t["west_sec"] / 3600
            rows = slice(*np.searchsorted(lats, (south, south + span)))
            cols = slice(*np.searchsorted(lons, (west, west + span)))
            out[rows, cols] = True
    return out


def _sheets_amiss(region: str, spec: dict, bc, load, only=None) -> tuple[dict, dict]:
    """Every cell of the region's tiles at both levels (or of the tiles `only` names) whose centre a
    sheet's patch covers, and that no later patch, no way's water and none of the marks' ground
    does, against the sheet: (the cells read, by patch; the first cell amiss, by patch). A centre
    on a polygon's own edge is either side's and is not read. Where the region has the harbours'
    rule a coarse cell on a harbour's patch is the patch's, and truth 7-1094 reads it there."""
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
            if level == 2 and spec.get("coarse_of_harbours"):
                whose[_on_a_harbours_patch(lats, lons, bc.tile_span_sec(3) / 3600)] = -1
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


def _ways_by_hand(region: str) -> list[tuple[str, float, np.ndarray, list[tuple[int, float]]]]:
    """(its name, its width, its line, its soundings: each one's point of the line and the ground it
    gives) of each way of a region's sheets; the arithmetic is this test's own."""
    out = []
    for path in sorted((CHARTS / "overrides" / region).glob("*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        above = float(doc["datum_above_chart_datum_m"])
        for w in doc.get("ways") or []:
            unit = UNITS[w.get("units") or doc["units"]]
            line = np.array([row[:2] for row in w["line"]], dtype=float)
            sounded = [
                (k, above - row[2] * unit) for k, row in enumerate(w["line"]) if len(row) == 3
            ]
            out.append((f"{path.stem}: {w['id']}", float(w["width_m"]), line, sounded))
    return out


def _ways_amiss(region: str, spec: dict, bc, load, only=None) -> tuple[dict, dict]:
    """Every cell of the region's tiles whose centre lies in a way's channel, two metres within its
    side and thirty from the midpoint between two soundings, against the sounding nearest along the
    line: (the cells read, by way and sounding; the first cell amiss, by way). Not read: where two
    ways' channels meet, and the marks' ground. (Every cell within a whole breadth of a second way
    was left out before package 147's Dart, and the three ways of its mouth left each other's
    soundings unread; a channel is written over by another's channel alone, never by its banks.)"""
    ways = _ways_by_hand(region)
    listed = [r for e in bc.load_ground(region) for r in e["runs"] if e.get("level", 3) == 3]
    beds = bc.load_beds(region)
    read = {(name, k): 0 for name, _, _, sounded in ways for k, _ in sounded}
    amiss: dict[str, str] = {}
    metre = 1 / (3600 * 30.87)
    for level, cell in ((2, 3.0), (3, 0.5)):
        for name in sorted({t["name"] for t in spec["tiles"][str(level)]}):
            south, west = (int(x) for x in name.split("_"))
            lats = (south + (np.arange(512) + 0.5) * cell) / 3600
            lons = (west + (np.arange(512) + 0.5) * cell) / 3600
            held = np.zeros((512, 512), dtype=int)
            found = []
            for way, width, line, sounded in ways:
                if only is not None and way not in only:
                    continue
                pad = np.array([width, width * 1.6]) * metre
                lo, hi = line.min(axis=0) - pad, line.max(axis=0) + pad
                rows = slice(*np.searchsorted(lats, (lo[0], hi[0])))
                cols = slice(*np.searchsorted(lons, (lo[1], hi[1])))
                if rows.stop <= rows.start or cols.stop <= cols.start:
                    continue
                far, along, _ = bc.off_the_way(line, lats[rows], lons[cols])
                held[rows, cols] += far <= max(width / 2 + 5, cell * 45)
                bed = bc.bed_mask(beds.get(way.split(": ")[1]), lats[rows], lons[cols])
                inside = far <= width / 2 - 2
                found.append(
                    (way, line, sounded, rows, cols, along, inside if bed is None else inside & bed)
                )
            if not found:
                continue
            clear = held == 1
            if level == 3:
                row0, col0 = round((south + 90 * 3600) / cell), round((west + 180 * 3600) / cell)
                for r, a, b in listed:
                    if 0 <= r - row0 < 512 and b >= col0 and a < col0 + 512:
                        clear[r - row0, max(a - col0, 0) : b - col0 + 1] = False
            got, unit_m = load(level, name)
            for way, line, sounded, rows, cols, along, inside in found:
                legs = np.diff(line, axis=0) / metre * (1, np.cos(np.radians(line[:, 0].mean())))
                at = np.concatenate(([0.0], np.cumsum(np.hypot(*legs.T))))[[k for k, _ in sounded]]
                away = np.abs(along[..., None] - at)
                nearest = away.argmin(axis=-1)
                two = np.sort(away, axis=-1)
                sure = inside & clear[rows, cols] & (two[..., 1] - two[..., 0] > 60)
                want = np.array([ground for _, ground in sounded])[nearest]
                for n, (k, _) in enumerate(sounded):
                    read[way, k] += int((sure & (nearest == n)).sum())
                off = sure & ~(np.abs(got[rows, cols] - want) <= unit_m / 2 + 1e-4)
                if off.any() and way not in amiss:
                    i, j = np.argwhere(off)[0]
                    amiss[way] = (
                        f"{off.sum()} cells of {level}/{name}, the first "
                        f"{got[rows, cols][i, j]:.1f} m at {lats[rows][i]:.4f}, "
                        f"{lons[cols][j]:.4f}, not {want[i, j]:.2f}"
                    )
    return read, amiss


RIVERS = [region for region in SHEETS if _ways_by_hand(region)]


@pytest.mark.parametrize("region", RIVERS)
def test_truth_7_1017c_every_rivers_channel_stands_at_its_own_soundings(region, bc):
    """A way is read as a patch is: each of its cells at the sounding nearest along it, in the way's
    own unit where it has one, brought to the chart's datum."""
    read, amiss = _ways_amiss(region, load_manifest()["regions"][region], bc, _from_the_tiles)
    assert not amiss
    ways = {way for way, _ in read}
    unread = sorted(way for way in ways if not any(n for (w, _), n in read.items() if w == way))
    assert unread == [] and sum(n > 0 for n in read.values()) >= 0.9 * len(read), read


def test_truth_7_1017d_brests_rivers_with_brasses_taken_for_fathoms_are_found(bc):
    """The reader's plant: the Penfeld and the Aulne cut in the tiles at Bellin's figures as if they
    were fathoms, an eighth too deep, which no band and no count found."""
    region = load_manifest()["regions"][CW]
    rivers = {name: sounded for name, _, _, sounded in _ways_by_hand(CW) if "brest" in name}
    assert len(rivers) == 2
    above = 0.0
    for path in (CHARTS / "overrides" / CW).glob("brest*.yaml"):
        above = float(yaml.safe_load(path.read_text(encoding="utf-8"))["datum_above_chart_datum_m"])
    grounds = sorted({ground for sounded in rivers.values() for _, ground in sounded})

    def planted(level: int, tile: str):
        got, unit_m = _from_the_tiles(level, tile)
        out = got.copy()
        for ground in grounds:
            deeper = above - (above - ground) / UNITS["brasses"] * UNITS["fathoms"]
            out[np.abs(got - ground) <= unit_m / 2 + 1e-4] = deeper
        return out, unit_m

    _, amiss = _ways_amiss(CW, region, bc, planted, set(rivers))
    assert set(amiss) == set(rivers)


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


def test_truth_7_1018j_a_way_in_another_unit_than_its_sheet_says_so(tmp_path, bc, monkeypatch):
    """A sheet in fathoms with a river in brasses and another in the sheet's own: each sounding at
    `above - d` of its own unit, parted at the midpoints; and a line with no sounding at an end is
    refused."""
    ways = [
        {"id": "ours", "width_m": 50, "line": [[50.0, -4.0, 5], [50.01, -4.0], [50.02, -4.0, 1]]},
        {"id": "theirs", "width_m": 50, "units": "brasses", "line": [[49, -4, 5], [49.1, -4, 3]]},
    ]
    sheet = tmp_path / "overrides" / "made" / "sheet.yaml"
    sheet.parent.mkdir(parents=True)
    sheet.write_text(SHEET + yaml.safe_dump({"ways": ways}), encoding="utf-8")
    monkeypatch.setattr(bc, "CHARTS_DIR", tmp_path)
    ours, theirs = bc.load_ways("made")
    assert list(ours.elevation_m) == pytest.approx([0.8 - 5 * 1.8288, 0.8 - 1.8288])
    assert list(theirs.elevation_m) == pytest.approx([0.8 - 5 * 1.624, 0.8 - 3 * 1.624])
    length = float(ours.at_m[1])
    along = np.array([0.0, 0.49, 0.51, 1.0]) * length
    assert list(bc.way_ground(ours, along)) == pytest.approx(
        [ours.elevation_m[0]] * 2 + [ours.elevation_m[1]] * 2
    )
    del ways[0]["line"][2][2]
    sheet.write_text(SHEET + yaml.safe_dump({"ways": ways}), encoding="utf-8")
    with pytest.raises(SystemExit, match="'ours' wants a sounding at both its ends"):
        bc.load_ways("made")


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
    with pytest.raises(SystemExit, match="no drowned ground"):
        mg.body(h, {"id": "a-head", "seed": [80, 10]}, sea)


def test_truth_7_1018h_the_land_model_is_whole_under_a_harbour_or_the_tool_stops(mg, tmp_path):
    """A tile of the model lacking from the cache was passed over, and its square read as sea: the
    ground would have shrunk and nothing said so. And a tile of other bytes than the manifest
    records is no tile of the model."""
    manifest = load_manifest()
    tiles = manifest["regions"][CW]["tiles"]
    roscoff = [t for t in tiles["3"] if t.get("harbour") == "roscoff"]
    with pytest.raises(SystemExit, match="is not in the cache") as stop:
        mg.model_over(roscoff, tmp_path, manifest)
    lacking = Path(str(stop.value).split(" is not")[0])
    lacking.write_bytes(b"another model")
    with pytest.raises(SystemExit, match="the manifest records"):
        mg.model_over(roscoff, tmp_path, manifest)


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


@pytest.mark.parametrize("kind", ["regions", "corridors"])
def test_truth_7_1019d_another_regions_damaged_tile_stops_the_build(
    kind, bc, tmp_path, monkeypatch
):
    """The tiles of the regions a build keeps are read against their records before the manifest
    lists them again: the Channel built over a damaged tile of Biscay would have passed the damage
    off as the tile (the reader's breakage no test caught: the call taken out, and all passed)."""
    monkeypatch.setattr(bc, "CHARTS_DIR", tmp_path)
    monkeypatch.setattr(bc.Build, "open_stretches", lambda self, path, m: {"stretches": []})
    folder = tmp_path / "tiles" / ("2" if kind == "regions" else "made")
    folder.mkdir(parents=True)
    (folder / "0_0.npz").write_bytes(b"a tile")
    whole = hashlib.sha256(b"a tile").hexdigest()
    record = {"name": "0_0", "bytes": 6, "sha256": whole, "south_sec": 0, "west_sec": 0}
    if kind == "regions":
        kept = {next(r for r in bc.REGIONS if r != CW): {"tiles": {"2": [record]}}}
    else:
        kept = {next(iter(bc.CORRIDORS)): {"folder": "tiles/made", "tiles": [record]}}
    last = yaml.safe_dump({"format": 1, kind: kept})
    (tmp_path / "manifest.yaml").write_text(last, encoding="utf-8")
    (folder / "0_0.npz").write_bytes(b"a tyle")
    with pytest.raises(SystemExit, match="not its SHA-256"):
        bc.Build(tmp_path, True, []).write_manifest({}, {}, {})
    assert (tmp_path / "manifest.yaml").read_text(encoding="utf-8") == last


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


# -- 7-1090: the other names a feature goes by ----------------------------------------------------


def test_truth_7_1090_a_feature_answers_to_its_other_names_and_never_to_anothers():
    """`also`: the English Castle by the names a seaman would give her; and a name that is another
    feature's own stays that feature's, whichever the chart lists first."""
    chart = Chart(CW, load_manifest(), CHARTS)
    for name in ("the English Castle", "Great English Castle", "the Grand Château aux Anglois"):
        assert chart.find_feature(name).id == "grand-chateau-aux-anglois", name
    castle = chart.features["grand-chateau-aux-anglois"]
    chart.features = {
        castle.id: dataclasses.replace(castle, also=("the Eddystone", "a made name")),
        "eddystone": chart.features["eddystone"],
    }
    del chart._name_index
    assert chart.find_feature("the Eddystone").id == "eddystone"
    assert chart.find_feature("a made name").id == castle.id


def test_truth_7_1090b_a_block_whose_other_name_is_anothers_is_refused(bc, tmp_path):
    """The chart gives such a name to the other feature without a word, and an order would go there.
    The block's check says it, of its own region and of another, and whichever of the two features
    is the block's; a name of the feature's own is let by."""

    def f(fid, name, also=(), modern=""):
        return {"id": fid, "name": name, "modern": modern, "also": list(also)}

    here = [
        f("castle", "the Castle", ["the Old Fort", "the Beacon", "Castle"]),
        f("fort", "Old Fort"),
    ]
    there = [f("beacon-rock", "a rock", ["The Beacon"])]
    assert bc.names_taken("a", {"a": here, "b": there}) == [
        "castle's 'the Old Fort' (fort)",
        "castle's 'the Beacon' (beacon-rock)",
        "beacon-rock's, of b, 'The Beacon' (castle)",
    ]
    assert bc.names_taken("a", {"a": here[:1]}) == []
    # by a modern name too; and from the other side, where the block's feature has the name and
    # another region's goes by it
    today = [f("fort-hill", "a hill", modern="Old Fort")]
    assert bc.names_taken("a", {"a": here[:1], "b": today}) == [
        "castle's 'the Old Fort' (fort-hill)"
    ]
    assert bc.names_taken("b", {"a": here[:1], "b": today}) == [
        "castle's, of a, 'the Old Fort' (fort-hill)"
    ]
    # two others' clash is theirs, and does not stop this block
    assert bc.names_taken("c", {"a": here[:1], "b": today, "c": [f("x", "an isle")]}) == []
    features = yaml.safe_load((CHARTS / "features" / f"{CW}.yaml").read_text(encoding="utf-8"))
    mine = copy.deepcopy(features["features"])
    next(x for x in mine if x["id"] == "looe-island")["also"] = ["the Mewstone"]
    with pytest.raises(SystemExit, match="another feature's: looe-island's 'the Mewstone'"):
        bc.Build(tmp_path, True, []).check_region(CW, mine, [], others={})

    # and by the block's check itself, with a region beside it whose features it must gather
    def refused(ours: list[dict], theirs: list[dict], match: str) -> None:
        beside = tmp_path / "beside.yaml"
        beside.write_text(yaml.safe_dump({"features": theirs}), encoding="utf-8")
        with pytest.raises(SystemExit, match=match):
            bc.Build(tmp_path, True, []).check_region(
                CW, ours, [], others={"beside": {"features": str(beside)}}
            )

    mine = copy.deepcopy(features["features"])
    next(x for x in mine if x["id"] == "looe-island")["also"] = ["a made name"]
    refused(mine, [f("isle", "A Made Name")], "looe-island's 'a made name' .isle.")
    refused(
        copy.deepcopy(features["features"]),
        [f("isle", "an isle", ["Looe Island"])],
        "isle's, of beside, 'Looe Island' .looe-island.",
    )


# -- 7-1093: the harbours' ground in the coarse grid ----------------------------------------------


def test_truth_7_1093_a_coarse_cell_is_what_most_of_the_harbours_ground_under_it_is(bc):
    """The harbours' hills were raised and their rivers cut in the fine grid alone, and from beyond
    two kilometres twelve marks sank and six rivers were filled. A patch laid askew of the coarse
    cells, off Plymouth, water of five metres with a hill, a river through it and islets: the hill
    stands, the river runs, and an islet is kept by its own size, within one cell or across four."""
    n = 6
    south, west = 181248, -15360
    # the patch's corner ten seconds and a half in: its first whole coarse row and column are the
    # block's fifth, three fine cells in
    first, skew = 4, 3
    fine = np.full((200, 200), -5.0)

    def cells(row: float, col: float, rows: float, cols: float) -> tuple[slice, slice]:
        """The fine cells of a box in coarse cells, from the first whole one."""
        i, j = skew + round(row * n), skew + round(col * n)
        return slice(i, i + round(rows * n)), slice(j, j + round(cols * n))

    fine[cells(2, 2, 6, 8)] = 40.0  # a hill
    fine[cells(2, 5, 6, 1)] = -3.0  # a river as wide as a cell, through it
    fine[cells(12, 2, 3 / n, 3 / n)] = 12.0  # an islet of nine cells within a coarse cell
    fine[cells(12 + 4 / n, 8 + 4 / n, 4 / n, 4 / n)] = 13.0  # and one of sixteen across four
    fine[cells(12, 14, 2 / n, 4 / n)] = 14.0  # a rock of eight cells: not seen from afar
    fine[cells(16, 2, 1, 4 / n)] = 2.0  # a bank the tide covers, over most of a cell
    fine[cells(20, 2, 1, 1)] = np.nan  # ground the patch does not know
    coarse = np.full((60, 60), 7.0)
    new, taken = bc.coarse_of_fine(coarse, south, west, [(south + 10.5, west + 10.5, fine)])

    at = lambda row, col: float(new[first + row, first + col])  # noqa: E731
    assert (new[first + 2 : first + 8, first + 2 : first + 5] == 40.0).all()
    assert (new[first + 2 : first + 8, first + 5] == -3.0).all()
    assert at(12, 2) == 12.0
    assert sorted(at(12 + i, 8 + j) for i in (0, 1) for j in (0, 1)) == [-5.0, -5.0, -5.0, 13.0]
    assert at(12, 14) == -5.0
    assert at(16, 2) == 2.0
    # what the patch does not know, and what lies on it in part or not at all, is as it was
    assert at(20, 2) == 7.0 and not taken[first + 20, first + 2]
    whole = np.zeros(coarse.shape, dtype=bool)
    whole[first : first + 32, first : first + 32] = True
    whole[first + 20, first + 2] = False
    assert (taken == whole).all() and (new[~whole] == 7.0).all()
    # a neighbour's patch: beside the block it changes nothing, and across its edge it counts
    beside, none = bc.coarse_of_fine(coarse, south, west, [(south, west - 100, fine)])
    assert (beside == 7.0).all() and not none.any()
    across, some = bc.coarse_of_fine(coarse, south, west, [(south, west - 60, fine)])
    assert some[:33, :13].any() and not some[:, 14:].any() and across[some].min() < 0.0


def test_truth_7_1094_the_built_coarse_grid_is_the_harbours_ground(bc):
    """Every region whose recipe has the harbours' rule, its coarse tiles read beside the fine ones
    as shipped, its own patches' and its neighbours': each coarse cell whole on a patch is what the
    rule makes of it, with the named rivers cut through it and the marks' own ground at that level
    over it. So a patch built again, and not the region it lies under, is found."""
    regions = load_manifest()["regions"]
    ruled = [r for r, spec in regions.items() if spec.get("coarse_of_harbours")]
    assert ruled == [r for r in regions if bc.REGIONS[r].get("coarse_of_harbours")]
    assert CW in ruled
    span, cell = round(bc.tile_span_sec(2)), bc.LEVELS[2]["cell_sec"]
    for region in ruled:
        tiles = regions[region]["tiles"]["2"]
        south, west = (min(t[k] for t in tiles) for k in ("south_sec", "west_sec"))
        north, east = (max(t[k] for t in tiles) for k in ("south_sec", "west_sec"))
        rows, cols = (north - south) // span + 1, (east - west) // span + 1
        built = np.full((rows * bc.TILE, cols * bc.TILE), np.nan)
        for t in tiles:
            i, j = (t["south_sec"] - south) // span * bc.TILE, (t["west_sec"] - west) // span
            j *= bc.TILE
            path = CHARTS / "tiles" / "2" / f"{t['name']}.npz"
            built[i : i + bc.TILE, j : j + bc.TILE] = bc.tile_elevation(path)
        patches = bc.harbours_elsewhere("", regions)
        ruled_so, taken = bc.coarse_of_fine(built, south, west, patches)
        lats = (south + (np.arange(built.shape[0]) + 0.5) * cell) / 3600.0
        lons = (west + (np.arange(built.shape[1]) + 0.5) * cell) / 3600.0
        ways, beds = bc.load_ways(region), bc.load_beds(region)
        quiet = lambda line: None  # noqa: E731
        ruled_so, _ = bc.apply_ways(ruled_so, lats, lons, ways, beds, taken, quiet)
        own = np.zeros(built.shape, dtype=bool)
        for e in bc.ground_of(bc.load_ground(region), 2):
            for r, a, b in e["runs"]:
                i = r - round((south + 90 * 3600) / cell)
                j = round((west + 180 * 3600) / cell)
                own[i, a - j : b - j + 1] = True
        # the tiles hold decimetres, and the build took the median before it rounded
        off = taken & np.isfinite(built) & (np.abs(ruled_so - built) > 0.11)
        off &= ~(own & (built > ruled_so))
        where = [
            f"{(south + (i + 0.5) * cell) / 3600:.4f} N {(west + (j + 0.5) * cell) / 3600:.4f}: "
            f"{built[i, j]:.1f}, by the rule {ruled_so[i, j]:.1f}"
            for i, j in np.argwhere(off)
        ]
        assert taken.sum() > 100_000 and not where, (region, len(where), where[:20])
