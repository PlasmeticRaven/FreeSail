"""The coast as drawn (package 147, step 3): what the page draws is what the tiles hold.

The owner's word of 2026-12-17, by the lead: the channel of Bas drawn "closed" at its
eastern neck, where the tiles hold it open. The coast's line is drawn from the region's own
built tiles (`tools/build_coast.py`): the datum's line half a step of the tiles' unit above
nought, every saddle resolved to the water, each crossing a quarter cell from the cells'
centres, level 3 inside the harbours' patches, and a simplification that never lays a chord
across open water; beside it the shore at the world's highest tide and the drying ground.
The truths read states: where a drawn line lies against the tiles, and where lines meet."""

from __future__ import annotations

import functools
import importlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from freesail.world.chart import load_chart, load_manifest

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "data" / "charts"


def _tool(name: str):
    if str(ROOT / "tools") not in sys.path:
        sys.path.insert(0, str(ROOT / "tools"))
    return importlib.import_module(name)


@pytest.fixture(scope="module")
def coast():
    return _tool("build_coast")


@pytest.fixture(scope="module")
def manifest():
    return load_manifest()


@functools.lru_cache(maxsize=1)
def _regions() -> dict:
    return load_manifest()["regions"]


def _lines(region: str, key: str = "coast") -> list[dict]:
    spec = _regions()[region]
    return json.loads((CHARTS / spec[key]).read_text(encoding="utf-8"))["features"]


def _crossed_at(features: list[dict], lon: float, south: float, north: float) -> list[float]:
    """The latitudes where the drawn lines cross a meridian between two latitudes."""
    out = []
    for f in features:
        c = f["geometry"]["coordinates"]
        for (x0, y0), (x1, y1) in zip(c[:-1], c[1:], strict=False):
            if (x0 - lon) * (x1 - lon) < 0:
                y = y0 + (y1 - y0) * (lon - x0) / (x1 - x0)
                if south < y < north:
                    out.append(y)
    return sorted(out)


def test_truth_7_978_contour_resolves_a_saddle_to_the_water_and_a_nought_cell_cannot_pinch(coast):
    """The two ways the drawn coast closed water the tiles hold open, on cells made for it:
    a saddle (land on one diagonal, water on the other) joined the land by the centre's mean;
    a cell of exactly nought between two banks drew both banks through its centre."""
    bc = _tool("build_charts")
    lats = np.array([0.0, 1.0])
    lons = np.array([0.0, 1.0])
    # a saddle whose centre's mean is land: the water must stay joined (two segments, each
    # cutting a land corner off, sharing no point)
    saddle = np.array([[3.0, -1.0], [-1.0, 3.0]])
    segs = bc.contour_segments(saddle, lats, lons, coast.CROSSING_MARGIN)
    assert len(segs) == 2
    ends = {tuple(np.round(p, 9)) for s in segs for p in s}
    assert len(ends) == 4
    for s in segs:
        corner = np.round(s.mean(axis=0))
        assert tuple(corner) in {(0.0, 0.0), (1.0, 1.0)}  # each about a land corner
    # the neck of Bas as level 2 held it: land 0.6 m south, a cell of 0.0 m, land 2.7 m
    # north, water 0.6 and 1.3 m deep either side; the banks' lines keep apart
    v = np.array([[-0.6, 0.6, -1.3], [-0.6, 0.0, -1.3], [-0.6, 2.7, -1.3]], dtype=float)
    lat3 = np.array([0.0, 1.0, 2.0])
    segs = bc.contour_segments(v - coast.HAIR_M, lat3, lat3, coast.CROSSING_MARGIN)
    south = [s for s in segs if s[:, 1].max() <= 1.0]
    north = [s for s in segs if s[:, 1].min() >= 1.0]
    assert south and north
    gap = min(s[:, 1].min() for s in north) - max(s[:, 1].max() for s in south)
    assert gap >= 2 * coast.CROSSING_MARGIN - 1e-9  # half a cell of water drawn, at least


