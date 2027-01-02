"""Package 135, step 1 (docs/design/Plan-Package135-Step1.md, "The depth checker"): the WebGL
view (`client/shipgl.js`) shows at each pixel the figure nearest the eye.

The checker is V-d's: every figure `project` draws but the faint lines, rasterised in numpy at
the page's scale (960 by 600, the view box as `ShipView.render` sets it), each with its points'
depths; a sail of three or four edges as the surface its drawn outline bounds (a Coons patch of
its edges, curved as drawn), and a sail cut at its mast for the painter on its whole sail's
surface; a polygon by its outline's triangles; a spar a stroke of its class's width. Per pixel,
the nearest figure and its depth. Two mends to V-d's, each measured old beside new in
docs/dev/TuningNotes.md (package 135): the whole sail of a sail cut at its mast is projected
here, as `project` leaves it behind (V-d's surface was its piece's own outline, so a fold of the
bouffette was judged on a surface the sail has not); and a strip of her side between two
stations is cut by the form's rule (freesail/ship/form.py: at each height, straight from station
to station), not by its outline's ears, which from astern, where the strip is seen edge on and
its outline crosses itself, join points metres apart in depth. And since the guns are drawn as solid
things (the owner's V-g51), a gun and an open port's lid are judged on the triangles the view lays
for them (`solid`), where they were on the flat plates the plain view paints.

WebGL's figure and depth at each pixel are read back from the suite's Chromium, from the two
passes the renderer hands the tests (`ShipGL.passes`: the figures' numbers, and the depths in
24 bits between the view's near and far planes), drawn with no lines as the checker draws none.
A pixel is a fault where WebGL shows a figure other than the checker's nearest, farther than it
by more than `TOLERANCE_M`, and its four neighbours are faults too (a pixel on a silhouette,
where two rasterisers' edges differ by a pixel, is not counted). A view's fault is the area of
its fault pixels in her square metres; every view's is held under `FAULT_BOUND_M2`, which was
measured on this hash (docs/dev/TuningNotes.md, package 135). And WebGL covers what the checker
covers (`COVER_LEAST`), so that a view drawn empty is no pass.

The poses are the plan's: the three-decker, the 74 and the hermaphrodite brig in working sail
with the wind at 60 degrees and in light airs at 135, on the starboard tack, each seen from
every eighth of the compass level and heeled (16 views); and the tartane with her bouffette set
and sheeted out, whose outline crosses itself as seen (V-d's figure eight), seen from the same
16 and six more about her beams (22).

Skipped cleanly where Playwright, its browser, Pillow or WebGL2 is missing.
"""

from __future__ import annotations

import base64
import json
import math
import os
from collections import Counter
from pathlib import Path

import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
PIL_Image = pytest.importorskip("PIL.Image", reason="Pillow fills the checker's outlines")
PIL_ImageDraw = pytest.importorskip("PIL.ImageDraw", reason="Pillow fills the checker's outlines")

import numpy as np  # noqa: E402

from freesail.api import queries  # noqa: E402
from freesail.ship.loader import load_ship  # noqa: E402
from freesail.ship.parts import SailState  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CLIENT = ROOT / "client"
# the view's scripts as the page loads them, for every harness of a page of its own
VIEW_SCRIPTS = (
    "units.js",
    "projection.js",
    "shipview.js",
    "rigging.js",
    "galleries.js",
    "rooms.js",
    "below.js",
    "inside.js",
    "water.js",
    "shipgl.js",
)
SHIPS = ROOT / "data" / "ships"

W, H = 960, 600  # the checker's page, as V-d drew it
TOLERANCE_M = 0.3  # the plan's: a farther figure shown beyond 0.3 m is a fault
# Measured on this hash (TuningNotes, package 135): the worst of the 118 views below is 0.045 m2
# (the hermaphrodite brig's fore lower studding sail by her head, light airs, 315 degrees heeled)
# against the painter's 0.00 to 137.8 m2 on the same views; the bound is twice it, rounded up
# (judgement: the suite's software drawing differs in its last bits across systems, carried
# faults 74 and 77)
FAULT_BOUND_M2 = 0.1
# The share of the checker's covered pixels that WebGL covers too: the least of any view on this
# hash 0.9944 (the 74 in working sail; a silhouette's pixels are what the rest differ by), and
# the floor 0.99 (judgement, as the bound)
COVER_LEAST = 0.99

