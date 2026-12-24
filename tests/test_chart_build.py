"""One small region built from end to end by the tools, from made grids (package 147, step 2b-ii;
the second reading of its tools). The rules are tested one by one in `test_chart_tools.py`, and how
`build_region`, `_build_level` and `marks_ground.derive` call them was tested by nothing: of twenty
breakages there, seventeen passed.

- 7-1088: a region with a sheet's patch, a river cut as a way over sea and land, its banks, the
  land model's ground at both levels, GEBCO's fill raised, two harbours sharing a tile and a third
  that is another region's: every cell, at both levels, is what the made sources give it, and every
  record is its file's.
- 7-1089: the ground derived from that region built without it: a body with the water it shuts in,
  an islet outside every harbour, an outline, a shore that keeps off the sheet's patch, and the
  river's bed; and each of the tool's stops.
- 7-1108: the same region under the harbours' rule (`coarse_of_harbours`, step 0): where the rule
  stands in the build. Of three breakages there none was found before (the harbours' report,
  docs/design/Report-Package147-Harbours.md).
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

from freesail.world.chart import Tile

ROOT = Path(__file__).resolve().parents[1]
FATHOM, BRASSE, LOW_WATER = 1.8288, 1.624, 0.8
SEA, FILL, MEAN_LEVEL, HIGHEST_TIDE = -10.0, 3.0, 2.5, 6.0
FLOOR = HIGHEST_TIDE + 0.1  # where the marks' ground stands

# a level-2 tile off Plymouth, on the tiles' grid (seconds), and four level-3 tiles abreast in it:
# the harbour `a-haven` holds the first, `a-river` the first and the second, `their-road` the fourth
S2, W2 = 179808, -15168
S3, W3 = S2 + 256, W2 + 256
KM = 30.87 / 1000  # a second of latitude
NS = 0.5 * 30.87  # a level-3 cell, metres north and south

# the river's line runs along the middle of level-3 row 100, from column 300 of the first tile to
# column 400 of the second, whose eastern half EMODnet has not: the land there is GEBCO's
RIVER_ROW, RIVER_COLS, LAND_COL = 100, (300, 912), 700
SOUNDED = {300: 2.0, 500: 4.0, 912: 1.0}  # brasses, by the column


TOOLS = ("build_charts", "build_heights", "marks_ground", "build_coast")


def _tools_apart(monkeypatch) -> dict:
    """The tools loaded for this test alone, each holding the others so loaded: another test file
    loads a copy of its own, and a tool that held that one would write to the repository's own
    charts."""
    monkeypatch.syspath_prepend(str(ROOT / "tools"))
    for name in TOOLS:
        monkeypatch.delitem(sys.modules, name, raising=False)
    got = {name: importlib.import_module(name) for name in TOOLS}
    held = [getattr(m, k, None) for m in got.values() for k in ("bc", "build_charts")]
    assert {id(m) for m in held if m is not None} == {id(got["build_charts"])}
    return got


def _lat(row: float) -> float:
    return (S3 + (row + 0.5) * 0.5) / 3600


def _lon(col: float) -> float:
    return (W3 + (col + 0.5) * 0.5) / 3600


def _box(rows: tuple[int, int], cols: tuple[int, int]) -> list[list[float]]:
    """The corners of level-3 rows and columns, the last not in it."""
    (r0, r1), (c0, c1) = rows, cols
    corners = ((r0, c0), (r0, c1), (r1, c1), (r1, c0))
    return [[_lat(r - 0.5), _lon(c - 0.5)] for r, c in corners]


SHEET = {
    "sheet": "a made sheet",
    "source": "Made 1805, p. 1",
    "units": "fathoms",
    "datum": "low water of springs",
    "datum_above_chart_datum_m": LOW_WATER,
    "datum_above_sure": "JUDGEMENT",
    "patches": [
        {"name": "a road", "kind": "depth", "depth": 3, "polygon": _box((200, 300), (100, 200))},
        {
            "name": "a flat",
            "kind": "drying",
            "drying_height": 0.2 / FATHOM,
            "polygon": _box((350, 361), (60, 101)),
        },
    ],
    "ways": [
        {
            "id": "a-river",
            "name": "a river",
            "units": "brasses",
            "width_m": 40,
            "line": [[_lat(RIVER_ROW), _lon(c), d] for c, d in SOUNDED.items()],
        }
    ],
}
FEATURES = [
    {
        "id": "a-head",
        "kind": "headland",
        "name": "the Head",
        "lat_deg": _lat(330),
        "lon_deg": _lon(80),
        "source": "Made 1805, p. 2",
        "says": "The Head.",
    }
]


def _hills(lat_sec: np.ndarray, lon_sec: np.ndarray) -> np.ndarray:
    """The made land model, metres over the mean sea: under water but for its hills."""
    row = (lat_sec - S3) / 0.5 - 0.5
    col = (lon_sec - W3) / 0.5 - 0.5
    out = np.full(row.shape, -5.0)

    def rise(rows, cols, height=30.0):
        eps = 0.25
        inside = (row > rows[0] - eps) & (row < rows[1] - 1 + eps)
        out[inside & (col > cols[0] - eps) & (col < cols[1] - 1 + eps)] = height

    rise((320, 361), (60, 101))  # the Head, over the flat too
    rise((340, 343), (80, 83), -5.0)  # and a pool within it
    rise((420, 471), (300, 351))  # a hill no mark names
    rise((230, 271), (130, 171))  # a hill under the sheet's road
    rise((0, 512), (LAND_COL, 1024), 20.0)  # the land the river runs into
    rise((97, 104), (LAND_COL, 1024), -5.0)  # the river
    rise((110, 113), (760, 800), -5.0)  # a pond beside it
    # an islet far to the north, four level-2 cells by four: rows 300 to 303, columns 400 to 403
    lo_lat, lo_lon = S2 + 300 * 3.0, W2 + 400 * 3.0
    islet = (lat_sec > lo_lat) & (lat_sec < lo_lat + 12) & (lon_sec > lo_lon)
    out[islet & (lon_sec < lo_lon + 12)] = 30.0
    return out


@pytest.fixture
def made(tmp_path, monkeypatch):
    """The made region's files and sources; what it gives builds the region and writes its
    manifest, beside another region that lists the fourth tile."""
    tools = _tools_apart(monkeypatch)
    bc, bh, mg = (tools[n] for n in ("build_charts", "build_heights", "marks_ground"))
    lat, lon = S2 / 3600, W2 / 3600

    def grid(value: float) -> object:
        return bc.Grid(lat - 0.5, lon - 0.5, 0.01, np.full((150, 150), value, dtype=np.float32))

    # EMODnet has nothing east of the land's edge, but for the sea again north of the harbours
    cell = 1 / 3600
    known = np.full((1800, 3000), SEA, dtype=np.float32)
    known[:700, 1500:] = np.nan
    emod = bc.Grid(lat - 72 * cell, _lon(LAND_COL - 0.5) - 1500 * cell, cell, known)
    shoal = bc.Grid(emod.south, emod.west, cell, np.where(np.isnan(known), known, -9.0))

    (tmp_path / "gebco").mkdir()
    with zipfile.ZipFile(tmp_path / "gebco.zip", "w") as z:
        z.writestr("made.asc", "made")
    fetched = SimpleNamespace(path=tmp_path / "gebco.zip")
    monkeypatch.setattr(bc, "fetch_gebco_extract", lambda *a: fetched)
    monkeypatch.setattr(bc, "fetch_emodnet", lambda *a: fetched)
    monkeypatch.setattr(bc, "read_esri_ascii", lambda path: grid(FILL))
    monkeypatch.setattr(bc, "emodnet_grid", lambda p, f: emod if f == "elevation" else shoal)
    monkeypatch.setattr(bc, "mean_level_grid", lambda box, eleven_only=False: grid(MEAN_LEVEL))
    monkeypatch.setattr(bh, "highest_tide_grid", lambda box: grid(HIGHEST_TIDE))
    monkeypatch.setattr(mg, "model_over", lambda recs, cache, manifest, level=3: "the made model")
    model = SimpleNamespace(sample=_hills)
    monkeypatch.setattr(bh, "build_ground", lambda m, box, works: (model, None))

    def harbour(first: int, last: int) -> dict[str, float]:
        west, east = (W3 + 256 * first + 20) / 3600, (W3 + 256 * last + 236) / 3600
        return {"south": (S3 + 20) / 3600, "north": (S3 + 236) / 3600, "west": west, "east": east}

    recipe = {
        "title": "A made region",
        "bounds": {
            "south": lat + 0.01,
            "north": lat + 0.42,
            "west": lon + 0.01,
            "east": lon + 0.42,
        },
        "fetch": {"south": lat - 0.4, "north": lat + 0.8, "west": lon - 0.4, "east": lon + 0.8},
        "harbours": {
            "a-haven": harbour(0, 0),
            "a-river": harbour(0, 1),
            "their-road": harbour(3, 3),
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        "fill_to_chart_datum": True,
    }
    monkeypatch.setitem(bc.REGIONS, "made", recipe)
    charts = tmp_path / "charts"
    monkeypatch.setattr(bc, "CHARTS_DIR", charts)
    for folder in ("overrides/made", "features", "ground"):
        (charts / folder).mkdir(parents=True)
    write = lambda path, doc: (charts / path).write_text(  # noqa: E731
        yaml.safe_dump(doc, sort_keys=False), encoding="utf-8"
    )
    write("overrides/made/a-river.yaml", SHEET)
    write("features/made.yaml", {"features": FEATURES})
    their_tile = {"name": bc.tile_name(S3, W3 + 768), "south_sec": S3, "west_sec": W3 + 768}
    theirs = {"tiles": {"3": [their_tile | {"harbour": "their-road"}]}}

    def build(no_ground: bool = False) -> dict:
        write("manifest.yaml", {"regions": {"theirs": theirs}})
        b = bc.Build(tmp_path, True, [])
        b.no_ground = no_ground
        out = b.build_region("made")
        write("manifest.yaml", {"regions": {"theirs": theirs, "made": out}})
        return out

    return SimpleNamespace(bc=bc, bh=bh, mg=mg, charts=charts, write=write, build=build)


def _tile(charts: Path, level: int, south: int, west: int) -> np.ndarray:
    tile = Tile.load(charts / "tiles" / str(level) / f"{south}_{west}.npz")
    return tile.elevation * float(tile.unit_m)


def _runs(level: int, rows: range, cols: range) -> list[list[int]]:
    """Level-3 rows and columns from the first harbour's corner; level-2 ones from its tile's."""
    south, west, cell = (S3, W3, 0.5) if level == 3 else (S2, W2, 3.0)
    row0, col0 = round((south + 90 * 3600) / cell), round((west + 180 * 3600) / cell)
    return [[row0 + r, col0 + cols[0], col0 + cols[-1]] for r in rows]


def _river_bed() -> np.ndarray:
    """The river's own bed over the first two tiles, by the made model: all the sea within 400 m
    of its line and abreast of it, and between its banks on the land."""
    bed = np.zeros((512, 1024), dtype=bool)
    reach = int(400.0 / NS)
    bed[RIVER_ROW - reach : RIVER_ROW + reach + 1, RIVER_COLS[0] : LAND_COL] = True
    bed[97:104, LAND_COL : RIVER_COLS[1] + 1] = True
    return bed


def _sounded(cols: np.ndarray) -> np.ndarray:
    """The river's ground by column: the sounding nearest along it, brought to the datum."""
    at = np.array(list(SOUNDED))
    nearest = np.abs(cols[:, None] - at[None, :]).argmin(axis=1)
    return LOW_WATER - np.array(list(SOUNDED.values()))[nearest] * BRASSE


