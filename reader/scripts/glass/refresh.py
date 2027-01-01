from lib import *
import time
from freesail.world.geo import destination
w=scene([('enemy','frigate','france',40,0.6),('friend','frigate','britain',45,0.9)],settle=5)
for o in('beat to quarters','clear for action'): w.submit(o)
w.run(600); v=w.vessels.find('enemy'); head=math.degrees(w.ship.heading)
p=None
for s in range(150):
    v.position=destination(w.position,head+40,(0.4+0.02*s)*1852); w.run(1)
    ws=[i['words'].split(':')[0] for i in w.readings['strangers']['items'] if i['id']=='enemy']
    if ws!=p: print(s,w.clock.tick,ws); p=ws
t=time.time(); w.run(600); print('600 s takes',time.time()-t,'speed',w.ship.speed if hasattr(w.ship,'speed') else '')
