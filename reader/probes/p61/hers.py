"""V58: p49/hers.py with the view in our launch and her ship firing and showing lights. V47: fault 333 at the page, the whole of its own road (the snapshot taken, the view drawn): the consort in sight and we both rolling hard, she firing and showing lights, we firing. `hers.py OUT` from a tree's root.
For each look: how far what is hers stands from where her hull, as drawn, puts it; and ours from ours; in metres."""
import os, sys, math, tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
from freesail.api.viewer_sea import SeaCarry
out=Path(sys.argv[1]); out.mkdir(exist_ok=True)
TAKE="""async ([sea,dt,shown,base]) => { const A=FreeSailApp, G=ShipGL, P=Projection; window.__s0=window.__s0||JSON.parse(JSON.stringify(A.state.snapshot)); const s=JSON.parse(JSON.stringify(window.__s0)), o=s.ships[0]; s.tick=base+dt;
 o.at=[120,300]; o.range_m=323; window.__g=window.__g||await (await fetch('/api/sail/'+o.key)).json(); const gun=window.__g.guns.filter(g=>g.side==='larboard')[0].id, mine=null;
 o.snap.rounds=[{gun:gun,tick:base,moment:0,signal:false,smoke:1}]; o.snap.night_signals=[{shown:shown,since:base,breaks_out:base}]; s.rounds=[]; s.night_signals=[]; s.seaway=Object.assign({},sea,{tick:base,roll_doctrine:null});
 if(!window.__r){ const r=G.render; window.__r=r; G.render=function(c,k,f,h,a){ window.__a={heel:h,o:a,sk:k}; return r.apply(this,arguments); }; }
 A.take(s); A.drawShip(); await new Promise(r=>setTimeout(r,60)); A.drawShip();
 const a=window.__a, h=a.heel, W=q=>{const c=Math.cos(h),n=Math.sin(h);return [q[0],q[1]*c+q[2]*n,-q[1]*n+q[2]*c];}, x=a.o.others.filter(v=>v.key===o.key)[0]; if(!x) return null;
 const H=q=>{const c=Math.cos(x.heel),n=Math.sin(x.heel),y=q[1]*c+q[2]*n,z=-q[1]*n+q[2]*c,C=Math.cos(x.heading),N=Math.sin(x.heading);return [q[0]*C-y*N+x.at[0],q[0]*N+y*C+x.at[1],z+(x.at[2]||0)];}, D=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2]), R=180/Math.PI;
 const pl=(g,sn)=>P.effects(g,sn,[{gun:g===window.__g?gun:mine,tick:base}],base+1,{}).figures.filter(v=>v.cls==='plume')[0].origin;
 const sm=(a.o.smoke||{rounds:[]}).rounds, near=(list,q)=>Math.min(...list.map(v=>D(W(v),q)));
 const lamps=G.signalLampsOf(x.skeleton,G.nightShow(shown),dt);
 return {ourRoll:+((h-s.ship.heel)*R).toFixed(1),herRoll:+((x.heel-o.heel)*R).toFixed(1),herHeave:+(x.at[2]||0).toFixed(2),ourHeave:+(a.o.heave||0).toFixed(2),
  herSmoke:+near(sm.map(v=>v.muzzle),H(pl(window.__g,o.snap))).toFixed(3),herLamp:lamps.length&&(a.o.signalLamps||[]).length?+near(a.o.signalLamps,H(lamps[0])).toFixed(3):null,flashes:(a.o.flashes||[]).length, herFlash:(a.o.flashes||[]).length?+near(a.o.flashes.map(v=>v.at),H(P.effects(window.__g,o.snap,[{gun:gun,tick:base}],base+dt,{}).figures.filter(v=>v.cls==='flash')[0].at)).toFixed(3):null}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path())
    port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/tender.yaml"}); live=T.Live(port); d=port.driver; d.tick(300); print(d.world.submit("go to the launch").text[:90]); d.tick(61); print("in",d.world.own.ship.name)
    sea=dict(SeaCarry(1805).at(200000,dict(sea_m=4.,sea_from=1.2,sea_period_s=8.,swell_m=2.,swell_from=2.6,swell_period_s=8.5,roll_deg=14.,heave_m=2.,roll_period_s=8.24),(0.,1.))); sea["length_m"]=9.4
    for name,act in (("orbit",None),("deck",'#btn-view-deck'),("deck, the glass",'glass')):
        pg=b.new_page(viewport={"width":1000,"height":760}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e))); pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship && FreeSailApp.state.snapshot && (FreeSailApp.state.snapshot.ships||[]).length",timeout=60000); pg.wait_for_timeout(1500)
        if act=="glass": pg.click("#btn-view-deck"); pg.wait_for_timeout(300); pg.mouse.move(700,250); pg.mouse.wheel(0,-300); pg.wait_for_timeout(300)
        elif act: pg.click(act)
        pg.wait_for_timeout(300); worst={}; swing=[]
        for i,dt in enumerate((.02,.05,.1,2,5,9,12)):
            g=pg.evaluate(TAKE,[sea,dt,"two lights at the mizzen peak",200000])
            if g is None: print(name,"she is not drawn"); break
            swing.append(g['ourRoll']); [None for k in ()]
            for k in ("herSmoke","herLamp","herFlash"): worst[k]=max(worst.get(k) or 0,g[k] or 0)
            pass
            if dt in (2,5): pg.screenshot(path=str(out/f"{name.replace(', ','-').replace(' ','-')}-{i}.png"))
        print(name,"| furthest from its place, m:",worst,"our roll",min(swing),max(swing),errs,flush=True); pg.close()
    b.close(); live.close()
