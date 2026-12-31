"""The page keeps to the present (carried fault 256): however slow it is to draw, it draws the
newest snapshot the game has sent, and lets go those it has fallen behind.

It drew every snapshot in its turn, so a page slower than the game showed the past, further back
the longer the clock ran (with 0.7 s a drawing at sixty times, 14 game minutes after 37 s), and a
hold showed as late. Its line to the game is read in a worker now (`client/line.js`), apart from
the drawing, and the page takes in all that has come before it draws (`client/app.js`).

- **Slow drawing planted** in each view with the clock running: each picture is held to the
  snapshots sent before it was begun, by a share of the drawing planted; and a hold shows as soon.
- **What is said or shown once** is not lost with a snapshot let go: each log line in its order,
  a gun's flash, a point of her track for each, the coast carried by her run through each, and
  the sun eased on, not jumped.
- **A game that sends without a pause** to a page slow to take it in is drawn all the same.
- **The line lost and found:** what came before it closed is still taken in, and the page tries
  again until the game answers, though the worker's own file is not to be had meanwhile.

Skipped cleanly where Playwright or its browser is missing.
"""

from __future__ import annotations

import copy
import math
import threading
import time
from typing import Any

import pytest

pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from test_pictures import LiveGame  # noqa: E402
from test_ship_gl import chromium, held_game, open_page  # noqa: E402

# Each picture has all that was sent when it was begun, but for what was on its way that moment: so
# all that was sent this much of a drawing before it, whatever the machine's own speed.
ON_ITS_WAY = 0.5
RUN_S = 16.0

# Each drawing of the ship made `slow` ms longer, and kept: when it began, and the tick drawn.
SLOW = """([which, slow]) => {
  const V = window[which], real = V.render, app = window.FreeSailApp;
  window.__drawn = [];
  V.render = function () {
    const began = Date.now(), snap = app.state.snapshot;
    while (Date.now() - began < slow) {}
    const made = real.apply(this, arguments);
    window.__drawn.push([began, snap.tick, app.state.driver.running]);
    return made;
  };
}"""

# The page held at work for a time, and nothing of it answered meanwhile.
AT_WORK = """(ms) => { setTimeout(() => {
  const began = Date.now();
  while (Date.now() - began < ms) {}
}, 0); }"""


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_game(tmp_path_factory):
    """The browser game served and held."""
    yield from held_game(tmp_path_factory.mktemp("page-present"))


def lateness(sent: list[tuple[float, int]], drawn: list[list[Any]]) -> list[float]:
    """Of each drawing, how long before it began the page had first been sent a newer snapshot than
    the one drawn, ms; 0 where it had been sent none."""
    return [max([0.0, *(began - t for t, n in sent if n > tick)]) for began, tick, _ in drawn]


@pytest.mark.parametrize(
    ("query", "which", "slow_ms"),
    [
        ("?view=webgl", "ShipGL", 700),
        ("?view=webgl", "ShipGL", 1200),
        ("?view=plain", "ShipView", 1500),
    ],
    ids=["webgl", "webgl slower", "plain"],
)
def test_a_page_slow_to_draw_keeps_to_the_present(gl_browser, gl_game, query, which, slow_ms):
    """At sixty times, each picture is of the newest moment sent when it was begun, to the end of
    the run as at its start; and a hold is shown as soon."""
    d = gl_game.driver
    sent: list[tuple[float, int]] = []

    def note(m: dict[str, Any]) -> None:
        if m["type"] == "snapshot":
            sent.append((time.time() * 1000, m["snapshot"]["tick"]))

    pg = open_page(gl_browser, gl_game, query)
    d.add_listener(note)
    try:
        d.set_compression(60)
        pg.evaluate(SLOW, [which, slow_ms])
        d.go()
        time.sleep(RUN_S)
        d.hold()
        held_at, held = sent[-1]
        pg.wait_for_function("() => !window.FreeSailApp.state.driver.running", polling=100)
        time.sleep(3 * slow_ms / 1000)
        drawn = pg.evaluate("window.__drawn")
        assert not pg.errors, pg.errors
    finally:
        d.hold()
        d.remove_listener(note)
        pg.close()
    drawn.sort()
    ran = [x for x in drawn if x[0] <= held_at]
    assert len({n for _, n in sent}) >= 6 and len(ran) >= 6, (len(sent), len(ran))
    late = [round(x) for x in lateness(sent, ran)]
    assert max(late) <= ON_ITS_WAY * slow_ms, late
    # the hold: shown by the first drawing begun once it had come, begun as soon as the one in hand
    # had ended, and by every one after it. There may be none late: a page that has drawn the held
    # moment has nothing more to draw
    shown = [x[0] - held_at for x in drawn if x[1] == held and not x[2]]
    assert shown and shown[0] <= (1 + ON_ITS_WAY) * slow_ms, (held, held_at, drawn[-3:])
    after = [x for x in drawn if x[0] > held_at + ON_ITS_WAY * slow_ms]
    assert all(n == held and not running for _, n, running in after), (held, after)


