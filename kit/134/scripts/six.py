import sys,os,math,json; sys.path.insert(0,"/scratch"); sys.path.insert(0,os.getcwd())
import standoff_far as F, yaml
import freesail.world.captains as C, freesail.world.brains as B
from freesail import units
from freesail.world.geo import Position, bearing_and_distance
from freesail.world.ships import vessel_from_spec, land_crossing
R=yaml.safe_load(open("data/charts/manifest.yaml")); R=R.get("regions") or R
bad=[r for r in map(json.loads,open(sys.argv[1])) if r.get("tree")=="guard" and r["cross_min"]>0]
W={}
for r in bad:
    reg=r["reg"]
    if reg not in W: W[reg]=F.world(reg,R[reg]["bounds"],270.0,10.0)
    w=W[reg]; w.wind.base_direction=math.radians(r["wind"]); w.wind.base_speed=units.knots_to_ms(r["kn"]); w.clock.tick=0; w.vessels.vessels=[]
    s=Position(*r["from"]); g="bound for "+C.plain_position(s)
    v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":"britain","position":s,"goal":g,"colours":"shown","intent":g},1); w.vessels.add(v)
    v.brain.set_intent(f"bound for {r['port']}"); 
    if not v.brain.planned: v.brain._plan()
    dry=beat=off=track=0; first=None; clear=None
    for t in range(60,8*3600+1,60):
        w.clock.tick=t; v.brain.tick(); nw=B.NO_WAY in v.brain._business
        if clear is None and not nw: clear=(t,repr(land_crossing(w,v.position,v.plan))[:60],[str(q[2]) if len(q)>2 else q[0] for q in v.plan][:4])
        v.tick(w,60.0); d=w.chart.depth_at(v.position)
        if d is not None and d<0:
            dry+=1; beat+=v.tack!=0; off+=nw
            if first is None: first=(t,C.plain_position(v.position),"tack",v.tack,"leg",str(v.plan[0][2]) if len(v.plan[0])>2 else v.plan[0][0],v.brain.state)
    print(reg,r["port"],r["wind"],r["kn"],"| way found",clear,"| dry min",dry,"of them on a beat",beat,"while standing off",off,"| first",first)
