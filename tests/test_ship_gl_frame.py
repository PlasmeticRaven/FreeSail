"""Package 135, step 3 (docs/design/Plan-Package135-Steps.md, "Step 3: the frame and the
light"): the WebGL view's frame and light in the page, as the pilot drew them.

- **The sea and the sky to the canvas's edges** at three panel shapes: in the orbit, where the
  view opens, the WebGL's sky and sea fill the canvas to every edge; in the fixed view its sea
  runs the panel's whole width (nudge 194) under the SVG's sky; the canvas lies over the view's
  whole box in both. In the fixed view the sea meets the sky in one colour across the panel, as
  the page shows it: the SVG's own sea, drawn to her box's width alone, never shows through.
- **Her lanterns as served** (`snap.lights`): each served light drawn, and none other; the
  address's word (`&lanterns=`) over the served.
- **The testers' switches,** read in one place: her hull lit flat by figure by default, as the
  pilot's, and smooth with `&hull=smooth`; the press with `&aback=0` off; the light and the
  shadows with `&light=0` and `&shadow=0`.
- **The orbit's controls on the page:** the fixed view and back, and the orbit's lock, on the
  panel's head; the drag, the wheel and the double-click; and no key typed outside the order
  box changes the view (the owner's V-g47, the lead's nudges 206 and 207), but the tester's g
  on a page opened with `?view=webgl` (step 1b).
- **The clock's audit** (V-g18): the sun drawn stands still while the clock is held, and while
  it runs it is drawn between the suns served and never past the last (the lead's ruling,
  nudge 237); and the page's own loop draws it between the snapshots, counted while each
  snapshot stands (the reader's nudge 279).

Skipped cleanly where Playwright, its browser, Pillow or WebGL2 is missing.
"""

from __future__ import annotations

import base64
import math
import time
from itertools import pairwise
from typing import Any

import numpy as np
import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
PIL_Image = pytest.importorskip("PIL.Image", reason="Pillow decodes the pictures")

from own_page import PAGE_OPEN_MS  # noqa: E402
from test_pictures import LiveGame  # noqa: E402
from test_ship_gl import chromium, decode, held_game, open_page  # noqa: E402

TWO_FRAMES = "() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_game(tmp_path_factory):
    """test_ship_gl.py's game, served and held."""
    yield from held_game(tmp_path_factory.mktemp("ship-gl-frame"))


SHAPES = ((1280, 900), (700, 900), (1600, 640))  # the window's: the panel's shapes with it
ORBIT_TILT_DEG, ORBIT_HOME_ZOOM, ORBIT_TURN_DEG = 4.0, 0.7, 0.4  # client/app.js's
ORBIT_ZOOM_STEP = 0.0015
ORBIT_LOW_M = 0.5  # client/shipgl.js's: the orbit's eye's least height above the water

# every render's facing and the options that say what was drawn, and the record it gave
WATCH = """() => {
  const G = window.ShipGL, real = G.render;
  window.__seen = [];
  G.render = function (c, sk, facing, heel, o) {
    const made = real.apply(this, arguments);
    window.__seen.push({
      facing, heel,
      orbit: o.orbit ? {tilt: o.orbit.tilt, zoom: o.orbit.zoom} : null,
      light: o.light ? Array.from(o.light) : null, shadow: o.shadow, lanterns: o.lanterns,
      haze: o.haze || 0, waves: !!o.waves,
      lamps: made && made.light ? made.light.lamps.length : null,
      hullLight: made ? made.mesh.hullLight : null, made: !!made,
      served: window.FreeSailApp.state.snapshot.sun,
      heading: window.FreeSailApp.state.snapshot.ship.heading,
      tick: window.FreeSailApp.state.snapshot.tick,
      frames: window.__frames || 0,
    });
    return made;
  };
}"""

# the browser's own animation frames counted, so that the frames the page's loop draws can be
# weighed against the frames it had to draw in, whatever the machine's pace
ANIMATION_FRAMES = """() => {
  window.__frames = 0;
  (function count() { window.__frames++; requestAnimationFrame(count); })();
}"""

LAST = "() => window.__seen[window.__seen.length - 1]"

# the orbit's zoom last drawn as a wheel event leaves the page: heard on the document, after the
# canvas's own handler, in the same dispatch
WHEEL_DRAWN = """() => {
  window.__wheelDrawn = null;
  document.addEventListener("wheel", () => {
    const s = window.__seen[window.__seen.length - 1];
    window.__wheelDrawn = s && s.orbit ? s.orbit.zoom : NaN;
  }, {passive: true});
}"""

# the view drawn now and read in the same task, before the browser composites it
EDGES = """() => {
  const A = window.FreeSailApp, cv = document.getElementById('ship-gl');
  A.drawShip();
  const url = cv.toDataURL('image/png');
  const r = cv.getBoundingClientRect();
  const v = document.getElementById('ship-view').getBoundingClientRect();
  return {url, w: cv.width, h: cv.height, canvas: [r.left, r.top, r.width, r.height],
          view: [v.left, v.top, v.width, v.height],
          svgSky: getComputedStyle(document.getElementById('ship-view')).backgroundColor};
}"""


def controls(pg) -> dict:
    return pg.evaluate(
        """() => ['btn-view-eye', 'btn-view-lock'].map(id => {
             const b = document.getElementById(id);
             const pressed = b.getAttribute('aria-pressed');
             return {hidden: b.hidden, words: b.textContent, pressed};
           })"""
    )


@pytest.mark.parametrize("shape", SHAPES, ids=[f"{w}x{h}" for w, h in SHAPES])
def test_the_sea_and_the_sky_reach_the_canvas_edges(gl_browser, gl_game, shape):
    """In the orbit the WebGL's sky above and its sea below fill the canvas to every edge, not a
    pixel let through; in the fixed view its sea runs the panel's whole width, along the
    canvas's foot, under the SVG's sky; the canvas lies over the view's whole box."""
    pg = open_page(gl_browser, gl_game, "?view=webgl", width=shape[0], height=shape[1])
    try:
        for view in ("orbit", "fixed"):
            got = pg.evaluate(EDGES)
            rgba = decode(got["url"])
            assert rgba.shape[:2] == (got["h"], got["w"])
            assert got["canvas"] == pytest.approx(got["view"], abs=0.5)
            foot = rgba[-1, :, 3]
            assert foot.min() == 255, f"{view}: the sea short of the edge at the canvas's foot"
            if view == "orbit":
                edges = [rgba[0, :, 3], rgba[:, 0, 3], rgba[:, -1, 3], foot]
                assert min(float(e.min()) for e in edges) == 255
                sky, sea = rgba[0, :, :3].mean(axis=0), rgba[-1, :, :3].mean(axis=0)
                assert sky.mean() > sea.mean(), "the sky above the sea"
                pg.click("#btn-view-eye")
            else:
                assert got["svgSky"] not in ("", "rgba(0, 0, 0, 0)")  # the SVG's sky under it
        assert not pg.errors
    finally:
        pg.close()