# the strokes' widths by class in the page's pixels, as V-d measured them off the stylesheet
SPAR_PX = {
    "mast": 3.2,
    "topmast": 2.4,
    "topgallant_mast": 1.7,
    "royal_mast": 1.2,
    "bowsprit": 2.8,
    "jib_boom": 1.8,
    "flying_jib_boom": 1.2,
    "yard": 1.9,
    "lug_yard": 1.9,
    "lateen_yard": 1.9,
    "gaff": 1.7,
    "boom": 1.7,
    "sprit": 1.7,
    "studdingsail_boom": 1.0,
    "driver_yard": 1.2,
}
STROKE_PARTS = {"outline", "gunwale"}
PATCH_GRID = 10  # the Coons patch's cells a side

LEVEL_AND_HEELED = [(deg, heel) for heel in (0.0, 0.15) for deg in range(0, 360, 45)]
ABOUT_HER_BEAMS = [(-120, 0.0), (-100, 0.0), (-80, 0.0), (60, 0.0), (80, 0.0), (100, 0.0)]
WORKING_JIBS = ("jib", "fore.topmast_staysail", "fore.staysail")


# ---------------------------------------------------------------------------
# The poses
# ---------------------------------------------------------------------------


def _rig_out(ship) -> None:
    """Each boom a set sail spreads on rigged out, as the game rigs it out to set it."""
    for s in ship.sails.values():
        boom = (s.roles or {}).get("boom")
        if boom and s.state == SailState.SET and boom in ship.spars:
            ship.spars[boom].rigged_out = True


def _state(ship, awa_deg: float, tack: str = "starboard") -> dict:
    """The graph and a snapshot-shaped state for a bare ship, as `ship_state` makes them
    (tests/test_view_geometry.py), with the wind and tack given."""
    graph = queries.ship_graph(ship)
    snap = {
        "ship": {"tack": tack, "heel": 0.0},
        "wind": {"apparent_angle": math.radians(awa_deg)},
        "sails": [
            {
                "id": s.id,
                "state": s.state.value,
                "reefs": s.reefs,
                "sheet_angle": s.sheet_angle,
                "backed": s.backed,
                "lug_side": s.lug_side,
            }
            for s in ship.sails.values()
        ],
        "spars": [
            {
                "id": s.id,
                "state": "sent_down" if s.sent_down else "sound",
                "brace_angle": s.brace_angle,
                "rigged_out": s.rigged_out,
            }
            for s in ship.spars.values()
        ],
        "lines": [
            {"id": ln.id, "state": ln.state.value, "hauled": ln.hauled}
            for ln in ship.lines.values()
        ],
        "evolutions_in_progress": [],
    }
    return {"graph": graph, "snap": snap}


def _sails_set(fname: str, working: bool) -> dict:
    """Working sail with the wind at 60 degrees (the courses, topsails and topgallants, the fore
    and aft sails and three jibs), or light airs at 135 (every bent sail but a storm sail)."""
    ship = load_ship(SHIPS / fname)
    for s in ship.sails.values():
        if getattr(s, "bent", True) is False or s.in_place_of or "storm" in s.id:
            continue
        square = s.cls == "square" and not any(w in s.id for w in ("royal", "sprit", "treou"))
        if not working or square or s.cls in ("gaff", "lug", "lateen", "sprit"):
            s.state = SailState.SET
        elif s.id in WORKING_JIBS:
            s.state = SailState.SET
    _rig_out(ship)
    return _state(ship, 60.0 if working else 135.0)


