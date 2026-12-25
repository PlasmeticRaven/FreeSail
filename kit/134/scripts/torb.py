import sys,os,json; sys.path.insert(0,"/scratch"); sys.path.insert(0,os.getcwd())
import standoff_near as N, freesail.world.captains as C
from freesail import units
c=[x for x in json.load(open("/scratch/near_c9.json")) if x["port"]==sys.argv[1]][0]
kn=float(sys.argv[2]); wd=(c["shore"]+180)%360; a,b=int(sys.argv[3]),int(sys.argv[4])
w=N.world(c["reg"],c["pos"],wd,kn); w.world_order(f'captain: intent bound for {c["port"]} [reason: a test]',"the test"); w.run(a); n=len(w.log); import math
while w.clock.tick<b:
    w.run(300); d=w.ship.dyn
    sails=[s.id for s in w.ship.sails if getattr(s,"is_set",False) or getattr(s,"set_fraction",0)>0.2] if hasattr(w.ship,"sails") else ""
    print(w.clock.tick,"head",round(units.rad_to_deg(d.heading))%360,"u kn",round(units.ms_to_knots(d.u),1),"v kn",round(units.ms_to_knots(d.v),1),"heel",round(units.rad_to_deg(getattr(d,"phi",0) or 0)),w.captain.state,"man",getattr(w.captain,"_last_p",None) and w.captain._last_p.manoeuvre,"room",round(w.chart.coast_distance(w.position)[0]/1852,2),"sails",sails)
    for x in w.log[n:]:
        if not x.kind.startswith(("evolution.step",)) : print("     ",x.tick,x.kind,x.text[:150])
    n=len(w.log)
