"""Package 155 (docs/dev/briefs/Brief-Package155-MarksAndDangers.md): the marks and the dangers in
sight, served with the coast (`freesail/api/viewer_marks.py`, `viewer_models.py`; the key `marks` of
`GET /api/coast`) and laid by the page (`client/marks.js`).

- **What is in sight is the lookout's own rule:** a light not built in 1805 never; no rock by
  night, nor one the tide covers; and by night no light beyond the land drawn (carried fault 647).
- **Nothing is told that the eye does not tell:** no name, id, kind or degree in what is served.
- **True place and height:** each at its bearing and distance from her, its top at its entry's.
- **Every entry has a model** that the page can lay, within a count of faces.
"""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

import pytest

from freesail.api import viewer_coast as V
from freesail.api import viewer_marks as M
from freesail.api import viewer_models as models
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.chart import load_chart
from freesail.world.geo import bearing_and_distance, destination

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
DAY, NIGHT = datetime(1805, 6, 14, 11, 0), datetime(1805, 6, 14, 23, 30)
SOLIDS = {
    "turned": {"profile", "n"},
    "block": {"size", "z"},
    "gable": {"size", "z", "ends", "hip"},
    "prism": {"pts", "z", "batter", "top"},
    "wall": {"pts", "z", "thick", "closed", "teeth"},
    "bar": {"a", "b", "w"},
    "crag": {"size", "z", "form", "n", "seed", "wet", "even"},
    "hill": {"level", "run", "shore", "z", "seed"},
    "surf": {"size", "high", "n", "seed"},
}
FACES_MOST = 6_000  # the dearest model close to (measured: the abbey mount's town and walls)


@pytest.fixture(scope="module")
def chart():
    return load_chart("atlantic-east")


def _world(chart, fid: str, bearing: float, nm: float, when: datetime, region="channel-west"):
    """Her `nm` miles from a feature, on that bearing from it."""
    at = destination(chart.features[fid].position, bearing, nm * 1852.0)
    place = {"lat_deg": at.lat_deg, "lon_deg": at.lon_deg}
    sc = Scenario(wind_speed_kn=12.0, region=region, position=place, start_time=when)
    return make_world(7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), sc)


def _sights(w) -> dict[str, M.Sight]:
    return {s.feature.id: s for s in V.what_is_asked(w)[6].sights}


def _near(served: dict, w, f) -> dict:
    """The thing served where `f` truly lies from her, to 3 m in the mile and the metre."""
    bearing, dist = bearing_and_distance(w.position, f.position)
    n, e = dist * math.cos(math.radians(bearing)), dist * math.sin(math.radians(bearing))
    got = [
        m
        for m in served.get("marks", [])
        if math.hypot(m["at"][0] - n, m["at"][1] - e) <= 1.0 + dist * 3.0 / 1852.0
    ]
    assert len(got) == 1, (f.id, n, e, [m["at"] for m in served.get("marks", [])])
    return got[0]


def _drawn(chart):
    return [f for f in chart.features.values() if M._drawn_kind(f) and f.id not in M.UNDRAWN]


def test_by_day_the_eddystone_is_served_at_her_true_place_and_height(chart):
    w, f = _world(chart, "eddystone", 200.0, 1.0, DAY), chart.features["eddystone"]
    mark = _near(V.coast_view(w), w, f)
    assert "lights" not in mark  # it burns by night
    glass = [s for s in mark["solids"] if s["c"] == "glass"]
    lo, hi = glass[0]["profile"][0][1], glass[0]["profile"][-1][1]
    assert (lo + hi) / 2 == pytest.approx(f.height_m, abs=0.1)  # the lantern's middle


def test_by_night_a_light_is_served_as_far_as_land_is_drawn_and_an_unlit_one_never(chart):
    """The stopgap for carried fault 647: the lookout's rule asks nothing of the land between, and
    by night no land is drawn beyond a mile (a league under a moon) to hide a light behind it. The
    Eddystone burns within that, on her tower, and is not served from beyond it."""
    for nm, seen in ((0.8, True), (4.0, False)):
        w = _world(chart, "eddystone", 200.0, nm, NIGHT)
        assert w.daylight == "night"
        assert (nm * 1852.0 <= V.what_is_asked(w)[4]) is seen
        assert ("eddystone" in _sights(w)) is seen
    w = _world(chart, "eddystone", 200.0, 0.8, NIGHT)
    mark = _near(V.coast_view(w), w, chart.features["eddystone"])
    assert mark["solids"] and len(mark["lights"]) == 1
    assert mark["lights"][0]["at"][2] == pytest.approx(22.0, abs=0.1)
    unlit = [f for f in chart.features.values() if f.kind == "light" and not f.lit_in(1805)]
    assert len(unlit) > 50
    for f in unlit[::15]:
        for when in (DAY, NIGHT):
            w = _world(chart, f.id, 180.0, 0.5, when, "atlantic-east")
            assert f.id not in _sights(w), (f.id, when)


