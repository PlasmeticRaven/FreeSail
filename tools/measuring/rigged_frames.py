"""What a frame of the WebGL view costs with twelve ships drawn, with and without the standing
rigging (package 135, the frigate's trial; docs/design/Plan-Package135-Frigate.md): she and eleven
more frigates of her class about her, from 120 m to 1,400 m, seen from the orbit and from her deck,
all under working sail, lit, with their shadows.

    python3 tools/measuring/rigged_frames.py                 # the browser's own drawing
    python3 tools/measuring/rigged_frames.py --headed        # in a window, on the machine's card
    python3 tools/measuring/rigged_frames.py --ships 1 --frames 60

For each eye it says the time of a frame (the median of `--frames`, each drawn to its end before
the clock is read), how much of it is the page's own work (its lines, its maps' and its parts'
calls handed over, which no card helps with) and how much the drawing's after it, the meshes' time
when a snapshot is new, and what was drawn: bare (the switches
of the rigging and of the sky's light off), rigged, with the ratlines of the ships within 300 m
alone, open under her decks and at her ports, then with the sky's light in her own shadows, and
then with her bow wave, her wake and her wet side, as the view has it, from her great cabin too. It
opens no game and writes nothing.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
CLIENT = ROOT / "client"
SCRIPTS = (
    "units.js",
    "projection.js",
    "shipview.js",
    "rigging.js",
    "galleries.js",
    "rooms.js",
    "below.js",
    "inside.js",
    "water.js",
    "shipgl.js",
)
SIZE = (1280, 900)
FINE_M = 300.0  # client/scene.js's SHIPS_RATLINES_M
RANGES_M = (120, 180, 250, 320, 420, 540, 680, 820, 1000, 1200, 1400)

JS = r"""(a) => {
  const P = window.Projection, G = window.ShipGL, R = window.Rigging;
  const I = window.Inside, W = window.Water;
  const cv = document.getElementById('gl'), rad = Math.PI / 180, out = [];
  const plain = P.buildSkeleton(a.graph, a.snap);
  const graphs = a.ranges.map(() => JSON.parse(JSON.stringify(a.graph)));
  const median = l => l.slice().sort((p, q) => p - q)[Math.floor(l.length / 2)];
  for (const how of ['bare', 'rigged and open', 'and the sky\'s light', 'and the water']) {
    const rig = (g, fine) => how === 'bare' ? plain
      : I.opened(g, R.rigged(g, a.snap, plain, fine));
    let t = performance.now();
    const sk = rig(a.graph, true), mesh = G.meshOf(sk, {});
    const hers = performance.now() - t;
    t = performance.now();
    const others = a.ranges.map((m, i) => {
      const b = (i * 137 + 20) * rad, fine = m <= a.fine;
      const s = rig(graphs[i], fine);
      const at = [m * Math.cos(b), m * Math.sin(b), 0];
      return {skeleton: s, mesh: G.meshOf(s, {}), heel: 0.08, heading: i * 0.9, at};
    });
    const theirs = performance.now() - t;
    // from off her and from her deck; and, with all of it, from her great cabin looking aft
    const eyes = ['orbit', 'deck'].concat(how === 'and the water' && sk.rooms ? ['cabin'] : []);
    for (const eye of eyes) {
      const o = {mesh, others, light: a.sun, wind: 8, haze: 20000};
      o.skyLight = how === 'and the sky\'s light' || how === 'and the water';
      // eight knots, and straight on for the whole of her road as the game keeps it
      const ship = {heading: 0, heel: 0.06, speed_through_water: 4.1, leeway: 0.06};
      const road = [...Array(70).keys()].map(i => 5 * (i + 1)).map(s =>
        [s / 4.1, -s * Math.cos(0.06), -s * Math.sin(0.06), 4.1]);
      o.pxRatio = window.devicePixelRatio;
      if (eye === 'orbit') o.orbit = {tilt: 6 * rad, zoom: 0.9};
      else if (eye === 'deck')
        o.deck = {at: [-12, 0, 5.6], turn: 20 * rad, rise: 12 * rad, glass: 0};
      else o.deck = {at: window.Rooms.start(sk.rooms), turn: 180 * rad, rise: -6 * rad,
        fov: 64 * rad};
      const ms = [], own = [], px = new Uint8Array(4), gl = cv.getContext('webgl2');
      for (let i = 0; i < a.frames + 3; i++) {
        // the eye turned a little each frame; her shadows' map drawn anew, as in a seaway
        const t0 = performance.now();
        // the road and its maps drawn as the game's clock runs at sixty frames
        const now = {tick: 0, ship, wake: {run: 0, at: [0, 0], road}};
        if (how === 'and the water') o.water = W.about(a.graph, now, i / 60, null);
        G.render(cv, sk, (100 + i * 0.2) * rad, 0.06 + i * 1e-4, o);
        const t1 = performance.now();
        if (gl) gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
        if (i >= 3) { ms.push(performance.now() - t0); own.push(t1 - t0); }
      }
      const failed = String(G.failed(cv) || '');
      out.push({how, eye, ms: median(ms), own: median(own), hers, theirs, failed});
    }
  }
  const gl = cv.getContext('webgl2'), info = gl && gl.getExtension('WEBGL_debug_renderer_info');
  const card = info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : '';
  return {out, software: /swiftshader|software|llvmpipe|basic render|warp/i.test(card)};
}"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--ships", type=int, default=12, help="ships drawn, hers among them")
    ap.add_argument("--frames", type=int, default=30)
    ap.add_argument("--headed", action="store_true", help="a window, so that the card draws")
    ap.add_argument("--browser", default=None, help="the browser's program, where not the suite's")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    from test_pictures import chromium_path
    from test_ship_gl import DAY_SUN
    from test_ship_gl_depth import _sails_set

    pose = _sails_set("frigate-36.yaml", True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            headless=not a.headed, executable_path=a.browser or chromium_path()
        )
        page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]})
        page.set_content(
            f'<canvas id="gl" width="{SIZE[0]}" height="{SIZE[1]}" '
            f'style="width:{SIZE[0]}px;height:{SIZE[1]}px"></canvas>'
        )
        page.add_style_tag(path=str(CLIENT / "style.css"))
        for name in SCRIPTS:
            page.add_script_tag(path=str(CLIENT / name))
        ranges = list(RANGES_M[: max(0, min(a.ships - 1, len(RANGES_M)))])
        args = {**pose, "sun": DAY_SUN, "frames": a.frames, "ranges": ranges, "fine": FINE_M}
        got = page.evaluate(JS, args)
        browser.close()
    print(f"{len(ranges) + 1} ships, {SIZE[0]} by {SIZE[1]}, drawn by", end=" ")
    print("software" if got["software"] else "the machine's card")
    for r in got["out"]:
        print(
            f"{r['eye']:>6}, {r['how']:<20} {r['ms']:7.1f} ms a frame, "
            f"the page's own {r['own']:.1f}, the drawing's {r['ms'] - r['own']:.1f}; "
            f"meshes anew: hers {r['hers']:.0f} ms, the rest {r['theirs']:.0f} ms {r['failed']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
