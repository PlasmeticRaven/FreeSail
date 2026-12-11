"""Package 135, step 1 (docs/design/Plan-Package135-Step1.md, "The pictures"): the WebGL view in
the page and in the suite's Chromium, with no picture's bytes pinned (the lead's nudge 168, point
5: the suite's software drawing differs in its last bits across systems, carried faults 74 and
77). What both systems meet is pinned instead: each pose over the day's floors, a night picture
on its own record, the words under the pointer at set pixels, the dashes at the share the
stylesheet gives them, and what the page does with no WebGL2 or with its context lost.

- **The switch.** The SVG view is the default; `?view=webgl` and the key g put the canvas over
  it, the SVG drawing no figures under it, and back.
- **The caption** in its own band above the view, fitted to its width at a narrow window.
- **The words under the pointer** over the canvas are the SVG's title at the same point: a
  sail's in its middle, none over the sky or the sea; and every figure's words
  (`ShipGL.wordsOf`) the SVG's title of it.
- **The pictures**: each pose of the depth checker's (tests/test_ship_gl_depth.py) drawn in the
  day's light over tests/test_pictures.py's floors, its record saying the sun is up and her
  shadows drawn; the same poses by night, the record saying the sun is down, no shadows, the
  sky and the light the night's, and the picture darker than the day's.
- **Dashes**: a sail blown out is drawn dashed as the stylesheet has it (3 on, 2 off), and its
  outline covered at that share in the figures' pass.
- **A context lost** is drawn by the SVG with a note, and the canvas taken up again when the
  browser gives it back; **a browser that gives no WebGL2** draws the SVG with a note.
- **Her hull kept** from one snapshot's mesh to the next (`ShipGL.meshOf`).

Skipped cleanly where Playwright, its browser, Pillow or WebGL2 is missing.
"""

from __future__ import annotations

import base64
import io
import json
import math

import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
PIL_Image = pytest.importorskip("PIL.Image", reason="Pillow decodes the pictures")

import numpy as np  # noqa: E402
from test_pictures import (  # noqa: E402
    BLANK_STD,
    DARK_FRACTION,
    DARK_LEVEL,
    LiveGame,
    chromium_path,
)
from test_ship_gl_depth import CLIENT, POSES  # noqa: E402

from freesail.api import queries  # noqa: E402
from freesail.ship.loader import load_ship  # noqa: E402
from freesail.ship.parts import SailState  # noqa: E402


def _sun(bearing_deg: float, altitude_deg: float) -> list[float]:
    """The sun as a unit vector in her own axes (x ahead, y to starboard, z up), at a bearing
    from her head toward her starboard side and an altitude."""
    b, a = math.radians(bearing_deg), math.radians(altitude_deg)
    return [math.cos(b) * math.cos(a), math.sin(b) * math.cos(a), math.sin(a)]


# a forenoon's sun abaft her starboard beam, 35 degrees up; a night's, 20 below on the beam
DAY_SUN = _sun(115.0, 35.0)
NIGHT_SUN = _sun(90.0, -20.0)
FACINGS_DEG = (45, 135, 225, 315)
# the day's light ends at 7 degrees below the horizon (`lightOf`'s `day`); the night's light
NIGHT_DEG = -7.0
NIGHT_AMBIENT = (0.2, 0.23, 0.34)
# a sail blown out, as the stylesheet draws it (client/style.css, `.sail.blown_out`)
BLOWN_OUT_DASH = (3.0, 2.0)
SET_OUTLINE_LEAST = 0.9  # a set sail's outline on its own number at least this share of steps
DASH_GIVE = 0.12  # a blown-out outline's share off the dash's (0.6) by no more than this
CAPTION_LEAST_PX = 9.0  # client/app.js's, the smallest the band's words are fitted to


# ---------------------------------------------------------------------------
# The browser, the game served and the harness page
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def gl_browser():
    """The suite's Chromium (the pre-installed browser; no download is made)."""
    try:
        pw = sync_api.sync_playwright().start()
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"Playwright could not start: {e}")
    try:
        browser = pw.chromium.launch(headless=True, executable_path=chromium_path())
    except Exception as e:  # noqa: BLE001
        pw.stop()
        pytest.skip(f"no browser for Playwright here: {e}")
    try:
        yield browser
    finally:
        browser.close()
        pw.stop()


