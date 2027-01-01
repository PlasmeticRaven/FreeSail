"""Where she meets the water (package 135, the frigate's trial, step 3;
docs/design/Plan-Package135-Frigate.md; `client/water.js`, `ShipGL`'s `waterPass`).

- **Her road** comes of her heading and her way through the water alone: straight astern at first,
  bending as she turns, to windward of her as she makes leeway; the same however often it is drawn;
  ageing while she lies still; begun again after a leap of the clock, not for a hair's step back.
- **Nothing of her place** is in what the view is given, and a snapshot without one draws the same.
- **Her waterline** is where the water reaches, heeled and with her bow wave up her flare: wider on
  the lee bow than on the weather one.
- **The drawing**: no way on, no wave and no foam, the sea as it was to the last pixel; with way on,
  white water at her bows and astern of her; her side darker where it is wet and no higher.
- **Any other ship** has none of it.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from test_inside import _guns
from test_rigging import FRIGATE, _files, _node, needs_node
from test_ship_gl_depth import CLIENT, VIEW_SCRIPTS, _sails_set

HEADER = "const W = require(d.water), rad = Math.PI / 180;\n"


def _road(tmp_path, body: str, **extra):
    return _node(tmp_path, {"water": str(CLIENT / "water.js"), **extra}, HEADER + body)


@needs_node
def test_her_road_lies_straight_astern_and_bends_as_she_turns(tmp_path):
    got = _road(
        tmp_path,
        """
  const tr = W.track(); W.follow(tr, 0, [4, 0]);
  const straight = W.road(tr, 0, [4, 0], 20);
  let h = 0;
  const way = () => [4 * Math.cos(h), 4 * Math.sin(h)];
  for (let t = 1; t <= 60; t++) { h = 1.5 * t * rad; W.follow(tr, t, way()); }
  return {straight, turned: W.road(tr, h, way(), 20)};
""",
    )
    xs = [p[0] for p in got["straight"]]
    assert xs[0] == pytest.approx(20) and xs == sorted(xs, reverse=True)
    assert -350 < xs[-1] <= -335 and all(abs(p[1]) < 1e-6 for p in got["straight"])
    # a quarter of a circle to starboard: she came from astern and to starboard of where she heads
    turned = {round(p[2]): p for p in got["turned"]}
    radius = 4 / math.radians(1.5)
    x, y = turned[240][:2]
    assert math.hypot(x + radius, y - radius) < 4.0, (
        "the turn's beginning, its radius off both ways"
    )
    far = got["turned"][-1]
    assert far[1] > radius + 80 and far[0] == pytest.approx(x, abs=3.0), "and straight before it"


@needs_node
def test_her_road_lies_to_windward_as_she_makes_leeway(tmp_path):
    """Set five degrees to starboard of where she points, she leaves it on her larboard quarter."""
    got = _road(
        tmp_path,
        """
  const snap = {ship: {heading: 0.7, speed_through_water: 3.6, leeway: 5 * rad}};
  const tr = W.track(), way = W.wayOf(snap); W.follow(tr, 0, way);
  const by = {ship: snap.ship, seaway: {way: [1, 2]}};
  return {v: Math.hypot(way[0], way[1]), road: W.road(tr, 0.7, way, 0),
    served: W.wayOf(by), none: W.wayOf({ship: {}})};
