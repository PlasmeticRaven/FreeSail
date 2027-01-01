"""Package 135, carried fault 253 (nudge 428): her boat veered astern, in both views.

- **Drawn when she is veered and gone when she is hoisted in, on a page not loaded again:** the
  page fetches the ship's graph once, so she is drawn by her served `place`; and the view is
  rescaled in a step as she comes and as she goes (the owner's B-7), to the very box it had.
- **She floats on the sea the orbit draws:** on the water's own line where she lies, not at the
  ship's heave, which had her over the troughs and under the crests.
- **She has an inside,** seen from above alone: the sea does not show through her.
- **She floats alone:** the ship's own shadows are where they are with no boat in tow.

Skipped cleanly where Playwright, its browser or WebGL2 is missing.
"""

from __future__ import annotations

import math

import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from test_ship_gl import chromium, held_game, open_page  # noqa: E402

from freesail.world.boats import put_in_tow, take_aboard  # noqa: E402


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_game(tmp_path_factory):
    """test_ship_gl.py's game, served and held: the frigate, her launch on the booms."""
    yield from held_game(tmp_path_factory.mktemp("ship-gl-boat"))


# What the page has drawn of her boat: in the plain view the SVG's own elements; in the WebGL the
# figure at each of the canvas's pixels (`ShipGL.passes`: the numbers of the figures), her boat's
# among them; and the view's box
DRAWN = """(view) => {
  const S = window.FreeSailApp.state, svg = document.getElementById('ship-view');
  const out = {place: S.snapshot.boats[0].place, box: svg.getAttribute('viewBox')};
  if (view === 'plain') {
    out.seen = svg.querySelectorAll('.boat').length;
    out.painter = svg.querySelectorAll('.painter').length;
    return out;
  }
  const sk = window.Projection.buildSkeleton(S.ship, S.snapshot);
  const kinds = sk.figures.map((f) => f.cls === 'painter' ? 'painter' : f.kind);
  out.asked = kinds.filter((k) => k === 'boat').length;
  const c = document.getElementById('ship-gl');
  const got = window.ShipGL.passes(c);
  let seen = 0;
  for (let i = 0; i < got.ids.length; i += 4) {
    const n = got.ids[i] + 256 * got.ids[i + 1] + 65536 * got.ids[i + 2];
    if (n > 0 && kinds[n - 1] === 'boat') seen++;
  }
  out.seen = seen;
  out.painter = kinds.filter((k) => k === 'painter').length;
  return out;
}"""

VIEWS = {"plain": "?view=plain", "webgl": "?view=webgl", "webgl, fixed": "?view=webgl&orbit=0"}


@pytest.mark.parametrize("view", VIEWS)
def test_her_boat_is_drawn_when_veered_and_gone_when_hoisted_in_on_one_page(
    gl_browser, gl_game, view
):
    """The page opened with her boat on the booms, and never loaded again: veered astern
    (`put_in_tow`, as `veer the boat astern` ends) she is drawn on her painter and the view's box
    is wider; hoisted in (`take_aboard`) she is gone and the box is the one it was. Old: the boats
    drawn were the graph's `towed`, the graph fetched once, so she was not drawn till the page was
    loaded again."""
    world, driver = gl_game.world, gl_game.driver
    pg = open_page(gl_browser, gl_game, VIEWS[view])
    kind = "plain" if view == "plain" else "webgl"

    def shown(place):
        with driver.lock:
            driver.emit_snapshot()
        pg.wait_for_function(
            "(w) => window.FreeSailApp.state.snapshot.boats[0].place === w", arg=place
        )
        pg.evaluate("() => { window.FreeSailApp.drawShip(); }")
        return pg.evaluate(DRAWN, kind)

    def width(got):
        return float(got["box"].split()[2])

    try:
        before = shown("aboard")
        assert before["seen"] == 0 and before["painter"] == 0
        put_in_tow(world.ship)
        towed = shown("in_tow")
        assert towed["seen"] > (6 if kind == "plain" else 100), towed
        assert towed["painter"] == 1
        assert width(towed) > width(before) + 1.0  # the step (B-7), metres across the view
        take_aboard(world.ship)
        after = shown("aboard")
        assert after["seen"] == 0 and after["painter"] == 0
        assert after["box"] == before["box"]
        assert not pg.errors
    finally:
        take_aboard(world.ship)
        pg.close()