@pytest.fixture(scope="module")
def gl_game(tmp_path_factory):
    """The browser game served (tests/test_pictures.py's: the frigate in pilot water off
    Falmouth), held, so that her picture stands still while it is read."""
    g = LiveGame(tmp_path_factory.mktemp("ship-gl"))
    try:
        g.driver.hold()
        yield g
    finally:
        g.close()


def open_page(browser, game, query="", width=1280, height=900, init=None):
    """The game's page, connected, its ship drawn."""
    pg = browser.new_page(viewport={"width": width, "height": height})
    errors: list[str] = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    if init:
        pg.add_init_script(init)
    pg.goto(game.url + "/" + query)
    pg.wait_for_function("document.getElementById('status').textContent === 'connected'")
    pg.wait_for_function(
        "!document.getElementById('ship-gl').hidden"
        " || document.querySelectorAll('#ship-view g.rig > *').length > 0"
    )
    pg.evaluate("document.activeElement && document.activeElement.blur()")
    pg.errors = errors  # type: ignore[attr-defined]
    return pg


HARNESS = (
    '<html><body style="margin:0"><canvas id="gl" width="960" height="600" '
    'style="width:960px;height:600px"></canvas>'
    '<svg id="v" class="ship-view" width="960" height="600"></svg></body></html>'
)


@pytest.fixture(scope="module")
def gl_harness(gl_browser):
    """A blank page with the stylesheet and the view's scripts, a canvas and an SVG view of the
    same size: poses drawn in it from their graph and snapshot as the page draws the game's."""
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


def decode(data_url: str) -> np.ndarray:
    """A canvas's PNG (a data URL) as RGBA floats, decoded by Pillow, not by the page."""
    raw = base64.b64decode(data_url.split(",", 1)[1])
    img = PIL_Image.open(io.BytesIO(raw))
    img.load()
    return np.asarray(img.convert("RGBA"), dtype=np.float64)


def over(rgba: np.ndarray, under: tuple[float, float, float]) -> np.ndarray:
    """A picture laid over a colour (0 to 1), as the page lays the canvas over the SVG's sky."""
    a = rgba[..., 3:4] / 255.0
    return rgba[..., :3] * a + np.asarray(under) * 255.0 * (1.0 - a)


def floors(rgb: np.ndarray, what: str) -> dict[str, float]:
    """tests/test_pictures.py's floors: not blank, and dark strokes on it."""
    lum = rgb.mean(axis=2)
    std, dark = float(lum.std()), float((lum < DARK_LEVEL).mean())
    assert std > BLANK_STD, f"{what} is blank (std {std:.1f})"
    assert dark > DARK_FRACTION, f"{what} has no dark strokes ({dark:.4%} dark)"
    return {"std": std, "dark": dark, "mean": float(lum.mean())}


# ---------------------------------------------------------------------------
# The switch, the caption's band, the words under the pointer
# ---------------------------------------------------------------------------

DRAWN = """() => ({
  canvas: !document.getElementById('ship-gl').hidden,
  figures: document.querySelectorAll('#ship-view g.rig > *').length,
  band: !document.getElementById('ship-caption').hidden,
  words: document.getElementById('ship-caption').textContent,
  svgCaption: document.querySelectorAll('#ship-view text.caption').length,
})"""


