"""The oars of a boat and the sweeps of a ship, drawn as they are pulled (package 135, the oars;
docs/design/Brief-Package135-Oars.md; client/oars.js).

One stroke for both, where the game's clock says; what is drawn is what is true (not pulled, no
stroke; lying on them, held out level; as many pulling as are manned; laid in, none); the blade in
the water where the water is; and both views, and a model's picture, draw them, hers, a boat's and
another ship's. Nothing of the drawing is read by what moves her (freesail/physics/oars.py).
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import pytest

from freesail.api import queries
from freesail.ship.loader import load_ship
from tests.test_view_geometry import NODE, make_ship, needs_node, run_js, ship_state

ROOT = Path(__file__).resolve().parents[1]
CLIENT = ROOT / "client"
SWEPT = {
    "xebec": 16,
    "brig": 16,
    "cutter": 8,
    "privateer-schooner": 12,
    "hermaphrodite-brig": 22,
    "corvette-20": 14,
    "polacre-of-war": 12,
    "coastguard-tartane": 24,
    "lugger": 18,
    "topsail-schooner": 12,
    "frigate-36": 20,
}
BOAT = "data/ships/boat-cutter-25.yaml"
# the brig's sweep ports on her class's own sheet (docs/design/ships-design/pages-zaz4491.md, 5.7):
# feet from the after perpendicular, her main mast at 34.51 ft and 3.96 m abaft amidships
BRIG_PORTS = [
    (ft - 34.51) * 0.3048 - 3.96 for ft in (13.8, 21.9, 30.6, 39.0, 47.5, 56.2, 64.6, 71.8)
]


def block(number: int, manned: int | None = None, stroke: float = 1.0, out: bool = True) -> dict:
    """What is served of them."""
    men = number if manned is None else manned
    return {"number": number, "out": out, "manned": men, "stroke": stroke}


def state(path: str, **served) -> dict:
    """A ship's graph and a snapshot of her at the tick 0, with the oars or the sweeps `served`."""
    data = ship_state(make_ship(path))
    data["js"] = str(CLIENT / "oars.js")
    data["snap"]["tick"] = 0
    data["snap"].update(served)
    return data


def brig(**kw) -> dict:
    return state("data/ships/brig.yaml", sweeps=block(16, **kw))


def boat(**kw) -> dict:
    return state(BOAT, oars=block(8, **kw))


def oars_js(body: str):
    """`body` in Node with `O`, client/oars.js alone; what it returns."""
    script = (
        f"const O = require({json.dumps(str(CLIENT / 'oars.js'))});\n"
        f"process.stdout.write(JSON.stringify((function () {{ {body} }})()));\n"
    )
    res = subprocess.run([NODE, "-e", script], capture_output=True, text=True, timeout=60)
    assert res.returncode == 0, res.stderr
    return json.loads(res.stdout)


# -- the stroke ----------------------------------------------------------------------------------


@needs_node
def test_the_stroke_is_where_the_clock_says():
    """By the game's clock alone: the same moment the same place whatever was asked before; a whole
    stroke on, the same again; a sweep's slower than an oar's, and both slower at `easy all`."""
    got = oars_js("""
      const at = (t, k, s) => O.phaseAt(t, k, s);
      const first = at(100.3, 'oar', 1);
      at(5, 'oar', 1); at(9e5, 'sweep', 0.5);
      const S = (k, s) => 60 / O.paceOf(k, s);
      return {
        again: at(100.3, 'oar', 1) - first,
        whole: [['oar', 1], ['oar', 0.5], ['sweep', 1], ['sweep', 0.5]].map(([k, s]) => {
          const a = at(1234.5, k, s), b = at(1234.5 + S(k, s), k, s);
          const d = Math.abs(a - b);
          return Math.min(d, 1 - d);
        }),
        half: (at(7 + S('oar', 1) / 2, 'oar', 1) - at(7, 'oar', 1) + 1) % 1,
        pace: {oar: O.paceOf('oar', 1), oarEasy: O.paceOf('oar', 0.5),
               sweep: O.paceOf('sweep', 1), sweepEasy: O.paceOf('sweep', 0.5),
               none: O.paceOf('oar', 0)},
      };
    """)
    assert got["again"] == 0
    assert max(got["whole"]) < 1e-6
    assert got["half"] == pytest.approx(0.5, abs=1e-9)
    pace = got["pace"]
    assert pace["none"] == 0 < pace["sweepEasy"] < pace["sweep"] < pace["oar"]
    assert pace["sweep"] > pace["sweepEasy"] and pace["oar"] > pace["oarEasy"]


