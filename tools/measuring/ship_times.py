"""What one ship costs to draw in the WebGL view: the time of a frame, and of a model's picture
(package 135, the two-deckers; docs/design/Show-Package135-TwoDeckers.md). Measured by software
where the browser has no card, which is the condition set for the ships of the line.

    python3 tools/measuring/ship_times.py                              # the 74, the 64, the frigate
    python3 tools/measuring/ship_times.py seventy-four --frames 20
    python3 tools/measuring/ship_times.py seventy-four --no-pictures

Each ship is alone in the sea under working sail, lit, with her shadows, as her own file has her
drawn: first without the sky's light in her shadows and without the water she stirs, then with both,
as the game draws her. For each eye it says the time of a frame (the median, and the least and the
most, of `--frames`, each drawn to its end before the clock is read) and how much of it is the
page's own work. Then the time of a model's picture by the clock, from the asking to the picture in
hand: the first, for which the painter starts its browser, and the longest of those after it. Run it
alone: another program on the same cores is read as her cost. It opens no game of anybody's and
writes nothing.
"""

from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools" / "measuring")]
from rigged_frames import CLIENT, SCRIPTS  # noqa: E402

SIZE = (1280, 900)
SHIPS = ("seventy-four", "sixty-four", "frigate-36")

JS = r"""(a) => {
  const P = window.Projection, G = window.ShipGL, I = window.Inside, W = window.Water;
  const cv = document.getElementById('gl'), rad = Math.PI / 180, out = [];
  const sorted = l => l.slice().sort((p, q) => p - q);
  const mid = l => sorted(l)[Math.floor(l.length / 2)];
  let t = performance.now();
  const plain = P.buildSkeleton(a.graph, a.snap);
  const sk = I.opened(a.graph, window.Rigging.rigged(a.graph, a.snap, plain, true));
  const mesh = G.meshOf(sk, {}), made = performance.now() - t;
  const decks = a.graph.hull.profile.decks_m, high = decks.quarterdeck || decks.upper;
  const at = x => { let i = 1; while (i < high.length - 1 && high[i][0] < x) i++;
    const p = high[i - 1], q = high[i];
    return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]); };
  const stand = (high[0][0] + high[high.length - 1][0]) / 2;
  const eyes = ['orbit', 'far', 'deck'].concat(sk.rooms ? ['cabin'] : []);
  const has = key => sk[key] === undefined ? !!sk.opened : !!sk[key];
  const views = [].concat(...[false, true].map(full => eyes.map(eye => [full, eye])));
  const ship = {heading: 0, heel: 0.06, speed_through_water: 4.1, leeway: 0.06};
  const road = [...Array(70).keys()].map(i => 5 * (i + 1)).map(s =>
    [s / 4.1, -s * Math.cos(0.06), -s * Math.sin(0.06), 4.1]);
  for (const [full, eye] of views) {
    const o = {mesh, others: [], light: a.sun, wind: 8, haze: 20000, skyLight: full && has('lit'),
      pxRatio: window.devicePixelRatio};
    if (eye === 'orbit') o.orbit = {tilt: 6 * rad, zoom: 0.9};
    else if (eye === 'far') o.orbit = {tilt: 6 * rad, zoom: 0.3};
    else if (eye === 'deck')
      o.deck = {at: [stand, 0, at(stand) + 1.65], turn: 20 * rad, rise: 4 * rad, glass: 0};
    else o.deck = {at: window.Rooms.start(sk.rooms), turn: 180 * rad, rise: -6 * rad,
      fov: 64 * rad};
    const ms = [], own = [], px = new Uint8Array(4), gl = cv.getContext('webgl2');
    for (let i = 0; i < a.frames + 3; i++) {
      // the eye turned a little each frame, her shadows' map drawn anew, as in a seaway
      const t0 = performance.now(), now = {tick: 0, ship, wake: {run: 0, at: [0, 0], road}};
      if (full && has('stirs')) o.water = W.about(a.graph, now, i / 60, null);
      G.render(cv, sk, (100 + i * 0.2) * rad, 0.06 + i * 1e-4, o);
      const t1 = performance.now();
      if (gl) gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
      if (i >= 3) { ms.push(performance.now() - t0); own.push(t1 - t0); }
    }
    const all = sorted(ms);
    out.push({eye, full, ms: mid(ms), least: all[0], most: all[all.length - 1], own: mid(own),
      failed: String(G.failed(cv) || '')});
  }
  const gl = cv.getContext('webgl2'), info = gl && gl.getExtension('WEBGL_debug_renderer_info');
  const card = info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : '';
  return {out, made, opened: !!sk.opened, figures: sk.figures.length,
    software: /swiftshader|software|llvmpipe|basic render|warp/i.test(card)};
}"""


