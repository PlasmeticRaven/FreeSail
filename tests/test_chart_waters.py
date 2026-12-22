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
  at the midpoints; joined at every level; its bed no higher than its banks.
- 7-1015: the marks' ground (`tools/marks_ground.py`): derived from a chart without it; a trim
  joined to the chart's own land; water shut in taken; a shore's high ground and no lower.
- 7-1016: the channel of Bas sailed through from west to east by its marks: the cutter on the flood,
  a brig and a frigate by the middle of its eastern gap when the tide serves.
"""

from __future__ import annotations

import importlib
import json
import math
import sys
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
# last moved them: re-counted by whoever changes a patch, a way or the marks' ground.
LAND_CELLS = {
    "falmouth-helford": 4221022,
    "plymouth-cawsand": 1694209,
    "scilly": 172725,
    "brest-iroise": 2943479,
    "roscoff": 426801,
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


# -- 7-1016: the channel of Bas by the eye ------------------------------------------------------

# The fairway her track must keep to: the line of the English Castle from the western entrance, and
# from the Isle Verte the middle between the Castle and the Pierre Blanche; a cable either hand
BAS_FAIRWAY = ((48.7360, -4.0480), (48.7363, -3.9875), (48.7344, -3.9735), (48.7350, -3.9620))
CUTTER_KEEP_M = 0.5


def _bearing(a: Position, b: Position) -> float:
    from freesail.world.geo import bearing_and_distance

    return bearing_and_distance(a, b)[0]


def _off_the_fairway(p: Position) -> float:
    points = [Position(*q) for q in BAS_FAIRWAY]
    best = math.inf
    for a, b in zip(points, points[1:], strict=False):
        (x, y), (u, v) = a.offset_to(p), a.offset_to(b)
        t = min(max((x * u + y * v) / (u * u + v * v), 0.0), 1.0)
        best = min(best, math.hypot(x - t * u, y - t * v))
    return best


def test_truth_7_1016_the_cutter_goes_through_the_channel_of_bas_by_its_marks():
    """The owner's word of 2026-12-17: "I would be glad to see that the channel of Bas is navigable
    straight through from west to east using visual navigation." On the flood from half tide, by
    helm orders alone and the marks alone: from the western entrance the English Castle is kept on
    one bearing, a little north of east, through the road and the neck the owner ringed, till the
    Isle Verte bears south; then the Pierre Blanche is brought on the bow, and she passes between
    the two. She touches nothing, keeps half a metre and more under her, and keeps the fairway.
    At low water there is no passing (Faden 1793, p. 45). She rounds the south end of the eastern
    gap's sill; a longer ship crosses it (7-1016b)."""
    from datetime import datetime

    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    from freesail.world.geo import bearing_and_distance

    world = make_world(
        7,
        str(ROOT / "data" / "ships" / "cutter.yaml"),
        Scenario(
            start_time=datetime(1805, 6, 25, 12, 36),
            wind_from_deg=270.0,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=90.0,
            ship_speed_kn=4.0,
            position={"lat_deg": 48.7360, "lon_deg": -4.0480},
            chart=CW,
            ports=["roscoff"],
            nation="britain",
        ),
    )
    marks = world.chart.features
    castle = marks["grand-chateau-aux-anglois"].position
    white = marks["pierre-blanche-bas"].position
    verte = marks["ile-verte-roscoff"].position
    draught = float(world.ship.hull.spec.draught_m)
    assert 4.9 < world.tide_height_m < 5.3  # half tide, and making
    assert world.tide_state.rising
    leg, steered, driest, wide, least = 1, None, -math.inf, 0.0, math.inf
    for _half_minute in range(240):
        here = world.position
        if leg == 1 and here.lon_deg > -4.0 and _bearing(here, verte) > 175.0:
            leg = 2  # the Isle Verte bears south
        if leg == 2 and bearing_and_distance(here, white)[1] < 370.0:
            leg = 3  # two cables from the Pierre Blanche
        if leg == 3 and here.lon_deg > white.lon_deg:
            leg = 4  # past her
        if leg == 1:
            course = _kept(_bearing(here, castle), 88.5, 25.0)
        elif leg == 2:
            course = _kept(_bearing(here, white), 100.0, 30.0)
        else:
            course = 84.0 if leg == 3 else 90.0  # a little to the north, and past her
        if round(course) != steered:
            steered = round(course)
            assert world.submit(f"steer {steered:03d}").kind != "order.rejected"
        world.run(30)
        here = world.position
        ground = -world.chart.depth_at(here)
        driest = max(driest, ground)
        least = min(least, world.tide_height_m - ground - draught)
        wide = max(wide, _off_the_fairway(here))
        assert not world.ground.aground, (leg, here.lat_deg, here.lon_deg)
        if here.lon_deg > -3.962:
            break
    assert leg == 4 and world.position.lon_deg > -3.962
    assert least >= CUTTER_KEEP_M, round(least, 2)
    assert wide <= 185.2, round(wide)
    assert 1.0 <= driest <= 3.5, round(driest, 1)  # nothing passes at low water


