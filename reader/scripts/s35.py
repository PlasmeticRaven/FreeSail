"""a ship in or out of a port with a figure in a COPY of the port's file"""
import sys,json,re,tempfile,math,time,shutil
from pathlib import Path
from datetime import datetime
from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import captains as C, ports as P
from freesail.world.geo import Position, bearing_and_distance, destination
import yaml
SH={"schooner":"data/ships/topsail-schooner.yaml","frigate":"data/ships/frigate-36.yaml","brig":"data/ships/brig.yaml","cutter":"data/ships/cutter.yaml"}
CH="50.1424 N 5.0250 W"
def nm(a,b): return bearing_and_distance(a,b)[1]/1852
ORIG=P.port_files
def copy_of(port,near_in,near_out,falmouth_mark=True):
    src=ORIG()[port]; doc=yaml.safe_load(src.read_text())
    if port=="falmouth" and falmouth_mark:
        for k in ("in","to_sea"): doc["tracks"][k]=[CH,*doc["tracks"][k]]
    tn=doc.get("track_notes") or {}
    for k,v in (("in",near_in),("to_sea",near_out)):
        if v is not None: tn[k]={**(tn.get(k) or {}),"reached_nm":v}
    if tn: doc["track_notes"]=tn
    d=Path(tempfile.mkdtemp()); f=d/src.name; f.write_text(yaml.safe_dump(doc,allow_unicode=True)); return f
def swap(port,f):
    def pf(root=P.PORTS_DIR): return {**ORIG(root),port:f}
    P.port_files=pf
def doc(port): return yaml.safe_load(P.port_files()[port].read_text())
def region(port): return "channel-west"
def REG(port):
    from freesail.world.chart import Chart
    return None
def berth(port):
    d=doc(port)["anchorage"]
    if d.get("lat_deg") is not None: return Position(float(d["lat_deg"]),float(d["lon_deg"]))
    return C._mark(world(port,Position(50.0,-5.0),270,region=region(port)),str(d["feature"]))[1]
def world(port,at,wind,kn=14,ship="schooner",hour=5,head=None,seed=7,others=("brest",),minute=0,region=None):
    kw={"region":region} if region else {}
    sc=Scenario(start_time=datetime(1805,6,12,hour,minute),wind_from_deg=float(wind),wind_speed_kn=float(kn),gustiness=0.0,variability=0.0,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},ports=[port,*[o for o in others if o!=port]],ship_heading_deg=float(wind if head is None else head),**kw)
    return make_world(seed,SH[ship],sc)
def watch(w,secs,stop,limit=240,step=10):
    t0=time.time(); tr=[]; c=w.captain
    for _ in range(int(secs/step)):
        w.run(step); a=w.navigation.account_now() if w.navigation else None
        tr.append((w.clock.tick,w.position,c.leg_i,a,c.state,bool(c._business.get("stands_on"))))
        if w.ship.extra.get("aground"): return tr,"AGROUND"
        s=stop(w)
        if s: return tr,s
        if time.time()-t0>limit: return tr,"my time limit"
    return tr,"time out"
def tell(w,tr,end,legs):
    c=w.captain; out=[]
    for i,lg in enumerate(legs):
        if lg.kind not in ("channel","to","out") : continue
        near=min((nm(p,lg.position),t) for t,p,*_ in tr); first=next((t for t,_p,li,*_ in tr if li>i),None)
        at=next((nm(p,lg.position) for t,p,li,*_ in tr if li>i),None)
        out.append(f"{i}:{lg.kind}/{lg.reached_nm:g} near {near[0]:.2f}@{near[1]} "+(f"passed@{first} {at:.2f} off" if first else "NOT PASSED"))
    sh=[(e.tick,e.text[:150]) for e in w.log if e.text.startswith("Shaped a course")]
    on=[t for t,*_r,s in tr if s]
    print(f"   {end} at {tr[-1][0]}, leg {c.leg_i}/{len(legs)} state {c.state}; shaped {len(sh)}; stands on {len(on)*10} s\n      "+"\n      ".join(out[:8]))
    return sh
def sailing_out(port,wind,near,dest,ship="schooner",hour=5,kn=14,secs=9000,mark=True,at=None,course=None,verbose=False,seed=7,limit=240,prep=None):
    swap(port,copy_of(port,near,near,mark)); 
    at=at or berth(port); w=world(port,at,wind,kn,ship,hour,seed=seed,region=region(port)); pt=w.dealings.ports[port]
    if course: pt.pilot.course_out_deg=course
    w.run(10); w.submit("let go the best bower"); w.run(300)
    if prep: prep(w)
    w.captain.set_intent(dest); legs=[]
    n=len(C.Planner(w)._port_track(pt,"to_sea"))
    ch=[i for i,l in enumerate(C.Planner(w)._port_track(pt,"to_sea")) if l.kind=="channel"]
    tr,end=watch(w,secs,lambda w:"clear to sea" if w.captain.legs and w.captain.leg_i>=((max(ch)+2) if ch else n-1) and nm(w.position,at)>2 else None,limit)
    print(f"OUT {port} wind {wind} {kn}kn {ship} figure {near} -> {dest}"); sh=tell(w,tr,end,w.captain.legs[:n])
    if verbose or end!="clear to sea":
        for s in sh[:14]: print("        ",*s)
        for e in list(w.log)[-6:]: print("         ..",e.tick,e.kind,e.text[:130])
    return w,tr,end