# Her boat on the sea, from the orbit (`p.tilt`) or from an eye aboard the ship (`p.deck`), drawn
# on a canvas of the test's own at the moment within two minutes when the water where she lies
# stands farthest over the ship's heave, and when farthest under it, in the served sea with each
# train `p.higher` times as high. At each: the water along her (her stations), the line she floats
# on (`ShipGL.afloatOf`), the ship's heave; the mean row of her pixels as drawn, as they would be
# with her points moved to the water's line by this script and as they would be at the ship's
# heave; and the share of them that the sea leaves in sight, and that is hers and not the sea's
# within her outline.
AFLOAT = """(p) => {
  const S = window.FreeSailApp.state, G = window.ShipGL, snap = S.snapshot;
  const served = JSON.parse(JSON.stringify(snap.seaway));
  Object.values(served.trains).forEach((tr) => { tr.m *= p.higher; tr.m_to *= p.higher; });
  served.motion.heave_m *= p.higher;
  if (served.motion.heave_m_to !== undefined) served.motion.heave_m_to *= p.higher;
  const sw = G.seawayOf(served, snap.ship.heading, 0);
  const sk = window.Projection.buildSkeleton(S.ship, snap);
  const boat = sk.figures.filter((f) => f.kind === 'boat');
  const rim = boat.filter((f) => f.part === 'gunwale')[0].pts.map((q) => q[0]);
  const water = (waves, x) => {
    let h = 0;
    for (let i = 0; i < waves.n; i++) {
      h += waves.w[4 * i + 3] * Math.cos(waves.w[4 * i + 2] * waves.w[4 * i] * x + waves.ph[i]);
    }
    return h;
  };
  const at = (t) => {
    const sea = G.seawayAt(sw, t), line = G.afloatOf(sk, sea.waves);
    const hs = rim.map((x) => water(sea.waves, x));
    return {
      t: t, heave: sea.heave, waves: sea.waves, line: line,
      over: hs.reduce((a, b) => a + b, 0) / hs.length - sea.heave,
      off: Math.max(...rim.map((x, i) => Math.abs(line[1] + (x - line[0]) * line[2] - hs[i]))),
    };
  };
  const all = [];
  for (let t = snap.tick; t < snap.tick + 120; t += 0.5) all.push(at(t));
  const most = all.reduce((a, b) => (b.over > a.over ? b : a));
  const least = all.reduce((a, b) => (b.over < a.over ? b : a));
  const canvas = document.createElement('canvas');
  canvas.width = 1000;
  canvas.height = 700;
  canvas.style.cssText = 'position:absolute;left:0;top:0;width:1000px;height:700px';
  document.body.appendChild(canvas);
  const draw = (skel, m, waves) => {
    const eye = p.deck ? {deck: p.deck} : {orbit: {tilt: p.tilt, zoom: 1}};
    G.render(canvas, skel, p.facing, 0, Object.assign(eye, {
      pxRatio: 1, light: null, shadow: false, hull: 'flat', heave: m.heave, waves: waves,
    }));
    const gl = canvas.getContext('webgl2'), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
    const px = new Uint8Array(w * h * 4);
    gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
    return {px: px, w: w, h: h};
  };
  const hers = (skel) => {
    const got = G.passes(canvas), rows = [], on = new Set();
    for (let i = 0; i < got.ids.length; i += 4) {
      const n = got.ids[i] + 256 * got.ids[i + 1] + 65536 * got.ids[i + 2];
      if (n > 0 && skel.figures[n - 1].kind === 'boat') {
        rows.push(Math.floor(i / 4 / got.width));
        on.add(i / 4);
      }
    }
    return {row: rows.reduce((a, b) => a + b, 0) / Math.max(rows.length, 1), on: on};
  };
  const moved = (m) => Object.assign({}, sk, {figures: sk.figures.map((f) => {
    if (!f.upright) return f;
    const lift = (q) => [q[0], q[1], q[2] + m.line[1] + (q[0] - m.line[0]) * m.line[2] - m.heave];
    return Object.assign({}, f, {pts: f.pts.map((q, i) =>
      f.upright === true || f.upright[i] ? lift(q) : q)});
  })});
  const bare = Object.assign({}, sk, {figures: sk.figures.filter((f) => f.kind !== 'boat')});
  const read = (m) => {
    const now = draw(sk, m, m.waves), here = hers(sk);
    const gone = draw(bare, m, m.waves);
    const cols = {};
    let seen = 0;
    here.on.forEach((k) => {
      const d = [0, 1, 2].reduce((a, c) => a + Math.abs(now.px[4 * k + c] - gone.px[4 * k + c]), 0);
      if (d > 24) seen++;
      const x = k % now.w, y = Math.floor(k / now.w), was = cols[x] || [y, y];
      cols[x] = [Math.min(was[0], y), Math.max(was[1], y)];
    });
    const whole = Object.values(cols).reduce((a, c) => a + c[1] - c[0] + 1, 0);
    const skel = moved(m);
    draw(skel, m, null);
    const meant = hers(skel).row;
    draw(sk, m, null);
    return {
      over: m.over, off: m.off, pixels: here.on.size, row: here.row, meant: meant,
      heaved: hers(sk).row, seen: seen / here.on.size, filled: here.on.size / whole,
    };
  };
  const out = {over: read(most), under: read(least), off: Math.max(...all.map((m) => m.off))};
  canvas.remove();
  return out;
}"""