def test_a_light_is_served_with_what_the_eye_has_and_no_more(chart, monkeypatch):
    """The view's reader on a1a73849: the chart's range was served with each light and its place to
    the metre, where the lookout says "a light" and a bearing. It is served with how bright it
    looks, to a tenth. One seen without its tower (when the stopgap comes out) is served on its
    bearing, as high as it is seen, and at one distance for all such lights, which tells nothing."""
    f = chart.features["eddystone"]
    w = _world(chart, f.id, 200.0, 0.8, NIGHT)
    light = _near(V.coast_view(w), w, f)["lights"][0]
    assert set(light) == {"at", "bright"} and light["bright"] == 0.9
    monkeypatch.setattr(M, "_LIGHTS_TO_THEIR_RANGE", True)
    for nm in (4.0, 9.0):
        w = _world(chart, f.id, 200.0, nm, NIGHT)
        bearing, dist = bearing_and_distance(w.position, f.position)
        marks = [m for m in V.coast_view(w)["marks"] if not m["solids"]]
        n, e = min((m["at"] for m in marks), key=lambda at: abs(_off(at, bearing)))
        mark = next(m for m in marks if m["at"] == [n, e])
        assert math.hypot(n, e) == pytest.approx(V.COAST_REACH_M, abs=1.0)
        assert abs(_off((n, e), bearing)) < 0.12
        eye, k = w.lookout.height_of_eye_m, (1.0 - V.REFRACTION) / (2.0 * V.EARTH_R_M)
        up = (22.0 - k * dist**2 - eye) / dist
        drawn = (mark["lights"][0]["at"][2] - k * V.COAST_REACH_M**2 - eye) / V.COAST_REACH_M
        assert drawn == pytest.approx(up, abs=5e-5)  # a twentieth of a pixel, or so


def _off(at, bearing: float) -> float:
    """How far a place from her lies off a bearing, in degrees."""
    return (math.degrees(math.atan2(at[1], at[0])) - bearing + 180.0) % 360.0 - 180.0


@pytest.mark.parametrize(
    ("lat", "lon", "fid"),
    [(50.085, -5.50, "longships-light"), (49.9737, -5.1624, "lizard-lights")],
)
def test_on_a_dark_night_no_light_shines_through_a_hill(chart, lat, lon, fid):
    """The view's reader's two places on a1a73849: the Longships from Mount's Bay, 9.6 miles off
    through the Land's End, and the Lizard's from the east, 1.8 miles off through its own cliff. The
    lookout's rule has each in sight still, and neither is served."""
    sc = Scenario(
        wind_speed_kn=12.0,
        region="channel-west",
        position={"lat_deg": lat, "lon_deg": lon},
        start_time=datetime(1805, 6, 27, 23, 30),
    )
    w = make_world(7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), sc)
    w.run(5)
    assert w.daylight == "night" and not w.lookout.moonlit
    eye, when = w.lookout.height_of_eye_m, w.clock.ship_time
    ruled = chart.in_sight(w.position, eye, 12.0, "night", when)
    assert fid in {s.feature.id for s in ruled if s.seen_as == "light"}
    assert fid not in _sights(w)


def test_a_rock_is_served_by_day_while_the_tide_leaves_it_and_never_by_night(chart):
    """The Black Rock of Falmouth dries 3 m: served with its head so much above the water as the
    tide leaves it, and not at all once covered; the Bishop, always above water, not by night."""
    f = chart.features["black-rock-falmouth"]
    w = _world(chart, f.id, 180.0, 0.4, DAY)
    pos, when = w.position, w.clock.ship_time
    for tide, seen in ((0.5, True), (2.2, True), (3.4, False)):
        got = [s for s in chart.in_sight(pos, 20.0, 10.0, "day", when, tide_m=tide)]
        assert (f.id in {s.feature.id for s in got}) is seen
        if seen:
            drawn = M.drawing_of(
                M.Sight(f, True, False, tide, 5.0, 1.0), 700.0, 0.0, lambda n, e: 0
            )
            heads = [s["z"][1] for s in drawn["solids"] if s["t"] == "crag"]
            assert max(heads) == pytest.approx(f.dries_m - tide, abs=0.01)
    assert "bishop-rock" in _sights(_world(chart, "bishop-rock", 230.0, 0.5, DAY))
    dark = _sights(_world(chart, "bishop-rock", 230.0, 0.5, NIGHT))
    assert not [s for s in dark.values() if s.feature.kind in M.DANGERS_OF]


