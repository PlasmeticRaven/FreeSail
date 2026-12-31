"""NOTE-roll-period: the page itself at 1x, 10x and 60x: the roll it draws, by the wall's clock. From a tree's root."""
import os, sys, tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path())
    port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/tender.yaml"}); live=T.Live(port); d=port.driver
    d.tick(300); m=d.world.motion; print("engine roll",round(m.roll_deg,2),"own period",round(m.roll_period_s,2),d.world.sea.words if not callable(d.world.sea.words) else d.world.sea.words())
    pg=b.new_page(viewport={"width":700,"height":500}); pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000)
    pg.evaluate("() => { const G=window.ShipGL, r=G.render; window.__h=[]; G.render=function(c,s,f,heel){ window.__h.push([performance.now()/1000, heel-FreeSailApp.state.snapshot.ship.heel]); return r.apply(this,arguments);}; }")
    d.go()
    for x,wall in ((1,30),(10,12),(60,8)):
        d.set_time(x) if hasattr(d,"set_time") else pg.click(f'[data-time="{x}"]')
        pg.wait_for_timeout(1500); t0=d.world.clock.tick; pg.evaluate("window.__h.length=0"); pg.wait_for_timeout(wall*1000)
        h=pg.evaluate("window.__h"); t1=d.world.clock.tick; ups=[a[0] for q,a in zip(h,h[1:]) if q[1]<0<=a[1]]
        print(f"{x}x: game ran {(t1-t0)/wall:.1f}x; {len(h)/wall:.0f} pictures a second; side to the same side {(ups[-1]-ups[0])/(len(ups)-1) if len(ups)>1 else 0:.2f} s of the wall's clock; greatest {max(abs(a[1]) for a in h)*57.3:.2f} deg",flush=True)
    d.hold(); pg.close(); b.close(); live.close()
