from lib import *
from freesail.world import business as B, fishing
from tests.test_brains import put
w=sea(); br=w.ports.ports['brest']; v=drawn(w); b=v.brain; _,crew=K.station_world(w,v.name); h=seat(crew,officer)
b.set_intent('trade 40 tons of tin from Falmouth to Brest'); b.intent.origin='a port not of this world'; v.position=br.anchorage.position; o=B.load_business; d=dict(o()); d['price_ratio_least']=1e9; B.load_business=lambda *a,**k:d
n=[]; T0=B.transact
def t(*a,**k): r=T0(*a,**k); n.append(r); return r
B.transact=t; w.run(180); b._state_entered=-10**6; print('price before',br.market.price('tin',w.clock.ship_time,w.nations,br.nation)); 
for k in range(6): w.run(600); print(k,'transact',len(n),set(n),'done',b.intent.done,v.done,'tin at Brest',round(br.market.price('tin',w.clock.ship_time,w.nations,br.nation),2),D(w,v).landed[:80],b.state)
m=[]; o2=fishing.land_far
def l(*a,**k): r=o2(*a,**k); m.append(None if r is None else round(r['pounds'],2)); return r
fishing.land_far=l; f=next(x for x in w.vessels.vessels if x.brain and x.brain.role=='fisherman'); from freesail.world.captains import Intent
f.brain.intent=Intent('home','run home to Brest',destination='brest'); f.position=br.anchorage.position; _,c2=K.station_world(w,f.name); h2=seat(c2,officer); w.run(3600); print(f.name,'landed',len(m),m[:4],f.brain.intent.done,f.brain.state,f.done)
