"""V42: played at the page: go down into the launch, pull off, step the mast and set the lug, come alongside. What is on the page at each.
`boat.py OUT` from a tree's root."""
import os, sys, tempfile
from pathlib import Path
sys.path[:0] = ["tests", "."]
os.environ["FREESAIL_SETTINGS"] = str(Path(tempfile.mkdtemp()) / "none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
SEE = """() => ({shown: ['ship-gl','ship-caption','ship-orbit-words','btn-view-eye','btn-view-lock','btn-view-deck','ship-notice'].filter(i => !document.getElementById(i).hidden), svg: document.getElementById('ship-view').childElementCount, name: document.getElementById('ship-name').textContent, caption: document.getElementById('ship-caption').hidden ? '' : document.getElementById('ship-caption').textContent, drawnFor: window.FreeSailApp.state.ship && window.FreeSailApp.state.ship.name})"""
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, executable_path=T.chromium_path())
    for q in ("", "?view=plain"):
        port = T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario": "data/scenarios/tender.yaml"}); live = T.Live(port); w = port.driver.world
        pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(live.url + "/" + q); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship", timeout=60000); pg.wait_for_timeout(1200)
        n = [0]
        def look(tag):
            pg.wait_for_timeout(1500); n[0] += 1; print(f"{q or 'new'} | {tag} |", pg.evaluate(SEE), flush=True); pg.screenshot(path=str(out / f"{'plain' if q else 'new'}-{n[0]}.png"))
        def order(o, ticks=60):
            pg.fill("#command", o); pg.press("#command", "Enter"); pg.wait_for_timeout(700); port.driver.tick(ticks); pg.wait_for_timeout(500)
            print("   >", o, "|", [e.text[:110] for e in list(port.driver.world.log)[-3:]][-1])
        look("aboard")
        order("heave to", 300); order("go to the launch", 700); look("in the launch")
        if not q: print("   the deck's button, by its key and a drag:"); pg.keyboard.press("Escape"); pg.evaluate("document.activeElement.blur()"); pg.keyboard.press("]"); pg.mouse.move(700, 300); pg.mouse.down(); pg.mouse.move(760, 300); pg.mouse.up(); pg.set_viewport_size({"width": 1200, "height": 860}); look("turned, dragged and the window sized")
        pg.reload(); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.snapshot", timeout=60000); look("the page opened again in the boat")
        order("give way", 120); order("lie on your oars", 60); order("boat your oars", 60); order("step the mast", 200); order("set the lug", 120); look("under her lug")
        order("come alongside", 900); look("alongside")
        if not q and pg.is_visible("#btn-view-deck"): pg.click("#btn-view-deck"); look("from the deck"); order("heave to", 60); order("go to the launch", 700); look("in the launch, from the deck's view"); order("come alongside", 900); look("aboard again")
        print("errors", errs); pg.close(); live.close()
    b.close()
