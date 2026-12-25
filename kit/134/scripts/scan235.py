"""Carried fault 235, a reading: every set of ships (no prizes) in the shipped worlds, by the hour, on the trunk:
where a leader comes within a port's water or to an anchor, and what becomes of each member (at full detail or far;
over the land; aground). Usage (cwd = tree): scan235.py OUT HOURS files..."""
import sys, os, json; sys.path.insert(0,os.getcwd())
from multiprocessing import Pool
H=float(sys.argv[2])
def job(path):
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    from freesail.world.geo import bearing_and_distance as bd
    import freesail.world.captains as C
    sf=load_scenario(path); w=make_scenario_world(sf); begin(w,sf); ev=[]; seen={}; sets={}
    ports=w.dealings.ports
    def port_at(p):
        for q in ports.values():
            if bd(p,q.anchorage.position)[1]<=bd(q.anchorage.position,q.outer_road.position)[1]+1852: return q.name
        return ""
    while w.clock.tick<H*3600:
        w.run(300); t=w.clock.tick
        for s in w.squadrons.sets:
            if not s.others() or set(s.others())<=set(s.prizes): continue
            sets[s.id]=(s.words(w),s.goal)
            ld=w.vessels.get(s.commander)
            if ld is None: continue
            lw=port_at(ld.position); la=bool(getattr(getattr(ld,"crew",None),"at_anchor",False) or (ld.plan and ld.plan[0][0]=="anchor"))
            for m in s.others():
                if m in s.prizes: continue
                b=w.vessels.get(m)
                if b is None or b.done: continue
                near=b.crew is not None; d=w.chart.depth_at(b.position); ag=bool(near and b.crew.ship.extra.get("aground"))
                k=(s.id,m); st=("leader at anchor" if la else "leader in "+lw if lw else "leader at sea","near" if near else "far","AGROUND" if ag else "over the land" if d is not None and d<0 else "afloat")
                if seen.get(k)!=st: seen[k]=st; 
                else: continue
                if st[0]!="leader at sea" or st[2]!="afloat" or st[1]=="near": ev.append((t,s.name,ld.name,b.name,*st,C.plain_position(b.position),round(w.chart.coast_distance(b.position)[0]/1852,1)))
    return path,sets,ev
if __name__=="__main__":
    with open(sys.argv[1],"a") as f, Pool(int(os.environ.get("NPROC","1")),maxtasksperchild=1) as p:
        for path,sets,ev in p.imap_unordered(job,sys.argv[3:]):
            print("=====",path,file=f)
            for k,v in sets.items(): print("  SET",k,v,file=f)
            for e in ev: print("  ",*e,file=f)
            f.flush()
