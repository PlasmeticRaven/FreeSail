# the stream on a grid, at 13 hours of a spring and a neap; saved to compare the two trees
import sys,os; sys.path.insert(0,os.getcwd())
import numpy as np
from datetime import datetime,timedelta
from freesail.world.tide import load_tide; from freesail.world.geo import Position as P
t=load_tide(); la=np.arange(50.20,50.561,0.01); lo=np.arange(-3.80,-3.299,0.01)
G=np.array([[[t.stream_at(P(a+.0007,b+.0007),d+timedelta(hours=h)) for b in lo] for a in la] for d in(datetime(1805,6,13),datetime(1805,6,20)) for h in range(0,13,3)])
H=np.array([[t.height_at(P(a,b),datetime(1805,6,13,h)) if hasattr(t,'height_at') else 0 for h in (0,6)] for a in la[::6] for b in lo[::6]])
np.save(sys.argv[1],G); np.save(sys.argv[1]+'h',H)
