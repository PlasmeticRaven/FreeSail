"""Package 135, the page reader's shoulds of nudge 291 (B, 2), read from what the view's scene
makes (`client/scene.js`, step 9: the live view's and the painter's own code), not from pixels:

- **A round's flash and smoke at its own gun, on its own side:** each where her drawing puts that
  gun, the starboard's to starboard and the larboard's to larboard, the after gun's abaft the
  fore's.
- **The smoke to leeward:** its puffs carried by the air's drift, to one side of her in a wind on
  her starboard side and to the other in one on her larboard.
- **The smoke's life:** its puffs there at 20 s and gone at 31 s, past the plume's own life (30 s,
  the SVG's `PLUME_LIFE_S`).
- **A flag streams to leeward:** her flags as cloth, each fly carried along the air's drift.
- **A night signal gone when it is hauled down,** and its lanterns not lit at night's strength by
  day.
- **The coast laid where it lies from her:** the mesh's own vertices, at their true place and
  height on the chart, and on the same ground from ask to ask as she moves (`mid_m`).

Skipped cleanly where Playwright, its browser or WebGL2 is missing.
"""

from __future__ import annotations

import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from test_ship_gl import chromium, held_game, open_page  # noqa: E402


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_game(tmp_path_factory):
    """test_ship_gl.py's game, served and held."""
    yield from held_game(tmp_path_factory.mktemp("ship-gl-scene"))


# A scene made as the view makes its own, over her served snapshot with rounds, signals and a
# wind planted (`p`), read at each of `p.at`'s seconds after the snapshot's tick: her rounds'
# flashes, the smoke's rounds, its puffs (`ShipGL.smokeOf`, as the renderer lays them) and the
# air's drift, and her night signals' lanterns.
SCENE = """(p) => {
  const A = window.FreeSailApp, kept = A.state.snapshot;
  const G = window.ShipGL, P = window.Projection;
  const t = kept.tick, graph = A.state.ship;
  const snap = Object.assign({}, kept, {lights: 'none', ships: []});
  snap.rounds = (p.rounds || []).map(
    (r) => Object.assign({moment: 0, signal: false}, r, {tick: t + (r.dt || 0)}));
  snap.night_signals = (p.signals || []).map(
    (s, i) => ({key: 'k' + i, shown: s, since: t, breaks_out: t}));
  if (p.angle !== undefined) {
    snap.wind = Object.assign({}, kept.wind || {}, {apparent_angle: p.angle, apparent_speed: 6});
  }
  const sw = {on: true, flash: true, smoke: true, light: true, cloth: true, aback: true,
              hull: 'flat', sea: false, ships: false};
  const scene = window.Scene.make({ship: () => graph, sw: sw, graphs: {}, wall: () => 0});
  const sk = P.buildSkeleton(graph, snap);
  const out = {};
  (p.at || [0]).forEach((dt) => {
    const made = scene.compose(snap, sk, t + dt, {live: true});
    const sm = made.smoke;
    const puffs = sm ? G.smokeOf(sm.rounds, sm.t, 0, sm.drift) : [];
    out[dt] = {
      flashes: made.flashes.map((f) => f.at),
      smoke: sm ? sm.rounds.map((r) => r.muzzle) : [],
      // the wind's own drift, not the scene's: what leeward is
      drift: P.windVector((snap.wind || {}).apparent_angle || 0),
      puffs: puffs.map((q) => [q[0], q[1], q[2]]),
      lamps: made.night.lamps.length,
    };
  });
  const guns = graph.guns.map((g) => ({id: g.id, side: g.side, x: g.x_m, place: g.place}));
  return {out: out, guns: guns};
}"""


def _mean(points: list, k: int) -> float:
    return sum(p[k] for p in points) / len(points)


def _gun(guns, side: str, aft: bool = False) -> dict:
    broadside = sorted(
        (g for g in guns if g["side"] == side and g["place"] == "broadside"), key=lambda g: g["x"]
    )
    return broadside[0] if aft else broadside[-1]


