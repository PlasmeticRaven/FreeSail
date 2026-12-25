import sys,os,json; sys.path.insert(0,"/scratch"); sys.path.insert(0,os.getcwd())
import standoff_near as N, freesail.world.captains as C
from freesail import units
c=[x for x in json.load(open("/scratch/near_c9.json")) if x["port"]==sys.argv[1]][0]
how,kn,end=sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); wd=(c["shore"]+{"on":180,"along":90}[how])%360
w=N.world(c["reg"],c["pos"],wd,kn); w.world_order(f'captain: intent bound for {c["port"]} [reason: a test]',"the test"); n=0
while w.clock.tick<end:
    w.run(600)
    for x in w.log[n:]:
        if x.kind.startswith(("captain","helm","ship.aground","ship.hove","ship.filled","lookout.land","order.accepted","evolution.started")) or "ground" in x.text: print("  ",x.tick,x.kind,"|",str(x.actor)[:40],"|",x.text[:190])
    n=len(w.log)
    if w.clock.tick%1800==0: print(w.clock.tick,C.plain_position(w.position),"room",round(w.chart.coast_distance(w.position)[0]/1852,2),"depth",round(w.chart.depth_at(w.position),1),w.captain.state,"nw",w.captain._business.get(C.NO_WAY),"legs",[q.words for q in w.captain.legs][:3])
