"""Package 135, step 7 (docs/design/Plan-Package135-Steps.md, "Step 7: the coast"): the coast in
sight served for the WebGL view (`freesail/api/viewer_coast.py`, `GET /api/coast`).

- **At its true place from her:** land of the chart's heights served where it truly lies from
  her, in metres north and east, at the height the chart's reader gives it; and moved by her
  own run when she moves.
- **Against the pilot's piece:** the heights served off Cartagena beside the pilot's own piece
  of coast (`tests/fixtures/coast-cartagena-pilot.json`, its licence beside it: the WebGL
  pilot's `client/coast-cartagena.json`, the plan's comparison, not the game's source).
- **The stand-in** where the chart has land and no layer is built, and none where it has water.
- **The payload:** no latitude or longitude, no step in degrees, and no named point of the land.
"""

from __future__ import annotations

import base64
import json
import math
from collections import OrderedDict
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from freesail.api import viewer_coast as V
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import Position, bearing_and_distance, destination

ROOT = Path(__file__).resolve().parents[1]
PILOT_PIECE = ROOT / "tests" / "fixtures" / "coast-cartagena-pilot.json"
OFF_CARTAGENA = (37.572, -0.982)  # in the harbour's approach, Galeras and Navidad near


def _of_one_salt(w):
    """A game whose salt, drawn at random in play, is always the one: the grids' origin is drawn
    from it (`V._ground`), and a test reads the same cells at every run."""
    w.__dict__["sail_salt"] = "0123456789abcdef0123456789abcdef"
    return w


def _world(lat: float, lon: float, region: str = "mediterranean-west"):
    """Her by day, at noon: the coast is served by day as far as it is in sight (by night as the
    lookout sees land by night, nudge 291's must 2, tested below; the scenario's own start, four
    in the morning, is twilight off Cartagena in June, where the reach is the night's rule's)."""
    from datetime import datetime

    scenario = Scenario(
        wind_speed_kn=12.0,
        region=region,
        position={"lat_deg": lat, "lon_deg": lon},
        start_time=datetime(1805, 6, 1, 12, 0),
    )
    return _of_one_salt(make_world(7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), scenario))


def _rings(served: dict) -> list[dict]:
    out = []
    for r in served["rings"]:
        n = r["n"]
        kinds = np.frombuffer(base64.b64decode(r["kinds"]), np.uint8).reshape(n, n)
        dm = np.frombuffer(base64.b64decode(r["heights_dm"]), "<u2").reshape(n, n)
        out.append({**r, "kind": kinds & 0x7F, "inside": kinds >= 0x80, "h": dm / 10.0})
    return out


def _cell(ring: dict, north: float, east: float) -> tuple[int, int] | None:
    """The cell of a place so far north and east of her, the ring's square about its own middle."""
    i = math.floor((north - ring["mid_m"][0] + ring["half_m"]) / ring["cell_m"])
    j = math.floor((east - ring["mid_m"][1] + ring["half_m"]) / ring["cell_m"])
    return (i, j) if 0 <= i < ring["n"] and 0 <= j < ring["n"] else None


def _offset(own: Position, p: Position) -> tuple[float, float]:
    bearing, dist = bearing_and_distance(own, p)
    b = math.radians(bearing)
    return dist * math.cos(b), dist * math.sin(b)


@pytest.fixture(scope="module")
def cartagena():
    w = _world(*OFF_CARTAGENA)
    return w, V.coast_view(w)


def test_the_land_served_lies_where_it_truly_lies_from_her_at_the_readers_height(cartagena):
    """Each held sample of the near ring's 1" layer within it, found by its true bearing and
    distance from her (`geo`), falls in a cell served as land, at the height the chart's reader
    gives that point to within the near cell's own slope; and none is served as water."""
    w, served = cartagena
    near = _rings(served)[0]
    assert near["cell_m"] == V.RINGS[0][1]
    chart, own = w.chart, w.position
    rng = np.random.default_rng(1805)
    checked, off = 0, []
    for _ in range(4000):
        n, e = rng.uniform(-0.95, 0.95, 2) * near["half_m"]
        p = Position(
            own.lat_deg + n / V.M_PER_DEG,
            own.lon_deg + e / (V.M_PER_DEG * math.cos(math.radians(own.lat_deg))),
        )
        h = chart.land_height_at(p)
        if h is None or math.isnan(h) or h < 20.0:
            continue
        tn, te = _offset(own, p)
        ij = _cell(near, tn, te)
        assert ij is not None
        if near["kind"][ij] in (V.BUILT, V.BETWEEN_TIDES):
            off.append(abs(near["h"][ij] - h))
        checked += 1
    assert checked > 300
    # a point within half a sample of a cliff's foot may fall in a cell whose nearest sample is
    # the sea's (measured: 1 of 649 points, a 21 m point at a cliff's edge)
    assert len(off) >= 0.99 * checked, (len(off), checked)
    # the cell holds the nearest 1" sample's height, at most half a cell's run from the point
    # (measured: 2.86 m in the median, 10.3 m at the 95th percentile, 18.9 m at most)
    assert np.median(off) < 6.0 and np.percentile(off, 95) < 30.0, (np.median(off), max(off))


def test_the_surface_moves_by_her_own_run_when_she_moves():
    """Read again from 500 m north of where she was, the same land is served 500 m further
    south: the surface is in her frame, and carried by nothing but where she truly is."""
    a = _world(*OFF_CARTAGENA)
    b = _world(OFF_CARTAGENA[0] + 500.0 / V.M_PER_DEG, OFF_CARTAGENA[1])
    # in the one game: her grids held to the one ground (`_ground`)
    asked_a, asked_b = V.what_is_asked(a), V.what_is_asked(b)
    ra, rb = (_rings(V.coast_from(*x[:6], *asked_a[6:]))[0] for x in (asked_a, asked_b))
    run = 500.0 + rb["mid_m"][0] - ra["mid_m"][0]  # as far as the ring's square was laid on
    shift = round(run / ra["cell_m"])
    assert run == pytest.approx(shift * ra["cell_m"], abs=1.0) and shift > 0  # by whole cells
    land_a = ra["h"][shift:, :] * (ra["kind"][shift:, :] == V.BUILT)
    land_b = rb["h"][:-shift, :] * (rb["kind"][:-shift, :] == V.BUILT)
    both = (land_a > 20) & (land_b > 20)
    assert both.sum() > 1000
    assert np.median(np.abs(land_a[both] - land_b[both])) < 3.0


# the road of Bas, a coast of rocks and channels: the owner's own ground of 21 December
ROAD_OF_BAS = (48.7356, -4.0160)


def _on_the_ground(chart, lat: float, lon: float, ground: V.Ground) -> list[dict]:
    """The coast from a place, each ring with where its cells stand on the ground: whole counts of
    cells north and east of the grids' origin (`row0`, `col0`, its first row and column)."""
    kx = V.M_PER_DEG * math.cos(math.radians(ground.lat_deg))
    served = V.coast_from(chart, lat, lon, 0.0, V.COAST_REACH_M, 0, ground)
    out = []
    for r in _rings(served):
        first = r["cell_m"] / 2 - r["half_m"]
        north = lat * V.M_PER_DEG + ground.north_m + r["mid_m"][0] + first
        east = lon * kx + ground.east_m + r["mid_m"][1] + first
        row0, col0 = north / r["cell_m"] - 0.5, east / r["cell_m"] - 0.5
        # on the grid held to the ground, to the half metre the offset is rounded by
        assert abs(row0 - round(row0)) * r["cell_m"] <= 0.51
        assert abs(col0 - round(col0)) * r["cell_m"] <= 0.51
        out.append({**r, "row0": round(row0), "col0": round(col0)})
    return out


def test_the_land_keeps_its_shape_as_she_moves():
    """The owner's note 1 of 21 December: "The land appears to 'jiggle' or 'morph' slightly in the
    viewer, seemingly depending on time." The grids are held to the ground: from ask to ask as she
    drives through the road of Bas, by a boat's length and by half a minute's run, each cell of the
    ground served in both asks is the same land at the same height. Centred on her, a grid read the
    land at other points at every ask (at 90558022, 7 m further east, 253 of the near ring's cells
    turned from land to sea or back, and 134 changed height by more than 2 m)."""
    from freesail.world.chart import load_chart

    chart, (lat, lon) = load_chart("channel-west"), ROAD_OF_BAS
    kx = V.M_PER_DEG * math.cos(math.radians(lat))
    held = V.Ground(round(lat / V.BAND_DEG) * V.BAND_DEG, 137.0, 311.0)
    before = _on_the_ground(chart, lat, lon, held)
    compared = 0
    for north, east in ((0.0, 7.0), (3.0, -11.0), (60.0, 80.0), (-420.0, 230.0)):
        after = _on_the_ground(chart, lat + north / V.M_PER_DEG, lon + east / kx, held)
        assert len(before) == len(after) == len(V.RINGS)
        # the ground in sight from both places: within the reach of each, and high enough that the
        # earth's curve from the one hides none of it that the other sees
        compared += _same_ground(before, after, 12_000.0)
    assert compared > 40_000


