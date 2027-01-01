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
from test_ship_gl import CLIENT, DAY_SUN, HARNESS, _sun, chromium, open_page  # noqa: E402
from test_ship_gl_depth import _sails_set  # noqa: E402

from freesail.api import viewer_sea  # noqa: E402

ENCOUNTER = "data/scenarios/encounter.yaml"

TWO_FRAMES = "() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"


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


# the page's own scene of the first ship in sight firing a gun and showing a night signal, both
# ships rolling in the served sea `p.sea`, at each of `p.at`'s seconds after: what she makes, as
# the view puts it in the world with our heel and roll upon it, and where it is of her own
SMOKING = """async (p) => {
  const A = window.FreeSailApp, G = window.ShipGL, P = window.Projection;
  const snap = JSON.parse(JSON.stringify(A.state.snapshot)), t = snap.tick, s = snap.ships[0];
  const graph = await (await fetch('/api/sail/' + s.key)).json();
  const gun = graph.guns.filter((g) => g.side === 'larboard')[0].id;
  s.snap.rounds = [{gun: gun, tick: t, moment: 0, signal: false, smoke: 1}];
  s.snap.night_signals = [{shown: p.shown, since: t, breaks_out: t}];
  snap.rounds = []; snap.night_signals = [];
  snap.seaway = Object.assign({}, p.sea, {tick: t});
  const sw = {on: true, flash: true, smoke: true, light: true, cloth: false, aback: true,
              hull: 'flat', sea: true, ships: true};
  const scene = window.Scene.make({ship: () => A.state.ship, sw: sw, graphs: {[s.key]: graph},
                                   wall: () => 0});
  const sk = P.buildSkeleton(A.state.ship, snap);
  return p.at.map((dt) => {
    const made = scene.compose(snap, sk, t + dt, {live: true, heaving: true});
    const o = made.others[0], h = made.heel, c = Math.cos(h), n = Math.sin(h);
    const world = (q) => [q[0], q[1] * c + q[2] * n, -q[1] * n + q[2] * c];
    const from = o.rounds[0].smokeFrom, show = G.nightShow(p.shown);
    const flash = P.effects(graph, s.snap, o.rounds, t + dt, {}).figures
      .filter((f) => f.cls === 'flash')[0];
    return {
      flash: made.flashes.length ? [world(made.flashes[0].at), flash.at] : null,
      ours: made.sea.roll, hers: o.heel - s.heel,
      o: {heel: o.heel, heading: o.heading, at: o.at},
      smoke: [world(made.smoke.rounds[0].muzzle), from.muzzle],
      lamp: [world(made.night.lamps[0]), G.signalLampsOf(o.skeleton, show, dt)[0]],
    };
  });
}"""