def test_by_night_a_building_is_seen_as_far_as_the_land_it_stands_on(chart, monkeypatch):
    """One rule for both, `chart.land_seen_nm`: with that function giving another figure, the
    castle is served within it and not beyond."""
    from freesail.world import chart as C

    w = _world(chart, "pendennis-castle", 130.0, 0.5, NIGHT)
    for miles, seen in ((1.0, True), (0.3, False)):
        monkeypatch.setattr(C, "land_seen_nm", lambda *a, _m=miles, **k: _m)
        assert ("pendennis-castle" in _sights(w)) is seen


def test_a_made_rise_takes_the_colour_of_the_land_about_it(chart):
    """The mill on Peninnis stands off the built land's edge and beside it, Dover castle on a shore
    with no height built: a rise under each, in the one's colour and the other's."""
    for fid, bearing, colour in (
        ("peninnis-mill", 170.0, "earth"),
        ("dover-castle", 160.0, "land"),
    ):
        w = _world(chart, fid, bearing, 1.0, DAY, "atlantic-east")
        mark = _near(V.coast_view(w), w, chart.features[fid])
        rises = [s for s in mark["solids"] if s["t"] == "hill"]
        assert [s["c"] for s in rises] == [colour], fid


def _rim(rims: list[float], way: float) -> float:
    """How far a figure given by its corners (`rims`, evenly about) reaches on a way between two."""
    n = len(rims)
    step = 2.0 * math.pi / n
    i = math.floor(way / step)
    a, b, t = rims[i % n], rims[(i + 1) % n], way - i * step
    return a * b * math.sin(step) / (a * math.sin(t) + b * math.sin(step - t))


def test_no_building_reaches_past_the_level_of_its_rise(chart):
    """The view's reader on 9853d001: Dover's walls reach 171 m from their middle and its rise was
    level to 90, so that its end towers stood on air, and nineteen more by less. Every building that
    may stand on a rise is put on one, on low ground, near to and far off: each corner of it lies
    within the level."""
    on_rises = set()
    for f in _drawn(chart):
        if f.kind not in M.STRUCTURES or (f.kind == "light" and not f.lit_in(1805)):
            continue
        for far in (800.0, 6000.0):
            s = M.Sight(f, True, False, 0.0, 0.0, 1.0)
            solids = M.drawing_of(s, far, 0.0, lambda n, e: 1.0)["solids"]
            hills = [q for q in solids if q["t"] == "hill"]
            if not hills:
                continue
            on_rises.add(f.id)
            for q in filter(M.stands, solids):
                for x, y in _corners(q):
                    assert math.hypot(x, y) <= _rim(hills[0]["level"], math.atan2(y, x)), (f.id, q)
    assert "dover-castle" in on_rises and len(on_rises) > 100, len(on_rises)


def _corners(s: dict) -> list[tuple[float, float]]:
    """A solid's corners in plan about its thing's middle, as the page lays them."""
    at, turn = s.get("at", [0.0, 0.0]), s.get("turn", 0.0)
    if s["t"] in ("hill", "surf"):
        return []
    if s["t"] == "bar":
        pts = [s["a"][:2], s["b"][:2]]
    elif "pts" in s:
        pts = s["pts"]
    elif s["t"] in ("block", "gable"):
        x, y = s["size"][0] / 2, s["size"][1] / 2
        pts = [(x, y), (x, -y), (-x, y), (-x, -y)]
    else:
        a, b = (max(r for r, _z in s["profile"]),) * 2 if "profile" in s else s["size"]
        ring = [2.0 * math.pi * i / 24 for i in range(24)]
        pts = [(a * math.cos(t), b * math.sin(t)) for t in ring]
    c, n = math.cos(turn), math.sin(turn)
    return [(x * c - y * n + at[0], x * n + y * c + at[1]) for x, y in pts]


ROCKS = """
const root = {}; global.window = root;
(0, eval)(require("fs").readFileSync(process.argv[1] + "/marks.js", "utf8"));
let least = Infinity, most = 0;
for (let seed = 1; seed <= 64; seed++) for (const n of [14, 20, 30]) {
  const s = { t: "crag", c: "rock", form: "table", even: true, size: [100, 100], z: [0, 20] };
  Object.assign(s, { n, seed });
  const fill = { push: (v) => {
    const r = Math.hypot(v[0], v[1]);
    if (v[2] < 20) most = Math.max(most, r), least = Math.min(least, r); // all but the summit
  } };
  root.ShipMarks.lay({ marks: [{ at: [0, 0], solids: [s] }] }, fill, 1);
}
process.stdout.write(JSON.stringify([least, most]));
"""


