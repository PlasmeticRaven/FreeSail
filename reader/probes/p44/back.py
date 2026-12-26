"""V42: down into the launch and straight back aboard, from the outside view and from the deck's. `back.py OUT [query]` from a tree's root."""
import os, sys, tempfile
from pathlib import Path
sys.path[:0] = ["tests", "."]
os.environ["FREESAIL_SETTINGS"] = str(Path(tempfile.mkdtemp()) / "none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
out = Path(sys.argv[1]); out.mkdir(exist_ok=True); q = sys.argv[2] if len(sys.argv) > 2 else ""
SEE = """() => ({shown: ['ship-gl','ship-caption','ship-orbit-words','btn-view-eye','btn-view-lock','btn-view-deck','ship-notice'].filter(i => { const e = document.getElementById(i); return e && !e.hidden; }), svg: document.getElementById('ship-view').childElementCount, name: document.getElementById('ship-name').textContent, caption: document.getElementById('ship-caption').textContent, drawnFor: window.FreeSailApp.state.ship && window.FreeSailApp.state.ship.name})"""
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, executable_path=T.chromium_path())
    port = T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario": "data/scenarios/tender.yaml"}); live = T.Live(port)
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(live.url + "/" + q); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship", timeout=60000); pg.wait_for_timeout(1000)
    n = [0]
    def look(tag):
        pg.wait_for_timeout(1500); n[0] += 1; print(tag, "|", pg.evaluate(SEE), flush=True); pg.screenshot(path=str(out / f"back{'-plain' if q else ''}-{n[0]}.png"))
    def order(o, ticks):
        k = len(list(port.driver.world.log)); pg.fill("#command", o); pg.press("#command", "Enter"); pg.wait_for_timeout(700); port.driver.tick(ticks); pg.wait_for_timeout(500)
        print("   >", o, "|", [e.text[:130] for e in list(port.driver.world.log)[k:]][:7], flush=True)
    order("heave to", 200)
    for r in range(2):
        look("aboard"); order("go to the launch", 30); look("in the launch")
        order("come alongside", 200); look("after coming alongside"); order("go aboard", 60); look("after going aboard")
        if pg.is_visible("#btn-view-deck"): pg.click("#btn-view-deck")
        elif r == 0: break
    print("errors", errs); b.close(); live.close()