def test_a_rounds_flash_and_smoke_are_at_its_own_gun_on_its_own_side(gl_browser, gl_game):
    """Each round's flash and its smoke's muzzle stand at its own gun: within a metre of the
    gun's place fore and aft (the next gun is two and more away), on the gun's own side
    (starboard to starboard, her y), and the after gun's abaft the fore's."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        guns = pg.evaluate(SCENE, {"rounds": []})["guns"]
        picks = {
            "starboard fore": _gun(guns, "starboard"),
            "starboard aft": _gun(guns, "starboard", aft=True),
            "larboard fore": _gun(guns, "larboard"),
        }
        at = {}
        for name, g in picks.items():
            got = pg.evaluate(SCENE, {"rounds": [{"gun": g["id"]}], "at": [0]})["out"]["0"]
            assert len(got["flashes"]) == 1 and len(got["smoke"]) == 1, (name, got)
            (flash,), (muzzle,) = got["flashes"], got["smoke"]
            side = 1 if g["side"] == "starboard" else -1
            assert flash[1] * side > 0 and muzzle[1] * side > 0, (name, flash, muzzle)
            assert abs(flash[0] - g["x"]) < 1.0 and abs(muzzle[0] - g["x"]) < 1.0, (name, g)
            at[name] = flash
        assert at["starboard aft"][0] < at["starboard fore"][0] - 5
        assert not pg.errors
    finally:
        pg.close()


def test_the_smoke_goes_to_leeward(gl_browser, gl_game):
    """In a wind on her starboard side the smoke's puffs are carried along the air's drift, and in
    one on her larboard side along it to her other side."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        guns = pg.evaluate(SCENE, {"rounds": []})["guns"]
        gun = _gun(guns, "starboard")["id"]
        moved = {}
        for angle in (1.2, -1.2):
            got = pg.evaluate(SCENE, {"rounds": [{"gun": gun}], "angle": angle, "at": [1, 12]})
            a, b = got["out"]["1"], got["out"]["12"]
            mean = [_mean(b["puffs"], k) - _mean(a["puffs"], k) for k in (0, 1)]
            drift = b["drift"]
            assert mean[0] * drift[0] + mean[1] * drift[1] > 0, (angle, mean, drift)
            moved[angle] = mean[1]
        # the two winds' sides carry the smoke to opposite sides of her
        assert moved[1.2] * moved[-1.2] < 0, moved
        assert not pg.errors
    finally:
        pg.close()


def test_the_smokes_life_is_the_plumes_own(gl_browser, gl_game):
    """The smoke's puffs are there 20 s after the round and gone at 31 s, past the plume's own
    life, 30 s, the SVG's `PLUME_LIFE_S` (the reader planted 120 s for 30, and nothing failed).
    They thin as they age, the last too faint to be drawn a little before the life is out."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        life = pg.evaluate("() => window.Projection.constants.PLUME_LIFE_S")
        assert life == 30
        gun = _gun(pg.evaluate(SCENE, {"rounds": []})["guns"], "larboard")["id"]
        got = pg.evaluate(SCENE, {"rounds": [{"gun": gun}], "at": [20, life + 1]})["out"]
        assert got["20"]["puffs"], got
        assert got[str(life + 1)]["puffs"] == [], got
        assert not pg.errors
    finally:
        pg.close()


# Her flags as cloth drawn in a wind on one side (`a`, the apparent wind's angle), and each fly's
# carry from its hoist read from the cloth the view keeps (`canvas.__shipgl.cloths`), with the
# air's drift.
FLAGS = """(a) => {
  const A = window.FreeSailApp, kept = A.state.snapshot;
  const G = window.ShipGL, P = window.Projection;
  const wind = Object.assign({}, kept.wind || {}, {apparent_angle: a, apparent_speed: 6});
  const snap = Object.assign({}, kept, {wind: wind});
  const cv = document.createElement('canvas');
  cv.width = 400;
  cv.height = 300;
  const sk = P.buildSkeleton(A.state.ship, snap);
  const made = G.render(cv, sk, Math.PI / 2, 0, {
    mesh: G.meshOf(sk, {noFlags: true}),
    cloth: {t: snap.tick, wall: 0, angle: a, speed: 6},
    finish: true,
  });
  const kept2 = (cv.__shipgl && cv.__shipgl.cloths) || {};
  const out = Object.keys(kept2).map((id) => {
    const S = kept2[id], x = S.x, nx = S.nx, ny = S.ny;
    let lu = [0, 0], fly = [0, 0];
    for (let j = 0; j < ny; j++) {
      const l = 3 * (j * nx), f = 3 * (j * nx + nx - 1);
      lu = [lu[0] + x[l] / ny, lu[1] + x[l + 1] / ny];
      fly = [fly[0] + x[f] / ny, fly[1] + x[f + 1] / ny];
    }
    return {id: id, carry: [fly[0] - lu[0], fly[1] - lu[1]]};
  });
  return {flags: out, drift: P.windVector(a), drawn: made ? made.flags : null};
}"""


def test_a_flag_streams_to_leeward(gl_browser, gl_game):
    """Each of her flags drawn as cloth, settled in a wind on her starboard side and then on her
    larboard, lies with its fly carried along the air's drift: to leeward."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        for a in (1.2, -1.2):
            got = pg.evaluate(FLAGS, a)
            assert got["drawn"] and got["flags"], got
            d = got["drift"]
            for f in got["flags"]:
                c = f["carry"]
                assert c[0] * d[0] + c[1] * d[1] > 0, (a, f, d)
        assert not pg.errors
    finally:
        pg.close()


# One scene, her signal served and then hauled down: its lanterns in each.
HAULED = """(p) => {
  const A = window.FreeSailApp, kept = A.state.snapshot, P = window.Projection;
  const t = kept.tick, graph = A.state.ship;
  const sw = {on: true, flash: true, smoke: true, light: true, cloth: false, aback: true,
              hull: 'flat', sea: false, ships: false};
  const scene = window.Scene.make({ship: () => graph, sw: sw, graphs: {}, wall: () => 0});
  const sig = {key: 'k0', shown: p, since: t, breaks_out: t};
  const up = Object.assign({}, kept, {ships: [], night_signals: [sig]});
  const down = Object.assign({}, kept, {ships: [], night_signals: []});
  const sk = P.buildSkeleton(graph, up);
  const a = scene.compose(up, sk, t + 1, {live: true}).night.lamps.length;
  const b = scene.compose(down, sk, t + 2, {live: true}).night.lamps.length;
  return [a, b];
}"""

