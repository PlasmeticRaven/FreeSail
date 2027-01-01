"""Carried fault 246, item 5: her side's plates meet, and no light comes through between them; and
her light band is painted over her side and her wales, as the plain view paints it.

Her side is laid in strips from station to station, each cut at its own outline's heights. Along
the seam two strips share, one had a corner where the other had a straight edge; rounded to the
card's numbers the two missed each other by a hair, and the sky showed through her in single
pixels: "a few one-pixel pale specks on her dark side". The xebec's side is black, so hers were
the ones seen; every ship had them, 626 in six views of the 26 files' hulls, the lugger 110.

Read from what the view lays (`ShipGL.meshOf`, the triangles it draws, each carrying its figure's
number), for every ship; and from the picture of the hulls that showed the most.

Skipped cleanly where Playwright, its browser or WebGL2 is missing.
"""

from __future__ import annotations

import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from test_ship_gl import CLIENT, HARNESS, chromium, decode  # noqa: E402
from test_ship_gl_depth import _state  # noqa: E402

from freesail.api import queries  # noqa: E402
from freesail.ship.loader import load_ship  # noqa: E402

SHIPS = CLIENT.parent / "data" / "ships"
FILES = sorted(p.name for p in SHIPS.glob("*.yaml"))
HOLED = ("lugger.yaml", "seventy-four.yaml", "smack.yaml", "xebec.yaml")  # the most, and hers
FACINGS = (40.0, 60.0, 120.0, 240.0, 300.0)  # off her bows and quarters
W, H = 1920, 1200
SAME_AREA = 1e-6  # her plates' area against her strips' own, a share: the card's rounding


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_harness(gl_browser):
    """test_ship_gl.py's harness page, its canvas W by H."""
    pg = gl_browser.new_page(viewport={"width": W, "height": 2 * H})
    errors: list[str] = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.set_content(HARNESS.replace("960", str(W)).replace("600", str(H)))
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
    pg.errors = errors  # type: ignore[attr-defined]
    yield pg
    pg.close()


# her side's strips, and her wales' and bands', on each hand, as the triangles laid: how many
# edges have one triangle alone on them, how many of those have another plate's corner lying on
# them, and the area laid beside the strips' own (`ruledTriangles`)
PLATES = """(d) => {
  const P = window.Projection, G = window.ShipGL, F = 18, out = {};
  const sk = P.buildSkeleton(d.graph, d.snap), fill = G.meshOf(sk, {hull: d.hull}).hull.fill;
  const sub = (p, q) => [p[0] - q[0], p[1] - q[1], p[2] - q[2]];
  const area = (a, b, c) => {
    const u = sub(b, a), w = sub(c, a);
    return Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2],
                      u[0] * w[1] - u[1] * w[0]) / 2;
  };
  const card = Math.fround, families = {}, laid = {};
  for (let k = 0; k + 3 * F <= fill.n; k += 3 * F) {
    const num = fill.a[k + 13], f = sk.figures[num - 1];
    if (!f || !/strip/.test(f.cls || '') || !/^(side|wale|band)$/.test(f.part)) continue;
    const t = [0, F, 2 * F].map(o => [0, 1, 2].map(i => card(fill.a[k + o + i])));
    const name = (f.part === 'side' ? 'side ' : 'wales ') + f.side;
    (families[name] = families[name] || []).push(t);
    laid[num] = (laid[num] || 0) + area(...t);
  }
  let whole = 0, own = 0, plates = 0;
  Object.entries(laid).forEach(([num, sum]) => {
    const r = G.ruledTriangles(sk.figures[num - 1].pts);
    if (!r) return;  // an outline that is not a plain one: ear-clipped
    plates += 1;
    whole += sum;
    r.tris.forEach(t => { own += area(r.pts[t[0]], r.pts[t[1]], r.pts[t[2]]); });
  });
  Object.entries(families).forEach(([name, tris]) => {
    const edges = new Map(), corners = new Map();
    tris.forEach(t => t.forEach((a, k) => {
      const b = t[(k + 1) % 3], key = [a.join(), b.join()].sort().join('|');
      corners.set(a.join(), a);
      if (edges.has(key)) edges.get(key).n += 1;
      else edges.set(key, {a, b, n: 1});
    }));
    const all = [...corners.values()].sort((p, q) => p[0] - q[0]);
    let rim = 0, missed = 0;
    edges.forEach(({a, b, n}) => {
      if (n > 1) return;
      rim += 1;
      const u = sub(b, a), long = Math.hypot(...u), near = 2e-5;
      const from = Math.min(a[0], b[0]) - near, to = Math.max(a[0], b[0]) + near;
      let lo = 0, hi = all.length;
      while (lo < hi) {
        const mid = (lo + hi) >> 1;
        if (all[mid][0] < from) lo = mid + 1;
        else hi = mid;
      }
      for (; lo < all.length && all[lo][0] <= to; lo++) {
        const w = sub(all[lo], a), s = (w[0] * u[0] + w[1] * u[1] + w[2] * u[2]) / long;
        if (s < near || s > long - near) continue;
        if (Math.hypot(...w.map((c, i) => c - s * u[i] / long)) < near) missed += 1;
      }
    });
    out[name] = {triangles: tris.length, rim, missed};
  });
  return {families: out, plates, whole, own};
}"""