# the fixed view drawn now, its canvas read in the same task, and where the canvas lies
HORIZON = """() => {
  const A = window.FreeSailApp, cv = document.getElementById('ship-gl');
  A.drawShip();
  const r = cv.getBoundingClientRect();
  return {url: cv.toDataURL('image/png'), w: cv.width, h: cv.height,
          rect: [r.left, r.top, r.width, r.height], dpr: window.devicePixelRatio};
}"""

SEA_EDGE_ROWS = (-1, 3)  # the rows read about the canvas's sea's top: the sky's last, the sea's
# first three
SEA_EDGE_TOLERANCE = 4  # in any channel, of 255: the page's composite, not the drawing, judged
SEA_EDGE_READ = 0.4  # the share of the panel's columns read at least (0.50 to 0.79 measured)
SEA_EDGE_SLIP_PX = 2  # a column read only where its neighbours this far are open too: the
# canvas lies on the page to a fraction of a pixel


@pytest.mark.parametrize("shape", SHAPES, ids=[f"{w}x{h}" for w, h in SHAPES])
def test_the_fixed_views_sea_meets_the_sky_in_one_colour_across_the_panel(
    gl_browser, gl_game, shape
):
    """In the fixed view the WebGL's sea runs the panel's whole width (nudge 194), and the rows
    where it meets the sky, the one its horizon covers in part among them, are one colour across
    the panel as the page shows them. Before the mend the SVG's own sea and sea line, drawn to
    her box's width alone, showed through that row as a dark line within the box (step 3's
    pictures, the coordinating session's finding). Read where the canvas's own rows there are
    the same as at its left edge, the sea's and the sky's alone: where her figures cross them,
    or her lamps light the water, the columns are left out. The coast is off (`&coast=0`, step
    7): off Falmouth its land stands on the horizon this test reads, and the coast is a part of
    its own."""
    pg = open_page(gl_browser, gl_game, "?view=webgl&coast=0", width=shape[0], height=shape[1])
    try:
        pg.click("#btn-view-eye")
        pg.wait_for_function("document.getElementById('btn-view-eye').textContent !== 'fixed view'")
        got = pg.evaluate(HORIZON)
        assert got["dpr"] == 1
        canvas = decode(got["url"])
        cw, ch = got["w"], got["h"]
        x, y, w, h = got["rect"]
        assert abs(w - cw) <= 1 and abs(h - ch) <= 1
        clip = {"x": math.floor(x), "y": math.floor(y), "width": cw, "height": ch}
        png = pg.screenshot(clip=clip)
        page = decode("data:image/png;base64," + base64.b64encode(png).decode())[:, :, :3]
        assert page.shape[:2] == canvas.shape[:2]
        alpha = canvas[:, :, 3]
        top = int((alpha[:, 0] > 0).argmax())  # the sea's top row at the canvas's left edge
        lo, hi = top + SEA_EDGE_ROWS[0], top + SEA_EDGE_ROWS[1]
        assert 0 < lo and hi < ch, "a sea below a sky in the fixed view"
        rows = slice(lo, hi)
        ok = (abs(canvas[rows, :, :] - canvas[rows, :1, :]) <= 1).all(axis=(0, 2))
        k = SEA_EDGE_SLIP_PX
        open_cols = ok.copy()
        for d in range(1, k + 1):
            open_cols[d:] &= ok[:-d]
            open_cols[:-d] &= ok[d:]
        open_cols[:k] = open_cols[-k:] = False
        read = open_cols.nonzero()[0]
        assert open_cols.mean() > SEA_EDGE_READ, "her figures leave enough of the horizon open"
        assert read[-1] - read[0] > 0.9 * cw, "the columns read run across the panel"
        seen = page[rows, :, :][:, open_cols, :]
        apart = abs(seen - np.median(seen, axis=1, keepdims=True)).max(axis=(0, 2))
        off = read[apart > SEA_EDGE_TOLERANCE]
        assert not off.size, (
            f"the sea's meeting with the sky differs across the panel in {off.size} columns "
            f"({off.min()} to {off.max()}): something under the canvas shows through"
        )
        assert not pg.errors
    finally:
        pg.close()


PLANT_LIGHTS = """(words) => {
  const A = window.FreeSailApp, kept = A.state.snapshot;
  const out = words.map(w => {
    A.state.snapshot = Object.assign({}, kept, {lights: w});
    A.drawShip();
    const s = window.__seen[window.__seen.length - 1];
    return {words: w, lanterns: s.lanterns, lamps: s.lamps};
  });
  A.state.snapshot = kept;
  A.drawShip();
  return out;
}"""