def test_the_svg_is_the_default_and_the_webgl_view_is_behind_its_switch(gl_browser, gl_game):
    pg = open_page(gl_browser, gl_game)
    try:
        first = pg.evaluate(DRAWN)
        assert not first["canvas"] and not first["band"]
        assert first["figures"] > 100 and first["svgCaption"] == 1
        pg.keyboard.press("g")  # the key: the canvas over the view, the SVG drawing no figures
        pg.wait_for_function("!document.getElementById('ship-gl').hidden")
        on = pg.evaluate(DRAWN)
        assert on["figures"] == 0 and on["svgCaption"] == 0 and on["band"]
        assert "viewed from" in on["words"]
        pg.keyboard.press("g")  # and back
        pg.wait_for_function("document.getElementById('ship-gl').hidden")
        assert pg.evaluate(DRAWN)["figures"] == first["figures"]
        assert not pg.errors
    finally:
        pg.close()
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        drawn = pg.evaluate(DRAWN)
        assert drawn["canvas"] and drawn["figures"] == 0 and drawn["band"]
        # laid over the view's own box, its buffer the box's size in the screen's pixels
        boxes = pg.evaluate(
            """() => {
              const c = document.getElementById('ship-gl');
              const v = document.getElementById('ship-view');
              const a = c.getBoundingClientRect(), b = v.getBoundingClientRect();
              return {a: [a.left, a.top, a.width, a.height], b: [b.left, b.top, b.width, b.height],
                      buffer: [c.width, c.height], dpr: window.devicePixelRatio};
            }"""
        )
        assert boxes["a"] == pytest.approx(boxes["b"], abs=0.6)
        assert boxes["buffer"] == [
            round(boxes["b"][2] * boxes["dpr"]),
            round(boxes["b"][3] * boxes["dpr"]),
        ]
        # the view as the player sees it, over the day's floors
        shot = pg.locator("#ship-panel").screenshot()
        img = PIL_Image.open(io.BytesIO(shot))
        floors(np.asarray(img.convert("RGB"), dtype=np.float64), "the WebGL view in the page")
        assert not pg.errors
    finally:
        pg.close()


@pytest.mark.parametrize("width", [900, 560])
def test_the_caption_has_its_own_band_fitted_to_the_width(gl_browser, gl_game, width):
    """Made smaller to fit its band on one line, down to the least size; past it, on two."""
    pg = open_page(gl_browser, gl_game, "?view=webgl", width=width, height=900)
    try:
        band = pg.evaluate(
            """() => {
              const b = document.getElementById('ship-caption'), cs = getComputedStyle(b);
              const v = document.getElementById('ship-view').getBoundingClientRect();
              const c = document.getElementById('ship-gl').getBoundingClientRect();
              const r = b.getBoundingClientRect();
              return {scroll: b.scrollWidth, client: b.clientWidth, bottom: r.bottom, top: v.top,
                      size: parseFloat(cs.fontSize), line: parseFloat(cs.lineHeight),
                      height: b.clientHeight, words: b.textContent, canvasTop: c.top};
            }"""
        )
        assert band["words"].startswith(gl_game.world.ship.name)
        assert band["scroll"] <= band["client"] + 1, band  # its words all within its width
        assert band["size"] >= CAPTION_LEAST_PX
        lines = round((band["height"] - 4) / band["line"])  # less its padding, 2 px a side
        assert lines == 1 or band["size"] == CAPTION_LEAST_PX, band
        assert band["bottom"] <= band["top"] + 0.5  # above the view, not on it
        assert band["canvasTop"] == pytest.approx(band["top"], abs=0.6)
        assert not pg.errors
    finally:
        pg.close()


SVG_WORDS_AT = """([x, y]) => {
  let e = document.elementFromPoint(x, y);
  const svg = document.getElementById('ship-view');
  while (e && e !== svg && e !== document.body) {
    const t = e.querySelector(':scope > title');
    if (t) return t.textContent;
    e = e.parentNode;
  }
  return '';
}"""

MIDDLE_OF = """(words) => {
  const t = [...document.querySelectorAll('#ship-view g.rig > * > title')]
    .find(n => n.textContent === words);
  if (!t) return null;
  const r = t.parentNode.getBoundingClientRect();
  return [r.left + r.width / 2, r.top + r.height / 2];
}"""


def test_the_words_under_the_pointer_are_the_svgs(gl_browser, gl_game):
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        box = pg.evaluate(
            "() => { const r = document.getElementById('ship-gl').getBoundingClientRect();"
            " return [r.left, r.top, r.width, r.height]; }"
        )
        sails = [s.id for s in gl_game.world.ship.sails.values() if s.state == SailState.SET]
        assert "main.course" in sails
        main = "main course (set)"
        pg.keyboard.press("g")  # the SVG's own words and places
        pg.wait_for_function("document.getElementById('ship-gl').hidden")
        middle = pg.evaluate(MIDDLE_OF, main)
        assert middle is not None
        points = {
            "the main course's middle": middle,
            "the sky": [box[0] + 4, box[1] + 4],
            "the sea": [box[0] + 4, box[1] + box[3] - 4],
        }
        svg = {k: pg.evaluate(SVG_WORDS_AT, p) for k, p in points.items()}
        assert svg == {"the main course's middle": main, "the sky": "", "the sea": ""}
        pg.keyboard.press("g")
        pg.wait_for_function("!document.getElementById('ship-gl').hidden")
        for what, (x, y) in points.items():
            pg.mouse.move(x, y)
            pg.wait_for_function(
                "(w) => document.getElementById('ship-gl').title === w", arg=svg[what]
            )
            assert pg.evaluate("document.getElementById('ship-gl').title") == svg[what], what
        assert not pg.errors
    finally:
        pg.close()


