"""A whole lateen as the WebGL view draws her: her yard swings with her sheet, and her reef is in.

The owner's word of 22 December, on a drawing in which the yard stood still and the cloth turned
about it: "of course the yard needs to continue to swing properly". So on every committed ship's
whole lateens, on either hand, the yard swings about her mast by her sheet's angle, her peak going
to leeward and her car to windward. And the owner's note 4 of 2026-12-21 ("Visible reefs for
lateens in the new viewer"): a lateen's reef is drawn, its foot raised as far as leaves the area
the engine gives it; a reefed lateen was drawn as a whole one, its class's word alone telling them
apart. Both are read from what the view lays (`ShipGL.meshOf`, the triangles it draws, each
carrying its figure's number), not from pixels.

Skipped cleanly where Playwright, its browser or WebGL2 is missing.
"""

from __future__ import annotations

import math

import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from test_ship_gl import CLIENT, HARNESS, chromium  # noqa: E402
from test_ship_gl_depth import _state  # noqa: E402

from freesail.api import queries  # noqa: E402
from freesail.ship.loader import load_ship  # noqa: E402
from freesail.ship.parts import SailState  # noqa: E402

SHIPS = CLIENT.parent / "data" / "ships"
SHEETS_DEG = (8.0, 20.0, 45.0, 70.0)  # hauled close, by the wind, on her beam, eased right off
EASED_DEG = 35.0  # her reefed cloth's rise, with her sheet eased
SWING_GIVE_DEG = 0.1  # the drawn yard's swing about her mast against her sheet's angle
AREA_GIVE = 0.02  # the drawn cloth's area against the engine's share, its edges bellied
REEF_RISES_M = 0.5  # the least a reefed clew stands above the whole one's (1.33 the least)


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_harness(gl_browser):
    """test_ship_gl.py's harness page: the stylesheet and the view's scripts."""
    pg = gl_browser.new_page(viewport={"width": 960, "height": 1200})
    errors: list[str] = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.set_content(HARNESS)
    pg.add_style_tag(path=str(CLIENT / "style.css"))
    for name in ("units.js", "projection.js", "shipview.js", "shipgl.js"):
        pg.add_script_tag(path=str(CLIENT / name))
    if not pg.evaluate("() => window.ShipGL.available()"):
        pytest.skip("this Chromium gives no WebGL2")
    pg.errors = errors  # type: ignore[attr-defined]
    yield pg
    pg.close()


def _whole_lateens(graph: dict) -> list[str]:
    """The whole lateens of a ship's graph, as the view tells them (`wholeLateen`)."""
    return [
        s["id"]
        for s in graph["sails"]
        if s.get("class") == "lateen" and s.get("dipping") and not s.get("cut_at_mast")
    ]


LATEEN_FILES = sorted(
    p.name for p in SHIPS.glob("*.yaml") if _whole_lateens(queries.ship_graph(load_ship(p)))
)


def _posed(fname: str, poses: dict[str, dict]) -> dict:
    """The ship of `fname` under plain sail on the starboard tack, every whole lateen set to
    leeward of its mast (the good hand), once for each of `poses`, its lateens' sails given that
    pose's keys."""
    ship = load_ship(SHIPS / fname)
    for sid in ship.groups.get("plain sail", []):
        ship.sails[sid].state = SailState.SET
    base = _state(ship, 70.0, "starboard")
    ids = _whole_lateens(base["graph"])
    out = []
    for key, given in poses.items():
        snap = {**base["snap"], "sails": [dict(s) for s in base["snap"]["sails"]]}
        for s in snap["sails"]:
            if s["id"] in ids:
                s.update({"state": "set", "lug_side": "larboard", "backed": False, **given})
        out.append({"key": key, "snap": snap})
    return {"graph": base["graph"], "poses": out, "ids": ids}


