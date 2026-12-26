"""Package 135, step 4 (docs/design/Plan-Package135-Steps.md, "Step 4: the guns' rounds and the
night signals"): the WebGL view's rounds and night signals in the page, as the pilot drew them,
from the state alone.

- **Each round from the state** (the lead's ruling 4): her rounds as the game serves them
  (`snap.rounds`), each at its moment within its tick, drawn on a page that opens after they were
  fired; a round's flash lights her and glows while it lives, a round yet to come draws none, and
  its smoke stands in the air; the plain view draws none of them, its own from the guns' counts as
  before.
- **A signal's guns are the game's:** a signal flying fires its guns in the game, and a fresh page
  draws their smoke from the state alone.
- **Her night signals as served** (`snap.night_signals`): their lanterns in their figure, a
  rocket's glows, a false fire's flash in its own colour and its smoke.
- **The testers' switches:** `&flash=0` no flashes, `&smoke=0` no smoke; where the WebGL draws
  them, the SVG's flash and plume are left out.

Skipped cleanly where Playwright, its browser, Pillow or WebGL2 is missing.
"""

from __future__ import annotations

import numpy as np
import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
PIL_Image = pytest.importorskip("PIL.Image", reason="Pillow decodes the pictures")

from test_pictures import LiveGame  # noqa: E402
from test_ship_gl import chromium, decode, held_game, open_page  # noqa: E402

from freesail.world.signals import Hoist, player_locker  # noqa: E402


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_game(tmp_path_factory):
    """test_ship_gl.py's game, served and held."""
    yield from held_game(tmp_path_factory.mktemp("ship-gl-rounds"))


FALSE_FIRE_COLOUR = [0.8, 0.88, 1.0]  # client/shipgl.js's

# every render's flashes, smoke and lamps, and the record it gave
WATCH = """() => {
  const G = window.ShipGL, real = G.render;
  window.__seen = [];
  G.render = function (c, sk, facing, heel, o) {
    const made = real.apply(this, arguments);
    window.__seen.push({
      flashes: (o.flashes || []).map(f => ({strength: f.strength, glowOnly: !!f.glowOnly,
                                            colour: f.colour || null})),
      smoke: o.smoke ? o.smoke.rounds.map(r => r.tick) : null,
      signalLamps: (o.signalLamps || []).length,
      lamps: made && made.light ? made.light.lamps.length : null,
      tick: window.FreeSailApp.state.snapshot.tick,
    });
    return made;
  };
}"""

# the view drawn with a snapshot planted over the served (its `with` merged into it), and read
# in the same task, before the browser composites it; the served snapshot drawn again after
PLANT = """(plants) => {
  const A = window.FreeSailApp, kept = A.state.snapshot, cv = document.getElementById('ship-gl');
  const out = plants.map(p => {
    const t = kept.tick;
    const snap = Object.assign({}, kept, {lights: 'none'});
    snap.rounds = (p.rounds || []).map(r => Object.assign({}, r, {tick: t + r.dt}));
    snap.night_signals = (p.signals || []).map((s, i) => ({key: 'k' + i, book: 'night',
      shown: s.shown, meaning: 'to tack', since: t + s.dt, breaks_out: t + s.dt}));
    if (p.gun === 'first') snap.rounds.forEach(r => { r.gun = kept.guns[0].id; });
    A.state.snapshot = snap;
    A.drawShip();
    const seen = window.__seen[window.__seen.length - 1];
    return Object.assign({url: cv.toDataURL('image/png')}, seen);
  });
  A.state.snapshot = kept;
  A.drawShip();
  return out;
}"""


def _guns(pg) -> list[dict]:
    return pg.evaluate("() => window.FreeSailApp.state.snapshot.guns")


def _changed(a: str, b: str) -> int:
    """The pixels of two pictures that differ by more than a few levels."""
    d = np.abs(decode(a)[..., :3] - decode(b)[..., :3]).max(axis=2)
    return int((d > 8).sum())


