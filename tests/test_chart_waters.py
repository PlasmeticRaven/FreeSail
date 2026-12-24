"""The waters a harbour's chart must hold open, and the land it must not gain (package 147, step
2b-ii). Step 4 raised the land that fills the holes of the sea bed's model, and every road, berth,
mark and track of the game's stood as deep as before or was said; what no test asked was whether a
river still joined the sea. Three were cut at their narrows, and made ground of the nineteenth and
twentieth centuries came up with the hills. A reader of the step before it had planted a cell, and
a block of six by six, of dry land in the middle of Plymouth Sound, and every test of the chart
passed.

- 7-1011: every named water of `tools/chart_waters.yaml` joins the water outside it, its least depth
  on the best way in within its sheet's band; and a raise of the land at a narrows is found.
  Brest's mooring lies in its river and in no pool.
- 7-1012: each harbour's land, counted; and the plants are found.
- 7-1013: the coast committed is the coast its tiles draw; and the plants are found.
- 7-1014: a way (`tools/build_charts.py`, `apply_ways`): each piece at its own sounding, parted
  at the midpoints; joined at every level; its bed no higher than its banks, no bank in
  another way's channel, and the deeper of two channels where they cross.
- 7-1015: the marks' ground (`tools/marks_ground.py`): derived from a chart without it; a trim
  joined to the chart's own land; water shut in taken; a shore's high ground and no lower.
- 7-1016: the channel of Bas sailed through from west to east by its marks, under sail: a lugger, a
  brig, a frigate and a 74 at the top of a neap and of a spring; at low tide no passing at all; the
  same ships from east to west (7-1016d); and both ways by what the ship answers when she is asked
  the bearings, in the shipped games, with other compasses and by a slack helm (7-1016e to h).
- 7-1087: every islet, headland and castle that its source has above the tide has ground there, but
  for three on the known list; and the Eddystone puts no ship out of her way, neither one bound
  east from Plymouth (7-1087b) nor one bound there from the west (7-1087c).
- 7-1097: the Dart in its own bed, at Collins's soundings, with Kingswear's hill where the river
  ran and both castles on their rocks (b); a brig and a frigate swing clear at the anchorage at the
  lowest tide (7-1098), and sail in and out at low water (7-1099).
- 7-1100: Mylor Point on its own shore, and White's two leading lines into Falmouth by it.
- 7-1101: the two rocks before Dartmouth lie by Imray's bearings and distances; 7-1102: the open
  Channel's stream does not run through the river, and runs as it did outside the Range.
"""

from __future__ import annotations

import importlib
import json
import math
import re
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from freesail.world.chart import Tile, load_chart, load_manifest
from freesail.world.geo import Position

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "data" / "charts"
CW = "channel-west"

# Each harbour patch's cells of land (above the datum), as built, with the region's one step that
# last moved them: re-counted by whoever changes a patch, a way or the marks' ground. Moved by the
# second readings of package 147's step 2b-ii, by the chart alone: Scilly 172,725 before (Annet,
# Nornour, Round Island and Peninnis Head given their ground); Roscoff 426,801 before (the English
# Castle's 80 cells that the grid had under the datum, and the Pierre Blanche's 16), and 426,897
# before the step after the gate (328 cells of the false bank in its road are Bellin's water again).
LAND_CELLS = {
    "falmouth-helford": 4221022,
    "plymouth-cawsand": 1694209,
    "scilly": 174831,
    "brest-iroise": 2943479,
    "roscoff": 426569,
}


def _tool(name: str):
    if str(ROOT / "tools") not in sys.path:
        sys.path.insert(0, str(ROOT / "tools"))
    return importlib.import_module(name)


@pytest.fixture(scope="module")
def cw():
    return load_chart(CW)


@pytest.fixture(scope="module")
def spec():
    return load_manifest()["regions"][CW]


# -- 7-1011: the waters joined ---------------------------------------------------------------


def _waters():
    return _tool("audit_chart").load_waters()


@pytest.mark.parametrize("water", _waters(), ids=lambda w: w["id"])
def test_truth_7_1011_every_named_water_joins_the_water_outside_it(cw, water):
    """The least depth at the datum on the best way in, by the reader the game's ships are judged
    by, within the band its sheet gives (negative where the way dries): on step 4's chart
    thirteen of these failed, the Penfeld, the Truro river and the Percuil among them."""
    found = _tool("audit_chart").water_way(cw, water)
    assert found is not None, water["name"]
    least, place, way = found
    lo, hi = water["least_m"]
    assert lo <= least <= hi, (water["name"], round(least, 2), place.lat_deg, place.lon_deg)
    assert len(way) > 2


class _Raised:
    """A chart with its ground raised within a box, as a rebuild raises it."""

    def __init__(self, chart, box, by_m):
        self.levels, self._chart, self._box, self._by = chart.levels, chart, box, by_m

    def _in(self, p):
        s, n, w, e = self._box
        return s <= p.lat_deg <= n and w <= p.lon_deg <= e

    def elevation_at(self, p):
        e = self._chart.elevation_at(p)
        return e if e is None or not self._in(p) else e + self._by

    def least_depth_along(self, a, b):
        got = self._chart.least_depth_along(a, b)
        return got if got is None or not self._in(a) else (got[0] - self._by, got[1])


def test_truth_7_1011b_land_raised_at_a_rivers_narrows_is_found(cw):
    """The Penfeld's mouth raised by three metres, as step 4 raised it: the audit's check names it,
    and names no water but it."""
    a = _tool("audit_chart")
    audit = a.Audit()
    raised = _Raised(cw, (48.3800, 48.3835, -4.5000, -4.4940), 3.0)
    waters = [w for w in a.load_waters() if w["id"] in ("penfeld", "elorn", "goulet")]
    a.check_waters(audit, raised, waters)
    assert [f.key for f in audit.findings] == ["j-water:penfeld"], audit.findings
    whole = a.Audit()
    a.check_waters(whole, cw, waters)
    assert not whole.findings


def test_truth_7_1011c_brests_mooring_lies_in_the_river_and_in_no_pool(cw):
    """It was found at its depth by a check that read the point alone: a pool 108 m by 72 in a river
    that dried round it (carried fault 134; its line left the audit's known list unmended). A ship
    lies there made fast up and down the river, so the river holds the mooring's own depth for a
    cable either way along its sheet's line."""
    import yaml

    mooring = yaml.safe_load((ROOT / "data" / "ports" / "brest.yaml").read_text("utf-8"))["mooring"]
    lat, lon = mooring["lat_deg"], mooring["lon_deg"]
    wants = mooring["depth_fathoms"] * 1.8288
    assert cw.depth_at(Position(lat, lon)) >= wants
    (river,) = [w for w in _tool("build_charts").load_ways(CW) if w.id == "penfeld"]
    here = Position(lat, lon)
    read = 0
    for a, b in zip(river.line, river.line[1:], strict=False):
        for t in np.linspace(0.0, 1.0, 40):
            p = Position(*(a + (b - a) * t))
            if math.hypot(*here.offset_to(p)) <= 185.0:
                assert cw.depth_at(p) >= wants, (p.lat_deg, p.lon_deg)
                read += 1
    assert read > 60


# -- 7-1012 and 7-1013: no land the build did not make, and the coast its tiles draw ----------


def _tile_ground(name: str) -> np.ndarray:
    tile = Tile.load(CHARTS / "tiles" / "3" / f"{name}.npz")
    ground = tile.elevation.astype(float) * tile.unit_m
    ground[tile.elevation == tile.nodata] = np.nan
    return ground


def _land(spec, planted: dict[str, np.ndarray] | None = None) -> dict[str, int]:
    out: dict[str, int] = {}
    for t in spec["tiles"]["3"]:
        ground = (planted or {}).get(t["name"])
        if ground is None:
            ground = _tile_ground(t["name"])
        out[t["harbour"]] = out.get(t["harbour"], 0) + int((ground > 0.0).sum())
    return out


# the reader's three: in the middle of Plymouth Sound, 12.6 m of water (2b-i's second reading)
PLANTS = {
    "one cell of six metres": (slice(0, 1), slice(0, 1), 6.2),
    "one cell of half a metre": (slice(0, 1), slice(0, 1), 0.5),
    "six cells by six of half a metre": (slice(0, 6), slice(0, 6), 0.5),
}
PLANT_TILE, PLANT_AT = "181088_-15168", (50.3400, -4.1500)


