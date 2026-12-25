import sys; sys.path.insert(0,'.')
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world import captains as C
import time
t=time.time()
sf=load_scenario("data/scenarios/prize-home.yaml"); sc=sf.scenario
print([k for k in vars(sc) if 'pos' in k or 'lat' in k or k=='ships' or 'start' in k], sc.position)
sc.position={"lat_deg":49.98,"lon_deg":-4.965}; sc.ships[0]["position"]={"lat_deg":49.976,"lon_deg":-4.961}
w=make_scenario_world(sf); begin(w,sf); 
w.run(180); h=next(x for x in w.hulls.values() if x.ship.name=="Deux Frères"); print(w.clock.tick,h.captain.state,[s.words(w) for s in w.squadrons.sets if w.players.id in s.members], C.plain_position(h.position),round(time.time()-t,1))
e=w.world_order('squadron "Amazon\'s company": detach Deux Frères',"t"); print(e.text); w.run(120); print(h.captain.state,[l.words for l in h.captain.legs],h.captain.legs and h.captain.legs[-1].kind,round(time.time()-t,1)); print([ (x.tick,x.kind,x.text[:120]) for x in h.log if 'captain' in x.kind][-3:])
for k in range(6):
    w.run(60); print(w.clock.tick,h.captain.state,h.captain.last_judged,h.captain.commands,[l.words for l in h.captain.legs])