@pytest.mark.skipif(not NODE, reason="Node is not installed")
def test_a_rock_that_is_built_on_holds_what_stands_on_it():
    """Where no land is drawn a thing stands on a rock, made as broad as the thing (Scylla's castle
    hung past its own): in every shape the page gives one, its top keeps the share of its size that
    the rock is fitted by, and its foot runs out little past that size."""
    cmd = [NODE, "-e", ROCKS, str(ROOT / "client")]
    got = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True)
    least, most = json.loads(got.stdout)
    # between two corners of its fewest sides the top's edge lies nearer the middle than at either
    assert least * math.cos(math.pi / 14) >= 100.0 * M.ROCK_TOP and most <= 116.0, (least, most)


@pytest.mark.parametrize("part", range(4))
def test_no_rise_is_raised_over_water(chart, part):
    """Thirty of the ninety-two rises of the chart ran out over what it has as sea, the Needles
    light's over more than it had of land. Every building at its own place on the coast as drawn:
    wherever its rise reaches, land is drawn, or the building itself stands there."""
    rises, cliffs = 0, 0
    mine = [f for f in _drawn(chart) if f.kind in M.STRUCTURES][part::4]
    for f in mine:
        if f.kind == "light" and not f.lit_in(1805):
            continue
        lat, lon = f.lat_deg - 600.0 / V.M_PER_DEG, f.lon_deg
        rings = V.coast_from(chart, lat, lon, 0.0, 1700.0, 0, V.Ground(lat), 60.0)["rings"]
        sight = M.Sight(f, True, False, 0.0, 0.0, 1.0)
        kx = V.M_PER_DEG * math.cos(math.radians(lat))
        marks = M.marks_view((sight,), lat, lon, kx, V.M_PER_DEG, rings)
        hills = [s for s in marks[0]["solids"] if s["t"] == "hill"]
        if not hills:
            continue
        h, turn, drawn = hills[0], marks[0].get("turn", 0.0), M._Drawn(rings)
        rises += 1
        cliffs += "shore" in h
        most = [M.HILL_OUT * x + M.HILL_SPUR * h["run"] for x in h["level"]]
        rims = [min(a, b) for a, b in zip(most, h.get("shore", most), strict=True)]
        for k in range(120):
            way = k * math.pi / 60.0
            # what the building stands on, with the room its figure of so many sides wants
            near = [way + j * math.pi / 60.0 for j in range(-24, 25)]
            own = 1.1 * max(M.footing(marks[0]["solids"], M.np.array(near))) + 4.0
            r = _rim(rims, way)
            while r > own:
                n = 600.0 + r * math.cos(way + turn)
                assert drawn.at(n, r * math.sin(way + turn)) > 0.0, (f.id, k, r, own)
                r -= 8.0
    assert rises > 10 and cliffs > 3, (rises, cliffs)


def test_what_is_served_names_nothing(chart):
    """The payload: the keys of the page's own vocabulary and no other, no word of the chart's, no
    number finer than a tenth of a metre (a rock's head a hundredth) but a turn's."""
    w = _world(chart, "pendennis-castle", 130.0, 0.5, DAY)
    served = V.coast_view(w)
    assert len(served["marks"]) >= 5
    for mark in served["marks"]:
        assert set(mark) <= {"at", "turn", "solids", "lights"}
        assert all(isinstance(x, int) for x in mark["at"])
        for s in mark["solids"]:
            assert set(s) <= SOLIDS[s["t"]] | {"t", "c", "at", "turn"}, s
            if "seed" in s:
                assert 1 <= s["seed"] <= M.SHAPES
    text = json.dumps(served["marks"])
    assert not re.search(r'"(lat|lon|deg|box|name|id|kind|south|north|west|east)', text)
    words = set(re.findall(r'"([a-z]+)"', text))
    for f in chart.features.values():
        assert f'"{f.id}"' not in text and f.name not in text
    assert not words & (M.STRUCTURES | M.DANGERS_OF - {"rock"}), words  # a stone's colour is `rock`


def test_the_tables_name_only_the_charts_entries_of_their_kinds(chart):
    kinds = ((M.LIGHTS, {"light"}), (M.DANGERS, M.DANGERS_OF), (M.BUILDINGS, M.STRUCTURES))
    for table, of in (*kinds, (M.UNDRAWN, M.STRUCTURES)):
        for fid in table:
            assert chart.features[fid].kind in of, fid
    for f in _drawn(chart):
        assert f.kind in models.PLAIN, f.kind
        if f.kind == "light":
            assert not (f.id in M.LIGHTS and not f.lit_in(1805)), f.id