def _planted(spec, plant: str) -> dict[str, np.ndarray]:
    ground = _tile_ground(PLANT_TILE)
    t = next(x for x in spec["tiles"]["3"] if x["name"] == PLANT_TILE)
    i = int((PLANT_AT[0] * 3600 - t["south_sec"]) / 0.5)
    j = int((PLANT_AT[1] * 3600 - t["west_sec"]) / 0.5)
    rows, cols, height = PLANTS[plant]
    assert ground[i, j] < -10.0
    ground[i : i + rows.stop, j : j + cols.stop] = height
    return {PLANT_TILE: ground}


def test_truth_7_1012_each_harbours_land_is_the_land_its_build_made(spec):
    """The cells above the datum in each harbour patch, counted: an open channel raised to dry
    moves the count, and nothing else in the suite asked it."""
    assert _land(spec) == LAND_CELLS


@pytest.mark.parametrize("plant", PLANTS)
def test_truth_7_1012b_a_plant_in_the_sound_moves_the_count(spec, plant):
    got = _land(spec, _planted(spec, plant))
    assert got != LAND_CELLS
    assert {k: v for k, v in got.items() if k != "plymouth-cawsand"} == {
        k: v for k, v in LAND_CELLS.items() if k != "plymouth-cawsand"
    }


def _drawn(spec) -> list[dict]:
    """The coast drawn afresh from the tiles, as the file writes it."""
    return json.loads(json.dumps(_tool("build_coast").draw_region(spec)))


def test_truth_7_1013_the_coast_committed_is_the_coast_its_tiles_draw(spec):
    """The coast's lines traced again from the tiles as they are committed are the file's own, line
    for line: a tile changed after its coast, or a coast after its tiles, is found."""
    held = json.loads((CHARTS / spec["coast"]).read_text(encoding="utf-8"))["features"]
    assert _drawn(spec) == held


@pytest.mark.parametrize("plant", ["six cells by six of half a metre", "one cell of six metres"])
def test_truth_7_1013b_a_plant_in_the_sound_is_drawn(spec, plant, monkeypatch):
    """Dry land planted in the Sound draws a ring there that the committed coast has not."""
    tool = _tool("build_coast")
    ground = _planted(spec, plant)[PLANT_TILE]
    whole = tool._tile_values
    monkeypatch.setattr(
        tool,
        "_tile_values",
        lambda level, name: ground if (level, name) == (3, PLANT_TILE) else whole(level, name),
    )
    near = [
        f
        for f in _drawn(spec)
        if f["properties"]["level"] == 3
        and all(
            math.hypot(la - PLANT_AT[0], lo - PLANT_AT[1]) < 0.002
            for lo, la in f["geometry"]["coordinates"]
        )
    ]
    assert len(near) == 1, near


# -- 7-1014: a way cut along its own line ----------------------------------------------------


def _way(bc, width_m=60.0):
    """Two miles of river on a parallel, sounded at its ends and its middle: 5, 1 and 0."""
    line = np.array([[50.0, -5.0], [50.0, -4.98], [50.0, -4.96]])
    along = np.concatenate(([0.0], np.cumsum(bc._steps_m(line))))
    return bc.Way("river", "sheet", "a river", line, along, np.array([-9.0, -2.0, 0.5]), width_m)


def test_truth_7_1014_a_way_stands_at_the_sounding_nearest_along_it():
    """Each cell of the channel at the sounding nearest along the line, parted at the midpoints, as
    the road of Aix was cut; its width as stated; and nothing past its ends or beside it moved."""
    bc = _tool("build_charts")
    way = _way(bc)
    cell = 0.5 / 3600
    lats = 49.998 + (np.arange(29) + 0.5) * cell
    lons = -5.004 + (np.arange(345) + 0.5) * cell
    ground = np.full((len(lats), len(lons)), 20.0)  # a hill the coarse model laid over it
    written = np.zeros(ground.shape, dtype=bool)
    out, written = bc.apply_ways(ground, lats, lons, [way], {}, written, lambda _line: None)
    row = int(np.argmin(np.abs(lats - 50.0)))
    at = lambda lon: out[row, int((lon - (-5.004)) / cell)]  # noqa: E731
    assert [at(x) for x in (-4.999, -4.9905, -4.9895, -4.9705, -4.9695, -4.961)] == [
        -9.0,
        -9.0,
        -2.0,
        -2.0,
        0.5,
        0.5,
    ]
    assert at(-5.003) == 20.0  # before its first sounding
    channel = written[:, int((-4.98 + 5.004) / cell)].sum()
    assert channel == round(60.0 / (0.5 * bc.M_PER_SEC_LAT)), channel
    assert np.array_equal(out != 20.0, written)


@pytest.mark.parametrize("cell_sec", [0.5, 3.0])
def test_truth_7_1014b_a_ways_channel_is_joined_at_either_level(cell_sec):
    """A narrow way aslant the grid is one body of water, joined four ways, at the harbour's cell
    and at the region's, however narrow it is said to be."""
    bc, mg = _tool("build_charts"), _tool("marks_ground")
    line = np.array([[50.0, -5.0], [50.011, -4.991], [50.013, -4.97]])
    along = np.concatenate(([0.0], np.cumsum(bc._steps_m(line))))
    way = bc.Way("creek", "sheet", "a creek", line, along[[0, 2]], np.array([-3.0, -3.0]), 5.0)
    cell = cell_sec / 3600
    lats = np.arange(49.995, 50.018, cell)
    lons = np.arange(-5.006, -4.964, cell)
    ground = np.full((len(lats), len(lons)), 9.0)
    out, _ = bc.apply_ways(
        ground, lats, lons, [way], {}, np.zeros(ground.shape, dtype=bool), lambda _line: None
    )
    wet = out < 0.0
    first = np.zeros(wet.shape, dtype=bool)
    i, j = np.argwhere(wet)[0]
    first[i, j] = True
    assert wet.any() and np.array_equal(mg._flood(wet, first, eight=False), wet)


def test_truth_7_1014c_a_ways_bed_lies_between_its_channel_and_its_banks(monkeypatch):
    """The river's bed abreast of the way: a hill over it comes down to the bank, a pit deeper than
    the channel comes up to it, a flat between the two is left, and ground outside the bed, and
    the bed past the way's end, are not touched."""
    bc = _tool("build_charts")
    way = _way(bc)
    cell = 0.5 / 3600
    lats = 49.998 + (np.arange(29) + 0.5) * cell
    lons = -5.004 + (np.arange(345) + 0.5) * cell
    row0 = int(round((lats[0] * 3600.0 - 0.25 + 90 * 3600) / 0.5))
    col0 = int(round((lons[0] * 3600.0 - 0.25 + 180 * 3600) / 0.5))
    runs = [[row0 + i, col0, col0 + len(lons) - 1] for i in range(6, 23)]
    ground = np.full((len(lats), len(lons)), 20.0)
    ground[8], ground[9], ground[10] = 20.0, -15.0, 0.7
    level = 3.2
    monkeypatch.setattr(
        bc,
        "mean_level_grid",
        lambda _box: SimpleNamespace(sample=lambda a, b: np.full((len(a), len(b)), level)),
    )
    out, _ = bc.apply_ways(
        ground,
        lats,
        lons,
        [way],
        {"river": {"runs": runs}},
        np.zeros(ground.shape, dtype=bool),
        lambda _line: None,
    )
    j = int((-4.99 - 0.0005 + 5.004) / cell)
    assert (out[8, j], out[9, j], out[10, j]) == (level / 2, -9.0, 0.7)
    assert out[3, j] == 20.0  # outside the bed
    assert out[8, 2] == 20.0  # in the bed, before the way begins


def test_truth_7_1014d_a_pools_banks_are_not_laid_in_its_rivers_channel(monkeypatch):
    """A pool opening out of a river, its bed over the river's channel: the river keeps its nine
    metres there, and the pool's bank lies beside it (Sutton Pool's lay over the Cattewater's
    mouth, 461 cells at three fathoms where Collins sounds four and five; truth 7-1017c found
    it)."""
    bc = _tool("build_charts")
    river = _way(bc)
    pool = bc.Way(
        "pool",
        "made",
        "",
        np.array([[50.0, -4.99], [50.001, -4.99]]),
        np.array([0.0, 111.0]),
        np.array([-2.0, -1.0]),
        30.0,
    )
    cell = 0.5 / 3600
    lats = 49.998 + (np.arange(29) + 0.5) * cell
    lons = -5.004 + (np.arange(345) + 0.5) * cell
    row0 = int(round((lats[0] * 3600.0 - 0.25 + 90 * 3600) / 0.5))
    col0 = int(round((lons[0] * 3600.0 - 0.25 + 180 * 3600) / 0.5))
    beds = {
        way: {"runs": [[row0 + i, col0, col0 + len(lons) - 1] for i in range(6, 27)]}
        for way in ("river", "pool")
    }
    monkeypatch.setattr(
        bc,
        "mean_level_grid",
        lambda _box: SimpleNamespace(sample=lambda a, b: np.full((len(a), len(b)), 3.2)),
    )

    def laid(ways):
        ground = np.full((len(lats), len(lons)), -12.0)
        written = np.zeros(ground.shape, dtype=bool)
        return bc.apply_ways(ground, lats, lons, ways, beds, written, lambda _line: None)[0]

    alone, both = laid([river]), laid([river, pool])
    far, _, _ = bc.off_the_way(river.line, lats, lons)
    beside, _, _ = bc.off_the_way(pool.line, lats, lons)
    channel = (far <= river.width_m / 2) & (beside > 15.0)
    assert channel.any() and np.array_equal(both[channel], alone[channel])
    shoaled = both > alone + 0.05
    assert shoaled.any() and not (shoaled & channel).any()


