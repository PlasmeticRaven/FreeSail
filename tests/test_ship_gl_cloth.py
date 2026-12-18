"""Package 135, step 5 (docs/design/Plan-Package135-Steps.md, "Step 5: the cloth"): her flags as
cloth in the WebGL view, as the pilot drew them, and the mizen sheet led to its held clew.

- **Her flags under every combination of the parts** (the pilot's V-g24 check, made a test): the
  page's own check (`FreeSailApp.flagsDrawn`) draws the view under every combination of its parts
  and once more with each served flag left out; a flag that shows in its camera's view alone and
  in no pixel under a combination is a fault.
- **The cloth casts its shadow and takes hers:** with the sun on her larboard quarter her ensign's
  cloth darkens the spanker behind it; with the sun ahead her sails darken the ensign, and with
  the sun abeam they do not.
- **The cloth stands still while the clock is held,** whatever the page's own time, and moves as
  the clock runs; on the page served and held, two draws apart are the same.
- **A line made fast at a corner of a sail her masts hold** (its sheet at its clew) is led to that
  corner where it is held, and every other line's ends are as filed: on every ship file with
  every sail forced aback, and the tartane's mizen sheet (1b's open item) followed to its clew.

Skipped cleanly where Playwright, its browser or WebGL2 is missing.
"""

from __future__ import annotations

import numpy as np
import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from test_ship_gl import (  # noqa: E402
    ABACK_POSES,
    CLIENT,
    HARNESS,
    HELD_STATES,
    SHIP_FILES,
    _all_sails_set,
    _sun,
    chromium,
    held_game,
    open_page,
)
from test_ship_gl_depth import _sails_set  # noqa: E402

from freesail.world import flags as F  # noqa: E402


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_game(tmp_path_factory):
    """test_ship_gl.py's game, served and held."""
    yield from held_game(tmp_path_factory.mktemp("ship-gl-cloth"))


@pytest.fixture(scope="module")
def gl_harness(gl_browser):
    """test_ship_gl.py's harness page: the stylesheet and the view's scripts, a canvas and an SVG
    view of the same size."""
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


# her ensign at the peak: a red field and its canton, as a served flag's drawing
ENSIGN = {
    "place": "peak",
    "name": "red ensign",
    "words": "the red ensign",
    "drawing": {
        "proportion": [1.0, 2.0],
        "parts": [
            {"rect": [0.0, 0.0, 1.0, 1.0], "colour": "red"},
            {"rect": [0.0, 0.0, 0.5, 0.5], "colour": "blue"},
        ],
    },
}
FACING = 2.4  # the view from her larboard quarter, the ensign before the spanker (radians)
APPARENT_SPEED = 6.0  # the apparent wind on the cloth (m/s)
DARKER = 30  # a pixel's red, green and blue, summed, this much darker is in a shadow
CAST_LEAST = 400  # the pixels the ensign's shadow darkens on the spanker, at the fewest
CAST_EDGE_MOST = 100  # the pixels its edges alone change where it casts no shadow, at the most
TAKEN_LEAST = 0.5  # the share of the ensign her sails shade with the sun ahead, at the least
TAKEN_ABEAM_MOST = 0.02  # and with the sun abeam, at the most
HELD_GIVE_M = 1e-4  # a line's drawn end on the corner held, or on its filed place (m)
LED_LEAST_M = 0.1  # the tartane's mizen sheet's end led at least this far to its clew (m)


def _frigate_with_her_ensign() -> dict:
    """The frigate under working sail with her ensign at the peak."""
    d = _sails_set("frigate-36.yaml", True)
    d["snap"]["flags"] = [ENSIGN]
    return d


