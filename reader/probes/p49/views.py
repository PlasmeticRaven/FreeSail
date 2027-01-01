"""V47: the page itself at one-fold in the owner's calm, in each of its views: every thing that moves her, a ship in sight or the eye, frame by frame. `views.py` from a tree's root.
The calm laid on: swell 0.27 m of 3.1 s astern, ripples 0.011 m abeam."""
import os, sys, math, tempfile, dataclasses
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
def track(ts,xs):
    m=sum(xs)/len(xs); xs=[x-m for x in xs]; ups=[t for t,a,b in zip(ts[1:],xs,xs[1:]) if a<0<=b]
    fast=max(abs((b-a)/(t1-t0)) for t0,t1,a,b in zip(ts,ts[1:],xs,xs[1:]) if t1>t0)
    return f"{(ups[-1]-ups[0])/(len(ups)-1) if len(ups)>2 else float('nan'):5.1f} s, {max(map(abs,xs)):.3f} most, {fast:.3f} a second"
CAP="""() => { const G=window.ShipGL, r=G.render, R=180/Math.PI; window.__h=[]; G.render=function(c,s,f,heel,o){ const A=FreeSailApp, out=r.apply(this,arguments), hc=Math.cos(heel), hs=Math.sin(heel);
 const d=o.deck, eye=d&&d.at?[d.at[1]*hc+d.at[2]*hs, -d.at[1]*hs+d.at[2]*hc+(o.heave||0)]:null;
 window.__h.push({t:performance.now()/1000, roll:(heel-A.state.snapshot.ship.heel)*R, heave:o.heave||0, eyeY:eye?eye[0]:0, eyeZ:eye?eye[1]:0, tilt:out&&out.orbit?out.orbit.tilt*R:0, turn:f*R, others:(o.others||[]).map(x=>[x.key,x.heel*R,x.at[2]||0,x.at[0],x.at[1]]), deck:!!d, orbit:!!o.orbit}); return out; }; }"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path())
    port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/tender.yaml"}); live=T.Live(port); d=port.driver; w=d.world
    with d.lock:
        s=w.sea; real=type(s).reading; head=w.ship.dyn.heading
        type(s).reading=lambda self: dataclasses.replace(real(self),sea_m=.011,sea_from_rad=head+math.pi/2,swell_m=.272,swell_from_rad=head+math.pi,swell_period_s=3.13,height_m=.272)
        type(s).sea_period_s=property(lambda self:.42)
    d.tick(600); print("engine roll",round(w.motion.roll_deg,3),"own",round(w.motion.roll_period_s,2))
    d.go()
    for name,q,act in (("orbit (the view it opens in)","",None),("fixed view","",'#btn-view-eye'),("orbit, bearing held","",'#btn-view-lock'),("from the deck","",'#btn-view-deck'),("from the deck, the glass","",'glass'),("plain","?view=plain",None)):
        pg=b.new_page(viewport={"width":640,"height":480}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e))); pg.goto(live.url+"/"+q); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship && FreeSailApp.state.snapshot",timeout=60000); pg.wait_for_timeout(2500)
        if q:
            a=[pg.evaluate("[...document.querySelectorAll('#ship-view polygon,#ship-view path,#ship-view line')].slice(0,400).map(e=>e.getAttribute('points')||e.getAttribute('d')||'').join('').length+'|'+FreeSailApp.state.snapshot.ship.heel") or pg.wait_for_timeout(1000) for _ in range(5)]; print(name,"| her heel as served alone:",set(a),"| roll drawn: none",errs); pg.close(); continue
        if act=="glass": pg.click("#btn-view-deck"); pg.wait_for_timeout(300); pg.mouse.move(420,140); pg.mouse.wheel(0,-300)
        elif act: pg.click(act)
        pg.wait_for_timeout(500); pg.evaluate(CAP); pg.wait_for_timeout(26000); h=pg.evaluate("window.__h"); ts=[x["t"] for x in h]
        print(f"{name} | {len(h)/26:.0f} pictures a second, deck {h[-1]['deck']} orbit {h[-1]['orbit']} {errs}")
        for k in ("roll","heave","eyeY","eyeZ","tilt","turn"):
            xs=[x[k] for x in h]
            if max(xs)-min(xs)>1e-6: print(f"     {k:6} {track(ts,xs)}")
        for i,o in enumerate(h[0]["others"]):
            k=[x["others"][i] for x in h if len(x["others"])>i]; print(f"     in sight {o[0]}: roll {track(ts,[v[1] for v in k])}; heave {track(ts,[v[2] for v in k])}")
        sys.stdout.flush(); pg.close()
    b.close(); live.close()