def _as_built() -> tuple[np.ndarray, np.ndarray]:
    """The first two level-3 tiles as the sources give them, but for the marks' ground: (the ground,
    the cells to be read: not those on a sounding's midpoint or at a line's end)."""
    want = np.full((512, 1024), SEA)
    want[:, LAND_COL:] = FILL + MEAN_LEVEL
    want[200:300, 100:200] = LOW_WATER - 3 * FATHOM
    want[350:361, 60:101] = LOW_WATER + 0.2
    cols = np.arange(1024)
    along = _sounded(cols)
    line = (cols >= RIVER_COLS[0]) & (cols <= RIVER_COLS[1])
    bed = _river_bed()
    channel = np.zeros(want.shape, dtype=bool)
    channel[RIVER_ROW - 1 : RIVER_ROW + 2, line] = True  # 20 m either way: the row and the next
    bank = bed & ~channel
    ground = np.broadcast_to(along, want.shape)
    want[bank] = np.minimum(np.maximum(want, ground), MEAN_LEVEL / 2)[bank]
    want[channel] = ground[channel]
    read = np.ones(want.shape, dtype=bool)
    for a, b in ((300, 500), (500, 912)):
        read[:, (a + b) // 2 - 1 : (a + b) // 2 + 2] = False
    for end in RIVER_COLS:
        read[60:141, end - 3 : end + 4] = False
    return want, read


def _ground_file(made, **more) -> dict:
    """The marks' ground as given to the build: three rows across the river's channel, and an
    islet at level 2; the river's bed."""
    over_the_river = _runs(3, range(99, 102), range(400, 411))
    islet = _runs(2, range(300, 304), range(400, 404))
    bed = made.mg.runs_of(_river_bed(), *_runs(3, range(1), range(1))[0][:2])
    doc = {
        "bodies": [
            {"id": "a-rock", "harbour": "a-river", "cells": 33, "runs": over_the_river},
            {"id": "an-islet", "level": 2, "cells": 16, "runs": islet},
        ],
        "waters": [{"id": "a-river", "cells": made.mg.cells_of(bed), "runs": bed}],
        **more,
    }
    made.write("ground/made.yaml", doc)
    return doc


def test_truth_7_1088_a_region_is_built_whole_from_its_sources(made):
    """The river is cut after the sheet's patches and before the marks' ground; the fill is raised
    by the mean level; a tile's least depth is its sheet's own; the tile another region lists is
    neither written nor listed; and a tile two harbours share is recorded as it stands."""
    _ground_file(made)
    out = made.build()
    want, read = _as_built()
    want[99:102, 400:411] = FLOOR
    got = np.hstack([_tile(made.charts, 3, S3, W3), _tile(made.charts, 3, S3, W3 + 256)])
    off = read & ~(np.abs(got - want) <= 0.051)
    assert not off.any(), [(int(i), int(j), got[i, j], want[i, j]) for i, j in np.argwhere(off)[:5]]

    # level 2: the river no narrower than a cell from corner to corner, the islet in its place
    coarse = _tile(made.charts, 2, S2, W2)
    lats, lons = (np.arange(512) + 0.5) * 3.0 + S2, (np.arange(512) + 0.5) * 3.0 + W2
    cols = (lons - W3) / 0.5 - 0.5
    on_line = (cols > RIVER_COLS[0]) & (cols < RIVER_COLS[1])
    row = int(np.abs(lats - _lat(RIVER_ROW) * 3600).argmin())
    clear = on_line & (np.abs(cols - 400) > 6) & (np.abs(cols - 706) > 6)
    assert clear.sum() > 90
    assert np.abs(coarse[row, clear] - _sounded(cols[clear])).max() <= 0.051
    want2 = np.full((8, 8), SEA)
    want2[2:6, 2:6] = FLOOR
    assert np.abs(coarse[298:306, 398:406] - want2).max() <= 0.051
    land = (np.abs(lats - _lat(300) * 3600) < 60)[:, None] & (cols > LAND_COL + 12)[None, :]
    land &= (cols < 1100)[None, :]
    assert land.any() and np.abs(coarse[land] - (FILL + MEAN_LEVEL)).max() <= 0.051

    # the records: each file's own bytes, the shared tile's among them, and theirs not at all
    names = [t["name"] for t in out["tiles"]["3"]]
    assert names == [f"{S3}_{W3}", f"{S3}_{W3}", f"{S3}_{W3 + 256}"]
    assert not (made.charts / "tiles" / "3" / f"{S3}_{W3 + 768}.npz").exists()
    for level in ("2", "3"):
        for t in out["tiles"][level]:
            data = (made.charts / "tiles" / level / f"{t['name']}.npz").read_bytes()
            assert (t["bytes"], t["sha256"]) == (len(data), hashlib.sha256(data).hexdigest())
    # the least depth is the river's two brasses at its mouth, and one within, not the grid's nine
    assert [t["min_depth_m"] for t in out["tiles"]["3"]] == [2.4, 2.4, 0.8]
    assert out["ground"]["cells"] == {"a-rock": 33, "an-islet": 16} and out["fill_to_chart_datum"]


def test_truth_7_1108_the_far_grid_takes_the_harbours_ground_and_the_rivers_run_through_it(made):
    """The harbours' rule in its place in the build: the harbours are built first and level 2 is
    given their ground, the marks' in it; a neighbour's patch, no harbour of this region, is given
    with them; and the rivers are cut after it. Nothing changes off a patch, and a region without
    the switch is built as before."""
    head = {"id": "a-head", "harbour": "a-river", "cells": 42 * 36}
    head["runs"] = _runs(3, range(304, 346), range(22, 58))
    made.write("ground/made.yaml", {"bodies": [head], "waters": _ground_file(made)["waters"]})
    recipe = made.bc.REGIONS["made"]
    del recipe["harbours"]["their-road"]
    before = made.build()
    old = _tile(made.charts, 2, S2, W2)
    # the neighbour's tile: a hill of seven metres over the whole of it
    tiles = made.charts / "tiles" / "3"
    with np.load(tiles / f"{S3}_{W3}.npz") as own:
        hill = {k: own[k] for k in own.files}
    hill["elevation"] = made.bc.differenced(np.full((512, 512), 70, dtype=np.int16))
    hill["west_sec"] = np.int64(W3 + 768)
    made.bc.save_tile(tiles / f"{S3}_{W3 + 768}.npz", **hill)
    recipe["coarse_of_harbours"] = True
    out = made.build()
    new = _tile(made.charts, 2, S2, W2)
    assert out.get("coarse_of_harbours") is True and "coarse_of_harbours" not in before

    # the level-2 rows and columns whole on a patch: this region's two tiles, and the neighbour's
    rows, ours, neighbour = slice(86, 170), slice(86, 256), slice(342, 426)
    # the marks' ground, given at level 3 alone, stands at its height from afar
    at = (slice(136, 143), slice(89, 95))
    assert np.abs(old[at] - SEA).max() <= 0.051 and np.abs(new[at] - FLOOR).max() <= 0.051
    with np.load(made.charts / "tiles" / "2" / f"{S2}_{W2}.npz") as z:
        assert z["overridden"][at].all()  # no sounding of the grid's own is asked there
    # the neighbour's hill, over the edge
    assert np.abs(old[rows, neighbour] - (FILL + MEAN_LEVEL)).max() <= 0.051
    assert np.abs(new[rows, neighbour] - 7.0).max() <= 0.051
    # the river, of whose cells none is the most in a coarse one over the land, runs at its depth
    row = int((S3 - S2 + (RIVER_ROW + 0.5) * 0.5) // 3)
    cols = ((np.arange(512) + 0.5) * 3.0 + W2 - W3) / 0.5 - 0.5
    run = (cols > RIVER_COLS[0]) & (cols < RIVER_COLS[1])
    run &= (np.abs(cols - 400) > 6) & (np.abs(cols - 706) > 6)
    assert (run & (cols > LAND_COL)).sum() > 30
    assert np.abs(new[row, run] - _sounded(cols[run])).max() <= 0.051
    # and off the patches the grid is as it was
    off = np.ones(new.shape, dtype=bool)
    off[rows, ours] = off[rows, neighbour] = False
    assert np.array_equal(new[off], old[off])


def test_truth_7_1088b_ground_no_tile_would_hold_stops_the_build(made):
    doc = _ground_file(made)
    outside = copy.deepcopy(doc)
    outside["bodies"][0]["runs"] = _runs(3, range(99, 102), range(1100, 1111))
    made.write("ground/made.yaml", outside)
    with pytest.raises(SystemExit, match="in no harbour patch: {'a-rock': 33} cells"):
        made.build()
    outside = copy.deepcopy(doc)
    outside["bodies"][1]["runs"] = _runs(2, range(300, 304), range(600, 604))
    made.write("ground/made.yaml", outside)
    with pytest.raises(SystemExit, match="in no tile of its own: {'an-islet': 16} cells"):
        made.build()


def _asked(made) -> None:
    """The ground file before anything is derived: what is asked for, and no cells."""
    seed = [_lat(330), _lon(70)]
    islet = [(S2 + 301.5 * 3) / 3600, (W2 + 401.5 * 3) / 3600]
    made.write(
        "ground/made.yaml",
        {
            "bodies": [
                {"id": "a-head", "harbour": "a-river", "seed": seed, "runs": [], "cells": 0},
                {"id": "an-islet", "level": 2, "seed": islet, "runs": [], "cells": 0},
            ],
            "outlines": [
                {
                    "id": "an-isle",
                    "harbour": "a-river",
                    "outline": _box((380, 391), (200, 221)),
                    "runs": [],
                    "cells": 0,
                }
            ],
            "shores": [{"id": "a-shore", "harbour": "a-river", "runs": [], "cells": 0}],
        },
    )


def _mask(made, entry: dict, level: int = 3) -> np.ndarray:
    row0, col0 = _runs(level, range(1), range(1))[0][:2]
    out = np.zeros((512, 1024 if level == 3 else 512), dtype=bool)
    for r, a, b in entry["runs"]:
        out[r - row0, a - col0 : b - col0 + 1] = True
    return out


def test_truth_7_1089_the_ground_is_derived_from_the_region_built_without_it(made):
    """The river's bed first, and nothing with it; then each entry from the chart cut to it. The
    Head's body takes the flat that dries under the half tide, and the pool it shuts in; the outline
    is the sheet's, high ground or low; the shore takes the hill no mark names, and not the one
    under the sheet's road nor the Head again. Then the region is built with them."""
    _asked(made)
    made.build(no_ground=True)
    with pytest.raises(SystemExit, match="derive again"):
        made.mg.derive("made", Path("."))
    (bed,) = yaml.safe_load((made.charts / "ground" / "made.yaml").read_text("utf-8"))["waters"]
    want = _river_bed()
    got = _mask(made, bed)
    got[:, [RIVER_COLS[0], RIVER_COLS[1]]] = want[:, [RIVER_COLS[0], RIVER_COLS[1]]]
    assert np.array_equal(got, want)

    made.build(no_ground=True)
    doc = made.mg.derive("made", Path("."))
    head, islet = doc["bodies"]
    want = np.zeros((512, 1024), dtype=bool)
    want[320:361, 60:101] = True
    assert np.array_equal(_mask(made, head), want) and head["shut_in"] == 9
    want2 = np.zeros((512, 512), dtype=bool)
    want2[300:304, 400:404] = True
    assert np.array_equal(_mask(made, islet, 2), want2)
    (isle,) = doc["outlines"]
    want = np.zeros((512, 1024), dtype=bool)
    want[380:391, 200:221] = True
    assert np.array_equal(_mask(made, isle), want)
    (shore,) = doc["shores"]
    got = _mask(made, shore)
    hill = np.zeros((512, 1024), dtype=bool)
    hill[420:471, 300:351] = True
    # over the land the fill stands under the tide too, and the model over it: the hill and that,
    # their corners rounded by the opening
    land = np.zeros((512, 1024), dtype=bool)
    land[:, LAND_COL:] = True
    assert not (got & ~(hill | land)).any()
    assert got[422:469, 305:346].all() and (hill & ~got).sum() < 40
    assert not got[97:104].any() and not got[200:300, 100:200].any()

    made.mg.write("made", doc)
    built = made.build()
    assert built["ground"]["cells"]["a-head"] == 41 * 41
    tile = _tile(made.charts, 3, S3, W3)
    assert np.abs(tile[320:361, 60:101] - FLOOR).max() <= 0.051
    assert np.abs(tile[230:271, 130:171] - (LOW_WATER - 3 * FATHOM)).max() <= 0.051
    # from a chart that holds the ground it is not derived again
    with pytest.raises(SystemExit, match="--no-ground"):
        made.mg.derive("made", Path("."))


def test_truth_7_1089b_the_ground_is_not_derived_from_a_damaged_tile(made):
    _asked(made)
    made.build(no_ground=True)
    path = made.charts / "tiles" / "3" / f"{S3}_{W3}.npz"
    path.write_bytes(path.read_bytes() + b"\0")
    with pytest.raises(SystemExit, match=f"{S3}_{W3}"):
        made.mg.derive("made", Path("."))