def test_a_round_is_drawn_from_the_state_alone_at_its_moment(gl_browser, gl_game):
    """A round served at the page's tick flashes and smokes on a page that never saw it fired; a
    round of the same tick at a later moment within it is yet to come and draws no flash; a round
    fired seconds ago draws its smoke and no flash; none served, none drawn. The flash and the
    smoke change her picture."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        pg.evaluate(WATCH)
        gun = _guns(pg)[0]["id"]
        now = {"gun": gun, "dt": 0, "moment": 0.0, "signal": False}
        later = {"gun": gun, "dt": 0, "moment": 0.6, "signal": False}
        before = {"gun": gun, "dt": -6, "moment": 0.0, "signal": False}
        got = pg.evaluate(
            PLANT, [{"rounds": []}, {"rounds": [now]}, {"rounds": [later]}, {"rounds": [before]}]
        )
        none, fired, yet, smoking = got
        assert none["flashes"] == [] and none["smoke"] is None
        assert len(fired["flashes"]) == 1 and fired["flashes"][0]["strength"] > 0
        assert not fired["flashes"][0]["glowOnly"] and len(fired["smoke"]) == 1
        assert yet["flashes"] == [] and yet["smoke"] == [none["tick"] + 0.6]
        assert smoking["flashes"] == [] and smoking["smoke"] == [none["tick"] - 6]
        assert _changed(none["url"], fired["url"]) > 50
        assert _changed(none["url"], smoking["url"]) > 50
        assert not pg.errors
    finally:
        pg.close()


def test_the_plain_view_draws_no_served_round(gl_browser, gl_game):
    """The plain view draws its rounds from the guns' counts between snapshots, as before: a round
    served with no count moved draws no flash or plume in it."""
    pg = open_page(gl_browser, gl_game, "?view=plain")
    try:
        got = pg.evaluate(
            """(gun) => {
              const A = window.FreeSailApp, kept = A.state.snapshot;
              const snap = Object.assign({}, kept, {tick: kept.tick + 1,
                rounds: [{gun: gun, tick: kept.tick + 1, moment: 0, signal: false}]});
              A.take(snap);
              const n = document.querySelectorAll('#ship-view .effects > *').length;
              A.take(Object.assign({}, kept, {tick: kept.tick + 2}));
              return n;
            }""",
            _guns(pg)[0]["id"],
        )
        assert got == 0
        assert not pg.errors
    finally:
        pg.close()


def test_her_night_signals_are_drawn_as_served(gl_browser, gl_game):
    """Her night signals as served, from their words on the game's clock: two lights abreast, two
    lanterns, lighting with hers; a rocket just let go, its glows and its trail, lighting nothing;
    a false fire burning, a flash in its own colour, and its smoke; a signal broken out with its
    lights yet to come, none."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        pg.evaluate(WATCH)
        got = pg.evaluate(
            PLANT,
            [
                {"signals": []},
                {"signals": [{"shown": "two lights abreast at the mizen peak", "dt": -5}]},
                {"signals": [{"shown": "a rocket", "dt": -1}]},
                {"signals": [{"shown": "a false fire", "dt": -9}]},
                {"signals": [{"shown": "four guns and two lights, one over the other", "dt": 0}]},
            ],
        )
        none, lights, rocket, fire, yet = got
        assert none["signalLamps"] == 0 and none["flashes"] == []
        assert lights["signalLamps"] == 2 and lights["lamps"] == none["lamps"] + 2
        assert rocket["flashes"] and all(f["glowOnly"] for f in rocket["flashes"])
        burning = [f for f in fire["flashes"] if f["colour"] == FALSE_FIRE_COLOUR]
        assert len(burning) == 1 and not burning[0]["glowOnly"]
        assert fire["smoke"] and len(fire["smoke"]) == 3  # let go every 4 s, 9 s burning
        assert yet["signalLamps"] == 0 and yet["flashes"] == [] and yet["smoke"] is None
        assert _changed(none["url"], rocket["url"]) > 20
        assert not pg.errors
    finally:
        pg.close()


@pytest.mark.parametrize(
    ("query", "flashes", "smoke"),
    [("", True, True), ("&flash=0", False, True), ("&smoke=0", True, False)],
)
def test_the_testers_switches_take_out_the_flashes_and_the_smoke(
    gl_browser, gl_game, query, flashes, smoke
):
    """`&flash=0` draws no flash, `&smoke=0` no smoke, each the other as before."""
    pg = open_page(gl_browser, gl_game, "?view=webgl" + query)
    try:
        pg.evaluate(WATCH)
        gun = _guns(pg)[0]["id"]
        (got,) = pg.evaluate(
            PLANT, [{"rounds": [{"gun": gun, "dt": 0, "moment": 0.0, "signal": False}]}]
        )
        assert bool(got["flashes"]) is flashes
        assert bool(got["smoke"]) is smoke
    finally:
        pg.close()