# ---------------------------------------------------------------------------
# The poses: by day over the floors, by night on the record, the dashes, the words, her hull
# ---------------------------------------------------------------------------

DRAW = """(d) => {
  const P = window.Projection, G = window.ShipGL;
  const sk = P.buildSkeleton(d.graph, d.snap);
  const cv = document.getElementById('gl');
  const out = [];
  let mesh = null;
  d.facings.forEach(deg => {
    const made = G.render(cv, sk, deg * Math.PI / 180, 0.1,
      {mesh, light: d.sun, pxRatio: 1, finish: true});
    mesh = made.mesh;
    out.push({png: cv.toDataURL('image/png'), deg: made.light.deg, shadow: made.shadow,
              amb: made.light.amb, sky: made.light.skyRgb});
  });
  return out;
}"""


def _frigate() -> dict:
    """The frigate under her courses, topsails and topgallants and three jibs, the wind at 60
    degrees on the starboard tack."""
    from test_ship_gl_depth import _sails_set

    return _sails_set("frigate-36.yaml", True)


@pytest.mark.parametrize("pose", sorted(POSES))
def test_each_pose_by_day_is_over_the_floors_and_by_night_on_its_record(gl_harness, pose):
    data = POSES[pose][0]()
    days = gl_harness.evaluate(DRAW, dict(data, facings=list(FACINGS_DEG), sun=DAY_SUN))
    nights = gl_harness.evaluate(DRAW, dict(data, facings=list(FACINGS_DEG), sun=NIGHT_SUN))
    for deg, day, night in zip(FACINGS_DEG, days, nights, strict=True):
        what = f"{pose} from {deg} degrees"
        assert day["deg"] == pytest.approx(35.0, abs=0.01) and day["shadow"] is True
        lit = floors(over(decode(day["png"]), day["sky"]), what + " by day")
        # the night's record: the sun down, no shadows, the night's light and its dark sky
        assert night["deg"] < NIGHT_DEG and night["shadow"] is False
        assert night["amb"] == pytest.approx(NIGHT_AMBIENT, abs=1e-6)
        assert max(night["sky"]) < 0.2 < min(day["sky"])
        dark = over(decode(night["png"]), night["sky"]).mean(axis=2)
        assert float(dark.mean()) < 0.5 * lit["mean"], what + " by night"
    assert not gl_harness.errors


DASHED = """(d) => {
  const P = window.Projection, G = window.ShipGL;
  const cv = document.getElementById('gl');
  const facing = d.facing * Math.PI / 180;
  // the sail alone in her frame, so that nothing of her stands before it
  const alone = snap => {
    const sk = P.buildSkeleton(d.graph, snap);
    const figures = sk.figures.filter(f => f.kind === 'sail' && f.id === d.id);
    return Object.assign({}, sk, {figures});
  };
  // its outline walked at a third of a pixel: the share of the steps on its own number
  const share = sk => {
    G.render(cv, sk, facing, 0, {pxRatio: 1, finish: true});
    const ps = G.passes(cv);
    const [x0, y0, w, h] = ps.box, k = Math.min(ps.width / w, ps.height / h);
    const ox = (ps.width - w * k) / 2, oy = (ps.height - h * k) / 2;
    const proj = P.makeProjector(facing, 0);
    const at = p => { const q = proj(p); return [(q.x - x0) * k + ox, (q.y - y0) * k + oy]; };
    const flat = P.flattenPath(sk.figures[0].path).map(at);
    let on = 0, all = 0;
    for (let i = 0; i + 1 < flat.length; i++) {
      const [a, b] = [flat[i], flat[i + 1]];
      const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) * 3);
      for (let j = 0; j < n; j++) {
        const t = (j + 0.5) / n, x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t;
        if (x < 0 || y < 0 || x >= ps.width || y >= ps.height) continue;
        const px = Math.floor(x), py = ps.height - 1 - Math.floor(y), i4 = 4 * (py * ps.width + px);
        all++;
        if (ps.ids[i4] + 256 * ps.ids[i4 + 1] + 65536 * ps.ids[i4 + 2] === 1) on++;
      }
    }
    return {on, all, share: all ? on / all : 0, figures: sk.figures.length};
  };
  return {dash: G.styleOf('path', 'sail square blown_out').dash,
          set: share(alone(d.snap)), blown: share(alone(d.blown))};
}"""