# From the orbit, and from an eye over her taffrail that looks astern and down: from her quarterdeck
# her own stern hides the boat
FROM = {
    "the orbit": {"facing": 2.0, "tilt": 0.35},
    "aboard": {
        "facing": 2 * math.pi,
        "deck": {"at": [-24.0, 0.0, 12.0], "turn": math.pi, "rise": -0.5, "glass": 0},
    },
}


@pytest.mark.parametrize("eye", FROM)
def test_her_boat_floats_on_the_sea_that_is_drawn_and_the_sea_does_not_show_through_her(
    gl_browser, gl_game, eye
):
    """She rides the water where she lies, forty metres abaft the ship's middle, and not the
    ship's heave: her line lies within a quarter of a metre of the water along her for two minutes
    in the sea served (her side amidships stands 0.35 m out of it), and in a sea three times as
    high, where the water at her stands 0.7 m and more over the ship's heave and under it, her
    pixels are where that line puts them, 3 rows and more from where the ship's heave does, none
    of them hidden by the sea or let through to it. Old, measured in the same sea: at the ship's
    heave. Seen from above, no pixel within her outline is the sea's: old, she was sides and
    gunwales alone."""
    world, driver = gl_game.world, gl_game.driver
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        put_in_tow(world.ship)
        with driver.lock:
            driver.emit_snapshot()
        pg.wait_for_function("() => window.FreeSailApp.state.snapshot.boats[0].place === 'in_tow'")
        view = FROM[eye]
        assert pg.evaluate(AFLOAT, {"higher": 1.0, **view})["off"] < 0.25
        got = pg.evaluate(AFLOAT, {"higher": 3.0, **view})
        assert got["over"]["over"] > 0.7 and got["under"]["over"] < -0.7, got
        for way in ("over", "under"):
            m = got[way]
            assert m["pixels"] > 200, (way, m)
            assert abs(m["row"] - m["meant"]) < 0.5, (way, m)
            assert abs(m["heaved"] - m["meant"]) > 3, (way, m)  # the two are told apart
            assert m["seen"] > 0.95, (way, m)
            assert m["filled"] > 0.97, (way, m)
        assert not pg.errors
    finally:
        take_aboard(world.ship)
        pg.close()


