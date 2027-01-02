"""V73: the live page: page errors with each switch, in her boat and back, at anchor in a stream. From a tree's root."""
import os,sys,tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
OUT=Path(__file__).parent/"o"
W="""() => { const l=document.getElementById('ship-gl').__shipgl.last, w=l.view.water; return {standing:!!l.view.standing, opened:!!l.view.opened, water:w&&{v:+(w.v*1.94384).toFixed(2),end:w.road[w.road.length-1].slice(0,2).map(Math.round)}, holes:(l.skeleton.holes||[]).length, name:FreeSailApp.state.ship.name}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/tender.yaml"}); live=T.Live(port); d=port.driver; d.hold(); d.tick(61)
    for q in ("","?rigging=0","?sky=0","?wake=0","?rigging=0&sky=0&wake=0","?ship=svg"):
        errs=[]; pg=b.new_page(viewport={"width":1280,"height":800}); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); pg.goto(live.url+"/"+q); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000); pg.wait_for_timeout(3500)
        try: r=pg.evaluate(W)
        except Exception as e: r=str(e)[:90]
        print(q or "plain",r,errs,flush=True)
        if q=="":
            keep=pg; kerr=errs; pg.locator("#ship-gl").screenshot(path=str(OUT/"lv-anchor.png"))
        else: pg.close()
    for o in ("go to the launch","out oars","give way"):
        print(o,"|",d.submit(o).text[:90]); d.tick(30); keep.wait_for_timeout(2500)
    print("in boat",keep.evaluate(W),kerr); keep.locator("#ship-gl").screenshot(path=str(OUT/"lv-boat.png"))
    print(d.submit("come alongside").text[:90]); d.tick(200); keep.wait_for_timeout(2500); print("after",keep.evaluate(W),kerr)
    b.close(); live.close()