@pytest.mark.parametrize("hull", ["flat", "smooth"])
@pytest.mark.parametrize("fname", FILES)
def test_every_plate_of_her_side_has_its_neighbours_corners(gl_harness, fname, hull):
    """On every committed ship and under either of her hull's lights: no plate of her side, her
    wales or her bands has another's corner standing on its edge, so that along each seam both
    have the very same points; and they cover what her strips cover, no more and no less."""
    got = gl_harness.evaluate(PLATES, {**_state(load_ship(SHIPS / fname), 70.0), "hull": hull})
    print(f"\n{fname}: {got}")
    assert got["plates"] > 10 and len(got["families"]) >= 2, (fname, got)
    for name, family in got["families"].items():
        assert family["missed"] == 0, (fname, name, family)
    assert got["whole"] == pytest.approx(got["own"], rel=SAME_AREA), (fname, got)
    assert not gl_harness.errors


# her side laid with one strip taken from it, and then with another of that hand's instead: how
# far each strip laid the second time stands from between its own stations
ANOTHER = """(d) => {
  const P = window.Projection, G = window.ShipGL, F = 18;
  const whole = P.buildSkeleton(d.graph, d.snap).figures;
  const hers = whole.filter(f => f.part === 'side' && f.side === 'starboard' &&
                                 /strip/.test(f.cls || ''));
  const without = (k) => {
    const sk = P.buildSkeleton(d.graph, d.snap);
    sk.figures = sk.figures.filter(f => f.pts !== hers[k].pts);
    if (sk.figures.length !== whole.length - 1) throw new Error('no strip of hers was taken');
    return {sk, fill: G.meshOf(sk, {}).hull.fill};
  };
  without(3);
  const {sk, fill} = without(8);
  let off = 0, seen = 0;
  for (let k = 0; k < fill.n; k += F) {
    const f = sk.figures[fill.a[k + 13] - 1];
    if (!f || f.part !== 'side' || !/strip/.test(f.cls || '')) continue;
    const xs = f.pts.map(p => p[0]), x = fill.a[k];
    off = Math.max(off, Math.min(...xs) - x, x - Math.max(...xs));
    seen += 1;
  }
  return {off, seen, strips: hers.length};
}"""


def test_plates_kept_are_the_same_strips_own(gl_harness):
    """Her plates are kept from one laying to the next while her strips are the same, and laid
    anew when any one of them is another: each strip's triangles stand between its own stations."""
    got = gl_harness.evaluate(ANOTHER, _state(load_ship(SHIPS / "xebec.yaml"), 70.0))
    assert got["strips"] > 12 and got["seen"] > 1000, got
    assert got["off"] < 1e-5, got
    assert not gl_harness.errors


HULL = """(d) => {
  const P = window.Projection, G = window.ShipGL, cv = document.getElementById('gl');
  const sk = P.buildSkeleton(d.graph, d.snap);
  sk.figures = sk.figures.filter(f => f.kind === 'hull');
  let mesh = null;
  return d.facings.map((deg) => {
    const made = G.render(cv, sk, deg * Math.PI / 180, 0, {mesh, pxRatio: 1, finish: true});
    mesh = made.mesh;
    return cv.toDataURL('image/png');
  });
}"""


@pytest.mark.parametrize("fname", HOLED)
def test_no_light_comes_through_her_side(gl_harness, fname):
    """The picture of her hull alone, from off her bows and quarters: no pixel of it that lets the
    sky through stands alone among solid ones. The lugger had 110 such in six views."""
    import numpy as np

    d = {**_state(load_ship(SHIPS / fname), 70.0), "facings": list(FACINGS)}
    for deg, png in zip(FACINGS, gl_harness.evaluate(HULL, d), strict=True):
        clear = decode(png)[..., 3]
        solid = clear >= clear.max() - 1e-6
        about = sum(
            np.roll(solid, (dy, dx), (0, 1)).astype(int)
            for dy in (-1, 0, 1)
            for dx in (-1, 0, 1)
            if dx or dy
        )
        holes = np.argwhere(~solid & (about >= 7))
        assert solid.mean() > 0.01, (fname, deg)  # she is there
        assert len(holes) == 0, (fname, deg, len(holes), holes[:5].tolist())
    assert not gl_harness.errors


