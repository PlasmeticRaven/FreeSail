"""V45: the page itself, from a tree's root: a ship at anchor with no sea, and in a swell on the beam and by her head; the engine's roll, the words the page tells, and the heel the page draws with over a minute."""
import os, sys, math, tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
ROLL="""() => { const A=window.FreeSailApp, s=A.state.snapshot, G=window.ShipGL, sw=G.seawayOf(s.seaway, s.ship.heading, (s.ship.speed_through_water||0)*1852/3600);
 let m=0,h=0; if(sw) for(let i=0;i<1200;i++){const q=G.seawayAt(sw,s.tick+i/20); m=Math.max(m,Math.abs(q.roll)*180/Math.PI); h=Math.max(h,Math.abs(q.heave));}
 return {drawnRoll:+m.toFixed(2), drawnHeave:+h.toFixed(2), engine:s.seaway&&+s.seaway.motion.roll_deg.toFixed(2), words:document.getElementById('i-sea').textContent+' | '+document.getElementById('i-motion').textContent, gl:!document.getElementById('ship-gl').hidden, caption:document.getElementById('ship-caption').textContent}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path())
    port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/tender.yaml"}); live=T.Live(port); d=port.driver; w=d.world
    with d.lock: w.submit("let go the best bower")
    d.tick(900)
    for name,h,off in (("as the scenario has it",None,0),("flat, no sea at all",0.0,0),("a swell of 1 m, on her beam",1.0,90),("a swell of 1 m, right ahead",1.0,0),("a swell of 0.27 m, on her beam",.272,90)):
        if h is not None:
            with d.lock:
                import dataclasses; s=w.sea; at=w.ship.dyn.heading+math.radians(off); real=type(s).__dict__.get("_v45") or type(s).reading; type(s)._v45=real
                type(s).reading=lambda self,h=h,at=at: dataclasses.replace(real(self),sea_m=0.0,swell_m=h,swell_from_rad=at,swell_period_s=6*math.sqrt(h),height_m=h)
            d.tick(600)
        pg=b.new_page(viewport={"width":1280,"height":900}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
        pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship && FreeSailApp.state.snapshot",timeout=60000); pg.wait_for_timeout(1500)
        print(name,"| heading, way" ,round(math.degrees(w.ship.dyn.heading)), round(w.ship.dyn.u,2),"|",pg.evaluate(ROLL),errs,flush=True); pg.close()
    b.close(); live.close()
