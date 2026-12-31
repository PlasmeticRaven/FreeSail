"""NOTE-roll-period: how fast and how steadily she is drawn to roll, beside the engine's own period. `period.py TRUNK_ROOT NEW_ROOT`, from TRUNK_ROOT.
From the drawn angle, twenty a second. side to side = mean seconds from passing level one way to passing level that way again, over two minutes (and over
twenty). swings = the greatest angle of each half swing: least, middle, most, over two minutes. spectrum = share of the roll's variance by period."""
import sys, math, statistics as st
from pathlib import Path
sys.path[:0]=["tests","."]
import yaml
from types import SimpleNamespace as N
from playwright.sync_api import sync_playwright
import test_harbour as T
from freesail.physics.motion import Motion, Particulars
from freesail.api.viewer_sea import SeaCarry
roots=dict(zip(("trunk","new"),map(Path,sys.argv[1:3])))
def part(f):
    d=yaml.safe_load(open(f"data/ships/{f}.yaml"))["hull"]; return Particulars(d["beam_m"],d["gm_m"],d["length_waterline_m"])
SEAS={"owner's calm":(.011,.272,.5),"wind sea 1 m":(1.0,0,3.),"1.5 m + swell 1.2":(1.5,1.2,3.),"gale 5 m + swell 2":(5,2,3.)}
JS="""([sea,speed]) => { const G=window.ShipGL, sw=G.seawayOf(sea,0,speed), out=[]; for(let i=0;i<24000;i++) out.push(G.seawayAt(sw,sea.tick+i/20).roll*180/Math.PI);
 const s=G.stateAt(sw,sea.tick); return {r:out, w:s.waves.map((v,i)=>({train:v.train, own:2*Math.PI/v.w, len:2*Math.PI/v.k, met:2*Math.PI/Math.abs(v.w-v.k*speed*v.dh[0]), amp:Math.abs(s.her.waves[i].roll*s.trains[v.train].m*s.rollScale)*180/Math.PI}))}; }"""
def swings(r):
    ups,peaks,m,last=[],[],0,None
    for i in range(1,len(r)):
        if r[i-1]*r[i]<=0 and r[i]!=0:
            if last is not None: peaks.append(m)
            m=0; last=i
            if r[i]>0: ups.append(i/20)
        m=max(m,abs(r[i]))
    return ups,peaks
def rate(u): return (u[-1]-u[0])/(len(u)-1) if len(u)>1 else float("nan")
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); pg={}
    for k,root in roots.items():
        x=b.new_page(); x.set_content("<canvas></canvas>")
        for f in ("units.js","projection.js","shipview.js","shipgl.js"): x.add_script_tag(path=str(root/"client"/f))
        pg[k]=x
    for ship in ("frigate-36","seventy-four","brig","cutter"):
        P=part(ship); print(f"\n== {ship}: beam {P.beam_m} m, GM {P.gm_m} m: the engine's own roll period {P.roll_period_s:.2f} s")
        for name,(h,w,sp) in SEAS.items():
            for deg,where in ((90,"beam"),(0,"head")):
                frm=math.radians(deg); sf=frm+math.radians(20); th,tw=4*math.sqrt(h),6*math.sqrt(w)
                r=N(sea_m=h,sea_from_rad=frm,swell_m=w,swell_period_s=tw,swell_from_rad=sf)
                roll,_p,heave=Motion(P).targets(N(reading=lambda r=r:r,sea_period_s=th),0.0)
                rows=[]
                for seed in (1805,7,42):
                    sea=dict(SeaCarry(seed).at(1000,dict(sea_m=h,sea_from=frm,sea_period_s=th,swell_m=w,swell_from=sf,swell_period_s=tw,roll_deg=roll,heave_m=heave,roll_period_s=P.roll_period_s),(sp,0.0)))
                    sea["length_m"]=P.length_m; sea["roll_doctrine"]=None; rows.append({k:x.evaluate(JS,[sea,sp]) for k,x in pg.items()})
                print(f"{name:18} {where} engine {roll:5.2f} deg; served peaks: sea {th:.1f} s, swell {tw:.1f} s")
                for k in pg:
                    out=[]
                    for q in rows:
                        u,pk=swings(q[k]["r"][:2400]); U,PK=swings(q[k]["r"])
                        out.append((rate(u),rate(U),min(pk),st.median(pk),max(pk)))
                    wv=rows[0][k]["w"]; tot=sum(v["amp"]**2 for v in wv); wv.sort(key=lambda v:-v["amp"])
                    near=sum(v["amp"]**2 for v in wv if .8*P.roll_period_s<=v["met"]<=1.25*P.roll_period_s)/tot
                    print(f"   {k:5} period 2 min "+"/".join(f"{o[0]:.1f}" for o in out)+"  20 min "+"/".join(f"{o[1]:.1f}" for o in out)+"  swings "+" ".join(f"{o[2]:.2f}-{o[3]:.2f}-{o[4]:.2f}" for o in out)+f"  near her own {100*near:.0f}%  most from "+", ".join(f"{v['met']:.1f}s({100*v['amp']**2/tot:.0f}%,{v['len']:.0f}m)" for v in wv[:3]),flush=True)
    b.close()
