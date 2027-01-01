import sys
sys.argv=['x','0','1','none']
from batch import *
import w as W
W.PORTS['messina']=(dict(chart='atlantic-east',ports=['messina','naples']),(38.33,15.72),(38.38,15.70),'britain')
w=one('messina',315,5); v,h=hull(w,'Sirene')
for e in h.log:
    if 7500<e.tick<11000 and e.kind in('captain.state','order.accepted','lookout.land_ahead','lookout.closing','reckoning.fix','bearing.taken','ship.grounded','reckoning.tide','order.rejected','ship.tacked','ship.wore') or 'ground' in e.kind: print(e.tick,e.kind,str(e.actor)[:30],e.text[:170])
