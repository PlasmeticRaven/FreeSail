"""V68: the live page by the Lizard: dusk to dark and to day, into the boat and back, guns by night, the cost with the marks and without. OUT from a tree's root."""
import os,sys,json,tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
OUT=Path(__file__).parent/"o"
Path("data/scenarios/zz-m.yaml").write_text("""name: marks
seed: 7
start: 1805-06-27T23:00
position: {lat_deg: 49.935, lon_deg: -5.205}
region: channel-west
nation: britain
ship: {file: data/ships/frigate-36.yaml, heading_deg: 340}
wind: {from: W, knots: 8, gustiness: 0.0, variability: 0.0}
ports: [falmouth]
""")
Q="""() => { const c=document.getElementById('ship-gl').__shipgl, S=FreeSailApp.state; return {tick:S.snapshot.tick,heading:+(S.snapshot.ship.heading*57.2958).toFixed(0),glows:(window.__g||[]).map(g=>[+(Math.atan2(g.at[1],g.at[0])*57.3).toFixed(0),+g.at[0].toFixed(0),+g.at[1].toFixed(0),+g.strength.toFixed(2)]),title:document.getElementById('ship-name').textContent,cap:document.getElementById('ship-caption').textContent}; }"""
COST="""async () => { const R=ShipGL.render; let t=[],n=0; ShipGL.render=function(){ const a=performance.now(); const r=R.apply(this,arguments); t.push(performance.now()-a); n=(arguments[4]&&arguments[4].coast&&arguments[4].coast.served&&arguments[4].coast.served.marks||[]).length; return r; };
 for(let i=0;i<30;i++){ FreeSailApp.drawShip(); await new Promise(r=>requestAnimationFrame(r)); } ShipGL.render=R; t.sort((a,b)=>a-b); return {n:t.length,median:+t[t.length>>1].toFixed(1),marks:n}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/zz-m.yaml"}); live=T.Live(port); d=port.driver; w=d.world; own=w.own
    d.hold(); d.tick(5); errs=[]; asks=[]; pg=b.new_page(viewport={"width":1280,"height":800}); pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
    def resp(r):
        if r.url.endswith("/api/coast"):
            try: j=r.json(); asks.append((j["tick"],[("light" if "lights" in m else "body") if not (m["solids"] and "lights" in m) else "both" for m in j.get("marks",[])]))
            except Exception as e: asks.append(str(e)[:50])
    pg.on("response",resp); pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000); pg.wait_for_timeout(3000)
    pg.evaluate("() => { const f=ShipMarks.glowsOf; ShipMarks.glowsOf=function(){ const r=f.apply(this,arguments); window.__g=r; return r; }; }")
    def shot(n): pg.wait_for_timeout(2500); print(n,w.daylight,pg.evaluate(Q),"last ask",asks[-1:],"errs",errs,flush=True); pg.locator("#ship-gl").screenshot(path=str(OUT/f"pn-{n}.png"))
    pg.click("#btn-view-deck"); shot("dusk"); print("cost",pg.evaluate(COST))
    for k in range(1): d.tick(600); pg.wait_for_timeout(400); print("  ",w.clock.ship_time.strftime("%H:%M"),w.daylight,asks[-1:])
    shot("dark"); print("cost",pg.evaluate(COST))
    for o in ("heave to",): print(d.submit(o).text[:80])
    d.tick(600); print(d.submit("go to the launch").text[:80]); shot("boat"); print(d.submit("come alongside").text[:60]); d.tick(120); shot("back"); print(len(asks),"asks"); pg.close(); b.close(); live.close()
Path("data/scenarios/zz-m.yaml").unlink(missing_ok=True)