def test_a_sail_blown_out_is_drawn_dashed_at_the_stylesheets_share(gl_harness):
    """The fore topsail alone in her frame, seen 30 degrees off the bow: set, its outline is its
    own at every step; blown out (no cloth, its outline dashed as the stylesheet has it), at the
    dash's share, with a pixel's give at each dash's ends."""
    data = _frigate()
    blown = json.loads(json.dumps(data["snap"]))
    for s in blown["sails"]:
        if s["id"] == "fore.topsail":
            s["state"] = "blown_out"
    got = gl_harness.evaluate(
        DASHED,
        dict(graph=data["graph"], snap=data["snap"], blown=blown, id="fore.topsail", facing=30),
    )
    assert got["dash"] == list(BLOWN_OUT_DASH)
    assert got["set"]["figures"] == got["blown"]["figures"] == 1
    assert got["set"]["all"] > 300 and got["blown"]["all"] > 300
    on, off = BLOWN_OUT_DASH
    # measured on the suite's Chromium: 0.952 set, 0.534 blown out (docs/dev/TuningNotes.md,
    # package 135)
    assert got["set"]["share"] > SET_OUTLINE_LEAST, got["set"]
    assert abs(got["blown"]["share"] - on / (on + off)) < DASH_GIVE, got["blown"]
    assert not gl_harness.errors


WORDS = """(d) => {
  const P = window.Projection, G = window.ShipGL;
  const sk = P.buildSkeleton(d.graph, d.snap);
  const scene = P.project(sk, d.facing * Math.PI / 180, 0.1);
  const svg = document.getElementById('v');
  window.ShipView.render(svg, scene, {name: 'x', facingWords: 'y', heelWords: 'z'});
  const titles = [...svg.querySelectorAll('g.rig > *')].map(n => {
    const t = n.querySelector(':scope > title');
    return t ? t.textContent : null;
  });
  return {svg: titles, gl: scene.figures.map(f => G.wordsOf(f))};
}"""


@pytest.mark.parametrize("facing", [60, 135, 270])
def test_every_figures_words_are_the_svgs_title(gl_harness, facing):
    got = gl_harness.evaluate(WORDS, dict(_frigate(), facing=facing))
    assert len(got["svg"]) == len(got["gl"]) > 500
    differ = [(a, b) for a, b in zip(got["svg"], got["gl"], strict=True) if a != b]
    assert not differ, differ[:5]


KEPT = """(d) => {
  const P = window.Projection, G = window.ShipGL;
  const sk = d.snaps.map(s => P.buildSkeleton(d.graph, s));
  const meshes = [];
  sk.forEach((s, i) => meshes.push(G.meshOf(s, {}, i ? meshes[i - 1] : null)));
  const [a, b, c] = meshes;
  const other = G.meshOf(P.buildSkeleton(d.other, d.snaps[2]), {}, c);
  // the third snapshot drawn with the kept hull, and with a mesh laid anew: the same figure at
  // every pixel of the figures' pass
  const cv = document.getElementById('gl');
  const ids = mesh => {
    G.render(cv, sk[2], Math.PI / 2, 0.1, {mesh, pxRatio: 1, finish: true});
    return G.passes(cv).ids;
  };
  const kept = ids(c), fresh = ids(G.meshOf(sk[2], {}));
  let differ = 0, hers = 0;
  for (let i = 0; i < kept.length; i += 4) {
    const n = kept[i] + 256 * kept[i + 1] + 65536 * kept[i + 2];
    if (n !== fresh[i] + 256 * fresh[i + 1] + 65536 * fresh[i + 2]) differ++;
    else if (n > 0 && sk[2].figures[n - 1].kind === 'hull') hers++;
  }
  const lids = m => m.names.filter((f, i) => f.part === 'lid' && m.hullIdx.includes(i)).length;
  return {kept: meshes.map(m => m.kept), hulls: meshes.map(m => m.hullIdx.length),
          lids: meshes.map(lids), same: c.hull === b.hull, rest: c.rest !== b.rest,
          moved: c.hullIdx[0] - b.hullIdx[0], other: other.kept, differ, hers};
}"""


