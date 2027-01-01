"""Carried fault 284: what runs past the orbit's eye is drawn.

The wheel brings the orbit's eye in among her spars and her sails, so that a face or a yard may run
from before the eye to behind it. Its depth is a straight line through the eye and behind it
(`onEye`, client/shipgl.js), so that the graphics card cuts it at the near plane; with the depth
held at the eye the card let the whole of it go, and what lies beyond it was seen through it.

- **On every ship's file,** her working sail set, from eyes all round her and from low to high, at
  the nearest the wheel comes: wherever a ray from the eye meets first a face that runs past the
  eye, that face is what is drawn, or something nearer.
- **A spar behind a board and past the eye,** built by hand: seen where it comes before the board,
  and never through it. The nudge that lays a spar over the edge of its own sail stays the few
  centimetres it is.

Skipped cleanly where Playwright, its browser, Pillow or WebGL2 is missing.
"""

from __future__ import annotations

import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from test_ship_gl import CLIENT, DAY_SUN, HARNESS, chromium  # noqa: E402
from test_ship_gl_depth import SHIPS, _sails_set  # noqa: E402


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def eye_page(gl_browser):
    """test_ship_gl.py's harness page: the stylesheet and the view's scripts."""
    pg = gl_browser.new_page(viewport={"width": 960, "height": 600})
    errors: list[str] = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.set_content(HARNESS)
    pg.add_style_tag(path=str(CLIENT / "style.css"))
    for name in (
        "units.js",
        "projection.js",
        "shipview.js",
        "rigging.js",
        "inside.js",
        "shipgl.js",
    ):
        pg.add_script_tag(path=str(CLIENT / name))
    if not pg.evaluate("() => window.ShipGL.available()"):
        pytest.skip("this Chromium gives no WebGL2")
    pg.evaluate(TOOLS)
    pg.errors = errors  # type: ignore[attr-defined]
    yield pg
    pg.close()


# What both tests use: a canvas drawn from the orbit, its eye and axes, and what is drawn at a
# pixel: the figure's number, how far it lies before the eye along its line of sight (metres,
# taken before any nudge), and whether it lies nearer than the depths' picture reaches.
TOOLS = """() => {
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const cross = (a, b) =>
    [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const cv = document.createElement("canvas");
  cv.width = 160; cv.height = 100;
  const T = Math.tan((20 * Math.PI) / 180);  // half the orbit's lens, 40 degrees high
  function seen(sk, turn, tilt, zoom, sun) {
    const how = { light: sun, shadow: false, preserve: true, orbit: { tilt: tilt, zoom: zoom } };
    window.ShipGL.render(cv, sk, turn, 0, how);
    return cv.__shipgl.last.view.orbit;
  }
  function pixel(o, p, x, y) {
    const i = 4 * (y * p.width + x), at = (b) => b[i] + 256 * b[i + 1] + 65536 * b[i + 2];
    const z = at(p.depths) / 16777215;
    const along = p.near + z * (p.far - p.near) - dot(o.eye, o.F);
    return { id: at(p.ids), along: along, short: !(z > 1e-6) };
  }
  function ray(o, p, x, y) {
    const r = ((2 * (x + 0.5)) / p.width - 1) * T * (p.width / p.height);
    const u = ((2 * (y + 0.5)) / p.height - 1) * T;
    return [0, 1, 2].map((k) => o.F[k] + o.R[k] * r + o.U[k] * u);
  }
  // how far along `d` (its share along F is 1) from `eye` the triangle [a, b - a, c - a] is met
  function met(t, eye, d) {
    const h = cross(d, t.c), a = dot(t.b, h);
    if (Math.abs(a) < 1e-12) return Infinity;
    const s = sub(eye, t.a), u = dot(s, h) / a, q = cross(s, t.b), v = dot(d, q) / a;
    return u < 0 || v < 0 || u + v > 1 ? Infinity : dot(t.c, q) / a;
  }
  window.__eye = { dot, sub, seen, pixel, ray, met, cv };
}"""

