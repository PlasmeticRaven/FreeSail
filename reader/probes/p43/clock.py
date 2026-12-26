"""V42: the game's own clock beside a page open on it: a real server process and a real browser, the same cores. Game seconds that passed
in so many real ones at a compression, the page plain, new, or none. `clock.py CORES COMPRESSION SECONDS`; run from a tree's root."""
import json, os, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
cores, comp, secs = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); qs = sys.argv[4:] or ["none", "?view=plain", ""]
os.sched_setaffinity(0, {int(c) for c in cores.split(",")})
tmp = Path(tempfile.mkdtemp()); env = dict(os.environ, PYTHONPATH=os.getcwd(), FREESAIL_SETTINGS=str(tmp / "s.yaml")); port = 8791
from playwright.sync_api import sync_playwright
sys.path.insert(0, "tests")
from test_harbour import chromium_path
for q in qs:
    srv = subprocess.Popen([sys.executable, "-m", "freesail.ui.server", "--scenario", "data/scenarios/encounter.yaml", "--port", str(port), "--time", str(comp), "--saves", str(tmp)], env=env, stdout=open(tmp / "log", "w"), stderr=subprocess.STDOUT)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True, executable_path=chromium_path()); pg = b.new_page(viewport={"width": 1280, "height": 900})
            for _ in range(200):
                try: urllib.request.urlopen(f"http://localhost:{port}/api/state", timeout=2); break
                except urllib.error.HTTPError: break
                except Exception: time.sleep(0.3)
            draws = "window.FreeSailApp && 0"
            pg.goto(f"http://localhost:{port}/{'' if q == 'none' else q}", timeout=60000)
            pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.snapshot", timeout=60000)
            pg.evaluate("""() => { window.__n = 0; window.__ms = 0; for (const [k, f] of [["ShipGL","meshOf"]]) { const o = window[k]; if (o && o[f]) { const was = o[f]; o[f] = function () { const t = performance.now(); try { return was.apply(this, arguments); } finally { window.__n++; window.__ms += performance.now() - t; } }; } } }""")
            gl = pg.evaluate("!document.getElementById('ship-gl').hidden"); tick = lambda: pg.evaluate("FreeSailApp.state.snapshot.tick")
            pg.evaluate("() => { const i = document.getElementById('command'); i.value = 'go'; i.form ? i.form.requestSubmit() : i.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', bubbles: true})); }")
            time.sleep(4); a, t0, n0 = tick(), time.time(), pg.evaluate("[window.__n, window.__ms]")
            if q == "none": pg.goto("about:blank"); time.sleep(secs); pg.goto(f"http://localhost:{port}/?view=plain"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.snapshot", timeout=60000); e, t1, n1 = tick(), time.time(), n0
            else: time.sleep(secs); e, t1, n1 = tick(), time.time(), pg.evaluate("[window.__n, window.__ms]")
            print(f"cores {cores} x{comp:g} page {q or 'as it opens'!r} new view {gl}: {e - a} game s in {t1 - t0:.1f} real, {(e - a) / (t1 - t0):.1f} a second of {comp:g}; drawings {n1[0]-n0[0]} ({(n1[0]-n0[0])/(t1-t0):.1f}/s, {(n1[1]-n0[1])/max(1,n1[0]-n0[0]):.0f} ms each)", flush=True); b.close()
    finally: srv.terminate(); srv.wait(10)