def test_truth_7_1014e_where_two_channels_cross_the_deeper_stands_whichever_is_laid_first():
    """A gut of two metres across a river of nine: the river keeps its nine where they cross, in
    either order of the file, and each its own sounding beside. (Sutton Pool's channel crossed the
    Cattewater's, and 38 cells of the river's mouth stood at three fathoms for five.)"""
    bc = _tool("build_charts")
    river = _way(bc)
    line = np.array([[49.9985, -4.9950], [50.0015, -4.9950]])
    gut = bc.Way("gut", "made", "", line, np.array([0.0, 333.0]), np.array([-2.0, -2.0]), 30.0)
    cell = 0.5 / 3600
    lats = 49.998 + (np.arange(29) + 0.5) * cell
    lons = -5.004 + (np.arange(345) + 0.5) * cell
    across = bc.off_the_way(gut.line, lats, lons)[0] <= 15.0
    along = bc.off_the_way(river.line, lats, lons)[0] <= 30.0
    assert (across & along).any() and (across & ~along).any()
    for ways in ([river, gut], [gut, river]):
        ground = np.full((len(lats), len(lons)), 20.0)
        written = np.zeros(ground.shape, dtype=bool)
        out, _ = bc.apply_ways(ground, lats, lons, ways, {}, written, lambda _line: None)
        assert set(np.unique(out[across & along])) == {-9.0}, [w.id for w in ways]
        assert set(np.unique(out[across & ~along])) == {-2.0}, [w.id for w in ways]


# -- 7-1015: the marks' ground ----------------------------------------------------------------


def _harbour(n=80):
    h = SimpleNamespace(
        el=np.full((n, n), -5.0),
        top=np.full((n, n), 6.0),
        ground=np.full((n, n), 2.0),
        cell_ns=15.4,
        cell_ew=10.0,
        cl=np.repeat((np.arange(n) + 0.5)[:, None], n, axis=1),
        co=np.repeat((np.arange(n) + 0.5)[None, :], n, axis=0),
    )
    h.water = h.el <= 0.0
    return h


def test_truth_7_1015_a_trim_joins_only_to_ground_the_chart_has_as_land():
    """A tall building on made ground runs out past its polygon in the land model, over the chart's
    water: it is no hillside going on (2b-i left an islet of nine cells in Brest's naval port).
    The same height against the chart's own land comes back."""
    mg = _tool("marks_ground")
    h = _harbour()
    h.ground[20:40, 10:40] = 30.0  # stands over the water on both sides of the polygon's edge
    h.ground[50:70, 10:40] = 30.0  # a hillside
    h.el[50:70, 10:25] = 20.0  # which the chart has as land outside the polygon
    h.water = h.el <= 0.0
    polygon = np.array([[5.0, 25.0], [5.0, 60.0], [75.0, 60.0], [75.0, 25.0]])
    got, left = mg.trim(h, polygon)
    assert not got[20:40].any() and got[52:68, 26:38].all()
    assert left > 0


def test_truth_7_1015b_water_a_mark_would_shut_in_is_its_ground():
    """A body that closes a cove takes the pool behind it: no ship can reach it, and a trader was
    once placed in such a pool. Open water, and a pool shut before, are left."""
    mg = _tool("marks_ground")
    h = _harbour()
    h.el[30:60, 30:60] = 10.0  # an island with a cove open to the south
    h.el[30:50, 40:50] = -2.0
    h.el[55:57, 55:57] = -2.0  # and a pool that no water joins
    h.water = h.el <= 0.0
    got = np.zeros(h.el.shape, dtype=bool)
    got[28:33, 38:52] = h.water[28:33, 38:52]
    shut = mg.shut_in(h, got)
    assert shut[33:50, 40:50].all() and shut.sum() == 17 * 10


def test_truth_7_1015c_a_shore_takes_the_high_ground_alone():
    """Five metres and more over the highest tide where the model is opened by 45 m, wherever the
    chart holds it under that tide; not the low ground, not a mole, and not a patch's own."""
    mg = _tool("marks_ground")
    h = _harbour()
    h.ground[10:35, 10:35] = 30.0  # a headland the sea bed's model drowned
    h.ground[45:70, 10:35] = 9.0  # low ground, three metres over the tide
    h.ground[40:42, 40:78] = 30.0  # a mole
    h.ground[10:35, 45:70] = 30.0  # a hill under a sheet's patch
    patched = np.zeros(h.el.shape, dtype=bool)
    patched[10:35, 45:70] = True
    got = mg.shore(h, patched)
    assert got[13:32, 13:32].all() and not got[45:70].any()
    assert not got[40:42, 40:78].any() and not (got & patched).any()


def test_truth_7_1015d_the_ground_is_not_derived_from_a_chart_that_holds_it(spec):
    """The cells it made land would be read as the water they no longer are, or never were: the
    manifest lists the ground a build laid, and the tool refuses the committed tiles and says what
    to build first, whatever the tide's table has done since (it knew the ground by its height
    before, and would not have known it again after a change of two decimetres)."""
    mg = _tool("marks_ground")
    assert spec["ground"]["cells"]
    with pytest.raises(SystemExit, match="--no-ground"):
        mg.Harbour(CW, "roscoff", spec, None)


# -- 7-1016: the channel of Bas by the eye, and under sail -------------------------------------

# Bellin's channel (1764), as a ship is taken through it by bearings, TRUE ones, each window's
# middle; the figures are this package's, for neither Bellin nor Faden gives any. From the western
# entrance the English Castle on 087 (she comes through on 085 to 090); from where the Isle Verte
# bears 120, the Pierre Blanche on 109 (107 to 112); from where the Castle bears 040, east between
# the two rocks. (Till the play reader's findings on dee76b69 and 5b38584c the Castle stood on 088
# and the Pierre Blanche on 110, near the top of what serves, and the turn was the Roche Piguet's
# on 070, who is covered from 7.5 m of tide.)
BAS_EAST = (87.0, 120.0, 109.0, 40.0)
# And from the east, by the same marks: the Isle Verte ahead on 272, between the two rocks; from
# where the Castle bears 040, the Pierre Blanche astern on 109; from where the Castle bears 086,
# the Castle astern. Kept astern on 089 she puts a frigate and a 74 aground at a spring. (The Isle
# Verte was on 270, which carries a ship close under the Roche Piguet: by a slack helm a 74 struck
# her south end at a spring, the play reader's finding on 3975737a.)
BAS_WEST = (272.0, 40.0, 109.0, 86.0)
# The same as the ship answers them at seed 7, the shipped games': `the bearing of <mark>` has the
# old chart's variation in it, two degrees and a half out, and the ship's own iron.
BAS_EAST_ASKED, BAS_WEST_ASKED = (90.0, 122.0, 112.0, 42.0), (274.0, 42.0, 111.0, 88.0)
# The spires of St Pol de Léon on with the Lavandière, at the western entrance, and on with the
# Pierre Blanche, at the eastern: what a compass answers over these is its error.
ST_POL_ON = {"la-lavandiere": 140.0, "pierre-blanche-bas": 195.0}
# her sill: his two half-brasses in the narrows, and the ground between them. The water a ship wants
# there beyond her draught
BAS_KEEP_M = 0.5
# (the ship, her sail, June 1805, half an hour before the high water, whether she has the water):
# the top of a neap, 6.9 m, and of a spring, 9.3 m. The 74 at the neap has not.
BAS_NEAP, BAS_SPRING = (21, 10, 25), (28, 17, 20)
THROUGH_BAS = [
    (ship, sail, at, not (ship == "seventy-four" and at is BAS_NEAP))
    for ship, sail in (
        ("lugger", "set plain sail"),
        ("brig", "set the topsails"),
        ("frigate-36", "set the topsails"),
        ("seventy-four", "set the topsails"),
    )
    for at in (BAS_NEAP, BAS_SPRING)
]


