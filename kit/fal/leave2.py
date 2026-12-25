"""A merchant captain out of PORT, bound for TO. python3 leave.py ROOT PORT TO SHIP FROM KN asis|inner [HOURS] [REGION]"""
import sys,os,tempfile,yaml
root,port,to,ship,wf,kn,V=sys.argv[1:8]; H=float(sys.argv[8]) if len(sys.argv)>8 else 14; reg=sys.argv[9] if len(sys.argv)>9 else "channel-mid"
sys.path.insert(0,root); os.chdir(root)
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.world.geo import bearing_and_distance as bd, Position as P
from freesail.world.chart import load_chart
from freesail.world.ports import load_port,port_files
import freesail.world.captains as C
c=load_chart("atlantic-east"); pt=load_port(port_files()[port],c); a=pt.anchorage.position
if V=="inner":
    own=C.Planner._port_track
    def track(self,p,which):
        legs=own(self,p,which)
        if which=="to_sea":
            far=bd(p.anchorage.position,p.outer_road.position)[1]
            for l in legs:
                if l.kind=="to" and bd(p.anchorage.position,l.position)[1]<=far+1.0: l.reached_nm=min(l.reached_nm,0.4)
        return legs
    C.Planner._port_track=track
d=yaml.safe_load(open("data/scenarios/merchant-intent.yaml"))
d["ship"]["file"]=f"data/ships/{ship}.yaml"; d.pop("ships",None); d.pop("world_orders",None)
d["position"]={"lat_deg":a.lat_deg,"lon_deg":a.lon_deg}; d["region"]=reg; d["ports"]=[port,to.lower(),"falmouth"] if to.lower()!="falmouth" else [port,"falmouth"]; d["papers"].pop("price_lists",None)
d["intent"]=f"bound for {to}"; d["intent"]=f"trade tin from {pt.name} to {to}"
d["weather"]={"wind":[{"at":"1805-06-12T05:00","from_deg":float(wf),"knots":float(kn),"air_mass":"neutral"}]}; d["wind"]={"gustiness":0.0,"variability":0.0}
f=tempfile.mktemp(suffix=".yaml",dir=root+"/data/scenarios"); open(f,"w").write(yaml.safe_dump(d,sort_keys=False,allow_unicode=True))
try: sf=load_scenario(f)
finally: os.unlink(f)
w=make_scenario_world(sf,seed=7); begin(w,sf); end="under way"
far=bd(a,pt.outer_road.position)[1]+2500
for k in range(int(H*60)):
    w.run(60); L=list(w.log)[-60:]
    g=[e for e in L if e.kind=="ship.aground"]
    if g: end="AGROUND: "+g[-1].text[:90]; break
    if bd(w.position,a)[1]>far: end="clear out"; break
sh=[(e.tick,e.text[:60]) for e in w.log if e.text and e.text.startswith("Shaped a course")]
print(V,port,ship,wf,kn,"|",end,"at",w.clock.tick,"%.4f %.4f"%(w.position.lat_deg,w.position.lon_deg),"|",sh[:4],flush=True)