def _tartane_bouffette() -> dict:
    """The tartane with her bouffette set for her lateen and sheeted out to 1.3 rad, her mizen as
    far, the wind at 120 degrees on the starboard tack (V-d's pose of the figure eight)."""
    ship = load_ship(SHIPS / "tartane.yaml")
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    ship.sails["main.lateen"].state = SailState.UNBENT
    bouffette = ship.sails["main.bouffette"]
    bouffette.bent = True
    bouffette.state = SailState.SET
    for sid in ("main.bouffette", "mizzen.lateen"):
        s = ship.sails[sid]
        s.lug_side = "larboard"
        s.sheet_angle = 1.3
        s.backed = False
    return _state(ship, 120.0)


POSES = {
    "three-decker working": (lambda: _sails_set("three-decker.yaml", True), LEVEL_AND_HEELED),
    "three-decker light": (lambda: _sails_set("three-decker.yaml", False), LEVEL_AND_HEELED),
    "74 working": (lambda: _sails_set("seventy-four.yaml", True), LEVEL_AND_HEELED),
    "74 light": (lambda: _sails_set("seventy-four.yaml", False), LEVEL_AND_HEELED),
    "hermaphrodite brig working": (
        lambda: _sails_set("hermaphrodite-brig.yaml", True),
        LEVEL_AND_HEELED,
    ),
    "hermaphrodite brig light": (
        lambda: _sails_set("hermaphrodite-brig.yaml", False),
        LEVEL_AND_HEELED,
    ),
    "tartane with her bouffette": (_tartane_bouffette, LEVEL_AND_HEELED + ABOUT_HER_BEAMS),
}


# ---------------------------------------------------------------------------
# The page: her figures as `project` draws them, and WebGL's two passes
# ---------------------------------------------------------------------------

PAGE = (
    '<html><body style="margin:0"><canvas id="gl" width="960" height="600" '
    'style="width:960px;height:600px"></canvas></body></html>'
)

LOAD = r"""
(d) => {
  const P = window.Projection, G = window.ShipGL;
  const sk = P.buildSkeleton(d.graph, d.snap);
  // WebGL draws a sail cut for the painter whole, under its first piece's number: each figure's
  // number as WebGL may show it
  const first = new Map();
  const canon = sk.figures.map((f, i) => {
    if (!f.whole) return i;
    if (!first.has(f.whole)) first.set(f.whole, i);
    return first.get(f.whole);
  });
  // a sail her masts hold aback (step 1b): its cloth as laid, under its whole's number
  const held = G.pressedOf(sk), pk = sk.figures.map((f, i) => held[i] ? canon[i] : -1);
  window.__depth = {sk, mesh: G.meshOf(sk, {noLines: true}), held, pk};
  return {canon, count: sk.figures.length, held: Object.keys(held).length};
}
"""

