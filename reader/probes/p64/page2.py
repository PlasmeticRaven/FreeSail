"""V63: the page with the player in a boat caught out by the sea: told, swamped, the view after. OUT [deck] from a tree's root."""
import os,sys,json,tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
Path("data/scenarios/zz-view.yaml").write_text("""name: reader's sea
seed: 7
start: 1805-06-12T10:00
position: {lat_deg: 49.3, lon_deg: -5.9}
region: channel-west
nation: britain
ship: {file: data/ships/cutter.yaml, heading_deg: 0}
wind: {from: W, knots: 24, gustiness: 0.0, variability: 0.0}
ports: [falmouth]
weather: {sea: true}
""")
INFO="""() => { const S=FreeSailApp.state, n=S.snapshot; return {cap:document.getElementById('ship-caption').textContent, title:document.getElementById('ship-name').textContent, sea:(n.seaway||{}).sea_m, oars:!!n.oars, boats:n.boats, ships:(n.ships||[]).map(x=>[x.key,Math.round(x.range_m)]), followed:n.followed, said:(document.body.innerText.match(/[^\\n]*(more sea than|swamped)[^\\n]*/g)||[]).slice(-4)}}"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/zz-view.yaml"}); live=T.Live(port); d=port.driver; w=d.world; own=w.own
    errs=[]; pg=b.new_page(viewport={"width":1300,"height":850}); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000)
    def shot(n):
        pg.wait_for_timeout(2500); i=pg.evaluate(INFO); print(n,w.clock.tick,json.dumps(i)[:1100],"errs",errs,flush=True); pg.screenshot(path=f"{OUT}/{n}.png")
    d.tick(5); print(w.submit("go to the boat").text[:80]); boat=w.own; d.tick(30)
    shot("1-in"); print("deck button",pg.evaluate("document.getElementById('btn-view-deck').offsetParent!==null"))
    if "deck" in sys.argv: pg.click("#btn-view-deck",timeout=5000); shot("1-deck")

    for _ in range(120):
        d.tick(60)
        if any(e.kind=="boat.sea" for e in boat.log): break
    shot("2-told"); d.tick(540); d.tick(600); shot("4-lost")
    for k in range(13):
        d.tick(10); q=pg.wait_for_timeout(300); print("  +",10*(k+1),[(x["key"],round(x["range_m"])) for x in pg.evaluate("(FreeSailApp.state.snapshot.ships||[])")])
    t=pg.evaluate("document.body.innerText").split("\\n"); i=[n for n,l in enumerate(t) if "swamped" in l]; print("PAGE:",*t[max(0,i[0]-4):i[-1]+14],sep="\\n   ")
    print("SHIP LOG:",*[(e.tick,e.kind,str(e.severity),e.text[:160]) for e in own.log if e.tick>=2600],sep="\\n   ")
    print("who",own.people.captain.name,[ (p.name,p.dead,p.where) for p in own.people.people][:4]); print("own",w.own.ship.name,w.own.people.captain.name); pg.close(); b.close(); live.close()
Path("data/scenarios/zz-view.yaml").unlink()
