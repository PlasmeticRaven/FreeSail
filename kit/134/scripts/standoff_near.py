"""Fault 170: is the game's captain safer standing off than sailing on? The brig put 6 miles short
of where her plan crosses the land, bound there. Run in each tree (cwd). 
Usage: standoff_near.py CASES.json OUT.jsonl [mk region...]"""
import sys, os, json, math, random
sys.path.insert(0, os.getcwd())
from multiprocessing import Pool
from datetime import datetime
import yaml
from freesail import units
NM=units.NAUTICAL_MILE
HOURS=float(os.environ.get("HOURS","8")); CASES=int(os.environ.get("CASES","3"))
def world(reg,pos,wd,kn,ship="data/ships/brig.yaml"):
    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    return make_world(7,ship,Scenario(start_time=datetime(1805,6,12,6,0),wind_from_deg=wd,wind_speed_kn=kn,gustiness=0.0,variability=0.0,ship_heading_deg=(wd+90)%360,position={"lat_deg":pos[0],"lon_deg":pos[1]},region=reg,nation="britain"))
def mk(a):
    reg,b=a
    import freesail.world.captains as C
    from freesail.world.geo import Position, bearing_and_distance, destination
    from freesail.world.brains import _plan_of_legs
    w=world(reg,((b["south"]+b["north"])/2,(b["west"]+b["east"])/2),270.0,10.0,"data/ships/cutter.yaml")
    pl=C.Planner(w); ch=w.chart; r=random.Random(77); got=[]
    ps=[p for p in w.dealings.ports.values() if b["south"]<=p.anchorage.position.lat_deg<=b["north"] and b["west"]<=p.anchorage.position.lon_deg<=b["east"]]
    import time; t0=time.time()
    for _ in range(3000):
        if len(got)>=CASES or not ps or time.time()-t0>75: break
        p=Position(round(r.uniform(b["south"],b["north"]),2),round(r.uniform(b["west"],b["east"]),2))
        d=ch.depth_at(p); c=ch.coast_distance(p)
        if d is None or d<15 or c is None or not 5*NM<=c[0]<=25*NM: continue
        port=r.choice(ps)
        try: legs=pl.legs_for(C.read_intent(w,f"bound for {port.name}"),p,"")
        except Exception: continue
        at=p
        for q in legs:
            if q.kind=="to":
                h=ch.line_shore(at,q.position,units.CABLE,skip_start_m=units.CABLE,skip_end_m=units.CABLE)
                if h is not None and h[2]:
                    brg,far=bearing_and_distance(at,h[1])
                    if far<7*NM: break
                    s=destination(at,brg,far-6*NM); rm=ch.coast_distance(s); dd=ch.depth_at(s)
                    if rm is None or rm[0]<2*NM or dd is None or dd<15: break
                    # the plan from there crosses too
                    from freesail.world.ships import land_crossing
                    if not land_crossing(w,s,_plan_of_legs(pl.legs_for(C.read_intent(w,f"bound for {port.name}"),s,""))): break
                    if pl.in_a_ports_water(s): break
                    if any(g["port"]==port.name for g in got): break
                    got.append({"reg":reg,"pos":(s.lat_deg,s.lon_deg),"port":port.name,"shore":round(rm[1]),"room0":round(rm[0]/NM,2),"cross":C.plain_position(h[1]),"leg":q.words}); break
            at=q.position
    return got
WINDS=[("on",16.0),("on",30.0),("on",38.0),("along",30.0)]
def run(a):
    c,how,kn=a
    import freesail.world.captains as C
    wd=(c["shore"]+{"on":180,"along":90,"off":0}[how])%360
    rec=dict(c)|{"how":how,"kn":kn,"wind":wd}
    try:
        w=world(c["reg"],c["pos"],wd,kn); e=w.world_order(f'captain: intent bound for {c["port"]} [reason: a test]',"the test"); rec["given"]=e.data.get("result"); 
        offl=99; offt=0; offn=0; found=None; plans=[]; NW=getattr(C,'NO_WAY','x'); least=99; t0=0; states=[]; shoal=99; n=0; tr=[]; ag=None; said=None
        while w.clock.tick<HOURS*3600:
            w.run(300); t=w.clock.tick
            rm=w.chart.coast_distance(w.position)[0]/NM; dp=w.chart.depth_at(w.position)
            if rm<least: least,t0=rm,t
            if dp is not None: shoal=min(shoal,dp)
            nw=NW in w.captain._business
            if nw:
                offn+=1
                if rm<offl: offl,offt=rm,t
            elif offn and found is None: found=t
            st=w.captain.state
            if not states or states[-1][1]!=st: states.append((t,st))
            for x in w.log[n:]:
                if "aground" in x.kind or "strikes the ground" in x.text or "took the ground" in x.text: ag=ag or (x.tick,x.text[:100])
                if x.kind=="captain.plan" and "no way round" in x.text: said=said or x.tick
            n=len(w.log)
            if t%3600==0: tr.append(round(rm,1))
            if ag or w.at_anchor: break
        rec|={"off_least":round(offl,2),"off_least_t":offt,"off_min":offn*5,"found":found,"off_at_end":NW in w.captain._business,"least":round(least,2),"least_t":t0,"shoal":round(shoal,1),"aground":ag,"said":said,"states":states[:14],"room_h":tr,"end":C.plain_position(w.position),"anchor":bool(w.at_anchor),"t_end":w.clock.tick}
    except Exception as e: rec["err"]=repr(e)[:300]
    return rec
if __name__=="__main__":
    P=int(os.environ.get("NPROC","2"))
    if len(sys.argv)>3 and sys.argv[3]=="mk":
        m=yaml.safe_load(open("data/charts/manifest.yaml")); R=m.get("regions") or m
        with Pool(P) as p: got=[x for g in p.imap_unordered(mk,[(k,R[k]["bounds"]) for k in sys.argv[4:]]) for x in g]
        json.dump(got,open(sys.argv[1],"w"),indent=0); [print(g) for g in got]; sys.exit()
    cs=json.load(open(sys.argv[1])); jobs=[(c,h,k) for (h,k) in WINDS for c in cs]
    with open(sys.argv[2],"a") as f, Pool(P,maxtasksperchild=2) as p:
        for r in p.imap_unordered(run,jobs): f.write(json.dumps(r)+"\n"); f.flush(); print(r["reg"],r["port"],r["how"],r["kn"],"least",r.get("least"),"aground",r.get("aground"),"off_least",r.get("off_least"),"off_min",r.get("off_min"),"found",r.get("found"),"said",r.get("said"),r.get("err",""),flush=True)
