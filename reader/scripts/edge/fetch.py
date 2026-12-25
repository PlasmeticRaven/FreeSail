# two hours and no business: our master sent over by the boat, then asked for again by the boat: who comes?
from lib import *
w=sea(); w.submit('heave to'); v=drawn(w); _,crew=K.station_world(w,v.name); v.position=w.position.advanced(0.0,900.0); w.run(61); him=w.people.find('the master'); w.world_order(f'ship "{v.name}": order heave to for a watch')
print('hers:',[(p.id,p.name,p.role) for p in crew.people.people if p.home==v.id][:6],'| ours',(him.id,him.name))
def boat(t,f):
    v.position=w.position.advanced(0.0,900.0); crew._position=v.position; w.run(5)
    e=w.submit(t); print(T(e,150))
    for _ in range(140):
        v.position=w.position.advanced(0.0,900.0)
        w.run(30)
        if f() : break
        if e.kind!='order.accepted': break
    w.run(60)
    print('   he is in',him.hull,'| aboard us and not ours:',[(p.id,p.name) for p in w.registry.persons() if p.hull==w.players.id and p.home!=w.players.id],'| boat',w.dealings.boat.away,'| log',[T(e,80) for e in w.log if 'came aboard' in e.text or 'went aboard' in e.text][-3:])
boat(f'send the boat to the {v.name} with {him.name}',lambda:str(him.hull)==v.id and not w.dealings.boat.away)
for t in (f'for {him.name}','for our master','for the master'):
    if him.hull==v.id: boat(f'send the boat to the {v.name} {t}',lambda:not w.dealings.boat.away)