# The ship herself under the sun, with her boat in tow and with none, in the served sea at the
# moment within two minutes when the line her boat floats on would put the ship's middle farthest
# from her heave (`off`, metres). Of the pixels that are hers in both pictures (`hers`, none of the
# boat's or the painter's): how many are lit otherwise in the one than in the other, and how many
# the sun's shadows change at all (`shaded`)
SHADED = """(p) => {
  const S = window.FreeSailApp.state, G = window.ShipGL, snap = S.snapshot;
  const sw = G.seawayOf(snap.seaway, snap.ship.heading, 0);
  const sk = window.Projection.buildSkeleton(S.ship, snap);
  let best = null;
  for (let t = snap.tick; t < snap.tick + 120; t += 0.5) {
    const sea = G.seawayAt(sw, t), line = G.afloatOf(sk, sea.waves);
    const off = Math.abs(line[1] - line[0] * line[2] - sea.heave);  // where her own middle is put
    if (!best || off > best.off) best = {off: off, heave: sea.heave, waves: sea.waves};
  }
  const canvas = document.createElement('canvas');
  canvas.width = 1000;
  canvas.height = 700;
  canvas.style.cssText = 'position:absolute;left:0;top:0;width:1000px;height:700px';
  document.body.appendChild(canvas);
  const draw = (skel, shadow) => {
    G.render(canvas, skel, p.facing, 0, {
      orbit: {tilt: p.tilt, zoom: 1}, pxRatio: 1, light: p.sun, shadow: shadow, hull: 'flat',
      heave: best.heave, waves: best.waves,
    });
    const gl = canvas.getContext('webgl2'), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
    const px = new Uint8Array(w * h * 4);
    gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
    const ids = G.passes(canvas).ids, hers = new Uint8Array(w * h);
    for (let i = 0; i < ids.length; i += 4) {
      const n = ids[i] + 256 * ids[i + 1] + 65536 * ids[i + 2];
      const f = n > 0 ? skel.figures[n - 1] : null;
      if (f && f.kind !== 'boat' && f.cls !== 'painter') hers[i / 4] = 1;
    }
    return {px: px, hers: hers};
  };
  // with no boat there is no line for one to float on: `afloatOf` keeps her place on the skeleton
  const none = Object.assign({}, sk, {
    figures: sk.figures.filter((f) => f.kind !== 'boat'), __boatAt: undefined,
  });
  const towing = draw(sk, true), alone = draw(none, true), sunny = draw(none, false);
  const out = {off: best.off, hers: 0, otherwise: 0, shaded: 0};
  const unlike = (a, b, k) =>
    [0, 1, 2].reduce((s, c) => s + Math.abs(a.px[4 * k + c] - b.px[4 * k + c]), 0) > 24;
  for (let k = 0; k < towing.hers.length; k++) {
    if (!towing.hers[k] || !alone.hers[k]) continue;
    out.hers++;
    if (unlike(towing, alone, k)) out.otherwise++;
    if (unlike(alone, sunny, k)) out.shaded++;
  }
  canvas.remove();
  return out;
}"""


def test_the_ships_own_shadows_are_the_same_with_her_boat_in_tow_and_with_none(gl_browser, gl_game):
    """The view's reader on 6e810da1 (nudge 686): in a seaway the shadow of every spar was lifted
    and tilted by the line her boat floats on, forty metres off. Old: 300 of the ship's pixels lit
    by shadows not in their places; now none."""
    world, driver = gl_game.world, gl_game.driver
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        put_in_tow(world.ship)
        with driver.lock:
            driver.emit_snapshot()
        pg.wait_for_function("() => window.FreeSailApp.state.snapshot.boats[0].place === 'in_tow'")
        got = pg.evaluate(SHADED, {"facing": 1.2, "tilt": 0.9, "sun": [0.36, -0.48, 0.8]})
        assert got["off"] > 1.0 and got["hers"] > 20_000 and got["shaded"] > 1000, got
        assert got["otherwise"] <= 20, got
        assert not pg.errors
    finally:
        take_aboard(world.ship)
        pg.close()


