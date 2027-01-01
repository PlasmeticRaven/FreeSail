"""V64: `follow` through the squadron, the clock held, orders typed in the page's own box: into the launch and back, twice, from the orbit and from the deck; what is on the canvas beside what the page says; the eye. OUT [deck] [wait ms] from a tree's root."""
import os,sys,json,tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); deck="deck" in sys.argv; slow="slow" in sys.argv
SCENE=os.environ.get("SCENE","data/scenarios/zz-view.yaml")
Path("data/scenarios/zz-view.yaml").write_text("""name: reader's boats
seed: 7
start: 1805-06-12T10:00
position: {lat_deg: 49.6, lon_deg: -5.2}
region: channel-west
nation: britain
ship: {file: data/ships/frigate-36.yaml, heading_deg: 0}
wind: {from: W, knots: 9, gustiness: 0.0, variability: 0.0}
ports: [falmouth]
""")
CAN="""() => { const S=FreeSailApp.state,c=document.getElementById('ship-gl').__shipgl; if(!S.ship||!c||!c.last) return null; const L=sk=>{const xs=sk.figures.filter(f=>f.kind==='hull').flatMap(f=>f.pts).map(p=>p[0]);return +(Math.max(...xs)-Math.min(...xs)).toFixed(1)}; const o=c.last, e=o.eye||o.cam||(o.opts&&(o.opts.eye||o.opts.cam));
 return {drawn:L(o.skeleton),hers:L(Projection.buildSkeleton(S.ship,S.snapshot)),title:document.getElementById('ship-name').textContent,cap:document.getElementById('ship-caption').textContent,tick:S.snapshot.tick,stand:S.snapshot.stand,keys:Object.keys(o).join(' ')}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":SCENE}); live=T.Live(port); d=port.driver; w=d.world; own=w.own
    d.hold(); d.tick(5); d.tick(60)
    errs=[]; pg=b.new_page(viewport={"width":1300,"height":850}); pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
    if slow: pg.route("**/api/ship*",lambda r:(pg.wait_for_timeout(0),r.continue_()))
    pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000); pg.wait_for_timeout(2500)
    first=True
    def say(x):
        pg.fill("input[placeholder*='an order']",x); pg.keyboard.press("Enter")
    def look(n,ms=1500):
        global first
        pg.wait_for_timeout(ms); i=pg.evaluate(CAN); keys=i.pop("keys"); 
        if first: print("  (held in last:",keys,")"); first=False
        print(f"{n:26s}","OK " if i["drawn"]==i["hers"] else "WRONG",json.dumps(i),"own",w.own.ship.name,"errs",errs,flush=True); pg.locator("#ship-gl").screenshot(path=f"{OUT}/{n}.png")
    if deck: pg.click("#btn-view-deck")
    look("0-ship"); d.follow_on=True
    for x in ("Nimble","Sparrow","Medusa","Amazon","Sparrow","Nimble"): print("  ",d.submit(f"follow the {x}").text[:70]); look("follow-"+x)
    for x in ("Medusa","Nimble","Sparrow"): d.submit(f"follow the {x}"); pg.wait_for_timeout(20)
    look("quick-to-Sparrow"); d.tick(60); look("a-minute-on"); d.submit("follow the Amazon"); look("home"); pg.close(); b.close(); live.close()
Path("data/scenarios/zz-view.yaml").unlink(missing_ok=True)