""",
    )
    assert got["v"] == pytest.approx(3.6), "her speed is served in metres a second"
    x, y = got["road"][-1][:2]
    assert x < -300 and math.degrees(math.atan2(y, x)) % 360 == pytest.approx(185, abs=0.1)
    assert got["served"] == [1, 2] and got["none"] == [0, 0]


@needs_node
def test_the_road_is_the_same_however_often_it_is_drawn_and_ages_while_she_lies_still(tmp_path):
    got = _road(
        tmp_path,
        """
  const at = (step) => { const tr = W.track(); W.follow(tr, 0, [3, 0]);
    for (let t = step; t <= 40 + 1e-9; t += step) { const h = 0.02 * Math.floor(t / 10);
      W.follow(tr, t, [3 * Math.cos(h), 3 * Math.sin(h)]); }
    return W.road(tr, 0, [3, 0], 0).filter(p => p[2] >= 20 && p[2] < 100); };
  // the metres run by then are the water's own: a piece of the road keeps its figure as she goes on
  const on = W.track(); W.follow(on, 0, [3, 0]);
  for (let t = 1; t <= 30; t++) W.follow(on, t, [3, 0]);
  const mark = (p) => [Math.round(p[0] + on.at[0]), Math.round(p[5] * 1000) / 1000];
  const early = W.road(on, 0, [3, 0], 0).map(mark);
  for (let t = 31; t <= 45; t++) W.follow(on, t, [3, 0]);
  const late = W.road(on, 0, [3, 0], 0).map(mark);
  const tr = W.track(); W.follow(tr, 0, [3, 0]);
  const was = W.road(tr, 0, [3, 0], 0)[5];
  for (let t = 1; t <= 50; t++) W.follow(tr, t, [0, 0]);
  const now = W.road(tr, 0, [0, 0], 0)[5];
  W.follow(tr, 49.5, [3, 0]);
  const kept = tr.t; W.follow(tr, 20, [0, 3]);
  const back = tr.points[0].slice(0, 2); W.follow(tr, 500, [3, 0]);
  const leapt = tr.points[0].slice(0, 2);
  return {often: at(0.1), seldom: at(5), was, now, kept, back, leapt, early, late};
""",
    )
    often = np.array([p[:2] for p in got["often"]])
    for p in got["seldom"]:
        assert np.min(np.hypot(*(often - p[:2]).T)) < 3.0
    assert got["now"][:2] == pytest.approx(got["was"][:2])
    assert got["now"][4] == pytest.approx(got["was"][4] + 50, abs=1e-6)
    early, late = dict(map(tuple, got["early"][2:])), dict(map(tuple, got["late"][2:]))
    same = early.keys() & late.keys()
    assert len(same) > 40 and all(early[x] == pytest.approx(late[x], abs=0.01) for x in same)
    assert got["kept"] == 50, "a hair's step back of the page's clock begins nothing again"
    assert got["back"] == pytest.approx([0, -5]) and got["leapt"] == pytest.approx([-5, 0])


@needs_node
def test_nothing_of_her_place_is_asked_for_or_told(tmp_path):
    """What the view is given of the water, for a snapshot with a place and for one with none: the
    same to the last figure, and no more than what is listed here."""
    data = _sails_set(FRIGATE, True)
    got = _road(
        tmp_path,
        """
  const ship = {heading: 1, heel: 0.1, speed_through_water: 3, leeway: 0.05};
  const one = (extra) => { const tr = W.track(); tr.id = 1;
    return W.about(tr, d.graph, {ship: Object.assign({}, ship, extra)}, 10, null); };
  return [one({}), one({lat_deg: 36.1, lon_deg: -5.4, position: [36.1, -5.4], x: 900, y: 70})];
""",
        graph=data["graph"],
    )
    assert got[0] == got[1]
    known = "key road line breadths heading at v bow share most wave lean wet"
    assert set(got[0]) == set(known.split())
    assert got[0]["at"] == [0, 0], "metres from where the page began to look"


@needs_node
def test_the_water_meets_her_farther_out_on_the_lee_bow(tmp_path):
    data = _sails_set(FRIGATE, True)
    got = _road(
        tmp_path,
        """
  const line = W.lineOf(d.graph.hull), n = line.breadths.length, v = 4.2;
  const at = (heel, lean) => W.breadthsAt(d.graph.hull, line, heel, W.bowWave(v), W.waveM(v), lean);
  return {line, n, upright: at(0, 0), heeled: at(6 * rad, 0.3), waves: [2, 4, 8].map(W.waveM),
    bow: [0, 0.2, 2, 4, 40].map(W.bowWave)};