def test_her_lanterns_are_drawn_as_served_and_none_other(gl_browser, gl_game):
    """Her lights as the game serves them (`snap.lights`, her locker's words): none hoisted, no
    lantern; the stern lantern, one; her top lights, one in each of the frigate's three tops; a
    lantern at her nets, one; the address's word over the served, as the pilot had it."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        pg.evaluate(WATCH)
        got = pg.evaluate(
            PLANT_LIGHTS, ["none", "stern lantern", "top lights", "a lantern at her nets"]
        )
        assert [(g["lanterns"], g["lamps"]) for g in got] == [
            (None, 0),
            ("stern lantern", 1),
            ("top lights", 3),
            ("a lantern at her nets", 1),
        ]
        assert not pg.errors
    finally:
        pg.close()
    pg = open_page(gl_browser, gl_game, "?view=webgl&lanterns=none")
    try:
        pg.evaluate(WATCH)
        got = pg.evaluate(PLANT_LIGHTS, ["stern lantern"])
        assert (got[0]["lanterns"], got[0]["lamps"]) == (None, 0)
    finally:
        pg.close()


MESH_OPTS = """() => {
  const G = window.ShipGL, real = G.meshOf, A = window.FreeSailApp, seen = [];
  G.meshOf = function (sk, o) {
    seen.push(Object.assign({}, o));
    return real.apply(this, arguments);
  };
  A.state.snapshot = Object.assign({}, A.state.snapshot);  // a new snapshot: her mesh laid anew
  A.drawShip();
  G.meshOf = real;
  return seen;
}"""


@pytest.mark.parametrize(
    "query, hull, aback, light, shadow",
    [
        ("", "flat", True, True, True),
        ("&hull=smooth", "smooth", True, True, True),
        ("&aback=0&light=0&shadow=0", "flat", False, False, False),
    ],
)
def test_the_testers_switches_set_her_hull_light_the_press_the_light_and_the_shadows(
    gl_browser,
    gl_game,
    query,
    hull,
    aback,
    light,
    shadow,
):
    """Each part's address switch, read in one place (step 3b puts its setting under it): her
    hull lit flat by figure by default, as the pilot lit it, and smooth across her stations with
    `&hull=smooth` (nudge 205); the press, the light and the shadows on unless `=0`."""
    pg = open_page(gl_browser, gl_game, "?view=webgl" + query)
    try:
        pg.evaluate(WATCH)
        opts = pg.evaluate(MESH_OPTS)
        assert opts and opts[-1]["hull"] == hull and opts[-1]["aback"] is aback
        last = pg.evaluate(LAST)
        assert last["hullLight"] == hull
        assert (last["light"] is not None) is light and last["shadow"] is shadow
        assert not pg.errors
    finally:
        pg.close()


def test_the_orbits_controls_are_on_the_panel_and_its_eye_is_moved_by_the_pointer(
    gl_browser,
    gl_game,
):
    """The view opens in the orbit at home, turning with her (the lead's ruling (B)): the panel's
    head says how to leave it and how to lock it; the orbit's words are a notice on the panel
    until the eye is first moved. A drag turns the eye round her and tilts it, the wheel brings
    it nearer or takes it farther, a double-click brings it home to her lee side; the fixed view
    and back by the control; the lock held, the eye keeps its bearing to the world as she turns
    under it, and let go, it turns with her again. Today's view has none of these controls."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        pg.evaluate(WATCH)
        pg.evaluate("() => window.FreeSailApp.drawShip()")
        home = pg.evaluate(LAST)
        assert home["orbit"] == pytest.approx(
            {"tilt": math.radians(ORBIT_TILT_DEG), "zoom": ORBIT_HOME_ZOOM}
        )
        eye, lock = controls(pg)
        assert (eye["hidden"], eye["words"]) == (False, "fixed view")
        assert (lock["hidden"], lock["words"], lock["pressed"]) == (False, "hold bearing", "false")
        assert "Drag to turn the view" in pg.inner_text("#ship-orbit-words")
        # the drag: a hundred pixels to the right, fifty down
        box = pg.locator("#ship-gl").bounding_box()
        cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        pg.mouse.move(cx, cy)
        pg.mouse.down()
        pg.mouse.move(cx + 100, cy + 50, steps=5)
        pg.mouse.up()
        dragged = pg.evaluate(LAST)
        turned = (home["facing"] - dragged["facing"]) % (2 * math.pi)
        assert math.degrees(turned) == pytest.approx(100 * ORBIT_TURN_DEG, abs=1e-6)
        assert dragged["orbit"]["tilt"] > home["orbit"]["tilt"]
        assert pg.is_hidden("#ship-orbit-words")
        # the wheel: its frame drawn in the wheel's own handling, read as the event leaves the
        # page (the reader's nudge 279: a frame drawn any later, by the machine's clock or by the
        # page's, fails it; docs/dev/TuningNotes.md)
        pg.evaluate(WHEEL_DRAWN)
        pg.mouse.move(cx, cy)
        pg.mouse.wheel(0, 100)
        # until the wheel has reached the page: a tripwire, not a measure of speed (the same kind
        # as carried fault 139's)
        pg.wait_for_function("() => window.__wheelDrawn !== null", timeout=30_000)
        k = math.exp(100 * ORBIT_ZOOM_STEP)
        drawn_in_handling = pg.evaluate("() => window.__wheelDrawn")
        assert drawn_in_handling == pytest.approx(dragged["orbit"]["zoom"] * k, rel=1e-6)
        wheeled = pg.evaluate(LAST)
        assert wheeled["orbit"]["zoom"] == pytest.approx(dragged["orbit"]["zoom"] * k, rel=1e-6)
        # the double-click: home to her lee side
        pg.mouse.dblclick(cx, cy)
        back = pg.evaluate(LAST)
        assert back["facing"] == pytest.approx(home["facing"])
        assert back["orbit"] == pytest.approx(home["orbit"])
        # the fixed view and back
        pg.click("#btn-view-eye")
        assert pg.evaluate(LAST)["orbit"] is None
        eye, lock = controls(pg)
        assert (eye["words"], lock["hidden"]) == ("orbit", True)
        pg.click("#btn-view-eye")
        assert pg.evaluate(LAST)["orbit"] is not None
        # the lock: she turns forty degrees under the eye, which keeps its bearing
        pg.click("#btn-view-lock")
        assert controls(pg)[1]["pressed"] == "true"
        turn = """(deg) => {
          const A = window.FreeSailApp, s = JSON.parse(JSON.stringify(A.state.snapshot));
          s.ship.heading += deg * Math.PI / 180;
          A.take(s);
        }"""
        before = pg.evaluate(LAST)
        pg.evaluate(turn, 40)
        held = pg.evaluate(LAST)
        assert (before["facing"] - held["facing"]) % (2 * math.pi) == pytest.approx(
            math.radians(40)
        )
        pg.click("#btn-view-lock")
        assert controls(pg)[1]["pressed"] == "false"
        pg.evaluate(turn, -40)
        assert pg.evaluate(LAST)["facing"] == pytest.approx(held["facing"])
        assert not pg.errors
    finally:
        pg.close()
    plain = open_page(gl_browser, gl_game, "?view=plain")
    try:
        assert [c["hidden"] for c in controls(plain)] == [True, True]
    finally:
        plain.close()


# what the view was last drawn from where it is her deck, the panel's words and the glass's tube
DECK_WATCH = """() => {
  const G = window.ShipGL, real = G.render;
  G.render = function (c, sk, facing, heel, o) {
    window.__deck = o.deck ? {at: o.deck.at, turn: o.deck.turn, rise: o.deck.rise,
                              glass: o.deck.glass} : null;
    window.__orbit = o.orbit ? {tilt: o.orbit.tilt, zoom: o.orbit.zoom} : null;
    return real.apply(this, arguments);
  };
}"""
DECK = """() => {
  window.FreeSailApp.drawShip();
  const G = window.ShipGL, b = document.getElementById('btn-view-deck');
  return {deck: window.__deck, orbit: window.__orbit, hidden: b.hidden, button: b.textContent,
          pressed: b.getAttribute('aria-pressed'), fov: G.DECK_FOV, powers: G.GLASS_POWERS,
          tube: !document.getElementById('ship-glass').hidden,
          band: document.getElementById('ship-caption').textContent,
          high: document.getElementById('ship-gl').clientHeight};
}"""


# the page handed its own snapshot again with the player's stand and his place's words as given
STOOD = """([stand, place]) => {
  const App = window.FreeSailApp, s = JSON.parse(JSON.stringify(App.state.snapshot));
  s.stand = stand;
  s.knowledge = Object.assign({}, s.knowledge, {place: place});
  App.take(s);
  const b = document.getElementById('btn-view-deck');
  return {disabled: b.disabled, title: b.title};
}"""


def test_the_view_from_her_deck_is_from_where_the_player_stands(gl_browser, gl_game):
    """The lead's nudge 516: old, the quarterdeck wherever he was. Gone below he is taken from the
    view, and the control says where he is."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        pg.evaluate(DECK_WATCH)
        pg.click("#btn-view-deck")
        assert "from her deck, looking ahead" in pg.evaluate(DECK)["band"]
        low = pg.evaluate(DECK)["deck"]["at"][2]
        for stand, says, over in (
            ({"place": "deck"}, "from her forecastle", low - 1),
            ({"place": "tops", "mast": "fore.mast"}, "from her fore top", low + 8),
            ({"place": "tops", "mast": "main.mast"}, "from her main top", low + 8),
            ({"place": "masthead", "eye_m": 35.9, "mast": "main.mast"}, "from her masthead", 35.8),
        ):
            pg.evaluate(STOOD, [stand, "aboard"])
            got = pg.evaluate(DECK)
            assert f"{says}, looking ahead" in got["band"], got["band"]
            assert got["deck"]["at"][2] > over, (says, got["deck"])
        below = pg.evaluate(STOOD, [None, "in the cabin"])
        got = pg.evaluate(DECK)
        assert got["deck"] is None and "viewed from" in got["band"]
        assert below["disabled"] and pg.evaluate(STOOD, [None, "in the cabin"]) == {
            "disabled": True,
            "title": "you are in the cabin: she is seen from the deck",
        }
        up = pg.evaluate(STOOD, [{"place": "quarterdeck"}, "on the quarterdeck"])
        assert not up["disabled"] and "from where you stand" in up["title"]
        assert not pg.errors
    finally:
        pg.close()


def test_the_view_from_her_deck_looks_round_and_takes_up_the_glass(gl_browser, gl_game):
    """The owner's notes 6 and 7 of 10 December, and his words of the 23rd: the eye fixed on her
    quarterdeck at a man's height, turned freely by dragging and held short of straight up and down,
    a power of the glass to each step of the wheel. The control takes the player to the deck and
    back to the view as it was; the plain view has none."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        pg.evaluate(DECK_WATCH)
        off = pg.evaluate(DECK)
        assert (off["hidden"], off["button"], off["deck"]) == (False, "from the deck", None)
        pg.click("#btn-view-deck")
        first = pg.evaluate(DECK)
        look = first["deck"]
        assert (look["turn"], look["rise"], look["glass"]) == (0, 0, 0) and look["at"][1] == 0
        assert first["button"] == "leave the deck" and first["pressed"] == "true"
        assert "from her deck, looking ahead" in first["band"] and not first["tube"]
        assert [x["hidden"] for x in controls(pg)] == [True, True]
        assert "Drag to look round from the deck" in pg.inner_text("#ship-orbit-words")
        # what is under the pointer stays under it: a pixel is its share of the height of view
        box = pg.locator("#ship-gl").bounding_box()
        cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2

        def drag(dx, dy):
            pg.mouse.move(cx, cy)
            pg.mouse.down()
            pg.mouse.move(cx + dx, cy + dy, steps=4)
            pg.mouse.up()
            return pg.evaluate(DECK)

        px = first["fov"] / first["high"]
        moved = drag(-100, 40)
        assert moved["deck"]["turn"] == pytest.approx(100 * px)
        assert moved["deck"]["rise"] == pytest.approx(40 * px)
        assert moved["deck"]["at"] == look["at"] and pg.is_hidden("#ship-orbit-words")
        assert "from the bow to starboard" in moved["band"]
        # held short of straight up and down, however far it is dragged
        for way, held in ((1, 80), (-1, -80)):
            for _ in range(12):
                got = drag(0, way * (box["height"] / 2 - 4))
            assert math.degrees(got["deck"]["rise"]) == pytest.approx(held)

        # the wheel: a power at each step, no more than the glass has, and put down again
        def wheel(dy, want):
            pg.mouse.move(cx, cy)
            pg.mouse.wheel(0, dy)
            pg.wait_for_function(
                "(g) => (window.FreeSailApp.drawShip(), window.__deck.glass === g)", arg=want
            )
            return pg.evaluate(DECK)

        for want in (1, 2):
            got = wheel(-120, want)
            assert (
                got["tube"]
                and f"through the glass, {got['powers'][want - 1]} times" in (got["band"])
            )
        pg.mouse.wheel(0, -120)
        assert pg.evaluate(DECK)["deck"]["glass"] == 2
        turned = drag(-100, 0)["deck"]["turn"] - got["deck"]["turn"]
        assert turned == pytest.approx(100 * px / got["powers"][1])  # finer by the glass's power
        assert not (wheel(120, 1) and wheel(120, 0))["tube"]
        # a double-click looks ahead again; the keys turn it a point
        pg.mouse.dblclick(cx, cy)
        assert pg.evaluate(DECK)["deck"] == look
        pg.keyboard.press("]")
        assert pg.evaluate(DECK)["deck"]["turn"] == pytest.approx(math.radians(11.25))
        # and back to the view from off her, as it was
        pg.click("#btn-view-deck")
        back = pg.evaluate(DECK)
        assert back["deck"] is None and back["orbit"] == pytest.approx(off["orbit"])
        assert (back["button"], back["tube"]) == ("from the deck", False)
        assert "viewed from" in back["band"]
        assert [x["hidden"] for x in controls(pg)] == [False, False]
        assert not pg.errors
    finally:
        pg.close()
    plain = open_page(gl_browser, gl_game, "?view=plain")
    try:
        assert plain.is_hidden("#btn-view-deck") and plain.is_hidden("#ship-glass")
    finally:
        plain.close()


# the orbit's eye as the view was last drawn from it, in her axes, metres (z up from the water),
# and its tilt, radians; and the picture's top and bottom rows' colours
EYE_DRAWN = """() => {
  const cv = document.getElementById('ship-gl');
  window.FreeSailApp.drawShip();
  const v = cv.__shipgl.last.view, gl = cv.__shipgl.gl;
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, row = y => {
    const px = new Uint8Array(w * 4);
    gl.readPixels(0, y, w, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    const sum = [0, 0, 0];
    for (let i = 0; i < w; i++) for (let k = 0; k < 3; k++) sum[k] += px[4 * i + k];
    return sum.map(x => x / w);
  };
  return {eye: v.orbit ? v.orbit.eye : null, tilt: v.orbit ? v.orbit.tilt : null,
          top: row(h - 1), bottom: row(0)};
}"""


def test_the_orbits_eye_is_never_drawn_under_the_water(gl_browser, gl_game):
    """A drag upward tilts the orbit's eye down toward the water and no further: however far the
    drag goes, the eye is held ORBIT_LOW_M above the water, looking up at her, and the sea is
    drawn below her to the panel's foot (the page reader's nudge 279: planted, the eye went to
    eighty degrees below, and the panel showed her hull from below, open, against the sky). The
    page keeps the tilt the eye is held at, so a drag back down moves it at once."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        pg.evaluate(WATCH)
        pg.evaluate("() => window.FreeSailApp.drawShip()")
        box = pg.locator("#ship-gl").bounding_box()
        cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        for up in (50, 200, 800):
            pg.mouse.move(cx, cy)
            pg.mouse.down()
            pg.mouse.move(cx, cy - up, steps=10)
            pg.mouse.up()
            drawn = pg.evaluate(EYE_DRAWN)
            assert drawn["eye"][2] >= ORBIT_LOW_M - 1e-6, (up, drawn["eye"])
            # the sea at the panel's foot, not the sky
            apart = sum(abs(a - b) for a, b in zip(drawn["bottom"], drawn["top"], strict=True))
            assert apart > 10, (up, drawn)
        held = drawn["tilt"]
        assert drawn["eye"][2] == pytest.approx(ORBIT_LOW_M, abs=1e-6), "held at the least height"
        # ten pixels down: the eye rises from where it was held, not from where the drag went
        pg.mouse.move(cx, cy)
        pg.mouse.down()
        pg.mouse.move(cx, cy + 10, steps=2)
        pg.mouse.up()
        risen = pg.evaluate(EYE_DRAWN)["tilt"]
        assert math.degrees(risen - held) == pytest.approx(10 * ORBIT_TURN_DEG, abs=1e-6)
        assert not pg.errors
    finally:
        pg.close()


KEYS = [chr(c) for c in range(ord("a"), ord("z") + 1) if chr(c) != "g"]
KEYS += [k.upper() for k in KEYS] + [str(d) for d in range(10)] + ["Enter", " ", "Escape"]


def test_no_key_typed_outside_the_order_box_changes_the_view(gl_browser, gl_game):
    """Every letter, both cases, every figure, Enter, the space and Escape typed with the focus
    outside the order box change nothing that is drawn: the eye, the orbit, the light, her
    lanterns. The tester's g on a page opened with `?view=webgl` (step 1b) is the one key left
    to the view, and the brackets and the backslash turn it (nudge 207), tested in step 1."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        pg.evaluate(WATCH)
        pg.evaluate("() => window.FreeSailApp.drawShip()")
        what = ("facing", "orbit", "light", "shadow", "lanterns", "made")
        first = {k: pg.evaluate(LAST)[k] for k in what}
        for key in KEYS:
            pg.evaluate("document.activeElement && document.activeElement.blur()")
            pg.keyboard.press(key)
            pg.evaluate("() => window.FreeSailApp.drawShip()")
            assert {k: pg.evaluate(LAST)[k] for k in what} == first, key
        assert pg.evaluate("document.getElementById('command').value") == ""
        assert controls(pg)[0]["words"] == "fixed view"
        assert not pg.errors
    finally:
        pg.close()


def _bearing(s: dict) -> float:
    """The drawn sun's true bearing, degrees: its direction in her axes turned by her heading."""
    x, y, _ = s["light"]
    return math.degrees(math.atan2(y, x) + s["heading"]) % 360.0


def _altitude(s: dict) -> float:
    return math.degrees(math.asin(max(-1.0, min(1.0, s["light"][2]))))


def _within(v: float, ends: list[float], turn: bool) -> bool:
    if turn:
        ends = [ends[0] + ((e - ends[0] + 180.0) % 360.0 - 180.0) for e in ends]
        v = ends[0] + ((v - ends[0] + 180.0) % 360.0 - 180.0)
    return min(ends) - 1e-6 <= v <= max(ends) + 1e-6


# One snapshot of a running clock, a minute on from the page's last and its sun a degree on, taken
# by hand while the game is held and sends none, and no ask of the page's answered (the coast's
# answer draws too): what is drawn after it is drawn by the page's own loop. At the ship's own pace
# the view's clock steps to it at once, and the sun has its whole minute to go; and the page's
# clock goes on a fiftieth of a second with each of the browser's frames, however long the machine
# is over one. So a sound loop draws a new sun in every frame but the first few.
ONE_STANDS = """() => {
  const A = window.FreeSailApp, s = JSON.parse(JSON.stringify(A.state.snapshot));
  const ms = performance.now(), frames = window.__frames;
  performance.now = () => ms + 20 * (window.__frames - frames);
  s.tick += 60;
  s.sun = {bearing_deg: s.sun.bearing_deg + 1, altitude_deg: s.sun.altitude_deg};
  s.driver = {...s.driver, running: true, compression: 1, snapshot_every: 1};
  window.fetch = () => new Promise(() => {});
  A.take(s);
  window.__seen = [];
  window.__stood = window.__frames;
}"""
LOOP_FRAMES = 30  # the browser's animation frames waited for while one snapshot stands
LOOP_SHARE_LEAST = 0.5  # the share of the browser's animation frames the loop drew in, at least


# The page's clock turned by hand: from a held game, five snapshots a game minute apart at
# sixty times, each the page's own last one with its sun a degree on and SUN_RISE up, the first
# far enough on to be drawn at once, and the view drawn at each tenth of a real second between
# them, however long the machine is in drawing it. The suns drawn, a list for each snapshot.
SUN_RISE = 0.3
SUNS_BY_HAND = """(rise) => {
  const A = window.FreeSailApp, held = JSON.parse(JSON.stringify(A.state.snapshot));
  const suns = [], drawn = [], first = Math.floor(held.tick / 60) + 60;
  let ms = performance.now();
  performance.now = () => ms;
  A.take({...held, driver: {...held.driver, running: false}});
  for (let k = 0; k < 5; k++) {
    const s = JSON.parse(JSON.stringify(held));
    s.tick = 60 * (first + k);
    s.ship_time = held.ship_time.replace(/\\d\\d:\\d\\d(\\.\\d+)?$/, 10 + k + ":00");
    s.sun = {bearing_deg: 100 + k, altitude_deg: 20 + rise * k};
    s.driver = {...held.driver, running: true, compression: 60, snapshot_every: 60};
    window.__seen = [];
    A.take(s);
    for (let i = 0; i < 9; i++) { ms += 100; A.drawShip(); }
    ms += 100;
    suns.push(s.sun);
    drawn.push(window.__seen);
  }
  delete performance.now;
  return {suns, drawn};
}"""


def test_the_sun_drawn_holds_with_the_clock_and_runs_between_the_suns_served(gl_browser, tmp_path):
    """The clock's audit for step 3 (the pilot's V-g18, as a test), of the sun as it eases; the
    later steps' own tests hold what else moves on the game's clock (the smoke, the cloth, the
    seaway). Held, every frame draws the same sun, to the bit.
    Running at sixty times, a game minute a second, every sun drawn lies between the suns the
    game has served since the clock was let go, and never past the last served (the lead's ruling,
    nudge 237). How far behind the last it may be is not asked here: the bearing is served in whole
    degrees and stands for some minutes, and each minute's sun is eased to from the one drawn, so
    the sun drawn comes ever nearer to suns served alike and is not yet on them: a slow page by
    more, and any page by a little (nudge 421; docs/dev/TuningNotes.md). That is asked with the
    page's clock turned by hand (below), of that minute's own two.
    The page's own loop draws it between the snapshots, not the snapshots alone: while one of
    a running clock stands and no other comes, it draws on, in half the browser's animation
    frames or more, a sun that has moved in as many (the reader's nudge 279: the loop gone,
    slowed to a frame every three seconds, or stopping after one frame, fails it; so does a loop
    that draws one sun over and over, nudge 394).
    And it moves: eased between the suns, not stepped. The page's clock is turned by hand, a
    tenth of a second a frame, and each frame's sun is a small way on from the last one's.
    Both were counted in the live run and leaned on the machine's speed (nudge 370;
    docs/dev/TuningNotes.md)."""
    game = LiveGame(tmp_path)
    try:
        game.driver.hold()
        pg = open_page(gl_browser, game, "?view=webgl")
        pg.evaluate(WATCH)
        for _ in range(5):
            pg.evaluate("() => window.FreeSailApp.drawShip()")
            pg.wait_for_timeout(100)
        held = pg.evaluate("() => window.__seen.map(s => s.light)")
        assert held and all(h == held[0] for h in held)
        pg.evaluate(ANIMATION_FRAMES)
        # the sun she was held under, which the first of the run's is eased from
        first = pg.evaluate(
            "() => { window.__seen = []; return window.FreeSailApp.state.snapshot.sun; }"
        )
        game.driver.go()
        # four seconds, four game minutes, and on until the page has drawn more than twenty
        # frames over four snapshots, within a minute: a tripwire against a page that draws none,
        # not a measure of its speed (it drew 19 in the four seconds on a loaded machine; the
        # same kind as carried fault 139's, docs/dev/TuningNotes.md)
        enough = """() => window.__seen.length > 20
                     && new Set(window.__seen.map(s => s.tick)).size >= 4"""
        t0 = time.monotonic()
        time.sleep(4.0)
        while not pg.evaluate(enough) and time.monotonic() - t0 < 60.0:
            time.sleep(0.25)
        game.driver.hold()
        seen = pg.evaluate("() => window.__seen")
        pg.wait_for_function("() => !window.FreeSailApp.state.driver.running", timeout=60_000)
        pg.evaluate(ONE_STANDS)
        stood = f"() => window.__frames - window.__stood >= {LOOP_FRAMES}"
        pg.wait_for_function(stood, timeout=60_000)
        by_loop, passed = pg.evaluate(
            "() => [window.__seen.map(s => s.light), window.__frames - window.__stood]"
        )
        by_hand = pg.evaluate(SUNS_BY_HAND, SUN_RISE)
        pg.close()
    finally:
        game.close()
    assert len(seen) > 20
    served = [first]
    for s in seen:
        if s["served"] != served[-1]:
            served.append(s["served"])
        assert _within(_bearing(s), [x["bearing_deg"] for x in served], turn=True), (s, served)
        assert _within(_altitude(s), [x["altitude_deg"] for x in served], turn=False), (s, served)
    # the suns served go one way about, so the last of them is the bound no drawn sun has passed
    turns = [b["bearing_deg"] - a["bearing_deg"] for a, b in pairwise(served)]
    assert all(turn >= 0.0 for turn in turns), served
    anew = {(s["served"]["bearing_deg"], s["served"]["altitude_deg"]) for s in seen}
    assert len(anew) >= 2, "the clock ran three game minutes: the sun served anew"
    moved = len({tuple(s) for s in by_loop})
    assert len(by_loop) >= LOOP_SHARE_LEAST * passed, (len(by_loop), passed)
    assert moved >= LOOP_SHARE_LEAST * passed, ("the loop draws a sun that moves", moved, passed)
    # by hand: from the second minute on every sun is the next minute's, and is eased to
    frames = [s for minute in by_hand["drawn"][1:] for s in minute]
    assert len(frames) == 40
    for sun, rise in ((_altitude, SUN_RISE), (_bearing, 1.0)):
        steps = [sun(b) - sun(a) for a, b in pairwise(frames)]
        # the clock runs a tenth of a second behind: the first frame is at the first sun still
        assert all(0.0 < step <= 0.2 * rise for step in steps[1:]), "eased between, not stepped"
    for (was, now), minute in zip(pairwise(by_hand["suns"]), by_hand["drawn"][1:], strict=True):
        for s in minute[1:]:
            assert was["altitude_deg"] - 0.2 * SUN_RISE < _altitude(s) < now["altitude_deg"]


# The harbour's view table (step 3b): each part of the view, set off in the settings file and
# read by the page when it opens, under the address switches. Each later step adds its part to
# `PARTS_BUILT` and to these tests.
PARTS_BUILT = (
    "light",
    "shadows",
    "lanterns",
    "held_sails",
    "standing_rigging",
    "sky_light",
    "wake",
    "flashes",
    "smoke",
    "cloth",
    "ships",
    "coast",
    "seaway",
)
# hashes B's, C's and D's parts (steps 4 to 8) as the page holds them, by their switches' names
B_PARTS = ("flash", "smoke", "cloth", "ships", "coast", "sea", "rigging", "sky", "wake")
SETTINGS_READ = "() => window.FreeSailApp.parts() !== null"


def _view_settings(tmp_path: Any, monkeypatch: Any, view: dict[str, Any]) -> None:
    """The player's settings file with this view table, for the game's harbour to serve."""
    from freesail import settings as S

    path = tmp_path / "player" / "settings.yaml"
    S.save_settings({"view": view}, path)
    monkeypatch.setenv("FREESAIL_SETTINGS", str(path))


def _drawn(gl_browser: Any, gl_game: Any, query: str = "") -> dict[str, Any]:
    """What the page draws with the view table read: the light, the shadows, her lanterns when
    she shows a stern lantern, the hull's light and the press, and the table it read."""
    pg = open_page(gl_browser, gl_game, "?view=webgl" + query)
    try:
        pg.wait_for_function(SETTINGS_READ, timeout=PAGE_OPEN_MS)
        pg.evaluate(WATCH)
        opts = pg.evaluate(MESH_OPTS)
        last = pg.evaluate(LAST)
        lit = pg.evaluate(PLANT_LIGHTS, ["stern lantern"])[0]
        assert not pg.errors
        return {
            "light": last["light"] is not None,
            "shadow": last["shadow"],
            "lanterns": lit["lanterns"],
            "hull": last["hullLight"],
            "aback": opts[-1]["aback"],
            "waves": last["waves"],
            "parts": pg.evaluate("() => window.FreeSailApp.parts()"),
            "b": {
                k: v
                for k, v in pg.evaluate("() => window.FreeSailApp.drawnParts()").items()
                if k in B_PARTS
            },
        }
    finally:
        pg.close()


def test_each_part_step_3_built_is_drawn_as_its_setting_says(
    gl_browser, gl_game, tmp_path, monkeypatch
):
    """Step 3b: the light, the shadows, her lanterns and the press set off in the harbour's
    settings, and the hull's light smooth, are drawn so on a page opened with no switch for
    them; with no settings file every part is on and the light flat, as before."""
    monkeypatch.setenv("FREESAIL_SETTINGS", str(tmp_path / "none" / "settings.yaml"))
    assert _drawn(gl_browser, gl_game) == {
        "light": True,
        "shadow": True,
        "lanterns": "stern lantern",
        "hull": "flat",
        "aback": True,
        "waves": True,
        "parts": {
            "new_view": True,
            "light": True,
            "shadows": True,
            "lanterns": True,
            "flashes": True,
            "smoke": True,
            "cloth": True,
            "held_sails": True,
            "standing_rigging": True,
            "sky_light": True,
            "wake": True,
            "ships": True,
            "coast": True,
            "seaway": True,
        },
        "b": dict.fromkeys(B_PARTS, True),
    }
    _view_settings(
        tmp_path, monkeypatch, {**dict.fromkeys(PARTS_BUILT, False), "hull_light": "smooth"}
    )
    got = _drawn(gl_browser, gl_game)
    assert {k: got[k] for k in ("light", "shadow", "lanterns", "hull", "aback", "waves")} == {
        "light": False,
        "shadow": False,
        "lanterns": None,
        "hull": "smooth",
        "aback": False,
        "waves": False,
    }
    assert got["b"] == dict.fromkeys(B_PARTS, False)


def test_an_address_switch_wins_over_the_setting_on_over_off_and_off_over_on(
    gl_browser, gl_game, tmp_path, monkeypatch
):
    """An address switch wins over the setting for that page (nudge 208, the third
    condition): the light set off is drawn with `&light=1`, the shadows set on are not drawn with
    `&shadow=0`; her lanterns set off show with `&lanterns=stern`; the smooth light set is flat
    with `&hull=flat`."""
    _view_settings(
        tmp_path,
        monkeypatch,
        {"light": False, "lanterns": False, "smoke": False, "hull_light": "smooth"},
    )
    got = _drawn(gl_browser, gl_game, "&light=1&shadow=0&lanterns=stern&hull=flat&smoke=1&flash=0")
    assert got["b"] == {**dict.fromkeys(B_PARTS, True), "flash": False}
    assert (got["light"], got["shadow"], got["lanterns"], got["hull"]) == (
        True,
        False,
        "stern lantern",
        "flat",
    )


def test_the_plain_view_chosen_in_the_harbour_is_what_the_page_opens_in(
    gl_browser, gl_game, tmp_path, monkeypatch
):
    """The new view is the first of the harbour's boxes, ticked by default (the owner's word of 26
    December 2026). Unticked, it is kept in the settings file, and every page of the game opens in
    the plain drawing of her, with no notice and none of the new view's buttons, until it is ticked
    again; `?view=webgl` in the address wins over it for that page, as the other parts' switches
    do."""
    plain = "!!document.getElementById('ship-gl').hidden"
    _view_settings(tmp_path, monkeypatch, {"new_view": False})
    for query, is_plain in (("", True), ("?view=webgl", False)):
        pg = open_page(gl_browser, gl_game, query)
        try:
            pg.wait_for_function(f"{plain} === {str(is_plain).lower()}")
            assert [c["hidden"] for c in controls(pg)] == [is_plain, is_plain]
            assert pg.is_hidden("#btn-view-deck") is is_plain and pg.is_hidden("#ship-notice")
            assert not pg.errors
        finally:
            pg.close()


def test_with_no_rig_to_draw_neither_view_keeps_the_last_ship(gl_browser, gl_game):
    """The drivers following a hull that is not drawn as she stands (one asleep; a manned boat was
    another until 1 January 2027, and is drawn now), the page is told why: the canvas, its
    caption, its buttons and its hint are put away with the plain drawing. Old: the last picture of
    the ship stood under the other's name, with the ship's caption over it. Followed back to the
    ship, she is drawn again."""
    pg = open_page(gl_browser, gl_game)
    seen = """() => ['ship-gl', 'ship-caption', 'ship-orbit-words', 'btn-view-eye', 'btn-view-lock',
      'btn-view-deck'].filter(id => !document.getElementById(id).hidden)"""
    follow = """(undrawn) => {
      const A = window.FreeSailApp, given = window.fetch;
      if (undrawn) window.fetch = (u, o) => String(u).endsWith('/api/ship')
        ? Promise.resolve(new Response(JSON.stringify({name: "the Raven", undrawn: undrawn})))
        : given(u, o);
      A.state.shipFor = 'another';  // as the drivers follow another hull
      A.take(A.state.snapshot);
      window.fetch = given;
    }"""
    try:
        assert pg.evaluate(seen)[:2] == ["ship-gl", "ship-caption"]
        pg.evaluate(follow, "she is not seen closely enough to draw her sails as they are set")
        pg.wait_for_function("document.getElementById('ship-name').textContent.includes('closely')")
        assert pg.evaluate(seen) == []
        assert pg.evaluate("document.getElementById('ship-view').childElementCount") == 0
        pg.evaluate(follow, None)
        pg.wait_for_function("!document.getElementById('ship-gl').hidden")
        assert pg.evaluate(seen)[:2] == ["ship-gl", "ship-caption"]
        assert not pg.errors
    finally:
        pg.close()


def test_an_address_switch_draws_the_shadows_and_the_press_set_off(
    gl_browser, gl_game, tmp_path, monkeypatch
):
    """An address switch on wins over the shadows and the press set off in the settings, as over
    the light and her lanterns above (the A2 reader's nudge 283): `&shadow=1` and `&aback=1`."""
    _view_settings(tmp_path, monkeypatch, {"shadows": False, "held_sails": False})
    off = _drawn(gl_browser, gl_game)
    assert (off["shadow"], off["aback"]) == (False, False)
    on = _drawn(gl_browser, gl_game, "&shadow=1&aback=1")
    assert (on["shadow"], on["aback"]) == (True, True)


def test_the_seaways_setting_takes_the_sea_off_and_nothing_else(
    gl_browser, gl_game, tmp_path, monkeypatch
):
    """The seaway set off in the harbour's settings (step 8): the waves of the served sea run in
    the orbit's water with it on, and none with it off; every other part is drawn as it was, and
    `&sea=1` wins over the setting for that page. While the seaway was still to be built, this
    test held that its setting was read and changed nothing (nudge 208). No part of the view's
    table waits for its step now, and one that did would be missed here."""
    from freesail.settings import VIEW_PARTS

    assert {"new_view", *PARTS_BUILT} == set(VIEW_PARTS)
    monkeypatch.setenv("FREESAIL_SETTINGS", str(tmp_path / "none" / "settings.yaml"))
    on = _drawn(gl_browser, gl_game)
    assert on["waves"] and on["b"] == dict.fromkeys(B_PARTS, True)
    _view_settings(tmp_path, monkeypatch, {"seaway": False})
    off = _drawn(gl_browser, gl_game)
    assert [p for p, set_on in off["parts"].items() if not set_on] == ["seaway"]
    assert not off["waves"] and off["b"] == {**dict.fromkeys(B_PARTS, True), "sea": False}
    seen = ("light", "shadow", "lanterns", "hull", "aback")
    assert {k: off[k] for k in seen} == {k: on[k] for k in seen}
    back = _drawn(gl_browser, gl_game, "&sea=1")
    assert back["waves"] and back["b"] == on["b"]


# what the view is handed of the coast at each draw (step 7)
COAST_WATCH = """() => {
  const G = window.ShipGL, real = G.render;
  window.__coast = [];
  G.render = function (c, sk, facing, heel, o) {
    window.__coast.push(o.coast ? {turn: o.coast.turn, at: o.coast.at.slice(),
                                   rings: o.coast.served.rings.length} : null);
    return real.apply(this, arguments);
  };
}"""
# every address the page fetches, from its first script on
FETCHES_KEPT = """(() => {
  window.__asked = [];
  const given = window.fetch;
  window.fetch = function (u) {
    window.__asked.push(String(u && u.url ? u.url : u));
    return given.apply(this, arguments);
  };
})();"""
# her snapshot taken again ten seconds on, at three metres a second through the water, a tenth of
# a radian to leeward of her heading
TEN_SECONDS_ON = """() => {
  const A = window.FreeSailApp, s = JSON.parse(JSON.stringify(A.state.snapshot));
  s.tick += 10; s.ship.speed_through_water = 3; s.ship.leeway = 0.1;
  A.take(s);
}"""


def test_the_coast_is_drawn_where_it_was_read_and_carried_by_her_own_way(gl_browser, gl_game):
    """Step 7: off Falmouth the page asks the game for the coast in sight and hands it to the
    view, turned by her heading and placed where it was read; as she runs, it is carried by her
    own way through the water as served, in metres a second and in radians (ten seconds at three:
    30 m, along the way she makes good), never by her run over the ground. It was taken for knots
    and degrees: half her speed, and next to none of her leeway, and the land leapt to its place
    at each reading. With `&coast=0` nothing is asked and none is drawn."""
    from freesail.api import queries

    dyn = gl_game.world.ship.dyn
    served = queries.snapshot(gl_game.world)["ship"]
    assert served["speed_through_water"] == pytest.approx(math.hypot(dyn.u, dyn.v))
    assert served["leeway"] == pytest.approx(math.atan2(dyn.v, dyn.u), abs=0.02)
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        pg.wait_for_function("() => window.FreeSailApp.coastDrawn() !== null", timeout=60_000)
        pg.evaluate(COAST_WATCH)
        pg.evaluate("() => window.FreeSailApp.drawShip()")
        drawn = pg.evaluate("() => window.__coast[window.__coast.length - 1]")
        heading = pg.evaluate("() => window.FreeSailApp.state.snapshot.ship.heading")
        assert drawn["rings"] >= 1
        assert drawn["turn"] == pytest.approx(-heading)
        assert drawn["at"] == pytest.approx([0.0, 0.0], abs=1e-6)
        pg.evaluate(TEN_SECONDS_ON)
        carried = pg.evaluate("() => window.__coast[window.__coast.length - 1]")
        run = [-30 * math.cos(0.1), -30 * math.sin(0.1)]
        assert carried["at"] == pytest.approx(run, abs=1e-6)
        # held to the ground, an anchor down, the way is the stream's: the land stands
        pg.evaluate(TEN_SECONDS_ON.replace("A.take(s)", "s.ship.held = true; A.take(s)"))
        stood = pg.evaluate("() => window.__coast[window.__coast.length - 1]")
        assert stood["at"] == pytest.approx(carried["at"], abs=1e-6)
        assert not pg.errors
    finally:
        pg.close()
    off = open_page(gl_browser, gl_game, "?view=webgl&coast=0", init=FETCHES_KEPT)
    try:
        off.evaluate(COAST_WATCH)
        off.evaluate("() => window.FreeSailApp.drawShip()")
        # not a fixed wait (the lead's nudge 292, should): the coast is asked within a draw, so
        # two frames drawn after it are the later effect any ask would have come before
        off.evaluate(TWO_FRAMES)
        assert off.evaluate("() => window.__coast") == [None]
        assert off.evaluate("() => window.FreeSailApp.coastDrawn()") is None
        asked = off.evaluate("() => window.__asked")
        assert any("/api/state" in u or "/api/harbour/view" in u for u in asked), asked
        assert not [u for u in asked if "/api/coast" in u]
    finally:
        off.close()
