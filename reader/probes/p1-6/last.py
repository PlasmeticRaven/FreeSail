import sys,math; sys.path.insert(0,".")
from datetime import datetime
from tests.test_known_truths import _sea_at,CUTTER
from freesail.api import queries
from freesail.ship.loader import load_ship
from freesail.physics.motion import Particulars
for lat in (49.999,50.001):
    w=_sea_at(lat,-5.5,CUTTER,datetime(1805,6,12,10,0),climatology=True,sky={"weather":"fog","visibility":"a cable"}); w.run(61)
    s=queries.snapshot(w); print("fog, true latitude",lat,"served sun",s["sun"],"reckoned",getattr(getattr(w,"reckoning",None),"position",None))
for n in("frigate-36","corvette-20","cutter","brig","seventy-four"):
    s=load_ship(f"data/ships/{n}.yaml"); o=[]
    for fs in(0,.005,.02,.05,.1,.2,.3):
        s.hull.free_surface_m=fs; t=Particulars.of(s).roll_period_s; o.append((fs,round(t/.5)*.5))
    print(n,"free surface m -> served period",o)