@needs_node
def test_it_is_catch_pull_feather_and_return():
    """Through one stroke: the blade goes aft while it is in the water and forward while it is out;
    upright in the pull and flat in the return; with no leap anywhere, the next catch among them."""
    got = oars_js("""
      const out = [];
      for (let i = 0; i <= 400; i++) out.push(O.strokeAt((i / 400) % 1));
      return {s: out, pull: O.constants.PULL};
    """)
    s, n = got["s"], 400
    for a, b in zip(s, s[1:], strict=False):
        assert abs(a["swing"] - b["swing"]) < 0.02
        assert abs(a["deep"] - b["deep"]) < 0.08 and abs(a["flat"] - b["flat"]) < 0.08
    pull = [q for i, q in enumerate(s[:n]) if 0.05 < i / n < got["pull"] - 0.05]
    back = [q for i, q in enumerate(s[:n]) if 0.6 < i / n < 0.84]
    assert all(q["deep"] == 1 and q["flat"] == 0 for q in pull)
    assert all(q["deep"] == 0 and q["flat"] == 1 for q in back)
    assert all(b["swing"] < a["swing"] for a, b in zip(pull, pull[1:], strict=False))
    assert all(b["swing"] > a["swing"] for a, b in zip(back, back[1:], strict=False))


# -- what is drawn is what is true ----------------------------------------------------------------

# the ends of them over the water as she lies, and how they are, at several moments of a stroke
POSES = """
  const O = require(d.js), out = [];
  for (const t of d.times || [0, 0.5, 1, 1.5, 2, 2.5, 3]) {
    out.push(P.oarPoses(d.graph, d.snap, t, d.water).map(p => ({
      state: p.state, side: p.side, x: p.place.x, place: p.place,
      tip: p.tip, hand: p.hand, high: O.highOf(p.tip, d.water || {heel: 0, lift: 0}),
      pivot: O.highOf(p.pivot, d.water || {heel: 0, lift: 0}), flat: Math.abs(p.broad[2])})));
  }
  const drawn = P.oarsDrawn(d.graph, d.snap, 0, d.water);
  return {at: out, drawn: drawn && {faces: drawn.faces.length, ropes: drawn.ropes.length}};
"""


@needs_node
@pytest.mark.parametrize("hull", [brig, boat])
def test_none_is_drawn_laid_in(tmp_path, hull):
    got = run_js(tmp_path, hull(out=False, manned=0, stroke=0.0), POSES)
    assert got["drawn"] is None and all(at == [] for at in got["at"])


@needs_node
@pytest.mark.parametrize("hull", [brig, boat])
def test_they_are_held_out_level_and_still_when_the_men_lie_on_them(tmp_path, hull):
    """And out with nobody at them: level too, and no stroke."""
    for manned, how in ((None, "lying_on"), (0, "unmanned")):
        stroke = 0.0 if manned is None else 1.0
        got = run_js(tmp_path, hull(manned=manned, stroke=stroke), POSES)
        first = got["at"][0]
        assert first and all(at == first for at in got["at"])  # still, whatever the clock
        for p in first:
            assert p["state"] == how
            assert p["high"] == pytest.approx(p["pivot"], abs=1e-6) and p["flat"] < 1e-9


