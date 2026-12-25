"""prize-home at one seed: how the player's Amazon came to an anchor and how she took the ground. cwd = tree. amz.py SEED"""
import sys,os,json; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import ph221x as X, freesail.world.captains as C
from freesail.world.geo import bearing_and_distance, Position
seed=int(sys.argv[1]); w=X.make(seed); w.run(21600); n=len(w.log); port=w.dealings.ports["falmouth"]; done=None; T=[]
print("road",C.plain_position(port.outer_road.position),"anchorage",C.plain_position(port.anchorage.position),port.anchorage.name)
while w.clock.tick<46800:
    w.run(60); me=w.players if w.players is not None else w.own; ag=bool((me.ship.extra or {}).get("aground"))
    L=[x for x in w.log[n:] if me.at_anchor or ag or any(k in x.text.lower() for k in ("anchor","cable","rock"))]; n=len(w.log)
    for x in L: print(f"{10+x.tick//3600:02d}:{x.tick%3600//60:02d}",x.kind,x.text[:230])
    if me.at_anchor or ag:
        dg=sorted((round(d),f.name,round(b)) for f,b,d in ((q[0],q[1],q[2]) for q in w.chart.dangers_near(me.position,900.0)))[:3]
        T.append((f"{10+w.clock.tick//3600:02d}:{w.clock.tick%3600//60:02d}",C.plain_position(me.position),round(w.chart.depth_at(me.position),1),dg))
    if ag and done is None: done=w.clock.tick
    if done is not None and w.clock.tick>done+300: break
for q in T[::8]+T[-7:]: print(q)
print({k:str(v)[:200] for k,v in (me.ship.extra or {}).items() if "anchor" in k or "cable" in k or "ground" in k})
