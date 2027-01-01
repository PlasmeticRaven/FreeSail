"""A prize already far on her road: put by the owner's order 1,100 km west-south-west of the captain and bound in to Falmouth. He cruises a day; the drivers follow the prize an hour and come back; thirty hours more. Beside it the same cruise where nobody followed. prize-far.py K"""
import sys; K=sys.argv[1]; exec(open(K+'/where.py').read()); from freesail.world import knowledge; from freesail.world.geo import bearing_and_distance; from freesail.core import replay
w=game(K+'/../sight/busy-sea.yaml',weather=dict(climatology=True),start='1805-11-20T06:00',ships=[],squadrons=[],crewed=dict(cap=0))
def W(w,o): e=w.world_order(o,source=knowledge.OWNER_SOURCE); print('  world:',e.text[:230]); w.run(30)
W(w,'ship: a merchant brig "Fortune" of France at 46 00 N 18 30 W, bound for Falmouth, intent: bound for Falmouth'); W(w,'ship "Fortune": a prize of the Amazon'); print(w.submit('steer south west').text[:80])
sys_=lambda w:[(s.kind,round(s.x_km,3),round(s.y_km,3),round(s.anomaly_hpa,3)) for s in w.systems.systems]
def far(w): return bearing_and_distance(w.players.position,w.vessels.find('Fortune').position)[1]/1000
def sky(x): h=x.players; c=h.conditions; return (c.sky,c.weather,round(c.pressure_hpa,2),round(h.wind.base_speed*1.944,3))
w.run(24*3600-60); print('a day out',w.clock.ship_time,f'the prize {far(w):.0f} km off'); a=replay.trial_copy(w,raising=True); b=w
print('before',sky(b),sys_(b)); print(b.follow('Fortune').text[:150]); a.run(3600); b.run(3600); h=b.own; print("while followed: the captain's ship",sky(b),'| nobody following',sky(a)); print('   the prize has',(h.conditions.sky,h.conditions.weather,round(h.conditions.pressure_hpa,2),round(h.wind.base_speed*1.944,3)),'| systems the same',sys_(a)==sys_(b),sys_(b)); print(b.follow('the ship').text[:80])
bad=0
for k in range(30):
    a.run(3600); b.run(3600); s=(sky(a)==sky(b),sys_(a)==sys_(b)); bad+=not all(s)
    if k in (0,5,11,29): print(f'   {k+1} h after: followed {sky(b)} | not {sky(a)} | the same {s} | systems {len(sys_(b))} {len(sys_(a))}')
L=lambda x:[(e.tick,e.kind,e.text) for e in x.players.log if not e.kind.startswith(('hull.','driver'))]
print('hours apart of thirty:',bad,'| her log the same to the line',L(a)==L(b),len(L(a)),len(L(b))); print('ended 0')
