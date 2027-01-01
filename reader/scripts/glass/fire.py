from lib import *
from freesail.world.geo import destination,bearing_and_distance
def go(d1,d2,t,bearing=(60,57),run=420):
    w=scene([('enemy','frigate','france',bearing[0],d1),('friend','frigate','britain',bearing[1],d2)],settle=5)
    for o in('beat to quarters','clear for action','cast loose the guns','load with round shot'): w.submit(o)
    v=w.vessels.find('enemy'); f=w.vessels.find('friend'); w.run(600)
    head=math.degrees(w.ship.heading); v.position=destination(w.position,head+bearing[0],d1*1852); f.position=destination(w.position,head+bearing[1],d2*1852); w.run(1)
    its={i['id']:i for i in w.readings['strangers']['items']}; line=its['enemy']['words'].split(':')[0]
    for k in range(t):
        b,_=bearing_and_distance(v.position,w.position); v.position=destination(v.position,b,3.6); w.run(1)
    now={i['id']:i['words'].split(':')[0].split('distant ')[-1] for i in w.readings['strangers']['items']}
    e=w.submit(f'engage {line} to starboard'); ids=[x for x in its if f"'{x}'" in str(e.data)]; t0=w.clock.tick; w.run(run)
    shots=[x for x in w.log if x.tick>t0 and ('fire' in x.kind or 'gun' in x.kind or 'hit' in x.kind or 'shot' in x.text.lower())]
    print(f"'{line}' read, {t} s on; enemy now {now.get('enemy')}, friend {now.get('friend')} -> mark {ids} | {e.text[:75]}"); [print('       ',x.text[:170]) for x in shots[:5]]
    return
for a in((0.50,0.53,45),(0.60,0.62,60),(0.42,0.44,40)): go(*a)
