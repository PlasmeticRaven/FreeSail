import sys
sys.argv=['x','0','1','none']+sys.argv[1:]
from batch import *
import w as W
W.PORTS['dartmouth']=(dict(region='channel-west',ports=['dartmouth','plymouth']),(50.24,-3.42),(50.18,-3.36),'britain')
w=one('dartmouth',int(sys.argv[4]),int(sys.argv[5])); v,h=hull(w,'Sirene')
for e in h.log:
    if int(sys.argv[6])<e.tick<int(sys.argv[7]) and e.kind in('captain.state','captain.plan','order.accepted','ship.anchored','sounding','lookout.land_ahead','lookout.closing','reckoning.fix','bearing.taken','order.rejected','reckoning.tide','ship.grounded') or 'ground' in e.kind: print(e.tick,e.kind,str(e.actor)[:30],e.text[:170])
