"""Nudge 295, item 2 (V-g49, the owner's note: "The gun ports are hidden underneath the light
streak on the sides of xebec, and possibly the polacre"): every port on her side, shut or open,
is drawn by the WebGL view where the plain view draws it, over her band and her side, and not
under them.

Read from what the WebGL view draws (`ShipGL.passes`: the figure shown at each pixel): each port
on the side her eye sees, at points across its middle projected by the view's own projector,
shows its own figure. A port is a flat figure with its corners on her drawn side; where her
side rounds within its width, at her bows, her side and her band stand in front of its middle
(the polacre of war's foremost port's 0.10 m), and the view laid it only a layer nearer than
her band (0.03 m), so that the band was drawn over it. On every committed ship with ports, bare
of sail and her lines not drawn, from both beams and from four points off her bows and quarters.

Skipped cleanly where Playwright, its browser or WebGL2 is missing.
"""

from __future__ import annotations

import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from test_ship_gl import CLIENT, chromium  # noqa: E402
from test_ship_gl_depth import _state  # noqa: E402

from freesail.api import queries  # noqa: E402
from freesail.ship.loader import load_ship  # noqa: E402

SHIPS = CLIENT.parent / "data" / "ships"
FACINGS = (90.0, 270.0, 50.0, 130.0, 230.0, 310.0)  # both beams, off each bow and quarter
OWN_SIDE = ("side", "band", "wale")  # her own side's figures, never drawn over a port
ALONG = [k / 12 for k in range(2, 11)]  # shares of a port's width, clear of its edges
UP = [0.05, 0.25, 0.5, 0.75, 0.95]  # and of its height
EDGE_ON = 0.1  # where her side is seen within 6 degrees of edge on it is not judged
# four times the page's own scale, so that a point near a port's edge falls within the port
W, H = 3840, 2400

PORT_FILES = sorted(
    p.name for p in SHIPS.glob("*.yaml") if queries.ship_graph(load_ship(p)).get("ports")
)