# The lanterns' share of their night strength as the renderer lights them, the sun high and the
# sun below the horizon.
LAMP_LIGHT = """() => {
  const A = window.FreeSailApp, P = window.Projection, G = window.ShipGL;
  const sk = P.buildSkeleton(A.state.ship, A.state.snapshot);
  const cv = document.createElement('canvas');
  cv.width = 200;
  cv.height = 150;
  const at = (el) => G.render(cv, sk, Math.PI / 2, 0, {
    light: [0, Math.cos(el), Math.sin(el)], signalLamps: [[0, 0, 10]], finish: true,
  }).light.night;
  return {day: at(0.9), night: at(-0.3)};
}"""


def test_a_night_signal_is_gone_when_hauled_down_and_its_lanterns_are_faint_by_day(
    gl_browser, gl_game
):
    """Two lights at the mizzen peak served: their lanterns in the scene; the snapshot after it
    is hauled down: none. And the lanterns' light by day is a share of night's (the renderer's
    `night`, 1 at night and 0.15 by full day), not night's whole."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        shown = pg.evaluate(SCENE, {"signals": ["two lights at the mizzen peak"], "at": [1]})
        assert shown["out"]["1"]["lamps"] == 2, shown["out"]
        assert pg.evaluate(HAULED, "two lights at the mizzen peak") == [2, 0]
        night = pg.evaluate(LAMP_LIGHT)
        assert night["day"] <= 0.2 and night["night"] >= 0.9, night
        assert not pg.errors
    finally:
        pg.close()


# the vertices of the coast the view lays from what is served (`ShipGL.coastMeshOf`): each one's
# place in metres north and east of her and its height, once each (18 floats a vertex, the
# renderer's `FILL_FLOATS`)
COAST_LAID = """(served) => {
  const fill = window.ShipGL.coastMeshOf(served).part.fill;
  const seen = new Set(), out = [];
  for (let i = 0; i < fill.n; i += 18) {
    const v = [fill.a[i], fill.a[i + 1], fill.a[i + 2]], key = v.join();
    if (!seen.has(key)) { seen.add(key); out.push(v); }
  }
  return out;
}"""


def test_the_coast_is_laid_where_it_lies_from_her_and_stands_as_she_moves(gl_browser, gl_game):
    """Step 9's reader: the near ring's square has its middle up to 50 m from her (`mid_m`, the
    owner's note 1), and nothing failed with the view laying it about her instead. The vertices the
    view lays from the coast served in the road of Bas are read: each stands on the chart's own land
    at its own height, and 60 m north and 80 m east of the first place the same vertices stand on
    the same ground."""
    import math

    import numpy as np
    from test_coast_in_sight import ROAD_OF_BAS

    from freesail.api import viewer_coast as V
    from freesail.world.chart import load_chart
    from freesail.world.geo import Position

    chart, (lat, lon) = load_chart("channel-west"), ROAD_OF_BAS
    held = round(lat / V.BAND_DEG) * V.BAND_DEG
    kx = V.M_PER_DEG * math.cos(math.radians(held))
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    ground = []
    try:
        for north, east in ((0.0, 0.0), (60.0, 80.0)):
            here = (lat + north / V.M_PER_DEG, lon + east / kx)
            served = V.coast_from(chart, *here, 0.0, V.COAST_REACH_M, 0, V.Ground(held))
            served["rings"] = served["rings"][:1]  # the near ring, whose cells are 25 m
            assert max(abs(m) for m in served["rings"][0]["mid_m"]) > 10  # a middle not her own
            laid = np.array(pg.evaluate(COAST_LAID, served))
            ground.append(laid + np.array([north, east, 0.0]))
        assert not pg.errors
    finally:
        pg.close()
    first, second = ground
    high = first[first[:, 2] > 10.0]
    assert len(high) > 300
    off = []
    for n, e, h in high[:: max(1, len(high) // 300)]:
        there = chart.land_height_at(Position(lat + n / V.M_PER_DEG, lon + e / kx))
        off.append(abs(float("nan" if there is None else there) - h))
    # within 2 m, the reader's height between the samples beside the nearest sample's (measured: 93
    # in the hundred, the rest at a cliff's foot; 59 with the middle left out)
    share = np.mean(np.array(off) < 2.0)
    assert share > 0.88, share
    # on the ground the same places, to the metre the middle is served in
    again = {(round(n / 5), round(e / 5)): h for n, e, h in second}
    inner = first[np.hypot(first[:, 0], first[:, 1]) < 1500.0]
    held_still = 0
    for n, e, h in inner:
        near = [
            again.get((round(n / 5) + i, round(e / 5) + j)) for i in (-1, 0, 1) for j in (-1, 0, 1)
        ]
        held_still += any(x is not None and abs(x - h) < 0.05 for x in near)
    assert held_still == len(inner) > 1000, (held_still, len(inner))
