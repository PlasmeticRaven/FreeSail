"""V47: a page opened afresh, a second page, and a save opened: the same swing at the same moment? And the page at 1x, 10x, 60x by the wall. From a tree's root."""
import os, sys, tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
from freesail.core import replay
from freesail.api import queries
from freesail.api.session import ship_factory
HEEL="() => { const G=ShipGL, r=G.render; let h=null, o=null; G.render=function(c,s,f,a,x){h=a;o=x;return r.apply(this,arguments);}; FreeSailApp.drawShip(); G.render=r; const s=FreeSailApp.state.snapshot; return {tick:s.tick, roll:+((h-s.ship.heel)*57.29578).toFixed(5), heave:+(o.heave||0).toFixed(5), sight:(o.others||[]).map(v=>+(v.heel*57.29578).toFixed(5))}; }"
AT="([s,T]) => { const sw=ShipGL.seawayOf(s.seaway,s.ship.heading,(s.ship.speed_through_water||0)*1852/3600); return [0,1,2,3,4,6,8].map(d=>+(ShipGL.seawayAt(sw,T+d).roll*57.29578).toFixed(3)); }"
RATE="() => { const G=ShipGL, r=G.render; window.__h=[]; G.render=function(c,s,f,a){ window.__h.push([performance.now()/1000,a-FreeSailApp.state.snapshot.ship.heel]); return r.apply(this,arguments);}; }"
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path())
    port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/tender.yaml"}); live=T.Live(port); d=port.driver; d.tick(400); w=d.world
    def page():
        g=b.new_page(viewport={"width":700,"height":520}); g.goto(live.url+"/"); g.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship && FreeSailApp.state.snapshot && FreeSailApp.state.snapshot.ships.length",timeout=60000); g.wait_for_timeout(2500); return g
    a=page(); c=page(); print("one page   ",a.evaluate(HEEL)); print("a second   ",c.evaluate(HEEL)); a.reload(); a.wait_for_timeout(5000); print("opened anew",a.evaluate(HEEL))
    d.go(); a.wait_for_timeout(6300); d.hold(); a.wait_for_timeout(2500); e=page(); print("played on 6 s: one",a.evaluate(HEEL),"second",c.evaluate(HEEL),"a page opened now",e.evaluate(HEEL)); e.close()
    with d.lock:
        before=queries.snapshot(w); f=Path(tempfile.mkdtemp())/"g.json"; replay.save_to_file(w,f); g2,rep=replay.load_report(f,ship_factory); after=queries.snapshot(g2)
    print("save opened by",rep.how,"tick",before["tick"],after["tick"]); import json
    for n,s in (("before",before),("after ",after)): print("  ",n,a.evaluate(AT,[json.loads(json.dumps(s,default=str)),s["tick"]]))
    c.close(); a.evaluate(RATE); d.go()
    for x,wall in ((1,26),(10,12),(60,8)):
        d.set_time(x) if hasattr(d,"set_time") else a.click(f'[data-time="{x}"]')
        a.wait_for_timeout(1500); a.evaluate("window.__h.length=0"); a.wait_for_timeout(wall*1000); h=a.evaluate("window.__h"); ups=[q[0] for o,q in zip(h,h[1:]) if o[1]<0<=q[1]]
        print(f"{x}x: {len(h)/wall:.0f} pictures a second; over and back {(ups[-1]-ups[0])/(len(ups)-1) if len(ups)>1 else 0:.2f} s of the wall; greatest step between pictures {max(abs(q[1]-o[1]) for o,q in zip(h,h[1:]))*57.3:.2f} of {max(abs(q[1]) for q in h)*57.3:.2f} deg",flush=True)
    b.close(); d.hold(); live.close()
