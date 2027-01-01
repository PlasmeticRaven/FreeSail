"""V58: the view in the launch: under oars, her lug, rolling, a gun of her ship's, orbit and deck; hoisted in while the view is in her; the ship's own boat beside her. OUT"""
import os,sys,json,tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
OUT=sys.argv[1]
SC="""name: reader's boats
seed: 7
start: 1805-06-12T10:00
position: {lat_deg: 49.6, lon_deg: -5.2}
region: channel-west
nation: britain
ship: {file: data/ships/frigate-36.yaml, heading_deg: 0}
wind: {from: W, knots: 9, gustiness: 0.0, variability: 0.0}
ports: [falmouth]
"""
Path("data/scenarios/zz-view.yaml").write_text(SC)
INFO="""() => { const S=FreeSailApp.state; const F=Projection.buildSkeleton(S.ship,S.snapshot).figures, n={}; F.forEach(f=>{const k=f.kind+':'+(f.part||f.cls||'')+(f.deck?'/'+f.deck:''); n[k]=(n[k]||0)+1});
 return {cap:document.getElementById('ship-caption').textContent, title:document.getElementById('ship-name').textContent, heel:S.snapshot.ship.heel, oars:S.snapshot.oars, boats:S.snapshot.boats, ships:(S.snapshot.ships||[]).map(x=>[x.key,x.range_m,x.snap.oars]), figs:Object.fromEntries(Object.entries(n).filter(([k])=>/boat|oar|thwart|staff|mast/.test(k)))}}"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/zz-view.yaml"}); live=T.Live(port); d=port.driver; w=d.world; own=w.own
    errs=[]; pg=b.new_page(viewport={"width":1300,"height":850}); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000)
    def o(x): t=w.submit(x).text; print("  >",x,"|",t[:90]); return t
    def shot(n):
        pg.wait_for_timeout(1500); i=pg.evaluate(INFO); print(n,w.clock.tick,json.dumps(i)[:700],"errs",errs,flush=True); pg.locator("#ship-gl").screenshot(path=f"{OUT}/{n}.png") if pg.evaluate("!document.getElementById('ship-gl').hidden") else print("   no canvas")
    d.tick(5); o("set plain sail"); d.tick(300); o("heave to"); d.tick(600); o("veer the boat astern"); d.tick(900); shot("0-ship-boat-astern")
    o("hoist in the boat"); d.tick(1200); o("go to the launch"); d.tick(30); shot("1-laid-in"); o("out oars"); d.tick(5); shot("2-out"); o("give way"); o("steer south"); d.tick(40); shot("3-pulling"); pg.click("#btn-view-deck"); shot("4-sheets"); 
    for h in (1,2): d.tick(1); shot(f"4-sheets-{h}")
    pg.click("#btn-view-deck"); o("toss oars"); o("step the mast"); d.tick(60); o("set the lug"); d.tick(200); shot("5-lug"); pg.click("#btn-view-deck"); shot("6-lug-sheets")
    o("come alongside")
    for _ in range(40):
        d.tick(20)
        if w.own is own: break
    shot("7-back"); o("veer the boat astern"); d.tick(900); shot("8-astern-again"); pg.close(); b.close(); live.close()