def _same_ground(before: list[dict], after: list[dict], reach: float) -> int:
    """Each cell of the ground served in both asks, within reach of both, is the same land at the
    same height; the count of cells of land compared."""
    compared = 0
    for a, b in zip(before, after, strict=True):
        dr, dc = b["row0"] - a["row0"], b["col0"] - a["col0"]
        n = a["n"]
        assert n == b["n"]
        sa = (slice(max(dr, 0), n + min(dr, 0)), slice(max(dc, 0), n + min(dc, 0)))
        sb = (slice(max(-dr, 0), n + min(-dr, 0)), slice(max(-dc, 0), n + min(-dc, 0)))
        row = (np.arange(n) + 0.5) * a["cell_m"] - a["half_m"]
        far = np.hypot((row + a["mid_m"][0])[:, None], (row + a["mid_m"][1])[None, :])[sa]
        for key in ("kind", "h"):
            was, now = a[key][sa][far < reach], b[key][sb][far < reach]
            assert np.array_equal(was, now), (a["cell_m"], key, int((was != now).sum()))
        compared += int((a["kind"][sa][far < reach] != V.NONE).sum())
    return compared


# off five of the 1" pieces of the western channel, on the edge of the near ring's reach of the
# piece (step 9's reader): the place, and the 24 m that bring the piece within it
AT_A_PIECES_EDGE = (
    ((50.0019, -5.164), (24.0, 0.0)),
    ((50.357, -4.3084), (0.0, 24.0)),
    ((48.2319, -4.4788), (24.0, 0.0)),
    ((48.7128, -3.7526), (0.0, -24.0)),
    ((50.2819, -3.642), (24.0, 0.0)),
)


@pytest.mark.parametrize("place, run", AT_A_PIECES_EDGE)
def test_the_near_land_stands_when_a_harbours_piece_comes_within_reach(place, run):
    """The near ring takes the 1" layer in the cells its pieces cover and the 3" in every other. It
    went whole to the 1" layer once any piece lay within its 2,000 m, and the land outside the piece
    fell to the stand-in's 6 m: 24 m further east at 50.357 N 4.308 W, 6,240 cells with their
    heights built became none, and the highest of them went from 126.5 m to 6."""
    from freesail.world.chart import load_chart

    chart, (lat, lon) = load_chart("channel-west"), place
    kx = V.M_PER_DEG * math.cos(math.radians(lat))
    held = V.Ground(round(lat / V.BAND_DEG) * V.BAND_DEG, 137.0, 311.0)
    before = _on_the_ground(chart, lat, lon, held)
    after = _on_the_ground(chart, lat + run[0] / V.M_PER_DEG, lon + run[1] / kx, held)
    assert before[0]["cell_m"] == after[0]["cell_m"] == V.RINGS[0][1]
    for near in (before[0], after[0]):
        built = near["kind"] == V.BUILT
        assert built.sum() > 4_000 and near["h"][built].max() > 80.0, near["h"].max()
    assert _same_ground(before, after, 12_000.0) > 4_000


@pytest.mark.parametrize("lon, run", [(-1.0825, 300.0), (-0.8975, -300.0)], ids=["west", "east"])
def test_a_stand_in_by_the_near_rings_edge_is_met_with_the_built_land_beyond_it(lon, run):
    """Off either end of Cartagena's built box, its edge just past the near ring's own: the
    stand-in shore there has the height it has when the ring is laid on and takes the box in. Read
    no further than its square, 1,387 of its cells rose or fell as she came 300 m nearer from the
    west, and 1,127 from the east."""
    from freesail.world.chart import load_chart

    chart, lat = load_chart("mediterranean-west"), 37.59
    held = V.Ground(round(lat / V.BAND_DEG) * V.BAND_DEG, 137.0, 311.0)
    kx = V.M_PER_DEG * math.cos(math.radians(lat))
    before = _on_the_ground(chart, lat, lon, held)
    after = _on_the_ground(chart, lat, lon + run / kx, held)
    assert (after[0]["kind"] == V.BUILT).sum() > (before[0]["kind"] == V.BUILT).sum()
    assert _same_ground(before, after, 12_000.0) > 30_000


@pytest.mark.parametrize("seen_m", [1_500.0, 5_000.0, 20_000.0])
def test_land_is_served_as_far_as_it_is_seen_on_every_side(seen_m):
    """Each ring's square is laid by whole cells of the next, its middle up to half such a cell from
    her: the outermost still holds all that is seen on the side she lies farther from."""
    from freesail.world.chart import load_chart

    chart, (lat, lon) = load_chart("mediterranean-west"), (37.59, -1.0)
    for north, east in ((0.0, 0.0), (0.45, 0.45), (0.55, 0.45), (0.55, 0.55)):
        cell = next(r[1] for r in (*V.RINGS[1:], V.RINGS[-1]) if seen_m < 60.0 * r[1])
        held = V.Ground(round(lat / V.BAND_DEG) * V.BAND_DEG, north * cell, east * cell)
        last = V.coast_from(chart, lat, lon, 0.0, seen_m, 0, held)["rings"][-1]
        for mid in last["mid_m"]:
            assert last["half_m"] - abs(mid) >= seen_m - 1.0, (last["half_m"], mid)


def test_the_coasts_land_is_plays_own():
    """The 3" layer's window is read by its whole arrays; which cells are land is play's own test at
    their centres by the finest level built there (`Chart.elevation_at`), as the window's reader
    has it. By the 3" level's cells alone, 535 of the 147,456 cells about Plymouth were land in the
    one and water in the other. A cell the two still read apart stands at the datum to a tenth of a
    millimetre, by the last figure of a sum."""
    from freesail.world.chart import load_chart

    size = V.BLOCK
    for region, (lat, lon) in (
        ("channel-west", (50.3558, -4.1535)),
        ("mediterranean-west", OFF_CARTAGENA),
    ):
        chart = load_chart(region)
        br, bc = int((lat + 90.0) * 1200.0) // size, int((lon + 180.0) * 1200.0) // size
        for r0, c0 in ((br * size, bc * size), ((br + 1) * size, bc * size)):
            window = (r0, r0 + size, c0, c0 + size)
            level = V._level_of(chart, 3.0)
            land = V._land_of_the_chart(chart, level, *window)
            play = chart.land_heights_window("2", *window).land
            assert 0 < land.sum() < land.size
            for i, j in zip(*np.nonzero(land != play), strict=True):
                there = Position((r0 + i + 0.5) / 1200.0 - 90.0, (c0 + j + 0.5) / 1200.0 - 180.0)
                assert abs(chart.elevation_at(there)) < 1e-4, there


def test_land_raised_in_the_finer_level_alone_is_never_open_sea(monkeypatch):
    """The lead's nudge 305: a small island may be land in a harbour's finer cells and water still
    in the 3" ones (Drake's Island in Plymouth Sound, once it is raised there), and the middle ring
    is read on the 3" grid. A ship three miles to the southward is served an island there, at the
    height the finer cells give it, where she was served open sea."""
    from freesail.world.chart import Level, load_manifest

    # in the Sound, water in every level before the raise, and no land within the cells about it (it
    # was at 50.3558 N 4.1535 W, on Drake's Island, water when this was written: that stands in the
    # far grid too since package 147's step 0, 20.5 m, and was read there for the raised one)
    lat, lon = 50.3450, -4.1480
    chart = _chart_of_its_own("channel-west", load_manifest())
    raised = _raised(chart, lat, lon, half=0.0012, height_m=7.1)
    assert raised > 100
    assert chart.elevation_at(Position(lat, lon)) == pytest.approx(7.1)
    own = (lat - 5000.0 / V.M_PER_DEG, lon)
    served = V.coast_from(chart, *own, 0.0, V.COAST_REACH_M, 0)

    def island(rings: list[dict]) -> list[float]:
        ring = next(r for r in rings if r["cell_m"] == 100.0)
        i, j = _cell(ring, 5000.0, 0.0)
        about = (slice(i - 1, i + 2), slice(j - 1, j + 2))
        return [float(h) for h in ring["h"][about][ring["kind"][about] != V.NONE]]

    assert max(island(_rings(served)), default=0.0) == pytest.approx(7.1, abs=0.1)
    # read by the 3" level's cells alone it is the open sea
    monkeypatch.setattr(V, "_land_of_the_chart", lambda _c, lv, *w: Level.land_window(lv, *w)[0])
    chart = _chart_of_its_own("channel-west", load_manifest())
    _raised(chart, lat, lon, half=0.0012, height_m=7.1)
    assert island(_rings(V.coast_from(chart, *own, 0.0, V.COAST_REACH_M, 0))) == []