# each whole lateen's drawn cloth at each pose: the points of the triangles the view lays for it
# (`ShipGL.meshOf`, their figure's number at float 13 of each vertex), its pieces cut at its mast;
# and its clew, the drawn point nearest where the sail's figure has it
CLOTH = """(d) => {
  const P = window.Projection, G = window.ShipGL, F = 18, out = {};
  d.poses.forEach((pose) => {
    const sk = P.buildSkeleton(d.graph, pose.snap);
    const mesh = G.meshOf(sk, {noLines: true}), verts = {}, got = {};
    [mesh.hull, mesh.rest].forEach((part) => {
      const a = part.fill.a;
      for (let k = 0; k + F <= part.fill.n; k += F) {
        (verts[a[k + 13]] = verts[a[k + 13]] || []).push([a[k], a[k + 1], a[k + 2]]);
      }
    });
    sk.figures.forEach((f, i) => {
      if (f.kind !== 'sail' || d.ids.indexOf(f.id) < 0 || !verts[i + 1]) return;
      got[f.id] = got[f.id] || {points: [], at: f.corners[2]};
      got[f.id].points = got[f.id].points.concat(verts[i + 1]);
    });
    const off = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
    Object.values(got).forEach((g) => {
      g.clew = g.points.reduce((a, b) => (off(b, g.at) < off(a, g.at) ? b : a));
      g.away = off(g.clew, g.at);
    });
    out[pose.key] = got;
  });
  return out;
}"""


# each whole lateen's yard, and its mast, at each pose: the ends of the strokes the view lays for
# it (each stroke's two ends in its first six floats, its figure's number at float 18)
SPARS = """(d) => {
  const P = window.Projection, G = window.ShipGL, F = 22, out = {};
  d.poses.forEach((pose) => {
    const sk = P.buildSkeleton(d.graph, pose.snap);
    const laid = G.meshOf(sk, {noLines: true}).rest.stroke, a = laid.a, got = {};
    for (let k = 0; k + F <= laid.n; k += F) {
      const f = sk.figures[a[k + 18] - 1];
      if (!f || f.kind !== 'spar' || d.spars.indexOf(f.id) < 0) continue;
      const at = Array.from(a.slice(k, k + 6));
      (got[f.id] = got[f.id] || []).push(at.slice(0, 3), at.slice(3));
    }
    out[pose.key] = got;
  });
  return out;
}"""


def _way(points: list) -> list[float]:
    """The unit way of a drawn spar from its lowest end to its highest."""
    low, high = min(points, key=lambda p: p[2]), max(points, key=lambda p: p[2])
    way = [b - a for a, b in zip(low, high, strict=True)]
    return [c / math.hypot(*way) for c in way]


def _turned_deg(a: list, b: list, axis: list) -> float:
    """How far `a` is turned about `axis` to come to `b`, to larboard seen from above."""
    dot = sum(p * q for p, q in zip(a, b, strict=True))
    up_a, up_b = (sum(p * q for p, q in zip(w, axis, strict=True)) for w in (a, b))
    cross = [a[i - 2] * b[i - 1] - a[i - 1] * b[i - 2] for i in range(3)]
    side = sum(p * q for p, q in zip(cross, axis, strict=True))
    return math.degrees(math.atan2(side, dot - up_a * up_b))