def test_the_view_follows_the_boat_he_is_in_and_draws_her_sail(gl_browser, tmp_path):
    """The owner's check of 1 January 2027: gone down into his launch, the view was blank, under
    oars and under sail. She is drawn now as any hull is, under her own name and no other's; her
    lug when it is set and not before; her ship beside her; "where you are" says the launch, and
    was "on the quarterdeck", which she has not; and back aboard the ship is drawn again."""
    from test_pictures import LiveGame

    def order(line, ticks):
        game.driver.submit(line)
        game.driver.tick(ticks)

    game = LiveGame(tmp_path)
    own = game.world.own
    try:
        game.driver.hold()
        order("heave to", 240)
        pg = open_page(gl_browser, game, "?view=webgl")
        drawn = """(name) => {
          const A = window.FreeSailApp, S = A.state;
          // her name is the page's a moment before she is drawn: where an answer is awaited the
          // drawing is owed, and the caption comes with it
          const caption = document.getElementById('ship-caption').textContent;
          if (!S.ship || S.ship.name !== name || !caption.startsWith(name)) return null;
          const svg = document.getElementById('ship-view'), gl = document.getElementById('ship-gl');
          return {caption, gl: !gl.hidden,
            title: document.getElementById('ship-name').textContent,
            lug: (S.snapshot.sails || []).map((s) => [s.id, s.state]),
            cloth: A.state.ship && window.Projection.buildSkeleton(S.ship, S.snapshot).figures
              .filter((f) => f.kind === 'sail' && f.state === 'set').map((f) => f.id),
            where: document.getElementById('i-knowledge').textContent};
        }"""
        first = pg.wait_for_function(drawn, arg=own.ship.name, timeout=20000).json_value()
        assert first["gl"] and "on the quarterdeck" in first["where"]
        order("go to the launch", 60)
        boat = game.world.own
        assert boat is not own
        seen = pg.wait_for_function(drawn, arg=boat.ship.name, timeout=20000).json_value()
        assert seen["gl"] and seen["caption"].startswith(boat.ship.name)
        assert seen["title"].startswith(boat.ship.name) and "no rig" not in seen["title"]
        assert seen["lug"] == [["lug", "furled"]] and seen["cloth"] == []
        # the ship she came from beside her, once her own drawing has come
        pg.wait_for_function("window.FreeSailApp.shipsDrawn().length === 1", timeout=20000)
        assert f"you are in {boat.ship.name}" in seen["where"]
        order("step the mast", 60)
        order("set the lug", 180)
        pg.wait_for_function("window.FreeSailApp.state.snapshot.sails[0].state === 'set'")
        assert set(pg.evaluate(drawn, boat.ship.name)["cloth"]) == {"lug"}
        order("come alongside", 400)
        back = pg.wait_for_function(drawn, arg=own.ship.name, timeout=20000).json_value()
        assert back["gl"] and back["caption"].startswith(own.ship.name)
        assert "on the quarterdeck" in back["where"] and not pg.errors
        pg.close()
    finally:
        game.close()


