import sys,os,math; sys.path.insert(0,"/scratch"); sys.path.insert(0,os.getcwd())
import standoff_far as F, yaml
import freesail.world.captains as C, freesail.world.brains as B
from freesail import units
from freesail.world.geo import Position, bearing_and_distance
from freesail.world.ships import vessel_from_spec, land_crossing
R=yaml.safe_load(open("data/charts/manifest.yaml")); R=R.get("regions") or R
import json
for reg,wd,la,lo,port in json.loads(sys.argv[1]):
    w=F.world(reg,R[reg]["bounds"],wd,float(sys.argv[2]) if len(sys.argv)>2 else 34.0); ch=w.chart; s=Position(la,lo)
    v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":"britain","position":s,"goal":"bound for "+C.plain_position(s),"colours":"shown","intent":"bound for "+C.plain_position(s)},1); w.vessels.add(v)
    v.brain.set_intent(f"bound for {port}"); 
    if not v.brain.planned: v.brain._plan()
    print(reg,port)
    for t in range(60,8*3600+1,60):
        w.clock.tick=t; v.brain.tick(); v.tick(w,60.0); d=ch.depth_at(v.position)
        if t%1800==0 or (d is not None and d<0 and t%300==0):
            leg=v.plan[0] if v.plan else None
            to=bearing_and_distance(v.position,leg[1]) if leg and leg[0] in("to","home") else (0,0)
            print(t,C.plain_position(v.position),"depth",None if d is None else round(d),"room",round(ch.coast_distance(v.position)[0]/1852,2),v.brain.state,"tack",v.tack,"head",round(v.heading_deg),"leg",leg[2] if leg and len(leg)>2 else leg,"bears",round(to[0]),"nm",round(to[1]/1852,1),"off",B.NO_WAY in v.brain._business,"line crosses",bool(land_crossing(w,v.position,v.plan)))