VIEW = r"""
([deg, heel]) => {
  const P = window.Projection, G = window.ShipGL, sk = window.__depth.sk;
  const facing = deg * Math.PI / 180;
  // each projected figure carries its skeleton figure's number, in the field `project` copies
  // (`words`), put back after
  const kept = sk.figures.map(f => f.words);
  sk.figures.forEach((f, i) => { f.words = String(i); });
  const sc = P.project(sk, facing, heel);
  sk.figures.forEach((f, i) => { f.words = kept[i]; });
  const segs = path => path.map(seg => seg.map(q => [q.x, q.y, q.depth]));
  // a sail cut at its mast for the painter: its whole sail (`piece.whole`, which `project`
  // leaves behind) projected as `project` projects a sail
  const proj = P.makeProjector(facing, heel);
  const whole = f => f.whole ? segs(f.whole.map(seg => seg.map(proj))) : null;
  // a sail her masts hold (step 1b): its patch and outline as `ShipGL` lays them, projected
  // once for its whole
  const {held, pk} = window.__depth, cloths = {};
  const xyd = q => { const r = proj(q); return [r.x, r.y, r.depth]; };
  Object.keys(held).forEach(i => {
    if (!cloths[pk[i]]) {
      cloths[pk[i]] = {grid: held[i].grid.map(row => row.map(xyd)), ring: held[i].ring.map(xyd)};
    }
  });
  const strip = f => f.kind === 'hull' && ['side', 'wale', 'band'].includes(f.part) &&
    (f.cls || '').includes('strip');
  const figs = [];
  sc.figures.forEach(f => {
    if (f.kind === 'line') return;
    const wi = Number(f.words);
    // a gun and an open lid as `ShipGL` lays them (`solid`: a far ship's shape, the mesh being
    // laid with no lines): each corner projected, three to a triangle; null where it lays a plate
    const lays = sk.figures[wi].solid && sk.figures[wi].solid(false);
    const solid = lays && [].concat(...lays.map(a => {
      const out = [];
      for (let i = 0; i < a.length; i += 6) out.push(xyd([a[i], a[i + 1], a[i + 2]]));
      return out;
    }));
    figs.push({wi, k: f.kind, id: f.id || '', pc: f.piece || '', solid,
      cls: f.cls || '', part: f.part || '', side: f.side || '',
      path: f.path ? segs(f.path) : null, whole: whole(sk.figures[wi]),
      // a strip of her side between two stations: its points in her own axes, for the form's
      // rule (freesail/ship/form.py: at each height, straight from station to station)
      strip: strip(sk.figures[wi]) ? sk.figures[wi].pts : null, sea: !!sk.figures[wi].sea,
      pk: pk[wi],
      p: f.pts ? f.pts.map(q => [q.x, q.y, q.depth]) : null});
  });
  const cv = document.getElementById('gl');
  const made = G.render(cv, sk, facing, heel, {mesh: window.__depth.mesh, pxRatio: 1,
    finish: true});
  const ps = G.passes(cv);
  const b64 = a => {
    let s = '';
    for (let i = 0; i < a.length; i += 0x8000) {
      s += String.fromCharCode.apply(null, a.subarray(i, i + 0x8000));
    }
    return btoa(s);
  };
  return {figs, cloths, deg, heel, bounds: sc.bounds, box: ps.box, near: ps.near,
          far: ps.far, width: ps.width, height: ps.height, ids: b64(ps.ids), depths: b64(ps.depths),
          drawn: !!made};
}
"""


def chromium_path() -> str | None:
    """The browser to launch, as tests/test_pictures.py finds it: `FREESAIL_CHROMIUM`, else the
    `chromium` link under `PLAYWRIGHT_BROWSERS_PATH`, else Playwright's own default (None)."""
    named = os.environ.get("FREESAIL_CHROMIUM")
    if named and Path(named).exists():
        return named
    folder = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if folder and (Path(folder) / "chromium").exists():
        return str(Path(folder) / "chromium")
    return None


@pytest.fixture
def depth_page():
    """A blank page at the checker's size with the stylesheet and the view's scripts, in the
    suite's Chromium (the pre-installed browser; no download is made): one for each pose, so that
    the poses spread over the workers."""
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(headless=True, executable_path=chromium_path())
        except Exception as exc:  # noqa: BLE001 (no browser for this Playwright)
            pytest.skip(f"Chromium is not available to Playwright: {exc}")
        page = browser.new_page(viewport={"width": W, "height": H})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content(PAGE)
        page.add_style_tag(path=str(CLIENT / "style.css"))
        for name in VIEW_SCRIPTS:
            page.add_script_tag(path=str(CLIENT / name))
        if not page.evaluate("() => window.ShipGL.available()"):
            browser.close()
            pytest.skip("this Chromium gives no WebGL2")
        yield page, errors
        browser.close()


# ---------------------------------------------------------------------------
# The checker (V-d's, in numpy)
# ---------------------------------------------------------------------------


def _view_box(box):
    """The scale and offsets that fit the view box into the page, as the SVG's viewBox does
    (centred, the whole box shown)."""
    x0, y0, w, h = box
    s = min(W / w, H / h)
    return x0, y0, s, (W - w * s) / 2, (H - h * s) / 2


def _area2(p):
    n = len(p)
    return sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n))