def _bearing(a: Position, b: Position) -> float:
    from freesail.world.geo import bearing_and_distance

    return bearing_and_distance(a, b)[0]


# how many degrees of course a slack helm gives for each degree a mark is out (the play reader's)
SLACK_HELM = 2.0


def _kept(bearing: float, on: float, most: float, helm: float = 6.0) -> float:
    """The course that keeps a mark on a bearing: a mark that opens is steered for, and past."""
    return (bearing + min(max(helm * (bearing - on), -most), most)) % 360.0


def _from_astern(bearing: float, on: float, most: float, helm: float = 3.0) -> float:
    """The course that keeps a mark astern on a bearing."""
    return (on + 180.0 - min(max(helm * (bearing - on), -most), most)) % 360.0


def _asked(world, feature) -> float:
    """What the ship answers to `the bearing of <mark>`, in degrees."""
    answer = world.submit(f"the bearing of {feature.name}")
    said = re.search(r"\((\d+)°", answer.text)
    assert said, answer.text
    return float(said.group(1))


def _through_bas(
    ship: str,
    sail: str,
    at: tuple[int, int, int],
    west: bool = False,
    asked: tuple[float, float, float, float] | None = None,
    seed: int = 7,
    own_error: bool = False,
    slack: bool = False,
) -> tuple[bool, float, float]:
    """She is sailed from the western entrance to the open water in the east by the bearings above
    and helm orders alone, the wind west, twelve knots, or the other way with the wind east:
    (whether she came through, the least water under her keel, the highest of the tide). It ends
    where she takes the ground. The bearings are the true ones, three times a minute; or with
    `asked`, those figures, and the ship asked for each once a minute; or with `own_error`, the
    ship asked, and the true figures with her own compass's error added, had once from the spires
    of St Pol on with the first rock she passes. With `slack` she is steered by a slack helm."""
    from datetime import datetime

    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    day, hour, minute = at
    lat, lon = (48.7316, -3.9560) if west else (48.7362, -4.0500 if own_error else -4.0480)
    world = make_world(
        seed,
        str(ROOT / "data" / "ships" / f"{ship}.yaml"),
        Scenario(
            start_time=datetime(1805, 6, day, hour, minute),
            wind_from_deg=90.0 if west else 270.0,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=270.0 if west else 90.0,
            ship_speed_kn=4.0,
            position={"lat_deg": lat, "lon_deg": lon},
            chart=CW,
            ports=["roscoff"],
            nation="britain",
        ),
    )
    f = world.chart.features
    castle, verte, blanche = (
        f[i] for i in ("grand-chateau-aux-anglois", "ile-verte-roscoff", "pierre-blanche-bas")
    )
    spires, rock = f["st-pol-de-leon"], f["pierre-blanche-bas" if west else "la-lavandiere"]
    by_asking = asked is not None or own_error

    def bearing(mark) -> float:
        return _asked(world, mark) if by_asking else _bearing(world.position, mark.position)

    figures = asked or (BAS_WEST if west else BAS_EAST)
    ahead, astern = (SLACK_HELM, SLACK_HELM) if slack else (6.0, 3.0)
    # till she has her own error, the old chart's variation, which every master's compass has
    over, opened = (2.5 if own_error else 0.0), None
    assert world.submit(sail).kind != "order.rejected"
    draught = float(world.ship.hull.spec.draught_m)
    leg, steered, least, highest = 1, None, math.inf, 0.0
    for third_of_a_minute in range(400):
        if not by_asking or third_of_a_minute % 3 == 0:
            if own_error and opened is not math.inf:
                gap = bearing(rock) - bearing(spires)
                if opened is not None and gap * opened <= 0.0 and abs(gap) < 40.0:
                    over, opened = bearing(spires) - ST_POL_ON[rock.id], math.inf
                else:
                    opened = gap
            first, second, third, fourth = (x + over for x in figures)
            bears = bearing(castle)
            if west:
                leg = 2 if leg == 1 and second <= bears < 180.0 else leg
                leg = 3 if leg == 2 and fourth <= bears < 180.0 else leg
            else:
                leg = 2 if leg == 1 and bearing(verte) > second else leg
                leg = 3 if leg == 2 and bears < fourth else leg
            if west and leg == 1:
                course = _kept(bearing(verte), first, 40.0, ahead)
            elif west and leg == 2:
                course = _from_astern(bearing(blanche), third, 30.0, astern)
            elif west:
                course = _from_astern(bears, fourth, 25.0, astern)
            elif leg == 1:
                course = _kept(bears, first, 25.0, ahead)
            elif leg == 2:
                course = _kept(bearing(blanche), third, 30.0, ahead)
            else:
                course = 90.0
            if round(course) % 360 != steered:
                steered = round(course) % 360
                assert world.submit(f"steer {steered:03d}").kind != "order.rejected"
        world.run(20)
        here = world.position
        least = min(least, world.tide_height_m + world.chart.depth_at(here) - draught)
        highest = max(highest, world.tide_height_m)
        if world.ground.aground:
            return False, least, highest
        if here.lon_deg < -4.040 if west else here.lon_deg > -3.958:
            return leg == 3, least, highest
    raise AssertionError(f"{ship} is neither through nor aground: {world.position}")


@pytest.mark.parametrize(
    ("ship", "sail", "at", "serves"),
    THROUGH_BAS,
    ids=[f"{s}-{'neap' if at is BAS_NEAP else 'spring'}" for s, _, at, _ in THROUGH_BAS],
)
def test_truth_7_1016_the_channel_of_bas_is_sailed_through_by_its_marks(ship, sail, at, serves):
    """The owner's word of 2026-12-17: "I would be glad to see that the channel of Bas is navigable
    straight through from west to east using visual navigation." By three marks and helm orders
    alone, under sail, at the top of a neap and of a spring: a lugger, a brig and a frigate at
    either, with half a metre and more under them; a 74 at the spring, and not at the neap, where
    she has not that water (Faden 1793, p. 45: "at high water you have 7 or 8 fathoms"). Old: this
    truth and 7-1016b steered north of the Roche Piguet, which was taken for the Pierre Blanche,
    over ground that dries 3.8 m, and said that a frigate wants the top of the springs and a 74
    never passes; and both drove under bare poles (the second reading of step 2b-ii)."""
    through, least, highest = _through_bas(ship, sail, at)
    assert abs(highest - (6.9 if at is BAS_NEAP else 9.3)) <= 0.2, round(highest, 2)
    if serves:
        assert through and least >= BAS_KEEP_M, round(least, 2)
    else:
        assert least < BAS_KEEP_M, round(least, 2)


def test_truth_7_1016b_at_low_tide_there_is_no_passing_at_all():
    """Faden's word for the same channel at low water, "on account of the multitude of rocks", at
    the springs; and from half flood the cutter goes through."""
    through, _, highest = _through_bas("cutter", "set plain sail", (28, 11, 20))
    assert not through and highest < 1.6
    through, least, _ = _through_bas("cutter", "set plain sail", (25, 12, 36))
    assert through and least >= BAS_KEEP_M, round(least, 2)


@pytest.mark.parametrize(
    ("ship", "sail", "at", "serves"),
    THROUGH_BAS,
    ids=[f"{s}-{'neap' if at is BAS_NEAP else 'spring'}" for s, _, at, _ in THROUGH_BAS],
)
def test_truth_7_1016d_the_channel_of_bas_is_sailed_from_east_to_west(ship, sail, at, serves):
    """The road home, which the owner's word did not ask and the directions did not give till the
    play reader's finding on dee76b69: by the same three marks, the wind east, the same ships as go
    the other way, and the 74 at the spring alone."""
    through, least, highest = _through_bas(ship, sail, at, west=True)
    assert abs(highest - (6.9 if at is BAS_NEAP else 9.3)) <= 0.2, round(highest, 2)
    if serves:
        assert through and least >= BAS_KEEP_M, round(least, 2)
    else:
        assert least < BAS_KEEP_M, round(least, 2)


ASKED_AT_BAS = [
    ("lugger", "set plain sail", BAS_NEAP),
    ("frigate-36", "set the topsails", BAS_NEAP),
    ("frigate-36", "set the topsails", BAS_SPRING),
    ("seventy-four", "set the topsails", BAS_SPRING),
]


