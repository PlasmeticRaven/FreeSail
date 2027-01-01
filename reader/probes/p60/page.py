"""V56: the answer's light in the page's picture of a ship within a mile, before, with it up, and after. OUT SCENARIO"""
import os,sys,json,tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
from freesail.world import signals as S
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":sys.argv[2]}); live=T.Live(port); d=port.driver; w=d.world
    errs=[]; pg=b.new_page(viewport={"width":1300,"height":850}); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000)
    def shot(n):
        pg.wait_for_timeout(2500); s=pg.evaluate("FreeSailApp.state.snapshot"); print(n,w.clock.tick,[(x["range_m"],x.get("bearing_deg"),x["snap"].get("night_signals"),x["snap"].get("lights")) for x in s.get("ships") or []],"errs",errs,flush=True); pg.screenshot(path=f"{sys.argv[1]}/{n}.png")
    d.tick(60); pg.click("text=from the deck"); pg.wait_for_timeout(800)
    box=pg.evaluate("(()=>{const c=[...document.querySelectorAll('canvas')].map(c=>c.getBoundingClientRect()).sort((a,b)=>b.width*b.height-a.width*a.height)[0];return [c.x,c.y,c.width,c.height]})()")
    for k in range(int(sys.argv[3]) if len(sys.argv)>3 else 0):
        pg.keyboard.press("Escape"); pg.mouse.click(box[0]+box[2]/2,box[1]+5); pg.keyboard.press("]"); pg.wait_for_timeout(250)
        if k%4==3: pg.screenshot(path=f"{sys.argv[1]}/turn{k}.png",clip={"x":box[0],"y":box[1],"width":box[2],"height":box[3]})
    shot("before"); w.submit("make the signal to tack")
    for _ in range(40):
        d.tick(20)
        if any(h.book=="answer" for h in S.vessel_locker(w.vessels.find("Raven")).flying_now(int(w.clock.tick))): break
    d.tick(5); shot("answer"); d.tick(900); shot("after"); pg.close(); b.close(); live.close()