@pytest.mark.parametrize("hand", ["good", "bad"])
@pytest.mark.parametrize("fname", LATEEN_FILES)
def test_a_whole_lateens_yard_swings_with_its_sheet(gl_harness, fname, hand):
    """On the starboard tack, her sheet hauled close, by the wind, on her beam and eased right off:
    each whole lateen's yard as drawn is swung from her fore-and-aft line by the whole of her
    sheet's angle, her peak to leeward (to larboard) and her car to windward: about her mast's
    raked line on the good hand, and upright on the bad, where the yard lies on its mast."""
    side = {"good": "larboard", "bad": "starboard"}[hand]
    poses = {
        f"{a:g}": {"sheet_angle": math.radians(a), "lug_side": side} for a in (0.0, *SHEETS_DEG)
    }
    d = _posed(fname, poses)
    parts = {s["id"]: s for part in ("sails", "spars") for s in d["graph"][part]}
    yards = [parts[sid]["roles"]["yard"] for sid in d["ids"]]
    masts = {yard: parts[yard]["parent"] for yard in yards}
    d["spars"] = [*yards, *masts.values()]
    got = gl_harness.evaluate(SPARS, d)
    rows = {}
    for yard in yards:
        flat = _way(got["0"][yard])
        axis = _way(got["0"][masts[yard]]) if hand == "good" else [0.0, 0.0, 1.0]
        assert abs(flat[1]) < 1e-6, (fname, yard)  # hauled flat, in her fore-and-aft plane
        for a in SHEETS_DEG:
            way = _way(got[f"{a:g}"][yard])
            rows[yard, a] = (round(_turned_deg(flat, way, axis), 2), round(-way[1], 3))
    print(f"\n{fname}, {hand} hand: each yard's swing by her sheet's angle: {rows}")
    for (yard, a), (swung, to_leeward) in rows.items():
        assert swung == pytest.approx(a, abs=SWING_GIVE_DEG), (fname, yard, a, swung)
        assert to_leeward > 0.02, (fname, yard, a, to_leeward)  # her peak to leeward of her car
    assert not gl_harness.errors


def _banded(fname: str) -> bool:
    """Whether any whole lateen of `fname` has a reef band."""
    graph = queries.ship_graph(load_ship(SHIPS / fname))
    ids = _whole_lateens(graph)
    return any(s["reef_bands"] for s in graph["sails"] if s["id"] in ids)


def _area(points: list) -> float:
    """The whole area of the triangles whose corners `points` are, three by three."""
    total = 0.0
    for k in range(0, len(points) - 2, 3):
        a, b, c = points[k : k + 3]
        u, w = ([q - p for p, q in zip(a, x, strict=True)] for x in (b, c))
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        total += math.hypot(*n) / 2
    return total


REEFED_FILES = [f for f in LATEEN_FILES if _banded(f)]


@pytest.mark.parametrize("fname", REEFED_FILES)
def test_a_whole_lateens_reef_is_drawn(gl_harness, fname):
    """Each whole lateen with a reef in: its drawn cloth has the share of its area the engine leaves
    it (`reef_factor`, a quarter out), and its clew stands higher by half a metre at least (the
    polacre's fore lateen's by 3.3 m). As at 331f025e the same cloth was drawn with the reef in and
    out. The area is read with her sheet hauled flat, where the cloth lies in its cut's own plane:
    eased, her sheet holds her clew out square and stretches the drawn cloth, the whole one's more
    than the reefed one's. The rise is read there and eased."""
    poses = {
        f"{what} {a:g}": {"sheet_angle": math.radians(a), "reefs": n}
        for what, n in (("whole", 0), ("reefed", 1))
        for a in (0.0, EASED_DEG)
    }
    d = _posed(fname, poses)
    got = gl_harness.evaluate(CLOTH, d)
    sails = {s["id"]: s for s in d["graph"]["sails"]}
    rows = {}
    for sid in d["ids"]:
        if not sails[sid]["reef_bands"]:
            continue
        whole, reefed = (got[f"{what} 0"][sid]["points"] for what in ("whole", "reefed"))
        left = 1.0 - sails[sid]["reef_factor"]
        share = _area(reefed) / _area(whole)
        rises = [
            round(got[f"reefed {a:g}"][sid]["clew"][2] - got[f"whole {a:g}"][sid]["clew"][2], 2)
            for a in (0.0, EASED_DEG)
        ]
        rows[sid] = (round(share, 3), left, rises)
    print(f"\n{fname}: each reefed lateen's share of its area, the engine's, and its rise: {rows}")
    assert rows, fname
    for sid, (share, left, rises) in rows.items():
        assert left < 1.0 and share == pytest.approx(left, abs=AREA_GIVE), (fname, sid, rows[sid])
        assert min(rises) >= REEF_RISES_M, (fname, sid, rows[sid])
    assert not gl_harness.errors