# a gun's count moved on between two snapshots, as the page takes them: the plain view's round,
# served beside it as the game serves a round (step 4); then the round itself waited for, frame by
# frame (the lead's nudge 291, page must 1: two animation frames were waited while the held page's
# clock still eased up to the round's tick, and the flash lives some 5 ms of real time, so a fast
# machine failed it 3 runs in 11): frame by frame until the SVG's flash and plume show where the
# switches are off, or the WebGL's own flash and smoke where they are on (the held page's clock
# eases on to the round's tick and stops there, the round at its first instant); and the frame
# after, which draws the same
FIRED = """async () => {
  const A = window.FreeSailApp, G = window.ShipGL, kept = A.state.snapshot;
  const n = cls => document.querySelectorAll('#ship-view .effects .effect.' + cls).length;
  const gl = {flash: 0, smoke: 0}, real = G.render;
  G.render = function (c, sk, facing, heel, o) {
    gl.flash = (o.flashes || []).length;
    gl.smoke = o.smoke ? o.smoke.rounds.length : 0;
    return real.apply(this, arguments);
  };
  const gun = kept.guns[0].id, tick = kept.tick + 2;
  const guns = kept.guns.map((g, i) => Object.assign({}, g, {fired: g.fired + (i ? 0 : 1)}));
  const round = {gun: gun, tick: tick, moment: 0.0, signal: false};
  A.take(Object.assign({}, kept, {tick: kept.tick + 1}));
  A.take(Object.assign({}, kept, {tick: tick, guns: guns, rounds: [round]}));
  const frame = () => new Promise(r => requestAnimationFrame(r));
  const t0 = performance.now();
  let met = false, svg = {flash: 0, plume: 0};
  while (!met && performance.now() - t0 < 15000) {
    await frame();
    svg = {flash: Math.max(svg.flash, n('flash')), plume: Math.max(svg.plume, n('plume'))};
    met = (svg.flash > 0 && svg.plume > 0) || (gl.flash > 0 && gl.smoke > 0);
  }
  await frame();
  svg = {flash: Math.max(svg.flash, n('flash')), plume: Math.max(svg.plume, n('plume'))};
  G.render = real;
  return {met: met, svg: {flash: Math.min(svg.flash, 1), plume: Math.min(svg.plume, 1)},
          gl: {flash: gl.flash > 0, smoke: gl.smoke > 0}};
}"""


@pytest.mark.parametrize(
    ("query", "svg", "gl"),
    [
        ("", {"flash": 0, "plume": 0}, {"flash": True, "smoke": True}),
        ("&flash=0&smoke=0", {"flash": 1, "plume": 1}, {"flash": False, "smoke": False}),
    ],
)
def test_the_svgs_flash_and_plume_are_left_out_where_the_webgl_draws_them(
    gl_browser, gl_game, query, svg, gl
):
    """In the fixed view the SVG under the canvas draws the action's layers: a round's flash and
    plume there are left out where the WebGL draws its own, and drawn with its switches off;
    each read once the round itself is drawn (above)."""
    pg = open_page(gl_browser, gl_game, "?view=webgl&orbit=0" + query)
    try:
        got = pg.evaluate(FIRED)
        assert got["met"], got
        assert got["svg"] == svg and got["gl"] == gl, got
        assert not pg.errors
    finally:
        pg.close()


def test_a_signals_guns_fired_by_the_game_are_drawn_on_a_fresh_page(gl_browser, tmp_path):
    """A night signal flying fires its two guns in the game (`world.signals.fire_signal_guns`),
    from her guns cast loose and empty (the lead's rule, nudge 288); a page opened after they
    were fired draws their smoke from the state alone, as rounds of a signal, at the ticks the
    game fired them."""
    game = LiveGame(tmp_path)
    try:
        game.driver.hold()
        with game.driver.lock:
            for g in game.world.ship.guns.values():
                g.cast_loose, g.loaded = True, None
            tick = game.world.clock.tick
            player_locker(game.world).flying.append(
                Hoist(
                    book="night",
                    meaning="to tack",
                    by="the ship",
                    since=tick,
                    breaks_out=tick + 1,
                    shown="two guns",
                )
            )
        game.driver.tick(8)
        served = game.driver.snapshot()["rounds"]
        assert [(r["tick"], r["signal"]) for r in served] == [(tick + 1, True), (tick + 6, True)]
        pg = open_page(gl_browser, game, "?view=webgl")
        try:
            pg.evaluate(WATCH)
            pg.evaluate("() => window.FreeSailApp.drawShip()")
            seen = pg.evaluate("() => window.__seen[window.__seen.length - 1]")
            assert sorted(seen["smoke"]) == [tick + 1, tick + 6]
            assert not pg.errors
        finally:
            pg.close()
    finally:
        game.close()
