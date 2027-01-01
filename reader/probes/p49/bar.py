"""V47: the bar, her own period within a tenth and the engine's size within a tenth. `bar.py HASH_ROOT TRUNK_ROOT`, from HASH_ROOT.
Four ships, seas with the engine's own periods for their heights, three draws of the sea, an hour each, ten looks a second; ours, and the same ship in sight."""
import sys, math
from pathlib import Path
sys.path[:0]=["tests","."]
import yaml
from types import SimpleNamespace as N
from playwright.sync_api import sync_playwright
import test_harbour as T
from freesail.physics.motion import Motion, Particulars
from freesail.api.viewer_sea import SeaCarry
roots=dict(zip(("hash","trunk"),map(Path,sys.argv[1:3])))
def part(f):
    d=yaml.safe_load(open(f"data/ships/{f}.yaml"))["hull"]; return Particulars(d["beam_m"],d["gm_m"],d["length_waterline_m"])
# sea m, swell m, the sea's bearing off her bow, the swell's, her speed
B,H=90,0
SEAS=[("calm, swell abeam",.011,.272,70,90,.5),("calm, swell astern, ripples abeam",.011,.272,90,180,.5),("wind sea 0.5, abeam",.5,0,B,B,2),("wind sea 0.5, ahead",.5,0,H,H,2),
("wind sea 1.0, abeam",1,0,B,B,3),("wind sea 1.0, ahead",1,0,H,H,3),("1.5 + swell 1.2, abeam",1.5,1.2,B,110,3),("1.0 + swell 1.5 crossing, abeam",1,1.5,20,90,3),("1.5 + swell 1.2, ahead",1.5,1.2,H,20,3),("gale 5 + swell 2, abeam",5,2,B,110,3),("gale 5 + swell 2, ahead",5,2,H,20,3),("gale 5 + swell 2, astern",5,2,180,160,3),("swell 4 m of 12 s, abeam",.3,4,70,90,2)]
JS="""([sea,speed,key]) => { const G=window.ShipGL, sw=G.seawayOf(sea,0,speed); let s=0,c=0,p=0,c2=0,s2=0,f=0; const n=36000, M=sea.motion, o={at:[300,100],heading:0,rollS:M.roll_period_s,lengthM:sea.length_m,speed:speed,key:key}; let last=null, quick=0;
 for(let i=0;i<n;i++){ const t=sea.tick+i/10, r=(key?G.ridingAt(sw,o,t):G.seawayAt(sw,t)).roll*180/Math.PI; s+=r*r; if(p*r<0){c++; if(last!==null && (i-last)/10<M.roll_period_s/4) quick++; last=i;} p=r; }
 return {size:1.27*2*Math.sqrt(s/n), period:2*3600/c, quick:quick/c}; }"""
out=miss=0
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); pg={}
    for k,root in roots.items():
        x=b.new_page(); x.set_content("<canvas></canvas>")
        for f in ("units.js","projection.js","shipview.js","shipgl.js"): x.add_script_tag(path=str(root/"client"/f))
        pg[k]=x
    for ship in ("frigate-36","seventy-four","brig","cutter"):
        P=part(ship); T0=P.roll_period_s; print(f"\n== {ship}: her own {T0:.1f} s")
        for name,h,w,df,ds,sp in SEAS:
            th,tw=4*math.sqrt(h),6*math.sqrt(w); frm,sf=math.radians(df),math.radians(ds)
            r=N(sea_m=h,sea_from_rad=frm,swell_m=w,swell_period_s=tw,swell_from_rad=sf)
            roll,_p,heave=Motion(P).targets(N(reading=lambda r=r:r,sea_period_s=th),0.0); g={"hash":[],"sight":[],"trunk":[]}
            for seed in (1805,7,42):
                sea=dict(SeaCarry(seed).at(200000+seed,dict(sea_m=h,sea_from=frm,sea_period_s=th,swell_m=w,swell_from=sf,swell_period_s=tw,roll_deg=roll,heave_m=heave,roll_period_s=T0),(sp,0.0))); sea["length_m"]=P.length_m; sea["roll_doctrine"]=None
                for k,pp,key in (("hash","hash",None),("sight","hash","sail-9e0f69dc"),("trunk","trunk",None)): g[k].append(pg[pp].evaluate(JS,[sea,sp,key]))
            f=lambda a,d:"/".join(f"{v[d]:.1f}" if d=="period" else f"{v[d]:.2f}" for v in a)
            okp=all(abs(v["period"]/T0-1)<=.1 for v in g["hash"]); oks=all(abs(v["size"]/roll-1)<=.1 for v in g["hash"])
            out+=1; miss+=not(okp and oks)
            print(f"{name:34} waves {th:4.1f}/{tw:4.1f}s engine {roll:5.2f} | hash {f(g['hash'],'period')} s {f(g['hash'],'size')} deg {'' if okp else 'PACE '}{'' if oks else 'SIZE '}| in sight {f(g['sight'],'period')} s {f(g['sight'],'size')} | trunk {f(g['trunk'],'period')} s {f(g['trunk'],'size')} | quick half-swings {100*max(v['quick'] for v in g['hash']):.0f}% was {100*max(v['quick'] for v in g['trunk']):.0f}%",flush=True)
    b.close()
print(out,"places,",miss,"outside")