SHADED = """(d) => {
  const P = window.Projection, G = window.ShipGL, cv = document.getElementById('gl');
  const sk = P.buildSkeleton(d.graph, d.snap);
  const bare = P.buildSkeleton(d.graph, Object.assign({}, d.snap, {flags: []}));
  const flags = new Set();
  sk.figures.forEach((f, i) => { if (f.kind === 'flag') flags.add(i + 1); });
  const cloth = {t: 0, wall: 0, angle: d.snap.wind.apparent_angle, speed: d.speed};
  function pixels(s, o) {
    const made = G.render(cv, s, d.facing, 0, Object.assign({pxRatio: 1, finish: true, cloth}, o));
    const gl = cv.__shipgl.gl, w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
    const a = new Uint8Array(w * h * 4);
    gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, a);
    return {a, made};
  }
  const lum = (a, k) => a[k] + a[k + 1] + a[k + 2];
  const out = [];
  d.suns.forEach(sun => {
    const on = pixels(sk, {light: sun});
    const ids = G.passes(cv).ids;
    const off = pixels(sk, {light: sun, shadow: false}).a;
    const without = pixels(bare, {light: sun}).a;
    const withoutOff = pixels(bare, {light: sun, shadow: false}).a;
    let flag = 0, taken = 0, cast = 0, edges = 0;
    for (let i = 0; i < on.a.length; i += 4) {
      if (flags.has(ids[i] + 256 * ids[i + 1] + 65536 * ids[i + 2])) {
        flag++;
        if (lum(off, i) - lum(on.a, i) > d.darker) taken++;
      } else {
        if (lum(without, i) - lum(on.a, i) > d.darker) cast++;
        if (lum(withoutOff, i) - lum(off, i) > d.darker) edges++;
      }
    }
    out.push({flags: on.made.flags, shadow: on.made.shadow, flag, taken, cast, edges});
  });
  return out;
}"""


def test_her_flags_cloth_casts_its_shadow_and_takes_hers(gl_harness):
    """With the sun on her larboard quarter, low, her ensign's cloth darkens the spanker behind
    it, which it does not with the shadows off (its edges alone then); with the sun ahead her
    sails shade the most of the ensign, and with the sun abeam next to none of it. The flags are
    drawn as cloth alone: the mesh leaves the flat flag out."""
    suns = {"quarter": _sun(210.0, 20.0), "ahead": _sun(0.0, 30.0), "abeam": _sun(90.0, 40.0)}
    d = dict(
        _frigate_with_her_ensign(),
        facing=FACING,
        speed=APPARENT_SPEED,
        darker=DARKER,
        suns=list(suns.values()),
    )
    got = dict(zip(suns, gl_harness.evaluate(SHADED, d), strict=True))
    print(f"\nthe ensign's cloth and the shadows: {got}")
    for name, g in got.items():
        assert g["flags"] == 1 and g["shadow"] is True and g["flag"] > 0, name
    quarter = got["quarter"]
    assert quarter["cast"] >= CAST_LEAST and quarter["edges"] <= CAST_EDGE_MOST, quarter
    assert got["ahead"]["taken"] >= TAKEN_LEAST * got["ahead"]["flag"], got["ahead"]
    assert got["abeam"]["taken"] <= TAKEN_ABEAM_MOST * got["abeam"]["flag"], got["abeam"]
    assert not gl_harness.errors


STILL = """(d) => {
  const P = window.Projection, G = window.ShipGL, cv = document.getElementById('gl');
  const sk = P.buildSkeleton(d.graph, d.snap);
  const angle = d.snap.wind.apparent_angle;
  return d.clocks.map(([t, wall]) => {
    const made = G.render(cv, sk, d.facing, 0, {pxRatio: 1, finish: true, light: d.sun,
                                                cloth: {t, wall, angle, speed: d.speed}});
    return {png: cv.toDataURL('image/png'), steps: made.ms.clothSteps, flags: made.flags};
  });
}"""


def test_the_cloth_stands_still_while_the_clock_is_held(gl_harness):
    """On the game's clock (V-g18): drawn again and again at the same game time, whatever the
    page's own time, the cloth takes no step and the picture is the same; as the clock runs, it
    steps and moves; held again, it stands."""
    # (the game's clock, the page's own), seconds: held over two seconds of the page's, then run
    # a fifth of a second, then held
    clocks = [[5.0, 0.0], [5.0, 1.0], [5.0, 2.0], [5.2, 2.2], [5.2, 3.0], [5.2, 4.0]]
    d = dict(
        _frigate_with_her_ensign(),
        facing=FACING,
        speed=APPARENT_SPEED,
        sun=_sun(115.0, 35.0),
        clocks=clocks,
    )
    got = gl_harness.evaluate(STILL, d)
    assert [g["flags"] for g in got] == [1] * len(clocks)
    steps = [g["steps"] for g in got]
    assert steps[1] == steps[2] == 0 and steps[4] == steps[5] == 0, steps
    assert steps[3] > 0, steps
    assert got[0]["png"] == got[1]["png"] == got[2]["png"]
    assert got[3]["png"] != got[2]["png"]
    assert got[3]["png"] == got[4]["png"] == got[5]["png"]
    assert not gl_harness.errors