def _tops(mark: dict) -> float:
    top = 0.0
    for s in mark["solids"]:
        if s["t"] == "turned":
            top = max(top, *(z for _r, z in s["profile"]))
        elif s["t"] == "bar":
            top = max(top, s["a"][2], s["b"][2])
        elif "z" in s:
            top = max(top, s["z"][1])
    return top


def test_every_models_top_stands_where_its_entry_puts_it(chart):
    """On ground that leaves it room, each building's top is its entry's height, a light's lantern
    is, and a rock's head: above it only what stands on a top (a cupola, a staff, battlements)."""
    for f in _drawn(chart):
        if f.kind == "light" and not f.lit_in(1805):
            continue
        burning = f.kind == "light"
        danger = f.kind in M.DANGERS_OF
        if danger and f.covered(0.0):
            continue
        ground = 0.0 if danger or f.kind == "island" else max(f.height - 12.0, 0.0)
        s = M.Sight(f, True, burning, 0.0, 0.0, 1.0)
        mark = M.drawing_of(s, 3000.0, 0.0, lambda n, e, g=ground: g)
        assert mark and mark["solids"], f.id
        if burning:
            high = max(q["at"][2] for q in mark["lights"])
            if f.id != "st-vincent-convent-light":  # the lamp is in the tower, under its roof
                assert high == pytest.approx(max(f.height, high), abs=0.06), f.id
            assert high >= f.height - 2.3, f.id
        elif danger or f.kind == "island":
            rocks = [q["z"][1] for q in mark["solids"] if q["t"] == "crag"]
            if f.id != "la-conchee" and rocks:  # a fort upon its rock
                head = models.head_now(s)[0] if danger else f.height
                assert max(rocks) == pytest.approx(head, abs=0.011), f.id
        else:
            assert _tops(mark) >= f.height - 0.3, (f.id, _tops(mark), f.height)


LAY = """
const root = {}; global.window = root;
(0, eval)(require("fs").readFileSync(process.argv[1] + "/marks.js", "utf8"));
const out = [], marks = JSON.parse(require("fs").readFileSync(0, "utf8"));
for (const m of marks) {
  let n = 0, bad = 0, top = 0;
  const fill = { push: (v) => {
    n++; top = Math.max(top, v[2]);
    if (v.length !== 18 || v.some((x) => !Number.isFinite(x))) bad++;
  } };
  const got = root.ShipMarks.lay({ marks: [m] }, fill, 1);
  out.push({ faces: n / 3, bad, top, said: got });
}
const t = (q) => [0, 15, 30, 45].map((s) => root.ShipMarks.shownAt(q, s));
process.stdout.write(JSON.stringify({ laid: out, turning: t({ every: 60 }), steady: t({}) }));
"""


@pytest.mark.skipif(not NODE, reason="Node is not installed")
def test_the_page_lays_every_model_within_its_count_of_faces(chart):
    marks, ids = [], []
    for f in _drawn(chart):
        if f.kind == "light" and not f.lit_in(1805):
            continue
        if f.covered(-1.0):
            continue
        s, ground = M.Sight(f, True, f.kind == "light", -1.0, 4.0, 2.0), max(f.height - 15, 0)
        marks.append(M.drawing_of(s, 800.0, 300.0, lambda n, e, g=ground: g))
        ids.append(f.id)
    got = subprocess.run(
        [NODE, "-e", LAY, str(ROOT / "client")],
        input=json.dumps(marks),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    out = json.loads(got.stdout)
    for fid, laid in zip(ids, out["laid"], strict=True):
        assert laid["bad"] == 0 and 0 < laid["faces"] <= FACES_MOST, (fid, laid)
        assert laid["said"]["tris"] == laid["faces"]
    # a light that turns once in a minute is gone and comes; one that is fixed is as it was
    assert out["turning"][0] == pytest.approx(0.0) and out["turning"][2] == pytest.approx(1.0)
    assert out["steady"] == [1, 1, 1, 1]


def test_the_sides_of_a_look_change_nothing(chart):
    """Asked twice, the same; and asking moves nothing of the World's."""
    w = _world(chart, "st-mawes-castle", 240.0, 0.5, DAY)
    before = w.digest() if hasattr(w, "digest") else None
    assert V.coast_view(w) == V.coast_view(w)
    if before is not None:
        assert w.digest() == before