def test_her_hull_is_kept_from_one_snapshots_mesh_to_the_next(gl_harness):
    """Three snapshots of the frigate a minute apart while her plain sail is set, so that the
    rig's figures before her hull's grow in number: from the second, her hull's lasting figures
    (those the last skeleton gave too: her ports' lids are made anew each time) are laid apart
    from the rest, and from the third her hull's triangles are the last snapshot's (`meshOf`),
    her rig's laid anew; the figures' pass drawn with the kept hull is the pass of a mesh laid
    anew, pixel for pixel; and another ship's hull is laid anew."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    world = make_world(7, "data/ships/frigate-36.yaml", Scenario(wind_speed_kn=12.0))
    world.submit("set plain sail")
    snaps = []
    for _ in range(3):
        world.run(60)
        snaps.append(queries.snapshot(world))
    other = queries.ship_graph(load_ship(CLIENT.parent / "data" / "ships" / "brig.yaml"))
    got = gl_harness.evaluate(
        KEPT, {"graph": queries.ship_graph(world.ship), "snaps": snaps, "other": other}
    )
    assert got["kept"] == [False, False, True]
    assert got["lids"][0] > 0 and got["lids"][1:] == [0, 0]  # the lids go with the rest
    assert got["hulls"][1] == got["hulls"][2] == got["hulls"][0] - got["lids"][0]
    assert got["same"] and got["rest"] and got["moved"] != 0
    assert not got["other"]
    assert got["differ"] == 0 and got["hers"] > 1000
    assert not gl_harness.errors


# ---------------------------------------------------------------------------
# No WebGL2, and a context lost
# ---------------------------------------------------------------------------

LOG_SAYS = (
    """(w) => [...document.querySelectorAll('#log-list *')].some(n => n.textContent.includes(w))"""
)


def test_a_lost_context_is_drawn_by_the_svg_and_taken_up_again(gl_browser, gl_game):
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        assert pg.evaluate(DRAWN)["canvas"]
        pg.evaluate(
            "window.__lose = document.getElementById('ship-gl').getContext('webgl2')"
            ".getExtension('WEBGL_lose_context'); window.__lose.loseContext()"
        )
        pg.wait_for_function("document.querySelectorAll('#ship-view g.rig > *').length > 100")
        lost = pg.evaluate(DRAWN)
        assert not lost["canvas"] and lost["svgCaption"] == 1
        assert pg.evaluate(LOG_SAYS, "WebGL context was lost")
        pg.evaluate("window.__lose.restoreContext()")
        pg.wait_for_function("!document.getElementById('ship-gl').hidden")
        back = pg.evaluate(DRAWN)
        assert back["figures"] == 0 and back["band"]
        # drawn again: the figures' pass has her in it
        drawn = pg.evaluate(
            """() => {
              const ps = window.ShipGL.passes(document.getElementById('ship-gl'));
              let n = 0;
              for (let i = 0; i < ps.ids.length; i += 4) if (ps.ids[i] || ps.ids[i + 1]) n++;
              return n / (ps.width * ps.height);
            }"""
        )
        assert drawn > 0.05
        assert not pg.errors
    finally:
        pg.close()


NO_WEBGL2 = """
(() => {
  const given = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (kind, opts) {
    return kind === 'webgl2' ? null : given.call(this, kind, opts);
  };
})();
"""


def test_a_browser_with_no_webgl2_draws_the_svg(gl_browser, gl_game):
    pg = open_page(gl_browser, gl_game, "?view=webgl", init=NO_WEBGL2)
    try:
        drawn = pg.evaluate(DRAWN)
        assert not drawn["canvas"] and not drawn["band"]
        assert drawn["figures"] > 100 and drawn["svgCaption"] == 1
        assert pg.evaluate(LOG_SAYS, "gives the ship's view no WebGL2")
        assert not pg.errors
    finally:
        pg.close()