def come_together(pg, game, messages: list[dict[str, Any]]) -> None:
    """`messages` sent while the page is at work, so that they are taken in as one."""
    pg.evaluate(AT_WORK, 1500)
    time.sleep(0.2)
    for m in messages:
        game.driver._emit(m)


def line_of_the_log(game, text: str) -> dict[str, Any]:
    """A line of the game's log as the page is served it, with these words in it."""
    last = [e for e in game.driver.shown_log() if e["kind"] != "log.rollup"][-1]
    return {"type": "event", "event": {**last, "severity": "routine", "text": text}}


def later(snap: dict[str, Any], ticks: int) -> dict[str, Any]:
    """The game's snapshot `ticks` on, all else the same."""
    s = copy.deepcopy(snap)
    s["tick"] += ticks
    return s


def test_what_is_said_or_shown_once_is_not_lost_with_a_snapshot_let_go(gl_browser, gl_game):
    """Five snapshots with a log line before each come while the page is at work, a gun fired in
    the second: the last alone is drawn, with the gun's flash; every line is in the log in its
    order, and every snapshot has its point on her track."""
    base = gl_game.driver.snapshot()
    base["reckoning"] = None  # the plane's chart, which keeps her track itself, point by point
    pg = open_page(gl_browser, gl_game, "?view=plain")
    try:
        pg.evaluate(SLOW, ["ShipView", 0])
        pg.evaluate("""() => { const M = window.SeaMap.prototype, real = M.draw;
          M.draw = function () { window.__map = this; return real.apply(this, arguments); }; }""")
        gl_game.driver._emit({"type": "snapshot", "snapshot": base})
        pg.wait_for_function("() => !!window.__map", polling=50)
        assert not pg.query_selector_all("#ship-view .flash")
        messages: list[dict[str, Any]] = []
        for i in range(1, 6):
            messages.append(line_of_the_log(gl_game, f"word {i} of five"))
            s = later(base, i)
            s["guns"][0]["fired"] += int(i >= 2)
            messages.append({"type": "snapshot", "snapshot": s})
        come_together(pg, gl_game, messages)
        last = base["tick"] + 5
        pg.wait_for_function("(k) => window.FreeSailApp.state.snapshot.tick === k", arg=last)
        pg.wait_for_function("() => document.querySelectorAll('#ship-view .flash').length > 0")
        ticks = {t for _, t, _ in pg.evaluate("window.__drawn")} - {base["tick"]}
        lines = pg.eval_on_selector_all("#log-list > *", "els => els.map(e => e.textContent)")
        track = [p["tick"] for p in pg.evaluate("window.__map.track")]
        assert not pg.errors, pg.errors
    finally:
        pg.close()
    assert ticks == {last}, "the four before it were to be let go"
    said = [i for x in lines for i in range(1, 6) if f"word {i} of five" in x]
    assert said == [1, 2, 3, 4, 5]
    assert track == [base["tick"] + i for i in range(1, 6)]


def test_the_sun_is_eased_across_the_minutes_let_go_and_not_jumped(gl_browser, gl_game):
    """Three minutes' suns come together, each five degrees on: the first picture after them has
    the sun where it was drawn, and it goes on to the last served."""
    base = gl_game.driver.snapshot()
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        pg.evaluate("""() => { const G = window.ShipGL, real = G.render; window.__suns = [];
          G.render = function (c, k, f, h, o) {
            window.__suns.push([window.FreeSailApp.state.snapshot.tick, o.light]);
            return real.apply(this, arguments); }; }""")
        served = []
        for i in range(1, 4):
            s = later(base, 60 * i)
            s["sun"]["bearing_deg"] += 5 * i
            served.append({"type": "snapshot", "snapshot": s})
        gl_game.driver._emit({"type": "snapshot", "snapshot": base})
        pg.wait_for_function("() => window.__suns.length > 0", polling=50)
        come_together(pg, gl_game, served)
        last = base["tick"] + 180
        pg.wait_for_function("(k) => window.__suns.some(s => s[0] === k)", arg=last, polling=50)
        suns = pg.evaluate("window.__suns")
        assert not pg.errors, pg.errors
    finally:
        pg.close()
    turned = [math.degrees(math.atan2(v[1], v[0])) for _, v in suns]
    before = [a for (t, _), a in zip(suns, turned, strict=True) if t == base["tick"]][-1]
    first = next(a for (t, _), a in zip(suns, turned, strict=True) if t == last)
    assert {t for t, _ in suns} == {base["tick"], last}
    assert abs((first - before + 180) % 360 - 180) < 1.0, (before, first)