@pytest.mark.parametrize("west", [False, True], ids=["east", "west"])
@pytest.mark.parametrize(
    ("ship", "sail", "at"),
    ASKED_AT_BAS,
    ids=[f"{s}-{'neap' if at is BAS_NEAP else 'spring'}" for s, _, at in ASKED_AT_BAS],
)
def test_truth_7_1016e_the_channel_of_bas_is_sailed_by_asking_the_ship(ship, sail, at, west):
    """The play reader's finding on 5b38584c: the bearings of 7-1016 are true, and a captain has
    only what the ship answers, by her compass; a frigate steered by asking for the figures then
    written struck at the top of a neap. By the figures as she answers them in the shipped games
    (seed 7), asked once a minute, she comes through both ways, and with a metre under her: by the
    figures first written the frigate has 0.67 m at the neap by this helm, and by the reader's
    she struck."""
    asked = BAS_WEST_ASKED if west else BAS_EAST_ASKED
    through, least, _ = _through_bas(ship, sail, at, west=west, asked=asked)
    assert through and least >= 1.0, round(least, 2)


@pytest.mark.parametrize("west", [False, True], ids=["east", "west"])
@pytest.mark.parametrize("seed", [1, 13])
def test_truth_7_1016f_two_marks_in_line_give_her_compass_its_error_and_she_comes_through(
    seed, west
):
    """Every ship has iron of her own, and the shipped games' figures do not serve them all: at
    seed 1, whose compass is nearly true going east, a frigate steered by them struck at each of
    three tides. The spires of St Pol de Léon on with the rock at either entrance bear what the
    chart says; what she answers over that is her error, and with it added to the true figures she
    comes through, at the compass nearly true and at the one six degrees out."""
    through, least, _ = _through_bas(
        "frigate-36", "set the topsails", (12, 16, 40), west=west, seed=seed, own_error=True
    )
    assert through and least >= BAS_KEEP_M, round(least, 2)


def test_truth_7_1016g_the_spires_of_st_pol_bear_as_written_on_with_each_rock():
    """The two lines of 7-1016f are the chart's own marks', to half a degree."""
    f = load_chart(CW).features
    for rock, on in ST_POL_ON.items():
        assert abs(_bearing(f[rock].position, f["st-pol-de-leon"].position) - on) <= 0.5, rock


@pytest.mark.parametrize("ship", ["frigate-36", "seventy-four"])
def test_truth_7_1016h_a_slack_helm_takes_a_ship_of_force_west_through_bas(ship):
    """The play reader's finding on 3975737a: going west by the first figure as it was, two degrees
    less on the Isle Verte, a 74 steered slackly (two degrees of course for each a mark is out, once
    a minute) struck the Roche Piguet's south end at the top of a spring. By the figure as it is she
    has three quarters of a metre and more; by the old one, by this helm, 0.64 m."""
    through, least, _ = _through_bas(
        ship, "set the topsails", BAS_SPRING, west=True, asked=BAS_WEST_ASKED, slack=True
    )
    assert through and least >= 0.75, round(least, 2)