# the boat he is in, from her skeleton: her boards and thwarts, her mast's foot, her ensign's staff
# and her oars
OPEN_BOAT = """() => {
  const S = window.FreeSailApp.state;
  const F = window.Projection.buildSkeleton(S.ship, S.snapshot).figures;
  const mid = (pts) => [0, 1, 2].map((k) => pts.reduce((t, p) => t + p[k], 0) / pts.length);
  const decks = F.filter((f) => f.kind === 'hull' && f.part === 'deck');
  const of = (cls) => F.filter((f) => f.kind === 'spar' && f.cls === cls).map((f) => f.pts);
  return {
    boards: decks.filter((f) => f.deck === 'upper').map((f) => ({sea: !!f.sea, at: mid(f.pts)})),
    lining: decks.filter((f) => f.deck === 'lining').map((f) => ({sea: !!f.sea, at: mid(f.pts)})),
    thwarts: decks.filter((f) => f.deck === 'thwart').map((f) => ({sea: !!f.sea, at: mid(f.pts)})),
    mast: of('mast'), staff: of('staff'), oars: of('oar').length, rail: S.ship.hull.profile.rail_m,
    flag: F.filter((f) => f.kind === 'flag').flatMap((f) => f.pts).map((p) => p[2]),
  };
}"""


def test_an_open_boat_has_a_floor_thwarts_a_staff_and_her_oars(gl_browser, tmp_path):
    """The owner's check, its second part: the sea showed inside her, her ensign flew astern of her
    on nothing, her mast's foot came through her bottom, and from her deck he looked into her lug.
    Her boards lie over the water, dry however she rolls, with a thwart to each pair of her oars;
    her mast stands on them; her ensign is on its staff at her transom; and the view from aboard
    her is from her stern sheets, beside her middle line."""
    from test_pictures import LiveGame

    def order(line, ticks):
        game.driver.submit(line)
        game.driver.tick(ticks)

    game = LiveGame(tmp_path)
    try:
        game.driver.hold()
        for line, ticks in (("heave to", 240), ("go to the launch", 60), ("out oars", 30)):
            order(line, ticks)
        for line, ticks in (("give way", 30), ("step the mast", 60)):
            order(line, ticks)
        boat = game.world.own.ship
        number = boat.spec.oars.number
        pg = open_page(gl_browser, game, "?view=webgl")
        got = pg.evaluate(OPEN_BOAT)
        assert got["boards"] and len(got["thwarts"]) == number // 2 + 1  # and her stern sheets
        assert got["oars"] == number
        assert not any(f["sea"] for f in got["boards"] + got["thwarts"] + got["lining"])
        assert {f["at"][1] > 0 for f in got["lining"]} == {True, False}  # both her sides within
        floor = {round(f["at"][2], 3) for f in got["boards"]}
        assert min(floor) > 0.05 and max(floor) < min(z for _x, z in got["rail"])
        assert all(f["at"][2] > max(floor) for f in got["thwarts"])
        assert min(p[2] for pts in got["mast"] for p in pts) == pytest.approx(max(floor), abs=0.02)
        (foot, top), stern = got["staff"][0], got["rail"][0]
        assert foot[0] == pytest.approx(stern[0], abs=0.15)
        assert foot[2] == pytest.approx(stern[1], abs=0.05)
        assert max(got["flag"]) == pytest.approx(top[2], abs=0.05) and min(got["flag"]) > foot[2]
        pg.click("#btn-view-deck")
        pg.wait_for_function(
            "document.getElementById('ship-caption').textContent.includes('from her stern sheets')"
        )
        eye = pg.evaluate(
            """() => { const S = window.FreeSailApp.state, sk =
              window.Projection.buildSkeleton(S.ship, S.snapshot);
              return window.ShipGL.placeEye(S.ship, sk, S.snapshot.stand, 0).at; }"""
        )
        length = boat.spec.hull.length_waterline_m
        assert -length / 2 < eye[0] < -length / 4 and 0.05 < abs(eye[1]) < 1.0
        assert 1.0 < eye[2] < 1.6 and not pg.errors
        pg.close()
    finally:
        game.close()


