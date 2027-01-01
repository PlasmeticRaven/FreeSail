"""A long cruise: a prize taken off the Lizard is sent in to Falmouth, the Amazon stands away to the south-west for three days; the drivers follow the prize an hour, and come back. Beside it the same cruise where nobody followed. Then a system's life more. prize-cruise.py K"""
import sys; K=sys.argv[1]; exec(open(K+'/where.py').read()); from freesail.world import knowledge; from freesail.world.geo import bearing_and_distance
w=game(K+'/../sight/busy-sea.yaml',weather=dict(climatology=True),start='1805-11-20T06:00',ships=[],squadrons=[],crewed=dict(cap=1)); 
W=lambda w,o:(lambda e:print('  world:',e.text[:190]))(w.world_order(o,source=knowledge.OWNER_SOURCE))
p=w.position; W(w,f'ship: a merchant brig "Fortune" of France at {p.lat_deg-.01:.4f} N {-p.lon_deg:.4f} W, bound for Brest, intent: bound for Brest'); w.run(130); W(w,'ship "Fortune": a prize of the Amazon'); w.run(120); W(w,'ship "Fortune": order shape a course for Falmouth'); print(w.submit('steer south west').text[:80]); print(w.submit('set the topsails').text[:60])
sys_=lambda w:[(s.kind,round(s.x_km,3),round(s.y_km,3),round(s.anomaly_hpa,3)) for s in w.systems.systems]
def far(w,v): return bearing_and_distance(w.players.position,v.position)[1]/1000 if v is not None else None
from freesail.core import replay
v=w.vessels.find('Fortune'); k=0
while k<84*3600 and not (v and far(w,v)>900): w.run(3600); k+=3600; (k%43200==0 and print(f'   {k//3600} h: the prize {far(w,v):.0f} km off, done {v.done}; systems {len(sys_(w))}; wind {w.wind.base_speed*1.944:.1f} kn from {w.wind.base_from*57.3%360:.0f}' if hasattr(w.wind,"base_from") else f'   {k//3600} h {far(w,v):.0f} km'))
print('at',w.clock.ship_time,f'the prize {far(w,v):.0f} km off'); a=replay.trial_copy(w,raising=True); b=w
def sky(x): h=x.players; c=h.conditions; return (c.sky,c.weather,round(c.pressure_hpa,2),round(h.wind.base_speed*1.944,3))
print('before',sky(a),sky(b),sys_(b)); print(b.follow('Fortune').text[:100]); [x.run(3600) for x in (a,b)]; fh=b.own; print('while she is followed: the captain\'s ship',sky(b),'| with nobody following',sky(a)); print('   the prize has',(fh.conditions.sky,fh.conditions.weather,round(fh.conditions.pressure_hpa,2),round(fh.wind.base_speed*1.944,3)),'| systems the same',sys_(a)==sys_(b)); print(b.follow('the ship').text[:80])
bad=0
for k in range(30):
    a.run(3600); b.run(3600); s=(sky(a)==sky(b),sys_(a)==sys_(b)); bad+=not all(s)
    if k in (0,11,29): print(f'   {k+1} h after: followed {sky(b)} | not {sky(a)} | the same {s} | systems {len(sys_(b))} {len(sys_(a))}')
L=lambda x:[(e.tick,e.kind,e.text) for e in x.players.log if not e.kind.startswith(('hull.','driver'))]
print('hours apart of thirty:',bad,'| her log the same to the line',L(a)==L(b),len(L(a)),len(L(b)))
