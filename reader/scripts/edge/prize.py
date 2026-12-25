# a prize of ours under her prize crew, parted: who of ours is in her, is she kept, does the court end her; retaken; and the edge
from lib import *
from freesail.combat import action
from freesail.world import prizes as P
from tests.test_prizes import _frigate
def scene():
    w=sea(); w.submit('heave to'); v=drawn(w); w.world_order(f'ship "{v.name}": intent bound for Brest'); v.position=w.position.advanced(0.0,900.0); w.run(61); w.world_order(f'ship "{v.name}": order heave to for a watch'); w.run(120); hull=v.crew
    action.strike(hull,False,'to the frigate'); print(v.name,v.nation,T(w.submit('take possession of her'),160))
    for _ in range(60):
        w.run(60)
        if P.is_prize(v): break
    return w,v,hull
S_=lambda w,v:(f'done={v.done} prize={P.is_prize(v)} kept={getattr(v,"kept_by_a_station",lambda:"-")()} over={getattr(v,"voyage_over",lambda:"-")()} state={v.brain and v.brain.state} plan {str(v.plan[:1])[:60]} at {pos(v)} {v.crew and v.crew.shape} ended={D(w,v).ended!r}')
w,v,hull=scene(); print('a prize:',S_(w,v),'\n  persons in her whose home is ours:',[(p.name,p.home) for p in w.registry.persons() if p.hull==v.id and p.home==w.players.id],'master home',[(p.name,p.home) for p in w.registry.persons() if p.hull==v.id][-1:], T(P.record_of(v),400))
hull.captain.intent and print('  intent',hull.captain.intent.destination)
K.demote(w,v); f=w.ports.ports[(hull.captain.intent or v.brain.intent).destination]; v.position=f.anchorage.position.advanced(180.0,1852.0*0.5); w.run(4*3600); print('in with the land, 4 h:',S_(w,v),P.record_of(v).get('court_due'))
due=P.record_of(v).get('court_due'); print('  court in days',due and (due-w.clock.tick)/86400)
if due: P.record_of(v)['court_due']=w.clock.tick+600; w.run(1800); print('  sentenced:',S_(w,v))
w,v,hull=scene(); K.demote(w,v); v.position=Position(49.2,w.business.bounds[2]-0.06); v.plan=[('to',Position(49.2,w.business.bounds[2]-2.0),'W')]; w.run(1800); print('a prize past the edge, 30 min:',S_(w,v))
