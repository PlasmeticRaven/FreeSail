"""Package 32: the chart data and the queries (spec M5 §10, §11; the study
docs/design/ChartData.md §5).

The manifest and its sources (every licence in the allowed list, every feature and
override citing a source, the region's tiles present and under the size the brief sets);
the tiles' arithmetic (the tile under a point by integer arithmetic, the predictor's round
trip, bilinear across a tile edge); the four queries against the real data (depth here,
aground short-circuited, nearest coast, in sight of what); the period patches in the
tiles; the readings on a ship with a chart and without; and the coast-distance hook
bringing the sea breeze and the coastal fog alive on a summer afternoon off Falmouth.
Truth 65 and the pace truth are in test_known_truths.py.
"""

from __future__ import annotations

import importlib.util
import json
import math
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import yaml

from freesail import units
from freesail.api import readings as R
from freesail.api.session import make_world
from freesail.core.world import Scenario, World
from freesail.world import chart as C
from freesail.world.chart import Chart, Feature, load_chart, load_manifest
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.weather import (
    FOG_COAST_KM,
    SEA_BREEZE_MAX_KN,
    SEA_BREEZE_REACH_KM,
    Weather,
)

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "data" / "charts"
FRIGATE = "data/ships/frigate-36.yaml"
SCHOONER = "data/ships/topsail-schooner.yaml"
REGION = "channel-west"

# The brief's budget for the committed region (C §5.3; package 32): the region's tiles and
# coast under 25 MB compressed. The world and the Atlantic levels are the tool's and are
# not committed (spec M5 §10).
REGION_BUDGET_BYTES = 25 * 1024 * 1024

LIZARD = Position(49.9594, -5.2067)
OFF_THE_LIZARD = Position(49.90, -5.20)
CARRICK_ROADS = Position(50.160, -5.0355)  # the deep water of the Road, off Trefusis
MID_CHANNEL = Position(49.5, -5.0)