# the lines' drawn ends from the mesh, and each held sail's corners as filed and as held
LED = """(d) => {
  const P = window.Projection, G = window.ShipGL;
  const sk = P.buildSkeleton(d.graph, d.snap);
  const mesh = G.meshOf(sk, {}), S = 22, drawn = {};
  [mesh.hull, mesh.rest].forEach(part => [part.stroke, part.clear].forEach(g => {
    for (let k = 0; k + S <= g.n; k += S) {
      drawn[g.a[k + 18]] = [[g.a[k], g.a[k + 1], g.a[k + 2]], [g.a[k + 3], g.a[k + 4], g.a[k + 5]]];
    }
  }));
  const held = G.pressedOf(sk), sails = {};
  Object.keys(held).forEach(i => {
    const f = sk.figures[i], g = held[i].grid, n = g.length - 1;
    const path = f.whole || f.path;
    sails[f.id] = {
      filed: path.map(seg => seg[seg.length - 1]),
      held: [g[0][0], g[n][0], g[n][n], g[0][n]],
    };
  });
  const lines = [];
  sk.figures.forEach((f, i) => {
    if (f.kind === 'line' && sails[f.of] && drawn[i + 1]) {
      lines.push({id: f.id, of: f.of, filed: f.pts, drawn: drawn[i + 1]});
    }
  });
  return {lines, sails};
}"""


def _led(got: dict) -> list[tuple[str, float]]:
    """Each line of a sail her masts hold, checked: an end at a corner of the sail as filed is
    drawn at that corner where it is held, the corner held nearest it; every other end where it
    was filed. The ends led, with how far (m)."""
    led = []
    for line in got["lines"]:
        sail = got["sails"][line["of"]]
        corners = [np.asarray(p, float) for p in sail["filed"]]
        held = [np.asarray(p, float) for p in sail["held"]]
        for end, drawn in zip(line["filed"], line["drawn"], strict=True):
            p, q = np.asarray(end, float), np.asarray(drawn, float)
            at = min(corners, key=lambda c: float(np.linalg.norm(p - c)))
            if np.linalg.norm(p - at) < 1e-3:
                want = min(held, key=lambda h: float(np.linalg.norm(h - at)))
            else:
                want = p
            assert np.linalg.norm(q - want) < HELD_GIVE_M, (line["id"], end, drawn, want.tolist())
            if np.linalg.norm(q - p) > HELD_GIVE_M:
                led.append((line["id"], round(float(np.linalg.norm(q - p)), 3)))
    return led


@pytest.mark.parametrize("fname", SHIP_FILES)
def test_a_line_made_fast_at_a_held_sails_corner_is_led_to_it(gl_harness, fname):
    """On every ship file, every sail bent and set and forced aback on either tack: each line of
    a sail her masts hold (`ShipGL.pressedOf`) that is made fast at one of its corners as filed is
    drawn to that corner where it is held, and every other end of it where it was filed."""
    led = {}
    for state in ("forced aback, starboard", "forced aback, larboard"):
        awa, tack, aback = HELD_STATES[state]
        got = gl_harness.evaluate(LED, _all_sails_set(fname, awa, tack, aback))
        led[state] = _led(got)
    print(f"\n{fname}: the lines' ends led to their held corners (m): {led}")
    assert not gl_harness.errors


def test_the_tartanes_mizen_sheet_is_led_to_its_held_clew(gl_harness):
    """1b's open item: with both her lateens aback, her mizzen's clew is held at her mast's face,
    and its sheet, which stood off it where the clew was filed, is drawn to it."""
    make, _want = ABACK_POSES["tartane-lateens"]
    led = dict(_led(gl_harness.evaluate(LED, make())))
    print(f"\nthe tartane's lines led (m): {led}")
    sheets = {k: v for k, v in led.items() if k.startswith("mizzen.") and "sheet" in k}
    assert sheets and max(sheets.values()) >= LED_LEAST_M, led
    assert not gl_harness.errors


# ---------------------------------------------------------------------------
# The page's own check of her flags (V-g24), on the game served and held
# ---------------------------------------------------------------------------


def _hoist() -> dict:
    """A hoist of two numeral flags at her main topgallant masthead, as served."""

    def flag(name: str) -> dict:
        row = F.signal_flag("britain", name, 1805)
        return {"name": name, "words": row.words, "drawing": row.flag.served_drawing()}

    return {
        "place": "main topgallant masthead",
        "key": "a",
        "words": "two flags at the main",
        "flags": [flag("numeral 2"), flag("numeral 5")],
    }


