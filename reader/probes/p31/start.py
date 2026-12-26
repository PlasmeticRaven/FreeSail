"""V33: the start's form under settings that say always, put back to "as the scenario says"."""
import sys, tempfile
from pathlib import Path
sys.path[:0] = ["tests", "."]
import test_harbour as T
from freesail.world import crews as K
from playwright.sync_api import sync_playwright
port = T.Port(Path(tempfile.mkdtemp(prefix="v33s-")), {"game": {"crewed": {"cap": None, "range_nm": None, "stationed": "always"}}})
live = T.Live(port); pw = sync_playwright().start(); b = pw.chromium.launch(headless=True, executable_path=T.chromium_path())
pg = b.new_page(viewport={"width": 1280, "height": 1000})
try:
    pg.goto(live.url + "/harbour"); pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60000)
    pg.click("nav.tabs button[data-tab=game]")
    pg.select_option("#s-scenario", "data/scenarios/smack-falmouth.yaml")
    pg.click("#s-more > summary"); st = "#s-crewed-stationed"
    print("filled from the settings:", pg.input_value(st)); pg.select_option(st, "")
    print("chosen now:", pg.eval_on_selector(st, "e=>e.selectedOptions[0].textContent"))
    pg.locator(st).scroll_into_view_if_needed(); pg.screenshot(path=sys.argv[1] + "/start.png")
    pg.click("#btn-start")
    for _ in range(100):
        pg.wait_for_timeout(500)
        if port.harbour.started: break
    print("the scenario's own word: none; the game has always:", K.stationed_always(port.driver.world), port.driver.world.scenario.crewed)
finally:
    b.close(); pw.stop(); live.close()
