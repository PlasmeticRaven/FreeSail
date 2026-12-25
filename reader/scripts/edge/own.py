# the player gone into another ship with no seat; the player's own ship then far off, nobody of the player's in her: at a course's end, and at the region's edge; and the other ship once left
from lib import *
w=sea(); w.submit('heave to'); a=w.first_hull; v=drawn(w); K.station_world(w,v.name); v.position=w.position.advanced(0.0,900.0); w.run(61); me=w.people.captain
w.world_order(f'ship "{v.name}": order heave to for a watch'); w.submit(f'send the boat to the {v.name} with {me.name}')
for _ in range(120):
    w.run(30)
    if str(me.hull)==v.id and not w.dealings.boat.away: break
body=lambda:next((x for x in w.vessels.vessels if x.crew is a),None)
S_=lambda:(f'in hulls {any(h is a for h in w.hulls.values())} body {body() and (body().id,body().done,str(body().plan[:1])[:60],pos(body()),body().brain,body().kept_by_a_station())} shape {a.shape}')
print('aboard',me.hull==v.id,'followed',w.followed,'|',S_())
b=body()
if b is None: print('our ship has no far body here')
else:
    K.demote(w,b) if a.shape!='far' else None
    b.position=Position(49.2,-7.0); b.plan=[('to',Position(49.2,-7.02),'a course W')]; w.run(3600); print('course ended, an hour:',S_())
    b.position=Position(49.2,w.business.bounds[2]-0.06); b.plan=[('to',Position(49.2,w.business.bounds[2]-2.0),'W')]; w.run(3600); print('beyond the edge, an hour:',S_())
print('the ship they are in:',v.done,v.kept_by_a_station())
