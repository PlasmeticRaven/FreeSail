import sys,os,time
tree,what,wind=sys.argv[1],sys.argv[2],float(sys.argv[3]); cap=int(sys.argv[4]) if len(sys.argv)>4 else 0
os.chdir(tree); sys.path.insert(0,tree)
from datetime import datetime
import tests.test_brains as TB
from freesail.core.world import Scenario
from freesail.api.session import make_world
from freesail.world import crews,brains as B
from freesail.world.geo import bearing_and_distance as bd
if not cap: crews.CREWED_CAP=0
def wat(lat,lon,ship=TB.FRIGATE,**kw):
    return make_world(7,ship,Scenario(start_time=datetime(1805,6,12,4,0),wind_from_deg=270.0,wind_speed_kn=wind,gustiness=0.0,variability=0.0,position={"lat_deg":lat,"lon_deg":lon},region="channel-west",ports=["falmouth","plymouth","brest"],nation="britain",**kw))
TB.world_at=wat; put=TB.put
def hist(v): return [(t,s) for t,s in v.brain.history][:14] if v.brain else None
if what.startswith("gain"):
    f=float(what[4:]); w=wat(49.0,-6.5); w.submit("set plain sail"); w.submit("heave to")
    m=put(w,"merchant brig","britain","49 40 N 5 20 W","bound for Falmouth","bound for Falmouth",name="Betsey"); m.sailing_factor=f
    c=put(w,"schooner","france","49 39 N 5 21 W" if len(sys.argv)<6 else sys.argv[5].replace("_"," "),"cruise off the Lizard within 20 miles","cruise off the Lizard within 20 miles",name="Renard")
    for h in range(1,49):
        w.run(1800)
        if h%2==0 or m.nation!="britain": print(h/2,"dist %.2f nm"%(bd(m.position,c.position)[1]/1852),"m %.2f %s c %.2f %s"%(m.speed_kn,m.state,c.speed_kn,c.state),flush=True)
        if m.nation!="britain" or m.done: break
    print("M",hist(m));print("C",hist(c)); print("taken",m.nation)
elif what.startswith("chase"):
    w=wat(49.0,-6.5); w.submit("set plain sail"); w.submit("heave to")
    mpos,cpos={"chase-lee":("49 40 N 5 20 W","49 40 N 5 27 W"),"chase-wind":("49 40 N 5 27 W","49 40 N 5 20 W"),"chase-abeam":("49 42 N 5 25 W","49 38 N 5 25 W"),"chase-close":("49 40 N 5 20 W","49 39 N 5 21 W")}[what]
    m=put(w,"merchant brig","britain",mpos,"bound for Falmouth","bound for Falmouth",name="Betsey")
    c=put(w,"brig-sloop","france",cpos,"bound for Brest","bound for Brest",name="Renard")
    for h in range(1,15):
        w.run(3600)
        print(h,"dist %.2f nm"%(bd(m.position,c.position)[1]/1852),"m %.2f kn %s %s/%s"%(m.speed_kn,round(m.heading_deg),m.state,m.detail),"run %.1f"%(m.distance_run_m/1852),"| c %.2f kn %s %s/%s"%(c.speed_kn,round(c.heading_deg),c.state,c.detail),"run %.1f"%(c.distance_run_m/1852),flush=True)
        if m.nation=="france" and h>3 : break
    print("M",hist(m));print("C",hist(c)); print("taken",m.nation)
elif what=="passage":
    w=wat(49.0,-6.5); w.submit("set plain sail"); w.submit("heave to")
    vs=[put(w,"merchant brig","britain",p,g,i,name=n) for p,g,i,n in (("49 55 N 5 20 W","bound for Falmouth","bound for Falmouth","LeadToFal"),("49 40 N 4 40 W","bound for Falmouth","bound for Falmouth","BeatToFal"),("50 05 N 4 30 W","bound for Plymouth","bound for Plymouth","ToPly"),("48 15 N 5 05 W","bound for Brest","bound for Brest","ToBrest"))]
    ch=getattr(w,"chart",None)
    for h in range(1,25):
        w.run(3600)
        if h%3==0: print(h," | ".join("%s %.2f,%.2f %.2fkn run %.1f %s%s"%(v.name,v.position.lat_deg,v.position.lon_deg,v.speed_kn,v.distance_run_m/1852,v.state," DONE" if v.done else "") for v in vs),flush=True)
elif what=="convoy":
    import tests.test_squadrons as TS
    TS.world_at=wat
    w,sq,harpy=TS.convoy_world(cap=cap)
    for h in range(1,13):
        w.run(3600)
        e=TS.off_station_m(w,sq)
        print(h,"harpy %.2fkn cap %s run %.1f done %s"%(harpy.speed_kn,getattr(harpy,"pace_cap_kn",None) and round(harpy.pace_cap_kn,2),harpy.distance_run_m/1852,harpy.done),{k:round(x) for k,x in e.items()},"strag",dict(sq.stragglers) if sq.stragglers else None,"members",len(sq.members),flush=True)
        if harpy.done: break
elif what=="six":
    import tests.test_known_truths as T, yaml
    from freesail.world import scenarios as Sn
    src=T.CONVOY_SIX
    d=yaml.safe_load(open(src)); 
    def sub(x):
        if isinstance(x,dict):
            for k in list(x):
                if k in("wind_speed_kn",): x[k]=wind
                else: sub(x[k])
    sub(d)
    if "wind" in d: print("windkey",d["wind"]); 
    print({k:v for k,v in d.items() if k!="ships"})
    p=f"SCRATCH/la49/six-{wind}.yaml"; yaml.safe_dump(d,open(p,"w"))
    w=T._scenario_world(p); sq=w.squadrons.find("the Falmouth trade")
    for h in range(1,9):
        w.run(3600); e=T._off_station_m(w,sq)
        pr=[v for v in w.vessels.vessels if v.id not in sq.members]
        print(h,"ship %.2fkn"%(w.ship.dyn.u*1.944),{k:round(x) for k,x in e.items()},"kn",{m:round(w.vessels.get(m).speed_kn,2) for m in sq.others()},"strag",sq.stragglers or None,[(v.name,v.state,v.detail,round(v.speed_kn,2),round(bd(v.position,w.position)[1]/1852,1)) for v in pr],flush=True)
