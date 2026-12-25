"""A merchant captain out of Carrick Road, or in for it, by the port's file. python3 way.py ROOT SHIP out|in FROM KN [HOURS]"""
import sys,os,copy
root,ship,way,wf,kn=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),float(sys.argv[5]); H=float(sys.argv[6]) if len(sys.argv)>6 else 4
sys.path.insert(0,root); os.chdir(root)
import yaml,tempfile
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.world.geo import bearing_and_distance as bd, Position as P
d=yaml.safe_load(open("data/scenarios/merchant-intent.yaml"))
d["ship"]["file"]=f"data/ships/{ship}.yaml"; d.pop("ships",None); d.pop("world_orders",None)
d["weather"]={"wind":[{"at":"1805-06-12T05:00","from_deg":wf,"knots":kn,"air_mass":"neutral"}]}
d["wind"]={"gustiness":0.0,"variability":0.0}
if way=="in":
    d["position"]={"lat_deg":50.03,"lon_deg":-4.965}; d["intent"]="bound for Falmouth"; d["start"]="1805-06-12T09:00"; d["orders"]=["set plain sail"]; d["ship"]["heading_deg"]=330; d["ship"]["speed_kn"]=3
f=tempfile.mktemp(suffix=".yaml",dir=root+"/data/scenarios"); open(f,"w").write(yaml.safe_dump(d,sort_keys=False,allow_unicode=True))
try:
    sf=load_scenario(f)
finally: os.unlink(f)
V=sys.argv[7] if len(sys.argv)>7 else "asis"
import freesail.world.captains as C
own=C.Planner._port_track
MARK="50 08.54 N 5 01.50 W"
def track(self,port,which):
    if port.id=="falmouth":
        t=dict(port.tracks); base={"to_sea":[x for x in t["to_sea"] if x!=MARK],"in":["carrick-road"]}
        t.update(base)
        if V.startswith("course"): object.__setattr__(port.pilot,"course_out_deg",158.0)
        if V in("in","inner") or V.startswith("course"): t["in"]=[MARK]+base["in"]
        if V=="inner": t["to_sea"]=[MARK]+base["to_sea"]
        try: port.tracks.clear(); port.tracks.update(t)
        except Exception: object.__setattr__(port,"tracks",t)
    legs=own(self,port,which)
    if V=="inner" and which=="to_sea":
        k=next((i for i,l in enumerate(legs) if l.kind=="out"),0)
        for l in legs[:k]: l.reached_nm=0.4
    return legs
if V!="asis": C.Planner._port_track=track
w=make_scenario_world(sf,seed=7)
if V.startswith("course"):
    q=w.ports.ports["falmouth"].pilot; object.__setattr__(q,"course_out_deg",float(V[6:] or 158))
begin(w,sf)
R=w.chart.features["black-rock-falmouth"].position; near=(9e9,0); end="under way"
for k in range(int(H*360)):
    w.run(10); p=w.position; r=bd(p,R)[1]
    if r<near[0]: near=(r,w.clock.tick)
    g=getattr(w,"aground",None)
    if way=="out" and p.lat_deg<50.11: end="clear out"; break
    if k%6==0:
        L=list(w.log)[-40:]; g=[e for e in L if e.kind=="ship.aground" and "vessel" not in str(e.data or {})]
        if g: end="AGROUND: "+g[-1].text[:80]; break
    if way=="in" and bd(p,P(50.1631,-5.0345))[1]<700: end="in the Road"; break
ev=[(e.tick,e.text) for e in w.log if any(s in (e.text or "") for s in("aground","takes the ground","took the ground","strikes","anchor holds","The anchor is down","brought up","Black Rock"))]
print("%-5s"%V,way,ship,int(wf),int(kn),os.path.basename(root),"| nearest the rock %d m at %d | %s at %d, %.4f %.4f"%(near[0],near[1],end,w.clock.tick,w.position.lat_deg,w.position.lon_deg),"|",[(e.tick,e.text[:70]) for e in w.log if e.text and ("tand out" in e.text or "elm" in e.kind) and e.tick>13000][:4] if way=="out" else [(t,x[:60]) for t,x in ev][-2:],flush=True)