def test_another_ships_smoke_and_signals_stay_with_her_and_are_not_carried_by_our_roll(
    gl_browser, gl_game
):
    """Carried fault 333; the owner, 31 December 2026: "smoke still tracks the roll of the player,
    not the ship that fired it, for ships other than the player's." Both ships rolling, each at
    her own swing: her gun's smoke and her signal's lantern are where her own heel and roll put
    them, whatever ours are. Half a mile off, six degrees of ours lifted them fifty metres."""
    pg = open_page(gl_browser, gl_game, "?view=webgl", width=1000, height=700)
    try:
        pg.wait_for_function("(FreeSailApp.state.snapshot.ships || []).length > 0")
        at = [0.1, 1.5, 3.0, 4.5, 6.0, 8.0, 11.0]
        served = {"sea_m": 1.0, "sea_from": 0.4, "sea_period_s": 4.0, "swell_m": 1.0}
        served |= {"swell_from": 2.0, "swell_period_s": 9.0, "roll_deg": 14.0, "heave_m": 0.4}
        sea = viewer_sea.SeaCarry(1805).at(1000, served | {"roll_period_s": 8.2}, (0.0, 1.0))
        shown = "two lights at the mizzen peak"
        got = pg.evaluate(SMOKING, {"at": at, "sea": dict(sea), "shown": shown})
        assert got[0]["flash"], "her gun's flash is drawn at its moment"
        assert max(abs(g["ours"]) for g in got) > 0.05 and max(abs(g["hers"]) for g in got) > 0.05
        for g in got:
            o = g["o"]
            c, s = math.cos(o["heel"]), math.sin(o["heel"])
            ct, st = math.cos(o["heading"]), math.sin(o["heading"])
            for name in ("smoke", "lamp", "flash") if g["flash"] else ("smoke", "lamp"):
                put, own = g[name]
                q = [own[0], own[1] * c + own[2] * s, -own[1] * s + own[2] * c]
                want = [
                    q[0] * ct - q[1] * st + o["at"][0],
                    q[0] * st + q[1] * ct + o["at"][1],
                    q[2] + o["at"][2],
                ]
                assert all(abs(a - b) < 1e-6 for a, b in zip(put, want, strict=True)), (name, g)
        assert not pg.errors
    finally:
        pg.close()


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
        # not a fixed wait (the lead's nudge 292, should): the snapshot serving the ships taken,
        # and two frames drawn after it, in which any ship served would be drawn
        pg.wait_for_function("(FreeSailApp.state.snapshot.ships || []).length > 0")
        pg.evaluate(TWO_FRAMES)
        assert pg.evaluate("FreeSailApp.shipsDrawn()") == []
        assert not pg.errors
    finally:
        pg.close()


FAILING_ASKS = """(() => {
  // every ask of the coast answered 500 and of a ship's drawing 404, each counted with its time
  const real = window.fetch;
  window.__asks = { coast: [], sail: {} };
  window.fetch = function (url) {
    const u = String(url);
    if (u.startsWith("/api/coast")) {
      window.__asks.coast.push(Date.now());
      return Promise.resolve(new Response("{}", { status: 500 }));
    }
    if (u.startsWith("/api/sail/")) {
      (window.__asks.sail[u] = window.__asks.sail[u] || []).push(Date.now());
      return Promise.resolve(new Response("{}", { status: 404 }));
    }
    return real.apply(this, arguments);
  };
})();"""


def test_a_failing_ask_is_asked_again_only_after_a_back_off_and_at_most_a_bound(
    gl_browser, gl_game
):
    """The lead's nudge 292, must 1: the coast's ask answered 500 was made 78 times in five
    seconds with the game running, and a ship's drawing answered 404 was asked on every frame
    while she was served, each ask taking the game's lock. Counted over six seconds with the
    game running, each is asked at the back-off's pace (one second, doubling); and the bound
    (`ASK_TRIES`) holds: once failed so often, never asked again."""
    pg = open_page(gl_browser, gl_game, "?view=webgl", width=900, height=600, init=FAILING_ASKS)
    try:
        gl_game.driver.go()
        pg.wait_for_timeout(6000)
        gl_game.driver.hold()
        asks = pg.evaluate("window.__asks")
        first = pg.evaluate("FreeSailApp.asking.firstMs")
        coast = asks["coast"]
        assert 1 <= len(coast) <= 4, len(coast)
        gaps = [b - a for a, b in zip(coast, coast[1:], strict=False)]
        assert all(g >= 0.9 * first * 2**i for i, g in enumerate(gaps)), gaps
        assert asks["sail"], "the encounter serves sails in sight, each asked for her drawing"
        for url, times in asks["sail"].items():
            assert 1 <= len(times) <= 4, (url, len(times))
        bound = pg.evaluate(
            """() => {
              const A = FreeSailApp.asking, t = {};
              let now = 0, asked = 0;
              for (let i = 0; i < 100; i++, now += 60000) {
                if (A.askable(t, now)) { asked++; A.askFailed(t, now); }
              }
              return { asked: asked, tries: A.tries };
            }"""
        )
        assert bound["asked"] == bound["tries"], bound
        assert not pg.errors
    finally:
        gl_game.driver.hold()
        pg.close()


