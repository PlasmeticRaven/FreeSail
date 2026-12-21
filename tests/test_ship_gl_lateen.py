"""Nudge 295, item 1 (the owner's P-10: "in the trial-5 version the lateen clew on the polacre
still hung a bit too low visually"): a whole lateen's cloth turns about its yard as its sheet is
eased, so that its clew rises as it goes out to leeward, where its whole cut swung about an upright
through its slings, and on the good hand about its mast's raked line, kept every corner's height or
lowered it. Read from what the WebGL view lays (`ShipGL.meshOf`, the triangles it draws, each
carrying its figure's number), not from pixels, on every committed ship's whole lateens on the good
hand at two angles of the sheet.

And the owner's note 4 of 2026-12-21 ("Visible reefs for lateens in the new viewer"): a lateen's
reef is drawn, its foot raised as far as leaves the area the engine gives it; a reefed lateen was
drawn as a whole one, its class's word alone telling them apart.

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
CLOSE_DEG = 20.0  # her sheet hauled in, by the wind
EASED_DEG = 60.0  # eased off, the wind on her quarter
AREA_GIVE = 0.02  # the drawn cloth's area against the engine's share, its edges bellied
TURN_GIVE_M = 0.01  # the drawn clew against its own cut turned about its yard (1 mm, measured)
REEF_RISES_M = 0.5  # the least a reefed clew stands above the whole one's (1.33 the least)
GOES_OUT_M = 0.5  # the least its clew goes farther out to leeward (the least measured: 1.84 m)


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


def _turned_rise(sail: dict, close_deg: float, eased_deg: float) -> float:
    """How much higher a whole lateen's clew stands at the one angle of its sheet than at the
    other, its cut [tack, throat, peak, clew] turned about its head's line: its height below its
    place on that line, by the two cosines."""
    _tack, (tx, tz), (px, pz), (cx, cz) = sail["corners_m"]
    hx, hz = px - tx, pz - tz
    t = ((cx - tx) * hx + (cz - tz) * hz) / (hx * hx + hz * hz)
    below = tz + t * hz - cz
    return below * (math.cos(math.radians(close_deg)) - math.cos(math.radians(eased_deg)))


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


@pytest.mark.parametrize("fname", LATEEN_FILES)
def test_a_whole_lateens_clew_rises_as_its_sheet_is_eased(gl_harness, fname):
    """Each whole lateen on the good hand, its sheet eased from 20 to 60 degrees: its clew as
    drawn stands higher, by as much as its own cut turned about its yard has it, and goes farther
    out to leeward (to larboard on the starboard tack). Where its cut swung whole about an upright
    line through its slings, and on the good hand about its mast's raked line, its clew kept its
    height or went lower as it went out: the polacre's fore lateen's 2.09 m above the water at 20
    degrees and 1.68 m at 60 (the owner's "hung a bit too low"); now 2.41 and 4.30."""
    angles = {"close": CLOSE_DEG, "eased": EASED_DEG}
    d = _posed(fname, {k: {"sheet_angle": math.radians(a)} for k, a in angles.items()})
    assert d["ids"]
    got = gl_harness.evaluate(CLOTH, d)
    close, eased = got["close"], got["eased"]
    rows = {}
    for sid in d["ids"]:
        assert close.get(sid) and eased.get(sid), (fname, sid)
        assert close[sid]["away"] < 0.01 and eased[sid]["away"] < 0.01, (fname, sid)  # drawn there
        clews = [pose[sid]["clew"] for pose in (close, eased)]
        rows[sid] = (*(round(c[2], 3) for c in clews), *(round(-c[1], 3) for c in clews))
    print(f"\n{fname}: each whole lateen's clew (m above the water) and how far to leeward: {rows}")
    sails = {s["id"]: s for s in d["graph"]["sails"]}
    for sid, (low0, low1, out0, out1) in rows.items():
        want = _turned_rise(sails[sid], CLOSE_DEG, EASED_DEG)
        assert want > 0.1 and low1 - low0 == pytest.approx(want, abs=TURN_GIVE_M), (
            fname,
            sid,
            want,
            rows[sid],
        )
        assert out1 - out0 >= GOES_OUT_M, (fname, sid, rows[sid])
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
    out."""
    angle = {"sheet_angle": math.radians(35.0)}
    d = _posed(fname, {"whole": {**angle, "reefs": 0}, "reefed": {**angle, "reefs": 1}})
    got = gl_harness.evaluate(CLOTH, d)
    sails = {s["id"]: s for s in d["graph"]["sails"]}
    rows = {}
    for sid in d["ids"]:
        if not sails[sid]["reef_bands"]:
            continue
        whole, reefed = got["whole"][sid]["points"], got["reefed"][sid]["points"]
        left = 1.0 - sails[sid]["reef_factor"]
        share = _area(reefed) / _area(whole)
        rises = got["reefed"][sid]["clew"][2] - got["whole"][sid]["clew"][2]
        rows[sid] = (round(share, 3), left, round(rises, 2))
    print(f"\n{fname}: each reefed lateen's share of its area, the engine's, and its rise: {rows}")
    assert rows, fname
    for sid, (share, left, rises) in rows.items():
        assert left < 1.0 and share == pytest.approx(left, abs=AREA_GIVE), (fname, sid, rows[sid])
        assert rises >= REEF_RISES_M, (fname, sid, rows[sid])
    assert not gl_harness.errors