def test_the_coast_is_carried_by_her_run_through_each_snapshot_let_go(gl_browser, gl_game):
    """She runs ten seconds north, ten east and ten south at 6 knots, in three snapshots that come
    together: the coast is where it was but for the ten seconds east, not half a minute south."""
    base = gl_game.driver.snapshot()
    base["ship"].update(heading=0.0, leeway=0.0, speed_through_water=6.0, held=False)
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        pg.wait_for_function("() => !!window.FreeSailApp.coastDrawn()", polling=50)
        gl_game.driver._emit({"type": "snapshot", "snapshot": base})
        time.sleep(1.0)
        was = pg.evaluate("window.FreeSailApp.coastDrawn()")
        turns = []
        for i, heading in enumerate((0.0, math.pi / 2, math.pi), start=1):
            s = later(base, 10 * i)
            s["ship"]["heading"] = heading
            turns.append({"type": "snapshot", "snapshot": s})
        come_together(pg, gl_game, turns)
        last = base["tick"] + 30
        pg.wait_for_function("(k) => window.FreeSailApp.state.snapshot.tick === k", arg=last)
        now = pg.evaluate("window.FreeSailApp.coastDrawn()")
        assert not pg.errors, pg.errors
    finally:
        pg.close()
    assert now["tick"] == was["tick"] and was["at"] == pytest.approx([0, 0], abs=1e-6)
    # she heads south, so what lies ten seconds' run to the west of her is on her starboard side
    assert now["at"] == pytest.approx([0, 10 * 6 * 1852 / 3600], abs=0.01)


def test_a_game_that_sends_without_a_pause_is_drawn_all_the_same(gl_browser, gl_game):
    """Snapshots sent for three seconds, each before the page has taken in the last, so that its
    line never has none: it is drawn while they come, and not only when they end."""
    base = gl_game.driver.snapshot()
    pg = open_page(gl_browser, gl_game, "?view=plain")
    over = threading.Event()

    def stream() -> None:
        for i in range(1, 100_000):
            if over.is_set():
                return
            gl_game.driver._emit(
                {"type": "snapshot", "snapshot": {**base, "tick": base["tick"] + i}}
            )
            time.sleep(0.015)

    sender = threading.Thread(target=stream, daemon=True)
    try:
        pg.evaluate(SLOW, ["ShipView", 0])
        pg.evaluate("""() => { const M = window.SeaMap.prototype, real = M.record;
          M.record = function () { const began = Date.now(); while (Date.now() - began < 20) {}
            return real.apply(this, arguments); }; }""")
        sender.start()
        time.sleep(3.0)
        drawn = pg.evaluate("window.__drawn.map(d => d[1])")
        assert not pg.errors, pg.errors
    finally:
        over.set()
        sender.join()
        pg.close()
    assert len(set(drawn)) >= 3, drawn


def test_a_line_lost_gives_what_it_held_and_is_found_again(gl_browser, tmp_path):
    """The game goes down while the page is at work, with three lines just sent: they are in the
    log, the page says it is disconnected and, once the game is back at its address, connects."""
    import uvicorn

    game = LiveGame(tmp_path)
    try:
        game.driver.hold()
        pg = open_page(gl_browser, game, "?view=plain")
        come_together(pg, game, [line_of_the_log(game, f"last word {i}") for i in range(3)])
        time.sleep(0.3)
        game.close()
        pg.wait_for_function(
            "() => document.getElementById('status').textContent.startsWith('disconnected')",
            polling=50,
        )
        lines = " ".join(
            pg.eval_on_selector_all("#log-list > *", "els => els.map(e => e.textContent)")
        )
        assert all(f"last word {i}" in lines for i in range(3)), lines[-300:]
        # long enough for the page to try with the game down, and its worker's file not to be had
        time.sleep(3.0)
        config = uvicorn.Config(game.app, host="127.0.0.1", port=game.port, log_level="warning")
        game.server = uvicorn.Server(config)
        game.thread = threading.Thread(target=game.server.run, daemon=True)
        game.thread.start()
        pg.wait_for_function(
            "() => document.getElementById('status').textContent === 'connected'", polling=50
        )
        tick = game.driver.snapshot()["tick"] + 60
        game.driver.tick(60)
        pg.wait_for_function("(k) => window.FreeSailApp.state.snapshot.tick === k", arg=tick)
        assert not pg.errors, pg.errors
        pg.close()
    finally:
        game.close()