COUNTED_ASKS = """(() => {
  const real = window.fetch;
  window.__sailAsks = {};
  window.fetch = function (url) {
    const u = String(url);
    if (u.startsWith("/api/sail/")) window.__sailAsks[u] = (window.__sailAsks[u] || 0) + 1;
    return real.apply(this, arguments);
  };
})();"""

# the first ship in sight taken to each range in turn, the page given time to ask and be answered;
# how often her drawing had been asked for after each
ASKED_AT = """async (ranges) => {
  const A = window.FreeSailApp, kept = A.state.snapshot, key = kept.ships[0].key, out = [];
  for (const range_m of ranges) {
    const ships = kept.ships.map((s, i) => i ? s : Object.assign({}, s, {range_m}));
    A.take(Object.assign({}, kept, {ships}));
    await new Promise((r) => setTimeout(r, 700));
    out.push(window.__sailAsks["/api/sail/" + key] || 0);
  }
  return out;
}"""


def test_a_ships_drawing_is_asked_for_again_once_as_she_comes_near(gl_browser, gl_game):
    """More of a ship is served within the distance her lines are (her ports of a size of their own:
    the lead's nudge 991), so the page, which keeps a drawing once it has it, asks for hers again as
    she comes within it: once, however often she goes off and comes in again."""
    pg = open_page(gl_browser, gl_game, "?view=webgl", width=900, height=600, init=COUNTED_ASKS)
    try:
        pg.wait_for_function("(FreeSailApp.state.snapshot.ships || []).length > 0")
        pg.wait_for_function("Object.keys(window.__sailAsks).length > 0")
        pg.wait_for_timeout(700)
        first = pg.evaluate("FreeSailApp.state.snapshot.ships[0].range_m")
        was = pg.evaluate(ASKED_AT, [4000])[0]
        far_and_near = pg.evaluate(ASKED_AT, [4000, 1000, 1000, 4000, 1000])
        assert far_and_near[0] == was
        assert far_and_near[1:] == [far_and_near[1]] * 4 and far_and_near[1] <= was + 1
        # the game's own ship is beyond it when the page opens, so her drawing is asked for twice
        assert (was, far_and_near[1]) == (1, 2), (was, far_and_near, first)
        assert not pg.errors
    finally:
        pg.close()


FILES_SAID = """(() => {
  // every ask of the coast answered with no land and the files' words, each ask counted
  const real = window.fetch;
  window.__coastAsks = 0;
  window.fetch = function (url) {
    const u = String(url);
    if (u.startsWith("/api/coast")) {
      window.__coastAsks++;
      const served = { tick: 0, rings: [], files: window.__filesWords };
      return Promise.resolve(new Response(JSON.stringify(served), { status: 200 }));
    }
    return real.apply(this, arguments);
  };
})();"""
FILES = (
    "The game's files want mending (a heights tile of layer 1s is damaged): the land's heights "
    "there could not be read, so that coast is drawn as a low, even stand-in shore."
)


def test_a_heights_tile_not_read_is_said_once_on_the_panel_in_the_files_words(gl_browser, gl_game):
    """The lead's nudge 293, the view: where the game could not read a heights tile, the coast it
    serves says so (`files`, the files' words, `test_coast_in_sight`), and the page says it once:
    on the panel's notice line, in the game's words and not the ship's (not in the log), and not
    again however often the coast is asked and served with it."""
    from test_ship_gl import NOTICE

    init = f"window.__filesWords = {FILES!r};" + FILES_SAID
    pg = open_page(gl_browser, gl_game, "?view=webgl", width=900, height=600, init=init)
    try:
        gl_game.driver.go()
        pg.wait_for_function("window.__coastAsks >= 3", timeout=20000)
        gl_game.driver.hold()
        pg.evaluate(TWO_FRAMES)
        notice = pg.evaluate(NOTICE)
        assert notice.count(FILES) == 1, notice
        logged = pg.evaluate(
            "[...document.querySelectorAll('#log-list *')].some(n => "
            "n.textContent.includes('files want mending'))"
        )
        assert not logged
        assert not pg.errors
    finally:
        gl_game.driver.hold()
        pg.close()