def _ear_clip(p):
    """The triangles of a polygon by its ears; a crossed outline's rest fanned from its first
    point."""
    n = len(p)
    if n < 3:
        return []
    idx = list(range(n))
    if _area2(p) < 0:
        idx.reverse()

    def cross(o, u, v):
        return (u[0] - o[0]) * (v[1] - o[1]) - (u[1] - o[1]) * (v[0] - o[0])

    def inside(a, b, c, q):
        return cross(a, b, q) >= 0 and cross(b, c, q) >= 0 and cross(c, a, q) >= 0

    tris, guard = [], 0
    while len(idx) > 3 and guard < 4 * n * n:
        guard += 1
        m = len(idx)
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = p[i0], p[i1], p[i2]
            if cross(a, b, c) <= 1e-12:
                continue
            if any(inside(a, b, c, p[j]) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            idx.pop(k)
            break
        else:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    elif len(idx) > 3:
        tris += [(idx[0], idx[j], idx[j + 1]) for j in range(1, len(idx) - 1)]
    return tris


def _slabs(pts):
    """The triangles of a strip of her side by the form's rule (freesail/ship/form.py): cut at
    every height a point of it stands at, and in each slab between two heights, straight from
    station to station: its edges crossing the slab paired fore to aft, each pair a quad of two
    triangles. Points in her own axes (x ahead, y to starboard, z up); [(a, b, c)] of 3-vectors."""
    p = np.asarray(pts, float)
    if len(p) > 3 and np.allclose(p[0], p[-1]):
        p = p[:-1]
    n = len(p)
    levels = np.unique(np.round(p[:, 2], 9))
    tris = []
    for z0, z1 in zip(levels[:-1], levels[1:], strict=True):
        zm = 0.5 * (z0 + z1)
        cuts = []
        for i in range(n):
            a, b = p[i], p[(i + 1) % n]
            lo, hi = min(a[2], b[2]), max(a[2], b[2])
            if not (lo < zm < hi):
                continue

            def at(z, a=a, b=b):
                return a + (b - a) * ((z - a[2]) / (b[2] - a[2]))

            cuts.append((at(zm)[0], at(z0), at(z1)))
        cuts.sort(key=lambda c: c[0])
        for k in range(0, len(cuts) - 1, 2):
            (_, l0, l1), (_, r0, r1) = cuts[k], cuts[k + 1]
            tris += [(l0, r0, r1), (l0, r1, l1)]
    return tris


def _projected(points, deg, heel):
    """Points in her own axes as `project` sees them (projection.js's `makeProjector`): (x, y
    down, depth)."""
    q = np.asarray(points, float)
    c, s = math.cos(heel), math.sin(heel)
    q = np.stack([q[..., 0], q[..., 1] * c + q[..., 2] * s, -q[..., 1] * s + q[..., 2] * c], -1)
    f = math.radians(deg)
    right, toward = (
        np.array([math.sin(f), -math.cos(f), 0]),
        np.array([-math.cos(f), -math.sin(f), 0]),
    )
    return np.stack([q @ right, -q[..., 2], q @ toward], -1)


class _Buffers:
    """The nearest figure and its depth at each pixel."""

    def __init__(self):
        self.zd = np.full((H, W), np.inf)
        self.zi = np.full((H, W), -1, dtype=np.int32)

    def put(self, fi, ys, xs, dep):
        ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
        ys, xs, dep = ys[ok], xs[ok], dep[ok]
        if not len(ys):
            return
        # a figure's own pixels, nearest first, so that one pixel is written once
        key = ys * W + xs
        order = np.lexsort((dep, key))
        key, dep = key[order], dep[order]
        first = np.ones(len(key), bool)
        first[1:] = key[1:] != key[:-1]
        key, dep = key[first], dep[first]
        ys, xs = key // W, key % W
        near = dep < self.zd[ys, xs]
        self.zd[ys[near], xs[near]] = dep[near]
        self.zi[ys[near], xs[near]] = fi


def _tri_pixels(a, b, c):
    x0 = max(int(math.floor(min(a[0], b[0], c[0]))), 0)
    x1 = min(int(math.ceil(max(a[0], b[0], c[0]))), W - 1)
    y0 = max(int(math.floor(min(a[1], b[1], c[1]))), 0)
    y1 = min(int(math.ceil(max(a[1], b[1], c[1]))), H - 1)
    if x1 < x0 or y1 < y0:
        return None
    det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(det) < 1e-12:
        return None
    ys, xs = np.mgrid[y0 : y1 + 1, x0 : x1 + 1]
    px, py = xs + 0.5, ys + 0.5
    l1 = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / det
    l2 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / det
    l3 = 1 - l1 - l2
    m = (l1 >= -1e-9) & (l2 >= -1e-9) & (l3 >= -1e-9)
    return ys[m], xs[m], (l1 * a[2] + l2 * b[2] + l3 * c[2])[m]


def _stroke_pixels(p, q, width):
    r = max(width / 2.0, 0.5)
    x0 = max(int(math.floor(min(p[0], q[0]) - r)), 0)
    x1 = min(int(math.ceil(max(p[0], q[0]) + r)), W - 1)
    y0 = max(int(math.floor(min(p[1], q[1]) - r)), 0)
    y1 = min(int(math.ceil(max(p[1], q[1]) + r)), H - 1)
    if x1 < x0 or y1 < y0:
        return None
    ys, xs = np.mgrid[y0 : y1 + 1, x0 : x1 + 1]
    px, py = xs + 0.5, ys + 0.5
    dx, dy = q[0] - p[0], q[1] - p[1]
    length2 = dx * dx + dy * dy
    if length2 > 1e-12:
        t = np.clip(((px - p[0]) * dx + (py - p[1]) * dy) / length2, 0, 1)
    else:
        t = np.zeros_like(px)
    m = np.hypot(px - (p[0] + t * dx), py - (p[1] + t * dy)) <= r
    return ys[m], xs[m], (p[2] + t * (q[2] - p[2]))[m]


def _edges(path):
    """[(start, control or None, end)] of a path [[P], [C, P] or [P], ...]."""
    out, prev = [], path[0][0]
    for seg in path[1:]:
        if len(seg) == 2:
            out.append((prev, seg[0], seg[1]))
            prev = seg[1]
        else:
            out.append((prev, None, seg[0]))
            prev = seg[0]
    return out


def _on_edge(e, t):
    p, c, q = (np.asarray(x, float) if x is not None else None for x in e)
    t = np.asarray(t, float)[..., None]
    if c is None:
        return p + (q - p) * t
    return (1 - t) ** 2 * p + 2 * (1 - t) * t * c + t**2 * q


def _flat(path, n=8):
    pts = [path[0][0]]
    for e in _edges(path):
        k = n if e[1] is not None else 1
        pts.extend(list(_on_edge(e, i / k)) for i in range(1, k + 1))
    return pts


def _coons(path, n=PATCH_GRID):
    """The patch's grid (n+1, n+1, 3) of a path of three or four edges, else None."""
    es = _edges(path)
    if len(es) == 3:
        p0 = es[0][0]
        es = es + [(p0, None, p0)]  # a triangle's patch, its fourth edge a point
    if len(es) != 4:
        return None
    u = np.linspace(0, 1, n + 1)
    c0, d1 = _on_edge(es[0], u), _on_edge(es[1], u)
    c1, d0 = _on_edge(es[2], 1 - u), _on_edge(es[3], 1 - u)
    p0, p1, p2, p3 = (np.asarray(es[k][0], float) for k in range(4))
    uu, vv = u[:, None, None], u[None, :, None]
    return (
        (1 - vv) * c0[:, None, :]
        + vv * c1[:, None, :]
        + (1 - uu) * d0[None, :, :]
        + uu * d1[None, :, :]
        - ((1 - uu) * (1 - vv) * p0 + uu * (1 - vv) * p1 + (1 - uu) * vv * p3 + uu * vv * p2)
    )


def _surface(grid):
    """The patch's nearest depth at each pixel it covers (inf elsewhere)."""
    m = np.full(H * W, np.inf)
    n = grid.shape[0] - 1
    for i in range(n):
        for j in range(n):
            a, b, c, d = grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]
            for t in ((a, b, c), (a, c, d)):
                got = _tri_pixels(*t)
                if got is not None and len(got[0]):
                    key = got[0] * W + got[1]
                    np.minimum.at(m, key, got[2])
    return m.reshape(H, W)


