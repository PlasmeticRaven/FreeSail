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
if os.environ.get("ACCTFIX"):
    import acctfix; acctfix.install()
NEAR=[]; OL=C.Captain._land_in_the_way if hasattr(C.Captain,"_land_in_the_way") else None
if OL is not None:
    def liw(self,p,leg):
        r=OL(self,p,leg)
        if r: NEAR.append([round(p.tick/3600,2),self.world.ship.name,leg.words[:50],bool(self._business.get(C.NO_WAY))])
        return r
    C.Captain._land_in_the_way=liw
def acc(h):
    n=getattr(h,"navigation",None); a=n.account_now() if n is not None else None
    return None if a is None else round(bearing_and_distance(h.position,a)[1]/1852,1)
LED=[]
if hasattr(B.FarCaptain,"_way"):
    O=B.FarCaptain._way
    def way(self,planner,intent,departing,told=False):
        r=O(self,planner,intent,departing,told); 
        if getattr(self,"led",False) or r[1]: LED.append([self.vessel.world.clock.tick if hasattr(self.vessel,"world") else None,self.vessel.name,intent.words[:60],bool(r[1])])
        return r
    B.FarCaptain._way=way
SLEEPS=[]; WAKES=[]
import freesail.world.crews as KK
_D,_F=KK.demote,KK._to_full
def dem_(world,v):
    h=v.crew
    if h is not None and h.shape=="full" and h.navigation is not None: SLEEPS.append([round(world.clock.tick/3600,3),v.name,h.navigation._n])
    return _D(world,v)
def full_(v):
    n=v.crew.navigation._n if v.crew.navigation is not None else None; r=_F(v); WAKES.append([round(v.crew.clock.tick/3600,3),v.name,n,None,v.crew]); return r
KK.demote,KK._to_full=dem_,full_
sf=load_scenario(f"data/scenarios/{scen}.yaml"); w=make_scenario_world(sf, seed=int(os.environ["SEED"]) if os.environ.get("SEED") else None); begin(w,sf)
AG={}; OFF={}; PL=[]; DET={}
def name(h): return getattr(getattr(h,"ship",None),"name",None) or h.id
while w.clock.tick<hours*3600:
    w.run(60); t=w.clock.tick; me=w.players if w.players is not None else w.own
    for h in w.hulls.values():
        ag=bool((getattr(h.ship,"extra",None) or {}).get("aground")); k=name(h)
        if ag and k not in AG:
            d=w.chart.depth_at(h.position) if w.chart is not None and h.position is not None else None; cap=getattr(h,"captain",None)
            AG[k]={"h":round(t/3600,2),"at":C.plain_position(h.position),"depth":None if d is None else round(d,1),"from_player_nm":round(bearing_and_distance(me.position,h.position)[1]/1852,2),"state":getattr(cap,"state",None),"intent":str(getattr(getattr(cap,"intent",None),"words",""))[:70],"anchored":bool(h.at_anchor),"lost":False,"off":None}
        if k in AG and not ag and AG[k]["off"] is None: AG[k]["off"]=round(t/3600,2)
        if k in AG and getattr(h,"ship_lost",False): AG[k]["lost"]=True
    for v in w.sea_vessels.vessels:
        if v.detail!=DET.get(v.id): DET[v.id]=v.detail; OFF.setdefault("detail",[]).append([round(t/3600,2),v.name,v.detail,next((acc(h) for h in w.hulls.values() if name(h)==v.name),None)])
    for x in WAKES:
        if x[3] is None and t>=x[0]*3600+60: x[3]=acc(x[4]) if x[4].shape=="full" else "asleep again"
    if t%3600==0: PL.append([t,w.log.digest()[:16],sorted([v.id,None if v.position is None else round(v.position.lat_deg,6),None if v.position is None else round(v.position.lon_deg,6)] for v in w.sea_vessels.vessels),sorted([name(h),None if h.position is None else round(h.position.lat_deg,6),None if h.position is None else round(h.position.lon_deg,6)] for h in w.hulls.values())])
r={"scen":scen,"mode":mode,"aground":AG,"led":LED[:40],"near_guard":NEAR,"sleeps":SLEEPS,"wakes":[x[:4] for x in WAKES],"detail":OFF.get("detail",[])[:300],"places":PL,"wall":round(time.time()-t0)}
json.dump(r,open(out,"w")); print(scen,mode,r["wall"],json.dumps(AG,ensure_ascii=False),"led",len(LED),"near guard",NEAR[:6],"sleeps",len(SLEEPS),"empty",[x for x in SLEEPS if x[2]==0],"wakes again",[x[:4] for x in WAKES],"woken with the account out",[d for d in OFF.get("detail",[]) if d[2]=="crewed" and (d[3] or 0)>2.0],flush=True)