CURVED = """(d) => {
  const P = window.Projection, G = window.ShipGL, cv = document.getElementById('gl');
  const her = P.buildSkeleton(d.her.graph, d.her.snap);
  const sk = P.buildSkeleton(d.other.graph, d.other.snap);
  const base = { pxRatio: 1, finish: true, light: d.sun, shadow: false, eye: 400 };
  const alone = G.render(cv, her, 0, 0, base);
  const other = { key: 'sail-far', skeleton: sk, heel: 0, heading: 0.3, at: d.at };
  const far = G.render(cv, her, 0, 0, Object.assign({}, base, { others: [other] }));
  G.render(cv, her, 0, 0, base);
  return { alone: alone.curve, far: far.curve };
}"""


def test_a_far_ship_goes_hull_down_on_the_open_sea_with_no_coast_drawn(gl_harness):
    """The lead's nudge 292, must 2: the earth's curve was set only while a coast was drawn (the
    pilot's lines), so on the open sea a far ship stood whole on the horizon and every ship sank at
    once when a coast came in sight. With a ship in sight and no coast the curve is the
    navigator's, and a cutter fifteen kilometres off is laid lower than her own deck stands."""
    d = {
        "her": _sails_set("frigate-36.yaml", True),
        "other": _sails_set("cutter.yaml", True),
        "at": [15000.0, 2000.0, 0.0],
        "sun": _sun(200.0, 40.0),
    }
    got = gl_harness.evaluate(CURVED, d)
    want = (1.0 - 0.13) / (2.0 * 6_371_000.0)
    assert got["alone"] == 0 and abs(got["far"] - want) < 1e-15, got
    drop = (d["at"][0] ** 2 + d["at"][1] ** 2) * got["far"]
    deck = d["other"]["graph"]["hull"]["deck_height_m"]
    assert drop > deck, (drop, deck)
    assert not gl_harness.errors


OTHERS_DRAWN = """() => new Promise((done) => {
  // the ships the next frame draws, as handed to the WebGL: each one's key, place and heading
  const G = window.ShipGL, real = G.render;
  G.render = function (c, sk, facing, heel, o) {
    const got = (o.others || []).map((x) => ({key: x.key, at: x.at, heading: x.heading}));
    if (got.length) { G.render = real; done(got); }
    return real.apply(this, arguments);
  };
  window.FreeSailApp.drawShip();
})"""


def test_each_ship_is_drawn_at_her_true_bearing_range_and_heading_from_her(gl_browser, gl_game):
    """The lead's nudge 292, should: nothing pinned where a ship is drawn (a ship mirrored, at
    twice her range or ninety degrees off her heading each passed, the test asking only that
    pixels change). From the scene's own objects, each ship the WebGL is handed, by her key:
    the side she lies on, her range and her heading relative to ours, against the game's truth
    worked here from the two positions."""
    import math as m

    from freesail.api import sail_keys
    from freesail.world.geo import bearing_and_distance

    pg = open_page(gl_browser, gl_game, "?view=webgl", width=900, height=600)
    try:
        pg.wait_for_function("(FreeSailApp.state.snapshot.ships || []).length > 0")
        pg.wait_for_function(
            "(n) => FreeSailApp.shipsDrawn().length === n",
            arg=len(pg.evaluate("FreeSailApp.state.snapshot.ships")),
            timeout=30000,
        )
        drawn = pg.evaluate(OTHERS_DRAWN)
        w = gl_game.world
        with gl_game.driver.lock:
            own, ours = w.position, float(w.readings["heading"])
            for d in drawn:
                v = sail_keys.in_sight_by_key(w, d["key"])
                hull = getattr(v, "crew", None)
                pos = hull.position if hull is not None and hull.awake else v.position
                bearing, dist = bearing_and_distance(own, pos)
                rel = m.radians(bearing) - ours
                side = m.copysign(1.0, m.sin(rel))
                assert m.copysign(1.0, d["at"][1]) == side, (d, bearing)  # not mirrored
                assert abs(m.hypot(d["at"][0], d["at"][1]) - dist) < 1.0, (d, dist)  # her range
                theirs = (
                    float(hull.readings["heading"])
                    if hull is not None and hull.awake
                    else m.radians(v.heading_deg)
                )
                off = (d["heading"] - (theirs - ours) + m.pi) % (2 * m.pi) - m.pi
                assert abs(off) < 1e-6, (d, theirs, ours)  # her heading relative to ours
        assert not pg.errors
    finally:
        pg.close()