def frames(pw, name: str, count: int) -> None:
    from test_pictures import chromium_path
    from test_ship_gl import DAY_SUN
    from test_ship_gl_depth import _sails_set

    browser = pw.chromium.launch(executable_path=chromium_path())
    page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]})
    page.set_content(
        f'<canvas id="gl" width="{SIZE[0]}" height="{SIZE[1]}" '
        f'style="width:{SIZE[0]}px;height:{SIZE[1]}px"></canvas>'
    )
    page.add_style_tag(path=str(CLIENT / "style.css"))
    for script in SCRIPTS:
        page.add_script_tag(path=str(CLIENT / script))
    got = page.evaluate(JS, {**_sails_set(f"{name}.yaml", True), "sun": DAY_SUN, "frames": count})
    browser.close()
    how = "software" if got["software"] else "the machine's card"
    print(
        f"{name}: {SIZE[0]} by {SIZE[1]}, by {how}; {got['figures']} figures, made in "
        f"{got['made']:.0f} ms; {'open under her decks' if got['opened'] else 'the plain hull'}"
    )
    for r in got["out"]:
        how = "her light and water" if r["full"] else "neither"
        print(
            f"  {how:>19}, {r['eye']:>5} {r['ms']:7.0f} ms a frame "
            f"({r['least']:.0f} to {r['most']:.0f}), the page's own {r['own']:.0f} {r['failed']}",
            flush=True,
        )


def pictures(name: str) -> None:
    """A model's picture of her off Cartagena at noon, from off her and from her deck."""
    from freesail import units
    from freesail.agents.pictures import SHIP, Seat
    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    from freesail.ui.painter import ORBIT, Painter

    sc = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=8.0,
        gustiness=0.0,
        variability=0.0,
        region="mediterranean-west",
        position={"lat_deg": 37.530, "lon_deg": -0.985},
        start_time=datetime(1805, 6, 14, 12, 0),
        ship_heading_deg=90.0,
    )
    w = make_world(7, str(ROOT / "data" / "ships" / f"{name}.yaml"), sc)
    w.run(60)
    seat = Seat(None, str(getattr(w.own, "id", "own")), "captain")
    painter = Painter(gl=True, orbit=ORBIT, wait_s=120.0)
    try:
        for words, aim in (("from off her", None), ("from her deck", {"deck": True})):
            took, drawn = [], []
            for facing in ("0", "90", "135", "270"):
                t0 = time.monotonic()
                args = (w, seat, SHIP, facing, units.time_stamp(w.clock.ship_time), "")
                pic = painter.paint_for(*args, aim) if aim else painter.paint_for(*args)
                took.append(time.monotonic() - t0)
                if isinstance(pic, str):
                    print(f"  a model's picture {words}: none: {pic}")
                    break
                gl = (painter.record(pic.id) or {}).get("gl") or {}
                drawn.append(float(gl.get("total_ms") or 0.0))
            else:
                print(
                    f"  a model's picture {words}: the first {took[0]:.1f} s, the longest after it "
                    f"{max(took[1:]):.1f} s; in the page {', '.join(f'{d:.0f}' for d in drawn)} ms",
                    flush=True,
                )
    finally:
        painter.close()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("ships", nargs="*", default=list(SHIPS), help="files of data/ships")
    ap.add_argument("--frames", type=int, default=15)
    ap.add_argument("--no-pictures", action="store_true")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        for name in a.ships:
            frames(pw, name, a.frames)
    for name in [] if a.no_pictures else a.ships:
        print(name)
        pictures(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