def _mask(pts):
    im = PIL_Image.new("L", (W, H), 0)
    PIL_ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y, *_ in pts], fill=1)
    return np.asarray(im, bool)


def checker(figs, box, deg=0.0, heel=0.0, cloths=None):
    """The nearest figure (its index in `figs`) and its depth at each pixel. `cloths`: the
    sails her masts hold aback (step 1b), by their whole's number (`pk`), each its patch and
    outline as the view lays them, projected: such a sail is judged on that surface within that
    outline, once for its whole."""
    cloths = cloths or {}
    held_done: set[int] = set()
    x0, y0, s, ox, oy = _view_box(box)
    sea_px = (0.0 - y0) * s + oy  # the sea line, below which a figure on the water is hidden

    def to_px(a):
        a = np.array(a, float)
        out = a.copy()
        out[..., 0] = (a[..., 0] - x0) * s + ox
        out[..., 1] = (a[..., 1] - y0) * s + oy
        return out

    buf = _Buffers()
    wholes: dict[str, np.ndarray | None] = {}
    for fi, f in enumerate(figs):
        if f["k"] == "spar" or f["part"] in STROKE_PARTS:
            pts = to_px(f["p"])
            if f["k"] == "spar":
                segs, width = [(pts[0], pts[1])], SPAR_PX.get(f["cls"], 1.5)
            else:
                segs, width = list(zip(pts[:-1], pts[1:], strict=True)), 1.0
            for p, q in segs:
                got = _stroke_pixels(p, q, width)
                if got is not None:
                    buf.put(fi, *got)
            continue
        if f["strip"]:
            tris = [_tri_pixels(*to_px(_projected(t, deg, heel))) for t in _slabs(f["strip"])]
            tris = [t for t in tris if t is not None and len(t[0])]
            if tris:
                ys, xs, dep = (np.concatenate([t[k] for t in tris]) for k in range(3))
                if f["sea"]:
                    dry = ys + 0.5 <= sea_px
                    ys, xs, dep = ys[dry], xs[dry], dep[dry]
                buf.put(fi, ys, xs, dep)
            continue
        if f["solid"] is not None:
            if f["solid"]:
                corners = to_px(f["solid"]).reshape(-1, 3, 3)
                tris = [_tri_pixels(*t) for t in corners]
                tris = [t for t in tris if t is not None and len(t[0])]
                if tris:
                    buf.put(fi, *(np.concatenate([t[k] for t in tris]) for k in range(3)))
            continue
        outline = to_px(_flat(f["path"]) if f["path"] else f["p"])
        if (
            len(outline) > 3
            and abs(outline[0][0] - outline[-1][0]) < 1e-9
            and abs(outline[0][1] - outline[-1][1]) < 1e-9
        ):
            outline = outline[:-1]
        surface = None
        cloth = cloths.get(str(f["pk"])) if f["k"] == "sail" and f["pk"] >= 0 else None
        if cloth is not None:
            if f["pk"] in held_done:
                continue
            held_done.add(f["pk"])
            outline = to_px(cloth["ring"])
            surface = _surface(to_px(cloth["grid"]))
        elif f["k"] == "sail" and f["path"]:
            src = f["whole"] or f["path"]
            key = json.dumps(src)
            if key not in wholes:
                grid = _coons(src)
                wholes[key] = _surface(to_px(grid)) if grid is not None else None
            surface = wholes[key]
        ears = _ear_clip(outline)
        tris = [_tri_pixels(outline[i], outline[j], outline[k]) for i, j, k in ears]
        tris = [t for t in tris if t is not None and len(t[0])]
        if surface is not None:
            ys, xs = np.nonzero(_mask(outline))
            dep = surface[ys, xs]
            miss = ~np.isfinite(dep)
            if miss.any() and tris:  # an edge pixel the patch's grid leaves: its outline's
                flat = np.full((H, W), np.inf)
                for t in tris:
                    flat[t[0], t[1]] = np.minimum(flat[t[0], t[1]], t[2])
                dep[miss] = flat[ys[miss], xs[miss]]
            ok = np.isfinite(dep)
            buf.put(fi, ys[ok], xs[ok], dep[ok])
        elif tris:
            buf.put(
                fi,
                np.concatenate([t[0] for t in tris]),
                np.concatenate([t[1] for t in tris]),
                np.concatenate([t[2] for t in tris]),
            )
    return buf, s