# Ships that draw more than the cutter, by the middle of the eastern gap: its sill dries 3.8 m from
# the English Castle to the Pierre Blanche's own ground, and is lower only at its southern end,
# where a long ship has no room to turn. (the ship, June 1805, seventy-five minutes before high
# water, and that high water): the brig near the middle of the month's tides, the frigate at the
# springs; at the neaps' seven metres neither has the water there
BY_THE_MIDDLE = (
    ("brig", (24, 13, 55), 7.9),
    ("frigate-36", (28, 16, 55), 9.3),
)


@pytest.mark.parametrize(("ship", "at", "high"), BY_THE_MIDDLE, ids=[b[0] for b in BY_THE_MIDDLE])
def test_truth_7_1016b_a_brig_and_a_frigate_go_through_by_the_middle_when_the_tide_serves(
    ship, at, high
):
    """The same channel for a larger ship: the English Castle on 086 through the road and the neck,
    whose north bank is steep; from the Isle Verte bearing south, the Castle and the Pierre
    Blanche held equally open on either bow, so that the stream, which sets to the north
    toward high water, is leaned against; past them, east. She touches nothing and has half a
    metre under her over the sill."""
    from datetime import datetime

    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    day, hour, minute = at
    world = make_world(
        7,
        str(ROOT / "data" / "ships" / f"{ship}.yaml"),
        Scenario(
            start_time=datetime(1805, 6, day, hour, minute),
            wind_from_deg=270.0,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=90.0,
            ship_speed_kn=4.0,
            position={"lat_deg": 48.7360, "lon_deg": -4.0480},
            chart=CW,
            ports=["roscoff"],
            nation="britain",
        ),
    )
    marks = world.chart.features
    castle = marks["grand-chateau-aux-anglois"].position
    white = marks["pierre-blanche-bas"].position
    verte = marks["ile-verte-roscoff"].position
    draught = float(world.ship.hull.spec.draught_m)
    leg, steered, sill, least, highest = 1, None, -math.inf, math.inf, 0.0
    for _half_minute in range(200):
        here = world.position
        if leg == 1 and here.lon_deg > -4.0 and _bearing(here, verte) > 175.0:
            leg = 2  # the Isle Verte bears south
        if leg == 2 and _bearing(here, white) > 170.0:
            leg = 3  # between the two and past them
        if leg == 1:
            course = _kept(_bearing(here, castle), 86.0, 25.0)
        elif leg == 2 and _bearing(here, castle) < 90.0:
            middle = (_bearing(here, castle) + _bearing(here, white)) / 2
            course = (middle + min(max(4.0 * (middle - 90.0), -30.0), 30.0)) % 360.0
        else:
            course = 90.0
        if round(course) != steered:
            steered = round(course)
            assert world.submit(f"steer {steered:03d}").kind != "order.rejected"
        world.run(30)
        here = world.position
        assert not world.ground.aground, (leg, here.lat_deg, here.lon_deg)
        ground = -world.chart.depth_at(here)
        sill, highest = max(sill, ground), max(highest, world.tide_height_m)
        least = min(least, world.tide_height_m - ground - draught)
        if here.lon_deg > -3.962:
            break
    assert leg == 3 and world.position.lon_deg > -3.962
    assert least >= 0.5, round(least, 2)
    assert 3.5 <= sill <= 4.0, round(sill, 2)  # the sill she crosses, whatever she draws
    assert abs(highest - high) <= 0.2, round(highest, 2)


def _kept(bearing: float, on: float, most: float) -> float:
    """The course that keeps a mark on a bearing: a mark that opens is steered for, and past."""
    return (bearing + min(max(6.0 * (bearing - on), -most), most)) % 360.0
