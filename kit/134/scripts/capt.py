"""captive: whose hand the Amazon is in when she strikes: her log from two hours before to one after. cwd = tree."""
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf=load_scenario("data/scenarios/captive.yaml"); w=make_scenario_world(sf); begin(w,sf)
w.run(int(12.8*3600)); me=w.players if w.players is not None else w.own; print("players",getattr(me,"name",None) or me.ship.name, "ship", w.ship.name)
for h in w.hulls.values():
    c=getattr(h,"captain",None); print(h.ship.name,h.id,type(c).__name__,getattr(c,"state",None),getattr(getattr(c,"intent",None),"words",None),"book",getattr(getattr(c,"book",None),"name",None))
K=("ship.aground","ship.afloat","ship.brought","lookout.land","captain","helm.set","ship.tack","ship.wore","ship.missed","order.","standing.","captain","watch.","crew.","lookout.land","prize")
amz=next(h for h in w.hulls.values() if h.ship.name=="Amazon"); print("AMAZON LOG")
for e in amz.log:
    if (e.tick<900 and e.kind.startswith(("scenario","captain","prize","order","ship"))) or (e.tick>36000 and e.kind.startswith(K) and not e.kind.startswith("crew.w")): print(e.tick,f"{(14*3600+e.tick)//3600%24:02d}:{e.tick//60%60:02d}",e.kind,e.text[:260])