def _eroded(m):
    """`m` where each pixel's four neighbours are set too."""
    e = m.copy()
    e[1:, :] &= m[:-1, :]
    e[:-1, :] &= m[1:, :]
    e[:, 1:] &= m[:, :-1]
    e[:, :-1] &= m[:, 1:]
    return e


def _name(f):
    bits = [f["k"], f["part"] or f["cls"], f["id"], f["pc"], f["side"]]
    return ":".join(b for b in bits if b)


def measure(view, canon):
    """A view's fault (m2), the share of the checker's pixels WebGL covers, and the worst pairs
    (WebGL's figure shown over the checker's nearest)."""
    assert (view["width"], view["height"]) == (W, H)
    ids = np.frombuffer(base64.b64decode(view["ids"]), np.uint8).reshape(H, W, 4)[::-1]
    raw = np.frombuffer(base64.b64decode(view["depths"]), np.uint8).reshape(H, W, 4)[::-1]
    ids = ids.astype(np.int64)
    gid = ids[..., 0] + 256 * ids[..., 1] + 65536 * ids[..., 2] - 1
    raw = raw.astype(np.float64)
    t = (raw[..., 0] + 256 * raw[..., 1] + 65536 * raw[..., 2]) / 16777215.0
    gz = view["near"] + t * (view["far"] - view["near"])
    figs = view["figs"]
    buf, s = checker(figs, view["box"], view["deg"], view["heel"], view["cloths"])
    canon = np.asarray(canon + [-1])
    nearest = np.array([canon[f["wi"]] for f in figs] + [-1])
    zc = np.where(buf.zi >= 0, nearest[buf.zi], -1)
    gc = np.where(gid >= 0, canon[np.clip(gid, 0, len(canon) - 1)], -1)
    both = (gid >= 0) & (buf.zi >= 0)
    with np.errstate(invalid="ignore"):
        fault = _eroded(both & (gc != zc) & (gz - buf.zd > TOLERANCE_M))
    px_m2 = 1.0 / (s * s)
    pairs = Counter(zip(gc[fault].tolist(), buf.zi[fault].tolist(), strict=True))
    named = {fi: _name(f) for fi, f in enumerate(figs)}
    by_number = {f["wi"]: _name(f) for f in figs}
    worst = [
        (round(n * px_m2, 3), by_number.get(a, str(a)), named[b])
        for (a, b), n in pairs.most_common(3)
    ]
    cover = float(both.sum() / max((buf.zi >= 0).sum(), 1))
    return float(fault.sum() * px_m2), cover, worst