# Every eye of `d.eyes` about her: at each point of a grid whose ray meets first a face that runs
# past the eye, what is drawn there. How many such points, and those where it is not that face or
# something nearer.
PAST_THE_EYE = """(d) => {
  const K = window.__eye, G = window.ShipGL, FLOATS = 18;
  const sk = window.Projection.buildSkeleton(d.graph, d.snap), mesh = G.meshOf(sk, {});
  const faces = [], bad = [];
  let points = 0;
  [mesh.hull, mesh.rest].forEach((part) => {
    const f = part.fill.a, at = (i) => [f[i], f[i + 1], f[i + 2]];
    for (let i = 0; i + 3 * FLOATS <= part.fill.n; i += 3 * FLOATS) {
      if (f[i + 6] < 0.99) continue;
      const a = at(i), b = at(i + FLOATS), c = at(i + 2 * FLOATS);
      const face = { a: a, b: K.sub(b, a), c: K.sub(c, a), ends: [a, b, c] };
      faces.push(Object.assign(face, { out: at(i + 7), id: f[i + 13] }));
    }
  });
  for (const [turn, tilt, zoom] of d.eyes) {
    const o = K.seen(sk, turn, tilt, zoom, d.sun), near = o.clip[0];
    const past = [], rest = [];
    faces.forEach((t) => {
      const m = t.ends.map((q) => K.dot(K.sub(q, o.eye), o.F));
      (Math.min(...m) < 0 && Math.max(...m) > near ? past : rest).push(t);
    });
    if (!past.length) continue;
    const p = G.passes(K.cv);
    const first = (list, ray, best) => {
      let hit = null;
      list.forEach((t) => {
        const m = K.met(t, o.eye, ray);
        if (m < near * 1.02 || m >= best) return;
        if (K.dot(t.out, t.out) > 0 && K.dot(t.out, ray) >= 0) return;  // seen from behind
        if (o.eye[2] + m * ray[2] < 0.02) return;  // under the water
        best = m;
        hit = t;
      });
      return [hit, best];
    };
    for (let y = 2; y < p.height; y += 5) for (let x = 2; x < p.width; x += 5) {
      const ray = K.ray(o, p, x, y), [t, m] = first(past, ray, Infinity);
      if (!t || first(rest, ray, m)[0]) continue;
      points += 1;
      const got = K.pixel(o, p, x, y);
      if (!got.id || (!got.short && got.along > m + 0.12)) {
        const was = got.id ? mesh.names[got.id - 1] : null, of = mesh.names[t.id - 1];
        bad.push([turn, tilt, x, y, of.id || of.part, m, was && (was.id || was.part), got.along]);
      }
    }
  }
  return { points: points, bad: bad.length, some: bad.slice(0, 3) };
}"""

EYES = [[turn * 0.7853981634, tilt, 0.15] for tilt in (-1.3, -0.44, 0.0, 0.52) for turn in range(8)]


def test_a_face_that_runs_past_the_orbits_eye_is_drawn_on_every_ship(eye_page):
    """From the nearest the wheel comes, no face of any ship is let go because it runs on behind
    the eye: her sails, her side and her decks hide what lies beyond them there as elsewhere."""
    files = sorted(p.name for p in SHIPS.glob("*.yaml"))
    assert len(files) >= 26
    met, wrong = {}, {}
    for fname in files:
        got = eye_page.evaluate(
            PAST_THE_EYE, _sails_set(fname, True) | {"eyes": EYES, "sun": DAY_SUN}
        )
        if got["points"]:
            met[fname] = got["points"]
        if got["bad"]:
            wrong[fname] = (got["bad"], got["some"])
    assert not eye_page.errors, eye_page.errors
    assert not wrong, wrong
    # the eyes do meet it: on many of the ships, and at many points
    assert len(met) >= 12 and sum(met.values()) >= 1000, met


# A board two metres square five metres before the eye, and a spar that starts beyond it, passes
# behind it and comes on past the eye: the points the spar is drawn at, those of them the board
# should hide, and those before the board.
SPAR_PAST_A_BOARD = """(d) => {
  const K = window.__eye, turn = 0.7, tilt = 0.3, zoom = 0.2;
  const frame = [[20, 6, 30], [-20, -6, 0], [20, -6, 0], [-20, 6, 30]];
  const plank = (id, pts) => ({ kind: "hull", part: "deck", cls: "deck", id: id, pts: pts });
  let sk = { figures: [plank("first", [[1, 1, 1], [2, 1, 1], [2, 2, 1]])], frame: frame };
  let o = K.seen(sk, turn, tilt, zoom, d.sun);
  const at = (m, r, u) => [0, 1, 2].map((k) => o.eye[k] + o.F[k] * m + o.R[k] * r + o.U[k] * u);
  const board = plank("board", [at(5, -1, -1), at(5, 1, -1), at(5, 1, 1), at(5, -1, 1)]);
  const ends = [at(10, -0.6, -0.4), at(-5, 0.6 + d.off, 0.5 + d.off)];
  const spar = { kind: "spar", cls: "yard", id: "spar", state: "sound", pts: ends };
  sk = { figures: [board, spar], frame: frame };
  o = K.seen(sk, turn, tilt, zoom, d.sun);
  const p = window.ShipGL.passes(K.cv), out = { drawn: 0, through: [], before: 0 };
  for (let y = 0; y < p.height; y++) for (let x = 0; x < p.width; x++) {
    const got = K.pixel(o, p, x, y);
    if (got.id !== 2) continue;
    out.drawn += 1;
    const ray = K.ray(o, p, x, y), r = 5 * K.dot(ray, o.R), u = 5 * K.dot(ray, o.U);
    const hidden = Math.abs(r) < 0.95 && Math.abs(u) < 0.95 && got.along > 5.1;
    if (got.along < 5) out.before += 1;
    else if (hidden) out.through.push(got.along);
  }
  return out;
}"""


@pytest.mark.parametrize("off", [0.0, 0.5])
def test_a_spar_that_runs_past_the_eye_is_drawn_and_never_through_what_hides_it(eye_page, off):
    """The spar is drawn where it comes before the board, and no point of it more than the nudge
    of its layer behind the board shows through."""
    got = eye_page.evaluate(SPAR_PAST_A_BOARD, {"off": off, "sun": DAY_SUN})
    assert not eye_page.errors, eye_page.errors
    assert got["before"] > 100, got
    assert not got["through"], got