# the figure shown at points across each strip of her gun bands on the side the eye sees,
# projected as the view projects them: how many points, and where her own side or a wale of that
# hand shows through at the strip's own place
BANDS = """(d) => {
  const P = window.Projection, G = window.ShipGL, cv = document.getElementById('gl');
  const sk = P.buildSkeleton(d.graph, d.snap);
  const mesh = G.meshOf(sk, {noLines: true}), out = {points: 0, band: 0, through: []};
  // the strip's foot and head at x, as points of its outline
  const across = (g, x) => {
    const cut = [];
    g.pts.forEach((a, i) => {
      const b = g.pts[(i + 1) % g.pts.length], t = (x - a[0]) / (b[0] - a[0]);
      if (t > 0 && t < 1) cut.push(a.map((v, k) => v + (b[k] - v) * t));
    });
    return cut.sort((p, q) => p[2] - q[2]);
  };
  d.facings.forEach((deg) => {
    const f = deg * Math.PI / 180, eye = [-Math.cos(f), -Math.sin(f), 0];
    G.render(cv, sk, f, 0, {mesh, pxRatio: 1, finish: true});
    const ps = G.passes(cv), [x0, y0, w, h] = ps.box, s = Math.min(ps.width / w, ps.height / h);
    const ox = (ps.width - w * s) / 2, oy = (ps.height - h * s) / 2;
    const proj = P.makeProjector(f, 0);
    sk.figures.forEach((g) => {
      if (g.part !== 'band' || !/strip/.test(g.cls || '')) return;
      const o = g.outward, n = Math.hypot(...o);
      if (-(o[0] * eye[0] + o[1] * eye[1] + o[2] * eye[2]) < d.edge * n) return;  // turned away
      const xs = g.pts.map(p => p[0]), lo = Math.min(...xs), hi = Math.max(...xs);
      d.along.forEach((u) => {
        const x = lo + (hi - lo) * u, cut = across(g, x);
        if (cut.length < 2) return;
        const in_x = (hi - lo) * Math.min(u, 1 - u) * Math.abs(Math.sin(f)) * s;
        d.up.forEach((v) => {
          // a pixel and a half and more within the strip's own edges, or the pixel may be another's
          if (Math.min(in_x, (cut[1][2] - cut[0][2]) * Math.min(v, 1 - v) * s) < 1.5) return;
          const q = proj(cut[0].map((c, k) => c + (cut[1][k] - c) * v));
          const px = Math.floor((q.x - x0) * s + ox), py = Math.floor((q.y - y0) * s + oy);
          const k = ((ps.height - 1 - py) * ps.width + px) * 4;
          const num = ps.ids[k] + 256 * ps.ids[k + 1] + 65536 * ps.ids[k + 2];
          const m = num > 0 ? sk.figures[num - 1] : null;
          out.points += 1;
          if (m && m.part === 'band') out.band += 1;
          if (!m || m.side !== g.side || !/^(side|wale)$/.test(m.part)) return;
          const at = m.pts.map(p => p[0]);
          if (Math.min(...at) - 0.05 > x || Math.max(...at) + 0.05 < x) return;  // her bow
          out.through.push([deg, m.part, +x.toFixed(2), +v.toFixed(2)]);
        });
      });
    });
  });
  return out;
}"""

# every ship with ports but the corvette, whose guns fire over her rail (no band is drawn)
BANDED = [
    f
    for f in FILES
    if f != "corvette-20.yaml" and queries.ship_graph(load_ship(SHIPS / f)).get("ports")
]


@pytest.mark.parametrize("fname", BANDED)
def test_her_light_band_is_painted_over_her_side_and_her_wales(gl_harness, fname):
    """Every gun band on the side the eye sees, from both beams and off each bow and quarter, is
    whole but for her ports, her guns and what stands before it: her side does not come through,
    nor a wale that runs up under it (the cutter's, the razee's, the sixty-four's), as the plain
    view paints them. Given one layer with the wale the two stood at one depth and showed in
    streaks, and a layer over her side was less than her side stands proud of it in places."""
    d = {
        **_state(load_ship(SHIPS / fname), 70.0),
        "facings": [90.0, 270.0, 50.0, 130.0, 230.0, 310.0],
        "along": [k / 10 for k in range(1, 10)],
        "up": [k / 10 for k in range(1, 10)],
        "edge": 0.1,  # seen within 6 degrees of edge on it is not judged
    }
    got = gl_harness.evaluate(BANDS, d)
    through = got.pop("through")
    print(f"\n{fname}: {got}, through it {len(through)}: {through[:8]}")
    assert got["points"] > 500 and got["band"] > 0.4 * got["points"], (fname, got)
    assert not through, (fname, len(through), through[:8])
    assert not gl_harness.errors
