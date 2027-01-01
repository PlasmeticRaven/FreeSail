"""V70: the live page: the cost alone and with eleven frigates near; then her broadside fired: each gun's muzzle as drawn beside its served state, the recoil, a boat, night. OUT MODE from a tree's root."""
import os,sys,json,tempfile,math
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
OUT=Path(__file__).parent/"o"; tag,mode=sys.argv[1:3]; hour=sys.argv[3] if len(sys.argv)>3 else "10:00"
ships=""
if mode in("fleet","fight"):
    ships="ships:\n"+"".join(f'  - {{id: f{i}, description: frigate, name: F{i}, nation: france, position: "{49+ (i//4*0.0022 if mode=="fleet" else 0):.5f} N {7-0.0035-(i%4)*0.0016-(0 if mode=="fleet" else 0):.5f} W", goal: "patrolling off the Wolf within 4 miles"}}\n' for i in range(11 if mode=="fleet" else 1))
Path("data/scenarios/zz-g.yaml").write_text(f"""name: guns
seed: 7
start: 1805-06-27T{hour}
position: {{lat_deg: 49.0, lon_deg: -7.0}}
region: channel-west
nation: britain
ship: {{file: data/ships/frigate-36.yaml, heading_deg: 0}}
wind: {{from: W, knots: 8, gustiness: 0.0, variability: 0.0}}
ports: [falmouth]
{ships}""")
COST="""async (turn) => { const R=ShipGL.render; let t=[],n=0; ShipGL.render=function(c,k,f,h,o){ n=(o&&o.others||[]).length; const a=performance.now(); const r=R.apply(this,arguments); const g=document.getElementById('ship-gl').getContext('webgl2'); if(g){const b=new Uint8Array(4); g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,b);} t.push(performance.now()-a); return r; };
 for(let i=0;i<24;i++){ const b=performance.now(); FreeSailApp.drawShip(); await new Promise(r=>requestAnimationFrame(r)); } ShipGL.render=R; t.sort((a,b)=>a-b); return {n:t.length,median:+(t[t.length>>1]||0).toFixed(1),others:n}; }"""
GUNS="""() => { const S=FreeSailApp.state, c=document.getElementById('ship-gl').__shipgl, sk=c.last.skeleton, by={}; S.snapshot.guns.forEach(g=>{by[g.id]=g;}); let bad=0,n=0,st={}; (S.ship.guns||[]).forEach(g=>{ const f=sk.figures.find(x=>x.kind==='gun'&&x.id===g.id&&x.part==='muzzle'), s=by[g.id]; if(!f||!s) return; n++; st[s.state]=(st[s.state]||0)+1; const y=Math.max(...f.pts.map(p=>Math.abs(p[1]))); (window.__y=window.__y||{}); const k=g.id+s.state; window.__y[k]=y; if(f.state!==s.state.replace(/ /g,'_')) bad++; }); return {n,bad,st,lids:sk.figures.filter(f=>f.part==='lid').reduce((a,f)=>{a[f.cls]=(a[f.cls]||0)+1;return a;},{}), y:Object.entries(window.__y).filter(([k])=>/^gun.5.starboard|^gun.20.starboard/.test(k))}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/zz-g.yaml"}); live=T.Live(port); d=port.driver; w=d.world
    d.hold(); d.tick(61); errs=[]; pg=b.new_page(viewport={"width":1280,"height":800}); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000); pg.wait_for_timeout(5000)
    def shot(n): pg.locator("#ship-gl").screenshot(path=str(OUT/f"lv-{tag}-{n}.png"))
    print(tag,mode,"orbit cost",pg.evaluate(COST),"deck",end=" "); pg.click("#btn-view-deck"); pg.wait_for_timeout(1500); print(pg.evaluate(COST),errs,flush=True); shot(mode)
    if mode=="fight":
        for o in ("beat to quarters","cast loose the guns"): print(d.submit(o).text[:90]); d.tick(900)
        pg.wait_for_timeout(1500); print("loose",pg.evaluate(GUNS)); v=w.vessels.vessels; v=[x for x in v if x.name=="F0"][0]
        from freesail.world.geo import destination
        v.position=destination(w.position,math.degrees(float(w.ship.heading))+90,220.0)
        for o in ("run out the guns","engage her to starboard","fire the starboard broadside"): print(d.submit(o).text[:110]); d.tick(20)
        for k in range(8):
            d.tick(1); pg.wait_for_timeout(250)
            if any(r for r in pg.evaluate("FreeSailApp.state.snapshot.rounds")): shot(f"fire{k}"); print("rounds",len(pg.evaluate("FreeSailApp.state.snapshot.rounds")),pg.evaluate(GUNS),flush=True); break
        d.tick(4); pg.wait_for_timeout(800); print("after",pg.evaluate(GUNS),errs); shot("after"); print("cost recoiling",pg.evaluate(COST)); d.tick(120); pg.wait_for_timeout(1500); print("loaded",pg.evaluate(GUNS),errs,flush=True)
    pg.close(); b.close(); live.close()
