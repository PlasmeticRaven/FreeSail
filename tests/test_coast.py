"""The coast as drawn (package 147, step 3): what the page draws is what the tiles hold.

The owner's word of 2026-12-17, by the lead: the channel of Bas drawn "closed" at its
eastern neck, where the tiles hold it open. The coast's line is drawn from the region's own
built tiles (`tools/build_coast.py`): the datum's line half a step of the tiles' unit above
nought, every saddle resolved to the water, each crossing a quarter cell from the cells'
centres, level 3 inside the harbours' patches, and a simplification that never lays a chord
across open water nor lets lines cross or touch. The truths read states: where a drawn line
lies against the tiles, where lines meet, and how many lines each level draws by region. (The
shore at high water and the drying ground were taken out of the step until the land beneath
them is honest: the lead's ruling of 2026-12-18, 03:09.)"""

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


def _lines(region: str) -> list[dict]:
    spec = _regions()[region]
    return json.loads((CHARTS / spec["coast"]).read_text(encoding="utf-8"))["features"]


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
    # a cell of 0.0 m is open water to the chords' guard, as it is water to the line (the
    # lead's list of 2026-12-18, should 4): a chord over four such cells is found
    flat = np.zeros((3, 3), dtype=np.float32)
    flat[0, :] = 2.0
    block = coast.Block(3, flat, lat3 * 0.5 / 3600, lat3 * 0.5 / 3600, np.ones((3, 3), bool))
    wet = coast.open_water(flat - coast.HAIR_M)
    assert wet[1:, :].all() and not wet[0, :].any()
    c = 0.5 / 3600
    chord = np.array([[[0.2 * c, 1.5 * c], [1.8 * c, 1.5 * c]]])  # through the flat's middle
    assert coast.crossing_mask(block, wet, chord).tolist() == [True]
    # a line touching itself (a vertex lying on another of its chords: Larache's, 35.18906 N
    # 6.17243 W, should 5) or another line is a meeting, as a crossing or a shared point is
    touch = [[0.0, 0.0], [2e-4, 2e-4], [4e-4, 0.0], [4e-4, -1e-4], [1e-4, 1e-4]]
    assert coast.meetings([{"geometry": {"coordinates": touch}}]) == [(0.0001, 0.0001)]
    apart = [[0.0, 0.0], [2e-4, 2e-4], [4e-4, 0.0], [4e-4, -1e-4]]
    assert coast.meetings([{"geometry": {"coordinates": apart}}]) == []
    other = [[1e-4, 1e-4], [1e-4, 5e-4]]  # ends on the first line's first chord
    assert coast.meetings(
        [{"geometry": {"coordinates": apart}}, {"geometry": {"coordinates": other}}]
    ) == [(0.0001, 0.0001)]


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


def test_truth_7_990_no_drawn_line_crosses_open_water_or_meets_another_in_any_region(
    coast, manifest
):
    """Every region (the owner's ask at the neck, made of the whole chart): no chord of the
    datum's line passes over a square of four cells of open water (at or under the datum) on
    the grid it was traced from, and no two lines of one level (nor two parts of one line)
    share a point, cross or touch. Where a harbour's level-3 lines take the coast on from
    level 2's, the two traces of the one shore may cross near the patch's edge: counted,
    within a band."""
    seam = 0
    for region, spec in manifest["regions"].items():
        lines = _lines(region)
        assert coast.crossings(region, spec, lines) == [], region
        for level in (2, 3):
            same = [f for f in lines if f["properties"]["level"] == level]
            assert coast.meetings(same) == [], (region, level)
        seam += len(coast.meetings(lines))
    assert abs(seam - SEAM_MEETINGS) <= _band(SEAM_MEETINGS), seam


# Where the level-2 and level-3 traces of one shore cross or touch at a harbour patch's edge,
# over the whole chart, as built: 94 (the reader's count of 2026-12-18, and the final
# `meetings()`'s; step 3's report said 88, counted before its touch rule was final), within
# the band of the lines' counts
SEAM_MEETINGS = 94


