# a fisherman's own trip to its end, an officer aboard or nobody: how often her catch is landed, and her end
from lib import *
from freesail.world import fishing
held=sys.argv[1]=='held'
w=sea(); f=next(v for v in w.vessels.vessels if v.brain and v.brain.role=='fisherman'); print(f.name,f.brain.intent.words,pos(f))
_,crew=K.station_world(w,f.name); h=seat(crew,officer) if held else None
n=[]; o=fishing.land_far
def land(*a,**k): r=o(*a,**k); n.append((w.clock.ship_time.strftime('%d %H:%M'),r and r.get('pounds'),r and r.get('sold'))); return r
fishing.land_far=land; last=None
for i in range(72*2):
    w.run(1800); s=(f.done,f.brain.state,f.brain.intent.kind,f.brain.intent.words[:50],f.brain.intent.done)
    if s!=last: print(' ',w.clock.ship_time.strftime('%d %H:%M'),s,pos(f)); last=s
    if f.done or (f.brain.intent.done and i%2 and w.clock.ship_time.hour==0 and w.clock.tick>60*3600): break
print('landed',len(n),n[:5]); print(st(w,f),'landed rec',D(w,f).landed)
if h: h.stand_down('x',by='its own word'); w.run(600); print('let go',st(w,f),'landed',len(n))
