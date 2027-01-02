"""V73: the same ship at the same tick, the page's own wake and the model's picture's, as she wears. OUT from a tree's root."""
import os,sys,json,tempfile,math
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
OUT=Path("/tmp/claude-0/s/189813301343/scratchpad/p76/o")
scn="""name: wake
seed: 7
start: 1805-06-27T10:00
position: {lat_deg: 49.0, lon_deg: -7.0}
region: channel-west
nation: britain
ship: {file: data/ships/frigate-36.yaml, heading_deg: 0}
wind: {from: W, knots: 20, gustiness: 0.0, variability: 0.0}
ports: [falmouth]
"""
Path("data/scenarios/zz-g.yaml").write_text(scn)
ROAD="""() => { const w=document.getElementById('ship-gl').__shipgl.last.view.water; if(!w) return null; return {v:+(w.v*1.94384).toFixed(1), road:w.road.filter((p,i)=>i%8==1).map(p=>[Math.round(p[0]),Math.round(p[1])]).slice(0,9)}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/zz-g.yaml"}); live=T.Live(port); d=port.driver; w=d.world
    d.hold(); d.submit("set plain sail"); d.tick(900); errs=[]; pg=b.new_page(viewport={"width":1280,"height":800}); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000); pg.wait_for_timeout(4000)
    def both(n):
        pg.wait_for_timeout(900); print(n,"page",pg.evaluate(ROAD),flush=True); pg.locator("#ship-gl").screenshot(path=str(OUT/f"pg-{n}.png"))
        q=b.new_page(viewport={"width":1280,"height":800}); q.goto(live.url+"/"); q.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000); q.wait_for_timeout(2500); print(n,"opened now",q.evaluate(ROAD),flush=True); q.close()
    both("steady"); print(d.submit("wear ship").text[:80])
    for k in range(3):
        for i in range(8): d.tick(5); pg.wait_for_timeout(250)
        both(f"w{(k+1)*40}")
    print(errs); pg.close(); b.close(); live.close()
Path("data/scenarios/zz-g.yaml").unlink()