# Twelve as a squadron and its convoy might be, the heavy among them (nudge 446: twelve light brigs
# were drawn in about half the time)
MIXED = (
    ("seventy-four", "britain"),
    ("frigate", "britain"),
    ("three-decker", "britain"),
    ("merchant brig", "britain"),
    ("frigate", "france"),
    ("cutter", "britain"),
    ("seventy-four", "france"),
    ("brig-sloop", "britain"),
    ("frigate", "britain"),
    ("seventy-four", "britain"),
    ("merchant brig", "britain"),
    ("frigate", "spain"),
)


@pytest.mark.pace
def test_a_models_picture_with_twelve_ships_comes_well_within_the_tools_wait():
    """The lead's limit (nudges 444 and 446): with as many ships in its frame as a model's picture
    may have (V-g59), a mixed twelve, the median picture comes in half the time its tool waits for
    one. What it holds is that a picture comes, not the owner's 1.5 seconds, which twelve ships pass
    on a machine that draws without a graphics card.

    It gates nothing and is measured beside nothing: under workers it is skipped, for the page's
    clock runs on while they hold the cores (2.60 s under three workers on the lead's machine). No
    job of the cloud runs it as the workflows stand: the shards and the fast tier leave it out or
    skip it, and the pace job has no browser. By hand, on a quiet machine:
    `python -m pytest --slow -m pace tests/test_ship_gl_ships.py`."""
    import os
    import statistics
    import time

    from test_picture_gl import CRUISE, _drawn_or_skip, _paint, _world, destination, put

    from freesail import units
    from freesail.agents.pictures import PAINT_WAIT_GL_S
    from freesail.api import viewer_ships
    from freesail.ui.painter import Painter

    if os.environ.get("PYTEST_XDIST_WORKER"):
        pytest.skip("a pace test, measured with no workers beside it")
    assert len(MIXED) == viewer_ships.SHIPS_PICTURED
    w = _world(12)
    w.crewed_settings = {"cap": 0}
    ships = []
    for i, (kind, nation) in enumerate(MIXED):
        off = destination(w.position, 0.0, (4.0 + i) * units.CABLE)
        where = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
        ships.append(put(w, kind, nation, where, CRUISE, name=f"Ship {i}"))
    w.run(61)  # each in the lookout's sight
    w.crewed_settings = {"cap": len(MIXED)}
    # laid across the frame as she is seen from her starboard beam: beyond her to larboard, four to
    # fifteen cables off, spread over her own length as the eye 400 m off has it
    eye_m, heading = 400.0, math.degrees(float(w.ship.heading))
    for i, v in enumerate(ships):
        beyond = (4.0 + i) * units.CABLE
        across = (((i * 5) % 12) - 5.5) / 5.5 * 20.0 * (eye_m + beyond) / eye_m
        bearing = heading - 90.0 + math.degrees(math.atan2(across, beyond))
        v.position = destination(w.position, bearing % 360.0, math.hypot(across, beyond))
    painter = Painter(gl=True, wait_s=60.0)
    try:
        _paint(painter, w, "90")  # started, the coast's blocks read
        times = []
        for _ in range(3):
            t0 = time.perf_counter()
            _pic, rec = _paint(painter, w, "90")
            times.append(time.perf_counter() - t0)
        drawn = _drawn_or_skip(rec)
        assert drawn["ships"] == len(MIXED)
        # every one of them within her own width in the picture
        low, high = drawn["bounds"]["minX"], drawn["bounds"]["maxX"]
        with w.as_hull(w.own):
            at = [s["at"] for s in viewer_ships.ships(w, len(MIXED))]
        seen = [ahead * eye_m / (eye_m - starboard) for ahead, starboard in at]
        assert len(seen) == len(MIXED) and all(low < x < high for x in seen), (low, high, seen)
        assert statistics.median(times) <= PAINT_WAIT_GL_S / 2, times
    finally:
        painter.close()