@needs_node
@pytest.mark.parametrize("hull,number", [(brig, 16), (boat, 8)])
def test_as_many_pull_as_are_manned(tmp_path, hull, number):
    """The rest level and still; the manned as many a side, and amidships."""
    got = run_js(tmp_path, hull(manned=number // 2), POSES)
    for at in got["at"]:
        pulling = [p for p in at if p["state"] == "pulling"]
        idle = [p for p in at if p["state"] == "unmanned"]
        assert len(at) == number and len(pulling) == len(idle) == number // 2
        assert sum(p["side"] for p in pulling) == 0
        mid = sum(p["x"] for p in at) / number
        assert max(abs(p["x"] - mid) for p in pulling) <= min(abs(p["x"] - mid) for p in idle)
        assert idle == [p for p in got["at"][0] if p["state"] == "unmanned"]


@needs_node
@pytest.mark.parametrize("hull", [brig, boat])
def test_all_that_pull_keep_one_time(tmp_path, hull):
    """Each one's blade carried the same way fore and aft of its rowlock, both sides alike; and it
    moves."""
    got = run_js(tmp_path, hull(), POSES)
    turned = []
    for at in got["at"]:
        angles = [math.atan2(p["tip"][0] - p["x"], abs(p["tip"][1] - p["place"]["y"])) for p in at]
        assert max(angles) - min(angles) < 1e-9
        turned.append(angles[0])
    assert max(turned) - min(turned) > math.radians(20)


@needs_node
@pytest.mark.parametrize("hull", [brig, boat])
def test_the_blade_goes_into_the_water_where_the_water_is(tmp_path, hull):
    """As she heels, heaves and the seaway stands higher on one side than on the other: each
    blade's end as far under the water there in the pull, and as far over it in the return, as on
    flat water; and nothing under the water is drawn."""
    body = """
      const O = require(d.js), K = O.KINDS[d.snap.sweeps ? 'sweep' : 'oar'], out = {};
      const waters = {flat: {heel: 0, lift: 0, height: null},
        sea: {heel: 0.03, lift: 0.1, height: (x, y) => 0.1 + 0.02 * y + 0.01 * x}};
      const wetAt = (w, p) => w.height
        ? w.height(p[0], p[1] * Math.cos(w.heel) + p[2] * Math.sin(w.heel)) : 0;
      for (const name of Object.keys(waters)) {
        const w = waters[name], far = {pull: [], back: [], least: 9};
        const strokes = 60 / O.paceOf(d.snap.sweeps ? 'sweep' : 'oar', 1);
        for (let i = 0; i < 60; i++) {
          const t = (i / 60) * strokes, ph = O.phaseAt(t, d.snap.sweeps ? 'sweep' : 'oar', 1);
          const poses = P.oarPoses(d.graph, d.snap, t, w);
          for (const p of poses) {
            const over = O.highOf(p.tip, w) - wetAt(w, p.tip);
            if (ph > 0.06 && ph < 0.38) far.pull.push(over + K.dip);
            if (ph > 0.55 && ph < 0.94) far.back.push(over - K.clear);
          }
          const g = O.drawnOf(poses, d.snap, w, () => 3);
          for (const p of g.faces.filter(f => f.cls === 'oar').flatMap(f => f.pts)
            .concat(g.ropes.flatMap(r => [r.a, r.b])))
            far.least = Math.min(far.least, O.highOf(p, w) - wetAt(w, p));
        }
        const most = l => Math.max(...l.map(Math.abs));
        out[name] = {pull: most(far.pull), back: most(far.back), least: far.least};
      }
      return out;
    """
    got = run_js(tmp_path, hull(), body)
    for name, far in got.items():
        # the sea's slope under the blade is read once, a little short of its end
        assert far["pull"] < (1e-6 if name == "flat" else 0.06), (name, far)
        assert far["back"] < (1e-6 if name == "flat" else 0.06), (name, far)
        assert far["least"] > (-1e-6 if name == "flat" else -0.06), (name, far)


# -- where they stand ------------------------------------------------------------------------------


@needs_node
@pytest.mark.parametrize("name", SWEPT)
def test_each_ships_sweeps_stand_clear_of_her_gun_ports_and_within_her(tmp_path, name):
    """Every ship whose file gives her sweeps: half of them a side, at her side, in her length, none
    at a gun port, their hands short of her middle line."""
    ship = load_ship(str(ROOT / f"data/ships/{name}.yaml"))
    assert ship.spec.sweeps.number == SWEPT[name]
    data = state(f"data/ships/{name}.yaml", sweeps=block(SWEPT[name]))
    at = run_js(tmp_path, data, POSES)["at"][0]
    profile = data["graph"]["hull"]["profile"]
    rail, ports = profile["rail_m"], (profile.get("ports_m") or {}).get("upper", [])
    wide = ((profile.get("port_size_m") or {}).get("upper") or [0.0])[0]
    assert len(at) == SWEPT[name]
    for side in (1, -1):
        xs = sorted(p["x"] for p in at if p["side"] == side)
        assert len(xs) == SWEPT[name] // 2
        assert min(b - a for a, b in zip(xs, xs[1:], strict=False)) > 0.5
        assert rail[0][0] < xs[0] and xs[-1] < rail[-1][0]
        if ports:
            assert min(abs(x - p[0]) for x in xs for p in ports) > wide / 2
    # the lugger alone has no gun ports: over her rail where it is low, else through her side
    over_rail = [p["x"] for p in at if not p["place"]["port"]]
    assert bool(over_rail) == (name == "lugger")
    for p in at:
        assert abs(p["hand"][1]) < abs(p["place"]["y"]) < abs(p["tip"][1])
        assert p["hand"][1] * p["side"] > 0


@needs_node
def test_a_blade_goes_no_deeper_than_a_sweep_can_be_lowered(tmp_path):
    """Rolled far over, the sweeps of her high side are held at the steepest they go in their ports,
    their blades over the water, and never through her side or her deck."""
    data = brig()
    data["water"] = {"heel": math.radians(25), "lift": 0.5}
    at = run_js(tmp_path, data, POSES)["at"][0]
    for p in at:
        rise = (p["tip"][2] - p["place"]["z"]) / p["place"]["without"]
        assert -math.sin(math.radians(32)) - 1e-9 <= rise <= math.sin(math.radians(10)) + 1e-9
    assert any(p["high"] > 0.3 for p in at if p["side"] == -1)  # her high side's miss the water


@needs_node
def test_the_brigs_sweeps_come_out_where_her_own_sheet_has_their_ports(tmp_path):
    """The rule, one between each pair of guns and nearest amidships, against the eight her class's
    sheet draws (measured): within half a foot but for the foremost, which the sheet has a foot and
    a half abaft the middle of its gap."""
    at = run_js(tmp_path, brig(), POSES)["at"][0]
    xs = sorted(p["x"] for p in at if p["side"] == 1)
    off = [abs(a - b) for a, b in zip(xs, BRIG_PORTS, strict=True)]
    assert max(off[:-1]) < 0.16 and off[-1] < 0.46


@needs_node
@pytest.mark.parametrize("hull", [brig, boat])
def test_no_stroke_rescales_the_view(tmp_path, hull):
    """The fixed view's frame holds them wherever they are in the stroke: one box for it all."""
    data = hull()
    body = """
      const boxes = [];
      for (let t = 0; t < 8; t++) {
        d.snap.tick = t;
        const sk = P.buildSkeleton(d.graph, d.snap);
        for (const f of [0, 1, 2, 3]) {
          const b = P.project(sk, f * Math.PI / 4, 0).bounds;
          (boxes[f] = boxes[f] || []).push([b.minX, b.maxX, b.minY].map(v => v.toFixed(6)).join());
        }
      }
      return boxes.map(l => new Set(l).size);
    """
    assert run_js(tmp_path, data, body) == [1, 1, 1, 1]


# -- the views -------------------------------------------------------------------------------------


def _calm(path, **kw):
    """A world in a calm with a swell left by the wind before it, as a drawn sea needs."""
    from datetime import datetime

    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    weather = [
        {"at": "1805-06-01T10:00", "from_deg": 250, "knots": 12},
        {"at": "1805-06-01T10:20", "from_deg": 250, "knots": 12},
        {"at": "1805-06-01T10:25", "from_deg": 250, "knots": 0.5},
        {"at": "1805-06-01T20:00", "from_deg": 250, "knots": 0.5},
    ]
    start = datetime(1805, 6, 1, 10, 0)
    return make_world(7, ROOT / path, Scenario(start_time=start, weather=weather, sea=True, **kw))


@pytest.fixture(scope="module")
def swept():
    """The brig at her sweeps in a swell, as the page is served her: {graph, snap}."""
    w = _calm("data/ships/brig.yaml")
    w.run(1800)
    w.submit("sweep her")
    w.run(600)
    served = {"graph": queries.ship_graph(w.ship), "snap": queries.snapshot(w)}
    return json.loads(json.dumps(served))


@pytest.fixture(scope="module")
def page(gl_browser):
    """A page with the view's own scripts, the scene's among them."""
    from tests.test_ship_gl_depth import VIEW_SCRIPTS

    pg = gl_browser.new_page(viewport={"width": 900, "height": 700})
    pg.errors = []
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    pg.set_content("<canvas id='gl' width='900' height='600'></canvas>")
    pg.add_style_tag(path=str(CLIENT / "style.css"))
    for name in (*VIEW_SCRIPTS, "scene.js"):
        pg.add_script_tag(path=str(CLIENT / name))
    yield pg
    pg.close()


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
    from test_ship_gl import chromium

    yield from chromium()


# She drawn in the orbit at each of `a.times` after her snapshot, by the scene's own code, with
# another of her kind in sight where `a.other` says so: at each, how many of the canvas's pixels are
# a part of what the words name, and the picture's own sum; with the seaway's height and her heave
SHOWN = """(a) => {
  const P = window.Projection, G = window.ShipGL, cv = document.getElementById('gl');
  const snap = JSON.parse(JSON.stringify(a.snap));
  const other = {key: 'two', range_m: 60, heel: 0, heading: 0.4, at: [10, 45, 0],
    length_m: 27, roll_period_s: 7, snap: JSON.parse(JSON.stringify(a.snap))};
  if (a.other) {
    other.snap.sweeps = {number: 16, out: true, manned: 16, stroke: 1};
    snap.ships = [other];
  }
  const sw = {on: true, flash: true, smoke: true, light: true, cloth: false, aback: true,
    hull: '', sea: true, ships: true, rigging: false, wake: false};
  const graph2 = JSON.parse(JSON.stringify(a.graph));
  const scene = window.Scene.make({ship: () => a.graph, sw, graphs: {two: graph2}, wall: () => 0});
  const sk = P.buildSkeleton(a.graph, snap), mesh = G.meshOf(sk, {});
  return a.times.map((dt) => {
    const m = scene.compose(snap, sk, snap.tick + dt, {heaving: true});
    G.render(cv, sk, 1.2, m.heel, {mesh, orbit: {tilt: 0.35, zoom: 0.6}, others: m.others,
      heave: m.sea ? m.sea.heave : 0, waves: m.sea ? m.sea.waves : null, shadow: false,
      preserve: true});
    const ids = G.passes(cv).ids, n0 = sk.figures.length, words = cv.__shipgl.last.view.words;
    let seen = 0, sum = 0;
    for (let i = 0; i < ids.length; i += 4) {
      const n = ids[i] + 256 * ids[i + 1] + 65536 * ids[i + 2];
      if (n > n0 && /^(a sweep|an oar)(,| )/.test(words[n - n0 - 1])) { seen++; sum += i; }
    }
    const theirs = m.others.map((o) => o.mesh.oars && o.mesh.oars.key);
    return {seen, sum, key: mesh.oars && mesh.oars.key, theirs, waves: !!m.sea, words};
  });
}"""


def test_a_ship_at_her_sweeps_is_drawn_pulling_at_sea(page, swept):
    """The brig in a swell: her blades are drawn, elsewhere at the next moment of the stroke, and at
    the same moment the same; the words under the pointer say what they are."""
    got = page.evaluate(SHOWN, {**swept, "times": [0, 0.9, 1.8, 0], "other": False})
    assert all(g["waves"] and g["seen"] > 30 for g in got), got
    assert len({g["key"] for g in got}) == 3 and got[0]["key"] == got[3]["key"]
    assert got[0]["sum"] == got[3]["sum"] and got[0]["sum"] != got[1]["sum"]
    assert "a sweep, pulling" in got[0]["words"] and not page.errors


def test_another_ships_sweeps_are_drawn_and_move_in_a_time_of_their_own(page, swept):
    got = page.evaluate(SHOWN, {**swept, "times": [0, 0.9], "other": True})
    (a,), (b,) = (g["theirs"] for g in got)
    assert a and b and a != b and not page.errors
    laid_in = {**swept, "snap": {**swept["snap"], "sweeps": block(16, 0, 0.0, out=False)}}
    (none,) = page.evaluate(SHOWN, {**laid_in, "times": [0], "other": False})
    assert none["key"] is None and none["seen"] == 0


def test_the_page_pulls_a_boats_oars_with_the_clock(gl_browser, tmp_path):
    """Down in her launch with the men giving way: between one snapshot and the next her oars are
    drawn on, by the game's clock; held, they stop; and a model's picture of her has them out."""
    from test_pictures import LiveGame
    from test_ship_gl import open_page

    key = """() => { const c = document.getElementById('ship-gl').__shipgl;
      return c && c.mesh && c.mesh.oars ? c.mesh.oars.key : null; }"""
    game = LiveGame(tmp_path)
    try:
        game.driver.hold()
        for line, ticks in (("heave to", 240), ("go to the launch", 60), ("give way", 30)):
            game.driver.submit(line)
            game.driver.tick(ticks)
        pg = open_page(gl_browser, game, "?view=webgl", width=900, height=640)
        pg.wait_for_function(f"({key})() !== null", timeout=30000)
        game.driver.set_compression(1.0)
        game.driver.go()
        seen = set()
        for _ in range(60):
            seen.add((pg.evaluate("window.FreeSailApp.state.snapshot.tick"), pg.evaluate(key)))
            if max(sum(t == tick for t, _ in seen) for tick, _ in seen) >= 2:
                break
            pg.wait_for_timeout(50)
        else:
            raise AssertionError(f"her oars moved with the snapshots alone: {seen}")
        game.driver.hold()
        pg.wait_for_timeout(1500)
        still = pg.evaluate(key)
        pg.wait_for_timeout(500)
        assert still and pg.evaluate(key) == still
        assert not pg.errors
        pg.close()
    finally:
        game.close()