# The hull whose figures are on the canvas, read from what was drawn there last and not from what
# the page means to draw: how long she is over her hull's figures, beside the hull the page is at
CANVAS = """() => {
  const S = window.FreeSailApp.state, c = document.getElementById('ship-gl').__shipgl;
  if (!S.ship || !c || !c.last) return null;
  const long = (sk) => {
    const xs = sk.figures.filter((f) => f.kind === 'hull').flatMap((f) => f.pts).map((p) => p[0]);
    return Math.round(10 * (Math.max(...xs) - Math.min(...xs))) / 10;
  };
  return {name: S.ship.name, title: document.getElementById('ship-name').textContent,
    caption: document.getElementById('ship-caption').textContent, tick: S.snapshot.tick,
    drawn: long(c.last.skeleton),
    hers: long(window.Projection.buildSkeleton(S.ship, S.snapshot))};
}"""
# at her, and drawn: the caption comes with the drawing, and may be owed a while after her name
AT_HER = """(name) => {
  const S = window.FreeSailApp.state;
  const caption = document.getElementById('ship-caption').textContent;
  return !!S.ship && S.ship.name === name && caption.startsWith(name);
}"""
TWO_FRAMES = """async () => {
  for (let i = 0; i < 2; i++) await new Promise((done) => requestAnimationFrame(done));
}"""


def _on_the_canvas(pg, name, tick):
    pg.wait_for_function(AT_HER, arg=name, timeout=20000)
    pg.evaluate(TWO_FRAMES)  # and the page has had its time to draw her
    got = pg.evaluate(CANVAS)
    assert got["name"] == name and got["title"].startswith(name), got
    assert got["caption"].startswith(name) and got["tick"] == tick, got
    assert got["drawn"] == got["hers"], got  # the words were right, and the picture another's
    return got["drawn"]


def test_with_the_clock_held_the_hull_drawn_is_the_one_he_is_in(gl_browser, tmp_path):
    """The chart's reader, 1 January 2027: in Falmouth's lesson with the clock held, `go to the
    boat` left the frigate on the canvas under the launch's name, and `come alongside` the launch
    under the frigate's, until the clock moved. The page kept the picture by its snapshot alone,
    and the hull's drawing comes after the snapshot that says he is in her."""
    from test_pictures import LiveGame

    game = LiveGame(tmp_path)
    own = game.world.own
    try:
        game.driver.hold()
        game.driver.submit("heave to")
        game.driver.tick(240)
        pg = open_page(gl_browser, game, "?view=webgl")
        tick = game.world.clock.tick
        ship = _on_the_canvas(pg, own.ship.name, tick)
        game.driver.submit("go to the boat")
        boat = game.world.own
        assert boat is not own and game.world.clock.tick == tick
        assert _on_the_canvas(pg, boat.ship.name, tick) < 0.5 * ship
        game.driver.submit("come alongside")
        assert game.world.own is own and game.world.clock.tick == tick
        assert _on_the_canvas(pg, own.ship.name, tick) == ship and not pg.errors
        pg.close()
    finally:
        game.close()


def test_with_the_clock_held_the_hull_drawn_is_the_one_followed(gl_browser, tmp_path):
    """The same of every other hull the page may be at: the squadron with the clock held, from the
    frigate to the schooner, on to the cutter without coming back, and home."""
    from test_pictures import LiveGame

    game = LiveGame(tmp_path, "data/scenarios/squadron.yaml")
    game.driver.follow_on = True  # the drivers' `follow`, a trial's (`--follow`)
    try:
        game.driver.hold()
        pg = open_page(gl_browser, game, "?view=webgl")
        tick, drawn = game.world.clock.tick, []
        drawn.append(_on_the_canvas(pg, "Amazon", tick))
        for name in ("Nimble", "Sparrow", "Medusa", "Amazon"):
            told = game.driver.submit(f"follow the {name}")
            assert game.world.own.ship.name == name, told.text
            drawn.append(_on_the_canvas(pg, name, tick))
        frigate, schooner, cutter, sister, home = drawn
        assert frigate == home == sister and cutter < schooner < frigate and not pg.errors
        pg.close()
    finally:
        game.close()
