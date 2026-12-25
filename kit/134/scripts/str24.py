"""Package 150's strandings: a shipped scenario sailed with no orders; every hull that takes the ground, when and
where; every far ship that goes over the land; the hourly places. cwd = tree. str24.py OUT.json SCENARIO HOURS plain|look"""
import sys, os, json, time
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import freesail.world.captains as C
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance
out,scen,hours,mode=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]; t0=time.time()
if mode=="look":
    import f198c; f198c.install("act")
import freesail.world.brains as B
LED=[]
if hasattr(B.FarCaptain,"_way"):
    O=B.FarCaptain._way
    def way(self,planner,intent,departing,told=False):
        r=O(self,planner,intent,departing,told); 
        if getattr(self,"led",False) or r[1]: LED.append([self.vessel.world.clock.tick if hasattr(self.vessel,"world") else None,self.vessel.name,intent.words[:60],bool(r[1])])
        return r
    B.FarCaptain._way=way
sf=load_scenario(f"data/scenarios/{scen}.yaml"); w=make_scenario_world(sf); begin(w,sf)
AG={}; OFF={}; PL=[]; DET={}
def name(h): return getattr(getattr(h,"ship",None),"name",None) or h.id
while w.clock.tick<hours*3600:
    w.run(60); t=w.clock.tick; me=w.players if w.players is not None else w.own
    for h in w.hulls.values():
        ag=bool((h.ship.extra or {}).get("aground")); k=name(h)
        if ag and k not in AG:
            d=w.chart.depth_at(h.position); cap=getattr(h,"captain",None)
            AG[k]={"h":round(t/3600,2),"at":C.plain_position(h.position),"depth":None if d is None else round(d,1),"from_player_nm":round(bearing_and_distance(me.position,h.position)[1]/1852,2),"state":getattr(cap,"state",None),"intent":str(getattr(getattr(cap,"intent",None),"words",""))[:70],"anchored":bool(h.at_anchor),"lost":False,"off":None}
        if k in AG and not ag and AG[k]["off"] is None: AG[k]["off"]=round(t/3600,2)
        if k in AG and getattr(h,"ship_lost",False): AG[k]["lost"]=True
    for v in w.sea_vessels.vessels:
        if v.detail!=DET.get(v.id): DET[v.id]=v.detail; OFF.setdefault("detail",[]).append([round(t/3600,2),v.name,v.detail])
    if t%3600==0: PL.append([t,w.log.digest()[:16],sorted([v.id,round(v.position.lat_deg,6),round(v.position.lon_deg,6)] for v in w.sea_vessels.vessels),sorted([name(h),round(h.position.lat_deg,6),round(h.position.lon_deg,6)] for h in w.hulls.values())])
r={"scen":scen,"mode":mode,"aground":AG,"led":LED[:40],"detail":OFF.get("detail",[])[:80],"places":PL,"wall":round(time.time()-t0)}
json.dump(r,open(out,"w")); print(scen,mode,r["wall"],json.dumps(AG,ensure_ascii=False),"led",len(LED),flush=True)