def build_tool():
    """The build tool as a module, for its allowed-licence list and its tile arithmetic."""
    spec = importlib.util.spec_from_file_location(
        "build_charts", ROOT / "tools" / "build_charts.py"
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module  # the dataclasses look their module up here
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def chart() -> Chart:
    return load_chart(REGION)


@pytest.fixture(scope="module")
def manifest() -> dict:
    return load_manifest()


def chart_world(
    lat: float,
    lon: float,
    ship: str = FRIGATE,
    heading: float = 0.0,
    start: datetime = datetime(1805, 6, 1, 10, 0),
    seed: int = 7,
    **kw,
) -> World:
    sc = Scenario(
        start_time=start,
        wind_from_deg=270.0,
        wind_speed_kn=12.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading,
        position={"lat_deg": lat, "lon_deg": lon},
        region=REGION,
        **kw,
    )
    return make_world(seed, ship, sc)


# ---------------------------------------------------------------------------
# The manifest, the sources and the hand-made files (C §5.4 step 5's test)
# ---------------------------------------------------------------------------


def test_every_source_in_the_manifest_has_an_allowed_licence_with_its_text_kept(manifest):
    tool = build_tool()
    assert "ODbL" not in " ".join(tool.ALLOWED_LICENCES)
    sources = manifest["sources"]
    assert {"gebco_2025", "emodnet_dtm_2024"} <= set(sources)
    for sid, s in sources.items():
        assert s["licence"] in tool.ALLOWED_LICENCES, sid
        assert (ROOT / s["licence_text"]).exists(), s["licence_text"]
        assert s["attribution"] and s["home"]
        for f in s["fetched"]:
            assert len(f["sha256"]) == 64 and f["bytes"] > 0 and f["retrieved"]
    # the two sources the tiles are cut from were fetched; the two cross-checks say so
    assert sources["gebco_2025"]["fetched"] and sources["emodnet_dtm_2024"]["fetched"]
    assert sources["shom_homonim"]["status"].startswith("not fetched")
    assert (
        "Not for navigation" in manifest["attribution"]
        or "not for navigation" in manifest["attribution"]
    )


def test_every_feature_and_every_override_cites_a_source():
    tool = build_tool()
    features, _ = tool.load_features(REGION)
    assert len(features) >= 150
    for f in features:
        assert str(f["source"]).strip(), f["id"]
        assert str(f["says"]).strip(), f["id"]
        assert f["kind"] in tool.FEATURE_KINDS
    patches, records = tool.load_overrides(REGION)
    # six before package 147 drew the Dart once, in the middle Channel's file
    assert len(records) == 5 and len(patches) >= 5
    for r in records:
        assert r["sheet"] and r["source"] and r["units"] and r["datum"]
        assert r["control_points"] and len(r["control_points"]) >= 5
    for p in patches:
        assert p.source.strip(), p.name
    names = {r["file"].split("/")[-1] for r in records}
    assert names == {
        "falmouth-helford.yaml",
        "plymouth-cawsand.yaml",
        "scilly.yaml",
        "brest-iroise.yaml",
        "roscoff.yaml",  # package 35b
    }


def test_the_lights_are_dated_so_that_1805_sees_st_agnes_and_not_the_bishop(chart):
    lights = [f for f in chart.features.values() if f.kind == "light"]
    assert len(lights) >= 10
    for f in lights:
        assert f.lit and f.lit.get("from"), f.id
        assert f.lit.get("range_nm"), f.id
    lit_1805 = sorted(f.id for f in lights if f.lit_in(1805))
    assert lit_1805 == [
        "eddystone",
        "lizard-lights",
        "longships-light",
        "st-agnes-light",
        "st-mathieu-light",
        "stiff-light",
    ]
    assert chart.feature("bishop-rock-light").lit_in(1860)
    assert not chart.feature("bishop-rock-light").lit_in(1805)
    assert chart.feature("st-agnes-light").lit_in(1805) and not chart.feature(
        "st-agnes-light"
    ).lit_in(1912)


def test_the_regions_tiles_are_present_committed_and_under_the_brief_size(manifest):
    region = manifest["regions"][REGION]
    total = 0
    for level, tiles in region["tiles"].items():
        for t in tiles:
            path = CHARTS / "tiles" / str(level) / f"{t['name']}.npz"
            assert path.exists(), path
            total += path.stat().st_size
    total += (CHARTS / region["coast"]).stat().st_size
    total += (CHARTS / region["features"]).stat().st_size
    assert total < REGION_BUDGET_BYTES, f"{total / 1e6:.1f} MB"
    # the Atlantic at level 1 is built by the tool and never committed (spec M5 §10), and
    # the world's level 0 was not either until package 112 (old: `committed` False for
    # both; new, by the lead's ruling: level 0 committed over the Atlantic and the
    # Mediterranean, 70 S to 75 N and 100 W to 40 E, its tiles under tiles/0/)
    tool = build_tool()
    for key, level, flag in (("world", 0, "--world"), ("atlantic", 1, "--atlantic")):
        entry = manifest[key]
        assert entry["level"] == level and entry["committed"] is (key == "world")
        assert flag in entry["built_by"]
        for t in entry.get("tiles") or []:
            # a tile the tool made here is named by its corner in whole seconds
            s, w = int(t["south_sec"]), int(t["west_sec"])
            assert t["name"] == tool.tile_name(s, w)
            assert (s + 90 * 3600) % tool.tile_span_sec(level) == 0
    tracked = subprocess.run(
        ["git", "ls-files", "data/charts/tiles/0", "data/charts/tiles/1"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    ).stdout.split()
    # package 38: the corridor's folder is the one thing under tiles/1/ the repository
    # carries (spec M6 §26); the Atlantic beyond it is still fetched and not committed;
    # package 106a: and the layer beside it, committed the same way; package 112: the
    # chart's layers as one list (old: `corridor:` and `corridors_beside:`), and the
    # world's level 0, its tiles exactly the manifest's
    names = list(manifest["charts"]["atlantic-east"]["layers"])
    folders = [manifest["corridors"][n]["folder"] for n in names] + ["tiles/0"]
    assert all(any(t.startswith(f"data/charts/{f}/") for f in folders) for t in tracked), tracked
    world = sorted(t for t in tracked if t.startswith("data/charts/tiles/0/"))
    assert world == sorted(
        f"data/charts/tiles/0/{t['name']}.npz" for t in manifest["world"]["tiles"]
    )
    assert len(world) == 63


# ---------------------------------------------------------------------------
# The tiles' arithmetic
# ---------------------------------------------------------------------------


def test_a_tile_is_found_by_integer_arithmetic_on_the_position_and_its_corner_is_whole_seconds():
    tool = build_tool()
    for level in (0, 1, 2, 3):
        s, w = tool.tile_corner_sec(level, 49.9594, -5.2067)
        span = tool.tile_span_sec(level)
        assert (s + 90 * 3600) % span == 0 and (w + 180 * 3600) % span == 0
        assert s <= 49.9594 * 3600 < s + span and w <= -5.2067 * 3600 < w + span
    chart = load_chart(REGION)
    finest = chart.levels[0]
    assert finest.level == 3
    row, col = finest.global_cell(49.9594, -5.2067)
    s, w = finest.corner_of_cell(int(row), int(col))
    assert s == tool.tile_corner_sec(3, 49.9594, -5.2067)[0]
    assert w == tool.tile_corner_sec(3, 49.9594, -5.2067)[1]


def test_the_predictors_round_trip_is_exact_and_the_tile_carries_its_metadata(chart):
    tool = build_tool()
    rng = np.random.default_rng(7)
    values = rng.integers(-32000, 32000, size=(64, 64), dtype=np.int32).astype(np.int16)
    packed = tool.differenced(values)
    back = np.cumsum(packed.view(np.uint16), axis=1, dtype=np.uint16).view(np.int16)
    assert np.array_equal(back, values)
    tile = chart.levels[1].tile_at(49.90, -5.20)  # level 2 under the Lizard's offing
    assert tile is not None and tile.level == 2 and tile.cells == 512
    assert math.isclose(tile.unit_m, 0.1, rel_tol=1e-6)
    assert tile.dist is not None and tile.dist.dtype == np.uint16
    assert tile.elevation.dtype == np.int16 and tile.nodata == -32768
    assert -200.0 < tile.min_depth_m < 200.0


def test_depth_here_is_bilinear_and_continuous_across_a_tile_edge(chart):
    level = chart.levels[1]  # level 2: the whole region
    s, w = level.corner_of_cell(*(int(x) for x in level.global_cell(49.60, -5.30)))
    edge_lat = (s + level.span_sec) / 3600.0  # the northern edge of that tile
    last = None
    for k in range(-20, 21):
        lat = edge_lat + k * 0.00002
        d = level.elevation_at(lat, -5.30)
        assert d is not None
        if last is not None:
            assert abs(d - last) < 2.0, (lat, d, last)
        last = d


# ---------------------------------------------------------------------------
# The queries against the data (C §5.5)
# ---------------------------------------------------------------------------


def test_depth_here_off_the_lizard_in_carrick_roads_and_in_mid_channel(chart):
    off = chart.depth_at(OFF_THE_LIZARD)
    roads = chart.depth_at(CARRICK_ROADS)
    mid = chart.depth_at(MID_CHANNEL)
    assert 70.0 < off < 90.0 and 8.0 < roads < 40.0 and 85.0 < mid < 100.0
    assert chart.depth_at(Position(50.153, -5.070)) < 0  # Falmouth town stands above the datum
    # beyond the region a chart of the region alone answers nothing, unless the tool's
    # world level was built here (it is never committed): then it answers coarsely. The
    # corridor is a named chart's (package 38): `atlantic-east` answers there at level 1
    atlantic = Position(45.0, -20.0)
    if chart._finest_level(atlantic) is None:
        assert chart.depth_at(atlantic) is None
    else:
        assert chart._finest_level(atlantic).level == 0 and chart.depth_at(atlantic) > 3000.0
    whole = load_chart("atlantic-east")
    assert whole.level_at(atlantic) == 1 and whole.depth_at(atlantic) > 3000.0
    # the finest level answers first: the harbour patch under Carrick Roads
    assert chart._finest_level(CARRICK_ROADS).level == 3
    assert chart._finest_level(MID_CHANNEL).level == 2


# Package 128, step 3 (line 5), measured on the trunk at 88b5477: what the two readings of
# the coast cost three and a half miles off the Lizard, where the harbour patch does not
# reach and the region's level answers alone. The field: one read. The search of the
# ground for the name: one window of the region's cells, 149 rows by 231 columns (the 69
# cells the field gives, a twentieth and two more either way; wider east and west by the
# latitude), 34,419 cells in one pass. A chart built again, or a rule of the search
# changed on purpose, measures this again; a search that grows by accident fails here.
FIELD_READS_OFF_THE_LIZARD = 1
WINDOWS_OFF_THE_LIZARD = [34419]


def _counted(monkeypatch, owner: Any, name: str) -> list[tuple]:
    """`owner.name` (a class's method, patched for the test) with every call written down:
    the list of the arguments each was given. Package 128, step 3 (line 5): what a reading
    of the chart costs is counted in the readings it makes, where it was timed in
    microseconds against the machine of the day."""
    plain = getattr(owner, name)
    calls: list[tuple] = []

    def call(*a: Any, **kw: Any) -> Any:
        calls.append(a)
        return plain(*a, **kw)

    monkeypatch.setattr(owner, name, call)
    return calls


def test_the_tiles_minimum_depth_short_circuits_the_grounding_check_at_sea(chart, monkeypatch):
    assert chart.tile_min_depth(MID_CHANNEL) > 4.6 + C.AGROUND_HIGHEST_TIDE_M + C.AGROUND_MARGIN_M
    assert chart.aground(MID_CHANNEL, 0.0, 41.8, 4.6, 0.0, 0.0, 10.0) is None
    # the short circuit, counted (it was timed: under 100 microseconds a check, the mean of
    # two thousand): at sea the tile's shoalest sounding is read once and answers alone, no
    # depth under the keel is read and no height of the land
    floors = _counted(monkeypatch, C.Chart, "tile_min_depth")
    depths = _counted(monkeypatch, C.Chart, "depth_at")
    heights = _counted(monkeypatch, C.Chart, "elevation_at")
    loads: list[tuple] = []
    plain_load = C.Tile.load
    monkeypatch.setattr(
        C.Tile, "load", staticmethod(lambda *a, **kw: (loads.append(a), plain_load(*a, **kw))[1])
    )
    for _ in range(2000):
        chart.aground(MID_CHANNEL, 0.0, 41.8, 4.6, 0.0, 0.0, 10.0)
    assert len(floors) == 2000 and not depths and not heights
    assert not loads  # and the tile is the one kept: none is read from the disk again
    # inshore the keel's cells are read: the frigate afloat in the Roads, aground on the shore
    assert chart.aground(CARRICK_ROADS, 0.0, 41.8, 4.6, 0.0, 0.0, 10.0) is None
    assert len(depths) == 3  # forward, aft and amidships: the count is of readings made
    ashore = chart.aground(Position(50.153, -5.070), 0.0, 41.8, 4.6, 0.0, 0.0, 10.0)
    assert ashore is not None and ashore.where in ("forward", "aft", "amidships")
    assert "taken the ground" in ashore.words and "feet" in ashore.words
    # the tide's height (package 34's) lifts her: the schooner over a two-fathom patch
    shoal = Position(50.1530, -5.0400)  # the Governor, a two-fathom patch (Imray)
    assert (
        chart.aground(shoal, 0.0, 25.9, 3.3, 0.0, tide_m=0.0) is not None
        or chart.depth_at(shoal) > 3.3
    )
    assert chart.aground(shoal, 0.0, 25.9, 3.3, 0.0, tide_m=5.0) is None


def test_nearest_coast_from_the_distance_field_with_a_name_from_the_index(chart, monkeypatch):
    coast = chart.coast_at(OFF_THE_LIZARD)
    assert coast is not None
    assert 5000.0 < coast.distance_m < 8000.0
    assert coast.bearing_deg < 45.0 or coast.bearing_deg > 315.0  # the Lizard lies north
    assert coast.name == "the Lizard" and coast.feature_id == "lizard-point"
    ashore = chart.coast_at(Position(50.153, -5.070))
    assert ashore is not None and ashore.distance_m == 0.0
    mid = chart.coast_at(MID_CHANNEL)
    assert mid is not None and 40000.0 < mid.distance_m < 70000.0
    # the field alone (the weather's hook every tick) is microseconds; the name is for the log
    # (package 37d: the name is chosen by the ground itself, `nearest_shore`, and the field's
    # own figure is the same distance to a cell or two with a coarser bearing)
    field_m, field_deg = chart.coast_distance(OFF_THE_LIZARD)
    assert abs(field_m - coast.distance_m) < 100.0 and field_deg == 0.0
    assert chart.nearest_shore(OFF_THE_LIZARD) == C.CoastReading(
        coast.distance_m, coast.bearing_deg
    )
    # what each costs, counted (they were timed: the field under 150 microseconds a read,
    # the mean of a thousand; the name under two milliseconds, the mean of two hundred).
    # The field alone: a read of the field in each level that holds the point, the finest
    # first, and no search of the ground, no window of cells and nothing of the index
    fields = _counted(monkeypatch, C.Level, "dist_at")
    searches = _counted(monkeypatch, C.Chart, "nearest_shore")
    windows = _counted(monkeypatch, C.Level, "land_window")
    index = _counted(monkeypatch, C.Chart, "nearby")
    loads: list[tuple] = []
    plain_load = C.Tile.load
    monkeypatch.setattr(
        C.Tile, "load", staticmethod(lambda *a, **kw: (loads.append(a), plain_load(*a, **kw))[1])
    )
    for _ in range(1000):
        chart.coast_distance(OFF_THE_LIZARD)
    assert len(fields) == 1000 * FIELD_READS_OFF_THE_LIZARD
    assert not searches and not windows and not index
    # the name: one search of the ground, by windows of cells no wider than the field says
    # the shore lies, and one look in the index; the field is not read a second time for it
    fields.clear()
    for _ in range(200):
        chart.coast_at(OFF_THE_LIZARD)
    assert len(searches) == 200 and len(index) == 200
    assert len(windows) == 200 * len(WINDOWS_OFF_THE_LIZARD)
    cells = [(r1 - r0) * (c1 - c0) for _lv, r0, r1, c0, c1 in windows]
    assert cells[: len(WINDOWS_OFF_THE_LIZARD)] == WINDOWS_OFF_THE_LIZARD
    assert cells == WINDOWS_OFF_THE_LIZARD * 200
    assert not loads  # the tiles kept from the readings above: none read from the disk again


def test_in_sight_of_what_by_the_horizon_the_daylight_and_the_features_own_rules(chart):
    eye = 36.0
    ten_miles_south = destination(LIZARD, 180.0, 10 * units.NAUTICAL_MILE)
    by_day = chart.in_sight(ten_miles_south, eye, None, "day", datetime(1805, 6, 1, 12, 0))
    ids = {s.feature.id for s in by_day}
    assert "lizard-point" in ids and "lizard-lights" in ids
    lizard = next(s for s in by_day if s.feature.id == "lizard-point")
    assert 350.0 < lizard.bearing_deg or lizard.bearing_deg < 10.0
    assert abs(lizard.distance_m - 10 * units.NAUTICAL_MILE) < 200.0
    assert lizard.seen_as == "land"
    # at night only the lights, by their range and their date
    by_night = chart.in_sight(ten_miles_south, eye, None, "night", datetime(1805, 6, 1, 23, 30))
    assert {s.seen_as for s in by_night} == {"light"}
    assert {s.feature.id for s in by_night} == {"lizard-lights"}
    # the weather's visibility caps everything
    thick = chart.in_sight(ten_miles_south, eye, 1.0, "day", datetime(1805, 6, 1, 12, 0))
    assert thick == []
    # beyond the horizon of a low rock, the rock is not seen even by day
    far = chart.in_sight(
        destination(LIZARD, 180.0, 40 * units.NAUTICAL_MILE),
        eye,
        None,
        "day",
        datetime(1805, 6, 1, 12, 0),
    )
    assert far == []
    # a danger is made out only close-to
    near_manacles = destination(Position(50.0470, -5.0440), 120.0, 2 * units.NAUTICAL_MILE)
    dangers = [
        s
        for s in chart.in_sight(near_manacles, eye, None, "day", datetime(1805, 6, 1, 12, 0))
        if s.seen_as == "danger"
    ]
    assert any(s.feature.id == "the-manacles" for s in dangers)


def test_the_period_patches_are_in_the_tiles(chart):
    # Plymouth without the breakwater: water where the modern grid has the work
    over_the_breakwater = Position(50.3345, -4.1500)
    d = chart.depth_at(over_the_breakwater)
    assert d is not None and 8.0 < d < 14.0, (
        d
    )  # about six fathoms at low water springs, plus the datum shift
    # Falmouth without the docks (Collins 1693, read for package 147's step 2b-ii): a flat that
    # dries off Pendennis' north foot (old: 1 to 5 m of water at 50.1540 N, a judgement made
    # before a sheet was read), and water along its edge
    flat = chart.depth_at(Position(50.1540, -5.0545))
    assert flat is not None and -2.0 < flat < 0.0, flat
    edge = chart.depth_at(Position(50.1553, -5.0545))
    assert edge is not None and 1.0 < edge < 5.0, edge
    # the overrides' tiles are flagged
    tile = chart.levels[0].tile_at(50.3345, -4.1500)
    assert tile is not None and tile.level == 3
    # the Iroise's bottom note is what the lead brings up off Brest
    assert "shells" in chart.bottom_near(Position(48.25, -4.90), within_m=20000.0)


def test_features_are_read_with_their_words_and_their_index(chart):
    f = chart.feature("the-manacles")
    assert isinstance(f, Feature) and f.kind == "ledge" and f.name == "the Manacles"
    assert "White 1835" in f.source and f.says.startswith("The Manacles")
    assert f.view.startswith("Serres 1801")
    near = {x.id for x in chart.nearby(Position(50.14, -5.03), 3000.0)}
    assert {"black-rock-falmouth", "pendennis-castle", "st-anthony-head"} <= near
    transit = chart.feature("manacles-clearing-mark")
    # package 33b (playtest 12): the near mark is the Helford's Nare Point, not the
    # Roseland's Nare Head, which stays on the chart east of Falmouth
    assert transit.kind == "transit" and list(transit.marks) == ["nare-point", "mawnan-church"]
    assert all(chart.feature(m) is not None for m in transit.marks)
    assert chart.feature("nare-point").name == "Nare Point"
    assert chart.feature("nare-head").modern.startswith("Nare Head (Roseland)")
    assert chart.feature("nare-head").lat_deg > chart.feature("nare-point").lat_deg + 0.1


# ---------------------------------------------------------------------------
# The World, the readings and the log
# ---------------------------------------------------------------------------


def test_the_readings_on_a_ship_with_a_chart_and_on_one_without():
    with_chart = chart_world(50.12, -5.03)
    r = with_chart.readings
    assert 15.0 < r["depth_of_water"] < 25.0
    # package 37j: the chart's figure at the account, said as the chart's and never a cast
    assert " at low water by the chart, at the position by account" in r.words("depth_of_water")
    assert r["land"]["in_sight"] is True and r["land"]["nearest"]["id"] in {
        "pendennis-castle",
        "black-rock-falmouth",
        "st-anthony-head",
        "pendennis-point",
        "st-mawes-castle",
    }
    assert r["in_sight"]["count"] >= 3 and "bearing" in r["in_sight"]["words"]
    assert [x.kind for x in R.REGISTRY.by_words("the land")] == ["sight"]
    assert [x.kind for x in R.REGISTRY.by_words("the depth of water")] == ["depth"]
    assert not R.REGISTRY.get("depth").is_absent  # the lead's cast, package 33a's
    assert with_chart.readings["depth"] is None  # no cast yet
    without = make_world(7, SCHOONER, Scenario(gustiness=0.0, variability=0.0))
    assert without.readings["depth_of_water"] is None and without.readings["land"] is None
    assert without.readings.words("land") == R.NO_CHART_WORDS
    # the snapshot carries the lookout and the reckoning, and not the truth's position
    # (spec §17; package 33a took it out): the truth is in the world and the tests only
    from freesail.api import queries

    snap = queries.snapshot(with_chart)
    assert "position" not in snap and snap["lookout"]["count"] >= 3
    # the account, and since package 37e the tide the master allows in it
    assert " by account; the tide allowed: " in snap["reckoning"]["words"]
    assert snap["ship"]["x"] is None and snap["ship"]["y"] is None
    assert queries.snapshot(without)["reckoning"] is None
    assert queries.snapshot(without)["lookout"] is None
    block = queries.chart_block(with_chart)
    # package 45: a scenario that names a region sails the whole chart that holds it, and
    # the browser's block carries every region's coast and features and the envelope
    assert (
        block["region"] == "atlantic-east"
        and with_chart.chart.region_at(with_chart.position) == REGION
    )
    assert len(block["coast"]) > 100 and len(block["features"]) >= 150
    assert block["bounds"]["south"] <= 32.0 and block["bounds"]["north"] >= 51.0
    assert queries.chart_block(without) is None
    assert any(line.startswith("In sight:") for line in with_chart.summary_lines())


def test_the_dialect_reads_the_land_and_the_depth_of_water():
    """The rows `the land` and `the depth of water` (kinds `sight` and `depth`, package 32)
    are the standing dialect's for nothing, as every reading is (spec M5 §15; the two hunks
    the package's report named, applied by the lead at the merge after 31c landed): `when
    the land is in sight`, `when the land is not in sight`, `when the depth of water is under
    10 fathoms`, evaluated against the world's own readings. Since package 37j a condition
    on the depth reads the last cast of the lead, as the officer of the watch would, and
    the chart's figure at the account only when the book says `by the chart`."""
    from freesail.standing.grammar import parse_condition

    inshore = chart_world(50.12, -5.03)  # Falmouth's mouth: land in sight, shallow water
    offing = chart_world(49.0, -6.5)  # the Channel's mouth: nothing in sight, deep water
    for text, near, far in (
        ("the land is in sight", True, False),
        ("the land is not in sight", False, True),
        ("the depth of water by the chart is under 30 fathoms", True, False),
        ("the depth of water by the chart exceeds 30 fathoms", False, True),
        ("the charted depth is under 30 fathoms", True, False),
        # no cast yet: the lead has said nothing, and the condition reads false either way
        ("the depth of water is under 30 fathoms", False, False),
        ("the depth of water exceeds 30 fathoms", False, False),
    ):
        c = parse_condition(text, inshore.ship)
        assert c.holds(inshore.readings, {}) is near, text
        assert c.holds(offing.readings, {}) is far, text
    lead = parse_condition("the depth of water is under 30 fathoms", inshore.ship)
    assert [x.reading for x in lead.clauses] == ["depth"]
    chart = parse_condition("the depth of water by the chart is under 30 fathoms", inshore.ship)
    assert [x.reading for x in chart.clauses] == ["depth_of_water"]
    inshore.submit("heave the lead")
    inshore.run(300)
    assert inshore.readings["depth"] is not None
    assert lead.holds(inshore.readings, {}) is True


def test_the_grounding_line_says_the_water_by_the_chart_and_none_on_a_rock_that_dries():
    """The grounding's words (`Grounding.words`): the water under her keel by the chart in the
    lead's words, and on a rock that dries "no water by the chart" (package 75, B2b, words only:
    old "no water of water by the chart", the *Neufchatel* on the Stags)."""
    assert C.Grounding(4.6, 3.16, "aft", "sand").words == (
        "She has taken the ground aft, on sand: two fathoms and a half of water by the chart, "
        "and she draws 10 feet."
    )
    assert C.Grounding(-1.2, 3.16, "forward", "rock").words == (
        "She has taken the ground forward, on rock: no water by the chart, and she draws 10 feet."
    )
    assert C.Grounding(0.6, 3.16, "amidships").words == (
        "She has taken the ground amidships: half a fathom of water by the chart, and she draws "
        "10 feet."
    )


def test_she_takes_the_ground_and_the_log_says_so_once_and_comes_off_again():
    w = chart_world(50.12, -5.03, heading=0.0)
    w.submit("set plain sail")
    for _ in range(4 * 3600):
        w.tick()
        if w._aground:
            break
    strikes = [e for e in w.log if e.kind == "ship.aground"]
    assert len(strikes) == 1 and strikes[0].severity.value == "urgent"
    assert (
        strikes[0].text.startswith("She has taken the ground") and "by the chart" in strikes[0].text
    )
    assert (
        strikes[0].data["depth_m"] <= strikes[0].data["draught_m"]
        and strikes[0].data["speed_kn"] > 0
    )
    # nothing stops her yet (package 34's consequences): she sails on and comes off
    w.run(600)
    assert len([e for e in w.log if e.kind == "ship.aground"]) == 1
    # the plane knows nothing of the ground
    plain = make_world(7, FRIGATE, Scenario(gustiness=0.0, variability=0.0, ship_heading_deg=0.0))
    plain.submit("set plain sail")
    plain.run(1800)
    assert not any(e.kind == "ship.aground" for e in plain.log)


def test_a_save_on_the_chart_replays_to_the_same_digest():
    from freesail.api.session import ship_factory
    from freesail.core import replay as replay_mod

    w = chart_world(49.90, -5.20, heading=45.0)
    w.submit("set plain sail")
    w.run(1500)
    data = w.save()
    assert data["scenario"]["region"] == REGION
    copy = replay_mod.replay(data, ship_factory)
    assert copy.position == w.position and copy.log.digest() == w.log.digest()
    assert [e.text for e in copy.log if e.kind == "lookout.sighting"] == [
        e.text for e in w.log if e.kind == "lookout.sighting"
    ]


# ---------------------------------------------------------------------------
# The coast-distance hook: the sea breeze and the coastal fog (W §1.4)
# ---------------------------------------------------------------------------


def high_over_the_channel(start: datetime) -> list[dict]:
    return [
        {
            "name": "the high",
            "kind": "high",
            "radius_km": 1200,
            "track": [{"at": start.isoformat(), "x_km": 0, "y_km": 0, "hpa": 1028}],
        }
    ]


def test_the_sea_breeze_blows_onshore_on_a_summer_afternoon_off_falmouth_and_not_at_night():
    """W §1.4: a summer, daylight, fine-weather wind of some ten knots at most, onshore,
    strongest in mid-afternoon, felt a few miles to sea and dying at dusk. Under a high
    with a slack gradient three kilometres off Falmouth at three in the afternoon the
    breeze blows toward the shore; at three in the morning, thirty kilometres out, and
    in January, there is none."""
    noon = datetime(1805, 6, 15, 12, 0)
    off_falmouth = (50.12, -5.03)  # three kilometres south of the harbour's mouth
    w = chart_world(*off_falmouth, ship=SCHOONER, start=noon, systems=high_over_the_channel(noon))
    assert w.systems is not None and w.systems.coast is not None
    coast = w.systems.coast_distance_km(0.0, 0.0)
    assert coast is not None and coast < SEA_BREEZE_REACH_KM
    at = datetime(1805, 6, 15, 15, 0)
    bx, by = w.systems.sea_breeze(0.0, 0.0, at)
    speed_kn = units.ms_to_knots(math.hypot(bx, by))
    assert 4.0 < speed_kn <= SEA_BREEZE_MAX_KN
    # onshore: toward the land as a whole, the coast's trend (package 37d; the bearing of
    # the nearest cell of shore before), which off the harbour's mouth is northward
    bearing, steep = w.systems.coast_trend(0.0, 0.0)
    breeze_toward = math.degrees(math.atan2(bx, by)) % 360.0
    assert abs(units.wrap_pi(math.radians(breeze_toward - bearing))) < math.radians(1.0)
    assert steep > 0.5 and (bearing < 45.0 or bearing > 315.0)
    assert w.systems.sea_breeze(0.0, 0.0, datetime(1805, 6, 15, 3, 0)) == (0.0, 0.0)
    assert w.systems.sea_breeze(0.0, 0.0, datetime(1805, 1, 15, 15, 0)) == (0.0, 0.0)
    far_x = 0.0
    far_y = -40.0  # forty kilometres to seaward
    assert w.systems.sea_breeze(far_x, far_y, at) == (0.0, 0.0)
    # the surface wind at the ship carries it: the wind at three has an onshore part the
    # wind at three in the morning has not
    d_pm, s_pm = w.systems.surface_wind_at(0.0, 0.0, at)
    d_am, s_am = w.systems.surface_wind_at(0.0, 0.0, datetime(1805, 6, 15, 3, 0))
    assert (d_pm, s_pm) != (d_am, s_am)
    # without a chart the same systems give no breeze at all (the plane is what it was)
    plain = World(
        seed=7,
        scenario=Scenario(
            start_time=noon, gustiness=0.0, variability=0.0, systems=high_over_the_channel(noon)
        ),
    )
    assert plain.systems.coast is None and plain.systems.sea_breeze(0.0, 0.0, at) == (0.0, 0.0)


def test_coastal_fog_comes_near_the_coast_in_slack_stable_air_and_never_on_the_plane():
    """W §1.4: advection fog near the coasts in a stable warm sector or under a high with a
    slack gradient, most often in late spring and early summer; a fresh wind lifts it.
    Under a high off Falmouth in June some sky block of a fortnight brings fog; forty
    kilometres out, or in a fresh gradient, none; on the plane never."""
    start = datetime(1805, 6, 1, 0, 0)
    w = chart_world(50.12, -5.03, ship=SCHOONER, start=start, systems=high_over_the_channel(start))
    assert w.systems.coast_distance_km(0.0, 0.0) < FOG_COAST_KM
    hours = [start.replace(day=1 + h // 24, hour=h % 24) for h in range(14 * 24)]
    foggy = [t for t in hours if w.systems.coastal_fog(0.0, 0.0, t)]
    assert foggy, "no fog in a fortnight of June under a high off Falmouth"
    assert len(foggy) < len(hours) // 2
    assert not any(w.systems.coastal_fog(0.0, -70.0, t) for t in hours)  # seventy km out
    plain = Weather(start, None, seed=7, systems=high_over_the_channel(start))
    assert not any(plain.coastal_fog(0.0, 0.0, t) for t in hours)
    # the conditions carry it into the sky and the visibility, and the log
    w.run(1)
    seen = False
    for t in foggy[:1]:
        c = w.systems.conditions_at(0.0, 0.0, t)
        seen = c.weather == "fog" and c.visibility == "a cable" and c.sky == "thick"
    assert seen


def test_the_manifest_lists_the_c7_checks_and_the_chart_document_names_every_source(manifest):
    notes = manifest.get("notes") or {}
    assert notes and "unverified" in yaml.safe_dump(notes).lower()
    doc = (ROOT / "docs" / "references" / "Charts.md").read_text(encoding="utf-8")
    for sid, s in manifest["sources"].items():
        assert s["name"].split(",")[0].split(" (")[0] in doc, sid
    for name in ("Faden", "White", "Imray", "Mackenzie", "Spence", "Bellin"):
        assert name in doc


def test_the_manifest_tool_prints_every_source_and_the_attribution(capsys):
    """Spec M5 §20: a tool that prints the chart data's manifest and attribution
    (`tools/chart_manifest.py`): every source by name with its licence and its status, the
    region, the world and the Atlantic as not committed, and the attribution the game shows."""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "chart_manifest", ROOT / "tools" / "chart_manifest.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.main([]) == 0
    out = capsys.readouterr().out
    for words in (
        "GEBCO_2025 Grid",
        "EMODnet",
        "public domain",
        "channel-west",
        "not committed",
        "Attribution, as the game shows it",
    ):
        assert words in out, words


# ---------------------------------------------------------------------------
# Package 37d: the nearest shore by the ground itself, the coast's trend for the sea
# breeze, and one frame for the plane's points (the review of gate 5c's playtests, 5.1,
# 5.6 and 5.8 under "Anchoring")
# ---------------------------------------------------------------------------

PENLEE_POINT = Position(50.319, -4.1909)
# Where the nearest shore is asked for, beside a plain search of the elevation: off
# Penlee Point, in the mouth of St Mary's Sound, in the road of the Isle of Bas where the
# land lies on both hands, off an open coast, and the rest of a dozen.
SHORE_PLACES = {
    "off Penlee Point, three cables": Position(50.31137, -4.19490),
    "off Penlee Point, a mile": Position(50.29983, -4.1909),
    "Cawsand Bay": Position(50.335, -4.19),
    "the mouth of St Mary's Sound": Position(49.895, -6.325),
    "St Mary's Sound": Position(49.90, -6.33),
    "St Mary's road": Position(49.92, -6.325),
    "the road of the Isle of Bas": Position(48.737, -4.01),
    "the road of the Isle of Bas, westward": Position(48.737, -4.03),
    "an open coast: two miles off the Lizard": Position(49.925, -5.20),
    "an open coast: Whitsand Bay": Position(50.32, -4.28),
    "an open coast: off the Deadman": Position(50.185, -4.80),
    "Carrick Road": Position(50.165, -5.035),
}


def plain_nearest_land(chart, pos: Position, radius_m: float) -> tuple[float, float, float]:
    """The nearest cell above the datum by a plain search of the finest level's cells
    about a point: (metres to its centre, the bearing to it, the level's cell in metres)."""
    lv = chart._finest_level(pos)
    fr, fc = lv.global_cell(pos.lat_deg, pos.lon_deg)
    row, col = int(math.floor(fr)), int(math.floor(fc))
    cell_ns = lv.cell_m
    cell_ew = cell_ns * math.cos(math.radians(pos.lat_deg))
    nr, nc = int(radius_m / cell_ns) + 1, int(radius_m / cell_ew) + 1
    best = (math.inf, 0.0)
    for r in range(row - nr, row + nr + 1):
        for c in range(col - nc, col + nc + 1):
            v = lv.value(r, c)
            if v is not None and v > 0.0:
                dy, dx = (r + 0.5 - fr) * cell_ns, (c + 0.5 - fc) * cell_ew
                d = math.hypot(dx, dy)
                if d < best[0]:
                    best = (d, math.degrees(math.atan2(dx, dy)) % 360.0)
    return best[0], best[1], cell_ns


@pytest.mark.parametrize("place", sorted(SHORE_PLACES))
def test_the_nearest_shore_is_the_ground_itself_beside_a_plain_search(chart, place):
    """Item 9's query: the bearing and distance of the nearest dry ground, true to half a
    point and a cell's width, against a plain search of the elevation. `coast_distance`
    gives the shore's distance in whole cells and a bearing from the difference of
    neighbouring cells, one of a handful of directions and due north where the
    differences are nought."""
    pos = SHORE_PLACES[place]
    shore = chart.nearest_shore(pos)
    assert shore is not None and shore.name is None
    field_m = chart.coast_distance(pos)[0]
    distance, bearing, cell = plain_nearest_land(chart, pos, 1.1 * field_m + 4 * 93.0)
    assert abs(shore.distance_m - distance) <= cell
    off = abs(units.wrap_pi(math.radians(shore.bearing_deg - bearing)))
    assert off <= 0.5 * units.POINT or distance < 2 * cell
    # the field's own figure is the same distance to a cell or two, by another road
    assert abs(field_m - shore.distance_m) <= 0.03 * shore.distance_m + 2 * cell
    # with a reach, nothing beyond it; and the name is chosen by the ground
    assert chart.nearest_shore(pos, within_m=0.5 * shore.distance_m - cell) is None
    assert chart.nearest_shore(pos, within_m=shore.distance_m + cell) == shore
    named = chart.coast_at(pos)
    assert named.distance_m == shore.distance_m and named.bearing_deg == shore.bearing_deg
    assert named.name and chart.coast_at(pos, shore) == named


def test_the_field_alone_gave_due_north_where_the_ground_lies_elsewhere(chart):
    """The review's 5.6: across the road of the Isle of Bas the field's bearing was due
    north by default at every sample with land on both hands, and off Carrick Road due
    east where the ground lies ESE."""
    road = SHORE_PLACES["Carrick Road"]
    assert chart.coast_distance(road)[1] == 90.0
    assert 105.0 < chart.nearest_shore(road).bearing_deg < 125.0
    bas = SHORE_PLACES["the road of the Isle of Bas, westward"]
    assert abs(chart.coast_distance(bas)[1] - chart.nearest_shore(bas).bearing_deg) > 20.0
    # no land known: no shore; on the ground itself: no distance
    assert chart.nearest_shore(Position(49.5, -5.0), within_m=5000.0) is None
    assert chart.nearest_shore(Position(49.5, -5.0)).distance_m > 25 * units.NAUTICAL_MILE
    assert chart.nearest_shore(Position(50.153, -5.070)).distance_m == 0.0


# The three tracks of the review's 5.6, a mile and a half each, sampled every ten metres.
BREEZE_TRACKS = {
    "north-east from the Harpy's anchorage off Rame Head": (Position(50.3247, -4.1965), 45.0),
    "through the mouth of St Mary's Sound": (Position(49.885, -6.335), 20.0),
    "across the road of the Isle of Bas": (Position(48.725, -4.01), 0.0),
}


@pytest.mark.parametrize("track", sorted(BREEZE_TRACKS))
def test_the_coasts_trend_never_turns_two_points_between_samples(chart, track):
    """Item 12: the sea breeze blew toward the bearing of the nearest cell of shore, which
    turned every few yards as the ship moved (the three tracks: 125 changes in 2.5 km, the
    largest 57 degrees; 201, the largest 180; due north at every sample). Its direction is
    now the coast's trend, the shore's distance differenced over a baseline of kilometres,
    and along each track it never turns two points between samples ten metres apart,
    wherever there is a breeze to have a direction."""
    from freesail.world.weather import SEA_BREEZE_SLOPE_NONE, SEA_BREEZE_TREND_KM

    start, bearing = BREEZE_TRACKS[track]
    base = SEA_BREEZE_TREND_KM * 1000.0
    last = None
    worst = 0.0
    old_last, old_changes, old_worst = None, 0, 0.0
    for i in range(int(1.5 * units.NAUTICAL_MILE / 10.0) + 1):
        p = destination(start, bearing, 10.0 * i)
        toward, steep = chart.coast_trend(p, base)
        assert 0.0 <= steep <= 1.0 and 0.0 <= toward < 360.0
        if last is not None and min(steep, last[1]) > SEA_BREEZE_SLOPE_NONE:
            worst = max(worst, abs(units.wrap_pi(math.radians(toward - last[0]))))
        last = (toward, steep)
        old = chart.coast_distance(p)[1]
        if old_last is not None and old != old_last:
            old_changes += 1
            old_worst = max(old_worst, abs(units.wrap_pi(math.radians(old - old_last))))
        old_last = old
    assert worst < 0.5 * units.POINT  # measured: two degrees at the most
    # what it replaced, on the same track: the bearing of the nearest cell of shore, which
    # turned at 20 samples or more (across the road of Bas 9 since package 147's step 4:
    # with GEBCO's fill raised to the datum, 212 of its 279 samples lie on Roscoff's and
    # the island's drying ground, where it was 181, and the field turns where they end;
    # measured 32 before, 9 after; its worst still a half-turn)
    least = 9 if track == "across the road of the Isle of Bas" else 20
    assert old_changes >= least and old_worst >= 2.0 * units.POINT


def test_off_an_open_coast_the_trend_is_square_on_to_the_land_and_flat_in_a_road(chart):
    """Item 12: off an open coast the breeze blows within a point of square on to the
    land, at its full strength; in a channel, a sound among islands or a road ringed by
    land the field is flat and there is little or none."""
    from freesail.world.weather import (
        SEA_BREEZE_SLOPE_FULL,
        SEA_BREEZE_SLOPE_NONE,
        SEA_BREEZE_TREND_KM,
    )

    base = SEA_BREEZE_TREND_KM * 1000.0
    for place in ("an open coast: two miles off the Lizard", "an open coast: off the Deadman"):
        pos = SHORE_PLACES[place]
        toward, steep = chart.coast_trend(pos, base)
        shore = chart.nearest_shore(pos)
        assert abs(units.wrap_pi(math.radians(toward - shore.bearing_deg))) <= units.POINT
        assert steep >= SEA_BREEZE_SLOPE_FULL
    for i in range(0, 60):
        p = destination(Position(48.7335, -4.01), 0.0, 10.0 * i)  # the road, bank to bank
        assert chart.coast_trend(p, base)[1] < SEA_BREEZE_SLOPE_NONE + 0.05
    assert chart.coast_trend(Position(49.0, -4.5), base)[1] >= 0.0  # far at sea: no error


def test_the_coasts_distance_at_the_ship_is_the_charts_at_her_position_after_a_long_run():
    """Item 13: the ship's place on the sphere is carried forward tick by tick, and a
    point of the plane was elsewhere turned into a place by one jump from the scenario's
    origin; the two drift apart with the miles run. The World places every point of the
    plane from the ship's own position: after a run of sixty miles the weather's coast at
    the ship is the chart's at her position, and a point a mile off her lies a mile off."""
    start = Position(49.2, -6.2)
    sc = Scenario(
        start_time=datetime(1805, 6, 12, 4, 0),
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=50.0,
        ship_speed_kn=10.0,
        position=start.to_dict(),
        region=REGION,
    )
    w = World(seed=7, scenario=sc)
    w.run(6 * 3600)
    run_m = math.hypot(w.ship_x, w.ship_y)
    assert run_m > 59 * units.NAUTICAL_MILE
    by_one_jump = start.advanced(w.ship_x, w.ship_y)
    drift = bearing_and_distance(by_one_jump, w.position)[1]
    assert drift > 300.0  # the fault's size here: hundreds of metres (the tide's set is in it)
    assert w.place_of_plane(w.ship_x, w.ship_y) == w.position
    x, y = w.plane_of(w.position)
    assert abs(x - w.ship_x) < 1e-6 and abs(y - w.ship_y) < 1e-6
    off = w.place_of_plane(w.ship_x + 1852.0, w.ship_y)
    bearing, distance = bearing_and_distance(w.position, off)
    assert abs(distance - 1852.0) < 1.0 and abs(bearing - 90.0) < 0.1
    x, y = w.plane_of(off)
    assert abs(x - w.ship_x - 1852.0) < 0.5 and abs(y - w.ship_y) < 0.5
    at_ship = w._coast_of_plane(w.ship_x_km, w.ship_y_km)
    assert at_ship == pytest.approx(
        (w.chart.coast_distance(w.position)[0] / 1000.0, w.chart.coast_distance(w.position)[1])
    )
    assert w._coast_trend_of_plane(w.ship_x_km, w.ship_y_km) == w.chart.coast_trend(
        w.position, 3000.0
    )


# ---------------------------------------------------------------------------
# Package 38: the chart stitched (spec M6 §26): the chart as the whole manifest, the
# corridor committed, the queries across a region's edge and over the corridor, the
# lookout's honesty at the corridor's scale, the blocks' recipe form and checks
# ---------------------------------------------------------------------------

WHOLE = "atlantic-east"
# package 39e: Madeira and the Western Islands, after the coast's blocks
ISLANDS = ["madeira", "azores"]
CORRIDOR = "atlantic-corridor"
MID = "channel-mid"  # package 39a
EAST = "channel-east"  # package 79b
GULF = "gulf-of-lion"  # package 79d
LIGURIAN = "ligurian-sea"  # package 79d
TYRRHENIAN = "tyrrhenian"  # package 79d
# The corridor's budget (spec M6 §26: "some 11 MB raw, half that compressed"; with the
# distance field the tiles compress to under 6 MB, measured in package 38).
CORRIDOR_BUDGET_BYTES = 8 * 1024 * 1024
# package 39e: the corridor widened to 32 W for the Western Islands, 48 tiles of 9.7 MB
# (held for the owner's word: the test reads whichever corridor the manifest has)
CORRIDOR_WIDENED_BUDGET_BYTES = 12 * 1024 * 1024
# Where the Channel region's level-2 tiles end on the south: the tile row's southern edge
# (47.81 N), off Penmarch, the water deepening gently southward over the corridor.
EDGE_TRACK_START = Position(48.0, -4.55)
OFF_LISBON = Position(38.6, -9.4)
# package 39d: off Lisbon is the Portugal block's now; the corridor's own coast is Morocco's
# (no block reaches south of 35.5 N on the Atlantic side)
OFF_MOROCCO = Position(34.0, -7.0)
# package 106b: off Morocco is a region's water now (morocco-sallee); the corridor's own
# water is west of the coast's strip, 34 N 11 W
WEST_OF_MOROCCO = Position(34.0, -11.0)
OFF_FINISTERRE = Position(42.9, -9.4)
FUNCHAL_TOWN = Position(32.65, -16.91)
# package 106a: 31 N 10 W is the ocean carried south's now (the layer beside the corridor);
# 25 W is still in the corridor's south row of tiles, NODATA there, and no layer beside it
BEYOND_THE_CORRIDOR = Position(31.0, -25.0)


@pytest.fixture(scope="module")
def whole() -> Chart:
    return load_chart(WHOLE)


def test_the_chart_is_the_whole_manifest_and_a_regions_name_is_a_chart_of_that_region(
    whole, chart, manifest
):
    """A chart of the manifest's `charts:` holds the regions it names and the corridor
    under them, its bounds and words the whole's; a region's name still loads a chart of
    that region alone (every scenario of the Channel reads what it read); a name the
    manifest has not is refused in words that list both."""
    # package 39a: the Channel east beside the Channel west, in the order the voyage
    # sails them; package 39b: Biscay north after them
    regions = ["channel-west", MID]
    regions += [EAST]  # package 79b: the Channel's east block after channel-mid
    regions += ["biscay-north"]
    regions += ["biscay-south"]  # package 39c
    regions += ["portugal"]  # package 39d
    regions += ISLANDS  # package 39e: the islands after the coast's blocks
    regions += ["strait"]  # package 39f
    # package 79c: the Mediterranean west in two regions (the lead's ruling)
    regions += ["mediterranean-west", "balearics"]
    regions += [GULF, LIGURIAN, TYRRHENIAN]  # package 79d: the Mediterranean after the Strait
    regions += ["catalan-coast"]  # package 101: the hole between the Balearics and the Gulf
    # package 104: the L-shaped hole, the Sardinian sea and the coast of Tunis
    regions += ["sardinian-sea", "tunis-coast"]
    regions += ["sicily"]  # package 105: Sicily and Malta, south of 38.5 N and east of Cape Bon

    regions += ["canaries", "salvages"]  # package 106a, over the ocean carried south
    # package 106b: Morocco's Atlantic coast, four regions north to south
    regions += ["morocco-larache", "morocco-sallee", "morocco-mogador", "morocco-noun"]
    assert manifest["charts"][WHOLE]["regions"] == regions
    # package 112: the layers as one ordered list (old: `corridor:` the corridor and
    # `corridors_beside:` the south's), the corridor first; and level 0 under the chart
    # (old: levels [3, 2, 1])
    layers = [CORRIDOR, "atlantic-south", "atlantic-verde"]
    assert manifest["charts"][WHOLE]["layers"] == layers
    assert whole.region == whole.name == WHOLE and whole.regions == regions
    assert [lv.level for lv in whole.levels] == [3, 2, 1, 0]
    # the envelope of the regions and the corridor: Biscay north reaches 0.9 W for
    # Rochefort on the Charente (package 39b), the Western Islands 31.5 W (package 39e;
    # 32 W with the corridor widened to them); the Channel's east block 51.5 N and 2.5 E
    # (package 79b), across the meridian; the Balearics 4.5 E (package 79c) and the
    # Tyrrhenian's block 15.5 E (package 79d), Sicily and Malta's 16.69332 E (package 105:
    # Calabria's toe to Cape Spartivento; old: 15.5 E, the Tyrrhenian's)
    west = min(-31.5, float(manifest["corridors"][CORRIDOR]["bounds"]["west"]))
    # package 111's step 2a: Madeira's south bound to its tiles' edge, 31.60001 N (was 32.0);
    # package 105: the east to 16.69332 E (was 15.5); package 106a: the south limit the ocean
    # carried south's, the Canaries' row of the level-1 grid a hair inside its edge (25.2 N)
    # package 112: the south limit the ocean to the Cape Verde Islands' (old 25.2001 N, the
    # Canaries' row); the east still Sicily's (the Mediterranean's layers come with the seas)
    assert whole.bounds == (12.4001, 51.5, west, 16.69332)
    assert whole.bounds_words() == f"12.4001 to 51.5 N, {abs(west):g} W to 16.6933 E"
    assert whole.contains(OFF_LISBON) and whole.contains(LIZARD)
    assert not whole.contains(Position(52.0, -5.0))
    # package 106b: off Morocco (34 N 7 W, off Sallee) is now a region's water; old: None
    assert whole.region_at(LIZARD) == "channel-west"
    assert whole.region_at(OFF_MOROCCO) == "morocco-sallee"
    assert whole.region_at(OFF_LISBON) == "portugal"  # package 39d
    # the features of every region, indexed together, and every region's coast
    mid = load_chart(MID)
    biscay = load_chart("biscay-north")
    south = load_chart("biscay-south")  # package 39c
    portugal = load_chart("portugal")  # package 39d
    islands = [load_chart(r) for r in ISLANDS]
    strait = load_chart("strait")  # package 39f
    east = load_chart(EAST)  # package 79b
    medw = load_chart("mediterranean-west")  # package 79c
    balearics = load_chart("balearics")  # package 79c
    gulf = load_chart(GULF)  # package 79d
    ligurian = load_chart(LIGURIAN)
    tyrrhenian = load_chart(TYRRHENIAN)
    catalan = load_chart("catalan-coast")  # package 101
    sardinian = load_chart("sardinian-sea")  # package 104
    tunis = load_chart("tunis-coast")  # package 104
    sicily = load_chart("sicily")  # package 105

    canaries = load_chart("canaries")  # package 106a
    salvages = load_chart("salvages")  # package 106a
    morocco = [
        load_chart(r)
        for r in ["morocco-larache", "morocco-sallee", "morocco-mogador", "morocco-noun"]
    ]  # package 106b
    assert whole.features.keys() == (
        chart.features.keys()
        | mid.features.keys()
        | biscay.features.keys()
        | south.features.keys()
        | portugal.features.keys()
        | set().union(*(i.features.keys() for i in islands))
        | strait.features.keys()
        | east.features.keys()
        | medw.features.keys()
        | balearics.features.keys()
        | gulf.features.keys()
        | ligurian.features.keys()
        | tyrrhenian.features.keys()
        | catalan.features.keys()
        | sardinian.features.keys()
        | tunis.features.keys()
        | sicily.features.keys()
        | canaries.features.keys()
        | salvages.features.keys()
        | set().union(*(m.features.keys() for m in morocco))
    )
    assert all(whole.region_of[fid] == "channel-west" for fid in chart.features)
    assert all(whole.region_of[fid] == MID for fid in mid.features)
    assert all(whole.region_of[fid] == "biscay-north" for fid in biscay.features)
    assert all(whole.region_of[fid] == "biscay-south" for fid in south.features)
    assert all(whole.region_of[fid] == "portugal" for fid in portugal.features)
    assert all(whole.region_of[fid] == "strait" for fid in strait.features)  # package 39f
    assert all(whole.region_of[fid] == EAST for fid in east.features)  # package 79b
    # package 79c: the Mediterranean west's two regions
    assert all(whole.region_of[fid] == "mediterranean-west" for fid in medw.features)
    assert all(whole.region_of[fid] == "balearics" for fid in balearics.features)
    assert all(whole.region_of[fid] == GULF for fid in gulf.features)  # package 79d
    assert all(whole.region_of[fid] == LIGURIAN for fid in ligurian.features)
    assert all(whole.region_of[fid] == TYRRHENIAN for fid in tyrrhenian.features)
    assert all(whole.region_of[fid] == "catalan-coast" for fid in catalan.features)
    assert all(whole.region_of[fid] == "sardinian-sea" for fid in sardinian.features)  # 104
    assert all(whole.region_of[fid] == "tunis-coast" for fid in tunis.features)  # 104
    assert all(whole.region_of[fid] == "sicily" for fid in sicily.features)  # 105

    assert all(whole.region_of[fid] == "canaries" for fid in canaries.features)  # 106a
    assert all(whole.region_of[fid] == "salvages" for fid in salvages.features)  # 106a
    for m in morocco:  # package 106b
        assert all(whole.region_of[fid] == m.region for fid in m.features)
    assert whole.find_feature("the Lizard") is chart.find_feature("the Lizard") or (
        whole.find_feature("the Lizard").id == chart.find_feature("the Lizard").id
    )
    assert len(whole.coast_lines()) == (
        len(chart.coast_lines())
        + len(mid.coast_lines())
        + len(biscay.coast_lines())
        + len(south.coast_lines())
        + len(portugal.coast_lines())
        + sum(len(i.coast_lines()) for i in islands)
        + len(strait.coast_lines())
        + len(east.coast_lines())
        + len(medw.coast_lines())
        + len(balearics.coast_lines())
        + len(gulf.coast_lines())
        + len(ligurian.coast_lines())
        + len(tyrrhenian.coast_lines())
        + len(catalan.coast_lines())
        + len(sardinian.coast_lines())
        + len(tunis.coast_lines())
        + len(sicily.coast_lines())
        + len(canaries.coast_lines())
        + len(salvages.coast_lines())
        + sum(len(m.coast_lines()) for m in morocco)
    )
    assert len(chart.coast_lines()) > 0 and len(biscay.coast_lines()) > 0
    # the one-region chart as before: its own levels and bounds, no corridor
    assert [lv.level for lv in chart.levels] == [3, 2] and chart.corridor is None
    assert chart.bounds == (48.0, 51.0, -7.0, -3.0)
    with pytest.raises(C.ChartError, match="atlantic-east, channel-west"):
        Chart("the-moon", manifest)


def test_the_corridor_is_committed_from_gebco_with_its_source_licence_and_checksums(
    manifest,
):
    """Spec M6 §26, the owner's ruling 5: level 1 from GEBCO over 32 N to 51 N and 20 W
    to 1 W, built by the tool and committed under its own folder, the manifest recording
    the source, the licence and the checksum of the extract as for every tile, and each
    tile's own; under the brief's size; the fingerprint of the rules takes the manifest
    and so the corridor's checksums."""
    tool = build_tool()
    entry = manifest["corridors"][CORRIDOR]
    assert entry["level"] == 1 and entry["committed"] is True
    # package 39e: the tool's recipe reaches 32 W; the widened tiles are the owner's to
    # commit, so the entry is the corridor as package 38 built it or as 39e widened it
    widened = entry["bounds"]["west"] == tool.CORRIDORS[CORRIDOR]["bounds"]["west"] == -32.0
    west = -32.0 if widened else -20.0
    assert entry["bounds"] == {"south": 32.0, "north": 51.0, "west": west, "east": -1.0}
    assert entry["datum"] == "mean sea level" == manifest["levels"]["1"]["datum"]
    assert entry["source"] == "gebco_2025" and entry["licence"] in tool.ALLOWED_LICENCES
    fetched = manifest["sources"]["gebco_2025"]["fetched"]
    assert any(f["sha256"] == entry["fetched_sha256"] for f in fetched)
    assert entry["folder"] == tool.CORRIDORS[CORRIDOR]["folder"]
    assert "--corridor" in entry["built_by"]
    folder = CHARTS / entry["folder"]
    total = 0
    for t in entry["tiles"]:
        path = folder / f"{t['name']}.npz"
        assert path.exists(), path
        assert tool.sha256_of(path) == t["sha256"], t["name"]
        s, w = int(t["south_sec"]), int(t["west_sec"])
        assert t["name"] == tool.tile_name(s, w)
        assert (s + 90 * 3600) % tool.tile_span_sec(1) == 0
        total += path.stat().st_size
    budget = CORRIDOR_WIDENED_BUDGET_BYTES if widened else CORRIDOR_BUDGET_BYTES
    assert len(entry["tiles"]) == (48 if widened else 30) and total == entry["bytes"] < budget
    if (ROOT / ".git").exists():  # a gate's zip has no history to ask (the owner, m6c)
        tracked = subprocess.run(
            ["git", "ls-files", f"data/charts/{entry['folder']}"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        ).stdout.split()
        assert len(tracked) == len(entry["tiles"]), "the corridor's tiles are committed"
    # the tile carries the distance field, so a landfall over the corridor is a landfall:
    # the coarsest level that has a field is the corridor's (old: `levels[-1]`, the
    # coarsest level, which since package 112 is the world's level 0, which has none)
    levels = load_chart(WHOLE).levels
    assert levels[-1].level == 0
    lv = next(lv for lv in levels if lv.level == 1)
    tile = lv.tile_at(OFF_LISBON.lat_deg, OFF_LISBON.lon_deg)
    assert tile is not None and tile.level == 1 and tile.dist is not None
    world = levels[-1].tile_at(OFF_LISBON.lat_deg, OFF_LISBON.lon_deg)
    assert world is not None and world.dist is None


def test_a_query_asks_the_finest_level_and_falls_back_to_the_corridor_and_to_none(whole):
    """Across the chart: a region's level where the region is, the corridor at level 1
    beyond it, None beyond the corridor's fetch box; the level's `use` says which."""
    assert whole.level_at(CARRICK_ROADS) == 3 and whole.level_at(MID_CHANNEL) == 2
    # package 106b: off Morocco (34 N 7 W) is morocco-sallee's level 2 now; old: level 1,
    # the corridor's. The corridor's queries are asked west of the coast's strip instead
    assert whole.level_at(OFF_MOROCCO) == 2
    assert whole.level_at(WEST_OF_MOROCCO) == 1 and whole.level_at(Position(45.0, -20.0)) == 1
    assert whole.use_at(MID_CHANNEL) == "a region: coast and approaches"
    assert whole.use_at(WEST_OF_MOROCCO) == "the Atlantic: passages and landfalls"
    assert 30.0 < whole.depth_at(OFF_MOROCCO) < 200.0
    assert 100.0 < whole.depth_at(OFF_FINISTERRE) < 200.0
    assert whole.depth_at(FUNCHAL_TOWN) < 0.0  # the town stands above the sea
    # a corridor tile with nothing in it there; since package 112 the world's level 0
    # answers its depth (old: None), and no shore distance (it has no field)
    assert 5000.0 < whole.depth_at(BEYOND_THE_CORRIDOR) < 6000.0
    assert whole.level_at(BEYOND_THE_CORRIDOR) == 1  # the corridor's tile is listed there
    assert whole.coast_distance(BEYOND_THE_CORRIDOR) is None
    assert whole.tile_min_depth(WEST_OF_MOROCCO) is not None  # package 106b; old: OFF_MOROCCO
    # the corridor's cell is a kilometre; a region's a hundred metres (package 106b: asked west
    # of Morocco's strip; old: OFF_MOROCCO)
    assert 900.0 < whole.cell_m_at(WEST_OF_MOROCCO) < 1000.0
    assert whole.cell_m_at(MID_CHANNEL) < 100.0
    # the nearest shore and its name over the corridor: the ground itself, no name
    shore = whole.nearest_shore(OFF_FINISTERRE)
    assert (
        shore is not None
        and 5000.0 < shore.distance_m < 15000.0
        and 30.0 < shore.bearing_deg < 120.0
    )
    # package 39c: west of Biscay south's tiles, still over the corridor, the shore's name
    # is the block's nearest mark (the town under the cape); the corridor itself has none
    assert whole.coast_at(OFF_FINISTERRE).name == "Finisterre"
    # the grounding check works over the corridor: afloat off Morocco, aground on the town
    assert whole.aground(OFF_MOROCCO, 0.0, 41.8, 4.6, 0.0, 0.0, 10.0) is None
    assert whole.aground(FUNCHAL_TOWN, 0.0, 41.8, 4.6, 0.0, 0.0, 10.0) is not None


def test_no_seam_at_a_regions_edge_over_the_corridor(whole, chart):
    """Item 2 of package 38's brief, with Biscay north beside the Channel (package 39b):
    south from off the Penmarks the track crosses the Channel's bound (48 N) and its last
    row of tiles (to 47.81 N, the seam's tiles the Channel's) into Biscay north's, all
    EMODnet's at level 2: no step beyond the floor's own; west from the open bay it
    crosses Biscay north's western tiles onto the corridor, where the depth has no step
    beyond the two sources' own difference (EMODnet at its datum against GEBCO at mean
    sea level) and the shore's distance none beyond a corridor cell (its grain); no
    danger is lost, and each region's chart alone reads the same within its own tiles."""
    biscay = load_chart("biscay-north")
    last: tuple[int, float] | None = None
    for k in range(0, 120):
        p = destination(EDGE_TRACK_START, 180.0, k * 250.0)
        depth = whole.depth_at(p)
        assert depth is not None and whole.level_at(p) == 2, p
        mine = chart.depth_at(p) if chart.depth_at(p) is not None else biscay.depth_at(p)
        # one region's tile or the other's (at the tiles' edge the whole interpolates
        # across both, a region alone within its own)
        assert abs(mine - depth) < 0.5, p
        if p.lat_deg < 47.80:
            assert chart.depth_at(p) is None  # the Channel's tiles end at 47.81 N
        if 47.82 < p.lat_deg < 48.0:
            # within Biscay north's bounds, on the seam's tiles, which are the Channel's:
            # the block's chart alone has none there (the whole chart is the one to sail)
            assert biscay.depth_at(p) is None and whole.region_at(p) == "biscay-north"
        if last is not None:
            assert abs(depth - last[1]) < 12.0, (p, depth, last)  # the floor's own steps
        last = (2, depth)
    # west across Biscay north's western tiles onto the corridor
    start = Position(47.5, -4.95)
    last3: tuple[int, float, float] | None = None
    seam_steps: list[tuple[float, float]] = []
    for k in range(0, 120):
        p = destination(start, 270.0, k * 250.0)
        level = whole.level_at(p)
        depth = whole.depth_at(p)
        shore = whole.nearest_shore(p)
        assert depth is not None and shore is not None and level in (1, 2), p
        if level == 2:
            assert biscay.depth_at(p) == depth
        else:
            assert biscay.depth_at(p) is None  # the region alone ends here
        if last3 is not None and level != last3[0]:
            seam_steps.append((abs(depth - last3[1]), abs(shore.distance_m - last3[2])))
        last3 = (level, depth, shore.distance_m)
    assert len(seam_steps) == 1, "the track crosses the edge once"
    depth_step, shore_step = seam_steps[0]
    # measured (39b): 0.5 m in the depth and 1,273 m (a corridor cell and a third) in
    # the shore's distance at Biscay north's western edge, 47 30 N 5 04 W
    assert depth_step < 3.0 and shore_step < 1.5 * whole.levels[-1].cell_m, seam_steps
    inside = Position(47.9, -4.45)
    assert {f.id for f, _, _ in whole.dangers_near(inside, 10 * units.NAUTICAL_MILE)} == {
        f.id for f, _, _ in chart.dangers_near(inside, 10 * units.NAUTICAL_MILE)
    } | {f.id for f, _, _ in biscay.dangers_near(inside, 10 * units.NAUTICAL_MILE)}
    # the field's own read where a region's tiles end within the distance it gives, and
    # a harbour patch's region as it was
    edge = destination(EDGE_TRACK_START, 180.0, 20 * 250.0)
    assert whole.level_at(edge) == 2 and whole.coast_distance(edge) is not None
    assert whole.coast_distance(CARRICK_ROADS) == chart.coast_distance(CARRICK_ROADS)
    assert whole.coast_trend(MID_CHANNEL, 3000.0) == chart.coast_trend(MID_CHANNEL, 3000.0)


def test_a_fake_sailed_across_the_edge_hails_no_landfall_twice_and_loses_no_depth():
    """The frigate in the open bay stands west across Biscay north's western tiles and
    over the corridor's water for two hours (package 38 sailed her south from off the
    Penmarks, which is Biscay north's water since 39b): the depth under the keel reads at
    every tick, no landfall is hailed twice and nothing says the chart ends."""
    sc = Scenario(
        start_time=datetime(1805, 6, 1, 10, 0),
        wind_from_deg=0.0,
        wind_speed_kn=14.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=270.0,
        ship_speed_kn=6.0,
        position={"lat_deg": 47.5, "lon_deg": -4.95},
        chart=WHOLE,
    )
    w = make_world(7, FRIGATE, sc)
    assert w.chart.name == WHOLE and w.chart.level_at(w.position) == 2
    w.submit("set plain sail")
    depths = []
    for _ in range(12):
        w.run(600)
        depths.append(w.chart.depth_at(w.position))
    assert w.chart.level_at(w.position) == 1, "she is over the corridor"
    assert all(d is not None and d > 20.0 for d in depths)
    from freesail.world.lookout import SHORE_ID

    shore_lines = [
        e for e in w.log if e.kind == "lookout.sighting" and e.data.get("id") == SHORE_ID
    ]
    assert len(shore_lines) <= 1
    assert not [e for e in w.log if e.kind == "lookout.chart_edge"]
    assert not [e for e in w.log if e.kind.startswith("ground.")]


def test_the_lookouts_words_are_honest_over_the_corridor():
    """Where the corridor's cells are the finest the shore is "the land" at a headland's
    scale, never "the land about" a point, no rock is named, and the line's data says
    which chart it was read from, by the level's `use` (spec M6 §26)."""
    from freesail.world.lookout import COARSE_CELL_M

    # package 39d: the Rock of Lisbon is the Portugal block's; the corridor's coast is
    # Morocco's, two miles off the shore by Rabat. Package 106b: Morocco's coast is the
    # block's to Cape Juby (27.33 N); the coarse coast is the desert's south of it, under
    # the layer beside the corridor, two miles off the shore at 26.5 N (old: by Rabat,
    # 33.955 N 6.94 W)
    off_roca = destination(Position(26.5, -13.95), 300.0, 2.0 * units.NAUTICAL_MILE)
    sc = Scenario(
        start_time=datetime(1805, 6, 1, 10, 0),
        wind_from_deg=0.0,
        wind_speed_kn=12.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=180.0,
        position=off_roca.to_dict(),
        chart=WHOLE,
    )
    w = make_world(7, FRIGATE, sc)
    assert w.chart.cell_m_at(w.position) > COARSE_CELL_M
    w.run(60)
    hails = [e for e in w.log if e.kind == "lookout.sighting"]
    assert len(hails) == 1 and hails[0].text.startswith("The land ")
    assert "about" not in hails[0].text and hails[0].data["landfall"] is True
    assert hails[0].data["scale"] == "the Atlantic: passages and landfalls"
    assert w.readings["land"]["in_sight"] is True
    assert not [s for s in w.lookout.sightings if s.seen_as == "danger"]


def test_a_feature_id_given_in_two_regions_is_refused_at_load_in_words(tmp_path):
    """The features of every region are indexed together, their ids unique across
    regions; a clash is an error at load that names the id and both regions."""
    root = tmp_path / "charts"
    (root / "features").mkdir(parents=True)
    feature = {
        "id": "the-same-rock",
        "kind": "rock",
        "name": "the Same Rock",
        "lat_deg": 49.0,
        "lon_deg": -5.0,
        "source": "judgement",
        "says": "a rock",
    }
    for r in ("west", "east"):
        (root / "features" / f"{r}.yaml").write_text(
            yaml.safe_dump({"features": [feature]}), encoding="utf-8"
        )
    manifest = {
        "levels": {"2": {"cell_sec": 3.0, "tile_cells": 512, "unit_m": 0.1}},
        "charts": {"both": {"regions": ["west", "east"]}},
        "regions": {
            r: {
                "bounds": {"south": 48.0, "north": 51.0, "west": -7.0, "east": -3.0},
                "tiles": {"2": []},
                "features": f"features/{r}.yaml",
            }
            for r in ("west", "east")
        },
    }
    with pytest.raises(C.ChartError, match="the-same-rock.*both west and east"):
        Chart("both", manifest, root)
    assert Chart("west", manifest, root).features.keys() == {"the-same-rock"}


def test_the_recipe_form_the_checks_and_a_region_build_that_leaves_the_rest_untouched(
    tmp_path, capsys, monkeypatch
):
    """Item 6: `REGIONS` is the form a block fills (bounds, fetch, harbours, sources),
    `--check` prints the checks a block must pass and the Channel passes them; the
    manifest written for one region carries the other regions' and the corridor's
    entries over as they were, their tiles checked present."""
    tool = build_tool()
    for key in ("title", "bounds", "fetch", "harbours", "sources"):
        assert key in tool.REGIONS["channel-west"], key
    assert tool.CORRIDORS[CORRIDOR]["level"] == 1 and tool.CHARTS[WHOLE]["layers"][0] == CORRIDOR
    assert tool.main(["--check", "channel-west"]) == 0
    out = capsys.readouterr().out
    for words in (
        "licences: emodnet_dtm_2024, gebco_2025 (allowed)",
        # package 39a's five marks of Morlaix and package 39b's ten of the Raz de Sein
        # (package 147's step 2b-ii added four at the Isle of Bas: 222 before; and two outer
        # roads, Morlaix's and St Mary's, carried fault 369: 227 before)
        "features within the bounds: 229 of 229",
        "ids unique across the manifest's regions: yes",
        "sources in the references' form: 229 of 229",
        # (five since the Dart is drawn once, in the middle Channel's file: six before, package 147)
        "harbour patches with their datum stated: 5 of 5",
        "passes its checks",
    ):
        assert words in out, words
    # a block that fails: a feature outside the bounds, a source not in the form
    report: list[str] = []
    build = tool.Build(tmp_path, True, report)
    bad = [
        {
            "id": "x",
            "kind": "rock",
            "name": "X",
            "lat_deg": 40.0,
            "lon_deg": -5.0,
            "source": "me",
            "says": "",
        },
    ]
    with pytest.raises(SystemExit, match="outside the region's bounds.*references' form"):
        build.check_region("channel-west", bad, [{"file": "o.yaml", "datum": ""}], others={})
    # the carry-over: a manifest written with nothing built this run keeps the region
    # and the corridor as the last manifest lists them, and the sources' records
    fake = tmp_path / "charts"
    fake.mkdir()
    last = yaml.safe_load((CHARTS / "manifest.yaml").read_text(encoding="utf-8"))

    # package 112: the tool reads the chart it writes (the tide's open edges), so the
    # fixture's tiles are tiles the chart can read, with nothing in them (old: empty files),
    # each with its own record (package 147: a tile that is not its record's stops the build)
    def nothing(path: Path, level: int, t: dict) -> None:
        np.savez_compressed(
            path,
            elevation=np.full((512, 512), -32768, dtype=np.int16),
            level=np.int16(level),
            unit_m=np.float32(0.1),
            cell_sec=np.float32(3.0),
            south_sec=np.int64(t["south_sec"]),
            west_sec=np.int64(t["west_sec"]),
            nodata=np.int16(-32768),
            min_depth_m=np.float32(np.nan),
        )
        t.update(tool.sealed(t, path))

    for level, tiles in last["regions"]["channel-west"]["tiles"].items():
        (fake / "tiles" / str(level)).mkdir(parents=True, exist_ok=True)
        for t in tiles:
            nothing(fake / "tiles" / str(level) / f"{t['name']}.npz", int(level), t)
    folder = fake / last["corridors"][CORRIDOR]["folder"]
    folder.mkdir(parents=True)
    for t in last["corridors"][CORRIDOR]["tiles"]:
        nothing(folder / f"{t['name']}.npz", 1, t)
    (fake / "manifest.yaml").write_text(yaml.safe_dump(last, sort_keys=False), encoding="utf-8")
    # package 147, step 4: the chart's load finds each listed heights tile on the disk at its
    # recorded size (7-1008), so the fixture lays one of that size, which nothing reads
    for spec in last["regions"].values():
        for key, tiles in ((spec.get("heights") or {}).get("tiles") or {}).items():
            (fake / "heights" / str(key)).mkdir(parents=True, exist_ok=True)
            for t in tiles:
                tile = fake / "heights" / str(key) / f"{t['name']}.npz"
                tile.write_bytes(b"\0" * int(t["bytes"]))
    (fake / "features").mkdir()
    (fake / "overrides").mkdir()
    monkeypatch.setattr(tool, "CHARTS_DIR", fake)
    build = tool.Build(tmp_path, True, [])
    path = build.write_manifest({}, {}, {}, {})
    written = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert written["regions"]["channel-west"] == last["regions"]["channel-west"]
    assert written["corridors"][CORRIDOR] == last["corridors"][CORRIDOR]
    assert written["charts"][WHOLE]["regions"] == ["channel-west"]
    assert written["sources"]["gebco_2025"]["fetched"] == last["sources"]["gebco_2025"]["fetched"]
    assert written["sources"]["gebco_2025"]["status"] == "fetched in an earlier build"
    # a region whose tiles are gone is dropped, and said
    for p in (fake / "tiles" / "3").glob("*.npz"):
        p.unlink()
    report = []
    tool.Build(tmp_path, True, report).write_manifest({}, {}, {}, {})
    assert any("channel-west has tiles missing" in line for line in report)
    # package 112: a tile the manifest lists and the chart cannot read stops the build, by
    # its name, and is never passed over (the tide's open edges read the corridor here)
    listed = yaml.safe_load(path.read_text(encoding="utf-8"))
    for t in listed["corridors"][CORRIDOR]["tiles"]:
        (folder / f"{t['name']}.npz").write_bytes(b"")
    with pytest.raises(SystemExit, match=r"\.npz: listed by .*, and not its SHA-256"):
        tool.Build(tmp_path, True, []).write_manifest({}, {}, {}, {})
    # and so it does where the record is the unreadable file's own
    for t in listed["corridors"][CORRIDOR]["tiles"]:
        t.update(tool.sealed(t, folder / f"{t['name']}.npz"))
    path.write_text(yaml.safe_dump(listed, sort_keys=False), encoding="utf-8")
    with pytest.raises(SystemExit, match=r"the tile .*\.npz cannot be read"):
        tool.Build(tmp_path, True, []).write_manifest({}, {}, {}, {})


# ---------------------------------------------------------------------------
# Package 39a: the Channel east (spec M6 §26, block 1; docs/dev/ChartBlocks.md)
# ---------------------------------------------------------------------------

THE_RACE = Position(49.70, -2.06)
GUERNSEY_GREAT_ROAD = Position(49.4570, -2.5215)


def test_the_channel_east_passes_its_checks_and_cites_its_sources(capsys):
    """The block's checks, printed by the tool and passing; every feature and override
    citing a source in the references' form; the lights dated so that 1805 sees the
    Casquets, Portland's two, the Needles' cliff-top light, Hurst's first tower, Barfleur
    and Fréhel, and none of the later lights."""
    tool = build_tool()
    assert tool.main(["--check", MID]) == 0
    out = capsys.readouterr().out
    for words in (
        "licences: emodnet_dtm_2024, gebco_2025 (allowed)",
        "ids unique across the manifest's regions: yes",
        "harbour patches with their datum stated: 2 of 2",
        "the fetch box covers the tiles whole: yes",
        "passes its checks",
    ):
        assert words in out, words
    features, _ = tool.load_features(MID)
    assert len(features) >= 100
    assert f"features within the bounds: {len(features)} of {len(features)}" in out
    patches, records = tool.load_overrides(MID)
    assert {r["file"].split("/")[-1] for r in records} == {"st-malo.yaml", "dartmouth-torbay.yaml"}
    for r in records:
        assert r["sheet"] and r["source"] and r["units"] and r["datum"]
        assert r["control_points"]
    whole = load_chart(WHOLE)
    lights = [whole.feature(f["id"]) for f in features if f["kind"] == "light"]
    assert sorted(f.id for f in lights if f.lit_in(1805)) == [
        "barfleur-light",
        "casquets-lights",
        "frehel-light",
        "hurst-light",
        "needles-cliff-light",
        "portland-high-light",
        "portland-low-light",
    ]
    assert whole.feature("needles-light").lit_in(1860) and not whole.feature(
        "needles-cliff-light"
    ).lit_in(1860)


def test_the_seam_at_3_w_a_tile_channel_west_lists_is_channel_wests(manifest):
    """The brief's item 2: the level-2 tiles are on one grid for every region and
    channel-west's easternmost column reaches past 3 W; the Channel east's build kept
    those tiles channel-west's, neither written again nor listed twice, and its own
    begin at the next column; every tile it lists is present; GEBCO's fill under its
    tiles was raised to the chart's datum."""
    tool = build_tool()
    west = manifest["regions"]["channel-west"]
    mid = manifest["regions"][MID]
    for level in ("2", "3"):
        theirs = {t["name"] for t in west["tiles"].get(level, [])}
        ours = {t["name"] for t in mid["tiles"].get(level, [])}
        assert not theirs & ours, level
        for name in ours:
            assert (CHARTS / "tiles" / level / f"{name}.npz").exists(), name
    span = tool.tile_span_sec(2)
    seam_column = int(round((-180 * 3600) + math.floor((-3.0 + 180.0) * 3600 / span) * span))
    assert seam_column == -12096  # 3.36 W to 2.93 W
    assert all(t["west_sec"] == seam_column for t in west["tiles"]["2"] if t["west_sec"] > -12100)
    assert min(t["west_sec"] for t in mid["tiles"]["2"]) == seam_column + span
    taken = tool.tiles_listed_elsewhere(MID)
    assert {f"2/{t['name']}" for t in west["tiles"]["2"]} <= taken
    # package 147, step 4 (fault 149): channel-west raises GEBCO's fill as every block
    # does (old: "fill_to_chart_datum" not in west, its fill read at mean sea level)
    assert mid["fill_to_chart_datum"] is True and west["fill_to_chart_datum"] is True
    # a point a cable either side of the seam reads its own region's tile, and the depth
    # does not step across it more than the bottom's own slope (the two tiles were cut
    # from the one EMODnet grid)
    whole = load_chart(WHOLE)
    east_edge = (seam_column + span) / 3600.0
    a, b = Position(50.0, east_edge - 0.002), Position(50.0, east_edge + 0.002)
    assert whole.level_at(a) == whole.level_at(b) == 2
    assert abs(whole.depth_at(a) - whole.depth_at(b)) < 1.0


def test_a_landfall_on_the_channel_east_by_day_and_by_night():
    """Ten miles north of the Casquets: by day the rocks, Alderney's land and Burhou; by
    night the Casquets' three lights alone, lit since 1724; ten miles south of Portland
    Bill by night, Portland's two lights and nothing of the Start's (1836)."""
    whole = load_chart(WHOLE)
    eye = 36.0
    off = destination(Position(49.7215, -2.3790), 0.0, 10 * units.NAUTICAL_MILE)
    by_day = {
        s.feature.id for s in whole.in_sight(off, eye, None, "day", datetime(1805, 6, 12, 12))
    }
    assert "casquets-lights" in by_day  # the ledge itself, a danger, is made out only close-to
    assert by_day & {"st-anne-alderney", "burhou", "ortac"}
    by_night = whole.in_sight(off, eye, None, "night", datetime(1805, 6, 12, 23, 30))
    assert {s.feature.id for s in by_night} == {"casquets-lights"}
    assert {s.seen_as for s in by_night} == {"light"}
    south_of_portland = destination(Position(50.5135, -2.4570), 180.0, 10 * units.NAUTICAL_MILE)
    lights = {
        s.feature.id
        for s in whole.in_sight(
            south_of_portland, eye, None, "night", datetime(1805, 6, 12, 23, 30)
        )
    }
    assert lights == {"portland-high-light", "portland-low-light"}


def test_the_depth_in_the_channel_easts_roads_and_its_patches():
    """The Great Road of Guernsey in its nine to sixteen fathoms; Brixham road in its six
    or seven; the road of St Malo and the Dart at the period patches' depths (Bellin's
    four brasses and a half, Collins's ten fathoms), at level 3."""
    whole = load_chart(WHOLE)
    d = whole.depth_at(GUERNSEY_GREAT_ROAD)
    assert 12.0 < d < 30.0, d
    assert whole.level_at(GUERNSEY_GREAT_ROAD) == 3
    brixham = Position(50.4100, -3.4950)
    assert 8.0 < whole.depth_at(brixham) < 16.0
    st_malo = Position(48.6460, -2.0410)
    # package 147, step 4 (fault 130): a sounding at the sheet's low water lies `above` less
    # deep at the chart's datum (old: + 1.5 and + 0.8, the road of St Malo 8.8 m and the
    # Dart 9.9 m; now 5.8 and 8.3). And the Dart's anchorage in the river's own bed, abreast of
    # Kingswear (package 147, carried fault 266; old: 50.3490 N 3.5712 W, in Imray's five, which
    # is ground 5.9 m over the datum, the side of the hill)
    assert whole.depth_at(st_malo) == pytest.approx(4.5 * 1.624 - 1.5, abs=0.15)
    dart = Position(50.3503, -3.5744)
    assert whole.depth_at(dart) == pytest.approx(10 * units.fathoms_to_m(1.0) - 0.8, abs=0.15)
    assert whole.level_at(dart) == 3
    tile = whole.levels[0].tile_at(dart.lat_deg, dart.lon_deg)
    assert tile is not None and tile.level == 3
    # the Race's water, deep, is the region's level 2
    assert whole.level_at(THE_RACE) == 2 and whole.depth_at(THE_RACE) > 30.0


# ---------------------------------------------------------------------------
# Package 39b: Biscay north, the second block (spec M6 §26)
# ---------------------------------------------------------------------------

BISCAY = "biscay-north"


def test_biscay_north_is_a_region_beside_the_channel_that_lists_none_of_its_tiles(manifest, capsys):
    """The block's recipe, built and committed: its bounds abut the Channel's at 48 N;
    the level-2 tiles that straddle the edge are the Channel's (the seam rule, printed as
    a check) and are neither written again nor listed; its harbour patches and its one
    override, the road of Aix from Bellin's sheet with its datum stated; under the
    region's size; the checks pass."""
    tool = build_tool()
    entry = manifest["regions"][BISCAY]
    assert entry["bounds"] == {"south": 45.9, "north": 48.0, "west": -5.0, "east": -0.9}
    assert entry["bounds"] == tool.REGIONS[BISCAY]["bounds"]
    channel = manifest["regions"][REGION]["tiles"]
    mine = {lv: {t["name"] for t in ts} for lv, ts in entry["tiles"].items()}
    theirs = {lv: {t["name"] for t in ts} for lv, ts in channel.items()}
    assert not mine["2"] & theirs["2"] and not mine["3"] & theirs["3"]
    b = entry["bounds"]
    every = {
        tool.tile_name(*t) for t in tool.tiles_over(2, b["south"], b["north"], b["west"], b["east"])
    }
    shared = every - mine["2"]
    assert len(every) == 60 and len(mine["2"]) == 55 and shared <= theirs["2"] and len(shared) == 5
    taken = tool.tiles_listed_elsewhere(BISCAY, manifest["regions"])
    assert {f"2/{name}" for name in shared} <= taken
    total = 0
    for level, tiles in entry["tiles"].items():
        for t in tiles:
            path = CHARTS / "tiles" / str(level) / f"{t['name']}.npz"
            assert path.exists(), path
            total += path.stat().st_size
    total += (CHARTS / entry["coast"]).stat().st_size + (CHARTS / entry["features"]).stat().st_size
    assert total < REGION_BUDGET_BYTES, f"{total / 1e6:.1f} MB"
    assert set(entry["harbours"]) >= {"lorient-port-louis", "aix-basque-roads", "la-rochelle"}
    [aix] = entry["overrides"]
    assert aix["file"] == "overrides/biscay-north/aix-basque-roads.yaml"
    assert aix["units"] == "brasses" and aix["datum_above_chart_datum_m"] == 1.0
    # four patches, the channel cut between its soundings (package 147, step 4); two before
    assert aix["patches"] == 4 and "Bellin 1764" in aix["sheet"]
    assert tool.main(["--check", BISCAY]) == 0
    out = capsys.readouterr().out
    for words in (
        "licences: emodnet_dtm_2024, gebco_2025 (allowed)",
        "ids unique across the manifest's regions: yes",
        "harbour patches with their datum stated: 1 of 1",
        "the fetch box covers the tiles whole: yes",
        "tiles another region lists: 5 kept (level 2: 5, level 3: 0; not written, not listed)",
        "passes its checks",
    ):
        assert words in out, words
    # an override without its datum's height is refused (it was read as nought before)
    report: list[str] = []
    build = tool.Build(CHARTS, True, report)
    with pytest.raises(SystemExit, match="overrides without a datum stated: o.yaml"):
        build.check_region(
            BISCAY,
            [],
            [{"file": "o.yaml", "datum": "low water", "datum_above_chart_datum_m": None}],
            others={},
        )
    # nor one whose height says not how sure it is (package 147, step 4), nor one that says
    # it in other words than DATUM_SURE's
    for sure in (None, "unverified"):
        with pytest.raises(SystemExit, match="overrides without a datum stated: o.yaml"):
            build.check_region(
                BISCAY,
                [],
                [
                    {
                        "file": "o.yaml",
                        "datum": "low water",
                        "datum_above_chart_datum_m": 1.0,
                        "datum_above_sure": sure,
                    }
                ],
                others={},
            )


def test_biscay_norths_lights_are_dated_and_its_coast_is_raised_by_day_and_by_night():
    """1805 sees the Baleines and Chassiron, the two lights the period's pilot names lit,
    and not the lights of the 1830s (Penmarch, Belle Isle's Goulphar, Groix's Pen Men,
    the Pilier, Yeu); off Belle Isle by day its land and its castle are in sight, off
    Chassiron by night its fire and the Baleines', and off Goulphar by night in 1805
    nothing, where in 1840 its light."""
    whole = load_chart(WHOLE)
    lights = [f for f in whole.features.values() if f.kind == "light"]
    lit = sorted(f.id for f in lights if whole.region_of[f.id] == BISCAY and f.lit_in(1805))
    assert lit == ["baleines-light", "chassiron-light"]
    for fid, year in (("penmarch-light", 1835), ("goulphar-light", 1836), ("pen-men-light", 1839)):
        assert not whole.feature(fid).lit_in(1805) and whole.feature(fid).lit_in(year)
    assert not whole.feature("baleines-light").lit_in(1860)  # Vauban's tower, out in 1854
    eye = 10.0
    off_belle_isle = destination(Position(47.33, -3.18), 315.0, 12 * units.NAUTICAL_MILE)
    day = {
        s.feature.id: s
        for s in whole.in_sight(off_belle_isle, eye, None, "day", datetime(1805, 6, 12, 12))
    }
    assert {"belle-isle", "poulains-point", "palais-castle"} <= set(day)
    assert day["belle-isle"].seen_as == "land"
    off_chassiron = destination(Position(46.0467, -1.4103), 270.0, 8 * units.NAUTICAL_MILE)
    night = whole.in_sight(off_chassiron, eye, None, "night", datetime(1805, 6, 12, 23, 30))
    assert [s.feature.id for s in night] == ["chassiron-light", "baleines-light"]
    off_goulphar = destination(Position(47.3108, -3.2271), 225.0, 10 * units.NAUTICAL_MILE)
    assert whole.in_sight(off_goulphar, eye, None, "night", datetime(1805, 6, 12, 23, 30)) == []
    later = whole.in_sight(off_goulphar, eye, None, "night", datetime(1840, 6, 12, 23, 30))
    assert [s.feature.id for s in later] == ["goulphar-light"]


def test_the_depths_in_biscay_norths_roads_and_the_period_patch_at_aix():
    """The roads at level 3, each in the pilot's water: the Bay of Quiberon in Faden's 8
    to 12 fathoms, the road of Palais in his 8 to 15; the road of Aix and its channel where
    Bellin's soundings are patched, each piece at its own (six brasses by his anchor, then
    five, then nine: 8.7, 7.1 and 13.6 m below the chart's datum, the RAM's metre less),
    which the modern grid has silted to under three metres; the marks of the Raz de Sein in the
    Channel's file found by name on the whole chart, and in the Channel's index."""
    whole = load_chart(WHOLE)
    assert whole.level_at(Position(47.495, -2.98)) == 3
    assert 8 * units.FATHOM * 0.5 < whole.depth_at(Position(47.495, -2.98)) < 12 * units.FATHOM
    assert 8 * units.FATHOM * 0.5 < whole.depth_at(Position(47.357, -3.142)) < 15 * units.FATHOM
    # package 147, step 4 (fault 130): old + 1.0, 9.1 m; now 7.1 m
    assert whole.depth_at(Position(45.988, -1.1365)) == pytest.approx(5 * 1.624 - 1.0, abs=0.1)
    # and the corridor cut between his soundings (the lead's ruling of 2026-12-21, 21:29): five
    # brasses throughout before, the least of them
    assert whole.depth_at(Position(45.9946, -1.1401)) == pytest.approx(6 * 1.624 - 1.0, abs=0.1)
    assert whole.depth_at(Position(45.9836, -1.1322)) == pytest.approx(9 * 1.624 - 1.0, abs=0.1)
    assert whole.feature("aix-road") is not None and whole.region_of["aix-road"] == BISCAY
    for name in ("the Old Woman", "the Livenet", "the passage of the Raz", "Hodierne"):
        f = whole.find_feature(name)
        assert f is not None and whole.region_of[f.id] == REGION, name
    assert whole.find_feature("the Raz").id == "pointe-du-raz"  # the recorded passages' word
    index = json.loads((CHARTS / "features" / "channel-west.index.json").read_text())
    indexed = {fid for ids in index["cells"].values() for fid in ids}
    assert {"la-vieille", "raz-passage", "tevennec-light", "morlaix"} <= indexed


# ---------------------------------------------------------------------------
# Package 39d: Portugal and Cadiz, the fourth block (spec M6 §26)
# ---------------------------------------------------------------------------

PORTUGAL = "portugal"


def test_portugal_is_a_region_of_its_own_tiles_with_the_dry_land_left_to_the_corridor(
    manifest, capsys
):
    """The block's recipe, built and committed: its bounds abut Biscay south's 42 N and the
    Strait's 36.4 N; no tile of another region listed (neither neighbour is built yet);
    the level-2 tiles all land are computed and not written (`skip_dry_tiles`), the
    corridor answering there; GEBCO's fill raised by the world's mean level, the block's
    own gauges' (package 93: 39d's one figure, 2.0 m in `fill_mean_level_m`, made while
    the gauges were held, gave way to the rule; at Huelva the raise is its gauge's 1.96
    m); its one override, Cadiz's inner bay from Tofiño's plan in brazas with its datum stated;
    under the region's size; the checks pass."""
    tool = build_tool()
    entry = manifest["regions"][PORTUGAL]
    assert entry["bounds"] == {"south": 36.4, "north": 42.0, "west": -10.0, "east": -6.0}
    assert entry["bounds"] == tool.REGIONS[PORTUGAL]["bounds"]
    assert entry["fill_to_chart_datum"] is True
    assert "fill_mean_level_m" not in entry and "fill_mean_level_m" not in tool.REGIONS[PORTUGAL]
    grid = tool.mean_level_grid({"south": 37.08, "north": 37.18, "west": -6.88, "east": -6.78})
    r = int((37.13 - grid.south) / grid.cell)
    c = int((-6.83 - grid.west) / grid.cell)
    assert float(grid.values[r, c]) == pytest.approx(1.96, abs=0.02)
    assert entry["skip_dry_tiles"] is True
    mine = {lv: {t["name"] for t in ts} for lv, ts in entry["tiles"].items()}
    for other, spec in manifest["regions"].items():
        if other != PORTUGAL:
            theirs = {t["name"] for t in spec["tiles"].get("2") or []}
            assert not mine["2"] & theirs, other
    b = entry["bounds"]
    every = [tool.tiles_over(2, b["south"], b["north"], b["west"], b["east"])]
    assert len(every[0]) == 140 and len(mine["2"]) == 68  # 72 all land, not written
    whole = load_chart(WHOLE)
    madrid_way = Position(39.5, -7.0)  # the Alentejo: no tile of the block, the corridor's land
    # within the region's bounds (`region_at` is by the bounds), read from the corridor
    assert whole.region_at(madrid_way) == PORTUGAL and whole.level_at(madrid_way) == 1
    assert whole.depth_at(madrid_way) < 0.0
    total = 0
    for level, tiles in entry["tiles"].items():
        for t in tiles:
            path = CHARTS / "tiles" / str(level) / f"{t['name']}.npz"
            assert path.exists(), path
            total += path.stat().st_size
    total += (CHARTS / entry["coast"]).stat().st_size + (CHARTS / entry["features"]).stat().st_size
    assert total < REGION_BUDGET_BYTES, f"{total / 1e6:.1f} MB"
    assert set(entry["harbours"]) == {
        "oporto-douro",
        "lisbon-tagus",
        "setubal",
        "lagos",
        "faro",
        "cadiz-bay",
    }
    [cadiz] = entry["overrides"]
    assert cadiz["file"] == "overrides/portugal/cadiz-bay.yaml"
    assert cadiz["units"] == "brazas" and cadiz["datum_above_chart_datum_m"] == 0.4
    assert cadiz["patches"] == 3 and "Tofiño 1789" in cadiz["sheet"]
    assert tool.UNIT_M["brazas"] == pytest.approx(1.6718, abs=1e-4)
    assert tool.main(["--check", PORTUGAL]) == 0
    out = capsys.readouterr().out
    for words in (
        "licences: emodnet_dtm_2024, gebco_2025 (allowed)",
        "ids unique across the manifest's regions: yes",
        "harbour patches with their datum stated: 1 of 1",
        "the fetch box covers the tiles whole: yes",
        "tiles another region lists: 0 kept",
        "passes its checks",
    ):
        assert words in out, words


def test_portugals_lights_of_1805_and_its_coast_raised_by_day_and_by_night():
    """1805 sees the lights Tofiño's survey and the encyclopaedia date before it: the
    Senhora da Luz, the Rock, the Guide, São Julião and the Bugio, Carvoeiro and Espichel
    (1790), the convent's on Cape St Vincent, the lantern of San Sebastián; not the
    Berlenga's (1842), Cape St Vincent's tower (1846), Santa Maria's (1851), Mondego's
    (1858) or Chipiona's (1867). Off the Rock by night its light and the Guide's; off the
    Berlings by day the island, its fort and Carvoeiro, by night in 1805 nothing, in 1850
    the Berlenga's light."""
    whole = load_chart(WHOLE)
    lights = [f for f in whole.features.values() if f.kind == "light"]
    lit = sorted(f.id for f in lights if whole.region_of[f.id] == PORTUGAL and f.lit_in(1805))
    assert lit == [
        "bugio-light",
        "carvoeiro-light",
        "espichel-light",
        "guia-light",
        "roca-light",
        "san-sebastian-light",
        "sao-juliao-light",
        "senhora-da-luz-light",
        "st-vincent-convent-light",
    ]
    for fid, year in (
        ("berlenga-light", 1842),
        ("st-vincent-light", 1846),
        ("santa-maria-light", 1851),
        ("mondego-light", 1858),
        ("chipiona-light", 1867),
    ):
        assert not whole.feature(fid).lit_in(1805) and whole.feature(fid).lit_in(year), fid
    assert not whole.feature("st-vincent-convent-light").lit_in(1850)
    eye = 10.0
    off_the_rock = destination(Position(38.7804, -9.499), 270.0, 8 * units.NAUTICAL_MILE)
    night = whole.in_sight(off_the_rock, eye, None, "night", datetime(1805, 6, 12, 23, 30))
    assert [s.feature.id for s in night] == ["roca-light", "guia-light"]
    off_berlings = destination(Position(39.415, -9.508), 300.0, 8 * units.NAUTICAL_MILE)
    day = {
        s.feature.id: s
        for s in whole.in_sight(off_berlings, eye, None, "day", datetime(1805, 6, 12, 12))
    }
    assert {"berlenga", "berlenga-fort", "cabo-carvoeiro"} <= set(day)
    assert day["berlenga"].seen_as == "land"
    assert whole.in_sight(off_berlings, eye, None, "night", datetime(1805, 6, 12, 23, 30)) == []
    later = whole.in_sight(off_berlings, eye, None, "night", datetime(1850, 6, 12, 23, 30))
    assert [s.feature.id for s in later] == ["berlenga-light"]


def test_the_depths_in_portugals_roads_and_the_period_patch_at_cadiz():
    """The roads at level 3, each in its pilot's water: Cascais road in Tofiño's eight to
    twenty brazas, the bay of Lagos clean and deep, the road before Lisbon; the channel of
    Puntales at Tofiño's 4 2/6 brazas (7.6 m below the chart's datum with the 0.4 m of
    low water springs above LAT), where the modern grid has 4 to 7 m and the shipyard's
    land; the Cabezuela, built over by the free-trade zone, water again in 1805."""
    whole = load_chart(WHOLE)
    braza = 1.6718
    cascais = Position(38.691, -9.41)
    assert whole.level_at(cascais) == 3
    assert 8 * braza * 0.5 < whole.depth_at(cascais) < 20 * braza
    assert whole.depth_at(Position(37.092, -8.655)) > 10.0  # the bay of Lagos
    assert whole.depth_at(Position(38.704, -9.145)) > 5.0  # before Lisbon
    channel = Position(36.5130, -6.2555)
    # package 147, step 4 (fault 130): old + 0.4, Puntales 7.6 m and the Cabezuela 3.2 m;
    # now 6.8 and 2.4
    assert whole.depth_at(channel) == pytest.approx((4 + 2 / 6) * braza - 0.4, abs=0.1)
    assert whole.depth_at(Position(36.5180, -6.2670)) == pytest.approx(
        (1 + 4 / 6) * braza - 0.4, abs=0.1
    )
    for name in ("the road of Belém", "Cascais road", "the channel of Puntales", "the Berlinga"):
        f = whole.find_feature(name)
        assert f is not None and whole.region_of[f.id] == PORTUGAL, name
    index = json.loads((CHARTS / "features" / "portugal.index.json").read_text())
    indexed = {fid for ids in index["cells"].values() for fid in ids}
    assert {"belem-road", "san-sebastian-light", "douro-within-bar"} <= indexed


# ---------------------------------------------------------------------------
# Package 39c: Biscay south and Galicia, the third block (spec M6 §26)
# ---------------------------------------------------------------------------

SOUTH = "biscay-south"


def test_biscay_south_abuts_its_neighbours_lists_none_of_their_tiles_and_skips_the_dry(
    manifest, capsys
):
    """The block's recipe, built and committed: its bounds abut Biscay north's at 45.9 N
    and the Portuguese block's at 42 N, the west moved to 9.33 W, the column's edge, for
    Finisterre; the ten level-2 tiles of the northern row that Biscay north lists and the
    two of the southern row that Portugal lists are theirs (the seam rule), not written
    and not listed; the 59 tiles with no water at the datum (Castile, León, the Landes)
    are computed and not written (`skip_dry_tiles`), the corridor answering there; GEBCO's
    fill raised by the world's mean level, the block's own gauges' (package 93: 39c's one
    figure, the French gauges' 2.5 m in `fill_mean_level_m`, made while the gauges were
    held, gave way to the rule; at Arcachon the raise is its gauge's 2.48 m); no override,
    no period sheet's datum having been read; under the region's size; the checks pass."""
    tool = build_tool()
    entry = manifest["regions"][SOUTH]
    assert entry["bounds"] == {"south": 42.0, "north": 45.9, "west": -9.33, "east": -0.9}
    assert entry["bounds"] == tool.REGIONS[SOUTH]["bounds"]
    assert entry["skip_dry_tiles"] is True and entry["fill_to_chart_datum"] is True
    assert "fill_mean_level_m" not in entry and "fill_mean_level_m" not in tool.REGIONS[SOUTH]
    grid = tool.mean_level_grid({"south": 44.6, "north": 44.7, "west": -1.2, "east": -1.1})
    r = int((44.66 - grid.south) / grid.cell)
    c = int((-1.16 - grid.west) / grid.cell)
    assert float(grid.values[r, c]) == pytest.approx(2.48, abs=0.02)
    mine = {lv: {t["name"] for t in ts} for lv, ts in entry["tiles"].items()}
    for other in ("channel-west", MID, BISCAY, "portugal"):
        tiles = manifest["regions"][other]["tiles"]
        theirs = {lv: {t["name"] for t in ts} for lv, ts in tiles.items()}
        assert not mine["2"] & theirs.get("2", set()) and not mine["3"] & theirs.get("3", set())
    b = entry["bounds"]
    every = {
        tool.tile_name(*t) for t in tool.tiles_over(2, b["south"], b["north"], b["west"], b["east"])
    }
    north = {t["name"] for t in manifest["regions"][BISCAY]["tiles"]["2"]}
    south = {t["name"] for t in manifest["regions"]["portugal"]["tiles"]["2"]}
    assert len(every) == 200 and len(every & north) == 10 and len(every & south) == 2
    assert len(mine["2"]) == 129  # 59 all land, not written
    # each holds water but one, whose only cells not above the datum are at it: the head
    # of the ria of Foz (43.545 N, 7.26 W), sixteen cells at 0 m, so not all land
    unwatered = [t["name"] for t in entry["tiles"]["2"] if t["min_depth_m"] is None]
    assert unwatered == ["155232_-27456"]
    total = 0
    for level, tiles in entry["tiles"].items():
        for t in tiles:
            path = CHARTS / "tiles" / str(level) / f"{t['name']}.npz"
            assert path.exists(), path
            total += path.stat().st_size
    total += (CHARTS / entry["coast"]).stat().st_size + (CHARTS / entry["features"]).stat().st_size
    assert total < REGION_BUDGET_BYTES, f"{total / 1e6:.1f} MB"
    assert set(entry["harbours"]) >= {"royan-verdon", "santander", "ferrol", "corunna", "vigo"}
    assert entry["overrides"] == [] and entry["fill_to_chart_datum"] is True
    assert tool.main(["--check", SOUTH]) == 0
    out = capsys.readouterr().out
    for words in (
        "licences: emodnet_dtm_2024, gebco_2025 (allowed)",
        "ids unique across the manifest's regions: yes",
        "the fetch box covers the tiles whole: yes",
        "tiles another region lists: 12 kept (level 2: 12, level 3: 0; not written, not listed)",
        "passes its checks",
    ):
        assert words in out, words
    # a dry tile is not written: inland Castile reads the corridor's level 1, the coast 2
    whole = load_chart(WHOLE)
    assert whole.level_at(Position(42.5, -5.0)) == 1 and whole.depth_at(Position(42.5, -5.0)) < 0
    assert whole.region_at(Position(42.5, -5.0)) == SOUTH
    assert whole.level_at(Position(43.6, -5.9)) == 2


def test_biscay_souths_lights_of_1805_and_its_coast_by_day_and_by_night():
    """1805 sees the three lights the period's pilots name lit, the Tower of Cordouan,
    the Tower of Hercules and the lanthorn of St Sebastian on Igueldo (out in 1855), and
    not the lights of the 1830s to 1850s (Cape Mayor, Machichaco, Peñas, the Estaca,
    Villano, Finisterre); off Corunna by night the Tower of Hercules, off Finisterre by
    night in 1805 nothing, where in 1860 its light; by day off Finisterre the cape and
    the high land."""
    whole = load_chart(WHOLE)
    lights = [f for f in whole.features.values() if f.kind == "light"]
    lit = sorted(f.id for f in lights if whole.region_of[f.id] == SOUTH and f.lit_in(1805))
    assert lit == ["cordouan-light", "hercules-light", "igueldo-light"]
    for fid, year in (
        ("cabo-mayor-light-1839", 1839),
        ("machichaco-light-1852", 1852),
        ("penas-light-1852", 1852),
        ("estaca-light-1850", 1850),
        ("vilano-light-1854", 1854),
        ("finisterre-light-1853", 1853),
    ):
        assert not whole.feature(fid).lit_in(1805) and whole.feature(fid).lit_in(year), fid
    assert not whole.feature("igueldo-light").lit_in(1860)
    eye = 10.0
    off_corunna = destination(Position(43.3858, -8.4065), 330.0, 8 * units.NAUTICAL_MILE)
    night = whole.in_sight(off_corunna, eye, None, "night", datetime(1805, 6, 12, 23, 30))
    assert [s.feature.id for s in night] == ["hercules-light"]
    off_finisterre = destination(Position(42.882, -9.272), 270.0, 10 * units.NAUTICAL_MILE)
    assert whole.in_sight(off_finisterre, eye, None, "night", datetime(1805, 6, 12, 23, 30)) == []
    later = whole.in_sight(off_finisterre, eye, None, "night", datetime(1860, 6, 12, 23, 30))
    assert [s.feature.id for s in later] == ["finisterre-light-1853"]
    day = {
        s.feature.id
        for s in whole.in_sight(off_finisterre, eye, None, "day", datetime(1805, 6, 12, 12))
    }
    assert {"finisterre", "monte-louro"} <= day


def test_the_depths_in_biscay_souths_roads_and_its_isles_the_grid_lacks():
    """The roads at level 3, each in the pilot's water: Vigo's in the Derrotero's eight to
    fourteen brazas, Corunna's in six or seven, Ferrol's within the narrows; the Isle of
    Santa Clara, which EMODnet's cell has as water, stands as a rock of its height, so
    that a ship cannot sail through it; the Spanish lights' and marks' names found on the
    whole chart."""
    whole = load_chart(WHOLE)
    braza = 1.672
    for fid, low, high in (("vigo-road", 8, 14), ("corunna-road", 4, 8), ("ferrol-road", 4, 12)):
        f = whole.feature(fid)
        assert whole.level_at(f.position) == 3, fid
        assert low * braza * 0.5 < whole.depth_at(f.position) < high * braza * 1.5, fid
    clara = whole.feature("santa-clara-island")
    assert whole.depth_at(clara.position) > 0  # the grid's water over the isle
    assert clara.kind == "rock" and clara.height_m == 40 and clara.extent_m == 200
    assert whole.danger_under(clara.position, 0.0, 30.0, 3.0) is not None
    names = ("Cape Finisterre", "the Tower of Hercules", "the Isles of Bayona")
    names += ("the harbour of Corunna",)
    for name in names:
        f = whole.find_feature(name)
        assert f is not None and whole.region_of[f.id] == SOUTH, name


# ---------------------------------------------------------------------------
# Package 39f: the Strait (spec M6 §26, block 6)
# ---------------------------------------------------------------------------

STRAIT = "strait"


def test_the_strait_is_a_region_built_to_its_bounds_with_its_patch_and_its_checks(manifest, capsys):
    """The block's recipe, built and committed to its bounds exactly, abutting `portugal`
    (package 39d) at 36.4 N: of the fifteen level-2 tiles that meet the bounds, the two
    of the northern row west of 5.92 W are `portugal`'s, listed there first (the seam
    rule: computed with the block, not written or listed again); of the thirteen others
    the one east of them all land (`skip_dry_tiles`: not written, the corridor's), the
    twelve the block's; the four harbour groups' level-3 tiles, the coast, the features;
    under the region's size; GEBCO's fill raised by the world's mean level (the block's
    own, `fill_mean_level_m`, would sink Tarifa's island while the world's tide over the
    Strait is Le Conquet's); the one override, the water about the Green Island from
    Tofiño's plan of 1786, with its unit (the braza of two Castilian varas) and its datum
    stated; the checks pass."""
    tool = build_tool()
    entry = manifest["regions"][STRAIT]
    assert entry["bounds"] == {"south": 35.5, "north": 36.4, "west": -6.5, "east": -5.0}
    assert entry["bounds"] == tool.REGIONS[STRAIT]["bounds"] and entry["fill_to_chart_datum"]
    assert "fill_mean_level_m" not in entry and entry["skip_dry_tiles"] is True
    assert STRAIT in manifest["charts"][WHOLE]["regions"]
    b = entry["bounds"]
    every = {
        tool.tile_name(*t) for t in tool.tiles_over(2, b["south"], b["north"], b["west"], b["east"])
    }
    seam = {"130656_-24384", "130656_-22848"}
    dry = {"130656_-21312"}  # 36.29 to 36.72 N, 5.92 to 5.49 W: the hills of Medina
    assert len(every) == 15 and seam < every and dry < every
    assert {t["name"] for t in entry["tiles"]["2"]} == every - seam - dry
    assert not (CHARTS / "tiles" / "2" / "130656_-21312.npz").exists()
    assert seam <= {t["name"] for t in manifest["regions"]["portugal"]["tiles"]["2"]}
    others = {k: v for k, v in manifest["regions"].items() if k != STRAIT}
    for spec in others.values():
        assert not {t["name"] for t in spec["tiles"].get("2") or []} & (every - seam)
    total = 0
    for level, tiles in entry["tiles"].items():
        for t in tiles:
            path = CHARTS / "tiles" / str(level) / f"{t['name']}.npz"
            assert path.exists(), path
            total += path.stat().st_size
    total += (CHARTS / entry["coast"]).stat().st_size + (CHARTS / entry["features"]).stat().st_size
    assert total < REGION_BUDGET_BYTES, f"{total / 1e6:.1f} MB"
    assert set(entry["harbours"]) == {"gibraltar-algeciras", "tarifa", "ceuta", "tangier"}
    [bay] = entry["overrides"]
    assert bay["file"] == "overrides/strait/gibraltar-algeciras.yaml"
    assert bay["units"] == "brazas" and bay["datum_above_chart_datum_m"] == 0.3
    assert bay["patches"] == 3 and "Tofiño 1786" in bay["sheet"]
    assert tool.UNIT_M["brazas"] == pytest.approx(1.6718, abs=1e-4)
    assert tool.main(["--check", STRAIT]) == 0
    out = capsys.readouterr().out
    for words in (
        "licences: emodnet_dtm_2024, gebco_2025 (allowed)",
        "ids unique across the manifest's regions: yes",
        "harbour patches with their datum stated: 1 of 1",
        "the fetch box covers the tiles whole: yes",
        "passes its checks",
        "tiles another region lists: 2 kept",
    ):
        assert words in out, words


def test_the_strait_has_no_light_in_1805_and_its_land_is_raised_by_day():
    """1805 sees no light between Cape Trafalgar and Ceuta: every light of the Strait is
    later (Tarifa's, Europa's of 1841, the Almina's of 1855, Trafalgar's of 1860,
    Spartel's of 1864, Carnero's of 1874), dated so; by night off Tarifa in 1805 the
    lookout raises no light, in 1870 Tarifa's and the Almina's. By day in the middle of
    the Strait both shores are in sight, the Rock and Apes' Hill among them."""
    whole = load_chart(WHOLE)
    lights = [f for f in whole.features.values() if f.kind == "light"]
    mine = [f for f in lights if whole.region_of[f.id] == STRAIT]
    assert len(mine) == 6 and not [f.id for f in mine if f.lit_in(1805)]
    for fid, year in (
        ("europa-light", 1841),
        ("almina-light", 1855),
        ("trafalgar-light", 1860),
        ("spartel-light", 1864),
        ("carnero-light", 1874),
    ):
        assert not whole.feature(fid).lit_in(year - 1) and whole.feature(fid).lit_in(year), fid
    eye = 10.0
    mid_strait = Position(35.96, -5.55)
    assert whole.region_at(mid_strait) == STRAIT
    assert whole.in_sight(mid_strait, eye, None, "night", datetime(1805, 6, 12, 23, 30)) == []
    later = {
        s.feature.id
        for s in whole.in_sight(mid_strait, eye, None, "night", datetime(1870, 6, 12, 23, 30))
    }
    assert {"tarifa-light", "almina-light"} <= later
    day = {
        s.feature.id
        for s in whole.in_sight(mid_strait, eye, None, "day", datetime(1805, 6, 12, 12))
    }
    assert {"gibraltar-rock", "apes-hill"} <= day
    assert {"tarifa", "punta-leona"} & day


def test_the_depths_in_the_straits_roads_its_dangers_and_the_green_islands_patch():
    """The roads in the pilot's water: Gibraltar road off the Old Mole, Tangier's and
    Ceuta's in Tofiño's brazas; the Laja of Conil where Tofiño laid it, a shoal of five
    metres in the grid; the Cabezos and the Pearl, which the grid does not resolve, kept
    where Tofiño's theodolites put them as dangers with their heads; the Green Island off
    Algeciras an island again in the water of 1786, where the modern port's fill stands."""
    whole = load_chart(WHOLE)
    for fid, low, high in (
        ("gibraltar-road", 5.0, 30.0),
        ("tangier-road", 6.0, 25.0),
        ("ceuta-road", 6.0, 30.0),
        ("algeciras-road", 10.0, 45.0),
    ):
        f = whole.feature(fid)
        assert low < whole.depth_at(f.position) < high, fid
    laja = whole.feature("laja-de-conil")
    assert whole.depth_at(laja.position) < 8.0 and laja.kind == "ledge"
    for fid in ("cabezos", "la-perla", "aceitera"):
        f = whole.feature(fid)
        assert f.kind in ("rock", "ledge") and f.dries_m is not None and f.dries_m < 0.5, fid
    green = whole.feature("isla-verde").position
    assert whole.elevation_at(green) > 5.0  # the isle, land
    inside = Position(36.1275, -5.4395)  # between the isle and the town, the sheet's 2 brazas
    # package 147, step 4 (fault 130): old + 0.3, 3.6 m; now 3.0 m
    assert whole.depth_at(inside) == pytest.approx(2 * 1.6718 - 0.3, abs=0.2)
    assert whole.region_at(inside) == STRAIT and whole.level_at(inside) == 3


# ---------------------------------------------------------------------------
# Package 79b: the Channel's east block, the Wight to Dunkirk
# ---------------------------------------------------------------------------


def test_the_channel_easts_block_passes_its_checks_and_keeps_the_seam_tiles_channel_mids(
    manifest, capsys
):
    """The block's recipe, built and committed: its bounds abut channel-mid's at 1 W; the
    level-2 column that straddles the seam is channel-mid's and is neither written again
    nor listed (the check prints "6 kept"); its harbour patches (Spithead and Poole in
    channel-mid's water, where channel-mid lists no level-3 tile) are its own; every feature
    cites its source; no override, no sheet having been read with its datum."""
    tool = build_tool()
    assert tool.main(["--check", EAST]) == 0
    out = capsys.readouterr().out
    for words in (
        "licences: emodnet_dtm_2024, gebco_2025 (allowed)",
        "ids unique across the manifest's regions: yes",
        "harbour patches with their datum stated: 0 of 0",
        "the fetch box covers the tiles whole: yes",
        "tiles another region lists: 6 kept",
        "passes its checks",
    ):
        assert words in out, words
    features, _ = tool.load_features(EAST)
    assert len(features) >= 130
    assert f"features within the bounds: {len(features)} of {len(features)}" in out
    assert f"sources in the references' form: {len(features)} of {len(features)}" in out
    entry = manifest["regions"][EAST]
    assert entry["bounds"] == {"south": 49.0, "north": 51.5, "west": -1.0, "east": 2.5}
    assert entry["fill_to_chart_datum"] is True and entry["overrides"] == []
    mid = manifest["regions"][MID]
    for level in ("2", "3"):
        theirs = {t["name"] for t in mid["tiles"].get(level, [])}
        ours = {t["name"] for t in entry["tiles"].get(level, [])}
        assert not theirs & ours, level
        for name in ours:
            assert (CHARTS / "tiles" / level / f"{name}.npz").exists(), name
    assert set(entry["harbours"]) == {
        "spithead",
        "poole",
        "downs",
        "dover",
        "le-havre",
        "boulogne",
        "calais",
        "dunkirk",
    }
    assert manifest["charts"][WHOLE]["regions"].index(EAST) == (
        manifest["charts"][WHOLE]["regions"].index(MID) + 1
    )


def test_the_channel_easts_lights_are_those_of_1805_by_norie_and_the_rest_are_dated_later():
    """The brief's item 3: 1805 sees the lights Norie 1805's catechism lists on the block's
    coasts (the North Foreland, the North Sand Head's floating light, the South Foreland's
    two, Dungeness, the Owers' floating light, Cape la Heve's two, Cape Lailly, Dieppe, St
    Valery) and two harbour lights the period's pilots give (Dunkirk's fanal on the Risban,
    the lantern on Boulogne's bank); the Nab (24 September 1812), the Gull and the South
    Sand Head (named first in 1832), Belle Tout (1828), Calais (1818, 1848), Gris Nez
    (1837) and Gravelines (1843) are not lit yet."""
    tool = build_tool()
    features, _ = tool.load_features(EAST)
    whole = load_chart(WHOLE)
    lights = [whole.feature(f["id"]) for f in features if f["kind"] == "light"]
    assert sorted(f.id for f in lights if f.lit_in(1805)) == [
        "ailly-light",
        "boulogne-mast-light",
        "dieppe-light",
        "dungeness-light",
        "dunkirk-risban-light",
        "la-heve-lights",
        "north-foreland-light",
        "north-goodwin-light",
        "owers-light",
        "south-foreland-lower-light",
        "south-foreland-upper-light",
        "st-valery-light",
    ]
    later = {f.id for f in lights if not f.lit_in(1805)}
    assert later == {
        "nab-light",
        "gull-light",
        "south-sand-head-light",
        "belle-tout-light",
        "calais-tour-du-guet-light",
        "calais-light",
        "gris-nez-light",
        "gravelines-light",
    }
    assert whole.feature("nab-light").lit_in(1813) and not whole.feature("nab-light").lit_in(1811)
    # the Goodwin's heads are solid ground under a kilometre each (ChartBlocks.md)
    heads = [
        f
        for f in features
        if f["id"].startswith(("north-goodwin", "goodwin-", "south-goodwin", "south-sand-head"))
    ]
    dangers = [f for f in heads if f["kind"] == "drying"]
    assert len(dangers) == 5 and all(0 < f["extent_m"] < 1000 for f in dangers)


def test_the_depths_in_the_channel_easts_roads_and_its_seam_at_1_w():
    """The block's roads at their pilots' depths within the grid's smoothing: Spithead's ten
    to twelve fathoms, St Helens road's seven, the Downs' seven or eight, the Great Road of
    Havre's ten to fourteen, the road of Dunkirk's within the Brack; each at level 3 in its
    patch; a cable either side of 1 W reads its own region's tile with no step."""
    whole = load_chart(WHOLE)
    for fid, (lo, hi) in {
        "spithead": (15.0, 30.0),
        "st-helens-road": (6.0, 16.0),
        "the-downs": (10.0, 20.0),
        "havre-great-road": (12.0, 30.0),
        "dunkirk-road": (5.0, 16.0),
    }.items():
        f = whole.feature(fid)
        d = whole.depth_at(f.position)
        assert lo < d < hi, (fid, d)
        assert whole.level_at(f.position) == 3, fid
    a, b = Position(50.40, -1.002), Position(50.40, -0.998)
    assert whole.region_at(a) == MID and whole.region_at(b) == EAST
    assert whole.level_at(a) == whole.level_at(b) == 2
    assert abs(whole.depth_at(a) - whole.depth_at(b)) < 1.0


# ---------------------------------------------------------------------------
# Package 79c: the Mediterranean west, two regions by the lead's ruling
# ---------------------------------------------------------------------------

MEDW = "mediterranean-west"  # package 79c
BALEARICS = "balearics"  # package 79c


def test_the_mediterranean_wests_two_regions_pass_their_checks_and_keep_their_seams(
    manifest, capsys
):
    """The block, past the brief's 40 MB in one region (57.5 MB), built as two by the lead's
    ruling: `mediterranean-west` abuts the Strait at 5 W, whose column of three tiles there
    stays the Strait's ("3 kept"); `balearics` abuts it at 0.05 E, the column that meets both
    bounds `mediterranean-west`'s, built first ("14 kept"); every tile written, each region
    under the 40 MB; its harbour patches its own; every feature within its bounds and citing
    its source; no override, no sheet having been read with its datum."""
    tool = build_tool()
    for region, kept, patches in (
        (MEDW, 3, {"malaga", "almeria", "cartagena", "oran"}),
        (BALEARICS, 14, {"palma", "port-mahon", "ivica", "algiers"}),
    ):
        assert tool.main(["--check", region]) == 0
        out = capsys.readouterr().out
        for words in (
            "licences: emodnet_dtm_2024, gebco_2025 (allowed)",
            "ids unique across the manifest's regions: yes",
            "harbour patches with their datum stated: 0 of 0",
            "the fetch box covers the tiles whole: yes",
            f"tiles another region lists: {kept} kept",
            "passes its checks",
        ):
            assert words in out, (region, words)
        features, _ = tool.load_features(region)
        assert len(features) >= 85, region
        assert f"features within the bounds: {len(features)} of {len(features)}" in out
        assert f"sources in the references' form: {len(features)} of {len(features)}" in out
        entry = manifest["regions"][region]
        assert entry["fill_to_chart_datum"] is True and entry["overrides"] == []
        assert set(entry["harbours"]) == patches
        size = 0
        for level in ("2", "3"):
            for t in entry["tiles"].get(level, []):
                path = CHARTS / "tiles" / level / f"{t['name']}.npz"
                assert path.exists(), t["name"]
                size += path.stat().st_size
        assert size < 40e6, (region, size)  # the brief's rule, each region
    medw, bal = manifest["regions"][MEDW], manifest["regions"][BALEARICS]
    assert medw["bounds"] == {"south": 35.0, "north": 40.5, "west": -5.0, "east": 0.05}
    # package 89: the north bound at its tiles' edge, 40.56 N, where the Gulf's begins (it
    # was 40.5, and the strip between answered to no block's tide); no tile moved
    assert bal["bounds"] == {"south": 35.0, "north": 40.56, "west": 0.05, "east": 4.5}
    for other in ("strait", MEDW):
        for level in ("2", "3"):
            theirs = {t["name"] for t in manifest["regions"][other]["tiles"].get(level, [])}
            mine = {t["name"] for t in (bal if other == MEDW else medw)["tiles"].get(level, [])}
            assert not theirs & mine, (other, level)
    regions = manifest["charts"][WHOLE]["regions"]
    assert regions.index(MEDW) == regions.index("strait") + 1
    assert regions.index(BALEARICS) == regions.index(MEDW) + 1


def test_the_mediterranean_wests_lights_of_1805_are_three_and_mahon_has_none():
    """The brief's item 3: 1805 sees what 1805 had. Málaga's mole lantern (Tofiño 1787,
    p. 34), Porto Pí's by Palma, lit every night at the hour of the Ánimas (p. 185; its
    privilege of 1369, Vargas Ponce 1787), and Algiers' mole lantern, lit every night
    (Michelot 1709, 1715): three. No light at Cartagena, Cape de Gata, Alboran, Cape Palos,
    Melilla, Oran or Mahon (Purdy 1840: no regular light-tower in the Balearics but Palma's);
    Mers-el-Kebir's 'linterna' a tower of the castle, its light only planned in 1837."""
    tool = build_tool()
    whole = load_chart(WHOLE)
    lights = []
    for region in (MEDW, BALEARICS):
        features, _ = tool.load_features(region)
        lights += [whole.feature(f["id"]) for f in features if f["kind"] == "light"]
    assert sorted(f.id for f in lights if f.lit_in(1805)) == [
        "algiers-lantern",
        "malaga-mole-light",
        "porto-pi-light",
    ]
    assert whole.feature("mers-el-kebir-linterna").kind == "tower"
    mahon = whole.feature("mahon-outer-road").position
    near_mahon = [f for f in lights if bearing_and_distance(f.position, mahon)[1] < 60_000]
    assert near_mahon == []


def test_the_mediterranean_wests_roads_and_its_seams_at_5_w_and_0_05_e():
    """The block's roads at their pilots' depths within the grid's smoothing, each at level
    3 in its patch: Málaga's eight to twelve brazas, Almería's eight to fifteen, the
    Espalmador grande's five and six, Mers-el-Kebir's sixteen to twenty, Palma's off the
    Lazareto, Port Mahon's south of the arsenal's island seven or eight and at its mouth
    twenty to thirty; a cable either side of 5 W and of 0.05 E reads its own region's tile
    with no step."""
    whole = load_chart(WHOLE)
    for fid, (lo, hi) in {
        "malaga-road": (12.0, 30.0),
        "almeria-road": (10.0, 30.0),
        "espalmador-grande": (6.0, 14.0),
        "mers-el-kebir-road": (10.0, 40.0),
        "palma-road": (5.0, 20.0),
        "mahon-arsenal-anchorage": (11.0, 20.0),
        "mahon-outer-road": (30.0, 55.0),
    }.items():
        f = whole.feature(fid)
        d = whole.depth_at(f.position)
        assert lo < d < hi, (fid, d)
        assert whole.level_at(f.position) == 3, fid
    for lat, lon, west, east in (
        (36.40, -5.0, "strait", MEDW),
        (37.0, 0.05, MEDW, BALEARICS),
    ):
        a, b = Position(lat, lon - 0.002), Position(lat, lon + 0.002)
        assert whole.region_at(a) == west and whole.region_at(b) == east
        assert whole.level_at(a) == whole.level_at(b) == 2
        assert abs(whole.depth_at(a) - whole.depth_at(b)) < 6.0


# ---------------------------------------------------------------------------
# Package 94: the island the grid lacks


def test_an_island_the_grid_lacks_is_ground_and_one_the_grid_holds_is_a_mark():
    """An island whose feature says the grid lacks it (`grid_lacks`, package 94) is ground
    to the keel by its height and within its extent, a hazard on the pilot's and the
    captain's line, and seen as the land it is; an island the grid holds (Belle Isle, its
    `extent_m` the isle's size, nine kilometres) is no ground of the feature's, its land the
    tiles'. Every islet given so carries a height and an extent under a kilometre, as a
    danger's extent is kept, and each of 79c's and 79d's names the grid's water under it."""
    d = {"id": "x", "kind": "island", "name": "the Isle X", "lat_deg": 40.0, "lon_deg": 4.0}
    islet = Feature.from_dict(d | {"height_m": 15, "extent_m": 120, "grid_lacks": True})
    assert islet.is_ground and islet.is_hazard and islet.head_above_datum_m() == 15.0
    assert not islet.covered(5.0) and islet.to_dict()["grid_lacks"] is True
    great = Feature.from_dict(d | {"height_m": 60, "extent_m": 9000})
    assert not great.is_ground and not great.is_hazard and great.head_above_datum_m() is None
    assert "grid_lacks" not in great.to_dict()
    whole = load_chart(WHOLE)
    lacking = [f for f in whole.features.values() if f.grid_lacks]
    assert all(f.kind == "island" for f in lacking)
    assert all(f.height_m and 0 < f.extent_m < 1000 for f in lacking)
    regions = {whole.region_of[f.id] for f in lacking}
    # package 105: the Braccio of Messina's three and Filfla (old: the five regions, 21);
    # package 106a: the West Rock by Clara, north of Lanzarote
    assert regions == {
        MEDW,
        BALEARICS,
        "gulf-of-lion",
        "ligurian-sea",
        "tyrrhenian",
        "sicily",
        "canaries",
    }
    # package 101: the Medas off the Ter and Tabarca off Cape Santa Pola, two more
    # package 105, step 3: Lampion, one more (old: 25); package 106a: the West Rock, one more
    assert len(lacking) == 27
    for f in lacking:
        assert whole.depth_at(f.position) is not None, f.id
        assert whole.danger_under(f.position, 0.0, 30.0, 3.0) is not None, f.id
    belle = whole.feature("belle-isle")
    assert belle.kind == "island" and belle.extent_m == 9000 and not belle.is_ground
    assert not [f for f in whole.dangers_about(belle.position, 30.0) if f.id == "belle-isle"]


# -- package 112, step 1: the layers' order --------------------------------------------


def _layer_tile(path: Path, cells: np.ndarray, south_sec: int = 0, west_sec: int = 0) -> None:
    """A level-1 tile in the corridor's form, its elevation `cells` (NODATA where NaN)."""
    nodata = -32768
    elev = np.where(np.isnan(cells), nodata, np.rint(cells)).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        path,
        elevation=elev,
        level=np.int16(1),
        unit_m=np.float32(1.0),
        cell_sec=np.float32(30.0),
        south_sec=np.int64(south_sec),
        west_sec=np.int64(west_sec),
        nodata=np.int16(nodata),
        dist=np.zeros(cells.shape, dtype=np.uint16),
        min_depth_m=np.float32(float(-np.nanmax(cells))),
        min_blocks_m=np.full((16, 16), np.float32(-np.nanmax(cells))),
        min_block_cells=np.int16(32),
    )


def _layered_manifest(tmp_path: Path, spec: dict, **world) -> dict:
    """A manifest of one region-less chart over three level-1 layers that list one tile
    each, the same tile: the first holds the west third of it, the second the middle and
    the west, the third the whole."""
    name = "0_0"
    thirds = np.full((512, 512), np.nan)
    first, second, third = thirds.copy(), thirds.copy(), thirds.copy()
    first[:, :170] = -10.0
    second[:, :340] = -20.0
    third[:, :] = -30.0
    corridors = {}
    for layer, cells in (("one", first), ("two", second), ("three", third)):
        _layer_tile(tmp_path / "tiles" / "1" / layer / f"{name}.npz", cells)
        corridors[layer] = {
            "level": 1,
            "bounds": {"south": 0.1, "north": 4.0, "west": 0.1, "east": 4.0},
            "folder": f"tiles/1/{layer}",
            "tiles": [{"name": name}],
        }
    levels = load_manifest()["levels"]
    return {
        "levels": levels,
        "regions": {},
        "corridors": corridors,
        "charts": {"sea": {"regions": [], **spec}},
        **world,
    }


def test_the_layers_of_a_level_answer_in_the_charts_order(tmp_path):
    """Package 112, step 1: one ordered list of layers a level. Where two layers list a
    tile, the first answers in it and each later layer fills only the cells the ones
    before it left NODATA (106a's rule for the layer beside the corridor, made the rule
    of every layer); the `layers:` list and 106a's `corridor:` with `corridors_beside:`
    are one form."""
    manifest = _layered_manifest(tmp_path, {"layers": ["two", "one", "three"]})
    chart = Chart("sea", manifest, tmp_path)
    tile = chart.levels[0].tile(0, 0)
    row = tile.elevation[100]
    assert (row[:340] == -20).all() and (row[340:] == -30).all()  # two, then three
    manifest = _layered_manifest(tmp_path, {"layers": ["one", "two", "three"]})
    row = Chart("sea", manifest, tmp_path).levels[0].tile(0, 0).elevation[100]
    assert (row[:170] == -10).all() and (row[170:340] == -20).all() and (row[340:] == -30).all()
    old = _layered_manifest(tmp_path, {"corridor": "one", "corridors_beside": ["two", "three"]})
    old_chart = Chart("sea", old, tmp_path)
    assert np.array_equal(old_chart.levels[0].tile(0, 0).elevation[100], row)
    assert [c["folder"] for c in old_chart.layers] == [
        "tiles/1/one",
        "tiles/1/two",
        "tiles/1/three",
    ]
    assert old_chart.corridor is old_chart.layers[0]
    both = _layered_manifest(tmp_path, {"layers": ["one"], "corridor": "two"})
    with pytest.raises(C.ChartError, match="names its layers twice"):
        Chart("sea", both, tmp_path)
    missing = _layered_manifest(tmp_path, {"layers": ["one", "four"]})
    with pytest.raises(C.ChartError, match="the layer 'four'"):
        Chart("sea", missing, tmp_path)


def test_the_world_lies_under_a_named_chart_and_never_under_a_chart_of_one_region(tmp_path):
    """Package 112, step 1 (the chart session's ruling on step 0): the world's level 0
    lies under a chart of the manifest's `charts:`, where no layer answers, and never
    under a chart of one region: a checkpoint's reload of a Channel save takes the chart
    of `channel-west` alone (`core/replay.py`), and it answers exactly as it did whatever
    the world's tiles on the disk."""
    # the chart's own data as it lies, and a world of one synthetic tile in the test's own
    # folder, which the manifest's `world:` entry names by its absolute folder (no copy of
    # the chart and no link: a link wants a privilege on Windows, WinError 1314)
    manifest = load_manifest()
    root = CHARTS
    # a world tile over the water south of channel-west's tiles (47.70 N 6 W)
    span = 150 * 512
    s = -90 * 3600 + ((47 + 90) * 3600 // span) * span
    w = -180 * 3600 + ((-7 + 180) * 3600 // span) * span
    folder = tmp_path / "world"
    path = folder / f"{s}_{w}.npz"
    folder.mkdir()
    np.savez(
        path,
        elevation=np.full((512, 512), -70, dtype=np.int16),
        level=np.int16(0),
        unit_m=np.float32(2.0),
        cell_sec=np.float32(150.0),
        south_sec=np.int64(s),
        west_sec=np.int64(w),
        nodata=np.int16(-32768),
        min_depth_m=np.float32(140.0),
    )
    manifest = dict(manifest)
    manifest["world"] = dict(manifest["world"], folder=str(folder), tiles=[{"name": f"{s}_{w}"}])
    south = Position(47.70, -6.0)
    alone = Chart("channel-west", manifest, root)
    assert [lv.level for lv in alone.levels] == [3, 2]
    assert alone.depth_at(south) is None
    whole = Chart(WHOLE, manifest, root)
    assert [lv.level for lv in whole.levels] == [3, 2, 1, 0]
    assert whole.level_at(south) == 1  # the corridor answers before the world
    assert whole.level_at(Position(57.0, -6.0)) == 0  # beyond every layer, the world
    assert whole.depth_at(Position(57.0, -6.0)) == 140.0  # the synthetic tile's, read


# -- the chart session's tracks step: the least depth along a line ---------------------


# the level-3 tile of the global grid holding 0.01 N 0.01 E (tiles of 512 cells of half a
# second, counted from 90 S and 180 W), its south and west edges in seconds
HARBOUR_SOUTH_SEC = -90 * 3600 + int((90.01 * 3600 / 0.5) // 512) * 256
HARBOUR_WEST_SEC = -180 * 3600 + int((180.01 * 3600 / 0.5) // 512) * 256
L3 = 0.5 / 3600.0  # a level-3 cell in degrees
L2 = 3.0 / 3600.0  # a level-2 cell


def _made_tile(folder: Path, level: int, south_sec: int, west_sec: int, depth_m) -> str:
    """A tile of `level` with its south-west corner at (south_sec, west_sec), its cells the
    depths `depth_m` (512 by 512, metres at the datum, negative where it dries)."""
    cell = 0.5 if level == 3 else 3.0
    name = f"{south_sec}_{west_sec}"
    elev = np.rint(-np.asarray(depth_m, dtype=float) * 10.0).astype(np.int16)
    folder.mkdir(parents=True, exist_ok=True)
    np.savez(
        folder / f"{name}.npz",
        elevation=elev,
        level=np.int16(level),
        unit_m=np.float32(0.1),
        cell_sec=np.float32(cell),
        south_sec=np.int64(south_sec),
        west_sec=np.int64(west_sec),
        nodata=np.int16(-32768),
        dist=np.zeros(elev.shape, dtype=np.uint16),
        min_depth_m=np.float32(float(np.min(depth_m))),
    )
    return name


def _made_chart(tmp_path: Path, tiles: list[tuple[int, int, int, Any]]) -> Chart:
    """A made chart of the given tiles (level, south_sec, west_sec, depths), each its own
    layer, finest first, under one region-less chart by the equator."""
    corridors, layers = {}, []
    for k, (level, south, west, depth) in enumerate(tiles):
        layer = f"made-{k}"
        name = _made_tile(tmp_path / "tiles" / str(level) / layer, level, south, west, depth)
        span = (0.5 if level == 3 else 3.0) * 512 / 3600.0
        corridors[layer] = {
            "level": level,
            "bounds": {
                "south": south / 3600.0 + 1e-4,
                "north": south / 3600.0 + span - 1e-4,
                "west": west / 3600.0 + 1e-4,
                "east": west / 3600.0 + span - 1e-4,
            },
            "folder": f"tiles/{level}/{layer}",
            "tiles": [{"name": name}],
        }
        layers.append(layer)
    manifest = {
        "levels": load_manifest()["levels"],
        "regions": {},
        "corridors": corridors,
        "charts": {"sea": {"regions": [], "layers": layers}},
    }
    return Chart("sea", manifest, tmp_path)


def _brute_least(chart: Chart, a: Position, b: Position, step_m: float) -> float:
    """The least of the chart's surface read every `step_m` along the straight line in
    degrees from `a` to `b` (the reader's own chord for a line this short)."""
    _, dist = bearing_and_distance(a, b)
    n = max(1, int(math.ceil(dist / step_m)))
    best = math.inf
    for k in range(n + 1):
        t = k / n
        d = chart.depth_at(
            Position(
                a.lat_deg + (b.lat_deg - a.lat_deg) * t, a.lon_deg + (b.lon_deg - a.lon_deg) * t
            )
        )
        if d is not None:
            best = min(best, d)
    return best


def _lines_by(rng, centre: Position, cell_deg: float, n: int, half_m: float, off_cells: float):
    """`n` random straight lines of 2 x `half_m` at any bearing, passing within
    `off_cells` of a cell of `cell_deg` from `centre`."""
    out = []
    for _ in range(n):
        bearing = rng.uniform(0.0, 360.0)
        off = rng.uniform(-off_cells, off_cells) * cell_deg
        side = rng.uniform(-off_cells, off_cells) * cell_deg
        mid = Position(centre.lat_deg + off, centre.lon_deg + side)
        out.append((destination(mid, bearing, -half_m), destination(mid, bearing, half_m)))
    return out


def _assert_exact(chart: Chart, lines, step_m: float = 0.01, tol_m: float = 0.015) -> None:
    for a, b in lines:
        got = chart.least_depth_along(a, b)
        assert got is not None
        brute = _brute_least(chart, a, b, step_m)
        # the true least is at or under every reading, and a reading every centimetre
        # comes within a slope's centimetre of it
        assert got[0] <= brute + 1e-6, (a, b, got[0], brute)
        assert brute - got[0] <= tol_m, (a, b, got[0], brute)


def test_a_lines_least_depth_is_the_true_least_by_a_lone_cell_whatever_its_height(tmp_path):
    """The lead's ruling of 2026-11-14, 11:00 (the reader's finding: 13 of 750 random lines by
    a lone cell read three metres and more where the truth is under three, a half cell's
    step and an 8 m margin): `Chart.least_depth_along` is the true least of the chart's own
    surface along a line, with no step. A level-3 grid 30 m deep with one cell standing at
    2, 0, -3, -6 or -10 m; random lines at any bearing within 0.8 of a cell of its centre,
    each read against the same surface every centimetre (old: a reading every half cell and
    again every 2 m under 8 m)."""
    rng = np.random.default_rng(7)
    for k, head in enumerate((2.0, 0.0, -3.0, -6.0, -10.0)):
        depth = np.full((512, 512), 30.0)
        depth[256, 300] = head
        chart = _made_chart(tmp_path / str(k), [(3, HARBOUR_SOUTH_SEC, HARBOUR_WEST_SEC, depth)])
        centre = Position(
            HARBOUR_SOUTH_SEC / 3600.0 + 256.5 * L3, HARBOUR_WEST_SEC / 3600.0 + 300.5 * L3
        )
        _assert_exact(chart, _lines_by(rng, centre, L3, 30, 20.0, 0.8))
        # through the centre the least is the head itself, a centimetre's rounding aside
        a, b = destination(centre, 128.0, -30.0), destination(centre, 128.0, 30.0)
        assert chart.least_depth_along(a, b)[0] <= head + 0.05


def test_a_lines_least_depth_is_the_true_least_over_a_ridge_and_across_edges(tmp_path):
    """The same rule over a ridge of cells crossed at a slant, across the edge between two
    tiles of one level (a shoal by the seam), and across a level's edge, where a harbour
    patch ends and the region's coarser cells answer (each lookup falls to the level that
    answers there, and the line's least is the least of all its pieces)."""
    rng = np.random.default_rng(11)
    ridge = np.full((512, 512), 25.0)
    ridge[250, 280:330] = 1.5
    chart = _made_chart(tmp_path / "ridge", [(3, HARBOUR_SOUTH_SEC, HARBOUR_WEST_SEC, ridge)])
    centre = Position(HARBOUR_SOUTH_SEC / 3600.0 + 250.5 * L3, HARBOUR_WEST_SEC / 3600.0 + 305 * L3)
    _assert_exact(chart, _lines_by(rng, centre, L3, 30, 25.0, 3.0))
    # two tiles side by side, the east one shoaler, a head on its first column
    west_tile = np.full((512, 512), 30.0)
    east_tile = np.full((512, 512), 18.0)
    east_tile[200, 0] = 0.5
    span = 256  # a level-3 tile's span in seconds
    chart = _made_chart(
        tmp_path / "seam",
        [
            (3, HARBOUR_SOUTH_SEC, HARBOUR_WEST_SEC, west_tile),
            (3, HARBOUR_SOUTH_SEC, HARBOUR_WEST_SEC + span, east_tile),
        ],
    )
    seam = Position(HARBOUR_SOUTH_SEC / 3600.0 + 200.5 * L3, (HARBOUR_WEST_SEC + span) / 3600.0)
    _assert_exact(chart, _lines_by(rng, seam, L3, 30, 25.0, 1.5))
    # a level-3 patch over a level-2 region 12 m deep with a head of its own just east of
    # the patch, lines from the patch out over the region's cells
    patch = np.full((512, 512), 20.0)
    edge_lon = (HARBOUR_WEST_SEC + span) / 3600.0
    head_lat = HARBOUR_SOUTH_SEC / 3600.0 + 100 * L3
    # the level-2 tile holding the patch's east edge at the head's latitude
    s2 = -90 * 3600 + int(((head_lat + 90.0) * 3600 / 3.0) // 512) * 1536
    w2 = -180 * 3600 + int(((edge_lon + 180.0) * 3600 / 3.0) // 512) * 1536
    region = np.full((512, 512), 12.0)
    row = int((head_lat - s2 / 3600.0) / L2)
    col = int((edge_lon - w2 / 3600.0) / L2) + 1
    region[row, col] = 1.0
    chart = _made_chart(
        tmp_path / "level",
        [(3, HARBOUR_SOUTH_SEC, HARBOUR_WEST_SEC, patch), (2, s2, w2, region)],
    )
    head = Position(s2 / 3600.0 + (row + 0.5) * L2, w2 / 3600.0 + (col + 0.5) * L2)
    assert chart.level_at(destination(head, 270.0, 200.0)) == 3 and chart.level_at(head) == 2
    _assert_exact(chart, _lines_by(rng, head, L2, 20, 200.0, 0.8), step_m=0.05, tol_m=0.02)


def test_setubals_shoal_is_read_at_its_true_least(whole):
    """The case that showed a half cell's step too coarse (the chart session's measure of
    the pilot's readers, 2026-11-14): Setúbal's way in, the leg from 38 26.02 N 9 04.46 W to
    38 25.97 N 9 03.72 W over level 2's cells of 92.6 m, falls in a V to its least some 561 m
    along, between a reading every half cell (36 m: 3.36 and 3.66 m) and a cable's (1.72 m).
    The true least is 1.13 m, at or under a reading every 2 cm."""
    from freesail.world.geo import parse_position

    a = parse_position("38 26.02 N 9 04.46 W")
    b = parse_position("38 25.97 N 9 03.72 W")
    least, where = whole.least_depth_along(a, b)
    assert 1.10 < least < 1.16, least
    # read every 2 cm about the V along the reader's own chord (the line straight in degrees
    # from `a` to `b`, which a leg this short is)
    _, dist = bearing_and_distance(a, b)

    def on(t: float) -> Position:
        return Position(
            a.lat_deg + (b.lat_deg - a.lat_deg) * t, a.lon_deg + (b.lon_deg - a.lon_deg) * t
        )

    s, e = on(540.0 / dist), on(580.0 / dist)
    assert least <= _brute_least(whole, s, e, 0.02) + 1e-6
    assert 38.43 < where.lat_deg < 38.44 and -9.07 < where.lon_deg < -9.06


def test_a_line_clipping_a_finer_tiles_corner_reads_its_rock(tmp_path):
    """The reader's item 2 (2026-11-14, 11:00): a line that clips a finer tile's corner for a
    short stretch is read by that tile there (old: the step of one level chosen for the whole
    line by sampling every quarter of a tile's span, so a 1,729 m line over a level-3 tile for
    785 m read 14.0 m over a two-cell rock drying to nothing). A level-3 tile with a rock of
    two cells by its north-east corner, over a level-2 region 20 m deep; lines across the
    corner at several slants against a reading every 5 cm."""
    rng = np.random.default_rng(3)
    patch = np.full((512, 512), 20.0)
    patch[508, 508:510] = -0.5  # two cells drying half a metre, four cells from the corner
    corner = Position(HARBOUR_SOUTH_SEC / 3600.0 + 512 * L3, HARBOUR_WEST_SEC / 3600.0 + 512 * L3)
    s2 = -90 * 3600 + int(((corner.lat_deg + 90.0) * 3600 / 3.0) // 512) * 1536
    w2 = -180 * 3600 + int(((corner.lon_deg + 180.0) * 3600 / 3.0) // 512) * 1536
    region = np.full((512, 512), 20.0)
    chart = _made_chart(
        tmp_path, [(3, HARBOUR_SOUTH_SEC, HARBOUR_WEST_SEC, patch), (2, s2, w2, region)]
    )
    rock = Position(HARBOUR_SOUTH_SEC / 3600.0 + 508.5 * L3, HARBOUR_WEST_SEC / 3600.0 + 509 * L3)
    assert chart.level_at(rock) == 3 and chart.level_at(destination(corner, 45.0, 300.0)) == 2
    for bearing in (100.0, 135.0, 170.0, 300.0):
        a, b = destination(rock, bearing, -900.0), destination(rock, bearing, 830.0)
        least = chart.least_depth_along(a, b)
        assert least is not None and least[0] < 0.0, (bearing, least)
    _assert_exact(chart, _lines_by(rng, rock, L3, 20, 400.0, 0.8), step_m=0.05, tol_m=0.05)


def test_the_first_place_under_a_draught_is_found_where_the_surface_first_falls_under_it(
    tmp_path,
):
    """The line's second answer (the lead's ruling of 2026-11-14, 11:05): `Chart.first_under`
    gives the first place along the line where the chart's surface is under a draught, by the
    first root of each piece's quadratic in order; against a reading every 5 mm along random
    lines by a lone cell, within a centimetre of the first reading under it."""
    rng = np.random.default_rng(5)
    depth = np.full((512, 512), 30.0)
    depth[256, 300] = 1.0
    chart = _made_chart(tmp_path, [(3, HARBOUR_SOUTH_SEC, HARBOUR_WEST_SEC, depth)])
    centre = Position(
        HARBOUR_SOUTH_SEC / 3600.0 + 256.5 * L3, HARBOUR_WEST_SEC / 3600.0 + 300.5 * L3
    )
    found = 0
    for a, b in _lines_by(rng, centre, L3, 30, 20.0, 0.6):
        _, dist = bearing_and_distance(a, b)
        got = chart.first_under(a, b, 12.0)
        n = int(dist / 0.005)
        first = None
        for k in range(n + 1):
            t = k / n
            d = chart.depth_at(
                Position(
                    a.lat_deg + (b.lat_deg - a.lat_deg) * t,
                    a.lon_deg + (b.lon_deg - a.lon_deg) * t,
                )
            )
            if d is not None and d < 12.0:
                first = dist * t
                break
        if first is None:
            assert got is None or got[1] >= 11.99
            continue
        found += 1
        assert got is not None and abs(got[0] - first) < 0.01, (got, first)
        assert got[1] <= 12.0 + 1e-6
    assert found >= 10
    assert (
        chart.first_under(
            Position(centre.lat_deg + 0.01, centre.lon_deg),
            Position(centre.lat_deg + 0.011, centre.lon_deg),
            12.0,
        )
        is None
    )


def test_every_port_legs_least_is_at_or_under_a_reading_every_metre(whole):
    """The exact least on every leg of every port's tracks (under 20 km), against a reading
    every metre along the great circle: at or under it, within a centimetre over (the reading
    every metre a point of the same surface; the chord's line straight in degrees, at 500 m,
    differs from the great circle by millimetres)."""
    from freesail.world.ports import load_port, port_files

    over = []
    for pid, path in sorted(port_files().items()):
        port = load_port(path, whole)
        tracks = port.tracks or {}
        for name, seq in tracks.items():
            marks = []
            for words in seq:
                f = whole.feature(str(words))
                if f is not None:
                    marks.append(f.position)
                else:
                    try:
                        from freesail.world.geo import parse_position

                        marks.append(parse_position(str(words)))
                    except ValueError:
                        continue
            for a, b in zip(marks, marks[1:], strict=False):
                bearing, dist = bearing_and_distance(a, b)
                if dist > 20_000.0 or dist < 1.0:
                    continue
                got = whole.least_depth_along(a, b)
                reads = [
                    whole.depth_at(destination(a, bearing, float(k))) for k in range(int(dist) + 1)
                ]
                reads = [d for d in reads if d is not None]
                if got is None or not reads:
                    continue
                if got[0] > min(reads) + 0.01:
                    over.append((pid, name, round(got[0], 3), round(min(reads), 3)))
    assert not over, over


def test_truth_7_1005_every_block_raises_gebcos_fill_and_fault_149s_start_dries():
    """Package 147, step 4 (fault 149; the lead's ruling of 2026-12-18, 23:07): channel-west
    read GEBCO's fill under a hole in EMODnet at mean sea level, unraised, as water at the
    chart's datum: the brig of fault 149 was put on 4.6 m off Roscoff, 0.3 miles from the
    road's mark, where the ground dries, and grounded at once. Every block now raises the
    fill to the datum by the world's mean level; that start dries, the road of Bas beside it
    keeps its sheet's water (a patch, not the fill), and the hole's neighbours that EMODnet
    sounds are as they were."""
    tool = build_tool()
    assert all(r.get("fill_to_chart_datum") is True for r in tool.REGIONS.values())
    whole = load_chart(WHOLE)
    start = Position(48 + 43.854 / 60, -(4 + 1.116 / 60))  # the brig's start (old: 4.6 m)
    assert whole.elevation_at(start) > 0.0  # dries at the datum
    road = Position(48.7356, -4.0160)  # batz-road, the patch's three brasses
    assert whole.depth_at(road) == pytest.approx(3 * 1.624 - 1.3, abs=0.05)
    aground = Position(48 + 43.859 / 60, -(4 + 1.221 / 60))  # EMODnet's own cell, 0.4 m
    assert whole.depth_at(aground) == pytest.approx(0.4, abs=0.15)


def test_truth_7_1122_every_regions_index_is_its_features_files_own(manifest):
    """The chart finds a mark by place through each region's index (`Chart.nearby`: what lies about
    a ship, the lead's words for the ground), and by name without it. A build writes the index; a
    features file changed without a build leaves it behind, and then the mark answers to its name
    and is not there: thirteen outer roads stood so for a day (carried fault 369). So every index
    is held to its file by the tool's own `build_index`, and the manifest's count of the features,
    and of each kind, with it."""
    tool = build_tool()
    regions = {k: v for k, v in manifest["regions"].items() if v.get("features")}
    assert len(regions) > 20
    for region, entry in regions.items():
        written = yaml.safe_load((CHARTS / entry["features"]).read_text(encoding="utf-8"))
        features = written["features"]
        index = json.loads((CHARTS / entry["index"]).read_text(encoding="utf-8"))
        assert index == tool.build_index(features), (region, "write the index again")
        kinds: dict[str, int] = {}
        for f in features:
            kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
        assert entry["feature_count"] == len(features), (region, len(features))
        assert entry["features_by_kind"] == kinds, region


def test_truth_7_1124_a_roads_sentence_gives_the_depth_of_its_own_figure(manifest):
    """Where the sentence that a road says to the player gives its depth in words, one of the depths
    is the road's own figure, within half a fathom: brazas and brasses by their length. A captain
    lets go by the figure and a player reads the words; ten roads of 277 had the one and the other
    apart ("nine fathoms and more" for 12, "twenty brazas" for 14). A road whose sentence gives no
    depth is passed over, and they are counted."""
    ones = "one two three four five six seven eight nine".split()
    number = {w: i + 1 for i, w in enumerate(ones)}
    teens = "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen"
    number |= {w: i + 10 for i, w in enumerate(teens.split())}
    for i, ten in enumerate("twenty thirty forty fifty sixty".split()):
        number[ten] = 10 * (i + 2)
        number |= {f"{ten}-{w}": 10 * (i + 2) + k + 1 for k, w in enumerate(ones)}
    parts = {"and a half": 0.5, "and a quarter": 0.25, "and three quarters": 0.75}
    fathoms = {"fathom": 1.0, "braza": 1.6718 / 1.8288, "brasse": 1.624 / 1.8288, "passa": 1.0}
    word = "|".join(sorted(number, key=len, reverse=True))
    one = rf"({word})(?: ({'|'.join(parts)}))?"
    said = re.compile(
        rf"\b{one}(?:,? (?:to|or|and) {one})?(?:,? (?:to|or|and) {one})? ({'|'.join(fathoms)})s?\b",
        re.IGNORECASE,
    )
    held, silent, apart = 0, 0, []
    for entry in manifest["regions"].values():
        if not entry.get("features"):
            continue
        written = yaml.safe_load((CHARTS / entry["features"]).read_text(encoding="utf-8"))
        for f in written["features"]:
            if f["kind"] not in ("anchorage", "road") or f.get("depth_fathoms") is None:
                continue
            spans = []
            for m in said.finditer(f["says"]):
                *g, unit = m.groups()
                least = [
                    (number[g[i].lower()] + parts.get((g[i + 1] or "").lower(), 0.0))
                    * fathoms[unit.lower()]
                    for i in (0, 2, 4)
                    if g[i]
                ]
                spans.append((min(least), max(least)))
            if not spans:
                silent += 1
                continue
            held += 1
            own = float(f["depth_fathoms"])
            if not any(low - 0.5 <= own <= high + 0.5 for low, high in spans):
                apart.append((f["id"], own, f["says"]))
    assert not apart
    assert held >= 277 and silent <= 56, (held, silent)


def test_truth_7_1125_a_marks_ground_is_a_ground_or_is_not_given(manifest):
    """The lead brings up a mark's `bottom:` for three miles about it, and a captain says it of his
    berth: "on unstated; the best berth in 7 or 8 brazas". Ten marks said there that their pilot
    gives no ground. A mark whose pilots give none gives none, and the lead answers by the depth.
    So each names a ground that an anchor's holding is reckoned by (`GROUND_HOLDING`), or chalk;
    or says how it is, good, clean or rough; or that none is found at the depth it gives."""
    from freesail.physics.anchor import GROUND_HOLDING

    said = [k for k, _ in GROUND_HOLDING] + ["chalk", "good", "excellent", "clean", "rough"]
    said += ["no ground at", "no soundings"]
    grounds = {}
    for entry in manifest["regions"].values():
        if entry.get("features"):
            written = yaml.safe_load((CHARTS / entry["features"]).read_text(encoding="utf-8"))
            grounds |= {f["id"]: str(f["bottom"]) for f in written["features"] if "bottom" in f}
    assert len(grounds) > 350
    assert not {k: v for k, v in grounds.items() if "stated" in v.lower()}
    assert not {k: v for k, v in grounds.items() if not any(w in v.lower() for w in said)}
