"""Nudge 295, item 1 (the owner's P-10: "in the trial-5 version the lateen clew on the polacre
still hung a bit too low visually"): a whole lateen's cloth turns about its yard as its sheet is
eased, so that its clew rises as it goes out to leeward, where its whole cut swung about an upright
through its slings, and on the good hand about its mast's raked line, kept every corner's height or
lowered it. Read from what the WebGL view lays (`ShipGL.meshOf`, the triangles it draws, each
carrying its figure's number), not from pixels, on every committed ship's whole lateens on the good
hand at two angles of the sheet.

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
RISES_M = 0.5  # the least a clew rises between the two (the least measured: 0.67 m)
GOES_OUT_M = 0.5  # the least its cloth goes farther out to leeward (the least measured: 0.84 m)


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


def _on_the_good_hand(fname: str) -> dict:
    """The ship of `fname` under plain sail on the starboard tack, every whole lateen set to
    leeward of its mast (the good hand), at each of the two angles of its sheet."""
    ship = load_ship(SHIPS / fname)
    for sid in ship.groups.get("plain sail", []):
        ship.sails[sid].state = SailState.SET
    base = _state(ship, 70.0, "starboard")
    ids = _whole_lateens(base["graph"])
    poses = []
    for deg in (CLOSE_DEG, EASED_DEG):
        snap = {**base["snap"], "sails": [dict(s) for s in base["snap"]["sails"]]}
        for s in snap["sails"]:
            if s["id"] in ids:
                s.update(state="set", sheet_angle=math.radians(deg), lug_side="larboard")
                s["backed"] = False
        poses.append({"key": str(int(deg)), "snap": snap})
    return {"graph": base["graph"], "poses": poses, "ids": ids}


# each whole lateen's drawn cloth at each pose: the points of the triangles the view lays for it
# (`ShipGL.meshOf`, their figure's number at float 13 of each vertex), its pieces cut at its mast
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
      got[f.id] = (got[f.id] || []).concat(verts[i + 1]);
    });
    out[pose.key] = got;
  });
  return out;
}"""


@pytest.mark.parametrize("fname", LATEEN_FILES)
def test_a_whole_lateens_clew_rises_as_its_sheet_is_eased(gl_harness, fname):
    """Each whole lateen on the good hand, its sheet eased from 20 to 60 degrees: the lowest point
    of its drawn cloth, its clew, stands at least RISES_M higher, and its cloth goes farther out to
    leeward (to larboard on the starboard tack). Where its cut swung whole about an upright line
    through its slings, and on the good hand about its mast's raked line, its clew kept its height
    or went lower as it went out: the polacre's fore lateen's 2.09 m above the water at 20 degrees
    and 1.58 m at 60 (the owner's "hung a bit too low")."""
    d = _on_the_good_hand(fname)
    assert d["ids"]
    got = gl_harness.evaluate(CLOTH, d)
    close, eased = got[str(int(CLOSE_DEG))], got[str(int(EASED_DEG))]
    rows = {}
    for sid in d["ids"]:
        assert close.get(sid) and eased.get(sid), (fname, sid)
        low = [min(p[2] for p in pose[sid]) for pose in (close, eased)]
        out = [-min(p[1] for p in pose[sid]) for pose in (close, eased)]
        rows[sid] = (round(low[0], 3), round(low[1], 3), round(out[0], 3), round(out[1], 3))
    print(f"\n{fname}: each whole lateen's clew (m above the water) and reach to leeward: {rows}")
    for sid, (low0, low1, out0, out1) in rows.items():
        assert low1 - low0 >= RISES_M, (fname, sid, rows[sid])
        assert out1 - out0 >= GOES_OUT_M, (fname, sid, rows[sid])
    assert not gl_harness.errors