FLAGS_DRAWN = """([ensign, hoist]) => {
  const A = window.FreeSailApp, snap = A.state.snapshot;
  A.state.snapshot = Object.assign({}, snap, {flags: [ensign], hoists: [hoist]});
  const r = A.flagsDrawn();
  const least = r.flags.map((_, i) => Math.min(...r.rows.map((x) => x.px[i])));
  A.state.snapshot = snap;
  A.drawShip();
  return {flags: r.flags, combinations: r.combinations, alone: r.alone, least: least,
          faults: r.faults};
}"""

# the page's canvas drawn now, in the same task as its draw
CANVAS = """() => {
  window.FreeSailApp.drawShip();
  return document.getElementById('ship-gl').toDataURL('image/png');
}"""


def test_her_flags_are_drawn_under_every_combination_of_the_parts(gl_browser, gl_game):
    """The pilot's V-g24 check: her ensign at the peak and a hoist at her main topgallant
    masthead, each drawn in some pixel of the view under every combination of the light, the
    orbit, the flashes, the smoke, the cloth, the press and the shadows wherever its camera's
    view alone shows it; and the page held draws the cloth the same from one moment to the
    next. The coast (step 7) is waited for first: it comes from its own ask, after the page's
    first frame, and is drawn once when it does."""
    pg = open_page(gl_browser, gl_game, "?view=webgl", width=800, height=600)
    try:
        pg.wait_for_function("() => window.FreeSailApp.coastDrawn() !== null", timeout=60_000)
        pg.evaluate("() => window.FreeSailApp.drawShip()")
        first = pg.evaluate(CANVAS)
        pg.wait_for_timeout(600)
        assert pg.evaluate(CANVAS) == first, "the cloth moved while the clock was held"
        r = pg.evaluate(FLAGS_DRAWN, [ENSIGN, _hoist()])
        print(
            f"\n{r['combinations']} combinations; each flag's fewest pixels: "
            f"{dict(zip(r['flags'], r['least'], strict=True))}; alone: {r['alone']}"
        )
        assert r["combinations"] == 2**7
        assert len(r["flags"]) == 2 and all(n > 0 for n in r["alone"]["fixed"]), r["alone"]
        assert all(n > 0 for n in r["alone"]["orbit"]), r["alone"]
        assert not r["faults"], r["faults"]
        assert not pg.errors
    finally:
        pg.close()


SWITCHED = """(ensign) => {
  const G = window.ShipGL, real = G.render, A = window.FreeSailApp, snap = A.state.snapshot;
  let got = null;
  G.render = function (c, sk, f, h, o) {
    const made = real.apply(this, arguments);
    const nums = new Set(), groups = new Set();
    sk.figures.forEach((x, i) => { if (x.kind === 'flag') { nums.add(i + 1); groups.add(x.of); } });
    const fill = made.mesh.rest.fill;
    let laid = 0;
    for (let k = 0; k + 18 <= fill.n; k += 18) if (nums.has(fill.a[k + 13])) laid++;
    got = {cloth: !!o.cloth, drawn: made.flags, flags: groups.size, laid: laid};
    return made;
  };
  try {
    A.state.snapshot = Object.assign({}, snap, {flags: [ensign]});
    A.drawShip();
  } finally {
    A.state.snapshot = snap;
    G.render = real;
    A.drawShip();
  }
  return got;
}"""


def test_the_cloth_switch_lays_the_flags_flat(gl_browser, gl_game):
    """`&cloth=0`, a tester's switch: her flags laid flat in the mesh and no cloth drawn. On by
    default: the mesh leaves them out, and each is drawn as cloth."""
    for query, cloth in (("?view=webgl", True), ("?view=webgl&cloth=0", False)):
        pg = open_page(gl_browser, gl_game, query, width=800, height=600)
        try:
            got = pg.evaluate(SWITCHED, ENSIGN)
            assert got["flags"] == 1 and got["cloth"] is cloth, (query, got)
            if cloth:
                assert got["drawn"] == 1 and got["laid"] == 0, (query, got)
            else:
                assert got["drawn"] == 0 and got["laid"] > 0, (query, got)
            assert not pg.errors
        finally:
            pg.close()