# From her deck, looking down: how far below the deck underfoot the first thing under the middle of
# the view lies, for each way of looking (metres; the depth pass's, along the eye's own line)
UNDERFOOT = """(d) => {
  const G = window.ShipGL, P = window.Projection, cv = document.createElement("canvas"), out = [];
  cv.width = 160; cv.height = 120;
  const sk = P.buildSkeleton(d.graph, null), at = P.deckStand(d.graph, d.poop).at;
  for (const rise of d.rises) for (let turn = 0; turn < 360; turn += 15) {
    const deck = { at: at, turn: (turn * Math.PI) / 180, rise: (rise * Math.PI) / 180, glass: 0 };
    const how = { light: d.sun, shadow: true, deck: deck, preserve: true };
    G.render(cv, sk, deck.turn + Math.PI, 0, how);
    const p = G.passes(cv), i = 4 * (60 * 160 + 80), cam = G.deckOf(deck, 0, 0, 0);
    const id = p.ids[i] + 256 * p.ids[i + 1] + 65536 * p.ids[i + 2];
    const z = (p.depths[i] + 256 * p.depths[i + 1] + 65536 * p.depths[i + 2]) / 16777215;
    const along = p.near + z * (p.far - p.near) - cam.eye.reduce((s, e, k) => s + e * cam.F[k], 0);
    out.push([turn, rise, id ? along * cam.F[2] + d.above : null]);
  }
  return out;
}"""


def test_the_deck_underfoot_is_never_seen_through_on_any_ship(gl_harness):
    """The owner's hotfix (23 December): "certain nearby elements are culled out while the view
    looks directly at them". A face that runs from before the eye to behind it is drawn, on every
    ship, whichever way the eye on deck looks down, from her quarterdeck and from the poop: nothing
    under the middle of the view lies more than a hand below the deck it stands on, and there is
    always something there."""
    from pathlib import Path

    from freesail.api.session import make_world
    from freesail.ui.server import ship_drawing

    ships = sorted((Path(__file__).parent.parent / "data" / "ships").glob("*.yaml"))
    ships = [s for s in ships if not s.name.startswith("boat-")]
    assert len(ships) > 15
    through = {}
    for ship in ships:
        graph = ship_drawing(make_world(7, str(ship)))
        for poop in (False, True):
            asked = {"graph": graph, "poop": poop, "sun": DAY_SUN, "above": 1.65}
            got = gl_harness.evaluate(UNDERFOOT, asked | {"rises": [-50, -65, -80]})
            # a deck falls away with its sheer: a third of a metre in the metre and a half looked at
            holes = [g for g in got if g[2] is None or g[2] < -0.34]
            if holes:
                through[f"{ship.stem}{' poop' if poop else ''}"] = (len(holes), holes[:3])
    assert not gl_harness.errors, gl_harness.errors
    assert not through, through