# her ports on the side the eye sees, each at points across its middle (ALONG it and UP
# it, on its face where the view lays its fill on one, else
# on its flat figure), projected as the view projects them (the view box fitted to the canvas as
# the SVG's viewBox is), and the figure the WebGL view shows at each: where it is another, what
# that figure is
PORTS = """(d) => {
  const P = window.Projection, G = window.ShipGL;
  const sk = P.buildSkeleton(d.graph, d.snap);
  const mesh = G.meshOf(sk, {noLines: true});
  const cv = document.getElementById('gl'), out = [];
  const lerp = (a, b, t) => a.map((v, k) => v + (b[k] - v) * t);
  // the point a share `u` along a port and `v` up it, on its face between the columns and the
  // rows about it, or on its flat figure
  const across = (fig, u, v) => {
    const g = fig.face, p = fig.pts;
    if (!g) return lerp(lerp(p[0], p[1], u), lerp(p[3], p[2], u), v);
    const x = p[0][0] + (p[1][0] - p[0][0]) * u, y = v * (g.length - 1);
    const r = Math.min(Math.floor(y), g.length - 2);
    let c = 0;
    while (c < g[0].length - 2 && g[0][c + 1][0] < x) c += 1;
    const t = (x - g[0][c][0]) / (g[0][c + 1][0] - g[0][c][0]);
    return lerp(lerp(g[r][c], g[r][c + 1], t), lerp(g[r + 1][c], g[r + 1][c + 1], t), y - r);
  };
  // how far face on the eye sees her side at that point (1 square on, 0 edge on)
  const slant = (fig, u, v, eye) => {
    const e = 1e-3, a = across(fig, u, v), b = across(fig, u + e, v), c = across(fig, u, v + e);
    const g = b.map((x, k) => x - a[k]), h = c.map((x, k) => x - a[k]), o = fig.outward;
    const n = [g[1] * h[2] - g[2] * h[1], g[2] * h[0] - g[0] * h[2], g[0] * h[1] - g[1] * h[0]];
    const dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
    return -Math.sign(dot(n, o)) * dot(n, eye) / Math.hypot(...n);
  };
  d.facings.forEach((deg) => {
    const f = deg * Math.PI / 180;
    G.render(cv, sk, f, 0, {mesh: mesh, pxRatio: 1, finish: true});
    const ps = G.passes(cv), [x0, y0, w, h] = ps.box;
    const s = Math.min(ps.width / w, ps.height / h);
    const ox = (ps.width - w * s) / 2, oy = (ps.height - h * s) / 2;
    const proj = P.makeProjector(f, 0), eye = [-Math.cos(f), -Math.sin(f), 0];
    sk.figures.forEach((fig, i) => {
      const port = fig.part === 'port' || (fig.part === 'lid' && fig.cls === 'shut');
      if (fig.kind !== 'hull' || !port) return;
      const o = fig.outward;
      if (o[0] * eye[0] + o[1] * eye[1] + o[2] * eye[2] >= 0) return; // on her far side
      const over = [];
      let judged = 0;
      d.along.forEach((u) => {
        d.up.forEach((v) => {
          if (slant(fig, u, v, eye) < d.edge) return; // her side turns away from the eye there
          judged += 1;
          const q = proj(across(fig, u, v));
          const px = Math.floor((q.x - x0) * s + ox), py = Math.floor((q.y - y0) * s + oy);
          const k = ((ps.height - 1 - py) * ps.width + px) * 4;
          const num = ps.ids[k] + 256 * ps.ids[k + 1] + 65536 * ps.ids[k + 2];
          if (num === i + 1) return;
          const g = num > 0 ? sk.figures[num - 1] : null;
          // her side's own strip at the point (one reaching its place fore and aft), on which
          // the port is laid, or another figure in front of it
          const xs = g && g.pts ? g.pts.map((q) => q[0]) : [], at = across(fig, u, v)[0];
          const on = xs.length && Math.min(...xs) <= at && Math.max(...xs) >= at;
          const name = g ? g.kind + ':' + (g.part || '') + (g.side ? ':' + g.side : '') : 'none';
          over.push(name + (on || !g ? '' : ':elsewhere'));
        });
      });
      out.push({deg: deg, side: fig.side, x: +fig.at_x.toFixed(2), part: fig.part, over: over,
                judged: judged});
    });
  });
  return out;
}"""

HARNESS = (
    f'<html><body style="margin:0"><canvas id="gl" width="{W}" height="{H}" '
    f'style="width:{W}px;height:{H}px"></canvas></body></html>'
)


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_harness(gl_browser):
    """A blank page with the view's scripts and a canvas of W by H."""
    pg = gl_browser.new_page(viewport={"width": 960, "height": 600})
    errors: list[str] = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.set_content(HARNESS)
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
    pg.errors = errors  # type: ignore[attr-defined]
    yield pg
    pg.close()


@pytest.mark.parametrize("fname", PORT_FILES)
def test_every_port_is_drawn_over_her_band_and_her_side(gl_harness, fname):
    """Each port, shut or open, on the side her eye sees, from both beams and from off each bow
    and quarter, bare of sail: at no point across its middle is her own side, band or wale on
    that side, where the port is laid, drawn over it. Her quarter gallery, her transom, her head,
    or her side elsewhere where it rounds (the corvette's bow, abaft her foremost port, seen from
    her quarter), may stand in front of a port at her ends, as they do."""
    d = _state(load_ship(SHIPS / fname), 70.0, "starboard")
    got = gl_harness.evaluate(
        PORTS, {**d, "facings": list(FACINGS), "along": ALONG, "up": UP, "edge": EDGE_ON}
    )
    assert got, fname
    under = [
        r for r in got if any(o in (f"hull:{p}:{r['side']}" for p in OWN_SIDE) for o in r["over"])
    ]
    covered = [r for r in got if r["over"] and r not in under]
    points = sum(r["judged"] for r in got)
    assert points > 0.9 * len(got) * len(ALONG) * len(UP), (fname, points)
    print(f"\n{fname}: {len(got)} ports seen; under her side: {under}; covered: {covered}")
    assert not under, (fname, under[:6])
    assert not gl_harness.errors
