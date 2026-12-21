"""Package 135, step 6 (docs/design/Plan-Package135-Steps.md, "Step 6: the ships in sight"): the
ships in sight drawn in the WebGL view as the pilot drew them, from what the game serves.

- **A point of a ship in sight holds its place in the world as she heels** (the owner's note 9,
  nudge 173): her smoke, her lanterns and her flashes are taken into her own axes as upright
  (`ShipGL.intoHers`), so that her heel, put back by the view, leaves them where they are.
- **A ship in sight is drawn at her served place,** in the fixed view by the scene's eye, the
  depths' span taken out to her; she is let go from the card when she is no longer drawn.
- **On the page served a game with sails in sight** (the encounter), each served ship is drawn
  from her drawing asked by her key, nearest first; `&ships=0` draws none; her drawing is had by
  her key alone.

Skipped cleanly where Playwright, its browser or WebGL2 is missing.
"""

from __future__ import annotations

import math
import urllib.error
import urllib.request

import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from test_pictures import LiveGame  # noqa: E402
from test_ship_gl import CLIENT, HARNESS, _sun, chromium, open_page  # noqa: E402
from test_ship_gl_depth import _sails_set  # noqa: E402

ENCOUNTER = "data/scenarios/encounter.yaml"


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_game(tmp_path_factory):
    """The encounter served (the frigate, the cutter and the merchant brig in sight), held."""
    g = LiveGame(tmp_path_factory.mktemp("ship-gl-ships"), scenario=ENCOUNTER)
    try:
        g.driver.hold()
        yield g
    finally:
        g.close()


@pytest.fixture(scope="module")
def gl_harness(gl_browser):
    """test_ship_gl.py's harness page."""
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


HEELED = """(d) => {
  const G = window.ShipGL, o = d.o;
  // her view puts her heel back on what is given it in her own axes as upright
  const world = (q, h) => {
    const c = Math.cos(h), s = Math.sin(h);
    return [q[0], q[1] * c + q[2] * s, -q[1] * s + q[2] * c];
  };
  return d.heels.map((h) => ({
    p: world(G.intoHers(d.p, o, h), h),
    dir: world(G.intoHers(d.dir, o, h, true), h),
  }));
}"""


def test_a_point_of_a_ship_in_sight_holds_its_place_in_the_world_as_she_heels(gl_harness):
    """The owner's note 9: a ship in sight's smoke (and her lanterns, her flashes) does not move
    when she rolls; it is where the other ship puts it, turned and placed."""
    o = {"heel": 0.08, "heading": 0.7, "at": [320.0, -140.0, 0.0]}
    d = {"o": o, "p": [6.0, 1.5, 9.0], "dir": [0.0, 1.0, 0.0], "heels": [0.0, 0.12, -0.2, 0.31]}
    got = gl_harness.evaluate(HEELED, d)
    # where it truly is: her own heel on the point, turned by her heading and placed
    c, s = math.cos(o["heel"]), math.sin(o["heel"])
    q = [6.0, 1.5 * c + 9.0 * s, -1.5 * s + 9.0 * c]
    ct, st = math.cos(o["heading"]), math.sin(o["heading"])
    want = [q[0] * ct - q[1] * st + 320.0, q[0] * st + q[1] * ct - 140.0, q[2]]
    for g in got:
        assert all(abs(a - b) < 1e-9 for a, b in zip(g["p"], want, strict=True)), g
        assert all(abs(a - b) < 1e-9 for a, b in zip(g["dir"], got[0]["dir"], strict=True))


DRAWN = """(d) => {
  const P = window.Projection, G = window.ShipGL, cv = document.getElementById('gl');
  const her = P.buildSkeleton(d.her.graph, d.her.snap);
  const sk = P.buildSkeleton(d.other.graph, d.other.snap);
  const gl = cv.getContext('webgl2', { preserveDrawingBuffer: true });
  const shot = () => {
    const px = new Uint8Array(cv.width * cv.height * 4);
    gl.readPixels(0, 0, cv.width, cv.height, gl.RGBA, gl.UNSIGNED_BYTE, px);
    return px;
  };
  const base = { pxRatio: 1, finish: true, light: d.sun, shadow: false };
  const alone = G.render(cv, her, d.facing, 0, Object.assign({}, base, { eye: d.eye }));
  const a = shot();
  const other = { key: 'sail-test', skeleton: sk, heel: 0, heading: d.heading, at: d.at };
  const both = Object.assign({}, base, { eye: d.eye, others: [other] });
  const withHer = G.render(cv, her, d.facing, 0, both);
  const b = shot();
  let differ = 0;
  for (let i = 0; i < a.length; i += 4) {
    if (a[i] !== b[i] || a[i + 1] !== b[i + 1] || a[i + 2] !== b[i + 2]) differ++;
  }
  const kept = cv.__shipgl.others.length, on = !!other.mesh.hull.__on;
  G.render(cv, her, d.facing, 0, Object.assign({}, base, { eye: d.eye }));
  return {
    alone: [alone.near, alone.far], withHer: [withHer.near, withHer.far], differ: differ,
    kept: kept, on: on, after: cv.__shipgl.others.length, released: !other.mesh.hull.__on,
  };
}"""


def test_a_ship_in_sight_is_drawn_at_her_place_and_let_go_when_she_is_not(gl_harness):
    """A cutter 60 m off her starboard beam, between the scene's eye 400 m off and her, is drawn
    (pixels of the view change), the depths' span taken out to her; drawn again without her,
    her parts are let go from the card."""
    d = {
        "her": _sails_set("frigate-36.yaml", True),
        "other": _sails_set("cutter.yaml", True),
        "facing": math.pi / 2,  # the view from her starboard beam
        "eye": 400.0,
        "at": [0.0, 60.0, 0.0],
        "heading": 0.4,
        "sun": _sun(200.0, 40.0),
    }
    got = gl_harness.evaluate(DRAWN, d)
    assert got["differ"] > 2000, got
    assert got["withHer"][0] < got["alone"][0] - 40.0, got  # nearer the eye, by her 60 m
    assert got["kept"] == 1 and got["on"], got
    assert got["after"] == 0 and got["released"], got
    assert not gl_harness.errors


def _get(url: str) -> int:
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def test_the_page_draws_each_ship_served_by_her_drawing_asked_by_her_key(gl_browser, gl_game):
    """On the encounter served, each ship in sight the snapshot serves is drawn, nearest first,
    from her drawing asked by her key; any other key is refused; `&ships=0` draws none."""
    pg = open_page(gl_browser, gl_game, "?view=webgl", width=1000, height=700)
    try:
        keys = pg.evaluate("FreeSailApp.state.snapshot.ships.map((s) => s.key)")
        assert keys, "the encounter serves sails in sight"
        pg.wait_for_function(
            "(n) => FreeSailApp.shipsDrawn().length === n", arg=len(keys), timeout=30000
        )
        assert pg.evaluate("FreeSailApp.shipsDrawn()") == keys
        assert all(_get(f"{gl_game.url}/api/sail/{k}") == 200 for k in keys)
        assert _get(f"{gl_game.url}/api/sail/sail-00000000") == 404
        assert not pg.errors
    finally:
        pg.close()
    pg = open_page(gl_browser, gl_game, "?view=webgl&ships=0", width=1000, height=700)
    try:
        pg.wait_for_timeout(1500)
        assert pg.evaluate("FreeSailApp.shipsDrawn()") == []
        assert not pg.errors
    finally:
        pg.close()
