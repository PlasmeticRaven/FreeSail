"""V79: the player's page, in the cabin and the galley, while she is cleared for action and her guns run out; the page's own errors. From a tree's root."""
import os,sys,tempfile
from pathlib import Path
sys.path[:0]=["tests","."]; os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
OUT=Path("/tmp/claude-0/s/189813301343/scratchpad/p79/o"); night=len(sys.argv)>1
F=Path("data/scenarios/zz-r.yaml"); F.write_text(f"""name: rooms
seed: 7
start: 1805-06-27T{"23" if night else "10"}:00
position: {{lat_deg: 49.0, lon_deg: -7.0}}
region: channel-west
nation: britain
ship: {{file: data/ships/frigate-36.yaml, heading_deg: 0}}
wind: {{from: N, knots: 6, gustiness: 0.0, variability: 0.0}}
ports: [falmouth]
ships:
  - {{id: f0, description: merchant brig, name: F0, nation: britain, position: "49.0000 N 6.9898 W", goal: "patrolling off the Wolf within 4 miles"}}
""")
try:
  with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":str(F)}); live=T.Live(port); d=port.driver; w=d.world; d.hold(); d.tick(61); errs=[]
    pg=b.new_page(viewport={"width":1280,"height":800}); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); pg.goto(live.url+"/?deck=1"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000); pg.wait_for_timeout(2500)
    def shot(n): pg.wait_for_timeout(2000); pg.locator("#ship-gl").screenshot(path=str(OUT/f"clr{'n' if night else ''}-{n}.png")); print(n,"|",pg.inner_text("#ship-caption"),"|",w.ship.extra.get("cleared"),flush=True)
    d.submit("go to the cabin"); d.tick(1); pg.evaluate("document.activeElement.blur()")
    for _ in range(8): pg.keyboard.press("[")
    shot("cabin-before"); d.submit("come on deck"); print(d.submit("clear for action").text[:60]); d.tick(1); d.submit("go to the cabin"); d.tick(1)
    for m in range(40):
        d.tick(60)
        if w.ship.extra.get("cleared"): break
    shot("cabin-cleared")
    d.submit("come on deck")
    for x in ("beat to quarters","cast loose the guns","load the guns","run out the guns"): d.submit(x); d.tick(240)
    d.submit("go to the cabin"); d.tick(1); shot("cabin-run-out"); d.submit("go to the galley"); d.tick(1); shot("galley-run-out"); d.submit("go to the gunroom"); d.tick(1); shot("gunroom")
    print("errors",errs); b.close(); live.close()
finally: F.unlink(missing_ok=True)