# the four marks a ship steers by through the channel of Bas: three above every tide, and one that
# covers (its head is dry five metres above the datum)
ABOVE_EVERY_TIDE = ("grand-chateau-aux-anglois", "ile-verte-roscoff", "pierre-blanche-bas")
COVERS = "roche-piguet"


def _of_the_mark(served: dict, own: Position, at: Position) -> tuple[float, int, float]:
    """What is served of a mark at its place: the cell of the ring it is in, and the kind and the
    height of the highest cell drawn within a cell of it (NONE and nought where none is)."""
    for ring in _rings(served):
        ij = _cell(ring, *_offset(own, at))
        if ij is None or ring["inside"][ij]:
            continue
        about = tuple(slice(max(x - 1, 0), x + 2) for x in ij)
        h = np.where(ring["kind"][about] == V.NONE, 0.0, ring["h"][about])
        top = np.unravel_index(h.argmax(), h.shape)
        return ring["cell_m"], int(ring["kind"][about][top]), float(h[top])
    raise AssertionError("no ring has the mark's place")


@pytest.mark.parametrize(
    ("miles", "cells_m"),
    [(2.0, {100.0}), (1.0, {25.0, 100.0}), (0.3, {25.0})],  # at a mile the rings' edge is by them
    ids=["two miles", "a mile", "close to"],
)
def test_the_marks_of_the_channel_of_bas_are_drawn_near_and_far(miles, cells_m):
    """The owner takes his ship through the channel of Bas by eye, by four marks. With the English
    Castle on 088, at two miles, at a mile and close to, the Castle, the Isle Verte and the Pierre
    Blanche are drawn as land at the highest tide there is there, 9.33 m; the Roche Piguet is drawn
    when it is dry, and is open water when it covers. So for each of four origins of the grids,
    which the salt draws one for each game. (The Pierre Blanche, 70 m by 45, fell clear of the 3"
    cells' centres, and was open sea from two kilometres and beyond.)"""
    from freesail.world.chart import load_chart
    from freesail.world.regimes import tide_span
    from freesail.world.tide import load_tide

    chart = load_chart("channel-west")
    marks = {m: chart.features[m].position for m in (*ABOVE_EVERY_TIDE, COVERS)}
    _low, highest = tide_span(load_tide(), marks[COVERS])
    assert 9.3 < highest < 9.35
    own = destination(marks[ABOVE_EVERY_TIDE[0]], 268.0, miles * 1852.0)
    for k in range(4):  # half the 50 m between the middle ring's samples, each way
        ground = V.Ground(48.75, 25.0 * (k % 2), 25.0 * (k // 2))
        for tide in (4.0, highest):
            served = V.coast_from(chart, own.lat_deg, own.lon_deg, tide, 7000.0, 0, ground)
            seen = {m: _of_the_mark(served, own, at) for m, at in marks.items()}
            assert {cell for cell, _, _ in seen.values()} <= cells_m
            for m in ABOVE_EVERY_TIDE:
                assert seen[m][1] in (V.BUILT, V.BETWEEN_TIDES) and seen[m][2] > highest, (m, seen)
            assert seen[ABOVE_EVERY_TIDE[0]][2] > 15.0, seen  # the Castle stands high from afar too
            covered = tide == highest
            assert seen[COVERS][1] == (V.NONE if covered else V.BETWEEN_TIDES), (tide, seen)
            assert covered or seen[COVERS][2] > tide, seen


@pytest.mark.parametrize(
    ("mark", "at_least_m", "before_m"),
    [("drakes-island", 15.0, 6.2), ("star-castle", 35.0, 6.3), ("brest-castle", 28.0, 7.8)],
)
def test_a_harbours_mark_stands_at_its_height_from_afar(mark, at_least_m, before_m):
    """Three marks of three harbours as the page is given them, from three kilometres off on two
    bearings at the highest tide: at the height of their own hills, by the harbours' rule (package
    147's step 0). Read off the old far grid they were served no higher than `before_m`."""
    from freesail.world.chart import load_chart
    from freesail.world.regimes import tide_span
    from freesail.world.tide import load_tide

    chart = load_chart("channel-west")
    at = chart.features[mark].position
    _low, high = tide_span(load_tide(), at)
    for bearing in (200.0, 290.0):
        own = destination(at, bearing, 3000.0)
        served = V.coast_from(chart, own.lat_deg, own.lon_deg, high, 7000.0, 0)
        cell_m, kind, height = _of_the_mark(served, own, at)
        assert height > at_least_m > 2 * before_m, (bearing, height)
        assert (cell_m, kind) == (100.0, V.BUILT), (bearing, kind)


# ground that covers, under far cells that are given 6 m: one whose centre is water, by Falmouth,
# and two whose centres are land, by Falmouth and by Plymouth
BANKS = {
    "clear of the centre": (50.15708, -5.01458),
    "falmouth": (50.09708, -5.15292),
    "plymouth": (50.37208, -4.10958),
}


@pytest.mark.parametrize("bank", BANKS)
def test_ground_that_covers_is_drawn_by_the_tide_and_not_by_the_height_a_far_cell_holds(bank):
    """By Falmouth and Plymouth the 3" layer is given 6.1 m where the harbours' finer cells have
    1.6 m at their highest: ground that covers. It is drawn when it is dry, at its own height,
    and is open water at the highest tide, to a ship three kilometres off as to one close by. (The
    shipped layer held 6.1 and 6.2 m at the three, which was a fault of the chart's: the harbours'
    rule, package 147's step 0, took them out, and the case is made here. A chart of a region that
    has not the rule may hold it still.)"""
    from freesail.world.chart import load_manifest

    chart = _chart_of_its_own("channel-west", load_manifest())
    at = Position(*BANKS[bank])
    r, c = int((at.lat_deg + 90.0) * 1200.0), int((at.lon_deg + 180.0) * 1200.0)
    far = V._layer(chart, "2")
    assert np.isnan(far.window(r, r + 1, c, c + 1)[0, 0])
    _held_from_afar(far, r, c, 6.1)
    assert far.window(r, r + 1, c, c + 1)[0, 0] == pytest.approx(6.1, abs=0.05)
    assert (chart.elevation_at(at) < 0.0) == (bank == "clear of the centre")
    for off_m, cell_m in ((800.0, 25.0), (3000.0, 100.0)):
        own = destination(at, 200.0, off_m)
        for tide, kind, height in ((1.0, V.BETWEEN_TIDES, 1.6), (5.82, V.NONE, 0.0)):
            served = V.coast_from(chart, own.lat_deg, own.lon_deg, tide, 7000.0, 0)
            ring = next(x for x in _rings(served) if x["cell_m"] == cell_m)
            ij = _cell(ring, *_offset(own, at))
            assert (ring["kind"][ij], ring["h"][ij]) == (kind, pytest.approx(height)), (off_m, tide)


# the rivers and creeks of Falmouth and Plymouth, by the names the chart's own files give their ways
RIVERS = {
    "falmouth-helford": (
        "truro-river",
        "truro-to-the-town",
        "percuil",
        "penryn-river",
        "helford-river",
    ),
    "plymouth-cawsand": ("lynher", "laira", "cattewater"),
}


def _way(harbour: str, river: str) -> list[Position]:
    """Places along a river's own line in the chart's files, every 200 m."""
    import yaml

    file = ROOT / "data" / "charts" / "overrides" / "channel-west" / f"{harbour}.yaml"
    ways = yaml.safe_load(file.read_text(encoding="utf-8"))["ways"]
    line = [Position(*p[:2]) for p in next(w for w in ways if w["id"] == river)["line"]]
    out, left = [], 0.0
    for a, b in zip(line, line[1:], strict=False):
        course, run = bearing_and_distance(a, b)
        while left < run:
            out.append(destination(a, course, left))
            left += 200.0
        left -= run
    return out


@pytest.mark.parametrize(
    ("harbour", "river"), [(h, r) for h, rivers in RIVERS.items() for r in rivers]
)
def test_a_river_is_open_water_at_high_water_from_afar_as_from_close_by(harbour, river):
    """A river cut in a harbour's finest cells, with banks that cover, and filled in the far layer
    of the heights (the lead's nudge 413). Along each, at the highest tide of the place: open water
    at every place from close by; and from three kilometres off, where a cell is 100 m and the
    highest of its four samples, land only where one of the four has land that stands under it, at
    the sample itself or at the middle of the 3" cell it reads.

    The shipped layer filled these rivers until the harbours' rule cut them there too (package 147's
    step 0). They are filled again here, in a chart of the test's own, for a region that has not the
    rule; or the view would be asked nothing."""
    from freesail.world.chart import load_manifest
    from freesail.world.regimes import tide_span
    from freesail.world.tide import load_tide

    chart, tide = _chart_of_its_own("channel-west", load_manifest()), load_tide()
    layer = V._layer(chart, "2")
    about = {
        (int((at.lat_deg + 90.0) * 1200.0) + a, int((at.lon_deg + 180.0) * 1200.0) + b)
        for at in _way(harbour, river)
        for a in (-1, 0, 1)
        for b in (-1, 0, 1)
    }
    level = V._level_of(chart, layer.step_sec)
    filled = _filled_from_afar(chart, layer, level, tide, sorted(about))
    assert filled >= 20, filled

    def stands(lat: float, lon: float, high: float) -> bool:
        cell = [
            (math.floor((x + o) * 1200.0) + 0.5) / 1200.0 - o for x, o in ((lat, 90), (lon, 180))
        ]
        ground = [chart.elevation_at(Position(*at)) for at in ((lat, lon), cell)]
        return any(e is not None and e > high for e in ground)

    looks = shut = 0
    for at in _way(harbour, river):
        _low, high = tide_span(tide, at)
        for bearing in (20.0, 200.0):
            for off_m, cell_m in ((600.0, 25.0), (3000.0, 100.0)):
                own = destination(at, bearing, off_m)
                served = V.coast_from(chart, own.lat_deg, own.lon_deg, high, 4000.0, 0)
                ring = next(x for x in _rings(served) if x["cell_m"] == cell_m)
                i, j = _cell(ring, *_offset(own, at))
                if cell_m == 25.0:
                    assert ring["kind"][i, j] == V.NONE, (at, bearing)
                    continue
                looks += 1
                if ring["kind"][i, j] == V.NONE:
                    continue
                shut += 1
                kx = V.M_PER_DEG * math.cos(
                    math.radians(round(own.lat_deg / V.BAND_DEG) * V.BAND_DEG)
                )
                south = own.lat_deg * V.M_PER_DEG + ring["mid_m"][0] - ring["half_m"] + 100.0 * i
                west = own.lon_deg * kx + ring["mid_m"][1] - ring["half_m"] + 100.0 * j
                samples = [
                    ((south + n) / V.M_PER_DEG, (west + e) / kx) for n in (25, 75) for e in (25, 75)
                ]
                assert any(stands(*sample, high) for sample in samples), (at, bearing)
    print(f"\n{river}: {filled} far cells filled, {looks} looks from afar, {shut} with land there")
    assert looks >= 14


# blocks of the 3" layer: the Helford, the Penryn, the Truro river, the Percuil, Plymouth's rivers
# (two), the road of Brest and Bas
BLOCKS = ((1313, 1639), (1314, 1639), (1314, 1640), (1313, 1640), (1316, 1647), (1316, 1648))
BLOCKS += ((1297, 1645), (1300, 1650))


def test_a_far_cell_keeps_its_height_but_over_ground_that_covers():
    """Cell by cell of eight blocks, each by its own ground and its own place's tide. A far cell is
    left without a height, for the tide to be asked of its ground, where the whole of that ground
    lies under the highest tide, and where its middle does with land beside it that keeps its
    height. Every other keeps the layer's height to the bit: the hills, though their finest ground
    is lower than the layer has it, and a rock or a point by itself.

    The shipped layer has no cell whole under the tide in these blocks since the harbours' rule
    (package 147's step 0; it had 183, and with none this test went by that half of the rule without
    a word). So some are put into each block, by twos, in a chart of the test's own, and it counts
    those that it met."""
    from freesail.world.chart import load_manifest
    from freesail.world.regimes import tide_span
    from freesail.world.tide import load_tide

    chart, tide = _chart_of_its_own("channel-west", load_manifest()), load_tide()
    layer, n = V._layer(chart, "2"), V.BLOCK
    level = V._level_of(chart, layer.step_sec)
    covered, met, alone, lower = [], [], 0, 0
    for br, bc in BLOCKS:
        # ground that dries and covers (the least of the highest tides here is 5.7 m): two cells in
        # every twenty, one beside the other as a rule
        ground = V._highest_within(chart, level, br * n, (br + 1) * n, bc * n, (bc + 1) * n)
        banks = np.argwhere((ground > 0.0) & (ground < 5.0)) + (br * n, bc * n)
        put = _filled_from_afar(chart, layer, level, tide, [*banks[0::20], *banks[1::20]])
        wide = (br * n - 1, (br + 1) * n + 1, bc * n - 1, (bc + 1) * n + 1)
        held = np.asarray(layer.window(*wide), dtype=np.float32)
        finest = V._highest_within(chart, level, *wide)
        # the block's own cells and the row beside them on each side: whole under the tide, or by
        # the middle; the land that stands is all the rest that the layer holds
        whole, middle = np.zeros(held.shape, dtype=bool), np.zeros(held.shape, dtype=bool)
        for i, j in zip(*np.nonzero(np.isfinite(held) & np.isfinite(finest)), strict=True):
            lat, lon = (br * n + i - 0.5) / 1200.0 - 90.0, (bc * n + j - 0.5) / 1200.0 - 180.0
            _low, high = tide_span(tide, Position(lat, lon))
            whole[i, j] = finest[i, j] < high
            middle[i, j] = chart.elevation_at(Position(lat, lon)) < high
        stands = np.isfinite(held) & ~whole & ~middle
        beside = np.zeros((n, n), dtype=bool)
        for a in range(3):
            for b in range(3):
                beside |= stands[a : a + n, b : b + n]
        inner = (slice(1, -1), slice(1, -1))
        covers = whole[inner] | (middle[inner] & beside)
        heights, land, _built = V._read_block(chart, "2", br, bc)
        assert land[np.isfinite(held[inner])].all()
        assert np.array_equal(heights, np.where(covers, np.nan, held[inner]), equal_nan=True)
        covered.append(int(covers.sum()))
        met.append(int(whole[inner].sum()))
        assert met[-1] >= put > 0, (br, bc, put)
        alone += int((middle & ~whole)[inner][~covers].sum())
        lower += int((finest < held)[inner][~covers].sum())
    print(f"\ncells whole under the tide met in each block: {met}")
    assert all(covered) and alone and lower > 1000, (covered, alone, lower)


def test_what_covers_does_not_hang_on_where_a_blocks_edges_fall():
    """The land beside a cell is read over its block's edge: a block laid anywhere about the Truro
    river finds the same cells over ground that covers as the four it lies across."""
    from freesail.world.chart import load_chart

    chart, n = load_chart("channel-west"), V.BLOCK
    layer = V._layer(chart, "2")
    level = V._level_of(chart, layer.step_sec)
    r0, c0 = 1313 * n, 1639 * n
    four = [[V._covers(chart, level, layer, r0 + a, c0 + b) for b in (0, n)] for a in (0, n)]
    whole = np.block(four)
    for k in range(4, n, 8):
        laid = V._covers(chart, level, layer, r0 + k, c0 + k)
        assert laid.any() and np.array_equal(laid, whole[k : k + n, k : k + n]), k


def _chart_of_its_own(region: str, manifest: dict):
    """A chart read anew, whose tiles a test may change (`load_chart` keeps one for all)."""
    from freesail.world.chart import Chart

    return Chart(region, manifest)


def _raised(chart, lat: float, lon: float, half: float, height_m: float) -> int:
    """The finest level's cells within `half` a degree of a place stood up to a height, in the
    chart's own kept tiles; the count of them."""
    level = min(chart.levels, key=lambda lv: lv.cell_sec)
    kx = half / math.cos(math.radians(lat))
    lo_r, lo_c = level.global_cell(lat - half, lon - kx)
    hi_r, hi_c = level.global_cell(lat + half, lon + kx)
    n, count = level.tile_cells, 0
    for r in range(int(lo_r), int(hi_r)):
        for c in range(int(lo_c), int(hi_c)):
            tile = level.tile(*level.corner_of_cell(r, c))
            tile.elevation[r % n, c % n] = round(height_m / tile.unit_m)
            count += 1
    return count


def _held_from_afar(layer, row: int, col: int, height_m: float) -> None:
    """A height put into a heights layer's own kept tile, at a global row and column."""
    from freesail.world.chart import HEIGHT_TILE_CELLS, HEIGHT_UNIT_M

    n = HEIGHT_TILE_CELLS
    layer._array(row // n, col // n)[row % n, col % n] = round(height_m / HEIGHT_UNIT_M)


def _filled_from_afar(chart, layer, level, tide, cells) -> int:
    """The far layer given land where it has none, as it had before the harbours' rule: at each of
    the cells that has no height, and whose ground the finer levels have whole under the highest
    tide of the place, 0.4 m over that tide. How many: a test that meets no case asks nothing."""
    from freesail.world.regimes import tide_span

    put = 0
    for r, c in cells:
        place = Position((r + 0.5) / 1200.0 - 90.0, (c + 0.5) / 1200.0 - 180.0)
        _low, high = tide_span(tide, place)
        held = layer.window(r, r + 1, c, c + 1)[0, 0]
        if np.isnan(held) and V._highest_within(chart, level, r, r + 1, c, c + 1)[0, 0] < high:
            _held_from_afar(layer, r, c, high + 0.4)
            put += 1
    return put


def test_a_ship_held_to_the_ground_is_served_so():
    """Step 9's reader: at anchor her speed through the water is the stream's past her, and the page
    carried the land by it between asks: off Roscoff it slid up to 13 m and came back each half
    minute. She is served as held while an anchor is down or she is aground, and at no other
    time."""
    from freesail.api import queries
    from freesail.ship.parts import AnchorState, ground_tackle

    w = _world(*OFF_CARTAGENA)
    bower = ground_tackle(w.ship).bowers()[0]
    stowed = bower.state
    assert "held" not in queries.snapshot(w)["ship"]
    bower.state = AnchorState.DOWN
    assert w.at_anchor and queries.snapshot(w)["ship"]["held"] is True
    bower.state = stowed
    assert "held" not in queries.snapshot(w)["ship"]
    w.ship.extra["aground"] = {"at": 0}
    assert queries.snapshot(w)["ship"]["held"] is True


def test_at_anchor_in_a_stream_she_goes_nowhere_while_it_runs_by_her():
    """The same in the lugger's road at Roscoff, sailed: she is served as held, and in half a minute
    the stream runs by her while she goes nowhere, so that the land the page stands still is where
    it is read again (measured: 10.6 m of stream and 1.1 m of her own)."""
    from freesail.api import queries
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    scenario = load_scenario(ROOT / "data" / "scenarios" / "lugger-roscoff.yaml")
    w = make_scenario_world(scenario)
    begin(w, scenario)
    w.run(300)
    assert w.at_anchor and queries.snapshot(w)["ship"]["held"] is True
    before, stream = w.position, 0.0
    for _ in range(6):
        w.run(5)
        stream += 5 * queries.snapshot(w)["ship"]["speed_through_water"] * 1852.0 / 3600.0
    _bearing, moved = bearing_and_distance(before, w.position)
    assert stream > 5.0 and moved < 0.3 * stream, (stream, moved)


def test_the_grids_are_held_while_she_lies_on_a_bands_edge():
    """The grids take one width of a degree of longitude, and one origin, over a band of latitude
    (`_ground`), so that they stand still: a ship swinging on an edge between two bands keeps the
    band she came from, and takes the next only when she is well into it. Each ship has her own,
    another ship of the one World as well (a seat's picture is read from its hull,
    `World.as_hull`)."""
    w, other = _world(37.55, -0.98), _world(37.60, -0.98)
    band = V.BAND_DEG
    middle = V._ground(w, 37.55).lat_deg
    assert abs(middle - 37.55) <= 0.5 * band
    V._BANDS.pop(w.ship)
    first = V._ground(w, middle)
    edge = middle + band / 2
    for swing in (-1e-4, 1e-4, -1e-4, 2e-4, 0.2 * band):
        assert V._ground(w, edge + swing) == first

    # the World as another hull of it reads it: her ship, the one salt
    another = SimpleNamespace(ship=other.ship, own=other.own, sail_salt=w.sail_salt, followed="v9")
    hers = V._ground(another, 37.55)
    assert another.sail_salt == w.sail_salt
    assert hers[1:] != first[1:]  # an origin of her own, in the one water
    V._BANDS.pop(other.ship)
    hers = V._ground(another, 37.60)
    assert abs(hers.lat_deg - 37.60) <= 0.5 * band
    assert V._ground(w, edge) == first
    after = V._ground(w, edge + 0.3 * band)
    assert after.lat_deg == pytest.approx(middle + band)
    # and from within the next, back over the edge, the next is held in its turn
    assert V._ground(w, edge - 0.2 * band) == after


def _rows_phase(near: dict) -> float:
    """Where the 1" layer's rows fall among the near ring's, read from what is served alone, as
    step 9's reader read them: cells 25 m deep on rows 30.9 m apart, so that some two rows of cells
    beside one another are one row of the layer, the same all along, and which they are fits one
    lie of the layer's rows (metres north of the ring's middle, within a row's depth)."""
    deep, n = V.M_PER_DEG / 3600.0, near["n"]
    centres = (np.arange(n) + 0.5) * near["cell_m"] - near["half_m"]
    a, b = near["kind"][:-1], near["kind"][1:]
    both = (a == V.BUILT) & (b == V.BUILT)
    alike = ((near["h"][:-1] == near["h"][1:]) & both).sum(axis=1) == both.sum(axis=1)
    judged = both.sum(axis=1) >= 8
    assert judged.sum() > 40
    tries = np.arange(0.0, deep, 0.25)
    rows = np.rint((centres[None, :] - tries[:, None]) / deep)
    misses = ((np.diff(rows, axis=1) == 0) != alike)[:, judged].sum(axis=1)
    fits = tries[misses == misses.min()]
    assert misses.min() <= 3, misses.min()  # of the 76 to 78 judged; up to 32 elsewhere
    turn = np.exp(2j * np.pi * fits / deep).mean()  # the middle of the fits, on the circle
    return float(np.angle(turn) / (2 * np.pi) % 1.0 * deep)


def test_the_grids_tell_no_place_on_the_chart(monkeypatch):
    """Step 9's reader: the grids counted their cells from the chart's own origin, and the heights
    change on the layer's rows, whole arc-seconds, so that how the rows fall among the cells told
    her latitude to a metre, one place in some twelve kilometres. The origin is drawn for each game,
    each ship and each band of latitude: from one place, sixteen games serve their rows lying
    anyhow among their cells; one game serves them always alike, and a replay of it as it did."""
    lat, lon = OFF_CARTAGENA
    deep = V.M_PER_DEG / 3600.0
    w = _world(lat, lon)

    def phase(salt: str) -> float:
        w.__dict__["sail_salt"] = salt
        V._BANDS.pop(w.ship, None)
        # the ring's middle is a whole count of its cells from the grids' origin
        return _rows_phase(_rings(V.coast_from(*V.what_is_asked(w)))[0])

    told = [phase(f"{i:032x}") for i in range(16)]
    quarters = np.histogram(told, bins=4, range=(0.0, deep))[0]
    assert (quarters >= 1).all() and quarters.max() <= 9, (quarters, told)
    assert phase(f"{3:032x}") == told[3]  # the one game, asked again or replayed
    # nor do the bands' edges stand at latitudes anybody could look up
    edges = set()
    for i in range(16):
        w.__dict__["sail_salt"] = f"{i:032x}"
        V._BANDS.pop(w.ship)
        edges.add(round(V._ground(w, lat).lat_deg % V.BAND_DEG, 6))
    assert len(edges) == 16
    # each band of latitude, and each ship, has an origin of its own
    here = V._ground(w, lat)
    next_band = V._ground(w, lat + 2 * V.BAND_DEG)
    assert here[1:] != next_band[1:]
    # counted from the chart's own origin, each of the games tells the one thing
    monkeypatch.setattr(V, "_drawn", lambda _w, _what: 0.0)
    plain = [phase(f"{i:032x}") for i in range(3)]
    assert max(plain) - min(plain) < 0.01


def test_the_heights_served_against_the_pilots_piece(cartagena):
    """The pilot's own piece off Cartagena (its 3" grid, SRTM's surface as the pilot cut it) and
    the heights served from the chart's layers: at each of the piece's land points within the
    middle ring, the served cell is land, or at a cliff's foot the cell beside it, and the heights
    agree in the median and the large."""
    w, served = cartagena
    piece = json.loads(PILOT_PIECE.read_text(encoding="utf-8"))
    rings = _rings(served)
    own = w.position
    box, step, rows, cols = piece["box"], piece["step_deg"], piece["rows"], piece["cols"]
    heights = piece["heights"]
    land, foot, diffs = 0, 0, []
    for r in range(0, rows, 2):
        for c in range(0, cols, 2):
            h = heights[r * cols + c]
            if h < 30.0:
                continue
            p = Position(box["south"] + r * step, box["west"] + c * step)
            tn, te = _offset(own, p)
            ring = next(x for x in rings if _cell(x, tn, te) is not None)
            ij = _cell(ring, tn, te)
            if ring["kind"][ij] == V.NONE:
                # at a cliff's foot the sample nearest the cell's own point may be the sea's, and
                # the cell beside it is land (one point of the 1,599 with six origins of the grids
                # in forty tried, none with the rest)
                i, j = ij
                assert (ring["kind"][i - 1 : i + 2, j - 1 : j + 2] != V.NONE).any(), (tn, te, h)
                foot += 1
                continue
            land += 1
            diffs.append(ring["h"][ij] - h)
    assert land > 400 and foot <= 2, (land, foot)
    # measured: 1,599 points, 6.4 m apart in the median and 26.3 m at the 90th percentile; the
    # far ring's cells keep their highest sample, so a summit's cell stands above the piece's
    d = np.abs(np.array(diffs))
    assert np.median(d) < 15.0 and np.percentile(d, 90) < 60.0, (np.median(d), np.percentile(d, 90))


def test_a_stand_in_where_the_chart_has_land_and_no_layer_and_none_where_it_has_water(cartagena):
    """Outside the built pieces the chart's land is served as the stand-in, a low shore with the
    sighted features' rises; inside them none. Each stand-in cell's middle is the chart's land
    and stands outside every built box; a cell served as nothing within reach is water there."""
    w, served = cartagena
    chart, own = w.chart, w.position
    far = _rings(served)[-1]
    stand = np.argwhere((far["kind"] == V.STAND_IN) & ~far["inside"])
    assert len(stand) > 1000
    kx = V.M_PER_DEG * math.cos(math.radians(own.lat_deg))
    built = V._layer(chart, "2").boxes

    def centre(i: int, j: int) -> Position:
        n = (i + 0.5) * far["cell_m"] - far["half_m"] + far["mid_m"][0]
        e = (j + 0.5) * far["cell_m"] - far["half_m"] + far["mid_m"][1]
        return Position(own.lat_deg + n / V.M_PER_DEG, own.lon_deg + e / kx)

    sub = V.RINGS[-1][3]

    def samples(i: int, j: int) -> list[Position]:
        """The cell's own samples, as the stand-in was read from them."""
        c = centre(i, j)
        step = far["cell_m"] / sub
        return [
            Position(
                c.lat_deg + ((a + 0.5) * step - far["cell_m"] / 2) / V.M_PER_DEG,
                c.lon_deg + ((b + 0.5) * step - far["cell_m"] / 2) / kx,
            )
            for a in range(sub)
            for b in range(sub)
        ]

    def land(p: Position) -> bool:
        e = chart.elevation_at(p)
        return e is not None and e >= 0.0

    rng = np.random.default_rng(7)
    for i, j in stand[rng.choice(len(stand), 150, replace=False)]:
        p = centre(int(i), int(j))
        assert not any(
            b["south"] <= p.lat_deg <= b["north"] and b["west"] <= p.lon_deg <= b["east"]
            for b in built
        )
        assert any(land(q) for q in samples(int(i), int(j))), (i, j)
    # a cell served as nothing, within the lookout's horizon, is water at all its samples
    c_m = (np.arange(far["n"]) + 0.5) * far["cell_m"] - far["half_m"]
    n_m, e_m = c_m + far["mid_m"][0], c_m + far["mid_m"][1]
    near_enough = np.hypot(n_m[:, None], e_m[None, :]) < 15_000.0
    water = np.argwhere((far["kind"] == V.NONE) & near_enough & ~far["inside"])
    picked = water[rng.choice(len(water), 150, replace=False)]
    wet = [not any(land(q) for q in samples(int(i), int(j))) for i, j in picked]
    assert np.mean(wet) > 0.97, np.mean(wet)
    # a sighted feature's rise stands in the stand-in at its height, Cabezo de Roldán's 483 m
    roldan = chart.features["cabezo-de-roldan"]
    tn, te = _offset(own, Position(roldan.lat_deg, roldan.lon_deg))
    ring = next(x for x in _rings(served) if _cell(x, tn, te) is not None)
    i, j = _cell(ring, tn, te)
    top = ring["h"][max(0, i - 1) : i + 2, max(0, j - 1) : j + 2].max()
    assert top > 300.0


def test_the_coast_served_names_no_place_and_no_degree(cartagena):
    """The payload test for the coast: its fields are the rings' metres, counts and arrays and
    the tick, and each ring's middle from her in whole metres, within half a cell of the ring
    beyond, so that it is her place in one cell of an unnamed grid and no more; no latitude or
    longitude, no step in degrees, no name or id of the chart's features, and no box."""
    w, served = cartagena
    # and the marks in sight, as solids with no name (package 155; tests/test_marks_in_sight.py)
    assert set(served) == {"tick", "rings", "marks"}
    for r in served["rings"]:
        assert set(r) == {"half_m", "cell_m", "mid_m", "n", "kinds", "heights_dm"}
        cells = [x[1] for x in V.RINGS]
        beyond = cells[min(cells.index(r["cell_m"]) + 1, len(cells) - 1)]
        assert len(r["mid_m"]) == 2
        for m in r["mid_m"]:
            assert isinstance(m, int) and abs(m) <= beyond / 2
        for k in ("half_m", "cell_m"):
            assert r[k] in {x[0] for x in V.RINGS} | {x[1] for x in V.RINGS} or k == "half_m"
    text = json.dumps(served)
    for word in ("lat", "lon", "deg", "box", "south", "north", "west", "east", "name"):
        assert f'"{word}' not in text
    for f in w.chart.features.values():
        if f.id and len(f.id) > 4:
            assert f'"{f.id}"' not in text and f.name not in text.replace(" ", "")


def test_no_coast_on_the_endless_plane():
    w = make_world(
        7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), Scenario(wind_speed_kn=12.0)
    )
    assert V.coast_view(w) is None


def test_at_a_built_pieces_edge_the_stand_in_meets_the_built_heights():
    """Where a built piece ends on land (Roldán's flank at the west edge of Cartagena's built box),
    the stand-in rises to meet the built heights over `BLEND_M` and falls back, so that no wall
    stands at the edge (the plan's section 2). Between a built cell and a stand-in cell beside
    it, measured from her near that edge: the near ring's median step 58.9 m against 138.7 m
    with the stand-in left unmet, the middle ring's 14.5 m against 111.0 m."""
    w = _world(37.585, -1.05)
    steps = []
    for r in _rings(V.coast_view(w))[:2]:
        k, h = r["kind"], r["h"]
        a, b = k[:, :-1], k[:, 1:]
        edge = ((a == V.BUILT) & (b == V.STAND_IN)) | ((a == V.STAND_IN) & (b == V.BUILT))
        assert edge.sum() > 20
        steps.append(float(np.median(np.abs(h[:, :-1] - h[:, 1:])[edge])))
    assert steps[0] < 90.0 and steps[1] < 40.0, steps


# ---------------------------------------------------------------------------
# The lead's nudge 291: by night as the lookout sees land, from her own eye, a stand-in that does
# not rise with the tide, and nothing served under the horizon
# ---------------------------------------------------------------------------


def _land_cells(served: dict) -> list[tuple[float, float, float]]:
    """Each served land cell outside the finer ring as (its nearest distance from her, its
    farthest, its height)."""
    out = []
    for r in _rings(served):
        half, cell = r["half_m"], r["cell_m"]
        for i, j in np.argwhere((r["kind"] != V.NONE) & ~r["inside"]):
            n0, e0 = i * cell - half + r["mid_m"][0], j * cell - half + r["mid_m"][1]
            ns, es = (n0, n0 + cell), (e0, e0 + cell)
            near_n = 0.0 if ns[0] <= 0.0 <= ns[1] else min(abs(ns[0]), abs(ns[1]))
            near_e = 0.0 if es[0] <= 0.0 <= es[1] else min(abs(es[0]), abs(es[1]))
            far = max(math.hypot(n, e) for n in ns for e in es)
            out.append((math.hypot(near_n, near_e), far, float(r["h"][i, j])))
    return out


def _cartagena_at(hour: int, minute: int = 0):
    from datetime import datetime

    lat, lon = OFF_CARTAGENA
    scenario = Scenario(
        wind_speed_kn=12.0,
        region="mediterranean-west",
        position={"lat_deg": lat, "lon_deg": lon},
        start_time=datetime(1805, 6, 12, hour, minute),
    )
    return _of_one_salt(make_world(7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), scenario))


def test_by_night_the_coast_is_served_as_the_lookout_sees_land_by_night(monkeypatch):
    """Must 2: off Cartagena at noon and at half past eleven at night the rings were the same,
    land out to 13.1 miles, where the lookout raises land by night at a mile (a league under a
    moon). One rule for both, `chart.land_seen_nm`: the same function, read by the coast (shown
    by giving that function another figure and the coast following it)."""
    from freesail.world import chart as C

    day, night = _cartagena_at(12), _cartagena_at(23, 30)
    assert day.daylight == "day" and night.daylight == "night"
    farthest_day = max(far for _n, far, _h in _land_cells(V.coast_view(day)))
    assert farthest_day > 5.0 * 1852.0
    seen = C.land_seen_nm(V.COAST_REACH_M / 1852.0, "night", night.lookout.moonlit) * 1852.0
    nearest_night = [n for n, _far, _h in _land_cells(V.coast_view(night))]
    assert nearest_night and max(nearest_night) <= seen, (max(nearest_night), seen)
    monkeypatch.setattr(C, "land_seen_nm", lambda limit, daylight, moonlit=False: 0.25)
    assert all(n <= 0.25 * 1852.0 for n, _f, _h in _land_cells(V.coast_view(day)))


def test_the_coast_is_seen_from_her_own_lookouts_eye_and_none_is_served_under_the_horizon(
    cartagena,
):
    """Should (f): the coast was worked from a fixed 25 m eye; it is her lookout's own. Should
    (d): no land cell is served whose height lies under the horizon from that eye at its nearest
    point; from a boat's eye (2 m) far more of the low land is under it."""
    w, _served = cartagena
    asked = V.what_is_asked(w)
    assert asked[-1] == w.lookout.height_of_eye_m
    for eye in (asked[-1], 2.0):
        served = V.coast_from(*asked[:-1], eye_m=eye)
        cells = _land_cells(served)
        under = [(n, h) for n, _f, h in cells if h + 0.05 < float(V._hidden_m(np.array(n), eye))]
        assert cells and under == [], (eye, under[:3])
    high = len(_land_cells(V.coast_from(*asked[:-1], eye_m=asked[-1])))
    low = len(_land_cells(V.coast_from(*asked[:-1], eye_m=2.0)))
    assert low < high, (low, high)


def test_the_stand_in_shore_stands_above_the_datum_whatever_the_tide(cartagena):
    """Should (c): every stand-in shore cell stood at the tide plus 3.0 m; a shore does not rise
    with the tide. It stands at `STAND_IN_M` above the chart's datum at low water and high."""
    w, _served = cartagena
    chart, lat, lon, _tide, seen, tick, held, eye = V.what_is_asked(w)
    low = _rings(V.coast_from(chart, lat, lon, 0.0, seen, tick, held, eye))
    high = _rings(V.coast_from(chart, lat, lon, 4.5, seen, tick, held, eye))
    stood = 0
    for a, b in zip(low, high, strict=True):
        both = (a["kind"] == V.STAND_IN) & (b["kind"] == V.STAND_IN)
        stood += int(both.sum())
        assert np.array_equal(a["h"][both], b["h"][both])
    assert stood > 0


def test_asks_made_together_read_the_coast_as_one_ask_does(cartagena, monkeypatch):
    """Should (e): the coast's block cache was changed outside any lock by asks that can run
    together (each is read outside the game's lock). Eight asks at once, the cache held to two
    blocks so that each evicts the others', serve what one ask alone serves, and none fails."""
    from concurrent.futures import ThreadPoolExecutor

    w, _served = cartagena
    asked = V.what_is_asked(w)
    alone = V.coast_from(*asked)
    monkeypatch.setattr(V, "BLOCKS_KEPT", 2)
    V._BLOCKS.clear()
    with ThreadPoolExecutor(max_workers=8) as pool:
        together = list(pool.map(lambda _i: V.coast_from(*asked), range(8)))
    assert all(t == alone for t in together)


# ---------------------------------------------------------------------------
# A damaged heights tile (the lead's nudge 293)
# ---------------------------------------------------------------------------


def _spoiled_chart(
    tmp_path, region: str, lat: float, lon: float, keys=("1s", "2"), within_m: float = 3500.0
):
    """A copy of the chart the region is sailed on (`chart_holding`) under `tmp_path`, never
    `data/`: its heights tiles copied, the rest linked, and in each layer of `keys` every tile
    under the square `within_m` about (lat, lon) spoiled by one byte flipped (its SHA-256 then
    not the manifest's, met as a `ChartError` when it is first read). The chart reading the copy,
    and the spoiled tiles' names."""
    import copy
    import shutil

    from freesail.world.chart import HEIGHT_TILE_CELLS, Chart, chart_holding, load_manifest

    charts = ROOT / "data" / "charts"
    root = tmp_path / "charts"
    shutil.copytree(charts / "heights", root / "heights")
    for sub in ("tiles", "features", "coast", "overrides", "works"):
        if (charts / sub).exists():
            (root / sub).symlink_to(charts / sub)
    manifest = copy.deepcopy(load_manifest(charts))
    name_of_chart = chart_holding(region)
    clean = Chart(name_of_chart, manifest, root)
    spoiled = []
    dlat = within_m / V.M_PER_DEG
    dlon = dlat / math.cos(math.radians(lat))
    for layer in clean.heights:
        if layer.key not in keys:
            continue
        n, span = HEIGHT_TILE_CELLS, int(round(layer.span_sec))
        tiles = set()
        for la in (lat - dlat, lat, lat + dlat):
            for lo in (lon - dlon, lon, lon + dlon):
                fr, fc = layer.global_index(la, lo)
                tiles.add((int(math.floor(fr)) // n, int(math.floor(fc)) // n))
        for ty, tx in sorted(tiles):
            name = f"{-90 * 3600 + ty * span}_{-180 * 3600 + tx * span}"
            path = root / "heights" / layer.key / f"{name}.npz"
            if not path.exists():
                continue  # no tile built there
            data = bytearray(path.read_bytes())
            data[len(data) // 2] ^= 0xFF
            path.write_bytes(bytes(data))
            spoiled.append(name)
    assert spoiled
    return Chart(name_of_chart, manifest, root), spoiled


def test_a_damaged_heights_tile_draws_its_coast_by_the_stand_in_and_says_so_as_the_files(
    cartagena, tmp_path
):
    """Nudge 293, the view: a heights tile whose bytes are spoiled is met mid-game as a
    `ChartError` by the coast's ask. The ask does not die, and that tile's coast is not open sea:
    within three kilometres of her every cell served as land from the whole chart is served as
    land from the spoiled copy, the built heights now the stand-in shore. The fault is served in
    the game's words as the files' (`FILES_WORDS`), naming the layer and not the tile, whose name
    is its corner in arc-seconds; the page says it once (`test_ship_gl_ships`)."""
    w, served = cartagena
    assert "files" not in served
    clean = _rings(served)[0]
    w.chart, names = _spoiled_chart(tmp_path, "mediterranean-west", *OFF_CARTAGENA)
    damaged = V.coast_view(w)
    words = damaged.get("files")
    assert words and words.startswith("The game's files want mending (")
    assert "a heights tile of layer 1s is damaged" in words, words
    assert not any(n in words or n.split("_")[0] in words for n in names), words
    # the near ring as the whole chart served it (a ring with no land in it is not served)
    near = next((r for r in _rings(damaged) if r["cell_m"] == clean["cell_m"]), None)
    assert near is not None and near["n"] == clean["n"], "open sea served where the land is"
    n, cell = near["n"], near["cell_m"]
    centres = (np.arange(n) + 0.5) * cell - near["half_m"]
    close = np.hypot(centres[:, None], centres[None, :]) <= 3000.0
    was_land = close & (clean["kind"] > V.NONE)
    assert was_land.sum() > 50 and (clean["kind"][close] == V.BUILT).any()
    assert (near["kind"][was_land] > V.NONE).all(), "open sea served where the land is"
    assert (near["kind"][was_land] == V.STAND_IN).sum() > 50
    assert not (near["kind"][close] == V.BUILT).any()
    # asked again, the same one sentence: the page, not the game, says it once
    assert V.coast_view(w)["files"] == words


def test_a_damaged_heights_tile_leaves_the_lookouts_land_as_it_is(tmp_path, monkeypatch):
    """Nudge 293, the lookout: the lookout reads the coast's outline and the chart's features,
    and no heights tile (the coast view alone reads them, above), so a spoiled tile is never met
    by her and she raises the land as she does with the chart whole: an hour off Cartagena, the
    world made on the spoiled copy from the start, her log line for line the same, nothing raised
    in error and nothing said of the files. Should her reading come to the heights (the plan's
    step 14), this is the truth that holds her to the outline there and to saying the fault
    once."""
    from freesail.world import chart as chart_module

    held = chart_module.chart_holding("mediterranean-west")
    spoiled, _names = _spoiled_chart(tmp_path, "mediterranean-west", *OFF_CARTAGENA)
    with pytest.raises(Exception, match="cannot be read"):  # the copy is spoiled, and met so
        V._read_block(spoiled, "2", *_block_of(spoiled, "2", *OFF_CARTAGENA))
    clean = _world(*OFF_CARTAGENA)
    whole = chart_module.load_chart
    monkeypatch.setattr(
        chart_module,
        "load_chart",
        lambda name, *a, **k: spoiled if name == held else whole(name, *a, **k),
    )
    spoilt = _world(*OFF_CARTAGENA)
    assert spoilt.chart is spoiled and spoilt.lookout.chart is spoiled
    clean.run(3600)
    spoilt.run(3600)
    a = [(e.tick, e.kind, e.text) for e in clean.log]
    b = [(e.tick, e.kind, e.text) for e in spoilt.log]
    assert a == b
    assert any("land" in t.lower() or "point" in t.lower() for _k, _kind, t in a), a[-5:]


def _block_of(chart, key: str, lat: float, lon: float) -> tuple[int, int]:
    layer = next(x for x in chart.heights if x.key == key)
    fr, fc = layer.global_index(lat, lon)
    return int(round(fr)) // V.BLOCK, int(round(fc)) // V.BLOCK


# ---------------------------------------------------------------------------
# The coast read while the clock runs (the lead's nudge 294, the owner's notes 3 and 10)
# ---------------------------------------------------------------------------


def _together(fn, *args):
    """`fn(*args)` from two threads at once; both results."""
    import threading

    got: list = [None, None]
    errors: list = []

    def run(i):
        try:
            got[i] = fn(*args)
        except Exception as e:  # noqa: BLE001
            errors.append(e)

    threads = [threading.Thread(target=run, args=(i,)) for i in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(60)
    assert not errors, errors
    return got


def _held_back(monkeypatch, owner, name):
    """`owner.name` made to wait for a second caller before it reads, so that two readers are
    both inside the read at once (each having missed the cache)."""
    import threading

    real = getattr(owner, name)
    gate = threading.Barrier(2, timeout=30)

    def waiting(*args, **kwargs):
        gate.wait()
        return real(*args, **kwargs)

    monkeypatch.setattr(owner, name, waiting)


def test_two_readers_of_one_block_at_once_keep_one_entry(cartagena, monkeypatch):
    """Two asks missing the same block of the coast at once each read it, and the second to
    publish takes the first's: one entry in the view's kept blocks (`viewer_coast._BLOCKS`), and
    the same figures to both (the outside reviewer's finding, nudge 294: two builders of one
    block published two). The chart's own two caches are the lead's hash's, and its tests'."""
    w, _served = cartagena
    chart = w.chart
    key = ("2", 1, 1)
    with V._BLOCKS_LOCK:
        V._BLOCKS.pop(chart, None)
    _held_back(monkeypatch, V, "_read_block")
    a, b = _together(V._block, chart, *key)
    assert a is b
    assert list(V._BLOCKS[chart]).count(key) == 1


def test_the_kept_blocks_are_changed_under_their_lock_alone(cartagena, monkeypatch):
    """Every reading and every change of the view's kept blocks, a hit put to the end and the
    oldest let go among them, is made with their lock held (`viewer_coast._BLOCKS_LOCK`): two asks
    made outside the game's lock run together, and an unguarded change is seen here at the change
    itself, whatever the two threads do."""
    w, _served = cartagena
    seen: dict[str, int] = {}

    class Watched(OrderedDict):
        def _held(self, what):
            assert V._BLOCKS_LOCK.locked(), f"the kept blocks' {what} outside their lock"
            seen[what] = seen.get(what, 0) + 1

        def get(self, *a):
            self._held("get")
            return super().get(*a)

        def __setitem__(self, *a):
            self._held("set")
            super().__setitem__(*a)

        def move_to_end(self, *a, **k):
            self._held("move")
            super().move_to_end(*a, **k)

        def popitem(self, *a, **k):
            self._held("pop")
            return super().popitem(*a, **k)

    asked = V.what_is_asked(w)
    alone = V.coast_from(*asked)
    monkeypatch.setitem(V._BLOCKS, w.chart, Watched())
    monkeypatch.setattr(V, "BLOCKS_KEPT", 2)
    assert V.coast_from(*asked) == alone
    assert min(seen.get(k, 0) for k in ("get", "set", "move", "pop")) > 0, seen


def test_a_game_taken_up_from_her_checkpoint_reads_the_same_coast(tmp_path):
    """The chart's two caches each hold a lock, and a lock cannot be written in a checkpoint: the
    coast read first, the checkpoint is written and read as before (the chart is left out of it),
    and the game taken up serves the coast she was served, cell for cell, her grids held to the
    same ground (the salt is the game's own)."""
    from freesail.core import replay

    w = _world(*ROAD_OF_BAS, region="channel-west")
    w.run(5)
    served = V.coast_view(w)
    assert served["rings"]
    path = replay.write_checkpoint(w, tmp_path / "her.checkpoint")
    _header, again = replay.read_checkpoint(path)
    assert again.ship is not w.ship  # her band of latitude is found anew
    assert V.coast_view(again) == served


def test_the_clock_ticking_beside_the_coasts_reader_never_dies():
    """The owner's notes 3 and 10: the clock died with the coast read beside it ("list.remove(x):
    x not in list"), the game with it. In the road of the Isle of Bas, where the owner lost his
    lugger, a reader asks the coast again and again as the page does (its place under the game's
    lock, the reading outside it), its block cache emptied first, while the clock ticks three
    thousand times under the lock beside it, the threads switched often: the clock never dies,
    the reader never fails, and every cache of the chart keeps each of its entries once."""
    import sys
    import threading

    from freesail.ui.server import Driver
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(ROOT / "data" / "scenarios" / "lugger-roscoff.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    d = Driver(w)
    with V._BLOCKS_LOCK:
        V._BLOCKS.pop(w.chart, None)
    stop = threading.Event()
    errors: list = []
    asks = [0]

    def reader():
        try:
            while not stop.is_set():
                with d.lock:
                    asked = V.what_is_asked(w)
                V.coast_from(*asked)
                asks[0] += 1
        except Exception as e:  # noqa: BLE001
            errors.append(e)

    was = sys.getswitchinterval()
    sys.setswitchinterval(0.00015)
    t = threading.Thread(target=reader)
    t.start()
    try:
        for _ in range(3000):
            with d.lock:
                w.tick()
    finally:
        stop.set()
        t.join(120)
        sys.setswitchinterval(was)
    assert not errors, errors
    assert asks[0] >= 2 and w.clock.tick >= 3000
    for layer in [*w.chart.levels, *w.chart.heights]:
        assert len(layer._cache) == len(layer._order) == len(set(layer._order))
        assert set(layer._cache) == set(layer._order)