def _band(want: int) -> int:
    """A count's band as built: a twentieth of it, one at the least."""
    return max(1, want // 20)


# The datum's lines by region AND by level, as built (package 147, step 3, mended at the
# lead's list of 2026-12-18, must 2; re-recorded as built on 2b-i's tree, the reader's
# finding iii of 06:32, where twelve pins stood one to five from their counts): (lines, of
# which rings) at level 2 and at level 3, each within a twentieth of the count, one at the
# least (a tenth and two let catalan-coast's four level-2 lines pass at two). Counted by
# level, so that a level's lines lost whole (biscay-south's 64 at level 3 among its 495) are
# caught where the region's sum would hide them; the counts before this step are in the
# report, old beside new.
LINES = {
    # package 147, step 4: GEBCO's fill raised to the datum joins the islets that stood in its
    # unraised water to the land (old: {2: (1385, 1346), 3: (559, 534)}); step 2b-ii cuts the
    # rivers through its lakes (old: {2: (957, 924), 3: (431, 412)})
    "channel-west": {2: (956, 923), 3: (416, 395)},
    "channel-mid": {2: (565, 551), 3: (253, 237)},
    "biscay-north": {2: (652, 623), 3: (166, 145)},
    "biscay-south": {2: (431, 410), 3: (64, 43)},
    "portugal": {2: (765, 747), 3: (447, 427)},
    "madeira": {2: (112, 108), 3: (18, 13)},
    "canaries": {2: (513, 503), 3: (104, 94)},
    "salvages": {2: (34, 34), 3: (0, 0)},
    "azores": {2: (437, 432), 3: (37, 31)},
    "strait": {2: (103, 95), 3: (20, 14)},
    "channel-east": {2: (377, 361), 3: (235, 215)},
    "mediterranean-west": {2: (494, 486), 3: (106, 101)},
    "balearics": {2: (600, 587), 3: (112, 104)},
    "gulf-of-lion": {2: (355, 343), 3: (75, 63)},
    "ligurian-sea": {2: (858, 837), 3: (195, 181)},
    "tyrrhenian": {2: (513, 495), 3: (146, 140)},
    "catalan-coast": {2: (4, 1), 3: (29, 24)},
    "sardinian-sea": {2: (230, 220), 3: (273, 262)},
    "tunis-coast": {2: (304, 290), 3: (237, 222)},
    "sicily": {2: (668, 636), 3: (421, 389)},
    "morocco-larache": {2: (120, 116), 3: (98, 96)},
    "morocco-sallee": {2: (382, 374), 3: (189, 182)},
    "morocco-mogador": {2: (234, 232), 3: (123, 121)},
    "morocco-noun": {2: (419, 418), 3: (0, 0)},
}


def test_truth_7_991_each_regions_lines_and_rings_stand_within_their_band_level_by_level(
    manifest,
):
    """The datum's lines, and those that close on themselves, region by region and level by
    level, within a twentieth of the count as built (one at the least): a rebuild that loses
    a level's lines or its islands, or draws a ring round every cell, is caught; the count is
    a band, not the lines' bytes."""
    assert set(LINES) == set(manifest["regions"])
    for region in manifest["regions"]:
        lines = _lines(region)
        for level, (want_lines, want_rings) in LINES[region].items():
            same = [
                f["geometry"]["coordinates"] for f in lines if f["properties"]["level"] == level
            ]
            rings = sum(1 for c in same if len(c) > 2 and c[0] == c[-1])
            for got, want in ((len(same), want_lines), (rings, want_rings)):
                assert abs(got - want) <= _band(want), (region, level, got, want)
        assert {f["properties"]["level"] for f in lines} <= {2, 3}, region


def test_truth_7_993_every_coast_file_on_disk_is_a_listed_regions_line_and_no_other_lies_there(
    manifest,
):
    """The lead's list of 2026-12-18, should 7 (as 7-954 holds the heights): every region
    names its coast file and it is on disk, one line's file, and nothing else lies in the
    coast's folder: no file of a region the manifest does not list, and none of the shore or
    the drying ground, taken out of this step."""
    listed = set()
    for region, spec in manifest["regions"].items():
        assert set(spec) & {"shore", "drying"} == set(), region
        path = CHARTS / spec["coast"]
        assert path.exists() and path.parent == CHARTS / "coast", region
        listed.add(path)
    assert set((CHARTS / "coast").iterdir()) == listed


# Each harbour patch's level-3 lines and rings as built on 2b-i's tree (the reader's finding i
# of 2026-12-18, 06:32: the Goulet's 47 lines and 45 rings removed, every truth passed): a
# line is the patch's whose box, widened by 0.08 degrees, holds its centre, the nearest box's
# where two do
PATCH_LINES = {
    "azores/angra": (2, 1),
    "azores/horta-pico": (29, 26),
    "azores/ponta-delgada": (6, 4),
    "balearics/algiers": (59, 57),
    "balearics/ivica": (13, 11),
    "balearics/palma": (39, 36),
    "balearics/port-mahon": (1, 0),
    "biscay-north/aix-basque-roads": (36, 30),
    "biscay-north/belle-ile-palais": (3, 2),
    "biscay-north/la-rochelle": (11, 10),
    "biscay-north/loire-paimboeuf": (26, 24),
    "biscay-north/lorient-port-louis": (38, 34),
    "biscay-north/quiberon": (52, 45),
    "biscay-south/bayona": (7, 5),
    "biscay-south/corunna": (7, 3),
    "biscay-south/ferrol": (10, 5),
    "biscay-south/gijon": (5, 4),
    "biscay-south/royan-verdon": (15, 11),
    "biscay-south/santander": (11, 10),
    "biscay-south/vigo": (9, 5),
    "canaries/arrecife": (2, 1),
    "canaries/cabras": (2, 1),
    "canaries/las-palmas": (17, 16),
    "canaries/orotava": (34, 31),
    "canaries/san-sebastian-de-la-gomera": (1, 0),
    "canaries/santa-cruz-de-la-palma": (2, 0),
    "canaries/santa-cruz-de-tenerife": (46, 45),
    "catalan-coast/alfaques": (12, 10),
    "catalan-coast/barcelona": (5, 4),
    "catalan-coast/tarragona": (12, 10),
    "channel-east/boulogne": (5, 4),
    "channel-east/calais": (9, 6),
    "channel-east/dover": (2, 2),
    "channel-east/downs": (25, 22),
    "channel-east/dunkirk": (27, 25),
    "channel-east/le-havre": (58, 55),
    "channel-east/poole": (40, 38),
    "channel-east/spithead": (69, 63),
    "channel-mid/alderney": (12, 12),
    # (12 rings before package 147: two islets of the grid's in the Dart's mouth and four under
    # Torbay's cliffs are gone or joined to the land, and four small ones are new)
    "channel-mid/dartmouth-torbay": (13, 10),
    "channel-mid/guernsey": (116, 112),
    "channel-mid/jersey": (24, 21),
    "channel-mid/portland-weymouth": (12, 10),
    "channel-mid/st-malo": (76, 70),
    "channel-west/brest-iroise": (86, 81),  # step 4, the fill raised: (128, 122) before
    # step 2b-ii, the lakes of the Fal, the Penryn and the Helford joined by their rivers:
    # (67, 63) before, and (72, 68) before step 4
    "channel-west/falmouth-helford": (54, 50),
    "channel-west/plymouth-cawsand": (118, 115),  # step 2b-ii; (121, 117), (137, 134) before
    "channel-west/roscoff": (38, 33),  # step 2b-ii; (37, 32), (77, 66) before
    "channel-west/scilly": (120, 120),  # step 2b-ii; (120, 119), (145, 144) before
    "gulf-of-lion/hyeres": (33, 28),
    "gulf-of-lion/marseille": (28, 26),
    "gulf-of-lion/toulon": (12, 8),
    "gulf-of-lion/villefranche": (2, 1),
    "ligurian-sea/agincourt-sound": (47, 43),
    "ligurian-sea/ajaccio": (11, 9),
    "ligurian-sea/genoa": (25, 23),
    "ligurian-sea/leghorn": (78, 74),
    "ligurian-sea/porto-ferrajo": (30, 29),
    "ligurian-sea/san-fiorenzo": (4, 3),
    "madeira/funchal": (4, 3),
    "madeira/porto-santo": (14, 10),
    "mediterranean-west/almeria": (1, 0),
    "mediterranean-west/cartagena": (25, 24),
    "mediterranean-west/malaga": (1, 0),
    "mediterranean-west/oran": (79, 77),
    "morocco-larache/larache": (47, 46),
    "morocco-larache/mamora": (51, 50),
    "morocco-mogador/agadir": (70, 69),
    "morocco-mogador/mogador": (53, 52),
    "morocco-sallee/dar-el-beida": (44, 43),
    "morocco-sallee/fedala": (57, 55),
    "morocco-sallee/mazagan": (28, 26),
    "morocco-sallee/safi": (36, 35),
    "morocco-sallee/sallee-rabat": (24, 23),
    "portugal/cadiz-bay": (306, 302),
    "portugal/faro": (32, 27),
    "portugal/lagos": (2, 0),
    "portugal/lisbon-tagus": (73, 67),
    "portugal/oporto-douro": (6, 5),
    "portugal/setubal": (28, 26),
    "sardinian-sea/bona": (54, 51),
    "sardinian-sea/bougie": (63, 61),
    "sardinian-sea/collo": (40, 39),
    "sardinian-sea/djidjelli": (69, 66),
    "sardinian-sea/stora": (47, 45),
    "sicily/augusta": (62, 59),
    "sicily/catania": (6, 5),
    "sicily/faro": (59, 57),
    "sicily/girgenti": (2, 1),
    "sicily/gozo-mgarr": (5, 2),
    "sicily/lampedusa": (3, 2),
    "sicily/licata": (7, 6),
    "sicily/lipari": (3, 2),
    "sicily/marsala": (65, 65),
    "sicily/marsaxlokk": (1, 0),
    "sicily/milazzo": (10, 9),
    "sicily/palermo": (34, 32),
    "sicily/pantellaria": (8, 7),
    "sicily/passaro": (27, 23),
    "sicily/sciacca": (4, 2),
    "sicily/st-pauls-bay": (2, 0),
    "sicily/syracuse": (20, 19),
    "sicily/terranova": (8, 7),
    "sicily/trapani": (92, 88),
    "sicily/valletta": (3, 3),
    "strait/ceuta": (5, 3),
    "strait/gibraltar-algeciras": (11, 10),
    "strait/tangier": (3, 1),
    "strait/tarifa": (1, 0),
    "tunis-coast/bizerta": (48, 45),
    "tunis-coast/la-calle": (6, 3),
    "tunis-coast/la-goletta": (82, 76),
    "tunis-coast/porto-farina": (87, 85),
    "tunis-coast/tabarka": (14, 13),
    "tyrrhenian/alghero": (13, 11),
    "tyrrhenian/cagliari": (51, 50),
    "tyrrhenian/civita-vecchia": (30, 29),
    "tyrrhenian/gaeta": (11, 10),
    "tyrrhenian/naples": (23, 22),
    "tyrrhenian/ponza": (18, 18),
}


def test_truth_7_1003_each_harbour_patchs_lines_and_rings_stand_within_their_band(manifest):
    """Every harbour patch of every region by name: its level-3 lines and those that close on
    themselves within a twentieth of the count as built (one at the least), and none without
    a line. A patch's lines lost whole, or its islands, are caught where its region's count
    by level would hide them."""
    got: dict[str, list[int]] = {}
    named = set()
    for region, spec in manifest["regions"].items():
        boxes = spec.get("harbours") or {}
        named |= {f"{region}/{hid}" for hid in boxes}
        for f in _lines(region):
            if f["properties"]["level"] != 3:
                continue
            c = f["geometry"]["coordinates"]
            lon = sum(p[0] for p in c) / len(c)
            lat = sum(p[1] for p in c) / len(c)
            near = None
            for hid, b in boxes.items():
                m = 0.08
                if (
                    b["south"] - m <= lat <= b["north"] + m
                    and b["west"] - m <= lon <= b["east"] + m
                ):
                    d = (lat - (b["south"] + b["north"]) / 2) ** 2 + (
                        lon - (b["west"] + b["east"]) / 2
                    ) ** 2
                    if near is None or d < near[0]:
                        near = (d, hid)
            assert near is not None, (region, lat, lon)
            n = got.setdefault(f"{region}/{near[1]}", [0, 0])
            n[0] += 1
            n[1] += len(c) > 2 and c[0] == c[-1]
    assert named == set(PATCH_LINES) == set(got)
    for patch, (want_lines, want_rings) in PATCH_LINES.items():
        lines, rings = got[patch]
        assert lines >= 1, patch
        assert abs(lines - want_lines) <= _band(want_lines), (patch, lines, want_lines)
        assert abs(rings - want_rings) <= _band(want_rings), (patch, rings, want_rings)