def test_truth_7_979_the_owners_neck_of_bas_is_drawn_open_and_plymouths_follows_level_3():
    """By name. The channel of Bas' eastern neck (48.73625 N 3.99458 W, the owner's two-
    cable ring): the drawn coast crosses the meridian through it twice, the south bank and
    the north tongue, with the deepest way's water (0.8 m at the datum, 48.7359 N) between
    them, some 90 m of it. Plymouth's (50.3608 N 4.18 W): level 2 held two cells of water
    there joined only at a corner, which the old coast closed; level 3, which the harbour's
    patch reads, holds Mount Wise's ground across it, so the line drawn there is level 3's
    and every crossing of the old diagonal is a shore of level 3's (land and water both
    within a cell of it)."""
    lines = _lines("channel-west")
    at = _crossed_at(lines, -3.9949, 48.7340, 48.7380)
    assert len(at) == 2, at
    assert at[0] < 48.7359 < at[1]
    assert 70.0 <= (at[1] - at[0]) * 111195 <= 120.0, at
    chart = load_chart("channel-west")
    from freesail.world.geo import Position

    depth = chart.depth_at(Position(48.7359, -3.9949))
    assert depth is not None and depth > 0.5
    # the old diagonal at Plymouth, between level 2's two water cells' centres
    p, q = (-4.179583, 50.360417), (-4.180417, 50.36125)

    def side(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    cell = 0.5 / 3600
    crossed = 0
    for f in lines:
        c = f["geometry"]["coordinates"]
        for r, t in zip(c[:-1], c[1:], strict=False):
            if side(p, q, r) * side(p, q, t) < 0 and side(r, t, p) * side(r, t, q) < 0:
                assert f["properties"]["level"] == 3
                k = side(r, t, p) / (side(r, t, p) - side(r, t, q))
                x, y = p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k
                about = [
                    chart.depth_at(Position(y + dy * cell, x + dx * cell))
                    for dy in (-1, 0, 1)
                    for dx in (-1, 0, 1)
                ]
                assert any(d is not None and d > 0 for d in about)  # water
                assert any(d is not None and d < 0 for d in about)  # land
                crossed += 1
    assert crossed >= 1


def test_truth_7_980_no_drawn_line_crosses_open_water_or_meets_another_in_any_region(
    coast, manifest
):
    """Every region (the owner's ask at the neck, made of the whole chart): no chord of the
    datum's line passes over a square of four cells of open water (a tenth of a metre or
    more under the datum) on the grid it was traced from, and no two lines of one level share
    a point or cross. Where a harbour's level-3 lines take the coast on from level 2's, the
    two traces of the one shore may cross near the patch's edge: counted, within a band."""
    seam = 0
    for region, spec in manifest["regions"].items():
        lines = _lines(region)
        assert coast.crossings(region, spec, lines) == [], region
        for level in (2, 3):
            same = [f for f in lines if f["properties"]["level"] == level]
            assert coast.meetings(same) == [], (region, level)
        seam += len(coast.meetings(lines))
    assert seam <= SEAM_MEETINGS_MOST


# Where the level-2 and level-3 traces of one shore cross at a harbour patch's edge, over
# the whole chart, as built (package 147, step 3): a band about the count
SEAM_MEETINGS_MOST = 100


# The datum's lines that close on themselves (rings: islands, rocks, pools), by region, as
# built (package 147, step 3): each within a tenth of the count. Before this step, traced from
# level 2 alone with the saddles joined to the land, the counts are in the report, old
# beside new.
RINGS = {
    "channel-west": 1876,
    "channel-mid": 788,
    "biscay-north": 768,
    "biscay-south": 453,
    "portugal": 1174,
    "madeira": 121,
    "canaries": 597,
    "salvages": 34,
    "azores": 463,
    "strait": 109,
    "channel-east": 576,
    "mediterranean-west": 587,
    "balearics": 691,
    "gulf-of-lion": 406,
    "ligurian-sea": 1018,
    "tyrrhenian": 635,
    "catalan-coast": 25,
    "sardinian-sea": 482,
    "tunis-coast": 512,
    "sicily": 1025,
    "morocco-larache": 212,
    "morocco-sallee": 556,
    "morocco-mogador": 353,
    "morocco-noun": 418,
}


def test_truth_7_981_each_regions_drawn_rings_stand_within_their_band(manifest):
    """The datum's lines that close on themselves, region by region, within a tenth of the
    count as built: a rebuild that loses the islands, or draws a ring round every cell, is
    caught; the count is a band, not the lines' bytes."""
    for region in manifest["regions"]:
        rings = sum(
            1
            for f in _lines(region)
            if len(f["geometry"]["coordinates"]) > 2
            and f["geometry"]["coordinates"][0] == f["geometry"]["coordinates"][-1]
        )
        want = RINGS[region]
        assert abs(rings - want) <= max(2, want // 10), (region, rings, want)


def test_truth_7_982_the_shore_and_the_drying_ground_are_served_beside_the_coast(manifest):
    """The shore at the world's highest tide and the drying ground's rings are served by
    their own names, and the coast keeps its meaning (the datum's line): every region names
    the three files; the chart reads them; every drying ring closes; and in channel-west,
    whose tides are great, the drying ground holds rings and the shore lines."""
    for region, spec in manifest["regions"].items():
        for key in ("coast", "shore", "drying"):
            assert (CHARTS / spec[key]).exists(), (region, key)
        for f in _lines(region, "drying"):
            c = f["geometry"]["coordinates"]
            assert len(c) >= 4 and c[0] == c[-1], region
    chart = load_chart("channel-west")
    assert len(chart.shore_lines()) > 100
    assert len(chart.drying_rings()) > 100
    assert len(chart.coast_lines()) == len(_lines("channel-west"))
