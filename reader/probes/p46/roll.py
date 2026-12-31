"""V45: the drawn roll beside the engine's, by the engine's own Motion and served sea. `roll.py NEW_ROOT OLD_ROOT`, from NEW_ROOT.
The engine's roll is an amplitude, its heavier swings (1.27 of the significant). `drawn`: the same measure of the page's roll over
twenty minutes; `max`: its greatest. `waits`: of 80 rounds on a named roll, how many find none, and the mean wait."""
import sys, math, json
from pathlib import Path
sys.path[:0]=["tests","."]
import yaml
from types import SimpleNamespace as N
from playwright.sync_api import sync_playwright
import test_harbour as T
from freesail.physics.motion import Motion, Particulars, motion_words
from freesail.api.viewer_sea import SeaCarry
from freesail.world.sea import SEA_PERIOD_PER_ROOT_M as KS, SWELL_PERIOD_PER_ROOT_M as KW
new,old=map(Path,sys.argv[1:3])
def part(f):
    d=yaml.safe_load(open(f"data/ships/{f}.yaml"))["hull"]; return Particulars(d["beam_m"],d["gm_m"],d["length_waterline_m"])
SHIPS={s:part(s) for s in ("frigate-36","seventy-four","brig","cutter","smack")}
# (wind sea m, swell m, points the swell crosses by): by the engine's own periods
SEAS={"no sea at all":(0,0),"the owner's calm":(.011,.272,.41,3.13),"calm, swell 0.5":(.01,.5),"a light sea 0.5":(.5,0),"sea 1.0":(1.0,0),"moderate 1.5+1.2":(1.5,1.2),"fresh 2.5":(2.5,1.0),"gale 5":(5,2),"storm 8":(8,3),
 "at anchor, swell 1.0":(.02,1.0),"at anchor, swell 2.0":(.02,2.0)}
JS="""([sea,speed]) => { const G=window.ShipGL, sw=G.seawayOf(sea,0,speed); if(!sw) return null;
 let s=0,m=0,n=0,cross=0,p=0; for(let i=0;i<4800;i++){const r=G.seawayAt(sw,sea.tick+i/4).roll*180/Math.PI; s+=r*r;n++;m=Math.max(m,Math.abs(r)); if(p*r<0)cross++; p=r;}
 let none=0,wait=0,far=0; for(let k=0;k<80;k++){const t=sea.tick+k*3.7,r=G.nextRoll(sw,t,k%2?1:-1,k%4<2?'down':'up'); if(r===null)none++; else {wait+=r-t;far=Math.max(far,r-t);}}
 return {drawn:1.27*2*Math.sqrt(s/n),max:m,swing:cross?2400/cross:0,none:none,wait:none<80?wait/(80-none):0,far:far}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); pg={}
    for k,root in (("new",new),("old",old)):
        x=b.new_page(); x.set_content("<canvas></canvas>")
        for f in ("units.js","projection.js","shipview.js","shipgl.js"): x.add_script_tag(path=str(root/"client"/f))
        pg[k]=x
    for ship,P in SHIPS.items():
        print(f"\n== {ship}: beam {P.beam_m}, taken as {0.27*P.length_m:.1f}; own roll {P.roll_period_s:.1f} s")
        for name,s in SEAS.items():
            if ship!="frigate-36" and name in ("no sea at all","calm, swell 0.5","storm 8","at anchor, swell 2.0"): continue
            h,w=s[:2]; th,tw=s[2:] if len(s)>2 else (KS*math.sqrt(h),KW*math.sqrt(w))
            for deg,where in ((90,"beam"),(0,"head"),(180,"astern")) if ship=="frigate-36" else ((90,"beam"),(0,"head")):
                frm=math.radians(deg); sf=frm+math.radians(20)
                r=N(sea_m=h,sea_from_rad=frm,swell_m=w,swell_period_s=tw,swell_from_rad=sf)
                m=Motion(P); roll,pitch,heave=m.targets(N(reading=lambda r=r:r,sea_period_s=th),0.0)
                sp=0.0 if ("anchor" in name or "no sea" in name) else (0.5 if "calm" in name else 3.0)
                c=SeaCarry(1805); served=dict(sea_m=h,sea_from=frm,sea_period_s=th or 8.0,swell_m=w,swell_from=sf,swell_period_s=tw,roll_deg=roll,heave_m=heave,roll_period_s=P.roll_period_s)
                sea=dict(c.at(1000,served,(sp,0.0))); sea["length_m"]=P.length_m; sea["roll_doctrine"]="down"
                g={k:x.evaluate(JS,[sea,sp]) for k,x in pg.items()}
                if g["new"] is None: print(f"{name:22} {where:6} engine {roll:5.2f}  nothing drawn: {g}"); continue
                f=lambda q:f"{q['drawn']:5.2f} (max {q['max']:5.2f}, a swing {q['swing']:4.1f} s, none {q['none']:2}/80, wait {q['wait']:3.1f} max {q['far']:4.1f})"
                print(f"{name:22} {where:6} engine {roll:5.2f} '{motion_words(roll,pitch)[0]}' new {f(g['new'])}  old {f(g['old'])}",flush=True)
    b.close()