""",
        graph=data["graph"],
    )
    line, n = got["line"], got["n"]
    assert -23 < line["aft"] < -20 and 20 < line["fore"] < 24 and 5.5 < line["half"] < 6.1
    for i in range(n):
        assert got["upright"][i] == pytest.approx(got["upright"][n + i])
    bow = range(n - 6, n - 1)
    lee = sum(got["heeled"][i] for i in bow)
    weather = sum(got["heeled"][n + i] for i in bow)
    assert lee > weather + 1.0
    # the deep water's own law, the seaway's: four times as long for twice the way
    assert got["waves"][1] == pytest.approx(2 * math.pi * 16 / 9.81)
    assert got["waves"][2] == pytest.approx(4 * got["waves"][1])
    assert got["bow"][:2] == [0, 0] and got["bow"][2] < got["bow"][3] < got["bow"][4] <= 1.8


SEA = """(a) => {
  const P = Projection, G = ShipGL, cv = document.getElementById('gl') || document.body
    .appendChild(Object.assign(document.createElement('canvas'),
      {id: 'gl', width: 640, height: 400}));
  cv.style.width = '640px'; cv.style.height = '400px';
  const s = Inside.opened(a.graph, P.buildSkeleton(a.graph, a.snap)), mesh = G.meshOf(s, {});
  const v = a.look.map((q, i) => q - a.eye[i]);
  const deck = {at: a.eye, turn: Math.atan2(v[1], v[0]),
    rise: Math.atan2(v[2], Math.hypot(v[0], v[1])), glass: 0};
  const shot = (v) => {
    const snap = {ship: {heading: 0, heel: 0, speed_through_water: v, leeway: 0}};
    const water = v === null ? null : Water.about(Water.track(), a.graph, snap, 50, null);
    const r = G.render(cv, s, 0, 0, {mesh, deck, water, light: a.sun, shadow: false, wind: 4,
      haze: 30000, finish: true, preserve: true});
    return r ? cv.toDataURL() : String(G.failed(cv));
  };
  return (a.ways || [null, 0, 4.1]).map(shot);  // none of it, lying still, and at eight knots
}"""


@pytest.fixture(scope="module")
def water_page():
    from test_ship_gl import chromium

    for browser in chromium():
        pg = browser.new_page()
        pg.set_content("<html><body></body></html>")
        pg.add_style_tag(path=str(CLIENT / "style.css"))
        for name in VIEW_SCRIPTS:
            pg.add_script_tag(path=str(CLIENT / name))
        yield pg


def _seen(page, eye: list[float], look: list[float], ways=None) -> list[np.ndarray]:
    from test_ship_gl import DAY_SUN, decode

    data = _guns(_sails_set(FRIGATE, False), "secured")
    got = page.evaluate(SEA, {**data, "sun": DAY_SUN, "eye": eye, "look": look, "ways": ways})
    return [decode(u)[..., :3] for u in got]


def test_no_way_on_raises_nothing_and_way_on_leaves_a_road_astern(water_page):
    """The sea astern of her, seen from over her taffrail: lying still, what it was with none of
    this, to the last pixel; at eight knots, streaks of white on the road, not white all over (the
    owner's V-g84, "Soften the wake"), and nothing beside it."""
    none, still, going = _seen(water_page, [-30.0, 0.0, 12.0], [-70.0, 0.0, 0.0])
    assert np.array_equal(none, still)
    brighter = going.mean(axis=2) - none.mean(axis=2)
    road, beside = brighter[200:400, 260:380], brighter[200:400, :60]
    streaks = (road > 20).mean()
    assert 0.03 < streaks < 0.4 and np.percentile(road, 99) > 35, streaks
    assert abs(beside.mean()) < 4


def test_her_foam_goes_by_her_speed(water_page):
    """Next to nothing at three knots, clear at eight, strong at eleven (V-g84): what is white of
    the sea off her larboard side and astern, seen from over her quarter."""
    eye, look = [-45.0, -40.0, 34.0], [-12.0, -6.0, 0.0]
    knots = [None, 3 * 0.5144, 8 * 0.5144, 11 * 0.5144]
    none, *going = (p.mean(axis=2) for p in _seen(water_page, eye, look, knots))
    white = [int((p - none > 25).sum()) for p in going]
    assert white[0] < 60 and white[1] > 1200 and white[2] > 1.5 * white[1], white


def test_no_hair_line_is_drawn_where_her_wave_passes_through_the_seas_level(water_page):
    """Looked at along the water off her larboard quarter, at eleven knots and clear of her foam:
    the sea's shade goes smoothly from pixel to pixel (measured 2.0 at the most). Her wave's slopes,
    once left out where its height is nought, drew its contour there as a line of bare sea (7.0)."""
    eye, look = [-18.0, -50.0, 6.0], [-20.0, -26.0, 0.0]
    none, going = (p.mean(axis=2) for p in _seen(water_page, eye, look, [None, 11 * 0.5144]))
    hers = (going - none)[210:390, 20:620]
    bend = np.abs(hers[:, 4:] - 2 * hers[:, 2:-2] + hers[:, :-4])
    assert np.abs(hers).max() > 3.0, "her waves are there"
    assert bend.max() < 4.0, bend.max()


def test_her_bow_wave_and_her_wet_side(water_page):
    """Her larboard bow from off it: white water where there was none, and the lowest of her side
    darker where it is wet, her side over that as it was."""
    none, still, going = _seen(water_page, [20.0, -16.0, 3.0], [13.0, -4.0, 1.4])
    assert (going.mean(axis=2) - still.mean(axis=2)).max() > 60
    top, rows = none[:130], slice(130, 400)
    assert np.array_equal(top, still[:130]) and np.array_equal(top, going[:130])
    was, wet = none.mean(axis=2)[rows], still.mean(axis=2)[rows]
    dark = was > 8  # her lowest strake is near black: by the share of it that is left
    share = wet[dark] / was[dark]
    # most of what is changed is darker; where it is seen at a glance it gives the sky back
    darker, lighter = (share < 0.98).sum(), (share > 1.02).sum()
    assert 0.5 < share.min() < 0.8 and (share < 0.85).sum() > 200 and darker > 3 * lighter


@needs_node
@pytest.mark.parametrize("path", [p.name for p in _files()])
def test_every_ships_waterline_can_be_had_and_only_the_frigate_is_given_the_water(tmp_path, path):
    data = _sails_set(path, False)
    got = _road(
        tmp_path,
        """
  const P = require(d.water.replace('water.js', 'projection.js'));
  const I = require(d.water.replace('water.js', 'inside.js'));
  return {line: W.lineOf(d.graph.hull),
    opened: !!I.opened(d.graph, P.buildSkeleton(d.graph, d.snap)).opened};
""",
        graph=data["graph"],
        snap=data["snap"],
    )
    # by her own size, an 11-foot yawl's as a three-decker's: over the 48 files it is 0.89 to 0.98
    # of her length along the rail, and its breadth 0.82 to 1.02 of her filed breadth
    line, hull = got["line"], data["graph"]["hull"]
    rail = hull["profile"]["rail_m"]
    assert 0.85 < (line["fore"] - line["aft"]) / (rail[-1][0] - rail[0][0]) < 1.0
    assert 0.78 < 2 * line["half"] / hull["beam_m"] < 1.05
    assert got["opened"] == (path == FRIGATE)


def test_her_speed_as_the_game_serves_it_is_the_length_of_her_served_way():
    """The two roads `wayOf` has to her way through the water are one: a game's own snapshot, the
    frigate under sail (the speed once taken for knots, which halved it)."""
    from test_seaway import _pose

    from freesail.api import queries

    w = _pose()
    w.run(120)
    snap = queries.snapshot(w)
    north, east = snap["seaway"]["way"]
    ship = snap["ship"]
    assert ship["speed_through_water"] > 1.0
    assert math.hypot(north, east) == pytest.approx(ship["speed_through_water"], abs=0.01)
    to = ship["heading"] + ship["leeway"]
    assert math.cos(to - math.atan2(east, north)) == pytest.approx(1, abs=1e-4)
