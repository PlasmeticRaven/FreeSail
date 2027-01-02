import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_known_truths import _sea_at
from tests.test_brains import put
from freesail.world.geo import Position,destination
import random,collections
w=_sea_at(50.0,-5.0,'data/ships/frigate-36.yaml',datetime(1805,6,12,10,0),sea=True,climatology=True); c=w.chart; put(w,'corvette','france',{'lat_deg':50.0,'lon_deg':-4.98},'bound for Falmouth',intent='bound for Falmouth',name='G'); v=w.vessels.find('G'); eye=w.lookout.height_of_eye_m
def ask(p,o): v.position=o; return w.vessels.look_for(w,p,eye,v)
bad=[];n=0
# positions as a player/director types them: whole minutes and tenths
for a in range(0,300):
    for b in range(0,300,3):
        p=Position(50+a/600.,-5.2+b/600.); d=c.depth_at(p)
        if d is None or d<5: continue
        for brg in (0,90,180,270,37.3):
            o=destination(p,brg,1852.*1.0); n+=1
            try: ask(p,o)
            except ZeroDivisionError: bad.append((p.lat_deg,p.lon_deg,brg,round(d,1)))
print('typed positions afloat, asked',n,'crash',len(bad),bad[:8]); print(collections.Counter(x[2] for x in bad))
R=random.Random(1); bad2=0
for _ in range(20000):
    p=Position(R.uniform(50,50.5),R.uniform(-5.2,-4.7)); d=c.depth_at(p)
    if d is None or d<5: continue
    try: ask(p,destination(p,R.uniform(0,360),1852*R.uniform(.1,3)))
    except ZeroDivisionError: bad2+=1
print('random positions crash',bad2)