# ---------------------------------------------------------------------------
# The test
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("pose", sorted(POSES))
def test_the_webgl_view_shows_the_nearest_figure(depth_page, pose):
    page, errors = depth_page
    make, views = POSES[pose]
    loaded = page.evaluate(LOAD, make())
    canon = loaded["canon"]
    faults, covers, worst = [], [], []
    for deg, heel in views:
        view = page.evaluate(VIEW, [deg, heel])
        assert view["drawn"], "the canvas gave no WebGL2 context"
        # the frame is the projection's: WebGL's view box is the SVG's for the same bounds
        b = view["bounds"]
        width, height = max(b["maxX"] - b["minX"], 10), max(-b["minY"], 10)
        margin = 0.08 * max(width, height)
        assert view["box"][0] == pytest.approx(b["minX"] - margin, abs=1e-6)
        assert view["box"][2] == pytest.approx(width + 2 * margin, abs=1e-6)
        fault, cover, pairs = measure(view, canon)
        faults.append(fault)
        covers.append(cover)
        worst.append((deg, heel, round(fault, 3), round(cover, 4), pairs))
    assert not errors, errors
    print(f"\n{pose}: fault {min(faults):.3f} to {max(faults):.3f} m2, cover {min(covers):.4f}")
    bad = [w for w in worst if w[2] > FAULT_BOUND_M2 or w[3] < COVER_LEAST]
    assert not bad, f"{pose}: views over the bound or under the cover: {bad}"