def test_truth_7_1016c_the_marks_steered_by_at_bas_are_there_to_be_seen(cw):
    """The directions through the channel are by the eye, so each mark they name stands in the
    chart's ground at its place, near and far: the view reads the half-second grid and the 1-second
    heights close to, and beyond a mile the 3-second grid and heights alone, so each is asked by
    itself. Three stand above the highest tide; the Roche Piguet covers near high water, and dries
    more than half of it. (The Pierre Blanche was steered for and was open sea, six metres deep, and
    the English Castle a ledge from beyond a mile, till the lead asked.)"""
    from freesail.world.regimes import tide_span
    from freesail.world.tide import load_tide

    tide = load_tide()
    grids = {lv.level: lv for lv in cw.levels}
    heights = {h.key: h for h in cw.heights}
    for mark in ("grand-chateau-aux-anglois", "ile-verte-roscoff", "pierre-blanche-bas"):
        here = cw.features[mark].position
        top = tide_span(tide, here)[1]
        for level in (3, 2):
            row, col = (math.floor(x) for x in grids[level].global_cell(here.lat_deg, here.lon_deg))
            about = [grids[level].value(row + i, col + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
            assert max(about) > top, (mark, level, about)
        for key, sec in (("1s", 1), ("2", 3)):
            row = math.floor((here.lat_deg + 90) * 3600 / sec)
            col = math.floor((here.lon_deg + 180) * 3600 / sec)
            about = heights[key].window(row - 1, row + 2, col - 1, col + 2)
            assert np.isfinite(about).any() and np.nanmax(about) > top, (mark, key, about)
    here = cw.features["roche-piguet"].position
    assert tide_span(tide, here)[1] / 2 < cw.elevation_at(here) < tide_span(tide, here)[1]
    # and the first of them is as high from far as from near, to a third: 25 m, and 18
    castle = cw.features["grand-chateau-aux-anglois"].position
    tops = []
    for key, sec, n in (("1s", 1, 4), ("2", 3, 2)):
        row = math.floor((castle.lat_deg + 90) * 3600 / sec)
        col = math.floor((castle.lon_deg + 180) * 3600 / sec)
        tops.append(float(np.nanmax(heights[key].window(row - n, row + n, col - n, col + n))))
    assert tops[1] > tops[0] * 2 / 3, tops


# -- 7-1087: what stands above the tide has its ground ------------------------------------------


class _Drowned:
    """The chart, with every ground within a circle no higher than a metre over the datum."""

    def __init__(self, chart, about: Position, reach_m: float):
        self._chart, self._about, self._reach_m = chart, about, reach_m

    def __getattr__(self, name):
        return getattr(self._chart, name)

    def elevation_at(self, p):
        from freesail.world.geo import bearing_and_distance

        e = self._chart.elevation_at(p)
        if e is None or bearing_and_distance(self._about, p)[1] > self._reach_m:
            return e
        return min(float(e), 1.0)


def _found_drowned(chart) -> list[str]:
    ac = _tool("audit_chart")
    audit = ac.Audit()
    ac.check_marks(audit, chart, ac.Water(chart))
    return sorted(k for k in audit.keys() if k.startswith("g-drowned:"))


def test_truth_7_1087_what_stands_above_the_tide_has_its_ground(cw):
    """An islet, a headland, a castle or a tower that its source has above the highest tide stands
    on ground above it, as the chart is built: nothing of them can be sailed over. Fifteen of the
    region's could be, the mark a ship steers for through the channel of Bas among them (the
    second reading of step 2b-ii). Three are left, on the known list: Béniguet, whose ground the
    chart has, and whose mark stands 6 km from it; and the rocks under the Eddystone and the
    Longships lights, whose cure waits for the captains' planner and the far guard (7-1087b and
    7-1087c). The grid drowned again under the castle of Bas is found."""
    left = ["g-drowned:beniguet", "g-drowned:eddystone", "g-drowned:longships-light"]
    assert _found_drowned(cw) == left
    castle = cw.features["grand-chateau-aux-anglois"]
    assert _found_drowned(_Drowned(cw, castle.position, 400.0)) == sorted(
        [*left, f"g-drowned:{castle.id}"]
    )


def _marks_of_passage(cw, words: str, port: str, *ids: str) -> list[Position]:
    """The marks of a ship's way from `port`'s anchorage by the captains' planner."""
    from freesail.world.brains import _plan_of_legs
    from freesail.world.captains import Planner, read_intent
    from freesail.world.ports import load_port, port_files

    ports = {i: load_port(port_files()[i], cw) for i in (port, *ids)}
    found = SimpleNamespace(
        ports=ports,
        find=lambda t: next((p for p in ports.values() if str(t).lower() == p.name.lower()), None),
    )
    world = SimpleNamespace(chart=cw, dealings=found, ports=found)
    start = ports[port].anchorage.position
    legs = Planner(world).legs_for(read_intent(world, words), start, port)
    return [start] + [leg[1] for leg in _plan_of_legs(legs) if isinstance(leg[1], Position)]


def test_truth_7_1087b_a_ship_bound_east_from_plymouth_meets_nothing_her_guard_puts_her_about_for(
    cw,
):
    """Her way to the Start passes a cable from the Eddystone's tower. When the light was made a
    rock to a keel, the planner let the line by and the guard of a ship asleep did not: she was put
    about, stood south out of the Channel and never came home (truth 7-200, the owner's tender).
    The rock waits till both agree; the danger given back is seen here."""
    from freesail.api.readings import AHEAD_ABEAM_M
    from freesail.world.geo import bearing_and_distance

    way = _marks_of_passage(cw, "bound for Torbay via the Start", "plymouth", "torbay")
    mark = cw.features["eddystone"].position
    out = next(k for k, p in enumerate(way) if bearing_and_distance(p, mark)[1] < 3000.0)

    def met(chart) -> list[str]:
        found = []
        for a, b in zip(way[out:], way[out + 1 : out + 3], strict=False):
            toward, off = bearing_and_distance(a, b)
            found += chart.dangers_ahead(a, toward, off, AHEAD_ABEAM_M, wants_m=3.0)
        return [f.id for f, *_ in found]

    assert met(cw) == []
    rock = replace(cw.features["eddystone"], kind="rock", extent_m=100.0)
    line_passes = cw.line_passes

    class Given:
        dangers_ahead = type(cw).dangers_ahead

        def line_passes(self, a, b, within_m):
            dx, dy = a.offset_to(b)
            x, y = a.offset_to(rock.position)
            t = min(1.0, max(0.0, (x * dx + y * dy) / (dx * dx + dy * dy)))
            off = math.hypot(x - t * dx, y - t * dy)
            hit = [(rock, off, off <= rock.extent_m)] if off <= within_m + rock.extent_m else []
            return hit + line_passes(a, b, within_m)

    assert met(Given()) == ["eddystone"]


def test_truth_7_1087c_no_ship_for_plymouth_goes_round_by_the_lizard_for_the_eddystones_sake(cw):
    """The Eddystone given as land in the grid, as it was first mended, stood 1.4 miles from
    Plymouth's mark in from the sea, within the planner's offing of three: ships from Brest, Morlaix
    and the west went round by the Lizard's track, 12 to 27 miles about. The way from the Iroise is
    the straight one."""
    from freesail.world.geo import bearing_and_distance

    way = _marks_of_passage(cw, "bound for Plymouth", "brest", "plymouth")
    miles = sum(bearing_and_distance(a, b)[1] for a, b in zip(way, way[1:], strict=False)) / 1852
    assert 170.0 < miles < 184.0, miles  # 178.5 by the straight way; 190.3 by the Lizard


# -- 7-1095: the harbours from afar -------------------------------------------------------------


def _from_afar(chart, here: Position, reach_m: float) -> tuple[float, float | None]:
    """The highest ground of the 3-second grid within a reach of a place, and the highest of the
    3-second heights there (None where they hold none)."""
    grid = next(lv for lv in chart.levels if lv.level == 2)
    row, col = (math.floor(x) for x in grid.global_cell(here.lat_deg, here.lon_deg))
    m = math.ceil(reach_m / grid.cell_m)
    n = math.ceil(m / math.cos(math.radians(here.lat_deg)))
    ground = [
        v
        for i in range(-m, m + 1)
        for j in range(-n, n + 1)
        if (v := grid.value(row + i, col + j)) is not None
    ]
    layer = next(h for h in chart.heights if h.key == "2")
    held = layer.window(row - m, row + m + 1, col - n, col + n + 1)
    return max(ground), float(np.nanmax(held)) if np.isfinite(held).any() else None


FROM_AFAR = [
    "drakes-island",
    "mount-batten",
    "plymouth-mewstone",
    "star-castle",
    "peninnis-head",
    "round-island-scilly",
    "nornour",
    "annet",
    "hugh-town",
    "brest-castle",
    "perharidy-point",
    "batz-st-pol",
    "pendennis-castle",
    "pierre-blanche-bas",
    "grand-chateau-aux-anglois",
]


@pytest.mark.parametrize("mark", FROM_AFAR)
def test_truth_7_1095_a_harbours_mark_stands_from_afar(cw, mark):
    """Beyond two kilometres the view reads the 3-second grid and heights alone. Twelve marks of
    the western Channel's harbours stood in the fine grid and were water or low shore in that one;
    each stands in both of its layers, over the highest tide."""
    from freesail.world.regimes import tide_span
    from freesail.world.tide import load_tide

    here = cw.features[mark].position
    top = tide_span(load_tide(), here)[1]
    ground, height = _from_afar(cw, here, 120.0)
    assert ground > top and height is not None and height > top, (ground, height, top)


@pytest.mark.parametrize(
    "harbour", ["falmouth-helford", "plymouth-cawsand", "scilly", "brest-iroise", "roscoff"]
)
def test_truth_7_1095b_no_land_is_seen_from_afar_where_the_harbour_has_none(cw, harbour):
    """And the rivers cut in the fine grid had the old hill over them in the other: 268 heights of
    three seconds stood over Falmouth's rivers and shores, 218 over Plymouth's. No height is held
    now where the fine grid has no ground over the highest tide in the whole of the cell under it,
    and where less than half of it is, the height is a small islet's, and there are few."""
    tools = str(ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    bc, bh = (importlib.import_module(n) for n in ("build_charts", "build_heights"))
    spec = load_manifest()["regions"][CW]
    tiles = [t for t in spec["tiles"]["3"] if t["harbour"] == harbour]
    ((south, west, fine),) = bc.harbours_elsewhere("", {CW: {"tiles": {"3": tiles}}})
    n, cell = 6, 3
    # the first coarse cell whole on the patch, on the whole world's grid of three seconds
    row, col = math.ceil((south + 90 * 3600) / cell), math.ceil((west + 180 * 3600) / cell)
    i = round((row * cell - 90 * 3600 - south) * 2)
    j = round((col * cell - 180 * 3600 - west) * 2)
    rows, cols = (fine.shape[0] - i) // n, (fine.shape[1] - j) // n
    lats = ((row + np.arange(rows) + 0.5) * cell - 90 * 3600) / 3600
    lons = ((col + np.arange(cols) + 0.5) * cell - 180 * 3600) / 3600
    box = {"south": lats[0], "north": lats[-1], "west": lons[0], "east": lons[-1]}
    tide = np.asarray(bh.highest_tide_grid(box).sample(lats, lons), dtype=float)
    under = fine[i : i + rows * n, j : j + cols * n].reshape(rows, n, cols, n)
    land = (under > tide[:, None, :, None]).mean(axis=(1, 3))
    layer = next(h for h in cw.heights if h.key == "2")
    held = np.isfinite(layer.window(row, row + rows, col, col + cols))
    assert held.sum() > 1000
    assert not (held & (land == 0)).any(), int((held & (land == 0)).sum())
    assert (held & (land < 0.5)).sum() <= 8, int((held & (land < 0.5)).sum())


# -- 7-1096: the road of Bas to Bellin's second sounding, and two marks on their own hills --------


def test_truth_7_1096_the_road_of_bas_holds_three_brasses_at_both_of_bellins_soundings(cw):
    """Bellin writes 3 twice in the Chenal de Bas over against the great cove. The road ended short
    of the second, and north of it GEBCO's fill dried 2.4 m where a lugger struck (the play reader,
    on dee76b69). By the fit of the sheet that places its rocks both soundings are water of three
    brasses at the low water of springs, and so is the place where she struck."""
    three_brasses = 3 * 1.62 - 1.3  # the Dépôt's brasse, the low water of springs over the datum
    for lat, lon in ((48.7359, -4.0140), (48.7381, -4.0150), (48.7377, -4.0119)):
        depth = cw.depth_at(Position(lat_deg=lat, lon_deg=lon))
        assert depth == pytest.approx(three_brasses, abs=0.1), (lat, lon, depth)


@pytest.mark.parametrize("mark", ["st-michaels-mount", "bec-de-la-chevre"])
def test_truth_7_1096b_a_mark_stands_on_its_own_hill(cw, mark):
    """St Michael's Mount stood in the sea 285 m from its top, and the Bec de la Chèvre 425 m from
    its head: the ground at each one's own point is half the height it is given and more. (The
    Mount is steep and small, and the 3-second heights have 38 m at its point for its 60.)"""
    f = cw.features[mark]
    height = cw.land_height_at(f.position)
    assert height is not None and f.height_m / 2 <= height <= f.height_m * 1.2, height


# -- 7-1101: the rocks before Dartmouth ------------------------------------------------------------

CM = "channel-mid"


@pytest.fixture(scope="module")
def cm():
    return load_chart(CM)


def test_truth_7_1101_the_blackstone_and_the_homestone_lie_by_imrays_marks(cm):
    """Imray 1874, pp. 71 and 72: the Blackstone about a cable from its own point; the Homestone
    four cables S.W. by S. from it, and a quarter of a mile from Combe point. By the compass of his
    day, some 21 1/2 degrees west. The Blackstone stood in the middle of the approach, and a brig
    sailing in for the harbour struck."""
    from freesail.world.geo import bearing_and_distance

    black, home = (cm.features[i].position for i in ("the-blackstone-dartmouth", "the-homestone"))
    point, combe = Position(50.3353, -3.5637), Position(50.3275, -3.5701)
    assert bearing_and_distance(point, black)[1] == pytest.approx(185.0, abs=40.0)
    bears, off = bearing_and_distance(home, black)
    assert off == pytest.approx(4 * 185.2, abs=60.0)
    assert (bears + 21.5) % 360.0 == pytest.approx(33.75, abs=3.0)
    assert bearing_and_distance(home, combe)[1] == pytest.approx(463.0, abs=80.0)


def test_truth_7_1102_the_open_channels_stream_does_not_run_through_the_dart():
    """At the low water of a spring the open Channel's stream, 1.4 knots W S W, ran across the river
    and through its hills. The Range has "very little tide" (Imray 1874, p. 73), and the river is
    held as slack; outside the line of the Blackstone and Froward Point, and off to the east of the
    point, the stream runs as it did."""
    from datetime import datetime

    from freesail import units
    from freesail.world.tide import load_tide

    tide, low = load_tide(), datetime(1805, 6, 14, 13)

    def knots(lat: float, lon: float) -> float:
        return units.ms_to_knots(math.hypot(*tide.stream_at(Position(lat, lon), low)))

    within = ((50.3503, -3.5744), (50.3450, -3.5700), (50.3420, -3.5637), (50.3345, -3.5490))
    for lat, lon in within:
        assert knots(lat, lon) < 0.25, (lat, lon)
    for lat, lon in ((50.3330, -3.5490), (50.3170, -3.5490), (50.3345, -3.5300)):
        assert knots(lat, lon) == pytest.approx(1.4, abs=0.1), (lat, lon)


# -- 7-1097: the Dart in its own bed --------------------------------------------------------------

# Collins's soundings (1693, chart 15), in fathoms at the low water of springs, each on the river's
# middle as the land model has it, at a place read here by hand
COLLINS_IN_THE_DART = [
    ("the anchor in the mouth", 50.3386, -3.5602, 8),
    ("the mouth", 50.3401, -3.5618, 7),
    ("within the castle", 50.3426, -3.5642, 13),
    ("off Warfleet", 50.3452, -3.5713, 12),
    ("round Kingswear Point", 50.3485, -3.5753, 15),
    ("the same", 50.3496, -3.5749, 20),
    ("abreast of Kingswear", 50.3503, -3.5744, 10),
    ("the anchor below the quay", 50.3512, -3.5741, 7),
    ("the row above the quay", 50.3530, -3.5737, 3),
    ("above it", 50.3564, -3.5738, 5),
    ("off Old Mill bay", 50.3618, -3.5781, 8),
    ("by the Anchor Stone", 50.3806, -3.5909, 12),
    ("off Dittisham", 50.3839, -3.5934, 7),
]


@pytest.mark.parametrize(("where", "lat", "lon", "fathoms"), COLLINS_IN_THE_DART)
def test_truth_7_1097_the_dart_has_collinss_water_in_its_own_bed(cm, where, lat, lon, fathoms):
    """The river stood up to 530 m east of its bed, through the side of Kingswear's hill, and its
    own bed was low land (carried fault 266)."""
    depth = cm.depth_at(Position(lat_deg=lat, lon_deg=lon))
    assert depth == pytest.approx(fathoms * 1.8288 - 0.8, abs=0.1), (where, depth)


def test_truth_7_1097b_kingswears_hill_stands_where_the_river_ran_and_the_castles_on_their_rocks(
    cm,
):
    """Where the old channel lay, and the old anchorage, there is ground over the highest tide; and
    each castle stands on ground over it with the river within a cable."""
    from freesail.world.regimes import tide_span
    from freesail.world.tide import load_tide

    top = tide_span(load_tide(), Position(lat_deg=50.35, lon_deg=-3.57))[1]
    for lat, lon in ((50.3470, -3.5675), (50.3480, -3.5690), (50.3490, -3.5706)):
        assert cm.depth_at(Position(lat_deg=lat, lon_deg=lon)) < -top, (lat, lon)
    for mark in ("dartmouth-castle", "kingswear-castle"):
        here = cm.features[mark].position
        assert cm.depth_at(here) < -top, mark
        away = [
            Position(here.lat_deg + 0.0008 * i, here.lon_deg + 0.0013 * j)
            for i in (-1, 0, 1)
            for j in (-1, 0, 1)
        ]
        assert max(cm.depth_at(p) for p in away) > 5.0, mark


@pytest.mark.parametrize("region", [CM, CW])
def test_truth_7_1098_a_brig_and_a_frigate_swing_clear_at_dartmouth_at_the_lowest_tide(region):
    """At the anchorage each floats over her whole circle at the lowest of the tide, on the patch's
    chart and on the western Channel's alone, which has the river by the harbours' rule; and a
    schooner at the mooring. In the old channel, 170 m wide, a brig and a frigate touched as they
    swung (the reader's trials)."""
    from freesail.world.ports import load_port, port_files
    from freesail.world.regimes import figures_of_file, floats_on_her_circle
    from freesail.world.tide import load_tide

    chart, tide = load_chart(region), load_tide()
    port = load_port(port_files()["dartmouth"], chart)
    for ship, spot in (
        ("brig", "anchorage"),
        ("frigate-36", "anchorage"),
        ("topsail-schooner", "mooring"),
    ):
        figures = figures_of_file(f"data/ships/{ship}.yaml")
        assert floats_on_her_circle(chart, tide, getattr(port, spot).position, figures), (
            ship,
            spot,
        )


# the river's middle as a pilot has it, from the Range to the anchorage
UP_THE_DART = [
    (50.3348, -3.5567),
    (50.3393, -3.5610),
    (50.3420, -3.5637),
    (50.3442, -3.5658),
    (50.3450, -3.5683),
    (50.3453, -3.5712),
    (50.3462, -3.5742),
    (50.3480, -3.5753),
    (50.3503, -3.5744),
]


@pytest.mark.parametrize("out", [False, True], ids=["in", "out"])
@pytest.mark.parametrize(
    ("ship", "sail"), [("brig", "set the topsails"), ("frigate-36", "set the topsails")]
)
def test_truth_7_1099_a_ship_sails_into_the_dart_and_out_at_low_water(ship, sail, out):
    """With a leading wind and by helm orders alone, at the low water of a spring tide: in from the
    Range between the castles, round Kingswear Point and up to the anchorage, and out again, with
    three metres and more under her keel in the Range and eight in the river. On the old chart three
    of seven took the ground (the reader's trials); and in the river's own bed they did still, till
    the Blackstone was out of the fairway (7-1101) and the open Channel's stream out of the river
    (7-1102)."""
    from datetime import datetime

    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    from freesail.world.geo import bearing_and_distance

    way = UP_THE_DART[::-1] if out else [(50.3345, -3.5490), *UP_THE_DART]
    (lat, lon), marks = way[0], [Position(*p) for p in way[1:]]
    if out:
        marks.append(Position(50.3345, -3.5490))
    world = make_world(
        7,
        str(ROOT / "data" / "ships" / f"{ship}.yaml"),
        Scenario(
            start_time=datetime(1805, 6, 14, 12, 30),
            wind_from_deg=340.0 if out else 160.0,
            wind_speed_kn=9.0,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=200.0 if out else 290.0,
            ship_speed_kn=3.0,
            position={"lat_deg": lat, "lon_deg": lon},
            chart="atlantic-east",
            ports=["dartmouth"],
            nation="britain",
        ),
    )
    assert world.submit(sail).kind != "order.rejected"
    draught = float(world.ship.hull.spec.draught_m)
    least, river, lowest, steered = math.inf, math.inf, math.inf, None
    for _ in range(400):
        while marks and bearing_and_distance(world.position, marks[0])[1] < 120.0:
            marks.pop(0)
        if not marks:
            break
        course = round(bearing_and_distance(world.position, marks[0])[0]) % 360
        if course != steered:
            steered = course
            assert world.submit(f"steer {course:03d}").kind != "order.rejected"
        world.run(15)
        assert not world.ground.aground, (ship, world.position)
        lowest = min(lowest, world.tide_height_m)
        under = world.tide_height_m + world.chart.depth_at(world.position) - draught
        least = min(least, under)
        if world.position.lat_deg > 50.3400:
            river = min(river, under)
    assert not marks, (ship, world.position, len(marks))
    assert lowest <= 1.5, round(lowest, 2)  # the lowest of the springs of that June, 1.42 m
    assert least >= 3.0 and river >= 8.0, (round(least, 2), round(river, 2))


def test_truth_7_1101b_kingswear_castle_is_in_one_with_the_blackstone_from_the_homestone(cm):
    """Imray's third fact of the two rocks (1874, p. 71), which wants the castle in its place: "the
    marks for the shoalest spot are Kingswear castle in one with the Blackstone rock, N.E. by N."
    """
    from freesail.world.geo import bearing_and_distance

    black, home, castle = (
        cm.features[i].position
        for i in ("the-blackstone-dartmouth", "the-homestone", "kingswear-castle")
    )
    rock, keep = (bearing_and_distance(home, x)[0] for x in (black, castle))
    assert keep - rock == pytest.approx(0.0, abs=3.0)
    assert (keep + 21.5) % 360.0 == pytest.approx(33.75, abs=3.0)


# -- 7-1100: Mylor Point on its own shore ----------------------------------------------------------


def test_truth_7_1100_mylor_point_is_on_the_western_shore_and_whites_lines_lead_by_it(cw):
    """Mylor Point stood on the eastern shore of Carrick Road, 1.9 km from its place, and the two
    leading lines into Falmouth are laid by it (carried fault 288). White 1835, p. 26: by the
    eastern channel it bears north a quarter east, by the western north by east a half east; by the
    compass of his day, some 25 degrees west, 338 and 352 true. Each from its channel's middle."""
    from freesail.world.geo import bearing_and_distance

    point, road = cw.features["mylor-point"], cw.features["carrick-road"]
    assert point.lon_deg < road.lon_deg - 0.005
    height = cw.land_height_at(point.position)
    assert height is not None and height > 0.0
    for line, true in (("falmouth-eastern-channel", 338.0), ("falmouth-western-channel", 352.0)):
        lead = cw.features[line]
        assert lead.bearing_deg == true and lead.marks[0] == "mylor-point"
        bears = bearing_and_distance(lead.position, point.position)[0]
        assert abs((bears - true + 180.0) % 360.0 - 180.0) <= 3.0, (line, round(bears, 1))
        assert cw.depth_at(lead.position) > 5.0


def test_truth_7_1104_the_black_rocks_mark_stands_on_the_rock(cw):
    """The mark at Falmouth stood 369 m south of the rock, in 9 m of water, and a ship strikes by
    the mark: a brig ran over the rock's own place and was stove a cable and a half beyond it (the
    chart's reader's sixth verdict). It stands where the six-inch Ordnance sheet has the beacon, on
    the shoalest water of the entrance; and both of White's leading lines pass it clear. The same
    sheet draws it some 60 m long, and its size on file is that and no wider (it was 100 m each way,
    by nobody's word)."""
    from freesail.world.geo import bearing_and_distance

    rock = cw.features["black-rock-falmouth"]
    assert cw.depth_at(rock.position) < 5.0
    assert 30.0 <= rock.extent_m <= 50.0  # half its length, and a ship's breadth of doubt
    entrance = [
        Position(50.1400 + 0.0001 * i, -5.0400 + 0.00015 * j)
        for i in range(101)
        for j in range(101)
    ]
    shoalest = min(entrance, key=cw.depth_at)
    assert cw.depth_at(shoalest) < 3.5
    assert bearing_and_distance(rock.position, shoalest)[1] < 150.0
    for line in ("falmouth-eastern-channel", "falmouth-western-channel"):
        lead = cw.features[line]
        to_rock, off = bearing_and_distance(lead.position, rock.position)
        clear = abs(off * math.sin(math.radians(to_rock - lead.bearing_deg)))
        assert clear > 1.5 * 185.2, (line, round(clear))


def test_truth_7_1110_the_pilots_course_out_of_falmouth_is_whites_line_turned_about(cw):
    """The course out of Carrick Road was S by E, and the ebb, the tide a ship leaves on, set her
    over the Black Rock. It is White's leading line for the eastern channel turned about (1835,
    p. 26: "Killiganoon House on with Milor Point bearing N. 1/4 E. ... will carry a ship in the
    mid-channel"), and his word on the bank to the east of it is in the pilot's mouth."""
    from freesail.world.geo import destination, off_the_line_m
    from freesail.world.ports import load_port, port_files

    port = load_port(port_files()["falmouth"], cw)
    line = cw.features["falmouth-eastern-channel"]
    out, road = port.pilot.course_out_deg, port.anchorage.position
    assert out == (line.bearing_deg + 180.0) % 360.0
    rock = cw.features["black-rock-falmouth"].position
    assert off_the_line_m(road, destination(road, out, 3500.0), rock) > 3.0 * 185.2
    assert off_the_line_m(road, destination(road, 169.0, 3500.0), rock) < 2.0 * 185.2
    said = port.pilot.words["channel"]
    assert "Go out with the ebb" in said and "St Mawes Bank than eight or nine fathoms" in said


@pytest.mark.parametrize("ship", ["frigate-36", "seventy-four"])
def test_truth_7_1110b_a_ship_goes_out_of_carrick_road_on_the_ebb_by_the_pilots_course(ship):
    """At half ebb of a spring, the wind west: she clears St Mawes Bank and the rock both."""
    from datetime import datetime

    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    from freesail.world.geo import bearing_and_distance
    from freesail.world.ports import load_port, port_files

    port = load_port(port_files()["falmouth"], load_chart("channel-west"))
    road = port.anchorage.position
    world = make_world(
        7,
        str(ROOT / "data" / "ships" / f"{ship}.yaml"),
        Scenario(
            start_time=datetime(1805, 6, 28, 8, 30),
            wind_from_deg=270.0,
            wind_speed_kn=11.0,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=port.pilot.course_out_deg,
            ship_speed_kn=2.0,
            position={"lat_deg": road.lat_deg, "lon_deg": road.lon_deg},
            chart="channel-west",
            ports=["falmouth"],
            nation="britain",
        ),
    )
    before = world.tide_height_m
    assert world.submit("set plain sail").kind != "order.rejected"
    assert world.submit("steer south-south-east").kind != "order.rejected"
    for _ in range(60):
        world.run(30)
        assert not world.ground.aground, world.position
        if bearing_and_distance(road, world.position)[1] > 3600.0:
            break
    assert bearing_and_distance(road, world.position)[1] > 3600.0
    assert 2.0 < world.tide_height_m < before < 4.0


def test_truth_7_1103_the_two_lines_have_their_own_houses_and_no_lookout_raises_them(cw):
    """Each of White's two lines had a headland for its second mark, so the map drew it out of the
    channel and a captain could "take" it with the wrong two in one (carried fault 290). Each has
    its house's own place now, on the map alone: the house, Mylor Point and the line's own point in
    the channel lie in one within two degrees; the house is no feature, so no lookout names it; and
    a captain who asks the line's bearing is told so, his account unmoved."""
    from datetime import datetime

    from freesail.api.queries import chart_block
    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    from freesail.world.geo import bearing_and_distance

    world = make_world(
        7,
        str(ROOT / "data" / "ships" / "frigate-36.yaml"),
        Scenario(
            start_time=datetime(1805, 6, 12, 10, 0),
            position={"lat_deg": 50.1600, "lon_deg": -5.0330},
            chart="atlantic-east",
        ),
    )
    world.run(60)
    point = cw.features["mylor-point"]
    assert world.lookout.find(point.name) is not None
    served = {f["id"]: f for f in chart_block(world)["features"]}
    account = world.navigation.reckoning.position
    for line, house in (
        ("falmouth-eastern-channel", "Killiganoon house"),
        ("falmouth-western-channel", "Feock house"),
    ):
        lead = cw.features[line]
        assert lead.marks == ("mylor-point",) and lead.far["name"] == house
        far = Position(lead.far["lat_deg"], lead.far["lon_deg"])
        for a, b in ((lead.position, point.position), (point.position, far)):
            off = bearing_and_distance(a, b)[0] - lead.bearing_deg
            assert abs((off + 180.0) % 360.0 - 180.0) <= 2.0, (line, round(off, 1))
        assert cw.land_height_at(far) > 0.0
        assert served[line]["far"] == lead.far and served[line]["marks"] == ["mylor-point"]
        assert not [f for f in cw.features.values() if f.kind != "transit" and house in f.name]
        assert world.lookout.find(house) is None
        said = world.submit(f"take a bearing of {lead.name}")
        assert said.kind == "order.rejected"
        assert f"{house} is not made out from the ship" in said.text
        assert "take a bearing of Mylor Point" in said.text
    assert world.navigation.reckoning.position == account
